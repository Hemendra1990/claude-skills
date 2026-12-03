---
name: ramappa-short
description: "Short 'Why This 800-Year-Old Temple Is Built With Bricks That Float' (Ramappa, 2026-11-28 overnight batch); first TERRACOTTA CLAY-TOY cast (new style, clay.ts); Blender-built procedural Ramappa GLB in the old pipeline"
metadata:
  node_type: memory
  type: project
  originSessionId: 55c57281-c952-4f34-a656-124434ab4858
  modified: 2026-11-27T19:59:52.800Z
---

Overnight batch 2026-11-28/29 (user asleep, cast pre-approved, Old pipeline, VoiceStudio ca2b8a4d 0.76/0.04, Colab slot B unused: Mac only).
Folder `~/ramappa-short` (SCRIPT.md facts + "Not confirmed", YOUTUBE.md, MORNING.md, render.sh draft|2k, gen_timeline.py,
audio/ramappa_audio.py, blender/temple.py, cast/sheet0-2.png). Code: elephants-bees `src/videos/ramappa`, entry `src/ramappa-entry.tsx`,
stills `scripts/ramappa-stills.mjs` (bundle `node scripts/night-bundle.mjs src/ramappa-entry.tsx ramappa`). Public: `public/ramappa/` (glb, real.jpg).

Topic pick: trend scan showed many tiny Ramappa/Stambheshwar uploads and "temples: science or miracle" lists at 94K-323K; Ramappa won
for a literal hook (a brick floating) + physical answer + UNESCO primary text ("lightweight porous bricks, also known as floating bricks").
Kailasa was already done 2026-11-17 (~/kailasa-short) - check ~/ for a topic folder before picking.

**New cast type: terracotta clay-toy people** (`clay.ts`, sheets in `~/ramappa-short/cast/`): matte fired-clay bodies (gradient + kiln-flash
blotches + grog speckle, umber kiln edge, NO black ink outline, no gloss), painted-slip costumes with white kaolin dot borders, long ridge
nose, painted almond eyes with short kohl wings, painted brows, painted lips with visemes rest/M/A/E/O/smile, painted-lid blinks, coil limbs
with elbow/knee seam rings, mitten hands; 10 people (Chinna kid, Kumari brickmaker, Ramappa sculptor, mason, priest, pilgrims, elder, girl,
flower seller) + life jacket overlay + clay parrots (`cworld.ts` parrotTex). Runs on the shared rig.ts; `cards.ts` sizes cards from the
real head-top (`mpuOf`), `handWorld()` puts 3D props in a card's hand. Gotchas: long kohl wings + wide eyes read as spectacles (fixed: eye
rx 0.25 w, wing 14 px); hair cap hid the brows (hairline raised); a ring dhoti reads as a diaper (now a flared knee-length wrap).

Temple: `blender/temple.py` (grid-traced rectilinear outlines, 7-course platform, pilasters, kuta-ring stepped vimana, dolerite lathe pillars,
bracket slabs, Nandi mandapa, compound) exported GLB without UVs; `cworld.ts boxUV()` box-projects UVs for painted canvas maps.
Lessons: flat triangle "pigeons" read as debris (replaced by clay parrot cards); frames render out of order, so never keep state between
frames (balance beam, dropped-brick start point computed from time); sky whips under ~0.5 s count as several hard cuts; motion gate
needed foreground crossers, jumping leads, a tossed hero prop in the held opening, and near flocks.
Related: [[railball-short]], [[character-approval-gate]], [[shorts-score-floor-22]], [[facts-primary-sources]].

**DONE 2026-11-28 ~03:10:** `~/ramappa-short/Why_This_Temple_Is_Built_With_Bricks_That_Float_2K.mp4` (50.2 s, 1440x2560, 30 fps) + `_share.mp4`;
22/24 (bed + pitch), motion PASS 5.08, richness 4.13; independent visual gate 2 passes (qa/visual_gate.md). Awaiting user verdict.
Scorer lesson: ART colour richness (HSV-bin entropy) goes UP when saturation/contrast go DOWN - test grades offline on extracted frames
(art_metrics.one) before re-rendering; the 2K reads ~0.03-0.08 lower than the 540p draft.
