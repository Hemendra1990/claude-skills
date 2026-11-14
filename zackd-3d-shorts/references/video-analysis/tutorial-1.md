# Tutorial 1: alligator-wrestling short in Blender 4.3.1 (consolidated reference)

## 1. Header

| Item | Value | How known |
|---|---|---|
| Title | Animating a Zack D Films Style YouTube Short COMPLETE Process | obs, local `QN3BXWGj8kg.info.json` |
| Channel | osasart | obs, same file |
| Video id / length | QN3BXWGj8kg, 2:35:15 (9,315 s), uploaded 2025-04-09, 1920x1080 screen recording | obs, same file |
| Blender version | 4.3.1 | obs: window title bar and status bar, read in every segment (2:10, 23:16, 49:32, 1:15:36, 1:39:08, 1:59:45, 2:20:10); re-read by me at 18:24 and 2:24:08 |
| Blender file | `gator anim.blend` on the Windows Desktop, first saved at 49:27 | obs S2, S3 |
| Add-ons | Human Generator (HumGen tab), Rigify (viewport menu, HumGen "Generate Rigify Rig"), Sketchfab, BlenderKit, Screencast Keys, Node Wrangler, LoopTools (menu entry only), "Bproduction" (never opened) | obs S1 to S7 |
| Assets | Sketchfab "American Aligator from COTW game" by "Game-animal ripper" (15.99K verts, 54 clips, labelled CC Attribution); HumGen preset Otto, generated as "Jorge", outfit Beach Day, footwear Garden Boot; BlenderKit material "Blueprint Grid", HDRI "Bright cloudy sky" (discarded), cloth materials "Fabric" (discarded) and "Cloth" by James Middleton | obs S1, S5 |
| Blender output | 1080 x 1920, 24 fps, frames 1 to 289 (12.04 s, inf from 289 / 24), EEVEE at 100 render samples, AgX with Base Contrast, PNG RGBA 8-bit sequence `crock####` | obs S7 |
| Published output | CapCut export: 1080P, H.264 mp4, 30 fps, about 13 s; TTS voice, captions | obs S7 |

The tutorial recreates the Zack D. Films short "How To Wrestle An Alligator" as one continuous camera shot. It teaches an assemble-and-hand-key workflow: buy-in assets, a generated human with a Rigify control rig, pose-to-pose keys with Auto Keying, shipped animation clips placed in the NLA, one cloth drop, extruded arrow graphics switched by visibility keys, a three-node compositor and an edit in CapCut. It does not teach character modelling, rig building, constraints, drivers, Graph Editor work or sound design; none of those appears. The artist says several times that the animation is rushed.

Grades used below: **obs** read in a frame by a segment analyst, **said** narrator only, **inf** inferred, **unk** not shown or not readable. "Rechecked" means I opened the frame myself.

## 2. Pipeline in order

Times follow the video's chapter list (obs, info.json) where it fits the content; chapter names do not always match what happens.

1. 0:00 to 1:41. Study the reference short, pick the alligator on Sketchfab.
2. 1:41 to 5:26. Import under Cycles, hide bone shapes, replace the teeth material.
3. 5:26 to 9:10. Generate and dress the human, scale and place both characters.
4. 9:10 to 12:31. Cyclorama plane with the blueprint grid material.
5. 12:31 to 16:22. EEVEE, HDRI tried and dropped, Sun plus flat world, 9:16 output, 25 mm lens.
6. 16:55 to 18:26. Audition the shipped clips in the NLA, slide one to frame 69.
7. 18:26 to 22:45. Hand-key the tail.
8. 22:45 to 27:31. Camera keys 1, 25, 54, 83; bowl backdrop.
9. 27:31 to 34:06. Trim the clip to 69-120, hand-key jaw close and head drop.
10. 34:06 to 49:00. Rigify rig, sneak walk with Auto Keying.
11. 49:00 to 53:30. Save, postpone cloth, camera key 102 (chapter is titled "Cloth simulation setup"; no cloth is made).
12. 53:30 to 1:01:23. Camera hold and wide; crouch and landing.
13. 1:01:23 to 1:15:32. Struggle: alligator, torso rock, hands re-seated; End frame 403.
14. 1:15:32 to 1:31:06. Head press, slide, release, reaction clip in the NLA.
15. 1:31:06 to 1:39:13. Repair lost early keys; first towel drop with default cloth.
16. 1:39:13 to 1:46:43. Tune collision, set range to 289, bake.
17. 1:46:43 to 1:54:02. Cloth material, hand clean-up, towel visibility keys.
18. 1:54:02 to 1:59:01. Expression keys, depth of field, teeth colour.
19. 1:59:01 to 2:19:54. Arrows, X marks, visibility timing.
20. 2:19:54 to 2:26:43. Render settings and compositor.
21. 2:26:43 to 2:29:37. Output settings, render starts.
22. 2:29:37 to 2:35:15. Voice, CapCut edit, export.

## 3. Timestamped technical breakdown

Alligator armature is `Object_5`, body mesh `Object_130`, teeth `Object_131`. Wrestler rig is `Jorge_RIGIFY`. NLA track names all carry the prefix "American Aligator rig" before the clip name.

