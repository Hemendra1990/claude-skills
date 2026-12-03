---
name: zackd-3d-shorts
description: Build vertical 3D explainer shorts in Blender the way the "Zack D Films style" tutorials do it - library assets and stock rigged characters assembled into a shot, hand-keyed pose to pose in the Timeline, object-trick effects (travelling frost or burn shader, Boolean cut, cloth drop, smoke, water), glowing instruction arrows with X marks, dolly-only camera moves with shake, a three-node glow, PNG sequence per shot, then an edit. Reverse-engineered from two tutorials (7 h 51 min, Blender 4.3) and re-tested in Blender 5.2 with a script library. Use this whenever the user asks for a Zack D style short, a realistic-3D explainer short, a "how it works" or "what happens if" 3D short, a 60-second animated educational short in Blender, a Blender shot with arrows or X marks, an effect that spreads across a body or object, a towel or cloth drop, a shot-by-shot Blender short, or says "zackd", "zack d", "like Zack D Films", even if they do not name this skill. Also use for any single piece of it - vertical scene setup, camera dolly and shake, lighting recipes, the arrow graphics, Blender 4.3 to 5.2 Python differences, rendering a shot to PNG and mp4. Flat 2D-cartoon-in-3D-world shorts use cartoon-3d-short; long films use film-studio.
---

# Zack D style 3D shorts in Blender

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Built 2026-11-14 from two tutorials, studied frame by frame (20 segment breakdowns, two merged references):

| | Tutorial 1 (osasart) | Tutorial 2 (Zohraiz Studio, 8 parts) |
|---|---|---|
| What it makes | one 12 s take: a man restrains an alligator | a 41 s short in seven shots: a man freezes his legs |
| Blender | 4.3.1 | 4.3.2 |
| Engine | EEVEE, 100 samples, motion blur | Cycles on GPU, 256 samples, noise threshold 0.1, denoise |
| Frame rate | 24 fps | 30 fps |
| Structure | one file, one camera, frames 1 to 289 | one .blend per shot, 100 to 200 frames each as built on screen |
| Post | Glare + Lens Distortion in the compositor | none in Blender |

First real short made with it: the Lingaraj temple short (2026-11-14/15, 43.7 s, 22/24, motion PASS after three versions).
Its build is kept in `examples/lingaraj/`, its reusable parts are `scripts/world_kit.py` and `scripts/tools/`, and the
order that avoids its three rebuilds is `references/workflows/full-short-playbook.md`.

Both teach **assemble and hand-key**: buy-in assets, a stock rigged human, poses keyed every 6 to 12 frames, timing fixed by sliding keys in the Timeline. Neither opens the Graph Editor, builds a rig, or models a character.

**What the tutorials give and what they do not.** Methods, panel values, node graphs and key frame numbers were read on screen and are recorded with timestamps. Poses, camera transforms, sun rotations and most light positions were set by eye and never shown as numbers. Treat those as inputs you design, not values to look up. Never fill such a gap with a "typical" number and present it as the tutorials'.

## Step 0: Old pipeline or Katoon Original? Ask EVERY video (user rule 2026-11-24)
Before any research or building, the first reply to a new short asks with AskUserQuestion and waits:
**"Pipeline for this video?" -> Katoon Original (Recommended) / Old pipeline.** Bundle it with the house questions (voice engine,
Blender host, voice pace) in the same call. Never assume the answer or reuse the last video's.
- **Katoon Original:** read `~/.claude/skills/_katoon_original/ORIGINAL.md` first and follow it on top of this skill: Mor the 3D
  peacock mascot, own palette and no glowing arrows or X marks (`graphics.py` is old-pipeline only), Baloo captions, format and narrator choice (second question call), mute test and
  `score_short.py --bands katoon`. Where ORIGINAL.md and this file disagree, ORIGINAL.md wins for that video.
