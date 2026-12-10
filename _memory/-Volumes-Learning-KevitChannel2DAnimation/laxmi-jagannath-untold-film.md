---
name: laxmi-jagannath-untold-film
description: "Laxmi-Jagannath untold stories film (history-doc-3d, Odia, 11:58): 1080p master and kit done 2026-12-09, owner uploads; open wording decisions, guard setup that worked"
metadata:
  node_type: memory
  type: project
  originSessionId: add8992e-3291-4407-b865-ce983fd8d959
  modified: 2026-12-09T14:37:45.507Z
---

Project `Projects/laxmi-jagannath-untold`, renders in `Videos/Long/2026-12-09/laxmi-jagannath-untold`. Owner said "render the final. I am in a hurry" at Gate B (2026-12-09), so the 1080p master (718 s, qa PASS, -14.3 LUFS) was rendered from the draft as it stood, then the kit (YOUTUBE.md, CREDITS.md, SHORTS.md, thumbnails A and B, character sheets, THUMBNAIL_PROMPT.md) and the originality check (PASS). Owner uploads; nothing was uploaded. `final/chunks` (1.3 GB) was left until the owner has the master.

Owner asked for a sound designer and a guard agent that checks the video is correct and no character is sunk inside any object. What worked: stagers fix their own files; 4 Opus judges per part by looking (first/mid/last frame of every shot) after the machine pass; a second round on the fixed shots; then 2 editors on frame-audit sheets, a content guard (claims, source tags, picture vs FACTS MUST NOT SAY, ASR windows), and video-judge. The machine pass is about 70% false alarms (kneeling, crowds, seated), so judges must decide real vs false by looking. The frame audit caught what staging passes missed: a near-black night shot and a washed-out Milk Ocean.

Wording decisions left open (owner did not answer, film shipped as drafted): (1) video-judge wants the 1:51 hook answer re-voiced; declined because the proposed line is not in FACTS B4. (2) narrator caveats S117 and the researcher's guess near 10:10 (~12 s). (3) S117 "ଠକିଲେ" may be voiced as "ଅକିଲେ"; S411 "ବାସି ଦିନର" unsourced; S509 wording vs source "cannot share a seat". (4) Balabhadra reads female; name super? Also known: S110_1 Yama's crown does not touch the sand; S113_2 wave overlaps Markandeya; S417_3 umbrella pole near Balabhadra's face.

**Why:** these were judged choices that change the script or cost voice credits, so they are the owner's, not mine. **How to apply:** if the owner asks for the re-voice, use `--only <id> --bump` with a `say` field, rebuild timeline, mix, then re-render (only changed chunks). Reusable pieces and lessons are in `~/.claude/skills/history-doc-3d/assets/laxmi-jagannath-pieces/` and `references/lessons.md`; new voices and `lj_*` sounds are in the library. See [[gate30-under-25-owner-accepts]] and [[agents-optimise-the-checker]] for the same owner-decides and look-at-the-picture habits.
