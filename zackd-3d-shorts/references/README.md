# zackd-3d-shorts: knowledge base

Reverse-engineered on 2026-11-14 from two Blender tutorials on making vertical 3D shorts in the style of a
well-known explainer channel, then re-tested in Blender 5.2.2 LTS.

## Sources

| | Tutorial 1 | Tutorial 2 |
|---|---|---|
| Channel | osasart | Zohraiz Studio |
| Video | QN3BXWGj8kg, 2:35:15 | 8 parts, 5:15:46 in total (ids in `video-analysis/tutorial-2.md`) |
| Blender | 4.3.1 | 4.3.2 |
| Subject | one continuous take, EEVEE | seven shots, one file each, Cycles, then the edit |

## How the study was done

- Each video was downloaded at 1080p with its auto captions. A frame every 5 s went onto timestamped contact
  sheets (207 sheets for tutorial 1, 424 for tutorial 2).
- The 7 h 51 min were split into 20 chapter-aligned segments. One analyst per segment read the captions and every
  sheet in its range, then pulled full-resolution frames and panel crops wherever a setting was on screen. Each
  reports how many frames it opened (roughly 80 to 400 each); none claims to have inspected every frame.
- Two consolidators merged the segments, reopening frames wherever two segments disagreed.
- The lead spot-checked 11 groups of values against frames across both tutorials. All matched. Two looked wrong at
  first and turned out to be earlier states of a setting that was changed again later.
- Captions were used only to find where things happen. No value in this knowledge base rests on a caption alone
  unless it is marked "said".

No tutorial footage or frames are stored in this skill, and the narration is summarised, not transcribed. The
segment files mention the study tools (`grab.py`, contact sheets, a 5 s sheet-label offset); those lived in a
temporary folder and are not part of the skill.

## How claims are graded

| Grade | Meaning |
|---|---|
| **obs** (observed) | read in a video frame; a timestamp is given |
| **said** | the narrator says it; it was not seen on screen |
| **inf** (inferred) | follows from something observed; the source is named |
| **unk** (unknown) | not shown or not readable |
| **mine** | the skill author's own addition or substitute, not from either tutorial |
| **tested** | run in Blender 5.2.2 on this Mac |

Times are video times (`1:42:10`). Scene frame numbers are written `f83` or "frame 83". In tutorial 2, `P3 9:54`
means part 3 at 9:54.

## Map

| Folder | Read it when |
|---|---|
| `video-analysis/tutorial-1.md` | you need what tutorial 1 did, in order, with values, a master timeline by scene frame, and what cannot be recovered |
| `video-analysis/tutorial-2.md` | the same for the eight-part series, plus a per-shot table and a comparison of the frost shader across three shots |
| `video-analysis/segments/` | you need every value from one stretch of video (20 files, 726 KB) |
| `workflows/scene-creation.md` | planning shots, starting a shot file, sourcing assets |
| `workflows/modeling.md` | the small amount of modelling shown: cyclorama, room, basin, arrows, wall, blind |
| `workflows/materials-and-shaders.md` | the spreading-effect shader, masks, wipes, water, fog, the cut |
| `workflows/lighting.md` | light recipes with read values, worlds |
| `workflows/camera-setup.md` | lens, dolly keys, Track To, depth of field, shake |
| `workflows/animation.md` | the hand-key method, NLA clips, holds, movers, vehicles, props, shape keys, arrows and visibility timing |
| `workflows/simulation.md` | cloth towel, smoke |
| `workflows/rendering.md` | both render presets, output, checks, sequence to mp4 |
| `workflows/compositing.md` | Glare and Lens Distortion |
| `workflows/editing.md` | what the tutorials do after Blender |
| `python-automation/blender-python-api.md` | Blender 4.3 to 5.2 API differences, each one run |
| `python-automation/scene-automation.md` | every function in `scripts/`, and a full shot in code |
| `python-automation/rendering-automation.md` | background-mode commands, checks, batch rendering |
| `troubleshooting/common-problems.md` | something looks wrong |

No workflow document exists for sculpting, rigging, UV work, texture painting, geometry nodes, or the Graph
Editor. Neither tutorial shows them.

## What the tutorials cannot give you

Stated once here because it shapes every workflow:

- **Poses.** No bone rotation is ever shown in a panel. Only drag increments were readable.
- **Camera transforms** for tutorial 1 and for three of tutorial 2's seven shots.
- **Sun rotations** everywhere, and most light positions.
- **Interpolation** of keys, except two cases (Vector handles, Bounce).
- **The inside of three BlenderKit materials** the looks depend on (frost pattern, blueprint grid, ground fog).
- **Sound.** Tutorial 1 adds none on screen; tutorial 2 adds library effects and a music clip without settings.

So this knowledge base gives method, timing and settings. Staging, acting and framing are still design work.
