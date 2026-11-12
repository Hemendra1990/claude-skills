---
name: hindi-narrator-voice
description: "For any Hindi narration use VoiceStudio \"Shorts Narrator Deepak Locked (HI)\" 6c838cac at speed 0.85 (user choice 2026-11-07)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 79b684ab-3abe-4fef-94e1-27c043eda679
  modified: 2026-11-07T12:51:39.096Z
---

Hindi narration always uses VoiceStudio profile **"Shorts Narrator Deepak Locked (HI)"**, id `6c838cac` (a locked clone of the "Inspector Deepak (Hindi)" design voice, ~148-160 Hz), with `language=hi` and **speed 0.85** (~3.7 words/s). User said 2026-11-07: "For hindi, remember this in your memory to use this voice."

**Why:** the user rejected Twinkle-Hindi (`dd521a36`) and earlier disliked Maya on film 8; they picked Deepak by ear from an 8-voice reel and approved the finished short.
**How to apply:** use it for every Hindi short or film narration without asking. Run make_voice with `--profile 6c838cac --speed 0.85 --gap 0.035` (at speed 1.0 the clone rushes to 4.2 w/s and slurs). Check Hindi with faster-whisper `large-v3-turbo` plus lenient Devanagari matching. A 2.6 kHz +2.5 dB lift is fine. Expect the scorer's voice pitch and brightness checks to miss; report that as expected. See [[whistle-dogs-hindi-short]] and [[film-voice-speed]].
