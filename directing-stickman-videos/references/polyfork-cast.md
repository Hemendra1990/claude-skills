# Polyfork cast · rigged characters from polyfork.dev

Use when the user wants their characters from **polyfork.dev**, "Polyfork characters" or "already rigged characters". The cast is **3D** low-poly humanoids, so this route replaces the drawn stickman figures. It applies on top of any story, voice and caption work in this Skill. It is not one of the styled B1–B8 renderers and has no manifest-runtime support.

## Facts (checked 2026-11-28)

- 208 `class=character` assets; filter `has_skeleton=true` for the rigged ones. `has_rig` alone misses most of them.
- One shared **Mixamo-named skeleton**: 22 body bones + 9 `Face_*` joints (31). Rest pose T-pose, +Z forward, feet at y=0. About 4,000–5,000 triangles, flat-shaded, ~1.75 m tall.
- Every GLB carries **Idle, Walk, Run**. Any of ~85 other CC0 clips (Talking, Phone call, Dance, Sitting, Pushing, Death, Sword and Pistol sets, etc.) is added per file with `/dl/{id}.glb?clip=<Name>`. **A misspelled clip name silently returns the base file**, so `polyfork_cast.py add` validates names first.
- Face joints exist but **no body clip drives them**. Expect no lip sync; the mouth is a static texture. Cover speech with captions and body acting, not mouth flaps.
- GLB downloads need no key. `POLYFORK_API_KEY` (env, optional) only raises remix limits. Use free assets only; the tool refuses anything not free.
- Licence: **CC BY 4.0 with the `credit` line, or the Polyfork licence with no credit and no redistribution**. Default to CC BY and put every credit line (`polyfork_cast.py credits`) in the video description and YOUTUBE kit. Do not redistribute the GLBs.

## Workflow

1. **Cast.** `python3 scripts/polyfork_cast.py search <words>` lists rigged characters. Show the user the thumbnails (`https://polyfork.dev/files/<id>/renders/hero.png`) and let them pick. Do not choose the look for them.
2. **Fetch.** `python3 scripts/polyfork_cast.py add ID [ID...] --project DIR --clip "Talking" --clip "Phone call"`. Writes `DIR/cast/*.glb` and `cast.json` (height, bones, clips, credit). `clips <word>` finds clip names.
3. **Render.** Blender headless (`/Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/polyfork_render.py -- ...`; options at the top of that file). Use `--still N` for a look test and no `--still` for frames. Tested: two characters, per-character clip, X offset and yaw, portrait 1080x1920, floor and background colour, camera auto-framing with room for held props.
4. **Show the user a still of the real cast in the chosen shot angle before any long render.** Wait for a yes (the cast approval gate).
5. **Assemble.** Encode frames with ffmpeg at 24 fps. Voice, captions, sound and review follow the selected mode's existing rules (`autopilot-sound-system.md`, `voice-continuity.md`, `autopilot-production-qa.md`). Check the actual MP4 with sound.

## Staging rules

- Every shot needs a clip that matches the line: Talking or Phone call under dialogue, Walk/Run for travel, Sitting for seated scenes. Idle alone reads as a frozen shot.
- Clips are fixed length (0.5–5 s). Loop Idle/Walk/Run; for one-shot clips (Pick up, Opening, Death) cut on the action and cover the join with a camera change.
- Cameras: `front`, `three_quarter`, `side`, `back`; vary them shot to shot. Add an environment from Polyfork's own props or Blender sets; the renderer only provides a ground plane and colour background.
- Props held by a character come with that character's GLB (the Traveller's suitcase and the Family Traveller's passport). Separate `righthand-item-*` Polyfork props need parenting to the hand bone, which is not automated here.

## Mode A (video-model prompts)

Render stills of the chosen cast (front, three-quarter, side) and use them as **image references** in the standalone prompt or Flow session. A video model will redraw them, so fidelity of the low-poly look is not guaranteed; tell the user that, and prefer the render route when exact characters matter.

## Not covered yet (say so, do not imply otherwise)

- No lip sync and no facial expression (face joints are undriven).
- No automatic hand-prop attachment, no Mixamo retargeting of outside animations (Polyfork's `/cdn/mixamo.mjs` is the route if needed).
- The render script's end-to-end encode, narration mix and captions were not run on a full film; only the cast fetch and the Blender frame render were tested (2026-11-28).
