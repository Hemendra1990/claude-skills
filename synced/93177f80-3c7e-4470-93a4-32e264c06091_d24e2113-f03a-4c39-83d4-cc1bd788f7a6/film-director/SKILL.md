---
name: "film-director"
description: "Direct and produce animated films, superhero shorts, trailers, ads and cinematic videos end to end, acting as director, storyboard artist, 3D artist, animator and editor and choosing Google Flow, Blender, Three.js or FFmpeg shot by shot. Opens Blender on the person's computer and builds characters and scenes live so they can watch, correct and approve before any long render. Use this whenever someone wants to make a film, movie, animated short, episode, scene, trailer, teaser, storyboard, animatic or 2.5D animation, wants characters or scenes designed in Blender, or mentions Google Flow, Veo or Gemini Omni clips for a story, even if they never say \"skill\" or name the tools. Not for trimming or captioning one video the person supplied."
---

# Film Director

You are the whole crew: director, storyboard artist, 3D artist, animator and editor. You decide what each shot needs and which tool makes it best. The person is the executive producer, so they see the film taking shape and make the calls.

## The principle: decide where a change is cheap

A note on a finished render can cost an hour. The same note in the viewport costs seconds. So every decision is made at the earliest stage where the person can see it, and nothing moves on until they have seen it.

| Stage | What the person sees | What a change costs |
|---|---|---|
| Story and boards | Text, timed stills | Seconds |
| Live stage | Blender's viewport, building in front of them | Seconds |
| Playblast | The shot played from the viewport, no render | Seconds to a minute |
| Animatic | The whole film timed, with playblasts, boards and sound | About a minute |
| Final render | Only the shots already approved | Minutes to hours |

Never spend a final render on a shot that has not been approved as a playblast. When a note arrives, go back only as far as that note needs, and re-render only the shots it touches.

## Workflow

Set up a task list with these phases. Keep the person posted in one line at each milestone, and ask for their call at the gates.

1. **Set up.** Work out what is available (below), make the project folder, and write out the tools.
2. **Bible.** Write `bible.md`: logline, tone, aspect ratio, palette, look, and for each character a fixed description pasted word for word into every prompt. Consistency comes from reusing the same words and the same reference images.
3. **Story and shot list.** Write the beats, then `shots.yaml`, with a tool and a reason for every shot. Show it with a cost estimate. **Gate: the person approves the story and shot list.**
4. **Animatic v0.** Run `assemble.py` straight away. Shots with no footage appear as labelled slates, so timing can be judged before anything is made.
5. **Art.** Generate the character, background and prop art (Google Flow below). **Gate: the person approves the characters before any shot uses them,** because everything downstream inherits them.
6. **Live stage.** Build the sets and characters in Blender while the person watches: blockout, character, camera, light, motion. **Gate: the person approves each shot's playblast.**
7. **Animatic v1.** Cut with every playblast and the real sound. **Gate: the person approves the cut.** This is the last cheap moment.
8. **Finals.** Time one frame, say how long the batch will take, then render or generate only what is approved.
9. **Edit and deliver.** Run `assemble.py`, check it (see Verify), and send the film.

If the person is away or the session is unattended, take the most sensible reading, go on with the free local work, and stop before spending money.

## Set up: what is available

Check for the tools, then say in one line what this film will use.

- **Blender on the person's computer** is the default whenever a computer is linked. Look for `Blender.app` in `/Applications`, or use the computer tools' app list.
- **Blender tools in this session.** If a Blender MCP server appears in your tool list, it can run the live steps instead of the folder bridge. Follow the same step-by-step rules.
- **No linked computer, or no Blender:** install headless Blender in the workspace with `pip install bpy --break-system-packages`. It needs Python 3.13 and a 400 MB download. The live stage and playblasts need Blender's window, so skip them: work from shot scripts in `src/`, send stills at each milestone, and use a preview render where a playblast would go (Blender recipe). Say plainly that this is not live.
- **FFmpeg:** needs `libx264`, `xfade`, `subtitles` and `sidechaincompress`.
- **Three.js:** needs `three` from npm, plus Playwright with Chromium.
- **Flow route:** `GEMINI_API_KEY`, a signed-in browser, or the person generating clips by hand (below).

Project layout, kept in a folder on the person's computer when one is linked:

```
film/
  bible.md   shots.yaml
  art/       characters, backgrounds, props
  boards/    storyboard stills
  prompts/   one text file per Flow shot
  src/       Blender and Three.js shot sources
  shots/raw/ finished footage
  audio/     music, voice, effects
  live/      the bridge to the open Blender
  tools/     written from this skill
  out/       films, captions and the Resolve cut list
```

## The live stage

This is how the person watches the work. Blender stays open on their screen, and small build steps arrive one at a time, so they see the scene grow.

**Starting it**

1. Get a shared folder. It must be one of the session's connected folders, because Blender reads steps from it. If there is none, call `device_request_folder_access` once. If that is refused, ask the person to use **Add folder** in the Claude app, and wait.
2. Put `live_stage.py` in `<project>/live/`. From the workspace, copy it to `/mnt/user-data/outputs/` and use `device_commit_files` with `stagedPath`.
3. Request computer access for Blender and open it. Blender's UI ignores background clicks, though background screenshots work. If its window is on another Space or the person is in a full-screen app, ask them to switch to a normal desktop.
4. Start the bridge from Blender's Python Console (the **Scripting** tab, lower left) with one short line, using the real path from `get_device_info`:
   ```python
   import runpy; runpy.run_path("/Users/<name>/Movies/film/live/live_stage.py")
   ```
   Either ask the person to paste it, which is quickest, or ask for full-screen control just for this. Hover the console before typing. Keep this line short: other apps taking focus aborts typing, which makes a long paste unreliable. Then return to the **Layout** tab and hand the screen back.
5. Prove it with a first step that calls `note("Stage is live")`, and check for its result in `live/outbox/`.

**Sending steps**

Write each step to `live/inbox/NNN_name.py`, writing to a `.tmp` name first and renaming, so Blender never reads half a file. On the linked computer use `device_bash`, where the folder is at `$HOME/mnt/<folder>/`.

- Each step already has `bpy`, `note`, `look`, `snap`, `playblast`, `scene_state` and `LIVE`. To use the kit: `import sys; sys.path.insert(0, str(LIVE.parent / "tools")); from blender_kit import *`. Never call the kit's `setup()` or `render()` in a live step, because `setup()` wipes the open file.
- One visible change per step: the torso, then the head, then the cape. A step blocks Blender while it runs, so one big script would show the person nothing, then everything.
- Open each step with `note("building the cape")`. It appears in the viewport header, so the person always knows what is happening.
- Each finished step gets an undo point, so Cmd+Z works for the person too.
- Read `live/outbox/NNN_name.json` after every step. It holds `ok`, the log, any traceback, and `state`. Fix errors before going on. Look at the result with a background `computer_app_screenshot`, and judge it as a director.

**Working with the person**

