# T2_P7b — part 7 of 8, second half: animation refinement, set dressing, lighting, render

## 1. Header

- **Video id:** 4dDCkeVVxBY (part 7 of 8, "man freezes legs" series, scene 7: an officer hands a cheque to a man in a wheelchair).
- **Range analysed:** 0:26:03 to 0:48:20 (end). Chapters: Animation refinement (26:03), Scene decoration (34:30), Lighting and rendering (41:18).
- **Times:** every time below is a `grab.py` time (exact seek). No time in this file is taken from a contact-sheet label.
- **Blender version:** 4.3.2. Read in the title bar "* (Unsaved) - Blender 4.3.2" (32:30, 34:03 and others) and in the status bar "4.3.2" (same frames). After saving, the title reads "scene 7 [E:\How to create Zack D films\blender\scene 7.blend] - Blender 4.3.2" (48:08.5).
- **Render engine:** Cycles, GPU Compute (47:05). Status bar shows an 8 GB card: "VRAM: 1.7/8.0 GiB" (32:30) rising to "4.0/8.0 GiB" during render (48:18).
- **Add-ons and asset sources seen:**
  - An online asset bar in the 3D viewport header (search box, thumbnail strip, "Found 2652 results", star ratings, author names, a "Download" last-operator panel; 37:17 to 37:57, 41:42, 44:57 to 45:17). The add-on name is never on screen in this range. **inferred:** BlenderKit, from the look of that bar.
  - "Camera Shakify" panel in the camera data properties (46:07).
  - Mixamo rigs: bone names "mixamorig:RightHandThumb3" on object `Armature` (26:03) and "mixamorig7:LeftArm", "mixamorig7:Spine", "mixamorig7:Neck" on `Armature.001` (26:49 to 30:23). A "Mixamo" folder sits in the project folder (40:02).
  - Reference short open in the browser: tab title "Man Freezes Legs For Insurance Fraud" (39:59, task switcher).
- **Screen layout for the whole range:** left 3D viewport locked to the camera in Rendered (Cycles) mode as a live preview; right 3D viewport in Solid mode for work; Timeline under it (swapped for the Shader Editor or UV Editor when needed); Outliner and Properties on the right.
- **Graph Editor:** never opened in this range (observed across all frames I opened; the editor-type menu at 44:24 was used only to pick the Shader Editor). All retiming is done in the Timeline.

## 2. Timestamped table

Grades: **obs** = read in a frame, **said** = narration only, **inf** = inferred, **unk** = not readable or not shown.

