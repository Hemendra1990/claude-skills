---
name: voice-engine-question
description: "User rule 2026-11-20: every new short/film/long video, ask first ElevenLabs or VoiceStudio; ElevenLabs Starter plan set up (key in cartoon/.env)"
metadata:
  type: feedback
---

Every new video (short, film, long film), in the first reply, ask which voice engine: ElevenLabs or VoiceStudio. User: "with our
skills you update to ask what to use elevenlabs or voicestudio". The question is written into cartoon-3d-short,
retention-story-short, cartoon-3d-long, cartoon-3d-film, film-studio, zackd-3d-shorts and stickman-long.

**Why:** user wants better storyteller voices than our VoiceStudio clones ("use better storry teller voices from it. I am on a
starter plan").
**How to apply:** ElevenLabs set up 2026-11-20 with the official CLI (`npx -y @elevenlabs/cli@latest onboard init`): key
ending 92d2 in /Volumes/Learning/KevitChannel2DAnimation/cartoon/.env (git-ignored; never print it), SDK 2.79 in
~/.cache/retention-short-venv, project client tools/eleven_client.py, skill tools cartoon-3d-film/scripts/eleven_tts.py
(credits, search, gen with eleven_v4 + language_code + audio tags + stitching) and eleven_audition.py; film_voice.py cast
entries {"engine": "elevenlabs", "voice_id"}. Starter = 36,048 credits/month. The SDK reads the key at IMPORT time: load
.env before importing elevenlabs and pass api_key explicitly (got 401 otherwise). CLI rule: no speech generation until the
user says yes to a test. Related: [[voicestudio-tones-engine]], [[aakhri-train-film]].

- Measured 2026-11-20: eleven_v4 Hindi audition of ~1,350 characters cost 601 credits (~0.45 credit/char); onboarding test passed.
