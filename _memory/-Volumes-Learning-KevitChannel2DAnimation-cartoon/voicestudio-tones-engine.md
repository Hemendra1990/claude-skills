---
name: voicestudio-tones-engine
description: "2026-11-20: VoiceStudio active engine was MLX/Kokoro - calls without engine=omnivoice ignored clones; measured Hindi tone levers (angry clone, [laughter], whisperize, pauses, gasp, sigh)"
metadata:
  type: reference
---

- VoiceStudio 0.5.7 `/generate` uses the app's ACTIVE engine unless `engine=omnivoice` is sent. On 2026-11-20 the active engine was
  MLX-Audio/Kokoro: clone profiles were silently ignored (HTTP 200, generic voice, 0.17 s per take). Patched make_voice.py,
  film_voice.py, voice_audition.py, make_character_voice.py to always send it (backups in that session's scratchpad). Check
  `curl localhost:3900/model/loaded` -> `sidecar:omnivoice`. Shorts/films voiced before the fix may have used Kokoro if the
  engine was switched earlier (unknown when).
- Installed engines: OmniVoice only usable (IndexTTS2 graded emotion, CosyVoice 3, VoxCPM2 not installed). Docs:
  github.com/debpalash/VoiceStudio docs/expressive-speech.md.
- Measured Hindi levers (A/B reel ~/anime-train-test/tones/tone_reel.wav + .txt): anger = emotion-paired clone
  (Twinkle-Hindi-Angry 0a0b5bd5, Bapi-Hindi-Angry b5f2a8e7, Hindi-Sabya-Angry 090458b0) + position_temperature 8; laugh =
  `[laughter]` at line start; whisper = whisperize DSP of the normal take (instruct whisper on clones ignored, Hindi design
  whisper broken); dread = `[pause 700ms]` + "..." + speed 0.8; gasp = `[surprise-ah]`; `[sigh]` only sometimes, at line end.
  Unknown tags are read aloud.
- Hindi female clone for teen girls: Twinkle-Hindi-Normal dd521a36. Guide: stickman-long/references/voice_tones.md.
Related: [[hindi-narrator-voice]], [[voice-picks-by-ear]], [[stickman-long-skill]].
