# T2_P2a — hospital scene, set build to chainsaw Child Of

## 1. Header

| Item | Value | Grade |
|---|---|---|
| Video id | hwX0LU8ZM2U | given |
| Part | 2 of 8 ("man freezes legs", scene 2: hospital, patient, doctor, chainsaw) | given |
| Range analysed | 0:00:00 – 0:27:15 | given |
| Blender version | **4.3.2**. Title bar reads `* (Unsaved) - Blender 4.3.2`, status bar reads `4.3.2` | observed 0:01, and on every full frame opened up to 26:31 |
| File state | New, never saved in this range: title still `* (Unsaved)` at 26:31. Status bar at 0:01 says `Deleted 3 object(s)` and the Outliner holds one empty `Collection` | observed 0:01, 26:31 |
| Render engine | Cycles, Feature Set Supported, Device CPU then GPU Compute | observed 5:29, 5:36 |
| Add-ons seen | Asset bar in the 3D viewport header with search box, thumbnails, "Found N results", and a `Download` operator panel. The Append dialog's remembered path contains `…erkit…8899ff9b.blend\Collection\`. This is BlenderKit | inferred from the UI and the path fragment at 12:57; the word "BlenderKit" is never fully readable |
| | On-screen key and mouse display, switched on about 4:02 (narrator says he forgot it until then) | observed 4:09 onward, said 4:00 |
| | A generated Rigify rig ships inside the patient file (`Kevin_Rigify`, `Kevin_metarig`, `WGTS_Kevin_rig`). Whether the Rigify add-on is enabled is unknown | observed 13:43 |
| Asset sources | Sketchfab "Operating table" by Sousinho, URL ends `operating-table-0c7963de8d344ac6aecfcf87ff165845` | observed 1:30 |
| | Sketchfab "Chainsaw - RE4R (Fan Made)", URL `sketchfab.com/3d-models/chainsaw-re4r-fan-made-166cbee12648417eab086e86a96e961f`. Author name not read | observed 20:57 |
| | Mixamo character **Chad** with animation **Breathing Idle** | observed 18:28 |
| | Asset-bar HDRI "Old Village Building Housetop" by Free poly (search "village") | observed 3:18 |
| | Asset-bar material "Light Floor Tiling" by Share Textures (search "floor") | observed as the hovered item at 4:52; that it is the one applied is inferred from the tiles appearing right after |
| | Asset-bar models: "Wooden Cupboard" by DA Design Art (mesh data `Cupboard 03`), `BedSideCabinet 2Draw`, `LOGIQ Ultrasound Machine` | observed 6:58, 7:12, 8:22, 8:52 |
| | Patient `kevin.blend`: mesh `CC_Base_Body`, narrator says it is from Reallusion and that he will share it | observed 13:07, 13:24; said 11:52 |
| | Local asset folder `E:\How to create Zack D films\` with subfolders `blender`, `chain saw`, `kevin`, `Mixamo`, `operation table`, `render sequence` | observed 18:57, and sheet label 13:00 |

Timing note: every time below is a true video time from `grab.py` unless it is marked "sheet label". Contact-sheet tile labels run 5 s early (a tile labelled T shows the frame at T+5 s), so add 5 s to anything marked "sheet label". "said" times are caption times.

How the new shot is started (the lead's first question): a **brand-new default file**, default objects deleted, nothing linked or appended from part 1. The camera is a new object, resolution and frame rate are typed in again by hand, and the engine is switched to Cycles again. Every external asset comes in by **Append** (button reads "Append", `Localize All` ticked), by **FBX import** (Mixamo), or by drag-and-drop from the asset bar. No Link dialog appears anywhere in the range.

## 2. Timestamped table

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 0:05–0:40 | Shows the reference short and states the goal: bed, patient, doctor, doctor cuts the legs, about 3–4 s | Browser | Reference is `youtube.com/shorts/NtrUJIBHKyk`, "Man Freezes Legs For Insurance Fraud", @zackdfilms (observed 0:36). In the reference the doctor uses a hand saw | — |
| 0:01–0:44 | Start file | 3D viewport | Blender 4.3.2, unsaved, `Deleted 3 object(s)`, Outliner has only `Collection`, frame range 1–250 (observed 0:01, 0:44) | Empty default scene |
| 0:47–0:52 | Add floor plane and scale it | Add > Mesh > Plane (operator panel "Add Plane", sheet label 0:45), then scale | `Plane`, Location 0,0,0, Scale 3.013 (observed 0:52) | Floor |
| ~1:02 | Split the 3D viewport into two (left becomes the camera/render view) | Area split | Two viewports side by side (observed 1:36). Said 0:55 | Working layout: left view, centre view, timeline under centre, Properties right |
| 1:13–1:35 | Shows the Sketchfab operating table, says links and a Drive folder will be shared | Browser | Title "Operating table", author Sousinho (observed 1:30) | — |
| 1:37–1:39 | **Cut.** Table arrives in the file | Not shown | Before (1:37.5): Outliner has `Plane` only. After (1:39): a child collection `Collection.001` holding an Empty-rooted object, selected (observed). Narrator: "import that collection" (said 1:30). A file `operation table.bl…` exists in the `operation table` folder (observed 13:02) | Table appended. Method = File > Append > Collection is inferred, not seen |
| 1:42–1:48 | Rename the collection | Outliner | `Collection.001` becomes `operation bed` (observed 1:48). It stays the active collection from here on | Later objects land in `operation bed` |
| 1:48–2:03 | Enlarge the floor, move it | S, G | Scale 4.240 (1:48), then 9.967 (2:03); Location X 6.0525 m (observed 2:14) | Floor about 20 m square (inferred: default 2 m plane × 9.967) |
| 2:05–2:15 | Raise a wall from a floor edge | Edit Mode, edge selected, Extrude along Z | Header readout `D: 11.09 m (11.09 m) along global Z` while still dragging (observed 2:14). Final height not read. Operator panel "Extrude Region and Move" (sheet label 2:10) | First wall |
| 2:25–2:40 | Add camera | Add menu > Camera | Operator panel "Add Camera"; header reads `(1) operation bed | Camera` (observed 2:40–2:58) | Camera in `operation bed` |
| 2:30–2:58 | Output format | Properties > Output > Format | Resolution X 1080 px, Y 1920 px, 100 %, Aspect 1.000/1.000. Frame Rate list opened at 24 fps (2:42), set to **30 fps** (2:58). Frame Start 1, End 250, Step 1. Output path `/tmp\` (observed 2:42, 2:58) | Vertical 1080×1920 at 30 fps |
| 2:48–2:58 | Left viewport to camera view, frame the bed | Left 3D viewport | `Camera Perspective`, lock icon shown in the navigation column (observed 2:58) | Camera framed through the view. Lock Camera to View is inferred from the icon |
| 3:10 | Left viewport to Rendered shading | Viewport shading | Scene renders almost black (observed 3:10). Engine at this moment not shown | Shows there is no light |
| 3:16–3:48 | Try an HDRI for light | Asset bar, HDR type, search `village` | Hover card "Old Village Building Housetop", by Free poly, ★6 (observed 3:18). `Download` panel (3:48). Later the World is named `Old Village Building Housetop.001` (5:43) | World lit by HDRI |
| 3:35–3:50 | Clean the left view | Overlays and gizmo toggles | Said 3:30; the left view shows no overlays at 3:48 (observed) | — |
| ~3:55–4:02 | Render only part of the view | Render Region | `Render Region` ticked in Output > Format; corner brackets around the left view (observed 4:02). Narrator says a "B" shortcut (said 3:55); Ctrl+B is inferred | Faster preview. Still ticked at 5:23 |
| 4:02–4:09 | Turns on the key display | — | `N` shown at 4:09 | Shortcuts visible from here |
| 4:12–4:28 | Split the wall off the floor | Edit Mode, face select (`Tab`, `3` shown at 4:17), wall face selected, search popup > Separate > Selection | Popup with "Separate" entries (sheet label 4:15, tile-level read; true time about 4:20); narrator says "separate by selection" (said 4:17). Outliner then has `Plane` and `Plane.001` (observed 4:28) | Wall is its own object `Plane.001` |
| 4:30–4:56 | Floor material | Asset bar, material type, search `floor` | "Found 5258 results"; hover card "Light Floor Tiling", by Share Textures, ★9 (observed 4:52). `Download` panel at 4:56 with `Plane` selected | Tiled floor visible in the left render at 5:08 |
| 5:03–5:23 | Wall material | Bottom area switched to Shader Editor; new material on `Plane.001` | `Material.003` at 5:08 → renamed `wall` (5:23). Principled BSDF: Base Color hex `#86BEE7FF`, HSV 0.584 / 0.703 / 0.800, Alpha 1.000; Metallic 0.000, Roughness 0.500, IOR 1.500 (observed 5:23) | Light blue wall. Colour picked by eye after looking at the reference (said 5:05) |
| 5:23–5:36 | Render engine | Properties > Render | Render Engine Cycles, Feature Set Supported, Device CPU (5:29) → GPU Compute (5:36). Viewport: Noise Threshold ✓ 0.1000, Max Samples 1024, Min 0, Denoise ☐. Render: Noise Threshold ✓ 0.0100, Max Samples 4096, Min 0, Time Limit 0 s, Denoise ✓ (observed 5:29, 5:36) | Cycles preview. Sampling values were not edited on screen |
| 5:43–5:47 | Reject the HDRI | Shader Editor, World | Before (5:43.5): a link from an off-screen node enters Background > Color, Strength 1.000. At 5:45 the link end is being dragged off. After (5:46.7): Color socket unlinked, shows a dark swatch, Strength still 1.000 (observed) | World no longer lights the room; left render goes black (5:48) |
| 5:50–5:55 | Try a Sun, reject it | Add > Light > Sun | "Add Light" panel, object `Sun`, moved `D: 4.065 m along global Z` mid-drag (observed 5:53). Narrator: "this sun is not good" (said 5:58). Removed: later sun is object `Sun` with data `Sun.001` (observed 9:18), so an orphan `Sun` light datablock already existed (inferred) | — |
| 5:58–6:23 | Point light | Add > Light > Point; G moves; Properties > Light data | At 6:13: Power **50 W**, Radius 0 m. At 6:23 and still at 9:08: Power **100 W**, Radius **1.63 m**, Color white, Soft Falloff ✓, Max Bounces 1024, Cast Shadow ✓, Multiple Importance ✓, Shadow Caustics ☐ (observed). Location not read | Soft key light over the bed |
| 6:42–7:15 | Cupboard | Asset bar, model type, search `cupboard` | "Found 1470 results"; card "Wooden Cupboard", by DA Design Art, ★8 (6:58). Object `Wooden Cupboard`, mesh `Cupboard 03`. Moved in Top Ortho `Dx -4.387 m, Dy -2.578 m` mid-drag (7:12). Narrator: rotate Z 180 (said 7:13) | Cupboard against the wall behind the bed |
| 7:50–8:22 | Bedside cabinet | Asset bar, search `hospital` | Object `BedSideCabinet 2Draw`, an Empty (Plain Axes, Size 0.3 m) (observed 8:22). Narrator: Z 90, scale up (said 8:20) | Cabinet |
| 8:25–8:55 | Ultrasound machine | Asset bar, same search | Object `LOGIQ Ultrasound Machine`, an Empty (Plain Axes, Size 1 m). Moved, then "Resize" panel (observed 8:52). Narrator: rotate −90, scale up (said 8:45) | Machine beside the cabinet |
| 9:05–9:33 | Second light: Sun | Shift+A (shown 9:08) > Light > Sun | Object `Sun`, data `Sun.001`. Strength 1.000 (9:18) → **0.500** (9:26). Angle 0.526°, Color white, Max Bounces 1024, Cast Shadow ✓ (observed). Rotated with R in Back Ortho (9:33); rotation values not read | Fill and direction light |
| 9:38–9:53 | Second wall | `Plane.001`, Edit Mode, edge, E then X (keys `Tab E X` shown) | `D: 2.56 m along global X` mid-drag (observed 9:43). "Extrude Region and Move" panel (9:53) | Corner room: floor plus two walls, no ceiling (observed 9:53) |
| 10:05–10:10 | Bottom area back to Timeline | Editor type | Shader Editor at 10:08, Timeline at 10:13 (observed) | — |
| 10:03–10:48 | Final camera placement | G and R in Right and Top Ortho, then camera view with the lock icon | Camera data `Camera.001`: Perspective, Focal Length 50 mm, Shift 0/0, Clip 0.1 m – 1000 m, Depth of Field ☐ (observed 10:03, 10:37) | Bed top in the lower half, cupboard and machine behind |
| 10:50–10:56 | Lock the angle with a keyframe | I over the viewport (said 10:44) | Frame 1. Location X 2.2934 m, Y 2.6894 m, Z 2.354 m. Rotation X 69.927°, Y 0.000001°, Z 153.21° (XYZ Euler). Scale 1.000. All nine fields are yellow with key diamonds; one diamond at frame 1 in the Timeline (observed 10:56) | Camera pose stored on frame 1 |
| 11:10–12:35 | Explains the character problem; browses Mixamo | Browser | Part-1 character has no legs or feet under clothes, so a new one is needed (said 11:10–11:50). Mixamo character grid (sheet labels 11:15–12:20) | Decision: custom patient, Mixamo doctor |
| 12:38–12:52 | Clear the view and make a collection for the patient | Outliner | Main `Collection` row loses its eye (hidden in viewport), viewport empty. New `Collection 2` (12:44) renamed `patient`; header `(1) patient | Camera` (observed 12:52) | `patient` is the active collection |
| 12:55–13:10 | Append the patient | File > Append | Path `E:\How to create Zack D films\` → `kevin` → `kevin.blend` → `Collection` → item `Collection` (siblings `RigidBodyWorld`, `WGTS_Kevin_rig`). Options: Select ✓, Active Collection ✓, Instance Collections ☐, Instance Object Data ✓, Fake User ☐, Localize All ✓. Button "Append" (observed 12:57–13:07, 22:02) | `patient > Collection.001` |
| 13:13–13:50 | Inspect and tidy the rig | Outliner | `Collection.001` holds `WGTS_Kevin_rig` (220 objects, excluded from view), armatures `Kevin`, `Kevin_metarig`, `Kevin_Rigify`. Mesh `CC_Base_Body` scale 0.010 (13:24). `Kevin` and `Kevin_metarig` then show closed eyes (observed 13:50). Narrator: has full rig, controllers and shape keys (said 13:10) | Only `Kevin_Rigify` left visible |
| 13:50–14:27 | Lay the patient on the table | Object Mode on `Kevin_Rigify`: G Z, R X −90, R Z 90, S | Start: Loc 0, Rot 0, Scale 1 (13:50). Readout `Rotation: [-9|] … along global X` while typing (14:03). End: Location X **1.2551 m**, Y 0 m, Z **1.3043 m**; Rotation X **−90°**, Y 0°, Z **90°**; Scale **1.271** (observed 14:27) | Patient lying on the table top, feet toward camera |
| 14:30–14:42 | Remove trousers and shoes to show the legs | Select mesh, Delete (key shown) | `Deleted 1 object(s)` twice; left render shows sneakers on bare legs at 14:35, bare feet at 14:42 (observed). Object names not read | Bare legs and feet |
| 14:53–17:02 | Pose the patient | Pose Mode on `Kevin_Rigify` | Active bone in header over time: `head` (14:58), `foot_ik.L` with `Dx -0.01669 m, Dz -0.04054 m` mid-drag (15:22), `foot_ik.R` (15:32), `hand_ik.R` moved in Top Ortho `Dx 0.6535 m, Dy 0.5271 m` mid-drag (15:42), `hand_ik.L` (16:32–17:02) (observed). Final bone values not read. Narrator: only fix what the camera sees, no face work (said 14:55, 16:45) | Feet together, arms down by the sides |
| 15:55–16:02 | Get set pieces out of the way | Object Mode | `Wooden Cupboard` selected then gone (15:54–15:56); the back wall then gone (16:02). Left rendered view has no cupboard and no blue wall on every later sheet (sheet labels 16:00 to 27:10). Said 15:50: "hide it for now" | Cupboard and wall hidden. They are still hidden at 27:15 |
| 17:06–17:09 | Store the patient pose | Pose Mode: A, then I (both shown) | Frame 1; a diamond appears at frame 1 in the Timeline (observed 17:09). Channels keyed not shown | Pose keyed on frame 1 |
| 17:25–18:45 | Mixamo doctor and idle | Browser | Character CHAD. Animations tab, search `idle`, "Breathing Idle": Body Type 0, Sway 100, Breathing 100, Overdrive 50, Character Arm-Space 50, Trim 0–100, Mirror ☐ (observed 18:28). Download dialog not shown; he says he already has it (said 18:40). Why an idle: so the body keeps a little motion and does not look robotic (said 18:15) | `Breathing Idle.fbx` |
| 18:50–19:04 | Import the doctor | File > Import > FBX | Folder `E:\How to create Zack D films\Mixamo\` holding `Breathing Idle.fbx` and `Male Sitting Pose….fbx`. Options: Custom Normals ✓, Subdivision Data ☐, Custom Properties ✓, Import Enums As Strings ✓, Image Search ✓, Vertex Colors sRGB, Scale 1.00, Decal Offset 0.00, Apply Transform ☐, Use Pre/Post Rotation ✓, Manual Orientation ☐, Animation ✓ (observed 19:01–19:04) | Object `Armature` with 7 meshes lands in `patient` (the active collection). Location 0, Rotation X 90°, Scale 0.010. Timeline fills with a key on every frame from 1 to about 300 (observed 19:07, 23:38) |
| 19:10–19:42 | Place and size the doctor | G Y, R Z 180, G X, S twice | `D: -1.059 m along global Y` (19:14); `Scale 1.2237` (19:34) then `0.9820` (19:38). End: Location X **0.48524 m**, Y **−1.0594 m**, Z 0; Rotation X 90°, Y 0°, Z **180°**; Scale **0.012** (observed 19:42) | Doctor standing at the table side, by the legs |
| 19:52–20:35 | Kill the plastic shine on Mixamo materials | Bottom area to Shader Editor; select each mesh | `Ch16_Shirt` (mesh `Mesh.004`), material `Ch16_Body` (3 users): Roughness socket linked at 19:57, Metallic 0.500, IOR 1.500. Link removed; Roughness 0.553 (20:02) → 0.622 (20:09) → **0.700** (20:14). `Ch16_Body1` uses the same material (20:23). `Ch16_Mask`, material `Ch16_body1` (3 users): Roughness typed, ends **0.600**, Metallic 0.500, Alpha 1.000 (20:31, 20:35) (observed) | Matte scrubs and mask |
| 20:57–21:42 | Shows the Sketchfab chainsaw | Browser | Narrator: Sketchfab downloads need textures hooked up by hand, he did it and will share his file; the chainsaw is a deliberate change from the reference's saw (said 21:00–21:35) | — |
| 21:48–22:09 | Append the chainsaw | New collection `chain saw` (21:57); File > Append | Path `E:\How to create Zack D fil…w\chainsaw.blend\Collection\`, item `Collection`. Same six options as the patient append (observed 22:09) | `chain saw > Collection.002 > Armature.001` with a mesh child. The saw has its own armature (said 23:05) |
| 22:14–22:57 | Size and place the saw | S, G on `Armature.001` | Scale 0.246 (22:19) → 0.024 (22:27) → 0.013 (22:37) → **0.011** (22:57). Location X 0.56611 m, Y −0.77183 m, Z 1.3859 m, Rotation X −0.000009° (22:57). Later Rotation Z 44.761° (23:27), then Loc 0.52738 / −0.71991 / 1.3222 m, Rot Z 47.563° while still rotating (23:28) (observed) | Saw at waist height in front of the doctor |
| 22:45–22:53 | Shot length | Timeline End field | Field shows `15` being typed (22:50), then **End 150** (22:53). Narrator: about 4–5 s, 150 frames (said 22:45) | Frame range 1–150 |
| 23:31–23:58 | Isolate doctor and saw | Select both armatures, `Ctrl + Numpad +` ×4 (shown 23:38), then local view | Header reads `User Perspective (Local)` (observed 23:58). Narrator calls it focus mode (said 23:40) | Only doctor and saw visible in the centre view |
| 23:50–24:22 | See bones through the mesh | Both armatures into Pose Mode; Properties > Armature data > Viewport Display | Display As Octahedral, Names ☐, Shapes ✓, Bone Colors ✓, **In Front ✓**, Axes ☐. Read for `Armature.001` (23:58) and `Armature` (24:22) | Bones drawn over the meshes |
| 24:20–24:28 | Free the arms from the idle animation | Back Ortho, box-select with Shift (shown) both arm chains; in the Timeline A, then X > Delete Keyframes | Active bone `mixamorig:LeftArm`; upper arm, forearm, hand and finger bones highlighted on both sides. Delete menu: Delete Keyframes / Clean Keyframes / Clean Channels (24:26). Timeline empty for those bones afterwards (24:27) (observed) | Arms hold a static pose; torso, head and legs keep the breathing idle |
| 24:30–24:35 | Check | Play | Viewport shows `fps: 24.39`, frame 3, "Anim Player" (observed 24:33) | Torso moves, arms follow rigidly (said 24:35) |
| 24:45–25:45 | Pose doctor and saw for "about to pull the starter cord" | Pose Mode, both armatures | Saw moved by its bone `Armature.001 : Core` (24:47–25:07). Doctor bones touched: `mixamorig:LeftHandRing1` (25:02), `mixamorig:RightHandPinky3` (25:17), `mixamorig:RightHandThumb2` with `Rotation: 17.83` mid-drag (25:32) (observed). Narration is nearly silent here; other values not read | One hand grips the saw body, the other holds the cord handle |
| 25:50–26:06 | Store the doctor pose | Pose Mode on `Armature`: `Ctrl + Numpad +`, A (shown 26:00), I (shown 26:06) | Frame 1. Active bone `mixamorig:Head`, all doctor bones highlighted. Narrator: do the pose on frame 1, select the character's bones only, press I (said 25:45–26:05) | All doctor bones keyed on frame 1 |
| 26:10–27:00 | Attach the saw to the hand | Object Mode, `Armature.001` selected; Properties > Object Constraints > Add Object Constraint > Child Of | New constraint: Target empty, Location X Y Z on, Rotation X Y Z on, Scale X Y Z on, Influence 1.000 (26:38). Target `Armature` (26:47). Bone search `hand`; `mixamorig:LeftHand` highlighted at 26:58.8; field reads `mixamorig:Left…` at 26:59.4. Cursor on **Clear Inverse** at 26:59.4, on **Set Inverse** at 27:00.0 (observed). Narrator: pick the armature, not the body mesh; clear inverse then set inverse (said 26:40–27:02) | Saw armature object follows the doctor's hand bone and stays where it was posed |
| 27:03–27:13 | Test | Scrub and play | Frame 50 (27:06), frame 149 (27:08.5): saw moves with the hand. Back to frame 1 (27:11) (observed) | Attachment confirmed. Range ends here |

## 3. Per-technique notes

### 3.1 Scene and collection layout at 27:15 (observed in Outliner at 26:31)

```
Scene Collection
└─ Collection                      (default)
   ├─ operation bed                (appended table collection, renamed; ACTIVE while the set was built)
   │    table (Empty-rooted), Camera, Point, Sun, Wooden Cupboard,
   │    BedSideCabinet 2Draw, LOGIQ Ultrasound Machine      ← header text "(1) operation bed | <name>"
   ├─ Plane        floor
   └─ Plane.001    two walls (one mesh)
