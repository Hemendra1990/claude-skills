---
name: more-than-a-smile-film
description: "Film 7 \"More Than a Smile\" (anti-bullying, tooth spots) - producer decisions and crew setup, started 2026-11-04"
metadata:
  node_type: memory
  type: project
  originSessionId: 75db2623-2c1c-41b2-b999-4a18cc9f05a5
  modified: 2026-11-04T08:32:42.051Z
---

Film 7 lives in `projects/more_than_a_smile/` (make_plan.py, STORY.md, AGENT_BRIEF.md, ms_kit.py, render.py),
cloned from the Ramu jungle pipeline ([[ramu-jungle-film]]). Producer's script + 44-panel storyboard
(`reference/storyboard.png`).

Producer decisions (2026-11-04):
- Names follow the SCRIPT, not the board (board swaps them): Aarav = hero with tooth spots, Rohan = teaser who apologises.
- Mumma and Papa BOTH wear spectacles.
- "Ramu kaka style" = same ToonStudio 2D voice-driven pipeline and look as film 6.
- Approved the parallel agent crew (wave A: cast-kids, cast-adults, bg-home, bg-school, props-motion, audio, voice).
- Script asked 8-9 min; measured 10:49 with voices (speech 88%); producer chose to KEEP 10:49 on 2026-11-04.
- Cast approved 2026-11-04 (Aarav kept as drawn, even though close to Kevit). Wave A done; wave B scene agents started.

- Producer also wants Hindi (2026-11-04): dubbed on the same picture via build/voice_hi.py + hindi_script.py; Hindi edit needs DYLD_LIBRARY_PATH=/opt/homebrew/lib for Devanagari shaping (no libass in ffmpeg).

**Why:** these choices are fixed for every later step of this film.
**How to apply:** keep the teeth identical in every shot (story rule 1); show cast sheets, then a 480p draft before
the 1080p final, as with [[kevit-channel-films]].
