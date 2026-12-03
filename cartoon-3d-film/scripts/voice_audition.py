#!/usr/bin/env python3
"""Audition character voices for a dialogue film and lock each candidate as a clone profile, so the reel the producer hears is
the voice the film will really use.

usage: voice_audition.py CANDS.json OUT_DIR [--lang hi] [--tempo 1.15] [--only ROLE,ROLE]

CANDS.json  {"CHINTU": {"ref_text": "10-15 s of the character's own lines, in their attitude",
                        "test_text": "a different real line (what the reel plays)",
                        "cands": [{"key": "A", "profile": "5c832764", "speed": 1.0},          # an existing VoiceStudio profile
                                  {"key": "B", "instruct": "male, teenager, high pitch, indian accent"}]}, ...}
For every candidate:
  1. a design voice (a profile of kind "design", or an "instruct" string) re-rolls the speaker on every generation, so it is
     generated once on ref_text and that take is locked as a clone profile ("<prefix> ROLE key"); clone profiles are used as they are
  2. the locked voice then reads test_text, the take is checked by speech recognition, measured (pitch, words per second),
     and a tempo copy is written (the producer has asked for faster dialogue before)
Writes OUT_DIR/ROLE/key_{ref,test,test_tempo}.wav and OUT_DIR/auditions.json (profile id, f0, match, words/s per candidate).
Only our own synthetic voices: never clone a real person."""
import argparse, difflib, json, os, re, subprocess, sys
import numpy as np

API = "localhost:3900"
ASR_PY = os.path.expanduser("~/.cache/retention-short-venv/bin/python")  # old elephants-bees-short/asr-venv is gone
LANG = {"hi": ("Hindi", "large-v3-turbo"), "en": ("English", "small")}

def norm(t, lang):
    """letters only; Hindi is compared leniently (nukta, chandrabindu, long/short vowel marks vary between writers and Whisper)"""
    if lang == "hi":
        t = re.sub(r"[^ऀ-ॿ]", "", t)
        for a, b in [("़", ""), ("ँ", "ं"), ("ी", "ि"), ("ू", "ु"), ("ई", "इ"), ("ऊ", "उ"), ("ॉ", "ा"), ("ऑ", "आ"), ("।", "")]: t = t.replace(a, b)
        return t
    return re.sub(r"[^a-z0-9]", "", t.lower())
def match(a, b, lang): return difflib.SequenceMatcher(None, norm(a, lang), norm(b, lang)).ratio()

def curl(*args):
    return subprocess.run(["curl", "-s", "-m", "900", *args], capture_output=True, text=True).stdout

def gen(text, out, lang, seed=512, speed=1.0, profile=None, instruct=None):
    a = ["-X", "POST", f"{API}/generate", "-F", "engine=omnivoice", "-F", f"text={text}", "-F", f"language={lang}", "-F", f"seed={seed}", "-F", "num_step=32", "-F", f"speed={speed}", "-o", out, "-w", "%{http_code}"]
    a += ["-F", f"profile_id={profile}"] if profile else ["-F", f"instruct={instruct}"]
    code = curl(*a)
    if code != "200": sys.exit(f"/generate failed HTTP {code}: is VoiceStudio running? curl {API}/health")

def asr(paths, lang):
    code = ("import json,sys\nfrom faster_whisper import WhisperModel\n"
            f"m=WhisperModel('{LANG[lang][1]}',device='cpu',compute_type='int8',download_root='/Users/hemendra/.cache/huggingface/hub')\n"
            "import numpy,subprocess\nld=lambda f: numpy.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,dtype='float32')\n"
            f"print(json.dumps({{f:' '.join(s.text for s in m.transcribe(ld(f),language='{lang}',beam_size=5)[0]) for f in sys.argv[1:]}}))")
    out = subprocess.run([ASR_PY, "-c", code, *paths], capture_output=True, text=True).stdout.strip().splitlines()
    return json.loads(out[-1]) if out else {}

