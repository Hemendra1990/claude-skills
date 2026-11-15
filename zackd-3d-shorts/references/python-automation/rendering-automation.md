# Rendering automation

Everything here runs in Blender's background mode. All commands were run on this Mac with Blender 5.2.2 LTS.

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
S=~/.claude/skills/zackd-3d-shorts/scripts
```

## Commands (tested)

| Job | Command |
|---|---|
| Check the library on this Blender | `$BL -b --factory-startup --python $S/selftest.py` |
| Build the worked shot | `$BL -b --factory-startup --python $S/demo_scene.py -- OUT` |
| ... with three full-size stills | add `--stills` |
| ... with a half-size animation and mp4 | add `--anim 50` |
| Check a shot file | `$BL -b shot.blend --python $S/render_setup.py -- preflight` (exit code 1 when there are errors) |
| One still | `$BL -b shot.blend --python $S/render_setup.py -- still 60 /path/check.png [percent]` |
| The whole shot | `$BL -b shot.blend --python $S/render_setup.py -- animation [percent]` |
| Frames to mp4 | `$BL -b --python $S/render_setup.py -- mp4 "FOLDER" OUT.mp4 30` |

Arguments after `--` go to the script. `--factory-startup` gives a clean, reproducible Blender but hides
installed add-ons; leave it off when the shot needs BlenderKit or MPFB.

Blender's own equivalents, without the checks: `$BL -b shot.blend -a` renders the animation to the file's output
path; `-f 60` renders one frame.

## A shot script

Build each shot from a script, so it can be rebuilt after a change:

```python
import os, sys
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import bpy, zd_compat as zc, scene_setup, render_setup as rs

PROJECT = os.path.expanduser("~/my-short")
N = 3
scene = zc.new_file()
scene_setup.setup_shot("T1_EEVEE", frames=150, out_dir=scene_setup.shot_folder(PROJECT, N), fps=30)
# ... set, cast, action, effects, graphics, camera, light, finish ...
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJECT, "blender", "scene %d.blend" % N))
if not rs.report(rs.preflight(scene, expect_fps=30)):
    sys.exit(1)
for f in (20, 75, 140):
    rs.render_still(f, os.path.join(PROJECT, "checks", "scene%d_%03d.png" % (N, f)), scene, percentage=50)
```

Look at the stills. Then:

```bash
$BL -b "$PROJECT/blender/scene 3.blend" --python $S/render_setup.py -- animation
$BL -b --python $S/render_setup.py -- mp4 "$PROJECT/render sequence/scene 3" "$PROJECT/mp4/scene 3.mp4" 30
```

## Order of work that avoids re-rendering

1. Stills at story frames, half size.
2. A half-size animation pass (`animation 50`) and its mp4, to judge motion and timing at real speed.
3. Full size once both look right.

The reason for step 2: both tutorials judged timing from a slow viewport. Tutorial 1's played at 6 to 13 fps
and the artist kept making things too slow.

## Checking outputs

```bash
ls "FOLDER" | wc -l                                             # frame count equals the frame range
ffprobe -v error -select_streams v:0 -show_entries \
  stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt -of csv=p=0 OUT.mp4
```

A contact sheet of a dozen frames is the quickest way to see a whole shot at once. `demo/contact_sheet.jpg`
was made with Pillow from frames 1, 12, 24, 36, 48, 56, 58, 66, 72, 80, 88, 96.

Identical PNG file sizes do not mean identical frames at low compression; compare hashes (`md5 -q *.png`).

## Timings measured here

| Job | Time |
|---|---|
| `selftest.py`, 54 checks with four small renders | about 8 s |
| Demo: build, cloth bake (77 frames), three stills at 1080 x 1920 | 17 s |
| Demo: the above plus 96 frames at 540 x 960 and the mp4 | about 127 s |
| So one EEVEE frame at 540 x 960, 100 samples, motion blur steps 3 | about 1.1 s |

Full-size animation time and any Cycles time were **not measured** on this Mac by the demo.

**First real short (Lingaraj, 2026-11-14), measured:** 1440 x 2560, EEVEE, 13 MPFB characters, about 2,500 set objects, haze
compositor. One frame: scene sync 4-8 s, sampling 13.5 s at 64 samples, compositing 0.5 s. At 32 samples with off-screen
characters hidden: 7.7-16 s a frame while another session's Blender job ran on the same Mac (swap 13 of 14 GB in use).
Peak memory of the build-and-render process: 2.3 GB. Version 2 (photo textures, 8K sky HDRI, motion blur off, Mac to itself): 4.2-6.3 s a frame, 1252 frames in about 62 min; a quarter-size draft was no faster while another Blender job shared the Mac (scene sync, not sampling, dominates). Set `render.use_overwrite = False` and `use_placeholder = True`
so an interrupted render resumes. The tutorials' own figures:
about 4.5 s a frame for EEVEE at full size, about 8 s for Cycles at 256 samples on an 8 GB GPU.

## Colab

For Cycles shots, or when the Mac is busy, the `colab-blender` skill runs the same scripts on a cloud GPU with
the same Blender version and mirrored paths. Standing rule: ask Colab or Mac at the start of every new short.
Notes that matter for these scripts:

- Push the project folder and this skill's `scripts/` folder; the scripts find each other by their own
  location.
- Background Blender does not carry preferences: Cycles needs the GPU enabled in the script or by that skill's
  GPU helper. `setup_shot("T2_CYCLES")` tries the available backends itself.
- An in-memory cloth bake lives in the saved .blend. Bake, save, then push.
- **Lingaraj v3 (2026-11-15) rendered its 1252 frames on a Colab L4**: about 1.6-1.8 s a frame for one EEVEE job at 1440 x 2560, 32 samples.
  Pack the file first (`bpy.ops.file.pack_all()`, 145 images there) so MPFB, texture and tree folders need not be pushed. Render JPEG q95 for the
  pull (2K PNG frames were 5.1 MB each, JPEG q95 0.9 MB, and the pull runs at about 2 MB/s); pull in batches by file prefix with retries, since single calls
  fail with 503s. Split the range into several jobs with `use_overwrite = False` and placeholders: duplicate jobs from a retried `cb.py bg`
  are then harmless. Never put `&` inside `cb.py sh`: it hung the kernel (`colab restart-kernel -s kevit-blender` fixes it).
- Kit for this route (2026-11-15): `world_kit.pack_for_colab(dst)`; `scripts/tools/colab_render.py` (JPEG q95,
  resumable; tested on the Mac, the same settings rendered the Lingaraj frames on the L4):
  `cb.py bg NAME "cd DIR && blender -b short_packed.blend --python colab_render.py -s 1 -e 420 -a -- DIR/frames"`,
  one job per ~400 frames; then `scripts/tools/colab_pull_frames.sh DIR frames LAST` (the batched pull loop that
  ran inline on Lingaraj; the wrapper itself not yet run) and `cb.py down`. The finish reads Mac PNGs first and
  Colab JPEGs second (`finish_short.py` "frames" list), so a few frames re-rendered on the Mac slot straight in.
- The library scripts themselves (`selftest.py`, `render_setup.py`) have still **not been run on Colab**.

## Caches

| Simulation | In the tutorials | For a background render |
|---|---|---|
| Cloth | Bake All Dynamics, in memory | `sim.bake_all(scene)`, then save the file |
| Smoke | never baked; cache left on Replay | `sim.smoke(..., bake=True)` on a saved file; untested end to end |

`preflight` errors on an unbaked cloth cache and warns on a Replay smoke cache.
