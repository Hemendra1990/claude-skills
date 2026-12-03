# Common problems

Three sources, marked on each row:

- **T1**, **T2**: a mistake the tutorial's artist made or warned about, with the video time.
- **test**: found while building and testing this skill in Blender 5.2.2.

## Nothing shows, or the wrong thing shows

| Symptom | Cause | Fix | Source |
|---|---|---|---|
| Travelling effect never appears | the driver empty's local X is not along the direction of travel, so every point reads the same gradient value | rotate the empty 90 degrees; check that the gradient value differs between the two ends of the limb | T2 P4 33:10; test |
| ...and the empty was rotated in the script | the rotation was lost: `matrix_world` was read before a view-layer update | `ah.parent_keep_transform` now updates first; in your own code call `bpy.context.view_layer.update()` before reading `matrix_world` | test |
| Effect covers the whole body | that layer has no vertex mask | mask it too, or limit the empty's travel | T2 P1 58:55 |
| Effect is on before its cue | at the first key the nearest surface is already past the ramp's black stop | start the empty further away; render a still just before the cue | test |
| Grey haze over the mesh | Color Ramp left on Linear with stops far apart | Ease, stops pulled together | T2 P1 53:35 |
| Mask slips off as the character moves | the empty is not parented to the character | parent it | T2 P6 21:33 |
| Material preview does not update after keying | stale preview | unplug and replug a node link | T2 P1 56:39 |
| An arrow is missing in the render | another object hidden only in the viewport is covering it | turn off that object's render icon; `preflight` lists such objects | T1 2:25:36 |
| A hidden cutter or helper shows as a slab | its render icon is still on | turn it off | T2 P2 55:27 |
| X mark is edge-on to the camera | it inherited its arrow's heading | `gx.add_x_mark` cancels it; by hand, counter-rotate the X | test |
| An object shows faintly for one frame after it is hidden | motion blur centred on the frame samples just before it | hide it a frame after it has left the shot | test |
| A child stays visible when its parent is hidden | visibility is per object | key the children too; `ah.visibility_keys` does | T1 2:14:40 |
| Collection visibility will not key | not supported the way the artist tried | key the objects | T1 2:12:55 |
| Imported model is invisible or a blob | the rig's custom bone shapes hide it | Armature > Viewport Display: Shapes off, Display As Stick | T1 3:46 |
| Texture arrives flat violet | missing image | replace with a plain material | T1 4:37 |

## Render looks wrong

| Symptom | Cause | Fix | Source |
|---|---|---|---|
| Part of the frame black or cropped | Render Region ticked after Ctrl+B | untick Output > Format > Render Region | T2 parts 1, 2, 3, 5, 6 |
| Render darker than the viewport | viewport had Scene World off and used its built-in HDRI | turn Scene World on before judging light | T2 P5 1:23, P7 41:22 |
| Everything pale | bright light levels wash out mid-bright colours | darken and saturate base colours; judge in a render | test |
| Arrows pink, not red | that is what the read values give | it matches the tutorial's own viewport; raise saturation in the edit if wanted | T1 2:25:50; test |
| White speckles on a character | gloss map driving Roughness | cut the link, set 0.553 | T2 P1 29:49 |
| White specks in the effect | one colour of the effect near white | darken it | T2 P1 1:01:40 |
| Dark curved corners | Lens Distortion without Fit | tick Fit | T1 2:25:06 |
| Picture bulges | Distortion far too high | 0.03 | T1 2:24:23 |
| Whole set blooms | Glare threshold lowered | keep 1.0; raise the emission of what should glow | test |
| Interior flat and off-colour | HDRI as the only light | unlink it; add lights | T2 P2 5:43 |
| Motion blur too strong | default shutter 0.5 | 0.2 | T1 2:22:06 |
| Glow leaks through the floor | gaps between ground tiles | lower or overlap the tiles | T2 P1 1:06:13 |
| Fog whites out the picture | volume too dense or emissive | thin it with the ramp | T2 P1 1:03:11 |
| A camera move shows the edge of the set | walls built before the move | check the whole move; add the wall | T2 P7 39:27 |

## Animation

