# Kits from the Dharmapada short (Konark, 2026-11-15)

Copy into a short's `blender/` folder (they import each other by plain module name) and adapt the constants.

| File | What it gives you |
|---|---|
| `storm.py` | Night storm + dawn in one world. One control empty `Storm Ctl` with keyed props: `flash` (lightning envelope: 1-frame rise, flicker, ~10-frame decay, so the scorer does not read cuts), `dawn` (storm deck -> sunrise HDRI), `rain`, plus any you add (`gold`, `build`) through `drive(owner, path, expr, props=(...))`. `world()` = procedural 4D-noise cloud deck + veiled moon disc + halo, clouds lit round the strike direction. `lights()` = moon / flash / dawn suns. `bolt()` = branching midpoint-displacement bolt curve, emission keyed to `flash`, visible only near its strike, optional point light at its foot (keep it ~4e6 W: 3e7 at 200 m washed the frame white). `rain(cam)` = Geometry Nodes streaks round the camera, left as instances (realizing 24k streaks cost 3.5 s a frame). `finish()` = compositor fog glow + mist haze + slight lens distortion. `eevee()` = AgX Punchy, screen-space ray tracing. |
| `crowd_bake.py` + `crowd_bake_poses.py` | Bake N approved MPFB extras x 3 colour sets x 6 poses (mallet up/down, look up afraid, point, arms up, kneel) into static meshes `C0_<base>_<pose>` plus 20 % decimated copies `C1_...` for distance. ~20 s for 5 men. Feet dropped to z 0. |
| `crowd.py` | GN crowds: a point mesh with attributes base/anim/pfix/phase/rotz/scl -> Instance on Points picking `base*6+pose`; `anim=1` cycles mallet up/down every 7 frames; far instances (> `LOD_M` from the scene camera, Object Info) pick the decimated copies. Layouts: `gather_points` (packed court facing a target), `work_points`, `kneel_points`; Poisson spacing 0.82 m packs 1,200 into ~4,500 m2. Make the camera before calling `make()` so the LOD node finds it. |

Hard-won rules (all cost a re-render):
- Never iterate `collection.all_objects` live while keying `hide_render`: the iterator stops after 2 objects. Use `list(...)`.
- 9:16 frame, 36 mm sensor, AUTO fit: a 30 mm lens sees only ~37 deg across. A two-shot of people 4 m apart needs the camera ~8 m back.
- Shadow-casting point lights are the render cost: 25 torch lights + a 1,200-man crowd = 35 s/frame on an L4; shadows on suns and 1-2 key lights only -> 5.3 s/frame at 1440x2560, EEVEE 16 samples.
- Changing narration timing after keying: shift every action key with one remap (see examples/dharmapada/short.py `retime`), including visibility keys.
- People who sit or kneel: drop the rig by the posed body's lowest vertex (`key_pose(..., ground=True)`).

## Scorer lessons from the Dharmapada finish (17/24 -> 22/24 without re-rendering)
- **Hard cuts:** every lightning strike counted as a cut (the scorer flags frame diffs > 18 / 4x local median at 15 fps).
  `finish.json` `"soften": [strike frames]` (1-2-1 temporal blend over the strike window) + `"dissolves": [cut frames]`
  (8-frame freeze-dissolve) + `"card_crossfade": 10` took 9 cuts to 3. The end card's headline boxes now fade in.
- **Night shots dark** (brightness 0.508 < 0.534) and **richness** low (3.85 < 4.03): split toning and hard lift *lower* the
  palette entropy. Search the grade with the scorer's own definitions (HSV V mean; `art_metrics.one()['palette']`) on one frame
  per second; Dharmapada's pick: night gamma 1.75, gain 1.35, contrast 0.12, sat 1.25, split 0; day gain 1.15, gamma 1.3
  (`"grade_ranges"`). Day gain 1.4 clipped 27 % of day pixels to white.
- **Voice brightness** (0.76-pace narrator 1446 Hz < 1680): presence EQ (+5 dB shelf 2.4 kHz, +2.5 dB bell 3.6 kHz) on the
  voice INSIDE the audio script, then re-measure the per-line rides on the EQ'd voice (K-weighted). Summing stems outside the
  script lost the script's bus processing (LRA 2.0 -> 3.8); a continuous leveller fixed LRA but dropped "% voiced" below band.
- **Motion gate** mean: a locked-off two-shot or close-up scores ~1-2. Slow camera arcs round the subjects (parallax against
  the crowd behind) are the cheapest motion; post-rain overlays at 2K vanish at the gate's 180x320.
