---
name: kevit-v3-3d-pipeline
description: Kevit Ep01 v3 rebuild - 3D environment + 2.5D puppets, what the user demanded and where the code lives
metadata:
  type: project
---

After reviewing v2 the user (2026-11) demanded: 3D environment (real 3D trees, houses, village wide shot not vector), characters stay 2.5D,
living background (people, goats grazing, dogs playing, kids, boat on river), better sunrise/sunset light, cinematic wide/mid/close mix
(fight scene especially), music NOT wall-to-wall, proper sound effects, hands truly holding props (plough, broom, ball, chair, chest, bike),
no vanishing/appearing props, office shown busy with working clerks, crowd when villagers arrive, lip sync, better pipeline + agents.

**Why:** v2 was still flat 2D layered backgrounds; props were separate 2D sprites keyed independently of hands.

**How to apply:** engine lives in `cartoon/toonstudio/world3d/` (Eevee via `blender/entrypoints/render_world.py`); shots with `background.type == "world3d"`.
Held objects: `s.tool(...)` + `s.hand_path` + gesture `grip_point`. Cameras: `cam_(..yaw,pitch,lens)`, `cut_to`, `cut()`, `cam3d`. Scenes override in `build/scenes_d.py`.
Root cause of "no lip sync": `film/compile.py` wrote viseme times absolute while the timeline adds the talk start again (fixed 2026-11); visemes are now audio-driven (`film/lipsync_audio.py`).
Render every frame (step 1) at ~1.7 frames/s with 2 jobs. Never upload to YouTube before the user approves ("make it private, send for review first").
See [[series-kevit-football]], [[long-takes-preferred]], [[voice-pace-natural]].
