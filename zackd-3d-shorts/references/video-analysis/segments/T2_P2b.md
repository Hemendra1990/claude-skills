# T2_P2b: hospital scene, doctor animation, the cut, camera push-in, Boolean cutter

## 1. Header

- **Video**: hwX0LU8ZM2U, part 2 of 8. **Range**: 0:27:15 to 0:55:54.
- **Blender version**: 4.3.2. observed in the window title `* (Unsaved) - Blender 4.3.2` and in the status bar `4.3.2` (27:20, and every full frame after). The file is unsaved for the whole range.
- **Scene range**: Start 1, End 150 (observed, timeline header, 27:20). Narrator says 30 frames = 1 second (said, 27:30); the viewport playback readout shows `fps: 30` to `fps: 32` while playing (observed, 31:36, 37:05, 47:46).
- **Render engine**: not shown in this range (unknown). The rendered viewport at 55:52 shows path-tracing noise, so Cycles is inferred from that.
- **Add-ons / asset sources seen**
  - A key and mouse overlay in the lower left of the viewport (observed throughout, e.g. `Ctrl + Z x11` at 30:08, `Shift + D` at 32:40). Which add-on: unknown.
  - A search field holding the text `hospital` in the 3D viewport header (observed, 27:20). It looks like an asset-library add-on search bar; which add-on is unknown.
  - Doctor rig bones are named `mixamorig:*` (observed, 28:30 onward), so the doctor is a Mixamo character (inferred from the bone prefix). Doctor mesh parts are named `Ch16_*` (`Ch16_Pants` 51:07, `Ch16_Body1` 42:33).
  - Patient rig object is `Kevin_Rigify` with controls `hand_ik.L`, `foot_ik.R` (observed, 40:27, 40:35), so a Rigify control rig. Patient body mesh is `CC_Base_Body` with a shape key `Basis` (observed, 54:03).
- **Objects present at the start of the range** (observed, Outliner, 27:20): collections `Collection`, `patient`, `chain saw` > `Collection.002` > `Armature.001` (the chainsaw rig). `Armature.001` carries a **Child Of** constraint: Target `Armature`, Bone `mixamorig:Left…` (name truncated on screen; narrator says left hand, 26:47), Location/Rotation/Scale X Y Z all enabled, Influence 1.000.
- **Layout**: camera view on the left third (solid shading up to 55:12, rendered from 55:20 at the latest), working 3D viewport in the middle with a Timeline under it, Outliner and Properties on the right. No Graph Editor, Dope Sheet editor or NLA is opened anywhere in this range (observed across all sheets). All key editing is done in the Timeline.

**Time provenance**: every timestamp in this file is an exact-seek time (grab.py, or ffmpeg with the same seek), except the two marked "sheet label", which are contact-sheet tile labels and run about 5 s early. Times marked "said" are transcript times. Row boundaries in the Time column were bracketed by exact-seek samples and are good to a few seconds.

Evidence base: 39 contact sheets (all of 0037 to 0075), 14 full-resolution frames, and 67 composite crops (timeline strips, Properties columns, header bars, short sequences) covering about 420 timestamp samples. I did not inspect every frame.

## 2. Timestamped table

