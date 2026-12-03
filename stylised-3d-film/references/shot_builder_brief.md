# Gangasagar - shot builder brief (stylised 3D animated short, Blender 5.2)

You build storyboard shots as scripts. Everything is approved: story/voice (`~/gangasagar-short/STORYBOARD.md`, mix
`audio/mix.wav` 56.2 s), grey-box animatic (`anim/animatic.py` - each `@shot(n, t0, t1)` function holds the approved
blocking and camera idea in metres; reuse its intent), cast (`cast/out/CAST_SHEET_v1.jpg`, `cast/CAST.md`), world and
props (`world/out/WORLD_SHEET_v1.jpg`, `world/PROPS.md` = every prop's size, attach points and moving-part names).

## How a shot is built
- One script per shot: `anim3d/shots/sNN.py`, modelled on the finished template **`anim3d/shots/s09.py`**. Read it and
  `anim3d/shotlib.py` first (shot frame range from the animatic timing, sky, water, `prop` = animatable copy, `inst` =
  cheap static instance, `cast` = a fresh copy of an approved character, `place`, `act` = CMU motion capture baked onto
  the rig, `walk_path`, `key`, `camera` (eased moves to a tracked target, optional shake), `smile`, `blink`, `spray`,
  `emitter`, `wake`, `cut_gap`, `render`). `world/env.py` has water/sandbars/bank/far_island/clouds/sky.
- Run: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python anim3d/shots/sNN.py -- --still F1,F2,F3`
  (stills to `anim3d/stills/`), then the draft: `... -- --save` (540x960 JPEGs into `frames/draft/####.jpg`, ~1 s/frame).
  Encode a check clip: `ffmpeg -framerate 30 -start_number F0 -i frames/draft/%04d.jpg -pix_fmt yuv420p anim3d/sNN_draft.mp4`.
- Mocap clips (CMU, 120 fps BVH, in `~/rig-test/mocap`): walk 02_01 (2.9 s - loop by chaining `act(..., append=True)`),
  run 09_02, talk 18_08 / 19_08, angry gestures 18_10, wave 13_28 (traffic-style, use sparingly), drink 13_09, bend+scoop 02_06,
  A pulls B up 22_01 / 22_02, climb 3 steps 13_35, wait for bus 40_10, standing 77_02, waiting 141_20, very happy 79_69,
  stumble into someone 22_12, walk-pick-up-carry 69_69, lifting up 74_07, rowing 79_95, yawn/stretch (inside) 56_05,
  sit on stool chin in hand 13_04, point 13_27, reach up 14_20, jump-up reach 13_10. Use `RT.clip_info` / try a `src`
  offset to land on the part of a long clip you want. Hand-keyed poses: `cast/kit/poses.py`, `cast/kit/sheetlib.py`
  (o_offer, o_point, o_surprised, carry ...) + `hold_pose`.
- Characters face -Y at yaw 0 (`face_dir(dx, dy)` gives the yaw to face a direction). Cast names: Meera, Raju, Gopal,
  Officer, Engineer, CrowdW1..W4, CrowdM1, CrowdM2, Sadhu1, Sadhu2, CrowdY1, Girl.

## House rules (user-enforced, every one has been rejected before)
1. No floating, buried or intersecting people/props: feet on decks/ground (use the surface height, raycast or the prop's
   attach z), no legs through rails or hulls, no hands through bodies. Check stills at full size before the draft.
2. Real motion and acting in every shot: nobody stands like a statue (idle/talk/wait clips with random offsets for extras),
   boats rock, flags wave, water moves, every shot has an action AND a camera move.
3. Every camera move is motivated: follows an action or reveals what someone sees; eased, not fast and forced; cuts are fine.
4. Show the storyboard's picture for the words exactly in its time range (the voice drives timing). Frame 0 of the film
   (shot 1) is Raju's face.
5. Colourful but NOT oversaturated, natural warm daylight; crowded backgrounds (extras + set dressing) wherever the story
   is busy (Mela, jetties, ferry decks); vertical 9:16 composition with the subject in the middle band (captions sit low).
6. Effects where things move fast: spray (hovercraft, hull bow), wake foam behind moving boats, splashes, dust.
7. Plausible staging: people stand where people stand, real gait, vehicles on roads/rails, boats in water deep enough.
8. Do not edit shared files (`shotlib.py`, `env.py`, `wkit.py`, props, cast). Put extra helpers in your own
   `anim3d/lib_<yourgroup>.py`. Only your own shot scripts, stills and your frame range in `frames/draft/`.
9. One Blender process at a time (16 GB Mac shared with two other builders).

## Deliverable
Your shots as scripts with their draft frames rendered, a check clip per shot, and a short section per shot appended to
`anim3d/SHOTS.md`: what happens, mocap/poses used, camera move, effects, and an honest list of what still looks wrong.

## Motion layer v2 (approved by the user 2026-12-01) - applies to every shot now
User: "characters are not properly rigged ... legs are bent, hands are narrow and fingers are in different direction or arm is
bent". Fixed in the shared code; the user approved the motion test `anim3d/tests/MOTION_TEST_v2.jpg`.
- `shotlib.act()` now drives `anim3d/retarget2.py`: old CMU clip names are mapped to cleaned Mixamo clips with real finger
  animation (`shotlib.CLIPMAP`), looped to the shot length; `src` becomes a phase offset; elders walk with `mx_old_man_walk`.
  Mixamo clips (`~/rig-test/mixamo/mx_*.fbx`, use the name directly in `act`): mx_walking, mx_old_man_walk, mx_running,
  mx_standing_idle, mx_talking, mx_sitting_talking, mx_sitting_idle, mx_waving, mx_beckoning, mx_pointing_forward,
  mx_reaching_out (palm out, offering), mx_lifting, mx_stumbling, mx_cheering, mx_standing_clap, mx_shrugging,
  mx_sleeping_idle (lying), mx_walking_up_the_stairs. Clips with no Mixamo match keep CMU but get solved natural fingers.
- Hands are 15 % bigger (wrist bone scale in `rig["gs_scale"]`), forearm twist is split onto the twist bones.
- `render()` pins planted feet of every free-standing character (IK foot lock) before rendering. Characters parented to a
  moving boat are skipped; set `rig["no_footlock"] = 1` to skip one yourself.
- Hand-keyed performances (`hold_pose`, `sheetlib.*`, `poses.arm/curl`) are what produced the snapped wrists, clumped and
  splayed fingers. Replace them with a Mixamo clip wherever one fits; where you must hand-key, keep the fingers from the clip
  (do not call `poses.curl` / `relax_hands`) and solve grips with the England grip method
  (`~/england-shorts/kits/lib/grips.py`, memory `finger-grip-method`): pose the arm first, then the hand on the prop.
- Check EVERY character's hands, wrists, elbows, knees and feet at full size in stills before the draft.
