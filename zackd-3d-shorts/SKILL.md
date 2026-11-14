---
name: zackd-3d-shorts
description: Build vertical 3D explainer shorts in Blender the way the "Zack D Films style" tutorials do it - library assets and stock rigged characters assembled into a shot, hand-keyed pose to pose in the Timeline, object-trick effects (travelling frost or burn shader, Boolean cut, cloth drop, smoke, water), glowing instruction arrows with X marks, dolly-only camera moves with shake, a three-node glow, PNG sequence per shot, then an edit. Reverse-engineered from two tutorials (7 h 51 min, Blender 4.3) and re-tested in Blender 5.2 with a script library. Use this whenever the user asks for a Zack D style short, a realistic-3D explainer short, a "how it works" or "what happens if" 3D short, a 60-second animated educational short in Blender, a Blender shot with arrows or X marks, an effect that spreads across a body or object, a towel or cloth drop, a shot-by-shot Blender short, or says "zackd", "zack d", "like Zack D Films", even if they do not name this skill. Also use for any single piece of it - vertical scene setup, camera dolly and shake, lighting recipes, the arrow graphics, Blender 4.3 to 5.2 Python differences, rendering a shot to PNG and mp4. Flat 2D-cartoon-in-3D-world shorts use cartoon-3d-short; long films use film-studio.
---

# Zack D style 3D shorts in Blender

Built 2026-11-14 from two tutorials, studied frame by frame (20 segment breakdowns, two merged references):

| | Tutorial 1 (osasart) | Tutorial 2 (Zohraiz Studio, 8 parts) |
|---|---|---|
| What it makes | one 12 s take: a man restrains an alligator | a 41 s short in seven shots: a man freezes his legs |
| Blender | 4.3.1 | 4.3.2 |
| Engine | EEVEE, 100 samples, motion blur | Cycles on GPU, 256 samples, noise threshold 0.1, denoise |
| Frame rate | 24 fps | 30 fps |
| Structure | one file, one camera, frames 1 to 289 | one .blend per shot, 100 to 200 frames each as built on screen |
| Post | Glare + Lens Distortion in the compositor | none in Blender |

First real short made with it: `~/lingaraj-short` (2026-11-14), a 44 s Lingaraj temple story; its `blender/short.py` is a
complete one-file, one-camera shot with MPFB characters, and the lessons are in `references/troubleshooting/common-problems.md`.

Both teach **assemble and hand-key**: buy-in assets, a stock rigged human, poses keyed every 6 to 12 frames, timing fixed by sliding keys in the Timeline. Neither opens the Graph Editor, builds a rig, or models a character.

**What the tutorials give and what they do not.** Methods, panel values, node graphs and key frame numbers were read on screen and are recorded with timestamps. Poses, camera transforms, sun rotations and most light positions were set by eye and never shown as numbers. Treat those as inputs you design, not values to look up. Never fill such a gap with a "typical" number and present it as the tutorials'.

## Before building

1. Ask where Blender runs, Colab or this Mac (standing rule; see the `colab-blender` skill). EEVEE shots are fine locally: the 96-frame demo rendered at half size in about two minutes here. Cycles shots are the case for Colab.
2. The channel's own rules still apply and outrank the tutorials: script and hook from `retention-story-short`, cast shown for approval before building, the house narrator and sound library. The tutorials' text-to-speech and CapCut steps are recorded for completeness in `references/workflows/editing.md`; do not adopt them over the house pipeline.
3. Pick one pipeline and one frame rate for the whole short. Tutorial 1 renders at 24 and edits at 30, which repeats frames.

## Production sequence

1. **Beat sheet.** One line of narration per shot, a length in seconds, converted to frames. Tutorial 2's shots run 3.3 to 6.7 s; a 60 s short is about ten to fourteen shots. Read `references/workflows/scene-creation.md`.
2. **Shot file.** New file per shot, or Save As of an earlier one when the set repeats. 1080 x 1920, frame rate, frame range, engine: `scene_setup.setup_shot()`.
3. **Set.** Planes with extruded walls, or a cyclorama, plus library assets. Dress only what the camera sees. `references/workflows/modeling.md`.
4. **Cast.** A rigged human and props. The tutorials use Human Generator and Mixamo characters; neither is on this Mac. MPFB is installed and another project here already builds realistic humans with it (`~/piplantri-short/blender/vkit.py`); this skill has not tested that route itself. Delete imported keys on any bone you will pose. `references/workflows/animation.md`.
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

More, with the tutorials' own mistakes and timestamps: `references/troubleshooting/common-problems.md`.

## References

- `references/README.md`: index, how the study was done, how claims are graded.
- `references/video-analysis/tutorial-1.md`, `tutorial-2.md`: merged timestamped breakdowns, technique catalogues, what could not be recovered. `segments/` holds the 20 per-segment files with every value.
- `references/workflows/`: scene-creation, modeling, materials-and-shaders, lighting, camera-setup, animation, simulation, rendering, compositing, editing.
- `references/python-automation/`: blender-python-api (4.3 to 5.2 differences, all run), scene-automation, rendering-automation.
- `references/troubleshooting/common-problems.md`.
- `demo/`: the worked shot (`zd_demo.blend`, stills, contact sheet, preview mp4).