| Symptom | Cause | Fix | Source |
|---|---|---|---|
| Hand poses snap back or drift | the imported clip still keys those bones | select the bones, delete their keys | T2 P1 12:24 |
| Only one bone was cleared | the Timeline shows selected bones only | select all bones first | T2 P3 1:33 |
| A bone drifts from frame 1 to a later pose | no key at the start | key the start pose first, or copy the frame-1 key forward | T2 P2 36:55 |
| A part holds a later pose on every earlier frame | the first key on that channel is the later one | add a key before it | T1 32:13 |
| Early motion vanished | keys in the active action override NLA strips for that bone | re-key, or keep strips and keys on different bones | T1 1:31:27 (cause inferred) |
| Bike starts and stops slowly | default easing | V > Vector | T2 P1 17:23 |
| Wheel orbits instead of spinning | its origin is not at its centre | Set Origin > Origin to Geometry | T2 P1 20:28 |
| R X turns the wrong way | first X is global | press X twice for local | T2 P1 |
| Camera swings when the vehicle is turned | it is parented to the vehicle | unparent it first | T2 P6 2:52 |
| Feet slide while a character is moved | moved by a parent empty | keep the move short; hide it under a camera move | T2 P2 50:43 |
| Stray keys on new objects | Auto Keying left on | turn it off; delete the keys | T1 1:35:14, 2:01:11 |
| A duplicate moves or hides like the original | duplicates copy keys | delete the copied keys | T1 2:15:29 |
| The next transform distorts the mesh | proportional editing left on | turn it off | T2 P1 22:06 |
| "Nothing selected to key" | keying the camera while another object is in Pose Mode | Object Mode, select the camera | T1 23:09 |
| Timing feels fine, plays too slow | judged in a slow rendered viewport | time in Solid shading or from a preview render | T1 1:13:35 |
| Camera cannot be re-placed in a reused file | Camera Shakify constraints | delete them, then the keys | T2 P6 4:24 |
| Camera stops dead at the end | last key is the end pose | add a small drift key | T2 P3 15:21 |

## Simulation

| Symptom | Cause | Fix | Source |
|---|---|---|---|
| Collision cannot be added | the armature is selected | add it to the body mesh | T1 1:38:04 |
| Cloth slides off | default friction and distances | collider friction 80; object distance 0.001 m; self collision on | T1 1:38:42 |
| Settings change nothing | the cache is baked | free the bake, change, bake again | test |
| "cache is outdated" | the cloth object was edited, or frames were jumped | a baked cache still plays; re-bake only after a settings change | test |
| Hand passes through the cloth | the hand is not a collider | re-key the hand | T1 1:48:50 |
| Cloth missing on another machine | the bake is in memory, in the unsaved or unsent .blend | save after baking; send that file | test |
| No smoke on frame 1 | simulations need time to fill | start the shot later (the tutorial moves to frame 50) | T2 P4 19:08 |
| Smoke thin and grey | low density | Principled Volume density 20 | T2 P4 16:20 |
| Smoke climbs out of frame | no dissolve | Dissolve on, Time 3, Slow | T2 P4 17:00 |
| Smoke absent in a background render | cache on Replay | bake with cache type All | test (warning only; not run end to end) |

## Files and assets

| Symptom | Cause | Fix | Source |
|---|---|---|---|
| Frames written into the previous shot's folder | a reused file keeps its output path | set the path for the new shot | T2 P3 23:19 |
| The source shot was overwritten | Save instead of Save As | Save As first | T2 P6 23:44 (said) |
| Work lost | files saved only at the end of each part | save at once, and before rendering | T2 |
| New file is 1920 x 1080 at 24 fps | Blender's default | set 1080 x 1920 and the project rate every time; `setup_shot` does | T2 every part |
| Render and edit at different frame rates | not decided up front | one rate for the short | T1 |
| Asset lands in the wrong collection | the active collection takes new objects | click the target collection first | T2 P4 15:27 |
| Two characters at very different sizes | different source scales | scale by eye after import | T2 P7 |
| Add-on import fails under EEVEE | an add-on quirk | switch to Cycles for the import | T1 2:44 (said) |
| Add-on panel says "No human selected" or will not work | wrong selection or mode | Object Mode, select the rig | T1 35:02, 1:55:03 |

## Scripts (test)

| Error or symptom | Cause | Fix |
|---|---|---|
| `'Action' object has no attribute 'fcurves'` | Blender 5 layered actions | `zc.fcurves(obj)` |
| `'Scene' object has no attribute 'node_tree'` | Blender 5 compositor | `comp.glow_and_lens(scene)` |
| `enum "BLENDER_EEVEE_NEXT" not found` | renamed in 5.x | `zc.set_engine(scene, "EEVEE")` |
| `'CyclesRenderSettings' object has no attribute 'feature_set'` | removed | drop the line |
| Colour far too bright | hex divided by 255 | `zc.hex_rgba` |
| A transform set in the script is ignored | stale `matrix_world` | update the view layer first |
| BlenderKit or MPFB missing in a background run | `--factory-startup` | drop that flag |
| `ZDError: ... has no colour attribute` | effect layer asked for a mask that is not painted | `ms.paint_vertex_mask` first |
| `ZDError: save the .blend before baking smoke` | the smoke cache is written beside the file | save first |

## First real short (Lingaraj, 2026-11-14)

