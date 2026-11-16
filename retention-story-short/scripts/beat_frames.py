#!/usr/bin/env python3
"""Visual gate frame pack: one full-size frame per spoken line (two for long lines), the first 2 s at 0/0.5/1/1.5/2 s,
the last frame, a contact sheet, and a checklist file for the reviewer. See references/visual_gate.md.

usage: beat_frames.py FINAL.mp4 VOICE_DIR OUT_DIR [--width 1080]
  VOICE_DIR holds lines.json + words.json from make_voice.py (times are seconds from the start of the video).
"""
import json, os, subprocess, sys

def frame(src, t, out, width):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, t):.3f}", "-i", src, "-frames:v", "1",
                    "-vf", f"scale={width}:-2", "-q:v", "3", out], check=True)

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) < 3:
        print(__doc__); sys.exit(1)
    src, vdir, out = a[0], a[1], a[2]
    width = int(sys.argv[sys.argv.index("--width") + 1]) if "--width" in sys.argv else 1080
    os.makedirs(out, exist_ok=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).decode())
    words = json.load(open(os.path.join(vdir, "words.json")))
    lines = {}
    for w in words:
        lines.setdefault(w["line"], []).append(w)
    shots = [(t, f"open {t:.1f}s", "") for t in (0.0, 0.5, 1.0, 1.5, 2.0)]
    for i in sorted(lines):
        ws = lines[i]; s, e = ws[0]["start"], ws[-1]["end"]; text = " ".join(w["word"] for w in ws)
        picks = [(s + e) / 2] if e - s < 3.5 else [s + (e - s) * 0.3, s + (e - s) * 0.75]
        for k, t in enumerate(picks):
            shots.append((t, f"line {i + 1}" + (f" ({'ab'[k]})" if len(picks) > 1 else ""), text))
    shots.append((dur - 0.05, "last frame", ""))
    rows = ["# Visual gate checklist", f"source: {src}", "",
            "For EVERY frame answer each item of references/visual_gate.md (A-M). Write PASS or the defect and the fix.", ""]
    names = []
    for n, (t, label, text) in enumerate(shots):
        name = f"v{n:02d}_{t:05.2f}s.jpg"; frame(src, t, os.path.join(out, name), width); names.append(name)
        rows += [f"## {name}  ({label})", f"line: {text}" if text else "", "- verdict: ", ""]
    open(os.path.join(out, "CHECKLIST.md"), "w").write("\n".join(rows))
    # contact sheet (270 x 480 tiles) is for the overview only; judge defects on the full-size frames, never on the sheet
    cols = 8
    inputs = []
    for nm in names:
        inputs += ["-i", os.path.join(out, nm)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex",
                    "".join(f"[{i}:v]scale=270:480[s{i}];" for i in range(len(names))) +
                    "".join(f"[s{i}]" for i in range(len(names))) + f"xstack=inputs={len(names)}:layout=" +
                    "|".join(f"{(i % cols) * 270}_{(i // cols) * 480}" for i in range(len(names))) + ":fill=black",
                    os.path.join(out, "sheet.jpg")], check=True)
    print(f"{len(names)} frames -> {out} (CHECKLIST.md, sheet.jpg)")

if __name__ == "__main__":
    main()
