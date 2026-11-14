# T2_P1a: part 1 of 8, scene 1 set-up (road, mountains, bike, rider, pose, first light and material pass)

## 1. Header

| Item | Value | Grade |
|---|---|---|
| Video id | GqVpTZ6SlDA | |
| Part | 1 of 8 | |
| Range covered | 0:00:00 to 0:15:32 | |
| Blender version | **4.3.2**. Title bar reads "* (Unsaved) - Blender 4.3.2" and the status bar reads "4.3.2" | observed 1:36, again at 5:33, 10:24, 15:17 |
| File state | Never saved in this range (title bar still "(Unsaved)" at 15:17) | observed |
| GPU memory | Status bar "VRAM: 1.5/8.0 GiB" at start, 4.2/8.0 GiB once Cycles preview runs (an 8 GB card) | observed 1:36, 15:17 |
| OS / capture | Windows, Bandicam 2023 | observed 10:02 (Alt-Tab switcher) |
| Reference short | youtube.com/shorts/NtrUJIBHKyk, "Man Freezes Legs For Insurance Fraud", channel @zackdfilms | observed 1:00 |
| Asset source 1 | **BlenderKit** add-on (asset bar and search field in the 3D viewport header; "BlenderKit" tab in the node editor sidebar). Used for road, mountain, HDRI and motorbike. The narrator's "Blender gate / vendor gate" is BlenderKit | observed 1:47, 2:42, 14:31; said 1:30 that only free assets are used |
| Asset source 2 | **Mixamo** (mixamo.com): character "Remy" plus the "Male Sitting Pose" animation, downloaded as FBX | observed 9:22 to 10:06 |
| Add-ons visible | N-panel tabs: Create, CC/iC Link, Item, Mixamo, FaceBuilder, GeoTracker, FaceTracker, City Generator, Screencast Keys. Node editor sidebar tabs: Node, Tool, View, Options, BlenderKit, Node Wrangler. Armature data tab shows a "Rigify" panel. Only BlenderKit and Screencast Keys are actually used in this range | observed 1:55, 14:31, 12:16 |

**Clock warning for the lead.** The contact-sheet tile labels run about 5 s ahead of the real video time. A tile labelled T shows the frame that `grab.py` returns at about T+5 s. Checked twice: the Shift+A menu is on the tile labelled 5:15 but in grabs it is absent at 5:19.0 and present at 5:20.5; the Blender splash is on the tile labelled 1:00 while the grab at 1:00 still shows YouTube. `tools/sheets.py` uses `fps=1/5:round=down`, which fits. The transcript agrees with the grab clock. **All times below are grab (true video) times.**

Frames opened: 21 contact sheets and about 80 grab images (about half single frames or crops, half multi-frame strips). I did not inspect every frame.

