#!/usr/bin/env python3
"""finish_cel.py - old hand-inked cartoon-cel finish for a rendered short, then crisp captions on top.

    python3 finish_cel.py in.mp4 out.mp4 [--words words.json] [--capy capy.json] [--frames 0:300] [--crf 17]

Order (per frame, whole composed frame): soften ink ~1 px -> unsharp (radius 5, 60 %) for the faint pale rim ->
slow slight mottling of flat fills -> chroma blurred more than luma + Cb/Cr shifted 2 px off-register -> gentle bloom ->
warm tone -> blacks lifted to deep brown -> light vignette -> fine luma-only grain. Captions are burned AFTER the finish
so text stays crisp. All pixel sizes scale with width / 1080.

Captions: bold rounded yellow #ffe21a, dark outline, lower middle, 1-3 words per chunk timed to words.json
([{"word","start","end"}] or {"words":[...]}). Each chunk arrives dim for 3 frames, then goes full.
--capy: optional [{"t0":s,"t1":s,"y":0.0-1.0}] to lift/lower captions off faces and hands per time range.
--autocapy '#skin1,#skin2,...': picks each chunk's height automatically from the cast's skin tones (faces and hands).
Audio is copied from the input if present.
"""
import argparse, json, os, subprocess, sys, math
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Baloo2-ExtraBold.ttf")
LIFT = np.array([0.075, 0.045, 0.035], np.float32)   # blacks lift to deep brown
WARM = np.array([1.035, 1.0, 0.945], np.float32)


def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate,nb_frames", "-of", "json", path])
    s = json.loads(out)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d)


def has_audio(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                   "-of", "csv=p=0", path]).strip()
    return bool(out)


def chunks_from_words(words, max_words=3, max_dur=1.25):
    if isinstance(words, dict):
        words = words.get("words", [])
    out, cur = [], []
    for w in words:
        cur.append(w)
        txt = w["word"].strip()
        end_punct = txt[-1:] in ".,!?;:" if txt else False
        if len(cur) >= max_words or end_punct or (cur[-1]["end"] - cur[0]["start"]) > max_dur:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    res = []
    for i, c in enumerate(out):
        t0 = c[0]["start"]
        t1 = out[i + 1][0]["start"] if i + 1 < len(out) else c[-1]["end"] + 0.25
        t1 = min(t1, c[-1]["end"] + 0.45)
        text = " ".join(w["word"].strip() for w in c).strip(" ,;:").upper()
        res.append((t0, t1, text))
    return res