| Time | Operation | Blender tool | Configuration (graded) | Result |
|---|---|---|---|---|
| 0:00-1:40 | Plan from the reference | Browser | Needs a man, an alligator, a cloth, a blueprint set, arrows (said 0:22-0:47) | Shot list |
| 1:45-2:50 | Find the alligator | Sketchfab site, Sketchfab add-on | Search "aligator"; card shows Animated: Yes (54), Import model 13.11 MB (obs 2:50) | Asset chosen for its rig and clips (said 1:52) |
| 2:56-3:45 | Switch to Cycles, import | Render tab; add-on button | Cycles, GPU Compute, viewport 100 and render 300 samples (obs 3:13). Reason: EEVEE import errors (said 2:44, never shown) | Collection `glTF_not_exported` with `Icosphere` (obs 3:42) |
| 3:53-4:06 | Un-hide the model | Armature data > Viewport Display | Shapes off, Display As Stick (obs 4:02-4:06) | Stick bones |
| 4:34-5:01 | Teeth material | Material tab, `Object_131` | Imported slot removed; `Material.001` Base #E7DFCD, Roughness 0.583 (obs) | Off-white teeth |
| 5:30-6:29 | Generate human | HumGen | Male, preset Otto, Generate New Human (obs 6:17); `HG_Jorge` (obs 6:29) | A-pose human |
| 7:18-8:58 | Dress him | HumGen > Clothing | Beach Day (obs 7:21); shirt last read HSV 0.228/0.478/1.000 (obs 7:33); shorts HSV 0.176/0.475/0.439 (obs 7:57); final colours unk; Garden Boot (obs 8:08); hair hidden (obs 8:58) | Pale shirt, khaki shorts, black boots |
| 8:14-9:08 | Place characters | G, R Z 180, S | 180 deg about Z (obs 8:24); scale last read 0.3838 (obs 8:26); locations unk | Alligator about 0.38 size |
| 9:14-9:52 | Floor and wall | X; Shift+A Plane; S; E Z; Ctrl+A | Scale mid-drag 6.3959, 1.2110 (obs, final unk); extrude about 17 m on Z (obs 9:34); Apply Object Transform (obs 9:52) | L-shaped `Plane` |
| 9:57-10:32 | Round the corner | Bevel; Ctrl+R | Offset, Width 5.73 m, Segments 7, Shape 0.500 (obs 10:08); 7 loop cuts (obs 10:28) | Cyclorama |
| 10:50-12:21 | Blueprint material | BlenderKit drag; Shader Editor | Search "blueprint", first result (obs 11:14); group Scale 16.000 to -0.900 (obs 12:21) | Large grid |
| 12:33-12:42 | EEVEE, delete lamp | Render tab; X | EEVEE, Viewport 16, Render 64, Shadows on, Raytracing off (obs 12:37, rechecked) | Working engine |
| 12:55-13:31 | HDRI; matte skin | BlenderKit; Material | "Bright cloudy sky" 2048 (obs 13:16); `American_Alligator` Roughness 0 to 1.000 (obs 13:31) | |
| 13:40-14:21 | Output and camera control | Output; N > View; Camera data | 1080 x 1920, 24 fps, 1-250 (obs 13:56); Camera to View on (obs 14:03); Passepartout 1.000 (obs 14:21) | 9:16 frame |
| 14:26-15:36 | Sun | Shift+A > Light > Sun | Strength 8.090 then 9.070; Angle 20, 4.03, then 10.3 deg (obs 15:36); rotation unk | Key light |
| 14:41-16:11 | Flat world | World tab | HDRI world unlinked (obs 14:47); new World, Strength 6.6 ... 11.300 (obs 16:11); colour unk; floor Roughness 0.826 (obs 15:10) | Bright ambient |
| 15:40-16:22 | Lens and opening frame | Camera data > Lens | 50, 24, 19, 23, then 25 mm (obs 16:06); DOF off; man moved Y -0.71593 m (obs 16:21) | Wide top shot |
| 16:55-18:26 | Choose and slide a clip | NLA | "idle call shared idle" ticked, unlocked (obs 18:08); strip 1.0-145.8 to 69.000-213.800, Hold, Replace (obs 18:26, rechecked 18:24) | Head-up clip starts at 69 |
| 19:50-21:00 | Tail base | Pose Mode, R, I | `Tail01_054`: key 1; -14.1 deg Z keyed at 17, dragged to 30; +24.7 deg Z keyed at 48, dragged to 62, then about 68 (obs) | Sway |
| 21:09-22:13 | Mid tail | same | `Tail04_057` keys 0, 14, 33, 49, 75 with +3.24, +7.2, -7.68, -5.49, +12.7 deg Z (obs) | Lagging tip |
| 23:09-23:48 | First camera keys | Object Mode; K > Location, Rotation & Scale | Pose Mode attempts fail: "Nothing selected to key", "No suitable context info for active keying set" (obs 23:09, 23:19); keys at 1 and 25 (obs 23:33, 23:48) | `CameraAction` |
| 23:51.5-23:52 | Cut in the recording | none | After it an `Empty` is in the Outliner and the 3D cursor is at 0.796, -4.214, 0 (obs, my check) | Unseen edit |
| 23:59-24:47 | Bowl backdrop | Shift+A Cylinder; Shade Auto Smooth; S; X; Ctrl+A; Bevel | 32 verts, radius 1 m, depth 2 m (obs 24:05); Resize 2.643 (obs, total unk); top deleted; bevel Width 3.87 m, Segments 5 (obs 24:35); `Blueprint Grid.001`, Object coordinates, Scale -0.900 (obs 24:47) | `Cylinder`; `Plane` hidden (obs 25:10) |
| 25:08-26:16 | Camera keys 3 and 4 | K; Timeline drag | Key near 47 deleted (obs 25:18); key 36 to 59 to 54 (obs 25:42); key 68 to 78 to 83 (obs 26:06); Camera to View unticked (obs 26:18) | 1, 25, 54, 83 |
| 26:46-28:14 | Trim the clip | NLA right-click > Split Strips (Y); Delete; G | Split at 120 and 173 (obs 27:02, 27:17); middle deleted, last piece slid to 120-160.8 (obs 27:22), then deleted (obs 28:09) | One strip 69-120, Hold |
| 28:41-29:41 | NLA housekeeping | NLA; Tab; Add > Add Tracks | Stray strip 210-250.8 deleted; strip blending now Combine (obs 28:51, rechecked); tail strip `Object_5Action` 2.000-77.000, Hold, Combine (obs 29:16, rechecked); empty `NlaTrack` (obs 29:41) | Stack used from here on |
| 29:55-30:31 | Jaw close | Pose Mode `fJaw_012`; I; R | First key creates `Object_5Action.001` (obs 30:06); -35.8 deg X Global (obs 30:09); keys retimed to 116 and 135 (obs 30:31) | Mouth shuts |
| 30:46-31:41 | Head drop | R, I | `Neck03_09` 28.1 deg X at 140 (obs, key unk); `Neck02_08` keys 120, about 141, 43.9 deg X (obs 31:11); `Neck01_07` keys 120, about 141 (obs) | Head to floor |
| 32:13-33:27 | Two repairs | R, I | Jaw shut key at 110, -34.6 deg X (obs 32:41); `fRightEye_membrane_020` 116 deg Z, key 136 (obs 33:27) | Jaw 110, 116, 135 |
| 34:36-35:36 | Library pose on stock rig | HumGen > Pose > Library; A, I | Crouched "pick up" pose (obs 34:47); "HumGen only works in Object Mode" (obs 35:02); FK edits undone (obs) | Stock rig dropped |
| 35:42-36:22 | Control rig | HumGen > Pose > Rigify > Generate Rigify Rig | `Jorge_RIGIFY`, `WGTS_HG_Jorge`; pose reset (obs 36:02) | IK controls |
| 36:37-37:00 | Park neutral pose | A, I; Timeline drag; record button | Column moved to -6 (obs 36:52); Auto Keying on (obs 37:00) | Frame 1 free |
| 36:57-43:28 | First step | G, R on `hand_ik`, `foot_ik`, `torso`, `chest`, `head` | Stops 1, 11, 18, 24, 29/30, 35, 41/42; torso Y -0.089, -0.176, -0.145 m; `foot_ik.R` Z +0.221 m at 24, -41.9 deg X at 42 (obs) | Sneak poses |
| 43:33-45:18 | Plant the left foot | I; Delete; Ctrl+Z | `foot_ik.L` keys -6, 1, 11, 18, 30, 38, 42, 48, hold bar 38-42 (obs 45:18) | No slide |
| 45:21-47:08 | Second step | G, R, I | torso 54; `foot_ik.L` 60, 67; `hand_ik.L` 63; `hand_ik.R` 52 (hold from 41), 60, 71 (obs) | |
| 47:13-47:53 | Chest twist | K > Location & Rotation; R | `chest` keys -6, 1, 16, 46, 62 (obs) | |
| 48:13-49:27 | Retime, preview, save | Timeline drag; Solid shading; Save | Camera key 83 to 79 (obs 48:22); first save (obs 49:27) | 1, 25, 54, 79 |
| 51:30-52:19 | Push in for the towel | Camera to View with Auto Keying | Camera key 102 (obs 52:19); 25 mm (obs 52:02); cloth postponed (said 50:10) | Tight on head |
| 53:30-53:58 | Hold, then wide | I; navigate; autokey off | Key 139 equals 102 (hold bar, obs 53:43); key 156 (obs 53:58) | |
| 54:42-57:12 | Freeze, slide in, crouch | A, I; G Y on `root`; IK controls | All bones keyed at 135; root Y -0.85658 m at 140 (obs 55:42); crouch keys at 145 (obs) | |
| 58:13-58:38 | Retime | Timeline select, G | Columns 135, 140, 145 moved to about 129, 134, 139 (obs; -6 inf) | Crouch meets camera cue |
| 58:43-1:00:37 | Landing | A, G Y; `torso`; hands | Frame 149: all Y -0.57815 m; torso (-0.038, -0.283, -0.281) m; `hand_ik.L` -122 deg Z (obs) | Kneeling on the alligator |
| 1:02:45-1:03:42 | Camera push | Auto Keying | Key 180 (obs 1:03:22) | |
| 1:04:17-1:05:57 | Struggle clip tried | NLA | "hit chest back": 197.0-221.8, Hold (obs 1:05:02, rechecked), then 153.0-177.8, End stretched to 183.300, Extrapolation Nothing, track unticked (obs 1:05:47, rechecked) | Parked, muted |
| 1:06:03-1:08:25 | Hand-keyed struggle | Pose Mode, Dope Sheet, autokey | `Spine3_05` about 151 to 204 (8 keys); `RightForeArm_025` 151, 165, 175; `RightArm_024` 181, 187; `Spine1_03` 151, 158; `Tail01_054` 155, 164, 176, 188, 200 (obs) | Body bucks |
| 1:08:35-1:10:52 | Wrestler rocks | `torso`, `chest`, `head` | torso about 139, 149, 158, 164, 171, 175, 183; 12.9 deg X at 159; head -35.4 deg X at 175, -17.9 at 182 (obs) | |
| 1:11:02-1:13:27 | Hands stay on | `hand_ik.R`, `hand_ik.L` | Right: about 139, 149, 158, 163, 170, 177, 182, 187, 193, 195, 201, 211; left: about 138, 149, 158, 166, 175, 184, 189, 195, 204 (obs) | Contact by re-keying |
| 1:13:35-1:15:32 | Preview speed; longer scene; chest | Solid; Output; R | fps 6.5 to 12.94 (obs); End 250 to 403 (obs 1:14:28, rechecked); `chest` about 161, 170, 186, 199, 208 (obs) | Range 1-403 |
| 1:16:52-1:22:22 | Camera in on the head | Camera, autokey, Ctrl+Z | Keys 196, about 209 (obs 1:17:12); 222 and 245 tried, 234 kept (obs 1:22:22) | |
| 1:17:42-1:20:57 | Press and slide | `Neck02_08`; `hand_ik`, `torso`, `head` | Neck keys 208, about 227; hands, torso, head 219-221 to 240 (obs); angles unk | |
| 1:22:32-1:25:32 | Head wag, lift, drop | `Head_010`; `Neck03_09` | Head about 234, 237, 245, 254, 265; neck about 241, 256, 264 (obs) | |
| 1:24:55-1:25:20 | Reaction clip | NLA | "hit chest back" ticked again; strip mid-drag 190.0-220.3 (rechecked 1:24:56.6), 266.0-296.3, then 263.000-293.300; Nothing, Replace, blends 0 (obs 1:25:20) | Clip runs from 263 |
| 1:25:49 | Jump cut | none | Camera keys 252, 265 replaced by about 255, about 287 (obs) | Off-screen re-key |
| 1:26:37-1:30:27 | Release and step off | `hand_ik`, `torso`, `foot_ik`, `head` | Hands 243, 253; torso about 252, 264, 272, 280, 293, 304; hands 264, 272; feet 280 to 310; `hand_ik.L` to 312 (obs) | |
| 1:31:27-1:32:52 | Lost early motion | Dope Sheet; R | Action empty before about 110 (obs 1:31:52); `Neck02_08` about 104; `Tail01_054` about 11, 23, 34, 50 (obs, rechecked 1:33:47) | Re-keyed |
| 1:34:32-1:35:49 | Towel plane | Cursor (Surface Project); Shift+A Plane; S, G | Size 2 m at -0.00515, -4.59, 0.488 (obs 1:35:12); Resize 0.279; X 1.601, 0.955; Z +0.45439, -0.40646; Y -0.16269 m (obs) | `Plane.001` |
| 1:36:15-1:36:50 | Densify | Ctrl+R; Subdivide | Loop cuts 3, 1, 4; Subdivide, 1 cut, three times (obs); final count unk | |
| 1:37:03-1:38:00 | Cloth, sim start | Armature display; Physics > Cloth; Cache | Bones Wire (obs 1:37:22); Cloth defaults (obs 1:37:29); stray key deleted, autokey off (obs 1:37:47); Simulation Start 83 (obs 1:38:00) | |
| 1:38:04-1:39:11 | Collider, tests | Physics > Collision; Spacebar; G | Armature cannot take Collision (obs 1:38:04); `Object_130` Collision (obs 1:38:24); cloth slides off by 108-113; Y +0.14042, -0.011136 m (obs 1:38:55); second test holds (obs 1:39:11) | |
| 1:39:34-1:39:40 | Bigger towel | Edit Mode S; Ctrl+A | Scale last live 1.8625 (obs, final unk); Location, Rotation, Scale applied (obs) | |
| 1:39:41-1:40:17 | Ground collider | Physics > Collision | `Cylinder` collision added then removed (obs); `Plane.002`, size 2 m at -0.122, -4.84, -0.0226, Collision (obs 1:40:11) | |
| 1:40:43-1:44:08 | Cloth collision settings | Cloth > Collisions | Quality 2, 4, 3, 4; Self Collisions on; self Distance 0.015, 0.00616, then 0.00307 m; object Distance 0.015, 0.0373 (slip), then 0.001 m (obs, rechecked 1:44:10) | |
| 1:41:10-1:41:40 | Collider friction | `Object_130` > Softbody & Cloth | Friction to 80.000 (obs 1:41:40, rechecked) | Cloth grips |
| 1:42:22-1:42:59 | Re-origin, raise, shift | Set Origin; G | Origin to Center of Mass (Surface); Z +0.65587 and +0.42628 m; Y -0.071636 m (obs) | Over the eyes |
| 1:44:36-1:44:58 | Final range | Cache; Output | Simulation End 289 (obs 1:44:36); scene End 403 to 289 (obs 1:44:58, rechecked) | 1-289 |
| 1:45:10-1:45:34 | Bake | Cache > Bake All Dynamics | Quality 5; 207 frames in memory (19.0 MiB) in about 20 s (obs, rechecked 1:45:12, 1:45:34) | |
| 1:45:45-1:46:53 | Clean-up | Shade Smooth; Subdivision; Outliner | Keep Sharp Edges; stack Cloth then Subdivision, levels 1 and 2 (obs 1:46:12); `Plane.002` hidden in viewport and render (obs 1:46:53) | |
| 1:47:05-1:48:25 | Towel material | BlenderKit | Search "cloth"; "Fabric" replaced by "Cloth" (obs 1:48:25) | Yellow plaid |
| 1:49:12-1:51:47 | Hand over towel | `hand_ik.R`, autokey, Right Arrow | Corrections on frames 148 to 253, 1-10 cm and 1-20 deg (obs) | |
| 1:53:01-1:53:16 | Towel visibility | Object > Visibility | Frame 89 both off, frame 90 both on, keyed (obs) | |
| 1:55:03-1:57:04 | Expression | HumGen > Expression > 1-Click | "angry yell"; Strength keys 170 0.000, 189 0.864, 223 0.248, 247 1.000, 264 0.584, 273 0.928 (obs) | |
| 1:57:46-1:58:18 | Depth of field | Camera data | DOF on, Focus on Object `Empty`, F-Stop 2.8, 0.7, 0.8, then 1.6 (obs, rechecked 1:57:58, 1:58:18) | |
| 1:58:48-1:58:53 | Darker teeth | `Material.001` | Value 0.521 to 0.282, #918A7F last read (obs) | |
| 1:59:46-2:01:08 | Arrow mesh | Shift+A Plane; Ctrl+R; K; Select Invert; X; E Z | Loop cuts 2, 1, 1; two knife cuts; extrude Z -0.045638 m (obs 2:00:56); second extrude removed with L, X | Arrow slab |
| 2:01:11-2:01:31 | Size and place | S; Set Origin; Shift+S | Scale 0.292 (obs); Origin to Center of Mass; Selection to Cursor; stray autokeys deleted (obs) | `Plane.003` |
| 2:01:52-2:05:23 | Entry keys, four arrows | I; Shift+D; R Z | `Plane.003` 0, 44; `Plane.004` 0, 23; `Plane.005` 2, 25; `Plane.006` 2, 19, 35 (obs) | |
| 2:05:38-2:06:13 | Arrow materials | Material tab; Ctrl+L (said) | `Material.002` #9F371D, Roughness 0.229; `Material.003` #E7280F, Emission #FF6718, Strength 2.700 (obs) | |
| 2:06:54-2:09:12 | X marks | Shift+A Text; Geometry; Shift+D; R X 90; Ctrl+P | Extrude 0.03 m, scale 0.540 (obs); parents `Plane.006`, `Plane.004`, `Plane.005` (obs) | |
| 2:10:17-2:11:14 | Exits | I | `Plane.004` 49, 60; `Plane.005` 49, 56; `Plane.006` 51, 58 (obs) | |
| 2:11:55-2:12:55 | Collection | M > New Collection | "arrows" (obs 2:12:05); collection visibility could not be keyed (obs, said 2:12:32) | |
| 2:13:37-2:15:16 | Hide first group | Object > Visibility | Four arrows and three X texts: on at 57, off at 58 (obs) | |
| 2:15:27-2:19:12 | Down arrow | Shift+D; S; R; I; Visibility | `Plane.007` scale 0.082; keys about 209, 217, 225, 231, 237; off 207, on 208-237, off 238 (obs) | |
| 2:20:05-2:22:44 | Final render settings | Render tab | Render samples 100; compositor GPU; AgX, Base Contrast; motion blur on, Shutter 0.50 to 0.20, Steps 1 to 3 (obs) | |
| 2:22:56-2:23:42 | Glare | Compositor | Fog Glow, High, Mix 0.000, Threshold 1.000, Size 8 (obs) | |
| 2:23:47-2:25:17 | Lens distortion | Compositor; Viewport Shading > Compositor Always | Dispersion 0.030 (2:24:08), Distortion 0.030 (2:24:43), Fit on (2:25:14) (obs, rechecked) | |
| 2:25:27-2:25:59 | Missing arrow | Outliner | `Plane` camera icon turned off (obs 2:25:59) | Arrow renders |
| 2:27:16-2:28:27 | Output | Output tab | 1-289, PNG RGBA 8, Compression 4 %, folder "crock xack d", Follow Scene (obs) | |
| 2:29:00-2:29:37 | Render | Render > Render Animation | 4.4 to 4.7 s a frame (obs); cut at frame 13 | |
| 2:29:38-2:30:40 | Voice | Copilot; Google Cloud TTS demo | Voice en-US-Chirp3-HD-Fenrir, speed 1.00, pitch 0.00; captured by screen recording (obs, said) | |
| 2:30:46-2:35:05 | Edit | CapCut | Render mp4 (12:02) over the trimmed voice; one sentence removed; auto captions; a filter; Saturation 17; 1080P H.264 30 fps (obs) | |