- **Old pipeline:** this file exactly as before; ignore ORIGINAL.md.
Why: YouTube's "inauthentic content" rule (July 2025) and our look being measured off other channels (ORIGINAL.md, Why).

## Step 0b: Characters - ask the user how they want them (user rule 2026-11-30)
In the same first question call add **"Cast style for this video?"** -> **MetaHuman real humans (Recommended)** / Stickman rig
cast / Pro-rigged realistic downloads. Never auto-rig downloaded scans for posed leads (they tore at a desk:
memory `realistic-scan-cast-rejected`). Full MetaHuman recipe: `references/workflows/metahuman-cast.md`.
Once the script exists and the roles are known, ask a **character design round before building anyone**: one AskUserQuestion
per lead (max 4 questions per call, leads first, extras grouped), each covering what the user would otherwise send back:
1. **Look / preset:** offer 2-4 MetaHuman presets that fit the role (age, build, skin tone), "Other" = user describes or sends a photo.
2. **Hair + facial hair:** from the installed grooms (38 hairs, beards incl. mutton chops / full / chin curtain, moustaches).
3. **Costume:** what the period needs, with the honest source: built-in (modern T-shirt/shorts only), Fab outfit, or custom fit;
   flag long coats + sitting as the hardest case.
4. **Actions the story needs** (sit+write, two-hand grip, march, carry, reach): these become that character's pose-sheet test.
Then show the **cast pose sheet** (each lead doing their story actions, full-res close-ups of hands/shoulders) and wait for
"approve cast" before any scene uses them. Record each answer in the project's `CAST.md`.

## Before building

0. **Voice engine: ask first (user rule 2026-11-20).** In the same first reply to a new video, ask which voice engine to use: **ElevenLabs** (user's Starter plan, ~36k credits a month: check `python3 ~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py credits` first; library storytellers incl. Hindi; model `eleven_v4` with audio tags `[whispers]` `[laughs]` `[angry]`; key in the cartoon project's `.env`, never in code or chat; pick voices by ear with `cartoon-3d-film/scripts/eleven_audition.py`; record with `film_voice.py` using cast entries `{"engine": "elevenlabs", "voice_id": ...}`; a full 8-minute Hindi script is roughly 8-10k credits a pass) or **VoiceStudio** (local and free, locked clone profiles; every call must send `engine=omnivoice`). Tone guide for both: `stickman-long/references/voice_tones.md`.
1. Ask where Blender runs, Colab or this Mac (standing rule; see the `colab-blender` skill). EEVEE shots are fine locally: the 96-frame demo rendered at half size in about two minutes here. Cycles shots are the case for Colab.
2. The channel's own rules still apply and outrank the tutorials: script and hook from `retention-story-short`, cast shown for approval before building, the house narrator and sound library. The tutorials' text-to-speech and CapCut steps are recorded for completeness in `references/workflows/editing.md`; do not adopt them over the house pipeline. Ask the voice pace every short with the 1999 pace (`--speed 0.76 --gap 0.04`) as the default option; the mix defaults to the Thanjavur levels (-14 LUFS, music ~12 LU under the voice; start from `~/thanjavur-short/audio/thanjavur_audio.py`), user rule 2026-11-20.
3. Pick one pipeline and one frame rate for the whole short. Tutorial 1 renders at 24 and edits at 30, which repeats frames.

## Fast path: a full narrated short (start here)

Read `references/workflows/full-short-playbook.md` first. In short, from day one:
- **Look:** `world_kit.ground` (4 km box + far rectangles, never one giant plane), `photo` materials projected in world
  space, `hdri_world` with a dense-cloud sky, `haze` coloured like the sky's horizon, `render_2k` (32 samples, motion
  blur off, resumable), `tools/grade.py` in the finish (`"natural"` for realistic daylight, Puri; `"lingaraj"` is punchier). Version 1 without these scored 13/24.
- **Camera:** one continuous `camera_path`; run `camera_report`, `clear_camera_path` and `aerial_clip` before any
  render; arcs round speakers, extras walking behind them.
