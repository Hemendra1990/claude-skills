# T2_P1b - Part 1 of 8, animation, shake, lights, camera move

## 1. Header

- Video id: `GqVpTZ6SlDA` (part 1 of 8). Range analysed: 0:15:32 to 0:40:28.
- Blender version: **4.3.2** - observed in the title bar ("* (Unsaved) - Blender 4.3.2") and in the status bar ("4.3.2") at 15:36, 15:58, 16:22, 35:21. File is unsaved throughout.
- Render engine panel visible at 15:36 to 22:00: Cycles, Feature Set Supported, Device GPU Compute; Viewport noise threshold 0.1000, max samples 1024, denoise off; Render noise threshold 0.0100, max samples 4096, time limit 0 s, denoise on (observed 15:36).
- Add-ons / extensions seen (Preferences > Get Extensions, 26:22 and 26:33): **Camera Shakify** (the one used), Autodesk 3D Studio (.3ds), KeenTools extension 2024.2.1, LoopTools, Screencast Keys (its key overlay is on screen all the time), The City Generator2.0, Bool Tool, Cell Fracture. BlenderKit is said at 1:24 (outside my range), not seen by me.
- Asset names seen in the Outliner: collections `Dirt Road (Photoscanned)`, `Snow Mountain`, `Heavy Bike`, `character`; empty `Heavy Bike` (Plain Axes, size 1 m, 32:46); camera object `Camera` with data `Camera.001`; armature `Armature` with bones `mixamorig:Head`, `mixamorig:Neck` (Mixamo rig); character meshes `Tops`, `Bottoms`, `Body` with materials `Topmat`, `Bottommat`, `Bodymat` and image nodes `Remy_Top_Specular`, `Remy_Top_Gloss`, `Remy_Bottom_*`, `Remy_Body_*` (Mixamo "Remy", 29:44 to 30:11).
- Screen layout: left = 3D viewport locked to the camera (vertical frame), middle = working 3D viewport, below it Timeline (sometimes swapped for the Shader Editor), right = Outliner + Properties.
- **Not used anywhere in this range (observed absence): Graph Editor, drivers, F-curve modifiers (Noise, Cycles), Follow Path, constraints added by hand, depth of field, focal-length animation.** Everything is two-key or few-key transforms set in the viewport and retimed in the Timeline.

## 2. Timestamped table

Grades: **obs** = read in a frame, **said** = narration only, **inf** = inferred, **unk** = unknown. "last read" = the last value visible in the header before the transform was confirmed; the confirmed value can differ by a small amount.

