#!/usr/bin/env python3
"""ElevenLabs text to speech for our voice tools (film_voice.py, auditions). Second voice engine next to VoiceStudio.

Key: ELEVENLABS_API_KEY in the project's .env (written by `npx -y @elevenlabs/cli@latest onboard init`), loaded with
python-dotenv; never in code or chat. Model: eleven_v4 (highest quality, Hindi via language_code "hi", audio tags such as
[whispers] [laughs] [angry]; settings: stability + similarity_boost only, no speed/style, no SSML).

    gen(text, voice_id, out_wav, lang="hi", mood="", seed=512, prev_text=None, next_text=None, stability=None)
    credits()  -> (used, limit, tier)
    python3 eleven_tts.py credits
    python3 eleven_tts.py search --lang hi --use-case narrative_story [--gender female] [--q horror]
"""
import os, re, subprocess, sys, tempfile

PROJECT_ENV = os.environ.get("ELEVEN_ENV", "/Volumes/Learning/KevitChannel2DAnimation/cartoon/.env")
MODEL = os.environ.get("ELEVEN_MODEL", "eleven_v4")
_client = None


def client():
    global _client
    if _client is None:
        from dotenv import load_dotenv
        load_dotenv(PROJECT_ENV)
        from elevenlabs import ElevenLabs    # import AFTER load_dotenv: the SDK reads the key at import time
        _client = ElevenLabs(api_key=os.environ.get("ELEVENLABS_API_KEY"))
    return _client


# our script markup (VoiceStudio/OmniVoice tags) -> ElevenLabs v4 audio tags
TAG_MAP = {"laughter": "[laughs]", "sigh": "[sighs]", "surprise-ah": "[gasps]", "surprise-oh": "[gasps]", "surprise-wa": "[gasps]",
           "surprise-yo": "[gasps]", "dissatisfaction-hnn": "[scoffs]", "question-ah": "", "question-en": "", "confirmation-en": ""}
MOOD_TAG = {"angry": "[angry]", "whisper": "[whispers]", "slow": "", "sad": "[sad]", "scared": "[scared]", "flashback": "[shouting]",
            "excited": "[excited]", "laugh": "[laughs]", "creepy": "[whispers]", "tender": "[softly]"}


def to_eleven(text, mood=""):
    """Convert our markup: [pause 700ms] -> an ellipsis pause, OmniVoice tags -> v4 audio tags, mood words -> a leading tag."""
    def rep(m):
        t = m.group(1).strip().lower()
        if t.startswith("pause"):
            return " ... "
        return TAG_MAP.get(t, "[" + t + "]")
    out = re.sub(r"\[([^\]]+)\]", rep, text)
    lead = " ".join(MOOD_TAG.get(w.strip().lower(), "[" + w.strip().lower() + "]") for w in (mood or "").split(",") if w.strip())
    return re.sub(r"\s+", " ", (lead + " " + out).strip())


def gen(text, voice_id, out_wav, lang="hi", mood="", seed=512, prev_text=None, next_text=None, stability=None, similarity=0.8,
        model=None, sr=48000):
    from elevenlabs import VoiceSettings
    st = stability if stability is not None else (0.35 if mood else 0.5)
    kw = dict(text=to_eleven(text, mood), voice_id=voice_id, model_id=model or MODEL, output_format="mp3_44100_128",
              voice_settings=VoiceSettings(stability=st, similarity_boost=similarity), seed=int(seed) % 4294967295)
    if lang:
        kw["language_code"] = lang
    if prev_text: kw["previous_text"] = re.sub(r"\[[^\]]*\]", "", prev_text)
    if next_text: kw["next_text"] = re.sub(r"\[[^\]]*\]", "", next_text)
    audio = client().text_to_speech.convert(**kw)
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        for chunk in audio:
            f.write(chunk)
        mp3 = f.name
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", str(sr), out_wav], check=True)
    os.remove(mp3)
    return out_wav


def credits():
    s = client().user.subscription.get()
    return s.character_count, s.character_limit, s.tier


def search(lang="hi", use_case=None, gender=None, q=None, n=30):
    kw = {"page_size": n, "language": lang}
    if use_case: kw["use_cases"] = [use_case]
    if gender: kw["gender"] = gender
    if q: kw["search"] = q
    return client().voices.get_shared(**kw).voices


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "credits":
        u, l, t = credits(); print(f"{t}: {u} of {l} credits used ({l - u} left)")
    elif len(sys.argv) > 1 and sys.argv[1] == "search":
        a = sys.argv[2:]; g = lambda k: a[a.index(k) + 1] if k in a else None
        for v in search(g("--lang") or "hi", g("--use-case"), g("--gender"), g("--q")):
            print(f"{v.voice_id} | {v.name[:34]:34s} | {v.gender} | {v.age} | {v.use_case} | uses {v.cloned_by_count} | {(v.description or '')[:60]}")
    else:
        print(__doc__)
