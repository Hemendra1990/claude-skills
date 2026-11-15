# finish.py - captions on the rendered frames, the real-reference end card, and the final encode with the mix.
#   python3 finish.py                 2K master (1440x2560) + 720p share copy
#   python3 finish.py --upto 300      quick check: only the first 300 frames, plus the end card, to final_check.mp4
#   python3 finish.py --card-only     only the end card frames as PNGs in endcard/frames/ (to look at)
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "grade"))
import grade as GR
GRADE = dict(GR.P, contrast=0.32, sharp=1.0, clarity=0.4, sat=1.28, split=0.05, gain=1.2, pivot=0.42)   # v2 grade; gain: first pass read 0.454 brightness
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "render", "frames")
COLAB = os.path.join(HERE, "colab_push", "frames")          # v3: frames rendered on the Colab L4 (JPEG q95)


def frame_path(f):
    """The Mac's PNG if it exists, else the Colab JPEG of the same frame."""
    p = os.path.join(FRAMES, "%04d.png" % f)
    if os.path.isfile(p) and os.path.getsize(p) > 10000:
        return p
    return os.path.join(COLAB, "%04d.jpg" % f)
W, H, FPS = 1440, 2560, 30
LAST_RENDER, TOTAL = 1252, 1311          # v2: the narrator reads a tag over the card; video ends 0.14 s after it
ROUND = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
TYPE = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"
SERIF = "/System/Library/Fonts/Supplemental/Georgia.ttf"
FIX = {"Mundup.": "Mandap.", "Mundup": "Mandap", "viceroy": "Viceroy", "empire": "Empire"}

ARGS = sys.argv[1:]


# ---------------------------------------------------------------- captions (house style)
def caption_cards():
    """One or two words per card, as spoken, a short word joined to the next; hard swap on each card's first word."""
    words = json.load(open(os.path.join(HERE, "voice_vs", "words.json")))
    toks = [(FIX.get(w["word"].strip(), w["word"].strip()), w["start"], w["end"]) for w in words]
    cards, i = [], 0
    while i < len(toks):
        t, s, e = toks[i]
        bare = t.strip(".,;:!?")
        if len(bare) <= 3 and not t.endswith((".", ",", "?", "!")) and i + 1 < len(toks):
            nt, ns_, ne = toks[i + 1]
            cards.append([t + " " + nt, s, ne]); i += 2
        else:
            cards.append([t, s, e]); i += 1
    out = []
    for k, (t, s, e) in enumerate(cards):
        f0 = round(s * FPS)
        f1 = round(cards[k + 1][1] * FPS) if k + 1 < len(cards) else round(e * FPS) + 9
        out.append({"f": f0, "e": f1, "t": t})
    json.dump(out, open(os.path.join(HERE, "captions.json"), "w"), indent=0)
    return out


CAPS = caption_cards()
FONT_CAP = ImageFont.truetype(ROUND, round(0.086 * W))


def caption_at(n):
    """n: 0-based video frame."""
    for c in CAPS:
        if c["f"] <= n < c["e"]:
            return c["t"]
    return None


