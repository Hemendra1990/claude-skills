# T2_P4b — WMqHsuQ1XVA (part 4 of 8), 0:19:44 to 0:40:07

## 1. Header

| Item | Value | Grade |
|---|---|---|
| Video id / part | WMqHsuQ1XVA, part 4 of 8 ("scene 4": man dips feet in a basin) | given |
| Range | 0:19:44 – 0:40:07 (end) | given |
| Blender version | **4.3.2** — title bar "* (Unsaved) - Blender 4.3.2" and status bar "4.3.2" | observed 19:50, 39:57; after save "scene 4 [E:\How to create Zack D films\blender\scene 4.blend] - Blender 4.3.2" observed 40:02 |
| Render engine | Cycles, Feature Set Supported, Device GPU Compute | observed 39:01 |
| Add-ons / asset sources | BlenderKit search bar in the 3D viewport header (queries "water", "cloud"); materials "Sea Water" by James Middleton (22:22, downloaded then discarded) and "Overcast Cloudy Sky" by Paco Salas (30:02.5, used). Screencast-keys overlay in viewport. "FaceBuilder Head" entry in Add > Mesh menu (21:18) = KeenTools FaceBuilder installed, not used. Node groups named `cc3iid_*` in node search (28:52, 30:20) = Character Creator / CC-iC importer materials on the character | observed |
| Character | mesh `CC_Base_Body` (shape keys Basis, V_Open, V_Explosive, V_Dental_Lip, V_Tight_O; vertex groups DEF-…), armature `Kevin_Rigify` (loc 0, −0.48913, −0.063099 m; scale 0.805) | observed 27:14, 38:53 |
| Scene state on entry | frame 117, timeline Start 50 / End 200; collections `Collection` and `CHARACTER`; basin object `Circle` with Subdivision (Catmull-Clark, viewport 2 / render 2) + Solidify (Simple, Thickness −0.04 m, Offset −1.0000, Rim Fill on) | observed 19:50, 20:07 |
| World | "Massage therapy room.001": Surface = Background, Color = image "massage-ther…69366c0e8.ex[r]" (name truncated), Strength 1.000. Not edited in this range | observed 26:38 |

All times below are grab.py times (true video time) unless marked "sheet label" (those are about 5 s early).
Frames actually opened: 28 contact sheets, about 76 full-resolution frames/crops, and 46 sequence sheets (396 reduced tiles). Not every frame of the range was inspected.

