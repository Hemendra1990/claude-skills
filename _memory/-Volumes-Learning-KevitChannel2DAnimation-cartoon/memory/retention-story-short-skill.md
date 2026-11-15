---
name: retention-story-short-skill
description: New skill (2026-11-05) from a measured re-study of the reference channel Ricks Clips; layered over cartoon-3d-short with a script linter and video scorer
metadata:
  type: project
---

The reference channel behind cartoon-3d-short is Ricks Clips (@RicksClips3000). On 2026-11-05 the user asked for a skill to make videos like it, not realising (or not saying) the existing skill came from the same channel, so `~/.claude/skills/retention-story-short` was built as a layer on top rather than a replacement. It owns script formula, staging targets, `scripts/lint_script.py` and `scripts/score_short.py` (venv ~/.cache/retention-short-venv via scripts/setup.sh). Evidence: references/STUDY.md.

Baseline: reference scores 17/20 leave-one-out; our goat, lemon, calf and whale shorts score 4-7/20. Biggest gaps: 34 hard cuts vs 2, camera movement 12 % vs 40 %, narrator 88 Hz vs 196 Hz, 1.5 s tail vs 0.3 s, no late reveal in any of our 4 scripts.

**Why:** the base skill's "hard cuts on big jumps" and "visual button after the voice" drifted from the reference.
**How to apply:** start new shorts from this skill. User approved on 2026-11-05: captions on, reference music level (bed about 19 LU under voice), brighter narrator. Locked VoiceStudio profile ca2b8a4d "Shorts Narrator Bright Locked (EN)" (design voices re-roll the speaker per generation, so a clone of our own clip is required).

Results 2026-11-05: lemon v2 16/20 (~/lemon-juice-short-v2, comp Lemon2Short); The Rats With No Tails 18/20, 0 hard cuts, 51.4 s (~/rat-tail-short, comp RatsShort, src/videos/rats is the template: one connected doll-house world, word-anchored beats). The scorer cannot see art quality: reference frames are still far richer, so report that gap and do not treat a score as proof of quality. Neither video is published yet, so no retention evidence exists. Related: [[cartoon-shorts-pipeline]], [[shorts-delivery-rules]], [[shorts-characters-and-voice]].

Version control: skills live in ~/.claude/skills, pushed 2026-11-06 at the user's request to PRIVATE GitHub repo Hemendra1990/claude-skills (main). The user chose to include the reference study frames, so the repo must stay private. Tracked: cartoon-3d-short, retention-story-short, film-studio, retention-long-video, mem-audit, graphify, _agents/ (copies of the 24 film-* agents; re-copy after editing an agent). README has install steps. Video code and story sources are in elephants-bees (branch calf-short, no remote).

Art upgrade 2026-11-05: wide lens inside rooms plus painted surfaces (templates/artkit.ts, references/art_direction.md) gave the biggest visual jump; final ~/rat-tail-short/The_Rats_With_No_Tails_v2_2K.mp4, 20/24 (24-check scale, reference median 20). How the reference channel really works is unconfirmed; the user believes three.js + Remotion. Next art gap: modelled hero props.

Ganga water short (2026-11-05, final 21/24 with the approved vector cast, unpublished): ~/ganges-water-short, comp KingsShort = src/videos/kings, sources in elephants-bees/stories/ganges-water-short. Rolls-Royce garbage truck story rejected: no primary evidence. Facts in SCRIPT.md.