Frame numbers in "Settings read" are Blender frame numbers, not video time. "Key at N" was read from the diamond position against the timeline ruler; where the timeline was zoomed in, the error is about one frame.

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 27:15 to 27:55 | Plan the cord pull timing | Timeline | Current frame 1; Start 1, End 150 (observed 27:20). 15 to 20 frames planned for the pull (said 27:30) | none yet |
| 27:58 | Go to frame 15 | Timeline frame field (drag) | Frame 15 (observed 28:00) | playhead at 15 |
| 28:02 to 28:20 | Select both armatures, enter Pose Mode | 3D viewport, Pose Mode, local view | With all doctor bones selected the Timeline shows a key on every frame from 0 to about 300 (observed 28:12). Both `Armature` and `Armature.001` are in Pose Mode together (observed 28:20, header `Armature.001 : Core`) | a baked every-frame action already exists on the doctor rig |
| 28:25 to 28:55 | Pose right arm up and back at frame 15 | Pose Mode, Rotate in Right / Front / Top orthographic views | Bones `mixamorig:RightForeArm`, `mixamorig:RightArm` (observed 28:30, 28:40). Mid-drag readout `Rotation: -36.25` (observed 28:40). These bones show one key, at frame 1 (observed 28:30) | arm raised, FK rotation only |
| 29:05 to 29:45 | Pose the starter cord at frame 15 | Pose Mode on `Armature.001`, Move and Rotate | Bone `PullCord` (observed 29:05). No key on it at this point (observed 29:20) | cord dragged to the hand |
| 29:50 to 29:55 | Insert key on `PullCord` at 15 | `I` | Key at 15 only (observed 29:55) | mistake: no key at frame 1 |
| 29:57 to 30:12 | Undo the whole pose | `Ctrl+Z` | Overlay counts up to `Ctrl + Z x11` (observed 30:08) | back to the unposed state |
| 30:12 to 30:18 | Key `PullCord` at frame 1 first | `I` at frame 1 | Key at 1 (observed 30:18) | rest position stored |
| 30:20 to 31:28 | Redo the frame-15 pose (arm, hand, cord) | Pose Mode, Rotate | Bones `RightForeArm`, `RightHand`, `RightArm`, `PullCord` (observed 30:25, 30:45, 31:00). Mid-drag `Rotation: 13.70 along local Y` (observed 31:14) | pose rebuilt |
| 31:30 | Key `PullCord` at 15 | `I` | Keys at 1 and 15 (observed 31:32) | cord animated |
| 31:36 | Playback test | Timeline play | `fps: 31` (observed) | arm does not move: its bones were not keyed |
| 31:44 to 31:50 | Re-pose and key right arm chain at 15 | `Ctrl+Z x4`, then `I` | `RightForeArm` keys at 1 and 15 (observed 31:50). Arm, forearm, hand and finger bones are highlighted (observed 31:46) | pull works, judged too slow (said 31:50) |
| 32:20 to 32:30 | Shorten the pull from 15 to 10 frames | Timeline, select key, `G` | Key moved from 15 to 10 (observed 32:25, 32:30) | faster pull |
| 32:35 to 32:45 | Copy the frame-1 pose to 25 | Timeline `Shift+D` | `DeltaX: 24.00 (25.0000)` (observed 32:40) | keys 1, 10, 25 |
| 32:50 to 32:55 | Copy the frame-10 pose to 35 | Timeline `Shift+D` | Keys 1, 10, 25, 35 (observed 32:55) | second pull |
| 33:05 to 33:10 | Add a hold after the first pull | Timeline `Shift+D` on key 10 | Copy placed at 15; grey hold bar drawn between 10 and 15 (observed 33:10) | 5-frame pause |
| 33:13 | Push the later keys back | Timeline `G` | `DeltaX: 4.00 (29.0000)`; keys now 1, 10, 15, 29, 39 (observed 33:13) | room for the hold |
| 33:21 to 33:25 | Slow everything a little | Timeline, select all keys, `S` with playhead at frame 1 | `ScaleX: 1.0063` mid-drag (observed 33:21). After: keys at about 1, 12, 19, 37, 50 (observed 33:25, 33:42, 34:12). Scale factor about 1.29 (inferred from 29 to 37 and 39 to 50) | final pull timing |
| 33:45 to 34:03 | Reduce the over-reach at frame 37 | Pose Mode, Back orthographic, `R` | Bone `RightArm` at frame 37, re-keyed with `I` (observed 33:50, 33:58, 34:03) | hand returns less far |
| 34:08 to 34:16 | Hold after the second pull | Timeline `Shift+D` on key 50 | Copy at 55, hold bar 50 to 55 (observed 34:16, 34:22) | 5-frame pause |
| 34:28 to 34:46 | Return to the rest pose at 65 | Timeline `Shift+D` on the frame-1 key | New key at 65 (observed 34:46) | machine "started" at 55, arm at rest by 65 (said 34:20) |
| 35:01 to 35:50 | First attempt: copy a key to 80 | Timeline `Shift+D` | Hold bar 65 to 80 appears (observed 35:46) and is gone again (observed 35:52) | abandoned; posed by hand instead |
| 35:53 to 36:46 | Aim the saw at the leg, frame 80 | Pose Mode, Back / Top / Right orthographic, `R`, `R R` | Bones `LeftArm`, `LeftHand`, `LeftForeArm` (observed 36:00, 36:20, 36:40). Left arm chain has one key, at 1 (observed 36:00) | left arm, which carries the saw through Child Of, points at the leg |
| 36:48 | Key left arm chain at 80 | `I` (no menu appears; observed 36:48 sequence) | Key at 80 (observed 36:50) | pose stored |
| 36:55 to 37:00 | Stop the left arm drifting from 1 to 80 | Timeline `Shift+D` on the frame-1 key | `DeltaX: 70.00 (71.0000)` mid-drag, dropped at 65; hold bar 1 to 65 (observed 36:55, 37:00, 37:42) | left arm frozen until 65, then moves to 80 |
| 37:15 to 37:33 | Clear baked keys on the spine so it can be posed | Timeline box select, `X` > Delete Keyframes | Bone `mixamorig:Spine1` has a key on every frame (observed 37:15). First pass removes about 66 to about 193 (observed 37:27, 37:29). Second pass removes about 61 to 67 through the Delete menu (Delete Keyframes / Clean Keyframes / Clean Channels, observed 37:32). Remaining: every frame 0 to about 60, and again from about 195 (observed 37:33, 39:25) | `Spine1` free after frame 60 |
| 37:34 to 37:50 | Bend the torso forward at 80 | Pose Mode, Left orthographic, `R` | `Spine1`, mid-drag `Rotation: -1.69` (observed 37:34); key at 80 (observed 39:14). `LeftForeArm` adjusted and keyed at 80 (observed 37:42, 37:50) | doctor leans in |
| 37:55 to 38:42 | Right hand reaches for the leg, frame 80 | Pose Mode, Top / Right orthographic, `R`, `R R`, `Y Y` | Bones `RightArm`, `RightForeArm`, `RightHand` (observed 38:00, 38:20, 38:35); key at 80 with `I` (observed 38:42, 38:48) | free hand goes toward the leg |
| 38:48 to 39:08 | Playback, move to frame 95 | Timeline | Frame 95 (observed 38:55) | next key pose position |
| 39:14 to 39:25 | Clear baked keys on `Spine` too | Timeline, `X` | `mixamorig:Spine`: keys every frame 0 to about 74, gap, resume about 145 before the delete (observed 39:20); after, 0 to about 74 and from about 200 (observed 39:36) | `Spine` free after 74 |
| 39:30 | Hold the `Spine1` bend to the end | Timeline `Shift+D` on key 80 | `DeltaX: 70.00 (150.0000)` (observed 39:30) | key at 150 (later removed by the purge at 48:36, inferred) |
| 39:35 to 39:50 | Bend more at 95 | Pose Mode, Right orthographic, `R`, `I` | `Spine` mid-drag `Rotation: 11.02` (observed 39:40). `LeftArm` keys now 1, 65, 80, 95 (observed 39:50) | deeper bend, saw lower |
| 39:58 | Check right arm keys | Timeline | `RightArm` keys at 1, 12, 19, 37, 50, 55, 65, 80 (observed 39:58) | confirms the pull timing |
| 40:10 to 40:50 | Hand cannot reach the leg: move the patient | Leave local view, Object Mode > select `Kevin_Rigify` > Pose Mode, `G` | Controls `hand_ik.L` then `foot_ik.R` active (observed 40:27, 40:35). Mid-drag `D: -0.01717 m along global Y` (observed 40:30) and `D: -0.1648 m along global Y` (observed 40:38) | patient and leg pulled toward the doctor |
| 41:00 to 41:44 | Stop the saw reaching the second leg, frame 95 | Pose Mode, Left orthographic, `R`, `I` | `LeftForeArm`, `LeftArm` (observed 41:08, 41:28); overlay `I x2`; key at 95 (observed 41:28) | saw limited to one leg |
| 41:50 to 42:16 | Shift the patient again and key the foot | `Kevin_Rigify` Pose Mode, `G Y`, `A`, `I` | `Dx: 0 m Dy: -0.1202 m Dz: 0 m` mid-drag (observed 42:08). `foot_ik.R` keys at 1 and 95 (observed 42:20, 42:24) | foot would slide from 1 to 95 |
| 42:20 to 42:28 | Make the foot static | Timeline `Shift+D` | `DeltaX: -91.00 (4.0000)` mid-drag (observed 42:20); afterwards a hold bar runs from frame 1 onward (observed 42:28) | frames 1 and 95 identical, no slide (inferred from the hold bar) |
| 42:40 to 43:16 | Refine arms and spine at 95 | Doctor Pose Mode, Right orthographic, `R` | `RightArm`, `RightForeArm`, `Spine` (key at 95, observed 43:06), `LeftForeArm` (keys 65, 80, 95, observed 43:16) | reach matches the moved leg |
| 43:20 to 44:26 | Wrap the fingers around the leg at 95 | Pose Mode, `R X X` on finger chains, `Shift`-click to multi-select | Bones `RightHandRing1`, `RightHandPinky3`, `RightHandIndex1`, `RightHandPinky1`, `RightHand` (observed 43:30, 43:44, 44:00, 44:22, 44:26). Finger keys at 37, 50, 55, 65, 80, 95 (observed 43:30) | grabbing hand |
| 44:28 to 44:32 | Key every bone at 95 | `A` then `I` | After `I` the Timeline row shows a key under the playhead with all bones selected (observed 44:30 to 44:32 sequence) | whole pose locked at 95 |
| 44:35 to 45:10 | Playback: saw passes through the leg during start-up | Timeline | Playing at 44:38 and 44:46 (observed). The clipping itself was seen on the tile with sheet label 44:55, so about 45:00 | doctor stands too close |
| 45:14 to 45:20 | Add a mover for the doctor | Object Mode, `Shift+A` > Empty | New object `Empty.001` (observed 45:20, `Add Empty` panel). Empty type: not readable; it draws as axis lines | empty at the doctor's feet |
| 45:22 to 45:28 | Rename | Outliner | `doc. position` (observed 45:28, 50:04) | named |
| 45:30 to 45:34 | Parent the doctor rig to the empty | Select `Armature`, then the empty, `Ctrl+P` | Menu `Set Parent To` > `Object` chosen (observed 45:33); `Make Parent` panel (observed 45:34) | moving the empty moves the doctor |
| 45:40 to 45:52 | Step the doctor back at frame 1 and key | Object Mode `G Y`, `I` | Key at frame 1 (observed 45:52). Value read later: Location (0.76856, -1.1695, 0.47474) m, Rotation 0, Scale 1 (observed 50:14) | start position, away from the table |
| 45:55 to 46:30 | Trial moves at 70 and 77 | `G`, Timeline `Shift+D` | A second key appears at 70 and is gone again (observed 46:10, 46:16). Mid-drag `(0.2722 m) along global Y` (observed 46:27) | abandoned |
| 46:34 to 47:42 | Move the doctor closer at 95 and key | Object Mode `G Y`, `I` | Mid-drag `(0.2086 m) along global Y` (observed 47:01). Keys at 1 and 95 (observed 47:42) | doctor slides in between 1 and 95 |
| 47:10 to 47:26 | Repair the arm pose after the move | Pose Mode, Right / Top orthographic, `R`, `I` | `RightArm` key at 95 (observed 47:26) | reach corrected |
| 47:58 to 48:04 | Lift the saw arm at 80 | Pose Mode, `I` | `LeftArm` at frame 80 (observed 48:04) | saw clears the leg on the way in |
| 48:28 to 48:42 | Freeze the body after 95 | Timeline, all bones, box select, `X` > Delete Keyframes | Before: keys on every frame past 95 (observed 48:28). After: nothing after about 95, as far as 350 (observed 48:42) | no body motion after 95 |
| 49:00 to 49:28 | The cut itself: bring the saw down at 150 | Pose Mode, frame 150, Right orthographic, `R` | Bone `mixamorig:LeftForeArm`; mid-drag `Rotation: 3.39` (observed 49:17). Key at 150 (observed 49:28). Keys on this bone: 1, 65, 80, 95, 150 | saw sinks through the leg over 55 frames |
| 49:28 | Playback | Timeline | `fps: 32` (observed) | feet slide because the empty moves (said 49:41) |
| 49:50 to 49:56 | Select the camera | Outliner / viewport | Camera already has a key at frame 1 (observed 49:52): Location (2.2934, 2.6894, 2.354) m, Rotation (69.927°, 0.000001°, 153.21°), Scale 1, all nine fields in key colour | starting framing |
| 50:02 to 50:14 | Pin the doctor until 65 | Select `doc. position`, Timeline `Shift+D` on the frame-1 key | `DeltaX: 62.00 (63.0000)` mid-drag, dropped at 65; hold bar 1 to 65, key at 95 (observed 50:06, 50:14) | no slide before 65; slide happens 65 to 95 |
| 50:18 to 50:31 | Camera: slight push-in at 65 | Select Camera, `G`, `I` | At frame 65, keyed: Location (2.1779, 2.4608, 2.2604) m; rotation unchanged (observed 50:31) | slow drift in over frames 1 to 65 |
| 50:34 to 50:44 | Camera: fast push-in at 95 | Right orthographic, `G`, `I` | At frame 95, keyed: Location (1.7003, 1.4549, 2.0528) m; rotation unchanged (observed 50:44). Camera keys at 1, 65, 95 (observed 50:45) | quick move toward the cut that also hides the foot slide |
| 50:46 to 51:00 | Playback | Timeline | `fps: 31` to `32` (observed) | accepted |
| 51:05 to 51:26 | Fix trouser clipping when the doctor bends | Select `Ch16_Pants`, `/` local view, `Tab`, select the waist ring, proportional editing on, `S` | `Scale X: 0.9359 Y: 0.9359 Z: 0.9359 (Smooth) Proportional size: 0.35` mid-drag (observed 51:23) | waist pulled in under the top |
| 51:45 to 52:14 | Hand slides through the body near frame 80 | Pose Mode, Right orthographic, `R`, `I` | `RightArm` keyed at 80 (observed 51:58), `RightForeArm` adjusted at 80 (observed 52:10). `RightArm` keys: 1, 12, 19, 37, 50, 55, 65, 80, 95 (observed 51:52) | cleaner approach |
| 52:35 to 52:41 | Isolate the saw chain to size a cutter | Select `chain_blade`, `/` local view | `chain_blade` Location (1.9241, 3.3892, 0.000001) m, Rotation (-90°, -0.000005°, 76.022°), Scale 1 (observed 52:41) | reference for the box |
| 52:42 to 53:28 | Build the cutter box | `Shift+A` > Mesh > Cube, then `S`, `S X`, `R`, `G` | New object `Cube`. Final transform: Location (0.77662, -0.26715, 1.3695) m, Rotation (0°, 0°, -13.26°), Scale (0.008, 0.230, 0.099) (observed 53:28, 53:32) | thin slab covering the bar and chain |
| 53:30 to 53:41 | Make the cutter see-through in the viewport | Object properties > Viewport Display | Display As changed from `Textured` to `Bounds`; Bounds type `Box`; Shadow ticked; Name, Axes, Wireframe, All Edges, Texture Space, In Front unticked (observed 53:36, 53:41) | cutter draws as a wire box |
| 53:42 | Rename | Outliner | `blade` (observed 53:44). Narrator says "cut blade" (said 53:40) | named |
| 53:50 to 54:03 | Cut the leg | Select the patient body, Modifiers > Add Modifier > Boolean | Mesh `CC_Base_Body`. Stack order: `Armature`, then `Boolean`. Boolean: operation `Difference`, Operand Type `Object`, Object `blade` (picked with the eyedropper), Solver `Exact`, Solver Options collapsed (observed 54:01, 54:03) | a slot appears in the leg where the box crosses it (observed in the camera view, 54:03) |
| 54:05 to 54:27 | Thicken and seat the cutter | Object Mode, `S X X`, `G Z` | `Scale: 1.5514 along local X` mid-drag (observed 54:12) | wider slot |
| 54:33 | Make the cutter follow the saw | Select `blade`, then `chain_guide_bar`, `Ctrl+P` | `Set Parent To` > `Object` (observed 54:33.2 to 54:33.8) | slot now travels with the saw as it animates |
| 54:36 to 54:39 | Scrub to check | Timeline | Frames 115, 112, 134 (observed) | cut follows |
| 54:43 to 55:06 | Reshape the cutter | `Tab` Edit Mode with proportional editing, `S X X`; back in Object Mode `S Y Y`, `S X X`, `G X X` | `Scale: 1.0000 along local X (Smooth) Proportional size: 0.35` at the start of the drag (observed 54:45); `(0.004319 m) along local X` mid-drag (observed 55:02). Final size: unknown | fitted to the leg |
| 55:13 to 55:20 | Check in rendered view and hide the cutter | Left viewport shading > Rendered; Outliner eye icon on `blade` | Left view still solid at 55:12, rendered by 55:20 (observed). In the render preview the box shows as a white slab (observed 55:27; first seen on the tile with sheet label 55:10, so about 55:15). With the eye icon off, the slab disappears and the slot stays (observed 55:20). Camera (render) icon on `blade` stays on (observed 55:38 to 55:54) | cutter hidden in the viewport only |
| 55:24 to 55:32 | Slot too wide: thin the cutter | Unhide, `S X X` | Readout ends `…79 along local X` (observed 55:30, leading digits covered); then hidden again (observed 55:38) | narrower slot |
| 55:39 to 55:54 | Add a light near the cut | `Shift+A` > Light > Point, `G` | Object `Point.001`. Location (0.80567, -0.27978, 1.4195) at creation, (0.90385, -0.27978, 1.4793) m at 55:54; Rotation 0; Scale 1 (observed 55:42, 55:54). Power and colour: not shown | cut is lit in the preview |

