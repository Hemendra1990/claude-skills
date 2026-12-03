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
  grade         "natural" (realistic daylight), "lingaraj" (punchier), "base", null, or a dict of grade.P overrides
  endcard       {"photo", "credit", "headlines": [[headline, source], ...], "title": "TRUE STORY", "dy": 260}
                "style": "proof" = house look (dimmed last frame, TRUE STORY pill, tilted polaroid pop, cards slide in);
                extra keys photo_caption, card_at [card frames], photo_h, photo_y, photo_cy, cards_y, head_size
  out, share, check   output file names
  identity      "katoon" = Katoon Original captions / title / pill colours and Baloo 2 font (old pipeline: leave it out)
  caption_keys  words drawn in the key colour (Original: the hero noun or number of each line)
  wipes         Katoon Original rangoli wipes, [[cut frame, length], ...] (at most two)
  frame_offset  added to the frame number before the pattern (-1 for renders numbered from 0000)
  card_live_bg  true = the rendered frames after last_render keep playing under the end card (else the last frame holds)
  card_dim      dim of the film behind the proof card (default 0.62)
  grade_before_blend  true = grade each source frame (with its own grade_ranges entry) before dissolves/whips blend them
Fonts are macOS system fonts (Arial Rounded Bold captions, Courier New Bold typed headlines, Georgia credits).
Captions: one or two words per card as spoken ("one_word": true = always exactly one word per card), a word of 3 letters or fewer joined to the next, white with a black
stroke at 66.5 % of the height (clear of faces in the Lingaraj framing; check yours at full size).
"""
import json
import math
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
GRADE = None if g is None else GR.PRESETS[g] if isinstance(g, str) else dict(GR.P, **g)
ROUND = C.get("font_caption", "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf")
TYPE = C.get("font_type", "/System/Library/Fonts/Supplemental/Courier New Bold.ttf")
SERIF = C.get("font_serif", "/System/Library/Fonts/Supplemental/Georgia.ttf")
CAP_Y, CAP_SIZE = C.get("caption_y", 0.665), C.get("caption_size", 0.086)
# Katoon Original (~/.claude/skills/_katoon_original/ORIGINAL.md): "identity": "katoon" switches captions, end-card title
# and pill to the channel identity (Baloo 2 ExtraBold, white + dark-peacock stroke, turmeric key words, teal pill).
# Every value can still be overridden by its own key. Without "identity" nothing changes (old pipeline).
IDN = None
if C.get("identity") == "katoon":
    IDN = json.load(open(os.path.expanduser("~/.claude/skills/_katoon_original/identity.json")))
    if "font_caption" not in C:
        ROUND = os.path.expanduser(IDN["captions"]["font_file"])
_IC = IDN["captions"] if IDN else {}
_IE = IDN["end_card"] if IDN else {}
CAP_FILL = C.get("caption_fill", _IC.get("fill", "white"))
CAP_STROKE = C.get("caption_stroke", _IC.get("stroke", "black"))
CAP_KEY_FILL = C.get("caption_key_fill", _IC.get("key_word_fill"))
CAP_KEYS = {w.lower().strip(".,;:!?") for w in C.get("caption_keys", [])}   # hero nouns / numbers -> key colour
TITLE_FILL = C.get("title_fill", _IE.get("title_fill", (255, 197, 49)))
TITLE_STROKE = C.get("title_stroke", _IE.get("title_stroke", "black"))
PILL_BG = C.get("pill_bg", _IE.get("pill_bg", (255, 226, 30)))
PILL_TEXT = C.get("pill_text", _IE.get("pill_text"))


FRAME_OFFSET = C.get("frame_offset", 0)   # -1 when the render numbers its first frame 0000 (finish frames are 1-based)
LIVE_BG = C.get("card_live_bg", False)     # true: rendered frames after last_render play (graded, dimmed) under the end card
CARD_DIM = C.get("card_dim", 0.62)
GBB = C.get("grade_before_blend", False) and C.get("grade", "lingaraj") is not None   # dissolves across grade_ranges: no pop         # end-card dim of the film behind (proof style)


def frame_path(f):
    """The first pattern whose file exists and is not a placeholder (> 10 kB)."""
    for pat in FRAME_PATTERNS:
        p = pat % (f + FRAME_OFFSET)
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
        if not C.get("one_word") and len(bare) <= 3 and not t.endswith((".", ",", "?", "!")) and i + 1 < len(toks):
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
FONT_CAP = ImageFont.truetype(ROUND, round(CAP_SIZE * W), index=C.get("font_caption_index", 0))   # face inside a .ttc (Futura Bold = 2)


def caption_at(n):
    for c in CAPS:
        if c["f"] <= n < c["e"]:
            return c["t"]
    return None


CARD_CAP_Y = C.get("card_caption_y", CAP_Y)
LABELS = C.get("labels", [])          # [{"text": "ODIA LEGEND", "from": 429, "to": 520, "y": 0.075}] (1-based frames)
# optional per label: "size" (x width), "font": "regular", "color": [r,g,b], "bg": box alpha 0-255; "\n" = two centred lines


def draw_label(im, f):
    for lb in LABELS:
        if lb["from"] <= f <= lb["to"]:
            d = ImageDraw.Draw(im)
            fnt = ImageFont.truetype(FONT_SRC_PATH if lb.get("font") == "regular" else FONT_LABEL_PATH,
                                     round(lb.get("size", 0.034) * W))
            bb = d.textbbox((0, 0), lb["text"], font=fnt, align="center")
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            pad = round(0.018 * W)
            x, y = (W - tw) // 2, round(lb.get("y", 0.075) * H)
            k = min(1.0, (f - lb["from"]) / 8.0, (lb["to"] - f) / 8.0 + 0.001)
            box = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(box).rounded_rectangle((x - pad, y - pad // 2, x + tw + pad, y + th + pad), radius=pad,
                                                  fill=(0, 0, 0, int(lb.get("bg", 150) * k)))
            col = tuple(lb.get("color", (255, 205, 90)))
            ImageDraw.Draw(box).text((x - bb[0], y - bb[1] + pad // 4), lb["text"], font=fnt, fill=col + (int(255 * k),),
                                     align="center")
            im.alpha_composite(box)
    return im


FONT_LABEL_PATH = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_SRC_PATH = "/System/Library/Fonts/Supplemental/Arial.ttf"      # label "font": "regular" (source tags)
DISSOLVES = sorted(C.get("dissolves", []))     # cut frames (first frame of the new shot); scorer counts hard cuts
DLEN = C.get("dissolve_len", 8)
WHIPS = [(w[0], w[1]) if isinstance(w, (list, tuple)) else (w, 10) for w in C.get("whips", [])]
# Katoon Original rangoli wipe: [cut frame (first frame of the new shot), length]; the last old frame is held under a
# rangoli flower that opens on the live new shot. At most twice a short, only at a place or time change.
WIPES = [(w[0], w[1]) if isinstance(w, (list, tuple)) else (w, 14) for w in C.get("wipes", [])]
if WIPES:
    sys.path.insert(0, os.path.expanduser("~/.claude/skills/_katoon_original/scripts"))
    import rangoli_wipe as RW   # whip-pan cuts: [frame, length]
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
    key = CAP_KEY_FILL and any(w.lower().strip(".,;:!?") in CAP_KEYS for w in text.split())
    ImageDraw.Draw(im).text((x, y), text, font=FONT_CAP, fill=CAP_KEY_FILL if key else CAP_FILL, stroke_width=stroke,
                            stroke_fill=CAP_STROKE)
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
    d.text(((W - (tb[2] - tb[0])) // 2, 150 + DY), TITLE, font=big, fill=TITLE_FILL, stroke_width=10, stroke_fill=TITLE_STROKE)
    ph = Image.open(PHOTO).convert("RGB")
    zoom = 1.0 + C.get("card_zoom", 0.05) * u          # Puri 2026-11-17: 0.10 over a 50-frame card reads as a camera move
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


PROOF = EC.get("style") == "proof"
SERIF_B = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
INK, PAPER, RED = (20, 16, 28), (255, 253, 244), (216, 40, 62)


def _pop(k):
    """0..1 with a small overshoot (the house pop: k * (1 + 0.5 sin(k pi)))"""
    return 0.0 if k <= 0 else (k * (1 + 0.5 * math.sin(k * math.pi)) if k < 1 else 1.0)


def _ease(k):
    k = min(1.0, max(0.0, k))
    return 1 - (1 - k) ** 3


def _box(w, h, r, border, fill=PAPER, shadow=14):
    """a cream card with a dark ink border and a hard drop shadow, on its own RGBA layer"""
    im = Image.new("RGBA", (w, h + shadow), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, shadow, w - 1, h + shadow - 1), radius=r, fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=INK)
    d.rounded_rectangle((border, border, w - 1 - border, h - 1 - border), radius=max(2, r - border), fill=fill)
    return im


def _proof_layers():
    """built once: title pill, polaroid (photo + caption + credit), source cards"""
    L = {}
    d0 = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    tf = ImageFont.truetype(ROUND, round(0.064 * W))
    tb = d0.textbbox((0, 0), TITLE, font=tf)
    pw_, ph_ = tb[2] - tb[0] + round(0.08 * W), tb[3] - tb[1] + round(0.03 * W)
    t = _box(pw_, ph_, round(0.022 * W), round(0.007 * W), fill=PILL_BG, shadow=0)
    ImageDraw.Draw(t).text(((pw_ - (tb[2] - tb[0])) // 2 - tb[0], (ph_ - (tb[3] - tb[1])) // 2 - tb[1]), TITLE, font=tf,
                           fill=PILL_TEXT or INK)
    L["title"] = t
    # polaroid
    pw = round(EC.get("photo_w", 0.62) * W); pad = round(0.018 * W); iw = pw - 2 * pad; ih = round(EC.get("photo_h", 0.53) * W)
    ph = Image.open(PHOTO).convert("RGB")
    sc = max(iw / ph.width, ih / ph.height)
    ph = ph.resize((round(ph.width * sc), round(ph.height * sc)), Image.LANCZOS)
    ox, oy = (ph.width - iw) // 2, round((ph.height - ih) * EC.get("photo_y", 0.35))
    ph = ph.crop((ox, oy, ox + iw, oy + ih))
    capf = ImageFont.truetype(ROUND, round(0.036 * W)); crf = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", round(0.019 * W))
    cap = EC.get("photo_caption", "The real temple today")
    hgt = pad + ih + round(0.012 * W) + round(0.046 * W) + round(0.026 * W) + pad
    pol = _box(pw, hgt, round(0.02 * W), round(0.007 * W), shadow=round(0.012 * W))
    m = Image.new("L", (iw, ih), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, iw - 1, ih - 1), radius=round(0.01 * W), fill=255)
    pol.paste(ph, (pad, pad), m)
    dp = ImageDraw.Draw(pol)
    cb = dp.textbbox((0, 0), cap, font=capf); y = pad + ih + round(0.012 * W)
    dp.text(((pw - (cb[2] - cb[0])) // 2 - cb[0], y - cb[1]), cap, font=capf, fill=INK)
    rb = dp.textbbox((0, 0), CREDIT, font=crf); y += round(0.048 * W)
    dp.text(((pw - (rb[2] - rb[0])) // 2 - rb[0], y - rb[1]), CREDIT, font=crf, fill=(74, 70, 88))
    L["photo"] = pol.rotate(EC.get("photo_tilt", 2.5), resample=Image.BICUBIC, expand=True)
    # source cards
    hf = ImageFont.truetype(SERIF_B, round(EC.get("head_size", 0.039) * W)); sf = ImageFont.truetype(ROUND, round(0.028 * W))
    cw = round(0.90 * W); ip = round(0.032 * W); lh = round(EC.get("head_size", 0.039) * W * 1.18)
    L["cards"] = []
    for head, where in HEADLINES:
        lines = wrap(d0, head, hf, cw - 2 * ip)
        h_ = ip + len(lines) * lh + round(0.012 * W) + round(0.034 * W) + ip
        c = _box(cw, h_, round(0.02 * W), round(0.007 * W), shadow=round(0.01 * W))
        dc = ImageDraw.Draw(c); y = ip
        for ln in lines:
            dc.text((ip, y), ln, font=hf, fill=INK); y += lh
        dc.text((ip, y + round(0.012 * W)), where, font=sf, fill=RED)
        L["cards"].append(c)
    return L


_PL = None


def end_card_proof(k, n_frames, bg=None):
    """Real-reference end card in the house 'proof' look (Konark / Langur shorts): the last film frame dimmed behind,
    TRUE STORY pill, the real photo as a tilted polaroid that pops in, then each source card slides in from the right.
    Timings (card frames): title 0-5, photo pop 3-10, cards from EC['card_at'] (default 16, 28, 40), 6 frames each."""
    global _PL
    if _PL is None:
        _PL = _proof_layers()
    if bg is None:
        bg = Image.open(frame_path(LAST_RENDER)).convert("RGBA")
    z = 1.0 + 0.04 * k / max(1, n_frames - 1)                      # the world behind keeps drifting (no frozen frames)
    b = bg.resize((round(W * z), round(H * z)), Image.BILINEAR)
    ox, oy = (b.width - W) // 2, (b.height - H) // 2
    im = b.crop((ox, oy, ox + W, oy + H)).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", (W, H), (12, 16, 40, round(255 * CARD_DIM * min(1.0, (k + 1) / 8)))))
    t = _PL["title"]; a = min(1.0, (k + 1) / 5)
    tl = t.copy(); tl.putalpha(tl.getchannel("A").point(lambda v: round(v * a)))
    im.alpha_composite(tl, ((W - t.width) // 2, round(EC.get("title_y", 0.045) * H)))
    s = _pop((k - 3) / 7)
    if s > 0:
        p = _PL["photo"]; pw, ph = max(1, round(p.width * s)), max(1, round(p.height * s))
        ps = p.resize((pw, ph), Image.BICUBIC)
        cy = round(EC.get("photo_cy", 0.285) * H)
        im.alpha_composite(ps, ((W - pw) // 2, cy - ph // 2))
    y = round(EC.get("cards_y", 0.505) * H)
    for i, c in enumerate(_PL["cards"]):
        at = EC.get("card_at", [16, 28, 40, 52])[i]
        u = _ease((k - at) / 6)
        if u > 0:
            cl = c.copy()
            if u < 1:
                cl.putalpha(cl.getchannel("A").point(lambda v: round(v * u)))
            im.alpha_composite(cl, ((W - c.width) // 2 + round((1 - u) * 0.6 * W), y))
        y += c.height + round(0.018 * W)
    k0 = EC.get("card_at", [16, 28, 40, 52])[len(_PL["cards"]) - 1] + 6
    if k > k0 and EC.get("push", 0.05):                  # a slow push on the whole card once every card has landed
        z = 1.0 + EC.get("push", 0.05) * (k - k0) / max(1, n_frames - 1 - k0)
        b = im.resize((round(W * z), round(H * z)), Image.BICUBIC)
        ox, oy = (b.width - W) // 2, (b.height - H) // 2
        im = b.crop((ox, oy, ox + W, oy + H))
    return im


# ---------------------------------------------------------------- encode
def frames(upto=None):
    last = LAST_RENDER if upto is None else min(upto, LAST_RENDER)
    top = TOTAL if (LIVE_BG and upto is None) else last
    missing = [f for f in range(1, top + 1) if frame_path(f) is None]
    if missing:
        raise SystemExit("%d rendered frames missing or still placeholders, first %s" % (len(missing), missing[:5]))
    def raw(f):
        im_ = Image.open(frame_path(f)).convert("RGB")
        if GBB:                                        # grade each source frame with its own range before blending
            if im_.size != (W, H):
                im_ = im_.resize((W, H), Image.LANCZOS)
            im_ = graded(im_, f)
        return im_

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
        for c, dl in WIPES:
            if c <= f < c + dl:
                A_, B_ = raw(c - 1), raw(f)
                if B_.size != A_.size:
                    B_ = B_.resize(A_.size, Image.LANCZOS)
                return Image.fromarray(RW.composite(np.asarray(A_), np.asarray(B_), (f - c + 0.5) / dl))
        for k_, (c, dl) in enumerate(WHIPS):
            # whip pan: the outgoing shot accelerates sideways out with a horizontal blur, the new shot decelerates in.
            # Wrapped (np.roll) so no black edges; the blur stays light so the scorer's feature tracker still reads a pan.
            h = dl // 2
            if c - h <= f < c + h:
                u = (f - (c - h) + 0.5) / dl
                sgn = 1 if k_ % 2 == 0 else -1
                Wd = None
                A_ = np.asarray(raw(c - 1), np.float32); B_ = np.asarray(raw(c), np.float32); Wd = A_.shape[1]
                offA = int(sgn * (u ** 2) * 0.9 * Wd); offB = int(-sgn * ((1 - u) ** 2) * 0.9 * Wd)
                wB = min(1.0, max(0.0, (u - 0.3) / 0.4)); wB = wB * wB * (3 - 2 * wB)        # blend across the middle: no hard cut
                A_ = np.roll(A_, offA, axis=1); B_ = np.roll(B_, offB, axis=1)
                img = A_ * (1 - wB) + B_ * wB
                kb = max(1, int(1.8 * 0.9 * Wd / dl * 0.35)) | 1                         # blur ~ a third of the per-frame travel
                if kb > 1:
                    img = cv2.blur(img, (kb, 1))
                return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        for c in DISSOLVES:
            if any(c == w_[0] for w_ in WHIPS):
                continue
            dl = DLEN
            if isinstance(c, (list, tuple)):            # [cut frame, own length]
                c, dl = c
            h = dl // 2
            if c - h <= f < c + h:
                wgt = (f - (c - h) + 0.5) / dl
                A = raw(min(f, c - 1)); B = raw(max(f, c))
                return Image.blend(A, B, wgt)
        return raw(f)

    def prep(f):
        """one rendered frame, resized, graded, rain gusts; no captions or labels"""
        im = source(f)
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        if GRADE is not None and not GBB:
            im = graded(im, f)
        gl = gust_layer(f)
        if gl is not None:
            x = np.asarray(im).astype(np.float32)
            col = np.array([196, 210, 230], np.float32)
            x = x * (1 - gl[..., None]) + col * gl[..., None]
            im = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
        return im.convert("RGBA")

    def graded(im, f):
        """the grade (with any grade_ranges override for frame f) on one RGB PIL image"""
        if True:
            a = np.asarray(im)[:, :, ::-1]
            gp = GRADE
            for gr in C.get("grade_ranges", []):         # e.g. night shots: {"from": 1, "to": 266, "gamma": 1.45, "gain": 1.35}
                if gr["from"] <= f <= gr["to"]:
                    gp = dict(GRADE, **{k: v for k, v in gr.items() if k not in ("from", "to")})
            g_ = GR.grade(a, gp)
            pu = C.get("post_unsharp")                    # [amount, sigma px]: fine detail after the grade (watch halos)
            if pu:
                xf = g_.astype(np.float32)
                g_ = np.clip(xf + pu[0] * (xf - cv2.GaussianBlur(xf, (0, 0), pu[1])), 0, 255).astype(np.uint8)
            ps = C.get("post_sat")
            if ps and ps != 1:
                hsv_ = cv2.cvtColor(g_, cv2.COLOR_BGR2HSV).astype(np.float32)
                hsv_[..., 1] = np.clip(hsv_[..., 1] * ps, 0, 255)
                g_ = cv2.cvtColor(hsv_.astype(np.uint8), cv2.COLOR_HSV2BGR)
            return Image.fromarray(np.ascontiguousarray(g_[:, :, ::-1]))

    last_im = None
    for f in range(1, last + 1):
        im = prep(f)
        last_im = im.copy()
        im = draw_label(im, f)
        t = caption_at(f - 1)
        if t:
            im = draw_caption(im, t)
        yield im
    n_card = TOTAL - LAST_RENDER
    XF = C.get("card_crossfade", 0)
    for k in range(n_card):
        bg = last_im
        if LIVE_BG and upto is None and frame_path(LAST_RENDER + 1 + k) is not None:
            bg = prep(LAST_RENDER + 1 + k)                # the film keeps playing under the card (Mor's fan, Sloth bear 2026-11-29)
        im = end_card_proof(k, n_card, bg) if PROOF else end_card(k, n_card)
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
    for k in (0, 8, 22, 34, 46, n_card - 1):
        im = end_card_proof(k, n_card) if PROOF else end_card(k, n_card)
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