## 2. Timestamped table

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 0:00 to 1:03 | Intro; plays the reference short and says it will be rebuilt in 7 scenes (about 30 to 32 s total) | Browser | said 0:22 to 1:03 | No Blender work |
| 1:05 to 1:30 | Default scene cleared | 3D Viewport, Object Mode | Camera, Cube, Light all selected (observed 1:27); scene empty with only "Collection" (observed 1:36). Shortcut not shown (screencast keys not yet on) | Empty scene |
| 1:36 | Version check | Title bar | "Blender 4.3.2" (observed) | |
| 1:47 to 2:00 | BlenderKit asset bar opened; Screencast Keys turned on | Viewport header; N panel, Screencast Keys tab | "Screencast Keys" checkbox ticked (observed 1:55) | Key presses shown bottom-left of the viewport from here on |
| 2:37 to 2:50 | Road asset | BlenderKit search field, asset type = model | Query "road"; "Found 1562"; asset **"Dirt Road (Photoscanned)" by Nik Kottmann**, rating 8 (observed 2:42). Lands as collection "Dirt Road (Photoscan…" holding one mesh object at 0,0,0, scale 1 (observed 2:57, 3:46) | One road tile at the origin |
| 2:57 to 3:02 | Mountain asset | BlenderKit search | Query "mountain"; "Found 1089 results"; asset **"Snow Mountain" by Arfat Ikhte Rohman**, rating 9 (observed 2:59). Collection "Snow Mountain" with one mesh (observed 3:02) | Small mountain mesh on the road tile |
| 3:07 to 3:26 | HDRI | BlenderKit asset-type buttons switched to HDR, then search | Empty query: "Found 5311 results" (observed 3:07). Query "mountain": "Found 755 results" (observed 3:17). Status text "downloading Aerial Canadian Mountain  Sunset" (observed 3:24). Author "EB Adventure Photoscans", rating 10 (observed on sheet tile 3:15, low resolution) | World replaced by the HDRI; world datablock later reads "Aerial Canadian Mountain  Sunset.001" (observed 15:17) |
| 3:28 to 3:32 | Viewport to Rendered shading to see the sky | Viewport header shading buttons | Rendered button active (observed 3:46). Engine is still EEVEE at this point (inferred: the engine field reads EEVEE at 14:47 before he changes it) | HDRI visible behind the road |
| 3:38 to 4:07 | Road tiled along Y | Shift+D, then move locked to Y (key display "Shift + D", header "along global Y") | Object Y locations read: base 0 m; .001 13.374 m; .002 26.688 m; .003 40.062 m; .004 53.896 m; .006 80.22 m (observed 3:51 to 4:07). X, Z stay 0, scale 1. Tiles are placed by eye, later ones in groups: a group move of "66.85 m along global Y" (observed 4:06). Final tile count: unknown (outliner list runs past the visible area; at least 8 rows seen at 4:07) | One straight road about 13.4 m per tile, at least 80 m long (inferred from the Y values) |
| 4:12 to 4:29 | Near mountain scaled and placed beside the road | Viewport back to Solid; S, G; Front and Top orthographic views | "Snow Mountain": Location X -7.8874, Y -1.3263, Z -2.1118 m; Scale 4.872 uniform (observed 4:29) | Mountain sits beside the road and slightly below road level (said 4:20: lower it a little below the road) |
| 4:32 to 4:47 | Near row of mountains | Shift+D, Y; one copy also R, Z, 90 | .001 Y 8.2724 m; .002 Y 17.9 m with Rotation Z 90°; .003 Y 27.679 m; all X -7.8874, Z -2.1118, scale 4.872 (observed 4:36 to 4:47). Key display "R, Z, Numpad 9, Numpad 0, Numpad Enter" (observed 4:37) | Row of small mountains along one side; rotation hides the repetition (said 4:40) |
| 4:51 to 5:01 | Far row of big mountains for depth | Shift+D on several copies, S, G | "Snow Mountain.006": Location X -27.185, Y -9.3942, Z -6.3019 m; Scale 12.504 uniform (observed 5:01, 5:21). Mid-drag scale values 15.077 and 9.423 were passed through | Second, larger row further from the road |
| 5:07 to 5:09 | Screen split | Area split (status bar "Select Split") | Vertical split: narrow viewport left, main viewport right (observed 5:07, 5:09) | Left pane becomes the camera/render preview, right pane the work view |
| 5:20 to 5:24 | Camera | Shift+A, Camera; then Numpad 0 | Key display "Shift + A" (observed 5:21), "Numpad 0" (observed 5:23). New camera: Location 0,0,0; Rotation X 70.16°, Y about 0°, Z 85.44° (observed 5:23, strip at reduced size, digits medium confidence) | "Camera" object; main viewport in Camera Perspective |
| 5:28 to 5:36 | Resolution | Properties, Output tab, Format | Resolution X **1080 px**, Y **1920 px**, **100 %**; Aspect 1.000 / 1.000; Render Region off (observed 5:33, 5:42) | Vertical 9:16 frame |
| 5:38 to 5:44 | Frame rate | Output tab, Frame Rate menu | 24 fps before (observed 5:33); **30 fps** after (observed 5:44, 6:42) | 30 fps |
| same panel | Frame range, output path | Output tab | Frame Start 1, End 250, Step 1; Output "/tmp\\"; File Extensions on. All untouched in this range (observed 6:42) | Defaults (he sets 180 frames after 15:32, outside my range) |
| 5:47 to 5:56 | Left pane to camera view and made full height | Numpad 0 in left pane; area border dragged ("Resize") | Left pane reads "Camera Perspective" (observed 5:53) | Left pane = portrait camera preview |
| 5:59 to 6:16 | Camera framed on road and mountain | Navigation in camera view plus G, Z | Key display "G, Z" (observed 6:08); operator panel "Move" (observed 6:10). Padlock icon under the camera icon in the right pane looks closed at 6:42 (inferred: Lock Camera to View is on, so navigating moves the camera). Final camera transform: unknown, never shown | Camera low at road level, looking along the mountains |
| 6:16 to 6:18 | Overlays off in the left pane | Overlay toggle in the left pane header | Grid and outlines gone in the left pane (observed 6:18) | Clean preview |
| 6:28 to 6:34 | Gap in the mountain line filled | Shift+D on one Snow Mountain, Y | New object "Snow Mountain.009"; header "-8.19 m along global Y" mid-drag (observed 6:31) | Hole in the skyline closed as seen through the camera |
| 6:38 to 6:42 | Left pane to Rendered | Shading buttons | Textured mountain, road and HDRI sky in left pane (observed 6:42) | Live render preview |
| 7:01 to 7:26 | Motorbike asset | BlenderKit, asset type back to model | Query "bike"; "Found 3567 results" (observed 7:12); asset **"Heavy Bike" by Adeel afzal**, rating 6 (observed 7:16). Lands as collection "Heavy Bike" with an **Empty named "Heavy Bike"** as parent of the parts (observed 7:39) | Red bike on the road, facing the wrong way |
| 7:38 to 7:41 | Bike turned round | Empty selected; R, Z, 180, Enter | Key display "R, Z, Numpad 1, Numpad 8, …"; header "Rotation: [18\|] = 18° along global Z" while typing (observed 7:39); narrator says 180 (said 7:38) | Bike faces along the road |
| 7:44 to 8:01 | Bike lifted onto the road surface | G, Z, Up Arrow nudges, Return | First lift: "Up Arrow x15", last header value 0.1462 m (observed 7:46). Second lift: "Up Arrow x6", 0.01196 m (observed 8:00) | Wheels rest on the scanned road instead of sinking in. Total lift about 0.158 m (inferred by adding the two) |
| 8:15 to 9:05 | Character chosen | mixamo.com, Characters tab | Character "REMY" (observed 9:22) | |
| 9:05 to 9:26 | Pose animation chosen | Mixamo, Animations tab | Search "sitting"; "Male Sitting Pose" (the tile in the middle column; a second tile has the same name); viewer title "MALE SITTING POSE ON REMY"; Overdrive 50; Character Arm-Space 50; Mirror off; timeline "0 / 1" (observed 9:22, 9:43, 9:56) | A static sitting pose |
| 9:38 to 9:56 | Download | Mixamo Download Settings | Format **FBX Binary(.fbx)**; Skin **With Skin**; Frames per Second **30** (menu offers 24, 60, 30); Keyframe Reduction **none** (observed 9:43, 9:47) | File "Male Sitting Pose" (.fbx), 27,665 KB, in E:\How to create Zack D films\Mixamo (observed 10:06) |
| 10:24 to 10:37 | New collection for the rider | Outliner | "Collection 2" created (observed 10:24), renamed **"character"** and active (observed 10:37) | Import goes into "character" |
| 10:37 to 10:45 | FBX import | File, Import, FBX (said 10:28); Blender File View | Options as shown: Custom Normals on; Subdivision Data off; Custom Properties on; Import Enums As Strings on; Image Search on; Vertex Colors sRGB; Scale 1.00; Decal Offset 0.00; Apply Transform off; Use Pre/Post Rotation on; Manual Orientation off (greyed -Z Forward, Y Up); Animation on (observed 10:37, 10:42). Nothing changed from what the panel showed on opening | Object **"Armature"** in "character" (observed 10:46); far larger than the bike and facing backwards |
| 10:49 to 10:57 | Rider turned, shrunk, seated | R, Z, 180, Numpad Enter; S; G | Key display "R, Z, Numpad 1, Numpad 8, Numpad 0, Numpad Enter, S" then "G" (observed 10:51 to 10:55); header "180° along global Z" (observed 10:51). Scale factor: unknown (dragged, not typed). Move read mid-drag "Dz: 0.5326 m" (observed 10:56). Right Orthographic view used | Rider roughly on the seat |
| 11:02 to 11:07 | Isolate rider and bike | Ctrl+click to add the bike, Ctrl+Numpad+ repeated, then "/" | Key display "Ctrl + Numpad + x10", then "/" (observed 11:03 to 11:06); viewport label "User Perspective (Local)" (observed 11:09) | Local View in the right pane: only bike and rider. Left pane still shows the full rendered scene |
| 11:23 to 11:31 | Camera reframed on the rider | Camera selected in the Outliner; left pane navigated; one "Move" | Left pane goes from a wide shot to bike and rider filling the frame (observed 11:21 to 11:28); padlock in left pane closed from 11:25 (inferred: Lock Camera to View) | Portrait framing: full bike, rider, mountain behind |
| 11:33 to 11:38 | Camera keyed | I in the viewport with the camera selected | Key display "I"; object name text turns yellow (observed 11:33); a key diamond at frame 1 in the timeline (observed 11:37, 12:18) | Camera transform keyed on frame 1 "to preserve the camera angle" (said 11:30) |
| 11:37 | Timeline made taller in the right pane | Area border drag | (observed 11:37) | |
| 11:44 to 12:06 | Rider size and seat position fine-tuned | S and G in Right Orthographic | Header reads "Scale X: 1.0308 Y: 1.0308 Z: 1.0308" (observed 11:54), "Scale X: 0.9886 …" (observed 11:56), "Dy: -0.04591 m Dz: -0.03279 m" (observed 11:52). These are per-drag factors, not the final object scale. Final Armature scale: unknown | Hips on the seat |
| 12:10 to 12:14 | Pose Mode | Mode menu in the viewport header (Object Mode, Edit Mode, Pose Mode listed) | Header reads "Pose Mode" (observed 12:18) | |
| 12:16 to 12:18 | Bones drawn over the mesh | Properties, Armature data tab, Viewport Display | Display As Octahedral; Names off; Shapes on; Bone Colors on; **In Front on**; Axes off; Relations Tail (observed 12:18) | Skeleton visible through the body |
| 12:23 to 12:26 | Imported keys removed | A in the viewport (all bones), then X over the timeline | Key display "A x2" then "X"; menu with "Delete Keyframes / Clean Keyframes / Clean Channels" (observed 12:24); key diamond at frame 1 present at 12:23, gone at 12:25 | Pose stays, but nothing holds it in place any more, so bones can be re-posed freely |
| 12:30 to 14:02 | Rider posed on the bike | Pose Mode; click a bone, R (also R R, R Z, R X); views Right, Left, Back, Top orthographic and free | Bones named in the viewport text: mixamorig:LeftFoot, RightFoot, RightUpLeg, Spine, RightHand, RightHandMiddle1, RightHandThumb2, Head (observed 12:41 to 13:51). Sample header values: "Rotation: -18.36 along global Z" (12:41), "Rotation: 4.53" (13:09), "Rotation: 14.16" (13:16), "Rotation: -14.36 along global Z" (13:44). Key display "R x2" (12:40), "R, X" and "R, Z" (13:23, 13:44). Passage plays at normal speed with little talk from 13:05 to 13:40 | Feet on pegs, knees against the tank, hands on the grips, fingers curled, torso and head tilted forward. No keyframe added: timeline is empty at 14:02 (observed) |
| 14:07 to 14:11 | Back to Object Mode, bike body part selected | Viewport | Active object "Cube.024", mesh "Cube.025" (observed 14:31) | |
| 14:14 to 14:18 | Timeline area turned into a Shader Editor | Editor-type menu (list shows Shader Editor, Shift F3) | Shader Editor, Object, Use Nodes on, Slot 1, **"Material.011"**, user count 6 (observed 14:18, 14:31) | Node graph of the bike paint |
| 14:21 | Shows that selection drives the editor | Click on the rider mesh | Object "Body", mesh "Body", material **"Bodymat"**, user count 2; vertex groups named "mixamorig:…" (observed 14:22) | See section 3.4 |
| 14:25 to 14:42 | Bike paint colour changed | Principled BSDF, Base Color swatch, colour picker (HSV) | Before: Hex **#E70903FF**, H 0.000404, S 0.999, V 0.800 (observed 14:31). After: Hex **#E7A45AFF**, H 0.064, S 0.873, V 0.802, A 1.000 (observed 14:42). Unchanged: Metallic 0.671, Roughness 0.158, IOR 1.500, Alpha 1.000 (observed 14:31, 14:41) | Bike turns from red to orange in the preview (observed 14:41) |
| 14:47 to 14:51 | Render engine | Properties, Render tab | Before: Render Engine EEVEE; Viewport samples 16; Render samples 64 (observed 14:47). After: **Cycles**, Feature Set Supported (observed 14:55) | |
| 14:55 to 15:00 | Render device | Render tab, Device | CPU before (observed 14:55); **GPU Compute** after (observed 15:04). Cycles sampling left as shown: Viewport Noise Threshold 0.1000, Max Samples 1024, Min 0, Denoise off; Render Noise Threshold 0.0100, Max Samples 4096, Min 0, Time Limit 0 s, Denoise on (observed 15:04) | Left pane now path-traced; bike headlamp glows (observed 15:17) |
| 15:06 to 15:17 | Sky brightness lowered | Shader Editor switched from Object to World; Background node | World "Aerial Canadian Mountain  Sunset.001"; Strength 1.000 (observed 15:06), typed ".5" / "0.5" (observed 15:10, 15:12), then dragged to **0.600** (observed 15:15, 15:17) | Darker, dusk-like light "evening not the morning" (said 15:10) |
| 15:30 | Shader Editor back to Object | Shader Type menu (Object, World, Line Style) | (observed 15:30) | |

