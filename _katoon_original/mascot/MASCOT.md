# Mor, the Katoon peacock (channel mascot)

User decision 2026-11-24: "please use a 3D peacock as our mascot". Working name **Mor** (Hindi for peacock); the user may rename him.
One asset serves both pipelines: `mor.glb` loads in three.js (GLTFLoader + AnimationMixer, as the Hawa Mahal elephant did) and imports
into Blender (zackd shorts).

## Status: APPROVED by the user 2026-11-24 ("yes")
Files here: `mor.glb` (use this), `mor.blend` (textures packed), `sheets/` (gate sheets + motion preview), `tex/`, `build_tools/`
(rebuild order: prep.py -> feather_tex.py -> rig.py; preview.py / motion.py for checks), `CREDITS.md`. Build history:
User: "build Mor in Blender, name is fine, use sketchfab for model". Build folder `~/mor-mascot/`:
`out/mor.glb` (13.1 MB, 64 bones, 13 clips, glTF validator 0 errors), `out/mor.blend`, gate sheets `out/gate/sheet_turnaround.jpg` +
`sheet_poses.jpg`, motion preview `out/mor_motion_preview.mp4`, `CREDITS.md`, scripts in `tools/` (prep -> feather_tex -> rig -> preview/motion).
- Body: Sketchfab "Indian Peacock - Fanned Tail Bird" by s8819296, **CC BY 4.0** (AI-made by the uploader with Tripo), welded,
  decimated 1.9M -> 160k faces, 0.95 m to the crest, faces -Y. Credit it in every description (line in CREDITS.md).
- Ours: rig and rule-based weights (region masks + distance to bone; voxel heat was not needed), glossy eyes + lids, beak hinge with
  a mouth, saffron-teal ankle thread on the left tarsus, a 35-column feather fan (138 cards x front + plain back) folded tiny inside the
  rump as the REST pose, so a bare import shows the folded train.
- Clips (each keys only its own bones, so three.js can layer them): idle (120 f), walk (28 f, ground speed 0.415 m/s: drive position by
  distance), peck, head_tilt, hop, talk (jaw), blink (lids), crest_spread, point_wing (left), fan_open (40 f), fan_close, fan_shimmer
  (loop), fan_hold (1 f). Fan clips also own the train and wings. `fly_short` was dropped: the AI body's wings are fused to the body.
- Known weak points: the fan's eye-spots read more graphic than the photoreal body; the fan back is a flat brown-grey; the closed lid is
  a plain grey cap.
- Gotchas: Blender 5 bone selection is `pose.bones[n].select`; read `pose_bone.matrix` only after `view_layer.update()`; export with
  `export_optimize_animation_size=True, export_optimize_animation_keep_anim_armature=False` or every clip carries all 64 bones.

## Design (the brief for any build route)
- An adult male Indian peafowl (*Pavo cristatus*) with real anatomy, styled for the channel: slightly larger head and eyes than life,
  big glossy eyes with lids and brows (expressions), but real proportions everywhere else (no bean body, no stick legs; the user
  rejects primitive shapes).
- Colours from life and the identity palette: cobalt neck with scale sheen (#1C5ED6 / #2B78F0), bronze-green back, barred buff wings
  with cinnamon primaries, white face patches, crest of bare shafts with spoon tips, grey-brown legs with a spur.
- **Train as separate rigged geometry**, not baked into the body: about 120-150 feather cards with the eye-spot (bronze vane, gold,
  copper, turquoise, deep-blue heart; the drawing in `elephants-bees/src/videos/hawa/peafowl.ts` `ocellus()`), on 8-10 bone fans so
  it can fold, open into the full fan, and shimmer.
- One signature item that is ours alone: a small saffron-and-teal thread (kalava-style) tied round the left ankle. Visible in mid
  shots, never in the way.

## Rig and clips
Bones: root, hips, spine x2, neck x4, head, jaw (beak opens), eyelids, brows (or shape keys), crest, wings x3 each, legs x3 each with
toes and IK targets, train fan bones x8-10, tail coverts.
Clips (names are the contract both pipelines use): `idle` (breathing, head bob, blink), `walk` (bird gait: head bobs forward on each
step), `peck`, `head_tilt`, `crest_spread`, `fan_open` (fold -> full fan, ~1.2 s), `fan_shimmer` (the shiver display), `fly_short`
(a low glide to a perch, peafowl fly only short distances), `talk` (beak open/close loop for words), `point_wing`.

## How Mor is used in an Original short (ORIGINAL.md has the beat rules)
- In the first 2 seconds, inside the opening composition (perched on or beside the hero object, or gliding down to it in the
  distance). Never an intro card or a branded sting before the hook, and never across the lens.
- One reaction near the open loop (~40 %): head tilt, crest spread or a short "wait, what?" line if the narrator choice gives him a voice.
- The payoff: he fans his train on the last word; the real-reference end card then starts from that frame.
- At most a sixth of the frame width except on the payoff; never over the hero object, a face or the caption band.
- Plausible staging: he stands on surfaces, his feet touch them, and he is never inside anything (inside_check covers him).
- He is India's national bird: funny and curious, never hurt, mocked or in danger.

## Build routes (ask the user which, every route ends at the cast gate)
1. **Our own Blender build** (free, fully original, rig built in): body and head sculpted from SDF/metaball forms like the dog rig
   (`cartoon/projects/dog`), feather train procedural; Colab or Mac per the Blender-host rule.
2. **Meshy body + our train**: design image (nano-banana-2, 6 credits) -> image-to-3D meshy-7.1 + meshy-7 texture (30 credits)
   for the body and head only, then our Blender rig and the procedural train. ~36 credits; the balance was 1 on 2026-11-24.
3. A free licensed model is NOT recommended for a mascot: a brand face should not be someone else's design.

## Files (after the build)
`mor.glb` (all clips), `mor.blend`, `sheet_turnaround.jpg`, `sheet_poses.jpg` (the gate sheets), `build/` (scripts).
