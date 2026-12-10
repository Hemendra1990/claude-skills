import json, os, sys
import numpy as np, soundfile as sf
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch"
V = "/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/2026-12-09/simulia-hooch/drafts/mix"
SR = 48000
T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
song = next(a for a in T["audio"] if a["kind"] == "song")
x = sf.read(os.path.join(V, "stem_amb.wav"), always_2d=True)[0].T
mu = sf.read(os.path.join(V, "stem_music.wav"), always_2d=True)[0].T
hop = SR // 4
n = x.shape[1] // hop
e = 10 * np.log10(np.mean(x[:, :n * hop].reshape(2, n, hop) ** 2, axis=(0, 2)) + 1e-14)
em = 10 * np.log10(np.mean(mu[:, :n * hop].reshape(2, n, hop) ** 2, axis=(0, 2)) + 1e-14)
t = np.arange(n) / 4
ok = (t < song["t"] - 0.5) | (t > song["t"] + song["dur"] + 0.5)
ref = np.median(e[ok & (t < song["t"] - 1)])
print(f"median amb level {ref:.1f} dB; windows more than 10 dB under it for > 1.5 s (outside the song):")
low = (e < ref - 10) & ok
i = 0; any_ = False
while i < n:
    if low[i]:
        j = i
        while j < n and low[j]: j += 1
        if (j - i) / 4 > 1.5:
            print(f"  {t[i]:6.1f}-{t[j-1]+0.25:6.1f}s  amb {e[i:j].mean():.1f} dB, music {em[i:j].mean():.1f} dB"); any_ = True
        i = j
    else: i += 1
if not any_: print("  none")