def draw_caption(im, text):
    d = ImageDraw.Draw(im)
    stroke = round(0.015 * W)
    bbox = d.textbbox((0, 0), text, font=FONT_CAP, stroke_width=stroke)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x, y = (W - tw) // 2 - bbox[0], round(0.665 * H) - bbox[1]
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((x, y + round(0.005 * W)), text, font=FONT_CAP, fill=(0, 0, 0, 140), stroke_width=stroke,
                                stroke_fill=(0, 0, 0, 140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(round(0.01 * W)))
    im.alpha_composite(shadow)
    ImageDraw.Draw(im).text((x, y), text, font=FONT_CAP, fill="white", stroke_width=stroke, stroke_fill="black")
    return im


# ---------------------------------------------------------------- end card
PHOTO = os.path.join(HERE, "endcard", "curzon_mandap.jpg")
CREDIT = "Photo: Krushna C Mahapatra, CC BY-SA 4.0, Wikimedia Commons"
HEADLINES = [("Lord Curzon Platform outside Lingaraj Temple in Bhubaneswar to get makeover", "OdishaTV, 17 Dec 2022"),
             ("Devotion, Antiquity, and Colonial Custody of the Hindu Temple in British India", "Modern Asian Studies, 2013")]


def wrap(d, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


DY = 260                                                            # centre the card in the frame


def end_card(k, n_frames):
    """k: 0-based frame within the card."""
    u = k / max(1, n_frames - 1)
    im = Image.new("RGBA", (W, H), (14, 16, 22, 255))
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype(ROUND, 132)
    title = "TRUE STORY"
    tb = d.textbbox((0, 0), title, font=big, stroke_width=10)
    d.text(((W - (tb[2] - tb[0])) // 2, 150 + DY), title, font=big, fill=(255, 197, 49), stroke_width=10, stroke_fill="black")
    ph = Image.open(PHOTO).convert("RGB")
    zoom = 1.0 + 0.05 * u                                           # slow push into the photograph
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
        start = 0.04 + 0.36 * i                                     # each title types itself on (card is ~2 s in v2)
        frac = min(1.0, max(0.0, (u - start) / 0.28))
        if frac <= 0:
            continue
        lines = wrap(d, head, typ, W - 200)
        total = sum(len(l) for l in lines); shown = round(total * frac)
        hgt = len(lines) * 58 + 70
        d.rounded_rectangle([60, ty, W - 60, ty + hgt], radius=14, fill=(246, 241, 228))
        yy = ty + 22
        for l in lines:
            part = l[:max(0, shown)]; shown -= len(l)
            d.text((100, yy), part, font=typ, fill=(28, 26, 24)); yy += 58
        if frac >= 1.0:
            d.text((100, yy + 4), where, font=src, fill=(110, 100, 90))
        ty += hgt + 40
    return im


# ---------------------------------------------------------------- encode
def frames(upto=None):
    last = LAST_RENDER if upto is None else min(upto, LAST_RENDER)
    missing = [f for f in range(1, last + 1) if not os.path.isfile(frame_path(f)) or os.path.getsize(frame_path(f)) < 10000]
    if missing:
        raise SystemExit("%d rendered frames missing or still placeholders, first %s" % (len(missing), missing[:5]))
    for f in range(1, last + 1):
        im = Image.open(frame_path(f)).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        a = np.asarray(im)[:, :, ::-1]                              # RGB -> BGR for the grade
        im = Image.fromarray(np.ascontiguousarray(GR.grade(a, GRADE)[:, :, ::-1])).convert("RGBA")
        t = caption_at(f - 1)
        if t:
            im = draw_caption(im, t)
        yield im
    n_card = TOTAL - LAST_RENDER
    for k in range(n_card):
        im = end_card(k, n_card)
        t = caption_at(LAST_RENDER + k)                              # v2: the tag is narrated over the card, captioned too
        if t:
            im = draw_caption(im, t)
        yield im


def encode(out, upto=None, audio=True):
    n = (min(upto, LAST_RENDER) if upto else LAST_RENDER) + (TOTAL - LAST_RENDER)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-"]
    if audio:
        cmd += ["-i", os.path.join(HERE, "audio", "mix.wav")]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart"]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "256k", "-shortest" if upto else "-t", *([] if upto else ["%.3f" % (TOTAL / FPS)])]
    cmd += [out]
    p = subprocess.Popen([c for c in cmd if c], stdin=subprocess.PIPE)
    k = 0
    for im in frames(upto):
        p.stdin.write(im.convert("RGB").tobytes()); k += 1
    p.stdin.close(); p.wait()
    if p.returncode:
        raise SystemExit("ffmpeg failed")
    print("wrote", out, k, "frames")
    return out


if "--card-only" in ARGS:
    d = os.path.join(HERE, "endcard", "frames"); os.makedirs(d, exist_ok=True)
    n_card = TOTAL - LAST_RENDER
    for k in (0, 15, 30, 45, n_card - 1):
        im = end_card(k, n_card); t = caption_at(LAST_RENDER + k)
        (draw_caption(im, t) if t else im).convert("RGB").save(os.path.join(d, "card_%02d.jpg" % k), quality=90)
    print("card frames in", d, "| captions:", len(CAPS))
elif "--upto" in ARGS:
    encode(os.path.join(HERE, "final_check.mp4"), upto=int(ARGS[ARGS.index("--upto") + 1]))
else:
    master = encode(os.path.join(HERE, "lingaraj_2k.mp4"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", master, "-vf", "scale=720:1280", "-c:v", "libx264", "-b:v", "2800k",
                    "-maxrate", "3200k", "-bufsize", "6000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags",
                    "+faststart", os.path.join(HERE, "lingaraj_720p_share.mp4")], check=True)
    print("wrote", os.path.join(HERE, "lingaraj_720p_share.mp4"))
