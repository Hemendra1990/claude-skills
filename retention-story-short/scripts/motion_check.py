"""Static-feel gate (user rule 2026-11-12: "feels like static images" rejected; gate set 2026-11-13).
Per second: Farneback flow at 180x320; `loc` = p90 of motion left after removing the median (camera) vector = subject motion.
Gate: <= 45 % of seconds with loc < 3 AND mean loc >= 5 (the mean is the sharper test; the share copy reads ~2 points higher than the 2K).
Measured: rejected Moon v1 50 % / 3.99; accepted Howrah 38 % / 5.48, cockatoo 35 % / 5.58, spy pigeon 31 % / 5.37,
Gir 32 % / 6.10. Overnight 2026-11-13 fixes: Konark 50 % -> 19 %, Taj 58 % -> 27 %, wagon 46 % -> 30 %.
Earn it with moving subjects (pose tracks per beat, walking crowds, critters, pouring, flags, water), never with
clutter over the hero object (big identical gull flocks, confetti over the end card were sent back).
usage: python motion_check.py video.mp4 [out.json]"""
import sys, json, subprocess, numpy as np, cv2
W, H = 180, 320
def frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-i", path, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H: break
        yield np.frombuffer(b, np.uint8).reshape(H, W)
path = sys.argv[1]; prev = None; rows = []
for f in frames(path):
    if prev is not None:
        fl = cv2.calcOpticalFlowFarneback(prev, f, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        med = np.median(fl.reshape(-1, 2), axis=0)
        rows.append((float(np.hypot(fl[..., 0], fl[..., 1]).mean()), float(np.percentile(np.hypot(fl[..., 0] - med[0], fl[..., 1] - med[1]), 90))))
    prev = f
a = np.array(rows); fps = 30
loc = np.array([a[i:i + fps, 1].mean() for i in range(0, len(a), fps)])
low = [i for i, x in enumerate(loc) if x < 3]
share, mean = float(np.mean(loc < 3)), float(loc.mean())
ok = share <= 0.45 and mean >= 5
print(f"{'PASS' if ok else 'FAIL'}  seconds with subject motion < 3: {share*100:.0f} % (max 45)  mean subject motion {mean:.2f} (min 5)  median flow {np.median(a[:,0]):.2f}")
print("low seconds:", " ".join(str(i) for i in low))
if len(sys.argv) > 2: json.dump({"loc": loc.tolist(), "share": share, "mean": mean, "ok": ok}, open(sys.argv[2], "w"))
