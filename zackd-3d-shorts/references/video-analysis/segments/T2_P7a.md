# T2_P7a: part 7 of 8, "cheque handover" scene, 0:00:00 to 0:26:03

## 1. Header

| Item | Value | Grade |
|---|---|---|
| Video id | 4dDCkeVVxBY (part 7 of 8) | given |
| Range | 0:00:00 to 0:26:03 | given |
| Blender version | **4.3.2**: title bar "* (Unsaved) - Blender 4.3.2" and status bar "4.3.2" | observed 1:08, 1:12, 9:27 |
| Render engine | Starts on EEVEE, switched to Cycles, Feature Set Supported, Device GPU Compute | observed 4:38 to 4:46 |
| File state | Never saved in this range (title stays "(Unsaved)") | observed 1:08 to 9:48 |
| Add-on | BlenderKit (asset bar in the 3D viewport header, "Free first" filter ticked) | observed 1:12, 1:48 |
| Asset sources | BlenderKit: material "Light Floor Tiling"; models "Old Office table", "Wheelchair 01" (by Poly Haven), "Executive office chair". Mixamo: characters Remy and Joe, animations "Sitting Disbelief" and "Sitting Idle" | observed, times in table |
| On-screen key display | Yes, bottom left of the working viewport (letters above a mouse icon) | observed throughout |
| Reference being copied | YouTube short "Man Freezes Legs For Insurance Fraud" (youtube.com/shorts/NtrUJIBHKyk), shown about 0:15 to 0:58 and again about 10:50 to 11:05 (sheet labels + 5 s) | URL observed 0:57 |

Time base: every time below is a `grab.py` time (exact seek). Contact-sheet tile labels run 5 s early (coordinator
correction; I measured the same thing on the Mixamo download dialog: sheet label 8:15, real 8:19 to 8:20). Where a
time rests only on a sheet label it has had 5 s added and carries a "~" or "about".

Screen layout used from 2:52 on: left = camera view (rendered shading from about 3:12), middle = working viewport
(solid shading), under it a Timeline that he swaps for a Shader Editor when needed, right = Outliner over Properties.

Names used below: **Remy** = wheelchair man = object `Armature`, bone prefix `mixamorig:`. **Joe** = man in suit =
object `Armature.001`, bone prefix `mixamorig7:`. The cheque = `Plane.002`, renamed `CHECK`.

