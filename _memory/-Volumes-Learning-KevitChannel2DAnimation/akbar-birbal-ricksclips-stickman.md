---
name: akbar-birbal-ricksclips-stickman
description: "Ricks Clips style" means flat hand-drawn stick figures in a 3D world; owner rejected Blender painted puppets and the 3D jointed stickman kit
metadata:
  type: feedback
---

2026-12-07, Akbar-Birbal frogs short (tale #73). Two rejections in one day:

1. Blender painterly 2.5D jointed puppets (draft v3, motion gate PASS). Owner: "worst video. please use ricksclips style video for this. stickman characters and 3D world".
2. The channel's 3D ball-jointed stickman kit (`elephants-bees/src/videos/gangasagar3d/cast/`) with costume parts, in the exported palace. Owner: "no not these characters, go and see ricks clips shorts from youtube".

What Ricks Clips characters are (observed on their shorts): flat 2D drawings standing in a 3D world. Big off-white round head with a thick black outline, tiny face (dot or oval eyes, thin brows, small mouth, optional moustache), small bean body in one flat colour, thin black line limbs, simple flat hat or hair shape. Not 3D puppets.

**Why:** the owner judges a short by its characters first; passing gates and approved stills did not predict the verdict. (My reading: I took "stickman" to mean our 3D stickman kit without looking at the reference first.)

**How to apply:** when the owner names a channel or style, open that channel's videos and describe the characters before building anything. For Akbar-Birbal shorts use `retention-story-short` with our own flat stick cast drawn in code (`elephants-bees/src/videos/akfrogs/flat.ts`: cards in a three.js world). Design original characters in that family; never copy theirs. Show a short moving test early, not only stills. Owner approved the flat cast on 2026-12-07 ("looks good") and added: "make sure the animation scenes should be word" (message cut off; my reading: every scene word by word, each spoken phrase its own literal picture starting on that word). Film code: `akfrogs/story.ts` + `AkFilm.tsx`. Related: [[shorts-ask-type-want-characters]], [[preview-before-render]].

2026-12-07, mirror short (tale #2): owner asked to keep Akbar and Birbal as in the sundial short (`aksundial/cast.ts`, approved) and draw everyone else from a 64-head ink doodle caricature sheet (copy at `Projects/akbar-mirror/research/ref_doodle_charset.webp`). Built as `elephants-bees/src/videos/akmirror/doodle.ts` (same Pose/card API, `drawDoodle`, 12 looks, `squeeze` option for mirror reflections). Owner picked the soft colour wash finish over pure ink at the cast gate.

2026-12-08, Juggernaut short: owner asked to change a 3D vinyl-chibi cast to "our stickman style like Akbar and Birbal Mirror" using the same doodle head sheet, and called the old colour grade "washed". Done as `juggernaut/cast/odia_doodle.ts` (fork of akmirror/doodle.ts: crowns, turbans, helmets, saree, dhoti, armour, drawn golden broom/spear, rear view) + `cast/card_char.ts` (card behind the old VinylCharacter pose API, billboards and flips to camera) + `world/crowd.ts` (thousands of crowd/army doodles from one atlas, instanced billboards). Riders on 3D horses: seat the card hip on the saddle (`ride: 1`).
