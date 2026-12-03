# Situation tones with VoiceStudio (laugh, anger, whisper, sigh, gasp, dread) - measured 2026-11-20

Source: VoiceStudio docs (`docs/expressive-speech.md`, `docs/engines/omnivoice.md` in github.com/debpalash/VoiceStudio) plus an A/B
test on Hindi lines (`~/anime-train-test/tones/`, reel `tone_reel.wav` + `tone_reel.txt`). Installed engine = OmniVoice only
(IndexTTS2, the one engine with graded emotion sliders, CosyVoice 3 and VoxCPM2 are NOT installed).

## First: force the engine
The app's ACTIVE engine was MLX-Audio / Kokoro on 2026-11-20. Calls without `engine=omnivoice` silently ignored every clone
profile and still returned HTTP 200 (a generic voice). All our voice scripts now send `-F engine=omnivoice`
(make_voice.py, voice_cast.py via make_voice, film_voice.py, voice_audition.py, make_character_voice.py). Any new script must too.
Check: `curl -s localhost:3900/model/loaded` should list `sidecar:omnivoice` after a take.

## What works (Hindi, OmniVoice), best first
| Tone | Do this | Measured |
|---|---|---|
| Anger / shouting | an **emotion-paired clone**: the same character recorded angry (`Twinkle-Hindi-Angry` 0a0b5bd5, `Bapi-Hindi-Angry` b5f2a8e7, `Hindi-Sabya-Angry` 090458b0) + `position_temperature=8` | pitch 219 -> 383 Hz, range 4 -> 13 st. "!" alone on the normal clone: flat (1.6 st) |
| Laugh | `[laughter]` at the start of the line | +1.1 s laugh before the words, range 13 -> 18 st, never read aloud. Writing "हा हा हा" is read as flat words |
| Whisper | generate the line normally, then **whisperize** (film_voice.py mood `whisper`; spectral envelope kept, pitch replaced by noise) | voicing 0.68 -> 0.00, Hindi ASR still exact. `instruct: whisper` on a clone is ignored (reference wins); a designed whisper voice in Hindi is unintelligible; an English-designed whisper reference cloned onto Hindi whispers but changes the voice and blurs words |
| Dread pauses | `[pause 500ms]` / `[pause 700ms]` + "..." + speed 0.8-0.88, and no gap squeezing on that line (mood `slow`, squeeze 0) | real silence kept |
| Gasp / shock | `[surprise-ah]` (or `-oh`, `-wa`) at the start | short gasp before the words (ASR hears "आ,") |
| Sigh | `[sigh]` at the END of the line; re-roll seeds until the take is >0.5 s longer than without it | seed and position dependent: at the start (seed 512) nothing rendered |
| Sad / tired | slower speed + ellipses; or a sad reference clone (record one) | no tag exists |

Rules from the docs: unknown tags (`[angry]`, `[whispers]`, `[excited]`) are spoken as words - use only the 13 OmniVoice tags
(`[laughter] [sigh] [confirmation-en] [question-en/ah/oh/ei/yi] [surprise-ah/oh/wa/yo] [dissatisfaction-hnn]`) and `[pause Nms]`.
The reference clip is the strongest control: a flat reference clones flat, an animated one clones animated - so make an
emotion-paired profile per character for each strong emotion (record or pick a take with that delivery, clone it).
Graded emotion (`emo_text`, `emo_alpha`, `emo_vector` on `/generate`) needs IndexTTS2 (English/Chinese) - not installed.

## In a script (film_voice.py, cartoon-3d-film)
```
MEERA: [laughter] पकड़ती तो हूँ... हर रात।
MEERA (angry): हर रात! हर रात तुम यही सवाल पूछते हो!
MEERA (whisper): अपना अक्स देखो, अर्जुन।
NARRATOR (slow): पानी में उसका अक्स था। [pause 700ms] मेरा नहीं।
NARRATOR: [surprise-ah] ट्रेन की सीटी बजी।
```
cast.json moods: `"MEERA": {"profile": "dd521a36", "moods": {"angry": {"profile": "0a0b5bd5", "position_temperature": 8},
"whisper": {"whisper": true}, "slow": {"speed": 0.88, "squeeze": 0}}}`. Tags never reach captions; mood lines skip the pitch check.
Narrator for Hindi: Deepak Locked 6c838cac (speed 0.85, 0.8 on `slow`).

## New voices by design (tested 2026-11-20, Meera audition round 2)
Design in Hindi is unstable, so design in ENGLISH (`instruct` like "female, young adult, low pitch, indian accent", English
text, a seed), check that clip with English ASR (match >= 0.85, female 150-330 Hz), then pass it as `ref_audio` + `ref_text`
with the Hindi text (cross-language clone). Most seeds FAIL silently: seeds 11/23/37 gave noise or silence for every
description, seed 59 worked for all, seed 101 for some. The same description + seed gives the identical voice (dedupe by
md5). A designed reference is calm, so its clones stay calm (anger line pitch stayed flat at ~179 Hz): for anger make a second,
energetic reference of the SAME design (same instruct + seed, shouted text) and clone from that - an emotion pair.
Design profiles (kind "design", e.g. Pooja, Maya) re-roll the speaker on every take (calm 200 Hz, angry 415 Hz) and broke on
laughs at seed 512: lock a chosen take as a clone before using one in a film.
