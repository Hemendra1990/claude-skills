---
name: washington-1814-long
description: "Long doc 3 (started 2026-11-29) \"The Night Britain Ate the President's Dinner\" - 1814 burning of Washington, owner's own stickman cast improved, strictly three.js, <10 min, ~/englandusa-long; at owner gate"
metadata:
  node_type: memory
  type: project
  originSessionId: 684910a5-7b87-449a-b74e-3d21e8322a15
  modified: 2026-11-30T01:04:41.699Z
---

User asked for "most engaging England vs USA facts story" long video, under 10 min, STRICTLY three.js fully 3D (Blender only if three.js draft fails), ElevenLabs, characters speak during narration, their own stickman-style .blend characters (~/Downloads character_*.blend, custom 65-bone rig + mouth shape keys) made better. Pasted retention rules (hooks/open loops, pattern interrupts, Zeigarnik, payoff, stakes, sensory, emotional arc, polarizing take, identity triggers, comment prompts) are mandatory.

Folder ~/englandusa-long. Scout pick A (32/35, TOPICS in ~/doc-topic-scout). Packaging primary "The Night Britain Ate the President's Dinner" (goblet drinker = Lt James Scott, NAVY BLUE coat, not red). FACTS.md 80+ claims; script v2 after retention-doctor + independent fact check (C1 broadside wording, X1 Colonial Marines number dropped, etc.), ~9:33 est, 20 character lines (16 verbatim, 4 DRAMATISED-labelled). build_doc.py is the single source for doc.json + SCRIPT.md. Cast: cast/cast_1814.blend, 19 chars, cast_sheet.jpg (owner style, 1:4.5 head, visemes). PRODUCTION_PLAN.md: 11 sets, 79 shots; set "look": "none" on three.js seqs (doc_compose cg grade double-grades); no Bhopal sat/sharpen values.
Voice audition reel voice/VOICE_AUDITION_REEL.mp3 (narrators Victor/Jesse/Langston/David/Cedric-British; Jennings Brian/Chris; Dolley Matilda/Bella; Scott Lord Alistair/Giles; Key Eric/Russell). ElevenLabs 117.6k credits left 2026-11-29.
Gate copies: cartoon/projects/englandusa-long-gate/.
**Status 2026-11-29 ~22:00:** shown to owner at gate (script + cast + voices + plan); waiting for yes. Biggest risk: owner rig animation in three.js unproven (A-pose, 3 spine bones, finger CTRLs lost in GLB).
Related: [[long-doc-pipeline-v2]], [[stickman-3d-cast-approved]], [[threejs-rendered-look]], [[voice-picks-by-ear]], [[character-approval-gate]].
2026-11-30 ~01:00 draft v1 (480p, all three.js) sent. Independent review 7/16 (quit ~0:40). OWNER notes: (1) opening scene boring, (2) pen grip + writing wrong, bad camera angle, (3) holding/reading a sheet wrong + angle, (4) ships and water look bad, (5) characters inside objects (e.g. 5:11 gunners inside fort parapet). Lessons: frame 0 needs faces + action, not a still table; every hand-prop action needs a real grip and a 3/4 camera; run an automated character-vs-set intersection check on every shot before showing; water/ships need real models + wave shading. Fix round v2 running (shots + world agents).
2026-11-30 02:45: v3 DONE overnight - out/FILM_1080_v3.mp4 (1080p, 553.58 s, -14.1 LUFS, TP -2.4), phone copy + MORNING_REPORT.md in cartoon/projects/englandusa-long-gate/. Originality PASS. Ships = CC-BY Sketchfab mixmamo.studio models + Estuary water. doc_compose: use --quote-lower-cg (cache key ignores the flag -> delete chunks when toggling). Shots code elephants-bees/src/videos/englandusa3d/shots (EUH-<id> 1080p, scripts/englandusa3d-shots.mjs --hd, englandusa3d-check.mjs intersection audit). Awaiting owner: three.js good enough or Blender for outdoor scenes; then Gate 8 kit.
**2026-11-30 FINAL: owner "i like it. stop anymore modification".** FILM_1080_v3.mp4 is the master, all three.js (no Blender). Do NOT touch shots/edl/mix again. Open: Gate 8 YouTube kit (YOUTUBE.md, 3 thumbs, description, chapters, CC-BY block, Jennings photo credit, ElevenLabs Music Creator-plan terms flag) only on owner's yes; nothing uploaded. Lesson: toy-diorama outdoor look + dark night shots were accepted by owner, three.js stickman doc look is good enough for long docs.
