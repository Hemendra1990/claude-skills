"""Mor's train feathers (our own drawing): eye feather and fishtail feather, RGBA 256x1024, base at the bottom.
python3 feather_tex.py OUTDIR"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H, K = 256, 1024, 2                       # draw at 2x, downsample for anti-aliasing
SHAFT = (232, 220, 182, 255)
BRONZE = [(70, 110, 52), (96, 132, 58), (126, 154, 58), (150, 160, 70), (60, 120, 80)]


def feather(eye=True, seed=1):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = W * K / 2
    top = H * K * 0.985
    vane_lo = H * K * (0.60 if eye else 0.66)
    # loose barbs along the lower shaft: thin filaments angled up and out, sparse (feathery see-through look)
    for i in range(520):
        y = rnd.uniform(H * K * 0.06, vane_lo + 40)
        side = rnd.choice((-1, 1)); ln = rnd.uniform(0.22, 0.42) * W * K * (0.55 + 0.45 * y / (H * K))
        ang = math.radians(rnd.uniform(28, 48))
        x2, y2 = cx + side * ln * math.sin(ang), y + ln * math.cos(ang)
        c = rnd.choice(BRONZE); a = rnd.randint(150, 235)
        d.line([(cx, H * K - y), (x2, H * K - y2)], fill=c + (a,), width=K)
    # the vane at the tip: dense barbs forming an oval (eye) or a forked fishtail
    vc = (vane_lo + top) / 2; vr = (top - vane_lo) / 2
    for i in range(1500):
        t = rnd.uniform(-1, 1); y = vc + t * vr
        half = (W * K * 0.46) * math.sqrt(max(0.0, 1 - t * t)) ** 0.8
        if not eye:                              # fishtail: wider at the top, a notch in the middle
            half = W * K * 0.44 * (0.35 + 0.65 * (t + 1) / 2)
        side = rnd.choice((-1, 1)); x = cx + side * rnd.uniform(0.0, 1.0) ** 0.7 * half
        c = rnd.choice(BRONZE[:4]); d.line([(cx, H * K - (y - 8 * K)), (x, H * K - y)], fill=c + (255,), width=K)
    if not eye:                                  # the notch
        d.polygon([(cx - 22 * K, H * K - top - 2), (cx + 22 * K, H * K - top - 2), (cx, H * K - (top - 120 * K))], fill=(0, 0, 0, 0))
    if eye:
        ey = vc + vr * 0.08
        def ell(rx, ry, col, dy=0.0):
            d.ellipse([cx - rx, H * K - (ey + dy + ry), cx + rx, H * K - (ey + dy - ry)], fill=col)
        ell(0.40 * W * K, 0.60 * vr, (70, 122, 56, 255))          # bronze-green field
        ell(0.31 * W * K, 0.46 * vr, (206, 166, 62, 255))         # gold
        ell(0.25 * W * K, 0.37 * vr, (180, 104, 44, 255), -0.02 * vr)  # copper
        ell(0.19 * W * K, 0.28 * vr, (32, 158, 150, 255), -0.04 * vr)  # turquoise
        # deep-blue heart
        hx, hy, s = cx, ey - 0.05 * vr, 0.15 * W * K
        pts = []
        for k in range(60):
            a = 2 * math.pi * k / 60
            x = 16 * math.sin(a) ** 3; y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            pts.append((hx + x / 16 * s, H * K - (hy - y / 16 * s * 1.25)))
        d.polygon(pts, fill=(22, 32, 110, 255))
        d.ellipse([hx - 0.05 * W * K, H * K - (hy + 0.06 * vr), hx + 0.05 * W * K, H * K - (hy - 0.02 * vr)], fill=(12, 16, 60, 255))
    if eye:                                      # soften the rings: blur the vane a touch, then barb strokes over the eye
        box = (0, int(H * K - top) - 4, W * K, int(H * K - vane_lo) + 4)
        im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(0.9 * K)), box[:2])
        d = ImageDraw.Draw(im)
        for i in range(900):
            t = rnd.uniform(-0.75, 0.75); y = vc + t * vr; side = rnd.choice((-1, 1))
            x = cx + side * rnd.uniform(0.02, 0.40) * W * K * math.sqrt(max(0.0, 1 - t * t))
            px = im.getpixel((int(min(W * K - 1, max(0, x))), int(min(H * K - 1, max(0, H * K - y)))))
            if px[3] < 220: continue
            d.line([(x - side * 10 * K, H * K - (y - 6 * K)), (x, H * K - y)], fill=(px[0], px[1], px[2], 170), width=K)
    # shaft: up to the eye only (it fades into the vane)
    d.line([(cx, H * K), (cx, H * K - (vane_lo + (0.25 if eye else 0.9) * (top - vane_lo)))], fill=SHAFT, width=3 * K)
    im = im.resize((W, H), Image.LANCZOS)
    return im


feather(True, 3).save(os.path.join(OUT, "feather_eye.png"))
feather(True, 17).save(os.path.join(OUT, "feather_eye2.png"))
_b = feather(True, 23); import numpy as _np; _a = _np.array(_b); _rng = _np.random.default_rng(4)
_tone = _np.array([128, 112, 84], float) * _rng.uniform(0.8, 1.1, (_a.shape[0], _a.shape[1], 1))
_a[..., :3] = _np.clip(_tone, 0, 255).astype(_np.uint8); Image.fromarray(_a).save(os.path.join(OUT, "feather_back.png"))
feather(False, 5).save(os.path.join(OUT, "feather_fish.png"))
# preview on dark + light
pv = Image.new("RGB", (W * 4 + 50, H + 20), (40, 40, 44))
for i, (f, bg) in enumerate((("feather_eye.png", (40, 40, 44)), ("feather_fish.png", (40, 40, 44)), ("feather_eye.png", (235, 235, 235)), ("feather_fish.png", (235, 235, 235)))):
    tile = Image.new("RGB", (W, H), bg); im = Image.open(os.path.join(OUT, f)); tile.paste(im, (0, 0), im); pv.paste(tile, (10 + i * (W + 10), 10))
pv.save(os.path.join(OUT, "feather_preview.jpg"), quality=88)
print("ok")
