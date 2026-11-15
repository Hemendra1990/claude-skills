---
name: piplantri-short
description: "Short \"Why This Village Plants 111 Trees for Every Baby Girl\" (Piplantri, 2026-11-14): first realistic-3D Blender short (MPFB cast + CMU mocap + agent-built env), rendered locally in Eevee"
metadata:
  type: project
---

User 2026-11-14: "/cartoon-3d-short Please research ZackDFilms, RicksClips, Wholesome youtbe channel and findout what people are liking
to watch. Creeate our videos like that. you must use /colab-blender for video generation and blender use." Mid-build: "colab is busy...
I cant wait too long, you can try locally" -> kit dev + cast moved to the local Blender.

- Study: ~/trend-study-2026-11-14/REPORT.md ([[zackd-ricks-wendy-study]]). Topic picked from Wendy's "They Planted 7000 Trees" (73M) format.
- Folder ~/piplantri-short: SCRIPT.md (facts verified by an agent, Not used list), blender/vkit.py (kit), cast_sheet.py, cast/cast_gate_v1.jpg.
- vkit.py: MPFB 2.0.18 humans (installed locally + CC0 system assets in ~/Library/Application Support/Blender/5.2/extensions/.user/user_default/mpfb/data),
  redye() MPFB clothes keeping folds, skirt() ghagra, pagri2() safa, odhni_shell() raycast veil (cloth sim failed: towers/hoods), mustache(), bangles(), baby_bundle().
- MPFB gotchas: add the rig BEFORE clothes/hair or they stay in A-pose; assets then parent to the rig (search rig.children); building the next human
  resets earlier rigs' pose (re-apply all poses at the end); basemesh v.co is the neutral ~1.7 m basis, measure with shape keys (vkit.body_co);
  procedural eyes broken on Blender 5.2 (use MAKESKIN + brown_eye.png); upperarm01 z-rotation lowers the A-pose arms (L negative, R positive);
  face is -Y, character left is +X.
- Open at the gate: kurta hem reads as an apron, veils boxy over the arms, women share one face, baby bundle looks like a pillow.

Related: [[colab-blender-workspace]], [[character-approval-gate]], [[shorts-format-why-india]], [[shorts-3d-blender-cast]].

Gate 2026-11-14: user "looks good, you must also add crowds of people to look better and better rigged and prooper lightning and must be
good looking should not look like plastic" (no pace/length given -> default pace 0.875, ~48 s).
Build (all local, Colab dropped for speed of iteration):
- Mocap: CMU BVH (meshula/cmu-mocap on GitHub, MotionBuilder-friendly) retargeted onto the MPFB default rig by blender/retarget.py
  (world-space delta + per-limb swing for A-pose vs T-pose + yaw). Clips that work: 79_89 holding a baby, 80_09 planting (kneel from
  src ~470-600), 80_05/79_04 digging, 79_20 hanging a picture (arms up -> tying the rakhi, src ~128), 79_16 buying, 79_69 very happy,
  79_70 laughing, 141_20 waiting, 07_01/07_04 walks (in place + walk_path). Frame 1 of every clip is a T-pose: start at 8+.
  A viewport-hidden source armature is not evaluated (every frame read the same pose): hide_render only.
- Not plastic: MPFB enhanced skin has clearcoat 0.1 + roughness 0.45 -> vkit.skin_fix (clearcoat 0, rough 0.56, pores 0.4, SSS 0.4);
  faces varied with MPFB face targets (vary_face), smiles from expression units (mouth-corner-puller + eye slit).
- Render speed (M5, 1440x2560, 34 MPFB people + env): 40 samples + Glare quality High = 50-100 s/frame; 16 samples + Glare Low +
  Simplify subdivision 0 = ~3.5 s/frame. A loop of single still renders got slower every frame: use one animation render.
- A Principled Volume in the World rendered the frame pure black: haze done with the mist pass in the compositor instead.
- Env built by a background agent (~/piplantri-short/blender/env, env.md): BlenderKit + Poly Haven, 24 houses, well, stall, macro
  termites, 111 saplings/aloe rings/grown trees, bare/green hills.
- Free photo of Piplantri does not exist (Commons, Openverse): end card shows Rajsamand Aravalli hills (CC BY-SA, Sujay25) + 3 real
  headlines; last voice line changed to "These are real headlines about Piplantri ..." so the picture is not mislabelled.

RESULT 2026-11-14 ~19:15: ~/piplantri-short/Why_This_Village_Plants_111_Trees_for_Every_Baby_Girl_{2K,phone,share}.mp4 (48.5 s), share sent.
score_short 21/24 (misses bed, pitch, colour richness 3.96 < 4.03), motion_check FAIL 76 % / 2.58. Post grade (post.py: saturation x1.85-2.0,
contrast x1.28, 12-frame dissolves, termite dip) took the raw Eevee frames from 17 to 21. Colour richness is hue entropy: saturation
does not move it; beige ground dominates.
More lessons: env objects (agent-built) can carry animated transforms -> read positions after frame_set (all 125 grown trees reported
(0,0,0) at load); chars.blend built on the Mac points to Mac MPFB texture paths -> on Colab symlink the Mac path to the VM data dir or
skin renders pink; preview every shot's staging (camera inside people, props blocking) before the full render: S3/S4/S5/S6/S10 each
needed a re-render; another session's Blender + our GUI Blender pushed the Mac into 15 GB swap (frames 3.6 s -> 22-47 s).

Round 2 (user 2026-11-14 with 7 screenshots): "Baby is not in the hands", "the character is inside the well", "show the farmer
watching his late daughters photo", "hands should be holding soils while planting and show better garden shower", "characters
deformed", "hand wrong, and for sign hold it with a pen", "the hand gesture is completely wrong".
Root causes found and fixed in retarget.py: (1) heading: target = Y*delta*A^-1*rest (A = rest alignment, Y = start-frame heading);
using Y on both sides turned characters sideways/backwards whenever a clip did not start facing its T-pose direction (elder faced
away); (2) arm roll: swing-only alignment left forearms rolled, palms up/forward -> twist each arm bone so the thumb side matches
the CMU thumb side. New in shotlib.py: arm_ik (IK on lowerarm02, chain 4, twist bones ik-locked, pole angle auto-picked),
hand_aim (Damped Track wrist Y at the held object; IK alone left hands hanging in the mocap orientation), look_at (head),
grip, cradle (bundle on spine02 + both hands under it), watering_can + water_spray particles, soil_crumbs, offset_bone (add a
spine bend to baked mocap), act(append=, count=) for two clips on one character. Preview stills of every staged shot first.
Round 2 RESULT 21:16: 22/24 (bed, pitch), motion FAIL 69 % / 2.87; fixed share copy sent. Shared Mac etiquette: another session
(cartoon-c7) asked to share ~/shorts-night/lock.sh blender; I moved my remaining shots to Colab and released the lock.

