---
name: gangasagar-short
description: Gangasagar "Why India's holiest island has no bridge" - Unreal realistic draft v3 REJECTED 2026-12-01; user wants animation-based cinematic
metadata:
  type: project
---
Project `~/gangasagar-short` (voice 53.5 s ElevenLabs, mix -14 LUFS, SCRIPT.md approved, FACTS.md graded). Built in UE 5.8
(`~/mh-test`) with MetaHumans, Blender layout + manifest pipeline ([[blender-layout-unreal-render]]), CMU mocap on
MetaHumans (`plan/mocap.py`), Renderpeople crowd FBX, wakes/gulls.

2026-12-01 user verdict on draft v3: "I dont like it at all" - picturisation weak, scenes OVERSATURATED, people DEFORMED,
"many more problems". Asked: "make it animation based cinematic", "animatic and well picturised".
Earlier same day: trains side by side, people floating, cone stand-ins, statue-like people, no effects, toy ferry.

**Why:** realistic Unreal look exposed every flaw; the colourful rule ([[colorful-bright-look]]) was pushed too far.
**How to apply:** for this short rebuild in an animated cinematic style (style chosen by user), designed shots
(storyboard/animatic first), natural grade, no realistic scans. Reuse voice/mix/script/facts.

2026-12-01 new direction: stylised 3D animated film in Blender (user picked: stylised, MPFB stylised cast, Colab G4/L4).
STORYBOARD.md v1 approved, grey-box animatic v1 (anim/animatic.py) approved ("Approve, build cast"). Cast v1 built
(~/gangasagar-short/CAST.md, cast/gs_cast.py, sheet cast/out/CAST_SHEET_v1.jpg) and sent at the character gate. APPROVED same day ("Approve cast, build world"); weak spots (semi-real faces, helmet hair) accepted.
Lessons: MPFB hair cards -> use sculpted shell hair (shell smooth<=3 or it sinks into the crown); vkit.shell snap() runs on
every vertex (return None to skip); one MPFB target key clamps at 1.0 (stack copies for bigger eyes); poses.reset clears
bone scale (kit copy keeps rig["gs_scale"]); bone_parent needs view_layer.update() after moving the rig.
World v1 2026-12-01: ~/gangasagar-short/world (wkit.py shared look kit, env.py water/mud/sand/far island/gradient sky/
metaball clouds/haze, props/{vehicles,boats,mela,bridge}.py+.blend by 4 parallel agents, PROPS.md, BRIEF.md,
tests/key_stills.py, out/WORLD_SHEET_v1.jpg + PROPS_SHEET_v1.jpg sent for review). Gotcha: appended prop roots carry the
build_all side-by-side offset and matrix_world is stale on append -> collection.instance_offset = root.location.
Physical sky read white-grey -> painted gradient world; sphere clouds looked cheap -> metaballs.
FINAL 2026-12-01 19:55: ~/gangasagar-short/Gangasagar_final_1080.mp4 (+ _share), 56.2 s 1080x1920, all 27 shots on motion
layer v2 (Mixamo), rendered on a Colab G4 (session gs-vm, kept alive). score_short 12/24 (misses: hard cuts 19, saturation
0.319 after a sat 1.6 grade, line density, ART detail/flat/value range/colour richness = soft stylised look; voice pitch/
brightness/LRA/over-bed = approved recording), motion_check FAIL 68 % / 3.08 (calm aerials, time-lapses, motivated slow
moves). Delivered with the numbers reported; not raised further to avoid the rejected oversaturated look.
Lessons: cb.py pull may not overwrite existing local files -> g4_render.sh deletes the shot's frames locally + on the VM first;
JPEG conversion as its own job; lib_b needs ~/england-shorts/kits on the VM; shotlib.lowest() must start at +inf.
