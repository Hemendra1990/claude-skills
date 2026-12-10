#!/usr/bin/env python3
"""frame_audit.py <project> <film.mp4> <outdir>: read EVERY frame of the rendered film.

Flags black frames, one-frame glitches, sudden pops inside a shot, frozen runs, shots that barely move,
washed-out or very dark shots. Writes contact sheets for the editor's eye: one frame a second plus the
first and last frame of every shot (25 per sheet, labelled with time and shot id).
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) < 4:
    sys.exit(__doc__)
P, film, out = sys.argv[1:4]
T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
FPS, W, H = T["fps"], 384, 216
os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
for old in os.listdir(os.path.join(out, "sheets")):
    os.remove(os.path.join(out, "sheets", old))

shots = T["shots"]
dips = [(o["t0"], o["t1"]) for o in T["over"] if o["type"] == "dip"]
in_dip = lambda t: any(a - 0.05 <= t <= b + 0.05 for a, b in dips)
cuts = {round(s["t0"] * FPS) for s in shots}

wanted = {}
for s in shots:
    wanted.setdefault(int(s["t0"] * FPS) + 2, (s["id"], "in"))
    wanted.setdefault(int(s["t1"] * FPS) - 3, (s["id"], "out"))
for sec in range(int(T["dur"]) + 1):
    n = sec * FPS + FPS // 2
    if not any(abs(n - k) < FPS // 3 for k in list(wanted)):
        sid = next((s["id"] for s in shots if s["t0"] <= n / FPS < s["t1"]), shots[-1]["id"])
        wanted[n] = (sid, "")

proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", film, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
size = W * H * 3
luma, sat, diff, skip = [], [], [], []
prev = prev2 = None
kept = {}
n = 0
while True:
    raw = proc.stdout.read(size)
    if len(raw) < size:
        break
    f = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    small = f[::2, ::2].astype(np.int16)
    luma.append(float(small.mean(axis=(0, 1)) @ np.array([0.2126, 0.7152, 0.0722])))
    hi, lo = small.max(axis=2), small.min(axis=2)
    sat.append(float(np.mean((hi - lo) / np.maximum(hi, 1))))
    # the top three quarters: the caption box must not count as picture movement
    top = small[: H * 3 // 8]
    diff.append(float(np.abs(top - prev).mean()) if prev is not None else 0.0)
    skip.append(float(np.abs(top - prev2).mean()) if prev2 is not None else 0.0)
    prev2, prev = prev, top
    if n in wanted:
        kept[n] = f.copy()
    n += 1
proc.wait()
if not n:
    sys.exit("no frames decoded")

flags = []
add = lambda t, shot, what: flags.append({"t": round(t, 2), "shot": shot, "what": what})
shot_of = lambda i: next((s["id"] for s in shots if s["t0"] <= i / FPS < s["t1"]), shots[-1]["id"])
near_cut = lambda i: any(abs(i - c) <= 2 for c in cuts)
for i in range(n):
    if luma[i] < 10 and not in_dip(i / FPS):
        add(i / FPS, shot_of(i), "black frame")
    if 1 < i + 1 < n and diff[i] > 14 and skip[i + 1] < diff[i] * 0.35:
        add(i / FPS, shot_of(i), f"one-frame glitch (differs {diff[i]:.0f} from both neighbours)")
    elif i > 2 and not near_cut(i) and not in_dip(i / FPS):
        around = np.median(diff[max(1, i - 12): i + 12])
        if diff[i] > 9 and diff[i] > 5 * max(around, 0.6):
            add(i / FPS, shot_of(i), f"sudden pop inside the shot (change {diff[i]:.0f}, usual {around:.1f})")
run = 0
for i in range(1, n + 1):
    if i < n and diff[i] < 0.03 and not in_dip(i / FPS):
        run += 1
        continue
    if run >= FPS // 2:
        add((i - run) / FPS, shot_of(i - run), f"frozen for {run / FPS:.1f} s")
    run = 0

table = []
for s in shots:
    a, b = int(s["t0"] * FPS) + 3, min(n, int(s["t1"] * FPS) - 3)
    if b - a < 6:
        continue
    inside = [i for i in range(a, b) if not in_dip(i / FPS)] or list(range(a, b))
    motion = float(np.median([diff[i] for i in inside]))
    row = {"id": s["id"], "motion": round(motion, 2), "sat": round(float(np.mean([sat[i] for i in inside])), 2), "luma": round(float(np.mean([luma[i] for i in inside])))}
    table.append(row)
    if motion < 0.25:
        add(s["t0"], s["id"], f"barely moves (median frame change {motion:.2f})")
    if row["sat"] < 0.2:
        add(s["t0"], s["id"], f"washed out (saturation {row['sat']:.2f})")
    if row["luma"] < 45:
        add(s["t0"], s["id"], f"very dark (brightness {row['luma']})")

try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 17)
except OSError:
    font = ImageFont.load_default()
order = sorted(kept)
sheets = 0
for start in range(0, len(order), 25):
    sheet = Image.new("RGB", (W * 5, H * 5), (10, 10, 10))
    d = ImageDraw.Draw(sheet)
    for k, i in enumerate(order[start:start + 25]):
        x, y = (k % 5) * W, (k // 5) * H
        sheet.paste(Image.fromarray(kept[i]), (x, y))
        sid, edge = wanted[i]
        label = f"{int(i / FPS // 60)}:{i / FPS % 60:04.1f} {sid} {edge}"
        d.rectangle([x, y, x + 12 + d.textlength(label, font=font), y + 23], fill=(0, 0, 0))
        d.text((x + 6, y + 3), label, font=font, fill=(255, 230, 120))
        d.rectangle([x, y, x + W - 1, y + H - 1], outline=(60, 60, 60))
    sheets += 1
    sheet.save(os.path.join(out, "sheets", f"sheet_{sheets:02d}.jpg"), quality=86)

json.dump({"frames": n, "flags": flags, "shots": table, "sheets": sheets, "frames_on_sheets": len(order)}, open(os.path.join(out, "audit.json"), "w"), indent=1)
with open(os.path.join(out, "audit.txt"), "w") as fh:
    for x in flags:
        fh.write(f"{int(x['t'] // 60)}:{x['t'] % 60:05.2f}  {x['shot']:9s} {x['what']}\n")
    fh.write(f"{n} frames read by machine, {len(order)} frames on {sheets} sheets for the eye, {len(flags)} flags\n")
for x in flags[:40]:
    print(f"{int(x['t'] // 60)}:{x['t'] % 60:05.2f}  {x['shot']:9s} {x['what']}")
if len(flags) > 40:
    print(f"... {len(flags) - 40} more in {out}/audit.txt")
sat_all = float(np.mean(sat))
print(f"{n} frames read by machine, {len(order)} frames on {sheets} sheets for the eye, {len(flags)} flags; film saturation {sat_all:.2f}")
