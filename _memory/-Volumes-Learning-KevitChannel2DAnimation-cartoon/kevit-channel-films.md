---
name: kevit-channel-films
description: "User produces a YouTube kids cartoon series (Kevit channel) with the ToonStudio pipeline; film list, preferences, machine limits"
metadata:
  node_type: memory
  type: project
  originSessionId: abc91259-ffc9-4631-ad32-c516d70a0f9a
  modified: 2026-11-03T04:17:44.970Z
---

User makes English 2D cutout kids films for a YouTube channel with this repo's ToonStudio pipeline
(make_plan.py → wave-A rig/background/audio agents → wave-B scene agents → previews → Maya voices → render farm → edit).
Films: ramu_pond (1), kevit_screen_demons (2), captain_bubbles (3), kevit_pixelpur (4, finished 2026-11-01:
"Kevit & Naina: The Mask Demon of Pixelpur", 10:45, 1920x1080 — first 1080p film; user accepted 10:45 vs asked 10:00).

Lessons from film 4: Maya delivery runs much longer than the 0.075 s/char estimate (95 lines = ~413 s of speech), so
plan durations must be rebalanced from real takes (`projects/kevit_pixelpur/build/make_plan.py` rebalance: action
allowances fixed, dramatic holds shrink first) — record voices BEFORE final staging, budget ~4.3 s/line + action.
Maya style tags can be read aloud ("[whispering]" → "Whispering.") and "Psst"/"Us?" are TTS-unfriendly — check ASR
transcripts, reword. shotkit does not copy the plan's `post` into shots.

User preferences seen: wants strong moral lessons, engaging cinematic openings (asked for a crime-thriller cold-open
feel), "better storyline, bgm, dialogues". Asked for 1080p from film 4 on.

Film in progress (2026-11-03): "Ramu Kaka & the Mysterious Jungle", story in `projects/ramu_jungle/STORY.md`
(18 panels, 6:00). User writes "don't use blender" to mean no 3D/BlenderKit/live stage; the ToonStudio 2D pipeline's
headless Blender renderer is approved. Flow: Claude writes story → user makes the storyboard image → production.

**Why:** recurring series; each film reuses the previous film's pipeline pattern.
**How to apply:** clone the latest film's structure; avoid third-party IP (user asked for "Mario World" — built an
original platformer kingdom instead, since YouTube claims are a real risk); default new films to 1920x1080.
Machine: Apple M5, 16 GB RAM — a long-running macOS Virtualization VM can hold ~11 GB and push swap to 17 GB, making
Maya TTS (~8 GB peak) crawl; keep Blender to one process per agent.
