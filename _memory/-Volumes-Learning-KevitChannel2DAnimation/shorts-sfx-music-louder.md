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

Update 2026-12-07 (Akbar sundial short): the user said "there is unnecessary sounds in the background". That mix had beds about level with the voice before ducking (tuned to pass the Katoon scorer), a constant wind loop, crows, 13 camera-move whooshes and gag foley (taps, boing, trombone, plucks, creaks, cloth flaps). Fix that was made: keep music + voice + only hits tied to a visible story beat (gasps, whip crack, the snap shimmer, the gong and the laugh, the end sting); no ambience loops, no whooshes on camera moves; voice about 10 LU over the beds after ducking. Treat this as the standing rule; "louder beds" means louder music, not more effects.

