#!/usr/bin/env python3
"""Render edl.json to picture: Ken Burns stills (cover or contain-on-blur), document inserts, Blender PNG sequences,
video clips, act/date/title cards, animated maps, dissolves and dips, supers / citations / RECONSTRUCTION tags / quote
text, per-source grade, vignette and grain. One chunk per act (resumable by content hash), then concat + optional mux.

usage:
  doc_compose.py edl.json OUT.mp4 [--audio mix.wav] [--scale 0.5] [--jobs 3] [--acts 1,2] [--crf 16] [--quote-lower-cg]
  doc_compose.py edl.json --still 63.5 [--still 120] -o stills_dir        # check frames as PNG
  doc_compose.py edl.json --contact sheet.jpg [--every 4]                   # contact sheet of shot middles
"""
import argparse, glob, json, math, os, subprocess, sys, shutil
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doclib as L
import mapkit

E = None; W = H = FPS = None; SC = 1.0; CACHE = None
_img_cache = {}; _shot_obj = {}; _font_cache = {}; _ov_cache = {}


# ---------------------------------------------------------------- helpers
def font(path, size, var=None):
    k = (path, size, var)
    if k not in _font_cache:
        f = ImageFont.truetype(path, size)
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _font_cache[k] = f
    return _font_cache[k]


def imread(p):
    if p not in _img_cache:
        im = cv2.imread(p, cv2.IMREAD_COLOR)
        if im is None: raise SystemExit(f"cannot read {p}")
        if len(_img_cache) > 24: _img_cache.pop(next(iter(_img_cache)))
        _img_cache[p] = im
    return _img_cache[p]


