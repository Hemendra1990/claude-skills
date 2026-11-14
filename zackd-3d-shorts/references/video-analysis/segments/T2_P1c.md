# T2_P1c: frostbite and black-leg shaders, effect animation, fog, render

## 1. Header

- **Video:** `GqVpTZ6SlDA`, part 1 of 8 ("man freezes legs" vertical short; the reference open in the artist's browser at 0:43:39 to 0:43:42 is a YouTube Short titled "Man Freezes Legs For Insurance Fraud" by @zackdfilms).
- **Range analysed:** 0:40:28 to 1:08:11 (end). Chapters: Frostbite shader, Black leg shader, Animating the effects, Adding fog and rendering.
- **Blender version: 4.3.2**, confirmed in this range. observed: title bar "* (Unsaved) - Blender 4.3.2" at 0:40:36 and "scene 1 [E:\How to create Zack D films\blender\scene 1.blend] - Blender 4.3.2" at 1:06:56; status bar "4.3.2" in every full frame.
- **Times:** every time below is a `grab.py` time (true video time) unless marked "sheet label" (contact-sheet labels run 5 s early).
- **Scene facts read in this range:** frame range Start 1, End 180 (timeline, 0:40:36); 30 fps (Output panel, 1:07:25); character body object `Body` (mesh `Body`, material `Bodymat`) in collection `character`; vertex groups named `mixamorig:Ri...` (Mixamo rig); body image textures `Remy_Body_Diffuse`, `Remy_Body_Specular`, `Remy_Body_Normal`, `Remy_Body_Gloss` (Mixamo "Remy"). Lights in `character`: `Area`, `Point.001`, `Sun`.
- **Add-ons and asset sources seen:**
  - **BlenderKit** asset bar in the 3D viewport header: material search "cloud" (0:44:36, "Found 44 results") and "fog" (1:03:50 to 1:03:59). observed.
  - BlenderKit material **"Overcast Cloudy Sky"** by Paco Salas (0:44:42, asset tooltip). observed.
  - BlenderKit material **"Ground Fog"** (material name in Shader Editor header, 1:04:07). Author line partly legible ("...Metropolis"), not reliably readable.
  - **Node Wrangler**: said at about 0:51:25 to 0:51:45 (Ctrl+T); the Texture Coordinate + Mapping pair appears in one step at 0:51:39. Not seen in Preferences.
  - On-screen key and mouse overlay in the 3D viewport (some screencast-keys add-on). observed throughout.
  - inferred from UI: "FaceBuilder Head" entry in Add > Mesh (0:52:07) means KeenTools FaceBuilder is installed; a `CameraShakify.v2` collection in the Outliner (0:52:16) comes from the Camera Shakify add-on used before this range.

## 2. Timestamped table

Grades: **obs** = read in a frame, **said** = narration only, **inf** = inferred, **unk** = unknown.

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 0:40:36 to 0:41:00 | Select `Body`, isolate it (local view) | 3D viewport | obs: header "(1) character \| Body", viewport label "(Local)" from 0:41:16; said: "/" key for local view (0:40:43) | Only the skin mesh is shown: head, forearms, lower legs, waist strip. Parts under clothes do not exist in the Mixamo mesh (said 0:40:43; obs 0:41:12) |
| 0:41:12 to 0:41:16 | Switch mode to Vertex Paint (first opens Texture Paint by mistake) | Mode menu | obs: mode menu at 0:41:12, "Vertex Paint" at 0:41:16 | Paint mode on `Body` |
| 0:41:16 to 0:41:50 | Paint the whole body blue | Vertex Paint, brush "Paint Hard" | obs: Blend Mix, Radius 50 px, Strength 1.000 (0:41:16); colour picker RGB 0,0,1, Hex #0000FF (0:41:29, 0:41:49). Picker passed through #FF0000 and #FF00FF on the way (0:41:23 to 0:41:28) | Whole mesh blue by brush strokes (obs 0:41:43 to 0:41:47). No "Set Vertex Colors" fill was seen |
| 0:41:50 to 0:42:20 | Paint the affected area red | same brush | obs: red swatch at 0:41:53 (hex shown #FF0000 at 0:41:23 to 0:41:26); red on the lower half of ONE lower leg only (0:42:22) | Red = affected, blue = unaffected |
| 0:42:20 to 0:42:30 | Soften the edge | Vertex Paint, brush "Blur" | obs: Radius 50 px, Strength 1.000, Shift held (0:42:22) | Red to blue gradient band on the shin |
| about 0:42:45 (sheet label 0:42:40) | Left viewport to Rendered shading | 3D viewport | obs on sheet only | Rendered preview on the left for the rest of the segment |
| 0:43:02 | Lower area switched Timeline -> Shader Editor | Editor type menu | obs: menu with Shader Editor highlighted (0:43:00 crop) | `Bodymat` graph visible |
| 0:43:47 to 0:43:52 | Delete unused `Remy_Body_Gloss` image node | Shader Editor | obs: node selected 0:43:47, gone 0:43:52, key overlay "Delete" | Roughness stays a plain value 0.553 |
| 0:43:58 to 0:44:22 | Add a UV Sphere as a material test ball | 3D viewport, Shift+A | obs: Add menu 0:44:02, object `Sphere.004` 0:44:22 | Preview ball beside the bike |
| 0:44:22 to 0:44:43 | BlenderKit search "cloud", pick "Overcast Cloudy Sky", drop on the sphere | BlenderKit asset bar | obs: search text "cloud", "Found 44 results" (0:44:36); asset name and author (0:44:42); "Getting download URL" | Sphere gets material `Overcast Cloudy Sky` (0:44:57) |
| 0:44:57 to 0:45:12 | Inspect the downloaded material | Shader Editor | obs: one group node + Material Output; all defaults read (section 3.2) | |
| 0:45:12 to 0:45:28 | Copy the group node from the sphere material, paste into `Bodymat` | Shader Editor | said: Ctrl+C (0:44:51 to 0:45:15); obs: "Ctrl + V" overlay 0:45:28; group user count shows 2 | Group node in `Bodymat` |
| 0:45:28 to 0:45:52 | Add Mix Shader between Principled BSDF and Material Output | Shader Editor | obs: Fac 0.500; Shader(1) <- Principled BSDF, Shader(2) <- group "Emission"; out -> Surface (0:45:52) | Frost pattern at 50 % over the whole body (said 0:45:15 to 0:45:37) |
| 0:45:56 to 0:46:14 | Mask with the painted colour | Shader Editor: Color Attribute + Separate Color | obs: Color Attribute (name field empty) Color -> Separate Color (RGB) Color; Red -> Mix Shader Fac (0:46:03, 0:46:14) | Frost only where the paint is red |
| 0:46:20 to 0:47:15 | Repaint the mask while watching the render | Vertex Paint | obs: Blur 50 px / 1.000 (0:46:27); Paint Hard blue (0:46:41); Paint Hard red (0:46:52) | Tighter red area, blurred edge |
| 0:47:21 to 0:47:44 | Tune the frost pattern | Group node inputs | obs: Global Scale 1.000 -> 5.400 (drag) -> 5.300; X Aspect Ratio 1.000 -> 1.800; Y Aspect Ratio 1.000 -> 4.300 -> 4.600 (final values at 0:47:39.6 and 0:47:44) | Finer, streaked pattern. "First material ready" (said 0:47:51) |
| 0:48:37 | Copy/paste the whole skin cluster (3 image nodes, Normal Map, Principled BSDF) | Shader Editor | obs: pasted cluster below, "Auto-offset direction: right" header | Second copy of the plain skin shader |
| 0:48:47 to 0:48:58 | Trial: duplicate Mix Shader and group, then undo | Shader Editor | obs: "Shift + D x2" (0:48:47); "Ctrl + Z x4" (0:48:58) | Discarded |
| 0:49:04 to 0:49:08 | Duplicate the group node as a backup | Shift+D | obs: second group node parked left (0:49:04, 0:49:08); group users 3 | One copy stays frostbite, the other becomes black leg |
| 0:49:19 to 0:49:38 | Darken the copy still wired to the Mix Shader | Group node colour swatches | obs: Color 3 from #7491A9FF (R 0.174 G 0.285 B 0.397) to #080B0CFF (R 0.003 G 0.003 B 0.004) at 0:49:19 to 0:49:24; Color 2 from #1E6291FF (R 0.013 G 0.123 B 0.283) to #161F49FF (R 0.008 G 0.014 B 0.067) at 0:49:26 to 0:49:33 | Leg turns dark navy in the preview: the "black leg" shader |
| 0:49:40 to 0:50:08 | Park the black version; rewire the frostbite version | Shader Editor | obs: "Delete" overlay 0:49:52; "Shift + D" 0:50:00; a bright group node again feeds Mix Shader A at 0:50:04 to 0:50:08 | Mix Shader A = skin + frostbite again; dark group node waits unconnected |
| 0:50:12 to 0:50:46 | Rearrange: "normal skin" cluster and "frostbite skin" cluster | Shader Editor | obs (layout only) | |
| 0:50:54 to 0:51:09 | Add Mix Shader B (transition), then a Color Ramp into its Fac | Shader Editor | obs: Shader(1) <- plain-skin Principled BSDF, Shader(2) <- Mix Shader A, Fac <- Color Ramp Color (0:51:09) | Animatable blend between clean skin and vertex-masked frost |
| 0:51:12 to 0:51:36 | Add Gradient Texture, Noise Texture, Mix (colour) in front of the ramp | Shader Editor, Shift+A search | obs: search "gra" 0:51:12; nodes and links at 0:51:57 (section 3.4) | Gradient with noisy edge |
| 0:51:39 to 0:51:57 | Ctrl+T on the Gradient Texture; move the link from Generated to Object | Node Wrangler | obs: Texture Coordinate + Mapping appear 0:51:39; link dragged to "Object" 0:51:50; final 0:51:57 | Gradient is driven by an object's space |
| 0:52:07 to 0:52:22 | Add Empty (Plain Axes), rename `frost bite` | 3D viewport Shift+A; Outliner | obs: Display As Plain Axes, Size 1 m (0:52:16); name "frost bite" (0:52:22); it is in collection `character` | Driver object |
| 0:52:27 | Set Texture Coordinate > Object = `frost bite` | Shader Editor | obs: Object field "fro..." (0:52:27) | Gradient follows the empty |
| 0:52:44 to 0:53:23 | Find an orientation that works | 3D viewport | obs: moves (e.g. "Dy: -1.646 m" 0:52:44); key overlay "R, Numpad 9, Numpad 0, Numpad Enter" in Back Orthographic (0:52:59 to 0:53:01); later "R, Numpad 1, Numpad 8, Numpad 0, Numpad Enter", header "180°" (0:53:16.8 to 0:53:18); several "G Z" moves | Moving the empty up brings the frost in, moving it down removes it (said 0:53:14 to 0:53:35; obs in preview 0:53:26 vs 0:53:38) |
| 0:54:00 to 0:54:07 | Color Ramp interpolation Linear -> Constant, drag white stop | Color Ramp | obs: menu Ease / Cardinal / Linear / B-Spline / Constant (0:54:00); "Const..." and stop 1 Pos 0.604 (0:54:07.5) | Hard edge, removes the grey noise haze he complained about (said 0:53:35 to 0:53:55) |
| 0:54:39 to 0:54:48 | Interpolation -> Ease, set both stops | Color Ramp | obs: Ease; stop 1 (white) Pos 0.815 (0:54:44); stop 0 (black) Pos 0.458 (0:54:45 to 0:54:48) | Soft but narrow transition band |
| 0:55:44 to 0:56:02 | Go to frame 40 (camera has finished zooming on the leg), key the empty | Timeline, 3D viewport | obs: frame 39 -> 40 (0:55:44 to 0:55:47); name turns yellow at frame 40 (0:56:00); said: "press I" (0:55:44) | Key 1 at frame 40, empty low |
| 0:56:11 to 0:56:27 | Frame 70, move empty up along Z, key | 3D viewport G Z, I | obs: frame 70 (0:56:11); header "D: 1.282 m ... along global Z" (0:56:17), "1.531 m" (0:56:19), last readable "(1.359 m) along global Z" (0:56:19.8); name yellow at 0:56:25.8; timeline keys at 40 and 70 (0:56:30) | Key 2 at frame 70, empty about 1.36 m higher. Frost wipes up the leg over 30 frames = 1 s (said 0:56:06) |
| 0:56:39 to 0:56:54 | "Refresh" the shader by unplugging and replugging links | Shader Editor | obs: Mix Shader -> Surface link dragged off and back (0:56:42 to 0:56:45); lower Shader input replugged, "Ctrl + Z" overlay (0:56:48 to 0:56:54) | Preview shows the frost again (pitfall 5.4) |
| 0:57:28 to 0:57:34 | Duplicate Mix Shader B -> Mix Shader C after it; plug the dark group node | Shift+D | obs: "Shift + D" 0:57:28; Mix C Shader(1) <- Mix B, Shader(2) <- dark group "Emission", out -> Material Output (0:57:34) | Black layer on top of everything |
| 0:57:40 to 0:57:50 | Duplicate the whole mask chain, plug its Color Ramp into Mix C Fac | Shift+D | obs: copied Texture Coordinate, Mapping, Gradient, Noise, Mix, Color Ramp selected (0:57:44); ramp Color -> Mix C Fac (0:57:50) | Second, independent wipe mask |
| 0:57:58 to 0:58:02 | Duplicate the empty, rename `black leg` | 3D viewport Shift+D; Outliner | obs: "Duplicate Objects" panel 0:57:58.5; object `frost bite.001` being renamed "black l..." (0:58:02); Outliner `black leg` afterwards | Second driver, with a copy of the animation (Action `frost biteAction.001`, obs 0:59:48) |
| 0:58:18 | Texture Coordinate (copy) > Object = `black leg` | Shader Editor | obs: Object field "bl..." (0:58:18) | |
| 0:58:41 to 0:58:47 | Shift the black-leg keys 30 frames later | Timeline, box select + G | obs: header "DeltaX: 25.00 (65.0000)" (0:58:46), "DeltaX: 30.00 (70.0000)" (0:58:47); keys at 70 and 100 (0:58:57) | Black wipe starts when the frost wipe ends |
| 0:59:13 to 0:59:28 | Narrow the black ramp | Color Ramp (copy) | obs: stop 0 Pos 0.720 (0:59:18), 0.673 (0:59:23) | Still covers the whole leg (said 0:58:55 to 0:59:18) |
| 0:59:33 | Split a third area (Dope Sheet / Timeline) between viewport and Shader Editor | UI | obs | Avoids switching editors (said 0:59:18 to 0:59:41) |
| 1:00:13 to 1:00:34 | Diagnose: ramp -> Constant, bypass Noise and Mix | Shader Editor | obs: "Const...", stop 1 Pos 0.716 (1:00:18 to 1:00:34); Gradient Texture Color -> Color Ramp Fac directly, Mix node left with only Noise Color -> B (1:00:34) | He sees that the gradient runs sideways on this empty, not up and down (said 1:00:28 to 1:00:48) |
| 1:00:23 to 1:00:53 | Move `black leg` empty freely at frame 117 | 3D viewport G | obs: header "Dz: -0.1531 m (0.5206 m)" (1:00:23), "(0.9798 m)" (1:00:38), "(3.81 m)" (1:00:43); not keyed at 117 | Exploration only |
| 1:00:56 to 1:01:03 | Frame 100: lower the empty along Z, key it | G Z, I | obs: frame 100, name yellow; header "...593 m) along global Z" (1:00:58 to 1:00:59.6); key overlay "I" (1:01:02.8) | Black wipe stops below the frost line ("so it will not move further upward", said 1:00:48 to 1:01:11) |
| 1:01:21 to 1:01:36 | Black ramp back to Ease, final stops | Color Ramp (copy) | obs: Ease; stop 1 (white) Pos 0.716 (1:01:21); stop 0 (black) 0.636 (1:01:26) then **0.611** (2x zoom of 1:01:33 and 1:02:36). Noise and Mix stay bypassed (1:02:36) | Smooth edge on the black layer |
| 1:01:40 to 1:01:52 | Remove white specks in the black layer | Dark group node, Color 4 | obs: Color 4 from #D2D2D2FF (0.642, 0.642, 0.642) to #4E4E4EFF, #2E314EFF, final **#02004EFF** (R 0.000704, G 0.000, B 0.076) at 1:01:40.6 to 1:01:45.8 | Leg reads dark blue-black (preview 1:02:36 sheet-level) |
| 1:02:44 to 1:03:04 | Frame 1, delete the test sphere | 3D viewport | obs: `Sphere.004` still listed 1:02:44, gone 1:03:04; said 1:02:35 | Clean scene |
| 1:03:11 to 1:03:45 | Add a Cube, scale it to enclose the whole set | Shift+A > Mesh > Cube; S, G, S Y | obs: "Add Cube" 1:03:14.5; header "Scale X: 3.9312 Y: 3.9312 Z: 3.9312" (1:03:14.5), "Z: 5.2263" (1:03:15) while dragging; "S, Y" overlay (1:03:25); object `Cube` / mesh `Cube.003` in `character` | Box around road, bike, rider. Rendered view goes dark because the default grey cube blocks the world light (obs 1:03:47; said 1:03:41) |
| 1:03:50 to 1:04:07 | BlenderKit search "fog", pick first result, apply to the cube | BlenderKit asset bar | obs: search "fog" 1:03:53; thumbnail picked 1:03:59.5; material `Ground Fog` on `Cube` (1:04:07) | Light comes back, haze in the valley (obs preview 1:04:42) |
| 1:04:12 to 1:04:23 | Inspect the fog graph | Shader Editor | obs: section 3.6 | |
| 1:04:33 to 1:04:42 | Try lowering the Area light | Light properties | obs: Area light, Power 20 W, Square, Size 1 m, Max Bounces 1024, Cast Shadow on (1:04:33); Power 0 W (1:04:39); "Ctrl + Z" overlay (1:04:42) | Not the cause of the white-out; undone |
| 1:04:50 to 1:05:10 | Thin the fog with the Color Ramp | Fog Color Ramp | obs: stop 0 (black) 0.262 (1:04:50), 0.175 to 0.189 (1:05:03), 0.196 (1:05:10); stop 1 (white) 0.545 -> 0.600 -> 0.756 -> 0.865 -> **0.862** (1:05:05.4 to 1:05:07.8) | Less white-out |
| 1:04:57 to 1:05:37 | Reposition, rescale, tilt the fog cube | 3D viewport Front Orthographic, G Z / S / S Z / R | obs: "D: 8.492 m (8.492 m) along global Z" (1:04:57); "D: -0.3538 m" (1:05:17); "Scale X: 1.0000 ..." start of a resize (1:05:22); "Rotate" panel and a slightly tilted cube (1:05:37) | Fog layer sits low behind the rider |
| 1:05:38 to 1:05:50 | Fog ramp interpolation Linear -> Ease; final black stop | Fog Color Ramp | obs: Ease; stop 0 Pos **0.178** (1:05:39.5 to 1:05:50) | Softer fog falloff |
| 1:06:02 | Area light down | Light properties | obs: Power **10 W** (1:06:02) | Skin less burnt out (said 1:05:37 to 1:05:57) |
| 1:06:13 to 1:06:34 | Close gaps in the ground where fog glow leaks through | 3D viewport, G Z + arrow keys | obs: frame 166, `Dirt Road (Photoscanned).008`, "D: -0.02215 m" then "+0.02215 m" (1:06:13, 1:06:19); frame 175, `Snow Mountain.013`, "D: -0.0886 m (0.0886 m) along global Z", overlay "Down Arrow x10, Return" (1:06:31 to 1:06:34) | Mountain piece lowered about 9 cm |
| 1:06:37 to 1:06:56 | File > Save As | File browser | obs: folder `E:\How to create Zack D films\blender\`, name typed "scene ..." (1:06:49); title bar "scene 1.blend" (1:06:56) | `scene 1.blend` saved |
| 1:06:58 to 1:07:23 | Cycles render settings | Render properties | obs: section 3.8 | |
| 1:07:25 to 1:07:57 | Output settings and folder | Output properties, file browser | obs: section 3.8; path `E:\How to create Zack D films\render sequence\scene 1\` (1:07:52), field shows "E:\How to creat...uence\scene 1\" (1:07:57) | PNG sequence target |
| 1:08:02 to 1:08:10 | Save, then Render > Render Animation | Render menu | obs: title bar without asterisk (1:08:02); "Blender Render" window, "Frame:1 \| Time:00:16.16 \| Remaining:01:07.02 \| Mem:882.97M, Peak:1032.90M \| Scene, ViewLayer \| Sample 41/256" (1:08:10) | Animation render running; video ends |

## 3. Per-technique notes

### 3.1 Mask of the affected area: vertex colour, not vertex groups

- Method (obs 0:41:16 to 0:42:22, 0:46:27 to 0:46:52): **Vertex Paint** on the `Body` mesh. Whole mesh painted pure blue (#0000FF), affected lower leg painted pure red (#FF0000), border softened with the **Blur** brush. Brushes: "Paint Hard" (Mix, Radius 50 px, Strength 1.000) and "Blur" (Radius 50 px, Strength 1.000).
- Only **one** lower leg received red (obs 0:42:22, 0:46:41): the one facing the camera.
- Read in the shader with a **Color Attribute** node whose name field is **empty** (obs 0:46:03, 0:46:14), then **Separate Color (RGB) > Red** into Mix Shader Fac. Blue is never used; it only guarantees Red = 0 off the leg.
- The Mixamo vertex groups (`mixamorig:...`) are visible in the Data tab the whole time but are **not** used for the mask (obs). Weight Paint is not used (the artist says vertex paint resembles weight paint but is a different tool, 0:41:27).
- unk: the colour attribute's name, domain and data type. The Color Attributes panel stays collapsed in every frame opened.

### 3.2 BlenderKit group node "Overcast Cloudy Sky" (the frost pattern)

The downloaded material is a single group node into Material Output (obs 0:45:02 to 0:45:12). **The group was never opened; its internals are unknown.**

Outputs (obs): `Emission` (green shader socket), `Normal` (blue-violet vector socket). In the downloaded material `Emission -> Surface` and `Normal -> Displacement`. In `Bodymat` only `Emission` is used; `Normal` is left unconnected (obs 0:45:52).

Inputs and values:

| Input | As downloaded (0:45:07) | Frostbite copy (0:47:44, 0:49:17) | Black-leg copy (0:49:38, 1:01:52) |
|---|---|---|---|
| Clouds Position | 1.000 | 1.000 | 1.000 |
| Color 1 | dark navy swatch, value unk | unchanged | unchanged |
| Color 1 Position | 0.000 | 0.000 | 0.000 |
| Color 2 | #1E6291FF (R 0.013 G 0.123 B 0.283) | unchanged | **#161F49FF** (R 0.008 G 0.014 B 0.067) |
| Color 2 Position | 0.500 | 0.500 | 0.500 |
| Color 3 | #7491A9FF (R 0.174 G 0.285 B 0.397) | unchanged | **#080B0CFF** (R 0.003 G 0.003 B 0.004) |
| Color 3 Position | 0.750 | 0.750 | 0.750 |
| Color 4 | #D2D2D2FF (0.642 each) | unchanged | **#02004EFF** (R 0.000704 G 0.000 B 0.076) |
| Color 4 Position | 1.000 | 1.000 | 1.000 |
| Global Scale | 1.000 | **5.300** | 5.300 |
| X Aspect Ratio | 1.000 | **1.800** | 1.800 |
| Y Aspect Ratio | 1.000 | **4.600** | 4.600 |
| Z Aspect Ratio | 1.000 | 1.000 | 1.000 |
| Emission Strength | 0.700 | 0.700 | 0.700 |
| Distortion | 0.400 | 0.400 | 0.400 |
| Intensity | 0.700 | 0.700 | 0.700 |
| Roughness | 0.850 | 0.850 | 0.850 |
| Displacement | 0.025 | 0.025 | 0.025 |

All obs. The RGB numbers are the picker's linear values; the hex strings are what the picker displays. The Color 2 and Color 3 defaults were read when their pickers opened (0:49:19, 0:49:26), Color 4 at 1:01:40.6.

### 3.3 Original skin shader of `Bodymat` (as found, 0:43:02 to 0:43:47, 0:45:18, 0:51:37)

- `Remy_Body_Diffuse` Image Texture (Linear, Flat, Repeat, Single Image, Color Space sRGB) Color -> Principled BSDF **Base Color**. obs.
- `Remy_Body_Specular` Image Texture (Color Space Non-Color) Color -> an input inside the collapsed **Specular** panel of the Principled BSDF. obs for the link ending on the Specular panel row; exact socket unk.
- `Remy_Body_Normal` Image Texture (Non-Color) Color -> **Normal Map** (Tangent Space, UV map field empty, Strength reads 0.000 with an empty slider on a 5x zoom of 0:51:37) Normal -> Principled BSDF **Normal**. obs; the Strength value is low-legibility.
- `Remy_Body_Gloss` Image Texture: present but not linked to the BSDF, deleted at 0:43:52. obs.
- Principled BSDF: Metallic 0.040, Roughness 0.553, IOR 1.500, Alpha 1.000 (obs 0:43:02). Other panels collapsed, unk.

### 3.4 Final `Bodymat` graph (state at 1:02:36)

Three Mix Shaders in a chain. Sockets are listed top to bottom as Fac, Shader(1), Shader(2).

```
SKIN_A  = Principled BSDF  (copy pasted at 0:48:37, same three image nodes + Normal Map)
SKIN_B  = Principled BSDF  (the other copy of the same skin shader)
FROST   = group "Overcast Cloudy Sky", frostbite values      (output: Emission)
BLACK   = group "Overcast Cloudy Sky", black-leg values      (output: Emission)

Mix Shader A  (vertex-paint mask)          obs 0:45:52, 0:46:14, 0:50:08
    Fac        <- Separate Color (RGB).Red  <- Color Attribute.Color   (attribute name empty)
    Shader(1)  <- SKIN_B.BSDF
    Shader(2)  <- FROST.Emission

Mix Shader B  (frost wipe)                 obs 0:51:09
    Fac        <- Color Ramp F.Color
    Shader(1)  <- SKIN_A.BSDF
    Shader(2)  <- Mix Shader A.Shader

Mix Shader C  (black wipe)                 obs 0:57:34, 0:57:50
    Fac        <- Color Ramp K.Color
    Shader(1)  <- Mix Shader B.Shader
    Shader(2)  <- BLACK.Emission

Material Output.Surface <- Mix Shader C.Shader
```

Which of the two identical skin clusters feeds A and which feeds B was followed through node moves at 0:50:12 to 0:50:54; they are copies of each other, so the result is the same either way (inf).

**Frost wipe mask (chain F)**, obs 0:51:57, ramp obs 0:54:44 to 0:54:48:

```
Texture Coordinate   Object = "frost bite", From Instancer off
    .Object  -> Mapping.Vector
Mapping              Type Point, Location 0/0/0 m, Rotation 0/0/0 deg, Scale 1/1/1
    .Vector  -> Gradient Texture.Vector
Gradient Texture     Linear
    .Color   -> Mix.A
Noise Texture        3D, fBM, Normalize on, Scale 5.000, Detail 2.000, Roughness 0.500,
                     Lacunarity 2.000, Distortion 0.000, Vector unconnected
    .Color   -> Mix.B
Mix                  data type Color, blend Mix, Clamp Result off, Clamp Factor on, Factor 0.500
    .Result  -> Color Ramp F.Fac
Color Ramp F         RGB, interpolation Ease
                     stop 0: black, Pos 0.458     stop 1: white, Pos 0.815
    .Color   -> Mix Shader B.Fac
```

**Black wipe mask (chain K)**, a Shift+D copy of chain F (0:57:40), then changed. obs 0:58:18, 1:00:34, 1:02:36:

```
Texture Coordinate   Object = "black leg"
    .Object  -> Mapping.Vector          (Mapping values identical to chain F)
Mapping.Vector       -> Gradient Texture.Vector      (Linear)
Gradient Texture.Color -> Color Ramp K.Fac           (direct; Noise + Mix bypassed since 1:00:34)
Noise Texture.Color  -> Mix.B           (left over; Mix.A unconnected, Mix.Result unconnected)
Color Ramp K         RGB, interpolation Ease
                     stop 0: black, Pos 0.611     stop 1: white, Pos 0.716
    .Color   -> Mix Shader C.Fac
```

Consequences worth carrying into a skill (inf from the wiring):

- The frost layer needs **both** masks: vertex Red (where) and the empty's gradient (when).
- The black layer has **no vertex-paint mask**. It is limited only by the empty's gradient, so on its own it darkens every part of the `Body` mesh on the white side of the ramp. That is why it "covers the whole body" at 0:58:20 and why the artist ends up limiting how far the `black leg` empty travels (frame-100 key lowered at 1:01:03) and narrowing the ramp.

### 3.5 Driver empties and keyframes

| Object | Type | Created | Keys (frame: state) | Evidence |
|---|---|---|---|---|
| `frost bite` | Empty, Plain Axes, Size 1 m | 0:52:07 to 0:52:22 | **40**: low (frost hidden). **70**: moved up along global Z by about 1.36 m (frost fully in) | Yellow name at frame 40 (0:56:00) and 70 (0:56:25.8); header "(1.359 m) along global Z" 0:56:19.8; timeline diamonds at 40 and 70 (0:56:30) |
| `black leg` | Shift+D copy of `frost bite` (was `frost bite.001`) | 0:57:58 to 0:58:02 | Copied keys moved +30 frames to **70** and **100** (0:58:47). Frame-100 key then re-set after lowering the empty by about 0.59 m along Z (1:00:58 to 1:01:02.8) | "DeltaX: 30.00 (70.0000)"; diamonds at 70 and 100 (0:58:57); "...593 m) along global Z"; overlay "I" |

- Timing logic (said 0:55:44 to 0:56:06, obs frames): camera finishes its zoom at frame 40; frost wipes in over 30 frames (1 s at 30 fps); black wipe runs 70 to 100.
- What is keyed: the **empty's transform**, nothing inside the material. obs (no keyframe colouring on any node value in any frame opened).
- unk: which channels the I key wrote (Location only or Location/Rotation/Scale), and the F-curve interpolation. Only the Timeline/Dope Sheet summary rows were shown, never the Graph Editor.
- Orientation of the empties: two numeric rotations were typed in Back Orthographic view, 90 deg (0:52:59 to 0:53:01) and 180 deg (0:53:16.8 to 0:53:18), each with no axis key, so each is about the view axis (global Y in a back view). inf: the Gradient Texture is Linear and reads the X component of the vector, and the effect responds to moving the empty along global Z (obs 0:53:26 to 0:53:38, 0:56:17), so after these rotations the empty's local X must lie along global Z. unk: whether the 90 deg step was undone before the 180 deg step (narration: "rotate it along the 90 axis and control Z ... rotate it again 180"), hence the exact final rotation.
- At the end `frost bite` is **hidden in the viewport** (closed eye icon, dimmed name) but its render-visibility camera icon is still on (obs 1:04:33, 1:07:57). It was hidden at about 0:57:52 to 0:58:13 (said: "for now hide the frost bite"); the rendered preview keeps showing the frost layer afterwards (obs at reduced size, 0:59:08 to 1:02:01), so the hidden empty still drives the material.

### 3.6 Fog: cube with BlenderKit "Ground Fog" (emission-only Principled Volume)

Not a World volume. A mesh cube scaled to enclose the whole set, with a volume material (obs 1:03:14 to 1:04:07). Graph read at 1:04:14 (3x and 7x zooms), 1:04:18, 1:04:47:

```
Texture Coordinate   Object field empty, From Instancer off
    .Object  -> Mapping.Vector
Mapping              Type Point, Location 0/0/0 m, Rotation X 0 deg, Y -90 deg, Z 0 deg, Scale 1/1/1
    .Vector  -> Noise Texture.Vector  and  Gradient Texture.Vector
Noise Texture        3D, fBM, Normalize on, Scale 3.700, Detail 15.000, Roughness 0.500
                     (Lacunarity, Distortion not visible)
    .Color   -> Mix.A
Gradient Texture     Linear
    .Color   -> Mix.B
Mix                  data type Color, blend Mix, Clamp Result off, Clamp Factor on, Factor 0.720
    .Result  -> Color Ramp.Fac
Color Ramp           RGB; as downloaded: Linear, white stop (index 1) Pos 0.545
                     as left by the artist (1:05:50): Ease, stop 0 black Pos 0.178, stop 1 white Pos 0.862
    .Color   -> Principled Volume.Emission Strength
Principled Volume    Color light grey, Color Attribute empty, Density 0.000, Density Attribute "density",
                     Anisotropy 0.000, Absorption Color black, Emission Strength (linked),
                     Emission Color white, Blackbody Intensity 0.000, Blackbody Tint white,
                     Temperature 1000 K, Temperature Attribute "temperature"
    .Volume  -> Material Output.Volume          (Surface unconnected)
```

- obs with good legibility: the links from Mapping onward, the Noise / Mix / Color Ramp values, Mapping rotation Y -90 deg, the ramp feeding **Emission Strength** (that row has no value field, the Density row does; checked at 1:04:14, 1:04:18, 1:04:47).
- obs with low legibility: which Texture Coordinate output feeds the Mapping (it leaves at the Object row on the 3x zoom of 1:04:14).
- obs with low legibility (7x zoom of a small node at 1:04:14): Density 0.000, Anisotropy 0.000, Blackbody Intensity 0.000, Temperature 1000 K. The Principled Volume node was never shown large.
- So this "fog" is a **glow**: a volume with emission shaped by gradient + noise and, as far as it can be read, zero scattering density. This fits what the artist fights afterwards: the scene "over-whitening" (said 1:04:24 to 1:04:45) and "fog light coming between the gaps" in the ground (said 1:06:00 to 1:06:18).
- Fog amount is controlled only with the Color Ramp stops and by moving, scaling and tilting the cube (obs 1:04:50 to 1:05:50). No density value was edited.
- unk: final cube dimensions, location and rotation (only transform deltas were shown).

### 3.7 Lights touched in this range

- `Area` light: Area, Shape Square, Size 1 m, Max Bounces 1024, Cast Shadow on, Multiple Importance on, Shadow Caustics off, Portal off; Power 20 W before (1:04:33), **10 W** after (1:06:02). obs.
- World: an HDRI-like sky with mountains is visible in the rendered preview (obs 0:44:42); its nodes are not shown in this range. unk.

### 3.8 Render and output settings (all obs, 1:06:58 to 1:07:57)

Render properties:

| Setting | Value | Time |
|---|---|---|
| Render Engine | Cycles | 1:06:58 |
| Feature Set | Supported | 1:06:58 |
| Device | GPU Compute | 1:06:58 |
| Open Shading Language | off | 1:06:58 |
| Viewport: Noise Threshold | on, 0.1000 | 1:06:58 |
| Viewport: Max Samples / Min Samples | 1024 / 0 | 1:06:58 |
| Viewport: Denoise | off | 1:06:58 |
| Render: Noise Threshold | on, 0.0100 before; **0.1000** after | 1:06:58; 1:07:10 |
| Render: Max Samples | 4096 before; **256** after | 1:07:10; 1:07:13 |
| Render: Min Samples | 0 | 1:07:13 |
| Render: Time Limit | 0 s | 1:07:13 |
| Render: Denoise | on (sub-panel collapsed; denoiser type unk) | 1:07:13 |
| Simplify | off | 1:07:16 |
| Motion Blur | off | 1:07:16 |
| Film: Exposure | 1.00 | 1:07:19 |
| Film: Pixel Filter | Blackman-Harris, Width 1.50 px | 1:07:19 |
| Film: Transparent | off | 1:07:19 |
| Performance: Threads Mode | Auto-Detect (12) | 1:07:22 |
| Performance: Use Tiling / Tile Size | on / 2048 | 1:07:22 |
| Acceleration: Spatial Splits / BVH Time Steps / Curves BVH / Compact BVH | off / 0 / on / off | 1:07:22 |
| Final Render: **Persistent Data** | off at 1:07:22, **on** at 1:07:23 | |
| Viewport Pixel Size | Automatic | 1:07:22 |
| Light Paths, Volumes, Curves, Color Management panels | collapsed, never opened: **unk** | 1:07:16 |

Output properties:

| Setting | Value | Time |
|---|---|---|
| Resolution X / Y / % | 1080 px / 1920 px / 100 % | 1:07:25.1 |
| Aspect X / Y | 1.000 / 1.000 | 1:07:25.1 |
| Render Region | **ticked** | 1:07:25.1 |
| Crop to Render Region | off | 1:07:25.1 |
| Frame Rate | 30 fps | 1:07:25.1 |
| Frame Start / End / Step | 1 / 180 / 1 | 1:07:25.1 |
| Stereoscopy | off | 1:07:25.1 |
| Output path | `/tmp\` before; `E:\How to create Zack D films\render sequence\scene 1\` after | 1:07:24.4; 1:07:52 |
| Saving: File Extensions / Cache Result | on / off | 1:07:24.4 |
| File Format | PNG | 1:07:24.4 |
| Color | RGBA | 1:07:24.4 |
| Color Depth | 8 | 1:07:24.4 |
| Compression | 15 % | 1:07:24.4 |
| Image Sequence: Overwrite / Placeholders | on / off | 1:07:24.4 |
| Output > Color Management, Metadata, Post Processing | collapsed, unk | 1:07:24.4 |

- Folder layout (obs 1:07:33 to 1:07:52): project root `E:\How to create Zack D films\` with `blender\` (the .blend files), `Mixamo\`, and a new `render sequence\` containing one folder per shot (`scene 1\`). The path ends in a folder separator, so frames get Blender's default numbered names (inf).
- Narration differs from the screen on one point: he says the threshold can be "0.1 ... or less for better result" (1:07:01) while typing; the field shows ".01" mid-edit at 1:07:06 and settles at 0.1000 (1:07:10).
- Render progress line at 1:08:10: Sample 41/256, about 16 s elapsed, "Remaining 01:07.02" for frame 1, Mem 882.97M, Peak 1032.90M. obs.

## 4. `bpy` sketches

Written for Blender 4.3. None of this was run by me; confidence is stated per block.

### 4.1 Vertex-colour mask (confidence: medium)

The artist paints by hand. A scripted stand-in has to pick the region some other way; here by a height band in mesh space, which is an analyst substitute, not what the video does.

```python
import bpy
ob = bpy.data.objects["Body"]
me = ob.data
ca = me.color_attributes.get("FrostMask") or me.color_attributes.new("FrostMask", 'BYTE_COLOR', 'CORNER')
me.color_attributes.active_color = ca
me.color_attributes.render_color_index = list(me.color_attributes).index(ca)   # empty-name Color Attribute node reads this one

def red_amount(co):            # co = vertex position in object space
    lo, hi = 0.05, 0.45        # placeholder band, NOT from the video
    side_ok = co.x < 0.0       # placeholder: one leg only (video paints one leg)
    t = min(max((hi - co.z) / (hi - lo), 0.0), 1.0)
    return t if side_ok else 0.0

for loop in me.loops:
    r = red_amount(me.vertices[loop.vertex_index].co)
    ca.data[loop.index].color = (r, 0.0, 1.0 - r, 1.0)   # red = affected, blue = rest
```

### 4.2 Material: three stacked Mix Shaders with two wipe masks (confidence: medium-high for built-in nodes, low for the group)

`Overcast Cloudy Sky` must already be in the file (BlenderKit download). Its input names below are the labels read on screen; its internals are unknown, so it cannot be rebuilt from this segment.

```python
import bpy
mat = bpy.data.materials["Bodymat"]
nt = mat.node_tree; N = nt.nodes; L = nt.links
out  = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
skin = next(n for n in N if n.type == 'BSDF_PRINCIPLED')        # existing Mixamo skin shader

def cloud(name, **vals):
    g = N.new("ShaderNodeGroup"); g.name = name
    g.node_tree = bpy.data.node_groups["Overcast Cloudy Sky"]
    for k, v in vals.items():
        g.inputs[k].default_value = v
    return g

frost = cloud("Frost", **{"Global Scale": 5.3, "X Aspect Ratio": 1.8, "Y Aspect Ratio": 4.6})
black = cloud("Black", **{"Global Scale": 5.3, "X Aspect Ratio": 1.8, "Y Aspect Ratio": 4.6,
                          "Color 2": (0.008, 0.014, 0.067, 1), "Color 3": (0.003, 0.003, 0.004, 1),
                          "Color 4": (0.000704, 0.0, 0.076, 1)})

# A: vertex-paint mask
vcol = N.new("ShaderNodeVertexColor")            # "Color Attribute" node, layer_name left empty as in the video
sep  = N.new("ShaderNodeSeparateColor"); sep.mode = 'RGB'
mixA = N.new("ShaderNodeMixShader")
L.new(vcol.outputs["Color"], sep.inputs["Color"])
L.new(sep.outputs["Red"],  mixA.inputs[0])
L.new(skin.outputs["BSDF"], mixA.inputs[1])
L.new(frost.outputs["Emission"], mixA.inputs[2])

def wipe_mask(empty, black_pos, white_pos, use_noise=True):
    tc = N.new("ShaderNodeTexCoord"); tc.object = empty
    mp = N.new("ShaderNodeMapping")                               # Point, all defaults
    gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = 'LINEAR'
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'EASE'
    cr.color_ramp.elements[0].position = black_pos
    cr.color_ramp.elements[1].position = white_pos
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], gr.inputs["Vector"])
    if use_noise:
        nz = N.new("ShaderNodeTexNoise")                          # 3D, fBM, Normalize: 4.3 defaults
        nz.inputs["Scale"].default_value = 5.0
        nz.inputs["Detail"].default_value = 2.0
        nz.inputs["Roughness"].default_value = 0.5
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.clamp_factor = True
        mx.inputs[0].default_value = 0.5                          # Factor
        L.new(gr.outputs["Color"], mx.inputs[6])                  # A (color)
        L.new(nz.outputs["Color"], mx.inputs[7])                  # B (color)
        L.new(mx.outputs[2], cr.inputs["Fac"])                    # Result (color)
    else:
        L.new(gr.outputs["Color"], cr.inputs["Fac"])
    return cr

