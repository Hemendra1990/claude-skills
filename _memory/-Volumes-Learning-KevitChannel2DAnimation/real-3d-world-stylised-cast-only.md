---
name: real-3d-world-stylised-cast-only
description: "Caricature/stickman shorts: only the characters are stylised; the world must be real 3D (river, mountains, plants, sky)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e573c55a-e4af-4c4f-a48b-36549c3bb1d5
  modified: 2026-12-08T03:40:34.329Z
---

On 2026-12-08 (Luni river short, caricature stickman cast) the owner saw stills of a flat ink-shaded world (flat colour ground, flat blue ribbon river, toy trees) and said: "I need 3D environments. actual river, mountains, everything 3D only the characters I provided like that. EVERYTHING should be in 3D except the character."

**Why:** the flat cartoon world read as 2D to him, although it was 3D geometry. He wants the drawn-style characters to stand inside a world that looks like a real place.

**How to apply:** for a stylised cast, build the environment as lit, textured 3D: real terrain with mountains, water with reflection and depth, 3D tree/rock/building models, real sky and shadows. Keep the ink/caricature shading and outlines on the characters only. Show a look test of the world before building all shots. Approved recipe (Luni short, 2026-12-08, owner "Yes, convert all"): three.js with HDRI sky + image light, splatted PBR terrain (Poly Haven textures), ridged mountains, scrolling-normal water with foam and soft edges, real tree/shrub/grass models near camera and baked card impostors far, ACES tone mapping; ink outline pass masked to the cast only (code: Projects/luni-river/web/src/real.js). My reading: "real 3D" means realistic-looking, not only technically 3D; confirm with the look test. Related: [[ink-caricature-threejs-look]], [[akbar-birbal-ricksclips-stickman]], [[preview-before-render]], [[use-tripo-for-assets]].