## 2. Timestamped table

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 0:00 to ~0:58 | Shows the six finished shots and the reference shot to copy: two men at a desk, blue wall, camera pushes in on the cheque, faces only later | Browser | said 0:20 to 0:55; reference frames seen on contact sheets only | Target defined |
| ~1:00 to 1:08 | Delete default cube, camera, light; add a plane; scale it | 3D viewport | Status bar "Deleted 3 object(s)" observed 1:08; modal "Scale X: 4.7252" observed 1:08; final Scale 4.946 on all axes, location 0,0,0 observed 1:12 | Floor `Plane` |
| 1:12 to 1:31 | Search BlenderKit materials for "FLOOR", click one | BlenderKit asset bar, material tab | Search text "FLOOR", "Found 5263 results" observed 1:27; material slot later reads "Light Floor Tiling" observed 4:13; author "Share Textures" seen only on a sheet tile, not re-read | Tiled floor material on `Plane` |
| 1:37 to 2:11 | Switch asset type to models, search "TABLE", tick filter, pick a desk | BlenderKit | Filter popup: "Free first" ticked, Style Any, Quality limit 0, License Any, "Hide Adult/NSFW Content" ticked observed 1:48; tooltip "Old Office table" observed 2:01; Outliner shows collection `Old Office table` holding object `Old Office ta...` observed 2:11 | Desk at the world origin (3D cursor), inferred from its position on the plane |
| ~2:20 to 2:52 | Add camera; set output size and rate | Add menu; Output properties | Resolution X being typed observed 2:27 (was 1920 x 1080, 24 fps); Resolution 1080 x 1920, 100 %, Frame Rate 30 fps, Frame Start 1, End 250 observed 2:52 | Vertical 1080 x 1920 at 30 fps |
| 2:52 to 3:09 | Split viewport, left one to camera view, place camera by eye, key it | 3D viewport, Timeline | Keyframe diamond at frame 1 on Camera observed 3:09. Camera transform values not shown at this point: **unknown** | First camera key at frame 1 |
| ~3:12 | Left viewport to rendered shading | Viewport shading buttons | 4th shading icon active, desk now textured observed 3:12 to 3:28 | Live render preview in camera view |
| 3:34 to 3:42 | Back wall: duplicate floor, rotate, push back | Object mode | "Duplicate Objects" panel observed 3:36; "Rotation: [9] = 9 deg along global X" mid-typing observed 3:37, "90" said 3:31, final Rotation X 90 deg observed 11:36; move "D: -5.099 m along global Y" last read 3:42 | `Plane.001` standing behind the desk |
| 3:47 to 4:00 | Raise wall in Edit Mode so its texture does not stretch, nudge it | Edit Mode, face select; Options popover | Options: "Correct Face Attributes" ticked observed 3:50; "D: 4.273 m along global Z" observed 3:53; Left Orthographic, "D: 0.2584 m along global Z" last read 4:00 | Wall bottom sits on the floor |
| (later read) | Wall final transform | Object properties | `Plane.001` Location 0, -3.6151 m, 0; Rotation 90, 0, 0; Scale 4.946 observed 11:36 | He pulled it forward again after 3:42 ("a little bit forward" said 3:55) |
| 4:09 to 4:33 | Give wall its own material | Shader Editor (replaces Timeline) | Slot shows "Light Floor Tiling" with user count 2 observed 4:13; slot emptied, "New" observed 4:17; "Material.002" being renamed observed 4:21; name "WALL" observed 4:25; Principled BSDF Base Color picker: last values Hue 0.682, Saturation 0.518, Value 0.800, Alpha 1, Hex #AEA7E7FF observed 4:32 (picker closed by 4:33); Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000 observed 4:29 | Flat blue-violet wall |
| 4:38 to 4:46 | Switch render engine | Render properties | Dropdown EEVEE / Workbench / Cycles observed 4:38; Cycles, Feature Set Supported, Device GPU Compute, Viewport noise threshold 0.1000, max 1024, min 0, viewport Denoise off; Render noise threshold 0.0100, max 4096, min 0, Time Limit 0 s, Denoise on observed 4:41 to 4:46 | All values are Cycles defaults except Device (analyst note) |
| 4:53 to 5:08 | Side wall: extrude one vertical edge of the wall | Edit Mode, edge select, E then Y | Keys "E" 4:57 and "Y" 5:00 on screen; "D: 7.057 m along global Y" last read 4:59; then object nudge "D: 0.06442 m along global Y" observed 5:08 | L-shaped wall (back + one side) |
| 5:38 to 6:02 | Search "WHEEL CHAIR" (9103 results, office chairs), then "WHEELCHAIR" (746 results), click the only free wheelchair | BlenderKit | Search strings and counts observed 5:38, 5:50; tooltip "Wheelchair 01 ... by Poly Haven" observed 5:52 | Collection `Wheelchair 01` with an Empty parent `Wheelchair 0...` observed 7:27 |
| 6:10 to 6:22 | Fit wheelchair to desk | G, S | "D: 0.2266 m along global Y" 6:11; "Scale 0.7411" last read 6:20; "D: -0.1651 m along global Y" 6:22. Final transform not read: **unknown** | Wheelchair scaled down about 0.74 and pushed to the desk |
| 6:35 to 7:04 | Search "CHAIR", then "OFFICE CHAIR", click one | BlenderKit | Tooltip "Executive office chair" observed 6:56; "Download" panel 7:02 | Collection `Executive office chair` |
| 7:06 to 7:20 | Place office chair behind desk and turn it | G Y, R Z | "D: 0.9717 m along global Y" 7:07; "D: -2.265 m along global Y" 7:11; "Rotation: [18] = 18 deg along global Z" mid-typing 7:13, "180" said 7:15; later nudges 0.2025 and -0.9325 m along Y 7:16, 7:20 | Chairs face each other across the desk along Y |
| ~7:45 to 9:21 | Mixamo: Remy + "Sitting Disbelief"; Joe + "Sitting Idle" (he says both were downloaded earlier) | Browser | Title "SITTING DISBELIEF ON REMY", Overdrive 50, Character Arm-Space 50, Trim 0 to 100 observed 8:12; Download Settings: Format "FBX Binary(.fbx)", Skin "With Skin", Frames per Second 30, Keyframe Reduction "none" observed 8:20; "SITTING IDLE ON JOE", Arm-Space 50 observed 9:19 to 9:21; Joe's trim handles are not at the ends but the values are not readable: **unknown** | Two FBX files, one per character, each with skin and one animation |
| 9:27 to 9:33 | New collection for the cast | Outliner | "Collection 2" observed 9:27, renamed "CHARACTERS" observed 9:30, it becomes the active collection (viewport text "(1) CHARACTERS") observed 9:33 | Imports land in `CHARACTERS` |
| 9:33 to 9:51 | File > Import > FBX, both files in one go | File browser | Folder "E:\How to create Zack D films\Mixamo\"; files Breathing Idle, Gangnam Style, Male Sitting Pose..., Sitting Disbelief, Sitting Idle; "Sitting Disbelief.fbx" and "Sitting Idle.fbx" both highlighted observed 9:48; options all default: Custom Normals on, Subdivision Data off, Custom Properties on, Import Enums As... on, Image Search on, Vertex Colors sRGB, Scale 1.00, Decal Offset 0.00, Apply Transform off, Use Pre/Post Rotation on, Manual Orientation off (-Z Forward, Y Up greyed), Animation on observed 9:43, 9:48 | `Armature` (Remy) and `Armature.001` (Joe) in `CHARACTERS` observed 9:51. Remy arrives several times too big; Joe arrives at human size observed 9:51 |
| 9:58 to 10:37 | Scale Remy down, seat both, turn Joe | S, G, R Z | Modal "Scale 0.5480" 9:58 and "Scale 0.6551" 10:01 (two separate scale drags, final factors not read); "Rotation: [180] = 180 deg along global Z" 10:07; many small G moves in Y and Z 10:00 to 10:36 | Final: `Armature` Location 0.036724, 0.65748, 0.10599 m; Rotation 90, 0, 0; Scale 0.004 (3 decimals shown) observed 20:42. `Armature.001` Location -0, -0.66039, 0.10049 m; Rotation 90, 0, 180; Scale 0.010 observed 12:41 |
| ~11:10 to 11:25 | Re-frame camera wider (both men visible), key it | Camera view, I | Key "I" on screen 11:24.5; Camera Location -2.2765, 2.7237, 1.9396 m; Rotation 68.327, 0.000027, -140.55 deg; Scale 1; all fields yellow (keyed) at frame 1 observed 11:32 | Start framing at frame 1 |
| 11:27 to 11:37 | "Enhance the lights": raise viewport lighting strength | Viewport Shading popover of the left (rendered) viewport | Lighting: "Scene Lights" ticked, "Scene World" **unticked**, built-in HDRI ball, Rotation 0 deg, Strength 1.030 at 11:32 rising to 1.815 at 11:34 (last readable), World Opacity 0.000 observed 11:33 | Brighter preview only. No light object or world was added in this range (Outliner collection icons show empties, meshes and a camera, no light, observed 9:27) |
| 11:36 to 12:24 | Remove shine from clothes and skin: cut the link into Roughness | Shader Editor | Joe: object `Ch33_Suit`, material `Ch33_body` (7 users), Metallic 0.500, Roughness socket linked at 11:39, slider "Roughness 0.553" unlinked at 11:45; same material on `Ch33_Pants` 11:48 and `Ch33_Body` 11:56. Remy: `Tops` / `Topmat`, `Bottoms` / `Bottommat` (Roughness still linked at 12:06), `Body` / `Bodymat` (2 users), Metallic 0.040, Roughness 0.553 observed 12:03 to 12:24 | Roughness becomes a constant 0.553 instead of a texture. How the link was cut (drag or Ctrl+RMB) not visible: **unknown** |
| ~12:27 | Overlays off in the camera view | Overlay toggle | said 12:22; bones no longer drawn in left viewport observed 12:46 | Clean preview |
| 12:40 to 13:38 | Joe: Pose Mode, select arm chains, delete their keys | Pose Mode + Timeline | Viewport text "Armature.001 : mixamorig7:RightArm" 12:46, "...LeftForeArm" 12:52, "...LeftHand" 12:56; Timeline shows a key on every frame from 1 to about 130 for the selected bones 12:52; keys "A" then "X" on screen 13:00 to 13:04, Timeline empty afterwards 13:04; "Ctrl + Z" on screen 13:09; right arm chain selected with keys 13:14; a single key at frame 1 with RightArm selected 13:34 | Both arms of Joe are free of mocap and can be posed by hand; the rest of the body keeps its baked keys. The exact order is messy (one undo) |
| 13:48 to 14:18 | Make the cheque | Add > Mesh > Plane, R X, S, G | Add menu on Mesh > Plane 13:49; "Rotation ... along global X" 13:52, "90" said 13:52; "Scale 0.6220" 13:54; "D: 1.201 m along global Z" 13:59; "Scale 0.6882" 14:05; "Scale: 0.8526 along global X" 14:12; "Scale 0.7413" 14:13 | `Plane.002`; final Location -0.021294, 0.055481, 0.94 m; Rotation 91.805, -4.0928, -31.252 deg; Scale 0.076, 0.036, 0.089 observed 18:51 |
| 14:25 to 15:26 | Pose Joe's right hand and thumb around the cheque by eye | Pose Mode, R (trackball and axis-locked), G | Readouts such as "Trackball: 10.31 -5.16" 14:26, "Rotation: -19.34 along local X" 15:13; bone "mixamorig7:RightHandThumb2" 15:27 | Hand appears to pinch the cheque |
| ~15:20 to 15:31 | Key the whole pose | A, I (said 15:20) | Timeline for `Armature.001` shows keys 1 to about 130 again with all bones selected 15:31; the I key itself was not caught on screen | Hand pose stored at frame 1 |
| 15:49 to 16:02 | Attach cheque to Joe's hand | Object Constraint properties of `Plane.002` | Add Object Constraint menu, "Child Of" under Relationship 15:49; Target "Armatur..." (truncated), Location / Rotation / Scale X Y Z all on, Influence 1.000 observed 15:53; bone search text "HAND", list "mixamorig7:LeftHand, mixamorig7:RightHand, ..." observed 15:57 to 15:58; Bone field shows "mixamori..." (truncated) 15:59; "Set Inverse" under the cursor 16:00; "right hand" said 15:55 | Cheque follows the hand. Target = `Armature.001` is inferred from the `mixamorig7:` prefix. The bone picked is RightHand by narration and by which hand holds the cheque; the field text itself is cut off |
| 16:04 to 16:10 | Scrub to test | Timeline | Frames 67, 37, 52 visited 16:04 to 16:08 | Cheque moves with the hand |
| 16:16 to 16:38 | Remy: delay his reaction by 100 frames; shorten the scene | Timeline with `Armature` selected | Keys 1 to about 127 at 16:16; End field being typed 16:30, End 180 observed 16:32; "DeltaX: 107.00 (108.0000)" 16:34, "DeltaX: 99.00 (100.0000)" 16:36; keys then span about 100 to about 227 observed 16:38 | Disbelief mocap now starts near frame 100; scene end 180 |
| 16:55 to 17:20 | Pose Joe leaning in with the arm out; pose Remy's right arm reaching for the cheque, frame 1 | Pose Mode, Left / Top Orthographic | "Armature.001 : mixamorig7:RightUpLeg" 16:55, "...Neck" 17:00; "Armature : mixamorig:RightArm" 17:06, "...RightForeArm" 17:12, "...RightHandThumb2" with "Rotation: -35.90 along local Y" 17:18 | First pose: hands meet over the desk |
| 17:27 to 17:37 | Remy: key all bones at 1, copy the key forward | Timeline | Keys "A" then "I" on screen 17:27.5 to 17:29; one key column at frame 1 observed 17:28; "Shift" on screen 17:34, "DeltaX: 15.00 (16.0000)" 17:35, "DeltaX: 39.00 (40.0000)" 17:36 to 17:37; hold bar from 1 to 40 observed 17:38 | Remy holds the reach pose from 1 to 40 |
| 17:49 to 18:13 | Camera push-in, second key | Camera view, G, I | Frame 20 observed 17:52; Location changing to -0.29894, 0.78734, 1.1474 m; Rotation 69.607, 0.000019, -160.39 deg observed 18:13; key at 20 in Timeline observed 18:16; "turn this on" said 18:02, which toggle is not readable: **unknown** | Keys at 1 and 20 |
| 18:16 to 18:46 | Play back; path drifts off the cheque; shift start X and re-key | Timeline, Object properties | Frame 1 Location X changed to -2.0143 m (orange) 18:34, keyed (yellow) with Y 2.7237, Z 1.9396 observed 18:46 | Start key moved 0.26 m in X; still not good enough (said 18:40) |
| 18:48 to 18:56 | Rename the cheque | Outliner | "Plane.002" 18:48, name field "CHECK" 18:51, Outliner shows `CHECK` with a constraint icon 18:56 | `CHECK` |
| 18:59 to 19:12 | Aim camera at the cheque | Object Constraint properties of `Camera` | Add Object Constraint > Tracking > "Track To" 19:02; Target `CHECK`, Track Axis -Z, Up Y, Target Z off, Target space World Space, Owner space World Space, Influence 1.000 observed 19:08 to 19:12. Camera data `Camera.001`: Perspective, Focal Length 50 mm, Clip 0.1 m to 1000 m observed 18:56 | Camera stays on the cheque for the whole push-in |
| 19:26 to 19:34 | Push the frame-20 camera closer and re-key | G along local Z | "D: -0.2475 m along local Z" observed 19:30; frame-20 values later read as Location -0.21409, 0.56678, 1.0739 m; Rotation 69.607, 0.000019, -160.39 deg observed 23:50 | Tighter end of the push-in |
| 19:38 to 19:52 | Joe: freeze him during the push-in | Timeline with `Armature.001` selected | Keys on every frame 1 to about 130 observed 19:38 to 19:44; box-select from frame 2 observed 19:46; after delete, keys at 1 and from 31 on observed 19:48; "Shift + D" on screen 19:53, hold bar 1 to 20 observed 19:52 to 19:54 | Joe static from 1 to 20 |
| 20:10 to 20:20 | Extend Joe's hold | Timeline | "DeltaX: 2.00 (22.0000)" 20:10; mocap keys 31 to about 51 selected 20:14 and gone 20:16; "DeltaX: 24.00 (44.0000)" 20:18; hold bar 1 to 45 observed 20:20; "45 frames" said 20:14 | Joe static from 1 to 45; mocap resumes at about 52 |
| 20:36 to 21:00 | Remy: fix the thumb that pokes through the cheque | Pose Mode, Timeline | `Armature` selected 20:42; "Rotation: -11.97" 20:43; key columns 1, 27, 40 observed 20:49; after shuffling, columns 1 and 40 only observed 20:58 | Corrected thumb in the held pose. Which key was copied where is not resolvable from the frames |
| 21:04 to 22:38 | Joe: curl fingers so the hand looks like it is closing on the cheque, key at 1, copy to 45 | Pose Mode, R with local X | "Trackball: 10.31 -8.02" 21:16; "Rotation: 11.43 along local X" 21:31; "-24.89 along global X" 21:43; "51.47 along local X" 22:10; "17.91 along local X" 22:22; "Shift + D" on screen 22:37.5; hold bar 1 to 45 observed 22:37 | Better grip, held 1 to 45 |
| 23:02 to 23:20 | Camera: hold on the cheque | Timeline with `Camera` selected | Keys at 1 and 20 observed 23:02; "DeltaX: 4.00 (24.0000)" 23:17; hold bar 20 to 30 observed 23:20 | Camera keys 1, 20, 30 |
| 23:35 to 23:43 | Release the Track To | Hover Influence, press I | Frame 30: Influence 1.000 turns yellow with filled diamond 23:35; key "I" on screen 23:35.5; frame 40: Influence 0.000 orange 23:41, yellow keyed 23:42; "I" on screen 23:42.5 | Track To influence 1 at frame 30, 0 at frame 40 |
| 23:50 to 24:14 | Camera end framing on Joe's face, key it | Camera view, I | Frame 40; values while adjusting -0.10115, 0.65577, 1.2986 / 75.687, 0.000022, -171.27 at 23:55; after keying, read past the key at frame 47: Location -0.2499, 1.0048, 1.2676 m; Rotation 80.487, -0.00002, -169.35 deg observed 24:17; "I" on screen 24:13.5 | Camera keys 1, 20, 30, 40 |
| 24:20 to 25:02 | Slow the whole camera move by trial and error | Timeline: G and S on selected keys | "DeltaX: -4.00 (26.0000)" 24:25; "ScaleX: 1.3441" 24:36; "DeltaX: -5.00 (40.0000)" 24:41; "DeltaX: -10.00 (20.0000)" 24:55; "ScaleX: 1.4792" 24:58; final key columns at about 1, 20, 40, 60 (measured against the ruler) observed 25:00 to 25:02 | Camera keys 1, 20, 40, 60. "up to 60" said 24:54 |
| 25:05 to 25:14 | Joe: stretch his hold to 60 | Timeline with `Armature.001` | Hold bar 1 to 45 and mocap from about 52 at 25:05; box-select over about 52 to 66 at 25:08; hold bar 1 to 60, mocap from about 70 observed 25:14 | Joe static 1 to 60 |
| 25:18 to 25:26 | Remy: stretch his hold to 60 | Timeline with `Armature` | Keys 1 and 40 at 25:20; "DeltaX: 19.00 (59.0000)" 25:23, "DeltaX: 20.00 (60.0000)" 25:24; hold bar 1 to 60, mocap from about 100 observed 25:26 | Remy static 1 to 60 |
| 25:29 to 26:03 | Play back; go to frame 60 in Pose Mode on Remy; scrub to 93 | Timeline, Pose Mode | Frames 24, 74, 60, 75, 83, 93 visited; "Armature : mixamorig:RightHandThumb3" at frame 93 observed 26:01; at 93 Joe has sat back with the cheque still in his hand (camera view) observed 26:01 | Next step, said 25:35 to 26:00: after 60 Remy pulls his hand back and Joe's hand goes to the table. Not done inside this range |