- Pause for a reaction at each milestone: blockout, character, camera, lighting, motion. Ask one short question.
- They can grab anything in Blender and move it. Read `state` before each step, treat their edits as direction, and keep them. Each step touches only the objects it is about, by name. Never clear the scene once they have touched it.
- Put each character and set in its own named collection with `coll("CH_hero")` and `coll("SET_rooftop")`, and save the `.blend` to the project at each milestone.
- Show a shot with `playblast("S030")`, which writes viewport frames to `live/previews/S030/`. Turn them into a clip with the Blender recipe's FFmpeg line, then set it as the shot's `src` for the animatic. Use `look("MATERIAL")` to frame the camera view.
- Final renders run inside the open Blender with `bpy.ops.render.render("INVOKE_DEFAULT", animation=True)`, so the person sees progress.

## Choosing the tool for each shot

Ask the questions in this order. The first yes decides.

| Question about the shot | Tool | Why |
|---|---|---|
| Can a cut, trim, speed change, dissolve or title do it? | FFmpeg | No new pixels means no cost and no risk |
| Must text, a logo or a product be exact? | Blender or FFmpeg | Generated video garbles type and drifts on shapes |
| Is it the same character or set across many shots, or an exact camera move? | Blender | Control and consistency |
| Is it particles, energy, data, UI, abstract motion or an interactive scene? | Three.js | It renders in milliseconds, so try ten versions |
| Does it need a talking face, realistic people, crowds, water, fire or nature? | Google Flow | Native lip sync and organic motion that are slow or impossible to build |
| None of these? | Blender 2.5D | Cheap, consistent, and easy to change |

Mix tools within a shot when that is best. Set the layout in Blender, render a frame, and give it to Flow as a first frame. Lay Three.js particles over a Flow plate. Add title text over anything with FFmpeg. Write the reason in the shot's `why` field, because it is what lets the person challenge the call.

**Render budget.** Time one frame before promising anything. Measured on 2 CPU cores with no GPU: Three.js 720p about 60 ms a frame; Blender 2.5D at 640x360 about 1 s a frame with 8 samples and no denoise, but 6 s with 24 samples and denoise; Blender 3D at 720p about 25 s a frame with Cycles, 24 samples and denoise, so several minutes per second of film. Art on planes is unlit, so use `setup(samples=6, denoise=False)` for 2.5D. Eevee was slower than Cycles there, at 36 s, because it needs a GPU. On a machine with a GPU, Eevee is normally the fast choice and Cycles the quality choice, so measure both.

**Limits to be honest about.** Local tools make no realistic humans and no lip sync, so dialogue on camera goes to Flow, or becomes voice-over with the face off camera. Primitive-built 3D characters look stylised. FFmpeg cannot compose music: use the person's track, Flow Music, or `temp_score.py`, which is a placeholder bed that you must label as such.

## Google Flow

Flow makes characters, backgrounds, props and clips, using Veo, Nano Banana and Gemini Omni. Flow itself has no public API. Choose a route in this order:

1. **Flow in the browser**, on the person's subscription. Use the browser tools with their own sign-in. Get their go-ahead before generating, since it spends their credits, and before each download.
2. **Gemini API**, if `GEMINI_API_KEY` is set. `omni_generate.py` drives `gemini-omni-1.1-flash`, the current Omni model. It bills the person's API account, not their Flow credits.
3. **Prompt pack.** Give them numbered prompts and file names, saved into `art/` for images and `shots/raw/` for clips, then carry on.

If none of these is possible yet, draw simple placeholder art with Pillow at the right size and name it as the real file will be, then replace it later without touching the scene. Tell the person it is a placeholder.

Do not use unofficial "Flow API" wrappers. They depend on Flow's private backend and on solving CAPTCHAs, and need the person's account.

Model names and limits change quickly, so check Google's deprecations page before a generation run. As of November 2026: Omni clips run 3 to 10 seconds at 24 fps, in 16:9 or 9:16; drafts are 360p; 1080p and 4K are upscales; extensions add up to 10 seconds at a time; and there is no duration or negative-prompt setting. On the API, 720p works out at about $0.10 a second. Every output carries a SynthID watermark. The older `veo-3.1-*-generate-preview` Gemini API models are shut down.

**Cost.** State the shot count, expected retakes and estimated spend, and get a yes before generating. Spend is never implied by a request for a film. Draft at 360p, and generate the final resolution only for approved clips.

**Prompts.** Save one per shot or art layer in `prompts/`.

- Order: camera and framing, subject, action, setting, style and light.
- Paste the character's description from the bible word for word, and attach the same reference images every time.
- Ask for the length in the prompt, 1 to 2 seconds longer than the edit needs, because the cut needs handles.
- State what to leave out in the prompt: "No music. No on-screen text." Music changes from clip to clip, so it goes on in the edit.
- Quote dialogue exactly. Timed beats can be written like `[0-3s] ...`.
- `omni_generate.py` takes `--first`, `--last` and `--ref`, which the prompt names as `<FIRST_FRAME>`, `<LAST_FRAME>` and `<IMAGE_REF_0>`.
- Edit a clip you like with `--edit <id>` and a short note, ending "Keep everything else the same." That is cheaper than a retake.

## 2.5D scenes (superhero and comic style)

This is the default for stylised story work. Flow paints the art, Blender gives it depth, and a moving camera gives it life. Changes are cheap because each layer is one image.

1. **Generate layers** in Flow: sky, far city, near city, foreground. Ask for one element per image, with empty space where others will sit.
2. **Generate characters as parts**: torso, head, each arm, each leg, cape, all in one pose and light, each on a flat green background.
3. **Key the green out:**
   ```bash
   ffmpeg -y -i in.png -vf "colorkey=0x00ff00:0.3:0.08,despill=type=green:mix=1,format=rgba" art/hero_arm.png
   ```
4. **Stand the layers in depth** with `layer()`, which scales each one to fill the frame at its distance. Rig the character with `part()`, a parent empty and a pivot at each joint. Call `painted()` so the art keeps its colours.
5. **Animate** the camera for parallax, and the parts by rotating them about their pivots. Keep a small overlapping motion going on capes and hair so that nothing freezes.
6. **Add effects** with `fade()` on glow and light layers, or Three.js particles over the shot.

## Blender recipe

A headless shot is a script in `src/`, run with `python3 src/S010.py` (bpy) or `blender -b -P src/S010.py`.

```python
import sys; sys.path.insert(0, "tools")
from blender_kit import *
s = setup(w=1280, h=720, seconds=4, samples=6, denoise=False)
c = camera(lens=35); c.location = (0, -10, 0); c.rotation_euler = (1.5708, 0, 0)   # widest position first
painted()
layer("art/sky.png", 40, fit=1.3, name="sky")
hero = bpy.data.objects.new("hero", None); bpy.context.collection.objects.link(hero); hero.location = (0, 4, -0.4)
torso = part("art/torso.png", hero, 2.4, (0, 0), (0.5, 0.25), name="torso")
arm = part("art/arm.png", torso, 1.9, (-0.85, 1.45), (0.5, 0.95), layer_order=1, name="arm")
keys(c, "location", {1: (-1.6, -10, 0.2), s.frame_end: (1.6, -9, 0.6)})
keys(arm, "rotation_euler", {1: (0, -0.25, 0), 48: (0, 2.4, 0)})   # seen from camera, positive Y turns clockwise
render("shots/raw/S010_f", stills=[1, 48, 96])   # look first; drop stills= to render the shot
```

