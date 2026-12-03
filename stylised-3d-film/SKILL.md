---
name: stylised-3d-film
description: Make a vertical (9:16) narrated short as a stylised 3D animated film (Pixar-like soft look) entirely in Blender - storyboard, grey-box animatic, stylised MPFB cast (big heads and eyes, soft skin, sculpted hair, fitted Indian costume), a procedural world kit (river/sea, mud flats, beaches, painted sky, metaball clouds), props built by parallel agent builders, shots built by parallel agent builders on a shared shot library with CMU motion capture, a 540p draft gate, then the final 1080x1920 render on a Colab G4 (~0.6 s/frame). Proven on the Gangasagar short "Why India's holiest island has no bridge" (2026-12-01, 56 s, 27 shots, ~20 cast copies a shot). Use this whenever the user wants an "animated", "animation based cinematic", "Pixar-like", "stylised 3D", "cartoon 3D film" short or explainer in Blender, says realistic Unreal/MetaHuman looked bad, deformed or oversaturated and wants animation instead, asks for a storyboard + animatic first, or says "like the Gangasagar short" / "stylised film skill", even if they do not name this skill. Long dialogue films use anime-3d-film or cartoon-3d-film; Zack-D realistic explainers use zackd-3d-shorts; 2D cutout shorts use retention-story-short.
---

# Stylised 3D animated film (Blender)

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts` for vertical shorts, `Long` for long videos and films; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Built 2026-12-01 from the Gangasagar short, after the user rejected the realistic Unreal/MetaHuman version
("the scenes are oversaturated, people are deformed ... make it animation based cinematic please").
Everything lives in one project folder; `scripts/new_film.sh SLUG` lays one out (`~/SLUG-film`) with every script
pointing at it. Worked example (all 27 shot scripts, prop modules, helper libs): `scripts/examples/gangasagar/`.

## Gates (user rules; do not skip)
House questions for a new video are asked in the FIRST reply only (voice engine, voice pace, Blender host = Colab
G4 default, pipeline Original/Old, cast style) - unless the user said "don't ask" (then pick the defaults below and
say what you picked). After that, work runs gate to gate:
1. **Storyboard** (`references/example_storyboard.md`): one row per ~2 s of voice: time, words, picture, camera
   move with its reason. Show it; wait for yes.
2. **Grey-box animatic** (`scripts/anim/animatic_greybox.py`): every shot in Workbench grey-box, shot number stamped,
   cut to the real voice. Builds in ~5 s (shared template meshes, bpy.data only, 18k objects); renders frame_step 2.
   ffmpeg here has no drawtext: stamp labels with PIL. Wait for "approve".
3. **Cast sheet** (`scripts/cast/`): leads neutral, leads in their story actions, face close-ups, crowd variants.
   Wait for "approve cast".
4. **World + props sheet** (`scripts/world/key_stills.py` renders key shots with cast in the world). Wait.
5. **540p draft** of the whole film with voice, captions, labels, end card. Wait for "fix + render final".
6. Final 1080x1920 on Colab G4, finish, score, deliver.

## 1. Cast - stylised MPFB (`scripts/cast/cast_stylised.py`, kit = the approved Lingaraj costume kit)
- Builders per character on the kit: `sari_woman`, `dhoti_man`, `shoulder_cloth` (gamcha), `boy`/`top()` (kurta,
  ganji, shirt, kameez, sleeveless life jacket / hi-vis via `base` offset), `trousers()` (MPFB casualsuit05 legs),
  `cap()` (cap or hard hat), `spectacles()`, `hair_cap()` + bun, `mustache2`.
- **Stylise layer:** head pose-bone scale 1.2-1.3 (stored in `rig["gs_scale"]`; the kit's `poses.reset` re-applies it,
  shotlib `keep_head_scale` after every bake); eye-scale targets STACKED to 1.5-1.8 (one MPFB target key clamps at
  1.0 - `vkit.make_human` now loads copies); skin texture mixed 45-60 % toward its own mean colour, pores off.
- **Hair:** MPFB hair cards gave black dots and a realistic look -> sculpted shell hair from the scalp
  (`hair_cap`: hairline curve front/side/back, crown volume, boundary smoothed + laid on the curve, rim thickness
  tapered by a vertex group, `holes_fill`). Shell smoothing > 3 sinks the cap into the crown (skin shows through).
- `vkit.shell(snap=...)` runs on EVERY vertex: return None for verts you do not move.
- Skin tints for Indian characters: about (0.50-0.60, 0.34-0.43, 0.24-0.31). Darker than you think.
- Look renders: `cast_look.py` (turnaround + head, framing lens = 7*36/(top*1.12)), sheet: `cast_sheet.py` +
  `cast_compose.py`. macOS is case-insensitive: `Meera_body.jpg` overwrites `meera_body.jpg`.

## 2. World (`scripts/world/wkit.py`, `env.py`)
- `wkit`: Principled materials with soft noise variation (`vary`), stripes, bevelled box/cyl/sphere/lathe, `join`,
  `group` (-> collection `P_<name>`), `preview` (warm sun 3/4 view; yaw 0 looks from -Y = the BACK of +Y-facing props,
  use yaw ~200-230 for fronts).
- `env`: silty river water (animated 4D noise ripples, colour drift), mud with a keyable wet/dry line (node `wetz`),
  sand with a narrow wet band at the waterline, `bank`, `sandbars`, `far_island` (dense tree blobs), **painted
  gradient sky** (the physical sky read white-grey), **metaball cumulus clouds** (sphere clusters looked cheap),
  mist-pass haze in the compositor (a world volume renders black in EEVEE), `render_setup`, `link_cast`.
- Props: brief 3-4 parallel agent builders with `references/prop_builder_brief.md` (front = +Y, origin on ground/
  waterline, moving parts as separate pivoted objects, attach points as root custom props, previews with a 1.7 m
  capsule, PROPS.md). Gangasagar modules (taxi, EMU train + track + buffer, hovercraft, two-deck launch, country boat,
  jetty with tide bands, temple, tents, flags, stalls, palms, tileable mela block, foundation stone, crane, piers 3
  stages + LOD, road/rail spans, theodolite, ranging rods) are in `scripts/examples/gangasagar/`.
- **Appending a prop collection:** roots carry `build_all`'s side-by-side layout offset and `matrix_world` is stale on
  append -> `collection.instance_offset = root.location` (props vanished from 5 of 8 stills before this).

## 3. Shots (`scripts/anim/shotlib.py` + `retarget.py`)
- One script per shot (`anim3d/shots/sNN.py`), frame range from the animatic timing (`frames(n)`, contiguous film,
  30 fps, frame 1 = 0.0 s), all shots render into ONE `frames/<mode>/####` folder.
