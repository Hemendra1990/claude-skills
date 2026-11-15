"""Finishing grade for the Lingaraj short (v2), applied to each Blender frame before captions.
Display-referred, on 8-bit sRGB frames: crisp sharpen + mild local contrast + S-curve + split tone + saturation.
All amounts MINE, tuned on stills against art_metrics and by eye (no grain, no halos)."""
import numpy as np, cv2

P = dict(clarity=0.30, clarity_sigma=0.010, sharp=0.70, sharp_sigma=0.0011, contrast=0.22, pivot=0.48,
         sat=1.10, split=0.035, lift=0.0, gain=1.0, gamma=1.0)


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