## 3. Per-technique notes

### 3.1 Scene and render set-up (state at 15:32)

| Setting | Value | Grade |
|---|---|---|
| Resolution | 1080 x 1920 at 100 % | observed 5:42 |
| Pixel aspect | 1.000 / 1.000 | observed 5:42 |
| Frame rate | 30 fps (changed from 24) | observed 5:44 |
| Frame range | 1 to 250, step 1 (default, untouched so far) | observed 6:42 |
| Output path | /tmp\ (default, untouched) | observed 6:42 |
| File format, colour management, film transparency | not shown | unknown |
| Render engine | Cycles, Feature Set Supported, Device GPU Compute | observed 15:04 |
| Cycles viewport | Noise Threshold on 0.1000, Max 1024, Min 0, Denoise off | observed 15:04 |
| Cycles render | Noise Threshold on 0.0100, Max 4096, Min 0, Time Limit 0 s, Denoise on | observed 15:04 |
| Lights | No light objects. The default Light was deleted and none added; the Outliner at 15:17 lists only Dirt Road, Snow Mountain, Heavy Bike, Camera, character | observed 1:27, 15:17 |
| World | HDRI "Aerial Canadian Mountain  Sunset.001", Background Strength 0.600 | observed 15:17 |
| Camera | One camera, keyed at frame 1. Lens, sensor, clip range, final transform never shown | unknown |

