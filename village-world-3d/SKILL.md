---
name: village-world-3d
description: Render an animated Indian village in Blender 5.2 by Python alone: a toon-shaded 3D world with roads, fields, pond, banyan and leafy trees, driven vehicles (bike, scooty, cycle, car, jeep, Trekker) and the channel cast (Ramu Kaka, Dada, Ramesh, Birju, Kamla, Munni, Chhotu, Golu and villagers) walking, sitting, working and waving. Use for a village scene, vehicles or traffic in a village, a 3D film of Ramu Kaka's village, adding people or trees to it, or changing its shots.
---

# Village world 3D

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts` for vertical shorts, `Long` for long videos and films; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Blender renders headless at about 1 s a frame (1080p on the M5), so every look is checked on real frames.

Blender: `B=/Applications/Blender.app/Contents/MacOS/Blender`. Scripts sit in this skill's `scripts/`. Set `VILLAGE_PROJECT` to the film's own folder; output goes to `$VILLAGE_PROJECT/out/`.

## Make a film

1. **Edit a copy.** Copy `scripts/` to `$VILLAGE_PROJECT/src/` and work there, so the skill stays clean. Done when `src/film.py` exists in the project.
2. **Direct.** Change `make_shots` in `film.py` for shots and `populate` in `villagers.py` for who is where. See the change map below.
3. **Check the cast and trees** when either changed: `$B -b --python src/castcheck.py -- ramu kamla golu`, `$B -b --python src/treecheck.py`. Done when `out/stills/cast.png` and `trees.png` have been looked at.
4. **Check one frame per shot:** `$B -b --python-exit-code 1 --python src/film.py -- --stills 80,215,330 --scale 50`. Done when the log has no `hits`, `too close` or `no field spot` lines, `poles within 1.2 m of a camera: 0`, and every frame has been looked at for a blocked view.
5. **Check the whole timeline:** render `--frames 1 N --step 21 --scale 30 --samples 8 --out sheet`, then tile with `ffmpeg -pattern_type glob -i 'out/sheet/f_*.jpg' -vf "scale=240:-1,tile=8x7:padding=2" -frames:v 1 sheet.png`. ImageMagick `montage` fails here because Ghostscript is absent. Done when no tile has a foreground object filling the frame.
6. **Render:** `$B -b --python-exit-code 1 --python src/film.py -- --save --frames 1 N --out frames`, in the background. Encode: `ffmpeg -framerate 24 -i out/frames/f_%04d.jpg -vf "fade=in:0:18,fade=out:st=<dur-1.2>:d=1.2" -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart out/film.mp4`.
7. **Verify.** Done when ffprobe shows N frames at 1920x1080, `blackdetect` and `freezedetect` report nothing, and a 1-fps contact sheet has been looked at.

The film has no sound; say so when delivering it.

## Change map

| To change | Edit |
|---|---|
| Shots, camera moves, which vehicles appear | `film.py` `make_shots`: each shot is a length, `lanes` as `(start_s, speed, direction)`, and a camera function returning `(location, target, lens, fstop, _)` |
| Who is in the village, what they do | `villagers.py` `populate`: `walker`, `still`, `round` |
| A new person | `people.py` `CAST`: one `spec()` line using the palette from `cartoon/assets/characters/<id>/character.json` |
| A new action | `people.py`: a function returning a pose dict, like `sit` or `hoe`. Hands are in torso space, feet in the figure's root space |
| A new vehicle | `vehicles.py` `make_*`: origin on the road, +X forward, +Y left. Add its `LANE` in `film.py` |
| A new tree | `flora.py`: return `(trunk MB, crown MB)`, register in `KINDS` and `PASSES`, add to `reach` in `film.py` |
| Layout: zones, houses, fields, pond | `world.py`; the road is `CTRL` |

## Hard-won rules

- India keeps left and four-wheelers are right-hand drive, so drivers sit at negative Y. Lane offset uses `N * direction`.
- Colour is vertex colour (`Col`) on a few shared materials. Any mesh built outside `MB` needs that attribute or it renders black.
- The ink line is an inverted-hull Solidify. Its material needs `use_backface_culling_shadow`, or the shell shadows the surface as fine stripes.
- Read the sky gradient from position, never `Geometry > Normal`: Blender flips that normal toward the viewer on the inside of the dome.
- `ShaderNodeMix` colour sockets are inputs 6 and 7, output 2. Name lookup finds the float sockets.
- Wheels use a per-frame spin chosen to creep forward, because true spin at 24 fps strobes or runs backwards.
- Vehicle roots sit at `ROAD_Z`, the painted road top, so tyres meet the surface.
- Colour bands on clothing need rings packed closely, because vertex colour blends between neighbouring rings. See `add_gamchha`.
- Keep long-garment legs (sari, lungi) thin and cloth-coloured so a bent knee stays inside. Seated figures need `seated=True`.
- Vehicles restart at each shot, so they need no continuity between shots. Villagers run on global time.
- Foreground clearing is automatic for plants and props on low camera paths (`clear_camera_paths`) and for villagers (`cast_actors`). Poles are not, so move the shot if one is reported.