└─ patient
   ├─ Collection.001               (appended from kevin.blend)
   │    WGTS_Kevin_rig (220 widget objects, excluded), Kevin (hidden),
   │    Kevin_metarig (hidden), Kevin_Rigify (visible, posed)
   └─ Armature                     Mixamo doctor, 7 meshes: Ch16_Shirt, Ch16_Body1, Ch16_Mask … (others not read)
└─ chain saw
   └─ Collection.002               (appended from chainsaw.blend)
        Armature.001  + mesh, bone "Core"
```

That the doctor FBX sits in `patient` is observed (19:07, 26:31). It happened because `patient` was the active collection at import time (inferred).

### 3.2 Room geometry

- Floor: one plane, scale 9.967, moved to X 6.0525 m.
- Wall 1: a floor edge extruded up along Z (about 11 m while dragging), then separated into `Plane.001`.
- Wall 2: a vertical edge of `Plane.001` extruded along X (2.56 m while dragging).
- No ceiling, no other walls (observed 9:53). The camera only ever sees the one corner.

### 3.3 Lighting, final state in range

| Light | Type | Values | Grade |
|---|---|---|---|
| World `Old Village Building Housetop.001` | Background | Strength 1.000, Color socket **unlinked** (dark swatch, value not readable). HDRI image node still in the tree but disconnected | observed 5:46.7, 9:33 |
| `Point` | Point | Power 100 W, Radius 1.63 m, white, Soft Falloff on, shadows on | observed 6:23, 9:08 |
| `Sun` (data `Sun.001`) | Sun | Strength 0.500, Angle 0.526°, white, shadows on. Rotation not read | observed 9:26 |

Light positions were set by eye in orthographic views and were not read. No area lights, no emissive ceiling panels, no light colour other than white in this range.

### 3.4 World node graph

Before (5:43.5): `[off-screen node] → Background.Color`; `Background(Strength 1.000) → World Output.Surface`.
After (5:46.7): `Background(Color unlinked, Strength 1.000) → World Output.Surface`. Nothing else visible in the editor.

### 3.5 Material node graphs

- `wall` (on `Plane.001`): `Principled BSDF → Material Output.Surface`. Base Color `#86BEE7FF`. Metallic 0.000, Roughness 0.500, IOR 1.500. No textures.
- Floor: asset-bar material, graph never opened.
- Doctor `Ch16_Body` (shirt, body1, one more user): image nodes `file5` (Linear, Flat, Repeat, Single Image, Color Space Non-Color), `file6` and one above with Color Space sRGB. A yellow link into Base Color, a blue link into Normal, a grey link into Alpha. Roughness had an input link at 19:57; after the fix it is a plain value 0.700. Metallic 0.500 untouched.
- Doctor `Ch16_body1` (mask and two more users): same layout with `file11`, `file10`. Roughness 0.600, Metallic 0.500, Alpha 1.000.
- Which node fed Roughness before the fix was not read.

