#!/usr/bin/env python3
"""voice.py <project> [--dry | --guide] [--only S002,S007] [--bump] [--no-check]
Records every narration and dialogue line with ElevenLabs eleven_v4, then transcribes each take (Scribe v2) and compares.
  --dry     characters to be spoken, no credits
  --guide   silent-voice placeholders with estimated lengths (previz and draft staging before credits are spent)
Existing takes are kept unless the spoken text changed. A take with a rejected word is re-rolled twice with new seeds."""
import difflib, importlib.util, json, os, re, subprocess, sys, unicodedata, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import project, spoken_text, voice_of, has_word, option

HELPER = os.path.expanduser("~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py")   # reads the key from its .env
STT_LANG = {"or": "ori", "hi": "hin", "en": "eng"}
MOOD = {"amazed": "excited", "mocking": "mocking", "puzzled": "curious", "warm": "warmly", "knowing": "knowingly",
        "whisper": "whispers", "hushed": "whispers", "laughing": "laughs"}


def helper():
    sp = importlib.util.spec_from_file_location("eleven_tts", HELPER)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def run(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True)


def dur(p):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p).stdout)


def finish(raw, out, pitch, target=-20.0):
    """trim, cap long pauses, shift pitch+formants (keeps duration), then set loudness"""
    chain = ["silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.03",
             "areverse", "silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.08", "areverse",
             "silenceremove=stop_periods=-1:stop_threshold=-46dB:stop_duration=0.45:stop_silence=0.32"]
    if abs(pitch - 1) > 1e-3:
        chain += [f"asetrate={int(48000 * pitch)}", "aresample=48000", f"atempo={1 / pitch:.5f}"]
    tmp = out + ".tmp.wav"
    run("ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ",".join(chain), "-ac", "1", "-ar", "48000", tmp)
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", e, re.M)
    gain = target - float(m[-1]) if m and float(m[-1]) > -60 else 0.0
    run("ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false,afade=t=in:d=0.01", out)
    os.remove(tmp)


def guide(out, text):
    """quiet syllable-rate hum: the right length, and loud enough for the mouths to move"""
    secs = len(text.split()) * 0.42 + 0.3
    run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=frequency=180:sample_rate=48000:duration={secs:.2f}",
        "-af", "tremolo=f=4.5:d=0.9,volume=-14dB", "-ac", "1", out)


def norm(s):
    s = unicodedata.normalize("NFC", s).replace("‌", "").replace("‍", "")
    s = re.sub(r"\[[^\]]*\]", " ", s)
    return " ".join("".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in s).lower().split())


def judge(story, want, heard):
    score = difflib.SequenceMatcher(None, norm(want), norm(heard)).ratio()
    bad = [b for w in story.get("watch", []) for b in w["reject"] if has_word(heard, b)]
    return round(score, 2), bad


def main():
    P, story, cfg, args = project(sys.argv)
    only = set(option(args, "--only", "").split(",")) - {""}
    items = [s for s in story["scenes"] if s["kind"] in ("narration", "dialogue")]
    out_dir = os.path.join(P, "voice", "lines"); os.makedirs(out_dir, exist_ok=True)
    meta_p = os.path.join(P, "voice", "lines.json")
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    chars = sum(len(spoken_text(story, s)) for s in items)
    print(f"{len(items)} lines, {chars} characters (about {int(chars * 0.5)} ElevenLabs credits on eleven_v4)")
    if "--dry" in args:
        return
    is_guide = "--guide" in args
    el = None
    flagged = []
    for n, s in enumerate(items):
        sid, who = s["id"], s.get("who", "narrator")
        if only and sid not in only:
            continue
        say = spoken_text(story, s)
        wav = os.path.join(out_dir, sid + ".wav")
        old = meta.get(sid, {})
        if is_guide:
            if old and not old.get("guide") and old.get("say") == say and os.path.exists(old.get("wav", "")):
                continue                                          # never overwrite a real take with a placeholder
            guide(wav, say)
            meta[sid] = {"who": who, "text": s["text"], "say": say, "dur": round(dur(wav), 3), "wav": wav, "guide": True}
            continue
        v = voice_of(story, cfg, who)
        raw = os.path.join(out_dir, sid + "_raw.wav")
        redo = bool(only) or old.get("guide") or old.get("say") != say or not os.path.exists(raw)
        seed = old.get("seed", 512) + (1000 if "--bump" in args else 0)
        tries = 0
        while True:
            if redo:
                el = el or helper()
                mood = s.get("voice_mood", s.get("mood", "")).split(",")[0].strip().lower()
                el.gen(say, v["voice"], raw, lang=story["lang"], mood=MOOD.get(mood, mood), seed=seed, stability=v.get("stability", 0.45), model="eleven_v4",
                       prev_text=items[n - 1]["text"] if n and who.startswith("narrator") and items[n - 1].get("who", "narrator") == who else None)
            pitch = v.get("pitch", 1.0)
            if redo or not os.path.exists(wav) or old.get("pitch", pitch) != pitch:
                finish(raw, wav, pitch)
            m = {"who": who, "text": s["text"], "say": say, "dur": round(dur(wav), 3), "wav": wav, "seed": seed, "pitch": pitch}
            if "--no-check" in args:
                break
            if not redo and "score" in old:                       # unchanged take, already checked
                m.update({k: old[k] for k in ("heard", "score", "bad") if k in old})
                break
            el = el or helper()
            with open(wav, "rb") as f:
                heard = el.client().speech_to_text.convert(file=f, model_id="scribe_v2", language_code=STT_LANG[story["lang"]]).text
            score, bad = judge(story, say, heard)
            m.update(heard=heard, score=score, bad=bad)
            if (not bad and score >= 0.6) or tries >= 2:
                break
            tries += 1; seed += 1000; redo = True
            print(f"{sid} re-roll {tries}: heard {heard!r}")
        meta[sid] = m
        json.dump(meta, open(meta_p, "w"), ensure_ascii=False, indent=1)
        note = ""
        if m.get("bad") or m.get("score", 1) < 0.8:
            flagged.append(sid); note = f"  <-- check: heard {m.get('heard')!r}"
        print(f"{sid} {who:14s} {m['dur']:5.2f}s match {m.get('score', '-')}{note}", flush=True)
    json.dump(meta, open(meta_p, "w"), ensure_ascii=False, indent=1)
    flagged = sorted(set(flagged) | {k for k, m in meta.items() if m.get("bad") and any(s["id"] == k for s in items)})
    print(("guide voices written" if is_guide else f"to listen to: {', '.join(flagged) or 'none'}") + f"; total {sum(m['dur'] for m in meta.values()):.0f} s")
    if any(meta.get(s["id"], {}).get("bad") for s in items):
        sys.exit("a rejected pronunciation is still in a take: change \"say\" or \"voice_mood\" on that scene and re-run with --only")


if __name__ == "__main__":
    main()