## 3. Per-technique notes

### 3.1 Character animation method (doctor)

- **FK only.** Every pose in the range is made by rotating deform bones of the Mixamo skeleton (`mixamorig:RightArm`, `RightForeArm`, `RightHand`, finger bones, `LeftArm`, `LeftForeArm`, `LeftHand`, `Spine`, `Spine1`). No IK control, pole target or IK constraint is touched on the doctor (observed across the range). The patient is the opposite: a Rigify rig moved by its IK controls (`hand_ik.L`, `foot_ik.R`) with `G`.
- **How rotations are made.** The artist jumps to an orthographic view (Right, Left, Back, Top, Front) and presses `R`, so the rotation is about the view axis. Double-tap forms also appear in the overlay: `R R` (trackball), `Y Y` and `X X` (local axis) (observed 36:40, 38:20, 43:44). Only mid-drag angles are visible; final bone rotations were never shown in a panel (unknown).
- **Keying.** `I` in the viewport inserts immediately with no menu (observed 36:48 sequence). Which channels a bone key holds was not shown. For objects, `I` keyed Location, Rotation and Scale together: all nine fields turn key-coloured on the camera and on the empty (observed 50:14, 50:31).
- **Pose-to-pose blocking with copied keys.** Poses are set at a handful of frames, then timing is built in the Timeline: `Shift+D` copies a key column to make a return or a hold, `G` slides columns, `S` with the playhead at frame 1 stretches everything. A grey bar between two diamonds marks two identical keys, which the artist uses as a hold.
- **Interpolation and easing.** Never opened or changed. No Graph Editor, no interpolation menu, no handle edits in the range. The mode in use is therefore whatever the file default is (unknown).
- **A baked action sits underneath.** With all bones selected the Timeline shows a key on every frame from 0 to about 300 (observed 28:12). Arm bones show only a frame-1 key at the start of the range (observed 28:30, 36:00), so their baked keys were removed before this range (inferred). For `Spine1` and `Spine` the artist deletes the baked keys after frame 60 and 74 before posing them (37:15 to 37:33, 39:20). Leg, hip and head bones keep their baked motion up to frame 95.

