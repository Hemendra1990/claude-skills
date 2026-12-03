#!/usr/bin/env python3
"""Design a character voice in VoiceStudio, then lock it as a clone profile so every line sounds like the same person.
A design voice re-rolls the speaker on every /generate call (seen: 83-228 Hz in one script), so long videos need locked clones.

  1) audition:  make_character_voice.py audition --name hume --instruct "male, middle-aged, low pitch, british accent" \
                  --text "A fourteen-feet thick wall of thorns. Nothing could get through." [--seeds 4] [--out voices]
     -> voices/hume/sample_<seed>.wav + report (duration, pitch, ASR match). Play them to the producer.
  2) lock:      make_character_voice.py lock --name hume --seed 1042 [--label "Hume (EN) Locked"] [--out voices]
     -> creates a clone profile from that sample, prints its id and adds it to voices/cast.json
Only design our own synthetic voices. Never clone a real person's voice."""
import argparse, json, os, subprocess, sys
import numpy as np

API = "localhost:3900"
ASR_PY = os.path.expanduser("~/.cache/retention-short-venv/bin/python")  # old elephants-bees-short/asr-venv is gone

NUMW = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million and".split())
def words_nonum(t):
    """lower-case words with every number removed, so a spelled number and Whisper's digits compare as equal"""
    import re
    return [w for w in re.findall(r"[a-z0-9']+", t.lower().replace("-", " ")) if not w.isdigit() and w not in NUMW]
def match(a, b):
    import difflib
    return difflib.SequenceMatcher(None, words_nonum(a), words_nonum(b)).ratio()

def gen(text, instruct, seed, speed, out):
    code = subprocess.run(["curl", "-s", "-m", "900", "-X", "POST", f"{API}/generate", "-F", "engine=omnivoice", "-F", f"text={text}", "-F", "language=en", "-F", f"instruct={instruct}",
                           "-F", f"seed={seed}", "-F", "num_step=32", "-F", f"speed={speed}", "-o", out, "-w", "%{http_code}"], capture_output=True, text=True).stdout
    if code != "200": sys.exit(f"/generate failed HTTP {code}: is VoiceStudio running? curl {API}/health")

def pitch(path):
    import librosa
    y, _ = librosa.load(path, sr=16000); p, v, _ = librosa.pyin(y, fmin=65, fmax=450, sr=16000, frame_length=1024)
    q = p[~np.isnan(p)]; return len(y) / 16000, float(np.median(q)) if len(q) else 0.0, float(v.mean())

def asr(paths):
    code = "import json,sys\nfrom faster_whisper import WhisperModel\nm=WhisperModel('small',device='cpu',compute_type='int8')\nimport numpy,subprocess\nld=lambda f: numpy.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,dtype='float32')\nprint(json.dumps({f:' '.join(s.text for s in m.transcribe(ld(f),language='en',beam_size=5)[0]) for f in sys.argv[1:]}))"
    out = subprocess.run([ASR_PY, "-c", code, *paths], capture_output=True, text=True).stdout.strip().splitlines()
    return json.loads(out[-1]) if out else {}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["audition", "lock"]); ap.add_argument("--name", required=True)
    ap.add_argument("--instruct", default=""); ap.add_argument("--text", default=""); ap.add_argument("--seeds", type=int, default=4); ap.add_argument("--seed", type=int)
    ap.add_argument("--speed", type=float, default=1.0); ap.add_argument("--label"); ap.add_argument("--out", default="voices"); a = ap.parse_args()
    d = os.path.join(a.out, a.name); os.makedirs(d, exist_ok=True); meta_p = os.path.join(d, "audition.json")
    if a.mode == "audition":
        if not a.instruct or not a.text: sys.exit("audition needs --instruct and --text (10-15 s of speech in the character's attitude)")
        seeds = [42 + 1000 * k for k in range(a.seeds)]; files = []
        for s in seeds:
            f = os.path.join(d, f"sample_{s}.wav"); gen(a.text, a.instruct, s, a.speed, f); files.append(f)
        heard = asr(files); rows = []
        import difflib
        for s, f in zip(seeds, files):
            dur, f0, vo = pitch(f); m = match(a.text, heard.get(f, ""))
            rows.append({"seed": s, "file": f, "sec": round(dur, 1), "f0": round(f0), "voiced": round(vo * 100), "match": round(m, 2), "heard": heard.get(f, "").strip()})
            print(f"seed {s}: {dur:.1f}s  f0 {f0:.0f} Hz  voiced {vo*100:.0f}%  match {m:.2f}  | {heard.get(f, '').strip()[:80]}")
        json.dump({"name": a.name, "instruct": a.instruct, "text": a.text, "speed": a.speed, "takes": rows}, open(meta_p, "w"), indent=1)
        print(f"\nPlay the samples in {d}/ to the producer, then: make_character_voice.py lock --name {a.name} --seed <seed>")
    else:
        meta = json.load(open(meta_p)); take = next((t for t in meta["takes"] if t["seed"] == a.seed), None)
        if not take: sys.exit(f"no audition take with seed {a.seed} in {meta_p}")
        label = a.label or f"{a.name.title()} (EN) Locked"
        res = subprocess.run(["curl", "-s", "-X", "POST", f"{API}/profiles", "-F", f"name={label}", "-F", f"ref_audio=@{take['file']}", "-F", f"ref_text={meta['text']}",
                              "-F", "kind=clone", "-F", "language=English", "-F", "seed=512"], capture_output=True, text=True).stdout
        try: pid = json.loads(res)["id"]
        except Exception: sys.exit(f"profile creation failed: {res[:300]}")
        cast_p = os.path.join(a.out, "cast.json"); cast = json.load(open(cast_p)) if os.path.exists(cast_p) else {}
        cast[a.name.upper()] = {"profile": pid, "seed": 512, "speed": meta["speed"], "f0": take["f0"], "label": label}
        json.dump(cast, open(cast_p, "w"), indent=1); print(f"locked {label}: profile {pid} -> {cast_p}")

if __name__ == "__main__":
    main()
