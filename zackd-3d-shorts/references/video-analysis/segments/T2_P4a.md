# T2_P4a: part 4 of 8, "man freezes legs" scene 4 (basin, smoke, seated character)

## 1. Header

- **Video id:** WMqHsuQ1XVA (part 4 of 8). **Range analysed:** 0:00:00 to 0:19:44.
- **Blender version:** 4.3.2. observed in the window title "(Unsaved) - Blender 4.3.2" and in the status bar "4.3.2" (0:01, 1:33, and every full frame after). The file stays "(Unsaved)" for the whole range.
- **Render engine:** starts on EEVEE (sheet label 1:45, true about 1:50; still EEVEE in the grab at 7:33), switched to Cycles at 7:35, device GPU Compute at 7:41.
- **Add-ons and asset sources seen:**
  - BlenderKit asset bar and search field in the 3D viewport header: chair model (3:22 to 3:31), floor material (7:11), HDRI (7:57 to 8:23). observed.
  - "FaceBuilder Head" entry in Add > Mesh (1:33, 4:04): the KeenTools FaceBuilder add-on is installed. Not used in this range. observed.
  - An on-screen key and mouse display in the viewport (bottom left of the active view). It is the source of every shortcut quoted below. inferred to be a screencast-keys style add-on.
  - Character file appended from `E:\How to create Zack D films\kevin\kevin.blend` (observed 9:27). It carries a Rigify rig (`Kevin_Rigify`, widget collection `WGTS_Kevin_rig`).
- **Reference short** shown in a browser at about 0:10 to 1:27, 9:50 to 9:56, 11:20 and 12:17 to 12:20 (sheet labels corrected by +5 s; 9:56 and 12:17 are grabs): seated man in black underwear, blue ribbed tub full of white fog, tiled floor, camera pushes in on one lower leg, frost effect on the leg. The narrator gives the scene length as about 4 to 5 seconds (said 1:05 to 1:24).
- **What I opened:** all 27 contact sheets, plus 86 grab images (about 50 of them are strips of 4 to 6 frames). I did not inspect every frame.
- **Times:** every time in this file is a `grab.py` time (exact seek) unless it is marked "sheet label". Contact-sheet labels run 5 s early, so where a sheet was my only source I give the label and the corrected time. Times marked "said" are transcript stamps.

Grades used: **observed** (read in a frame, time given), **said** (narration only), **inferred** (reason given), **unknown**.
Values marked "in progress" were read from the viewport header while the mouse was still moving, so the confirmed value can differ slightly.

