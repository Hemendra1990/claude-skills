
## boats.py - launch, country boat, jetty
Module `world/props/boats.py` (`build_all()` -> `world/props/boats.blend`, collections `P_Launch`, `P_Launch_v1`, `P_Launch_v2`,
`P_CountryBoat`, `P_Jetty`). Previews `world/out/boats_*.png` (orange 1.7 m capsules = scale people).
All origins on the waterline (z = 0 = mean water), bow / seaward end = +Y.

**launch(variant=0..2)** - two-deck steel passenger launch. 0 blue/white, 1 green/cream, 2 red-brown/white. ~50k tris.
- 26.0 m x 6.5 m hull (7.0 m over the tyre fenders, 26.7 m with rudder), keel -1.20 (skeg/rudder shoe -1.62), mast top +8.55.
- `deck_lower_z` 0.85, `deck_upper_z` 3.20 (headroom 2.2 m under the upper deck, 2.1 m under the canopy).
- `deck_lower_rect` [-2.75, 2.75, -8.6, 5.8], `deck_upper_rect` [-2.75, 2.75, -8.6, 4.7], `foredeck_rect` [-1.4, 1.4, 6.0, 10.2]
  (bow tapers, keep crowds narrower toward +Y). Stair aft starboard: `stair_bottom` [1.96, -11.9, 0.85], `stair_top` [1.96, -8.6, 3.2].
  `helm` [0, 7.15, 3.2], boarding points `boarding_xy_port/stbd` [+-3.3, 0].
- Moving parts (origins at pivots): `Launch.prop` (spin local Y, hub at y -11.35 z -1.15), `Launch.rudder` (yaw Z, stock at y -12.55),
  `Launch.flag` (saffron pennant at mast top). Variants use the prefix `Launch_v1.` / `Launch_v2.`.
- Static: `Launch.hull` (band shader: red antifouling below z 0, black boot-top, hull colour above; object-space Z so it rocks with the boat),
  `Launch.structure` (everything else joined).
- Limits: open interior has no benches or clutter; wheelhouse glass is opaque dark; no wake/foam.

**country_boat()** - Bengal nouka with chhoi canopy. ~17k tris.
- Hull 9.2 m (y -4.6..+4.6) x 2.1 m beam, keel -0.40, bow post top +1.9, stern post top +2.1, canopy top 1.67 (canopy y -1.45..1.35);
  the steering-oar blade trails to y -6.3, z -0.45.
- Gopal: `stand_z` 0.50 on the raised stern deck, `stand_xy` [0, -2.8], facing +Y. `seat_z` 0.48 (thwarts), `floor_z` -0.08.
- Moving parts: `Boat.oar` (steering oar, pivot at the stern rowlock [0.42, -3.55, 1.31]; handle reaches [0.32, -2.45, 1.98], blade in the
  water), `Boat.pole` (bamboo lagi, 6 m, pivot at the hand grip [0.12, -0.55, 1.73], rests on the canopy ridge pointing to the bow).
- Limits: symmetric-ish upswept ends read slightly gondola; matting is a checker shader, not real weave.

**jetty(length=40)** - plank deck on concrete piles with timber X bracing. ~69k tris.
- Deck `deck_z` 3.5, stem 4.0 m wide, seaward T-head 7.2 m wide (`head_y` [14, 20]), deck from `shore_y` -21.4 (concrete abutment) to +20.
- Piles run to `pile_bottom_z` -2.5. Tide bands on piles, braces, steps (object-space Z on `Jetty.piles`): clean above +1.85, stained
  +1.6, dark wet band down to +0.9, green algae to -0.7, dark slime below, mud brown at -2.1. `high_water_z` 1.6, `low_water_z` -1.9.
- Steps down to the water on the +X side: `stair_top` [2.7, 2.8, 3.5] (rail gap + top landing), 27 concrete steps to
  `stair_bottom` landing [2.7, 12.8, -1.47]. Berth face (tyres, timber fenders, 3 bollards) at `berth_face_y` 20.95.
- Lamp posts to +7.9. `deck_rect` [-1.8, 1.8, -20, 19.2]. No moving parts (`Jetty.piles`, `Jetty.deck`).
- Limits: the water plane itself is not part of the jetty; tide line in shot 11 = move the water surface, the bands are painted.