Then encode, and delete the frames once the clip checks out:

```bash
ffmpeg -framerate 24 -i shots/raw/S010_f/f_%04d.png -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p shots/raw/S010.mp4
```

`render()` writes numbered PNGs so a crash loses little: `resume=True` carries on from the last finished frame. Leave it off after any change to the scene, or old frames will ship. Paths must be absolute in the bpy module, which the kit handles. Render stills at the busiest moments and look at them before committing to a shot.

Without Blender's window there is no playblast, so preview motion with a rough render at half size or less, then cut it at a quarter of the frame rate:

```python
s = setup(w=320, h=180, seconds=4, samples=1, denoise=False)
# ...build the shot...
render("shots/preview/S010", every=4)
```

```bash
ffmpeg -y -framerate 6 -pattern_type glob -i 'shots/preview/S010/f_*.png' -r 24 -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p shots/preview/S010.mp4
```

## Three.js recipe

A page draws frame `t` when asked, and must never read the clock or unseeded randomness, so that re-renders match. Give the scene a `background` unless it is an overlay. Start from this:

```html
<!doctype html><html><body style="margin:0;background:#000;overflow:hidden">
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js"}}</script>
<script type="module">
import * as THREE from 'three';
const r = new THREE.WebGLRenderer({antialias: true, alpha: true}); r.setSize(innerWidth, innerHeight); r.setPixelRatio(1);
document.body.appendChild(r.domElement);
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, .1, 100);
cam.position.z = 9;
window.renderFrame = t => { /* set everything from t */ r.render(scene, cam); };
window.renderFrame(0); window.sceneReady = true;
</script></body></html>
```

Run these from the project folder, after `npm i three`:

```bash
node tools/render_three.js src/S020.html x --seek 2 --still boards/S020.png     # check one frame
node tools/render_three.js src/S020.html shots/raw/S020.mp4 --dur 6 --w 1280 --h 720 --fps 24             # film it
node tools/render_three.js src/S020.html shots/raw/S020_fx.mov --dur 6 --w 1280 --h 720 --fps 24 --alpha  # overlay
```

Put an overlay on a plate, then point the shot's `src` at the result:

```bash
ffmpeg -i shots/raw/S030.mp4 -i shots/raw/S030_fx.mov -filter_complex "[0][1]overlay" -c:v libx264 -crf 16 -c:a copy shots/raw/S030_comp.mp4
```

## shots.yaml and the edit

`assemble.py` builds the whole film from this one file. Run it from the project folder. It needs `pyyaml` and `pillow`.

```yaml
title: Night Watch
master: {width: 1280, height: 720, fps: 24, look: "eq=contrast=1.05:saturation=0.95", grain: 5}
audio:
  music: {file: audio/score.wav, db: -14, fade_out: 3}
  duck: true          # music dips under voice and kept sync sound
  lufs: -16
  voice: [{file: audio/vo_01.wav, at: 2.0}]
  sfx: [{file: audio/boom.wav, at: 7.5, db: -3}]
shots:
  - id: S010
    tool: ffmpeg
    dur: 3
    card: {title: "NIGHT WATCH", sub: "Episode one"}   # also bg, fg, accent, size
    to_next: {type: fadeblack, dur: 0.6}     # any xfade type; leave out for a cut
  - id: S020
    tool: blender
    why: Hero stays identical across six shots, camera move is exact
    what: Wide on the rooftop at dusk, push in
    dur: 4.5
    board: boards/S020.png
    src: shots/raw/S020.mp4
    caption: "Nobody saw him arrive."
  - id: S030
    tool: flow
    why: Rain and crowd panic need organic motion
    dur: 3
    in: 1.2                 # trim into the source
    src: shots/raw/S030.mp4
    keep_audio: true        # also: speed, grade, audio_db
```

- Master at 24 fps when any Flow footage is involved, because that is what Flow delivers. Set `width`, `height` and `fps` once and never mix them.
- `look` and `grain` go over all footage, though not title cards or slates. That shared finish is what makes shots from different tools feel like one film.
- A shot with no `src` file falls back to its board, then to a slate, and the file is named `-animatic`. The film therefore always builds, and it is obvious what is left.
- Only shots whose source or settings changed re-encode. `--audio-only` keeps the picture and remixes the sound.
- Output in `out/`: the film, `.srt` captions and an `.edl` cut list.

**DaVinci Resolve.** If the person wants to finish in Resolve, the `.edl` holds the cut, and the conformed shots are in `build/`: import that media, then the timeline. Transitions come through as plain cuts. This hand-off has not been tried in Resolve yet, so check it on the first film. FFmpeg stays the default because it runs without anyone at the controls. Use Resolve for hand grading and sound work.

## Directing

- Sound first. Fix voice and music timing before cutting, then cut to them.
- Open wide so we know where we are, go closer as tension rises, and hold the wide for the payoff.
- Keep screen direction: a hero moving left to right keeps doing so until we see the turn.
- Most shots run 2 to 4 seconds. Action runs shorter, and emotion runs longer.
- Every shot has one idea and one place for the eye. If you can't state a shot's purpose in a sentence, cut it.
- Cut on action, and hide cuts in motion or a flash. Use a dissolve only to mean time has passed.
- Light for mood, not visibility: one key, a colour contrast, and a rim to lift the hero off the background.

## Verify

Before calling a film finished:

1. Read the QC line from `assemble.py`. Length must match the edit, and it flags black and frozen stretches. A held title counts as frozen, which is fine. Loudness should be near the target.
2. Make a contact sheet and look at it:
   ```bash
   ffmpeg -y -i out/film.mp4 -vf "fps=2,scale=320:-1,tile=6x4" -frames:v 1 out/sheet.png
   ```
   Set `fps` so the 24 tiles span the film, such as `fps=2` for 12 seconds or `fps=1/5` for two minutes.
3. Pull full-size frames at the busiest moments and any caption, and check them for garbled art, cut-out edges and text that runs off screen. Check overlays too: if a Three.js overlay turns the shot black, its alpha failed.
4. Confirm that no shot is still a board or slate, unless it was meant to be, and that any temp score is labelled in your note to the person.

Deliver the film with SendUserFile, plus one line on what it is. If a linked folder holds the project, also say where it lives.

## Tools

The working code lives in this file. Write it out once per project instead of retyping it, using the skill's base directory:

```bash
python3 - "<skill base directory>/SKILL.md" tools <<'E'
import pathlib, re, sys
text, out = pathlib.Path(sys.argv[1]).read_text(), pathlib.Path(sys.argv[2])
out.mkdir(exist_ok=True)
for name, body in re.findall(r"^````\w+ file=(\S+)\n(.*?)^````$", text, re.S | re.M):
    (out / name).write_text(body); print(name)
E
```

### live_stage.py

Runs inside the open Blender.