### 3.2 Environment build

- Everything is stock BlenderKit: one photoscanned road tile, one mountain mesh, one HDRI. No modelling, no modifiers, no geometry nodes (observed: no modifier panel opened in the range).
- Road: copies made with Shift+D and slid along Y by eye, about 13.4 m apart. The narrator says an Array modifier would also do (said 3:45). Tiles are not snapped, so spacing varies by a few centimetres (13.374, 26.688, 40.062, 53.896).
- Mountains, two layers on one side of the road:
  - near row: scale 4.872, X -7.8874 m, Z -2.1118 m, Y steps of roughly 9.6 to 9.8 m (-1.3263, 8.2724, 17.9, 27.679), one copy turned 90° about Z;
  - far row: scale 12.504, X about -27.2 m, Z about -6.3 m.
  Both rows are sunk below the road (negative Z) so their bases hide.
- A later single copy (.009) fills a hole seen through the camera at 6:31. So the set is dressed to the camera, not built as a full world.
- Screen layout: left pane locked to the camera in Rendered shading with overlays off; right pane Solid shading for work. Kept for the whole range.

### 3.3 Character source and rig

- Source: Mixamo "Remy" with "Male Sitting Pose", FBX Binary, With Skin, 30 fps, no keyframe reduction.
- In Blender: one Armature object named "Armature" in collection "character". Bones carry the "mixamorig:" prefix (observed 12:41). Child meshes exist (at least "Body" with material "Bodymat"); the full child list was never expanded (unknown).
- Rig type: the plain Mixamo FK skeleton. No IK, no constraints, no control shapes were added in this range (observed: Bone Collections list empty at 12:18; the Rigify panel shows only an unused "Generate Rig" button at 12:16). The "Mixamo" N-panel tab was not opened.
- The FBX arrives with one key at frame 1 (the pose). The artist deletes it, then poses by hand.

