#!/usr/bin/env python3
"""gen_sfx.py name "prompt" seconds [influence] [loop]: one ElevenLabs sound-effects generation (SFX only, no music/voice),
saved as voice/sfx/<name>.wav (48 kHz stereo) and logged with its credit cost in voice/sfx/gen_log.jsonl.
Key comes from cartoon/.env (never printed)."""
import json, os, subprocess, sys, time
from dotenv import load_dotenv
load_dotenv("/Volumes/Learning/KevitChannel2DAnimation/cartoon/.env")
from elevenlabs.client import ElevenLabs
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch"
name, prompt, secs = sys.argv[1], sys.argv[2], float(sys.argv[3])
infl = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
loop = (sys.argv[5] == "loop") if len(sys.argv) > 5 else False
c = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])
before = c.user.subscription.get().character_count
kw = dict(text=prompt, duration_seconds=secs, prompt_influence=infl)
if loop: kw["loop"] = True
audio = b"".join(c.text_to_sound_effects.convert(**kw))
after = c.user.subscription.get().character_count
out = os.path.join(P, "voice", "sfx"); os.makedirs(out, exist_ok=True)
raw = os.path.join(out, name + ".gen.mp3"); open(raw, "wb").write(audio)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", "48000", "-ac", "2", os.path.join(out, name + ".wav")], check=True)
os.remove(raw)
rec = {"name": name, "prompt": prompt, "secs": secs, "influence": infl, "loop": loop, "credits": after - before, "total_used": after, "date": time.strftime("%Y-%m-%d")}
open(os.path.join(out, "gen_log.jsonl"), "a").write(json.dumps(rec, ensure_ascii=False) + "\n")
print(f"{name}: {after - before} credits (used now {after})")
