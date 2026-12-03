#!/usr/bin/env python3
"""Audition ElevenLabs library voices for each role: same lines per candidate, word-checked, one labelled reel to pick by ear.

usage: eleven_audition.py cands.json OUT_DIR [--lang hi]
cands.json: {"NARRATOR": {"lines": [["calm", "text"], ["angry", "text"]], "voices": {"Neel": "q4KoKwFyTWQ0Fvvsl9LW", ...}}, ...}
A line's mood ("angry", "whisper", "calm") becomes the v4 audio tag. Prints credits before and after (Starter plan: watch them).
Writes OUT_DIR/<ROLE>__<name>__<k>.wav, OUT_DIR/reel_<ROLE>.wav + .txt (start time of each voice)."""
import argparse, importlib.util, json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
def _load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(H, n + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
fv = _load("film_voice"); el = fv.eleven; mv = fv.mv

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cands"); ap.add_argument("out"); ap.add_argument("--lang", default="hi"); a = ap.parse_args()
    C = json.load(open(a.cands)); os.makedirs(a.out, exist_ok=True)
    u0, lim, tier = el.credits(); print(f"credits before: {u0} of {lim} ({tier})")
    SR = mv.SR; t = np.arange(int(0.12 * SR)) / SR; beep = 0.15 * np.sin(2 * np.pi * 880 * t) * np.hanning(len(t)); gap = np.zeros(int(0.45 * SR))
    for role, spec in C.items():
        files, parts, idx, cur = [], [], [], 0.0
        for name, vid in spec["voices"].items():
            parts += [beep, beep * 0, beep, gap]; cur += 3 * len(beep) / SR + 0.45; idx.append(f"{cur:6.1f}s  {name}  ({vid})")
            for k, (mood, text) in enumerate(spec["lines"]):
                f = os.path.join(a.out, f"{role}__{name}__{k}.wav")
                if not os.path.exists(f):
                    el.gen(text, vid, f, lang=a.lang, mood="" if mood == "calm" else mood, seed=512)
                files.append((f, text)); y = mv.load(f); y = y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * 0.08; parts += [y, gap]; cur += len(y) / SR + 0.45
        heard = fv.asr([f for f, _ in files], a.lang)
        for f, text in files:
            print(f"{os.path.basename(f):42s} match {fv.match(text, heard.get(f, ''), a.lang):.2f} {fv.f0_of(mv.load(f)):5.0f}Hz | {heard.get(f, '')[:50]}")
        mv.save(os.path.join(a.out, f"reel_{role}.wav"), np.clip(np.concatenate(parts), -0.98, 0.98))
        open(os.path.join(a.out, f"reel_{role}.txt"), "w").write(f"{role} audition (double beep before each voice)\n" + "\n".join(idx) + "\n")
    u1, lim, _ = el.credits(); print(f"credits after: {u1} of {lim} (this audition used {u1 - u0})")

if __name__ == "__main__":
    main()