## 4. Technique catalogue

### 4.1 Asset import and cleanup
- **Goal:** a rigged, animated alligator without modelling.
- **Steps:** Sketchfab add-on search and import; Armature data > Viewport Display, Shapes off and Display As Stick; delete the teeth material and add a plain one; raise body roughness; rotate and scale.
- **Values:** Cycles during import (obs 2:56); teeth #E7DFCD, Roughness 0.583 (obs 4:51-5:01), later darkened to about #918A7F (obs 1:58:52); body Roughness 1.000, IOR left at 1000 (obs 13:31); R Z 180 (obs 8:24); scale 0.3838 last read (obs 8:26).
- **Shortcuts:** G, R, S, X.
- **Why:** the model ships with a rig and 54 clips (said 1:52).
- **What went wrong:** an icosphere bone shape hid everything (obs 3:46); teeth texture arrived flat violet (obs 4:37); body was glossy (obs 13:21); model far too big (said 6:32).

### 4.2 Character generation and rig
- **Goal:** a posable man.
- **Steps:** HumGen preset, outfit, colours, boots, hair hidden; later Pose > Rigify > Generate Rigify Rig.
- **Values:** preset Otto (obs 6:08); height 1.62 m as generated (obs 7:12); rig `Jorge_RIGIFY`, widgets `WGTS_HG_Jorge` (obs 36:02). No IK/FK switch is touched; limbs are driven only by `hand_ik` and `foot_ik` (obs S2).
- **Why:** the Rigify rig is the better option for movement (said 35:38).
- **What went wrong:** the stock rig is FK and was abandoned (obs 35:36); generating the Rigify rig threw away the library pose and its keys (obs 36:02); the HumGen panel does not work in Pose Mode (obs 35:02).

