#!/usr/bin/env python3
"""pace.py: time-stretch the recorded takes (pitch kept) and point voice/lines.json at the faster files.
Originals stay in voice/lines/<id>.wav; faster copies go to voice/fast/<id>.wav; lines.raw.json is the untouched backup.
Safe to run again after voice.py re-records a line (it re-stretches any entry whose wav is not already a fast copy)."""
import json, os, shutil, subprocess, sys
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAST = {"narration": 1.12, "dialogue": 1.06}
L = json.load(open(os.path.join(P, "voice", "lines.json")))
story = json.load(open(os.path.join(P, "docs", "story.json")))
kind = {s["id"]: s["kind"] for s in story["scenes"]}
raw = os.path.join(P, "voice", "lines.raw.json")
os.makedirs(os.path.join(P, "voice", "fast"), exist_ok=True)
if not os.path.exists(raw):
    shutil.copy(os.path.join(P, "voice", "lines.json"), raw)
R = json.load(open(raw))
for sid, e in L.items():
    k = kind.get(sid)
    if k not in FAST:
        continue
    src = e.get("raw") or e["wav"]
    if "/voice/fast/" in src:
        continue
    f = FAST[k]; dst = os.path.join(P, "voice", "fast", sid + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter:a", f"atempo={f}", "-ar", "48000", "-c:a", "pcm_s16le", dst], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst], capture_output=True, text=True, check=True).stdout)
    e["raw"], e["rawdur"], e["wav"], e["dur"], e["tempo"] = src, e.get("rawdur", e["dur"]), dst, round(dur, 3), f
tot0 = sum(e.get("rawdur", e["dur"]) for e in L.values()); tot1 = sum(e["dur"] for e in L.values())
json.dump(L, open(os.path.join(P, "voice", "lines.json"), "w"), ensure_ascii=False, indent=1)
print(f"voice {tot0:.1f}s -> {tot1:.1f}s ({tot0 - tot1:.1f}s saved)")
