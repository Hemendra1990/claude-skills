---
name: himalaya-short
description: "Short \"Why the Himalayas Exist\" (2026-11-13): snow leopard on an old seabed; every asset built in Blender; 1999-style voice; 2K built, 18/24 and motion gate FAIL (57 %/3.41) after 6 renders, preview sent, awaiting user decision"
metadata:
  node_type: memory
  type: project
  originSessionId: 02e24b3d-66ba-4b95-9130-0ef007f87229
  modified: 2026-11-13T12:15:30.337Z
---

User prompt 2026-11-13: "Please create another Shorts for Why Himalayan Created? aerial view of The India, Eurasia, Close view of the jungles
in Eurasia, tectonic plate movement, lots of animals, Icy mountain, fire, bird, sky. all assets should be 3D blender created. The voice pace
will be same as 1999 Super Cyclone." Cast approved: "this looks fine for now. let's build we will see the final".
Folder ~/himalaya-short (SCRIPT.md facts+sources, voice.txt 186 words, shots.md, YOUTUBE.md, gen_timeline.py, audio/, render/).
Code: elephants-bees src/videos/himalaya (himkit.ts rig+gaits+HeightGrid, himfx.ts sky/water/lava/caustics/globe fx, himworld.ts places,
himstory.ts beats+camera keys, HimShort.tsx), src/himalaya-entry.tsx, scripts/himalaya-stills.mjs, public/himalaya/{glb,ref}.

- Voice: ca2b8a4d seed 512, `--speed 0.76 --gap 0.04` (1999 style) = 52.3 s; lines 2 and 7 re-rolled to seed 303 for pitch. Total 1648 f.
- Blender kit (~/himalaya-short/blender): sdfkit.py (smooth-union SDF -> marching cubes -> Taubin -> clean_mesh -> bone weights -> per-texel
  bake_texture), cast_<animal>.py + make_creature.py (12 animals), terrain.py + prop_<name>.py + make_prop.py (planar-baked heightfields,
  globe from Natural Earth 50m with shapely+earcut, cross-section with a 'fold' shape key, summit fossil slab), export_him.py (BlenderKit).
- Audio by a background agent: ~/himalaya-short/audio/himalaya_audio.py (cyclone template), -14.0 LUFS, voice-bed median 12 dB.

Lessons:
- Blender hangs forever (TBB wait in edit-mode normals) on marching-cubes meshes with non-manifold/degenerate faces: clean_mesh() first.
  Keep finished collections excluded from the view layer. Only kill the GUI Blender, never another session's headless render.
- Skinned GLB copies need SkeletonUtils.clone; a plain clone() renders nothing (the ink pass still drew outlines in the right place).
- ink.ts NORMAL_VERT had no skinning/morph chunks, so skinned animals and shape-key props were inked in the REST pose; fixed in
  src/videos/himalaya/ink.ts (copy it to the next short; older shorts' ink.ts still lack it).
- HeightGrid from a placed GLB needs updateWorldMatrix(true, true) (parents), or every offset place gets wrong ground heights.
- Smart-UV atlases with thousands of tiny islands bleed (white seams on the globe land): use vertex colours there.
- BlenderKit plants with procedural materials export WITHOUT textures (white): tint by material name in three.js.
- Fog far planes must exceed backdrop distance (range 26 km away vanished at fogF 26000).
- Smallest creature (primate, 2.8 mm voxels) shows marching-cube steps in close-ups: frame it from mid distance.

RESULT 2026-11-13 (6th 2K): ~/himalaya-short/Why_the_Himalayas_Exist_{2K,phone,share}.mp4, 53.2 s, 18/24 (misses: bed, pitch, camera move 27.6,
line density 0.059, surface detail 20.6, colour richness 3.80); motion_check FAIL 57 % / 3.41. Share copy sent as a preview.
- Score fixes that worked: narrated end-card tag line (tail + % voiced), trimming line-join pauses below -38 dB to 90 ms (voice gaps 5 -> 0),
  darker/longer wipes next to the black space shots (hard cuts 7 -> 0), skinning+morph chunks in ink.ts NORMAL_VERT (animals inked in pose).
- Did NOT move the motion gate: dense near-camera particles (soft or crisp), textured cloud puffs, faster water/lava. Crisp particles also
  cut "% frames in real camera move" (RANSAC loses inliers). The gate needs big subjects moving against the frame; globe shots (~25 % of
  runtime) and camera-follow shots stay low. Fix would be structural (shorter globe inserts, cameras that let animals cross the frame).

User round 2 (after the preview): aerial of several leopards instead of the big face, India racing through the ocean, a dense
drone-shot jungle, better visuals, "use blender in Colab". Done: four-leopard drone opening (lines 1 and 13 re-voiced plural), coast
aerial with streaming ocean + bow-wave foam replaces most of the racing globe shot, 300+ instanced SDF trees (treekit.py,
prop_tree_{big,mid,bush}) with a drone descent along the river, horse/primate off the ink layer (noisy-normal speckles).
Colab: the shared session `kevit-blender` was in use by another session (job "ele"), so I used CB_SESSION=himalaya-blender; its
bl_server never came up (connection refused, exec calls hung), so the trees were built in the local Blender and my VM was stopped.
A first push also died sending 380 MB of .blend files: stage only sources (colab_kit/) for push.

Related: [[shorts-3d-animal-framing]], [[odisha-cyclone-short]], [[shorts-voice-pace-question]], [[blender-blenderkit-pipeline]], [[character-approval-gate]].
