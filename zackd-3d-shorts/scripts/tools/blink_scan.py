"""Blink scan: find frames whose brightness alternates up and down (a flicker the eye reads as the screen blinking).

    python3 blink_scan.py FRAMES_DIR [--fps 30] [--from N] [--to N]

Mean brightness per frame (whole frame and lower half, at a quarter size), then every window of four steps that all
flip sign and are each over 1.5 grey levels. Lingaraj, re-run with this script on 2026-11-15 (1252 frames, ~8 s
for JPEG, ~65 s for 2K PNG): v2 had 21 windows (whole frame) and 21 (lower half), at the gate 16.6-18.4 s and the
overhead 21.2-21.9 s that the user saw as "screen blinks" (ground plane shadow and depth precision), and at a fast
sun spin 34.9-39.1 s; v3 (ground box, slower spin) had 0 and 0. Run it on every full render before delivery: the
score and motion gates do not see a blink. Fast camera whips can also flip brightness; world_kit.camera_report
finds those from the camera curves.
"""
import argparse
import glob
import os

import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("frames")
ap.add_argument("--fps", type=float, default=30.0)
ap.add_argument("--from", dest="first", type=int, default=None)
ap.add_argument("--to", dest="last", type=int, default=None)
ap.add_argument("--step", type=float, default=1.5, help="minimum grey-level step (0-255)")
a = ap.parse_args()

files = sorted(glob.glob(os.path.join(a.frames, "*.jpg")) + glob.glob(os.path.join(a.frames, "*.png")))
files = files[(a.first - 1 if a.first else 0):(a.last if a.last else None)]
if len(files) < 6:
    raise SystemExit("need at least 6 frames in %s" % a.frames)
off = a.first or 1
full, low = [], []
for f in files:
    im = cv2.imread(f, cv2.IMREAD_REDUCED_GRAYSCALE_4)
    if im is None:
        raise SystemExit("unreadable frame " + f)
    full.append(im.mean())
    low.append(im[im.shape[0] // 2:].mean())
for name, v in (("full", np.array(full)), ("lower", np.array(low))):
    dv = np.diff(v)
    bad = [i + 1 for i in range(len(dv) - 3)
           if all(abs(x) > a.step for x in dv[i:i + 4]) and all(dv[i + k] * dv[i + k + 1] < 0 for k in range(3))]
    runs, s = [], None
    for i, b in enumerate(bad + [None]):
        if s is None:
            s = b
        elif b is None or b != bad[i - 1] + 1:
            runs.append((s, bad[i - 1]))
            s = b
    txt = ", ".join("%d-%d (%.1f s)" % (r0 + off - 1, r1 + off + 3, (r0 + off - 1) / a.fps) for r0, r1 in runs if r0 is not None)
    print("%-5s frames %d  max |step| %.2f at %d  alternating windows %d  runs: %s"
          % (name, len(v), float(np.abs(dv).max()), int(np.abs(dv).argmax()) + off, len(bad), txt or "none"))