## bridge.py - bridge construction + rail survey (`world/props/bridge.py`, `bridge.blend`, previews `out/bridge_*.png`)
Build: `Blender -b --factory-startup --python props/bridge.py -- all` (or `-- prev foundation crane pier span theo kit line`).
NOTE on previews: wkit `preview(yaw=0)` looks from -Y, i.e. at the BACK of a +Y-front prop; front 3/4 views use yaw ~200-230.
Bridge axis = Y. Piers at y = k*45; span roots at y = k*45 + 22.5. Every root sits at z = 0 = waterline.

| Prop (root / collection) | Size | Attach points (root props) | Moving parts | Tris |
|---|---|---|---|---|
| `foundation_stone()` -> `FoundationStone` / P_FoundationStone | canopy 4.9 x 4.9 m, peak 3.6 m; carpet 5.6 x 5.0; stone (2-tier plinth + blank polished granite slab, carved border) 2.1 x 1.1 x 1.75 m | stone_front_y 0.04, stone_top_z 1.745, stone_face_centre, canopy_top_z, footprint | `FS.shovel_1..3` (origin at blade tip, stuck in the earth mound at x 1.55, y 1.55) | 25.7k |
| `crane()` -> `Crane` | tracks 7.0 x 5.4 m, upper house top ~3.7 m, lattice boom 30 m (luff 60 deg default), tip ~29 m | tip = boom-local [0, 30.35, 0.05]; boom_foot [0, 2.2, 2.7]; slew_z 1.4 | `Crane.upper` (slew: rot Z, pivot 0,0,1.4), `Crane.boom` (luff: rot X at foot pin), `Crane.tip` (empty at sheave), `Crane.hook` (follows tip in X/Y by Copy Location; key its local Z in upper space), `Crane.cable`, `Crane.pendant`, `Crane.hoistline` (Stretch-To ropes, auto-follow) | 16.6k |
| `pier(stage, lod=False)` -> `Pier_s0/1/2[_lod]` | pile cap 11 x 6.4 m (top z 0.6), 8 bored piles to z -9, twin 2.4 m columns at x +-3.2, hammerhead cap 12 x 2.8 m top z 14.6, bearings top z 14.95 | stage, lod, cap_top_z, pier_cap_top_z, bearing_z, span 45, axis Y, column_x | none (one joined mesh `Pier.sN`, instance-friendly) | s0 2.3k, s1 6.5k, s2 2.5k, s2 lod 188 |
| `span("road")` -> `Span_road` | box girder 44.9 x 12 m, 2-lane asphalt, NJ barriers + top rail, 4 lamp posts (9 m) | deck_z 17.63 (road surface), bearing_z | none | 3.2k |
| `span("rail")` -> `Span_rail` | steel deck-type Warren truss 44.9 m, 4 m deep, one broad-gauge (1.676) ballasted track, walkways + rails, 1 OHE mast at the -Y end, contact + messenger wire | rail_z 20.228 (top of rail), deck_z 19.55, contact_wire_z 25.83, gauge, track_x 0 | none | 13.8k |
| `theodolite()` -> `Theodolite` | wooden yellow tripod (aluminium lower legs, steel shoes, plumb bob), white/green total station | eyepiece [0, -0.14, 1.55] (scope looks +Y), pan_pivot_z 1.305, tilt_axis_z 1.55 | `Theo.head` (pan rot Z, parent Theo.tripod), `Theo.scope` (tilt rot X, parent Theo.head) | 6.4k |
| `ranging_rod()` -> `RangingRod` | 2.0 m, 4 red/white 0.5 m bands, steel shoe planted to z -0.12 | length, top_z 2.007, shoe_tip_z | none | 0.2k |
| `survey_kit()` -> `SurveyKit` | folding table 0.8 x 0.5 x 0.72 with clipboard, pencil, closed-case tape; red/white umbrella (2.1 m, dia 2.1) ; prism pole 2.1 m on a tripod at (-1.25, 0.55) | table_top_z, clipboard, prism, umbrella | none | 4.6k |

Known limits: shamiana canopy is flat-panelled (no fabric sag); kalash/thali flowers are simple; crane cab has no interior
and the counterweight hazard band is only on the rear face; boom lacing is simple Warren (no tip extension/jib); pier is
one generic design (no drain pipes, no stains beyond a wet splash band); road span lamp heads glow faintly (emission 0.6);
rail OHE wire is straight (no sag), droppers are thin; theodolite has no strap/case and the screen is a blank dark panel.

