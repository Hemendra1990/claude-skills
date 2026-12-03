#!/usr/bin/env python3
"""Mix a stickman film: narrator voice + music bed + per-shot ambience + SFX events -> mix.wav (-14 LUFS, -1.5 dBTP).

usage: mix_film.py FILM_DIR [--voice voice/voice.wav] [--out mix.wav] [--bed-lu 12] [--amb-lu 20]
Reads FILM_DIR/plan.json:
  "music": [{"file": "/abs/or/film-relative.wav", "start": 0, "end": 60, "gain": 0}, ...]   cues, 1.5 s crossfades
  shot "amb": "/path/crickets.wav"                                   looped under that shot, faded at the cuts
  shot "sfx": [{"t": 0.4, "file": "/path/whoosh.wav", "gain": -3}]   t in seconds from the shot start
Search our own sounds first: python3 ~/.claude/skills/film-studio/scripts/audio_library.py <words> (house rule).
Levels (house rules): music bed ~12 LU under the voice (audible on a phone) and ducked a further 4 dB while the narrator
speaks; ambience ~20 LU under; SFX at their own gain relative to the voice level.
"""
import argparse, importlib.util, json, os, subprocess, sys
import numpy as np

MV = os.path.expanduser("~/.claude/skills/retention-story-short/scripts/make_voice.py")
spec = importlib.util.spec_from_file_location("make_voice", MV); mv = importlib.util.module_from_spec(spec); spec.loader.exec_module(mv)
SR = 48000

def load(path):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "quiet", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    if not raw: sys.exit(f"cannot read audio {path}")
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)

def gain_to(x, target_lufs):
    l = mv.lufs(x)
    return x * 10 ** ((target_lufs - l) / 20) if np.isfinite(l) else x

def place(buf, x, at):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    a, b = max(0, i), min(len(buf), i + len(x)); buf[a:b] += x[a - i:b - i]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("film"); ap.add_argument("--voice", default="voice/voice.wav"); ap.add_argument("--out", default="mix.wav")
    ap.add_argument("--bed-lu", type=float, default=12); ap.add_argument("--amb-lu", type=float, default=20); a = ap.parse_args()
    F = a.film; plan = json.load(open(os.path.join(F, "plan.json")))
    fp = lambda p: p if os.path.isabs(p) else os.path.join(F, p)
    voice = load(fp(a.voice)); total = max(s["end"] for s in plan["shots"]); N = int(total * SR) + SR // 2
    v = np.zeros(N); v[:min(N, len(voice))] = voice[:N]
    vl = mv.lufs(v[np.abs(v) > 1e-4]) if np.any(np.abs(v) > 1e-4) else -16.0
    # voice activity envelope for ducking (50 ms RMS, 0.25 s release)
    hop = SR // 20; rms = np.sqrt(np.convolve(v ** 2, np.ones(hop) / hop, "same")); act = (rms > 10 ** (-40 / 20)).astype(float)
    k = int(0.25 * SR); act = np.convolve(act, np.ones(k) / k, "same").clip(0, 1)
    music = np.zeros(N)
    for c in plan.get("music", []):
        x = load(fp(c["file"])); s, e = c.get("start", 0), min(c.get("end", total), total); L = int((e - s) * SR)
        x = np.tile(x, int(np.ceil(L / max(1, len(x)))) + 1)[:L]; fd = min(int(1.5 * SR), L // 3)
        if fd > 0: x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd)
        x = gain_to(x, vl - a.bed_lu + c.get("gain", 0)); place(music, x, s)
    music *= 10 ** (-4 * act / 20)
    if np.any(np.abs(music) > 1e-5):  # final bed level is measured AFTER ducking, where the viewer hears it
        music *= 10 ** ((vl - a.bed_lu - mv.lufs(music[np.abs(music) > 1e-5])) / 20)
    amb = np.zeros(N)
    for sh in plan["shots"]:
        if not sh.get("amb"): continue
        x = load(fp(sh["amb"])); L = int((sh["end"] - sh["start"] + 0.3) * SR); x = np.tile(x, int(np.ceil(L / len(x))) + 1)[:L]
        fd = min(int(0.15 * SR), L // 4); x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd)
        place(amb, gain_to(x, vl - a.amb_lu + sh.get("amb_gain", 0)), sh["start"])
    sfx = np.zeros(N)
    for sh in plan["shots"]:
        for ev in sh.get("sfx", []):
            x = load(fp(ev["file"])); x = gain_to(x, vl - 6 + ev.get("gain", 0)); place(sfx, x, sh["start"] + ev["t"])
    mix = v + music + amb + sfx
    mix = mv.compress(mix); mix = gain_to(mix, -14.0); mix = mv.limit(mix, -1.5); mix = gain_to(mix, -14.0); mix = mv.limit(mix, -1.5)
    out = fp(a.out); mv.save(out, mix)
    m_l = mv.lufs(music[np.abs(music) > 1e-5]) if np.any(np.abs(music) > 1e-5) else float("nan")
    print(f"mix {total:.1f}s -> {out}: voice {vl:.1f} LUFS, music bed {m_l:.1f} LUFS after ducking ({vl - m_l:.1f} LU under), final {mv.lufs(mix):.1f} LUFS")

if __name__ == "__main__":
    main()