### 3.4 Materials seen

**Bike paint "Material.011"** (object Cube.024, 6 users):

```
Principled BSDF                       Material Output (All)
  Base Color  #E7A45A (was #E70903)     BSDF -> Surface
  Metallic    0.671
  Roughness   0.158
  IOR         1.500
  Alpha       1.000
```
No texture nodes. Because the material has 6 users, one colour change repaints every part that shares it (observed in the preview at 14:41).

**Rider "Bodymat"** (object Body, 2 users), observed 14:22, node text too small to read values:
- three Image Texture nodes stacked on the left, a Normal Map node below them, one Principled BSDF, one Material Output;
- links: texture outputs into the Principled BSDF, Normal Map into Normal, BSDF into Surface (observed as wires; which socket each texture feeds is unknown).
The artist does not edit it.

**World "Aerial Canadian Mountain  Sunset.001"**, observed 15:17:
```
[image node, name ends "-bdea-1bdc"] Color -> Background.Color
Background (Strength 0.600) -> World Output.Surface (target All)
```
Anything left of the image node (Mapping, Texture Coordinate) is off-screen: unknown. HDRI rotation was not touched.

### 3.5 Keyframes in this range

| Object | Frame | What | Grade |
|---|---|---|---|
| Camera | 1 | Transform key inserted with I | observed 11:33, 11:37 |
| Armature | 1 | Imported pose key, deleted | observed 12:23 to 12:25 |
| Armature after posing | none | Timeline empty | observed 14:02 |

