"""Finishing grade for Blender frames, applied before captions (from the Lingaraj short, 2026-11-14).
Display-referred, on 8-bit sRGB frames: crisp sharpen + mild local contrast + S-curve + split tone + saturation.
All amounts MINE, tuned on stills against the house scorer's art metrics and by eye (no grain, no halos).

LINGARAJ below is what the delivered short used (P is the gentler base). With it the 2K scored detail 55,
richness 4.28, flat 0.062, value range 0.82, saturation 0.45; `gain` 1.2 was added after the first finish read
mean brightness 0.454 (target about 0.5-0.64).

    python3 grade.py IN.png OUT.jpg [lingaraj|natural|base]      grade one still to judge it by eye
NATURAL is the default for realistic monuments and daylight (see its note); LINGARAJ is the punchier early look.
"""
import numpy as np, cv2

P = dict(clarity=0.30, clarity_sigma=0.010, sharp=0.70, sharp_sigma=0.0011, contrast=0.22, pivot=0.48,
         sat=1.10, split=0.035, lift=0.0, gain=1.0, gamma=1.0)
LINGARAJ = dict(P, contrast=0.32, sharp=1.0, clarity=0.4, sat=1.28, split=0.05, gain=1.2, pivot=0.42)
# NATURAL: realistic daylight (Puri short, 2026-11-17). The user rejected a LINGARAJ-style look stacked on a golden sun,
# AgX Punchy and an extra post saturation ("it looks very warm"). Use with a near-neutral sun and AgX Medium High
# Contrast; no post_sat, no split tone. It will usually MISS the house scorer's saturation metric (cartoon references):
# accept and report that rather than push colour.
NATURAL = dict(P, clarity=0.18, sharp=0.40, contrast=0.26, pivot=0.47, sat=1.25, split=0.0, gain=1.0)
PRESETS = {"lingaraj": LINGARAJ, "natural": NATURAL, "base": P}


def grade(bgr, p=P):
    h, w = bgr.shape[:2]
    x = np.clip(bgr.astype(np.float32) / 255.0 * p.get("gain", 1.0), 0, 1)
    # local contrast (clarity), luminance only
    lum = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)
    s1 = max(1.0, p["clarity_sigma"] * w)
    base = cv2.GaussianBlur(lum, (0, 0), s1)
    s2 = max(0.5, p["sharp_sigma"] * w)
    fine = cv2.GaussianBlur(lum, (0, 0), s2)
    nl = lum + p["clarity"] * (lum - base) + p["sharp"] * (lum - fine)
    nl = np.clip(nl, 0, 1)
    # S-curve on luminance around a pivot
    c = p["contrast"]
    t = nl - p["pivot"]
    nl2 = p["pivot"] + t * (1 + c) - c * t * np.abs(t) * 1.2
    nl2 = np.clip(nl2, 0, 1)
    ratio = (nl2 + 1e-4) / (lum + 1e-4)
    y = x * ratio[..., None]
    # saturation about luminance
    l3 = cv2.cvtColor(np.clip(y, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]
    y = l3 + (y - l3) * p["sat"]
    # split tone: cool shadows, warm highlights (BGR order)
    k = p["split"]
    sh = np.clip(1 - l3 * 2, 0, 1); hi = np.clip(l3 * 2 - 1, 0, 1)
    y = y + k * sh * np.array([1.0, 0.25, -0.6], np.float32) + k * hi * np.array([-0.7, 0.1, 0.8], np.float32)
    y = np.clip(y, 0, 1)
    if p.get("gamma", 1.0) != 1.0:                               # midtone lift after the curve
        y = y ** (1.0 / p["gamma"])
    return (y * 255 + 0.5).astype(np.uint8)


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    im = cv2.imread(sys.argv[1], cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit("cannot read " + sys.argv[1])
    p = PRESETS[sys.argv[3] if len(sys.argv) > 3 else "lingaraj"]
    cv2.imwrite(sys.argv[2], grade(im, p), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("graded", sys.argv[1], "->", sys.argv[2])
