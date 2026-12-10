#!/usr/bin/env python3
"""qa.py <project> <film.mp4>: measure the rendered file (size, length, loudness, black, freeze, silence). Exit 1 on failure."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import project

P, story, cfg, args = project(sys.argv)
film = args[0]
T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", film], capture_output=True, text=True, check=True).stdout)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
dur = float(info["format"]["duration"])
bad = []
print(f"{v['width']}x{v['height']} {v['r_frame_rate']} fps, {dur:.1f} s, {int(info['format']['size']) / 1e6:.0f} MB")
if abs(dur - T["dur"]) > 1.0:
    bad.append(f"length {dur:.1f} s but the timeline is {T['dur']:.1f} s")
if not a:
    bad.append("no audio stream")


def ff(*f):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", film, *f, "-f", "null", "-"], capture_output=True, text=True).stderr


pic = ff("-an", "-vf", "blackdetect=d=0.5:pix_th=0.08,freezedetect=n=-55dB:d=4")
dips = [(o["t0"], o["t1"]) for o in T["over"] if o["type"] == "dip"]
for s, e in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", pic):
    if not any(float(s) < b and float(e) > a_ for a_, b in dips):
        bad.append(f"black picture {float(s):.1f}-{float(e):.1f} s")
for s in re.findall(r"freeze_start: ([\d.]+)", pic):
    bad.append(f"picture frozen from {float(s):.1f} s (4 s or more)")
if a:
    snd = ff("-vn", "-af", "silencedetect=n=-50dB:d=3,ebur128=peak=true:framelog=quiet")
    tail = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-sseof", "-0.1", "-i", film, "-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    end = re.search(r"mean_volume: (-?[\d.]+) dB", tail)
    if end and float(end.group(1)) > -40:
        bad.append(f"sound is cut off at the end ({end.group(1)} dB in the last 0.1 s); fade it out")
    for s in re.findall(r"silence_start: ([\d.]+)", snd):
        if float(s) < dur - 4:
            bad.append(f"silence from {float(s):.1f} s")
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", snd)[-1]); tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", snd)[-1])
    print(f"loudness {i} LUFS, true peak {tp} dBTP")
    if not -15 <= i <= -13:
        bad.append(f"loudness {i} LUFS (target -14 +/- 1)")
    if tp > -0.9:
        bad.append(f"true peak {tp} dBTP (limit -1)")
for b in bad:
    print("FAIL", b)
print("PASS" if not bad else f"{len(bad)} failures")
sys.exit(1 if bad else 0)
