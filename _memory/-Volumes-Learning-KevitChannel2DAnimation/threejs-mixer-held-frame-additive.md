---
name: threejs-mixer-held-frame-additive
description: three.js AnimationMixer skips unchanged bones, so additive bone turns on a held clip frame pile up and spin the rig
metadata:
  type: feedback
---

2026-12-09 akbar-tiger draft v1: owner saw the tiger "rotating" and twisting at every freeze. Cause: three.js PropertyMixer.apply only writes a bone when its sampled value changed since the last frame (PropertyMixer.js "value has changed -> update scene graph"). A held clip time (freeze = constant Walk frame) stops the writes, so per-frame additive rotateZ/rotateY on neck/head/ear bones accumulate, and frames depend on render order (Remotion tabs).

**Why:** a twisted, spinning hero animal is the first thing the owner notices; beat stills (one frame each) never show it.
**How to apply:** in any Remotion/three.js rig wrapper, make pose(clip, t) deterministic: evaluate each track's interpolant at t and set it via PropertyBinding every call, then add bone turns. Check animal moments with a frame strip (every 0.25 s) of the draft, not only beat stills. Related: [[no-idle-bobbing-lip-sync]], [[night-light-realism]].