### 3.2 Key pose timing (Blender frames)

Right arm chain (`RightArm`, `RightForeArm`, `RightHand`, fingers). Final column positions observed at 39:58 and 51:52:

| Frame | Pose | Gap from previous | How it was made |
|---|---|---|---|
| 1 | rest, hand near the starter | n/a | existing key |
| about 12 | arm pulled up and back | 11 | posed at 15, moved to 10, scaled |
| about 19 | same pose, hold | 7 | `Shift+D` of the pull key (5-frame hold before scaling) |
| about 37 | back toward rest | 18 | `Shift+D` of the frame-1 key, then `RightArm` re-posed |
| 50 | second pull | 13 | `Shift+D` of the pull key |
| 55 | hold | 5 | `Shift+D` of key 50 |
| 65 | rest | 10 | `Shift+D` of the frame-1 key |
| 80 | hand travelling to the leg | 15 | posed, later corrected (51:58) |
| 95 | hand gripping the leg, fingers curled | 15 | posed; all bones keyed (44:30) |

Left arm chain (`LeftArm`, `LeftForeArm`, `LeftHand`), which carries the chainsaw through the Child Of constraint:

| Frame | Pose | Gap | How |
|---|---|---|---|
| 1 | holding the saw | n/a | existing key |
| 65 | identical to 1 | 64 | `Shift+D` of key 1 (hold bar) |
| 80 | saw aimed at the leg | 15 | posed 35:50 to 36:48 |
| 95 | saw resting on the leg | 15 | posed 39:50, 41:28, 43:16 |
| 150 | saw through the leg | 55 | `LeftForeArm` rotated, 49:14 to 49:28 |

