# T2_P2c — hwX0LU8ZM2U, part 2 of 8, 0:55:54 to 1:21:51 (end)

## 1. Header

- **Video**: hwX0LU8ZM2U, part 2 of 8 (indoor hospital scene). **Range**: 0:55:54 to 1:21:51. Chapters: Adding blood and motion (55:54), Finalizing details and lighting (59:40), Patient clothing update (1:12:35).
- **Blender version**: 4.3.2. observed in the window title "(Unsaved) - Blender 4.3.2" and the status bar "4.3.2" (grab 0:55:56). The file stays "(Unsaved)" until the last minute.
- **Render engine**: Cycles, GPU Compute. observed 1:20:00.
- **Add-ons and asset sources seen**
  - BlenderKit asset bar in the 3D viewport (search box, thumbnails, "Searching for: 'floor'", "Found 44 results."). observed 1:02:41 and 1:02:52. The add-on name itself is never printed on screen, so "BlenderKit" is inferred from that asset bar layout.
  - Reallusion Character Creator character: object `CC_Base_Body`, materials `Std_Skin_Head / Body / Arm / Leg`, `Std_Nails`, `Std_Eyelash`, node groups named `cc3iid_rl_pbr_shader…`, `cc3iid_tiling_offset_mapping_v2.2.3_1094`. observed 0:56:22, 1:02:06, 1:18:36.
  - Rigify: "Rigify" menu in the viewport header and armature `Kevin_metarig`; shirt vertex groups `DEF-…`. observed 1:16:46, 1:16:50.
  - Mixamo: doctor action channel "Armature|mixamo.com|Layer0", bone `mixamorig:RightFor…` (read on a reduced-size frame, 1:13:11); browser tab "Mixamo" (1:07:03).
  - Sketchfab browser tabs: "Chainsaw - RE4R (Fan Made)" and "Operating table - 3D model by …". observed 1:07:03.
  - Reference short open in the browser: youtube.com/shorts/NtrUJIBHKyk, "Man Freezes Legs For Insurance Fraud", channel @zackdfilms. observed 1:07:03, 1:16:31.
- **Timestamps**: all times below are grab.py times (exact seek). Narration times come from the caption file, which is stamped only every ~20 s, so they are marked "said ~".
- **Evidence base**: 36 contact sheets, 69 single full-resolution frames or crops, and 42 sequence sheets holding 424 reduced-size frames. Not every frame of the range was inspected.

