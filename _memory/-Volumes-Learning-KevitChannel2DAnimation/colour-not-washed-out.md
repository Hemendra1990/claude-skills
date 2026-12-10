---
name: colour-not-washed-out
description: "Owner's top note on the Luni short: video looked washed out with too little colour; keep a saturated graded look"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e573c55a-e4af-4c4f-a48b-36549c3bb1d5
  modified: 2026-12-08T09:33:45.246Z
---

Owner (2026-12-08, Luni river short): "Most importantly the video looks washout. And there is very less color in the video." Measured cause: ACES tone mapping, grey haze, white sun, white-dominant frames (mean HSV saturation 0.07-0.38).

**Why:** it was the owner's main complaint, above the animal and camera fixes.

**How to apply:** in three.js worlds use NeutralToneMapping (exposure ~0.88), a warm sun (#ffe0b4), a blue hemi sky (#b8d4ff), a blue haze (#a8c8e6) and an in-render grade pass (sat 1.18, vibrance 0.3, contrast 1.08, black 0.035); measure saturation on problem frames before the final render and check that whites do not clip; do not grade a second time at encode. White salt/snow scenes need scene colour (blue sky, pink birds, warm light) too. Related: [[sun-reads-as-sun]], [[real-3d-world-stylised-cast-only]].
