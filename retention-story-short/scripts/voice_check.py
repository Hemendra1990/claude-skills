#!/usr/bin/env python3
"""Per-line narrator check for a voice_vs folder (line_00.wav, line_01.wav, ...). ASR alone misses this: a line can be
word-perfect and still be a different-sounding speaker, or mostly unvoiced noise.
usage: voice_check.py voice_vs/    exit code 1 if any line drifts"""
import glob, os, sys
import numpy as np, librosa

d = sys.argv[1]; rows = []
for f in sorted(glob.glob(os.path.join(d, 'line_??.wav'))):
    y, _ = librosa.load(f, sr=16000)
    p, v, _ = librosa.pyin(y, fmin=65, fmax=450, sr=16000, frame_length=1024)
    q = p[~np.isnan(p)]
    rows.append((os.path.basename(f), round(len(y) / 16000, 1), round(float(v.mean()) * 100), round(float(np.median(q))) if len(q) else 0))
med = float(np.median([r[3] for r in rows])); bad = 0
for n, sec, vo, f0 in rows:
    st = abs(12 * np.log2(max(f0, 1) / med)); flag = st > 4.5 or vo < 20
    bad += flag
    print(f"{'DRIFT' if flag else 'ok   '} {n}  {sec}s  voiced {vo}%  f0 {f0} Hz  ({st:.1f} st from median {med:.0f})")
sys.exit(1 if bad else 0)
