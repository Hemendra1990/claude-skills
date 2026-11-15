---
name: glowing-veal-short
description: "Short \"The Dinner That Glowed\" (Robert Boyle's glowing veal, 1672): DONE at 2K, scored 21/24 on 2026-11-06; unique-topic research method; code src/videos/veal"
metadata:
  node_type: memory
  type: project
  originSessionId: 279fbf6d-cedd-4ed0-87b1-7803adf2e4a2
  modified: 2026-11-06T16:29:54.973Z
---

On 2026-11-06 the user asked for a unique funny short that "no other person has created" on YouTube. The cast was approved ("looks good").
Finding: AI history-short farms have already made 5-15 shorts on every well-known trivia fact (the gin cat, the weevil trial, Darwin's rhea, Franklin's turkey, the soap and hair powder taxes, the Ig Nobel 2026 topics).
- Uniqueness needs a fact taken straight from a primary source; early Philosophical Transactions worked.
- YouTube search through curl must parse `shortsLockupViewModel`. Without it Shorts are invisible and a topic falsely looks unique.

Topic: Boyle's paper "Some Observations about Shining Flesh" (Phil. Trans. 1672). 0 YouTube videos covered it. The mechanism is luminous bacteria, which need oxygen. Glowing meat being "safe to eat" was NOT used: the only source is secondhand.

DONE: ~/glowing-veal-short/The_Dinner_That_Glowed_2K.mp4 (1440x2560, 55.7 s, -14 LUFS) and _phone.mp4 (23.7 MB at 3300k). Score 21/24. Misses: line density 0.065 vs 0.067, voice over bed (louder BGM by user rule), pitch. Unpublished.
- Story folder: SCRIPT.md, shots.md, YOUTUBE.md, gen_timeline.py, audio/veal_audio.py, voice_vs/squeeze.py.
- Code: elephants-bees src/videos/veal, comps VealShort and VealSheet.
- World: pantry, bedroom above it, roof terrace on top; butcher's stall with the study (air pump) above it; veal surface at MAC=40.

Lessons:
- Night rooms: scale the scene light per room through `lightK(f)` in story.ts, used by world.ts for both TONE uniforms and hemi/sun. A factor of 0.58 did almost nothing; 0.5 plus a Bridge brightness of 1.2 hit the brightness band (0.558).
- voice_vs/squeeze.py cuts every silence over 0.13 s to 0.10 s at the scorer's threshold (-34 dB re peak) and remaps words.json. This took voice gaps from 5 to 0.
- The art kit's `specks` reads as blocky dirt on large magnified textures. Use fine curved fibre strokes instead.
- Unlit glow cards plus the brightness boost blow pink meat out to white: keep the glow at 0.6 and the fat cap thin.
- Effect cards with the character centred low (guest at y 640 of 1000) need about 2x card width to read.

Related: [[retention-story-short-skill]], [[character-approval-gate]], [[swamp-water-short]], [[shorts-bgm-audible]].