## 3. Per-technique notes

### 3.1 Environment assembly

- Everything except the two planes and the cheque comes from BlenderKit with "Free first" on. Each BlenderKit model
  arrives as its own collection named after the asset (observed 2:11, 7:27). The wheelchair comes with an Empty as
  parent; scale and move that parent.
- Assets are dropped at the 3D cursor (world origin) and then moved by hand along Y. Seating axis is world Y: Remy at
  Y = +0.657, Joe at Y = -0.660, desk between them near the origin, back wall at Y = -3.6151 (observed values above).
- Scale is judged by eye against the desk: wheelchair about 0.74 of its download size (last read 6:20). No real-world
  measurement is used.
- The floor is a 2 m default plane at scale 4.946 (about 9.9 m square, inferred). The wall is the same plane
  duplicated, rotated 90 deg on X, raised by moving its face in Edit Mode with "Correct Face Attributes" on, then one
  side edge extruded about 7 m along Y to close the left side of the frame.
- Wall material `WALL`: Principled BSDF, Base Color #AEA7E7 (last value read), everything else default. He says the
  colour will be revisited with the lighting (said 4:33).
- Lighting in this range is **not** scene lighting. The default light was deleted at 1:08, no world was set up, and
  the rendered viewport has "Scene World" off, so the picture is lit by the viewport's built-in HDRI at strength
  about 1.8 (observed 11:33 to 11:34). He says lighting comes later (said 7:28).

