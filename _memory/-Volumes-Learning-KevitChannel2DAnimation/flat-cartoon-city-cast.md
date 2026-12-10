---
name: flat-cartoon-city-cast
description: Approved flat cartoon city cast (reference crew-sheet style) for modern-city shorts; code path and what the owner asked for
metadata:
  node_type: memory
  type: feedback
  originSessionId: d4f44bd8-388d-4bba-80d6-ffdea7babae1
  modified: 2026-12-08T14:06:09.425Z
---

2026-12-08, UPI soundbox short: owner attached a flat 2D crew caricature sheet (big heads, round glasses as eyes, noodle limbs, hoodies, scarves, mugs, brown outline, flat colour) and asked for "stickman characters... these type of characters", in a city (cars, trains, metros, shops, malls), with an alive camera that zooms in and out between subjects and travels subject to subject, and "different type of emotions on their face".

Built as `elephants-bees/src/videos/soundbox/cast.ts` (`drawToon`, 12 looks in `TLOOKS`, 19 expressions, props incl. `drawSoundbox` / `drawQR`; same Pose/card API as `akmirror/cast.ts`). Sheets: `soundbox/Sheet.tsx`, entry `src/soundbox-entry.tsx`. Owner approved the cast sheet on first showing ("Approved, build the city").

**Why:** the owner judges a short by its characters first; here the reference-led flat cast passed at once, unlike 3D puppets ([[akbar-birbal-ricksclips-stickman]], [[shorts-ask-type-want-characters]]).

**How to apply:** for modern or city topics reuse this cast (add looks to `TLOOKS`), still show a sheet for new characters. Keep the emotion set visible in the film: change faces per line. Related: [[shorts-new-places-camera]], [[cinematic-camera-3d-sets]].