def cover(im, w, h):
    ih, iw = im.shape[:2]; s = max(w / iw, h / ih)
    r = cv2.resize(im, (max(w, int(round(iw * s))), max(h, int(round(ih * s)))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y = (r.shape[0] - h) // 2; x = (r.shape[1] - w) // 2
    return r[y:y + h, x:x + w]


def contain_canvas(im, w, h, paper=False):
    """painting/document on a blurred, darkened copy of itself (or on paper) at 2x output size"""
    cw, ch = w * 2, h * 2
    if paper:
        rng = np.random.default_rng(3)
        n = cv2.GaussianBlur(rng.standard_normal((ch // 8, cw // 8)).astype(np.float32), (0, 0), 2)
        n = cv2.resize(n, (cw, ch))
        bg = np.clip(np.array([150, 170, 190], np.float32)[None, None, :] * 0.42 + n[..., None] * 6, 0, 255).astype(np.uint8)
    else:
        bg = cover(im, cw // 4, ch // 4); bg = cv2.GaussianBlur(bg, (0, 0), 9)
        bg = cv2.resize(bg, (cw, ch)); bg = (bg.astype(np.float32) * 0.38).astype(np.uint8)
    ih, iw = im.shape[:2]; s = min(cw * 0.86 / iw, ch * 0.88 / ih)
    r = cv2.resize(im, (int(iw * s), int(ih * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y = (ch - r.shape[0]) // 2; x = (cw - r.shape[1]) // 2
    sh = np.zeros((ch, cw), np.float32); sh[y + 18:y + r.shape[0] + 18, x + 18:x + r.shape[1] + 18] = 1
    sh = cv2.GaussianBlur(sh, (0, 0), 22)[..., None]
    bg = (bg.astype(np.float32) * (1 - 0.65 * sh)).astype(np.uint8)
    bg[y:y + r.shape[0], x:x + r.shape[1]] = r
    return bg


def move_params(sh):
    """-> (from, to) as [cx, cy, z]; cx, cy normalised image centre, z >= 1 zoom on the cover window"""
    mv = sh.get("move", "push")
    if isinstance(mv, dict): return mv["from"], mv["to"]
    # move size scales with the shot (user 2026-11-25: a 10 s picture with a 15 % push read as a frozen screen)
    amt = sh.get("amt", max(0.15, 0.035 * (sh.get("t1", 0) - sh.get("t0", 0)))); fx, fy = sh.get("focus", [0.5, 0.5])
    z = 1 + amt
    if mv == "push": return [0.5, 0.5, 1.0], [fx, fy, z]
    if mv == "pull": return [fx, fy, z], [0.5, 0.5, 1.0]
    if mv == "pan_r": return [0.0, fy, z], [1.0, fy, z]
    if mv == "pan_l": return [1.0, fy, z], [0.0, fy, z]
    if mv == "tilt_d": return [fx, 0.0, z], [fx, 1.0, z]
    if mv == "tilt_u": return [fx, 1.0, z], [fx, 0.0, z]
    if mv == "hold": return [fx, fy, 1.0 + amt * 0.25], [fx, fy, 1.0 + amt * 0.25 + 0.03]
    if mv == "none": return [0.5, 0.5, 1.0], [0.5, 0.5, 1.0]
    raise SystemExit(f"unknown move {mv}")


def kb(src, p, w, h):
    """crop window (cover, zoom z, centre cx,cy clamped inside) -> w x h"""
    ih, iw = src.shape[:2]; A = w / h
    if iw / ih > A: wh = ih; ww = ih * A
    else: ww = iw; wh = iw / A
    cx, cy, z = p; z = max(1.0, z); vw, vh = ww / z, wh / z
    x0 = min(max(cx * iw - vw / 2, 0), iw - vw); y0 = min(max(cy * ih - vh / 2, 0), ih - vh)
    s = w / vw
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def prep_still(sh, paper=False):
    key = ("still", sh["src"], sh.get("fit"), paper, W)
    if key in _img_cache: return _img_cache[key]
    im = imread(sh["src"])
    if sh.get("crop"):  # [x0,y0,x1,y1] normalised pre-crop of the source (e.g. one figure of a big painting)
        x0, y0, x1, y1 = sh["crop"]; ih, iw = im.shape[:2]; im = im[int(y0 * ih):int(y1 * ih), int(x0 * iw):int(x1 * iw)]
    if sh.get("fit") == "contain" or paper: im = contain_canvas(im, W, H, paper)
    # keep the cover window at <= 1.6x output (quality + speed)
    ih, iw = im.shape[:2]; A = W / H; wh = ih if iw / ih > A else iw / A
    k = min(1.0, (H * 1.6) / wh)
    if k < 1: im = cv2.resize(im, (int(iw * k), int(ih * k)), interpolation=cv2.INTER_AREA)
    _img_cache[key] = im
    return im


def seq_frames(sh):
    key = ("seq", sh["src"])
    if key not in _img_cache:
        src = sh["src"]
        if sh.get("kind") == "video":
            d = os.path.join(CACHE, "vid_" + L.h([src, os.path.getmtime(src), FPS, sh.get("in_s", 0)]))
            if not os.path.exists(os.path.join(d, "done")):
                os.makedirs(d, exist_ok=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(sh.get("in_s", 0)), "-i", src, "-t", str(sh["t1"] - sh["t0"] + 3),
                                "-vf", f"fps={FPS}", "-q:v", "2", os.path.join(d, "f_%05d.jpg")], check=True)
                open(os.path.join(d, "done"), "w").close()
            fr = sorted(glob.glob(os.path.join(d, "f_*.jpg")))
        else:
            fr = sorted(glob.glob(os.path.join(src, "*.png")) + glob.glob(os.path.join(src, "*.jpg"))) if os.path.isdir(src) else sorted(glob.glob(src))
        if not fr: raise SystemExit(f"no frames in {src}")
        _img_cache[key] = fr
    return _img_cache[key]


def text_layer(lines, w, h):
    """lines: [(text, fontpath, size, var, rgba, y, tracking)] -> RGBA np array"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for text, fp, size, var, col, y, tr in lines:
        f = font(fp, int(size * SC), var)
        while size > 20 and (sum(d.textlength(c, font=f) for c in text) + (tr or 0) * SC * max(0, len(text) - 1)) > w * 0.86:
            size *= 0.94; f = font(fp, int(size * SC), var)   # auto-fit long titles
        if tr:
            tw = sum(d.textlength(c, font=f) for c in text) + tr * SC * (len(text) - 1); x = (w - tw) / 2
            for c in text:
                d.text((x, y * SC), c, font=f, fill=col); x += d.textlength(c, font=f) + tr * SC
        else:
            tw = d.textlength(text, font=f); d.text(((w - tw) / 2, y * SC), text, font=f, fill=col)
    return np.asarray(im)


def card_frame(sh, u, dur):
    st = sh.get("style", "act")
    key = ("card", st, sh.get("text"), sh.get("sub"), W)
    if key not in _ov_cache:
        rng = np.random.default_rng(11)
        n = cv2.resize(cv2.GaussianBlur(rng.standard_normal((H // 6, W // 6)).astype(np.float32), (0, 0), 3), (W, H))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        v = 1 - 0.75 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
        base = np.clip(np.array([14, 20, 28], np.float32)[None, None] * np.clip(v, 0.25, 1)[..., None] * 1.4 + n[..., None] * 2.5, 0, 255)
        gold = (214, 178, 106, 255); white = (246, 240, 228, 255)
        if st == "act":
            lines = [(sh.get("sub", ""), L.FONT_TITLE, 34, "Regular", gold, 410, 14),
                     (sh.get("text", ""), L.FONT_TITLE, 96, "Bold", white, 470, 6)]
        elif st == "date":
            lines = [(sh.get("text", ""), L.FONT_TITLE, 150, "Bold", white, 380, 10),
                     (sh.get("sub", ""), L.FONT_TITLE, 38, "Regular", gold, 590, 12)]
        else:  # title
            lines = [(sh.get("text", ""), L.FONT_TITLE, 84, "Bold", white, 430, 4),
                     (sh.get("sub", ""), L.FONT_BODY, 40, "Italic", gold, 560, 2)]
        tl = text_layer(lines, W, H)
        # thin gold rules
        rl = np.zeros((H, W, 4), np.uint8)
        if st == "act":
            y = int(400 * SC); cv2.line(rl, (int(W * 0.42), y), (int(W * 0.58), y), gold, max(1, int(2 * SC)), cv2.LINE_AA)
            y = int(600 * SC); cv2.line(rl, (int(W * 0.40), y), (int(W * 0.60), y), gold, max(1, int(2 * SC)), cv2.LINE_AA)
        _ov_cache[key] = (base[..., ::-1].copy(), tl, rl)
    base, tl, rl = _ov_cache[key]
    t = u * dur
    a = min(1.0, max(0.0, (t - 0.25) / 0.9)) * min(1.0, max(0.0, (dur - t) / 0.5))
    z = 1.0 + 0.035 * u
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
    tl2 = cv2.warpAffine(tl, M, (W, H), flags=cv2.INTER_LINEAR)
    out = base.copy()
    for lay in (rl, tl2):
        al = lay[..., 3:4].astype(np.float32) / 255 * a
        out = out * (1 - al) + lay[..., 2::-1].astype(np.float32) * al
    return out


def grade(fr, look):
    if look == "archive":     # warm, slightly desaturated, soft contrast
        g = cv2.cvtColor(fr.astype(np.float32) / 255, cv2.COLOR_BGR2GRAY)[..., None]
        f = fr.astype(np.float32) / 255; f = g + (f - g) * 0.82
        f = f * np.array([0.93, 0.99, 1.06], np.float32)
        f = 0.03 + f * 0.95
        return np.clip(f * 255, 0, 255)
    if look == "cg":          # documentary grade: kill purple skies, desaturate, warm highs, darker mids, light haze + bloom
        f = fr.astype(np.float32) / 255
        # 1. kill purple/magenta skies (hue 230-330 deg, float HSV) hard; everything else to 0.62 saturation
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)          # H 0-360 for float
        h = hsv[..., 0]
        purple = np.clip(1.4 - np.abs(h - 280) / 50, 0, 1)   # 230-330 deg
        orange = np.clip(1 - np.abs(h - 22) / 18, 0, 1)    # tame toy-orange roofs
        hsv[..., 1] *= 0.8 * (1 - 0.85 * purple) * (1 - 0.25 * orange)
        f = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        # 2. warm split tone: amber highs, slightly cool-green shadows
        lum = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[..., None]
        f = f + lum * np.array([-0.035, 0.0, 0.03], np.float32) + (1 - lum) * np.array([0.0, 0.006, -0.006], np.float32)
        # 3. filmic curve: crush blacks a touch, roll off highs
        f = np.clip((f - 0.03) / 0.97, 0, 1)
        f = f * f * (3 - 2 * f) * 0.4 + f * 0.6
        f = f ** 0.95 * 0.98                                # user 2026-11-23: never too dark; slight lift
        # 4. haze veil (luminance-weighted toward top of frame) + soft highlight bloom
        H, W = f.shape[:2]
        ramp = np.linspace(1.0, 0.35, H, dtype=np.float32)[:, None, None]
        f = f * (1 - 0.06 * ramp) + np.array([0.62, 0.70, 0.76], np.float32) * 0.06 * ramp
        hi = np.clip(f - 0.82, 0, 1)
        f = f + cv2.GaussianBlur(hi, (0, 0), W / 90) * 0.25
        return np.clip(f * 255, 0, 255)
    return fr.astype(np.float32)


def placeholder(sh, u):
    key = ("ph", sh.get("src"), sh.get("desc"), W)
    if key not in _ov_cache:
        im = Image.new("RGB", (W, H), (40, 44, 52)); d = ImageDraw.Draw(im)
        f = font(L.FONT_TITLE, int(44 * SC), "Bold"); f2 = font(L.FONT_BODY, int(34 * SC))
        t1 = ("CG: " if sh.get("kind") in ("seq", "video") else "IMAGE: ") + os.path.basename(str(sh.get("src", "")))
        d.text((80 * SC, H / 2 - 80 * SC), t1, font=f, fill=(230, 200, 120))
        desc, line, y = sh.get("desc", "").split(), "", H / 2
        for w_ in desc:
            if d.textlength(line + " " + w_, font=f2) > W - 160 * SC: d.text((80 * SC, y), line, font=f2, fill=(220, 220, 220)); y += 46 * SC; line = w_
            else: line = (line + " " + w_).strip()
        d.text((80 * SC, y), line, font=f2, fill=(220, 220, 220))
        _ov_cache[key] = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR).astype(np.float32)
    base = _ov_cache[key]; z = 1 + 0.06 * u
    return cv2.warpAffine(base, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H))


def render_shot(sh, t):
    ws, we = sh["_ws"], sh["_we"]; u = (t - ws) / max(1e-6, we - ws)
    k = sh.get("kind", "still")
    if k in ("still", "doc", "seq", "video") and not (sh.get("src") and (os.path.exists(sh["src"]) or (k == "seq" and glob.glob(sh["src"])))):
        return placeholder(sh, u)
    if k in ("still", "doc"):
        src = prep_still(sh, paper=(k == "doc" and sh.get("paper", True)))
        a, b = move_params(sh)
        e = L.ease(u, sh.get("ease", "io"))
        fr = kb(src, [L.lerp(a[i], b[i], e) for i in range(3)], W, H)
        if sh.get("layers"):  # 2.5D parallax: RGBA layers above, each moving p x the base zoom change
            for lay in sh["layers"]:
                li = cv2.imread(lay["src"], cv2.IMREAD_UNCHANGED)
                p = lay.get("p", 1.4)
                zz = 1 + (L.lerp(a[2], b[2], e) - 1) * p
                cx = 0.5 + (L.lerp(a[0], b[0], e) - 0.5) * p; cy = 0.5 + (L.lerp(a[1], b[1], e) - 0.5) * p
                lr = kb(li, [cx, cy, zz], W, H); al = lr[..., 3:4].astype(np.float32) / 255
                fr = (fr * (1 - al) + lr[..., :3] * al).astype(np.uint8)
        return grade(fr, sh.get("look", "archive"))
    if k in ("seq", "video"):
        fr_list = seq_frames(sh)
        sfps = sh.get("seq_fps", FPS)
        i = sh.get("in", 0) + int(round((t - sh["t0"]) * sfps * sh.get("speed", 1.0)))
        i = min(max(i, 0), len(fr_list) - 1)
        im = imread(fr_list[i])
        if "move" in sh:
            a, b = move_params(sh); e = L.ease(u)
            fr = kb(im, [L.lerp(a[j], b[j], e) for j in range(3)], W, H)
        else:
            fr = cover(im, W, H)
        return grade(fr, sh.get("look", "cg"))
    if k == "map":
        oid = id(sh)
        if oid not in _shot_obj: _shot_obj[oid] = mapkit.MapShot(sh, W, H, CACHE)
        return grade(_shot_obj[oid].frame(u), sh.get("look", "none"))
    if k == "card":
        return card_frame(sh, (t - sh["t0"]) / max(1e-6, sh["t1"] - sh["t0"]), sh["t1"] - sh["t0"])
    if k == "black":
        return np.zeros((H, W, 3), np.float32)
    raise SystemExit(f"unknown shot kind {k}")


# ---------------------------------------------------------------- overlays
def overlay_img(ov, lower=False):
    key = ("ov", ov["kind"], ov["text"], W, lower)
    if key in _ov_cache: return _ov_cache[key]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = SC
    kind = ov["kind"]
    if kind == "super":
        f = font(L.FONT_TITLE, int(40 * s), "Bold"); x = 110 * s; y = H - 210 * s
        tw = d.textlength(ov["text"], font=f)
        d.rounded_rectangle([x - 22 * s, y - 36 * s, x + tw + 26 * s, y + 60 * s], radius=int(6 * s), fill=(0, 0, 0, 115))  # legible on light pictures
        d.rectangle([x - 4 * s, y - 22 * s, x + 70 * s, y - 19 * s], fill=(214, 178, 106, 255))
        for o in range(1, 4): d.text((x + o * s, y + o * s), ov["text"], font=f, fill=(0, 0, 0, 90))
        d.text((x, y), ov["text"], font=f, fill=(246, 240, 228, 255))
    elif kind == "cite":
        f = font(L.FONT_ITALIC, int(30 * s), "Italic"); txt = ov["text"]
        tw = d.textlength(txt, font=f); x = W - tw - 90 * s; y = H - 120 * s
        d.rectangle([x - 18 * s, y - 8 * s, x + tw + 18 * s, y + 44 * s], fill=(0, 0, 0, 120))
        d.text((x, y), txt, font=f, fill=(236, 226, 200, 240))
    elif kind == "tag":
        f = font(L.FONT_TITLE, int(22 * s), "Regular"); txt = " ".join(ov["text"].upper())
        tw = d.textlength(txt, font=f); x = W - tw - 70 * s; y = 56 * s
        d.text((x + 2, y + 2), txt, font=f, fill=(0, 0, 0, 120)); d.text((x, y), txt, font=f, fill=(240, 232, 214, 200))
    elif kind == "quote":
        f = font(L.FONT_ITALIC, int(50 * s), "Italic"); maxw = W * 0.66
        words, lines, cur = ov["text"].split(), [], ""
        for w_ in words:
            tst = (cur + " " + w_).strip()
            if d.textlength(tst, font=f) > maxw and cur: lines.append(cur); cur = w_
            else: cur = tst
        lines.append(cur)
        lh = 66 * s; y0 = H / 2 - len(lines) * lh / 2
        if lower: y0 = H - 125 * s - len(lines) * lh  # --quote-lower-cg: lower third, clear of faces on CG shots
        d.rectangle([0, y0 - 50 * s, W, y0 + len(lines) * lh + 40 * s], fill=(0, 0, 0, 140))
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f); d.text(((W - tw) / 2, y0 + i * lh), ln, font=f, fill=(246, 236, 210, 255))
    arr = np.asarray(im).astype(np.float32)
    _ov_cache[key] = arr
    return arr


QUOTE_LOWER_CG = os.environ.get("DOC_QUOTE_LOWER_CG") == "1"  # opt-in: --quote-lower-cg


def _kind_at(t):
    for sh in E["shots"]:
        if sh["t0"] <= t < sh["t1"]: return sh.get("kind")
    return None


def apply_overlays(fr, t):
    for ov in E["overlays"]:
        if ov["t0"] <= t < ov["t1"]:
            a = min(1.0, (t - ov["t0"]) / 0.45, (ov["t1"] - t) / 0.45)
            lay = overlay_img(ov, QUOTE_LOWER_CG and ov["kind"] == "quote" and _kind_at(t) in ("seq", "video", "still")); al = lay[..., 3:4] / 255 * a
            fr = fr * (1 - al) + lay[..., 2::-1] * al
    return fr


# ---------------------------------------------------------------- frame assembly
FIN = {}


def finish(fr, fi):
    if "vig" not in FIN:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        FIN["vig"] = (1 - 0.22 * np.clip(r - 0.25, 0, 1.5))[..., None].astype(np.float32)
        rng = np.random.default_rng(5)
        FIN["grain"] = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 4.0 for _ in range(4)]
    fr = fr * FIN["vig"] + FIN["grain"][fi % 4]
    return np.clip(fr, 0, 255).astype(np.uint8)


def prepare():
    for s in E["shots"]:
        tin, tout = s["tin"], s["tout"]
        s["_ws"] = s["t0"] - (tin["d"] / 2 if tin["kind"] == "dissolve" else 0)
        s["_we"] = s["t1"] + (tout["d"] / 2 if tout["kind"] == "dissolve" else 0)


def frame_at(t, fi):
    fr = np.zeros((H, W, 3), np.float32)
    for s in E["shots"]:
        if not (s["_ws"] <= t < s["_we"]): continue
        img = render_shot(s, t)
        tin, tout = s["tin"], s["tout"]
        bright = 1.0
        if tin["kind"] == "dip" and tin["d"] > 0: bright *= min(1.0, (t - s["t0"]) / (tin["d"] / 2))
        if tout["kind"] == "dip" and tout["d"] > 0: bright *= min(1.0, (s["t1"] - t) / (tout["d"] / 2))
        img = img * max(0.0, bright)
        a = 1.0
        if tin["kind"] == "dissolve" and tin["d"] > 0: a = min(1.0, (t - s["_ws"]) / tin["d"])
        fr = fr * (1 - a) + img * a
    fr = apply_overlays(fr, t)
    return finish(fr, fi)


def render_range(args):
    f0, f1, out, crf = args
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", out + ".part.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(frame_at(fi / FPS, fi).tobytes())
    p.stdin.close(); p.wait()
    os.replace(out + ".part.mp4", out)
    return out


def init(edl, scale):
    global E, W, H, FPS, SC, CACHE
    E = json.load(open(edl)); FPS = E["fps"]; SC = scale
    W = int(E["w"] * scale) // 2 * 2; H = int(E["h"] * scale) // 2 * 2
    CACHE = os.path.join(os.path.dirname(os.path.abspath(edl)), "cache"); os.makedirs(CACHE, exist_ok=True)
    prepare()


def _worker_init(edl, scale): init(edl, scale)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("out", nargs="?")
    ap.add_argument("--audio"); ap.add_argument("--scale", type=float, default=1.0); ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--acts", default=""); ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--still", type=float, action="append"); ap.add_argument("-o", default="stills")
    ap.add_argument("--contact"); ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--quote-lower-cg", action="store_true", help="quote overlays over CG and still-picture shots (seq, video, still) go to the lower third (default: centred)")
    a = ap.parse_args()
    if a.quote_lower_cg: os.environ["DOC_QUOTE_LOWER_CG"] = "1"; globals()["QUOTE_LOWER_CG"] = True
    init(a.edl, a.scale)
    if a.still:
        os.makedirs(a.o, exist_ok=True)
        for t in a.still:
            p = os.path.join(a.o, f"t{t:07.2f}.png"); cv2.imwrite(p, frame_at(t, int(t * FPS))); print(p)
        return
    if a.contact:
        ts = [(s["t0"] + s["t1"]) / 2 for s in E["shots"]][::a.every]
        th = [cv2.resize(frame_at(t, int(t * FPS)), (384, 216), interpolation=cv2.INTER_AREA) for t in ts]
        for im, t in zip(th, ts): cv2.putText(im, f"{int(t // 60)}:{t % 60:04.1f}", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
        cols = 6; rows = math.ceil(len(th) / cols)
        sheet = np.zeros((rows * 216, cols * 384, 3), np.uint8)
        for i, im in enumerate(th): sheet[(i // cols) * 216:(i // cols + 1) * 216, (i % cols) * 384:(i % cols + 1) * 384] = im
        cv2.imwrite(a.contact, sheet, [cv2.IMWRITE_JPEG_QUALITY, 85]); print(a.contact, len(th), "shots"); return
    out_dir = os.path.join(os.path.dirname(os.path.abspath(a.out)), "chunks_" + os.path.splitext(os.path.basename(a.out))[0])
    os.makedirs(out_dir, exist_ok=True)
    acts = set(a.acts.split(",")) if a.acts else None
    jobs = []
    for act in E["acts"]:
        f0, f1 = int(round(act["t0"] * FPS)), int(round(act["t1"] * FPS))
        sl = {"shots": [s for s in E["shots"] if s["_we"] > act["t0"] and s["_ws"] < act["t1"]],
              "ov": [o for o in E["overlays"] if o["t1"] > act["t0"] and o["t0"] < act["t1"]], "f": [f0, f1], "scale": a.scale, "crf": a.crf}
        files = []
        for s in sl["shots"]:
            if s.get("src") and os.path.exists(s["src"]): files.append([s["src"], os.path.getmtime(s["src"])])
        key = L.h([sl, files, open(__file__).read()[-4000:]])
        out = os.path.join(out_dir, f"act_{act['id']}_{key}.mp4")
        act["_chunk"] = out
        if acts and str(act["id"]) not in acts: continue
        if not os.path.exists(out): jobs.append((f0, f1, out, a.crf))
    print(f"{len(jobs)} chunk(s) to render at {W}x{H}, {sum(j[1] - j[0] for j in jobs)} frames")
    if jobs:
        jobs.sort(key=lambda j: -(j[1] - j[0]))
        with Pool(min(a.jobs, len(jobs)), initializer=_worker_init, initargs=(a.edl, a.scale)) as pool:
            for o in pool.imap_unordered(render_range, jobs): print("done", os.path.basename(o), flush=True)
    if acts: return
    lst = os.path.join(out_dir, "list.txt")
    open(lst, "w").write("".join(f"file '{act['_chunk']}'\n" for act in E["acts"]))
    tmp = a.out + ".video.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", tmp], check=True)
    if a.audio:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", a.out], check=True)
        os.remove(tmp)
    else:
        os.replace(tmp, a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