Other tracks:

| Object / bone | Keys | Source |
|---|---|---|
| `Spine1` | baked 0 to about 60; key at 80; copy at 150 (deleted again by the purge, inferred) | 37:33, 39:14, 39:30 |
| `Spine` | baked 0 to about 74; key at 95 | 39:36, 43:06 |
| All doctor bones | nothing after about 95 except `LeftForeArm` at 150 | 48:42, 49:28 |
| `Armature.001 : PullCord` | 1 and 15 when created (31:32). Whether it was retimed with the arm keys: unknown | see open questions |
| `doc. position` (empty) | 1 and 65 identical, 95 closer to the patient | 50:14 |
| `Camera` | 1, 65, 95 | 50:45 |
| `Kevin_Rigify : foot_ik.R` | 1 and 95 identical | 42:28 |

### 3.3 The "cheat" mover and the camera

- `doc. position` is an empty added at 45:20 and made the parent of the doctor `Armature` with `Ctrl+P` > Object. The armature's own (now local) transform reads Location (0.48524, -1.0594, 0) m, Rotation (90°, 0°, 180°), Scale 0.012, not animated (observed 50:00).
- Empty values: frames 1 and 65 = (0.76856, -1.1695, 0.47474) m (observed 50:14). The frame-95 value was never on screen on a key. Before the frame-65 copy existed, the field read Y = -1.0328 m at frame 65 (observed 50:04); X and Z were unchanged. From that, the frame-95 Y is about -0.97 to -0.99 m, a slide of roughly 0.18 to 0.20 m toward the patient (inferred; the range covers linear versus eased interpolation).
- Why: at the original distance the saw swept through the leg while the cord was being pulled (sheet label 44:55, so about 45:00). Moving the whole character back for the start and forward for the cut avoids re-posing.
- Side effect: the feet slide while the empty moves. The artist limits the slide to frames 65 to 95 and covers it with the fast camera move in the same frames (said 50:43).
- Camera keys (all observed, Properties > Object > Transform):

