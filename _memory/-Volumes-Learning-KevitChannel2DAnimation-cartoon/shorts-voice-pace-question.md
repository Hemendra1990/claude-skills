---
name: shorts-voice-pace-question
description: "Ask voice pace every short with 1999 style 0.76 as the default option; Thanjavur mix levels are the default volume (user rule 2026-11-20)"
metadata:
  type: feedback
---

User 2026-11-20, after hearing the Thanjavur short: "please make this sound volume as the default. 1999 sound speed",
then at once: "no wait. ask me everytime". So the pace question stays (rule since 2026-11-13), but 1999 style is now the
default/first option; the volume needs no question.

- **Voice pace:** ask every short (with the cast gate). Options: 1999 style (default, recommended), make_voice.py
  `--speed 0.76 --gap 0.04`, ~3.1-3.5 w/s, ~150-190 words; or faster `--speed 0.875 --gap 0.035`.
- **Mix default (the Thanjavur mix):** -14.0 LUFS integrated, -1.2 dBTP, music ~12 LU under the voice (-10.7 between words),
  per-word speech-band duck, 3-4 broadband hook hits in the first 3 s, voice +2.5 dB shelf at 2.4 kHz, end-card card SFX exempt
  from the duck. Engine: ~/thanjavur-short/audio/thanjavur_audio.py + cues.md.

**Why:** the user liked both on the Thanjavur short and wants them without being asked.
**How to apply:** ask the pace at the cast gate with 1999 style first; start every short's mix from the Thanjavur engine. Written into
retention-story-short (Narrator, Sound), cartoon-3d-short (step 3, mix) and zackd-3d-shorts (Before building).
Related: [[shorts-bgm-audible]], [[thanjavur-short]], [[odisha-cyclone-short]].
