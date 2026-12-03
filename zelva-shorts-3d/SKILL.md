---
name: zelva-shorts-3d
description: Make an 85-105 s vertical true-hero-story short in the "inked flat-colour film" format studied frame by frame from five reference shorts (the Zelva channel) - a calm present-tense narrator plus characters who speak their own short lines, a new composition every 1.6 s reached by a flying one-take camera instead of cuts, peach-orange light against blue-violet shade, black ink lines, yellow Futura captions, a low drone bed - built in OUR own 3D (Blender EEVEE toon shading + Freestyle ink + MPFB cast), because the references themselves are AI-generated video and the user wants no AI-content look. Holds the measured study, the script formula, the camera grammar, the look bible, a Blender look kit and three tested checkers (script, beat plan, finished video). Use this whenever the user says "zelva", "Zelva style", "like Zelva Studio", "hero story short", "he burned alive / impossible medal / youngest soldier type video", asks for a true-story short with characters talking and a narrator, an inked or graphic-novel or flat-colour 3D look, a toon-shaded Blender short, a one-take flying-camera short, or wants a short measured against those references, even if they do not name this skill. Realistic 3D explainers use zackd-3d-shorts; flat 2D-cutout-in-3D shorts use retention-story-short or cartoon-3d-short; long films use film-studio or anime-3d-film.
---

# Zelva-format shorts in our own 3D

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Built 2026-11-27 from five reference shorts, every native frame measured (11,514 frames at 24 fps), five beat logs,
stems and transcripts. Read `references/STUDY.md` once; it grades every claim and lists what is still unknown.

## What you must know before promising anything
- **The references are not 3D.** The maker's own site calls them AI film and lists image and video generators. There is
  no rig or scene to copy. What transfers is what the viewer receives: story formula, pace, beat rate, camera grammar,
  light, palette, line, captions, mix. This skill reproduces those in our own Blender 3D.
- **Honest ceiling.** Our result is inked 3D animation, not a moving illustration. Sets, light and ink are shown to
  work on stills (`references/lookdev/reference_vs_ours.jpg`). The caricature cast is **not** solved, and no full short
  has been built with this skill yet. Say this in the first reply to a new video, in one sentence.
- **Never copy the channel:** no reference story, script line, character design or shot, and the channel is never named
  in a video, title or description. Real stories are free to tell; their telling of them is not ours.

## First reply to a new video: ask, then wait
One AskUserQuestion call, skipping anything the request already answers:
1. **Pipeline:** Katoon Original (Recommended) / Old pipeline. Original = also follow
   `~/.claude/skills/_katoon_original/ORIGINAL.md`; its ink, palette, captions and mascot replace this skill's where they differ.
2. **Build path:** Own 3D in Blender (Recommended) / Own 3D + generated stills as backdrops / Generated film (needs the
   300-credit Flow cap lifted). Details and costs: `references/build_paths.md`.
3. **Voice engine:** ElevenLabs (check credits first, say the cost, no generation before a yes) / VoiceStudio (`engine=omnivoice`).
4. **Blender host:** Google Colab (G4 first, L4 fallback, skill `colab-blender`) / this Mac (the small test room took
   about 7 s per 540x960 frame here, scene build included).
Voice pace and the character voice picks are asked at the cast gate.

## Workflow
`PY=~/.cache/retention-short-venv/bin/python`, `Z=~/.claude/skills/zelva-shorts-3d`, `BL=/Applications/Blender.app/Contents/MacOS/Blender`.

1. **Story.** One real person, one costly act, a second fact that re-weights it. Search YouTube for the candidate first;
   prefer an India story ("Why [surprising true story]"). Primary sources for every number, age, date and award in
   `research/RESEARCH.md`; run the error-hunting fact check before any voice. Pick a story the references have not told.
2. **Script.** Follow `references/script_formula.md`. Write it in the lint format (`N:` narrator, `NAME:` character) and
   run `python3 $Z/scripts/zelva_lint.py script.txt --seconds 92`. Fix every FAIL; answer every warn in a line.
3. **Voices.** Narrator plus one voice per speaking role. Offer the user A/B picks by ear for each role before recording
   (their rule: my picks get overruled). Record, then get word times with ASR on the final files. Everything later
   hangs off those times; re-run after any new take. Levels and bed: `references/sound.md`.