### 2a. Animation refinement (26:03 to 34:30)

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 26:03 to 26:19 | Nudges something with G X, G Z Z while `Armature` (wheelchair man) is active | 3D viewport, Move | obs: frame 93; `Armature` Location 0.036724, 0.65748, 0.10599 m, Rotation 90°, 0°, 0°, Scale 0.004. The values do not change across 26:03 to 26:19 | unk what moved (narration says the camera); no lasting change seen on the armature |
| 26:23 | Camera key at frame 93 | 3D viewport, I (key shown on the key display) | obs: Camera Location -0.31452, 1.1182, 1.4373 m; Rotation 75.687°, -0.000019°, -168.39°; XYZ Euler; Scale 1. Existing camera keys at 1, 20, 40, 60 | New key at 93 |
| 26:27 | That key dragged to frame 100 | Timeline | obs: at frame 93 the fields are now interpolated (green) and a selected key sits at 100 | Camera keys 1, 20, 40, 60, 100 |
| 26:40 to 26:48 | Selects officer rig, enters Pose Mode at frame 80, inspects arm and spine bones | 3D viewport, Pose Mode | obs: `Armature.001`, bones mixamorig7:RightHandRing1, LeftForeArm, LeftArm, LeftHand, Spine. Timeline: a held span 1 to 60 and a dense hatched block about 70 to 130 | Finds the bones that keep moving after the hand-over |
| 26:56 to 27:03 | Spine: deletes one key near 60 and the whole block after 80 | Timeline, X (said: "delete the motion all over it") | obs: before, keys at 1, 60, about 73 plus hatched block about 80 to 132; after (27:03), keys at 1 and about 73 only | Spine stops drifting after the hand-over |
| 27:20 to 27:26 | Left upper arm reposed at frame 100, keyed | Pose Mode, R (R twice for trackball), I | obs: bone mixamorig7:LeftArm, frame 100, new key at 100 | Left (resting) arm settles toward the desk |
| 27:38 to 27:47 | Right arm chain reposed at frame 100 | Pose Mode, R in top and side views | obs: bones mixamorig7:RightArm, RightShoulder, RightForeArm; "R x6" on the key display | Cheque arm pulls back |
| 27:50 to 27:53 | Select all bones, insert key | A, then I (key display) | obs: with all selected the hatched block about 70 to 130 is visible; afterwards the active bone shows keys 1, 60, 100. inf: this keyed every bone at 100, because LeftForeArm (keys only 1 and 60 at 26:46) shows a key at 100 at 29:02 without being posed in between | Whole-rig key at 100 |
| 27:56 to 28:08 | Right hand rotated so the cheque is held up, keyed | Pose Mode, R, I | obs: bone mixamorig7:RightHand, keys 1, 60, 100 | At 100 the officer holds the cheque up near his face |
| 28:23 to 28:32 | Spine key moved from about 73 to 80 | Timeline drag | obs: Spine keys before 1, about 73, 100; after 1, 80, 100 | Body lean finishes later |
| 28:44 | LeftArm key moved 60 to 80 | Timeline, G | obs: header "DeltaX: 20.00 (80.0000)"; keys become 1, 80, 100 | Left arm holds still until 80, so the hand no longer sinks early |
| 29:11 to 29:20 | Left forearm corrected at frame 90, keyed | R (one Ctrl+Z, then R again), I | obs: bone mixamorig7:LeftForeArm, key at 90 | Fingers lifted clear of the desk top |
| 29:26 to 29:29 | Same at frame 77 | R, Return, I | obs: key at 77 | As above |
| 29:50 to 29:56 | Same at frame 96 | R, Return, I | obs: key at 96 | As above |
| 30:08 | Same at frame 93 | R, I | obs: key at 93; LeftForeArm keys now 1, 60, 77, 90, 93, 96, 100 | Hand stays on the desk through the pull-back |
| 30:23 to 30:26 | Neck: all keys after 60 deleted | Timeline, X | obs: bone mixamorig7:Neck; before, hatched block about 70 to 132; after, keys at 1 and 60 only | Head no longer drops back down |
| 30:44 | Neck key at 80 | I | obs: frame 80, key added | Hold pose |
| 30:47 to 30:53 | Neck turned at frame 95, keyed | R Z, I (frame typed in the frame field) | obs: frame 95, key added | Head move 1 |
| 31:05 to 31:08 | Neck turned at frame 120, keyed | R Z, I | obs: frame 120, key added | Head move 2 |
| 31:11 to 31:20 | Neck keys duplicated and shifted | Timeline, Shift+D, G | obs: "DeltaX: 37.00 (132.0000)" during a Shift+D drag (31:11); "DeltaX: -2.00 (118.0000)" on the 120 key (31:14); a second Shift+D at 31:20. Final Neck keys read off the ruler at 31:24: 1, 60, 80, 95, about 118, about 138, about 156 (last three ±2) | Head alternates between two poses, giving idle life after the hand-over |
| 31:51 | Camera key at frame 130 | I | obs: same values as the 100 key: -0.31452, 1.1182, 1.4373 m; 75.687°, -0.000019°, -168.39° | Camera holds from 100 to 130 |
| 32:00 to 32:09 | At frame 160, camera yawed by 180 | R Z, numeric entry | obs: key display "R Z ... Numpad 8, Numpad 0, Numpad Enter"; Rotation Z -168.39° becomes 11.61° (exactly +180) | Camera faces the other way |
| 32:09 to 32:51 | Camera re-framed on the wheelchair man | G, G Z Z (local axis), then view navigation with the camera locked to the view | obs: intermediate values change every frame; see section 3.2 | Close-up of the man with his head in his hands |
| 32:54 | Camera key at 160; scene End 180 changed to 200 | I; Timeline End field | obs: Location -0.49543, -0.43766, 0.9702 m; Rotation 86.567°, -0.000019°, -28.39°; End field being edited to 200 | Camera keys 1, 20, 40, 60, 100, 130, 160; range 1 to 200 |
| 32:57 to 33:33 | Playback checks in solid and rendered views | Timeline | obs: frame 1 camera -2.0143, 2.7237, 1.9396 m; 68.327°, 0.000027°, -140.55° | Approved |
| 33:57 to 34:08 | Shoes object deleted | Object Mode, local view | obs: `Body` then `Shoes` selected, "Left Orthographic (Local)"; status "Deleted 1 object(s)" | Shoes gone |
| 34:08 to 34:23 | Lower legs cut off the body mesh | Edit Mode on `Body`, vertex select, wireframe, Ctrl+Numpad+ (Select More, x6), delete vertices (said) | obs: shin-and-foot vertices selected (34:13, 34:18); in Object Mode at 34:23 the mesh ends at the knee while the leg bones remain | Character has no lower legs, matching the story |

