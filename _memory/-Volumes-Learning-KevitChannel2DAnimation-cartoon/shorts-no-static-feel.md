---
name: shorts-no-static-feel
description: User feedback 2026-11-12 (shorts) and 2026-11-25 (long doc) - static-feeling shots are rejected; measure motion on every shot before delivering
metadata:
  type: feedback
---

Moon short v1: "I dont like it, feels like Static images not like our last ones". Measured: median optical flow 1.11 px (180x320) vs cockatoo 2.25,
spy pigeon 1.81; half the seconds near-static.

**Why:** held poses (actor at a spot with one pose), long white dips, globes/diagrams and sky-only long lenses read as a slideshow even when the camera drifts.
**How to apply:** before delivery run the flow check (~/moon-ocean-short/qa/motion/motion.py) and compare with a past short: median flow >= 2, subject p90 >= 5,
few seconds with global < 1 or subject < 3. Every actor gets a path or a pose track that changes each beat; extras animate (two baked poses swapped,
walking, low-g hops, time-lapse); explanations stay in the world with characters; dips are a few frames; empty sky/space frames get movers.
Related: [[shorts-follow-camera]], [[shorts-show-every-line]], [[moon-ocean-short]].

Gate tool (2026-11-13): retention-story-short scripts/motion_check.py: <= 45 % of seconds with subject motion < 3 AND mean >= 5 (Moon v1 50 % / 3.99 rejected; Howrah 38-40 % / 5.48; overnight Konark, Taj and wagon fixed from 50/58/46 % to 19/27/30 %). Median flow alone does not separate them (Howrah 1.11 = Moon v1).

Long docs too (Harrison, 2026-11-25): the user stopped at 7:01 ("the screen is freeze for more than 4 seconds", a locked macro of a
quill) and 7:49 ("the scene is stuck ... very bad experience", a 10 s music-only workshop shot with only a slow creep). A slow push
with nothing happening in the scene still reads as stuck. Every shot needs an action inside it (a hand ticking, wheels turning, a
crate dropping, a sun time-lapse) plus a clear camera move; never reuse the same frames for two beats; archive stills move about
3.5 % a second (doc_compose default now scales with length). Check: half-second-lag frame difference per shot (grain-cancelled),
out/checks/motion_scan.txt; anything under about 2.5, or any long music-only shot, gets redesigned before delivery.
Related: [[harrison-long]], [[long-doc-pipeline-v2]].
