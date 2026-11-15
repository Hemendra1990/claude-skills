---
name: shorts-visual-feedback
description: User's review of the truck short v1 - what reads badly in the 3D cartoon shorts (blur, ghost overlays, crude 2D props, robotic voice) and the fixes they accepted
metadata:
  type: feedback
---

From the Truck Driver short review (2026-11-03): the user flags anything that does not read instantly on a phone.
- Heavy lens blur (DOF cInf 10-14) made trucks/ice "not clearly visible" - keep cInf <= 3-6 on hero action shots.
- A fresnel/wireframe "ghost" overlay reads as a "shadow" - comparison objects must be full-colour, front-surface-only
  (depth pre-pass) see-through copies.
- Close-ups of a 2D card inside a primitive 3D cab look weird - frame characters through a window from outside.
- Smooth deformations (ice hump) are invisible from low/frontal lenses - use elevated side views + a soft highlight band.
- Liquids must look liquid (fanning jets, droplets, foam), never a solid "mushroom" shape.
- Hand-drawn crude body parts are rejected - render limbs from the ToonStudio rig (isolate parts) instead.
- Wants inner/insert action shots for key beats (e.g. full-screen footwell when braking).
- Voice "should be louder and exciting, currently robotic": write narration with ! / ... punctuation (OmniVoice profile
  ignores temperature/instruct, but punctuation raised pitch range 10.7 -> 18.4 st), keep pauses up to ~0.14 s,
  gentle leveller (+-5 dB, 1.2 s) + 2.5:1, master -14 LUFS with music trimmed 2 dB.

**Why:** shorts are watched on phones; every beat must read in one glance.
**How to apply:** check every new shot against this list before rendering; related: [[shorts-characters-and-voice]], [[cartoon-shorts-pipeline]].