Times: every time given with a grade is an exact `grab.py` time, except those tagged "sheet label", which come from a contact-sheet tile; a tile labelled T shows the true frame at about T+5 s. "said" times are transcript stamps. The Time column gives approximate row boundaries (sheet-derived boundaries already shifted by +5 s).

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 15:32-15:40 | Leave local view, swap bottom editor to Timeline | 3D viewport, editor-type menu | Local view label "(Local)" gone by 15:58 (obs). Shortcut "/" said at 40:28 for focus mode | Whole scene visible, Timeline under the viewport |
| 15:45-15:58 | Set shot length | Timeline header | Start 1, **End 180** (obs 15:58). 30 fps and "about 6 seconds" (said 15:32-15:55); playback overlay shows "fps: 30" at 17:44 (obs) | 180-frame shot |
| 16:00-16:10 | Show that the empty drives the bike | 3D viewport, G | Empty `Heavy Bike` selected (obs 15:58); bike mesh parts follow (obs, sheet label 16:05) | Bike parts are already children of the empty (done before my range) |
| 16:20-16:30 | Rider follows the bike | Object > Parent, Ctrl+P | `Armature` selected first, then empty `Heavy Bike` active (obs 16:22, 16:24); key overlay "Ctrl + P", operator panel "Make Parent" (obs 16:27); option "Object" (said 16:17) | Armature is a child of the bike empty; test G at 16:31 moves rider with bike (obs) |
| 16:44-16:46 | Key bike start | 3D viewport, I | Frame 1, empty selected; key diamond appears at frame 1, object label turns yellow (obs 16:46). No keying menu appeared (obs) | Start key |
| 16:48-17:16 | Key bike end | Timeline jump-to-end, then G Y, I | Frame 180 (obs 16:50); "D: 108.1 m (108.1 m) along global Y" last read 17:10.5 (obs); key at 180 visible 17:44 (obs) | Bike travels about 108 m along +Y over frames 1-180 |
| 17:20-17:50 | Playback check | Timeline | Speed eases in and out (said 17:23-17:44) | Default Bezier ease judged wrong for a cruising bike |
| 17:51-17:59 | Make speed constant | Timeline: A, then V | Key overlay "A" (17:51.5) and "V" (17:56.5); menu "Set Keyframe Handle Type": Free, Aligned, **Vector**, Automatic, Auto Clamped; cursor on Vector at 17:57.5 (obs); panel "Set Keyframe Handle Type" 17:58.5 (obs) | Both bike keys have vector handles = constant speed |
| 18:10-18:30 | Camera follows the bike | Ctrl+P | `Camera` selected, then `Heavy Bike` empty active (obs 18:21-18:28), Ctrl shown 18:28.5; "Object" (said 18:27) | Camera is a child of the bike empty; camera view stays locked on the bike in playback (obs, sheet labels 18:35-18:50) |
| 19:00-19:24 | Extend background mountains | Top Orthographic, box select, Shift+D, Y | Two columns of `Snow Mountain` tiles selected (3 large + a column of small ones) (obs 19:12.5). 1st copy "D: 64.25 m along global Y" last read 19:17; 2nd copy "D: 62.85 m along global Y" last read 19:22.5 (obs). Panel "Duplicate Objects" (obs 19:19.5) | Mountain strip is 3x as long along the travel axis. Random rotation/scale considered and skipped (said 19:10-19:32) |
| 19:50-20:33 | Front wheel: free the rim | Alt+P | Rim = `Circle.001` (obs 20:08-20:23). Menu "Clear Parent": Clear Parent / **Clear and Keep Transformation** / Clear Parent Inverse, cursor on the second (obs 20:28). `Circle.001` then shows at top level of the `Heavy Bike` collection (obs 20:33) | Rim detached from the bike empty |
| 20:36-20:45 | Front wheel: fix pivot | Object > Set Origin | Tyre + spokes object = `Cylinder.024` (obs 19:58, 20:36). Submenu: Geometry to Origin / **Origin to Geometry** / Origin to 3D Cursor / Origin to Center of Mass (Surface) / (Volume); cursor on Origin to Geometry (obs 20:42); panel "Set Origin" (obs 20:45) | Tyre object's origin sits at the wheel centre |
| 20:48-20:54 | Front wheel: rim follows tyre | Ctrl+P | `Circle.001` selected, then `Cylinder.024` active (obs 20:48, 20:51); menu "Set Parent To": **Object** (highlighted), Object (Keep Transform), Object (Without Inverse), Object (Keep Transform Without Inverse), Vertex, Vertex (Triangle) (obs 20:51) | Rim is a child of the tyre; tyre itself stays a child of the bike empty (inf: only the rim was unparented, and the wheel later travels with the bike) |
| 20:58-21:10 | Test | G, R X | Moving the tyre moves the rim (obs 20:58); R along global X spins it about its own centre (obs 21:10) | Pivot confirmed; test transforms cancelled (inf: wheel back in place at 21:14) |
| 21:14-21:40 | Rear wheel: same three steps | Alt+P, Set Origin, Ctrl+P | Rim = `Circle.005`, tyre + spokes = `Plane.002` (obs 21:16-21:36). Clear and Keep Transformation on `Circle.005` (obs 21:20); Set Origin on `Plane.002` (obs 21:28); `Circle.005` then `Plane.002`, Ctrl (obs 21:36) | Same hierarchy as the front |
| 21:44-21:52 | Key wheels at start | I | Frame 1; `Plane.002` keyed (label yellow 21:52), `Cylinder.024` keyed (label yellow 21:48) (obs) | Start keys, one object at a time |
| 21:56-22:12 | Pitfall | Proportional editing | Header: "Rotation: 0.00 (Smooth) Proportional size: 1.00" at 22:06 (obs); narrator turns proportional editing off (said 22:07) | Rotation restarted without proportional editing (obs 22:12 "Rotation: 0.00") |
| 22:14-22:30 | Front wheel end rotation | R, X, X at frame 180, then I | First "along global X", then "along local X" (obs 22:14-22:18). Last read "Rotation: 2070.95 along local X" at 22:28.5 (obs). Key at 180 appears 22:30.5 (obs) | `Cylinder.024` turns about 2071 deg over the shot |
| 22:32-22:47 | Rear wheel end rotation | R, X, X at frame 180, then I | Last read "Rotation: 2037.51 along local X" at 22:45.5 (obs). Key at 180 and yellow label at 22:47 (obs) | `Plane.002` turns about 2038 deg. "2,000 degrees maybe" (said 22:07-22:29) |
| 23:00-23:18 | Constant wheel spin | Timeline: A, V > Vector, per wheel | Menu with **Vector** highlighted for `Plane.002` at 23:08 and for `Cylinder.024` at 23:16 (obs) | Linear spin, matching the bike's linear travel |
| 23:46-23:58 | Rider: base pose key | Pose Mode, A, I | Mode menu > Pose Mode (obs 23:50); Back Orthographic; all bones selected (obs 23:54); key at frame 1 (obs 23:58) | Every bone keyed at frame 1 |
| 24:02-24:36 | Rider: neck sway | R (view axis) + I on `mixamorig:Neck` | Frame 50: last read "Rotation: 14.35" (24:09), key (24:14). Frame 101: last read "Rotation: -10.61" (24:22), key. Frame 150: last read "Rotation: -7.82" (24:27), key (24:30). Then frame-1 key Shift+D, "DeltaX: 179.00 (180.0000)" (obs 24:37) | Neck keys at 1, 50, 101, 150, 180; last = copy of first |
| 24:46-25:10 | Rider: extra head / neck motion | R + I | `mixamorig:Head` at frame 50: Back view last read "Rotation: -4.34" (24:51), a second rotate in Right Orthographic (value unk), key at 50 (obs 25:01). `mixamorig:Neck` at frame 150 in Right view: "Rotation: 3.53" (25:07), re-keyed (obs 25:10) | Small nod added. Narrator still calls it not good enough and moves to camera shake (said 25:20) |
| 26:05-26:13 | Open camera data | Properties > Object Data (camera) | Lens: Perspective, **Focal Length 50 mm**, Shift 0/0, **Clip Start 0.1 m, End 1000 m**; **Depth of Field unticked**, Focus Distance 10 m and F-Stop 2.8 greyed (obs 26:08, 26:13) | No DoF in this shot |
| 26:13-26:40 | Where the shake tool lives | Camera data > "Camera Shakify" panel; Preferences > Get Extensions | Empty list with + / - / up / down buttons and "Misc Utilities" (obs 26:13). Extension "Camera Shakify" listed under Installed (obs 26:22, 26:33) | Add-on already installed |
| 26:45-27:02 | Add a shake | "+" in Camera Shakify, Shake dropdown | New entry "Investigation 1.00"; presets: Investigation, The Closeup, The Wedding, Walk to the Store, HandyCam Run, Out Car Window, **Bike On Gravel (2D)**, Spaceship Shake (2D), The Zeek (2D) (obs 26:52, 26:57). After choosing: Shake "Bike On Grave...", Influence 1.00, Scale 1.00, Manual Timing off, Speed 1.00, Frame Offset 0 (obs 27:02). Outliner gains an excluded collection `CameraShakify.v2` and the Camera row gains a constraint icon (obs 26:52) | Shake active at full strength - far too strong (said 27:00) |
| 27:10-28:14 | Tune the shake by playback | Camera Shakify fields | Scale 1.00 -> **0.10** (obs 27:22). Influence 1.00 -> 0.50 (27:30) -> 0.01 (27:42) -> 0.05 (27:54) -> **0.02** (28:06, unchanged at 28:25 and 28:46). Speed 1.00, Manual Timing off, Frame Offset 0 untouched (obs) | Final: **Bike On Gravel (2D), Influence 0.02, Scale 0.10, Speed 1.00** |
| 28:23-28:30 | Look check | Left viewport to Rendered | Cycles preview of the camera view (obs, sheet label 28:20) | Lighting judged flat |
| 28:38-29:26 | Sun light | Shift+A > Light > Sun, G Z, direction handle, R, G X | Added at frame 51 in Back Orthographic ("Add Light" panel, obs 28:50). Defaults: Color white, Strength 1.000, Angle 0.526 deg, Max Bounces 1024, Cast Shadow on (obs 28:58). G Z "36.47 m along global Z" (obs 28:51). Direction changed by dragging the yellow handle (obs 28:53-29:05, no numbers). **Strength typed to 0.600** (obs 29:10-29:26). Top view: R last read "37.41" (29:19), G X "-60.74 m" (29:24) | Low, raking sun. Final rotation values unk |
| 29:30-30:11 | Remove white speckles on clothes and skin | Shader Editor (bottom editor swapped) | For `Topmat`, `Bottommat`, `Bodymat`: the link `Remy_*_Gloss` (Image Texture, Non-Color) Color -> Principled BSDF **Roughness** is pulled off; the socket then shows its own value **0.553** (obs 29:51, 29:58, 30:04). Other Principled values: Metallic 0.040, IOR 1.500, Alpha 1.000 (obs) | Speckles gone (said 30:03). "Because of roughness" (said 29:23) |
| 30:20-30:25 | Bottom editor back to Timeline | Editor-type menu | Menu open with Timeline under the cursor (obs, sheet label 30:15) | - |
| 30:38-31:46 | Key light on the rider | Shift+A > Light > Area, G / R in Back and Top views | Created in collection `character` (obs 30:50). Defaults Power 10 W, Shape Square, Size 1 m, Spread 180 deg, Cast Shadow on, Multiple Importance on (obs 30:50). **Power -> 20 W** (obs 31:12). Placement by eye; readouts: R -16.16 (30:48), local Z 0.63 m (30:52), local Z -0.28 m (31:18), R -8.19 (31:22), global Y +/-0.47 m (31:28-31:32) (obs). Ends above and to the camera side of the rider, slightly ahead, aimed down at him (obs 31:20 Back view, 31:29 Top view, 31:48 perspective) | Rider readable against the dusk HDRI |
| 31:50-32:00 | Light travels with bike | Ctrl+P | `Area` then `Heavy Bike` empty selected (obs 31:58); "Ctrl P and O" (said 31:41) | Area light is a child of the bike empty |
| 32:05-32:36 | Fill behind the seat | Shift+A > Light > Point | `Point.001` in collection `character`; defaults Power 10 W, Radius 0 m, Soft Falloff on (obs 32:16). **Radius 0.58 m** (obs 32:30), **Power 20 W** (obs 32:36). Position by eye in Top view, behind the rider (obs, sheet labels 32:20-32:35) | Rear of seat lit; before/after toggled with the eye icon (obs 32:36, said 32:26) |
| 32:41-32:46 | Fill travels with bike | Ctrl+P | `Point.001` then `Heavy Bike` empty selected (obs 32:46); "Set Parent To" menu (obs, sheet label 32:40) | Point light is a child of the bike empty |
| 32:52-33:16 | Warm the sun | Sun data > Color picker | HSV picker; final **Hex #FFBA45**, H 0.076, S 0.941, V 1.000 (obs 33:15-33:16). Strength 0.600, Angle 0.526 deg unchanged (obs 33:17) | Sunset-coloured sun |
| 33:25-34:15 | Optional: hide a seam between road tiles | Local view, G Z; Edit Mode + proportional editing | Object `Dirt Road (Photoscanned).006` (mesh `DirtRoad.006`) (obs 33:54-34:04). Object mode "D: 0.03062 m along global Z" last read 34:01. Edit mode, seam vertices selected, "Proportional Size (Smooth): 1 m ... D: 0.02764 m along global Z" last read 34:12 (obs) | One seam reduced; narrator says the seams can be ignored because the bike is fast (said 33:25) |
| 34:40-34:55 | Reference viewing | Browser | Reference short: wide on rider, push in to the leg, back out (obs, sheet labels 34:35-34:50; said 34:39-35:00) | Defines the camera move |
| 35:00-35:22 | Camera start key | Camera selected, I at frame 1 | Camera data `Camera.001`, Focal Length 50 mm, DoF unticked (obs 35:21); key at frame 1 (obs 35:22) | Wide framing keyed |
| 35:22-35:54 | Camera push-in pose | Frame 50; G Z Z, G Z, R Z, R X X; I | Frame typed to 50 (obs 35:22-35:26). Readouts (last reads): local Z -2.368 m (35:31), global Z -0.3057 m (35:35), R global Z -0.78 (35:39), local Z -0.6875 m (35:42), global Z -0.3057 m (35:45, may be the same or a second move - unk), R local X 7.58 deg (35:51). Key at 50 (obs 35:54-35:56). Focal length stays 50 mm (obs) | Close-up of knee, shin and shoe (obs left viewport 35:42-35:54). It is a dolly, not a zoom |
| 36:00-37:22 | Build and retime the move | Timeline: Shift+D, G on keys | Copy of frame-1 key dragged right ("DeltaX: 119.00 (120.0000)" at 36:00) and left at 100 (obs 36:03). Close-up key 50 -> 30 (obs 36:12). Close-up key Shift+D +30 (obs 36:15), later at 80 (obs 36:42). By 36:42 keys 1, 30, 80, 120. Then 80/120 moved to 110/150 (obs 37:12) and to 120/160 ("DeltaX: 10.00", obs 37:16, 37:22) | Wide 1 -> close 30, hold to 120, wide 160. Reason: hold was only about 1.6 s, too short for the frostbite effect (said 36:48-37:31) |
| 36:25 | Pitfall | Viewport shading | Left viewport in Wireframe by mistake (obs, sheet label 36:20; said 36:26) | Switched back |
| 37:48-38:03 | Add a small pre-move | Timeline Shift+D of frame-1 key to frame 10; G Y, R Z; I | Copy at 10 (obs 37:54-37:58). "D: -0.03821 m along global Y" (37:59), "Rotation: -1.12 along global Z" (38:01) (obs, last reads); key (obs 38:03) | Slight drift / pan before the push-in |
| 38:10-38:29 | Slow the opening | Timeline G on keys | 10 -> 15 (obs 38:13). Box select of the later keys, moved +5 (obs 38:21-38:27: keys 1, 20, 35, 125, 165). Hold pair moved +5 again ("DeltaX: 4.00" in progress 38:28) | **Final camera keys: 1, 20, 40, 130, 165** (obs 38:29 to 38:44, and 1 / 20 / 40 again at 39:04) |
| 38:55-39:20 | Render preview + render region | Left viewport Rendered; Ctrl+B | Overlay "Ctrl + B" and a dashed box dragged around the camera frame (obs 39:16, 39:19) | Only the framed area renders in the preview (said 39:02-39:19) |
| 39:40-40:10 | Tyre sinks into road | Road tiles selected, G Z | All road tiles selected in Right Orthographic (obs, sheet labels 39:55-40:00; "select all the roads" said 39:50). "D: -0.06845 m along global Z" at 40:02 (obs, in progress); a second tiny move "-0.001488 m" at 40:10 (obs, in progress) | Road lowered about 7 cm; final value unk |
| 40:15-40:28 | Wrap | - | Playback of the finished move (obs, sheet labels 40:10-40:25) | Next: frostbite material (outside my range) |