## 2. Timestamped table

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 0:55:56 | State on entry: body is being cut by a Boolean | Properties > Modifiers on `CC_Base_Body` | observed: stack = Armature, then Boolean. Boolean: Difference, Operand Type Object, Object `blade`, Solver Exact. Solver Options panel collapsed, never opened in range (unknown). Frame 134, Start 1, End 150. | Leg shows a slot where the saw passes |
| 0:56:12 to 0:56:20 | "Blood": new material for the cut surface | Properties > Material on `CC_Base_Body` | observed: new slot `Material.003` renamed `cuuted part`. Principled BSDF, Base Color set in HSV to H 0.999, S 1.000, V 0.800, hex #E7000B; Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000. | Plain red material, no texture |
| 0:56:21 to 0:56:30 | Move that slot to the top of the slot list | Material slot up arrow | observed: order becomes `cuuted part`, `Std_Skin_Head`, `Std_Skin_Body`, `Std_Skin_Arm`, `Std_Skin_Leg`, … said ~0:56:18: it must be on top. | Rendered view shows the inside of the cut red (observed 0:56:53, 0:56:56) |
| 0:56:47 to 0:57:05 | Old cutter `blade` unhidden, inspected, deleted | Outliner, viewport | observed: `blade` is a white box with no material (0:57:02); "Delete" key shown 0:57:05. said ~0:56:44: the blade "is not working good". | Boolean left without an operand |
| 0:57:17 to 0:57:29 | Try the chainsaw bar itself as operand | Modifier Object field | observed: `chain_guide_bar` (material `Chainsaw_BladeBar`, textures `Chainsaw_BladeBar_albedo.jpeg`, `_metallic.jpeg`, `_roughness.j…`, Normal/Map) picked as Boolean Object at 0:57:29. | Temporary |
| 0:57:35 to 0:57:46 | Duplicate the bar and use the copy as cutter | Outliner | observed: `chain_guide_bar.001` (0:57:35) renamed `cutter` (0:57:38); Boolean Object = `cutter` (0:57:45). Difference / Exact unchanged. | Cutter follows the saw (it sits in the chainsaw armature hierarchy, observed in the Outliner) |
| 0:57:49 to 0:58:52 | Thicken the cutter | Edit Mode on `cutter`, local view, Top and Right Orthographic | observed in headers: scale along global X (seen only on the contact-sheet tile labelled 0:58:00, true time about 0:58:05; value not legible); move "D: -0.01197 m along local Y" (0:58:24) and "D: 0.007126 m along local Y" (0:58:34), one per side; "Scale: 1.0358 along global Z" (0:58:40); "D: 0.006139 m along global Z" (0:58:46), "D: 0.004604 m along global Z" (0:58:52). All are mid-drag readouts, final amounts unknown. Proportional editing off (said ~0:57:55). | Cutter is a slab a few centimetres thicker and taller than the bar |
| 0:58:56 | Cutter object transform | Properties > Object | observed: Location 1.9241, 3.3892, 0.000001 m; Rotation -90°, -0.000005°, 76.022°; Scale 1, 1, 1. (parent-relative values; parent not opened, unknown) | — |
| 0:59:00 to 0:59:04 | Make the cutter unobtrusive | Object > Viewport Display, Outliner | observed: Display As changed from Textured to Bounds, Bounds type Box; then the eye icon clicked (0:59:04). At 0:59:12 the eye is off but the render (camera) icon is still on. said ~0:58:58: it will not show in the render. | Cutter invisible in the viewport, still cutting |
| 1:00:14 to 1:00:23 | Prepare mask painting for frostbitten legs | Viewport | observed: `CC_Base_Body` in local view, frame 1, Top Orthographic, mode switched to Vertex Paint. said ~1:00:14: do it on frame one. | — |
| 1:00:29 to 1:00:37 | Paint whole body blue | Vertex Paint | observed: brush "Paint Hard", blend Mix, Radius 50 px, Strength 1.000; colour RGB 0, 0, 0.900, hex #0000E6. Body goes from grey to fully blue between 1:00:31.0 and 1:00:32.0. Whether that is a sped-up stroke or a fill command is unknown. | Body blue, a few grey patches fixed by orbiting (1:00:38.5) |
| 1:00:43 to 1:01:12 | Paint feet and lower shins red | Vertex Paint | observed: picker shows blue 0, 0, 1.000 #0000FF before the change, then red 1.000, 0.010, 0.000, hex #FF0300 (1:00:44.5). Both legs red from about mid-shin to the toes, top and underside. | Red = area that will turn dark |
| 1:01:24 to 1:01:36 | Open the leg skin material | Timeline area switched to Shader Editor | observed: Slot 1 `cuuted part` shown first, then Slot 5 `Std_Skin_Leg` chosen. | Large Character Creator node tree |
| 1:01:41 to 1:02:33 | Strip the skin shader to two textures | Shader Editor | observed: all nodes deleted except image nodes `Std_Skin_Leg_Diffuse` (sRGB) and `Std_Skin_Leg_Normal` (Non-Color) and the Material Output. Added Principled BSDF (Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000) and Normal Map (Tangent Space, Strength 1.000). Links in section 3.2. | Simple skin, renders as normal skin (said ~1:02:25) |
| 1:02:41 to 1:03:09 | Fetch a "cloud" material to reuse as the dark surface | Asset bar, Add > Mesh > UV Sphere | observed: search "floor" then "cloud"; UV sphere added and scaled 0.3653 (header 1:03:01); material `Overcast Cloudy Sky` on the sphere, one group node with outputs Emission and Normal. said ~1:02:40: same material as the previous scene. | Donor sphere beside the legs |
| 1:03:12 to 1:03:21 | Copy that group node into the leg material | Shader Editor, Ctrl+V (key shown 1:03:12) | observed: status bar "The internal clipboard is empty" at 1:03:12; node is present in `Std_Skin_Leg` at 1:03:21. | Group node pasted |
| 1:03:24 to 1:03:36 | Mix skin and dark material | Shader Editor | observed: Mix Shader added, Fac 0.500; Principled BSDF into first Shader input, group Emission output into second; Mix Shader into Material Output Surface. | Whole body tinted (said ~1:03:30) |
| 1:03:48 to 1:04:14 | Drive the mix from the painted colours | Shader Editor | observed: an "Attribute" node (Type Geometry) tried at 1:03:48 and replaced by a "Color Attribute" node whose field reads `Attribute` (1:04:14); Separate Color (RGB) added; Color Attribute Color into Separate Color; Red into Mix Shader Fac. | Dark material only where red was painted |
| 1:04:24 to 1:05:08 | Tune the dark material | Group node sliders and colour swatches | observed: values in section 3.2; all four colours dragged to near black with a blue or violet tint. | Lower legs dark navy in the rendered view (1:05:12) |
| 1:05:22 to 1:06:16 | Check against the cut and repaint | Timeline, Vertex Paint | observed: at frame 120 the dark area reaches the cut (1:05:30); blue brush colour (value not re-read) painted back over the upper edge of the red on both legs, top and bottom views. | Dark area ends lower on the shin |
| 1:06:41 to 1:06:48 | Clean up | Viewport | observed: donor sphere deleted ("Deleted 1 object(s)" 1:06:41); everything unhidden (cutter eye back on, 1:06:48). said ~1:06:27: Alt+H. | — |
| 1:07:03 | Watch the reference short for the camera move | Browser | observed: URL and tabs listed in the header. | Two-stage camera move identified (said ~1:07:15) |
| 1:07:15 | Playback settings | Timeline > Playback popover | observed: Sync "Play Every Frame", Play Audio on, Play In: 3D Viewport and Animation Editors on, Properties and Sidebars off. said ~1:07:15: change to frame dropping (the changed state was not captured). | — |
| 1:07:25 to 1:10:09 | Rework camera animation | Camera object, Timeline | observed: keys existed on entry near frames 1, 65, 95 with frame 1 at Location 2.2934, 2.6894, 2.354, Rotation 69.927°, 0.000001°, 153.21°. Final keys and values in section 3.4. | Push-in in two stages with a slow drift between |
| 1:10:18 to 1:10:36 | Cutter did not cut cleanly in the camera view: enlarge and nudge | Object Mode on `cutter`, camera view | observed: "Scale: 1.0834 along global Z" mid-drag (1:10:24), move along global Z with arrow-key nudges ("Up Arrow x2" shown 1:10:30). Result 1:10:36: Location 1.6142, 3.4486, -0.017036 m; Scale 1.000, 1.000, 1.125. | Cut passes through the leg (said ~1:10:19) |
| 1:10:46 | Rendered preview on in the left viewport | Viewport shading | observed. said ~1:10:40: too dark for an operating room. | — |
| 1:11:03 to 1:11:16 | Light 1: overhead area light | Add > Light > Area | observed: created at the 3D cursor, Location 0.50218, 0.050334, 1.3874 m (1:11:03); moved up to Z 2.2066 m and scaled 2.570 on all axes (1:11:08); moved again (operator "Move" 1:11:16, amount unknown). Data: Color white, Power 50 W (typed "50", 1:11:10), Shape Square, Size 1 m, Max Bounces 1024, Cast Shadow on, Multiple Importance on, Shadow Caustics off, Portal off, Spread 180°. | White top light above doctor and legs |
| 1:11:23 to 1:11:56 | Light 2: warm area light | Shift+D (key shown 1:11:23), R, G in Back Orthographic | observed: `Area.001`; mid-drag readouts "Dx: 0.3468 m Dy: 0 m Dz: 0.3211 m (0.4726 m)" (1:11:28), "Dz: 0.6551 m (0.9084 m)" (1:11:35); rotation angle not read. Color set to RGB 1.000, 0.496, 0.003, hex #FFBB0A (1:11:42). Power 50 W, Square, 1 m, Spread 180°, Cast Shadow on; Multiple Importance now off (cursor on that checkbox at 1:11:30). Object scale inherited from the copy, inferred 2.570. | Warm light high on the camera side, tilted down toward doctor and patient |
| about 1:12:10 (contact-sheet tile labelled 1:12:05) to 1:13:03 | Hide the cutter again | Outliner | observed at 1:13:03: `cutter` eye off, render icon on. said ~1:12:05. | — |
| 1:12:19 to 1:12:43 | Darken the cut material | Material `cuuted part` | observed: Base Color from #E7000B (R 0.800, G 0.000, B 0.003) to hex #9B0007 (G 0.000, B 0.002; R hidden by a tooltip). Metallic tried 0.574, 0.804, 1.000, left at 0.674. Roughness 0.500. said ~1:12:31: metallic should not normally be used on blood. | Dark red, slightly shiny cut face |
| 1:13:03 | World | Properties > World | observed: world `Old Village Building Housetop.001`, Surface Background, Color socket linked (no swatch shown), Strength 1.000. Not edited in range. | — |
| 1:13:08 to 1:13:20 | Find the frame where the saw starts | Pose Mode on the doctor armature, Timeline | observed: frame 65. said ~1:13:15. | — |
| 1:13:23 to 1:13:42 | Shape keys on the chain | Properties > Data on `chain_blade` (mesh `Cube.006`) | observed: Basis added, "Add Rest Position" ticked (1:13:38), then `Key 1` (Value 0.000, Range 0.000 to 1.000, Relative To Basis, Relative on). Local view. | — |
| 1:13:44 to 1:14:34 | Shape `Key 1` | Edit Mode, Left Orthographic (Local) | observed: Transform Pivot Point menu opened (1:14:04) and 3D Cursor set (said ~1:14:00), cursor at the rear end of the chain loop; most of the loop selected, the rear end left unselected (1:14:24); "Scale X: 0.9762 Y: 0.9762 Z: 0.9762" (1:14:24), then 1.0131 (1:14:28), 1.0072 (1:14:32), 1.0140 (1:14:34). Which of these were confirmed is unknown. | Key 1 = chain slightly resized about its rear end |
| 1:14:52 to 1:15:16 | Test the key | Value slider | observed: values dragged 0.118, 0.980, 1.000, 0.698, 0.216, 0.537. said ~1:15:06: fast method, average result. | Chain appears to shudder |
| 1:15:24 to 1:16:27 | Key the vibration | Timeline (datablock `Key.008`) | observed: frame 65 Value 0.000 keyed (1:15:24); frame 70 Value 1.000 keyed (1:15:32 to 1:15:36); pairs duplicated ("DeltaX: 11.00", "20.00", "38.00", "41.00"); at 1:16:06 there are 16 keys every 5 frames from 65 to 140; all keys scaled in time ("ScaleX: 1.0640" at 1:16:08, a further "Transform" at 1:16:14). Final: 16 keys from frame 65 to about 149 (ruler estimate). | Blade shape flips 0/1 from frame 65 to the end |
| 1:16:46 to 1:16:54 | Start the gown | Viewport | observed: patient armature `Kevin_metarig` bones hidden ("H x3" shown 1:16:50); `Basic_T_shirts` selected, Edit Mode (Tab), local view, frame 1. Vertex groups `DEF-breast_twist.R`, `DEF-breast.R`, `DEF-shoulder.R`, `DEF-upper_arm.R`, `DEF-upper_arm.R.001`; no shape keys. | — |
| 1:16:58 to 1:17:23 | Stretch the T-shirt hem down to the knees | Edit Mode, Back Orthographic (Local), proportional editing on (Smooth) | observed: bottom hem ring selected; Proportional Size 0.6209 then 0.5645 m; move along global X, readouts 0.2412 m (1:17:09), 0.4792 m (1:17:10), 0.5916 m (1:17:11); scale 0.9349 with proportional size 0.56 (1:17:13); "Rotation: -2.55 (Smooth) Proportional size: 0.56" (1:17:18); "D: -0.009914 m along global Z", proportional size 1 m (1:17:23). | Shirt becomes a knee-length gown |
| 1:17:27 to 1:18:17 | Fix places where legs poke through | Edit Mode, Top Orthographic and perspective, full scene | observed: single faces selected and moved with proportional size 0.3855 then 0.2633 m: "Dx: 0.006194 m Dy: 0.01858 m" (1:17:47), "D: -0.03388 m along global Z" (1:18:12). said ~1:17:40: only fix what the camera sees. | Gown clears the thighs |
| 1:18:30 to 1:19:22 | Rebuild the shirt material | Shader Editor, material `Basic_T_shirts` | observed: Character Creator tree (image nodes plus a "Pbr Shader" group, 1:18:36) deleted except `Basic_T_shirts_Diffuse` (sRGB) and `Basic_T_shirts_Normal` (Non-Color); Principled BSDF (0.000 / 0.500 / 1.500 / 1.000) and Normal Map (Tangent Space, 1.000) added. | Plain white shirt |
| 1:19:29 to 1:19:53 | Tint the gown | Color Ramp between Diffuse and Base Color | observed: Color Ramp RGB / Linear; stop 0 Pos 0.000 black; stop 1 Pos 1.000 colour tried #76B3FF, #7FE6FF, #7BE9FF, then RGB 0.066, 0.111, 1.000 hex #495EFF (1:19:47), ramp shows blue at 1:19:52. Diffuse Color into Fac, ramp Color into Base Color. | Blue surgical gown in the rendered view |
| 1:20:00 to 1:20:22 | Render settings | Properties > Render | observed: see section 3.7. Render Noise Threshold 0.0100 to 0.1000, Max Samples 4096 to 512, Denoiser OpenImageDenoise to OptiX. | — |
| 1:20:22 to 1:20:54 | Output settings | Properties > Output | observed: 1080 x 1920, 100 %, 30 fps, frames 1 to 150 step 1, PNG, RGBA, 8 bit, Compression 15 %; path changed from `/tmp\` to `E:\How to create Zack D films\render sequence\scene 2\`. | Image sequence folder for scene 2 |
| 1:21:46 | Save | File > Save As | observed: file name field "scene 2". said ~1:21:05: no blood splash is added because of YouTube policy. | Scene 2 saved |

## 3. Per-technique notes

### 3.1 Blood and the cut

- There is no particle system, no fluid simulation and no blood mesh in this range. said ~1:21:05: a splash was left out on purpose. The only "blood" is a red material on the faces the Boolean creates.
- Mechanism as shown: Boolean (Difference, Exact) on the body with the saw-shaped `cutter` as operand, plus a red material placed in material slot 1 of the body. observed result: cut interior renders red (0:56:53). Why slot 1 is the one the new faces use is not explained on screen; see analyst notes.
- Final cut material (1:12:43): Principled BSDF, Base Color hex #9B0007, Metallic 0.674, Roughness 0.500, IOR 1.500, Alpha 1.000.
- Cutter: copy of the chainsaw guide bar mesh (mesh name `Cylinder.001`, still carrying material `Chainsaw_BladeBar`, observed 1:10:46), thickened in Edit Mode, later object scale Z 1.125. Display As Bounds, viewport eye off, render icon on.

### 3.2 Frostbite mask and leg material (`Std_Skin_Leg`, slot 5 of `CC_Base_Body`)

Mask: colour attribute named `Attribute` (name read from the Color Attribute node, 1:04:14). Domain and data type unknown. Blue (0, 0, 0.9 to 1.0) everywhere, red (1.000, 0.010, 0.000) on feet and lower shins.

Node graph, final (1:04:14 and 1:05:08):

```
Std_Skin_Leg_Diffuse (Image, sRGB, Linear, Flat, Repeat) .Color  -> Principled BSDF .Base Color
Std_Skin_Leg_Normal  (Image, Non-Color)                  .Color  -> Normal Map .Color
Normal Map (Tangent Space, Strength 1.000)               .Normal -> Principled BSDF .Normal
Principled BSDF (Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000) .BSDF -> Mix Shader .Shader (first)
Overcast Cloudy Sky (group)                              .Emission -> Mix Shader .Shader (second)
Color Attribute ("Attribute")                            .Color  -> Separate Color (RGB) .Color
Separate Color                                           .Red    -> Mix Shader .Fac
Mix Shader                                               .Shader -> Material Output .Surface
```

The group's Normal output is left unconnected (observed 1:04:14).

`Overcast Cloudy Sky` group inputs (observed 1:04:24 to 1:05:08):

| Input | Value |
|---|---|
| Clouds Position | 1.000 |
| Color 1 Position / Color 2 Position / Color 3 Position / Color 4 Position | 0.000 / 0.500 / 0.750 / 1.000 |
| Global Scale | 4.400 |
| X / Y / Z Aspect Ratio (label reads "Aspect Radio") | 2.800 / 2.700 / 2.300. Y and Z read 1.000 at 1:04:24 before the artist changed them; the earlier X value was not seen |
| Emission Strength | 0.700 |
| Distortion | 0.400 |
| Intensity | 0.700 |
| Roughness | 0.850 |
| Inputs below Roughness | off screen, unknown |

Colours: Color 3 started as 0.174, 0.285, 0.397 (#7491A9, 1:03:08 tooltip and 1:04:34), Color 4 started near white. Picker readings while the artist darkened them: #13171B (0.006, 0.009, 0.011), #242424 (0.018 each), #091B2E (0.003, 0.011, 0.027), #040042 (0.001, 0.000, 0.054), a red trial #420800, #060027 (0.002, 0.000, 0.020), #150D24 (0.007, 0.004, 0.018). Which final value belongs to which of the four swatches is unknown; at 1:05:08 all four swatches are near black, Color 3 and Color 4 visibly violet-blue.

### 3.3 Cut-follow check

At frame 120 (1:05:30) the artist compares the dark boundary with the cut and repaints so the dark area sits on the foot side. The body also carries a shape-key datablock `Key.001` with a key at frame 1 (Timeline, 1:05:22); it was made before this range and its purpose is unknown here.

### 3.4 Camera animation (object `Camera`, action `CameraAction`, Object Transforms channels)

Final state, read at 1:09:20 to 1:10:09:

| Key | Frame | Location X, Y, Z (m) | Rotation X, Y, Z | Grade |
|---|---|---|---|---|
| 1 | 1 | 2.7125, 3.0413, 2.5017 | 69.927°, 0.000001°, 150.56° | observed 1:09:56 |
| 2 | 30 before retime, about 31 to 32 after | 2.2934, 2.6894, 2.354 | 69.927°, 0.000001°, 153.21° | observed 1:09:20 (frame 30) |
| 3 | 60 before retime, about 63 after | 2.2291, 2.5622, 2.302 | 69.927°, 0.000001°, 153.21° | observed 1:09:41 (frame 60) |
| 4 | about 95 before retime, about 100 after | 1.7003, 1.4549, 2.0528 | 69.927°, 0.000001°, 153.21° | value observed held at frames 108, 147, 149; frame number is a ruler estimate |

- Retime: all keys scaled in the Timeline, header "ScaleX: 1.0491" (1:09:58), pivot inferred at frame 1 from the before and after key positions. Exact final frame numbers of keys 2 to 4 unknown.
- Key 3 was first a copy of key 2 (camera stopped between 30 and 60); the artist then moved the camera slightly at frame 60 so it keeps drifting (said ~1:09:35). Scale keyed 1, 1, 1 throughout.
- Interpolation type, lens, sensor and depth of field were not shown in range: unknown.
- Scene camera is `Camera` (Scene properties, 1:06:41).

### 3.5 Lighting

| Light | Type | Power | Colour | Shape / size | Flags | Position relative to subject |
|---|---|---|---|---|---|---|
| `Area` | Area | 50 W | white (1, 1, 1) | Square, Size 1 m, object scale 2.570, Spread 180° | Cast Shadow on, Multiple Importance on, Max Bounces 1024 | observed: horizontal, facing down, above the operating table over the doctor and the patient's legs. Location 0.50218, 0.050334, 2.2066 m at 1:11:08, then raised further by an unread amount; in Back Orthographic (1:11:20) it sits roughly half a metre above the doctor's head (visual estimate) |
| `Area.001` | Area (copy of `Area`) | 50 W | 1.000, 0.496, 0.003 (#FFBB0A) | same | Cast Shadow on, Multiple Importance off | observed 1:11:56: on the camera side of the table, higher than the camera, tilted so its axis runs down across the doctor's head toward the patient's torso. Numeric location and rotation unknown |

- Lights that existed before the range: `Point.001` in the "chain saw" collection, and two light datablocks counted on the "Collection" row (Outliner, 0:55:56). Their settings were not opened: unknown.
- World: `Old Village Building Housetop.001`, Background strength 1.000, colour input linked to a node that was not opened.
- Before and after: rendered view at 1:10:46 is dim and bluish; at 1:11:56 walls, floor tiles and both figures are clearly lit with a warm cast.

### 3.6 Chain vibration (secondary motion)

- Object `chain_blade`, mesh `Cube.006`, shape keys `Basis` and `Key 1` (Relative).
- `Key 1` is the chain scaled a few percent about the 3D cursor placed at the rear end of the loop, with the rear end left unselected. Net scale unknown (four readouts between 0.9762 and 1.0140).
- Keys on `Key 1` Value: 0.000 at frame 65, 1.000 at frame 70, repeated by duplication to 16 keys, then stretched in time to span frames 65 to about 149. Alternation 0, 1, 0, 1 … is inferred from the duplication of the first pair. Interpolation not shown.
- No other secondary motion (no noise modifier, no object shake) was added in range.

### 3.7 Render and output settings (1:20:00 to 1:20:54)

| Panel | Setting | Value |
|---|---|---|
| Render | Render Engine / Feature Set / Device | Cycles / Supported / GPU Compute; Open Shading Language off |
| Sampling > Viewport | Noise Threshold / Max Samples / Min Samples / Denoise | on, 0.1000 / 1024 / 0 / off |
| Sampling > Render | Noise Threshold | on, changed 0.0100 to 0.1000 |
| | Max Samples | changed 4096 to 512 |
| | Min Samples / Time Limit | 0 / 0 s |
| | Denoise | on; Denoiser changed OpenImageDenoise to OptiX; Passes Albedo and Normal (before the change: Prefilter Accurate, Quality High, Use GPU off) |
| Other panels | Simplify, Motion Blur | checkboxes off (1:20:15) |
| Performance | Threads Mode | Auto-Detect (12) |
| | Memory | Use Tiling on, Tile Size 2048 |
| | Acceleration Structure | Use Spatial Splits off, BVH Time Steps 0, Use Curves BVH on, Use Compact BVH off |
| | Final Render | Persistent Data on (already ticked when the panel opens at 1:20:20; said ~1:20:20 to turn it on) |
| | Viewport | Pixel Size Automatic |
| Format | Resolution / % / Aspect | 1080 x 1920 / 100 % / 1.000, 1.000 |
| | Render Region / Crop to Render Region | on / off |
| | Frame Rate | 30 fps |
| Frame Range | Start / End / Step | 1 / 150 / 1 |
| Output | Path | `E:\How to create Zack D films\render sequence\scene 2\` |
| | File Format / Color / Depth / Compression | PNG / RGBA / 8 / 15 % |
| | Saving | File Extensions on, Cache Result off; Image Sequence "Overwrite" ticked (partly cut off) |

Light Paths, Film, Color Management panels were not opened in range: unknown. The actual render was not started in range.

### 3.8 Clothing change

- Same mesh throughout: `Basic_T_shirts`. No new garment, no Cloth, no Shrinkwrap, no Data Transfer or weight transfer in this range. The gown is the T-shirt with its hem pulled toward the feet using proportional editing, then hand-fixed where the body poked through.
- The mesh keeps its `DEF-…` vertex groups, so it stays bound to the patient rig (inferred from the vertex-group list and the fact that it is edited in place).
- Material: Diffuse image used only as a factor for a black-to-blue Color Ramp, Normal image through a Normal Map node.

```
Basic_T_shirts_Diffuse (Image, sRGB) .Color -> Color Ramp .Fac
Color Ramp (RGB, Linear; 0.000 black, 1.000 #495EFF) .Color -> Principled BSDF .Base Color
Basic_T_shirts_Normal (Image, Non-Color) .Color -> Normal Map (Tangent Space, 1.000) .Color
Normal Map .Normal -> Principled BSDF .Normal
Principled BSDF (Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000) -> Material Output .Surface
```

## 4. bpy sketches

All sketches target Blender 4.3. None was executed for this analysis.

**4.1 Cut with a red interior** (confidence: high for the modifier and material calls; the slot-order behaviour is the part to test)

```python
import bpy
body   = bpy.data.objects["CC_Base_Body"]
cutter = bpy.data.objects["cutter"]            # thickened copy of the saw bar, parented with the saw

mat = bpy.data.materials.new("cut_surface"); mat.use_nodes = True
p = mat.node_tree.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value = (0.33, 0.0, 0.002, 1.0)   # screen hex #9B0007; red channel not read exactly
p.inputs["Metallic"].default_value = 0.674
p.inputs["Roughness"].default_value = 0.5

body.data.materials.append(mat)
bpy.context.view_layer.objects.active = body
body.active_material_index = len(body.material_slots) - 1
for _ in range(len(body.material_slots) - 1):
    bpy.ops.object.material_slot_move(direction='UP')            # ends in slot 0, as in the video

mod = body.modifiers.get("Boolean") or body.modifiers.new("Boolean", 'BOOLEAN')   # must sit after Armature
mod.operation, mod.operand_type, mod.solver, mod.object = 'DIFFERENCE', 'OBJECT', 'EXACT', cutter

cutter.display_type = 'BOUNDS'
cutter.hide_set(True)          # what the artist did (viewport only)
cutter.hide_render = True      # not done in the video; needed if the slab must not render
```

**4.2 Painted mask and leg material** (confidence: high for nodes; attribute type and domain are my choice, not read)

```python
me = body.data
ca = me.color_attributes.get("Attribute") or me.color_attributes.new("Attribute", 'FLOAT_COLOR', 'POINT')
for i, v in enumerate(me.vertices):
    ca.data[i].color = (1.0, 0.01, 0.0, 1.0) if is_lower_leg(v) else (0.0, 0.0, 1.0, 1.0)   # is_lower_leg: your own test

nt = bpy.data.materials["Std_Skin_Leg"].node_tree; N, L = nt.nodes, nt.links
bsdf = N["Principled BSDF"]; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
dark = N["Overcast Cloudy Sky"]                 # pasted group node; any emission or dark shader can stand in
attr = N.new("ShaderNodeVertexColor"); attr.layer_name = "Attribute"
sep  = N.new("ShaderNodeSeparateColor")
mix  = N.new("ShaderNodeMixShader")
L.new(attr.outputs["Color"], sep.inputs["Color"])
L.new(sep.outputs["Red"],    mix.inputs["Fac"])
L.new(bsdf.outputs["BSDF"],  mix.inputs[1])
L.new(dark.outputs[0],       mix.inputs[2])
L.new(mix.outputs["Shader"], out.inputs["Surface"])
```

**4.3 Camera keys** (confidence: high; frames of keys 2 to 4 are estimates)

```python
from math import radians
cam = bpy.data.objects["Camera"]
keys = [(1,   (2.7125, 3.0413, 2.5017), 150.56),
        (31,  (2.2934, 2.6894, 2.3540), 153.21),
        (63,  (2.2291, 2.5622, 2.3020), 153.21),
        (100, (1.7003, 1.4549, 2.0528), 153.21)]
for f, loc, rz in keys:
    cam.location = loc
    cam.rotation_euler = (radians(69.927), 0.0, radians(rz))
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
```

**4.4 Lights** (confidence: high for data properties; placement numbers below are placeholders because the final transforms were not readable)

```python
def area(name, color, loc, rot, mis=True):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy, d.shape, d.size, d.color, d.spread = 50.0, 'SQUARE', 1.0, color, radians(180)
    d.cycles.max_bounces = 1024
    d.cycles.use_multiple_importance_sampling = mis
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = loc, rot, (2.57, 2.57, 2.57)
    return o
top  = area("Area",     (1.0, 1.0, 1.0),       (0.50218, 0.050334, 2.4), (0, 0, 0))          # Z above 2.2066, exact value unknown
warm = area("Area.001", (1.0, 0.496, 0.003),   (2.0, 0.05, 3.0), (0, radians(45), 0), mis=False)   # placeholder transform
```

**4.5 Chain vibration** (confidence: high for the API; scale factor and pivot are approximations)

```python
ch = bpy.data.objects["chain_blade"]
if not ch.data.shape_keys: ch.shape_key_add(name="Basis")
k = ch.shape_key_add(name="Key 1")
pivot = min((v.co for v in ch.data.vertices), key=lambda c: c.y).copy()   # rear end of the loop; pick the right axis
for i, v in enumerate(ch.data.vertices):
    k.data[i].co = pivot + (v.co - pivot) * 0.99                           # net factor not readable, within a few percent
start, end, n = 65, 149, 16
for j in range(n):
    k.value = float(j % 2)
    k.keyframe_insert("value", frame=round(start + j * (end - start) / (n - 1)))
```

**4.6 Gown from the T-shirt** (confidence: medium; reproduces the look, not the exact drags)

```python
import bmesh
from mathutils import Vector
sh = bpy.data.objects["Basic_T_shirts"]; me = sh.data
bm = bmesh.new(); bm.from_mesh(me)
axis = Vector((1, 0, 0))                          # world X at the patient's rest pose in the video; convert to local if needed
hem  = max(v.co.dot(axis) for v in bm.verts)   # hem end of the shirt; use min() if the patient lies the other way
for v in bm.verts:
    d = abs(v.co.dot(axis) - hem)
    w = max(0.0, 1.0 - d / 0.5645) ** 2            # smooth-ish falloff, radius read from the header
    v.co += axis * 0.48 * w                        # 0.48 to 0.59 m read mid-drag
bm.to_mesh(me); bm.free()
```

Then check from the camera for skin poking through and push those faces outward by 1 to 3 cm.

**4.7 Shirt material** (confidence: high)

```python
nt = bpy.data.materials["Basic_T_shirts"].node_tree; N, L = nt.nodes, nt.links
diff, bsdf = N["Basic_T_shirts_Diffuse"], N["Principled BSDF"]      # node names may differ; labels read from the header bars
ramp = N.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp.color_ramp.elements[1].color = (0.066, 0.111, 1.0, 1)
L.new(diff.outputs["Color"], ramp.inputs["Fac"])
L.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
```

**4.8 Render and output** (confidence: high)

```python
s = bpy.context.scene; c = s.cycles; r = s.render
r.engine = 'CYCLES'; c.device = 'GPU'
c.use_adaptive_sampling = True; c.adaptive_threshold = 0.1; c.samples = 512; c.adaptive_min_samples = 0; c.time_limit = 0
c.use_denoising = True; c.denoiser = 'OPTIX'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'   # OPTIX needs an NVIDIA RTX GPU
c.use_auto_tile = True; c.tile_size = 2048
r.use_persistent_data = True; r.use_motion_blur = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 30; s.frame_start, s.frame_end, s.frame_step = 1, 150, 1
r.filepath = "//render sequence/scene 2/"
im = r.image_settings; im.file_format, im.color_mode, im.color_depth, im.compression = 'PNG', 'RGBA', '8', 15
```

## 5. Pitfalls the artist hits or warns about

1. **First cutter fails** (said ~0:56:44; observed 0:57:02 to 0:57:05). The box `blade` gave a bad cut and was deleted; a thickened copy of the real saw bar replaced it. The thin bar itself was tried for a moment (0:57:29) before the copy was made.
2. **Cutter visibility** (0:59:04, 1:06:48, 1:13:03, 1:21:49). Only the viewport eye is switched off; the render icon stays on in every frame I read, although the narrator says it will not render. Alt+H at ~1:06:41 brings the cutter back and it has to be hidden again at about 1:12:10.
3. **Cutter too small for the camera view** (said ~1:10:19; observed 1:10:24 to 1:10:36). The cut was incomplete until the cutter was scaled to Z 1.125 and nudged.
4. **Node paste fails once** (1:03:12). "The internal clipboard is empty" after Ctrl+V; the copy had to be repeated.
5. **Wrong node** (1:03:48). A generic "Attribute" node was added first; "Color Attribute" is the one used.
6. **Mask does not match the cut** (1:05:30). The dark area had to be repainted after checking a late frame.
7. **Camera stalls between keys** (said ~1:08:10 to 1:09:35). Two identical keys made the camera stop; a small extra move at the middle key fixes it.
8. **Properties do not update during playback** (1:10:01 to 1:10:05). The Transform panel keeps old values while frames advance because "Properties and Sidebars" is off in the Playback popover (1:07:15).
9. **Metallic on blood** (said ~1:12:31). Used here only to darken; the narrator says it is not correct practice.
10. **Shape-key vibration is a shortcut** (said ~1:15:06). Quick, average result; the narrator says it can be skipped.
11. **Multiple Importance off on the warm light** (1:11:30 to 1:11:34). The box is unticked without comment; possibly accidental.
12. **Gown clipping** (1:17:37 onward). Stretching the hem leaves the body poking through; fixed by hand and only where the camera sees it.
13. **Unsaved file**. The title bar reads "(Unsaved)" for the whole range; the save happens at 1:21:46.

## 6. Open questions

| Question | Where a second look should go |
|---|---|
| Final location and rotation of `Area` and `Area.001` | Object tab is never shown after 1:11:08. Try 1:11:16 to 1:11:22 and 1:11:50 to 1:12:10 frame by frame, or estimate from the Back Orthographic view at 1:11:56 |
| Boolean Solver Options (Materials mode, Self Intersection, Hole Tolerant) | Panel stays collapsed 0:55:56 to 0:57:46; may be open in the earlier segment |
| Was the Sync mode really changed to Frame Dropping | 1:07:15 to 1:07:20, Playback popover |
| How the blue fill was done (stroke at speed or a fill command) | 1:00:30 to 1:00:32 at 0.1 s steps |
| Colour attribute domain and type | Data tab > Color Attributes is never expanded in range; check the earlier part that first uses the method |
| Final value of each of the four `Overcast Cloudy Sky` colours and the inputs below Roughness | 1:04:34 to 1:05:08 at 0.5 s steps; node scrolled, inputs below Roughness never on screen |
| Net scale of shape key `Key 1` and which scale steps were confirmed | 1:14:20 to 1:14:36 at 0.5 s steps |
| Exact frames of camera keys 2 to 4 and of the 16 shape-key keys after retiming | 1:10:05 to 1:10:10 and 1:16:14 to 1:16:27; no key is clicked afterwards, so only ruler estimates exist |
| Exact gown move distance and the scale and rotation that follow | 1:17:09 to 1:17:23 at 0.5 s steps |
| Whether Persistent Data was toggled or already on | 1:20:17 to 1:20:21 |
| Settings of the pre-existing lights and the world texture | Outside this range |
| Red channel of the final cut colour | 1:12:25 to 1:12:28 (tooltip covers the field) |

## 7. Analyst notes (my own knowledge, not from the video)

- Why slot 1 turns the cut red: with the Exact solver, faces that come from the operand keep the operand's material index when the modifier's Materials option is "Index Based", so faces from a cutter whose faces use index 0 pick up whatever sits in slot 0 of the body. That matches what the artist does, but the option was never shown, so treat it as an explanation to test, not a reading.
- The Boolean sits after the Armature modifier, so the cut is computed on the posed body every frame with the Exact solver. On a dense character mesh this is slow per frame and can flicker if the cutter grazes the surface; the artist's fix of making the cutter thicker and taller is the usual cure.
- Because the cutter keeps the bar material and stays render-enabled, a thickened bar will render around the real one unless `hide_render` is set. In Cycles a render-hidden object still works as a Boolean operand.
- A vertex-colour mask painted at frame 1 moves with the mesh, but new faces made by the Boolean get interpolated or default colours; that is harmless here because the cut faces use the red material.
- OptiX denoising and "GPU Compute" as shown imply an NVIDIA RTX card; on other hardware use OpenImageDenoise, which is what the file had before the change.
- Noise Threshold 0.1 with 512 samples is a fast, noisy setting that leans on the denoiser; expect soft detail in dark corners and possible frame-to-frame shimmer in a 150-frame sequence.
- "Render Region" being ticked matters only if a region was drawn in the camera view; if one exists, part of the frame will be left empty.
- The shape-key trick scales the chain about one end, so it reads as a length pulse, not as chain travel. For a house pipeline a looping offset of a chain texture or an array along a curve would give real travel; that is outside what this tutorial shows.
