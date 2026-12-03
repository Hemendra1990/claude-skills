---
name: panchalingeswar-short
description: "Short on Baba Panchalingeswar (Balasore), cinematic, ODIA narration via ElevenLabs eleven_v4 lang 'or'; started 2026-11-21, folder ~/panchalingeswar-short"
metadata:
  type: project
---

User 2026-11-21: "/cartoon-3d-short ... Baba Panchalingeswar In balasore. Make it cinematic. The voice I want is in Odia only. Find the better Odia voice in Elevenlabs".
Odia overrides [[shorts-language-english]] for this short. Voice engine = ElevenLabs (named in the request).

- ElevenLabs: only eleven_v4 / v4_turbo list Odia ('or'); library has 8 Odia-native voices. Audition reel (11 voices, same 34-word Odia text, 900 credits):
  `~/panchalingeswar-short/voice_audition/odia_narrator_reel.m4a` + `.txt` index. All 11 word-perfect on Scribe.
- faster-whisper has NO Odia. ElevenLabs Scribe v2 (`speech_to_text.convert(model_id="scribe_v2", language_code="or")`) transcribes Odia exactly and cost 0 credits -> use it for word check + word timings (captions).
- Raw v4 Odia pace ~1.8 words/s (Odia words are long): plan ~110-130 words for 55 s after gap squeeze/tempo.
- Meshy balance 1 credit on 2026-11-21 (temple model needs ~35).
- Trend evidence: research/TRENDS.md (Panchalingeswar = real-footage Shorts 100-470k, no animated story).

- User answers 2026-11-21: narrator = **K Riya Rao Epic Mythology** (OnEBeQazKx29cIsjC5EQ, Hindi female voice speaking Odia; user: "I like this voice"),
  pace = natural cinematic (no tempo-up, pauses squeezed), Blender = Colab L4, temple assets = user-supplied Sketchfab CC BY 4.0 GLBs in ~/Downloads
  (shivalingam.glb by Prakash.G, obj_nat_rock_01.glb by SaschaHenrichs, realistic_europan_tree.glb by BB ARTS, realistic_trees_pack_of_2_free.glb by
  Nicholas-3D; credit all in YOUTUBE.md); "For waterfall create it in Blender".
- Facts: SCRIPT.md table. Payoff = OTV 16 Aug 2026 "Panchalingeswar Temple in Odisha shut indefinitely; 4 priests stranded amid rising water levels" (+ OMM 17 Aug).

- Voice LOCKED 2026-11-21: `voice_el/take2/voice.wav` 61.42 s, 13 lines, 117 words (natural pace ~12 chars/s; first take 64.7 s trimmed),
  tool `tools/voice_el.py` (per-line v4 gen with prev/next text, Scribe match >= 0.95, squeeze 0.08 s, -16 LUFS, Scribe word timings -> words.json).
  Gotchas: one Odia take was transcribed as BENGALI script (match 0) = accent drift, regenerate; question lines pitch up 4-6 st on every seed (accepted).
- Builders (background agents) started ~08:00: cast (`cast/`, ids pl_*, Colab kevit-panch-cast) and world (`world/`, elephants-bees src/videos/panch,
  Colab kevit-panch-world). Brief: BRIEF.md. End card: endcard/ (Commons photo + SOURCES.md). YOUTUBE.md draft with all credits.

- shots.md (S1-S13, 1848 frames = 61.60 s, 5 hard joins) + voice_el/take2/captions_words.json (script spelling aligned to Scribe times;
  Scribe spells some words differently, so never caption from words.json directly). Sound agent started ~08:10 (audio/panch_audio.py, Thanjavur mix).

- Cast built ~08:50 (19 pl_* ToonStudio chars, 360 sprites, cast/sheet1_cast.jpg + sheet2_leads.jpg; rendered on the Mac, Colab busy).
  Banasura = 12 extra arm chains inside the puppet (own bones/layers). Coordinator 1:1 review sent back: Sibu's hook lie pose floated like a
  plank (must lie flat ON the rock), Banasura crown off-centre + namaste not palm-to-palm + blob moustache.

- 08:53 fixes landed and verified at 1:1 (cast/fix1_compare.jpg): Sibu lies flat on the rock, Banasura crown centred, palm-to-palm namaste,
  eyes closed in prayer, curled moustache. Sheets reopened for the user; waiting on cast verdict + world builder's in-world frames.