def measure(path):
    import librosa
    y, _ = librosa.load(path, sr=16000); p, v, _ = librosa.pyin(y, fmin=65, fmax=520, sr=16000, frame_length=1024)
    q = p[~np.isnan(p)]; iv = librosa.effects.split(y, top_db=34); spoken = sum(b - a for a, b in iv) / 16000
    return len(y) / 16000, spoken, float(np.median(q)) if len(q) else 0.0

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cands"); ap.add_argument("out"); ap.add_argument("--lang", default="hi"); ap.add_argument("--tempo", type=float, default=1.15)
    ap.add_argument("--only", default=""); ap.add_argument("--prefix", default="Film"); a = ap.parse_args()
    C = json.load(open(a.cands, encoding="utf8")); only = {x for x in a.only.split(",") if x}
    profs = {p["id"]: p for p in json.loads(curl(f"{API}/profiles"))}
    byname = {p["name"]: p["id"] for p in profs.values()}
    res_p = os.path.join(a.out, "auditions.json"); res = json.load(open(res_p, encoding="utf8")) if os.path.exists(res_p) else {}
    for role, R in C.items():
        if only and role not in only: continue
        d = os.path.join(a.out, role); os.makedirs(d, exist_ok=True); res.setdefault(role, {})
        for c in R["cands"]:
            k = c["key"]; ref, test, fast = (os.path.join(d, f"{k}_{n}.wav") for n in ("ref", "test", "test_tempo"))
            pid = c.get("profile"); design = bool(c.get("instruct")) or (pid in profs and profs[pid].get("kind") == "design")
            if design:
                label = f"{a.prefix} {role.title()} {k}"
                if label in byname: pid = byname[label]
                else:
                    # a design take can come back as noise or a rushed mumble: check the reference by ASR and re-roll the seed until it is clean
                    for attempt in range(5):
                        seed = c.get("seed", 42) + 1000 * attempt
                        gen(R["ref_text"], ref, a.lang, seed=seed, speed=c.get("speed", 1.0), profile=c.get("profile"), instruct=c.get("instruct"))
                        m = match(R["ref_text"], asr([ref], a.lang).get(ref, ""), a.lang)
                        print(f"  {role} {k} reference seed {seed}: match {m:.2f}", flush=True)
                        if m >= 0.85: break
                    else: print(f"  {role} {k}: no clean reference in 5 seeds, skipped", flush=True); continue
                    r = curl("-X", "POST", f"{API}/profiles", "-F", f"name={label}", "-F", f"ref_audio=@{ref}", "-F", f"ref_text={R['ref_text']}", "-F", "kind=clone", "-F", f"language={LANG[a.lang][0]}", "-F", "seed=512")
                    try: pid = json.loads(r)["id"]; byname[label] = pid
                    except Exception: sys.exit(f"profile creation failed for {label}: {r[:300]}")
            gen(R["test_text"], test, a.lang, seed=512, speed=c.get("speed", 1.0), profile=pid)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", test, "-af", f"atempo={a.tempo}", fast], check=True)
            heard = asr([test], a.lang).get(test, ""); dur, spoken, f0 = measure(test); nw = len(R["test_text"].split())
            res[role][k] = {"profile": pid, "source": c.get("instruct") or c.get("profile"), "speed": c.get("speed", 1.0), "f0": round(f0), "sec": round(dur, 2),
                            "wps": round(nw / max(0.1, spoken), 2), "wps_tempo": round(nw / max(0.1, spoken) * a.tempo, 2), "match": round(match(R["test_text"], heard, a.lang), 2), "heard": heard.strip()}
            print(f"{role} {k}: profile {pid}  f0 {f0:.0f} Hz  {res[role][k]['wps']} w/s ({res[role][k]['wps_tempo']} at tempo {a.tempo})  match {res[role][k]['match']}  | {heard.strip()[:70]}", flush=True)
            json.dump(res, open(res_p, "w", encoding="utf8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
