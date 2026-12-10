---
name: simulia-hooch-film
description: "Simulia hooch history-doc-3d film (started 2026-12-09) - two Odia narrators, ending song made by owner elsewhere, never ElevenLabs"
metadata:
  node_type: memory
  type: project
  originSessionId: e7c41435-1d32-4bcb-ac00-81b4427466d7
  modified: 2026-12-09T03:48:20.637Z
---

Film in `Projects/simulia-hooch/` (renders in `Videos/Long/2026-12-09/simulia-hooch/`), recent Odisha news, characters must speak.

- Narration uses both Odia narrators: Jo4sNJcZ2xDxgfXsxY76 (female) and nTpIY8o0MLuLkZBartqh (male).
- Cast look, owner 2026-12-09 with a sheet of black-ink doodle avatar faces: "please try to use these characters in the video". The sheet was a watermarked stock preview, so we drew our own in that style (`web/src/cast/looks.js` `CAST_STYLE`: "full" black and white, "head" coloured clothes). Owner then rejected black-and-white bodies ("please wear them colorful dresses"): now "head", doodle faces with bright clothes.
- Ends with an Odia message song to society. Owner, 2026-12-09: "for the song, I will not use elevenlabs, please dont use that. I will generate somewhere else". Lyrics are in `docs/SONG.md`; the owner supplies the audio.
- Liquor pouch: owner asked (2026-12-09) for a coloured pouch printed "ଦେଶୀ ମଦ" (desi mada). Yellow/red, generic label, no brand (`web/src/cast/pouchart.js`). Daughter line S201 changed to "who made this pouch is not written" and re-voiced, since the old line said nothing was written. Opening narration "pouch with no name" still holds (no maker name).

**Why:** explicit owner choice for the song only; narrator voices stay ElevenLabs as the owner asked.
**How to apply:** call no ElevenLabs service on the song (no generation, no transcription for timing); time its lines locally. Live news: re-check toll and arrests on upload day. Related: [[history-doc-3d-skill]]

Status 2026-12-09: Gate B round 2 passed ("looks good render final"). 480p reworked to 7:27 / 160 shots (voice x1.12 narration, x1.06 dialogue via `tools/pace.py`, `story.json` `pace`, `splitShots`, new sound design, 9 picture fixes). 1080p master `Videos/Long/2026-12-09/simulia-hooch/final/simulia-hooch_1080p.mp4` (733 MB, QA PASS, -14.3 LUFS) rendered; originality check PASS; kit in `docs/` (YOUTUBE.md, CREDITS.md, SHORTS.md), thumbnails A and B and ref sheets in `thumb/`. Nothing uploaded: the owner uploads. `final/chunks` stays until the owner says delete.
- ElevenLabs sound-effects only (about 5,300 credits, 117 clips); no ElevenLabs on the song. Music beds are synthesised locally or library cues.
- Reusable pieces saved in the skill: `~/.claude/skills/history-doc-3d/assets/simulia-hooch-pieces/` (README lists them); lessons appended to `references/lessons.md`; library voice role `mother` added. Details of the slow/boring fixes: [[film-slow-boring-fixes]].