## 2. Timestamped table

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 19:53–20:04 | Water attempt 1: copy the basin floor | 3D viewport, Local view (`/`), Edit Mode (`Tab`), `Shift+D`, `Z`, then `Spacebar` search → "Mesh ▸ Separate ▸ Selection" | keys observed 19:58–20:02.5; operator panel "Add Duplicate" observed 20:02.5 | new object `Circle.002` (observed 20:04) |
| 20:07–20:12 | Remove inherited modifiers from the copy | Modifier tab, X buttons | copy carried Subdivision 2/2 + Solidify (Simple, −0.04 m, offset −1) — observed 20:07; stack empty by 20:12 (inferred from flat disc 20:12 and empty stack at 20:18) | flat disc |
| 20:18–20:20 | Add Ocean modifier (abandoned) | Add Modifier search | Geometry Generate; Repeat X 1, Y 1; Resolution Viewport 7, Render 7; Time 1.00; Depth 200 m; Size 1.00; Spatial Size 50; Random Seed 0; Generate Normals off — observed 20:20 | huge wavy sheet |
| 20:22–21:08 | Scale / move the ocean sheet, try to trim in Edit Mode | `S`, `G Z`, `Tab` | header "Scale X: 0.2082…" 20:26, "0.9432" 20:36 — observed (transient) | artist dislikes it |
| 21:12 | Delete the ocean object | `Delete` | key observed 21:12 | attempt 1 discarded |
| 21:16–21:26 | Water attempt 2: Add ▸ Mesh ▸ Circle | `Shift+A`, then `S`, `G Z` | menu path observed 21:16–21:20; object again named `Circle.002` (21:22); vertex count/radius **unknown** (operator panel never opened) | ring at basin mouth |
| 21:28–21:36 | Fill and densify | Edit Mode, `A`, `Spacebar` search → "Face ▸ Grid Fill" (21:30), search → "Edge ▸ Subdivide" (21:36) | Grid Fill and Subdivide operator panels collapsed → span/offset/cuts **unknown**; narrator says subdivide "a couple of times" (said 21:17–21:38), one Subdivide observed | quad-grid disc |
| 21:46 | Lower disc into the basin | `G Z` | "D: −0.1571 m along global Z" — observed 21:46 (transient) | water surface inside the bowl |
| 21:54–22:22 | BlenderKit search "water" | viewport header search field | "Found 377 results"; hover cards "Sea Water ★9 by James Middleton" (22:22); "Realistic procedural water", "Water for blender" (sheet label 22:00/22:05) | drag "Sea Water" onto disc → material `Sea Water.001` |
| 22:31 | Jump to frame 50 | timeline | current frame 50 — observed | — |
| 22:40–22:46 | Add temporary Point light to judge the water | `Shift+A` ▸ Light, `G Z` | "Add Light"; object `Point`; Location X −0.034271, Y −0.77446, Z 0.20155 → 0.37732 → 0.58435 m — observed 22:40–22:46; power **unknown** | bright glow in render preview |
| 22:52–23:50 | Open Shader Editor (replaces timeline area), try to recolour `Sea Water.001` | Shader Editor | see §3.1 — observed 22:56–23:47 | "not changing its colour… a glitch" (said 23:30) |
| 23:54–24:02 | Undo (`Ctrl+Z` ×5 shown), unlink material, New | Shader Editor header | `Material.003` created 24:02, renamed **`water`** 24:04–24:08 — observed | default Principled |
| 24:08–24:22 | Build own water material | Principled BSDF | Roughness 0.500 → **0.000**; IOR 1.500; Alpha 1.000 → **0.636**; Transmission ▸ Weight 0 → **1.000**; Base Color HSV 0/0/0.800 (#E7E7E7) → 0/0/0.971 (**#FCFCFC**) — observed 24:08, 24:12, 24:16, 24:19, 24:20.5 | clear glassy surface |
| 24:35–24:38 | Add Displace modifier | Add Modifier search "dis" | defaults: Coordinates Local, Direction Normal, Strength 1.000, Midlevel 0.500 — observed 24:38 | — |
| 24:41–24:53 | Texture for Displace | Texture properties ▸ New ▸ Type | texture named `Texture`; Type Image or Movie → **Clouds**; Noise Basis Blender Original; Type Soft; Color Grayscale; Size 0.25; Depth 2; Nabla 0.03 — observed 24:53 | spiky surface at strength 1 (24:53) |
| 25:01–25:04 | Tame the displacement | Displace ▸ Strength | 1.000 → −1.100 (transient, 25:01) → **−0.300** (25:04, still −0.300 at 25:40) — observed | gentle ripples |
| 25:07–25:22 | Add Subdivision Surface after Displace; Shade Smooth | modifier search; `Spacebar` search "Object ▸ Shade Smooth" (25:10) | Catmull-Clark; Levels Viewport 1; Render 2 → **1**; Optimal Display on — observed 25:13, 25:19, 25:22 | smooth water |
| 25:25–25:28 | Scale water disc slightly | `S` | header "Scale X: 1.26…" (partly cut off) — observed 25:25, exact final scale **unknown** | fits basin |
| 25:48 | Delete the temporary Point light | `Delete` | "Deleted 1 object(s)" — observed | — |
| 25:52–25:56 | Enlarge / re-aim existing Area light ("increase the radius") | `S` Resize (and a rotate) on object `Area` | Location −0.17967, −1.834, 1.7946 m; Rotation X 29.749° (25:52) → **55.239°**; Scale 1.602 (25:52, mid-edit) → **2.176** — observed 25:52, 25:56. Light data: Area, Color white, Power **50 W**, Shape Square, Size **1 m**, Max Bounces 1024, Cast Shadow on, Multiple Importance on, Spread 180° — observed 26:26 | softer, larger key |
| 26:00–26:14 | Add Sun | `Shift+A` ▸ Light ▸ Sun, `R` twice | Location −0.034271, 1.3315, 1.3047 m; Rotation X **32.528°**, Y 10.409° → **35.67°**, Z 0.000006° — observed 26:04, 26:08, 26:12 | back/rim sun |
| 26:21–26:25 | Warm the sun | Light data ▸ Color | Strength 1.000; Angle 0.526°; Max Bounces 1024; Cast Shadow on; MIS on; colour #FFFFFF → HSV 0.099 / 0.697 / 1.000 = **#FFDC95** — observed 26:21, 26:24, 26:25 | warm tint |
| 26:26–26:38 | Duplicate area light, rotate, reject | `Shift+D`, `R`, `Delete` | `Area.001` (50 W, Square 1 m, Spread 180°) 26:26–26:34; "Rotation: −135.30" 26:31.5; "Deleted 1 object(s)" 26:38 — observed | lighting left as Area + Sun + world |
| 26:40–27:12 | Scrub/play in Solid view to find when the foot enters the water | timeline | frames seen 65, 82, 107, 160, 162, 166 — observed; "frame number like 110 the frostbite effect starts" — said 26:54 | timing decided |
| 27:19–27:24 | Select character, local view, Vertex Paint mode | mode dropdown (Object/Edit/Sculpt/Vertex Paint/Weight Paint/Texture Paint) | object `CC_Base_Body` — observed 27:19, 27:23 | — |
| 27:24–27:36 | Paint whole body blue | Vertex Paint, brush **Paint Hard**, Blend **Mix**, Radius **50 px**, Strength **1.000** | colour #000000 → RGB 0/0/1 = **#0000FF** (27:28); body covered by broad strokes while orbiting, zoomed out (27:29.5–27:35.5) — observed; no fill operator seen | all blue |
| 27:43–27:57 | Paint lower legs red | same brush | colour RGB 1/0/0 = **#FF0000** (27:45); painted in Front Orthographic (27:48–27:51), checked in Left and Right Orthographic (27:52–27:57): both feet and shins up to just below the knee — observed | red = frostbite zone |
| 28:02–28:12 | Soften the border | **Blur** brush, Radius 50 px, Strength 1.000 | observed 28:02–28:12 | red→blue gradient reaching about knee height |
| 28:15–28:28 | Back to Object Mode; Shader Editor; choose leg material | material slot list | slots: `Std_Skin_Head` (Slot 1), `Std_Skin_Body`, `Std_Skin_Arm`, `Std_Skin_Leg` (**Slot 4**), `Std_Nails` — observed 28:28, 28:31 | editing `Std_Skin_Leg` |
| 28:31–28:49 | Strip the CC skin shader | Shader Editor | keeps Image Texture `Std_Skin_Leg_Diffuse` and `Std_Skin_Leg_Normal`; deletes the rest ("Skin Leg Shader" group and its maps) — observed 28:31–28:49 | two image nodes left |
| 28:52–29:25 | Rebuild simple skin | Add Principled BSDF, Normal Map | Principled: Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000 (defaults); Diffuse.Color → Base Color (sRGB image); Normal image (Non-Color) → Normal Map (Tangent Space, Strength 1.000) → Principled.Normal; Principled → Material Output.Surface — observed 29:04, 29:13, 29:19, 29:22 | plain textured leg |
| 29:34–30:05 | Helper sphere + BlenderKit "cloud" | `Shift+A` sphere (object `Sphere`), search "cloud" | "Found 44 results"; cards "Simple Procedural Cloud" (29:48), "Procedural smoke ★6 by ZeroVert miky" (30:00), **"Overcast Cloudy Sky ★9 by Paco Salas"** (30:02.5) applied to Sphere, Slot 1 (30:05) — observed | sphere carries the cloud material |
| 30:07–30:17 | Copy the cloud group node into the leg material | `Ctrl+C` on Sphere material, `Ctrl+V` in `Std_Skin_Leg` | said 30:10–30:15; node present in leg graph — observed 30:17 | group node `Overcast Cloudy Sky` |
| 30:20–30:29 | Mix Shader | search "mix" ▸ Shader ▸ Mix Shader | Fac 0.500; Principled.BSDF → Shader (1st); group **Emission** output → Shader (2nd); Mix → Material Output — observed 30:27, 30:29.5, 30:44 | 50/50 blend |
| 30:34–30:55 | Mask from painted colours | Color Attribute node; Separate Color | Color Attribute layer field = **`Attribute`** (30:48, 30:53); Color → Separate Color (mode **RGB**).Color; Separate Color.**Red** → Mix Shader.Fac — observed 30:53, 30:55 | frost only on red-painted skin (render preview, sheet label 30:50 ≈ 30:55 true) |
| 30:58–31:22 | Tune cloud group | group inputs | Global Scale 1.000 → **4.600**; "X Aspect Radio" (asset's spelling) 1.000 → 1.100 → **0.800**; "Y Aspect Radio" 1.000 → 3.400 → **1.400**; "Z Aspect Radio" 1.000 → **1.100** — observed 30:58, 31:03, 31:12, 31:19, 31:22. Other inputs as found: Clouds Position 1.000; Color 1–4 Positions 0.000 / 0.500 / 0.750 / 1.000; Emission Strength 0.700; Distortion 0.400; Intensity 0.700; Roughness 0.850 | icy blue streaks |
| 31:29–32:05 | Duplicate the plain-skin chain and add a second Mix Shader | Shader Editor | duplicated nodes: both images, Normal Map, Principled (31:41–31:47); new Mix Shader B: duplicate skin → Shader (1st), Mix A → Shader (2nd), Mix B → Material Output — observed 31:53, 31:56, 32:05 (socket order read from wire end points) | plain skin can override frost |
| 32:11–32:35 | Reveal mask chain | Color Ramp, Gradient Texture, Mapping + Texture Coordinate | Color Ramp.Color → Mix B.Fac (32:17, 32:27); Gradient Texture (**Linear**).Color → Color Ramp.Fac (32:27); Texture Coordinate → Mapping (Type Point, Location 0/0/0 m, Rotation 0/0/0°, Scale 1/1/1) → Gradient.Vector (32:32) — observed. Shortcut for the Tex Coord + Mapping pair: narrator says a Ctrl shortcut (caption "Ctrl D", unreliable) — said 32:24 | — |
| 32:35–32:44 | Ramp to Constant, move white stop | Color Ramp | interpolation Linear → **Constant** (32:38); stop 1 (white) Pos 1.000 → **0.538** (32:41) — observed | hard edge mask |
| 32:49–32:52 | Add Empty | `Shift+A` ▸ Empty ▸ Plain Axes | "Add Empty"; Display As Plain Axes, Size 1 m — observed 32:52 | object `Empty` at 3D cursor (near feet) |
| 33:01–33:04 | Drive the mask from the Empty | Texture Coordinate | link changed to **Object** output → Mapping.Vector; Object field = `Em…` (Empty) — observed 33:04, 33:30 | mask follows Empty |
| 33:10–33:21 | Moving Empty up does nothing → rotate it | `G`, then `R` + numpad 9 0 | "Rotation: [90] = 90°" in Front Orthographic (view axis = global Y) — observed 33:18; keys "R, Numpad 9, Numpad 0, Numpad Enter" 33:18–33:21 | gradient axis now vertical |
| 33:27–33:33 | Ramp to Ease, move stops | Color Ramp | interpolation **Ease**; stop 1 (white) Pos **0.538** (33:33); stop 0 (black) Pos 0.000 → **0.098** (33:36) — observed | soft rising edge |
| 33:38–33:48 | Test: move Empty up/down in Z | `G Z` | D: 0.2968 → 1.138 m along global Z (transient); render preview shows frost climbing from feet to knees as the Empty rises — observed 33:38–33:46 | mask works; Empty returned low (33:48–33:52) |
| 33:59–34:24 | Keyframe the Empty | timeline, `I` in viewport | `I` at frame **50** (33:59.5); `I` at frame **90** (34:14, same position → hold); at frame **110** `G Z` "D: 0.7082 m along global Z" (34:22.5) then `I` (34:24) — observed; keys visible at 50, 90, 110 (34:26.5) | frost rises during frames 90→110 |
| 34:51–35:19 | Stop the foot showing through the water | `water` material | Alpha 0.636 → 0.738 → back to 0.636 (34:58, 35:01.5, "nothing happened"); water object `Circle.002` (mesh `Circle.003`) moved "D: 0.01242 m along global Z" (35:05); Transmission Weight 1.000 → 0.698/0.705 → **0.727** (tooltip 0.72727275) — observed 35:12–35:19 | milky water hides the submerged foot |
| 35:42–36:10 | Camera: adjust key at frame 109 | select `Camera`, `G` (+ `Z Z` local), `I` | existing keys at 50 and 109 (35:42). Frame 109 before: Loc 0.094699, −1.6603, 0.85368 m; Rot 68.007°, −0.000029°, 13.05° (35:58). After `I` (36:10): Loc **0.10808, −1.718, 0.90636** m; Rot **67.022°, 0.22818°, 13.048°** — observed | — |
| 36:14–36:22 | Camera: add key at frame 200 | `G Z Z`, `R Z Z`, `I` | Loc **0.073782, −1.5712, 0.75616** m; Rot **68.839°, 0.22818°, 13.048°**; Scale 1 — observed 36:22 (fields yellow = keyed) | camera keeps drifting to the end |
| 36:26 | Delete the helper sphere ("ball backside… we don't need it") | `Delete` | "Deleted 1 object(s)" — observed 36:26; that it was `Sphere` is inferred (blue ball gone from viewport after 36:26) | — |
| 36:42 | Camera key at frame 50 (unchanged, read only) | Object properties | Loc 0.40572, −2.2664, 1.3234 m; Rot 60.007°, −0.000023°, 15.29° — observed 36:42 | — |
| 36:44–36:53 | Retime the middle camera key | timeline, `G` on key | "DeltaX: −6.00 (103.0000)" at 36:46 (109 → 103), then dragged right to about frame **120** (diamond next to playhead 121 at 36:52.6 and right of 117 at 37:08) — observed; exact frame inferred ≈120 | slower first move |
| 37:17–38:32 | Fix "robotic" right hand | Pose Mode on `Kevin_Rigify` | bones `hand_ik.R` (37:20, 38:13, 38:28) and `upper_arm_ik.R` (38:02, "Rotation: 97.90"); edits at frame 50, then frame 109 ("Dx −0.01783 m, Dz −0.03764 m" 38:28); keys appear at 50 and ~109 (38:32, 38:37). Pose values **unknown** | hand rests on thigh |
| 38:57–39:07 | Render sampling | Render properties | Viewport: Noise Threshold on 0.1000, Max Samples 1024, Min 0, Denoise **off**. Render: Noise Threshold on **0.1000**, Max Samples 4096 → **256**, Min Samples 0, Time Limit 0 s, Denoise **on** — observed 39:01, 39:04, 39:07 | — |
| 39:08–39:11 | Performance | Render properties ▸ Performance | Threads Auto-Detect (12); Use Tiling on, Tile Size 2048; Spatial Splits off; BVH Time Steps 0; Curves BVH on; Compact BVH off; **Persistent Data off → on** (39:09.9 → 39:10.5); Pixel Size Automatic — observed | — |
| 39:13–39:36 | Output | Output properties | Frame Rate **30 fps**; Frame Start **50**, End **200**, Step 1; path `/tmp\` → **`E:\How to create Zack D films\render sequence\secen 4\`** (new folder typed "secen 4", 39:32; path field 39:58); File Extensions on; Cache Result off; File Format **PNG**; Color **RGBA**; Color Depth **8**; Compression **15%**; Overwrite on; Placeholders off — observed 39:13.5, 39:36, 39:58 | image sequence target set |
| 39:35–40:02 | Save As | File ▸ Save As | folder `E:\How to create Zack D films\blender\` containing `assets`, `scene 1.blend`, `scene 2.blend`, `scene 3.blend`; saved as **`scene 4.blend`** — observed 39:52, 40:02 | file saved; no render is started on screen |

## 3. Per-technique notes

### 3.1 BlenderKit "Sea Water.001" (downloaded, then discarded) — observed 22:56–23:47

Recorded only because the lead asked for every water node; this graph is **not** in the final scene.

- Color Ramp (RGB, Linear; 2 stops; artist dragged stop 1 from Pos 1.000 to 0.156 at 23:26) → Glass BSDF.Color
- Noise Texture (4D, fBM, Normalize on, W 0.100, Scale 5.000, Detail 2.000, Roughness 0.500, Lacunarity 2.000, Distortion 0.000).Fac → Bump.Height (Strength 0.250, Distance 1.000) → Normal of Glass and Refraction
- Glass BSDF (Multiscatter GGX, Roughness 0.010, IOR 1.333) + Refraction BSDF (Beckmann, Roughness 0.000, IOR 1.333, colour set to #B7D2FF at 23:41) → Mix Shader (Fac 0.500) → Surface
- Principled Volume (Color #0DB1F9 at 23:36, Density 0.750, Density Attribute "density", Anisotropy 0.800, Emission Strength 0.000, Blackbody Intensity 0.000, Temperature 1000 K) → Volume
- Displacement (Object Space, Midlevel 0.500, Scale 0.100) → Displacement; its Height input is fed from the Noise chain (wire seen, source socket not readable)
- No animated mapping or keyframes on any of these — observed (no keyed fields).

### 3.2 Final water: object `Circle.002`, mesh `Circle.003`, material `water`

Geometry: Mesh Circle → Grid Fill → Subdivide (count unknown) → moved down into the bowl → later scaled up slightly and nudged +0.01242 m in Z.

Material `water` (one Principled BSDF → Material Output.Surface; nothing on Volume or Displacement):

| Input | Value | Where read |
|---|---|---|
| Base Color | #FCFCFC (HSV 0, 0, 0.971) | 24:20.5 |
| Metallic | 0.000 | 24:13 |
| Roughness | 0.000 | 24:12 |
| IOR | 1.500 (default, untouched) | 24:13 |
| Alpha | 0.636 | 24:16, 35:19 |
| Transmission Weight | 1.000 at 24:13 → **0.727** final | 35:19 |

Modifier stack (top to bottom), observed 25:22 and 25:40:

1. **Displace** — Texture `Texture` (Clouds: Noise Basis Blender Original, Soft, Grayscale, Size 0.25, Depth 2, Nabla 0.03); Coordinates Local; Direction Normal; Strength **−0.300**; Midlevel 0.500; no vertex group.
2. **Subdivision** — Catmull-Clark; Levels Viewport 1; Render 1; Optimal Display on.

Shade Smooth applied. No bump node, no animated mapping, no keyframes on the texture or modifier — the ripples are static (observed: no keyed/driven fields at 25:22).

### 3.3 Vertex painting — observed 27:23–28:12

- Object `CC_Base_Body`, mode Vertex Paint (entered from the mode dropdown).
- Brush asset shelf at the bottom of the viewport; brush **Paint Hard**, Blend Mix, Radius 50 px, Strength 1.000. Second brush **Blur**, Radius 50 px, Strength 1.000.
- Blue #0000FF over the entire body (means "no frostbite"); red #FF0000 on both feet and both shins up to just under the knee; blur along the red/blue border so the transition reaches about knee height.
- Colour attribute name: **`Attribute`** (read in the Color Attribute node at 30:53; the Vertex Paint header also shows "Attribute"). The Data ▸ Color Attributes panel stayed collapsed, so domain (vertex / face corner) and data type are **unknown**, as is whether the attribute already existed.

### 3.4 `Std_Skin_Leg` final node graph (Slot 4 of `CC_Base_Body`)

```
Std_Skin_Leg_Diffuse (Image, sRGB).Color ───────────────► Principled A.Base Color
Std_Skin_Leg_Normal (Image, Non-Color).Color ► Normal Map (Tangent, 1.000) ► Principled A.Normal
Principled A.BSDF ───────────────────────────────────────► Mix Shader A . Shader (1st)
Overcast Cloudy Sky (group).Emission ────────────────────► Mix Shader A . Shader (2nd)
Color Attribute "Attribute".Color ► Separate Color (RGB).Red ► Mix Shader A . Fac

[duplicate] Diffuse / Normal / Normal Map ► Principled B.BSDF ► Mix Shader B . Shader (1st)
Mix Shader A.Shader ─────────────────────────────────────► Mix Shader B . Shader (2nd)
Texture Coordinate (Object = Empty).Object ► Mapping (Point; Loc 0,0,0; Rot 0,0,0; Scale 1,1,1)
      ► Gradient Texture (Linear).Color ► Color Ramp.Fac ;  Color Ramp.Color ► Mix Shader B . Fac
Mix Shader B.Shader ► Material Output.Surface
```

- Principled A and B: Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000 (observed 29:04, 32:05).
- Color Ramp (final, observed 33:36): RGB, **Ease**; stop 0 black at Pos **0.098**; stop 1 white at Pos **0.538**.
- Mix B socket order (plain skin on the first input, frost mix on the second) is read from where the wires end at 31:56 and 32:05 and is consistent with the render: skin is plain where the ramp is black, frosted where it is white (33:42–33:46).
- Overcast Cloudy Sky group: outputs Emission and Normal (Normal unused); inputs and values as in the table row 30:58–31:22. Colours 1–4 are dark blue / mid blue / light blue / near white swatches (not sampled). The inside of the group was never opened — **unknown**.
- Only the leg slot was changed. Head, body, arm and nail slots keep their CC shaders (inferred: never selected after 28:28).

### 3.5 Reveal animation (Empty) — observed 32:52–34:26

- `Empty`, Plain Axes, Size 1 m, rotated 90° while in Front Orthographic (about the view axis, i.e. global Y).
- Keys (all channels inserted with `I`; which channels were keyed was not shown): frame **50** low (below the feet / basin level), frame **90** same position, frame **110** = +0.7082 m in global Z.
- Effect: frost covers the leg below the Empty's height; it climbs from the feet to about the knee between frames 90 and 110, matching the foot entering the water near frame 110.
- Empty's absolute location/rotation fields were never displayed — **unknown**.

### 3.6 Camera keys — observed 35:42–37:08

| Frame | Location (m) | Rotation XYZ Euler | Source |
|---|---|---|---|
| 50 | 0.40572, −2.2664, 1.3234 | 60.007°, −0.000023°, 15.29° | 36:42 |
| middle key (set at 109, then retimed to ≈120) | 0.10808, −1.718, 0.90636 | 67.022°, 0.22818°, 13.048° | 36:10 (values), 36:46–37:08 (retime) |
| 200 | 0.073782, −1.5712, 0.75616 | 68.839°, 0.22818°, 13.048° | 36:22 |

Scale 1.000 on all; Location, Rotation and Scale fields all show keyed colour. Interpolation type and lens were not shown — **unknown**.

### 3.7 Lights at end of range

| Light | Type | Transform | Data |
|---|---|---|---|
| `Area` | Area, Square | Loc −0.17967, −1.834, 1.7946 m; Rot X 55.239°; Scale 2.176 | Power 50 W, Size 1 m, Spread 180°, white |
| `Sun` | Sun | Loc −0.034271, 1.3315, 1.3047 m; Rot 32.528°, 35.67°, 0.000006° | Strength 1.000, Angle 0.526°, colour #FFDC95 |
| World | HDRI | — | "Massage therapy room.001", Strength 1.000 |

(Area data read on the duplicate `Area.001` at 26:26, which is a copy of `Area`; inferred to match.)

### 3.8 Render and output settings (complete list of what was on screen)

- Engine Cycles; Feature Set Supported; Device GPU Compute; Open Shading Language off (39:01).
- Viewport sampling: Noise Threshold ✔ 0.1000; Max 1024; Min 0; Denoise ✘.
- Render sampling: Noise Threshold ✔ 0.1000; Max Samples 256; Min 0; Time Limit 0 s; Denoise ✔ (sub-panel never opened: denoiser, passes, prefilter **unknown**).
- Simplify ✘; Motion Blur ✘; Freestyle ✘ (39:07.5). Light Paths, Volumes, Film, Color Management panels never opened — **unknown**.
- Performance: Threads Auto-Detect; Use Tiling ✔ 2048; Persistent Data ✔.
- Output: 30 fps; frames 50–200 step 1; PNG, RGBA, 8-bit, compression 15 %; File Extensions ✔; Overwrite ✔; Placeholders ✘; Cache Result ✘; path `E:\How to create Zack D films\render sequence\secen 4\`.
- **Resolution: not shown** in this range (the Output tab opened already scrolled past Format). The camera frame is portrait.
- Output ▸ Color Management sub-panel collapsed; Render ▸ Color Management collapsed — view transform, look, exposure **unknown**.

## 4. bpy sketches

Written for Blender 4.3. Not executed by me; confidence noted per block.

### 4.1 Water disc, material, modifiers — confidence: high for API names, medium for mesh density

```python
import bpy, math
bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.25)      # vertices/radius NOT from the video
water = bpy.context.object
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.fill_grid()                                          # needs an even vertex count
bpy.ops.mesh.subdivide()                                          # cut count not shown
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.shade_smooth()

mat = bpy.data.materials.new("water"); mat.use_nodes = True
p = mat.node_tree.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value = (0.971, 0.971, 0.971, 1)   # 0.971 = linear Value shown in the picker (hex #FCFCFC)
p.inputs["Roughness"].default_value = 0.0
p.inputs["IOR"].default_value = 1.5
p.inputs["Alpha"].default_value = 0.636
p.inputs["Transmission Weight"].default_value = 0.727
water.data.materials.append(mat)

tex = bpy.data.textures.new("Texture", 'CLOUDS')
tex.noise_basis = 'BLENDER_ORIGINAL'; tex.noise_type = 'SOFT_NOISE'
tex.cloud_type = 'GRAYSCALE'; tex.noise_scale = 0.25; tex.noise_depth = 2; tex.nabla = 0.03
d = water.modifiers.new("Displace", 'DISPLACE')
d.texture = tex; d.texture_coords = 'LOCAL'; d.direction = 'NORMAL'
d.strength = -0.3; d.mid_level = 0.5
s = water.modifiers.new("Subdivision", 'SUBSURF'); s.levels = 1; s.render_levels = 1
```

### 4.2 Colour attribute by script instead of brush — confidence: medium (domain/type are my choice, not observed)

```python
me = bpy.data.objects["CC_Base_Body"].data
ca = me.color_attributes.get("Attribute") or me.color_attributes.new("Attribute", 'FLOAT_COLOR', 'POINT')
knee_z = 0.45        # NOT from the video: pick from the rig; red below, blue above, blend over ~10 cm
for v in me.vertices:
    t = min(max((knee_z - v.co.z) / 0.10, 0.0), 1.0)   # 0 above knee, 1 on the shin; legs only in practice
    ca.data[v.index].color = (t, 0.0, 1.0 - t, 1.0)
me.color_attributes.active_color = ca
```
A height test in rest pose also catches nothing but legs only if the arms are above the knee line; restrict to the leg material's faces (`polygon.material_index == 3`) to be safe.

### 4.3 Frostbite shader — confidence: high for node types/sockets, medium for Mix B input order, low for the cloud group (third-party asset)

```python
mat = bpy.data.materials["Std_Skin_Leg"]; nt = mat.node_tree; N, L = nt.nodes, nt.links
out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
def skin():
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    d = N.new("ShaderNodeTexImage"); d.image = bpy.data.images["Std_Skin_Leg_Diffuse.png"]   # image datablock names not read
    n = N.new("ShaderNodeTexImage"); n.image = bpy.data.images["Std_Skin_Leg_Normal.png"]
    n.image.colorspace_settings.name = 'Non-Color'
    nm = N.new("ShaderNodeNormalMap")
    L.new(d.outputs["Color"], bsdf.inputs["Base Color"])
    L.new(n.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return bsdf
skin_a, skin_b = skin(), skin()

frost = N.new("ShaderNodeGroup")
frost.node_tree = bpy.data.node_groups["Overcast Cloudy Sky"]     # BlenderKit asset; any emissive icy-blue shader can stand in
for k, v in {"Global Scale": 4.6, "X Aspect Radio": 0.8, "Y Aspect Radio": 1.4, "Z Aspect Radio": 1.1}.items():
    frost.inputs[k].default_value = v                              # the asset spells it "Radio"

vc = N.new("ShaderNodeVertexColor"); vc.layer_name = "Attribute"
sep = N.new("ShaderNodeSeparateColor"); sep.mode = 'RGB'
mix_a = N.new("ShaderNodeMixShader")
L.new(vc.outputs["Color"], sep.inputs["Color"]); L.new(sep.outputs["Red"], mix_a.inputs["Fac"])
L.new(skin_a.outputs["BSDF"], mix_a.inputs[1]); L.new(frost.outputs["Emission"], mix_a.inputs[2])

empty = bpy.data.objects.new("Empty", None); bpy.context.collection.objects.link(empty)
empty.empty_display_type = 'PLAIN_AXES'; empty.empty_display_size = 1.0
empty.rotation_euler = (0, math.radians(90), 0)    # sign inferred: local +X must point DOWN so frost sits below the Empty

tc = N.new("ShaderNodeTexCoord"); tc.object = empty
mp = N.new("ShaderNodeMapping")
gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = 'LINEAR'
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'EASE'
cr.color_ramp.elements[0].position = 0.098; cr.color_ramp.elements[1].position = 0.538
mix_b = N.new("ShaderNodeMixShader")
L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], gr.inputs["Vector"])
L.new(gr.outputs["Color"], cr.inputs["Fac"]);     L.new(cr.outputs["Color"], mix_b.inputs["Fac"])
L.new(skin_b.outputs["BSDF"], mix_b.inputs[1]);   L.new(mix_a.outputs["Shader"], mix_b.inputs[2])
L.new(mix_b.outputs["Shader"], out.inputs["Surface"])