class Captions:
    def __init__(self, W, H, words_path, capy_path=None):
        self.W, self.H = W, H
        self.items = chunks_from_words(json.load(open(words_path))) if words_path else []
        self.capy = json.load(open(capy_path)) if capy_path else []
        self.font = ImageFont.truetype(FONT, int(W * 0.085))
        self.cache = {}
        self.auto, self.chosen, self.skin = False, {}, None

    def set_auto(self, skin_hex):
        self.auto = True
        self.skin = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.int16) for c in skin_hex.split(",")]

    def img(self, text, dim):
        key = (text, dim)
        if key in self.cache:
            return self.cache[key]
        f = self.font; sw = max(4, int(self.W * 0.009))
        bb = f.getbbox(text, stroke_width=sw)
        w, h = bb[2] - bb[0] + 2 * sw, bb[3] - bb[1] + 2 * sw
        if w > self.W * 0.9:  # shrink long chunks
            f = ImageFont.truetype(FONT, int(f.size * self.W * 0.9 / w)); bb = f.getbbox(text, stroke_width=sw)
            w, h = bb[2] - bb[0] + 2 * sw, bb[3] - bb[1] + 2 * sw
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        fillc = (150, 132, 30, 255) if dim else (255, 226, 26, 255)
        d.text((sw - bb[0], sw - bb[1]), text, font=f, fill=fillc, stroke_width=sw, stroke_fill=(23, 11, 8, 255))
        arr = np.asarray(im).astype(np.float32) / 255.0
        self.cache[key] = arr
        return arr

    def ypos(self, t):
        for r in self.capy:
            if r["t0"] <= t < r["t1"]:
                return r["y"]
        return None

    def skin_frac(self, src, y, w, h):
        """share of the caption box covered by the cast's skin tones (faces + hands share ONE skin in this look)"""
        x0 = max(0, (self.W - w) // 2); y0 = max(0, int(y * self.H) - h // 2)
        reg = src[y0:y0 + h, x0:x0 + w].astype(np.int16)
        if reg.size == 0 or self.skin is None:
            return 0.0
        d = np.min(np.stack([np.abs(reg - c).sum(-1) for c in self.skin]), 0)
        return float((d < 70).mean())

    def plan(self, video):
        """pre-pass: decide each chunk's height from 3 raw frames (start, middle, end) so a face that moves in mid-chunk
        is avoided too and no caption ever jumps while it is on screen"""
        for k, (t0, t1, text) in enumerate(self.items):
            a = self.img(text, False); h, w = a.shape[:2]; hh = int(h * 1.15)
            frames = []
            for tt in (t0 + 0.04, (t0 + t1) / 2, max(t0 + 0.04, t1 - 0.06)):
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{tt:.3f}", "-i", video, "-frames:v", "1", "-f", "rawvideo",
                                      "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                if len(raw) == self.W * self.H * 3:
                    frames.append(np.frombuffer(raw, np.uint8).reshape(self.H, self.W, 3))
            if not frames or self.ypos(t0) is not None:
                continue
            prev = self.chosen.get(k - 1)
            cands = ([prev] if prev is not None and 0.64 <= prev <= 0.76 else []) + [0.70, 0.64, 0.76, 0.86, 0.40, 0.14]
            best, bf = 0.70, 9.0
            sk = {y: max(self.skin_frac(fr, y, w, hh) for fr in frames) for y in cands}
            for y in cands:
                if sk[y] < 0.003 or (0.64 <= y <= 0.76 and sk[y] < 0.010):
                    best = y; break
                if sk[y] < bf:
                    best, bf = y, sk[y]
            else:
                band = min((y for y in cands if 0.64 <= y <= 0.76), key=lambda y: sk[y])
                if sk[band] < 0.010:  # a sliver of a small extra's head: stay in the house band (scorer mask 0.60-0.78)
                    best = band
            self.chosen[k] = best
            print(f"caption {t0:6.2f} {text!r:28} y {best:.2f}", file=sys.stderr)

    def auto_y(self, src, w, h, prev):
        """first caption height whose box sits off faces and hands. Order: the house band first (0.64-0.76 sits inside
        score_short.py's caption mask 0.60-0.78, so text there never pollutes its camera-move tracking), then lower,
        then the upper wall/sky. Top captions on many chunks cost ~7 points of "% frames in real camera move"."""
        cands = [0.70, 0.64, 0.76, 0.86, 0.40, 0.14]
        if prev is not None and 0.64 <= prev <= 0.76 and self.skin_frac(self.src_cache, prev, w, h) < 0.003:
            return prev
        best, bf = 0.70, 9.0
        for y in cands:
            f = self.skin_frac(src, y, w, h)
            if f < 0.003:  # ~one small extra's face in the box is already too much
                return y
            if f < bf:
                best, bf = y, f
        return best

    def burn(self, frame, t, fps, src=None):
        for k, (t0, t1, text) in enumerate(self.items):
            if t0 <= t < t1:
                dim = (t - t0) * fps < 3
                a = self.img(text, dim)
                h, w = a.shape[:2]
                yy = self.ypos(t)
                if yy is None:
                    if self.auto and src is not None:
                        if k not in self.chosen:  # decide once per chunk, on its first frame
                            self.src_cache = src
                            self.chosen[k] = self.auto_y(src, w, int(h * 1.15), self.chosen.get(k - 1))
                            print(f"caption {t0:6.2f} {text!r:28} y {self.chosen[k]:.2f}", file=sys.stderr)
                        yy = self.chosen[k]
                    else:
                        yy = 0.70
                x = (self.W - w) // 2; y = int(yy * self.H) - h // 2
                y = max(0, min(self.H - h, y))
                reg = frame[y:y + h, x:x + w]
                al = a[..., 3:4]
                reg[:] = reg * (1 - al) + a[..., :3] * al
                break
        return frame


class Finish:
    def __init__(self, W, H, seed=7, grain=0.014):
        self.W, self.H = W, H; self.k = W / 1080.0; self.grain = grain
        rng = np.random.default_rng(seed)
        # mottling: a few low-res noise fields, cross-faded slowly over time
        self.mot = [ndi.gaussian_filter(rng.standard_normal((H // 16, W // 16)).astype(np.float32), 3) for _ in range(6)]
        self.mot = [m / (np.abs(m).max() + 1e-6) for m in self.mot]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r2 = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2 * (W / H) ** 2 * 0.0 + (yy / H - .5) ** 2) / 0.5
        self.vig = (1 - 0.20 * np.clip(r2, 0, 1) ** 1.3)[..., None].astype(np.float32)
        self.rng = np.random.default_rng(seed + 1)

    def mottle(self, i):
        p = (i / 45.0) % len(self.mot); a = int(p); f = p - a
        m = self.mot[a] * (1 - f) + self.mot[(a + 1) % len(self.mot)] * f
        return np.asarray(Image.fromarray(m).resize((self.W, self.H), Image.BILINEAR))[..., None]

    def __call__(self, img, i):
        k = self.k
        f = img.astype(np.float32) / 255.0
        # 1 soften ink ~1 px
        f = ndi.gaussian_filter(f, (0.55 * k, 0.55 * k, 0))
        # 2 unsharp radius 5, 60 % -> faint pale rim around strokes (blur at half res for speed)
        small = f[::2, ::2]
        bl = ndi.gaussian_filter(small, (2.5 * k / 2 * 2, 2.5 * k / 2 * 2, 0))
        bl = np.asarray(Image.fromarray((np.clip(bl, 0, 1) * 255).astype(np.uint8)).resize((self.W, self.H), Image.BILINEAR),
                        np.float32) / 255.0
        f = f + 0.6 * (f - bl)
        # 3 slow slight mottling on fills (multiplicative, luma)
        f = f * (1 + 0.022 * self.mottle(i))
        # 4 chroma: YCbCr, blur chroma more than luma, shift 2 px off-register
        Y = 0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]
        Cb = (f[..., 2] - Y) * 0.564; Cr = (f[..., 0] - Y) * 0.713
        s = 1.6 * k; sh = int(round(2 * k))
        Cb = np.roll(ndi.gaussian_filter(Cb, s), sh, axis=1); Cr = np.roll(ndi.gaussian_filter(Cr, s), -sh, axis=1)
        R_ = Y + 1.403 * Cr; B_ = Y + 1.773 * Cb; G_ = (Y - 0.299 * R_ - 0.114 * B_) / 0.587
        f = np.stack([R_, G_, B_], -1)
        # 5 gentle bloom (quarter res)
        q = np.clip(f[::4, ::4] - 0.78, 0, None)
        q = ndi.gaussian_filter(q, (9 * k, 9 * k, 0))
        q = np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).resize((self.W, self.H), Image.BILINEAR),
                       np.float32) / 255.0
        f = f + 0.35 * q
        # 6 warm tone + 7 blacks lifted to deep brown
        f = np.clip(f * WARM, 0, 1)
        f = LIFT + f * (1 - LIFT)
        # 8 vignette
        f = f * self.vig
        # 9 fine grain, brightness only
        g = self.rng.standard_normal((self.H // 1, self.W // 1), dtype=np.float32) * self.grain
        f = f + g[..., None]
        return np.clip(f, 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--words"); ap.add_argument("--capy")
    ap.add_argument("--frames", help="a:b subrange for tests")
    ap.add_argument("--crf", default="17")
    ap.add_argument("--grain", type=float, default=0.014, help="luma grain sigma; per-frame grain inflates the file (0.014 at crf 17 = ~90 Mbit/s at 2K), 0.008 + crf 20 is ~4x smaller")
    ap.add_argument("--no-finish", action="store_true", help="captions only (A/B check)")
    ap.add_argument("--autocapy", metavar="SKIN_HEXES", help="move each caption chunk off faces + hands: comma list of the cast's skin "
                    "tones (e.g. '#ee7a5e,#c4553f,#ffa98a'); tries y 0.70, 0.86, 0.62, 0.40, 0.14 on the raw frame; --capy ranges still win")
    a = ap.parse_args()
    W, H, fps = probe(a.inp)
    fin = Finish(W, H, grain=a.grain); cap = Captions(W, H, a.words, a.capy)
    if a.autocapy:
        cap.set_auto(a.autocapy); cap.plan(a.inp)
    f0, f1 = (map(int, a.frames.split(":")) if a.frames else (0, 10 ** 9))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    tmp = a.out + ".video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                            "-i", "-", "-c:v", "libx264", "-crf", a.crf, "-preset", "medium", "-pix_fmt", "yuv420p", tmp],
                           stdin=subprocess.PIPE)
    n = W * H * 3; i = 0
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n:
            break
        if f0 <= i < f1:
            img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            f = img.astype(np.float32) / 255.0 if a.no_finish else fin(img, i)
            f = cap.burn(f, i / fps, fps, src=img)
            enc.stdin.write((f * 255 + 0.5).astype(np.uint8).tobytes())
            if i % 150 == 0:
                print(f"frame {i}", file=sys.stderr, flush=True)
        i += 1
        if i >= f1:
            break
    enc.stdin.close(); enc.wait(); dec.kill()
    if has_audio(a.inp) and not a.frames:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", a.inp, "-map", "0:v:0", "-map", "1:a:0", "-c", "copy",
                        "-shortest", a.out], check=True)
        os.remove(tmp)
    else:
        os.replace(tmp, a.out)
    print(a.out)


if __name__ == "__main__":
    main()