No interpolation, Dope Sheet or Graph Editor work in this range.

## 4. bpy sketches

All sketches target 4.3. None was run for this report; confidence is stated per block.

**Scene and render set-up** (high confidence, standard properties):
```python
import bpy
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 1080, 1920
s.render.resolution_percentage = 100
s.render.fps = 30
s.render.engine = 'CYCLES'
s.cycles.device = 'GPU'
# GPU also needs a backend picked once in Preferences > System (medium confidence on names per machine):
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'OPTIX'      # or 'CUDA', 'HIP', 'METAL', 'ONEAPI'
p.get_devices()
for d in p.devices: d.use = True
```

**Clear the default scene** (high):
```python
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
```

**BlenderKit assets** (low confidence for automation). The add-on's search and download operators are not a documented, stable API and need a logged-in session, so I would not script them from memory. Workable route: download each asset once in the UI, then append from the cached .blend:
```python
with bpy.data.libraries.load(path_to_cached_blend, link=False) as (src, dst):
    dst.collections = list(src.collections)
for c in dst.collections: bpy.context.scene.collection.children.link(c)
```

**Road and mountain rows** (high):
```python
def row(src, n, dy, coll):
    out = []
    for i in range(1, n):
        o = src.copy()              # shares mesh data, as Shift+D does not; use src.data.copy() for full copies
        o.location.y = src.location.y + i * dy
        coll.objects.link(o); out.append(o)
    return out
road = bpy.data.objects['Dirt Road (Photoscanned)']
row(road, 8, 13.374, road.users_collection[0])
m = bpy.data.objects['Snow Mountain']
m.location = (-7.8874, -1.3263, -2.1118); m.scale = (4.872,)*3
near = row(m, 4, 9.7, m.users_collection[0]); near[1].rotation_euler.z = 1.5708
far = m.copy(); far.location = (-27.185, -9.3942, -6.3019); far.scale = (12.504,)*3
m.users_collection[0].objects.link(far)
```

