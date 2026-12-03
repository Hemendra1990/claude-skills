#!/usr/bin/env python3
"""Rangoli wipe: the Katoon Original place/time transition. A rangoli flower grows from the frame centre and the
next shot appears inside it; a saffron + rani-pink + teal border rides the edge. At most twice per short.

Library use (finish_short.py imports this):
    m, edge_rgba = rangoli(u, W, H)   # u 0..1; m = float32 HxW (1 = new shot), edge_rgba = uint8 HxWx4 border layer
    img = a * (1 - m) + b * m, then alpha-composite edge_rgba on top

Preview:  python3 rangoli_wipe.py preview.jpg      (8 steps on two flat colours, to look at)
Remotion: ../remotion/RangoliWipe.tsx draws the same shape as an SVG mask.
"""
import sys
import numpy as np

PETALS, PETAL_DEPTH, FEATHER = 8, 0.16, 0.004
SAFFRON, PINK, TEAL = (242, 140, 40), (224, 33, 138), (15, 139, 141)


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def rangoli(u, W, H, cx=0.5, cy=0.46):
    e = _ease(u)
    if e <= 0.0 or e >= 1.0:
        return np.full((H, W), 1.0 if e >= 1.0 else 0.0, np.float32), np.zeros((H, W, 4), np.uint8)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (x - cx * W) / W, (y - cy * H) / W          # units of frame width
    r = np.hypot(dx, dy)
    th = np.arctan2(dy, dx) + 0.6 * e                     # the flower turns a little as it opens
    shape = 1 + PETAL_DEPTH * np.cos(PETALS * th) + 0.05 * np.cos(2 * PETALS * th)
    rmax = np.hypot(max(cx, 1 - cx), max(cy, 1 - cy) * H / W) / (1 - PETAL_DEPTH - 0.05) + 0.02
    R = e * rmax
    rr = r / shape                                        # petal-normalised radius
    m = np.clip((R - rr) / FEATHER + 0.5, 0, 1).astype(np.float32)
    edge = np.zeros((H, W, 4), np.uint8)
    if 0.0 < e < 1.0:
        band = 0.018
        for k, col in enumerate((SAFFRON, PINK, TEAL)):
            lo, hi = R + k * band * 0.9, R + (k + 1) * band * 0.9
            a = np.clip(np.minimum(rr - lo, hi - rr) / FEATHER, 0, 1)
            # dotted outer ring (the rangoli dots)
            if k == 2:
                a = a * (np.cos(PETALS * 6 * th) > 0.2)
            sel = a > 0
            edge[sel, 0], edge[sel, 1], edge[sel, 2] = col
            edge[sel, 3] = np.maximum(edge[sel, 3], (a[sel] * 255).astype(np.uint8))
    return m, edge


def composite(a, b, u):
    """a, b: HxWx3 uint8 (old, new). Returns HxWx3 uint8."""
    H, W = a.shape[:2]
    m, edge = rangoli(u, W, H)
    out = a.astype(np.float32) * (1 - m[..., None]) + b.astype(np.float32) * m[..., None]
    al = edge[..., 3:4].astype(np.float32) / 255
    out = out * (1 - al) + edge[..., :3].astype(np.float32) * al
    return np.clip(out, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    from PIL import Image
    W, H = 270, 480
    a = np.zeros((H, W, 3), np.uint8); a[:] = (40, 60, 120)
    b = np.zeros((H, W, 3), np.uint8); b[:] = (230, 220, 190)
    steps = [0.0, 0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0]
    sheet = Image.new("RGB", (W * 4 + 50, H * 2 + 30), (255, 255, 255))
    for i, u in enumerate(steps):
        f = composite(a, b, u)
        sheet.paste(Image.fromarray(f), (10 + (i % 4) * (W + 10), 10 + (i // 4) * (H + 10)))
        if u == 1.0:
            assert (f == b).all(), "u=1 must show only the new shot"
        if u == 0.0:
            assert (f == a).all(), "u=0 must show only the old shot"
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "rangoli_preview.jpg", quality=90)
    print("ok")
