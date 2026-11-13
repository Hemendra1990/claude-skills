---
name: shorts-no-static-feel
description: User feedback 2026-11-12 - a short that "feels like static images" is rejected; measure motion with optical flow against past shorts before delivering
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
