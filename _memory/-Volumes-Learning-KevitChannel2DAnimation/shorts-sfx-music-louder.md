---
name: shorts-sfx-music-louder
description: "User asked for louder SFX and background music in cartoon shorts (2026-11-11, Gateway of India short)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 864443f8-5e95-42f5-aa43-10741c247e35
  modified: 2026-11-11T08:13:27.082Z
---

On 2026-11-11, approving the cast for the Gateway of India short, the user said: "this time SFX and bg increase loudness". The earlier shorts (spy pigeon, Maidan, Howrah) had voice about 13 dB over the beds; an older note already said the bed was inaudible on a phone ("Add bgm", 2026-11-05).

**Why:** on a phone the music and effects of the earlier shorts were too quiet under the narration.
**How to apply:** in the short's audio script start from the Gateway settings (`~/gateway-india-short/audio/gateway_audio.py`): `SFX_DB -4.5`, music section level `-8.5` LU, per-word duck floors 10.5 dB (music) and 11 dB (SFX), which gives voice about 9-10 dB over the beds and a word margin median about 8.6 dB. Going hotter (floors 9 / 9.5) dropped some words to a 2 dB margin, so do not go below these floors. The user said "this time": my reading is that it is a standing preference, but confirm if a later short sounds too busy. The scorer's "voice over bed" check will MISS on purpose.