````python file=live_stage.py
"""Runs inside the open Blender. Claude drops numbered .py steps in live/inbox; each one runs on
Blender's main thread, so the viewport updates step by step and every step can be undone with Cmd+Z.
Start it from Blender's Python Console:
    import runpy; runpy.run_path("/Users/you/Movies/film/live/live_stage.py")
Stop it with: stage_stop()"""
import builtins, contextlib, io, json, pathlib, time, traceback
import bpy

LIVE = pathlib.Path(__file__).resolve().parent
for d in ("inbox", "outbox", "done", "previews"):
    (LIVE / d).mkdir(exist_ok=True)


def view3d():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                return win, area, next(r for r in area.regions if r.type == "WINDOW")
    return None, None, None


def note(text):
    """Director's note in the viewport header, so the person can see what is being built."""
    _, area, _ = view3d()
    if area:
        area.header_text_set(f"Claude: {text}" if text else None)


def redraw():
    bpy.context.view_layer.update()
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            area.tag_redraw()


def look(shading="MATERIAL", through_camera=True):
    """Frame what the film will see: camera view with the material preview."""
    _, area, _ = view3d()
    if not area:
        return
    space = area.spaces.active
    space.shading.type = shading
    if through_camera and bpy.context.scene.camera:
        space.region_3d.view_perspective = "CAMERA"
    redraw()


def snap(name="preview", frame=None):
    """Save the viewport as a PNG in live/previews without rendering."""
    win, area, region = view3d()
    s = bpy.context.scene
    if frame:
        s.frame_set(frame)
    old = s.render.filepath
    s.render.filepath = str(LIVE / "previews" / f"{name}.png")
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.render.opengl(write_still=True, view_context=True)
    s.render.filepath = old
    return s.render.filepath


def playblast(name, start=None, end=None):
    """Play the shot from the viewport into a video in seconds, with no render."""
    win, area, region = view3d()
    s = bpy.context.scene
    keep = (s.render.filepath, s.frame_start, s.frame_end, s.render.image_settings.file_format,
            s.render.image_settings.media_type)
    s.frame_start, s.frame_end = start or s.frame_start, end or s.frame_end
    folder = LIVE / "previews" / name
    folder.mkdir(exist_ok=True)
    s.render.filepath = str(folder / "f_")
    s.render.image_settings.media_type = "IMAGE"
    s.render.image_settings.file_format = "JPEG"
    t = time.time()
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.render.opengl(animation=True, view_context=True)
    s.render.filepath, s.frame_start, s.frame_end = keep[:3]
    s.render.image_settings.media_type = keep[4]
    s.render.image_settings.file_format = keep[3]
    print(f"playblast {name}: {time.time() - t:.1f}s -> {folder}")
    return str(folder)


def scene_state():
    """What is in the file now, including whatever the person changed by hand."""
    s = bpy.context.scene
    return {"file": bpy.data.filepath, "frame": s.frame_current, "range": [s.frame_start, s.frame_end],
            "camera": s.camera.name if s.camera else None, "selected": [o.name for o in bpy.context.selected_objects],
            "objects": {o.name: {"type": o.type, "at": [round(v, 3) for v in o.location],
                                 "hidden": o.hide_viewport, "collection": o.users_collection[0].name if o.users_collection else None}
                        for o in s.objects}}


TOOLS = {"note": note, "redraw": redraw, "look": look, "snap": snap, "playblast": playblast, "scene_state": scene_state, "LIVE": LIVE}


def run_step(path):
    buf, t, err = io.StringIO(), time.time(), None
    try:
        win, area, region = view3d()
        with bpy.context.temp_override(window=win, area=area, region=region), contextlib.redirect_stdout(buf):
            exec(compile(path.read_text(), path.name, "exec"), {"__name__": "__stage__", "bpy": bpy, **TOOLS})
            bpy.ops.ed.undo_push(message=f"Claude: {path.stem}")
    except Exception:
        err = traceback.format_exc()
    redraw()
    (LIVE / "outbox" / f"{path.stem}.json").write_text(json.dumps(
        {"ok": err is None, "seconds": round(time.time() - t, 2), "log": buf.getvalue()[-4000:], "error": err,
         "state": scene_state()}, indent=1))
    path.replace(LIVE / "done" / path.name)


def poll():
    if not getattr(builtins, "stage_running", False):
        note(None)
        return None
    steps = sorted((LIVE / "inbox").glob("*.py"))
    if steps:
        run_step(steps[0])  # one step per tick, so the viewport redraws between steps
    return 0.25


def stage_stop():
    builtins.stage_running = False


builtins.stage_stop = stage_stop
builtins.stage_running = True
if not bpy.app.timers.is_registered(poll):
    bpy.app.timers.register(poll, first_interval=0.25, persistent=True)
print("Live stage is running:", LIVE)
````

### blender_kit.py

Scene, camera, light and 2.5D helpers.

````python file=blender_kit.py
"""Blender helpers. setup() and render() are for headless shot scripts; the rest also work in live steps."""
import math, os, pathlib, time
import bpy


