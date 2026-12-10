#!/usr/bin/env python3
"""Documentary mix from edl.json + sound.json: VO (each clip levelled), music cues that duck under VO and swell in the
gaps, ambience beds per beat, spot SFX, master to -14 LUFS integrated / -1 dBTP. Writes mix.wav, stems, mix_report.txt.

usage: doc_mix.py edl.json sound.json OUT_DIR [--vo_lufs -16] [--music_under 13] [--music_gap 5] [--amb_lufs -34]

sound.json:
  {"music": {"bombay_theme": "path.wav", ...},              # cue names used by beats' "music"
   "amb":   {"harbour": "path.wav", ...},                    # names used by beats' "amb"
   "sfx":   {"adze": "path.wav", ...}}                       # names used by beats' "sfx" entries
beat fields (doc.json -> edl.json):
  "music": "cue" | {"cue": "bombay_theme", "at": 0.0, "gain": 0, "fade_in": 2.0, "start": 12.0}  ("cue": "stop" fades out)
  "amb": "harbour" | "harbour:-3" (gain dB) | "none";  persists until changed
  "sfx": ["adze@1.2", "boom@0.0:-6", {"s": "bell", "at": 3.1, "g": -4}]   (at = seconds from beat start, g = dB)
Levels (references/doc_craft.md rules 25-28): VO -16 LUFS per clip; music 12-15 LU under VO while it speaks
(default 13) and ~5 LU under in the gaps (swell); ambience about -34 LUFS; master -14 LUFS, TP <= -1 dBTP.
"""
import argparse, json, os, subprocess, sys, hashlib
import numpy as np, soundfile as sf
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsp

SR = 48000
_cache = {}


def load(path, tmpdir):
    path = os.path.expanduser(path)
    if path in _cache: return _cache[path]
    p = path
    if not p.lower().endswith(".wav") or sf.info(p).samplerate != SR:
        key = hashlib.sha1((p + str(os.path.getmtime(p))).encode()).hexdigest()[:10]
        p = os.path.join(tmpdir, f"conv_{key}.wav")
        if not os.path.exists(p):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(SR), "-ac", "2", p], check=True)
    y, sr = sf.read(p, always_2d=True); y = y.T.astype(np.float64)
    if y.shape[0] == 1: y = np.vstack([y, y])
    _cache[path] = y[:2]
    return _cache[path]


def place(buf, x, t, g=1.0):
    i = int(round(t * SR))
    if i >= buf.shape[1]: return
    if i < 0: x = x[:, -i:]; i = 0
    n = min(x.shape[1], buf.shape[1] - i)
    buf[:, i:i + n] += x[:, :n] * g


def looped(x, n, xf=2.0):
    """loop x to length n with crossfades"""
    if x.shape[1] >= n: return x[:, :n].copy()
    f = int(xf * SR); out = np.zeros((2, n)); pos = 0; first = True
    while pos < n:
        seg = x.copy()
        if not first: seg[:, :f] *= np.linspace(0, 1, f)
        if pos + seg.shape[1] < n: seg[:, -f:] *= np.linspace(1, 0, f)
        m = min(seg.shape[1], n - pos); out[:, pos:pos + m] += seg[:, :m]
        pos += seg.shape[1] - f; first = False
    return out


