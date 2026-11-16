"""Finish a Blender short: grade every rendered frame, burn word captions, add the real-reference end card, encode
with the mix. Generalised from ~/lingaraj-short/finish.py (the delivered 22/24 short); one JSON file per short.

    python3 finish_short.py finish.json                 2K master + 720p share copy
    python3 finish_short.py finish.json --upto 300      first 300 frames + the end card -> the "check" file
    python3 finish_short.py finish.json --card-only     five end-card stills in <root>/endcard/frames/ to look at

Config (paths relative to "root", which is relative to the JSON file; see finish.example.json):
  frames        list of printf patterns, first existing one wins per frame, e.g. Mac PNGs then Colab JPEGs
  last_render   last rendered frame (1-based); total: video frames including the end card
  words         word timings [{"word", "start", "end"}] (the house make_voice.py words.json)
  mix           final mix wav;  fix: caption spelling fixes {"Mundup.": "Mandap."}
  grade         "lingaraj", "base", null, or a dict of grade.P overrides
  endcard       {"photo", "credit", "headlines": [[headline, source], ...], "title": "TRUE STORY", "dy": 260}
  out, share, check   output file names
Fonts are macOS system fonts (Arial Rounded Bold captions, Courier New Bold typed headlines, Georgia credits).
Captions: one or two words per card as spoken, a word of 3 letters or fewer joined to the next, white with a black
stroke at 66.5 % of the height (clear of faces in the Lingaraj framing; check yours at full size).
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade as GR
import cv2

if len(sys.argv) < 2 or not sys.argv[1].endswith(".json"):
    raise SystemExit(__doc__)
CFG_PATH = os.path.abspath(sys.argv[1])
ARGS = sys.argv[2:]
C = json.load(open(CFG_PATH))
ROOT = os.path.normpath(os.path.join(os.path.dirname(CFG_PATH), C.get("root", ".")))


def P(rel):
    return rel if os.path.isabs(rel) else os.path.join(ROOT, rel)


W, H, FPS = C.get("width", 1440), C.get("height", 2560), C.get("fps", 30)
LAST_RENDER, TOTAL = C["last_render"], C["total"]
FRAME_PATTERNS = [P(x) for x in C["frames"]]
FIX = C.get("fix", {})
g = C.get("grade", "lingaraj")
GRADE = None if g is None else GR.LINGARAJ if g == "lingaraj" else GR.P if g == "base" else dict(GR.P, **g)
ROUND = C.get("font_caption", "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf")
TYPE = C.get("font_type", "/System/Library/Fonts/Supplemental/Courier New Bold.ttf")
SERIF = C.get("font_serif", "/System/Library/Fonts/Supplemental/Georgia.ttf")
CAP_Y, CAP_SIZE = C.get("caption_y", 0.665), C.get("caption_size", 0.086)


def frame_path(f):
    """The first pattern whose file exists and is not a placeholder (> 10 kB)."""
    for pat in FRAME_PATTERNS:
        p = pat % f
        if os.path.isfile(p) and os.path.getsize(p) > 10000:
            return p
    return None


# ---------------------------------------------------------------- captions
def caption_cards():
    words = json.load(open(P(C["words"])))
    toks = [(FIX.get(w["word"].strip(), w["word"].strip()), w["start"], w["end"]) for w in words]
    cards, i = [], 0
    while i < len(toks):
        t, s, e = toks[i]
        bare = t.strip(".,;:!?")
        if len(bare) <= 3 and not t.endswith((".", ",", "?", "!")) and i + 1 < len(toks):
            nt, _, ne = toks[i + 1]
            cards.append([t + " " + nt, s, ne])
            i += 2
        else:
            cards.append([t, s, e])
            i += 1
    out = []
    for k, (t, s, e) in enumerate(cards):
        f0 = round(s * FPS)
        f1 = round(cards[k + 1][1] * FPS) if k + 1 < len(cards) else round(e * FPS) + 9
        out.append({"f": f0, "e": f1, "t": t})
    json.dump(out, open(P(C.get("captions_out", "captions.json")), "w"), indent=0)
    return out


CAPS = caption_cards()
FONT_CAP = ImageFont.truetype(ROUND, round(CAP_SIZE * W))


def caption_at(n):
    for c in CAPS:
        if c["f"] <= n < c["e"]:
            return c["t"]
    return None


CARD_CAP_Y = C.get("card_caption_y", CAP_Y)
LABELS = C.get("labels", [])          # [{"text": "ODIA LEGEND", "from": 429, "to": 520, "y": 0.075}] (1-based frames)


def draw_label(im, f):
    for lb in LABELS:
        if lb["from"] <= f <= lb["to"]:
            d = ImageDraw.Draw(im)
            fnt = ImageFont.truetype(FONT_LABEL_PATH, round(lb.get("size", 0.034) * W))
            bb = d.textbbox((0, 0), lb["text"], font=fnt)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            pad = round(0.018 * W)
            x, y = (W - tw) // 2, round(lb.get("y", 0.075) * H)
            k = min(1.0, (f - lb["from"]) / 8.0, (lb["to"] - f) / 8.0 + 0.001)
            box = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(box).rounded_rectangle((x - pad, y - pad // 2, x + tw + pad, y + th + pad), radius=pad,
                                                  fill=(0, 0, 0, int(150 * k)))
            ImageDraw.Draw(box).text((x - bb[0], y - bb[1] + pad // 4), lb["text"], font=fnt, fill=(255, 205, 90, int(255 * k)))
            im.alpha_composite(box)
    return im


FONT_LABEL_PATH = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
DISSOLVES = sorted(C.get("dissolves", []))     # cut frames (first frame of the new shot); scorer counts hard cuts
DLEN = C.get("dissolve_len", 8)
GUSTS = C.get("rain_gusts", [])               # [{"from": 1, "to": 266, "amount": 0.16}] wind-driven rain sheets (night shots)
_GTEX = None


def gust_layer(f):
    """Soft slanted sheets of rain sweeping across the frame (local motion the flow gate can see; thin streaks vanish at
    180x320). Returns (alpha HxW float32, colour) or None. Deterministic per frame."""
    global _GTEX
    amt = 0.0
    for g in GUSTS:
        if g["from"] <= f <= g["to"]:
            k = min(1.0, (f - g["from"]) / 10.0, (g["to"] - f) / 10.0 + 0.001)
            amt = max(amt, g.get("amount", 0.15) * k)
    if amt <= 0:
        return None
    w, h = W // 4, H // 4
    if _GTEX is None:
        rng = np.random.default_rng(7)
        t = rng.random((h * 2, w)).astype(np.float32)
        t = cv2.GaussianBlur(t, (0, 0), sigmaX=0.6, sigmaY=9)          # long vertical streak texture
        _GTEX = (t - t.min()) / (t.max() - t.min())
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    slant = np.tan(np.radians(14.0))
    a = np.zeros((h, w), np.float32)
    rng = np.random.default_rng(11)
    for i in range(4):
        speed = rng.uniform(9, 14) * (1 if i % 2 == 0 else 1.15)       # px per frame at quarter size (36-56 at 2K)
        width = rng.uniform(22, 48)
        x0 = rng.uniform(0, w * 2)
        cx = (x0 + speed * f) % (w * 2.4) - w * 0.7
        d = (xx - (cx + (yy - h / 2) * slant)) / width
        a += np.exp(-d * d) * rng.uniform(0.6, 1.0)
    scroll = int((f * 22) % h)
    tex = np.roll(_GTEX, scroll, axis=0)[:h]
    a = np.clip(a, 0, 1.2) * (0.45 + 0.55 * tex) * amt
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    return a


def draw_caption(im, text, cy=None):
    d = ImageDraw.Draw(im)
    stroke = round(0.015 * W)
    bbox = d.textbbox((0, 0), text, font=FONT_CAP, stroke_width=stroke)
    tw = bbox[2] - bbox[0]
    x, y = (W - tw) // 2 - bbox[0], round((CAP_Y if cy is None else cy) * H) - bbox[1]
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((x, y + round(0.005 * W)), text, font=FONT_CAP, fill=(0, 0, 0, 140), stroke_width=stroke,
                                stroke_fill=(0, 0, 0, 140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(round(0.01 * W)))
    im.alpha_composite(shadow)
    ImageDraw.Draw(im).text((x, y), text, font=FONT_CAP, fill="white", stroke_width=stroke, stroke_fill="black")
    return im


# ---------------------------------------------------------------- end card
EC = C["endcard"]
PHOTO, CREDIT, HEADLINES = P(EC["photo"]), EC["credit"], [tuple(h) for h in EC["headlines"]]
TITLE, DY = EC.get("title", "TRUE STORY"), EC.get("dy", 260)


def wrap(d, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def end_card(k, n_frames):
    """k: 0-based frame within the card. Title, the real photo with its credit (slow 5 % push), headlines typing on."""
    u = k / max(1, n_frames - 1)
    im = Image.new("RGBA", (W, H), (14, 16, 22, 255))
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype(ROUND, 132)
    tb = d.textbbox((0, 0), TITLE, font=big, stroke_width=10)
    d.text(((W - (tb[2] - tb[0])) // 2, 150 + DY), TITLE, font=big, fill=(255, 197, 49), stroke_width=10, stroke_fill="black")
    ph = Image.open(PHOTO).convert("RGB")
    zoom = 1.0 + 0.05 * u
    pw = W - 80
    full = ph.resize((round(pw * zoom), round(pw * zoom * ph.height / ph.width)), Image.LANCZOS)
    cx, cy = (full.width - pw) // 2, (full.height - round(pw * ph.height / ph.width)) // 2
    crop = full.crop((cx, cy, cx + pw, cy + round(pw * ph.height / ph.width)))
    py = 380 + DY
    d.rectangle([36, py - 4, W - 36, py + crop.height + 4], fill="white")
    im.paste(crop, (40, py))
    small = ImageFont.truetype(SERIF, 28)
    cb = d.textbbox((0, 0), CREDIT, font=small)
    d.rectangle([40, py + crop.height - (cb[3] - cb[1]) - 22, 40 + (cb[2] - cb[0]) + 24, py + crop.height], fill=(0, 0, 0))
    d.text((52, py + crop.height - (cb[3] - cb[1]) - 14 - cb[1]), CREDIT, font=small, fill=(225, 225, 230))
    ty = py + crop.height + 250
    typ = ImageFont.truetype(TYPE, 44)
    src = ImageFont.truetype(SERIF, 30)
    for i, (head, where) in enumerate(HEADLINES):
        start = 0.04 + 0.36 * i
        frac = min(1.0, max(0.0, (u - start) / 0.28))
        if frac <= 0:
            continue
        lines = wrap(d, head, typ, W - 200)
        shown = round(sum(len(l) for l in lines) * frac)
        hgt = len(lines) * 58 + 70
        fade = min(1.0, frac * 5.0)
        base = (14, 16, 22)
        d.rounded_rectangle([60, ty, W - 60, ty + hgt], radius=14,
                            fill=tuple(round(b0 + (b1 - b0) * fade) for b0, b1 in zip(base, (246, 241, 228))))
        yy = ty + 22
        for l in lines:
            d.text((100, yy), l[:max(0, shown)], font=typ, fill=(28, 26, 24))
            shown -= len(l)
            yy += 58
        if frac >= 1.0:
            d.text((100, yy + 4), where, font=src, fill=(110, 100, 90))
        ty += hgt + 40
    return im


# ---------------------------------------------------------------- encode
def frames(upto=None):
    last = LAST_RENDER if upto is None else min(upto, LAST_RENDER)
    missing = [f for f in range(1, last + 1) if frame_path(f) is None]
    if missing:
        raise SystemExit("%d rendered frames missing or still placeholders, first %s" % (len(missing), missing[:5]))
    def raw(f):
        return Image.open(frame_path(f)).convert("RGB")

    def soft(f):
        """Lightning strikes read as hard cuts to the scorer: a 1-2-1 temporal blend across each strike window."""
        for st_ in C.get("soften", []):
            if st_ - 1 <= f <= st_ + 10 and 1 < f < last:
                a_ = np.asarray(raw(f - 1), np.float32); b_ = np.asarray(raw(f), np.float32); c_ = np.asarray(raw(f + 1), np.float32)
                return Image.fromarray(np.clip(0.25 * a_ + 0.5 * b_ + 0.25 * c_, 0, 255).astype(np.uint8))
        return None

    def source(f):
        sf_ = soft(f)
        if sf_ is not None:
            return sf_
        for c in DISSOLVES:
            dl = DLEN
            if isinstance(c, (list, tuple)):            # [cut frame, own length]
                c, dl = c
            h = dl // 2
            if c - h <= f < c + h:
                wgt = (f - (c - h) + 0.5) / dl
                A = raw(min(f, c - 1)); B = raw(max(f, c))
                return Image.blend(A, B, wgt)
        return raw(f)

    last_im = None
    for f in range(1, last + 1):
        im = source(f)
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        if GRADE is not None:
            a = np.asarray(im)[:, :, ::-1]
            gp = GRADE
            for gr in C.get("grade_ranges", []):         # e.g. night shots: {"from": 1, "to": 266, "gamma": 1.45, "gain": 1.35}
                if gr["from"] <= f <= gr["to"]:
                    gp = dict(GRADE, **{k: v for k, v in gr.items() if k not in ("from", "to")})
            im = Image.fromarray(np.ascontiguousarray(GR.grade(a, gp)[:, :, ::-1]))
        gl = gust_layer(f)
        if gl is not None:
            x = np.asarray(im).astype(np.float32)
            col = np.array([196, 210, 230], np.float32)
            x = x * (1 - gl[..., None]) + col * gl[..., None]
            im = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
        im = im.convert("RGBA")
        last_im = im.copy()
        im = draw_label(im, f)
        t = caption_at(f - 1)
        if t:
            im = draw_caption(im, t)
        yield im
    n_card = TOTAL - LAST_RENDER
    XF = C.get("card_crossfade", 0)
    for k in range(n_card):
        im = end_card(k, n_card)
        if k < XF and last_im is not None:
            im = Image.blend(last_im.convert("RGBA"), im, (k + 1) / (XF + 1))
        t = caption_at(LAST_RENDER + k)                  # a narrated tag over the card is captioned too
        if t:
            im = draw_caption(im, t, CARD_CAP_Y)
        yield im


def encode(out, upto=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
           "-i", P(C["mix"]), "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k"]
    cmd += ["-shortest"] if upto else ["-t", "%.3f" % (TOTAL / FPS)]
    cmd += [out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    k = 0
    for im in frames(upto):
        p.stdin.write(im.convert("RGB").tobytes())
        k += 1
    p.stdin.close()
    p.wait()
    if p.returncode:
        raise SystemExit("ffmpeg failed")
    print("wrote", out, k, "frames")
    return out


if "--card-only" in ARGS:
    d = P("endcard/frames")
    os.makedirs(d, exist_ok=True)
    n_card = TOTAL - LAST_RENDER
    for k in (0, 15, 30, 45, n_card - 1):
        im = end_card(k, n_card)
        t = caption_at(LAST_RENDER + k)
        (draw_caption(im, t, CARD_CAP_Y) if t else im).convert("RGB").save(os.path.join(d, "card_%02d.jpg" % k), quality=90)
    print("card frames in", d, "| captions:", len(CAPS))
elif "--upto" in ARGS:
    encode(P(C.get("check", "final_check.mp4")), upto=int(ARGS[ARGS.index("--upto") + 1]))
else:
    master = encode(P(C["out"]))
    share = P(C["share"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", master, "-vf", "scale=720:1280", "-c:v", "libx264", "-b:v", "2800k",
                    "-maxrate", "3200k", "-bufsize", "6000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags",
                    "+faststart", share], check=True)
    print("wrote", share)
