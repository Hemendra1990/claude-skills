#!/usr/bin/env python3
"""Measure picture richness the motion scorer cannot see. Caption band masked; one frame per second, 540 wide.
  art_metrics.py a.mp4 b.mp4 ...      prints metrics
  art_metrics.py --stills a.jpg ...   same, on still frames (use before a full render)
  --json OUT                          write rows"""
import argparse, json, os, subprocess, sys
import numpy as np, cv2

W, H = 540, 960
Y0, Y1 = int(.60 * H), int(.78 * H)


def frames(p):
    q = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'fps=1,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = q.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def one(f):
    keep = np.r_[0:Y0, Y1:H]
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    v = g[keep] / 255
    lap = np.abs(cv2.Laplacian(g, cv2.CV_32F, ksize=3))
    # tiles of 54 px, caption band dropped
    T = 54; sharp, flat = [], []
    for y in range(0, H - T + 1, T):
        if y + T > Y0 and y < Y1: continue
        for x in range(0, W - T + 1, T):
            sharp.append(float(lap[y:y + T, x:x + T].mean())); flat.append(float(g[y:y + T, x:x + T].std()))
    sharp = np.array(sharp); flat = np.array(flat)
    lo = cv2.GaussianBlur(g, (0, 0), 40)[keep] / 255
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)[keep]
    hb = (hsv[..., 0].astype(int) // 12) * 25 + (hsv[..., 1].astype(int) // 64) * 5 + hsv[..., 2].astype(int) // 64
    c = np.bincount(hb.ravel(), minlength=256).astype(float); c = c[c > 0] / c.sum()
    return dict(detail=float(lap[keep].mean()), value_range=float(np.percentile(v, 98) - np.percentile(v, 2)), light_shape=float(lo.std()), palette=float(-(c * np.log2(c)).sum()),
                depth_sep=float(np.percentile(sharp, 90) / (np.percentile(sharp, 30) + 0.5)), flat_share=float((flat < 3).mean()), darks=float((v < .12).mean()), whites=float((v > .9).mean()))


def video(p, still=False):
    F = [cv2.resize(cv2.imread(x), (W, H), interpolation=cv2.INTER_AREA) for x in p] if still else list(frames(p))
    R = [one(f) for f in F]
    return {k: round(float(np.median([r[k] for r in R])), 3) for k in R[0]}


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('files', nargs='+'); a.add_argument('--stills', action='store_true'); a.add_argument('--json'); o = a.parse_args()
    rows = []
    if o.stills:
        m = video(o.files, True); m['id'] = 'stills'; rows.append(m); print(m)
    else:
        for f in o.files:
            m = video(f); m['id'] = os.path.splitext(os.path.basename(f))[0]; rows.append(m); print(m, flush=True)
    if o.json: json.dump(rows, open(o.json, 'w'), indent=0)