4. **Beat plan.** `beats.json`: one row per composition with `t0 t1 arrive size move who speaker light action words`
   (format in `scripts/zelva_beats.py`). Target a beat every 1.5-1.8 s, two thirds of them reached by camera move, each
   location as one 9-14 s take. Run `python3 $Z/scripts/zelva_beats.py beats.json` until it passes. Grammar and the list
   of arrival moves and cut hiding places: `references/camera_grammar.md`.
5. **Cast gate: stop, show, wait for a yes.** Design a new cast for this story from the rules in
   `references/look_bible.md` (silhouette first, head is the identity, one bright garment per extra). Show one lead in
   two of the cast options from `build_paths.md`, same pose and light, in the final look, plus turnaround, expressions,
   action poses and close hand/prop checks. Ask the voice pace in the same message. No set building before the yes.
6. **Sets.** One built set per location, laid out as camera stations. Materials from `zl.toon_material` /
   `zl.toonify`; `warm_mix` about 0.1 on characters and 0.5-0.65 on floors and walls. Light with `zl.light(scene, recipe)`
   and give each location its own recipe. Crowd every wide shot (house rule) with one bright garment per extra.
7. **Camera.** One curve per take through the stations (`world_kit.camera_path`, `camera_report`), keyed to word times,
   landing 2-6 frames before the word, travelling in 6-12 frames, then drifting. A hidden cut is a push into a
   frame-filling emissive or dark object at the end of one take and a matching field at the start of the next.
8. **Acting.** Pose to pose on the word. On a spoken line the speaker is alone, face to lens, MCU or CU, mouth moving on
   word groups; the camera leaves on the last word. Extras get marks too.
9. **Stills gate before any animation render.** One frame per beat. Look at every one at full size: face readable,
   subject clear of the caption band (centre 80 % of height), ink not crawling over small faces, sun patches present,
   shade blue-violet not grey. Fix now; a wrong still costs seconds, a wrong render costs hours.
10. **Render** 24 fps (the references are 24; it is also a fifth fewer frames than 30), 2K directly, EEVEE,
    `zl.render_setup`. Ink (Freestyle) cost grows with scene density and was only timed on a small room: time one frame
    of the busiest take before choosing Mac or Colab.
11. **Finish.** `finish_short.py` with the caption keys from `examples/finish.zelva.json` (Futura Bold, yellow, 80 %
    height), or `"identity": "katoon"` on the Original pipeline. Read every caption against the script. End card per
    the house rule unless the user chose the references' bare ending.
12. **Measure and gate.** `$PY $Z/scripts/zelva_measure.py final.mp4 --words words.json`, then the house gates:
    `motion_check.py`, `blink_scan.py`, `inside_check.py`, the visual gate with an independent reviewer. Report the
    numbers as returned, with the misses.

## The four tools
| Tool | When | Tested on |
|---|---|---|
| `scripts/zelva_lint.py script.txt [--seconds N]` | before voice | four reference transcripts pass; `examples/script_example.txt` passes |
| `scripts/zelva_beats.py beats.json` | before building | `examples/beats_good.json` passes, `beats_bad.json` (cut-and-hold) fails 6 hard checks |
| `scripts/zelva_measure.py film.mp4 [--words w.json]` | on drafts and the final | references 21/21 (they define the bands); two of our older shorts 10/17 and 11/17 |
| `scripts/zelva_look.py` (import in Blender) + `scripts/lookdev_test.py` | look and light | Blender 5.2.2, stills in `references/lookdev/` |

```bash
$BL -b --python $Z/scripts/lookdev_test.py -- "$PWD/zl_test.png" ms    # needs MPFB enabled; do not pass --factory-startup
```

`zelva_measure.py` bands come from five videos widened by 15 %. A miss is a reason to look at frames, not a verdict.
Its palette check passes ordinary sandstone-and-sky footage too, so it cannot prove the look; flat-fill share, caption
size and the motion checks are the ones that separated our old shorts from the references. Its loudness band is the
references' (-15 to -17 LUFS); our master stays at -14.