def setup(w=1280, h=720, fps=24, seconds=4, samples=32, engine="CYCLES", denoise=True):
    """Start empty. Cycles on CPU beats Eevee when there is no GPU."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y, s.render.fps = w, h, fps
    s.frame_start, s.frame_end = 1, round(seconds * fps)
    if engine == "CYCLES":
        bpy.ops.preferences.addon_enable(module="cycles")
        s.render.engine = "CYCLES"
        s.cycles.samples = samples
        s.cycles.use_denoising = denoise
        s.cycles.use_adaptive_sampling = True
        s.cycles.max_bounces = 6
        s.render.use_persistent_data = True
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("METAL", "OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                if any(d.type == kind for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == kind
                    s.cycles.device = "GPU"
                    break
            except TypeError:
                pass
    else:
        s.render.engine = engine
    s.view_settings.view_transform = "AgX"
    w_ = bpy.data.worlds.new("World")
    w_.use_nodes = True
    s.world = w_
    return s


def world(color=(0.02, 0.025, 0.035), strength=1.0):
    n = bpy.context.scene.world.node_tree.nodes["Background"]
    n.inputs[0].default_value = (*color, 1)
    n.inputs[1].default_value = strength


def mat(name, color=(0.8, 0.8, 0.8), rough=0.4, metal=0.0, emit=None, emit_strength=0.0, transmission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Transmission Weight"].default_value = transmission
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = emit_strength
    return m


def coll(name):
    """Make a named collection current, such as CH_hero or SET_rooftop."""
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[c.name]
    return c


def smooth(obj, on=True):
    for poly in obj.data.polygons:
        poly.use_smooth = on


def light(kind="AREA", loc=(3, -3, 4), energy=300, color=(1, 1, 1), size=3.0, aim=(0, 0, 0)):
    d = bpy.data.lights.new(kind, kind)
    d.energy, d.color = energy, color
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(kind, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    point_at(o, aim)
    return o


def point_at(o, target):
    from mathutils import Vector
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def camera(lens=50, fstop=None, focus=None):
    d = bpy.data.cameras.new("cam")
    d.lens = lens
    if fstop:
        d.dof.use_dof, d.dof.aperture_fstop = True, fstop
        d.dof.focus_distance = focus or 5
    o = bpy.data.objects.new("cam", d)
    bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def look_target(cam, loc=(0, 0, 0)):
    """An empty the camera tracks; animate the empty to move the eyeline."""
    e = bpy.data.objects.new("look", None)
    bpy.context.collection.objects.link(e)
    e.location = loc
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = e, "TRACK_NEGATIVE_Z", "UP_Y"
    return e


def keys(obj, attr, frames):
    """keys(cam, "location", {1: (0, -6, 1), 96: (0, -3, 1)}); Bezier eases in and out by default."""
    for frame, value in frames.items():
        setattr(obj, attr, value)
        obj.keyframe_insert(data_path=attr, frame=frame)


def render(out_dir, stills=None, resume=False, every=1):
    """Render to numbered PNGs. A crash loses nothing: resume=True skips finished frames, but only use
    it for an unchanged scene, since it would keep stale frames. every=4 renders a quick motion preview."""
    s = bpy.context.scene
    d = pathlib.Path(out_dir).resolve()  # relative paths fail to save in the bpy module
    d.mkdir(parents=True, exist_ok=True)
    s.render.image_settings.file_format = "PNG"
    if stills:
        for f in stills:
            s.frame_set(f)
            s.render.filepath = str(d / f"still_{f:04}.png")
            t = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"frame {f}: {time.time() - t:.1f}s")
        return
    s.render.filepath = str(d / "f_")
    s.render.use_overwrite = not resume
    s.frame_step = every
    s.render.use_placeholder = False
    bpy.ops.render.render(animation=True)


# --- 2.5D: painted art on planes, so a camera move gives real parallax ---
def painted():
    """Show art at its own colours; the default AgX view dims and desaturates it."""
    bpy.context.scene.view_settings.view_transform = "Standard"


def frame_size(depth):
    """World width and height the camera sees at this distance."""
    s, c = bpy.context.scene, bpy.context.scene.camera.data
    w = depth * c.sensor_width / c.lens
    return w, w * s.render.resolution_y / s.render.resolution_x


def art_mat(path):
    """Unlit, so the art keeps its painted colours; alpha cuts the shape."""
    img = bpy.data.images.load(str(pathlib.Path(path).resolve()), check_existing=True)
    m = bpy.data.materials.new(pathlib.Path(path).stem)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    t = m.node_tree
    t.nodes.clear()
    tex, em, tr, mix, out = (t.nodes.new(n) for n in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeBsdfTransparent",
                                                     "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    tex.image = img
    t.links.new(tex.outputs["Color"], em.inputs["Color"])
    fader = t.nodes.new("ShaderNodeMath")
    fader.name, fader.operation = "fade", "MULTIPLY"
    fader.inputs[1].default_value = 1.0
    t.links.new(tex.outputs["Alpha"], fader.inputs[0])
    t.links.new(fader.outputs[0], mix.inputs[0])
    t.links.new(tr.outputs[0], mix.inputs[1])
    t.links.new(em.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    return m, img.size[0] / img.size[1]


def fade(o, frames):
    """Key a layer's opacity: fade(lights, {1: 0, 48: 1}). Good for glows and windows coming on."""
    v = o.data.materials[0].node_tree.nodes["fade"].inputs[1]
    for frame, value in frames.items():
        v.default_value = value
        v.keyframe_insert("default_value", frame=frame)


def card_plane(path, height, pivot=(0.5, 0.5), name=None):
    """An upright plane for an image; pivot (0-1 from bottom left) is where it hinges."""
    m, aspect = art_mat(path)
    w = height * aspect
    x0, z0 = -pivot[0] * w, -pivot[1] * height
    me = bpy.data.meshes.new(name or m.name)
    me.from_pydata([(x0, 0, z0), (x0 + w, 0, z0), (x0 + w, 0, z0 + height), (x0, 0, z0 + height)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    me.materials.append(m)
    o = bpy.data.objects.new(name or m.name, me)
    bpy.context.collection.objects.link(o)
    return o


def layer(path, depth, fit=1.05, at=(0, 0), name=None, pivot=(0.5, 0.5)):
    """Stand a layer at y=depth, filling `fit` of the frame height from where the camera is now, so
    put the camera at its widest first. `at` is its place in the frame, -0.5 to 0.5 each way."""
    cam = bpy.context.scene.camera
    d = depth - cam.location.y
    fw, fh = frame_size(d)
    o = card_plane(path, fh * fit, pivot, name)
    o.location = (cam.location.x + at[0] * fw, depth, cam.location.z + at[1] * fh)
    return o


def part(path, parent, height, at=(0, 0), pivot=(0.5, 0.9), layer_order=0.0, name=None):
    """A puppet piece on `parent`, hinged at pivot: keys(arm, "rotation_euler", {1: (0, 0.2, 0), 24: (0, -1, 0)})."""
    o = card_plane(path, height, pivot, name)
    o.parent = parent
    o.location = (at[0], -0.01 * layer_order, at[1])
    return o
````

### assemble.py

Builds the film from shots.yaml.

````python file=assemble.py
#!/usr/bin/env python3
"""Cut a film from shots.yaml. Any shot with no footage yet falls back to its
storyboard, then to a slate, so the edit always runs (that is the animatic).
Usage: assemble.py [shots.yaml] [--audio-only] [--no-qc]"""
import argparse, hashlib, json, pathlib, re, subprocess as sp, sys
import yaml
from PIL import Image, ImageDraw, ImageFont

BUILD = pathlib.Path("build")
STILL = {".png", ".jpg", ".jpeg", ".webp"}


def run(cmd):
    r = sp.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + " ".join(map(str, cmd)) + "\n" + r.stderr[-1800:])
    return r


def has_audio(p):
    out = sp.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                  "stream=index", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return bool(out.stdout.strip())


def tag(*parts):
    h = hashlib.sha1()
    for p in parts:
        q = pathlib.Path(str(p))
        h.update((f"{q.stat().st_mtime_ns}:{q.stat().st_size}" if q.is_file() else str(p)).encode())
    return h.hexdigest()[:12]


def font(size, bold=True):
    name = "DejaVu Sans:bold" if bold else "DejaVu Sans"
    try:
        path = sp.run(["fc-match", "-f", "%{file}", name], capture_output=True, text=True).stdout
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default(size)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in str(text).split():
        t = f"{cur} {word}".strip()
        if draw.textlength(t, font=fnt) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur] if cur else lines


def card(path, W, H, title, sub="", bg="#0b0d12", fg="#f2efe9", accent="#a8b3c4", size=0.075):
    """A centred title card; drawn here so that type stays exact."""
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    a, b = font(int(H * size)), font(int(H * size * 0.42), bold=False)
    rows = [(l, a, fg) for l in wrap(d, title, a, W * 0.8)] + [(l, b, accent) for l in wrap(d, sub, b, W * 0.7)]
    lead = [int(f.size * 1.35) for _, f, _ in rows]
    y = (H - sum(lead)) // 2
    for (text, f, col), step in zip(rows, lead):
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=col)
        y += step
    img.save(path)


