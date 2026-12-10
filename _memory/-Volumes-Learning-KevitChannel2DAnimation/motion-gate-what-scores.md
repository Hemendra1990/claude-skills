---
name: motion-gate-what-scores
description: What raises and what does not raise the motion_check.py subject-motion score; plan it into staging from the start
metadata:
  node_type: memory
  type: reference
  originSessionId: 01f11387-40f5-4e19-9a46-3790f26bb268
  modified: 2026-12-07T05:21:16.894Z
---

Measured 2026-12-07 on the akbar-frogs Blender puppet short (`retention-story-short/scripts/motion_check.py`, gate: at most 45 % of seconds under 3, mean at least 5). First draft 74 % / 2.47, after the pass 5 % / 5.03.

- The score is the 90th percentile of optical flow per frame after the median (camera pan) is removed: about a tenth of the frame has to move fast.
- Scores: quick dolly or crane moves of 8 to 14 frames between held framings (landing on a spoken word), impact shakes, walking or hopping subjects that are large in frame, close framings of big gestures.
- Does not score: pans and slow drifts (removed as camera motion), small arm gestures on a character that is small in frame, long eased glides at their slow start (make the first key linear).
- Same day, three.js rework: a dolly in onto a talking face at fov 25-28 (distance 4.7 to 2.9 m in 0.8 s) reads only about 4.4 for that second; a pull-back across running guards read far higher but the judge failed it (face too small for the lip-synced line). Lip-sync close-ups and the gate pull against each other; budget the gate's motion in non-dialogue seconds. To predict the film's mean, render a 4 s 2K segment, run `motion_check.py seg.mp4 out.json`, and swap its per-second values into the last full run's JSON (predicted 4.64, measured 4.66).
- A quarter-size viewport probe of a frame range reads the same as the 540p draft, so test one scene in minutes before a full draft.

**How to apply:** when staging any short, write the camera as framings joined by quick moves and give every held second a large moving subject, before the first draft. Helpers: `Projects/akbar-frogs/src/cast2d/stage_kit.py` (`Stage.camera_beats`, `shake`, `linear_from`, `frog(hop=...)`). Related: [[blender-script-key-interpolation]], [[long-takes-preferred]].

Update 2026-12-07 (Akbar sundial short, three.js): the 23-shot recut (owner asked for more scenes) plus reframes that lift faces above the caption band dropped the mean from 5.17 to 3.66; lows were roof and close shots with slow drifts and the end card. After watching the 720p preview the owner stopped the planned motion pass with "current implementation looks good". Second owner-approved motion fail (after akbar-frogs). My reading: the owner judges motion by eye on the preview. Keep planning honest motion from the start, report the number with the preview, and let the owner decide before spending a pass on it.

Update 2026-12-07 (Blank Portrait, three.js ink caricatures): third owner-approved motion fail (mean 2.27, 73 % low seconds). The judge named the still night-room stretch at the halfway point as the weakest moment; offered a small honest fix (crane-in + page lift), owner chose "Keep as is". Pattern holds: report the number and the one cheapest fix, let the owner pick.