z0 = empty.location.z                                # start below the feet
for f, dz in ((50, 0.0), (90, 0.0), (110, 0.7082)):
    empty.location.z = z0 + dz; empty.keyframe_insert("location", frame=f)
```
Check after running: move the Empty up by hand; if the frost appears *above* it instead of below, flip the Y rotation to −90°.

### 4.4 Lights — confidence: high

```python
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); bpy.context.collection.objects.link(sun)
sun.location = (-0.034271, 1.3315, 1.3047)
sun.rotation_euler = (math.radians(32.528), math.radians(35.67), 0)
sun.data.energy = 1.0; sun.data.angle = math.radians(0.526)
sun.data.color = (1.0, 0.716, 0.303)     # linear RGB from picker HSV 0.099/0.697/1.000 (hex #FFDC95); G is my conversion
area = bpy.data.objects["Area"]; area.scale = (2.176,)*3; area.rotation_euler[0] = math.radians(55.239)
area.data.energy = 50; area.data.shape = 'SQUARE'; area.data.size = 1.0
```

### 4.5 Camera keys — confidence: high

```python
cam = bpy.data.objects["Camera"]; r = math.radians
for f, loc, rot in (
    (50,  (0.40572, -2.2664, 1.3234),   (60.007, -0.000023, 15.29)),
    (120, (0.10808, -1.718, 0.90636),   (67.022, 0.22818, 13.048)),   # frame ≈120, read off the timeline
    (200, (0.073782, -1.5712, 0.75616), (68.839, 0.22818, 13.048))):
    cam.location = loc; cam.rotation_euler = tuple(r(a) for a in rot)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