### 3.2 Two Mixamo characters in one scene

- Download: FBX Binary, With Skin, 30 fps, Keyframe Reduction none (observed 8:20). Scene frame rate was set to 30
  first (observed 2:52), so no retiming is needed.
- Import method: **File > Import > FBX**, both files selected in one import, default options. Not Append, not Link
  (the characters never existed as .blend data).
- Clash handling is entirely Blender's automatic naming:
  - A new collection `CHARACTERS` is made and set active before import so both rigs land there (observed 9:30, 9:51).
  - Armature objects are `Armature` and `Armature.001`. He never renames them.
  - Bone names do not clash because Mixamo already prefixes them differently: `mixamorig:` on Remy (observed 17:06,
    26:01) and `mixamorig7:` on Joe (observed 12:46, 15:57). This prefix is the only way to tell the rigs apart in
    the Child Of bone list.
  - Mesh objects: Joe = `Ch33_Suit`, `Ch33_Pants`, `Ch33_Body` (mesh datablocks `Mesh.001`, `Mesh.005`, `Mesh.006`),
    one shared material `Ch33_body` with 7 users. Remy = `Tops`, `Bottoms`, `Body` with `Topmat`, `Bottommat`,
    `Bodymat` (observed 11:39 to 12:14). Other parts (hair, shoes, eyes) were not opened: unknown.
