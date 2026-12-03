---
name: hapus-short
description: "2026-12-03 Hapus mango short (Konkan vs Valsad GI name fight): FINAL = first 2K, user declined v2; source holds unfinished v2 fixes"
metadata:
  node_type: memory
  type: project
  originSessionId: 248b94c1-9bf1-4538-a4aa-dbb3e9d87ccb
  modified: 2026-12-03T11:22:54.985Z
---

User picked "Mango fight" 2026-12-03 as the follow-up to [[rasagola-short]]. Pill-body ornate cast (new characters), Old pipeline, ElevenLabs Victor about 3.5 w/s. Mid-build the user asked for mostly wide colourful shots ([[shorts-wide-environment-shots]]).

**FINAL (2026-12-03, user: "I am good with the current one"):** `Videos/Shorts/2026-12-03/hapus-war/final/Why_Are_Two_Indian_States_Fighting_Over_a_Mango_{2K,phone,share}.mp4`, 1440x2560, 52.7 s, -14.1 LUFS, scorer 19/24 (misses: camera-move share, brightness and saturation above band, tail 0.24 s, narrator pitch). User watched 540p draft 1 and said "render 2K" before the independent visual gate reported (FAIL, 4 must-fixes, `~/hapus-short/qa/visual_gate.md`); they chose v2 then dropped it. Faults still in the cut: mango hides Albuquerque's face 48-52 s, Konkan orchard leafless at 27 s, "THE REAL ALPHONSO" caption, edge-on bird discs, clock labels garble at 26 s, drummer head cut at 5.7 s. Upload is the user's job; kit in `docs/YOUTUBE.md`; recheck GI application 1058 on search.ipindia.gov.in that day (news search 2026-12-03: no verdict). Playlist suggestion in the kit ([[channel-playlists]]).

**Source state:** builder A started v2 fixes (segA.ts, segA_world.ts, segA_kit.ts, tsc clean, never rendered) and Short.tsx caption now "REAL PHOTO: ALPHONSO MANGOES"; exact bundle of the delivered cut is `~/hapus-short/v1_bundle`. For a new short start from `elephants-bees/src/videos/hapus/` but expect those unfinished edits. `~/hapus-short/final_approved.sh` renders an existing bundle without re-bundling (it points at remotion-tmp/night_hapus_film_bundle; set B to ~/hapus-short/v1_bundle to redo v1); `final_v2.sh` re-bundles and writes `*_v2` names.

**Gotchas:** Victor reads "Farmers" so ASR (and likely ears) get "Fathers": respell "Farrmers"; "Hapus" respell "Haapoos". Alternative takes: `tools/takes.py <line> <seeds> [text]`, then `voice_rec.py --tempo 1.22 --skip-gen`, `tools/words.py`. Mango GLB leaf texture is RGB on black (no alpha): cut black in shader or canopies read dark. Birds as flat cards edge-on read as dark discs. A ship hull cross on white roundel read as Red Cross. Run the independent visual gate before sending a draft: this user approves drafts fast and then stops further fix rounds.

Sources in `~/hapus-short/`. Related: [[facts-primary-sources]].