```

### 4.6 Render and output — confidence: high (resolution deliberately left out: not shown)

```python
sc = bpy.context.scene; c = sc.cycles; rd = sc.render
rd.engine = 'CYCLES'; c.feature_set = 'SUPPORTED'; c.device = 'GPU'
c.use_adaptive_sampling = True; c.adaptive_threshold = 0.1
c.samples = 256; c.adaptive_min_samples = 0; c.time_limit = 0; c.use_denoising = True
c.use_preview_adaptive_sampling = True; c.preview_adaptive_threshold = 0.1
c.preview_samples = 1024; c.use_preview_denoising = False
c.use_auto_tile = True; c.tile_size = 2048; rd.use_persistent_data = True
rd.fps = 30; sc.frame_start = 50; sc.frame_end = 200; sc.frame_step = 1
im = rd.image_settings; im.file_format = 'PNG'; im.color_mode = 'RGBA'; im.color_depth = '8'; im.compression = 15
rd.use_file_extension = True; rd.use_overwrite = True; rd.use_placeholder = False; rd.use_render_cache = False
rd.filepath = "//render sequence/scene 4/"          # artist used an absolute E:\ path
```

## 5. Pitfalls the artist hits or warns about

| Time | Pitfall | What he does |
|---|---|---|
| 20:20–21:12 | Ocean modifier makes a sheet far larger than the basin and is awkward to trim | deletes it; uses a grid-filled circle + Displace instead |
| 23:26–23:52 | Downloaded "Sea Water" material would not take a new colour ("a glitch") | undoes, unlinks it and builds a one-node Principled material |
| 24:53 | Displace at Strength 1.000 with a Clouds texture on a low-poly disc gives spikes | Strength −0.3, then Subdivision + Shade Smooth |
| 26:26–26:38 | Extra area light looked wrong | deletes it |
| 33:10–33:18 | Moving the Empty up does not move the mask: a Linear Gradient Texture reads the object's X axis, so a vertical wipe needs the Empty turned 90° | rotates the Empty 90° |
| 32:38 → 33:30 | Constant ramp gives a hard cut | switches to Ease and spreads the stops (0.098 / 0.538) |
| 34:58–35:19 | Raising Alpha did not hide the foot under water ("nothing happened… not alpha") | lowers Transmission Weight to 0.727 |
| 35:22–36:22 | Camera stops dead after its last key (frame 109) | adds a third key at frame 200 |
| 36:34–36:53 | First camera move too fast | drags the middle key later (≈120) |
| 37:00–38:32 | Right hand "looking like robotic" | re-poses `hand_ik.R` / `upper_arm_ik.R` at frames 50 and 109; says "hopefully it will not affect our scene" (38:00) — arm keys can fight earlier animation |
| 39:32 | Output folder typed as "secen 4" | left as is |
| general | Leg material is rebuilt from two texture maps only, so the legs lose the CC skin shader's subsurface/roughness look while head, body and arms keep it | not mentioned by the artist |

## 6. Open questions (targets for a second look)

1. **Render resolution and aspect** — never on screen in 19:44–40:07. Check parts 1–3 or the first half of this part.
2. **Colour management** (view transform, look) — panels collapsed at 39:07.5 and 39:13.5.
3. **Denoiser type / passes** — Render ▸ Denoise sub-panel not opened (39:01–39:07).
4. **Colour attribute domain and data type**, and whether `Attribute` pre-existed from the scene 1 character — Color Attributes panel collapsed (27:14–28:15).
5. **Empty transform**: absolute location and the sign of the 90° rotation (33:18). Only the +0.7082 m Z delta is certain.
6. **Mesh density of the water**: circle vertex count, Grid Fill span/offset, number of Subdivide passes (21:20–21:38).
7. **Overcast Cloudy Sky group internals** and its four colour swatches (never opened; 30:27–31:22).
8. **Mix Shader B input order** — read from wire end points on small nodes (31:56, 32:05); behaviour agrees, sockets themselves are a few pixels tall.
9. **Middle camera key frame** — ≈120 from timeline diamond position (36:52.6, 37:08), not from a numeric field.
10. **Water disc final scale and location**; Point-light power; camera lens; keyframe interpolation types.
11. Whether the animation was actually rendered — the part ends after Save As; no Render Animation is shown.
12. 31:29–31:47 node duplication and 32:24 "Ctrl …" shortcut: shortcuts are not legible in the key overlay at the frames I opened.

## 7. Analyst notes (my own knowledge, not from the video)

- The Alpha 0.636 on the water is carried along from the first experiment; with Transmission 0.727 it is doing little that transmission is not already doing, and alpha < 1 adds transparent bounces in Cycles. For a reproduction I would test Alpha 1.0 and tune Transmission alone.
- IOR was left at the Principled default 1.5; real water is about 1.33 (the discarded BlenderKit material used 1.333).
- The 32:24 shortcut is very likely Node Wrangler's Ctrl+T (adds Texture Coordinate + Mapping to the selected texture node); the caption "Ctrl D" is a mis-hearing. Not verified on screen.
- The two-mask design is sound and reusable: a painted attribute says *where* the effect may appear, an Empty-driven gradient says *how far* it has spread. One Mix Shader with `Fac = Red × ramp` (a Math Multiply node) would do the same with half the nodes and no duplicated skin chain.
- Gradient Texture Linear outputs clamp(x) of its input vector, so with Object coordinates the ramp's 0.098–0.538 band is about 0.44 m wide in the Empty's local X; scaling the Empty changes the softness of the frost edge.
- Emission-only frost (the group's Emission output is a shader) glows regardless of lighting; that is why the legs read bright blue in the dim room. If a lit ice look is wanted, feed the pattern into Base Color/Roughness of a Principled instead.
- Persistent Data helps here because only the Empty, camera and armature animate; it costs VRAM (the artist's card shows 3.6 / 8.0 GiB).
- Vertex paint in 4.3 writes to the active colour attribute; a Color Attribute node with an empty name field uses the render-default attribute, so naming it explicitly ("Attribute") as the artist did is the safer habit.