e_frost = bpy.data.objects["frost bite"]; e_black = bpy.data.objects["black leg"]
rampF = wipe_mask(e_frost, 0.458, 0.815, use_noise=True)
rampK = wipe_mask(e_black, 0.611, 0.716, use_noise=False)        # video bypasses noise on this one

mixB = N.new("ShaderNodeMixShader")                               # clean skin -> masked frost
L.new(rampF.outputs["Color"], mixB.inputs[0])
L.new(skin.outputs["BSDF"],   mixB.inputs[1])
L.new(mixA.outputs[0],        mixB.inputs[2])

mixC = N.new("ShaderNodeMixShader")                               # -> black layer
L.new(rampK.outputs["Color"], mixC.inputs[0])
L.new(mixB.outputs[0],        mixC.inputs[1])
L.new(black.outputs["Emission"], mixC.inputs[2])
L.new(mixC.outputs[0], out.inputs["Surface"])
```

Notes: `ShaderNodeMix` has several sockets with the same name, so indices are used (0 Factor, 6 A colour, 7 B colour, output 2 Result colour); check them with a print in the target version. The sketch reuses one Principled BSDF for both skin inputs, which is equivalent to the artist's pasted copy.

### 4.3 Driver empties and keys (confidence: high for the calls, low for the numbers)

```python
import bpy, math
col = bpy.data.collections["character"]
def driver(name):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'; e.empty_display_size = 1.0
    col.objects.link(e); return e