## 3. Per-technique notes

### 3.1 Scene hierarchy at the end of the range (obs unless noted)

```
Heavy Bike (EMPTY, Plain Axes, size 1 m)          <- location keyed, frames 1 and 180
 |- bike body meshes                               (parented before my range)
 |- Cylinder.024   front tyre + spokes             <- rotation keyed 1 / 180, origin to geometry
 |    '- Circle.001   front rim
 |- Plane.002      rear tyre + spokes              <- rotation keyed 1 / 180, origin to geometry
 |    '- Circle.005   rear rim
 |- Armature (Mixamo "Remy")                       <- pose keys on bones
 |- Camera (data Camera.001, 50 mm)                <- loc/rot keyed + Camera Shakify
 |- Area   (20 W, 1 m square)
 '- Point.001 (20 W, radius 0.58 m)
Sun (strength 0.6, #FFBA45)                        not parented
```
That the two tyre objects remain children of the empty is inferred (only the rims were unparented; the wheels travel with the bike in every later frame).

### 3.2 Keyframe timing (30 fps said; End = 180 observed)

| Object | Frames | Value | Handles |
|---|---|---|---|
| `Heavy Bike` empty, location | 1, 180 | +108.1 m along global Y (last read) | Vector (obs) |
| `Cylinder.024` front wheel, rotation | 1, 180 | +2070.95 deg local X (last read) | Vector (obs) |
| `Plane.002` rear wheel, rotation | 1, 180 | +2037.51 deg local X (last read) | Vector (obs) |
| All pose bones | 1 | posed riding pose | default |
| `mixamorig:Neck` | 1, 50, 101, 150, 180 | view-axis rotations of +14.35, -10.61, -7.82 deg applied at 50, 101, 150 (Back view), +3.53 deg at 150 (Right view); 180 = copy of 1 | default |
| `mixamorig:Head` | 1, 50 | -4.34 deg (Back view) plus one unread rotation (Right view) | default |
| `Camera` | 1, 20, 40, 130, 165 | 1 = wide; 20 = wide nudged (-0.038 m Y, -1.12 deg Z); 40 = 130 = close-up on the leg; 165 = copy of 1 | default (no handle change seen) |