- **Life:** `wave_flag` and `bunting` for wind, `recolour` for extra sets of people (at least six extras per wide shot).
- **Speed:** `hide_offscreen` last; a Colab L4 renders 2.3-3.9x faster per frame than the Mac (`pack_for_colab`,
  `tools/colab_render.py`, `tools/colab_pull_frames.sh`).
- **Before finish:** `tools/blink_scan.py` on the raw frames, `tools/chunk_motion.sh` while rendering; then
  `tools/finish_short.py finish.json` and the house score and motion gates.

## Storm, sea, crowds, famous monuments (Dharmapada short, 2026-11-15)

- **Famous monument:** do not model it procedurally (user: "this doesn't look like Konark sun temple. generate the suntemple
  from Meshy"). Crop a 4-view reference into square views and run Meshy multi-image-to-3D (meshy-7.1 + meshy-7, 4K, PBR,
  Ultra geometry: 35 credits); probe ground/top heights with numpy, scale, decimate to ~40 % for render speed, split the
  crown or any story piece off by height. `examples/dharmapada/konark_set.py` `meshy_temple()`.
- **Sea:** Ocean modifier (JONSWAP swell, generate mode, foam) + a second Ocean in displace mode for wind chop + a GN
  "Shore" modifier that damps waves near the shoreline and sinks the surface under the sand (keyable `Shore X` for storm surge).
  Blender 5.x keys a GN modifier input at `modifiers["Name"].properties.inputs.Socket_N.value`.
- **Night storm, lightning, rain, dawn, 1,200-person crowds:** `scripts/kits/` (README there).
- **Finish:** `tools/finish_short.py` now takes `grade_ranges` (per-frame grade overrides, e.g. a gamma lift on night shots),
  `labels` (timed on-screen tags such as "ODIA LEGEND") and `card_caption_y` (captions below the end-card headlines).
- **Three Colab L4s in parallel** (`CB_SESSION=kevit-blender2/3`): push the packed blend to each, check `md5sum` on the VM,
  render disjoint frame ranges; kill stray renders with `pkill -9 -f '[b]lender -b'` (a plain pattern kills the shell itself).

## No-cast, multi-set short (U-2 / UFO short, 2026-11-16) - `examples/u2_ufo/`

- **Shared timeline, one file per set:** `timing.py` derives every shot's frame range from the narration (`lines.json` +
  `words.json`, cuts 2 frames before the cue word, exact word match). Each set file (`sky`, `desert`, `office`, `drivein`)
  keys only its own shots and stores `scene["render_ranges"]`; all render into ONE `frames/####.jpg` folder, which
  `finish_short.py` reads as one film. Sets can then be built in parallel by agents (planes, office, drive-in took
  60-80 min each and were good on first delivery) while you build the rest.
- **No characters:** the user asked that no character stay on screen over 1 s. Tell it with environments, vehicles and
  in-world props (a drawer, letters dropping, a stamp slamming in from out of frame, a radio dial), never a floating prop.
- **Physical sunset sky:** `ShaderNodeTexSky` `MULTIPLE_SCATTERING` with `altitude` keyed per shot (6 km vs 18 km reads
  as two altitudes) and `sun_elevation` keyed for a sun setting on one plane. `sun_rotation` 270 deg = sun toward -X.
  Add an emissive cirrus sheet (gold toward the sun, pink overhead) for a rich sky; grey "sunset" HDRIs read overcast.
- **Low sun + mountains:** a 5-7 deg sun behind a 1 km range 8 km away puts the whole set in shadow (flat, dull look).
  Lower the range toward the sun or raise the sun.
- **Render-cost audit before packing:** count shadow-casting lamps (BlenderKit buildings brought 208) and object copies.
  `desert_fast.py` turns thousands of scattered copies into one GN instancer per prototype and turns off small-lamp
  shadows: desert frame 30 s -> 2.5 s on an L4.