def env_fade(n, fi, fo):
    e = np.ones(n); a = min(n, int(fi * SR)); b = min(n, int(fo * SR))
    if a: e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: e[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return e


def smooth_gate(active, att=0.25, rel=0.9):
    """0/1 per sample -> smoothed 0..1 (fast attack before speech by pre-shifting, slow release)"""
    hop = 480; n = len(active) // hop + 1
    a = np.array([active[i * hop:(i + 1) * hop].max() if i * hop < len(active) else 0 for i in range(n)], np.float64)
    shift = int(att * SR / hop); a = np.maximum(a, np.concatenate([a[shift:], np.zeros(shift)]))  # duck starts before the word
    out = np.zeros_like(a); k_r = np.exp(-1.0 / (rel * SR / hop)); k_a = np.exp(-1.0 / (att * SR / hop)); v = 0.0
    for i, x in enumerate(a):
        v = x + (v - x) * (k_a if x > v else k_r); out[i] = v
    return np.interp(np.arange(len(active)), np.arange(n) * hop, out)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("sound"); ap.add_argument("out")
    ap.add_argument("--vo_lufs", type=float, default=-16.0); ap.add_argument("--music_under", type=float, default=13.0)
    ap.add_argument("--music_gap", type=float, default=5.0); ap.add_argument("--amb_lufs", type=float, default=-34.0)
    ap.add_argument("--sfx_db", type=float, default=-10.0)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); tmp = os.path.join(a.out, "tmp"); os.makedirs(tmp, exist_ok=True)
    E = json.load(open(a.edl)); S = json.load(open(a.sound))
    root = os.path.dirname(os.path.abspath(a.sound))
    rp = lambda p: p if os.path.isabs(os.path.expanduser(p)) else os.path.join(root, p)
    N = int((E["dur"] + 2.0) * SR)
    vo = np.zeros((2, N)); mus = np.zeros((2, N)); amb = np.zeros((2, N)); sfx = np.zeros((2, N))
    active = np.zeros(N, np.float32)
    rep = []
    # ---- VO
    for v in E["vo"]:
        if not v.get("wav"): continue
        y = load(v["wav"], tmp); L = dsp.integrated(y)
        g = 10 ** ((a.vo_lufs - L) / 20) if np.isfinite(L) else 1.0
        place(vo, y, v["t"], g)
        i0 = int(v["t"] * SR); active[i0:i0 + y.shape[1]] = 1
    # ---- music: each cue runs until the next cue (2.5 s crossfade) or "stop"
    cues = sorted(E.get("music", []), key=lambda c: c["t"])
    duck = smooth_gate(active)                        # 0 gap .. 1 speaking
    gdb = -(a.music_under) * duck + -(a.music_gap) * (1 - duck)   # LU relative to VO level
    for i, c in enumerate(cues):
        if c["cue"] == "stop": continue
        t0 = c["t"]; t1 = cues[i + 1]["t"] + 2.5 if i + 1 < len(cues) else E["dur"] + 1.5
        if c.get("until"): t1 = min(t1, c["until"])
        x = load(rp(S["music"][c["cue"]]), tmp)
        if c.get("start"): x = x[:, int(c["start"] * SR):]
        Lm = dsp.integrated(x); x = x * 10 ** ((a.vo_lufs - Lm) / 20)            # music at VO level; envelope sets offset
        n = int((t1 - t0) * SR); seg = looped(x, n) * env_fade(n, c.get("fade_in", 2.0), c.get("fade_out", 2.5)) * 10 ** (c.get("gain", 0) / 20)
        place(mus, seg, t0)
    mus *= 10 ** (gdb / 20)[None, :]
    # ---- ambience: per beat, persists, crossfades 1.5 s at changes; ducks 4 dB under VO
    cur = None; segs = []
    for b in E["beats"]:
        if b.get("amb") is not None and b.get("amb") != cur:
            if segs: segs[-1][2] = b["t0"]
            cur = b["amb"]; segs.append([cur, b["t0"], E["dur"] + 1.0])
    for name, t0, t1 in segs:
        if name in (None, "none", ""): continue
        nm, g = (name.split(":") + ["0"])[:2]
        x = load(rp(S["amb"][nm]), tmp); La = dsp.integrated(x); x = x * 10 ** ((a.amb_lufs + float(g) - La) / 20)
        n = int((t1 - t0 + 1.5) * SR); place(amb, looped(x, n) * env_fade(n, 1.5, 1.5), t0 - 0.75)
    amb *= 10 ** ((-4 * duck) / 20)[None, :]
    # ---- SFX
    for b in E["beats"]:
        for e in b.get("sfx") or []:
            if isinstance(e, str):
                nm, rest = (e.split("@") + ["0"])[:2]; at, g = (rest.split(":") + ["0"])[:2]; e = {"s": nm, "at": float(at), "g": float(g)}
            x = load(rp(S["sfx"][e["s"]]), tmp); pk = np.abs(x).max() + 1e-9
            place(sfx, x / pk * 10 ** ((a.sfx_db - 6 + e.get("g", 0)) / 20), b["t0"] + e.get("at", 0))
    # ---- master
    mix = vo + mus + amb + sfx
    Li = dsp.integrated(mix); g = 10 ** ((-14.0 - Li) / 20); mix *= g
    pre = os.path.join(tmp, "pre.wav"); sf.write(pre, mix.T, SR, subtype="FLOAT")
    out = os.path.join(a.out, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", "alimiter=limit=0.78:attack=3:release=60:level=disabled", "-ar", str(SR), "-c:a", "pcm_s24le", out], check=True)
    y, _ = sf.read(out, always_2d=True); y = y.T
    # trim to film length + 0.5 s
    for nm, x in (("stem_vo", vo), ("stem_music", mus), ("stem_amb", amb), ("stem_sfx", sfx)):
        sf.write(os.path.join(a.out, nm + ".wav"), (x * g * 0.5).T, SR, subtype="PCM_24")
    m = active > 0
    def lu(x, mask): return dsp.integrated(x[:, mask]) if mask.sum() > SR else float("nan")
    rep.append(f"mix: I {dsp.integrated(y):.1f} LUFS, TP {dsp.true_peak(y):.1f} dBTP, LRA {dsp.lra(y):.1f} LU, length {y.shape[1] / SR:.1f} s")
    rep.append(f"VO {lu(vo, m):.1f} | music under VO {lu(mus, m):.1f} | music in gaps {lu(mus, ~m):.1f} | amb {dsp.integrated(amb):.1f} | sfx {dsp.integrated(sfx):.1f} LUFS (pre-master)")
    rep.append(f"VO over music while speaking: {lu(vo, m) - lu(mus, m):.1f} LU (target 12-15)")
    print("\n".join(rep)); open(os.path.join(a.out, "mix_report.txt"), "w").write("\n".join(rep) + "\n")


if __name__ == "__main__":
    main()