### 4.3 Set
- **Goal:** a seamless blueprint backdrop.
- **Steps, first version:** plane, scale, extrude one edge up, apply transforms, bevel the corner, loop cuts, BlenderKit "Blueprint Grid", change the group's Scale.
- **Steps, final version (23:59):** cylinder, Shade Auto Smooth, scale, delete the top, apply, bevel the bottom rim, copy of the material.
- **Values:** plane bevel 5.73 m, 7 segments (obs 10:08); cylinder bevel 3.87 m, 5 segments (obs 24:35); grid Scale -0.900 (obs 12:21, 24:47); Roughness 0.826 (obs 15:10); cylinder material uses Object coordinates (obs 24:47).
- **Shortcuts:** Shift+A, S, E, Ctrl+A, Ctrl+R, X.
- **Why:** apply transforms so the bevel is even (said 9:47).
- **What went wrong:** first loop cut undone (obs 10:24). The old `Plane` was only hidden in the viewport and later covered an arrow in the render (obs 2:25:42).

### 4.4 Lighting and world
- **Goal:** bright, flat, soft-shadowed look.
- **Steps:** delete the default lamp; try an HDRI, unlink it; add a Sun; new World with a raised strength.
- **Values:** Sun Strength 9.070, Angle 10.3 deg, Shadow on (obs 15:28-15:36); World Background Strength 11.300 (obs 16:11, still 11.300 at 28:51 rechecked); HDRI strength 0.300 before removal (obs 14:41).
- **Why:** a smaller sun angle makes the shadows read (said 15:17).
- **Unknown:** Sun rotation, World colour. No segment shows the Sun again after 15:36.