- **Colab:** launch jobs with one `cb.py sh "(setsid nohup blender ... -s A -e B -a ... &)"` (cb.py bg's retries restarted
  the kernel and a VM vanished with ~870 unpulled frames); pull continuously (`pull_loop.py`, 100-frame groups); keep the
  Mac awake with `caffeinate` (it slept for hours overnight); if a push's unpack hangs, the parts are already in
  /content/_xfer: `cat push_N.* | tar -xzf - -C DIR` and check md5. Never `pkill -f` a plain pattern that appears in the
  launching command (use `'[d]esert_packed'`).

## Realistic monument in daylight, sources on the end card (Puri short, 2026-11-17) - `examples/puri_jagannath/`

- **Look natural, not golden.** User: "it looks very warm. And also trees are looking white". Sun about (1.0, 0.94, 0.86)
  at 28-48 deg with sky fill about 0.55, AgX "Medium High Contrast" (not Punchy), finish `"grade": "natural"`
  (`tools/grade.py` NATURAL: sat 1.25, sharp 0.4, no split tone, no post_sat). Keep stone, ground and street textures
  desaturated (`wk.photo(..., sat=0.5-0.75)`). The scorer's saturation check will usually MISS on this look (its
  references are cartoons): report it, do not push colour back up.
- **Trees and palms.** Never Decimate a whole tree: the alpha leaf cards shred into pale bare twigs. Use
  `wk.leaf_lod(tree, bark_ratio, keep, grow)` (bark decimated, whole leaf clusters thinned and grown) and
  `wk.leaf_tint(leaf_mat)`; `wk.crisp_foliage(palm_mat)` hard-clips alpha and removes translucency (fronds glowed
  white against the sky). With foliage against the sky use `wk.haze(..., mist_erode=5)`: raw mist on alpha-hashed
  leaves averages with the sky depth and every frond gets a white rim. Look at foliage at full size from the highest
  aerial, not at preview size.
- **Sources, religious topics.** Every line graded in `research/RESEARCH.md`; the film carries no citation text (user:
  "not inside the video. At the end I show sources. With animation and sfx for the cards"). End card =
  `finish_short.py` `"endcard": {"style": "proof", ...}`: dimmed last frame, TRUE STORY pill, tilted polaroid of a
  freely licensed real photo (pop + shimmer), then 2-3 exact-quote cards sliding in (whoosh + paper slap each),
  starting after the narrated tag ends (under the voice the per-word duck buries the SFX). Line-by-line sources with
  URLs go in YOUTUBE.md.
- **Kits from this short:** Meshy temple with a removable plaster shell, Neelachakra and waving flags (`temple_kit.py`),
  a 9-coat plaster wall section that soaks and falls away (`macro_set.py`), a surf sea with swash and wet sand
  (`sea_kit.py`), 4,700 GN-instanced town houses (`town_kit.py` + `fast.py`), Odia dhoti-kurta men and their crowd
  bake (`kurta/`).
- **Render on a 16 GB Mac:** one Blender process over all ranges once trees are dense (three in parallel hit 20 GB swap
  with the CPU idle); after killing a render, move the <20 KB placeholder JPEGs aside before resuming.

## Multi-set historical short with Colab L4 (Chennai Ice House short, 2026-11-22) - `~/icehouse-short/`