Notes:
- The neck rotations are relative to the pose present at that frame when the artist pressed R. With no later key yet, the pose at 101 was the frame-50 pose, and the pose at 150 was the frame-101 pose (inf from hold-after-last-key behaviour). So the net side tilt is roughly +14 deg at 50, +4 deg at 101, -4 deg at 150, 0 at 180 (inf, arithmetic on last-read values).
- After frame 1 only the selected bone is keyed; the frame-180 duplicate was made with only the neck's keys shown, so it copies the neck key only (inf from the Timeline showing 4 keys for the selected bone at 24:30).
- The two bike keys and the two wheel keys are both linear, so wheel spin stays proportional to travel.
- Camera hold 40 -> 130 = 90 frames = 3.0 s at 30 fps. The narrator says "almost 4 seconds" at an intermediate state (30 -> 120, also 90 frames). 3.0 s is the arithmetic; "4 s" is said only.
- Bike speed from the numbers read: 108.1 m / (179 frames / 30 fps) = about 18 m/s (inf).

### 3.3 Camera shake = Camera Shakify add-on (not F-curve noise)

- No Noise modifier, no scale / strength / phase values, no Graph Editor. The shake is a preset from the Camera Shakify extension (obs 26:13 to 28:14).
- Panel location: Properties > camera Object Data tab, below Depth of Field (obs 26:13).
- Steps: "+" adds an entry (default preset "Investigation") -> Shake dropdown -> "Bike On Gravel (2D)" -> Scale 0.10 -> Influence 0.02.
- Final panel state (obs 28:06 to 28:46): Shake Bike On Gravel (2D); Influence 0.02; Scale 0.10; Manual Timing off; Speed 1.00; Frame Offset 0.
- Side effects seen: an excluded collection `CameraShakify.v2` appears at the bottom of the Outliner and the camera gets a constraint icon (obs 26:52 onward). What is inside that collection was not shown (unk).
- The shake was added while the camera was already parented to the bike and before any camera keys existed; the later camera keys work with it (obs: both present at 38:40).