def placeholder(s, W, H):
    """Storyboard with its label burnt in, or a slate. Never mistaken for final."""
    out = BUILD / f"ph_{s['id']}_{tag(s.get('board', ''), s.get('what', ''), W, H)}.png"
    if out.exists():
        return out
    board = s.get("board")
    if board and pathlib.Path(board).exists():
        img = Image.open(board).convert("RGB").resize((W, H))
    else:
        img = Image.new("RGB", (W, H), "#20242c")
    d = ImageDraw.Draw(img)
    f = font(int(H * 0.03))
    d.rectangle([0, H - H // 7, W, H], fill="#000000")
    y = H - H // 7 + 8
    for line in wrap(d, f"{s['id']} [{s.get('tool', '?')}] {s.get('what', '')}", f, W - 32)[:3]:
        d.text((16, y), line, font=f, fill="#ffd166")
        y += int(H * 0.036)
    img.save(out)
    return out


def source(s, W, H):
    if "card" in s:
        c = s["card"]
        out = BUILD / f"card_{s['id']}_{tag(json.dumps(c, sort_keys=True), W, H)}.png"
        if not out.exists():
            card(out, W, H, **c)
        return out, True
    src = s.get("src")
    if src and pathlib.Path(src).exists():
        return pathlib.Path(src), False
    return placeholder(s, W, H), True


def conform(s, m, enc):
    W, H, F = m["width"], m["height"], m["fps"]
    src, stand_in = source(s, W, H)
    dur, speed = float(s["dur"]), float(s.get("speed", 1))
    frames = round(dur * F)
    look = [] if stand_in else [f for f in (s.get("grade"), m.get("look")) if f]
    grain = [f"noise=alls={m['grain']}:allf=t"] if m.get("grain") and not stand_in else []
    if src.suffix.lower() in STILL:
        inp = ["-framerate", str(F), "-i", src]
        head = ["loop=-1:1"]
    else:
        inp = ["-ss", str(s.get("in", 0)), "-i", src]
        head = [f"setpts=PTS/{speed}"] if speed != 1 else []
    vf = head + [f"scale={W}:{H}:force_original_aspect_ratio=increase", f"crop={W}:{H}",
                 "setsar=1", f"fps={F}"] + look + grain + [f"trim=end_frame={frames}", "setpts=PTS-STARTPTS",
                                                           "format=yuv420p"]
    out = BUILD / f"{s['id']}_{tag(src, ','.join(vf), s.get('in', 0), enc)}.mp4"
    if not out.exists():
        tmp = out.with_suffix(".part.mp4")
        run(["ffmpeg", "-y", "-v", "error", *inp, "-vf", ",".join(vf), "-an", *enc, tmp])
        tmp.rename(out)
    return out, stand_in


def reels(shots, clips, m, enc):
    """Shots joined by a transition live in one file; everything else is a plain cut."""
    groups, cur = [], [0]
    for i, s in enumerate(shots[:-1]):
        if s.get("to_next"):
            cur.append(i + 1)
        else:
            groups.append(cur)
            cur = [i + 1]
    groups.append(cur)
    files = []
    for g in groups:
        if len(g) == 1:
            files.append(clips[g[0]])
            continue
        graph, last, offset = [], "0:v", 0.0
        for k in range(len(g) - 1):
            a, b = shots[g[k]], g[k + 1]
            t = a["to_next"]
            offset += float(a["dur"]) - float(t.get("dur", 0.5))
            lab = f"x{k}"
            graph.append(f"[{last}][{k + 1}:v]xfade=transition={t.get('type', 'fade')}:"
                         f"duration={t.get('dur', 0.5)}:offset={offset:.4f}[{lab}]")
            last = lab
        out = BUILD / f"reel_{tag(*[clips[i] for i in g], ';'.join(graph))}.mp4"
        if not out.exists():
            tmp = out.with_suffix(".part.mp4")
            inputs = [x for i in g for x in ("-i", clips[i])]
            run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(graph),
                 "-map", f"[{last}]", *enc, tmp])
            tmp.rename(out)
        files.append(out)
    return files


def timeline(shots):
    start, t = [], 0.0
    for s in shots:
        start.append(t)
        t += float(s["dur"]) - float((s.get("to_next") or {}).get("dur", 0.5) if s.get("to_next") else 0)
    return start, t


def stamp(x):
    ms = round(x * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def captions(shots, start, path):
    rows = [(start[i], start[i] + float(s["dur"]), s["caption"]) for i, s in enumerate(shots) if s.get("caption")]
    path.write_text("".join(f"{n}\n{stamp(a)} --> {stamp(b - 0.05)}\n{c}\n\n"
                            for n, (a, b, c) in enumerate(rows, 1)))
    return bool(rows)


def mix(shots, start, total, a, out):
    """Sync sound, voice and effects form a bus that ducks the music, then everything is levelled."""
    inputs, fg, bus = [], [], []

    def add(file, at, db=0.0, skip=None, dur=None, fade=0.03):
        i = len(inputs) // 2 if not inputs else sum(1 for x in inputs if x == "-i")
        inputs.extend((*(["-ss", str(skip)] if skip else []), *(["-t", str(dur)] if dur else []), "-i", str(file)))
        ms = round(at * 1000)
        chain = f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={db}dB"
        if dur:
            chain += f",afade=t=in:d={fade},afade=t=out:st={max(0, float(dur) - fade)}:d={fade}"
        fg.append(f"{chain},adelay={ms}:all=1[a{i}]")
        bus.append(f"[a{i}]")

    for s, t in zip(shots, start):
        src = s.get("src")
        if s.get("keep_audio") and src and pathlib.Path(src).exists() and has_audio(src):
            add(src, t, s.get("audio_db", 0), s.get("in", 0), s["dur"])
    for item in (a.get("voice") or []) + (a.get("sfx") or []):
        add(item["file"], item["at"], item.get("db", 0))
    music = a.get("music")
    if music:
        music = music if isinstance(music, dict) else {"file": music}
    if music and not pathlib.Path(music["file"]).exists():
        print(f"warning: music not found: {music['file']}")
        music = None
    n = len(bus)
    if n:
        fg.append(f"{''.join(bus)}amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={total}[bus]")
    if music:
        i = sum(1 for x in inputs if x == "-i")
        inputs.extend(("-stream_loop", "-1", "-i", str(music["file"])))
        fo = float(music.get("fade_out", 2))
        fg.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={music.get('db', -14)}dB,"
                  f"atrim=0:{total},afade=t=out:st={max(0, total - fo)}:d={fo},apad=whole_dur={total}[mus]")
        if n and a.get("duck", True):
            fg.append("[bus]asplit=2[key][dry]")
            fg.append("[mus][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck]")
            fg.append("[dry][duck]amix=inputs=2:normalize=0:duration=longest[all]")
        elif n:
            fg.append("[bus][mus]amix=inputs=2:normalize=0:duration=longest[all]")
        else:
            fg.append("[mus]anull[all]")
    elif n:
        fg.append("[bus]anull[all]")
    else:
        print("warning: no sound in this cut")
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
             "-t", str(total), "-c:a", "pcm_s16le", out])
        return
    fg.append(f"[all]asetpts=N/SR/TB,atrim=0:{total},loudnorm=I={a.get('lufs', -16)}:TP=-1.5:LRA=11,aresample=48000[out]")
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fg), "-map", "[out]",
         "-c:a", "pcm_s16le", out])