- **Exact surface-height `floor_z(x, y)` everywhere:** On tiered podiums, steps, beach slopes or cambered ship decks (`tus_deck_z(y)`), never pass `floor=0.0` or flat `z=0`. Compute one shared `floor_z(x, y)` helper and pass `z_fn=floor_z` to every `CrowdPlacer` walker/worker and every `Actor` so zero ankles sink into steps or decks.
- **Scaffold & camera-bay sightlines:** Baked crowd meshes put feet at `z=0`, so set raised-platform `z` to the exact plank top (e.g. `2.85`, `5.25`). Place scaffold planks and masons on open frontal bays facing the shot's camera — never on the outer limb of a circular building where adjacent poles squeeze into a narrow ~1-2 deg slit.
- **Caption-band clearance (`beat_frames` check):** On wide plazas or cutaways, leave a clear central aisle in the bottom-third caption band (`y ≈ 0.72-0.79` screen space) so 1-2 word captions (`"was built"`, `"packed"`) never sit over walker heads. Verify with captions burned in (`beat_frames.py` on `_phone.mp4`), not only caption-free stills.
- **End-card timing (`finish.json`):** Keep `endcard.card_at` tight (e.g. `[4, 14, 24]` frames on a ~2.6 s hold) so all stacked proof cards finish sliding in before the last beat frames (`v28`/`v29`).
- **Targeted motion-gate fixes:** Because `motion_check.py` scores p90 residual flow (`|flow - median_flow|`) per second, tightening a mid-shot camera glide or cutting crowd walkers in 1-2 sets can drop mean motion below `5.0` (e.g. `4.99`). Restore foreground/column 3D parallax and brisk in-world action (`stride=4-7`, fan/punkah/sawdust cycles) and re-render only those 1-3 shot ranges (e.g. 364 frames) instead of the whole short.
- **Colab L4 fast patch workflow (`cb.py`):** Pack only the changed `.blend` files (`pack_for_colab.py`, verifying `unpacked=0`) into a clean folder (`packed/` or `packed_r6b/`), verify `"gl": "NVIDIA L4/PCIe/SSE2"`, wait for `cb.py push` to finish unpacking BEFORE starting `cb.py job`, pull with `cb.py pull DIR --all` and verify local JPEG count/size, then immediately run `cb.py down` + `colab sessions` (`No active sessions found on server.`). On macOS CLI, invoke `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup` (plain `blender` is not in default PATH, and `--factory-startup` skips slow add-on loads; keep strictly 1 Blender process at a time on 16 GB RAM).

## Production sequence

1. **Beat sheet.** One line of narration per shot, a length in seconds, converted to frames. Tutorial 2's shots run 3.3 to 6.7 s; a 60 s short is about ten to fourteen shots. Read `references/workflows/scene-creation.md`.
2. **Shot file.** New file per shot, or Save As of an earlier one when the set repeats. 1080 x 1920, frame rate, frame range, engine: `scene_setup.setup_shot()`.
3. **Set.** Planes with extruded walls, or a cyclorama, plus library assets. Dress only what the camera sees. `references/workflows/modeling.md`.
4. **Cast.** A rigged human and props. The tutorials use Human Generator and Mixamo characters; neither is on this Mac. MPFB is installed; the Lingaraj cast (9 realistic MPFB people in fitted period costume, `examples/lingaraj/blender/vkit.py` + `chars.py`, sheets from `sheet1-3.py`) is the proven route here: the user's verdict was "cast look fantastic" after five named fixes. Delete imported keys on any bone you will pose. `references/workflows/animation.md`.
5. **Block the action.** Key the start pose, then poses every 6 to 12 frames; copy keys to make holds; move whole characters with a parent empty; attach props with Child Of.
6. **Effects.** Travelling surface effect, cut, cloth, smoke, water, fog. `references/workflows/materials-and-shaders.md`, `references/workflows/simulation.md`.
7. **Graphics.** Arrows and X marks as extruded meshes on location and visibility keys: `graphics.py`.
8. **Camera.** One lens for the shot, moves are dollies, optional shake. `references/workflows/camera-setup.md`.
9. **Light.** Add lights while watching a rendered camera pane. `references/workflows/lighting.md`.
10. **Finish and check.** Compositor glow if wanted, then `render_setup.preflight()`. Render stills at two or three story frames and look at them before any animation render.
11. **Render** a PNG sequence into the shot's own folder, then make the mp4. `references/workflows/rendering.md`.
12. **Edit.** `references/workflows/editing.md`.

## Script library

Tested in Blender 5.2.2 LTS; a 4.x path is kept where the API differs. Start any shot script with:

```python
import os, sys
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import zd_compat as zc, scene_setup, animation_helpers as ah, create_camera as cc
import lighting_setup as ls, material_setup as ms, graphics as gx, simulation as sim
import compositing as comp, render_setup as rs
```

| File | Use it for |
|---|---|
| `scene_setup.py` | `setup_shot("T1_EEVEE" or "T2_CYCLES", frames, out_dir)`: format, engine, sampling, PNG output |
| `create_camera.py` | `add_camera`, `dolly_keys`, `track_to`, `focus_on`, `add_shake` (a substitute, see below) |
| `lighting_setup.py` | `recipe_flat_bright`, `recipe_outdoor_warm`, `recipe_interior`, single lights, flat or HDRI world |
| `animation_helpers.py` | keys, holds, `shift_keys`, `delete_keys`, `set_handles`, `visibility_keys`, `child_of_bone`, `spin_wheel`, `key_shape` |
| `material_setup.py` | `paint_vertex_mask`, `layered_effect_material` (the spreading effect), water, rough wall, fog, `unlink_roughness` |
| `graphics.py` | `make_arrow`, `add_x_mark`, `slide`, `bob`, `show_only` |
| `simulation.py` | `cloth_towel`, `add_collider`, `bake_all`, `finish_cloth`, `smoke` |
| `compositing.py` | `glow_and_lens` |
| `render_setup.py` | `preflight`, `render_still`, `render_animation`, `sequence_to_mp4` (also a command line) |
| `demo_scene.py` | a complete worked shot; read it as the template |
| `selftest.py` | 54 checks of the library, about 8 s; run it first on any new Blender version |
| `world_kit.py` | the Lingaraj world kit: `photo`, `hdri_world`, `ground`, `haze`, `render_2k`, `stripe_material`, `bunting`, `wave_flag`, `recolour`, `camera_path`, `camera_report`, `clear_camera_path`, `aerial_clip`, `hide_offscreen`, `pack_for_colab`, `leaf_lod`, `leaf_tint`, `crisp_foliage` (Puri foliage) |
| `kit_selftest.py` | 12 checks of `world_kit` with its own tiny texture and sky, about 3 s |
| `tools/inside_check.py` (in Blender) | interpenetration gate on evaluated meshes: intersect / inside / float / sink table + JSON, exit 1 on any; `tools/inside_check_selftest.py` (PASS, `--bench` 0.6 s/frame for 10 characters + 2M tris) |
| `tools/` (system Python) | `ph_fetch.py` (CC0 textures + sky), `grade.py`, `blink_scan.py`, `chunk_motion.sh`, `finish_short.py` + `finish.example.json`, `colab_render.py` (in Blender), `colab_pull_frames.sh` |

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
S=~/.claude/skills/zackd-3d-shorts/scripts
$BL -b --factory-startup --python $S/selftest.py                  # library still works on this Blender?
$BL -b --factory-startup --python $S/demo_scene.py -- OUT --stills
$BL -b shot.blend --python $S/render_setup.py -- preflight
$BL -b shot.blend --python $S/render_setup.py -- animation
$BL -b --python $S/render_setup.py -- mp4 "OUT/render sequence/scene 1" OUT/scene1.mp4 30
```

Full function reference: `references/python-automation/scene-automation.md`.

## Substitutes for what is not installed here

Each is my own stand-in, labelled as such in the scripts. Do not describe them as the tutorials' method.

| Tutorial used | Here | Stand-in |
|---|---|---|
| Camera Shakify extension (recorded camera motion) | not installed | `cc.add_shake()`: Noise modifiers on the camera curves. Its numbers do not map to Shakify's. Or install the extension from Preferences > Get Extensions |
| Human Generator add-on; Mixamo character files | add-on not installed; no Mixamo files here | MPFB humans (see `~/piplantri-short/blender/vkit.py`; not tested by this skill) |
| BlenderKit material groups whose insides were never opened (frost pattern, blueprint grid, ground fog) | BlenderKit is installed | `ms` frost and black shaders, the demo's grid material, `ms.fog_box` |
| OptiX denoiser | Metal GPU | OpenImageDenoise |

## Quality checks before calling a shot done

- `preflight` is clean, or every warning is understood. It catches Render Region left on, objects hidden in the viewport that still render, keys past the last frame, unbaked or stale caches.
- Stills at story frames have been looked at, not only rendered. A wipe that does not show, an X standing edge-on, an arrow parked inside the frame: each of these passed every numeric check in testing and was only caught by looking.
- Anything that spreads, drops or switches does so on the frame the beat sheet says.
- The mp4 has the planned frame count and frame rate (`ffprobe`).
- `world_kit.camera_report` shows no sky runs or whips you did not intend (it reads the camera curves in about a second).
- `tools/blink_scan.py FRAMES` finds no alternating brightness runs (the user saw a ground flicker the gates missed).
- `tools/inside_check.py` passes (exit 0): nothing moving is through, inside, sunk into or floating above anything (user rule 2026-11-23). `Blender -b shot.blend --factory-startup --python tools/inside_check.py -- --frames 1-300 --step 6 [--movers "CH_*,PROP_*"] [--report r.json]`; mark intended contact with custom prop `allow_touch`, jumps/flight with `allow_float`.
- House gates: the motion and score checks in the channel's short skills still apply to the finished video.

## Most likely problems

| Symptom | Cause | Fix |
|---|---|---|
| Spreading effect never appears | driver empty's local X does not point along the direction of travel | rotate the empty 90 degrees; the gradient runs along its local X |
| Towel slides off | default collider friction and collision distance | collider friction 80, object distance 0.001 m, self collision on |
| Half the frame is black or cropped | Render Region ticked | untick it; `preflight` reports it |
| An object pops on for one faint frame after it is hidden | motion blur samples straddle the hide frame | hide one frame later, or accept the one-frame fade |
| Script fails with `'Action' object has no attribute 'fcurves'` | Blender 5 layered actions | use `zc.fcurves(obj)` |
| Hand poses snap back | imported clip still has keys on those bones | `ah.delete_keys(armature, "bone name")` |
| The picture blinks on a phone (ground light and dark on alternate frames) | one huge ground plane or n-gon | `world_kit.ground`; check with `tools/blink_scan.py` |
| Thin ground layers pop in during a high aerial | near clip 0.05 m from 150 m up | `world_kit.aerial_clip(scene, last_high_frame)` |
| Half a second of empty sky in a camera swing | look-at curve passes the zenith | `world_kit.camera_report`; turn along the horizon, at most about 90 degrees between keys |
| Roofs or walls "blink" (user: "light is blinking on the buildings") though blink_scan finds 0 | coplanar faces z-fighting at distance (Puri: a full cornice slab whose top sat in the roof plane; stair rooms/parapets starting exactly at the roof) | no face may share a plane with another: rings instead of slabs, sink add-ons 0.1-0.3 m into the body; check `tools/flicker_map.py FRAMES a b map.jpg` on a slow stretch |
| Dark or pale seam at the horizon | geometry beyond the mist depth is treated as sky by `haze` (no haze), and the sky image's below-horizon band peeks under the far edge | fade far sea/land/beach to the horizon colour by Camera Data view distance; paint world directions with z < 0 the horizon colour |
| Trees look white or bare from the air | Decimate shredded the alpha leaf cards, leaving pale twigs | `wk.leaf_lod` (whole leaf clusters, fewer and larger) + `wk.leaf_tint`; never Decimate leaves |
| White outline round every leaf, frond or branch against the sky | `haze` reads the mist of alpha-hashed foliage, which averages the leaf with the far sky | `wk.haze(..., mist_erode=5)` (min-filtered mist; 1 px was not enough) |
| Palm fronds glow pale against the sky | soft alpha fringe plus back-lit translucency in the asset's node group | `wk.crisp_foliage(mat)` |
| Whole film reads orange / over-saturated (user: "it looks very warm") | golden low sun x AgX Punchy x grade saturation x post saturation x warm split tone, stacked to please the scorer | neutral sun 28-48 deg, AgX Medium High Contrast, `"grade": "natural"`; accept the scorer's saturation MISS |
| Card SFX inaudible on the end card | the mix ducks everything under each narrated word | start the cards after the narrated tag; raise the slaps about 3 dB |
| Parallel renders crawl, CPU idle | swap thrash from several copies of a heavy scene | one process over all ranges; check `vm.swapusage` |
| A resumed render keeps a few tiny frames | a killed render leaves placeholder files and `use_overwrite` is off | move files under 20 KB aside before resuming |
| A river/lake reads as dark sand; floating boats sit on sand (Bali Jatra, 2026-11-18) | `world_kit.ground` is a 3 km box with its top at z 0 that covers any water placed below 0 | put the water surface just above the ground (z +0.02) and float things on it, or cut the ground |
| Alternate frames jump ~10 levels in brightness; a river's moon reflection blinks on and off (blink_scan run in an aerial descent) | water 2 cm above the ground box + camera near clip 0.02 m: depth precision z-fight from 100 m up, not lights and not ray tracing (both tested) | key the camera near clip per shot (0.5 m on aerials, 0.02 only for centimetre close-ups); `world_kit.aerial_clip` does this |
| Setting `rotation_euler` on an imported GLB does nothing (Bali Jatra gate boita) | glTF import sets `rotation_mode = "QUATERNION"` | set `ob.rotation_mode = "XYZ"` before `rotation_euler`, or write `rotation_quaternion` |
| GN-instanced prototypes come out as giant flat polygons | `bpy.ops.object.join()` keeps the first part's transform (e.g. a 0.05-scaled pole); instancing uses raw mesh coords | `transform_apply(location=True, rotation=True, scale=True)` right after every join that makes a prototype |
| Actors or extras sink into podium steps / curved ship decks | Hard-coded `z=0.0` instead of real top height | Write one shared `floor_z(x, y)` / `deck_z(y)` helper and pass `z_fn=floor_z` to all walkers, workers and `Actor`s |
| Solid stick water jets or clipping horse harness traces | Solid cylinders for streams; traces routed too low or bridle unaligned to muzzle bone | Use fanned multi-droplet streams + splash rings; route traces high along flank (`z >= 1.10`) behind rump to whippletree and align bridle rings to muzzle coords |
| `cb.py job` fails with `No such file or directory` right after `push` | Job launched before `cb.py push` finished unpacking the multi-part archive | Always wait for `cb.py push` to exit 0 and print `pushed in ...` before starting `cb.py job` |

More, with the tutorials' own mistakes and timestamps: `references/troubleshooting/common-problems.md`.

## References

- `references/README.md`: index, how the study was done, how claims are graded.
- `references/video-analysis/tutorial-1.md`, `tutorial-2.md`: merged timestamped breakdowns, technique catalogues, what could not be recovered. `segments/` holds the 20 per-segment files with every value.
- `references/workflows/`: scene-creation, modeling, materials-and-shaders, lighting, camera-setup, animation, simulation, rendering, compositing, editing.
- `references/python-automation/`: blender-python-api (4.3 to 5.2 differences, all run), scene-automation, rendering-automation.
- `references/troubleshooting/common-problems.md`.
- `references/workflows/full-short-playbook.md`: the order for a full short and where the Lingaraj time went.
- `examples/lingaraj/`: the delivered build (set, cast, camera, audio, finish), with the commands in order.
- `examples/puri_jagannath/`: realistic temple, town, surf sea, dhoti-kurta crowd, natural daylight, proof end card; README lists the user's fixes in order.
- `demo/`: the worked shot (`zd_demo.blend`, stills, contact sheet, preview mp4).