### 2b. Scene decoration (34:30 to 41:13)

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 34:58 | Room mesh selected | Object Mode | obs: `Plane.001`, Location 0, -3.6151, 0 m; Rotation 90°, 0°, 0°; Scale 4.946 | Floor and walls are one object |
| 35:08 to 35:47 | Window opening marked on the back wall | Edit Mode, face select, I (Inset Faces), G Z, G X | obs: "Inset Faces" panel (35:13), "Move" panel with "G Z" (35:22). unk: inset thickness | A small rectangle face on the wall |
| 35:52 | Face pushed into the wall | E (Extrude Region and Move) | obs: last-operator "Extrude Region and Move"; Delete menu opened with X, then not used. unk: depth | Recess |
| 35:57 to 36:07 | Face separated | Search "SEP", Mesh > Separate > Selection (P) | obs: search list at 35:57; new object `Plane.002` at 36:07 | Window pane is its own object |
| 36:11 | Pane moved forward | G Y | obs: `Plane.002` Location Y -3.6151 becomes -3.3866 m | Pane sits just inside the room |
| 36:16 | Loop cuts across the pane | Ctrl+R, scroll | obs: header "Cuts: 7, Smoothness: 0.00" (36:16.2 to 36:16.8), then "Edge Slide: 0.0000" | 8 horizontal strips |
| 36:22 to 36:28 | Wireframe modifier | Properties > Modifiers > Add Modifier > Wireframe | obs: Thickness 0.02 m; Offset 0.0000; Boundary off; Replace Original on; Thickness Even on; Relative off; Crease Edges off (value 1.0 greyed); Material Offset 0 | Pane becomes a slatted blind frame |
| 36:39 to 36:44 | Material slot cleared | Shader Editor in the bottom area | obs: material "WALL" (2 users) shown at 36:39, slot empty with "New" at 36:44 | Blind renders with the default white surface (said: "white is fine") |
| 36:50 | Blind nudged | G Y | obs: header "D: -0.06554 m along global Y" (mid-drag) | Final offset unk |
| 37:06 to 37:32 | Printer added | Asset bar search "OFFICE" | obs: "Found 2652 results"; tooltip "Office Printer", by TornState, rating 6; "downloading Office Printer"; new collection `Office Printer` under CHARACTERS | Photocopier at the back wall |
| 37:37 to 37:52 | Desk prop added | Asset bar search "OFFICE DECOR" | obs: "Found 6661 results"; hovered "Table decoration" (not used); chosen "Snail table decoration", by Raquel Sara Cruz, rating 8; new collection `Snail table decoration` | Books, pen cup, clock and plant on the desk |
| 38:03 to 38:23 | Wall art added | Asset bar search "WALL DECOR" | obs: object `Modern Mountain Pics Wall Decoration`; it carries a Bevel modifier (Edges, Width Type Offset, Amount 0.003 m, Segments 4, Limit Method Angle 30°) and a material slot 2 "frame" | Six-picture set, arrives lying flat |
| 38:28 to 38:42 | Wall art stood up and placed | R X 90, R Z 180 (said), S, G Z | obs: "Rotate" then "Resize" panels; "D: 0.07365 m along global Z", "D: -0.1511 m along global Z" (mid-drag) | On the back wall, left of the window |
| 38:53 to 39:03 | Printer turned and slid | R Z -90, G X | obs: "Rotation: [-(90)] = -90° along global Z"; final Location 2.083, -3.0224, 0.000027 m; Rotation Z -90°; Scale 1 | Printer faces the room |
| 39:33 to 39:46 | Third wall added | Edit Mode on `Plane.001`, edge select, E then X | obs: frame 158; "D: -9.93 m along global X" (mid-drag); last-operator "Extrude Region and Move" | A wall now closes the side the camera sees after its turn |
| 40:02 | Cheque image located | Windows Explorer | obs: E:\How to create Zack D films\ with folders blender, chain saw, data, kevin, Mixamo, operation table, render sequence | Path copied (said) |
| 40:17 to 40:52 | Cheque material | Shader Editor on object `CHECK` (mesh `Plane.002`) | obs: material renamed from "Material.003" to "CHECK"; Image Texture node (file name starts "blank-check-f...") Color to Principled BSDF Base Color; node settings Linear, Flat, Repeat, Single Image, Color Space sRGB, Alpha Straight; Principled Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000 | Cheque shows printed text |
| 40:57 to 41:13 | UVs fitted | UV Editor split into the bottom area, Edit Mode, A, S and S Y | obs: "Scale: 0.8250 along Y" (mid-drag) | Print sits inside the paper edge. Final UV scale unk |

### 2c. Lighting, camera shake, render (41:13 to 48:20)

