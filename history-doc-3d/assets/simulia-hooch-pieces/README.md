# Pieces from the Simulia hooch film (2026-12-09), not wired into `assets/template/`

Why separate: these files are newer versions of template files (`cast/draw.js`, `looks.js`, `poses.js`, `actor.js`, `engine.js`, `film.js`)
tuned for the ink-doodle cast (black-and-white faces, bright clothes) and for a village set. Overwriting the template would change how the
Kanchi-style cast renders, and nobody has compared the two. Copy a piece over when a film needs it, then look at a cast sheet.

| Piece | What it gives | Needs |
|---|---|---|
| `web/src/sets/village.js` | `village_lane`, `home_yard` (closed mud wall, veranda, bicycle, hens), `wayside_shed`, `district_ward`, `forest_track`, `inquiry_room`; register in `film.js` SETS | `world/alive.js` (template has it) |
| `web/src/sets/truck.js` | small goods truck driving from rear 3/4 away from camera, reusable | none |
| `web/src/cast/pouchart.js` | printed liquor pouch prop (Odia label, no brand) | `draw.js` here |
| `web/src/cast/draw.js` | doodle caricature faces (`CAST_STYLE` full/head), inked hands (`cartoonHand`), `retch` mouth, bun/pigtail hair, saree drape, bindi, glasses | replaces template `draw.js` |
| `web/src/cast/looks.js`, `poses.js`, `actor.js` | `hm_*` modern Odisha cast (ma, bapa, jhia, padosi, doctor, attendant); softer brows; actor key tweaks | go with `draw.js` |
| `web/src/engine.js` | `blur(u, lt)` per shot (failing eyesight), ink crowds stay white-tinted. (Also copied into the template: additive.) | none |
| `web/src/shots/lib.js` | `splitShots(item, def, cams)`: one acted scene cut into several camera angles. (Also copied into the template: additive.) | none |
| `web/src/shots/village_common.js` | `reapPose`, `strawfall`, `ripePatch`, rice reaping, pouch carry helpers | `sets/village.js` |
| `web/src/shots_examples/act1..4.js, song.js` | worked staging for a modern-news film: cutaways, phone, lamp, maps with moving lamps, ward bench | read, do not copy blind |
| `tools/pace.py`, `tools/sp.py` | stretch voice (narration x1.12, dialogue x1.06) keeping a raw backup; locked story.json editing for parallel helpers | `ffmpeg`, `story.json` `pace` block |
| `tools/sound/*`, `SOUND_DESIGN.md` | cue sheet (`cues.py` = source of truth), synth music beds, ElevenLabs sound-effect batch generator, `rebuild.sh` (cues -> timeline -> mix -> levels) | `ELEVENLABS_API_KEY` in channel `.env` for `gen_*.py` only |

`timeline.py` already reads `story.json` `pace` (it lives in the skill's `scripts/`).