| Symptom | Cause | Fix |
|---|---|---|
| A character vanishes; its rig sits at z = -1e9 | its feet-to-floor lift was measured while keyed hidden | measure all poses first, add visibility keys last; refuse any lift over 5 m |
| Render far slower than one test frame suggested | scene sync of every rigged character on every frame (4-8 s of 18 s) | hide characters while outside the camera view plus a margin (`hide_offscreen` in `lingaraj-short/blender/short.py` skipped half the character-frames) |
| 64 EEVEE samples cost twice 32 for no visible gain | | 32 samples matched 64 on a full-size close-up |
| The camera clips through scenery on a long continuous move | Bezier keys swing wide between places | sample the camera curve every frame against object bounds; hide small set pieces it crosses, re-key around the rest |
| A graphic parented to a character (an X over a head) shows for the whole short | a later pass re-keyed the visibility of the character and all its children, wiping the graphic's own keys | run any pass that keys a character's visibility before adding props parented to it, or skip objects that are not part of the character; found at full size after 480 frames had rendered |
| A crowd placed on the set is missing from a medium shot | it stands outside the narrow 9:16 view | place extras along the camera's actual sight line (work out the frame's ground footprint) |
| The "peek over a wall" reads as people on a balcony | camera above the wall top sees their whole body | camera just below the wall top inside, faces above the edge; then rise over it |
| House score 13/24: pale, flat, little surface detail (version 1) | plain gradient sky, untextured procedural stone and ground, AgX Base Contrast plus haze | CC0 photo surfaces projected in world space, a cloudy sky HDRI, lighter haze, and a finishing grade on the frames (`lingaraj-short/blender/look.py`, `lingaraj-short/grade/grade.py`) |
| A camera swing shows nothing but sky for half a second | the look target is Bezier-interpolated between a high target and a low one behind the camera, so the view passes through the zenith | add look keys that turn along the horizon or the ground; never swing more than about 90 degrees between two keys |
| "ART flat areas" stays high after texturing | blue sky between clouds: a 54 px tile of smooth gradient has a tone spread under 3 | a sky with dense cumulus all round the horizon (Poly Haven `sunflowers_puresky`), and less sky in the frame |
| Image texture stretched into streaks on scaled or rotated copies | Box projection uses object space | project from world position: upright faces u = position along the face's horizontal direction from the world normal, v = height; level faces x, y (`look.photo`) |
| Trees look white and speckled, like frost; light outlines round objects against the sky | EEVEE motion blur with a moving camera in front of a detailed HDRI sky | turn motion blur off (`render.use_motion_blur = False`); it also renders faster |
| A thin hard band at the horizon in aerials | the ground plane's far edge shows below the sky's horizon, and the haze colour does not match the sky there | a 4 km ground box plus four far rectangles round it (out to 100 km, 0.3 m lower), none casting shadows; haze colour sampled from the sky's own horizon row |
| The picture blinks: the ground goes light and dark on alternate frames, or a lane flips between two textures (seen by the user on a phone) | one 200 km ground plane: EEVEE's sun shadow and depth test lose precision over it. A 128-sided n-gon disc did the same on Metal (long sliver triangles: the lane on top lost its depth test) | never one giant plane or big n-gon: a 4 km box plus four far rectangles, all `visible_shadow = False`; check by rendering 8 consecutive frames and comparing mean brightness (a blink alternates up and down), then scan the whole video the same way |
| In a high aerial, ground layers (paving, lawn, a road) are missing, then pop in one by one as the camera dives | near clip 0.05 m: the depth buffer cannot separate layers 3-6 cm apart from 150 m away (Lingaraj v3, frames 26-28) | key the camera's near clip per frame to a quarter of the distance to the nearest bounding box, capped at 10 m, while the camera is high (`~/lingaraj-short/blender/clip_fix.py`); or build the layers 0.2 m apart where nothing stands on them |
| A flag or pennant hardly moves although its Wave modifier runs | the wave moves the cloth along its normal, which is invisible when the flag is seen face-on, and the height was a few cm | in-plane ripple (`use_normal = False`, `use_x`), height about 0.4 m on a 3 m pennant, a weight group rising from 0 at the pole to 1 at the tip, Simple Subsurf for vertices, plus a sway driver on rotation Z: `sin(frame*0.19+i)*0.28+sin(frame*0.53+2*i)*0.08`; check with a fixed camera over 30 frames |
| Bunting looks still although its Wave modifier runs | Lingaraj bunting: height 0.06, width 0.35, speed 0.06, no weights moved about 1 cm (measured 2026-11-15); and a cyclic wave pulse never reaches its height when narrowness x width is small (it is offset by exp(-(width x narrowness)^2)) | `world_kit.bunting`: tip weights, width 1.0, narrowness 1.5, `speed = 2 x width / period` (about 9 cm swing at the tips, measured by `kit_selftest.py`); compare frames several apart, since one exact period apart looks still |
| A light 1 px rim along roof lines against the sky | the mist-pass haze: anti-aliased edge pixels have mist just under 1 and take near-full haze colour (kit test 2026-11-15; a 1 px Dilate/Erode of the mist did not remove it) | colour the haze with the sky's own horizon colour so the rim matches the sky; look at roof lines against the sky at full size |
| `camera_report` flags "sky" on purpose shots | the check reads pitch only: on Lingaraj it flagged two look-ups at the 45 m tower (frames 148-216, 742-763), which were intended | read every flagged run at full size; whips over about 20 degrees a frame (25.6, 113.7, 45.5 there) were the ones that showed as brightness flips |
| Motion gate fails on dialogue beats | a static two-shot moves almost nothing: subject motion needs about a tenth of the frame moving 3 px a frame at 180 x 320 | slow arcs round the speakers (about 0.5 to 1 degree a frame), extras walking behind them, low travel past near objects between beats |

