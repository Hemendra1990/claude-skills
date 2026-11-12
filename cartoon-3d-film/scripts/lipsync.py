#!/usr/bin/env python3
"""Mouth-open curves for every speaker, one value per video frame, from the per-speaker voice stems of voice_cast.py.
usage: lipsync.py VOICEDIR OUT.json [--fps 30] [--lead 1]
OUT.json = {"fps": 30, "frames": N, "speakers": {"HUME": [0, 0, 0.42, ...], ...}}
In story.ts: pose.mouth = MOUTH.speakers.HUME[f] ?? 0 (the rig's mouthRig takes 0 closed .. 1 wide).
The curve follows loudness in 40 ms windows (syllables read as flaps), is normalised per speaker, gated so breaths stay closed,
and leads the sound by one frame because lips move just before the sound arrives."""
import argparse, glob, json, os, subprocess
import numpy as np

def load(p, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("voicedir"); ap.add_argument("out"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--lead", type=int, default=1)
    a = ap.parse_args(); sr = 16000; out = {"fps": a.fps, "frames": 0, "speakers": {}}
    for p in sorted(glob.glob(os.path.join(a.voicedir, "stem_*.wav"))):
        sp = os.path.basename(p)[5:-4]; y = load(p, sr); n = int(np.ceil(len(y) / sr * a.fps)); w = int(0.04 * sr)
        v = np.array([np.sqrt(np.mean(y[max(0, int(i * sr / a.fps) - w // 2): int(i * sr / a.fps) + w // 2] ** 2) + 1e-12) for i in range(n)])
        ref = np.percentile(v[v > 1e-4], 95) if np.any(v > 1e-4) else 1.0
        m = np.clip(v / ref, 0, 1); m[m < 0.12] = 0; m = m ** 0.7
        if a.lead: m = np.concatenate([m[a.lead:], np.zeros(a.lead)])
        out["speakers"][sp] = [round(float(x), 2) for x in m]; out["frames"] = max(out["frames"], n)
        print(f"{sp}: {n} frames, mouth open {100 * np.mean(m > 0.15):.0f}% of the time")
    json.dump(out, open(a.out, "w"))

if __name__ == "__main__":
    main()
