---
name: cartoon-3d-long-skill
description: "New skill cartoon-3d-long (2026-11-09) - 5-10 min landscape 16:9 version of cartoon-3d-short; narrator + locked character voices with lip-sync, chapters, one approval gate, chunked render"
metadata:
  node_type: memory
  type: project
  originSessionId: 5d6deb06-c4c2-4d93-ba17-5865ebe7675a
  modified: 2026-11-09T17:42:47.847Z
---

User liked cartoon-3d-short and asked for a long-video version as a new skill (2026-11-09). Their choices: landscape 16:9, 5-10 min,
narrator + character lines (lip-sync), English default. Built at ~/.claude/skills/cartoon-3d-long (not yet committed or pushed).

Design: single director, no crew (film-studio stays for Kevit/Ramu/ToonStudio and crew runs; its description now points here).
One approval gate combining title/thumbnail idea, chapter outline + first-minute script, cast sheets, first-minute narration and
character voice auditions (film 8 lesson: hear voices before timing). Final 1080p, chunked render; plan_check before building.
Tested tools: make_character_voice.py (audition design voice -> lock as clone profile; POST /profiles kind=clone works), voice_cast.py
(multi-speaker, word check on squeezed takes ignoring numbers, pitch flag >1.5 st, --only/--bump re-roll), lipsync.py, gen_timeline_long.py,
plan_check.py, render_long.py (bundle once, 30 s chunks, resume, concat -c copy, mux). templates/vector3d = hedge code + LongVideo.tsx
(16:9 post sizes, lower-third captions tinted by speaker, chapter card) - rendered fine in a sandbox.
Not yet proven on a real long video: render-time estimate (5-7 min per video minute at 1080p) and retention targets are untested.
Related: [[great-hedge-short]], [[shorts-show-every-line]], [[film-studio]], [[film-voice-speed]].