**HDRI world** (high for the node build; the file path is yours):
```python
w = bpy.data.worlds.new('Sky'); w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']; env = nt.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(hdr_path)
nt.links.new(env.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 0.6
bpy.context.scene.world = w
```

**Camera** (high for creation; the transform must be set by you, the tutorial never shows it):
```python
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
cam.keyframe_insert('location', frame=1); cam.keyframe_insert('rotation_euler', frame=1)
# Lock Camera to View is a per-viewport flag: space_view3d.lock_camera = True  (medium, needs a 3D View space)
```

**Bike** (high):
```python
import math
e = bpy.data.objects['Heavy Bike']          # the parent Empty
e.rotation_euler.z += math.radians(180)
e.location.z += 0.158                        # sum of the two lifts read; depends on the road mesh under the wheels
```

**Mixamo FBX import** (high; arguments match the dialog as shown):
```python
col = bpy.data.collections.new('character'); bpy.context.scene.collection.children.link(col)
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children['character']
bpy.ops.import_scene.fbx(filepath=fbx_path, global_scale=1.0, use_anim=True,
                         use_custom_normals=True, use_image_search=True,
                         automatic_bone_orientation=False)
arm = next(o for o in bpy.context.selected_objects if o.type == 'ARMATURE')
arm.rotation_euler.z += math.radians(180)
# arm.scale *= k   # k unknown: the artist drags until the rider fits the bike
```

**Drop the imported key, keep the pose** (high):
```python
arm.animation_data_clear()      # removes the action link; current pose values remain on the bones
arm.show_in_front = True        # object-level "In Front" (same checkbox the Armature tab shows)
```

**Pose a bone** (high for the mechanism; the angles are not recoverable from the video):
```python
pb = arm.pose.bones['mixamorig:RightUpLeg']
pb.rotation_mode = 'XYZ'                     # Mixamo bones import as quaternion
pb.rotation_euler.x += math.radians(-15)     # example value only
```

**Local view** (medium, needs a 3D View context override): `bpy.ops.view3d.localview()` with rider and bike selected. Not needed for a scripted build.

**Bike paint** (high):
```python
bsdf = bpy.data.materials['Material.011'].node_tree.nodes['Principled BSDF']
from mathutils import Color
c = Color(); c.hsv = (0.064, 0.873, 0.802)
bsdf.inputs['Base Color'].default_value = (c.r, c.g, c.b, 1.0)
```
Medium confidence that these HSV numbers reproduce #E7A45A exactly: the picker's hex is display-referred while the socket stores scene-linear values.

## 5. Pitfalls

