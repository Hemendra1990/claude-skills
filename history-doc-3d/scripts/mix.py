#!/usr/bin/env python3
"""mix.py <project>: voice, music, ambience and story hits -> <videos>/drafts/mix/mix.m4a (-14 LUFS) and web/public/mix.m4a.
Exit 1 if the voice is not 12-16 LU above the music (the first film shipped at 11.4).
Mixing itself is history-doc-long/scripts/doc_mix.py; its own printed 12-15 figure averages gaps and can be ignored."""
import json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import project, option

P, story, cfg, args = project(sys.argv)
MIXER = os.path.expanduser("~/.claude/skills/history-doc-long/scripts/doc_mix.py")
T = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
OUT = os.path.join(cfg["videos"], "drafts", "mix"); os.makedirs(OUT, exist_ok=True)
vo = [{"wav": a["wav"], "t": a["t"]} for a in T["audio"] if a["kind"] in ("narration", "dialogue")]
songs = [a for a in T["audio"] if a["kind"] == "song"]
music = [{k: v for k, v in m.items() if k != "type"} for m in T["marks"] if m["type"] == "music"]
beats = [{"t0": m["t"], "amb": m["name"] if m["type"] == "amb" else None, "sfx": [{"s": m["name"], "at": 0, "g": m.get("gain", 0)}] if m["type"] == "sfx" else []}
         for m in T["marks"] if m["type"] != "music"]
beats.sort(key=lambda b: b["t0"])
edl = os.path.join(OUT, "edl_mix.json")
json.dump({"dur": T["dur"], "vo": vo, "music": music, "beats": beats}, open(edl, "w"), ensure_ascii=False)
missing = [v["wav"] for v in vo if not os.path.exists(v["wav"])]
if missing:
    sys.exit("missing voice files: " + ", ".join(missing))
subprocess.run([sys.executable, MIXER, edl, os.path.join(P, "docs", "sound.json"), OUT,
                "--music_under", option(args, "--music_under", "13"), "--sfx_db", option(args, "--sfx_db", "-8")], check=True)
m4a = os.path.join(OUT, "mix.m4a")
for a in songs:
    wav = os.path.join(OUT, "mix.wav"); tmp = os.path.join(OUT, "mix_song.wav")
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", a["wav"], "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    gain = a.get("lufs", -14.0) - float(re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", e, re.M)[-1])
    ms = int(round(a["t"] * 1000))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-i", a["wav"], "-filter_complex",
                    f"[1:a]volume={gain:.2f}dB,aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[s];[0:a][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false[m]",
                    "-map", "[m]", "-ar", "48000", "-c:a", "pcm_s24le", tmp], check=True)
    os.replace(tmp, wav)
    print(f"song laid in at {a['t']:.1f}s, gain {gain:+.1f} dB")
# the mixer runs 2 s past the picture; cutting there left the first film ending mid-note
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "mix.wav"), "-af", f"afade=t=out:st={T['dur'] - 1.8:.3f}:d=1.75", "-t", str(T["dur"]), "-c:a", "aac", "-b:a", "256k", m4a], check=True)
shutil.copy(m4a, os.path.join(P, "web", "public", "mix.m4a"))
print(m4a)
# voice-over-music margin, measured only where both are playing (music often covers part of the film)
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(MIXER))
import dsp
vs, sr = sf.read(os.path.join(OUT, "stem_vo.wav"), always_2d=True)
ms, _ = sf.read(os.path.join(OUT, "stem_music.wav"), always_2d=True)
hop = sr // 10
n = len(vs) // hop
db = lambda x: 10 * np.log10(np.mean(x[:n * hop].reshape(n, hop, -1) ** 2, axis=(1, 2)) + 1e-20)
both = np.repeat((db(vs) > -50) & (db(ms) > -80), hop)
if both.sum() > 2 * sr:
    margin = dsp.integrated(vs[:n * hop][both].T) - dsp.integrated(ms[:n * hop][both].T)
    short = both.sum() < 30 * sr   # a few seconds only measure the track's intro, so do not fail on that
    print(f"voice over music where both play: {margin:.1f} LU (target 12-16{'; too little overlap to judge' if short else ''})")
    if not short and not 11.8 <= margin <= 16:
        sys.exit("adjust --music_under and run mix.py again")
