# Rendering

Both tutorials render each shot to a **PNG image sequence in its own folder**, then make a video file from the
frames. One bad frame can be re-rendered without redoing the shot (said T1 2:27:31).

## Preset `T1_EEVEE` (tutorial 1, 2:20:05 to 2:28:27, all obs)

| Panel | Setting | Value |
|---|---|---|
| Render | Engine | EEVEE |
| Sampling | Viewport / Render samples | 16 / 100 |
| Sampling | Shadows | on, Rays 1, Steps 6 |
| Raytracing | on | Screen-Trace, resolution 1:2, Denoising and Fast GI on |
| Motion Blur | on | Center on Frame, Shutter 0.50 lowered to 0.20, Steps 1 raised to 3, Max Blur 32 px |
| Film | Filter Size / Transparent | 1.50 px / off |
| Color Management | View Transform / Look | AgX / Base Contrast; Exposure 0, Gamma 1 |
| Performance | Compositor device | GPU |
| Output | Resolution / Frame Rate | 1080 x 1920 / 24 fps |
| Output | Frame range | 1 to 289 |
| Output | Format | PNG, RGBA, 8-bit, Compression 4 %, Overwrite on |
| Speed | | 4.2 to 5.1 s a frame |

Raytracing is off early in the video and on at the end; the moment it was switched is not on screen. The default
motion blur looked too strong, hence the shorter shutter (obs 2:22:06).

## Preset `T2_CYCLES` (tutorial 2, read in every part)

| Panel | Setting | Value |
|---|---|---|
| Render | Engine / Feature Set / Device | Cycles / Supported / GPU Compute |
| Sampling > Render | Noise Threshold | 0.0100 raised to 0.1000 |
| Sampling > Render | Max Samples | 4096 lowered to 256 (512 in shots 2 and 3) |
| Sampling > Render | Denoise | on; switched from OpenImageDenoise to OptiX where the panel was opened |
| Sampling > Viewport | Noise Threshold / Max Samples / Denoise | 0.1000 / 1024 / off |
| Performance | Persistent Data | on |
| Motion Blur, Simplify | | off |
| Film | Pixel Filter / Transparent | Blackman-Harris 1.50 px / off |
| Output | Resolution / Frame Rate | 1080 x 1920 / 30 fps |
| Output | Format | PNG, RGBA, 8-bit, Compression 15 % |
| Speed | | about 8 s a frame (shot 7); frame 1 of shot 1 was at sample 41 of 256 after 16 s |

Light Paths, Volumes and Color Management were never opened in the series (unk). No reason is given for the
sampling choice beyond speed: a high threshold and few samples, with the denoiser cleaning up.

**On this Mac (tested).** `setup_shot("T2_CYCLES", ...)` picks the Metal GPU. OptiX is NVIDIA only; the denoiser
stays OpenImageDenoise here. `cycles.feature_set` no longer exists in Blender 5.2.

## Applying a preset (tested)

```python
scene_setup.setup_shot("T1_EEVEE", frames=96, out_dir=scene_setup.shot_folder(project_root, 1))
```

It sets everything in the tables that the Python API exposes, the frame range, and the PNG output path, and it
unticks Render Region.

## Render Region: the trap in tutorial 2

Ctrl+B draws a render border in the camera pane so the Rendered preview only computes the camera frame, which
keeps the preview fast (obs P1 39:16, P2 4:02, P4 6:36, P5 15:56). That also ticks Output > Format > Render
Region, and **it is never unticked in the series**. Shot 1 was rendered with it on; the files for shots 2, 3, 5
and 6 are saved with it on (obs). A border smaller than the frame leaves the rest black or cropped.

`preflight` reports it as an error. Untick it before any final render.

## Pre-render checks (tested)

```python
problems = rs.preflight(scene, expect_fps=30)
ok = rs.report(problems)
```