## mela.py - Gangasagar Mela (temple, camp, trees)
Module `world/props/mela.py` (`build_all()` -> `world/props/mela.blend`, one `P_<name>` collection per prop). Previews `world/out/mela_*.png`.
CLI: `Blender -b --factory-startup --python mela.py -- preview temple|far|tent|flag|stall|trees|block|aerial` or `-- build`.
All roots are EMPTYs at the origin, front = +Y. Static parts are joined into one `<Name>.body` mesh per prop.

| Prop | Call | Size (x, y, z) m | Tris | Attach points (root custom props) | Moving parts |
|---|---|---|---|---|---|
| Kapil Muni temple | `temple()` | 22.3 x 21.0 x 23.4 (plinth 22 x 19, stairs to y=+10.7) | ~69k | `plinth_z` 1.2, `porch_floor_z` 1.2, `stairs_bottom_y` 10.7, `stairs_width` 9, `door_y` 4.5 (sanctum door face), `spire_top_z` 20.6 (kalash top), `flag_z` 22.5, `footprint_xy` | `Temple.flag` (pennant, pivot on the pole axis, Wave modifier) |
| Ridge tent | `tent("ridge", variant)` | 4 x 6 canvas (5.4 x 6.9 with ropes) x 2.9 | ~1.9k | `size_xy`, `height`, `door_y` 3.0 (door on +Y gable) | - |
| Shamiana | `tent("shamiana", variant)` | 8 x 8 (10 with ropes) x 4.3; open sides, durrie on floor | ~3.7k | `eave_z` 3.0, `floor_z` 0.03 | - |
| Sadhu tent | `tent("dome", variant)` | 2.9 dia x 2.3 (3.4 with pennant), dhuni fire pit at y=+2.15 | ~2.6k | `door_y` 1.43 | - |
| Flag pole | `flag_pole(color, height=9, seed)` | 1.9 m pennant on a 9 m bamboo | ~0.9k | `height`, `flag_z`, `flag_len` | `Flag.cloth` (pivot at the pole, vertex group `flutter` 0 at hoist, Wave modifier ripples as frames advance; ~14-frame cycle) |
| Stall | `stall(seed, lite=False)` | 3.3 x 2.75 x 2.5 | ~19.7k (lite ~12k) | `counter_z` 0.89, `vendor_xy` (0, -0.1), `customer_y` 1.6 | - |
| Coconut palm | `palm(seed)` | ~7.5 x 7.2 x 8.5-11.4 | ~6.1k | `height`, `crown_xyz` | - |
| Casuarina | `casuarina(seed)` | ~9 x 9 x 11-15 | ~14.9k | `height` | - |
| Camp block | `mela_block(seed, size=(120,120))` | 120 x 120 (props overhang edges by ~3 m) x 15 | ~1.0M (instanced meshes) | `lanes` (4 interior lane centre lines [x0,y0,x1,y1], 5 m wide), `edge_lanes` (block edges: 2.5 m half-lanes, tiled blocks meet in a full lane), `lane_width`, `cell_size_xy` 35 x 35 | every flag `MelaBlock_s<seed>.flag_*` cloth has its own Wave modifier (random phase, one wind direction per block) |

Notes for layout: the block is 3 x 3 cells of 35 m (tent rows, rows + stall line facing a lane, or an open square with shamianas + sadhu tents),
lanes are kept clear of everything (flags/palms sit in the 1 m cell margin). Every repeated prop in a block is a linked duplicate of one
prototype mesh, so instancing the collection `P_MelaBlock_s<seed>` many times is cheap in memory; place instances on a 120 m grid.
Tri count per block is ~1M, so for the endless aerial use 2-3 seeds and collection instances, not real copies.

Known limits: tents are uniform cream/white (no blue tarps or colourful private camps), so a sea of blocks reads regimented and pale from
high up - pilgrims, haze and a couple of colourful hero camps will be needed; the do-chala porch roof reads slightly "bun"-like from the
front; temple walls are plain between windows (no relief carving); the ridge-tent door flaps are flat panels; casuarina cores show as
dark blobs up close; Wave flags ripple one-sided (centred by a baked offset) and do not stream/stretch like real cloth.