### 4.5 Camera
- **Goal:** one continuous move that replaces cuts.
- **Steps:** Numpad 0; tick Camera to View; navigate; key with K > Location, Rotation & Scale (or with Auto Keying later); drag keys in the Timeline to retime; untick Camera to View when done.
- **Lens:** 25 mm, Perspective, clip 0.1-100 m, set at 15:43-16:06 after trying 24, 19, 23 (obs S1) and unchanged at 25:10, 52:02, 1:31:07, 1:57:58 (obs). Focal length is never keyed; the "zooms" are dollies (inf S2).
- **Depth of field:** off until 1:57:54, then on with focus object `Empty` and F-Stop 1.6 (obs 1:58:18, rechecked). The Empty is Plain Axes, size 1 m (obs 2:26:34, my check); its position is unk.
- **Curves:** never edited; no Graph Editor in the whole video (obs by absence, all segments).

| Frame | Video time set | What the key frames | Lens | Source |
|---|---|---|---|---|
| 1 | 23:33 | Straight down, close on the alligator's back | 25 mm | S2 |
| 25 | 23:48 | Straight down, wider; whole alligator, man's boots at top | 25 mm | S2 |
| 54 | 25:33, dragged from 36 | Low, along the ground; alligator below, man behind | 25 mm | S2 |
| 79 | 25:56 at 68, dragged to 83, then 79 at 48:20 | Low three-quarter close-up of head and jaws | 25 mm | S2 |
| 102 | 52:19 | Tighter on the head for the towel | 25 mm | S3 |
| 139 | 53:38 | Same as 102 (hold) | 25 mm | S3 |
| 156 | 53:58 | Wide, wrestler in frame for the leap | 25 mm | S3 |
| 180 | 1:03:22 | Pushed back in on the struggle | 25 mm | S3 |
| 196 | 1:16:52 | Push toward the head | 25 mm | S4 |
| about 209 | 1:17:12 | Low and close on head and hands | 25 mm | S4 |
| 234 | 1:22:22 | Drift to the side | 25 mm | S4 |
| about 255 | off screen (cut at 1:25:49) | unk | 25 mm | S4 |
| about 287 | off screen (cut at 1:25:49) | Not described; just before it, frame 282 renders as a low front view, towel-covered head large, wrestler stepping off behind (obs 2:26:34, my check) | 25 mm | S4, S7 |

All thirteen keys are visible together at 1:57:58 (rechecked; ruler positions give 1, 25, 54, 79, 102, 139, 156, 180, 196, 209, 234, 255, 287 to within a frame).

- **What went wrong:** keying while in the alligator's Pose Mode failed twice (obs 23:09, 23:19); keys were re-timed repeatedly; a stray edit in locked camera view needed two undos (obs 58:03).

### 4.6 Alligator animation, including the NLA
- **Goal:** lie still, wag the tail, raise the head and roar, close the mouth, struggle, react to the release.
- **Method:** shipped clips as NLA strips for the big moves; forward-kinematic bone rotation keys in the armature's active action for everything else. No IK, constraints or drivers (obs S1 to S4).
- **Steps for a clip:** tick the track's checkbox, unlock it, drag the strip to the cue frame; Split Strips at the playhead and delete what is not wanted.
- **Steps for hand keys:** Pose Mode, select bone, I, change frame, R, I.
- **Values:** strips in section 6 point 1. Jaw `fJaw_012` 110, 116, 135; neck `Neck02_08` 120, 141, later about 104, 208, 227; `Neck03_09` about 241, 256, 264; `Head_010` about 234 to 265; struggle keys about 151 to 204 (obs S2 to S4).
- **Shortcuts:** I, R, G, Y (shown in the NLA menu), Tab, Delete, Ctrl+Z.
- **Why:** two butted strips jumped, and a clip's last frame would not blend into hand keys, so the artist keeps short clips and keys the rest (said 27:31, 1:05:29).
- **What went wrong:** a jaw key at 116 held the mouth open for every earlier frame until a shut key was added at 110 (obs 32:13-32:41); an eye bone was rotated by accident (obs 33:16); early tail and neck motion was found missing at 1:31:27 and re-keyed (obs).

### 4.7 Wrestler animation method
- **Goal:** sneak up, leap on, hold, release, step off.
- **Steps:** key every bone once, move that column to -6; Auto Keying on; at each stop move two to four IK controls with G, sometimes R; play back; add an unchanged key with I where a limb must hold; select and drag key columns to retime.
- **Values:** sneak stops every 6 to 12 frames (obs S2); whole-rig hold about 71 to 129; `root` Y -0.857 m at about 134; crouch about 139; landing 149 (obs S3); release 243 to 293 with poses every 8 to 13 frames (obs S4). All offsets read are single-drag increments, not absolute poses.
- **Contact:** hands are not attached to the alligator. `hand_ik.R` and `hand_ik.L` are re-posed every 5 to 10 frames (obs S3, S4).
- **Shortcuts:** A, I, G, R, K, Ctrl+Z, Spacebar, Ctrl+S.
- **Why:** the body is only on camera briefly, so accuracy is traded for speed (said 46:31, 1:12:29).
- **What went wrong:** long undo chains on the left foot (obs 44:55); the crouch was keyed six frames late (obs 58:18); the leap has no airborne key and reads as a slide (said 1:00:55); playback ran at 6 to 13 fps, so timing was judged slow (obs S3, S4).

### 4.8 Cloth towel
- **Goal:** a towel that drops over the alligator's eyes at about frame 83.
- **Steps:** cursor on the head; add plane; scale; loop cuts and three subdivides; Physics > Cloth; Cache Simulation Start 83; Collision on the body mesh; later enlarge, apply transforms, add a private ground collider, raise collider friction, turn on self collision, shrink distances, set End 289, Bake All Dynamics; then Shade Smooth, Subdivision modifier, material, visibility keys.
- **Values:** the table in section 6 point 3.
- **Shortcuts:** Shift+A, S, G, Ctrl+R, A, Tab, Ctrl+A, Spacebar, Ctrl+S.
- **Why:** cloth is heavy, so it is done last (said 50:10); a separate ground plane so only the cloth is affected (said 1:40:07).
- **What went wrong:** Auto Keying wrote a key on the plane (obs 1:35:14); Collision cannot go on an armature (obs 1:38:04); default cloth slid off the snout (obs 1:38:42); object Distance sat at 0.0373 m by mistake (obs 1:43:32); hands passed through the baked cloth and were fixed by hand on the camera side only (said 1:48:50).

