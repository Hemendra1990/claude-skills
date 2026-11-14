# Scene creation: planning shots, starting a file, sourcing assets

## 1. Plan the short as shots

**Purpose.** Know each shot's length in frames before opening Blender.

**What the tutorials do.** Neither storyboards. Both copy a reference short beat by beat. Tutorial 2 times each
beat of the reference in seconds and multiplies by 30 (said P6 0:44): 5 s gives 150 frames, later trimmed to 130
and then 100 (obs P6). Tutorial 1 lists what the one take needs: a man, an animal, a cloth, a set, arrows
(said 0:22 to 0:47).

**Shot lengths actually used** (obs, tutorial 2 per-shot table):

| Shot | Frames | Seconds at 30 fps |
|---|---|---|
| 1 biker | 1 to 180 | 6.0 |
| 2 hospital | 1 to 150 | 5.0 |
| 3 reaction | 1 to 150 | 5.0 |
| 4 basin | 50 to 200 | 5.0 |
| 5 second bike shot | 1 to 100 | 3.3 |
| 6 money | 20 to 150, reworked to 340 off camera | 4.4, then 11.3 |
| 7 office | 1 to 200 | 6.7 |

The finished edit is 41 s 21 frames with straight cuts (obs P8 10:01). Tutorial 1 is one 289-frame take at
24 fps, 12.04 s (inf from 289 / 24).

**For a 60 s short (mine).** At 3.3 to 6.7 s a shot, plan ten to fourteen shots. Write one narration line per
shot, give it seconds, convert to frames at the project frame rate, and keep that table as the beat sheet. The
narration decides the lengths: tutorial 1 ended with 17:21 of voice against 12:02 of picture and had to cut a
sentence (obs 2:31:52).

**Common mistakes.** Building a shot before its length is fixed, then retiming everything (tutorial 2 does this
in parts 4 and 6). Rendering at one frame rate and editing at another (tutorial 1).

## 2. Start a shot file

**Purpose.** One clean file per shot, so shots render independently and a change in one cannot break another.

**Steps (tutorial 2, obs in every new-file part).**
1. File > New > General. Select all (A) and delete (X).
2. Output tab: Resolution 1080 x 1920, 100 %. Frame Rate 24 changed to 30. Every new file starts at 24
   (obs P1 5:44, P2, P4, P7, P8 1:43).
3. Split the viewport. Left pane: camera view (Numpad 0), overlays off, Rendered shading. Right pane: Solid, for
   working. The left pane is the judge of every lighting and framing decision.
4. Add a camera and key it on the first frame.
5. Save As `blender/scene N.blend` under the project root. The tutorial saves only at the very end of each part;
   save at once instead (mine).

**Reusing a shot (obs P3, P6).** Open the earlier file and Save As under the new name before changing anything.
The set, lights, materials and render settings come along. Then clear what fights the new staging: delete the
old keys on every bone (select all bones first, or only the selected ones are cleared, obs P3 1:33), delete
camera keys, delete any Camera Shakify constraints, unparent the camera and lights from a mover before turning
it (obs P6 2:52), and point the output folder at the new shot (it still points at the old one, obs P3 23:19).

**Project layout (obs P1 1:07:33, P7 40:02).**

```
<project>/
    blender/            scene 1.blend, scene 2.blend, ...
    Mixamo/             downloaded characters
    <asset folders>/    appended props
    render sequence/
        scene 1/        0001.png ...
        scene 2/
```

File names follow story order, not the order shots were built in.

**Python (tested).**

```python
scene = zc.new_file()
scene_setup.setup_shot("T2_CYCLES", frames=150, out_dir=scene_setup.shot_folder(project_root, 2))
```

`setup_shot` also unticks Render Region, which the series leaves on in most saved files.

**Expected result.** A 9:16 camera frame, the chosen frame rate, a frame range equal to the shot, an output path
ending in the shot's folder.

## 3. Which pipeline

| | Tutorial 1 preset `T1_EEVEE` | Tutorial 2 preset `T2_CYCLES` |
|---|---|---|
| Best for | bright stylised sets, one moving camera, fast turnaround | realistic interiors and exteriors with HDRI light, glass, volumes |
| Render cost seen | about 4.5 s a frame (obs 2:29:00) | about 8 s a frame at 256 samples on an 8 GB GPU (obs P7 48:18) |
| On this Mac (tested) | 96 frames at 540 x 960 in about 105 s | not timed here |

Do not mix their values in one shot.

## 4. Assets

| Need | Tutorial 1 | Tutorial 2 | On this Mac |
|---|---|---|---|
| Rigged human | Human Generator preset, then its "Generate Rigify Rig" (obs 5:30, 35:42) | Mixamo FBX characters; one Character Creator human with a Rigify rig (obs) | MPFB is installed and tested by another project (`~/piplantri-short/blender/vkit.py`). Human Generator and Mixamo files are not here (mine) |
| Animal or prop with a rig and clips | Sketchfab add-on import (obs 1:45 to 3:45) | Sketchfab models appended from the artist's own files (obs P2) | Sketchfab add-on not installed; BlenderKit is |
| Set dressing, materials, HDRIs | BlenderKit (obs) | BlenderKit asset bar, free filter on (obs P3 17:53, P7 1:48) | BlenderKit installed |

**BlenderKit steps (obs).** Search in the viewport asset bar, pick the type (model, material, HDR), click. The
asset lands at the 3D cursor in its own collection, often under an Empty. Then rotate, scale and move by eye.

**Mixamo steps (obs P1 9:43, P7 8:20).** Download FBX Binary, With Skin, 30 fps, no keyframe reduction. File >
Import > FBX with defaults. It arrives rotated 90 degrees on X at scale 0.010. Two characters from different
packs arrive at very different sizes (one needed 0.004).

**Common mistakes (obs).**
- Assets face the wrong way or lie flat; scales differ wildly between sources.
- A new object lands in whichever collection is active (obs P4 15:27, P7 37:32).
- The Sketchfab import failed under EEVEE, so tutorial 1 switches to Cycles just for the import (said 2:44).
- An imported rig's custom bone shape (an icosphere) hid the whole model until Shapes was turned off and bones
  set to Stick (obs 3:46 to 4:06).
- Downloaded characters are glossy or speckled until the Roughness link is cut
  (see `materials-and-shaders.md`).

**Licences (mine).** Check each asset's licence before publishing. One tutorial asset is a rip from a commercial
game carrying a Creative Commons label; a label on a listing does not make a rip safe to use. The channel's rule
against game IP applies.
