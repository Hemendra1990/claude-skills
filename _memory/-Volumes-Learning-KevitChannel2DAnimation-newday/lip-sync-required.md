---
name: lip-sync-required
description: Every speaking character in a film must have a moving mouth synced to its voice line; Super Mamu shipped with closed mouths and the user flagged it
metadata:
  node_type: memory
  type: feedback
  originSessionId: 588129c9-641a-463c-b9c1-f8c11071b630
  modified: 2026-11-11T11:53:33.511Z
---

Films must have lip-sync: when a character speaks, its mouth must open and close in time with the recorded line.

**Why:** On 2026-11-11, while the next film ("Kevit 1987 Mein") was being built, the user said of Super Mamu: "In the last video there was no mouth rigging, all characters had mouth closed", then "while speaking/talking make sure the lipsync is correctly there". The Meshy family models ([[meshy-for-characters]]) have a painted mouth and no jaw bone, so nothing moves unless a rig is added.

**How to apply:** For the Meshy models use `kevit_1987/src/mouth.py`: a "jaw" shape key plus an inner-mouth patch per model (mouth positions measured per model in `MOUTH`), driven per frame by the loudness and brightness of each voice wav; `engine.Film.bake` calls it and `cast.py` rigs each figure. A new model needs its own `MOUTH` entry (render `src/facecheck.py` and read the lip line off the grid). Verify by rendering a close-up strip and comparing open/closed frames with the printed envelope. Narration lines (voice-over) stay closed. Related: [[no-extreme-closeups-meshy]].