### 3.4 Camera settings

- Lens Perspective, focal length 50 mm, never animated (obs 26:08, 35:21, 36:00).
- Clip 0.1 m to 1000 m (obs 26:08).
- Depth of Field checkbox off for the whole range; Focus Distance 10 m and F-Stop 2.8 are the greyed defaults (obs 26:08, 35:21). There is no DoF in this shot.
- The "zoom" in the reference is reproduced by moving the camera along its own Z (about 3.06 m in two moves, last reads), lowering it about 0.31 m and tilting about 7.6 deg on local X (obs 35:29 to 35:51).
- Camera is parented to the bike empty, so all camera keys are in the bike's space; the camera keeps pace with the bike automatically.

### 3.5 Lights (final state, obs)

| Light | Type | Power / strength | Size | Colour | Parent | Other |
|---|---|---|---|---|---|---|
| `Sun` | Sun | Strength 0.600 | Angle 0.526 deg (default) | #FFBA45 | none | Max bounces 1024, shadow on; direction set by hand, final angles unk |
| `Area` | Area, Square | 20 W | 1 m | white | `Heavy Bike` empty | Spread 180 deg; camera-side, above and slightly ahead of the rider |
| `Point.001` | Point | 20 W | Radius 0.58 m | white | `Heavy Bike` empty | Soft Falloff on; behind the seat |

