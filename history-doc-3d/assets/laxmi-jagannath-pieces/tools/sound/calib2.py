#!/usr/bin/env python3
"""calib2.py: per spoken line, reviewer-style margin = voice vs (music+amb+sfx) summed, 1 s frames over voiced frames
(voice within 12 dB of its line peak); margin = p10 over those frames (matches the film-sound-reviewer's figures within ~1 LU).
--write: lower the dominating component(s) until p10 >= target (9.5; 9.0 in hush scenes; caps music -2.5, amb -5, sfx -6), add to calib2.json."""
import json, os, sys, numpy as np, soundfile as sf
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/laxmi-jagannath-untold"; V = "/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/2026-12-09/laxmi-jagannath-untold/drafts/mix"
SR = 48000; HUSH = {"S108", "S501", "S502", "S503", "S608", "S900", "S901"}; C2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calib2.json")
T = json.load(open(P + "/web/public/timeline.json"))
st = {k: sf.read(f"{V}/stem_{k}.wav", always_2d=True, dtype="float32")[0].mean(1).astype(np.float64) for k in ("vo", "music", "amb", "sfx")}
def frames(a, b):
    s = slice(int(a * SR), int(b * SR)); n = (s.stop - s.start) // SR
    if n < 1: n, w = 1, (s.stop - s.start)
    else: w = SR
    out = {}
    for k, z in st.items(): out[k] = (z[s][: n * w].reshape(n, w) ** 2).mean(1) + 1e-14
    return out
def margins(a, b, g=None):
    f = frames(a, b); g = g or {}
    v = 10 * np.log10(f["vo"]); m = v > v.max() - 12
    o = sum(f[k] * 10 ** (g.get(k, 0) / 10) for k in ("music", "amb", "sfx"))
    d = (v - 10 * np.log10(o))[m]
    return np.percentile(d, 10), d.mean(), f, m
def solve(a, b, tgt):
    p, mean, f, m = margins(a, b)
    if p >= tgt: return p, {}
    g = {}; 
    for _ in range(12):
        p, _, _, _ = margins(a, b, g)
        if p >= tgt - 0.05: break
        v = 10 * np.log10(f["vo"]); worst = np.argsort((v - 10 * np.log10(sum(f[k] * 10 ** (g.get(k, 0) / 10) for k in ("music", "amb", "sfx"))))[m])[: max(1, m.sum() // 3)]
        idx = np.where(m)[0][worst]
        sh = {k: (f[k][idx] * 10 ** (g.get(k, 0) / 10)).sum() for k in ("music", "amb", "sfx")}
        k = max(sh, key=sh.get)
        CAP = {"music": float(os.environ.get("MCAP", "-2.5")), "amb": -5.0, "sfx": -6.0}
        while sh and g.get(k, 0) <= CAP[k]:
            sh.pop(k)
            if not sh: break
            k = max(sh, key=sh.get)
        if not sh: break
        g[k] = g.get(k, 0) - (2.0 if k == "sfx" else 1.0)
    return margins(a, b, g)[0], g
rows = []; new = json.load(open(C2)) if os.path.exists(C2) else {"amb": {}, "music": {}, "sfx": {}, "sfx_scene": {}}
new.setdefault("sfx_scene", {})
for a in T["audio"]:
    if a["kind"] not in ("narration", "dialogue"): continue
    sid = a["id"]; t0, t1 = a["t"], a["t"] + a["dur"]
    p, mean, *_ = margins(t0, t1)
    tgt = 9.0 if sid in HUSH else 9.5
    p2, g = solve(t0, t1, tgt) if p < tgt else (p, {})
    rows.append((sid, t0, p, mean, p2, g))
ps = np.array([r[2] for r in rows])
print(f"lines {len(rows)} | p10 margin: mean {ps.mean():.1f} min {ps.min():.1f} | lines under 10: {(ps<10).sum()} | under 9: {(ps<9).sum()}")
for sid, t0, p, mean, p2, g in sorted(rows, key=lambda r: r[2])[:int(sys.argv[2]) if len(sys.argv) > 2 else 14]:
    print(f"  {sid} t={t0:6.1f} p10 {p:5.1f} mean {mean:5.1f}" + (f"  -> {p2:.1f} via {g}" if g else ""))
if "--write" in sys.argv:
    for sid, t0, p, mean, p2, g in rows:
        for k, v in g.items():
            kk = "sfx_scene" if k == "sfx" else k
            new[kk][sid] = round(new[kk].get(sid, 0.0) + v, 1)
    json.dump(new, open(C2, "w"), indent=1); print("wrote", C2, {k: len(v) for k, v in new.items()})