## vehicles.py - taxi, EMU local train, track + buffer stop, Coast Guard hovercraft
Module `world/props/vehicles.py` (`build_all()` -> `world/props/vehicles.blend`, collections `P_Taxi`, `P_Train`, `P_Track`, `P_BufferStop`, `P_Hover`).
Previews `world/out/vehicles_*.png` (1.7 m capsule in each). CLI: `Blender -b --factory-startup --python vehicles.py -- taxi|train|track|hover|all`
(`train` also builds track + buffer stop and parks the train against the stop). Roots are EMPTYs, front = +Y, origin on the ground unless noted.

| Prop | Call | Size (x, y, z) m | Tris | Attach points (root custom props) | Moving parts (origin = pivot) |
|---|---|---|---|---|---|
| Ambassador taxi | `taxi()` | 1.95 (incl. mirrors; body 1.66) x 4.5 (incl. bumpers) x 1.82 (roof 1.55, sign box top 1.76) | ~37k | `length`, `width`, `wheel_radius` 0.332, `axle_front_y` 1.30, `axle_rear_y` -1.17, `body_pivot` (0, -1.17, 0.33) | `Taxi.body` (pivot at rear axle: nose dip = local X about -2..-3 deg; -3 deg drops the nose 0.16 m), `Taxi.wheel_FL/FR/RL/RR` (hub pivot, spin on local X) |
| EMU local, 3 cars | `train(cars=3)` | 3.8 x 63.1 x 5.9 above rail (roof 3.94, pantograph head ~5.9) | ~127k | **z = 0 is RAIL TOP** (set root z = track `rail_top_z`); origin = centre of the cab coach; `nose_y` 10.94 (coupler face), `tail_y`, `length`, `coach_pitch` 20.6, `floor_z` 1.22 | `Train.coach_<i>` (static bodies), `Train.bogie_<n>` (n = 0..2*cars-1, pivot at bogie centre at axle height, yaw on local Z), `Train.wheelset_<n>_<a>` (children of the bogie, spin on local X), `Train.pantograph` (pivot at its roof base) |
| Broad-gauge track | `track(length=120)` | 5.8 x length x 0.65 | ~35k @120 m | `rail_top_z` 0.647, `rail_x` 0.874, `gauge` 1.676, `end_y` = length/2 | - |
| Buffer stop | `buffer_stop()` | 3.8 x 5.0 x 3.9 (incl. stop disc and sand hump behind) | ~3.4k | `buffer_face_y` 0.785, `buffer_z` 1.75 above ground; FRONT (+Y) is the buffer face - at the track's +Y end rotate 180 deg about Z, origin at y = `end_y` - 0.8; train root y = stop.y - 0.785 - `nose_y` | - |
| Coast Guard hovercraft | `hovercraft()` | 11.0 x 22.0 x 7.4 (deck 2.0, cabin roof 4.3, mast 7.3) | ~44k | `deck_z` 2.0, `cabin_roof_z` 4.3, `ramp_hinge` (0, 9.45, 2.0), `ramp_size` (3.0, 1.55), `bow_deck_y` (7.4, 9.6), `side_deck_x` 4.05; skirt bottom at z = 0 (on cushion) | `Hover.skirt` (static, scale Z to sag it off-cushion), `Hover.fan_L/R` (ducts), `Hover.prop_L/R` (hub pivot, spin on local Y), `Hover.rudder_L/R` (3 linked vanes, turn on local Z), `Hover.ramp` (hinge at its base, closed upright; lower forward = local X about -95 deg), `Hover.radar` (spin on Z) |

Look notes: no text, logos or insignia anywhere (taxi roof sign is a plain black box; train has no numbers; hovercraft has only the
diagonal orange + thin blue stripe, painted by a shader on object coords of `Hover.hull`, so do not move hull geometry off its origin).
Windows on taxi and hovercraft are real pockets (flat dark glass + black seal); train windows/doorways are open holes with bars and an interior.

Known limits: taxi glass is opaque (no interior, no driver seat); taxi has no number plates, rain gutters or bonnet shut line, and the
rear bumper ends are flat-capped; train interior is simple (bench blocks, rails, fans) and seen-through windows show sky on the far
side; train end walls are plain (no gangway doors), roof has no AC/conduit detail beyond vents; bogies are blocky (no brake rigging);
cab front band edges are flat panels laid on the nose; track has no rail joints or fishplates; buffer-stop struts are round rods, not
rail section; hovercraft skirt is a single swept bag with seam beads (no loose finger flaps to animate), skirt and spray need FX in
shot; ramp has no deck plating texture; the cabin has no interior.