- Scale mismatch: Remy imports several times larger than Joe with the same import settings (observed 9:51). Fix is
  an object-level scale on the armature: final 0.004 against Joe's untouched 0.010 (observed 20:42, 12:41). The
  panel shows three decimals, so the true value lies between 0.0035 and 0.0045.
- Both armatures keep the importer's Rotation X = 90 deg; Joe additionally gets Z = 180 to face Remy.
- Material fix on both characters: the importer wires a texture into Roughness, which looks wet under the HDRI.
  Cutting that link leaves Roughness at the constant 0.553 (observed 11:45, 12:03). Metallic stays as imported
  (0.500 on Joe, 0.040 on Remy).

### 3.3 Animation method

- Rigs are plain Mixamo skeletons: **FK only**. No IK constraint, no control rig, no add-on rig is used anywhere in
  the range. Posing is rotating deform bones directly (`R`, often trackball or local X), observed 14:25 to 22:25.
- The mocap is baked: one key on every frame, about 1 to 130 on Joe and 1 to 127 on Remy (observed 12:52, 16:16).
  Nothing can be posed until those keys are removed for the bones in question.
- Keys are managed only in the **Timeline** (which shows the selected object, or the selected bones in Pose Mode).
  No Dope Sheet, Graph Editor or NLA is opened in this range.
- Keying is `A` (all bones) then `I` at the pose frame, then `Shift+D` on that key column in the Timeline to make a
  hold (observed 17:27.5 to 17:37, 19:53, 22:37.5). The Timeline draws an orange bar between two identical keys,
  which is how the holds can be read.
- Interpolation and easing: never touched. No interpolation menu, handle type or Graph Editor appears. Keys are
  therefore whatever the default is in his preferences: **unknown**, presumably Bezier (inferred, not seen).

### 3.4 Key timing at the end of the range (26:03)