| Time | Operation | Editor / tool | Settings read (graded) | Result |
|---|---|---|---|---|
| 41:22 | Viewport shading options opened | Rendered-mode popover on the left viewport | obs: Scene Lights on; Scene World off; preview HDRI Rotation 0°, Strength 1.815, World Opacity 0.000; Render Pass Combined; Compositor Disabled | Shows the preview so far used a built-in HDRI, not the scene world |
| 41:33 | Scene World switched on | same popover | obs: preview goes almost black. inf: the tick, from that change | Real scene lighting is now what the preview shows |
| 41:42 to 41:50 | HDRI applied as world | Asset bar, HDR type, search "OFFICE" | obs: hovered "Empty office space", by Raymond Johnson, rating 9; "Download" panel; preview lit again. inf: that HDRI became the world. unk: world strength and rotation (World tab never opened) | Soft ambient fill; narrator notes little gets in because of three walls |
| 42:08 to 42:36 | Desk prop repositioned | Top Orthographic, G, R Z | obs: final `Snail table decoration` Location -0.46683, 0.023244, 0.76002 m; Rotation Z -180°; Scale 1 | Visible in both camera framings |
| 42:42 to 42:46 | Sun added and raised | Shift+A > Light > Sun ("Add Light" panel), G Z | obs: frame 116; Location -4.8922, -3.0827, 4.3555 m | Sun at the upper back-left corner |
| 42:50 to 43:10 | Sun aimed | R in Left Orthographic twice, R in Top Orthographic | obs: Rotation X 24.908° then 34.337° (Object tab, 42:50 and 42:54); later header readouts mid-drag 49.14 (43:04, left view) and -22.92 (43:10, top view). unk: final Euler | Rays run nearly horizontal from the window wall toward the front of the room |
| 42:58 to 43:25 | Sun strength and colour | Light data tab | obs: Strength 1.000, then 2.000, then 5.000; Color white, then Hex #FFDFA0 (43:22), last value H 0.127, S 0.540, V 1.000, Hex #FFF0B5 (43:25); Angle 0.526°; Max Bounces 1024; Cast Shadow on; Multiple Importance on; Shadow Caustics off | Warm key light |
| 43:30 to 43:46 | Area light added | Shift+A > Light > Area | obs: Power typed 5, then 100, final 50 W; Color white; Shape Square; Size 1 m; Max Bounces 1024; Cast Shadow on; Multiple Importance on; Shadow Caustics off; Portal off; Beam Spread 180° | Overhead soft light |
| 43:36 to 43:55 | Area light scaled, tilted, moved | S, R, G in Left and Top Orthographic | obs: "Resize" panel (object scale; Size field stays 1 m); "Rotation: -42.36" (43:52, mid-drag). unk: final transform | Above and in front of the desk, tilted down at the pair |
| 43:58 to 44:09 | Area light duplicated to the other side | Shift+D, R, G | obs: "Duplicate Objects" panel; new object `Area.001`, same 50 W, Square, 1 m. unk: transform | Two area lights in a V above the desk, one each side, so both men stay lit when the camera turns (said) |
| 44:18 to 44:24 | Side wall separated | Edit Mode, face select, search > Separate | obs: new object `Plane.003` (mesh `Plane.004`) | Wall can take its own material |
| 44:26 to 44:47 | Blue wall material | Shader Editor, New | obs: "Material.003"; Base Color values seen while picking: Hex #567AE7 (H 0.643, S 0.884, V 0.801), then #4967C4 (H 0.642, S 0.880, V 0.550) at 44:42.5; Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000. unk: whether it moved again after 44:42.5 | Dark blue wall behind the wheelchair man |
| 44:53 to 45:37 | Second wall art added | Asset bar search "WALL DECOR" | obs: "Found 7588 results"; hovered "Tree Pics Modern Wall Decoration" and "Modern Pictures Set Wall Decor..." (both by Davide Tirindelli, rating 8); object that arrived is `Abstract Wall Decoration` (mesh `Plane.005`, material slot 2 "wall"); key display "X, Numpad 9, Numpad 0, Numpad Enter" then S, G, Z | Picture on the blue wall |
| 45:41 to 46:01 | Full playback check | Timeline | obs: frames 6 to 192 scrubbed | Narrator judges the camera too static |
| 46:07 to 46:45 | Camera shake | Camera data tab > Camera Shakify | obs: shake "Investigation" added; Influence 1.00, then 0.05 (46:15), 0.08 (46:31), final 0.06 (46:45 onward); Scale 1.00; a "Manual Timing" option is cut off below | Constant small hand-held wobble |
| 47:03 | Camera lens seen | Camera data tab | obs: data name "Camera.001"; Type Perspective; Focal Length 50 mm; Lens Unit Millimeters; Shift 0.000, 0.000; Clip 0.1 m to 1000 m; Depth of Field unticked (Focus Distance 10 m, F-Stop 2.8 greyed) | No depth of field |
| 47:05 to 47:17 | Render sampling | Render tab | obs: see section 3.6 | 256 samples, noise threshold 0.1, OptiX denoise |
| 47:19 | Persistent Data on | Render tab > Performance > Final Render | obs: tick appears | Faster animation render |
| 47:23 to 47:41 | Output folder | Output tab, file browser | obs: path "/tmp\" replaced with E:\How to create Zack D films\render sequence\SCENE 7\ (new folder beside scene 1, scene 2, scene 3, scene 5, scene 6 and "secen 4") | PNG sequence target set |
| 47:48 to 48:05 | Save As | File browser | obs: saved as E:\How to create Zack D films\blender\scene 7.blend, beside scene 1.blend to scene 6.blend and an "assets" folder; status "Saved "scene 7.blend"" | File saved |
| 48:08 | Render started | Render > Render Animation (Ctrl F12 shown in the menu) | obs: menu at 48:08.5 | Render window opens |
| 48:18 | First frame rendering | Blender Render window | obs: "Frame:1, Time:00:07.00, Remaining:00:01.24, Mem:955.16M, Peak:1105.45M, Scene, ViewLayer, Sample 208/256" | About 8 s per frame on this machine |

## 3. Per-technique notes

### 3.1 What "refinement" consists of

- It is pose-and-key work on the officer rig (`Armature.001`) only, between frames 60 and about 156. The wheelchair man is not touched in this range (obs: never in Pose Mode on `Armature`).
- Four kinds of edit, all done in the 3D viewport and the Timeline:
  1. **Delete leftover motion.** Select a bone, select its keys after the hand-over in the Timeline, delete. Done for Spine (27:02) and Neck (30:26).
  2. **Retime by sliding keys.** Spine about 73 to 80; LeftArm 60 to 80 ("DeltaX: 20.00 (80.0000)").
  3. **New end pose at frame 100.** Arms and right hand rotated with R, then a key on all bones (A, I).
  4. **Corrective in-betweens.** Extra keys on LeftForeArm at 77, 90, 93, 96 to stop the resting fingers passing through the desk; this is the fix for the hand slide. No foot fix is made (the legs are deleted instead).
