---
name: odia-aja-pronunciation
description: Odia grandfather is spoken ଅଜା (not ଆଜା); check Odia TTS words by transcribing the take
metadata:
  node_type: memory
  type: feedback
  originSessionId: e7c41435-1d32-4bcb-ac00-81b4427466d7
  modified: 2026-12-08T15:01:42.219Z
---

Owner correction (2026-12-08, Kanchi Vijay 3D): the word for grandfather is ଅଜା, not ଆଜା. For that video the owner asked to change it only in the audio, so its captions still read ଆଜା.

**Why:** the script writer used ଆଜା and the voice spoke it with a long "aa", which a native speaker hears at once.

**How to apply:** spell ଅଜା in new Odia scripts. To fix pronunciation without touching a caption, give the dialogue line a `"say"` field (and `"voice_mood": ""` if needed) in `Projects/kanchi-vijay-3d/docs/scenes.json`; `voice/record.py` reads both. Verify by transcribing the take with ElevenLabs `scribe_v2`, `language_code="ori"`: some seeds and excited mood tags in eleven_v4 produced the wrong first vowel.
