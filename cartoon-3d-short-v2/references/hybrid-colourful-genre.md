# Genre: Hybrid colourful "state vs state" short (owner's liked genre, 2026-12-03)

Proven on three shorts the owner liked:
- **Rasagola** (Odisha vs Bengal). Published; 13K+ views in a day.
- **Hapus** (Konkan vs Valsad).
- **Gir lions** (Gujarat vs Madhya Pradesh). Hybrid cast of all six styles; the owner shipped it as final.

Owner's words: "make it hybrid of characters of all types we used, environment feature rich, make it cinematic, show different types of colorful assets". After shipping the Gir lions short: "this is one of the genre I liked".

## What it is
- **Topic:** a true "Why are two Indian states fighting over X?" story, where X is a food, animal, place or name with a real dispute (GI tag, court case, census). Both sides get equal dignity, and it ends on a question in both languages ("Whose X is it?") with TEAM A / TEAM B buttons.
- **Look:** a flat-colour, pattern-rich, ink-outlined three.js world (InkPass) inside Remotion. Bright saturated daylight, festive and crowded: toran, rangoli, kites, marigolds, carts. Each state has its own palette and music colour.
- **Cast:** a HYBRID of every channel style. Each style has ONE story role, so the mix reads as intentional, not random. Never swap roles inside a film.

| Style | Role (Gir lions example) | Kit |
|---|---|---|
| A. Pill-body ornate cards | the two LEADS (one per state) + both crowds | `src/videos/girlion/cast_pill.ts` (+ `pill.ts`, `cards.ts`) |
| B. Vinyl-chibi 3D | experts: scientists, vets, officials | `cast_vinyl.ts` (from `rootbridge/cast/vinyl_cast.ts`) |
| C. Classic mocap stickman | reporters + lawyers rushing (run/sprint/talk clips) | `cast_stick.ts` (`public/gangasagar3d/cast`) |
| D. ToonStudio / Ramu sprites | village families (with dignity) | `cast_sprite.ts` (cartoon/assets/characters) |
| E. Hand-inked cel | a flashback (court 2013), generic judges | `segC_ink.ts` (inkcel kit) |
| F. Bold vector animal cards | lions, cubs, cheetahs, chital, peacocks, buffalo | `cast_beasts.ts` (girvote `quad()`) |

All of these live in `elephants-bees/src/videos/girlion/`. `CAST_API.md` documents the one call pattern for every style (`makeX(id)` in build; `pose(name, t)` then `place([x,y,z], cam)` every frame), and `GirlionSheet.tsx` shows all six styles in one frame. Copy that folder to `src/videos/<slug>/` for a new film and replace the ids and poses.

## Team (subagents, all Opus; about 5-6 h wall time)
1. **Fact-checker:** primary sources only (judgment PDFs, PIB, papers). Wikipedia is a pointer only. Writes `research/FACTCHECK.md` with the end-card headlines and the Commons photo.
2. **Cast builder:** new ids per film (two leads + crowds per state + experts + animals), cast sheets plus `lineup_world.jpg` (all styles in one world). Show the sheet to the owner (the cast approval gate).
3. **Three shot builders (A/B/C):** each owns a time range (`seg<A|B|C>*.ts`) and works from one `BRIEF.md` (template: `~/girlion-short/BRIEF.md`) and `shots.md` (46 shots, about 1 s each, "way in" column).
4. **Sound agent:** `audio/make_audio.py` from hapus/girlion: per-state music colour (garba/shehnai vs nagadiya/bansuri etc.), real SFX at every action, −14 LUFS, true peak ≤ −1.2 dBTP.
5. **Coordinator (you):** voice (ElevenLabs Victor tempo 1.22, `[gu]` / `[hi]` lines), captions, master `Short.tsx` (hook title, captions, end card), drafts, motion gate, 2K, thumbnails, docs.
6. **Independent visual reviewer:** a NEW agent every round, which never sees the earlier rounds. At most three rounds.

Scripts to copy from `~/girlion-short/`:
- `voice_rec.py`, `tools/words.py`
- `draft.sh N` (540p + motion + contact sheets), `final.sh` (2K + phone + share), `motion.sh a|b|c`
- `tools/thumbs.py` (clean 3D frame from a no-overlay entry `src/girlion-thumb-entry.tsx` plus PIL English text; PIL here has no raqm, so put Indic text only inside the 3D frame)

## Rules the reviewers enforced (put them in BRIEF.md from day one)
- **India maps and globes:** the official boundary (`india.json`, DataMeet; the whole of J&K + Ladakh), and the NEIGHBOURS DRAWN AS LAND (`segC_world.json`, Natural Earth `_ind`). Sea only in the oceans. This covers EVERY map, including props such as a courtroom wall map. Two review rounds failed on this.
- **Nothing that reads as dead:** sick animals breathe, eyes half open, a vet treats them; a number board carries the count. A "what-if" petrification must be opaque stone, never a grey see-through ghost.
- **No gavel in Indian courts:** the judge raises the signed order. Judges are generic, with no names.
- **Literal numbers:** a big count ("1,500 families") needs a drone shot of a big crowd, not about 15 people. A number board must show the full number at the word.
- **Vehicles:** a trailer is hitched to its truck. Paint out brand badges such as WRANGLER in code.
- **Framing:** wide-first (a person at most 35 % of frame height). Captions sit at y 68-80 % and faces stay out of that band. The hook title sits in the top 20 % in clear sky. No trunk or object filling more than 25 % of a glide shot.
- **Signs:** only the allowed words listed in `shots.md`, checked for Indic vowel marks (कूनो lost its ू on a small sign).

## Gates and expected numbers
- **Motion (540p drafts and the final):** PASS (Gir lions: 17 % low seconds, mean 5.24).
- **`score_short --bands katoon`:** 15-19/24 is normal for this genre. Brightness and saturation sit above the band on purpose (the colourful look). The owner accepted rasagola at 16 and hapus at 19, despite the 22/24 floor rule. Do not chase the audio misses with a remix: Gir lions went from 16 to 15.
- **gate30:** narration ASR scores about 0.86 because of the Gujarati/Hindi lines (expected, not a blocker).
- **Visual:** budget three rounds. Fix real blockers (maps, dead-looking animals); give the owner a ship-or-fix choice after round 3.
