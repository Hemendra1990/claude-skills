#!/usr/bin/env python3
"""motion_scan.py - find shots that read as frozen (user 2026-11-25: "the screen is freeze for more than 4 seconds").

Per shot of edl.json: mean |frame(t+1 s) - frame(t)| minus |frame(t+1) - frame(t)| on a 160x90 grey copy (the second term
cancels film grain, so only real motion is left). Calibration on the Harrison cut: the user flagged 1.1 (locked quill macro) and
3.9 (10 s music-only creep with nothing happening); good shots ran 5-7.
usage: motion_scan.py edl.json VIDEO.mp4 [--below 4.5] [--min-dur 4]
Prints the shots under the bar (slowest first). Fix each with an action in the scene plus a real camera move, never just a slower creep.
"""
import argparse, json, subprocess
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("video")
ap.add_argument("--below", type=float, default=4.5); ap.add_argument("--min-dur", type=float, default=4.0)
a = ap.parse_args()
W, H = 160, 90
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d1 = np.abs(fr[1:] - fr[:-1]).mean(axis=(1, 2)); d24 = np.abs(fr[24:] - fr[:-24]).mean(axis=(1, 2))
E = json.load(open(a.edl)); fps = E.get("fps", 24)
rows = []
for s in E["shots"]:
    if s.get("kind") == "card" or s["t1"] - s["t0"] < a.min_dur:
        continue
    i0, i1 = int(s["t0"] * fps) + 8, int(s["t1"] * fps) - 8 - fps
    if i1 - i0 < fps:
        continue
    m = float(np.mean(d24[i0:i1] - d1[i0:i1]))
    if m < a.below:
        rows.append((m, s))
for m, s in sorted(rows, key=lambda r: r[0]):
    t0, t1 = s["t0"], s["t1"]
    print(f"{m:5.2f} | {int(t0 // 60)}:{t0 % 60:04.1f}-{int(t1 // 60)}:{t1 % 60:04.1f} ({t1 - t0:4.1f}s) | {s.get('kind'):5s} | {str(s.get('src') or s.get('desc', ''))[-50:]}")
print(f"{len(rows)} shot(s) under {a.below}")