### 4.9 Expressions
- **Goal:** a strained face during the hold.
- **Steps:** select the human in Object Mode; HumGen > Expression > 1-Click > "angry yell"; open Strength; click the animate dot on the "Angry Yell" slider; drag the slider at other frames with Auto Keying on (inf).
- **Values:** 170 = 0.000, 189 = 0.864, 223 = 0.248, 247 = 1.000, 264 = 0.584, 273 = 0.928 (obs 1:56:01-1:57:04).
- **Not used:** Face Rig tab (said only), any bone or shape-key editing.
- **What went wrong:** the panel shows "No human selected" until the rig is selected (obs 1:55:03).

### 4.10 Arrow graphics
- **Goal:** instruction arrows and X marks as real objects in the scene.
- **Steps:** plane; loop cuts for shaft and head lines; two knife cuts for the point; select arrow faces, invert, delete; extrude down; scale; origin to centre of mass; snap to cursor; duplicate with Shift+D and delete the inherited keys each time; text object "X", extruded, parented to its arrow with Ctrl+P > Object.
- **Values:** extrude 0.045638 m (obs 2:00:56); object scale 0.292, never applied (obs 2:13:37); down arrow 0.082 (obs 2:16:19); text Extrude 0.03 m, scale 0.540 (obs 2:07:40-2:07:49); materials in the table row at 2:05:38.
- **What went wrong:** Auto Keying wrote keys while modelling (obs 2:01:11); an accidental second extrude (obs 2:01:00); R X 90 on the wrong axis twice (obs 2:02:22, 2:04:26); a spare `Text.002` is left loose in the scene (obs 2:12:06).

### 4.11 Visibility timing
- **Goal:** objects appear and vanish on exact frames.
- **Steps:** Object properties > Visibility > Show In; on the last wanted frame key Viewports and Renders while ticked; step one frame; untick both and key again.
- **Values:** towel off at 89, on at 90 (obs 1:53:16); first arrow group on at 57, off at 58 (obs 2:15:16); down arrow off 207, on 208, on 237, off 238 (obs 2:19:10).
- **Shortcuts:** Left and Right Arrow to step frames.
- **What went wrong:** collection visibility could not be keyed the way he tried (obs 2:12:55); hiding a parent did not hide its X child (obs 2:14:40); a duplicate inherited the hide keys (obs 2:15:29); the hide at 58 lands before `Plane.004` finishes leaving at 60 (obs).

### 4.12 Compositor
- **Goal:** soft glow and slight lens distortion.
- **Graph:** Render Layers Image, Glare, Lens Distortion, then both Composite and Viewer (obs 2:24:57, rechecked 2:25:14).
- **Values:** Glare Fog Glow, High, Mix 0.000, Threshold 1.000, Size 8; Lens Distortion Distortion 0.030, Dispersion 0.030, Fit on, Projector and Jitter off (obs, rechecked); compositor Device GPU (obs 2:21:11); viewport Compositor set to Always (obs 2:25:02).
- **Shortcut:** Shift+A (said 2:22:56).
- **What went wrong:** Distortion 0.7 bulged the picture (obs 2:24:23); dark curved corners until Fit was ticked (obs 2:25:06-2:25:14).

### 4.13 Render and output
- **Values:** EEVEE; Viewport 16 and Render 100 samples; Shadows on, Rays 1, Steps 6; Raytracing on, Screen-Trace, 1:2, Denoising and Fast GI on; Motion Blur on, Center on Frame, Shutter 0.20, Steps 3, Max Blur 32 px; Film Filter 1.50 px, Transparent off; AgX, Base Contrast, Exposure 0, Gamma 1 (obs 2:20:10-2:22:44). Output 1080 x 1920, 24 fps, 1-289, PNG RGBA 8-bit, Compression 4 %, Overwrite on, Follow Scene (obs 2:27:18-2:28:27). About 4.2 to 5.1 s per frame (obs).
- **Why:** an image sequence lets one bad frame be re-rendered (said 2:27:31).
- **What went wrong:** Viewport samples raised by mistake (obs 2:20:10); default motion blur too strong (obs 2:22:06); a viewport-hidden plane rendered and hid an arrow (obs 2:25:36).

### 4.14 Edit outside Blender
- **Steps:** shorten the script with Copilot; play it in the Google Cloud Text-to-Speech demo and screen-record it; in CapCut stack the render over the recording, trim the voice, cut one sentence so 17:21 of voice fits 12:02 of picture, auto captions, a caption template, a filter, an adjustment layer.
- **Values:** voice en-US-Chirp3-HD-Fenrir, Speed 1.00, Pitch 0.00 (obs 2:30:12); project and export 30 fps, 1080P, H.264 (obs 2:32:41, 2:34:40); Saturation 17 (obs 2:34:42); caption font after the template DMSans-BoldItalic, size 17 (obs 2:33:37).
- **Script content:** four instructions (approach from behind; cover the eyes; mount and pin the head; release by pushing the head forward and jumping back); the third was cut (inf from the caption list, S7).
- **What went wrong:** a caption misheard a word (obs 2:33:42); deleting the reference clip removed the new caption track (obs 2:34:08); saturation was remembered only at the export dialog (obs 2:34:40). No music or sound effects are added (obs).

## 5. Master timeline (scene frames)

Frames marked "about" were measured against a timeline ruler, good to one frame.

