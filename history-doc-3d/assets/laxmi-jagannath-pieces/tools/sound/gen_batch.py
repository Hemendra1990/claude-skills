#!/usr/bin/env python3
"""gen_batch.py jobs.json [workers]: runs gen_sfx-style ElevenLabs SOUND-EFFECT generations (no music, voice or transcription
service) from a list of {name, prompt, secs, influence, loop}. Skips names whose wav exists. Logs credits estimate (11 credits/s measured)."""
import json, os, subprocess, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
load_dotenv("/Volumes/Learning/KevitChannel2DAnimation/cartoon/.env")
from elevenlabs.client import ElevenLabs
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/laxmi-jagannath-untold"
out = os.path.join(P, "voice", "sfx")
c = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])
jobs = json.load(open(sys.argv[1])); workers = int(sys.argv[2]) if len(sys.argv) > 2 else 3
lock = threading.Lock()
def run(j):
    name = j["name"]
    if os.path.exists(os.path.join(out, name + ".wav")) and not j.get("redo"):
        print("skip", name); return
    kw = dict(text=j["prompt"], duration_seconds=float(j["secs"]), prompt_influence=float(j.get("influence", 0.5)))
    if j.get("loop"): kw["loop"] = True
    for attempt in range(3):
        try:
            audio = b"".join(c.text_to_sound_effects.convert(**kw)); break
        except Exception as e:
            print(name, "error", type(e).__name__, str(e)[:160].replace(os.environ["ELEVENLABS_API_KEY"], "***")); audio = None; time.sleep(3)
    if not audio: return
    raw = os.path.join(out, name + ".gen.mp3"); open(raw, "wb").write(audio)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", "48000", "-ac", "2", os.path.join(out, name + ".wav")], check=True)
    os.remove(raw)
    rec = {"name": name, "prompt": j["prompt"], "secs": j["secs"], "influence": j.get("influence", 0.5), "loop": bool(j.get("loop")), "credits_est": round(11 * float(j["secs"])), "date": time.strftime("%Y-%m-%d")}
    with lock:
        open(os.path.join(out, "gen_log.jsonl"), "a").write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("done", name, rec["credits_est"])
with ThreadPoolExecutor(workers) as ex: list(ex.map(run, jobs))