| Object | Frames | What | Grade |
|---|---|---|---|
| Scene | Start 1, End 180, 30 fps | 6 s shot | observed 16:32 |
| `Camera` | 1 | Wide: Loc -2.0143, 2.7237, 1.9396; Rot 68.327, 0.000027, -140.55 | observed 18:46 |
| `Camera` | 20 | Close on cheque: Loc -0.21409, 0.56678, 1.0739; Rot 69.607, 0.000019, -160.39 | observed 23:50 |
| `Camera` | 40 | Copy of the frame-20 key (was at 30 before retiming) | inferred from the duplicate at 23:17 and the retime |
| `Camera` | 60 | On Joe's face: Loc -0.2499, 1.0048, 1.2676; Rot 80.487, -0.00002, -169.35 (was at 40 before retiming) | observed 24:17, retime inferred |
| `Camera` Track To influence | 1.000 then 0.000 | Keyed at 30 and 40 before retiming | observed 23:35, 23:42 |
| `Camera` Track To influence | after retiming | Should sit at 40 and 60 if the influence keys moved with the other camera keys | inferred, not verified |
| `Armature.001` (Joe) | 1 and 60 | Same pose (arm out, cheque in right hand), hold | observed 25:14 |
| `Armature.001` (Joe) | about 70 to about 130 | Remaining "Sitting Idle" mocap, untouched | observed 25:14 |
| `Armature` (Remy) | 1 and 60 | Same pose (right arm reaching, fingers on cheque), hold | observed 25:26 |
| `Armature` (Remy) | about 100 to about 227 | "Sitting Disbelief" mocap shifted +100 | observed 16:38, 25:26 |
| `CHECK` | none | No keys; follows Joe's right hand through Child Of | observed 16:12 (no key columns), 26:01 |

Camera move in words: frames 1 to 20 push in from a wide two-shot to the cheque, 20 to 40 hold, 40 to 60 release the
Track To and tilt up to Joe's face.

### 3.5 Handover of the cheque: what is and is not done

- Up to 26:03 the cheque has **one owner only**: a Child Of constraint to Joe's hand bone, influence 1.000, never
  keyed, Set Inverse pressed once (observed 15:53 to 16:02).
- The "exchange" in this range is staged, not simulated: both hands are posed onto the same sheet at frame 1 and both
  characters hold still to frame 60 while the camera does the work. Remy's fingers are simply placed over the cheque.
- No second Child Of, no influence keyframes on the Child Of, no parenting, no visibility swap and no duplicate
  cheque appear before 26:03. At frame 93 the cheque is still travelling with Joe's hand (observed 26:01), which is
  the opposite of what the story needs, so a transfer has to happen after this range if it happens at all.
- The only keyed constraint influence in the range is the camera's Track To (1 to 0), which is the same mechanism a
  Child Of handover would use.

## 4. `bpy` sketches

All written for 4.3 (legacy `action.fcurves`). On 4.4 and later, actions are slotted and the F-curves live in
`action.layers[0].strips[0].channelbag(slot).fcurves`; adapt before use.

### 4.1 Scene, floor, wall (confidence: high for the calls, values as read above)

```python
import bpy, math
scn = bpy.context.scene
scn.render.resolution_x, scn.render.resolution_y = 1080, 1920
scn.render.fps = 30
scn.frame_start, scn.frame_end = 1, 180
scn.render.engine = 'CYCLES'
scn.cycles.device = 'GPU'          # also needs a compute device enabled in Preferences

bpy.ops.mesh.primitive_plane_add(size=2)
floor = bpy.context.object
floor.scale = (4.946, 4.946, 4.946)

bpy.ops.mesh.primitive_plane_add(size=2)
wall = bpy.context.object; wall.name = "Plane.001"
wall.scale = (4.946, 4.946, 4.946)
wall.rotation_euler = (math.radians(90), 0, 0)
wall.location = (0, -3.6151, 0)
# He then lifts the mesh in Edit Mode (+4.27 m, +0.26 m in Z) and extrudes one side edge about 7 m along +Y.
# Simpler equivalent: set wall.location.z so the bottom edge meets the floor and add a second plane for the side.

mat = bpy.data.materials.new("WALL"); mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.39, 0.80, 1.0)
wall.data.materials.append(mat)
```

The linear RGB above is my conversion of hex #AEA7E7; treat it as approximate (analyst calculation, not read).

BlenderKit downloads are add-on operators driven by search results and an account session. I have not verified an
operator call for them (confidence: low). For a scripted pipeline, download once by hand, save the assets to a
library .blend and use `bpy.data.libraries.load(...)`.

### 4.2 Import two Mixamo FBX files into one collection (confidence: high)

```python
import bpy, os
d = r"E:\How to create Zack D films\Mixamo"
col = bpy.data.collections.new("CHARACTERS")
bpy.context.scene.collection.children.link(col)
bpy.context.view_layer.active_layer_collection = \
    bpy.context.view_layer.layer_collection.children["CHARACTERS"]

rigs = {}
for key, fn in (("remy", "Sitting Disbelief.fbx"), ("joe", "Sitting Idle.fbx")):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(d, fn))       # all defaults, as in the video
    new = set(bpy.data.objects) - before
    rigs[key] = next(o for o in new if o.type == 'ARMATURE')
rigs["remy"].name, rigs["joe"].name = "RIG_Remy", "RIG_Joe"       # my addition; he leaves Armature / Armature.001

rigs["remy"].scale = (0.004, 0.004, 0.004)                         # panel value, 3 decimals
rigs["remy"].location = (0.036724, 0.65748, 0.10599)
rigs["joe"].location = (0.0, -0.66039, 0.10049)
rigs["joe"].rotation_euler[2] = 3.14159265                         # X stays at the importer's 90 deg
```