Hit or warned about by the artist:
- Tutorial assumes prior Blender knowledge (said 1:10).
- Bike asset arrives facing backwards and sunk into the road; fixed with R Z 180 and small Z nudges (observed 7:38 to 8:01).
- Mixamo character arrives much larger than the bike and facing backwards; fixed with R Z 180 and an eyeballed scale (observed 10:46 to 10:57).
- The imported pose is keyed; he deletes the key before posing (observed 12:23). If the key is left in and a bone is rotated without re-keying, the pose snaps back on the next frame change (analyst inference, he does not say why).
- Only the camera-facing side needs care: the right arm and right leg are posed precisely, the left side roughly (said 12:40 to 13:05).
- Mountain skyline had a hole when seen through the camera; one more copy fixed it (observed 6:28, said 6:20).
- Mixamo download frame rate set to 30 to match the scene (said 9:40).

Seen but not mentioned:
- BlenderKit tooltips on some assets read "Made in Blender 4.4.1! Caution advised." / "4.4.3" in red (observed 1:47, 2:37) while he runs 4.3.2. No such line on the road, mountain or bike tooltips (observed 2:42, 2:59, 7:16); the HDRI tooltip was only read at low resolution.
- The pose is never keyed after posing (timeline empty at 14:02). It holds only because nothing else drives the bones.
- The file is unsaved for the whole 15 minutes.
- Road tiles are hand-placed, so seams are uneven.
- Cycles "GPU Compute" only works if a backend is enabled in Preferences; that step is not shown.
- No light other than the HDRI at strength 0.6: the rider's face is dim in the preview at 15:17.

## 6. Open questions

| Question | Where to look |
|---|---|
| Final camera location, rotation, focal length | Never displayed in 0:00 to 15:32. A later part may open the camera's Object or Data tab |
| Is "Lock Camera to View" really what moves the camera? I infer it from a closed padlock icon | 5:56 to 6:16 and 11:23 to 11:31, zoom on the padlock under the camera icon and on the N panel if opened |
| Final Armature scale and location | Object tab is never shown with the Armature active; 10:53 and 11:44 to 12:06 only give per-drag factors |
| Exact number of road tiles and the Y of ".005" and later copies | Outliner at 4:02 to 4:08 is cut off; a scrolled Outliner later would settle it |
| Exact transforms of Snow Mountain .004, .005, .007, .008, .009 | 4:47 to 5:01 and 6:31 to 6:36 with the Object tab cropped at full resolution |
| World node tree left of the image node (Mapping? rotation?) | 15:06 to 15:30, the tree is never panned left |
| Which texture feeds which Principled input in "Bodymat" | 14:21 to 14:23, crop the node editor at full resolution |
| Children of the "Heavy Bike" Empty and of the Armature (object names) | Outliner rows stay collapsed in this range |
| Camera rotation at creation (70.16°, 85.44°) read from a reduced strip | 5:23 to 5:27, crop the Transform panel at full resolution |
| Whether the HDRI author is "EB Adventure Photoscans" (read on a low-resolution sheet tile) | grab 3:19 to 3:21 at full resolution |

## 7. Analyst notes (my own, not from the video)

- The non-zero rotation on the freshly added camera is expected: Blender aligns a new camera to the current view, so it is not a value the artist chose.
- Deleting keys in the timeline while all bones are selected in Pose Mode is equivalent to clearing the armature's action for a one-key FBX. `animation_data_clear()` is the clean scripted form.
- Mixamo FBX files normally import with a 0.01 object scale on the armature. If our import shows the same, apply or account for it before parenting the rider to the bike in the next step, or child offsets will look odd.
- For our pipeline the reusable ideas here are small: dress the set only to the camera, keep one pane as a locked camera preview, light with a single HDRI at reduced strength, and start from a library pose then correct only the camera-facing limbs. Everything else is stock asset placement.
- The colour change works on the whole bike because the paint material is shared. A script that recolours an asset should edit the material, not per-object slots.