World lighting: world datablock named "Aerial Canadian Mountain  Sunset.001" (obs 15:12 and 15:20 in the Shader Editor header, just before my range); it was not changed inside my range.

### 3.6 Material change (three materials)

Before: `Remy_<part>_Gloss` (Image Texture, Linear, Flat, Repeat, Single Image, Color Space Non-Color) Color -> Principled BSDF Roughness.
After: link removed; Roughness = 0.553 (the socket's stored value). Applied to `Topmat` (29:49 -> 29:51), `Bottommat` (29:56 -> 29:58), `Bodymat` (30:02 -> 30:04).
Left in place (obs): a link into Base Color, `Remy_<part>_Specular` Color feeding a socket inside the collapsed Specular group, a link into Normal. Exact target sockets of those were not expanded (unk).

## 4. bpy sketches

All for Blender 4.3. Object names are the ones read on screen.

### 4.1 Shot length, parenting, bike travel with constant speed - confidence high

```python
import bpy
from math import radians
scn = bpy.context.scene
scn.frame_start, scn.frame_end = 1, 180          # fps 30 was set earlier / said

bike = bpy.data.objects["Heavy Bike"]            # the empty
def parent_keep(child, parent):                  # same result as Ctrl+P > Object
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()

for name in ("Armature", "Camera"):
    parent_keep(bpy.data.objects[name], bike)

bike.keyframe_insert("location", frame=1)
bike.location.y += 108.1                         # last value read at 17:10.5
bike.keyframe_insert("location", frame=180)

def vector_handles(ob):                          # V > Vector on all keys
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.handle_left_type = kp.handle_right_type = 'VECTOR'
        fc.update()
vector_handles(bike)
```
`action.fcurves` is valid in 4.3; from 4.4 actions are slotted and the access path changes. Setting `kp.interpolation = 'LINEAR'` gives the same motion for two keys.

### 4.2 Wheels - confidence high for the calls, medium for sign of rotation

```python
def setup_wheel(tyre_name, rim_name, degrees):
    tyre, rim = bpy.data.objects[tyre_name], bpy.data.objects[rim_name]
    # Alt+P > Clear and Keep Transformation on the rim
    mw = rim.matrix_world.copy(); rim.parent = None; rim.matrix_world = mw
    # Object > Set Origin > Origin to Geometry on the tyre
    with bpy.context.temp_override(active_object=tyre, object=tyre,
                                   selected_objects=[tyre], selected_editable_objects=[tyre]):
        bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='MEDIAN')
    bpy.context.view_layer.update()
    # Ctrl+P > Object: rim under tyre
    rim.parent = tyre
    rim.matrix_parent_inverse = tyre.matrix_world.inverted()
    # two rotation keys, linear
    tyre.rotation_mode = 'XYZ'
    tyre.keyframe_insert("rotation_euler", frame=1)
    tyre.rotation_euler.x += radians(degrees)
    tyre.keyframe_insert("rotation_euler", frame=180)
    vector_handles(tyre)

setup_wheel("Cylinder.024", "Circle.001", 2070.95)   # front
setup_wheel("Plane.002",    "Circle.005", 2037.51)   # rear
```
The artist rotated "along local X" interactively; adding to `rotation_euler.x` equals that only if the wheel's other Euler angles are zero. Whether +X is the forward-rolling direction for this asset was not checked on screen.

### 4.3 Rider sway - confidence medium (axis mapping is the weak part)

```python
arm = bpy.data.objects["Armature"]
for pb in arm.pose.bones:                         # A, I at frame 1
    pb.keyframe_insert("rotation_quaternion", frame=1)   # use rotation_euler if the bones are Euler
neck = arm.pose.bones["mixamorig:Neck"]
# The artist rotated about the view axis in Back / Right orthographic views.
# Which bone-local axis that is must be found on the rig; apply small side tilts:
# net about +14 deg @50, +4 deg @101, -4 deg @150, back to the frame-1 pose @180.
```
The mapping from "view axis in Back Orthographic" to a bone-local axis was not shown; test on the rig.

### 4.4 Camera Shakify - confidence low to medium on names (from memory of the add-on, not seen on screen)

```python
cam = bpy.data.objects["Camera"]
bpy.context.view_layer.objects.active = cam
# discover the real operator / property names first:
print([o for o in dir(bpy.ops.object) if "shake" in o])
print([p for p in dir(cam) if "shake" in p])

bpy.ops.object.camera_shake_add()                 # the "+" button (name to confirm)
sh = cam.camera_shakes[-1]                        # collection name to confirm
sh.shake_type = 'BIKE_ON_GRAVEL_2D'               # enum id to confirm; UI label "Bike On Gravel (2D)"
sh.influence = 0.02
sh.scale = 0.10
sh.speed = 1.0                                    # default, untouched
```
Seen on screen: only the UI labels and values. The extension must be installed and enabled first (Preferences > Get Extensions > "Camera Shakify"); headless install: `bpy.ops.extensions.package_install(repo_index=0, pkg_id="camera_shakify")` - package id not seen, confidence low.

### 4.5 Lights - confidence high

```python
def add_light(name, kind, coll):
    ld = bpy.data.lights.new(name, kind); ob = bpy.data.objects.new(name, ld)
    coll.objects.link(ob); return ob
coll = bpy.data.collections["character"]

sun = add_light("Sun", 'SUN', coll)
sun.data.energy = 0.6
sun.data.color = (1.0, 0.491, 0.060)              # #FFBA45 converted sRGB -> linear (my conversion)
# rotation: low sun raking across the rider; exact angles not readable

area = add_light("Area", 'AREA', coll)
area.data.shape, area.data.size, area.data.energy = 'SQUARE', 1.0, 20.0
pt = add_light("Point.001", 'POINT', coll)
pt.data.energy, pt.data.shadow_soft_size = 20.0, 0.58
for ob in (area, pt):                             # place first, then parent
    parent_keep(ob, bike)
```
`light.color` takes linear values; the hex shown in the picker is sRGB (gamma-corrected), hence the conversion.

### 4.6 Roughness unplug - confidence high

```python
for mname in ("Topmat", "Bottommat", "Bodymat"):
    nt = bpy.data.materials[mname].node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for link in list(bsdf.inputs["Roughness"].links):
        nt.links.remove(link)
    bsdf.inputs["Roughness"].default_value = 0.553   # value shown after unplugging
```

### 4.7 Camera move - confidence high for structure, medium for the pose numbers

```python
cam = bpy.data.objects["Camera"]
from mathutils import Vector, Matrix
def key(f):
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

wide_loc, wide_rot = cam.location.copy(), cam.rotation_euler.copy()
key(1)
# frame 20: small nudge (read: -0.038 m global Y, -1.12 deg global Z)
# frame 40: close-up - dolly about 3.06 m along the camera's own -Z, about 0.31 m down, tilt 7.58 deg on local X
cam.location += cam.matrix_world.to_3x3() @ Vector((0, 0, -3.06)) @ Matrix.Identity(3)  # see note
key(40); key(130)                                  # identical keys = hold
cam.location, cam.rotation_euler = wide_loc, wide_rot
key(165)
```
Note: the camera is parented, so convert world-space offsets into the parent's space before adding them to `cam.location`; the line above is a sketch, not tested. In practice, frame the leg by eye (as the artist did) and key. Focal length stays 50 mm; DoF stays off.

### 4.8 Render region - confidence high

```python
r = bpy.context.scene.render
r.use_border = True            # Ctrl+B drawn in camera view
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.0, 1.0, 0.0, 1.0
```

## 5. Pitfalls the artist hits or warns about

- 17:23-17:44 - default key interpolation eases in and out, so the bike starts and stops slowly. Fix: select keys, V > Vector (17:57).
- 18:06 - camera does not follow the bike until it is parented to the empty (18:27).
- 19:53-20:17 - the wheel is two objects (rim and tyre + spokes) and both hang off the bike empty; rotating one leaves the other behind. Fix: rim under tyre (20:51).
- 20:38, 21:21 - the tyre's origin is not at the wheel centre; without Origin to Geometry it orbits instead of spinning (said 20:59).
- 22:06 - proportional editing was left on when rotating the wheel ("(Smooth) Proportional size: 1.00"); turned off and redone (22:12).
- 22:14-22:18 - first R X gives global X; he presses X again for local X.
- 25:20-25:42 - hand-keyed body motion still looks robotic; he stops adding bone keys and uses camera shake to sell road roughness.
- 27:00-28:10 - the shake preset at defaults is far too strong; needed Scale 0.10 and Influence 0.02, found by five playback trials.
- 29:23 - white dots on shirt, shorts and skin in Cycles, blamed on the gloss map in Roughness; fixed by unplugging it.
- 33:11 - playing the animation in Rendered view is too slow to judge (said).
- 33:25 - visible seams between road tiles; ignored because of speed, with an optional vertex fix (34:00-34:12).
- 36:25 (sheet label 36:20) - left viewport accidentally in Wireframe.
- 36:48-37:31 - the leg close-up was held only 1.5-1.6 s; too short for the coming frostbite effect, so the keys were spread.
- 38:05-38:20 - the added pre-move at frame 10 was too fast; moved to 15, then 20.
- 39:02-39:19 - parts outside the camera frame render and distract; Ctrl+B render region.
- 39:39 - the tyre is sunk into the road; the road tiles are lowered rather than raising the bike.

## 6. Open questions

- Final confirmed transform values are "last read" header values; a re-look at half-second steps around 17:10-17:11 (bike), 22:28-22:29 and 22:45-22:46 (wheels), 35:31, 35:42, 35:51 (camera) could tighten them. The road-lowering value after 40:02 was not captured.
- Sun final rotation: never shown numerically (direction handle drag 28:53-29:05, R in Top view 29:15-29:19). The Object properties tab was not opened.
- Area and point light final positions: by eye only; see 31:20 (Back view), 31:29 (Top view), and sheet labels 32:20-32:35 (Top view; true time about 5 s later).
- Scene fps and output resolution were not shown in my range (only the "fps: 30" playback overlay and the narration).
- Whether pressing I keyed location only or location + rotation + scale: no menu appeared and no channel list was shown.
- Contents of the `CameraShakify.v2` collection and the constraint type on the camera: not expanded on screen.
- The Camera row already carried one extra icon before the shake was added (15:36); what it is was not shown.
- Which sockets `Remy_*_Specular` and the Normal link feed (Specular group collapsed) - 29:44 to 30:11.
- Second Head rotation at about 24:56 (Right view): value not captured.
- Wheel rotation direction versus travel direction was not verified from the frames.
- Tooling caveat: my first strip crops were written through a temp file name in `grabs/` that another analyst's helper also used. Every value that mattered was cross-checked against a contact sheet or a `grab.py` sequence (bike 108.2 m at 17:10, shake 0.02 at 28:46, sun 0.600 at 33:44, area 20 W at 31:48), and no mismatch was found.

## 7. Analyst notes (my own, not from the video)

- The wheel rotation is by eye. For a wheel of radius r the matching rotation is distance / r radians; for 108 m that is tens of full turns for any plausible motorcycle wheel, several times more than the roughly 5.7 turns keyed. It reads fine at this framing, but a driver (`rotation = bike.location.y / r`) would be exact and would survive retiming.
- Vector handles on a two-key curve are the same as Linear interpolation; Linear is simpler to script.
- Camera Shakify, as I remember it, plays back recorded real camera motion through constraints rather than procedural noise, which fits the constraint icon and helper collection seen. Treat this as memory, not observation.
- Ctrl+B in camera view sets the scene render border, which also limits final renders. Here it matches the full camera frame, so it changes nothing in the output, only what the viewport draws.
- Parenting the camera rigidly to the bike means the background supplies all sense of speed; the shake (Influence 0.02, Scale 0.10) is what stops the rider from looking glued to the frame.
- If the helper lights are created at an arbitrary frame (the artist was on frames 51-54), parent with the inverse matrix as in 4.1 so they do not jump.
