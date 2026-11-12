---
name: royalty-free-music-credits
description: "Films need real royalty-free / no-copyright music (Indian village feel), not synthesised score; credits and licences go in the film's YOUTUBE.md"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 588129c9-641a-463c-b9c1-f8c11071b630
  modified: 2026-11-11T18:53:10.891Z
---

On 2026-11-11, during the Kevit 1987 rework, the user wrote: "Please try to use Royalty Free Music - No Copyright Music for showing Indian Village. Otherwise it doesn't feel good. Make sure to write the credits and everything in the YOutbe.md file." Earlier the same day they called the numpy-synthesised score and effects "dead" and asked for "old background music" and "better BGM and SFX".

**Why:** synthesised music and effects read as lifeless; the films are monetised on YouTube, so every recording needs a licence that allows that and the credit text ready to paste.

**How to apply:** Use recorded tracks and effects with a checked licence (CC BY with attribution, CC0, public domain; no NC, no SA, no film songs). For this film they sit in `kevit_1987/assets/audio/` with `manifest.json`; `src/sound.py` writes `out/audio/credits.json` from what the mix used and `src/youtube_kit.py` puts the credit lines and licence table in `out/YOUTUBE.md`. I cannot hear the mix: say so, and balance by measurement. Related: [[film-quality-bar]].