| Frame | Location X, Y, Z (m) | Rotation X, Y, Z |
|---|---|---|
| 1 | 2.2934, 2.6894, 2.354 | 69.927°, 0.000001°, 153.21° |
| 65 | 2.1779, 2.4608, 2.2604 | unchanged |
| 95 | 1.7003, 1.4549, 2.0528 | unchanged |

  Travel: about 0.27 m over frames 1 to 65, about 1.13 m over frames 65 to 95 (arithmetic on the values above). The frame-1 key existed before the artist touched the camera in this range (observed 49:52; made before 27:15, inferred). Focal length, sensor and depth of field: not shown (unknown). The narration after this range (1:07:00 onward) reworks the camera move, so these keys may not be final (said, outside range).

### 3.4 How the cut is made on the mesh

- **A live Boolean, nothing else.** The patient body `CC_Base_Body` gets a Boolean modifier placed after its Armature modifier: Difference, Operand Type Object, Object `blade`, Solver Exact (observed 54:03). There is no separated leg mesh, no mask modifier, no shape key, no hidden geometry and no visibility keyframe in this range.
- **The cutter** is a default cube scaled to a thin slab (Scale 0.008, 0.230, 0.099 at 53:28, then thickened and reshaped by eye) sitting over the chainsaw bar. It is parented with `Ctrl+P` > Object to `chain_guide_bar`, a mesh part of the chainsaw (observed 54:33). The saw follows the doctor's left hand, so the slot moves into the leg as the forearm rotates between frames 95 and 150. Nothing about the cut itself is keyframed.
- **Display of the cutter**: Viewport Display > Display As = Bounds (wire box in solid view). In rendered view it still appears as a solid white slab (observed 55:27). The artist then turns off its eye icon in the Outliner; the slot survives (observed 55:20). Its render icon is still on at the end of the range.
- **Result in this range**: a clean dark slot through the thigh with the chain inside it (observed 55:52). The leg does not come off.

### 3.5 What the "cut effects" are

The chapter titled "Adding cut effects" (49:40 to 52:25) contains no effect objects. Its content is: pinning the doctor mover until frame 65, the camera push-in keys, the trouser waist fix and a hand pose fix. In the whole range there are no particle systems, no emissive planes, no blood meshes and no simulation (observed across all sheets). The only visible "effect" is the Boolean slot. The narration just after the range adds a red material for the cut faces (said, 55:54 to 56:18, outside range) and says blood splashes were left out on purpose (said, 1:21:01, outside range).

### 3.6 Trouser clipping fix

`Ch16_Pants` isolated with `/`, Edit Mode, the top ring at the waist selected, proportional editing on with Smooth falloff and size 0.35, uniform scale to about 0.936 mid-drag (observed 51:23). This edits the mesh itself, so it applies on every frame.

## 4. bpy sketches

