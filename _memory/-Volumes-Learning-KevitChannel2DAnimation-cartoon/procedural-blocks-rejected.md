---
name: procedural-blocks-rejected
description: User 2026-12-05 rejected procedurally built Blender sets (box city, box train, rainbow candy crowds, flat light) as "looks like blocks"; use real kitbashed assets + real light
metadata:
  type: feedback
---

On the dabbawala short the user said the Mumbai city and moving train "look like set of blocks in motion" and the lighting is bad (they thought it was three.js; it was Blender EEVEE).
**Why:** agent-built sets used plain primitive boxes, noise-textured skyline, flat panels, one sun + screen-space GI, AgX Medium-High-Contrast crushing shadows. My own overnight reviews had logged these as "leftovers" and shipped anyway (3-round cap): a leftover like "toy-box city" or "candy sea" is a reject, not a leftover.
**How to apply:** for hero environments (train, skyline, platform) start from free real assets (Poly Haven, Sketchfab CC) or detailed kitbash with bevels, grime, real-scale PBR; light with a hazy HDRI + sun + area fills, test probe GI / Cycles; check full-size stills of the worst scenes BEFORE the film render and treat "reads as boxes at phone size" as a fail. Related: [[dabbawala-short]], [[colorful-bright-look]], [[shorts-crisp-ornamented-look]].