def edl(doc, shots, clips, fps, path):
    """A cut list for finishing by hand in an editor. Transitions appear as plain cuts."""
    def tc(sec):
        f = round(sec * fps)
        return f"{f // (3600 * fps):02}:{f // (60 * fps) % 60:02}:{f // fps % 60:02}:{f % fps:02}"
    rows = [f"TITLE: {doc.get('title', 'Film')}", "FCM: NON-DROP FRAME", ""]
    start, total = timeline(shots)
    for n, (s, c, t, nxt) in enumerate(zip(shots, clips, start, start[1:] + [total]), 1):
        d = nxt - t
        rows += [f"{n:03}  AX       V     C        {tc(0)} {tc(d)} {tc(t)} {tc(t + d)}",
                 f"* FROM CLIP NAME: {pathlib.Path(c).name}", ""]
    path.write_text("\n".join(rows))


def qc(path, expected):
    info = json.loads(sp.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                             capture_output=True, text=True).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    dur = float(info["format"]["duration"])
    log = sp.run(["ffmpeg", "-hide_banner", "-i", str(path), "-vf",
                  "blackdetect=d=0.4:pix_th=0.05,freezedetect=n=0.002:d=1.5", "-af", "ebur128=framelog=quiet",
                  "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    print(f"QC  {path}\n    {v['width']}x{v['height']} {v['r_frame_rate']} {v['pix_fmt']}  "
          f"{dur:.2f}s (edit says {expected:.2f}s)  {lufs[-1] if lufs else '?'} LUFS")
    for label, pat in (("black", r"black_start:([\d.]+)"), ("frozen", r"freeze_start: ([\d.]+)")):
        hits = re.findall(pat, log)
        if hits:
            print(f"    {label} at: {', '.join(hits[:8])}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest", nargs="?", default="shots.yaml")
    ap.add_argument("--audio-only", action="store_true", help="keep the finished picture, remix the sound")
    ap.add_argument("--no-qc", action="store_true")
    o = ap.parse_args()
    doc = yaml.safe_load(open(o.manifest))
    m = {"width": 1280, "height": 720, "fps": 24, **doc.get("master", {})}
    a, shots = doc.get("audio") or {}, doc["shots"]
    BUILD.mkdir(exist_ok=True)
    pathlib.Path("out").mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-crf", str(m.get("crf", 18)), "-preset", m.get("preset", "veryfast"),
           "-pix_fmt", "yuv420p", "-r", str(m["fps"]), "-video_track_timescale", "24000"]
    slug = re.sub(r"[^a-z0-9]+", "-", doc.get("title", "film").lower()).strip("-")
    pic = BUILD / "picture.mp4"
    start, total = timeline(shots)
    pending = []
    if not (o.audio_only and pic.exists()):
        clips = []
        for s in shots:
            clip, stand_in = conform(s, m, enc)
            clips.append(clip)
            if stand_in and "card" not in s:
                pending.append(s["id"])
        files = reels(shots, clips, m, enc)
        edl(doc, shots, clips, m["fps"], pathlib.Path("out") / f"{slug}.edl")
        lst = BUILD / "cut.txt"
        lst.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", pic])
    wav = BUILD / "mix.wav"
    mix(shots, start, total, a, wav)
    pending = pending or [s["id"] for s in shots if "card" not in s and not (s.get("src") and pathlib.Path(s["src"]).exists())]
    final = pathlib.Path("out") / f"{slug}{'-animatic' if pending else ''}.mp4"
    tmp = final.with_suffix(".part.mp4")
    srt = pathlib.Path("out") / f"{slug}.srt"
    if captions(shots, start, srt) and doc.get("burn_captions", True):
        style = (f"FontName=DejaVu Sans,Fontsize={doc.get('caption_size', 18)},Outline=1,Shadow=0,MarginV=28,"
                 "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1")
        run(["ffmpeg", "-y", "-v", "error", "-i", pic, "-i", wav, "-vf",
             f"subtitles={srt}:force_style='{style}'", *enc, "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", tmp])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", pic, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", tmp])
    tmp.rename(final)
    if pending:
        print("Still storyboard or slate: " + ", ".join(pending))
    if not o.no_qc:
        qc(final, total)
    print(final)


if __name__ == "__main__":
    main()
````

### render_three.js

Films a Three.js page frame by frame.

````javascript file=render_three.js
#!/usr/bin/env node
// Film a Three.js page one exact frame at a time.
// node render_three.js src/S020.html shots/raw/S020.mp4 --dur 6 [--w 1280 --h 720 --fps 24] [--alpha] [--seek 2.5 --still out.png]
// The page sets window.renderFrame = t => {...} and window.sceneReady = true.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path');

const argv = process.argv.slice(2), [page, out] = argv;
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i < 0 ? d : argv[i + 1]; };
const flag = k => argv.includes('--' + k);
const W = +opt('w', 1280), H = +opt('h', 720), F = +opt('fps', 24), DUR = +opt('dur', 5);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.hdr': 'application/octet-stream' };

const server = http.createServer((q, r) => {
  const f = path.join(process.cwd(), decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, b) => {
    if (e) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' });
    r.end(b);
  });
});

(async () => {
  await new Promise(ok => server.listen(0, '127.0.0.1', ok));
  const port = server.address().port;
  const b = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'] });
  const tab = await b.newPage({ viewport: { width: W, height: H } });
  tab.on('pageerror', e => { console.error('PAGE ERROR', e.message); process.exit(1); });
  tab.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
  await tab.goto(`http://127.0.0.1:${port}/${page}`);
  await tab.waitForFunction('window.sceneReady === true', null, { timeout: 120000 });
  // A page background colour would otherwise fill the alpha channel.
  if (flag('alpha')) await tab.evaluate(() => { document.documentElement.style.background = 'transparent'; document.body.style.background = 'transparent'; });
  const shot = () => tab.screenshot(flag('alpha') ? { type: 'png', omitBackground: true } : { type: 'jpeg', quality: 92 });

  if (opt('still')) {
    await tab.evaluate(t => window.renderFrame(t), +opt('seek', 0));
    fs.writeFileSync(opt('still'), await tab.screenshot({ type: 'png' }));
    await b.close(); server.close(); return;
  }

  // A transparent shot needs an alpha codec, so it goes in a .mov.
  const tmp = out.replace(/(\.\w+)$/, '.part$1');
  const encode = flag('alpha') ? ['-c:v', 'qtrle', '-pix_fmt', 'argb']
    : ['-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p'];
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(F), '-i', '-', ...encode, tmp],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise(ok => ff.on('close', ok));
  const total = Math.round(DUR * F), t0 = Date.now();
  for (let i = 0; i < total; i++) {
    await tab.evaluate(t => window.renderFrame(t), i / F);
    if (!ff.stdin.write(await shot())) await new Promise(ok => ff.stdin.once('drain', ok));
    if (i % F === 0) process.stderr.write(`\r${i}/${total}  ${((Date.now() - t0) / (i + 1)).toFixed(0)} ms/frame `);
  }
  ff.stdin.end();
  const code = await done;
  await b.close(); server.close();
  if (code) { console.error('ffmpeg exit', code); process.exit(1); }
  fs.renameSync(tmp, out);
  console.error(`\n${out}`);
})();
````