## 2. Timestamped table

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| about 0:10 to 1:27 (sheet labels 0:05 to 1:20, +5 s) | Review the reference short | Browser | Scene content as listed in the header. observed. Blender's default scene is on screen at 0:01 | Target look defined |
| about 1:30 to 1:33 | Clear default scene | 3D viewport | Keys A, X shown; status "Deleted 3 object(s)". observed 1:33 | Empty scene |
| 1:33 to 1:38 | Add floor plane, scale up | Add > Mesh > Plane (Shift+A), S | Scale field 4.801 after first scale, a second scale of 0.5456 in progress. observed 1:38. Final scale unknown | Object `Plane` |
| about 1:45 to 1:55 (sheet labels 1:40 to 1:45, +5 s) | Add camera | Add > Camera | Outliner shows `Camera`. observed 2:09 | Camera at default placement |
| about 2:00 to 2:09 | Output format | Output properties | Resolution 1080 x 1920, 100 %, aspect 1.0/1.0, frame rate changed 24 to 30 fps, frame range 1 to 250, output `/tmp\`. observed 2:09 and 2:36 | Vertical 9:16, 30 fps |
| 2:15 to 2:23 | Split the 3D viewport, left pane to camera view | Area split, Numpad 0 | Split visible at 2:17.5; "Numpad 0" on key display at 2:20 to 2:22.5. observed. Lock icon in the left pane is used later (6:32). Camera transform at this point unknown | Left = camera view, right = working view |
| 2:36 to 2:44 | Build the back wall from the floor | Edit Mode, edge select (2), E then Z, then A, S X, G Y | Extrude 6.707 m along global Z (in progress, 2:38.5). S X value unknown. G Y -0.8891 m (in progress, 2:43). observed | Floor and wall as one L-shaped mesh |
| 2:47 to 2:53 | Separate wall | Face select (3), F3 search > Mesh > Separate > Selection | Key "3" at 2:48. The search popup with Mesh > Separate > Selection is on sheet label 2:45 (true about 2:50). Outliner shows `Plane` and `Plane.001`. observed 2:53 | Wall = `Plane.001`, floor = `Plane` |
| 3:22 to 3:31 | Import chair | BlenderKit search "chair" | Asset "Back-Wing Chair" by Ramprasath Kochi Dilipkumar. observed 3:28. "Found 7487 results" read at low resolution on sheet label 3:15 (true about 3:20) | Collection `Back-Wing Chair` with an object of the same name |
| 3:33 | Scale chair | S | 1.2694 in progress. observed 3:33. Final unknown | Chair larger |
| 3:38 to 3:41 | Move camera closer | G Z Z (local Z), G X | 0.6162 m along global X in progress. observed 3:40.5 | Chair framed |
| 4:02 to 4:12 | Basin: add circle, scale, place | Add > Mesh > Circle, S, G Y | S 0.9924 in progress (4:09.5). Vertex count not read (operator panel stayed collapsed). observed | Object `Circle` on the floor in front of the chair |
| 4:14 to 4:17 | Basin wall | Edit Mode, vertex select (1), E then Z | "Extrude Region and Move". Height unknown. observed 4:17 | Open cylinder |
| 4:19 to 4:26 | Close the bottom | Alt+click bottom loop, F | Bottom filled with one n-gon. observed 4:26 | Cylinder with floor |
| 4:28 to 4:31 | Loop cuts | Ctrl+R, scroll | "Cuts: 7, Smoothness: 0.00", "Edge Slide: 0.0000". observed 4:29 to 4:30 | 8 bands up the wall |
| 4:34 to 4:40 | Ribs | Edge select (2), Shift+Alt+click on alternate loops, S | 4 loops selected, every second cut (cuts 1, 3, 5, 7 from the top by eye, 4:39). Scale 0.8411 in progress (4:40). observed | Zig-zag profile |
| 4:47 to 4:53 | Subdivision Surface | Modifiers > Add Modifier (typed "s") | Catmull-Clark, Levels Viewport 1 then 2, Render 2, Optimal Display on. observed 4:48.5 to 4:53 | Smooth ribs |
| 4:55 | Shade Smooth | Spacebar search > Object > Shade Smooth | observed 4:55.5 | Smooth shading |
| 5:00 to 5:07 | Bevel bottom edge | Edit Mode, bottom loop, Ctrl+B | "Offset: 0.0339 m, Segments: 1, Profile: 0.5" (last value before confirm, 5:06). observed | Sharper base under subdivision |
| 5:10 to 5:16 | Shape the rim | Top loop, S, then G Z | S 0.9421 in progress (5:12). G Z value unknown. observed | Rim pulled in |
| 5:18 to 5:21 | Squash | A, S Z | 0.9563 along global Z in progress (5:20). observed | Slightly lower basin |
| 5:26 to 5:41 | Solidify | Add Modifier > Solidify | Mode Simple, Thickness 0.01 then 0.03 then -0.05 then **-0.04 m** (final, 5:41 to 5:53), Offset -1.0000, Even Thickness off, Rim Fill on, Only Rim off. observed | Wall thickness |
| about 5:55 to 6:00 (sheet labels 5:50 to 5:55, +5 s) | Rendered view in left pane | Viewport shading | Scene is black (no light). observed on the sheet | Shows need for light |
| 6:05 to 6:14 | Area light | Add > Light > Area, Object and Light Data properties | Location (-0.17967, -0.59191, 1.624 m), rotation 0/0/0, scale 1.140 (6:08). Color white, Power 10 W changed to **50 W**, Shape Square, Size 1 m, Shadow on (6:11 to 6:14, still so at 6:42). observed. Later moves not excluded | Top light over the basin |
| 6:22 to 6:40 | Tidy the left pane | Overlays off, T (toolbar), Ctrl+B | "Ctrl + B" on key display 6:36; narrator says it did not work, retries. observed / said 6:36 to 6:46 | Left pane is a clean rendered camera view |
| about 7:00 to 7:20 | Floor material | BlenderKit search "FLOOR", material tab | "Found 5258 results", floor (`Plane`) selected. observed 7:11. Asset tooltip "Light Floor Tiling" by Share Textures read on sheet label 7:10 (true about 7:15) | Tiled floor |
| 7:25 to 7:31 | Wall material | Timeline area switched to Shader Editor, New | `Material.001` on `Plane.001`: Principled BSDF to Material Output. Base Color from default #E7E7E7 to a blue-violet, #7B84E7 at 7:31, **#949DE7** (H 0.653 S 0.631 V 0.800) at 7:45.5. Metallic 0, Roughness 0.5, IOR 1.5, Alpha 1. observed | Blue wall |
| 7:35 to 7:43 | Engine | Render properties | Render Engine EEVEE to **Cycles**, Feature Set Supported, Device CPU to **GPU Compute**. Viewport: Noise Threshold 0.1000 (on), Max Samples 1024, Min 0, Denoise off. Render: Noise Threshold 0.0100 (on), Max Samples 4096, Min 0, Time Limit 0 s, Denoise on. observed 7:37 to 7:43. No sampling value was edited | Cycles on GPU |
| 7:48 to 7:53 | Basin material | Shader Editor, New | `Material.002` on `Circle`: Principled BSDF, Base Color **#8E9DE7** (H 0.645 S 0.662 V 0.800), other values default. observed 7:52.5 | Blue basin |
| 7:57 to 8:23 | HDRI | BlenderKit HDR search "ROOM" | "Found 379 results"; picked "Massage therapy room"; "downloading Massage therapy room" at 8:20. observed. World strength and node setup never shown: unknown | Room-lit scene |
| 8:26 to 8:36 | Recolour wall | Shader Editor | Base Color tried #63699A, then **#53A0E2** (H 0.601 S 0.885 V 0.758) at 8:34, picker closed by 8:36.5. observed | Final sky-blue wall; narrator is not fully happy with it (said 8:36) |
| about 9:05 to 9:10 (sheet labels 9:00 to 9:05, +5 s) | New collection | Outliner | Collection named `CHARACTER`. observed 9:33 | Target for the append |
| 9:21 to 9:33 | Append character | File > Append | `E:\How to create Zack D films\kevin\kevin.blend` > Collection. Options: Select on, Active Collection on, Instance Collections off, Instance Object Data on, Fake User off, Localize All on. observed 9:21 to 9:27 | `Collection.001` inside `CHARACTER`, with `WGTS_Kevin_rig` |
| 9:35 to 9:44 | Place and size character | Right Orthographic view, G, S | S 0.8145 in progress (9:40). Later object readout for `Kevin_Rigify`: location (0, -0.48913, -0.063099 m), scale **0.805** (13:22). observed | Character stands at the chair |
| 10:02 to 10:05 | Remove clothes | Select, Delete | `Basic_T_shirts` active at 10:02, "Delete x2" on key display 10:05. Narrator: shirt and trousers removed, underwear kept (said 9:58 to 10:10). observed / said | Bare torso and legs |
| 10:10 to 10:26 | Pose setup | Mode menu > Pose Mode, local view (/), Ctrl+Numpad+ x3 | Bones named in header: `torso`, `thigh_ik.L`, `foot_ik.R`, `root`. observed 10:14 to 10:36 | Rig ready |
| 10:26 to 10:40 | Sit pose | G on `foot_ik.R` / `foot_ik.L`, G on `root` | `foot_ik.R` move Dy -0.3514 m, Dz 0.3786 m in progress (10:32). observed | Seated, feet over the basin |
| about 10:38 | Scene end frame | Timeline | End reads 250 at 10:36 and **150** at 10:40. The edit itself was not caught. observed | Scene 1 to 150 |
| 10:44 to 11:13 | Hands | Top and perspective views, G/R on `hand_ik.L`, S on `f_index.01_master.L`, G/R on `hand_ik.R`, R on `upper_arm_ik.R` | `hand_ik.L` rotation -9.59 along local Y (10:48); finger master scale 0.8916 (10:52); `hand_ik.R` move (0.406, -0.2465, -0.3915) m (11:03); `upper_arm_ik.R` rotation 28.63 (11:06.5); `hand_ik.R` rotation -90.90 (11:10). All in progress. observed | Left hand on thigh, right arm lowered |
| 10:59 | First pose key | A, I in Pose Mode | Bone names turn yellow at 10:59.5 (keyed state). observed. Which channels were keyed: unknown | Pose key at frame 1 |
| 11:26 to 11:50 | Frame and key camera | Camera selected, view navigation with camera locked to view, I | Frame 1: location (0.40572, -2.2664, 1.3234 m), rotation (60.007, -0.000023, 15.29 deg), scale 1. Fields yellow with key diamonds. observed 11:50 | Camera key 1 |
| about 12:02 to 12:07 | Remove shoes | Select, Delete | `Sport_sneakers` active at 12:02; bare feet from 12:47. observed | Bare feet |
| about 12:30 to 12:56 | Push-in key | Frame 50, navigate, I | Frame 50: location (0.094699, -1.6603, 0.85368 m), rotation (68.007, -0.000029, 13.05 deg) at 12:53, the last read before the key appears (12:56). observed | Camera key 2 at 50 |
| 13:00 to 13:05 | Slow the move | Timeline: A, S | "ScaleX: 1.2074" in progress (13:02); second key then sits at about 60. observed | Camera keys at 1 and about 60 (said: "60", 2 seconds) |
| 13:12 to 13:25 | Feet dip | Frame 60, Pose Mode, G Z on foot IK, I | Move -0.2021 m along global Z in progress on `foot_ik.L` (13:21.5). observed | Foot key at 60 |
| 13:33 to 13:48 | Stagger the second foot | `foot_ik.L` only; timeline G; then Shift+D | Key dragged from 60, "DeltaX: 27.00 (87.0000)" in progress (13:35), lands at 100 (13:39.5). Then "Duplicate": first key copied to about 20, hold bar from 1 to about 20 (13:44 to 13:57). observed | `foot_ik.L` keys at 1, about 20, 100. The other foot stays 1 to 60 |
| about 13:55 to 14:20 (sheet labels 13:50 to 14:15, +5 s) | Review in rendered camera view | Playback | Skin shaded, blue basin. observed on the sheets | Animation accepted |
| 14:22 to 14:43 | Make the smoke emitter | `Circle` in local view, Edit Mode, face select, Shift+D, move up, F3 > Mesh > Separate > Selection | Bottom face duplicated; move Dx -0.003453, Dy 0.2135, Dz 0.1526 m in progress (14:37). New object `Circle.001`. observed | Disc copy of the basin floor |
| 14:43 to 14:49 | Strip modifiers | Modifiers tab | Subdivision and Solidify removed from `Circle.001`. observed 14:43 to 14:46 | Plain disc |
| 14:49 to 15:13 | Size and seat the emitter | S, G Z in Front Orthographic, Object > Set Origin > Origin to Geometry (said 14:56), S again | No readable values. Ends as a disc slightly smaller than the basin interior, near the basin floor. observed 15:07 to 15:13 | Emitter inside the basin |
| 15:21 to 15:27 | Quick Smoke | Object > Quick Effects > Quick Smoke, `Circle.001` selected | Object menu open at 15:21.5; the Quick Effects submenu with the cursor on Quick Smoke is on sheet label 15:20 (true about 15:25). Operator panel "Quick Smoke" collapsed, options unknown. New object `Smoke Domain` (mesh `Cube.001`) with a `Fluid` modifier ("Settings are inside the Physics tab"). Header shows it was created in the `Back-Wing Chair` collection. observed 15:27 | Tall domain box around the emitter |
| 15:36 to 15:38 | First playback | Timeline | Smoke column rises well above the basin by frame 64; camera view fully fogged. observed 15:36 | Too much smoke |
| 15:40 to 15:55 | Shrink the domain | Domain in Edit Mode, A, S, G Z, S Z in Back Orthographic | S 0.9026 in progress (15:45.5), others unknown. Final box: a little wider than the basin and roughly twice its height. observed 15:48 to 15:53 | Smoke confined near the basin |
| 15:56 to 15:59 | Reset domain origin | Object menu (cursor heading to Set Origin) | Origin dot is above the box at 15:53 and inside it at 15:59. Choice of sub-item not seen. inferred from the dot and narration "orig" at 16:02 | Origin centred |
| 16:20 to 16:35 | Smoke material | Shader Editor on `Smoke Domain` | `Smoke Domain Material`: Principled Volume > Volume of Material Output. Color grey to **#FFFFFF**; Density 5.000 to 23.1 to 20.7 to **20.000**. Other values in section 3. observed 16:23 to 16:35 | White, dense fog |
| 16:50 to 16:57 | Read domain physics | Physics properties | Full list in section 3. observed 16:53 to 16:56.5 | No edits here |
| 17:00 to 17:33 | Dissolve | Physics > Fluid > Dissolve | Dissolve on; Time 5 (17:04.6), 4 (17:12), 2 (17:26), **3** (17:33 to 17:47); Slow on. observed | Smoke fades before it climbs |
| about 17:35 to 17:55 | Review | Playback | Fog sits in and just above the basin; at frame 1 the basin is empty. observed on sheet labels 17:30 to 17:50 (true about 17:35 to 17:55) | Start-of-shot problem found |
| 17:58 to 18:50 | Fix right hand | Pose Mode at frame 2; G, R (trackball), R on `hand_ik.R`, `upper_arm_ik.R`; I | Trackball 34.95 / 33.23 (18:29), rotation -31.17 (18:34), -57.17 (18:44), all in progress. Narrator had forgotten to key this hand (said 18:00 to 18:12). observed | Right hand rests on the thigh, keyed |
| 18:52 | Key layout before the shift | Timeline, all bones | Keys at about 1 to 2, 20, 60, 100. observed 18:52 | |
| 19:08 to 19:16 | Scene range | Timeline header | Start 1 to **50** (typing seen 19:12), End **200**. observed 19:16 | Shot is frames 50 to 200 |
| 19:16 to 19:26 | Shift pose keys | Pose Mode, A, timeline G | Keys now at about 50, 69, 109, 149. observed 19:26 | Pose animation starts at 50 |
| 19:30 to 19:41 | Shift camera keys | Camera selected, timeline A, G | "DeltaX: 42.00 (43.0000)" in progress (19:36); keys at about 50 and 109 (19:41). observed | Camera push-in starts at 50 |
| 19:41 to 19:44 | Review | Playback | Playback running at frame 69 (19:41). Fog already in the basin at frame 50 in the camera pane: sheet labels 19:05 to 19:20 (true about 19:10 to 19:25). observed | Range ends |

## 3. Per-technique notes

### 3.1 Basin (object `Circle`)

Order of operations, all observed between 4:02 and 5:53:

1. Mesh circle, scaled and moved in Object Mode. Object readout later: location (-0.015463, -0.75627, -0.051354 m), rotation 0, **scale 0.389** on all axes (14:27). The scale is never applied.
2. Edit Mode: extrude the ring up in Z; Alt+click the bottom ring and F to fill it.
3. Ctrl+R, **7 cuts**, smoothness 0.
4. Shift+Alt+click four alternate loops, S to about **0.84**. These become the grooves; the unselected loops become the ribs.
5. Subdivision Surface: Catmull-Clark, viewport 2, render 2. Shade Smooth.
6. Bottom edge loop Ctrl+B: offset about **0.034 m**, 1 segment, profile 0.5.
7. Top loop S about 0.94 and moved in Z; whole mesh S Z about 0.956.
8. Solidify after Subdivision in the stack: Simple, thickness **-0.04 m**, offset **-1.0**, rim fill on. The narrator calls the sign change "invert" (said 5:30).

Modifier stack, top to bottom: Subdivision, Solidify (observed 5:41).

Not read: circle vertex count, extrude height, final object radius in metres.

### 3.2 Lighting and world

- One Area light, 50 W, white, square 1 m, shadow on, about 1.6 m above the floor (6:08 to 6:42). observed.
- HDRI "Massage therapy room" from BlenderKit (8:17 to 8:23). The World tab and world nodes are never opened in this range, so strength, rotation and mapping are unknown.
- No sun or extra lights in this range.
- Cycles values are listed in the table row at 7:35; none were changed from what the panel showed on first switch.

### 3.3 Materials

| Material | Object | Nodes | Values read |
|---|---|---|---|
| Light Floor Tiling (BlenderKit, Share Textures) | `Plane` | not opened: unknown | name only, sheet label 7:10 (true about 7:15) |
| `Material.001` | `Plane.001` (wall) | Principled BSDF > Material Output Surface | Base Color #53A0E2 at 8:34 (earlier #949DE7); Metallic 0.000; Roughness 0.500; IOR 1.500; Alpha 1.000 |
| `Material.002` | `Circle` (basin) | Principled BSDF > Material Output Surface | Base Color #8E9DE7 at 7:52.5; other sliders as above |
| `Smoke Domain Material` | `Smoke Domain` | Principled Volume > Material Output **Volume** | see 3.5 |

### 3.4 Character, pose and camera keys

- Armature `Kevin_Rigify` (Rigify control rig, IK limbs). Bones touched: `root`, `torso`, `thigh_ik.L`, `foot_ik.L`, `foot_ik.R`, `hand_ik.L`, `hand_ik.R`, `upper_arm_ik.R`, `f_index.01_master.L` (finger curl by scaling the master bone). observed 10:14 to 11:10.
- Keying is always "select all bones, I" or "select the changed bones, I" in Pose Mode. The keying set or channel menu is never shown: unknown.
- Frame numbers before the final shift (observed 13:02 to 13:57, 18:52): camera 1 and about 60; pose 1 (2 for the late hand fix), about 20 (hold copy on `foot_ik.L`), 60 (first foot down), 100 (`foot_ik.L` down).
- After the shift (observed 19:16 to 19:41): scene 50 to 200; pose keys about 50, 69, 109, 149; camera keys about 50 and 109. A uniform +49 fits the pose keys (inferred from 1, 20, 60, 100 mapping to 50, 69, 109, 149). The camera's second key landing near 109 is read off the ruler only.
- Camera values: frame 1 location (0.40572, -2.2664, 1.3234), rotation (60.007, -0.000023, 15.29); push-in key location (0.094699, -1.6603, 0.85368), rotation (68.007, -0.000029, 13.05). Focal length and sensor are never shown: unknown.
- The second camera key was made at 50 and then stretched by scaling all camera keys in the timeline (about 1.21), so it may sit on a fractional frame. inferred from "ScaleX: 1.2074" at 13:02.
- Interpolation and easing are never opened: unknown (no Graph Editor in this range).

### 3.5 Smoke simulation

**Objects**

- Flow: `Circle.001`, a flat disc cut from the basin floor, no modifiers before Quick Smoke, lying inside the basin near its floor. observed 14:43 to 15:13.
- Domain: `Smoke Domain` (mesh data `Cube.001`), created by Quick Smoke, then reshaped **in Edit Mode** to a box slightly wider than the basin and about twice its height. observed 15:27 to 15:59.

**Flow settings: not shown.** The Physics tab is never opened with `Circle.001` selected in this range. Flow type, flow behaviour, density, temperature, initial velocity, subframes and surface emission are all **unknown** from the video. They are whatever Quick Smoke assigned.

**Domain settings**, read from Physics > Fluid at 16:53 to 16:56.5 (observed, none edited except Dissolve):

| Setting | Value |
|---|---|
| Type | Domain |
| Domain Type | Gas |
| Resolution Divisions | 32 |
| Time Scale | 1.000 |
| Use Adaptive Time Steps | on |
| CFL Number | 4.000 |
| Timesteps Maximum / Minimum | 4 / 1 |
| Gravity | "Using Scene Gravity", 0 / 0 / -9.81 m/s2 (greyed) |
| Empty Space | 0.000001 |
| Delete in Obstacle | off |
| Border Collisions | Front, Back, Right, Left, Top, Bottom all off |
| Adaptive Domain | off |
| Gas: Buoyancy Density | 1.00000 |
| Gas: Heat | 1.00000 |
| Gas: Vorticity | 0.000 |
| Dissolve | off at 16:56, then **on, Time 3, Slow on** (final, 17:33 to 17:47) |
| Noise | off |
| Fire, Guides, Collections | panels closed, Guides off |
| Cache folder | `C:\Users\<user>\AppDat...664\cache_fluid_4b85f272` (user name omitted; middle of path elided by the UI) |
| Cache Frame Start / End | 1 / 250 |
| Cache Offset | 0 (greyed) |
| Cache Type | **Replay** |
| Is Resumable | off |
| Format Volumes | OpenVDB |
| Advanced, Field Weights, Viewport Display, Render | panels closed: unknown |

**Bake:** there is none in this range. Cache type stays Replay, and the artist only plays the timeline to see the result (grabs 15:36, 16:02 to 16:08, 19:41; sheet labels 17:05 to 17:50, true about 17:10 to 17:55). "Bake steps" do not exist for this cache type and no Bake button is pressed. observed. Whether a bake happens later is outside my range.

**Dissolve tuning sequence** (observed): 5, then 4, then 2 (too little smoke), then 3 kept. Narration calls the unit seconds (said 17:00 to 17:30); the field shows a bare integer.

**Start-of-shot fix:** frame 1 has an empty basin (sheet label 17:30, true about 17:35). The artist does not pre-roll the simulation or move the cache start. He moves the shot instead: scene Start 50, End 200, and all pose and camera keys shifted so the action begins at 50 (observed 19:08 to 19:41). The cache frame range is not shown again after this, so whether it still reads 1 to 250 is unknown.

**Smoke material** (`Smoke Domain Material`, observed 16:23 to 16:42):

| Principled Volume input | Value |
|---|---|
| Color | grey as created, changed to #FFFFFF (H 0, S 0, V 1.000, A 1.000) |
| Color Attribute | empty |
| Density | 5.000 as created, final **20.000** |
| Density Attribute | `density` |
| Anisotropy | 0.000 |
| Absorption Color | black |
| Emission Strength | 0.000 |
| Emission Color | white |
| Blackbody Intensity | 0.000 |
| Blackbody Tint | white |
| Temperature | 1000 K (seen 16:23) |
| Temperature Attribute | below the visible part of the node: unknown |

Link: Principled Volume "Volume" output to Material Output "Volume". Surface socket unconnected. Material Output target "All".

**Look in render:** Cycles viewport shows soft white fog filling the basin and spilling a little above the rim, hiding the feet (sheet labels 17:40 to 17:50 and 19:05 to 19:30; true times 5 s later). observed.

## 4. `bpy` sketches

All written for Blender 4.3. None of these were run by me against 4.3.2 in this task; confidence is stated per block.

### 4.1 Output, engine (high confidence)

```python
import bpy
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 1080, 1920
s.render.resolution_percentage = 100
s.render.fps = 30
s.render.engine = 'CYCLES'
s.cycles.device = 'GPU'          # needs a GPU device enabled in Preferences
s.frame_start, s.frame_end = 50, 200   # final values at 19:16
```

### 4.2 Basin (medium confidence: shape logic follows the video, sizes are placeholders because the video does not give them)

```python
import bpy, bmesh, math
R, H, N = 1.0, 1.0, 32           # radius, height, vertices: NOT read from the video
rings = 9                        # 7 loop cuts = 9 rings including top and bottom
me = bpy.data.meshes.new("Circle"); bm = bmesh.new()
loops = []
for i in range(rings):
    z = H * i / (rings - 1)
    r = R * (0.84 if i % 2 == 1 else 1.0)     # alternate loops scaled to about 0.84 (4:40)
    loops.append([bm.verts.new((r*math.cos(2*math.pi*k/N), r*math.sin(2*math.pi*k/N), z)) for k in range(N)])