All sketches assume Blender 4.3 (legacy `action.fcurves`; later versions with slotted actions need a different access path). None were run; confidence is stated per block.

**4.1 FK key poses on a Mixamo rig.** Confidence: high for the calls, low for the angles (the video never shows final values).

```python
import bpy
from math import radians
arm = bpy.data.objects["Armature"]            # doctor
def key(bone, frame, euler_deg=None):
    pb = arm.pose.bones[bone]
    if euler_deg is not None:
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = [radians(a) for a in euler_deg]
    pb.keyframe_insert("rotation_euler" if pb.rotation_mode != 'QUATERNION' else "rotation_quaternion", frame=frame)
# pull timing read from the video: 1, 12, 19, 37, 50, 55, 65, then 80, 95
for f, pose in [(1, REST), (12, PULL), (19, PULL), (37, REST), (50, PULL), (55, PULL), (65, REST)]:
    for bone, rot in pose.items():            # REST / PULL: your own dicts of bone -> degrees
        key(bone, f, rot)
```

**4.2 Remove baked keys on one bone after a frame.** Confidence: medium-high.

```python
def clear_keys(arm, bone, start, end=10**6):
    prefix = f'pose.bones["{bone}"]'
    for fc in arm.animation_data.action.fcurves:
        if fc.data_path.startswith(prefix):
            for kp in reversed(fc.keyframe_points[:]):
                if start <= kp.co.x <= end:
                    fc.keyframe_points.remove(kp)
            fc.update()
clear_keys(arm, "mixamorig:Spine1", 61)       # video: kept 0 to about 60
clear_keys(arm, "mixamorig:Spine", 75)        # video: kept 0 to about 74
# freeze the body after the grab pose (video 48:36): every bone, everything after 95
for pb in arm.pose.bones:
    clear_keys(arm, pb.name, 96)
```

**4.3 Copy a key column (hold or return), shift, stretch.** Confidence: medium.

```python
def copy_column(action, prefix, src, dst):
    for fc in action.fcurves:
        if fc.data_path.startswith(prefix):
            fc.keyframe_points.insert(dst, fc.evaluate(src), options={'FAST'})
            fc.update()
def retime(action, prefix, fn):               # fn maps old frame -> new frame
    for fc in action.fcurves:
        if fc.data_path.startswith(prefix):
            for kp in fc.keyframe_points:
                d = fn(kp.co.x) - kp.co.x
                kp.co.x += d; kp.handle_left.x += d; kp.handle_right.x += d
            fc.update()
# stretch about frame 1 by 1.29, rounded to whole frames (video 33:21)
retime(arm.animation_data.action, 'pose.bones["mixamorig:Right', lambda f: round(1 + (f - 1) * 1.29))
```

**4.4 Mover empty with a pinned start.** Confidence: high for structure; the frame-95 Y is my estimate.

```python
e = bpy.data.objects.new("doc. position", None)
bpy.context.collection.objects.link(e)
e.location = (0.76856, -1.1695, 0.47474)
arm.parent = e
arm.matrix_parent_inverse = e.matrix_world.inverted()   # what Ctrl+P > Object does
for f in (1, 65):
    e.keyframe_insert("location", frame=f)
e.location.y = -0.98                                     # estimate, see 3.3
e.keyframe_insert("location", frame=95)
```

**4.5 Camera push-in.** Confidence: high (values read on screen).

```python
cam = bpy.data.objects["Camera"]
for f, loc in [(1, (2.2934, 2.6894, 2.354)), (65, (2.1779, 2.4608, 2.2604)), (95, (1.7003, 1.4549, 2.0528))]:
    cam.location = loc
    cam.keyframe_insert("location", frame=f)
```

**4.6 Boolean cutter that rides the tool.** Confidence: high for the modifier, medium for sizes (the final slab size was adjusted by eye).

```python
bpy.ops.mesh.primitive_cube_add(location=(0.77662, -0.26715, 1.3695), rotation=(0, 0, radians(-13.26)))
blade = bpy.context.object
blade.name = "blade"
blade.scale = (0.008, 0.230, 0.099)
blade.display_type = 'BOUNDS'
bar = bpy.data.objects["chain_guide_bar"]
blade.parent = bar
blade.matrix_parent_inverse = bar.matrix_world.inverted()
body = bpy.data.objects["CC_Base_Body"]
m = body.modifiers.new("Boolean", 'BOOLEAN')             # lands after the Armature modifier
m.operation = 'DIFFERENCE'
m.operand_type = 'OBJECT'
m.object = blade
m.solver = 'EXACT'
blade.hide_set(True)          # what the video does (eye icon)
blade.hide_render = True      # NOT done in the video range; needed or the slab renders
```

**4.7 Waist shrink.** Confidence: low; a proportional-falloff edit is easier by hand. A scripted version would select the top vertex ring with bmesh and scale neighbours by a smooth falloff of radius 0.35.

## 5. Pitfalls the artist hits or warns about

Times in this table are when the problem is noticed or named: exact-seek times where the fix is visible, transcript times for 31:50, 33:36, 36:05, 39:50, 47:07, 49:41, 50:55 and 51:30.

