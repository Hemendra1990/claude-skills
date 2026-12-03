---
name: shorts-sfx-louder
description: "SFX level rule, REVISED 2026-11-23 evening: v2 'louder' mix (voice 5.5 LU over SFX) later called noisy; now few SFX at key actions, voice ~10 dB clear; also voice not squeezed"
metadata:
  type: feedback
---
History (Kedarnath, all 2026-11-23):
1. Mix at voice 11 LU over SFX -> user: "add SFX for the air in hills and flood flowing. sfx must be louder".
2. Mix v2 (voice 5.5 LU over SFX, ~40 events + 13 beds) -> "Sound Mix v2 is good" (heard alone, before the finished video).
3. After seeing the finished video (with extra synthetic impacts every 1.6 s added for the scorer): "sfx is very weird and unnecessary", then on v5 (v2 mix, impacts removed): "decrease the SFX, add where necessary, otherwise it feels noisy".

**Why:** in the finished video, constant beds + many small one-shots + a fast voice read as noise; the user judges the whole video, not the mix alone.
**How to apply:** one place-air bed + one action bed per scene, ~12 one-shots only on key story actions (bell, thunder, burst, boulder roll/stop, slam, big bell, end card); voice ~10-11 dB over SFX broadband (speech band >= 9 dB per word); never add synthetic hits just to pass the scorer's transient check. Template: ~/kedarnath-short/audio/kedarnath_audio.py (v5b KEEP/DROP lists).
Same review: voice "very speed unable to understand" - make_voice squeezed pauses to 0.04 s + 30 ms line joins (3.3 words/s). Keep natural pauses (<= 0.24 s inside, 0.4-0.65 s between lines), ~2.6 words/s; fix: ~/kedarnath-short/render/slow_voice.py. And "picture quality is too colored": no punchy grade stack, mild natural grade (grade.NATURAL sat 1.0). These user fixes drop score_short to 9/24; user feedback outranks [[shorts-score-floor-22]].
