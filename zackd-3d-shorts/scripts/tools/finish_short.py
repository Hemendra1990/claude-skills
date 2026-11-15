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


def draw_caption(im, text):
    d = ImageDraw.Draw(im)
    stroke = round(0.015 * W)
    bbox = d.textbbox((0, 0), text, font=FONT_CAP, stroke_width=stroke)
    tw = bbox[2] - bbox[0]
    x, y = (W - tw) // 2 - bbox[0], round(CAP_Y * H) - bbox[1]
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
        d.rounded_rectangle([60, ty, W - 60, ty + hgt], radius=14, fill=(246, 241, 228))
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
    for f in range(1, last + 1):
        im = Image.open(frame_path(f)).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        if GRADE is not None:
            a = np.asarray(im)[:, :, ::-1]
            im = Image.fromarray(np.ascontiguousarray(GR.grade(a, GRADE)[:, :, ::-1]))
        im = im.convert("RGBA")
        t = caption_at(f - 1)
        if t:
            im = draw_caption(im, t)
        yield im
    n_card = TOTAL - LAST_RENDER
    for k in range(n_card):
        im = end_card(k, n_card)
        t = caption_at(LAST_RENDER + k)                  # a narrated tag over the card is captioned too
        if t:
            im = draw_caption(im, t)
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
        (draw_caption(im, t) if t else im).convert("RGB").save(os.path.join(d, "card_%02d.jpg" % k), quality=90)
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