| Time | Pitfall | What the artist did |
|---|---|---|
| 29:50 to 30:18 | Posed and keyed the cord at frame 15 with no key at frame 1, so there was nothing to animate from | `Ctrl+Z` eleven times, keyed frame 1, rebuilt the pose |
| 31:28 to 31:50 | Arm bones were posed but not keyed at 15; on playback only the cord moved | Selected the arm chain and pressed `I` |
| 31:50 | Pull too slow at 15 frames | Shortened to 10, later stretched everything by about 1.29 |
| 33:36 | Arm returns too far on the way back | Re-posed `RightArm` at frame 37 |
| 36:05 | Saw aimed too high on the leg | Lowered the left arm and raised the body |
| 36:55 | A single new key at 80 makes the bone drift all the way from frame 1 | Copied the frame-1 key to 65 as a hold |
| 37:15 | Baked every-frame keys on the spine override any hand pose | Deleted them from about frame 61 (`Spine1`) and 75 (`Spine`) |
| 39:50 to 40:50 | Hand cannot reach the leg | Moved the patient with Rigify controls instead of re-posing the doctor |
| 42:16 | Keying the patient foot at 95 made it slide from frame 1 | Copied the 95 key onto frame 1 |
| about 45:00 (sheet label 44:55) | Doctor too close, saw clips the leg during the cord pull | Parent empty, start further back |
| 47:07 | Moving the parent broke the reach poses at 95 | Re-posed and re-keyed the arms |
| 49:41 | Feet slide while the parent empty moves | Pinned the empty until 65 and hid the slide with a fast camera move over 65 to 95; narrator calls it cheating (said 47:40) |
| 50:55 | Trousers poke through the top when bending | Shrank the waist ring with proportional editing |
| 51:30 | Hand passes through the body near frame 80 | Re-keyed `RightArm` and `RightForeArm` at 80 |
| 55:15 to 55:27 | Cutter set to Bounds still renders as a solid white slab | Turned off the eye icon. Render visibility was left on in this range |
| 55:20 | Slot too wide | Scaled the cutter down along local X |
| after range, 56:44 | Narrator says the box cutter "is not working good", deletes it and reuses a copy of `chain_guide_bar` named `cutter` (said, outside range, not verified by me) | The lead should take the final cutter from the next segment |

Reproduction risks of my own reading:
- The Exact Boolean runs on a full character mesh on every frame; expect slow playback.
- A Boolean after the Armature modifier cuts the deformed mesh, which is what makes the slot stay in world space with the saw. Reordering it above Armature would make the slot deform with the leg.
- The hold-bar trick only works when the copied key is truly identical; re-posing one of the two keys breaks the hold.

## 6. Open questions

1. **Was the `PullCord` key at 15 retimed with the arm keys?** Its keys were 1 and 15 at 31:32. During the retime (32:20 to 33:25) the header shows only the active doctor bone. Check 32:20 to 33:30 for whether the cord bone is highlighted, and 34:50 to 35:00 playback for cord and hand staying together.
2. **Exact frame of the scaled keys.** I read about 12, 19 and 37 from diamond positions (33:25, 34:12, 39:58). A one-frame error is possible; 50, 55, 65, 80, 95 and 150 sit under the playhead in at least one frame each and are reliable.
3. **Final bone rotations.** No panel ever shows them. Only mid-drag deltas were readable. Poses must be rebuilt by eye from the camera view (48:56, 49:22, 52:22 are good references).
4. **Interpolation mode and keying channels for bones.** Never displayed.
5. **Empty type and its frame-95 location.** The Add > Empty submenu choice was not captured (45:19 to 45:20). The frame-95 Y is estimated, not read.
6. **Final cutter dimensions and render visibility.** Edits at 54:05 to 55:32 are by eye, and the object is replaced after the range.
7. **Render engine and light settings for `Point.001`.** The Light data tab was not opened before 55:54.
8. **Which doctor bones kept baked motion between 1 and 95.** Only `Spine`, `Spine1` and `RightUpLeg` were seen with dense keys individually (37:15, 39:20, 48:28).
9. **The asset search add-on** behind the `hospital` field in the viewport header was not identified.

## 7. Analyst notes (my own, not from the video)

- In Blender 4.x, `I` in the viewport inserts keys according to Preferences > Animation > Default Key Channels rather than opening the old keying-set menu, which matches the menu-free insert seen at 36:48. The object keys showing Location, Rotation and Scale together fit the stock setting.
- `Display As: Bounds` is a viewport draw setting only. To keep a Boolean operand out of the final image, turn off its render visibility (`hide_render`) or put it in a collection excluded from render; hiding with the eye icon alone does not affect F12 renders.
- A default cube is 2 m across, so Scale (0.008, 0.230, 0.099) would be a slab of about 16 mm by 460 mm by 198 mm. That is arithmetic on an assumption (unedited default cube), not something read from the video.
- For our own pipeline, a mover parent plus a camera move over the same frames is a cheap way to cover foot sliding, but a root bone or an IK foot lock would remove the slide instead of hiding it.
- The cut here is only a slot. A leg that separates would need a second copy of the mesh or a second Boolean (Intersect) on a duplicate; nothing like that appears in this range.