- API: `new_shot`, `prop` (animatable copy, parts by short name), `inst` (cheap static instance), `cast` (fresh copy of
  an approved character), `place`, `face_dir`, `act` (CMU BVH baked onto the MPFB rig + automatic `ground_fix`),
  `walk_path`, `key` (eased), `hold_pose`, `smile`, `blink`, `camera` (eased moves to a tracked target, lens keys,
  shake), `spray`/`emitter`, `wake` (Kelvin V + prop wash), `cut_gap` (open a gate in a rail on this shot's copy),
  `render` (`--still F,..`, draft 540x960 16 spp JPEG, `--final` 1080x1920 48 spp PNG, `--save`).
- Mocap: CMU BVH (cgspeed MotionBuilder-friendly, github.com/meshula/cmu-mocap `data/NNN/NN_MM.bvh`, ask before
  downloading) in `~/rig-test/mocap`: walk 02_01, run 09_02, talk 18_08/19_08, angry 18_10, wave 13_28 (traffic -
  looks odd on extras), drink 13_09, bend 02_06, pull-up 22_01/22_02, steps 13_35, wait 40_10, stand 77_02, wait 141_20,
  happy 79_69, stumble 22_12, pick-up-carry 69_69, lift 74_07, row 79_95, yawn 56_05, sit 13_04, point 13_27, reach
  14_20, jump-reach 13_10. Clip frame 1 is a T-pose: `clip_info` + src offset.
- **Retarget grounds the lowest JOINT, not the sole:** feet float 5-12 cm. `shotlib.act` now calls `ground_fix`
  (one delta_location offset = min over 7 sampled frames; idempotent).
- Spray: droplet mesh centred, object parked at z -500; particle `point_cache` must cover the shot (default 1-250
  emits nothing later). Particles read as beads unless small, many and semi-transparent (lib_b `particles`).
- Boarding: real ferries board through a gate (`cut_gap`) or over a plank; never walk legs through a bulwark.
- Crowds: collection-instance an animated cast copy (group A: 600 pilgrims from 18 baked copies, minutes per draft).
  `ground_z` raycasts crawl once instanced Mela blocks exist - use an analytic height function there.
- Builders: 3 parallel shot builders with `references/shot_builder_brief.md` (one Blender each on a 16 GB Mac,
  own `lib_<group>.py`, never edit shared files, stills before drafts, SHOTS.md notes). Template shot: `s09.py`.
- `rerender.sh 01 02 ...` re-renders drafts one Blender at a time after a shared fix (Mac).
- **Render on the G4, not the Mac (user rule 2026-12-01):** builders use `scripts/colab/g4_render.sh [--final] 01 02 ...`
  (push anim3d, render the shot on the VM, pull its frames, encode the check clip; ~1.5 min for 54 frames). Stills stay local.

## 4. Draft, final, finish
- Draft: Mac EEVEE ~1 s/frame at 540x960 (+ scene build 25-60 s per shot). Whole 56 s film ~30 min.
- Final on Colab G4 (RTX PRO 6000, 96 GB): `colab/vm_retry.sh` (G4 first, L4 fallback, every 4 min - "Service
  Unavailable" / "TooManyAssignments" are normal, a G4 came on retry 3), `KA_SESS=gs-vm colab/keepalive.sh` (never
  drop the G4 until the video is final), `colab/push_all.sh` (scripts, props, cast .blend, mocap AND the MPFB data
  folder - skins are relative paths into ~/Library/.../mpfb/data, missing = pink skin). Shot 27 (129 frames
  1080x1920 48 spp) took 93 s total = ~0.6 s/frame.
- Finish: `zackd-3d-shorts/scripts/tools/finish_short.py` with `references/example_finish.json` (frames 1-based, so
  `frame_offset` 0; `last_render` = frame before the end card; `card_live_bg` true plays the last shot under it;
  labels for dates; end-card photo = a still of our own world).
- Then the house gates: `score_short.py`, motion check, YOUTUBE.md credits.

## Motion layer v2 - the cast must move right (user rule 2026-12-01)
User on the CMU-driven draft: "characters are not properly rigged ... legs are bent, hands are narrow and fingers are in
different direction or arm is bent". The MPFB skinning was fine; the MOTION was wrong. Fixed and approved
(`references/example_motion_test.jpg`):
- **Mocap source: Mixamo** (free; the user signs in to mixamo.com in their own Chrome, we download through the page's
  Download dialog: FBX Binary, Without Skin, 30 fps, keyframe reduction none -> `~/rig-test/mixamo/mx_<name>.fbx`). Reading
  the page's token by script is refused - use the UI. Clips carry full finger motion. 18 clips used: walking, old_man_walk,
  running, standing_idle, talking, sitting_talking, sitting_idle, waving, beckoning, pointing_forward, reaching_out, lifting,
  stumbling, cheering, standing_clap, shrugging, sleeping_idle, walking_up_the_stairs.
- **`scripts/anim/retarget2.py`**: world-space rotation transfer onto the MPFB default rig with every finger + thumb mapped,
  rest roll matched from the thumb side, forearm/upper-arm twist split onto the *02 twist bones (no snapped wrists),
  per-frame grounding; CMU clips (no finger data) get `natural_fingers` (each joint curled about ITS OWN flexion axis -
  the old per-bone local-X curl splayed fingers); `foot_lock_many` pins planted feet with IK in one frame sweep.
- **`shotlib.act()`** maps old CMU names to Mixamo (`CLIPMAP`), loops short clips, turns `src` into a phase offset, elders
  get the old-man walk, hands scale 1.15 with the 1.2-1.3x heads; `render()` runs the foot lock for free-standing rigs.
- Prove any cast + motion change with `scripts/anim/tests/motion_test.py` (walk, offer hand, sit, point, wave, lift; front,
  side, 3/4, both hands, knees) BEFORE re-running shots. Avoid hand-keyed performances (`hold_pose`, `sheetlib`, `poses.curl`):
  they produced every snapped wrist and clumped hand; use a clip, and solve prop grips with the England grip method.

## Known weak spots to design around
Sitting sarees balloon into a drum (cloth weights), sculpted hair cannot blow in wind, top-down mud shoals read as
blobs, empty lower thirds on water/mud shots (dress the foreground), synchronous crowd reactions (offset per extra),
pier/construction time-lapses jump between stages (animate growth, not swaps).