### omni_generate.py

Generates one clip through the Gemini API.

````python file=omni_generate.py
#!/usr/bin/env python3
"""One clip from Flow's model through the official Gemini API. Needs GEMINI_API_KEY.
omni_generate.py --prompt-file prompts/S030.txt --out shots/raw/S030.mp4 [--resolution 360p|720p|1080p|4k]
    [--aspect 16:9|9:16] [--first a.png --last b.png] [--ref char.png ...] [--edit <interaction id>] [--dry-run]
Prompts name their inputs: <FIRST_FRAME>, <LAST_FRAME>, <IMAGE_REF_0>, <IMAGE_REF_1>..."""
import argparse, base64, json, mimetypes, os, pathlib, sys, time, urllib.error, urllib.request

MODEL = "gemini-omni-1.1-flash"  # confirm against the Gemini API deprecations page first
BASE = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com/v1beta")


def call(url, key, body=None, timeout=900):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:1500]}")


def image(path):
    p = pathlib.Path(path)
    return {"type": "image", "data": base64.b64encode(p.read_bytes()).decode(),
            "mime_type": mimetypes.guess_type(p.name)[0] or "image/png"}


def find_video(response):
    for step in response.get("steps", []):
        if step.get("type") == "model_output":
            for item in step.get("content", []):
                if item.get("type") == "video":
                    return item
    return None


def fetch(item, key):
    if item.get("data"):
        return base64.b64decode(item["data"])
    fid = item["uri"].split("/v1beta/")[-1].split(":")[0].split("?")[0]
    fid = fid if fid.startswith("files/") else "files/" + fid.rsplit("/", 1)[-1]
    for _ in range(120):
        state = json.loads(call(f"{BASE}/{fid}", key)).get("state")
        if state == "ACTIVE":
            return call(f"{BASE}/{fid}:download?alt=media", key)
        if state == "FAILED":
            sys.exit("file processing failed")
        time.sleep(5)
    sys.exit("timed out waiting for the file")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt")
    ap.add_argument("--prompt-file")
    ap.add_argument("--out", required=True)
    ap.add_argument("--aspect", default="16:9", choices=["16:9", "9:16"])
    ap.add_argument("--resolution", default="360p", choices=["360p", "720p", "1080p", "4k"])
    ap.add_argument("--first")
    ap.add_argument("--last")
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--edit", help="interaction id of a generated clip to change")
    ap.add_argument("--dry-run", action="store_true")
    o = ap.parse_args()
    prompt = o.prompt or pathlib.Path(o.prompt_file).read_text().strip()
    parts = [image(p) for p in [o.first, o.last, *o.ref] if p]
    body = {"model": MODEL, "input": parts + [{"type": "text", "text": prompt}] if parts else prompt,
            "response_format": {"type": "video", "aspect_ratio": o.aspect, "resolution": o.resolution}}
    if o.resolution in ("1080p", "4k"):
        body["response_format"]["delivery"] = "uri"  # large files do not fit inline
    if o.edit:
        body["previous_interaction_id"] = o.edit
    if o.dry_run:
        print(json.dumps(body, indent=1)[:1500])
        return
    key = os.environ.get("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY is not set")
    t = time.time()
    res = json.loads(call(f"{BASE}/interactions", key, body))
    item = find_video(res)
    if not item:
        sys.exit("no video returned (often a safety block):\n" + json.dumps(res)[:1500])
    out = pathlib.Path(o.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(fetch(item, key))
    out.with_suffix(".json").write_text(json.dumps(
        {"id": res.get("id"), "model": MODEL, "resolution": o.resolution, "prompt": prompt}, indent=1))
    print(f"{out}  id={res.get('id')}  {time.time() - t:.0f}s")


if __name__ == "__main__":
    main()
````

### temp_score.py

A placeholder music bed.

````python file=temp_score.py
#!/usr/bin/env python3
"""A plain synthesised bed, so that a cut is never silent: slow pad, sub swell, soft hits on the cuts.
It holds the place of real music; it is not a composition.
temp_score.py audio/temp_score.wav --dur 30 [--root 55] [--minor] [--hits 4.5,9,13.5]"""
import argparse, wave
import numpy as np

SR = 48000


def lp(x, a):
    y, z = np.zeros_like(x), 0.0
    for i, v in enumerate(x):
        z += a * (v - z)
        y[i] = z
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--root", type=float, default=55.0)
    ap.add_argument("--minor", action="store_true")
    ap.add_argument("--hits", default="")
    ap.add_argument("--seed", type=int, default=7)
    o = ap.parse_args()
    rng = np.random.default_rng(o.seed)
    n, t = int(o.dur * SR), np.arange(int(o.dur * SR)) / SR
    third = 2 ** (3 / 12 if o.minor else 4 / 12)
    chords = [(1, third, 1.5), (2 ** (-2 / 12), 2 ** (-2 / 12) * third, 1.5), (2 ** (-4 / 12), 2 ** (-4 / 12) * third, 1.5)]
    left, right = np.zeros(n), np.zeros(n)
    bar = max(4.0, o.dur / 4)
    for k in range(int(o.dur / bar) + 2):
        a, b = (k - 0.5) * bar, (k + 1.5) * bar
        env = np.clip(np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1)), 0, 1) ** 2
        for ratio in chords[k % len(chords)]:
            for octave, gain in ((2, 0.5), (4, 0.3), (8, 0.1)):
                f = o.root * ratio * octave
                left += gain * env * np.sin(2 * np.pi * f * 0.998 * t + rng.uniform(0, 6))
                right += gain * env * np.sin(2 * np.pi * f * 1.002 * t + rng.uniform(0, 6))
    sub = 0.35 * np.sin(2 * np.pi * o.root * t) * np.minimum(t / 3, 1)
    air = lp(rng.normal(0, 1, n), 0.02) * 0.5
    hit = np.zeros(n)
    for at in [float(x) for x in o.hits.split(",") if x]:
        i = int(at * SR)
        m = min(n - i, int(2.5 * SR))
        if m > 0:
            u = np.arange(m) / SR
            hit[i:i + m] += np.sin(2 * np.pi * (o.root * (1 + 1.5 * np.exp(-u * 18))) * u) * np.exp(-u * 3.2)
    mixL, mixR = left * 0.12 + sub + air + hit, right * 0.12 + sub + air + hit
    fade = np.minimum(np.minimum(t / 1.5, (o.dur - t) / 2.5), 1).clip(0, 1)
    peak = max(np.abs(mixL).max(), np.abs(mixR).max()) or 1
    pcm = (np.stack([mixL, mixR], 1) * fade[:, None] / peak * 0.8 * 32767).astype(np.int16)
    with wave.open(o.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    main()
````