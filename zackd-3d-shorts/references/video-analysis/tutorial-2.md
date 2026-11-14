# Tutorial 2: "Man Freezes Legs" eight-part series (Zohraiz Studio)

Merged from thirteen per-segment breakdowns (index in section 8). Where segments disagreed I opened the video frame; results are in section 6.

**Grades.** obs = read in a video frame; said = narration only; inf = inferred (source given); unk = not shown or not readable. "Last read" = header read-out taken while the mouse was still moving; the confirmed value can differ slightly.
**Times.** `P3 9:54` = part 3 at 9:54 of true video time (exact-seek time, not contact-sheet labels). Blender frame numbers are written `f40`.

## 1. Header

Series title: "How to Make YouTube Shorts Like Zack D Films – Man Freezes Legs – (Part N/8)". Channel: Zohraiz Studio. Uploaded 2025-05-25 to 2025-06-01. The short being copied: youtube.com/shorts/NtrUJIBHKyk, "Man Freezes Legs For Insurance Fraud", @zackdfilms (obs P1 1:00, P2 0:36, P7 0:57).

| Part | Video id | Length | Builds |
|---|---|---|---|
| 1 | GqVpTZ6SlDA | 1:08:11 | Scene 1: biker on a snowy road, frostbite and black-leg shaders, fog |
| 2 | hwX0LU8ZM2U | 1:21:51 | Scene 2: hospital, doctor, chainsaw cut |
| 3 | Gy78-2gIoFk | 23:47 | Scene 3: doctor reaction, facial expression |
| 4 | WMqHsuQ1XVA | 40:07 | Scene 4: feet in a basin, smoke, water, frost wipe |
| 5 | gXQ1a1lpgnA | 17:52 | Scene 6: dancing man and money |
| 6 | 2IQcdu00lxc | 23:58 | Scene 5: second bike shot (pop-in, ride-off) |
| 7 | 4dDCkeVVxBY | 48:19 | Scene 7: office, two characters, cheque |
| 8 | HGg9DRgTHME | 11:41 | The edit |

Total from file metadata: 5 h 15 min 46 s. Parts 5 and 6 are built out of story order.