Importing one file at a time (instead of his multi-select) makes it certain which armature is which.

### 4.3 Cut the Roughness texture link (confidence: high)

```python
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.find_armature(): continue
    for slot in o.material_slots:
        nt = slot.material.node_tree if slot.material and slot.material.use_nodes else None
        if not nt: continue
        for n in nt.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                for l in list(n.inputs["Roughness"].links): nt.links.remove(l)
                n.inputs["Roughness"].default_value = 0.553
```

### 4.4 Free bones from baked mocap, shift a whole action, make holds (confidence: high on 4.3)

```python
def fcurves_for_bones(arm, names):
    act = arm.animation_data.action
    return [fc for fc in act.fcurves
            if any(fc.data_path.startswith('pose.bones["%s"]' % n) for n in names)]

def clear_bone_keys(arm, names):                       # his "select bones, A, X in the Timeline"
    act = arm.animation_data.action
    for fc in fcurves_for_bones(arm, names): act.fcurves.remove(fc)

def delete_key_range(arm, f0, f1):                     # his box-select + delete (e.g. Joe frames 2 to 66)
    for fc in arm.animation_data.action.fcurves:
        for i in reversed(range(len(fc.keyframe_points))):
            if f0 <= fc.keyframe_points[i].co.x <= f1:
                fc.keyframe_points.remove(fc.keyframe_points[i])
        fc.update()

def shift_keys(arm, dx, from_frame=-1e9):              # his G in the Timeline (+100 on Remy)
    for fc in arm.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            if k.co.x >= from_frame:
                k.co.x += dx; k.handle_left.x += dx; k.handle_right.x += dx
        fc.update()

def key_pose(arm, frames):                             # his A, I, then Shift+D to the hold frame
    for f in frames:
        for pb in arm.pose.bones:
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.keyframe_insert("scale", frame=f)
```

Order that reproduces the result: Remy `shift_keys(+100)`; pose both at frame 1; `key_pose(rig, [1, 60])`; Joe
`delete_key_range(2, 59)` then `delete_key_range(61, 69)`. Mixamo bones import with quaternion rotation in my
experience, but check `pb.rotation_mode` before keying (not shown in the video).

### 4.5 Child Of with Set Inverse (confidence: high)

```python
chk = bpy.data.objects["CHECK"]; joe = bpy.data.objects["Armature.001"]
con = chk.constraints.new('CHILD_OF')
con.target = joe
con.subtarget = "mixamorig7:RightHand"
bpy.context.view_layer.update()
con.inverse_matrix = (joe.matrix_world @ joe.pose.bones[con.subtarget].matrix).inverted()   # same as "Set Inverse"
```

Set the inverse at the frame where the cheque already sits correctly in the hand (he does it at frame 1).

### 4.6 Camera: keys, Track To, influence fade (confidence: high)

```python
import math
cam = bpy.data.objects["Camera"]
cam.data.lens = 50
def key_cam(f, loc, rot_deg):
    cam.location = loc
    cam.rotation_euler = [math.radians(a) for a in rot_deg]
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

key_cam(1,  (-2.0143, 2.7237, 1.9396),  (68.327, 0.0, -140.55))
key_cam(20, (-0.21409, 0.56678, 1.0739), (69.607, 0.0, -160.39))
key_cam(40, (-0.21409, 0.56678, 1.0739), (69.607, 0.0, -160.39))
key_cam(60, (-0.2499, 1.0048, 1.2676),   (80.487, 0.0, -169.35))

tt = cam.constraints.new('TRACK_TO')
tt.target = bpy.data.objects["CHECK"]
tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
tt.influence = 1.0; tt.keyframe_insert("influence", frame=40)
tt.influence = 0.0; tt.keyframe_insert("influence", frame=60)
```

The frame numbers 40 and 60 for the influence are the retimed positions and are inferred (see 3.4). The frame
numbers actually seen being keyed are 30 and 40.

### 4.7 A real handover (not in the video range; pattern only, confidence: medium)

```python
def handover(obj, con_a, arm_b, bone_b, f):
    """con_a = the existing Child Of (giver). Adds a Child Of to the receiver and swaps at frame f."""
    scn = bpy.context.scene
    scn.frame_set(f); bpy.context.view_layer.update()
    world = obj.matrix_world.copy()                    # where the object is at the swap frame, giver still owning it
    con_b = obj.constraints.new('CHILD_OF'); con_b.target, con_b.subtarget = arm_b, bone_b
    con_b.influence = 0.0
    parent_b = arm_b.matrix_world @ arm_b.pose.bones[bone_b].matrix
    con_b.inverse_matrix = parent_b.inverted() @ world @ obj.matrix_basis.inverted()
    for con, v0, v1 in ((con_a, 1.0, 0.0), (con_b, 0.0, 1.0)):
        con.influence = v0; con.keyframe_insert("influence", frame=f - 1)
        con.influence = v1; con.keyframe_insert("influence", frame=f)
    for fc in obj.animation_data.action.fcurves:       # one-frame switch, no blend between two parents
        if fc.data_path.endswith("influence"):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
```

This is my own construction from how the video keys the Track To influence. It was not shown and not run. Test it
on a cube before trusting the matrix order.

## 5. Pitfalls the artist hits or warns about