## Look kit in three lines
```python
import os, sys; sys.path.insert(0, os.path.expanduser("~/.claude/skills/zelva-shorts-3d/scripts")); import zelva_look as zl
zl.render_setup(scene, 1440, 2560, 100, samples=32, fps=24); zl.light(scene, "golden", azimuth_deg=148); zl.ink(scene, thickness=2.6)
for ob in character_meshes: zl.toonify_object(ob)            # or zl.toon_material("floor", "#B9B4C4", warm_mix=0.62, warm="#FFC896")
```
Kit rules learned on the first real cast (Bhopal, 2026-11-27):
- Characters: `toonify` now defaults to soft-light warmth (`warm_soft=1`, `warm_mix=0.35`). The plain mix runs in linear
  light and turned a navy coat mauve; sets keep `toon_material`'s plain mix (`warm_soft=0`) so floors still go peach.
  Costume props built with `toon_material` need `warm_soft=1.0, warm_mix=0.35` to match the body.
- `zl.no_crease(objs)` on every character mesh: crease lines inside a face read as scribbles. `ink()` puts creases in
  their own lineset that skips the `ZL_no_crease` collection.
- `zl.flat_object(ob, hex)` for brows and lashes: their strip meshes draw border lines across the forehead.
- MPFB hair cards: `toonify_object(hair, base=..., alpha_clip=0.08)`; at the default 0.5 most of the card is clipped and
  the scalp shows through as brown hair.
- Props on MPFB heads: build and bone-parent them in the rest pose BEFORE scaling pose bones, or the scaled head
  swallows them. Pose-bone scaling is the caricature, and `poses.reset` clears it: store it on the rig and re-apply.
- MPFB expression units are faint at 1.0; raise `slider_max` and drive them to about 1.6 for a cartoon read.

**Hidden cuts in lit sets:** a push through a window, cab or desk that read as a flat colour field in the toon pass shows as strobing bars or full-frame texture once sets are lit. Scan the finished frames for frame-difference spikes at every take join and look at them; push into ONE emissive or dark face, or patch the frames in 2D (zoom into the pane, hold the field, dissolve).

**Ghost ink (seen at 2K on the Bhopal short):** Freestyle does not hide character lines behind big set faces, so people behind a long wall quad show their outlines through it. Call `zl.cut_long_faces(scene)` before rendering (cuts set edges over 3 m; it was faster, not slower) and look at the first 2K frames for lines over walls before a farm runs.

Known limits, all seen in the test renders: a low sun through a window lights only what is below the window head at
that distance (raise the sun or move the actor before blaming the shader); hatch `ticks` at `tick_scale` 70 read as
blotches (try 150+ and keep them off faces); MPFB eyes stay realistic; a face with the sun behind it is all shade, so
give speakers a side key. Ink thickness is in pixels at the render size: scale it with resolution.

## Where this skill and the house rules disagree
| References do | House rule | Do |
|---|---|---|
| 85-105 s | cap lifted 2026-11-13, most of ours are 51-58 s | state the planned length in the plan; the formula needs about 75 s minimum |
| 2.6-2.8 words/s | pace asked every short, default 0.76 | ask; the references sit near our default, not near "fast" |
| -15 to -17 LUFS, bed 12-16 LU under | -14 LUFS, bed about 12 LU under | house |
| no end card, no fade | real-reference ending card | house, unless the user picks the bare ending |
| captions 1-4 words, yellow Futura | Original: Baloo, key-word colour; finish tool cards are 1-2 words | follow the pipeline answer |
| auto captions with errors | captions read against the script | house |
| cast drifts between clips | cast approved at a gate, stable | house; this is where our version is better |
| generated video | own 3D, Flow at most 300 credits, no AI look | house, unless the user picks path B for that video |
| 24 fps | some of ours are 30 or 60 | 24 here, one rate for the whole film |

## References
- `references/STUDY.md`: data table, findings ledger with grades, what did not survive, look-test result.
- `references/script_formula.md`, `camera_grammar.md`, `look_bible.md`, `sound.md`, `build_paths.md`.
- `references/shotlogs/{medal,burned,killer,orphans,soldier}.md`: beat-by-beat logs with frame indexes. Read one before
  writing a first beat plan; the medal log is the clearest.
- `references/lookdev/reference_vs_ours.jpg`: reference frame beside our Blender test (study material, never publish).
- Reuse, do not rebuild: `zackd-3d-shorts` (world kit, MPFB cast kit, finish, Colab), `retention-story-short`
  (retention levers, visual gate, motion check), `colab-blender`, `_katoon_original`.