- No Graph Editor, no interpolation or handle changes, no constraints added (obs: none shown).

**Key timing, officer rig (frame numbers)**

| Bone | Keys after the edits | Grade |
|---|---|---|
| mixamorig7:Spine | 1, 80, 100 | obs 28:32 |
| mixamorig7:LeftArm | 1, 80, 100 | obs 28:53 |
| mixamorig7:LeftForeArm | 1, 60, 77, 90, 93, 96, 100 | obs 30:14 |
| mixamorig7:RightForeArm | 1, 60, 100 | obs 27:53 |
| mixamorig7:RightHand | 1, 60, 100 | obs 28:17 |
| mixamorig7:RightArm, RightShoulder | reposed at 100; own key list not shown | obs pose 27:38, keys inf from the A + I at 27:50 |
| mixamorig7:Neck | 1, 60, 80, 95, about 118, about 138, about 156 | obs; last three read off the ruler ±2 |
| all other bones | still carry the dense block about 70 to 130, plus the key at 100 | obs block at 27:50; key inf |

Story beats (obs from poses): hand-over reaches full extension at 60; officer holds until about 80; by 100 he has pulled back and holds the cheque up; head moves at 95, 118, 138, 156 keep him alive while the camera turns.

### 3.2 Camera animation

| Frame | Location (m) | Rotation XYZ Euler | Grade |
|---|---|---|---|
| 1 | -2.0143, 2.7237, 1.9396 | 68.327°, 0.000027°, -140.55° | obs 32:57 |
| 8 (interpolated) | -1.4613, 2.0611, 1.6736 | 68.72°, 0.000025°, -146.64° | obs 33:27 |
| 20, 40, 60 | keys exist | values unk | obs keys 26:23 |
| 70 (interpolated) | -0.27461, 1.0704, 1.3605 | 79.737°, -0.00002°, -169.2° | obs 26:35 |
| 100 | -0.31452, 1.1182, 1.4373 | 75.687°, -0.000019°, -168.39° | obs 26:23 (keyed at 93, dragged to 100), confirmed at frame 105 (33:24) |
| 130 | same as 100 | same as 100 | obs 31:51 |
| 152 (interpolated) | -0.46369, -0.16475, 1.0521 | 84.659°, -0.000019°, -52.947° | obs 33:21 |
| 160 | -0.49543, -0.43766, 0.9702 | 86.567°, -0.000019°, -28.39° | obs 32:54 |

- Shape of the move: wide establishing shot pushing in over frames 1 to 60, over-the-shoulder on the officer, a hold from 100 to 130, then a 30-frame swing (yaw changes by 140°) across the desk to a close-up of the wheelchair man, held to 200.
- The 180 typed at 32:09 was only a starting point; the final yaw at 160 is -28.39°, not 11.61°.
- Lens 50 mm, clip 0.1 to 1000 m, no depth of field (obs 47:03). Sensor size unk.
- Object-level "Motion Blur" is ticked on the camera object (obs 32:30) but the render-level Motion Blur panel is unticked (obs 47:13), so no motion blur renders.
- Camera Shakify: one shake, "Investigation", Influence 0.06, Scale 1.00 (obs 46:45). The narration says "0.5" and "0.08, sorry 0.08" while the fields read 0.05 and 0.08; trust the fields.

### 3.3 Set dressing

- **Counts (obs):** four downloaded assets added in this range (Office Printer, Snail table decoration, Modern Mountain Pics Wall Decoration, Abstract Wall Decoration); one modelled prop (window blind); one extra wall; one texture (cheque). Desk, office chair and wheelchair were already there.
- **Placement:** all by hand with G, R, S and numeric angles. No scattering, no particle or geometry-node instancing (obs: none shown).
- **Where new objects land:** the active collection is CHARACTERS, so every download and both area lights appear inside it (obs Outliner 37:32, 44:00). Downloads arrive as a collection holding an instance-type object (Office Printer, Snail table decoration) or a plain mesh (the two wall pieces).
- **Window blind stack (object `Plane.002`):** separated wall face, 7 loop cuts, Wireframe modifier (Thickness 0.02 m, Offset 0, Replace Original on, Even on), no material.
- **Room:** `Plane.001` at Y -3.6151 m, scale 4.946; three walls after the extrude at 39:46; the far-side wall later split off as `Plane.003` with the blue material.

### 3.4 Cheque material (node graph)

```
Image Texture (blank-check-f... , Linear, Flat, Repeat, Single Image, sRGB, Alpha Straight)
    Color  ->  Principled BSDF . Base Color     (Metallic 0.000, Roughness 0.500, IOR 1.500, Alpha 1.000)
Principled BSDF . BSDF  ->  Material Output . Surface
```