for a, b in zip(loops, loops[1:]):
    for k in range(N):
        bm.faces.new((a[k], a[(k+1) % N], b[(k+1) % N], b[k]))
bm.faces.new(reversed(loops[0]))              # bottom n-gon (F at 4:26)
bm.edges.ensure_lookup_table()
bottom = [e for e in bm.edges if all(v in loops[0] for v in e.verts)]
bmesh.ops.bevel(bm, geom=bottom, offset=0.034, segments=1, profile=0.5, affect='EDGES')
bm.normal_update(); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new("Circle", me); bpy.context.collection.objects.link(ob)
ob.scale = (0.389,)*3                         # object scale read at 14:27
for p in me.polygons: p.use_smooth = True
m = ob.modifiers.new("Subdivision", 'SUBSURF'); m.levels = 2; m.render_levels = 2
m = ob.modifiers.new("Solidify", 'SOLIDIFY'); m.thickness = -0.04; m.offset = -1.0; m.use_rim = True
```

The rim tweak (top loop about 0.94, moved in Z) and the 0.956 Z squash are left out; add them if the silhouette needs it.

### 4.3 Area light (high confidence)

```python
ld = bpy.data.lights.new("Area", 'AREA')
ld.energy = 50; ld.shape = 'SQUARE'; ld.size = 1.0; ld.color = (1, 1, 1)
lo = bpy.data.objects.new("Area", ld); bpy.context.collection.objects.link(lo)
lo.location = (-0.17967, -0.59191, 1.624); lo.scale = (1.14,)*3
```

### 4.4 Flat colour materials (high confidence on the calls; hex values converted by me from sRGB)

```python
def flat(name, hexrgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    c = [((int(hexrgb[i:i+2], 16)/255) ** 2.2) for i in (0, 2, 4)]   # rough sRGB to linear
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
    return m
wall  = flat("Material.001", "53A0E2")
basin = flat("Material.002", "8E9DE7")
```

### 4.5 Smoke (medium confidence: operator and property names are from my memory of the 4.x API and should be checked once in the console)

```python
emit = bpy.data.objects["Circle.001"]
bpy.ops.object.select_all(action='DESELECT')
emit.select_set(True); bpy.context.view_layer.objects.active = emit
bpy.ops.object.quick_smoke()                  # options not visible in the video; defaults assumed
dom = bpy.context.object                      # Quick Smoke leaves the new domain active
d = dom.modifiers["Fluid"].domain_settings
d.domain_type = 'GAS'
d.resolution_max = 32
d.time_scale = 1.0
d.use_adaptive_timesteps = True; d.cfl_condition = 4.0
d.timesteps_max, d.timesteps_min = 4, 1
d.use_adaptive_domain = False
d.alpha, d.beta, d.vorticity = 1.0, 1.0, 0.0  # Buoyancy Density, Heat, Vorticity
d.use_dissolve_smoke = True
d.dissolve_speed = 3                          # "Time" in the UI
d.use_dissolve_smoke_log = True               # "Slow"
d.use_noise = False
d.cache_type = 'REPLAY'
d.cache_frame_start, d.cache_frame_end = 1, 250
d.cache_data_format = 'OPENVDB'

# Resize the domain the way the artist did: move mesh vertices, leave object scale alone.
# Target: slightly wider than the basin, about twice its height. Exact size not in the video.

vol = bpy.data.materials["Smoke Domain Material"].node_tree.nodes["Principled Volume"]
vol.inputs["Color"].default_value = (1, 1, 1, 1)
vol.inputs["Density"].default_value = 20.0
```

For a scripted render the Replay cache has to be filled by stepping frames in order (`scene.frame_set(f)` from the cache start up to the frame wanted), or the cache type changed and baked. The video does neither explicitly; it relies on interactive playback.

### 4.6 Keys and the +49 shift (high confidence for 4.3; the action API changes in later versions)

```python
cam = bpy.data.objects["Camera"]
cam.location = (0.40572, -2.2664, 1.3234)
cam.rotation_euler = [math.radians(a) for a in (60.007, 0.0, 15.29)]
cam.keyframe_insert("location", frame=50); cam.keyframe_insert("rotation_euler", frame=50)
cam.location = (0.094699, -1.6603, 0.85368)
cam.rotation_euler = [math.radians(a) for a in (68.007, 0.0, 13.05)]
cam.keyframe_insert("location", frame=109); cam.keyframe_insert("rotation_euler", frame=109)

def shift(ob, dx):
    for fc in ob.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.co.x += dx; k.handle_left.x += dx; k.handle_right.x += dx
# shift(bpy.data.objects["Kevin_Rigify"], 49)
```

Pose bones: `ob.pose.bones["foot_ik.L"].location` then `keyframe_insert("location", frame=...)`. The video gives only one in-progress foot value (-0.2021 m in global Z), so foot targets must be set by eye.

### 4.7 Append the character (high confidence)

```python
path = r"E:\How to create Zack D films\kevin\kevin.blend"
with bpy.data.libraries.load(path, link=False) as (src, dst):
    dst.collections = ["Collection"]          # name said at 9:20; arrives as Collection.001
bpy.data.collections["CHARACTER"].children.link(dst.collections[0])
```

## 5. Pitfalls the artist hits or warns about

- **6:36 to 6:46** Ctrl+B (render region) does not take the first time; he retries. Cause not explained.
- **7:45 to 8:36** Wall colour is changed three times and he still says it is not good (said 8:36).
- **9:58 to 12:10** The appended character is clothed. Shirt, trousers and later shoes are deleted one by one; the shoes are only noticed after the camera is framed (said 12:05).
- **12:55 to 13:05** Camera push-in over 50 frames is too fast; all camera keys are scaled in the timeline to stretch it to about 60 frames.
- **14:28 onward** After clicking the chair, the active collection becomes `Back-Wing Chair`; `Circle.001` and `Smoke Domain` are created inside the chair's asset collection (header text at 14:43 and 15:27). Not mentioned by the narrator.
- **15:36** Quick Smoke's default domain is far too tall; smoke fills the whole camera frame.
- **15:40 to 15:59** The domain is resized in Edit Mode, which leaves its origin outside the box; origin is then reset.
- **16:23 to 16:35** Default smoke material is grey and thin; colour to white, density 5 to 20.
- **16:43 (said) to 17:33** Smoke climbs too high; fixed with Dissolve, tuned 5, 4, 2, 3.
- **about 17:35 (sheet label 17:30) to 19:41** Basin is empty on frame 1. Fixed by moving the shot to frames 50 to 200 and shifting keys, not by changing the simulation.
- **17:58 to 18:50** The right hand had never been keyed and snaps back; re-posed and keyed at frame 2.
- **Whole range** File is unsaved while the fluid cache points at a temp-style AppData folder (title bar and cache path, 16:56).

## 6. Open questions

1. **Flow object settings** (flow type, behaviour, density, temperature, initial velocity). Never on screen from 15:21 to 19:44. A second look should check later parts for a frame with `Circle.001` selected and the Physics tab open.
2. **Quick Smoke operator options** at 15:22 to 15:27: the redo panel is collapsed.
3. **Bake**: is the cache ever switched from Replay and baked before final render? Check after 19:44 and the render part of the series.
4. **Cache frame range after the shot moved to 50 to 200**: not shown after 17:47.
5. **Domain final dimensions**: no N-panel or Dimensions readout between 15:40 and 15:59.
6. **World settings**: HDRI strength, rotation, whether the HDRI is visible to camera. The World tab is not opened between 7:57 and 19:44.
7. **Circle vertex count and extrude height** at 4:02 to 4:17 (operator panels collapsed).
8. **Scene End 250 to 150** between 10:36 and 10:40: the action is not visible in the frames I pulled.
9. **Camera focal length**, never shown.
10. **Which channels the I key writes** in Pose Mode (10:59, 13:25, 18:50): no keying menu visible.
11. **Final in-range wall colour**: #53A0E2 was read at 8:34 with the picker still open.
12. **Chair and plane final scales**: only in-progress values (3:33, 1:38).

## 7. Analyst notes (my own knowledge, not from the video)

- In Blender's gas domain, Dissolve "Time" is measured in frames, not seconds. At 30 fps a value of 3 is a tenth of a second per dissolve step, which matches how low the fog stays in the render.
- Quick Smoke, as I remember it in 4.x, makes the flow object a Smoke type Inflow with default density 1 and temperature 1, sizes the domain from the selection's bounding box (much taller than wide), and builds the "Smoke Domain Material" with a Principled Volume at density 5. The values seen before editing (grey colour, density 5.0, resolution 32, cache 1 to 250, Replay) agree with that. Treat the flow values as likely, not confirmed.
- With a Replay cache, jumping to a frame without playing through from the cache start gives stale or empty smoke. For batch rendering, either bake (Modular or All) or step every frame in order. Resolution 32 on a small, tight domain is cheap, so a bake would be quick.
- A cache folder under a temp path with an unsaved file is lost when Blender closes. Save the file first so the cache path becomes relative to it.
- A cleaner fix for the empty first frame is to keep the action at frame 1 and start the cache earlier (negative or pre-roll frames), but the artist's approach of sliding the shot later achieves the same picture.
- Solidify with thickness -0.04 and offset -1 thickens outward from the modelled surface (two negatives), so the modelled ring is the inner wall of the basin. This matters when sizing the emitter disc to fit inside.
- The basin's object scale (0.389) is left unapplied. The bevel offset and Solidify thickness are therefore in different effective units: the edit-mode bevel of 0.034 becomes about 0.013 m in the world, while Solidify's 0.04 is also scaled by the object. If rebuilding at applied scale, multiply both by 0.389.
- The Screencast-style key overlay makes this series unusually easy to transcribe; shortcuts in the table come from it, not from narration.
