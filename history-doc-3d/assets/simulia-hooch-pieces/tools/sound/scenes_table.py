import json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser("~/.claude/skills/history-doc-long/scripts"))
import dsp
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch"
V = "/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/2026-12-09/simulia-hooch/drafts/mix"
SR = 48000
T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
st = json.load(open(os.path.join(P, "docs", "story.json")))
stem = {k: sf.read(os.path.join(V, f"stem_{k}.wav"), always_2d=True)[0].T for k in ("vo", "music", "amb", "sfx")}
sc = []
for s in T["shots"]:
    sid = s["id"].rsplit("_", 1)[0]
    if not sc or sc[-1][0] != sid: sc.append([sid, s["t0"], s["t1"]])
    else: sc[-1][2] = s["t1"]
amb = {s["id"]: s.get("amb") for s in st["scenes"]}
def r(x, a, b):
    seg = x[:, int(a * SR): int(b * SR)]
    if seg.shape[1] < int(0.45 * SR): return -99.0
    v = dsp.integrated(seg)
    return v if np.isfinite(v) else -99.0
print("scene  start  dur   bed                      vo     amb   music    sfx   amb-vo music-vo")
for sid, a, b in sc:
    if sid == "S800": continue
    v, am, mu, sf_ = (r(stem[k], a, b) for k in ("vo", "amb", "music", "sfx"))
    print(f"{sid} {a:6.1f} {b - a:5.1f} {str(amb.get(sid)):24s} {v:6.1f} {am:6.1f} {mu:6.1f} {sf_:6.1f}  {am - v:+6.1f} {mu - v:+6.1f}")