- obs 40:52. The Image Texture Vector input is unconnected (default UVs). Its Alpha output is unconnected.
- Text on the image, read in the UV editor at 41:02: "ZOHRAIZ STUDIO", "SEVEN THOUSAND DOLLARS", "$7000/-Only", "25/01/2013", "LIKE", "SUBSCRIBE".
- UV fit: select all, scale (one readout "Scale: 0.8250 along Y"). Final UV layout unk.

### 3.5 Lights and world

| Light | Type | Power / strength | Colour | Size | Position relative to the subjects | Grade |
|---|---|---|---|---|---|---|
| Sun | Sun | Strength 5.000 | #FFF0B5 (H 0.127, S 0.540, V 1.000) | Angle 0.526° | Object at -4.8922, -3.0827, 4.3555 m, the upper back-left corner near the window wall. Rays nearly horizontal toward the front of the room. Final rotation unk | obs values; direction inf from the ray line at 43:12 |
| Area | Area, Square | 50 W | white | Size 1 m, object scaled up (factor unk), Spread 180° | Above the desk on the camera-start side, tilted about 42° to face down at the pair | obs values 43:52; position read from the Left Orthographic view at 44:09 |
| Area.001 | Area, Square | 50 W | white | same | Mirror of the first on the window-wall side, tilted back toward the pair | obs 44:03 to 44:09 |
| World | HDRI "Empty office space" | unk | image | n/a | Surrounds the set; mostly blocked by floor and three walls | hover and Download obs; identity inf; strength unk |

- All three lamps: Max Bounces 1024, Cast Shadow on, Multiple Importance on, Shadow Caustics off (obs). These are the defaults; the artist did not change them.
- The sun's stated purpose is a visible shadow pattern (said 42:39). inf: it shines through the slatted window opening, since the sun sits behind the window wall and its rays point into the room.

### 3.6 Render and output settings (all obs, 47:05 to 47:45, unless marked)

| Setting | Value |
|---|---|
| Render Engine | Cycles |
| Feature Set | Supported |
| Device | GPU Compute |
| Open Shading Language | off |
| Viewport: Noise Threshold | on, 0.1000 |
| Viewport: Max / Min Samples | 1024 / 0 |
| Viewport: Denoise | off |
| Render: Noise Threshold | on, changed 0.0100 to 0.1000 |
| Render: Max Samples | changed 4096 to 256 |
| Render: Min Samples / Time Limit | 0 / 0 s |
| Render: Denoise | on; Denoiser changed OpenImageDenoise to OptiX; Passes Albedo and Normal |
| Simplify | off |
| Motion Blur | off |
| Performance: Threads | Auto-Detect (12 shown greyed) |
| Performance: Memory | Use Tiling on, Tile Size 2048 |
| Performance: Acceleration Structure | Spatial Splits off, BVH Time Steps 0, Curves BVH on, Compact BVH off |
| Performance: Final Render | Persistent Data switched on |
| Resolution | 1080 x 1920 px, 100 % |
| Aspect | 1.000, 1.000 |
| Frame Rate | 30 fps |
| Frame range | 1 to 200, Step 1 |
| Output path | E:\How to create Zack D films\render sequence\SCENE 7\ |
| Saving | File Extensions on, Cache Result off |
| File Format | PNG, RGBA, Color Depth 8, Compression 15 % |
| Image Sequence | Overwrite on, Placeholders off |
| Light Paths, Film, Color Management | panels stay collapsed; values unk |
| Compositing / post | none shown in this range |

- 200 frames at 30 fps is 6.67 s of footage for this scene (arithmetic from the two obs values).
- Colour management (view transform, look, exposure) is **unknown** for this part: neither Color Management panel is opened.

## 4. bpy sketches

All sketches target Blender 4.3. Confidence is about the API call, not about matching the artist's unseen values.

**4.1 Retime, delete and add pose keys (confidence: high for the fcurve API; object and bone names are the ones read on screen)**

```python
import bpy
arm = bpy.data.objects["Armature.001"]
act = arm.animation_data.action

def bone_curves(bone):
    path = f'pose.bones["{bone}"]'
    return [fc for fc in act.fcurves if fc.data_path.startswith(path)]

def delete_keys_after(bone, frame):
    for fc in bone_curves(bone):
        for kp in reversed(fc.keyframe_points[:]):
            if kp.co.x > frame:
                fc.keyframe_points.remove(kp)
        fc.update()

def move_key(bone, src, dst):
    for fc in bone_curves(bone):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - src) < 0.5:
                d = dst - kp.co.x
                kp.co.x += d; kp.handle_left.x += d; kp.handle_right.x += d
        fc.update()

delete_keys_after("mixamorig7:Neck", 60)
move_key("mixamorig7:LeftArm", 60, 80)

# pose at a frame, then key (assumption: bones use quaternion rotation; the bone rotation mode was not shown, check pb.rotation_mode)
pb = arm.pose.bones["mixamorig7:LeftForeArm"]
bpy.context.scene.frame_set(90)
# pb.rotation_quaternion = ...  (artist's rotation amounts are unknown)
pb.keyframe_insert("rotation_quaternion", frame=90)

# whole-rig key at 100 (the A + I step)
for b in arm.pose.bones:
    for p in ("location", "rotation_quaternion", "scale"):
        b.keyframe_insert(p, frame=100)
```