- **Blender 4.3.2**, read in the title bar and status bar of every part (P1 1:36; P2 0:01; P3 1:04; P4 0:01; P5 0:03 splash; P6 0:01; P7 1:08; P8 0:25). obs.
- **Machine:** Windows, 8.0 GiB VRAM GPU, 12 threads (obs status bar, Performance panel).
- **Add-ons used:** BlenderKit asset bar (obs P1 1:47; inferred from the bar's look in parts 2 and 7); Camera Shakify (obs P1 26:22); Node Wrangler Ctrl+T (said P1 51:25; node pair appears in one step, obs 51:39); Screencast Keys (obs P1 1:55).
- **Asset sources:** BlenderKit free assets (5.2); Sketchfab "Operating table" by Sousinho and "Chainsaw - RE4R (Fan Made)"; Mixamo characters Remy, Chad, Joe; a Reallusion Character Creator character with a generated Rigify rig in `kevin.blend`; a cheque image. Project root `E:\How to create Zack D films\` with `blender`, `Mixamo`, `kevin`, `chain saw`, `operation table`, `render sequence` (obs P2 18:57, P7 40:02).
- **Final output:** per shot a Cycles PNG sequence (RGBA, 8 bit, compression 15 %), 1080 x 1920, 30 fps, in its own folder; each becomes an H.264 MP4 in Blender's Video Sequencer; the MP4s are cut in CapCut (9:16, 30.00 fps, 41 s 21 frames). CapCut export never shown (unk).

**What the series teaches and does not.** It shows how to assemble a shot from library assets and stock characters, pose stock rigs by hand, time poses in the Timeline, fake effects with object tricks and small node graphs, light by eye, and render fast with heavy denoising. It does not cover modelling or rigging a character, the Graph Editor (never opened), IK set-up, simulation baking, compositing, colour management (no panel opened), captions or export. There is no storyboard; the reference short is the plan (obs P6 0:11 to 1:00). Most placement is by eye, so many numbers below are deltas.

## 2. Pipeline in order

1. Watch the reference beat; fix shot length in seconds, convert at 30 fps (said P6 0:44).
2. Start the shot file: new file, or Save As of an earlier scene (section 3).
3. Set 1080 x 1920, 30 fps; split the viewport: left pane camera view in Rendered shading, right pane Solid.
4. Build the set from planes with extruded walls plus BlenderKit assets; dress only what the camera sees.
5. Bring in characters (Mixamo FBX import, or Append `kevin.blend`); fix scale, facing, glossy materials.
6. Delete imported keys on bones to be posed; pose on the start frame; key all bones.
7. Animate pose to pose; copy, slide and stretch key columns in the Timeline.
8. Attach props with Child Of; move whole rigs with a parent empty.
9. Build effects: vertex-paint mask, frost shader, empty-driven wipe, Boolean cut, shape keys, smoke, water, fog.
10. Key the camera (dolly along local Z); add Camera Shakify if wanted.
11. Add lights by eye.
12. Set samples, noise threshold, Persistent Data, output folder; Save As `scene N.blend`.
13. Render Animation to PNG (shown in parts 1 and 7 only).
14. Convert each PNG folder to MP4 in the Video Sequencer.
15. CapCut: text-to-speech, lay the seven clips, cut voice to picture, add sound, music, effects.

## 3. Per-shot summary

All shots: 1080 x 1920 at 100 % (obs in parts 1, 2, 4, 5, 6, 7; part 3 inherits, Y 1920 obs); Cycles, Supported, GPU Compute (obs); PNG, RGBA, 8 bit, 15 %. Viewport sampling 0.1000 / 1024 / denoise off, except part 6 (viewport denoise on, obs 5:42).

| Part | .blend (saved at) | Started from | Frames | fps | Render samples / noise threshold / denoiser | Folder under `render sequence\` | Render Region at last view | Camera Shakify | Render shown |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `scene 1.blend` (1:06:56) | New file | 1–180 | 30 | 256 / 0.1000 / on, type unk | `scene 1\` | ticked (1:07:57) | Bike On Gravel (2D), 0.02 / 0.10 / 1.00 | Yes, 1:08:10 |
| 2 | `scene 2.blend` (1:21:46) | New file | 1–150 | 30 | 512 / 0.1000 / OptiX | `scene 2\` | ticked (1:21:44) | none seen | No |
| 3 | `scene 3.blend` (23:45) | Save As of scene 2 | 1–150 | 30 | 512 / 0.1000 / OptiX (carried over) | `scene 3\` | ticked at 1:04; off screen at save (inf ticked) | none seen | No |
| 4 | `scene 4.blend` (40:02) | New file | 50–200 | 30 | 256 / 0.1000 / on, type unk | `secen 4\` (typo kept) | off screen after Ctrl+B at 6:36 (inf ticked) | none | No |
| 5 | `scene 6.blend` (17:51) | New file | 20–150 | 30 | 256 / 0.1000 / OptiX | `scene 6\` | ticked (17:36) | Investigation, 0.05 / 1.00 / 1.00 | No |
| 6 | `scene 5.blend` (23:57) | Save As of scene 1 | 1–100 | 30 | 256 / 0.1000 / on, type unk (inherited) | `scene 5\` | ticked (23:26) | part-1 shake deleted | No |
| 7 | `scene 7.blend` (48:05) | New file | 1–200 | 30 | 256 / 0.1000 / OptiX | `SCENE 7\` | unticked (47:42) | Investigation, 0.06 / 1.00 / unk | Yes, 48:08 |

Shakify values are Influence / Scale / Speed. OptiX runs with Albedo and Normal passes (obs). Persistent Data is switched on in parts 1, 2, 4, 5, 7 (obs), inherited in 3 and 6. Scene 6 was reworked off camera: the edit shows a 340-frame version (obs P8 5:21).

## 4. Timestamped technical breakdown

### Part 1: scene 1, biker (GqVpTZ6SlDA)

| Time | Operation | Blender tool | Configuration (graded) | Result |
|---|---|---|---|---|
| 1:05–3:26 | Clear scene; road, mountain, sky | Delete; BlenderKit | obs: "Dirt Road (Photoscanned)", "Snow Mountain", HDRI "Aerial Canadian Mountain Sunset" | Stock set at origin |
| 3:38–5:01 | Tile road; two mountain rows | Shift+D, G Y; S; R Z 90 | obs: tiles about 13.4 m apart; near row scale 4.872, X −7.8874, Z −2.1118; far row scale 12.504, X −27.185, Z −6.3019 | Road 80 m plus; one-sided skyline |
| 5:07–5:56 | Split view, camera, format | Area split; Shift+A; Output tab | obs: 1080 x 1920; 24 → 30 fps (5:44) | Portrait camera pane |
| 7:01–8:01 | Bike | BlenderKit; R Z 180; G Z, arrow keys | obs: "Heavy Bike", parts under an Empty (7:39); inf: lifted about 0.158 m | Bike on the road |
| 9:22–10:57 | Rider | mixamo.com; Import FBX | obs: Remy, "Male Sitting Pose", FBX Binary, With Skin, 30 fps, no reduction (9:43); scale by eye (unk) | `Armature` in `character` |
| 11:23–14:02 | Key camera; free and pose rider | I; Pose Mode; In Front; A, X in Timeline; R | obs: camera key f1; rider's f1 key deleted (12:25); bone angles unk | Seated pose, unkeyed |
| 14:25–15:17 | Paint colour, engine, sky | Shader Editor; Render tab; World | obs: `Material.011` #E70903 → #E7A45A; EEVEE → Cycles GPU; Background 1.0 → 0.600 | Orange bike, dusk |
| 15:45–18:28 | Length; parent rider and camera; travel | Timeline; Ctrl+P Object; I; V | obs: End 180; bike Empty keys f1, f180, +108.1 m Y (last read); Vector handles (17:57) | Constant speed; camera rides along |
| 19:50–23:18 | Wheels | Alt+P; Set Origin; Ctrl+P; R X X; I; V | obs: `Cylinder.024` 2070.95°, `Plane.002` 2037.51° local X, f1 → f180; Vector | Wheels spin |
| 23:46–25:10 | Rider sway | Pose Mode A, I; R | obs: all bones keyed f1; Neck keys f1, 50, 101, 150, 180 | Small head motion |
| 26:05–28:14 | Lens check; shake | Camera data; Camera Shakify | obs: 50 mm, clip 0.1–1000 m, DoF off; values in 5.9 | Road vibration |
| 28:38–33:16 | Lights; speckle fix | Shift+A lights; Shader Editor | obs: Sun 0.600 #FFBA45; Area 20 W; Point 20 W, 0.58 m; Gloss → Roughness link removed, 0.553 | Lit rider, matte cloth |
| 35:00–39:19 | Camera push; render region | G Z Z, R, I; Timeline; Ctrl+B | obs: keys f1, 20, 40, 130, 165; dolly about 3.06 m; border round camera frame (39:16) | Wide, close hold, wide |
| 40:36–47:44 | Vertex mask; frost | Vertex Paint; BlenderKit material; Mix Shader | obs: values in 5.13 | Frost on painted leg |
| 48:37–56:27 | Frost wipe | Gradient, Noise, Color Ramp, Empty | obs: ramp Ease 0.458 / 0.815; `frost bite` keys f40, f70 (+1.36 m Z) | Frost climbs in 1 s |
| 57:28–1:01:52 | Black-leg layer | Shift+D of mix, mask chain, empty | obs: `black leg` keys f70, f100; ramp 0.611 / 0.716 | Leg darkens after frost |
| 1:03:11–1:06:02 | Fog; light trim | Cube; "Ground Fog" | obs: ramp Ease 0.178 / 0.862; Area 20 → 10 W | Glow haze |
| 1:06:37–1:08:10 | Save, settings, render | Save As; Render, Output tabs; Render Animation | obs: threshold 0.0100 → 0.1000; samples 4096 → 256; Persistent Data on; Render Region ticked | Rendering, 41/256 on f1 |

### Part 2: scene 2, hospital (hwX0LU8ZM2U)

| Time | Operation | Blender tool | Configuration (graded) | Result |
|---|---|---|---|---|
| 0:01–2:58 | New file, floor, table, wall, camera, format | Plane; Append (cut, inf); E Z; Output tab | obs: plane scale 9.967; collection `operation bed`; 1080 x 1920; 24 → 30 fps | Corner set started |
| 3:16–5:47 | HDRI tried; region; materials; engine | Asset bar; Ctrl+B (inf); Shader Editor | obs: Render Region ticked (4:02); "Light Floor Tiling"; `wall` #86BEE7; Cycles GPU; Background Color link removed (5:46.7) | World no longer lights room |
| 5:58–9:53 | Lights, furniture, second wall | Shift+A; asset bar; E X | obs: Point 100 W, 1.63 m; Sun 0.500; cupboard, cabinet, ultrasound | Lit corner, no ceiling |
| 10:03–10:56 | Camera | G, R; I | obs: 50 mm; f1 Loc 2.2934, 2.6894, 2.354; Rot 69.927°, 0°, 153.21° | Pose keyed |
| 12:38–17:09 | Patient | Append; G, R, S; Delete; Pose Mode | obs: `kevin.blend` > Collection, Localize All; `Kevin_Rigify` Loc 1.2551, 0, 1.3043; Rot −90°, 0°, 90°; scale 1.271; key f1 | Patient on table |
| 18:50–20:35 | Doctor | Import FBX; G, R Z 180, S; Shader Editor | obs: "Breathing Idle"; Loc 0.48524, −1.0594, 0; scale 0.012; Roughness 0.700, 0.600 | Keys on every frame |
| 21:48–27:00 | Chainsaw; free arms; attach | Append; S; A, X; A, I; Child Of | obs: saw scale 0.011; End 150; arm keys deleted; Child Of to `Armature`, bone `mixamorig:Left…`, Set Inverse | Saw rides left hand |
| 27:58–34:46 | Cord pulls | Pose Mode R; I; Timeline G, Shift+D, S | obs: right-arm keys f1, 12, 19, 37, 50, 55, 65; `PullCord` f1, f15 | Two pulls with holds |
| 35:53–44:32 | Reach and grip | R; X on spine keys; G on patient IK | obs: left arm f1 = f65, f80, f95; `Spine1` baked keys kept to about f60; all bones keyed f95 | Hand and saw on leg |
| 45:14–47:42 | Mover empty | Empty; Ctrl+P Object; G Y, I | obs: `doc. position`; f1 Loc 0.76856, −1.1695, 0.47474; key f95 | Doctor steps in |
| 48:28–51:26 | Freeze; cut; cover slide; trousers | X after f95; R at f150; Shift+D; camera I; proportional S | obs: `LeftForeArm` key f150; empty f1 = f65; camera keys f1, 65, 95; waist scale 0.9359 | Saw descends f95 → f150 |
| 52:42–56:30 | Box cutter; cut light; red face | Cube; Boolean; Ctrl+P; Point; material slots | obs 54:03: Difference, Object `blade`, Exact, after Armature; `Point.001`; `cuuted part` #E7000B in slot 1 | Red slot in leg |
| 56:47–59:04 | Cutter replaced | Delete; Shift+D; Boolean Object; Edit Mode | obs: `blade` deleted; `chain_guide_bar.001` → `cutter`; Object `cutter` (57:45.0); Bounds; eye off | Final cutter |
| 1:00:14–1:06:16 | Dark legs | Vertex Paint; Shader Editor | obs: values in 5.13 | Legs dark all shot |
| 1:07:25–1:10:36 | Camera rework; cutter fit | Camera keys; Timeline S; S Z | obs: four keys (5.8); cutter scale Z 1.125 | Two-stage push; clean cut |
| 1:11:03–1:12:43 | Lights; cut colour | Area; Shift+D; material | obs: `Area` 50 W; `Area.001` #FFBB0A; cut #9B0007, Metallic 0.674 | Bright room |
| 1:13:23–1:16:27 | Chain shudder | Shape Keys; Timeline | obs: `Key 1`; 0 at f65, 1 at f70; 16 keys to about f149 | Chain pulses |
| 1:16:46–1:19:53 | Gown | Proportional G; Color Ramp | obs: hem moved up to 0.5916 m (last read), size 0.56; ramp black → #495EFF | Blue gown |
| 1:20:00–1:21:46 | Settings, output, save | Render, Output tabs; Save As | obs: 0.0100 → 0.1000; 4096 → 512; OpenImageDenoise → OptiX; Render Region ticked | Saved; no render shown |

### Part 3: scene 3, reaction (Gy78-2gIoFk)

| Time | Operation | Blender tool | Configuration (graded) | Result |
|---|---|---|---|---|
| 1:04–1:19 | Open scene 2; delete saw | Outliner > Delete Hierarchy | obs: `Armature.001` and children removed | Saw and cutter gone |
| 1:21–2:50 | Clear animation | Delete Keyframes; Ctrl+Z | obs: first try cleared one bone only; redone with all bones; empty and camera cleared | Static doctor, camera |
| 1:48–2:16 | Restage | R Z 180 on the empty; G | obs: R Z 180 (1:55); distances unk | Doctor at patient's feet |
| 3:05–5:27 | New camera key | G; I | obs: f1 Loc 0.82983, −0.98363, 1.742; Rot 86.887°, 0°, −2.3104° | Faces the doctor |
| 3:28–3:55 | Wall and window | Edit Mode; E X; Inset; delete face | obs: extrude 10.94 m (last read); inset 0.2259 m | Window hole |
| 4:12–5:52 | Patient leg; shirt hem | Delete Keyframes; G on `foot_ik`; proportional G | obs: hem −0.1993 m X; pose unk | Leg raised |
| 6:45–9:22 | Doctor hold, nod, turn | Pose Mode R; A, I | obs: all bones f1 = f60, f90 turned; Neck keys f20, f40 | Hold 2 s, look away |
| 9:34–10:30 | Shape key set-up | Shape Keys +; Edit Mode | obs: `Basis`, Add Rest Position, `eyebrows`; proportional edit on | Ready to edit |
| 10:37–13:36 | Brow and eyelid edits; key | G Z; S Z; I on Value | obs: brow +0.0031 m, radius 0.0137 m; lids S Z 1.3013; Value 0 at about f15, 1 at f40 | Reaction ramps in |
| 14:02–15:30 | Camera move | G local Z; R; Timeline | obs: keys f1, 50, 100, 150 (5.8) | Push, rise, drift |
| 15:55–22:30 | Window frame; dressing | Cubes; BlenderKit | obs: four scaled cubes; "Medi-Trolly", "Painting confident woman", "Broadleaf Dense Tree Adult" | Dressed background |
| 18:25–20:04 | HDRI back; deeper room | World nodes; G Y; Correct Face Attributes | obs: Environment Texture relinked (18:40); wall up to 1.874 m; floor 1.896 m | Town through window |
| 23:14–23:45 | Output, save | Output tab; Save As | obs: 512, OptiX unchanged; `scene 3\`; `scene 3.blend` | Saved; no render shown |

### Part 4: scene 4, basin (WMqHsuQ1XVA)

| Time | Operation | Blender tool | Configuration (graded) | Result |
|---|---|---|---|---|
| 1:30–3:41 | New file, floor, camera, format, wall, chair | A, X; Plane; Output tab; E Z; Separate; BlenderKit | obs: 1080 x 1920; 24 → 30 fps; "Back-Wing Chair" | Floor, wall, chair |
| 4:02–4:40 | Basin body | Circle; E Z; F; Ctrl+R; S | obs: 7 cuts; four alternate loops S 0.8411 (in progress) | Ribbed profile |
| 4:47–5:53 | Basin finish | Subdivision; Shade Smooth; Ctrl+B; Solidify | obs: Catmull-Clark 2 / 2; bevel 0.0339 m; Solidify −0.04 m, Offset −1.0, Rim Fill | Smooth thick tub |
| 6:05–8:36 | Light; region; materials; engine; HDRI | Area; Ctrl+B; BlenderKit; Render tab | obs: Area 50 W; wall #53A0E2; basin #8E9DE7; EEVEE → Cycles GPU; "Massage therapy room" | Lit room |
| 9:21–10:05 | Character | Append; G, S; Delete | obs: `kevin.blend` into `CHARACTER`; scale 0.805; shirt deleted | Bare torso |
| 10:10–11:13 | Sit pose | Pose Mode, G on IK controls; A, I | obs: `foot_ik`, `root`, `hand_ik`; key 10:59; End 150 | Seated over basin |
| 11:26–13:05 | Camera push | I; Timeline S | obs: f1 Loc 0.40572, −2.2664, 1.3234; second key f50 stretched (ScaleX 1.2074) to about f60 | Push to leg |
| 13:12–13:57 | Feet dip | G Z; I; Timeline G, Shift+D | obs: `foot_ik.L` keys f1, about 20, 100; other foot f1, f60 | Staggered feet |
| 14:22–15:59 | Emitter; Quick Smoke | Shift+D face; Separate; Quick Smoke; Edit Mode S | obs: `Circle.001`; `Smoke Domain` reshaped | Small domain |
| 16:20–17:47 | Smoke look | Principled Volume; Dissolve | obs: #FFFFFF; Density 20.000; Dissolve Time 3, Slow | Low dense fog |
| 19:08–19:41 | Shift the shot | Timeline Start, End; A, G | obs: Start 50, End 200; pose keys about f50, 69, 109, 149; camera f50, 109 | Basin full at start |
| 19:53–21:46 | Water mesh | Ocean (dropped); Circle; Grid Fill; Subdivide | obs: Ocean deleted 21:12; disc lowered −0.1571 m (in progress) | Disc in tub |
| 23:54–25:22 | Water material, ripples | Principled; Displace; Subdivision | obs: Roughness 0; Alpha 0.636; Transmission 1.000; Clouds, Strength −0.300 | Rippled surface |
| 25:52–26:38 | Lights | S, R on Area; Sun | obs: Area scale 2.176, Rot X 55.239°; Sun 1.000 #FFDC95 | Key and warm rim |
| 27:19–31:22 | Mask and frost | Vertex Paint; Shader Editor | obs: values in 5.13 | Frost on lower legs |
| 31:29–34:24 | Reveal mask; keys | Mix Shader B; Gradient; Color Ramp; Empty; I | obs: Empty R 90 (33:18); ramp Ease 0.098 / 0.538; keys f50 = f90, f110 (+0.7082 m Z) | Frost climbs f90 → f110 |
| 34:51–36:53 | Water opacity; camera | Transmission; I; Timeline G | obs: Transmission 0.727; camera keys f50, about f120, f200 | Foot hidden; drift |
| 38:57–40:02 | Settings, output, save | Render, Output tabs; Save As | obs: 4096 → 256; 0.1000; Persistent Data; `secen 4\`; `scene 4.blend` | Saved; no render shown |

### Part 5: scene 6, money shot (gXQ1a1lpgnA)

| Time | Operation | Blender tool | Configuration (graded) | Result |
|---|---|---|---|---|
| 0:42–1:27 | New file, floor | Plane; BlenderKit | obs: scale 9.975; "Light Floor Tiling"; Z 0.18161 m | Tiled floor |
| 1:17–1:25 | Preview lighting | Viewport Shading popover | obs: Scene World off (read 13:21) | Built-in HDRI preview |
| 1:53–2:41 | Dancer | Mixamo; Import FBX; G Z | obs: "Gangnam Style" on Remy, 372 frames; scale 0.010; Z 0.17421 m | Animated character |
| 2:56–3:33 | Speckles; tile size | Shader Editor | obs: Roughness links removed, 0.553; Mapping Scale 0.500 | Matte cloth, big tiles |
| 3:58–4:11 | Range | Timeline | obs: Start 20, End 150 | Skips standing start |
| 4:20–4:50 | Wall | Duplicate; R X 90; G; material | obs: Loc Y 9.8721, Z 7.2381; #8DA6E7 | Blue wall |
| 5:16–6:30 | Bumpy wall | Subdivide; Displace; Subdivision | obs: 30 cuts; Clouds 0.09; Strength 0.010 | Plaster look |
| 6:37–7:18 | Camera, format, key | Shift+A; Output tab; I | obs: 1080 x 1920, 30 fps; key f20 | Camera on man |
| 7:36–8:53 | Money, tables | BlenderKit; Alt+D; G X | obs: "Pile of money USD dollars" scale 2.031; Duplicate Linked twice; "Dining table" x 2 | Three piles |
| 9:50–12:18 | Camera move | Lock Camera to View; I; Timeline | obs: keys f20, 50 (local Z −1.0159 m), 86, 110, 148 | Man, money, man |
| 12:25–13:17 | Lens; shake | Camera data; Camera Shakify | obs: 50 mm; Investigation 0.05 | Slight drift |
| 13:21–15:46 | Lights | Scene World on; Add Light | obs: Sun 1.500 #FFFDC7; Area 100 W; Point 100 W, 2.17 m; Area.001 50 W | Lit scene |
| 15:51–16:41 | Region; lashes | Ctrl+B; Delete | obs: border drawn (15:56); `Eyelashes` deleted | Clean face |
| 16:53–17:51 | Settings, output, save | Render, Output tabs; Save As | obs: 256, 0.1000, OptiX; Render Region ticked; `scene 6.blend` | Saved; no render shown |

### Part 6: scene 5, second bike shot (2IQcdu00lxc)

| Time | Operation | Blender tool | Configuration (graded) | Result |
|---|---|---|---|---|
| 0:01–2:43 | Open scene 1; hide fog; clear bike keys | Outliner eye; Delete Keyframes | obs: f1–180; `Heavy Bike` keys f1, f180 removed | Static bike |
| 2:45–3:15 | Turn the rig | R Z 180; Alt+P | obs: first try swung the camera; Clear Parent on Camera, `Area`, `Point.001`; then 180° | Bike reversed |
| 4:50–5:05 | Remove shake | Object Constraints; Delete Keyframes | obs: two `CameraSha…` constraints and camera keys deleted | Free camera |
| 5:38–6:34 | Preview, base key, clear rest | Viewport Denoise; I; Delete Keyframes | obs: camera key f1; wheel, rider keys removed; End 150 | Clean slate |
| 6:57–7:54 | Freeze leg effect; free rider | Delete Keyframes; Alt+P | obs: `frost bite` keys near f40, f70 removed; `black leg` cleared; `Armature` unparented | Legs dark all shot |
| 8:30–9:38 | Bike pop-in | I; S; G; G Z | obs: rest key f30 first; f2 scale 0.2098, +1.84 m Z; f1 −11.69 m Z | Appears small, high |
| 10:44–11:08 | Landing | G Z; I; T > Bounce | obs: mid key f10; Bounce on f10, f30 | Keys f1, 2, 10, 30 |
| 11:38–12:38 | Rider pop-in | I; S; G; T > Bounce | obs: keys f24 (−2.843 m), f25 (+1.27 m; scale unk), f36, f55 | Rider drops on |
| 13:10–17:07 | Camera kicks | G Z Z; I; Shift+D; T > Bounce | obs: keys f1 = f15, f25 = f35, f45; first-pass moves −0.3879, −0.6748 m; End 130 | Two bounced push-ins |
| 17:42–18:14 | Master empty | Add Empty; S; Ctrl+P Object | obs: scale 5.4907; bike and rider parented | One handle |
| 18:32–19:48 | Ride-off, wheelie | G Y; R; G Z; I | obs: keys f55, 62, 80; −9.729 m Y; 18.84° (f62), 25.01° + 22.69° (f80) | Leaves, front up |
| 20:03–20:50 | Wheel spin; trim | R X; I; End | obs: f55 → f85, −563.90°, −624.13° global X; End 100 | 100 frames |
| 21:33–22:26 | Mask follows rider | G Z; Ctrl+P | obs: `black leg` +0.5494 m; parented to `Armature` | Mask stays on foot |
| 23:26–23:57 | Output, save | Output tab; Save As | obs: Render Region ticked; `scene 5\`; `scene 5.blend` | Saved; no render shown |

### Part 7: scene 7, office (4dDCkeVVxBY)

| Time | Operation | Blender tool | Configuration (graded) | Result |
|---|---|---|---|---|
| 1:00–3:09 | Floor, desk, camera, format | Plane; BlenderKit; Output tab; I | obs: scale 4.946; "Old Office table"; 1080 x 1920, 30 fps; Render Region unticked | Desk on tiles |
| 3:34–5:08 | Walls, colour, engine | Shift+D; R X 90; Correct Face Attributes; E Y | obs: `Plane.001` Loc 0, −3.6151, 0; `WALL` #AEA7E7; Cycles GPU | L-shaped wall |
| 5:38–7:20 | Chairs | BlenderKit; S; R Z 180 | obs: "Wheelchair 01" about 0.74 (last read); "Executive office chair" | Seats face each other |
| 8:12–10:37 | Two characters | Mixamo; Import FBX; S, G, R | obs: Remy "Sitting Disbelief", Joe "Sitting Idle"; `CHARACTERS`; Remy scale 0.004, Joe 0.010, Rot Z 180° | `Armature`, `Armature.001` |
| 11:10–12:24 | Wide key; gloss fix | I; Shader Editor | obs: f1 Loc −2.2765, 2.7237, 1.9396; Roughness 0.553 | Start framing |
| 12:40–16:02 | Free arms; cheque; grip; attach | A, X; Plane; R; A, I; Child Of | obs: Joe's arm keys deleted; plane scale 0.076, 0.036, 0.089; Child Of, Set Inverse | Cheque follows hand |
| 16:16–17:37 | Delay Remy; hold | Timeline G; A, I; Shift+D | obs: keys +99 frames (start f100); End 180; hold f1–40 | Reaction later |
| 17:49–20:20 | Push; aim; freeze Joe | I; Track To; Timeline X, Shift+D | obs: key f20 Loc −0.21409, 0.56678, 1.0739; Target `CHECK`, −Z, Up Y; Joe hold f1–45 | Camera on cheque |
| 23:02–25:26 | Hold, release aim, face, retime | Shift+D; I on Influence; Timeline G, S | obs: Influence 1.000 at f30, 0.000 at f40; camera keys about f1, 20, 40, 60; holds to f60 | Tilt to face |
| 26:23–28:08 | Pull back | I; Pose Mode R; A, I | obs: camera f100 Loc −0.31452, 1.1182, 1.4373; later Spine keys deleted; all bones keyed f100 | Officer lifts cheque |
| 28:23–31:20 | Desk contact; head life | Timeline G; R, I; Shift+D | obs: LeftArm f60 → f80; LeftForeArm f77, 90, 93, 96; Neck f80, 95, about 118, 138, 156 | Hand stays on desk |
| 31:51–34:23 | Swing to other man; cut legs | I; R Z; G; Edit Mode delete | obs: f130 = f100; f160 Loc −0.49543, −0.43766, 0.9702, Z −28.39°; End 200; shins deleted | Close-up, no lower legs |
| 35:08–36:50 | Window blind | Inset; E; Separate; Ctrl+R; Wireframe | obs: 7 cuts; Thickness 0.02 m | Slatted window |
| 37:06–41:13 | Props, third wall, cheque print | BlenderKit; E X; Image Texture | obs: "Office Printer", "Snail table decoration", wall art; image → Base Color | Dressed room |
| 41:22–44:47 | Real lighting; blue wall | Scene World on; HDRI; Sun; Area x 2 | obs: Sun 5.000 #FFF0B5; Areas 50 W; wall #4967C4 (last read) | Lit both ways |
| 46:07–48:18 | Shake, settings, save, render | Camera Shakify; Render, Output tabs; Save As; Render Animation | obs: Investigation 0.06; 256, 0.1000, OptiX; Render Region unticked; Sample 208/256 on f1 | Rendering |

### Part 8: the edit (HGg9DRgTHME)

| Time | Operation | Tool | Configuration (graded) | Result |
|---|---|---|---|---|
| 0:15–0:33 | Open sequencer | Blender, Video Editing workspace | obs: defaults 1920 x 1080, 24 fps | Editing layout |
| 0:37–1:26 | Import shot 1 | Add > Image/Sequence | obs: Shift+click last file; Fit Method → Use Original Size | 180-image strip |
| 1:37–1:53 | Match project | Output tab | obs: 1080 x 1920; 24 → 30 fps | Frame filled |
| 2:04–2:48 | Strip modifier demo | Modifiers tab | obs: Brightness/Contrast added, removed | Nothing kept |
| 3:00–3:36 | Range, encoding | Output tab | obs: End 180; FFmpeg Video, MPEG-4, H.264, Medium Quality, Good, Keyframe Interval 18, No Audio | MP4 target |
| 3:41–4:17 | Render, rename | Render Animation; Explorer | obs: about 0.05 s per frame | `1.mp4` |
| 4:24–5:40 | Repeat per shot | Delete Strips; Add | obs: shot 2 End 150; shot 6 End 340; Perceptually Lossless (5:08) | Seven MP4s |
| 5:54–6:30 | Script; project | Notepad; CapCut | obs: `script.txt`; 30.00 fps | Empty project |
| 6:38–8:27 | Voiceover | Text to speech | obs: "Scientist Male"; two halves; 33:21 | Narration |
| 8:30–9:25 | Assemble, cut voice | Import; split; trim | obs: clips 1–7 in order, 42:10; narration pieces under their shots | Voice matches cuts |
| 9:40–9:53 | Sound effects | Audio > Sound effects | obs: search "bike sound" | First effects |
| 10:01–11:40 | Finished timeline | CapCut | obs: 9:16, 41:21; no transitions; effect "Struck"; moped −15.1 dB | Export not shown |

## 5. Technique catalogue

### 5.1 Starting a shot
**Goal:** one clean file per shot. **Steps:** new General file, select all, delete (obs "Deleted 3 object(s)" P2 0:01, P4 1:33, P5 0:52, P7 1:08); or open an earlier scene and Save As at the end (part 3 from scene 2, part 6 from scene 1). Output tab: 1080 x 1920, Frame Rate 24 → 30. Split the viewport; Numpad 0 in the left pane, overlays off, Rendered shading. Nothing is linked between files. **Why reuse:** set, lights, materials and render settings come along. **Went wrong:** leftover keys and constraints fight the new staging (P3 1:21 to 2:50; P6 4:24 to 5:05); plain Save would overwrite the source (said P6 23:44); output still pointed at the old folder (obs P3 23:19).

### 5.2 BlenderKit and Sketchfab assets
**Steps:** search in the viewport asset bar, choose type (model, material, HDR), click; the asset lands at the 3D cursor in its own collection, often under an Empty; then R Z 180 or 90, S and G by eye. Free filter on (obs P3 17:53, P7 1:48). **Used (obs):** models named in the tables; materials "Light Floor Tiling" (four shots), "Overcast Cloudy Sky", "Ground Fog"; HDRIs "Aerial Canadian Mountain Sunset", "Old Village Building Housetop", "Massage therapy room", "Empty office space". Sketchfab table and chainsaw come in by File > Append from the artist's own .blend files, Localize All on (obs P2 12:57, 22:09). **Went wrong:** assets face the wrong way or lie flat; scales differ; new objects fall into the active collection (obs P4 15:27, P7 37:32); Sketchfab textures were wired by hand off camera (said P2 21:00).

### 5.3 Mixamo characters and deleting baked keys
**Download:** FBX Binary, With Skin, 30 fps, Keyframe Reduction none (obs P1 9:43, P7 8:20). **Import:** File > Import > FBX, defaults; arrives with Rot X 90°, scale 0.010 (obs P2 19:07, P5 2:37). Remy came in far larger than Joe and was scaled to 0.004 (obs P7 20:42). **Freeing bones:** Pose Mode, select the bones, hover the Timeline, A, X > Delete Keyframes. Part 1: the single pose key (12:24). Part 2: both arm chains (24:26), `Spine1` after about f60, `Spine` after about f74, everything after f95 (48:42). Part 3: all keys. Part 7: Joe's arms, then ranges between hold keys; Remy's clip moved +99 frames (16:36). Part 5 keeps the dance and starts at f20. **Why:** a clip has a key on every frame, so hand poses are overwritten. **Went wrong:** the Timeline lists only selected bones, so a delete with one bone selected leaves the rest (P3 1:33); untouched bones keep moving after the last pose (P7 26:45).

### 5.4 FK pose-to-pose timing in the Timeline
**Steps:** go to a frame, rotate bones with R in an orthographic view (R R trackball; X X or Y Y local axis), press I (no menu; object keys hold Location, Rotation, Scale, obs P2 50:14). In the Timeline: Shift+D copies a key column for a hold or a return (a bar joins identical keys); G slides; S stretches about the playhead (obs ScaleX P2 33:21, P4 13:02, P7 24:36); X deletes. Key the start pose before the later pose (P2 29:50; P6 8:20). **Interpolation** is changed only twice: V > Vector (part 1), T > Bounce (part 6); otherwise unk. **Went wrong:** a lone later key makes a bone drift from f1, cured by copying the f1 key forward (P2 36:55); a hand sinking through a desk needed four in-between keys (P7 29:11 to 30:08).

### 5.5 Parenting rigs to a mover empty
**Goal:** move a posed character without re-posing. **Steps:** Shift+A > Empty at the feet; select rig, then empty; Ctrl+P > Object; key the empty. Part 2: `doc. position`, f1 = f65 at (0.76856, −1.1695, 0.47474), f95 closer (Y unk; inf about −0.98) (obs 50:14). Part 6: `Empty` scaled 5.4907 as parent of bike and rider, which keep their own keys (obs 18:08). Part 1 uses the bike asset's Empty for rider, camera and two lights. **Went wrong:** feet slide while the empty moves; the slide is confined to f65–95 and hidden under a fast camera move (said P2 50:43). Children follow rotation too, which swung the camera in part 6 (2:52).

### 5.6 Vehicle and wheel animation
**Part 1:** bike Empty keyed f1 and f180, 108.1 m along Y (last read 17:10), then A, V > Vector. Wheels: Alt+P > Clear and Keep Transformation on the rim; Object > Set Origin > Origin to Geometry on the tyre; Ctrl+P rim to tyre; at f180 R X X by about 2071° and 2038°; Vector (obs 20:28 to 23:16). **Part 6:** same two-key spin, −563.90° and −624.13° over f55–85 (obs 20:17, 20:24); pop-in and ride-off are in the part 6 table. **Why Vector:** default easing made the bike start and stop slowly (said P1 17:23). **Went wrong:** proportional editing left on (P1 22:06); first R X is global, a second X gives local; wheel angles are by eye, unrelated to distance.

### 5.7 Child Of prop attachment
**Steps:** pose prop and hand at f1, key the character, select the prop, Object Constraints > Child Of, Target = armature, Bone = hand bone, Clear Inverse, Set Inverse. **Part 2 (obs 26:38 to 27:00):** owner `Armature.001` (the saw's armature object), Target `Armature`, bone `mixamorig:Left…` (LeftHand highlighted), all axis toggles on, Influence 1.000. **Part 7 (obs 15:53 to 16:00):** owner the cheque plane; target inf `Armature.001`; bone inf `mixamorig7:RightHand`. Influence is never keyed; the cheque stays with the officer all shot (obs P7 26:01, 28:08). **Why:** the saw's own bones stay free for the cord. **Went wrong:** warned not to target a mesh (said P2 26:40).

### 5.8 Camera dolly keys and Track To
All cameras 50 mm, clip 0.1–1000 m, Depth of Field off where the tab was opened (obs P1 26:08, P2 10:03, P5 12:25, P7 47:03). Every "zoom" is G Z Z (local Z) then I.

| Scene | Keys (Location; Rotation) | Grade |
|---|---|---|
| 1 | f1 wide, f20 nudge, f40 = f130 close, f165 wide; values unk | obs P1 38:29 |
| 2 | f1: 2.7125, 3.0413, 2.5017, Z 150.56°. About f31: 2.2934, 2.6894, 2.354. About f63: 2.2291, 2.5622, 2.302. About f100: 1.7003, 1.4549, 2.0528. Rot 69.927°, 0°, 153.21° | values obs P2 1:09:20 to 1:09:56; retimed frames estimated |
| 3 | f1: 0.82983, −0.98363, 1.742. f50: 0.83428, −0.87338, 1.736. f100: 0.7398, −0.66398, 1.8629. f150: 0.73982, −0.61321, 1.8601. Rot 86.887°, 0°, −2.3104°; Z −0.025945° from f100 | obs P3 15:12 to 15:29 |
| 4 | f50: 0.40572, −2.2664, 1.3234; 60.007°, 0°, 15.29°. About f120: 0.10808, −1.718, 0.90636; 67.022°, 0.22818°, 13.048°. f200: 0.073782, −1.5712, 0.75616; X 68.839° | obs P4 36:10 to 36:42; middle frame inf |
| 5 | f1 = f15, f25 = f35, f45, Bounce; values unk | obs P6 17:00 |
| 6 | f20, 50, 86, 110, 148; values unk | obs P5 12:07 |
| 7 | f1: −2.0143, 2.7237, 1.9396, Z −140.55°. f20: −0.21409, 0.56678, 1.0739. f40 copy. f60: −0.2499, 1.0048, 1.2676; X 80.487°, Z −169.35°. f100 = f130: −0.31452, 1.1182, 1.4373; X 75.687°, Z −168.39°. f160: −0.49543, −0.43766, 0.9702; X 86.567°, Z −28.39° | obs P7 18:46 to 32:54; f40, f60 inf from the retime |

**Track To (obs P7 19:08):** Target `CHECK`, Track Axis −Z, Up Y, World Space; Influence keyed 1.000 at f30 and 0.000 at f40 (23:35, 23:42). **Why:** two hand-placed keys drifted off the cheque (P7 18:20). **Went wrong:** moves too fast in every part (keys spread); camera stopping dead, cured by a drift key at the end (P3 15:21, P4 36:14); the swing showed a side with no wall (P7 39:27).

### 5.9 Camera Shakify

| Part | Preset | Influence | Scale | Speed | Grade |
|---|---|---|---|---|---|
| 1 | Bike On Gravel (2D) | 0.02 (tried 1.00, 0.50, 0.01, 0.05) | 0.10 | 1.00 | obs 28:06 |
| 5 | Investigation | 0.05 | 1.00 | 1.00 | obs 13:17 |
| 7 | Investigation | 0.06 (tried 0.05, 0.08) | 1.00 | unk (off screen) | obs 46:45 |
| 6 | part-1 shake removed: two constraints deleted, then keys | | | | obs 4:55 |
| 2, 3, 4 | not used | | | | obs absence |

**Steps:** Camera data tab > Camera Shakify > + > Shake dropdown; lower Influence by playback. The add-on adds an excluded collection `CameraShakify.v2` and constraints on the camera. **Went wrong:** defaults far too strong (said P1 27:00); the constraints block re-placing the camera in a reused file (P6 4:24). A shake forgotten in Blender was added as a CapCut effect (said P8 10:15).

### 5.10 Lighting recipes
**Method:** left pane Rendered; add a light; drag it in orthographic views; type power; repeat. All lights keep Max Bounces 1024, shadows on. Positions marked unk were set by eye.

| Scene | Light | Type | Power / strength | Colour | Size / radius | Parent | Position |
|---|---|---|---|---|---|---|---|
| 1 | `Sun` | Sun | 0.600 | #FFBA45 | 0.526° | none | unk |
| 1 | `Area` | Area, Square | 20 W, then 10 W (1:06:02) | white | 1 m | `Heavy Bike` | above rider, camera side; unk |
| 1 | `Point.001` | Point | 20 W | white | 0.58 m | `Heavy Bike` | behind seat; unk |
| 2, 3 | `Point` | Point | 100 W | white | 1.63 m | none | over bed; unk |
| 2, 3 | `Sun` | Sun | 0.500 | white | 0.526° | none | unk |
| 2, 3 | `Point.001` | Point | unk | unk | unk | none | 0.90385, −0.27978, 1.4793 (obs P2 55:54) |
| 2, 3 | `Area` | Area, Square | 50 W | white | 1 m, scale 2.570 | none | 0.50218, 0.050334, above 2.2066; final Z unk |
| 2, 3 | `Area.001` | Area, Square | 50 W | #FFBB0A | same; Multiple Importance off | none | 2.7307, 0.050334, 2.8861; Rot Y 63.608° (obs P3 22:40) |
| 4 | `Area` | Area, Square | 50 W | white | 1 m, scale 2.176 | none | −0.17967, −1.834, 1.7946; Rot X 55.239° |
| 4 | `Sun` | Sun | 1.000 | #FFDC95 | 0.526° | none | −0.034271, 1.3315, 1.3047; Rot 32.528°, 35.67°, 0° |
| 5 | scene-1 lights | | not re-read | | | `Area`, `Point.001` unparented (obs P6 3:04) | |
| 6 | `Sun` | Sun | 1.500 | #FFFDC7 | 0.526° | none | high, camera side; unk |
| 6 | `Area` | Area, Square | 100 W | white | 1 m, scale about 2.2 | none | above tables; unk |
| 6 | `Point` | Point | 100 W | white | 2.17 m | none | low between table legs; unk |
| 6 | `Area.001` | Area, Square | 50 W | white | 1 m, resized (unk) | none | in front of face; unk |
| 7 | `Sun` | Sun | 5.000 | #FFF0B5 | 0.526° | none | −4.8922, −3.0827, 4.3555; rotation unk |
| 7 | `Area`, `Area.001` | Area, Square | 50 W each | white | 1 m, scaled (unk) | none | above desk, one each side, tilted about 42°; unk |

**Worlds:** scene 1 HDRI at Background 0.600; scene 2 Background colour unlinked (dark), strength 1.000; scene 3 the same HDRI relinked; scene 4 HDRI at 1.000; scene 6 never opened (unk); scene 7 HDRI "Empty office space" (inf), strength unk. **Went wrong:** an HDRI lit an interior badly and was disconnected (P2 5:43); previews with Scene World off show a built-in HDRI that never renders (P5 1:23; P7 41:22); hard shadow under a table cured with a large-radius point light (P5 14:43).

### 5.11 Roughness-link removal
**Goal:** remove white speckles and plastic shine on Mixamo characters. **Steps:** select each character mesh, Shader Editor, pull the link off Principled BSDF Roughness. The socket then shows its stored value: 0.553 on Remy's `Topmat`, `Bottommat`, `Bodymat` (obs P1 29:51 to 30:04; P5 3:02 to 3:12; P7 12:03) and on Joe's `Ch33_body` (obs P7 11:45). The doctor's were then raised: `Ch16_Body` 0.700, `Ch16_body1` 0.600 (obs P2 20:14, 20:35). The link came from the `Remy_*_Gloss` image (obs P1 29:49).

### 5.12 Vertex-paint masks
**Goal:** mark where an effect may appear. **Steps:** select the body mesh, `/` for local view, mode menu > Vertex Paint; brush Paint Hard (Mix, Radius 50 px, Strength 1.000); paint everything blue, the target red; soften the border with the Blur brush (50 px, 1.000). Read it in the material with Color Attribute > Separate Color (RGB) > Red. Per-shot colours and coverage in 5.13. **Why blue first:** red must be zero elsewhere (said P1 41:27). **Went wrong:** Texture Paint opened by mistake (P1 41:12); mask too generous, trimmed while watching the render (P1 46:20; P2 1:05:30); a generic Attribute node tried first (P2 1:03:48). Attribute domain and type are unk in all three parts.

### 5.13 Frostbite and black-leg shader
**Steps:** (1) paint the mask; (2) put BlenderKit "Overcast Cloudy Sky" on a helper sphere, Ctrl+C its group node, Ctrl+V into the skin material, delete the sphere later; (3) Mix Shader A: skin BSDF first, group Emission second, Red in Fac; (4) tune the group; (5) optional Mix Shader B driven by a wipe mask (5.14); (6) part 1 only: Mix Shader C with a darkened copy of the group and its own mask.

| | Part 1 (scene 1) | Part 2 (scene 2) | Part 4 (scene 4) |
|---|---|---|---|
| Mesh, material | `Body`, `Bodymat` (Mixamo) | `CC_Base_Body`, `Std_Skin_Leg` (slot 5) | same body, `Std_Skin_Leg` (slot 4) |
| Mask paint | blue #0000FF; red #FF0000 on the camera-side lower leg only; blurred (obs 41:29, 42:22) | blue #0000E6; red #FF0300 on both feet and lower shins; repainted lower (obs 1:00:37, 1:00:44) | blue #0000FF; red #FF0000 on both feet and shins to below the knee; blurred (obs 27:28 to 28:12) |
| Color Attribute name | empty (obs 46:03) | `Attribute` (obs 1:04:14) | `Attribute` (obs 30:53) |
| Skin shader | existing Principled, copied once | tree stripped to Diffuse and Normal images, new Principled and Normal Map | as part 2, duplicated for Mix B |
| Mix chain | A (mask) → B (frost wipe) → C (black wipe) | A only | A → B (wipe) |
| Group inputs | Global Scale 5.300; X 1.800, Y 4.600, Z 1.000 (obs 47:44) | 4.400; 2.800, 2.700, 2.300; four colours dragged near black (obs 1:05:08) | 4.600; 0.800, 1.400, 1.100 (obs 31:22) |
| Wipe mask | Texture Coordinate (Object) → Mapping → Gradient (Linear), mixed 0.500 with Noise (Scale 5, Detail 2) → Color Ramp Ease 0.458 / 0.815 | none | same without Noise; Color Ramp Ease 0.098 / 0.538 |
| Driver empty | `frost bite` | none | `Empty` |
| Keys | f40 low; f70 +1.36 m global Z (last read) | none: dark all shot | f50 = f90; f110 +0.7082 m global Z |
| Black layer | copied chain, empty `black leg`, keys f70, f100 (f100 re-keyed about 0.59 m lower); ramp 0.611 / 0.716, Noise bypassed; Color 2 #161F49, Color 3 #080B0C, Color 4 #02004E | the single layer is the dark one | none |

Unchanged in all three: Clouds Position 1.000, colour positions 0 / 0.5 / 0.75 / 1, Emission Strength 0.700, Distortion 0.400, Intensity 0.700, Roughness 0.850. The group was never opened (unk). **Why:** an emissive cloud pattern reads as frost; darkened it reads as dead tissue. **Went wrong:** grey haze with a Linear ramp, cured by Constant then Ease (P1 53:35 to 54:48); stale preview after keying, refreshed by unplugging and replugging a link (P1 56:39; P6 3:36); the black layer has no vertex mask, so it spread and was limited by lowering its empty (P1 58:55 to 1:01:36); white specks from a near-white Color 4 (P1 1:01:40); in the reused file the mask slipped off the foot until `black leg` was parented to the rider (P6 21:33).

### 5.14 Empty-driven wipes
**Goal:** animate how far an effect has spread with one object key. **Steps:** Gradient Texture (Linear) → Color Ramp → Mix Shader Fac; Ctrl+T on the Gradient (said) adds Texture Coordinate and Mapping; move the link to the Object output; Shift+A > Empty > Plain Axes (1 m), pick it in the Object field; rotate the empty until moving it up moves the edge (R 90 typed in Back view, P1 52:59; in Front view, P4 33:18); ramp to Ease, stops pulled together; key the empty low, then higher. Nothing inside the material is keyed (obs). **Why:** the key shows in the normal Timeline. **Went wrong:** moving the empty did nothing until it was rotated (P4 33:10); a duplicated empty wiped sideways and carried copied keys that had to be shifted 30 frames (P1 58:47, 1:00:28). A viewport-hidden empty still drives the material (obs P1 1:04:33).

### 5.15 Boolean cut
**Goal:** a slot that follows the saw. **Final set-up (obs P2 57:45, 58:56, 1:10:36, 1:12:43):** Boolean on `CC_Base_Body`, after Armature; Difference; Operand Type Object; Object `cutter`; Solver Exact; Solver Options never opened. `cutter` is a Shift+D copy of `chain_guide_bar`, so it sits under the chainsaw armature; thickened in Edit Mode; object scale Z 1.125; Display As Bounds; eye off; render icon on. Cut faces show the slot-1 material `cuuted part`: Base Color #9B0007, Metallic 0.674, Roughness 0.500. Order of changes: section 6, point 2. Nothing about the cut is keyed; the forearm key at f150 carries the saw through. **Why a copy of the bar:** the box cutter cut poorly (said 56:44). **Went wrong:** Bounds display still shows a white slab in rendered preview (55:27); slot too wide, later incomplete from the camera until enlarged (1:10:24); Alt+H un-hid the cutter (1:06:48). The leg never separates; no blood is added (said 1:21:05).

### 5.16 Shape-key expression
**Steps (obs P3 9:46 to 13:36):** select `Ch16_Body1`, local view; Data tab > Shape Keys > + (`Basis`), tick Add Rest Position, + again, rename `eyebrows`; Tab into Edit Mode; Rendered shading; proportional editing, Smooth; select an edge run along a brow, G Z about +0.0031 m, radius 0.0137 m; other brow inner end up, outer end down (committed values unk); Alt-click both eyelid loops, S Z 1.3013, radius 0.02; in Object Mode key Value 0 at about f15, 1 at f40. **Why:** the mesh has no face controls and the doctor is masked, so brows and eyes carry the reaction. **Went wrong:** three undos; a second + made a stray `Key 2`, removed (11:29).

### 5.17 Shape-key chain motion
**Steps (obs P2 1:13:23 to 1:16:27):** on `chain_blade` add `Basis` and `Key 1`; Edit Mode, pivot 3D Cursor at the rear end of the loop, select the rest, scale a few percent (read-outs 0.9762 to 1.0140; net unk); key Value 0.000 at f65, 1.000 at f70; duplicate the pair to 16 keys and stretch to about f149. **Why:** a quick hint of a running chain; the narrator rates it average (said 1:15:06).

### 5.18 Smoke
**Steps (obs P4 14:22 to 19:41):** duplicate the basin's bottom face, Separate, remove its modifiers, Set Origin, fit it inside; Object > Quick Effects > Quick Smoke; reshape `Smoke Domain` in Edit Mode to slightly wider than the basin and about twice its height; reset its origin; `Smoke Domain Material`: Principled Volume Color #FFFFFF, Density 20.000; Physics > Dissolve on, Time 3, Slow. Domain as read: Gas, Resolution Divisions 32, Noise off, cache Replay, frames 1–250. No bake; flow settings never shown (unk). **Went wrong:** default domain far too tall; smoke grey and thin; smoke climbed too high (Dissolve tried 5, 4, 2, 3); basin empty on frame 1, cured by moving the shot to f50–200.

### 5.19 Water
**Steps (obs P4 21:16 to 25:22, 35:19):** Mesh Circle; Face > Grid Fill; Edge > Subdivide (count unk); lower into the bowl; material `water`: Base Color #FCFCFC, Roughness 0.000, IOR 1.500, Alpha 0.636, Transmission Weight 1.000, later 0.727; Displace with a Clouds texture (Size 0.25, Depth 2, Soft), Strength −0.300; Subdivision 1 / 1; Shade Smooth. Ripples are static. **Went wrong:** Ocean modifier sheet far too large; a downloaded water material would not recolour (dropped 23:54); Displace at 1.000 gave spikes; raising Alpha did not hide the foot, lowering Transmission did (34:58 to 35:19).

### 5.20 Fog
**Steps (obs P1 1:03:11 to 1:05:50):** Cube scaled round the whole set; BlenderKit "Ground Fog" (Noise Scale 3.700, Detail 15, mixed 0.720 with a Linear Gradient into a Color Ramp feeding Principled Volume Emission Strength; Density read 0.000 at low legibility); thin it with the ramp: Ease, 0.178 / 0.862; move, scale, tilt the cube. **Went wrong:** a plain cube blocks the world light until the volume material is on; fog whited out the picture; glow leaked through gaps between ground tiles, which were nudged down (1:06:13). The box is hidden while animating in part 6.

### 5.21 Displace wall
**Steps (obs P5 5:16 to 6:30):** Edit Mode, A, Subdivide 30 cuts; Displace modifier, new Clouds texture, Size 0.09, Depth 2; Strength 0.010; Subdivision Surface (viewport 1, render 2) moved above Displace; Shade Smooth (said). **Why:** the reference wall has slight bumps (said 4:55). **Went wrong:** Strength 1.000 wrecked the wall.

### 5.22 Wireframe blind
**Steps (obs P7 35:08 to 36:50):** inset a face on the back wall, move it, extrude it in, Separate > Selection, move it into the room (Y −3.6151 → −3.3866), Ctrl+R 7 cuts, Wireframe modifier (Thickness 0.02 m, Replace Original, Even), clear its material slot. The sun is then placed behind this wall. Inset and extrude amounts unk.

### 5.23 Linked duplicates
**Steps (obs P5 8:16 to 8:36):** select the asset's Empty, Ctrl+Numpad+ several times (inf: grow selection to children), Alt+D, G X (first copy 2.9841 m); repeat. **Why:** copies share one mesh (said 8:17).

### 5.24 Render and output
**Steps:** Render tab: Render Noise Threshold 0.0100 → 0.1000; Max Samples 4096 → 256 (512 in scenes 2, 3); Denoiser OpenImageDenoise → OptiX where the sub-panel was opened (parts 2, 5, 7); Performance > Persistent Data. Output tab: new folder `render sequence\scene N\`; format left as found. File > Save As `blender\scene N.blend`. Render > Render Animation (obs P1 1:08:10; P7 48:18, about 8 s per frame). Motion Blur, Simplify off; Film Transparent off (obs P1 1:07:19 only). Light Paths, Volumes, Color Management never opened (unk). **Why:** speed; no quality reasoning is given. **Went wrong:** Render Region left ticked after Ctrl+B (section 6, point 5); folder typo; files unsaved until the last minute in every new-file part.

### 5.25 The edit
Steps and values are in the part 8 table. Method in short: Blender's sequencer is only a converter (one image strip in, one MP4 out, per shot). In CapCut the whole narration is generated first, the seven clips are laid in order (06:00, 05:00, 05:00, 05:00, about 03:10, 11:10, 06:20), then the narration is split at phrase ends and each piece slid to the start of its shot, and shots are trimmed to fit (obs P8 8:27 to 9:25). Final timeline (obs 10:01): straight cuts, five voice pieces, effects tracks, an overlay copy of clip 3, one speed-changed piece, library sound effects, a music clip with volume keys under the money shot, no caption track. **Went wrong:** a new sequencer file is 1920 x 1080 at 24 fps; text-to-speech refused the whole script at once; shot 1 was encoded at Medium Quality, later shots at Perceptually Lossless.

## 6. Reconciliation notes

Frames opened for these checks: 39 images (31 single frames or crops, 8 sequence sheets holding 46 tiles).

1. **Per-shot table.** Checked against Output-tab frames: P1 1:07:25, 1:07:57; P2 1:20:25, 1:21:44; P3 1:04, 23:17 to 23:19.5; P4 39:11 to 39:14; P5 17:36; P6 23:26; P7 2:52, 47:19 to 47:46. Still unknown: denoiser type in scenes 1, 4, 5; Shakify Speed in scene 7; Render Region at save in scenes 3 and 4. Resolution, unread by P3 and P4b, is 1080 x 1920 earlier in the same files (P2 2:58, P4 2:09).
2. **The cut in part 2.** Both files are right, for different moments. 54:03: Boolean after Armature, Difference, Object `blade`, Exact. 56:30: `cuuted part` first in the slot list while `blade` still exists, eye off. 57:27 to 57:37: field empty, `chain_guide_bar` picked (57:29), cleared, bar duplicated to `chain_guide_bar.001`, renamed. 57:44.2 to 57:45.2: field empty until 57:44.8, `cutter` from 57:45.0. Order: box `blade` with Boolean (53:50) → box parented to `chain_guide_bar` (54:33) → hidden (55:20) → red material into slot 1 (56:12 to 56:30) → `blade` deleted (57:05) → real bar tried (57:29) → copy `cutter` assigned (57:45) → thickened (to 58:52) → Bounds, eye off (59:04) → scale Z 1.125 (1:10:36) → hidden again → material darkened (1:12:43). At Save As (1:21:44) `cutter` is eye-off, render icon on. Side point: `chain_blade` at 52:41 and `cutter` at 58:56 show identical transforms; both reads are correct.
3. **Frostbite.** Comparison in 5.13. Both ramp readings are right: P1 54:48 shows Ease, stop 0 at 0.458, white marker near 0.8; P4 33:36 shows Ease, stop 0 at 0.098, white marker near 0.54, fed straight from the Gradient. Part 2 has no wipe. Label: P1c wrote "Aspect Ratio"; the node at P1 47:44 reads "Aspect Radio" (small text), as P2c and P4b have it.
4. **Camera Shakify.** Table in 5.9; checked P1 28:06, P5 13:17, P7 46:45. Part 7 narration speaks other numbers; the fields are used.
5. **Render Region.** Never unticked in any part. Ticked at the last visible Output panel in scenes 1 (rendered that way at 1:08:10), 2, 5 and 6. Scene 3 loads it ticked from scene 2 (1:04). Scene 4: Ctrl+B at 6:36 and a camera pane that renders nothing outside the frame (7:50), so inf ticked. Scene 7 never had it on (unticked 2:52, 47:42); nor did the part 8 sequencer file (1:53). Whether each border equals the full frame is unk.
6. **Frame rate.** 30 fps holds everywhere: P1 1:07:25, P2 1:20:25, P3 1:04 and 23:19.5, P4 39:13.5, P5 17:36, P6 23:26, P7 2:52 and 47:42, P8 1:53 (after 24 → 30); CapCut 30.00 fps (P8 6:30). Every new Blender file starts at 24 and is changed by hand.
7. **Lights.** Table in 5.10. Two corrections: scene 2 has five light objects, not the three P3 lists (its Collection row shows two more, P3 23:17); `Area.001`'s position, unknown in part 2, is read in part 3 (22:40).

**Other contradictions found.**
- Series length: the brief says about 5 h 36 min; file metadata sums to 5 h 15 min 46 s.
- Part 2 world: P2a says the Background colour was unlinked, P2c says linked. The World tab at P2 1:13:03 shows a blank dark field with no node name, and P3 reads the Environment Texture unlinked at 18:33 before relinking it. Answer: unlinked through part 2 (inf).
- Part 7 room: P7b calls floor and walls one object; P7a logs the wall as a duplicate of the floor plane. P7a's build log stands; my frame at 34:58 showed `Body` selected and did not settle it directly.
- Doctor `Armature` X: 0.48524 at P2 50:00, 0.61595 at P3 2:50. Both frames confirm; the change between is not logged.
- Cheque hand-over: P7a expected a transfer after 26:03; P7b shows none.
- Set pieces hidden in P2a are un-hidden at 1:06:41 (P2c).
- Track To influence keys after the part 7 retime: read by neither file (unk).
- Scene 6 length: 131 frames in part 5, 340 in part 8; rebuilt off camera (said P8 5:30).

## 7. Not recoverable from the video

- Every character pose: bone rotations are never shown in a panel.
- Camera transforms for scenes 1, 5, 6; exact retimed key frames in scene 2.
- Interpolation and handle types of all keys except the Vector and Bounce cases; which channels I keys on bones.
- Sun rotations in every scene; most light positions (5.10); power and colour of `Point.001` in scene 2.
- World strength, rotation and mapping for scenes 6 and 7; rotation for the others.
- Inside of the "Overcast Cloudy Sky" group, its Color 1, the per-swatch dark colours in scene 2; colour attribute domain and type.
- Absolute location and rotation of the wipe empties (only Z deltas).
- Final size of cutter, fog cube, smoke domain, water disc; water mesh density; basin vertex count and height.
- Smoke flow settings; whether any cache was baked before a real render.
- Wall heights, window inset and depth, blind offset, cheque UV scale.
- Rider's net scale at the pop-in key; net scale of the chain shape key.
- Light Paths, Volumes, Film (outside scene 1), Color Management, denoiser options where the panel stayed closed.
- Renders of scenes 2 to 6 (never started on screen); the off-camera rework of scene 6 and the added logo boards.
- CapCut export settings, the shake effect's name, the speed value, where grading was applied.

## 8. Segment index

| Segment file | Part, video id | Range | Holds the detail for |
|---|---|---|---|
| `T2_P1a.md` | 1, GqVpTZ6SlDA | 0:00–15:32 | Set build, bike, Mixamo import, first pose, engine, world |
| `T2_P1b.md` | 1 | 15:32–40:28 | Bike and wheel animation, shake, lights, roughness fix, camera move |
| `T2_P1c.md` | 1 | 40:28–1:08:11 | Vertex mask, frost and black-leg graphs, empties, fog, render settings |
| `T2_P2a.md` | 2, hwX0LU8ZM2U | 0:00–27:15 | Hospital set, patient append, doctor import, Child Of |
| `T2_P2b.md` | 2 | 27:15–55:54 | Doctor key timing, mover empty, camera, box cutter |
| `T2_P2c.md` | 2 | 55:54–1:21:51 | Cut material, final cutter, dark legs, camera rework, lights, chain, gown, render |
| `T2_P3.md` | 3, Gy78-2gIoFk | whole | Reuse of scene 2, shape-key expression, camera, window, dressing |
| `T2_P4a.md` | 4, WMqHsuQ1XVA | 0:00–19:44 | Basin model, character, smoke, shot shift |
| `T2_P4b.md` | 4 | 19:44–40:07 | Water, lights, vertex paint, frost wipe, camera, render |
| `T2_P5_P8.md` | 5, gXQ1a1lpgnA; 8, HGg9DRgTHME | whole | Money shot (section A); sequencer and CapCut edit (section B) |
| `T2_P6.md` | 6, 2IQcdu00lxc | whole | Reuse of scene 1, pop-ins with Bounce, master empty, wheelie |
| `T2_P7a.md` | 7, 4dDCkeVVxBY | 0:00–26:03 | Office set, two Mixamo rigs, cheque Child Of, Track To |
| `T2_P7b.md` | 7 | 26:03–48:20 | Refinement keys, camera swing, blind, props, lights, render |

Each segment file also holds `bpy` sketches, a pitfall list and analyst notes not repeated here.

## Consolidator notes (my own cautions, not from the video)

- Untick Render Region before a final render unless the border is known to cover the whole frame. The series leaves it on in at least four saved files and never checks it.
- The cutter keeps its render icon on in the saved scene 2, and no render of that shot is shown; whether the thickened bar appears in final frames is untested here.
- The smoke cache stays on Replay; the video only ever plays it interactively.
- File names follow story order, not part order: `scene 5.blend` comes from part 6, `scene 6.blend` from part 5.
- The music clip in the CapCut timeline carries the name of a commercial film song (obs P8 10:01); do not copy that choice blindly.
