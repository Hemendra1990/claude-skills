# Pieces from the Laxmi-Jagannath untold film (2026-12-09, Odia, 11:58, 184 shots), not wired into `assets/template/`

Why separate: `cast/draw.js` and `looks.js` here carry many additions on top of the template (held lotus, veena, ladle, boon hand, Lakshmi/Yama/Shandilya looks).
Nobody compared them with the Kanchi-style template cast. Copy a piece over when a film needs it, then look at a cast sheet.
Already copied into the template: the back-view `topknot` in `cast/draw.js`, the `top` shade option in `web/thumb.html`.

| Piece | What it gives |
|---|---|
| `web/src/sets/pralaya_flood.js` | storm-on-open-water state and Milk Ocean state (`set.state(1,{veil})`, `set.wave` with `amp`/`foam`) |
| `web/src/sets/nila_hill.js` | blue hill, gold sand, banyan with roots hung under the real canopy, round pool, platform, sandstorm state |
| `web/src/sets/temple_kitchen.js` | rows of hearths and clay pots, dark smashed-pot state, moonlit override |
| `web/src/sets/shriya_house.js` | dung-washed yard with rice-paste lotus and footprints, mango leaves over the door |
| `web/src/sets/gold_palace.js` | gold walls, coral pillars, carved screen, hearth court, dining hall, gate, inner chamber |
| `web/src/cast/draw.js`, `looks.js` | props (lotus, veena, ladle), `boon` hand, looks for deities (no speech), Brahmin family, villagers |
| `web/src/shots_examples/*.js` | worked staging: flood/Milk Ocean, hill, kitchen, court, Shriya's house, gold palace, finale, frame story (veranda); `*_x.js` are the helper props. Read, do not copy blind |
| `tools/sound/*` | cue sheet, `gen_list.py` (82 clips, how each was made), ElevenLabs batch, trims, bed EQ, ASR check of the mix (`asr_mix.py`), level measure |
| `GUARD_BRIEF.md`, `GUARD_BRIEF_R2.md` | the briefs given to the sinking/floating judges (round 1, round 2 on the fixed shots) |

Sounds are in the library as `lj_*`; new voices are in `Library/doc3d/voices.json` (`or`).