**4.2 Camera keys (confidence: high; values are the ones read)**

```python
from math import radians
cam = bpy.data.objects["Camera"]
keys = {
    1:   ((-2.0143, 2.7237, 1.9396),  (68.327, 0.0, -140.55)),
    100: ((-0.31452, 1.1182, 1.4373), (75.687, 0.0, -168.39)),
    130: ((-0.31452, 1.1182, 1.4373), (75.687, 0.0, -168.39)),
    160: ((-0.49543, -0.43766, 0.9702), (86.567, 0.0, -28.39)),
}   # keys at 20, 40, 60 exist in the video but their values were not read
for f, (loc, rot) in keys.items():
    cam.location = loc
    cam.rotation_euler = [radians(a) for a in rot]
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
cam.data.lens = 50
bpy.context.scene.frame_end = 200
```

**4.3 Remove the lower legs (confidence: medium; the artist box-selected by eye, this version selects by height in rest pose, and the 0.5 m cut height is a placeholder, not a read value)**

```python
import bmesh
body = bpy.data.objects["Body"]
bm = bmesh.new(); bm.from_mesh(body.data)
cut_z = 0.5   # placeholder: knee height in object space, measure on your own character
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut_z], context='VERTS')
bm.to_mesh(body.data); bm.free()
bpy.data.objects.remove(bpy.data.objects["Shoes"])
```

**4.4 Window blind (confidence: high for the modifier; medium for building the pane from scratch rather than from an inset wall face; width, height and position are placeholders)**

```python
bpy.ops.mesh.primitive_grid_add(x_subdivisions=1, y_subdivisions=8, size=1)  # 7 cuts = 8 strips
pane = bpy.context.object
pane.rotation_euler = (radians(90), 0, 0)
pane.scale = (1.6, 1.0, 1.0)          # placeholder size
pane.location = (1.0, -3.3866, 1.6)   # Y is the read value; X and Z are placeholders
m = pane.modifiers.new("Wireframe", "WIREFRAME")
m.thickness = 0.02; m.offset = 0.0
m.use_replace = True; m.use_even_offset = True
m.use_boundary = False; m.use_relative_offset = False
```

**4.5 Cheque material (confidence: high)**

```python
mat = bpy.data.materials.new("CHECK"); mat.use_nodes = True
nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(r"PATH\TO\cheque.png")   # artist's file name not fully readable
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bpy.data.objects["CHECK"].data.materials.clear()
bpy.data.objects["CHECK"].data.materials.append(mat)
```

**4.6 Lights (confidence: high for properties; rotations and area-light positions are placeholders because the final values were not shown)**

```python
sun_d = bpy.data.lights.new("Sun", "SUN")
sun_d.energy = 5.0
sun_d.color = (1.0, 0.871, 0.462)   # #FFF0B5 converted to linear; check against the hex in the picker
sun_d.angle = radians(0.526)
sun = bpy.data.objects.new("Sun", sun_d); bpy.context.collection.objects.link(sun)
sun.location = (-4.8922, -3.0827, 4.3555)
sun.rotation_euler = (radians(85), 0, radians(-25))   # placeholder aim, final not readable

for name, loc, rx in (("Area", (0, 1.2, 2.4), -42), ("Area.001", (0, -1.2, 2.4), 42)):  # placeholders
    d = bpy.data.lights.new(name, "AREA")
    d.energy = 50; d.shape = "SQUARE"; d.size = 1.0; d.spread = radians(180)
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (radians(rx), 0, 0)
```