fb = driver("frost bite"); bl = driver("black leg")
for e in (fb, bl):
    e.rotation_euler = (0.0, math.radians(-90), 0.0)   # local X along global Z; sign found by trial in the video

z0 = 0.0                                               # placeholder start height: not readable in the video
fb.location.z = z0;          fb.keyframe_insert("location", frame=40)
fb.location.z = z0 + 1.36;   fb.keyframe_insert("location", frame=70)
bl.location.z = z0;          bl.keyframe_insert("location", frame=70)
bl.location.z = z0 + 1.36 - 0.59; bl.keyframe_insert("location", frame=100)
```

The deltas 1.36 m and 0.59 m are the header read-outs; start position and X/Y placement of the empties were never shown as numbers.

### 4.4 Fog cube (confidence: medium-high for the calls; values as read, some low-legibility)

```python
import bpy, math
bpy.ops.mesh.primitive_cube_add()
cube = bpy.context.object; cube.name = "FogBox"
# scale / place by hand so the box encloses the set; final numbers not readable in the video

m = bpy.data.materials.new("Ground Fog (rebuilt)"); m.use_nodes = True
nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
out = N.new("ShaderNodeOutputMaterial")
vol = N.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.0                      # read as 0.000 (low legibility)
vol.inputs["Emission Color"].default_value = (1, 1, 1, 1)
vol.inputs["Absorption Color"].default_value = (0, 0, 0, 1)
tc = N.new("ShaderNodeTexCoord")
mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)
nz = N.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 3.7; nz.inputs["Detail"].default_value = 15.0
nz.inputs["Roughness"].default_value = 0.5
gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = 'LINEAR'
mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.clamp_factor = True
mx.inputs[0].default_value = 0.72
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'EASE'
cr.color_ramp.elements[0].position = 0.178; cr.color_ramp.elements[1].position = 0.862
L.new(tc.outputs["Object"], mp.inputs["Vector"])
L.new(mp.outputs["Vector"], nz.inputs["Vector"]); L.new(mp.outputs["Vector"], gr.inputs["Vector"])
L.new(nz.outputs["Color"], mx.inputs[6]); L.new(gr.outputs["Color"], mx.inputs[7])
L.new(mx.outputs[2], cr.inputs["Fac"])
L.new(cr.outputs["Color"], vol.inputs["Emission Strength"])
L.new(vol.outputs["Volume"], out.inputs["Volume"])
cube.data.materials.append(m)
```

### 4.5 Render and output (confidence: high)

```python
import bpy
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.feature_set = 'SUPPORTED'
s.cycles.device = 'GPU'
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.1
s.cycles.samples = 256
s.cycles.adaptive_min_samples = 0
s.cycles.time_limit = 0
s.cycles.use_denoising = True
s.render.use_persistent_data = True
s.render.use_motion_blur = False
s.render.film_transparent = False
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, 100
s.render.fps = 30
s.frame_start, s.frame_end, s.frame_step = 1, 180, 1
s.render.filepath = r"E:\How to create Zack D films\render sequence\scene 1" + "\\"
s.render.use_file_extension = True
s.render.use_overwrite = True
s.render.use_placeholder = False
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGBA'
s.render.image_settings.color_depth = '8'
s.render.image_settings.compression = 15
bpy.ops.wm.save_as_mainfile(filepath=r"E:\How to create Zack D films\blender\scene 1.blend")
bpy.ops.render.render(animation=True)
```

`s.render.use_border` was True in the video (Render Region ticked); whether a region smaller than the frame was set is unknown, so it is left out. GPU also needs the compute device enabled in Preferences (not shown in this range).

## 5. Pitfalls the artist hits or warns about

1. **Wrong paint mode.** Opens Texture Paint first, corrects to Vertex Paint (0:41:12 to 0:41:16; said 0:41:04).
2. **Paint the rest of the mesh, not only the target.** Whole body goes blue first so the red channel is certainly 0 elsewhere (said 0:41:27 to 0:41:49: "you can see after a few minutes why").
3. **Mask too generous or too hard.** After wiring the mask the frost has "way too much color"; he trims with blue and blurs again (0:46:20 to 0:47:15).
4. **Grey haze from the noisy gradient with a Linear ramp.** "There is still some noise here"; fixed by changing the Color Ramp interpolation, first Constant then Ease, with close stops (0:53:35 to 0:54:48).
5. **Rendered preview goes stale after keying.** The frost "has changed"; he calls it a software glitch and unplugs/replugs links until it refreshes; the first try does not work (0:56:27 to 0:56:54).
6. **Empty orientation decides the wipe direction.** The artist says the working rotation has to be found by trial (said 0:53:14) and suggests trying each of the six directions (said 0:54:40 to 0:55:01). The duplicated `black leg` empty wipes sideways at first (said 1:00:28 to 1:00:48); he bypasses the noise and uses a Constant ramp to see the bare gradient (1:00:13 to 1:00:34).
7. **Black layer covers the whole leg / body.** It has no vertex-paint mask (section 3.4). Worked around by keying the `black leg` empty lower at frame 100 and narrowing the ramp (0:58:55 to 1:01:36).
8. **White specks inside the black layer** come from the group's Color 4 still being near-white; darkened to #02004EFF (1:01:32 to 1:01:52).
9. **Duplicated empty carries the same keys.** They must be shifted in time (0:58:34 to 0:58:47), and the action is a copy (`frost biteAction.001`), so later edits do not affect the original.
10. **A plain cube around the scene blocks the world light** until it gets a volume material (1:03:35 to 1:03:47; said 1:03:41).
11. **Fog whites out the picture.** He first suspects the Area light (20 W -> 0 W, undone), then fixes it at the fog's Color Ramp and by moving the cube (1:04:24 to 1:05:37).
12. **Fog glow leaks through gaps between ground pieces**, seen on later frames; fixed by nudging a road and a mountain piece down a few centimetres (1:06:13 to 1:06:34).
13. **Render defaults are heavy.** Max Samples 4096 with threshold 0.01 changed to 256 with 0.1 before rendering (1:07:06 to 1:07:13).
14. **Check several frames, not only frame 1**, before rendering (said 1:05:57; obs frames 30, 68, 88, 166, 175 at 1:06:04 to 1:06:31).
15. Housekeeping: the test sphere stays in the scene until after 1:02:44 and is deleted just before the fog step (it would otherwise be in the render, inf). The artist also says the result is "not 100 % similar" to the reference (said 1:02:13 to 1:02:35).

## 6. Open questions (targets for a second look)

1. **Inside of the "Overcast Cloudy Sky" group**: never opened in this range. Without it the frost pattern cannot be rebuilt node by node. Also unknown: Color 1's value (never opened in the picker).
2. **Colour attribute name, domain, type**: Color Attributes panel never expanded (Data tab visible at 0:40:36, 0:41:16, 0:44:42).
3. **Final rotation and location of both empties**: only typed rotations (0:52:59, 0:53:16.8) and move deltas (0:56:19.8, 1:00:58) were shown; no N panel or Object tab. Whether the 90 deg rotation was undone at about 0:53:08 to 0:53:14 is not clear.
4. **Keyed channels and interpolation** for the empties: no Graph Editor or expanded Dope Sheet channels (best frames 0:59:48, 1:02:01).
5. **Fog Principled Volume values**: Density read as 0.000 only on a 7x zoom of 1:04:14. A second look could check 1:04:13 to 1:04:16 and the right edge of the node at 1:04:47 to 1:05:50, where the Density field is cut off.
6. **Fog cube final transform**: only deltas (1:03:14.5, 1:04:57, 1:05:17, 1:05:37).
7. **Fog Texture Coordinate object**: field looks empty at 1:04:14 (low legibility).
8. **Colour management** (view transform, look, exposure, gamma), **Light Paths**, **Volumes** (step rate) and **denoiser type**: panels collapsed at 1:07:16 and 1:07:24.4; not shown anywhere in this range.
9. **Render Region** is ticked (1:07:25.1) but no border is visible in the camera view; whether it limits the render is unknown.
10. **Which Principled input the Specular texture feeds** (panel collapsed, 0:43:02).
11. Whether hiding `frost bite` in the viewport was deliberate for the final render (it stays render-enabled; 1:07:57).

## 7. Analyst notes (my own knowledge, not from the video)

- In Blender 4.x, entering Vertex Paint on a mesh without a colour attribute creates one automatically, and a Color Attribute node with an empty name reads the mesh's render colour attribute. That would explain why the artist never names anything. A scripted pipeline should name the attribute explicitly and set it in the node.
- The black layer would be easier to control if Mix Shader C's factor were multiplied by the same vertex Red mask (Math Multiply or a second Mix), which would remove pitfall 7 without animating the empty lower.
- Since Mixamo bodies ship with `mixamorig:*Leg` vertex groups, a scripted mask could be derived from bone weights or from a height band instead of hand painting; neither is what the video does.
- A Principled Volume with density 0 and only emission adds light along the view ray and never occludes, so it cannot darken or desaturate distant objects the way scattering fog does. If real depth haze is wanted, a small Density with low Emission Strength, or a World volume, behaves differently; that is a design choice outside this tutorial.
- With `Texture Coordinate > Object` empty, the Object output uses the shaded object's own space, so the fog pattern scales with the cube. Scaling the cube therefore stretches the gradient and noise, which matches the artist adjusting fog by scaling the box.
- Animating an empty rather than keying Mapping or Color Ramp values keeps the animation on an object F-curve, visible in the normal Timeline, and lets one empty drive several materials. In `bpy` this also avoids node-tree animation data paths.
- Noise Threshold 0.1 with 256 samples and denoising is a fast preview-grade setting; flicker between frames is likely on skin and volume. The tutorial does not discuss it.
- The numeric R 90 / R 180 without an axis key rotates about the view axis, so the result depends on which orthographic view is active; a script should set `rotation_euler` explicitly.