| Frame | Event | Source |
|---|---|---|
| -6 | Neutral stance keyed on every Rigify bone | S2 |
| 0 | `Plane.003` and `Plane.004` first keys | S6 |
| 1 | Scene start; camera key (top-down close); wrestler first sneak pose | S2 |
| 2 | `Plane.005`, `Plane.006` first keys; tail strip starts (2.0) | S6, S2 |
| about 11, 23, 34, 50 | Re-keyed `Tail01_054` sway | S4 |
| 11, 18, 24, 29/30, 35, 42 | Sneak stops, first step | S2 |
| 19 | `Plane.006` pushed further out of frame | S6 |
| 23, 25, 35 | `Plane.004`, `Plane.005`, `Plane.006` arrive | S6 |
| 25 | Camera key (top-down wide) | S2 |
| 44 | `Plane.003` ends its creep | S6 |
| 48, 54, 60, 67, 71 | Second step keys | S2 |
| 49 to 60 | Arrows leave: side arrows from 49, front from 51; out at 56, 58, 60 | S6 |
| 54 | Camera key (low, along the ground) | S2 |
| 57 / 58 | First arrow group last visible / hidden | S6 |
| 69 | Head-up clip starts | S1, S2 |
| about 71 to 129 | Wrestler held still | S3 |
| 77 | Tail strip ends (held after) | S2 |
| 79 | Camera key (head close-up) | S2 |
| 83 | Cloth simulation starts | S4 |
| 89 / 90 | Towel hidden / visible | S5 |
| 102 to 139 | Camera holds tight on the head | S3 |
| about 104 | `Neck02_08` lead-in key | S4 |
| 110, 116, 135 | Jaw shut, open, shut | S2 |
| 120 | Head-up clip ends, pose held; neck keys start | S2 |
| about 134 | `root` slides the wrestler in | S3 |
| 136, about 141 | Eye-membrane repair key; neck down | S2 |
| about 139 | Crouch | S3 |
| 148 to 253 | `hand_ik.R` clean-up keys over the towel | S5 |
| 149 | Landing, kneeling, hands on the head | S3 |
| about 151 to 204 | Alligator struggle keys (spine, arm, tail) | S3 |
| 156 | Camera key (wide) | S3 |
| 158 to 211 | Torso rock, chest and head follow, hands re-seated | S3 |
| 170, 189, 223, 247, 264, 273 | Expression 0.000, 0.864, 0.248, 1.000, 0.584, 0.928 | S5 |
| 180 | Camera key (pushed in) | S3 |
| 196, about 209 | Camera keys (toward head and hands) | S4 |
| 207 / 208 | Down arrow hidden / visible | S6 |
| 208 to about 227 | Head pressed down (`Neck02_08`) | S4 |
| about 209 to 237 | Down arrow drops, bobs, rises | S6 |
| 219-221 to 240 | Hands slide up the snout | S4 |
| 234 | Camera key (side drift); head wag starts (to about 265) | S4 |
| 237 / 238 | Down arrow last visible / hidden | S6 |
| about 241, 256, 264 | `Neck03_09` lift and drop | S4 |
| 243 to 280 | Release: hands off 243, 253; lean back 264; standing 272; step off 280 | S4 |
| about 255 | Camera key | S4 |
| 263.0 to 293.3 | "hit chest back" strip | S4 |
| about 274, 292 | `Object_5` object-transform keys, content unk | S4 |
| about 287 | Last camera key | S4 |
| 289 | Scene end and cloth cache end | S5, S7 |
| 293 to 313 | Walk-back keys, outside the rendered range | S4 |

## 6. Reconciliation notes

### Point 1. NLA on the alligator
The segment files describe four different moments of the same stack, and they are consistent once laid in order. Frames I opened: 18:24, 26:46, 28:51, 29:16, 1:05:02, 1:05:47, 1:24:56.6, 1:31:27.

| Track | History | State when last seen | In the final? |
|---|---|---|---|
| Active action `Object_5Action.001` | Created by the first jaw key at 30:06 (S2) | Keys from about 110 at 1:31:27; from about 11 to about 300 after the re-keys (1:33:47) | Yes |
| `NlaTrack` | Added empty at 29:41 (S2) | Ticked, empty | No effect |
| `Object_5Action` | The tail keys of 20:21-22:13. By 28:51 they are no longer in the action slot (it reads "No Action") but in a track; the strip reads 2.000-77.000, Hold, Combine at 29:16. The push-down itself is not on screen | Ticked, strip about 2 to 78 (1:31:27) | Present, but see "other contradictions" |
| "idle call shared idle" | 1.0-145.8 slid to 69.000-213.800 (18:24). Split at 120 and 173, middle deleted, last piece slid to 120-160.8, then deleted; a stray 210-250.8 piece deleted. Left as 69.000-120.000, Hold; blending read Replace until 28:06 and Combine at 28:51, change not seen | Ticked, about 70 to 120 (1:24:56.6; S4 also at 1:25:02) | Yes: head-up and roar |
| "hit chest back" | First try: 197.0-221.8, Hold (1:05:02), moved to 153.0-177.8, End stretched to 183.300 (now 30.3 long), Extrapolation Nothing, track unticked (1:05:47). Second use: ticked again at 1:24:56, dragged +37 (I read "Dx: 37.0000" with 190.0-220.3 mid-drag), to 266.0-296.3, then 263.000-293.300 | Ticked, 263.000-293.300, Nothing, Replace (1:31:27) | Yes: reaction at the release |
| All other clips | Not enabled after the audition at 17:10-17:45 in any frame seen | Unticked, locked | No |

So S3's "tried and abandoned" and S4's "re-enabled" are the same strip twenty minutes apart. S4's first reading of 190.0-220.3 is a mid-drag value, not a contradiction with S3's 153.0-183.3. No segment shows the NLA after 1:31:27, so the final state rests on that frame.

### Point 2. Frame range
Checked at 21:54, 1:14:28, 1:24:56.6, 1:44:58, 2:24:08, 2:27:22. End is 250 from the start until 1:14:25, 403 from 1:14:28 (still 403 at 1:24:56 and 1:33:47), and 289 from 1:44:58 (cloth cache End was set to 289 at 1:44:36). Start is 1 throughout. The render used 1 to 289. S4's keys out to about 313 were made while End was 403 and fall outside the final range; the walk-back after 289, the last 4.3 frames of the reaction strip and the 292 object key are never rendered.

### Point 3. Cloth, collision and cache
Checked at 1:41:40, 1:42:10, 1:44:10, 1:45:12, 1:45:34. All values obs. "Order" is the sequence in which settings were changed after the Cloth modifier was added; a dash means the default was never touched.

| Order | Time | Object | Setting | Final value |
|---|---|---|---|---|
| - | 1:37:29 | `Plane.001` Cloth | Quality Steps / Speed Multiplier | 5 / 1.000 |
| - | 1:37:29 | Cloth | Vertex Mass / Air Viscosity / Bending Model | 0.3 kg / 1.000 / Angular |
| - | 1:37:29 | Cloth | Stiffness Tension / Compression / Shear / Bending | 15 / 15 / 5 / 0.5 |
| - | 1:37:29 | Cloth | Damping Tension / Compression / Shear / Bending | 5 / 5 / 5 / 0.5 (Bending read at 1:37:29; row half cut off at 1:42:10) |
| - | 1:37:29 | Cloth | Internal Springs, Pressure, pin group | off, off, none |
| 1 | 1:37:56 | Cache | Simulation Start | 83 (was 1) |
| 2 | 1:38:24 | `Object_130` | Collision added | Damping 0.100, Thickness Outer 0.020, Inner 0.200, Single Sided on (read 1:41:40) |
| 3 | 1:39:52-1:40:02 | `Cylinder` | Collision added, then removed | none |
| 4 | 1:40:11 | `Plane.002` | Collision added | cloth-side values unk |
| 5 | 1:40:43-1:45:10 | Cloth > Collisions | Quality | 5 (2, 4, 3, 4, 5) |
| 6 | 1:40:53 | Cloth | Self Collisions | on, Friction 5.000 |
| 7 | 1:40:57, 1:43:37 | Cloth | Self Distance | 0.00307 m (0.015, 0.00616) |
| 8 | 1:41:12-1:41:40 | `Object_130` | Friction | 80.000 |
| 9 | 1:43:27-1:44:08 | Cloth | Object Collisions Distance | 0.001 m (0.015, 0.0373) |
| - | | Cloth | Impulse Clamping (both) | 0.000 |
| 10 | 1:44:36 | Cache | Simulation End | 289 (was 250) |
| 11 | 1:45:12 | Cache | Bake All Dynamics | 207 frames in memory, 19.0 MiB; Disk Cache off |
| 12 | 1:46:12 | Modifiers | Subdivision after Cloth | Catmull-Clark, viewport 1, render 2 |