- **CAST APPROVED by the user 2026-11-21** ("yes, cast approved, go ahead"), plus: "In Panchalingeswar people search for lingas under water
  so that scene should be included" -> shots.md S4 rewritten as a full search scene (row of devotees lying on the rock + underwater hands
  groping round the five lingas). Gate passed: render 2K directly, no more approval.
- World builder first pass ~09:40 (local Blender; Colab L4s busy with another session): GLBs world/glb/, code elephants-bees src/videos/panch,
  stills world/stills/. Review sent back: lingas read as dark blobs, wedding-cake pidha roof, dark aerial + small waterfall, disc garlands; sheet 3.

- Sound DONE ~10:10: audio/mix.wav (exact 61.60 s, -14.0 LUFS verified, LRA 2.2, voice 12.4 LU over music), synthesized score, Commons
  recordings (CC BY credits copied into YOUTUBE.md, full list audio/CREDITS.md). Keys: thunder f1397, gate f1481, slip f729.
- World builder resumed with fixes + sheet3 + full build/2K render instructions (it renders, scores, motion-checks; coordinator runs visual gate).

- 2K draft 2 (10:10) scored 19/24: misses camera move 30.4 % (builder), voice gaps 4 (the counting pauses at 0.22 s), bed transients 1.9
  (sound agent's own estimate 4.1 did not hold on the muxed file - always verify with score_short on a mux), plus allowed bed + pitch (Riya 243 Hz).
  Gap fix: line 5 squeezed to 0.12 s and time-stretched (atempo 0.923) to keep its length -> 0 gaps, later timings unchanged; captions re-timed.

- 2K v-final-1 10:43: 22/24 (only bed 12.2 + pitch 243 miss), camera move 35.7 %, motion pass; final/panch_2k.mp4 + phone + share.
  Visual gate round 1 (qa/gate1, independent reviewer running). Coordinator-confirmed at full size: ghost of Sibu's card seen through the
  water surface from below (21.8 s), "Rudra" beat shows only mandap paving (46.9 s), giant beige blob rock at lens + stretched vertical
  streak bands at frame bottom (19.4, 41.1 s), wish-line frame has a pink saree card at the lens and no searching row.

- Gate round 1 FAIL (reviewer verdict + coordinator check): full list qa/visual_gate.md (7 must-fix incl. water-box streaks, two-arm
  mannequin hand underwater, ghost through surface, Rudra beat on paving, unreadable search scene, dark underwater frames). Sent to builder ~11:00.
  Lesson: a three.js water VOLUME seen from the side/below makes streaks + ghosts; a 2D card arm needs ONE continuous cast-style arm under water.

- Round 2 2K 11:50: 22/24 (bed + pitch only), motion pass, brightness 0.65; builder fixed all 7 must-fix (water surface opaque from below,
  per-person sprite forearm+hand under water, 6-devotee search row, Rudra falls). Left: no visible lightning bolt, storm gate shots dark
  0.32-0.40, flood never climbs the steps, low pass over the red roof at 11.3 s, some duplicate faces. Gate round 2 reviewer started (qa/gate2).

- Gate round 2 FAIL (~12:10): round-1 items cleared; new must-fix: under-water hand sliced at the surface (floats), lying cards read as
  sideways upright cards from water level (shoot perpendicular), duplicate faces, daytime priests shot inside the night storm, flat Rudra
  sheet, 4 frames < 0.58. Sent as round 3. Lesson: 2D lying cards only work seen side-on; billboard limbs cut at a water plane read as floating.

- Round 3 2K 12:37: 22/24, motion pass; gate round 3 FAIL on 3 phone-visible items (1-frame pillar pass-through f1693, 5.3 s face hold,
  arm gap above waterline) + should-fix (glassy lingas, fall seams, rain on calm line, end-card headline 1.3 s). Round 4 sent ~13:00.
  Lesson: scan every frame for near-solid frames (std V < 0.12) - a single camera-in-pillar frame passed score + motion + blink.

- 2026-11-21 ~13:10 USER: "stop round 4" -> builder agent stopped before its render; no processes left. final/ still holds the ROUND-3
  outputs (12:37 2K 22/24 + phone + share). src/videos/panch may hold partial unrendered round-4 edits. Round-3 gate faults still open
  (qa/visual_gate.md "round 3"). Waiting for the user's next instruction.

**How to apply:** next = facts (research/), script, cast gate + voice pick + pace + Blender host. Related: [[voice-engine-question]], [[voice-picks-by-ear]], [[lingaraj-short]].