| Time | Pitfall | What he does |
|---|---|---|
| 5:38 to 5:50 | "WHEEL CHAIR" with a space returns office chairs; with "Free first" on there is one free wheelchair | Searches "WHEELCHAIR", takes the only free one (said 5:47 to 6:00) |
| 6:10 to 6:20 | Downloaded furniture is not at a common scale | Scales by eye against the desk |
| 9:51 | Two Mixamo characters import at very different sizes with identical settings | Scales the oversized armature object down (0.004 against 0.010) |
| 11:38 | Suit and skin look glossy | Cuts the texture link into Roughness on each material; notes that one material covers the whole suit so it is done once (said 11:45) |
| 8:55 to 9:10 | Mixamo has no "seated person hands over a paper" clip | Uses a plain "Sitting Idle" and hand-poses the arm (said 8:55) |
| 12:52 to 13:38 | Mocap has a key on every frame, so a hand pose cannot stick | Deletes all keys of the arm bones first; needs an undo at 13:09 and a second pass |
| 15:20 | Thumb passes through the cheque | Accepts it at first (said 15:22), fixes it at 20:36 after seeing the render view |
| 16:16 | Remy's "disbelief" starts at frame 1, before the cheque is even offered | Moves all his keys +100 (observed 16:36) |
| 18:20 to 18:46 | Camera path between two hand-placed keys drifts off the cheque | First tries moving the start key in X, then adds Track To on the cheque (observed 19:08) |
| 19:35 to 19:50 | Forgot that both characters still move during the push-in | Deletes Joe's keys after frame 1 up to about 30 and adds a held copy (said 19:35) |
| 23:30 | With Track To on, the camera cannot be turned to the face | Keys the constraint influence 1 to 0 over 10 frames, then keys the new camera pose (observed 23:35 to 24:14) |
| 24:20 to 25:02 | First timing (20 / 30 / 40) is too fast | Moves and scales the camera keys several times until they sit at 20 / 40 / 60, then stretches both character holds to 60 |
| 7:28 | Lighting not done | Says so; the picture until then is the viewport HDRI only |

## 6. Open questions

1. **Cheque ownership change.** Nothing transfers the cheque to Remy before 26:03, and at frame 93 it is still in
   Joe's hand (26:01). Second look: part 7b from 26:03, especially where he says Joe's hand goes back to the table
   (transcript 25:38 to 27:07). Look for a second Child Of, influence keys, or a visibility swap.
2. **Child Of bone.** The Bone field reads "mixamori..." only. RightHand is from narration (15:55) plus the hand that
   holds the cheque. A wider Properties panel or the Outliner tooltip would settle it; none seen up to 26:03.
3. **Track To influence keys after retiming.** Keyed at 30 and 40 (23:35, 23:42). Whether they moved to 40 and 60
   with the other camera keys was not read. Check the Influence field colour at frames 40 and 60 after 25:02.
4. **Interpolation and easing.** No evidence either way. Check any later Graph Editor view or the Keyframes
   preferences.
5. **Remy's exact scale.** Panel shows 0.004. The two scale drags read 0.5480 (9:58) and 0.6551 (10:01) mid-drag, not
   final.
6. **First camera key (3:09)** and whether "Lock Camera to View" is what he turns on at 18:02: values and toggle
   state not readable.
7. **Wall colour.** #AEA7E7 is the last value seen at 4:32; the picker closed within the next second.
8. **Mixamo trim.** Joe's "Sitting Idle" trim handles are off the end stops at 9:19 to 9:21 while the preview is
   still loading; values unreadable. Both clips import as about 127 to 130 frames (read off the Timeline ruler,
   plus or minus 2 frames).
9. **Remy's thumb fix (20:43 to 20:58).** Final key columns are 1 and 40 (then 60), but which of the three columns
   was kept is not resolvable.
10. **Final wheelchair and office-chair transforms** were never shown in the Properties editor.
11. **How the Roughness link was removed** (drag off, Ctrl+RMB cut, or delete of the texture node) is not visible.

## 7. Analyst notes (my own, not from the video)

- The viewport's "Scene World off" lighting will not exist in an F12 or animation render. Whoever reproduces this
  needs a world HDRI or lights before rendering; the look seen at 11:30 to 26:00 is a preview look.
- Leaving both rigs as `Armature` / `Armature.001` works only because Mixamo's bone prefixes differ. If two
  characters come from the same Mixamo session with the same prefix, the Child Of bone list will not tell them
  apart; rename the armature objects on import (as in sketch 4.2).
- Scaling keys in the Timeline pivots on the current frame and leaves keys on fractional frames unless snapping
  rounds them. The ruler reading at 25:00 puts the keys within about one frame of 20 / 40 / 60; in a script, set
  exact integers.
- While a Track To is at influence 1, the camera's own rotation keys are ignored, so the rotation values stored at
  frames 1 to 40 do not matter. Only the frame-60 rotation (influence 0) is seen. In between, Blender blends the
  tracked and keyed orientations, which is what produces the tilt up to the face.
- Deleting only the arm bones' curves (as at 12:52) while the spine keeps mocap makes the hand drift with the torso.
  He ends up deleting everything between the hold keys anyway (19:46, 25:08). Doing that first is simpler.
- A held pose on a seated character for 60 frames reads as frozen. The reference short hides this the same way he
  does: the camera move carries the first two seconds.
- The holds here use two identical keys. With Bezier interpolation and auto-clamped handles, two identical keys give
  a flat segment, so there is no overshoot inside the hold; that is standard Blender behaviour, not something the
  video checks.