Placement arithmetic: the creation height 0.488 plus the four Z moves read (+0.45439, -0.40646, +0.65587, +0.42628) gives 1.618, which matches the Z location 1.6181 read at 1:52:54. So all four moves were kept (inf); S4's doubt about an undo is resolved. X also matches (-0.00515 - 0.02016 = -0.0253). Y does not match by about 0.06 m, so at least one Y move or the origin reset is unaccounted for.

### Point 4. Camera
One table, in section 4.5. Checked at 1:30:57 and 1:57:58: thirteen keys, including the frame 1 key that S4's list leaves out (its view started near frame 40). Lens 25 mm from 16:06 to the end, never keyed. Depth of field off until 1:57:54, then F-Stop 1.6 on focus object `Empty`.

### Point 5. Engine
Checked at 12:37, 12:38-12:50, 1:48:27-1:48:32, 2:24:08, 2:25:14. The engine field reads EEVEE in every one, as S5 and S7 also read it. Cycles is seen only from 2:56 to 12:33. No segment reports a later switch. Confirmed, with the limit that the Render tab is off screen for most of the video.

### Point 6. Lens Distortion values
Checked at 2:24:08 and 2:25:14. At 2:24:08 the node reads Distortion 0.000, Dispersion 0.030, Fit unticked: dispersion had been set and distortion not yet. At 2:25:14 it reads Distortion 0.030, Dispersion 0.030, Fit ticked. Both S7 statements are true at their own times. The final values are 0.030 / 0.030 with Fit on.

### Other contradictions found
1. **Raytracing.** S1 reads it off at 12:37; S5 and S7 read it on at 1:48:32 and 2:20:45. I confirmed both. The moment it was ticked is in no segment and I did not find it.
2. **Tail key frames.** S1 reads `Tail01_054` at 1, 30, about 68 and `Tail04_057` at 0 to 75. At 29:01 the same keys sit at about 33 and 70, and about 35, 51, 77, and the strip reads 2.000-77.000. I measured 21:54 (1, 31, 68) and 29:01 myself. The whole tail motion sits two frames later than S1 recorded; when it moved is not on screen (inf: when the action became a strip).
3. **The `Empty`.** No segment records its creation. It is absent at 23:50 and present at 23:52.5, across a recording cut. It becomes the depth-of-field focus target two hours later.
4. **Camera hold key.** Narration places it at 140; the frame field and my ruler measurement give 139.
5. **Narrated range.** Said as 0 to 288; the fields read 1 and 289 (S7).
6. **Frame rate.** Unread in S6; 24 fps in S1, S5, S7. CapCut runs at 30 fps (S7).
7. **Chapter names.** "Cloth simulation setup" (49:00) has no cloth; "Simulation refinement" (1:31:06) has no tuning (S3, S4).
8. **Object and mesh names.** The towel object is `Plane.001` with mesh data `Plane.002`; the ground collider object is also called `Plane.002` (S4, S5).
9. **S2's unknown lens time.** S2 could not tell when 25 mm was set; S1 shows it at 16:02-16:06.

## 7. Not recoverable from the video

- Camera location and rotation at every key, and the framing of the key at about 255.
- Sun rotation; World colour; position of the focus `Empty`.
- Every absolute bone pose. Only single-drag increments were readable, and many were repeated or undone.
- Angles for the head press, head wag, neck lift and the whole release (1:17:42 to 1:30:27).
- What the `Object_5` object-transform keys at about 274 and 292 do.
- Final clothing colours; final plane and cylinder scales; final teeth colour after the picker closed.
- Towel mesh resolution; its final edit-mode scale; size and collision values of `Plane.002`; Shape, Property Weights and Field Weights panels.
- Whether the wrestler's body has any collision (the hand passing through suggests not).
- Node graphs of the BlenderKit "Blueprint Grid" group and "Cloth" material.
- What the "Angry Yell" slider drives.
- Arrow outline proportions; emission on `Material.002`; whether `Text.002` renders.
- Interpolation type of any key.
- EEVEE Clamping, Sampling > Advanced, Raytracing sub-panels, View Layer passes.
- How the PNG sequence became `crockviid unedit.mp4`; which CapCut filter was applied; the caption style in the finished short; any music or sound effects.
- Which keying channels a plain I writes on bones.

## 8. Segment index

| File | Video range | Holds the full detail for |
|---|---|---|
| `segments/T1_S1.md` | 0:00:00-0:22:45 | Import, materials, HumGen, cyclorama node graph, light, world, lens, first NLA slide, tail keys |
| `segments/T1_S2.md` | 0:22:45-0:49:00 | Camera keys 1-83, bowl backdrop, NLA trim, jaw and neck keys, Rigify rig, sneak walk key tables |
| `segments/T1_S3.md` | 0:49:00-1:15:32 | Camera 102-180, leap key layout, struggle keys, hand re-seating, End 403 |
| `segments/T1_S4.md` | 1:15:32-1:39:13 | Release keys, reaction strip, lost-key repair, towel creation, default cloth |
| `segments/T1_S5.md` | 1:39:13-1:59:01 | Cloth tuning and bake, hand clean-up frames, expression keys, depth of field |
| `segments/T1_S6.md` | 1:59:01-2:19:54 | Arrow mesh, materials, X marks, per-object key lists, visibility keys |
| `segments/T1_S7.md` | 2:19:54-2:35:15 | EEVEE and output tables, compositor, test renders, voice, CapCut |

## 9. Consolidator notes (my own, not from the video)

- **Frames opened for this merge:** 33 single frames (12:37, 18:24, 21:54, 23:16, 23:52.5, 23:55, 24:10, 25:10, 26:46, 28:51, 29:01, 29:16, 1:05:02, 1:05:47, 1:14:28, 1:24:56.6, 1:30:57, 1:31:27, 1:33:47, 1:41:40, 1:42:10, 1:44:10, 1:44:58, 1:45:12, 1:45:34, 1:48:32, 1:57:58, 1:58:18, 2:24:08, 2:25:14, 2:25:22, 2:26:34, 2:27:22) and 4 sequence sheets (12:38, 23:20, 23:50, 1:48:27; 30 tiles). Five further grabs were made and not opened (28:09, 1:25:20.5, 1:44:36, 2:20:10, 2:20:36).
- **Likely cause of the "lost" tail motion (inference from Blender behaviour, not shown):** `Tail01_054` was keyed in the active action at about 155 to 200 during the struggle. Keys in the active action override lower NLA strips for that bone on every frame, the same effect the artist met on the jaw at 32:13. The original tail strip is still enabled at 1:31:27.
- **World colour:** in the 28:51 frame the swatch pixels read 63, 63, 63 against a panel background of 61, 61, 61. That is what Blender's default new-world grey would show, but it is too close to the background to count as a reading. Treat as unknown.
- **`Cylinder` modifier:** the wrench icon appears straight after Shade Auto Smooth (24:10). I believe that operator adds a "Smooth by Angle" modifier in 4.3; the panel is never opened.
- **Reuse cautions:** the alligator is a game rip, so its licence label should not be relied on; the 24 fps render in a 30 fps edit repeats frames; an in-memory cloth bake travels only inside the saved .blend.
