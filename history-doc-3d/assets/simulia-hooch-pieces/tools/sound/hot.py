import json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser("~/.claude/skills/history-doc-long/scripts"))
import dsp
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch"
V = "/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/2026-12-09/simulia-hooch/drafts/mix"
SR = 48000
T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
kind = sys.argv[1] if len(sys.argv) > 1 else "sfx"
thr = float(sys.argv[2]) if len(sys.argv) > 2 else -27
x = sf.read(os.path.join(V, f"stem_{kind}.wav"), always_2d=True)[0].T
vo = sf.read(os.path.join(V, "stem_vo.wav"), always_2d=True)[0].T
sc = []
for s in T["shots"]:
    sid = s["id"].rsplit("_", 1)[0]
    if not sc or sc[-1][0] != sid: sc.append([sid, s["t0"], s["t1"]])
    else: sc[-1][2] = s["t1"]
def scene(t):
    for sid, a, b in sc:
        if a <= t < b: return sid, t - a
    return "?", 0
w = 1.0
hot = []
for t in np.arange(0, T["dur"] - w, 0.5):
    seg = x[:, int(t * SR): int((t + w) * SR)]
    l = 10 * np.log10(np.mean(seg ** 2) + 1e-14) + 0.7   # rms ~ lufs for these
    v = 10 * np.log10(np.mean(vo[:, int(t * SR): int((t + w) * SR)] ** 2) + 1e-14) + 0.7
    if l > thr: hot.append((t, l, v))
last = -9
for t, l, v in hot:
    if t - last >= 1.0:
        sid, off = scene(t)
        print(f"{t:6.1f}s {sid}+{off:4.1f}  {kind} {l:6.1f}  vo {v:6.1f}")
        last = t
