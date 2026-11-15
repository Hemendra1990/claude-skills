---
name: ramu-jungle-film
description: "Film 6 \"Ramu Kaka & the Mysterious Jungle\" — voice-driven 2D pipeline, 480p draft gate, crew lessons (2026-11-03)"
metadata:
  node_type: memory
  type: project
  originSessionId: fe7dad4c-78a0-421d-8509-eee4a37c7da9
  modified: 2026-11-03T08:18:29.530Z
---

Film 6 lives in `projects/ramu_jungle/` (make_plan.py voice-driven, render.py --draft 854x480, edit_ramu_jungle.py,
reactions.py, rj_kit.py; scene_SC01..SC18.py). Draft 480p delivered 2026-11-03: 8:22, 74 shots, 102 lines, speech 87%
of runtime, median voice gap 0.58 s. User loved the draft; 1080p final delivered same day (render.py --jobs 3,
~0.7-2 s/frame, ~1.5 h; 221 MB master + 720p phone copy at -b:v 330k = 25 MB).

User asks (this film, likely standing): keep voice gaps tiny ("music without voice doesn't feel good"), SFX for every
action, show a 320p/480p draft before the final export. "Don't use blender" meant no 3D/BlenderKit; the ToonStudio
2D pipeline (headless Blender renderer) is fine.

**Why:** these are the producer's quality bar for every future film.
**How to apply:** sound first — record Maya voices before staging, derive shot lengths from takes (lead 0.25 /
gap 0.18 / tail 0.3), narration over every action beat; draft at 480p (0.2-0.5 s/frame) before 1080p. Gotchas:
character z_order > 4 breaks depth; SFX tails cross cuts (mixer doesn't trim); white sheets under night grade turn
blue (use grade false/lamplit); wides at width > 16 make kids unreadable at 480p; synthesized human reactions sound
fake — record them with Maya voices (reactions.py). See [[kevit-channel-films]], [[cartoon-shorts-pipeline]].