| Check | Level | Where it came from |
|---|---|---|
| No active camera | error | |
| Render Region ticked | error | tutorial 2, five shots |
| Frame rate differs from the project's | error | tutorial 1 renders at 24, edits at 30 |
| Output path still the default | error | every new file starts at `/tmp` |
| Cloth cache not baked | error | |
| Resolution or scale not 1080 x 1920 at 100 % | warning | |
| Object hidden in the viewport but set to render | warning | tutorial 1: a hidden plane covered an arrow in the render (2:25:36) |
| Keys run past the last frame | warning | tutorial 1 keyed to frame 313 and rendered to 289 |
| Nothing keyed in the last second | warning | |
| Baked cache flagged outdated | warning | it still plays (tested) |
| Simulation ends before the last frame | warning | |
| Smoke domain on Replay | warning | tutorial 2 never bakes |
| Cycles on CPU | warning | |
| Output is a video format | warning | render frames first |

The planted-fault test raised all of these that were planted; a clean scene reports "clean".

## Look before the long render (mine, from testing)

Render two or three stills at story frames and open them. In building the demo, three defects passed every
numeric check and were only seen in a still: an effect that never appeared, an X standing edge-on to the camera,
and an arrow parked inside the frame.

```python
rs.render_still(60, "/path/check_060.png", scene)                  # full size
rs.render_still(60, "/path/check_060.png", scene, percentage=50)   # faster
```

`render_still` leaves the shot's sequence path untouched.

## Rendering the shot

```python
rs.render_animation(scene)                     # refuses to start while preflight has errors
rs.render_animation(scene, percentage=50)      # preview pass
```

Command line: `blender -b shot.blend --python scripts/render_setup.py -- animation`.

In the tutorials: Render > Render Animation (obs T1 2:29:00, T2 P1 1:08:10, P7 48:18). Renders are shown for
only three of the eight shots.

**Measured here (tested).** The demo shot, EEVEE at 100 samples with motion blur steps 3: 96 frames at
540 x 960 in about 105 s, roughly 1.1 s a frame. Building it, baking the cloth and rendering three full-size
stills took 17 s. Full-size animation time was not measured.

## PNG sequence to mp4

**The tutorial's way (tutorial 2 part 8, 0:15 to 5:40, obs).** A new file in the Video Editing workspace. Add >
Image/Sequence, click the first file, Shift-click the last, Fit Method "Use Original Size". Output: 1080 x 1920,
30 fps (the new file starts at 1920 x 1080 and 24). End frame = the frame count. File Format FFmpeg Video,
container MPEG-4, codec H.264, Output Quality Medium (later Perceptually Lossless), Encoding Speed Good,
Keyframe Interval 18, Audio None. Render Animation: about 0.05 s a frame. Delete the strip and repeat per shot.

Tutorial 1's conversion step is cut out of the video.

**Python (tested).**

```python
rs.sequence_to_mp4_vse(folder, "scene1.mp4", fps=30)     # the Video Sequencer route above
rs.sequence_to_mp4(folder, "scene1.mp4", fps=30)         # ffmpeg command line when installed (mine)
```

Both were run on the same six frames and both gave h264, yuv420p, the right size, rate and frame count. The
ffmpeg route is mine: it needs no Blender scene and writes `yuv420p` with fast-start so the file plays on phones
and in every editor.

Command line: `blender -b --python scripts/render_setup.py -- mp4 FOLDER OUT.mp4 30`.

Check the result: `ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of csv=p=0 OUT.mp4`.

## Version differences (tested in 5.2.2)

| | 4.3 | 5.2.2 |
|---|---|---|
| EEVEE engine id | `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` |
| Video output | `image_settings.file_format = 'FFMPEG'` | set `image_settings.media_type = 'VIDEO'` first |
| Sequencer strips | `sequence_editor.sequences` | `sequence_editor.strips` |
| AgX look | shown as "Base Contrast" | identifier `AgX - Base Contrast` |
| `cycles.feature_set` | exists | removed |

## Common mistakes (obs)

- Viewport samples raised instead of Render samples (T1 2:20:10).
- A typo in the output folder name, kept (T2 shot 4).
- Reused files still writing to the previous shot's folder (T2 P3 23:19).
- Files left unsaved until the last minute of every part. Save before rendering: an in-memory cloth bake exists
  only in the saved file.
- The first converted shot encoded at Medium quality and the rest at Perceptually Lossless (T2 P8).