## Puri short (2026-11-17)

| Symptom | Cause | Fix |
|---|---|---|
| Roofs "blink" in aerials (user: "light is blinking on the buildings"), `blink_scan` reads 0 | 4,700 houses whose cornice slab top sat exactly in the roof plane: z-fighting that flips per frame in small patches, too small to move the frame mean | no coplanar faces (ring cornice, add-ons sunk 0.1-0.3 m); `tools/flicker_map.py FRAMES a b map.jpg` shows where |
| Trees white and bare from the air (user: "trees are looking white") | Decimate at 5-12 % on BlenderKit trees shredded the alpha leaf cards; the bark twigs and torn card edges read pale | `world_kit.leaf_lod`: decimate bark only, keep whole leaf clusters (Puri broadleaf near keep 0.34 grow 1.7, far 0.16 / 2.3) + `leaf_tint`; 148 M tree faces became 88 M with full canopies |
| White rim round every frond and branch against the sky | `haze` reads the mist pass; alpha-hashed leaves average their depth with the far sky, so their edge pixels take near-full haze | `world_kit.haze(..., mist_erode=5)` (Dilate/Erode -5 on the mist before the amount; sky detection keeps the raw mist) |
| Palm fronds glow pale | soft alpha fringe and Translucency inside the BlenderKit canopy group, lit from behind | `world_kit.crisp_foliage(mat)` (alpha > 0.5, translucency 0) |
| Whole film orange and crunchy (user: "it looks very warm") | golden sun (1.0/0.80/0.60) at 13-17 deg, AgX Punchy, grade sat 1.28 x post_sat 1.45, warm split tone, sharp 1.0, gain 1.3 - pushed for the scorer's saturation metric | neutral sun, AgX Medium High Contrast, `grade.NATURAL`, stone/ground textures at sat 0.5-0.75; accept the scorer's saturation MISS and say so |
| User: "not inside the video" after source tags under each line | sources belong on the end card on this channel | `finish_short.py` `"endcard": {"style": "proof"}` with exact-quote cards; full line-by-line sources in YOUTUBE.md |
| End-card whooshes and slaps cannot be heard | the mix ducks all SFX under every narrated word, and the cards came in during the tag | cards after the tag (card frames 50/60/70 on a 120-frame card), slaps about -3 LU |
| Three parallel Mac renders slower than one | heavy tree scene x3 = 20 GB swap, CPU 65 % idle | one process over all ranges (9.5 s a 2K frame at 14 samples) |
| A finished sequence has a few tiny broken frames | killing a resumable render (`use_overwrite` off, placeholders on) leaves <20 KB placeholder files that the resume skips | `find frames -size -20k` and move them aside before resuming |

## When a problem is not here

1. Run `scripts/selftest.py`. A failure names the area.
2. Render a still at the frame in question and look at it.
3. Search the segment file for that part of the tutorial (`video-analysis/segments/`): each has its own pitfall
   list with times.
4. Add the answer to this file.

## A character that must NOT appear in reflections (ghost twist, "आख़िरी ट्रेन" 2026-11-20)
Tested in Blender 5.2: Cycles: `ob.visible_glossy = False` on the character (and its clothes/hair) - wet floor shows everyone
else. EEVEE: screen-trace reflections alone reflect EVERYTHING on screen (no per-object exclusion); a Plane light probe alone
gave no reflection in a background render; screen-trace (`sc.eevee.ray_tracing_method = "SCREEN"`) PLUS a Plane light probe
over the floor PLUS `ob.hide_probe_plane = True` on the character = the floor reflects the others and not him.
Test file: ~/aakhri-train-film/blender/tests/refl_test3.py. Set both flags on every mesh of the character.