**4.7 World HDRI (confidence: high for the nodes; the artist's file and strength are unknown)**

```python
w = bpy.context.scene.world; w.use_nodes = True
env = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(r"PATH\TO\office_hdri.exr")
w.node_tree.links.new(env.outputs["Color"], w.node_tree.nodes["Background"].inputs["Color"])
```

**4.8 Render and output (confidence: high)**

```python
s = bpy.context.scene
s.render.engine = "CYCLES"
c = s.cycles
c.device = "GPU"; c.feature_set = "SUPPORTED"
c.use_adaptive_sampling = True; c.adaptive_threshold = 0.1
c.samples = 256; c.adaptive_min_samples = 0; c.time_limit = 0
c.use_denoising = True; c.denoiser = "OPTIX"          # needs an NVIDIA RTX card; use "OPENIMAGEDENOISE" elsewhere
c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
c.use_auto_tile = True; c.tile_size = 2048
s.render.use_persistent_data = True
s.render.use_motion_blur = False
s.render.resolution_x, s.render.resolution_y = 1080, 1920
s.render.resolution_percentage = 100
s.render.fps = 30
s.frame_start, s.frame_end, s.frame_step = 1, 200, 1
s.render.filepath = r"E:\How to create Zack D films\render sequence\SCENE 7\\"
im = s.render.image_settings
im.file_format = "PNG"; im.color_mode = "RGBA"; im.color_depth = "8"; im.compression = 15
s.render.use_overwrite = True; s.render.use_placeholder = False
# bpy.ops.render.render(animation=True)
```

**4.9 Not scriptable from what was shown**

- Asset-bar downloads: the add-on's operator names are not visible. Confidence low. Reproduce with local files appended via `bpy.ops.wm.append` or `bpy.data.libraries.load`.
- Camera Shakify: only the panel is visible (shake name, Influence, Scale). The add-on's Python property names are not shown. Confidence low; see analyst notes for a stand-in.

## 5. Pitfalls the artist hits or warns about

- **Baked clip keeps moving after your last pose (26:45, 30:14).** The Mixamo action still has keys after the hand-over, so the spine drifts and the head drops back. Fix shown: delete that bone's later keys.
- **Hand sinks through the desk (28:11 to 30:08).** After the new pose at 100, the resting left hand dips into the table between keys. First fix: slide LeftArm 60 to 80 so it holds longer. Second fix: four corrective keys on the forearm at 77, 90, 93, 96. He needs several passes of play, stop, correct.
- **Finger still merging after the first correction (29:20 said, 29:26 obs).** One in-between is not enough when the neighbouring keys differ a lot.
- **Story continuity miss (33:20 said).** The man is meant to have lost his legs; the artist only notices on the rendered preview and deletes the lower-leg geometry and shoes late. The leg bones stay; harmless but they still show in the viewport.
- **Empty frame after the camera turn (39:10 said, 39:27 obs).** The turn at 130 to 160 looks at a side with no wall. Fix: extrude a third wall. A camera move needs the set checked from both ends.
- **Preview lighting was not scene lighting (41:13 said, 41:22 obs).** Rendered-mode preview had Scene World off, so the look until then came from a built-in HDRI that never renders. Turning Scene World on made the preview nearly black.
- **HDRI adds little in a closed room (41:50 said).** Three walls block it; lamps are still needed.
- **Asset arrives flat or facing the wrong way (38:23, 45:21 obs).** Both wall pieces need R X 90; the printer needs R Z -90.
- **New objects go into whatever collection is active (37:32 obs).** Props and lights end up inside CHARACTERS.
- **Spoken numbers differ from the fields (46:07 to 46:31).** Narration says 0.5 then 0.8; the fields read 0.05 and 0.08. Area power is typed 5, then 100, then settled at 50 W.
- **File was unsaved for the whole session (title bar "(Unsaved)" until 48:05).** Save As happens only just before render.
- **Folder name typo (47:34 obs).** An earlier output folder is "secen 4"; folder names are typed by hand per scene.

## 6. Open questions

- **Sun final rotation.** Only mid-drag readouts were captured (X 34.337° at 42:54, then +49.14 at 43:04, then -22.92 about Z at 43:10). Look at 43:04 to 43:12 frame by frame for the last header value before each confirm.
- **Area light transforms and scale.** The Object tab is never shown for `Area` or `Area.001`. Target 43:36 to 44:09; only viewport geometry is available.
- **World strength and whether the HDRI was the one hovered.** World tab never opened. Target 41:42 to 41:52.
- **Colour management, Film (transparent or not), Light Paths.** Not opened in this part. Check part 1 or part 8.
- **Camera keys at 20, 40, 60.** Set before this range; values not read here.
- **What moved at 26:03 to 26:19.** Key display shows G X, G Z Z with `Armature` active but no value changes.
- **Inset and extrude amounts for the window (35:13, 35:52), final blind offset (36:50), final UV scale of the cheque (41:08).** Operator panels were collapsed.
- **Exact frames of the last two duplicated Neck keys.** Read off the ruler as about 138 and 156 (±2). Target 31:11 to 31:22 for the confirmed DeltaX values.
- **Nature of the hatched block about 70 to 130** on the officer's untouched bones. Presumably the tail of the Mixamo clip retimed before this range; check the first half of part 7.
- **Blue wall final colour.** Last readable value #4967C4 at 44:42.5; the picker may have moved slightly before closing at about 44:46.
- **Whether delete in 34:18 used Vertices or Faces.** Narration says vertices; the menu itself was not caught.
- **Asset add-on identity.** The bar looks like BlenderKit but its name is not on screen in this range.

## 7. Analyst notes (my own, not from the video)

- The solid bar between two keys in the Timeline marks a hold (equal values). That is why moving LeftArm's key from 60 to 80 reads as "hold still until 80".
- The corrective keys at 77, 90, 93, 96 are the manual route. An IK constraint or a Child Of / Copy Location pin on the hand would hold the palm on the desk with one key; the artist does not use one.
- Camera rotation is XYZ Euler, so the swing from -168.39° to -28.39° interpolates directly over 140°. If a reproduction keys 11.61° or 331.61° instead, the camera will spin the long way round.
- OptiX denoise needs an NVIDIA RTX GPU. On Apple silicon or a non-RTX cloud GPU, use OpenImageDenoise with Albedo and Normal passes (the setting the artist switched away from).
- Persistent Data helps here because only the camera and two rigs change between frames.
- Without Camera Shakify, a Noise F-curve modifier on the camera's rotation channels (small strength, scale around 20 to 40 frames) gives a similar constant wobble. This is a substitute, not what the video shows.
- PNG RGBA 8-bit at Compression 15 % is the Blender default output block; the artist changed only the path.
- Noise threshold 0.1 with 256 samples is a fast, fairly noisy setting that leans on the denoiser; expect soft detail on the blind slats and the cheque print.
