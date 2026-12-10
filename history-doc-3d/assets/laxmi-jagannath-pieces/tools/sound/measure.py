#!/usr/bin/env python3
"""measure.py: verify the mix from its stems (no listening). Prints stem loudness at ten spread timestamps, per-scene bed table,
bed gaps > 1.5 s, clipping, the song-section check."""
import json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser("~/.claude/skills/history-doc-long/scripts"))
import dsp
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/laxmi-jagannath-untold"
V = "/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/2026-12-09/laxmi-jagannath-untold/drafts/mix"
SR = 48000
T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
stem = {k: sf.read(os.path.join(V, f"stem_{k}.wav"), always_2d=True)[0].T for k in ("vo", "music", "amb", "sfx")}
mix = sf.read(os.path.join(V, "mix.wav"), always_2d=True)[0].T
song = next((a for a in T["audio"] if a["kind"] == "song"), {"t": 1e6, "dur": 0.0})   # this film has no song
s0, s1 = song["t"], song["t"] + song["dur"]
def lufs(x, t0, t1):
    seg = x[:, int(t0 * SR): int(t1 * SR)]
    if seg.shape[1] < int(0.4 * SR): return -99.0
    v = dsp.integrated(seg)
    return v if np.isfinite(v) else -99.0
def rmsdb(x, t0, t1):
    seg = x[:, int(t0 * SR): int(t1 * SR)]
    return 10 * np.log10(np.mean(seg ** 2) + 1e-14)
print(f"film {T['dur']:.1f}s, song {s0:.1f}-{s1:.1f}")
print("\nten timestamps, 3 s windows (LUFS of each stem, as written; master is stems x 2 so add 6 dB for the master scale):")
marks = [3, 15, 45, 76, 100, 118, 165, 215, 285, 322, 430]
for t in marks:
    row = {k: lufs(v, t, t + 3) for k, v in stem.items()}
    print(f"  {t:5.0f}s  vo {row['vo']:6.1f} | music {row['music']:6.1f} | amb {row['amb']:6.1f} | sfx {row['sfx']:6.1f}   amb-vs-vo {row['amb'] - row['vo']:+5.1f}  music-vs-vo {row['music'] - row['vo']:+5.1f}")
# bed gaps: amb or music under -75 dB (0.1 s windows) for more than 1.5 s, outside the song
hop = SR // 10
n = stem["amb"].shape[1] // hop
def env(x): return 10 * np.log10(np.mean(x[:, :n * hop].reshape(2, n, hop) ** 2, axis=(0, 2)) + 1e-14)
ea, em = env(stem["amb"]), env(stem["music"])
for label, thr in (("amb stem", -78), ("amb or music", -78)):
    e = ea if label == "amb stem" else np.maximum(ea, em)
    low = (e < thr)
    t = np.arange(n) / 10
    low &= ~((t >= s0 - 0.2) & (t < s1 + 0.2))
    runs = []; i = 0
    while i < n:
        if low[i]:
            j = i
            while j < n and low[j]: j += 1
            if (j - i) / 10 > 1.5: runs.append((i / 10, j / 10))
            i = j
        else: i += 1
    print(f"\n{label}: gaps > 1.5 s below {thr} dBFS (excluding the song):", [(round(a, 1), round(b, 1)) for a, b in runs] or "none")
# clipping
pk = np.abs(mix).max(); clip = int((np.abs(mix) >= 0.99).sum())
print(f"\nmaster peak {20 * np.log10(pk):.2f} dBFS, samples >= 0.99: {clip}; true peak {dsp.true_peak(mix):.2f} dBTP; integrated {dsp.integrated(mix):.1f} LUFS")
# integrated of stems where active
for k, v in stem.items():
    print(f"  stem {k}: integrated {dsp.integrated(v):.1f} LUFS")
# song section
for k in (("music", "amb", "sfx") if s1 < T["dur"] else ()):
    print(f"song section {s0:.1f}-{s1:.1f}: {k} stem {rmsdb(stem[k], s0 + 2.6, s1):.1f} dB rms; first 2.6 s {rmsdb(stem[k], s0, s0 + 2.6):.1f} dB (pre-existing fade tails)")