### 3.6 Patient rig

- Armature object moved as a whole in Object Mode (`Kevin_Rigify`), mesh follows (observed 14:27).
- Posed with four Rigify IK controls only: `foot_ik.L`, `foot_ik.R`, `hand_ik.R`, `hand_ik.L`.
- One keyframe, frame 1, all bones selected.
- Chapter title says "Animating the patient", but inside this range the patient gets a single static pose key and nothing else.

### 3.7 Doctor rig and keys

- Mixamo skeleton, bone names `mixamorig:<Name>` (Hips, Spine, Spine1, Spine2, Neck, Head, HeadTop_End, LeftShoulder, LeftArm, LeftForeArm … read from the constraint bone list at 26:47).
- Imported action has a key on every frame for every bone, from frame 1 to about frame 300 (ruler read, ±5).
- Keys deleted for both arm chains (upper arm through fingers). Whether the two shoulder bones were in the selection is unknown; they look unselected at 24:33.
- All bones keyed again at frame 1 after posing.

### 3.8 Prop attachment (Child Of)

| Field | Value | Grade |
|---|---|---|
| Owner | Object `Armature.001` (the chainsaw's armature object). This is an **object** constraint, not a bone constraint | observed 26:31–26:38 |
| Type | Child Of | observed |
| Target | `Armature` (doctor armature object) | observed 26:47 |
| Bone | `mixamorig:LeftHand` | highlighted in the list at 26:58.8, field then shows `mixamorig:Left…`; full name in the field not readable, so the last step is inferred |
| Location / Rotation / Scale | all nine axis toggles on | observed |
| Influence | 1.000 | observed |
| Inverse | Clear Inverse, then Set Inverse | cursor seen on both buttons 26:59.4 and 27:00.0; clicks inferred, narration confirms |

Not used in this range: Ctrl+P bone parenting, Copy Transforms, Copy Location.

Order that matters: saw sized in Object Mode → saw positioned at the hands with its `Core` bone in Pose Mode → doctor pose keyed on frame 1 → Child Of added at frame 1 → Set Inverse.

### 3.9 Keyframes in this range

| Object | Frame | What | Grade |
|---|---|---|---|
| `Camera` | 1 | Location, Rotation, Scale (all nine fields keyed) | observed 10:56 |
| `Kevin_Rigify` bones (all) | 1 | pose key, channels not shown | observed 17:09 |
| `Armature` bones except arms | every frame, 1 to ~300 | baked Mixamo Breathing Idle | observed 19:07, 23:38 |
| `Armature` arm bones | keys deleted, then frame 1 | static pose | observed 24:27, 26:06 |
| `Armature.001` bone `Core` | none seen | posed only | unknown whether keyed |

Frame range 1–150 at 30 fps. Interpolation: no Graph Editor or Dope Sheet was opened and no interpolation mode was changed or named in this range. Unknown beyond that.

Narration from 27:15 onward (outside my range, said only): cord pull planned over 15–20 frames at 30 fps.

## 4. bpy sketches

All written for Blender 4.3. None of this was run by me.

```python
import bpy, math

# --- 4.1 new shot file, format, engine  (confidence: high)
bpy.ops.wm.read_homefile(app_template="")
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 1080, 1920
s.render.resolution_percentage = 100
s.render.fps = 30
s.frame_start, s.frame_end = 1, 150
s.render.engine = 'CYCLES'
s.cycles.device = 'GPU'          # also needs a compute device enabled in Preferences

# --- 4.2 append a collection from another .blend  (confidence: high)
def append_collection(blend_path, name="Collection", parent=None):
    with bpy.data.libraries.load(blend_path, link=False) as (src, dst):
        dst.collections = [name]
    col = dst.collections[0]
    (parent or bpy.context.scene.collection).children.link(col)
    return col

def new_collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

patient_col = new_collection("patient")
append_collection(r"E:\...\kevin\kevin.blend", "Collection", patient_col)

# --- 4.3 corner room  (confidence: high for the method; wall sizes are my placeholders, video values were mid-drag)
bpy.ops.mesh.primitive_plane_add(size=2)
floor = bpy.context.object
floor.scale = (9.967, 9.967, 9.967)
floor.location.x = 6.0525
# walls: build as a separate mesh instead of extrude + separate
import bmesh
me = bpy.data.meshes.new("Plane.001"); wall = bpy.data.objects.new("Plane.001", me)
bpy.context.collection.objects.link(wall)
# fill me with two quads sharing one vertical edge (coordinates to taste)

# --- 4.4 wall material  (confidence: high)
m = bpy.data.materials.new("wall"); m.use_nodes = True
bsdf = m.node_tree.nodes["Principled BSDF"]
r, g, b = (0x86/255, 0xBE/255, 0xE7/255)
to_lin = lambda c: c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4
bsdf.inputs["Base Color"].default_value = (to_lin(r), to_lin(g), to_lin(b), 1)   # hex is sRGB
wall.data.materials.append(m)

# --- 4.5 lights and world  (confidence: high for the properties; positions are not from the video)
pl = bpy.data.lights.new("Point", 'POINT'); pl.energy = 100; pl.shadow_soft_size = 1.63
sun = bpy.data.lights.new("Sun", 'SUN');    sun.energy = 0.5; sun.angle = math.radians(0.526)
for d in (pl, sun):
    bpy.context.collection.objects.link(bpy.data.objects.new(d.name, d))
w = s.world; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
for l in list(bg.inputs["Color"].links):
    w.node_tree.links.remove(l)              # "turn the HDRI off"
bg.inputs["Strength"].default_value = 1.0

# --- 4.6 camera with a frame-1 key  (confidence: high)
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
bpy.context.collection.objects.link(cam); s.camera = cam
cam.data.lens = 50
cam.location = (2.2934, 2.6894, 2.354)
cam.rotation_euler = (math.radians(69.927), 0, math.radians(153.21))
for p in ("location", "rotation_euler", "scale"):
    cam.keyframe_insert(p, frame=1)

# --- 4.7 patient placement and pose key  (confidence: high)
rig = bpy.data.objects["Kevin_Rigify"]
rig.location = (1.2551, 0, 1.3043)
rig.rotation_euler = (math.radians(-90), 0, math.radians(90))
rig.scale = (1.271,)*3
for pb in rig.pose.bones:                    # after posing foot_ik.L/R, hand_ik.L/R
    pb.keyframe_insert("location", frame=1)
    pb.keyframe_insert("rotation_quaternion" if pb.rotation_mode == 'QUATERNION' else "rotation_euler", frame=1)
    pb.keyframe_insert("scale", frame=1)

# --- 4.8 Mixamo doctor  (confidence: high for import; medium for the fcurve access, see note)
bpy.ops.import_scene.fbx(filepath=r"E:\...\Mixamo\Breathing Idle.fbx")
doc = bpy.context.object                      # armature is active after import
doc.location = (0.48524, -1.0594, 0)
doc.rotation_euler = (math.radians(90), 0, math.radians(180))
doc.scale = (0.012,)*3

ARM = ("Arm", "ForeArm", "Hand")              # Hand also matches every finger bone name
act = doc.animation_data.action
for fc in list(act.fcurves):                  # 4.3 API. In 4.4+ use the channelbag of the action slot
    if 'pose.bones["mixamorig:' in fc.data_path and any(k in fc.data_path.split('"')[1] for k in ARM):
        act.fcurves.remove(fc)

# --- 4.9 Mixamo shine fix  (confidence: high)
for name, rough in (("Ch16_Body", 0.7), ("Ch16_body1", 0.6)):
    nt = bpy.data.materials[name].node_tree
    sock = nt.nodes["Principled BSDF"].inputs["Roughness"]
    for l in list(sock.links):
        nt.links.remove(l)
    sock.default_value = rough

# --- 4.10 prop to hand with Child Of + Set Inverse  (confidence: medium-high)
saw = bpy.data.objects["Armature.001"]
s.frame_set(1); bpy.context.view_layer.update()
con = saw.constraints.new('CHILD_OF')
con.target = doc
con.subtarget = "mixamorig:LeftHand"
pb = doc.pose.bones[con.subtarget]
con.inverse_matrix = (doc.matrix_world @ pb.matrix).inverted()   # same result as the Set Inverse button

# --- 4.11 hide set pieces while posing, and remember to undo it  (confidence: high)
for n in ("Wooden Cupboard", "Plane.001"):
    bpy.data.objects[n].hide_set(True)        # hide_set(False) before rendering
```

Notes on confidence:
- 4.8: `action.fcurves` works in 4.3. From 4.4 actions are slotted and the direct list is a compatibility path; check on the target version.
- 4.10: the inverse formula is the standard equivalent of the button. I did not run it against this rig. The operator route is `bpy.ops.constraint.childof_set_inverse(constraint="Child Of", owner='OBJECT')` with the saw active, which needs a UI context.
- Asset-bar downloads (HDRI, floor material, cupboard, cabinet, ultrasound) have no call I can vouch for. Treat them as manual, or replace with local files.

## 5. Pitfalls the artist hits or warns about

| Time | Pitfall | Grade |
|---|---|---|
| 3:55–4:02 | Key display was off until about 4:02, so no shortcut before that point is visible | said, and observed from 4:09 |
| 4:02, 5:23 | `Render Region` is ticked and still ticked at 5:23. If it stays on, final renders are limited to that region. Its state after 5:23 is unknown | observed |
| 5:43–5:58 | HDRI light looked wrong for an interior and was disconnected; first Sun looked wrong and was deleted | observed, said |
| 11:10–11:50 | Part-1 character has no body under trousers and shoes, so it cannot play an amputation shot; searching the same library for a barefoot one failed | said |
| 15:50–16:02 | Cupboard and back wall hidden to see the patient. Still hidden at 27:15, and hidden in the rendered view too | observed in grabs 15:56 and 16:02; persistence read from sheet labels 16:00 to 27:10 |
| 17:25 | Mixamo has no "sawing a leg" clip, so the action is hand-animated on top of an idle | said |
| 19:20–20:35 | Mixamo materials render glossy in Cycles; fixed by unlinking Roughness and raising it | observed |
| 21:00 | Sketchfab downloads arrive without textures hooked up | said |
| 24:10–24:35 | Mixamo clip has a key on every frame for every bone. Any manual pose is overwritten until those keys are deleted for the bones you want to animate | said, observed |
| 25:45 | Build the start pose on frame 1 and key all character bones there before attaching anything | said |
| 26:40 | In Child Of, target the armature and a bone, not the body or shirt mesh | said |
| 26:59–27:02 | After picking the target the prop must be re-seated with Clear Inverse then Set Inverse | said, cursor observed |
| whole range | File never saved (`* (Unsaved)` at 26:31); output path still `/tmp\` | observed |
| 19:07 | Doctor imported into the `patient` collection because that was active | observed |

## 6. Open questions

| Question | Where to look |
|---|---|
| How the operating table was brought in. The step is cut | 1:37.5 → 1:39.0 |
| Final wall height and second wall length; only mid-drag numbers were read | 2:14–2:16, 9:43–9:50 |
| Render engine before the switch to Cycles | any Render tab view before 5:23; none found |
| Exact asset-bar floor material that was dropped (hover card read, click not isolated) | 4:52–4:56 |
| Colour value left on the unlinked World Background socket | 5:46–9:35, World tab never opened |
| Point light and Sun positions, Sun rotation | 6:03–6:25, 9:20–9:35 (Object tab not shown while selected) |
| Names of the deleted trousers and shoes objects | 14:28–14:42 |
| Which channels `I` keys in Pose Mode here (keying preferences not shown) | 17:09, 26:06 |
| Exact last frame of the Mixamo clip (about 300) | 19:07, 23:38, zoom on the ruler |
| Whether shoulder bones were included in the key deletion | 24:23–24:27 |
| Full bone name in the Child Of field (`mixamorig:Left…`) | 26:59–27:15; a wider Properties editor or the tooltip would settle it |
| Whether the saw's `Core` bone was keyed | 24:47–26:06 |
| Final object transform of `Armature.001` when the constraint was added | 26:10–26:31, Object tab not shown |
| Whether cupboard and wall get unhidden, and whether Render Region gets cleared | later segment, before the first render |
| Chainsaw author on Sketchfab | 20:57–21:42, crop under the model title |
| Mixamo download settings (format, skin, fps, keyframe reduction) | not shown in range |
| Interpolation of any key | not shown in range |

## 7. Analyst notes (my own, not from the video)

- The Blender 4.3 default engine for a new file is EEVEE, so the black render at 3:10 was probably EEVEE with the default World. Not seen on screen.
- Hex `#86BEE7` and the HSV triplet 0.584 / 0.703 / 0.800 do not describe the same colour in one space; Blender shows hex in sRGB and HSV on the scene-linear value. Use the hex.
- A Child Of **object** constraint on the saw's armature object means the saw's own bones stay free for animation (cord, trigger) while the whole prop rides the hand. That fits what the next chapter appears to do.
- Mixamo exports at 30 fps by default and the scene is 30 fps, which would explain why no retiming was needed. Not shown.
- Point light power 50 W → 100 W with a 1.63 m radius is low for a room this size in Cycles; the Sun at 0.5 is doing a good share of the work. With no ceiling the Sun reaches the floor freely.
- For our own pipeline the reusable pattern is: one .blend per shot, appended character and prop collections under named collections, static pose keyed on frame 1, baked idle kept on the torso only, prop attached by Child Of with inverse set at frame 1.
