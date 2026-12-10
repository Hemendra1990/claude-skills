---
name: basmati-short
description: "Delivered 2026-12-05 (final C 17:52, D ~17:57; owner uploads at 18:15) - basmati rice short (Punjab vs MP GI fight), state-vs-state #5, all-Blender hybrid cast; v1 rejected (static, not word-by-word), finals use literal per-word inserts + whips, motion PASS 7.46"
metadata:
  node_type: memory
  type: project
  originSessionId: ee09407c-f986-4797-a9ac-f9ffe431464d
  modified: 2026-12-05T13:08:06.855Z
---

User 2026-12-05 `/cartoon-3d-short-v2`: "continue our series why states are fighting ... landscapes, trees, mountains, green
fields, vehicles and proper roads clearly visible, characters mix of everything we created, show me scenes before rendering,
environment has to be Blender with natural light in everything". The command was sent three times that day (two sessions
died); the second one chose the topic and wrote the kits, the third (15:26) found the work on disk and resumed it.

- Topic: "Why Are Two Indian States Fighting Over Rice?" (basmati GI: MP wants in, APEDA + Punjab oppose, SC 2 Sep 2021
  remand, still undecided). Earlier in the series: rasagola, hapus, Gir lions, KSRTC (2026-12-04, `~/ksrtc-short`,
  `Videos/Shorts/2026-12-04/ksrtc-war`; topic list in `Videos/Shorts/2026-12-04/STATE_FIGHT_RESEARCH.md`).
- Project (sources): `/Volumes/Learning/KevitChannel2DAnimation/Projects/basmati-war/` (BRIEF.md, RESUME.md,
  research/FACTCHECK.md, docs/SCRIPT_draft.md). Renders: `Videos/Shorts/2026-12-05/basmati-war/` (scene stills in
  `frames/scenes/`).
- Blender-only hybrid kit (reusable for the next state-vs-state short): `src/core.py` (EEVEE, one sun + sky + haze),
  `src/props/vehicles.py` + `hero.py` (decorated trucks, tractors, bus, van, combine, crane, giant sack, GI tag),
  `src/cast/` with one API `cast.make(id).pose().place()` for all styles: pill/animal/ink cards as sun-lit planes
  (PNG loops exported from `elephants-bees/src/videos/basmati/`), vinyl-chibi, mocap stickman, toon villagers. All 34 ids
  build (stick.py needed `view_layer.update()` before `root.pose`).
- Process note: the short was missing from memory, so a new session nearly restarted it with a new topic. Write the
  project memory as soon as a topic is chosen.

Related: [[rasagola-short]], [[hapus-short]], [[girlion-short]], [[procedural-blocks-rejected]], [[shorts-generation-mode-question]].

12-05 DELIVERED 17:01 (not uploaded by me; owner had a hard 18:15 publish time and said "dont wait for anything"):
`final/Why_Are_Two_Indian_States_Fighting_Over_Rice_1080.mp4` (1080x1920, 30 fps, 49.67 s, -14.0 LUFS) + 720p share, thumbs,
docs/YOUTUBE.md + REPORT.md. Voice ElevenLabs Victor, tempo 1.12, Punjabi + Hindi question lines. All 12 scenes real Blender
renders (4 builder agents, one set script each, `--film <scene> --fps 30`), EEVEE 8 samples at about 1 s/frame on the Mac, so a
15 fps safety pass plus a 30 fps pass fit in about 90 min.
- Skipped for the deadline: stills + cast approval, visual gate, scorer, 2K, listening to the audio.
- Motion gate FAIL: 0.73 on draft 2, 1.29 final (floor 5). Cause: wide landscape framing with small movers and slow cameras.
  Post punch-in cuts (`tools/moves.json` in `tools/assemble.py`) only added about 0.5. Next Blender short: stage big moving
  subjects close to camera in most shots and run motion_check on the first 15 fps scene, not on the finished draft.
- Other weak spots: asphalt about a third of frame in sack shots and S7; S8 30 fps frames 0-23 had a topiary over the lens
  (assembler stretches 24-133; delhi.py fixed, not re-rendered).
- Ask before deleting drafts/ and frames/.

12-05 17:01-17:57 REWORK under deadline (owner feedback in order):
1. v1: "no movement of camera ... word by word scenes and movement" -> 4 builders re-shot every scene in Blender with a new
   moving shot every 1-3 words (`frames/v2/<scene>`), assembler `tools/assemble.py` + per-word EDL `tools/edl.json`,
   joins = camera travel or 4-6 frame whip-pans. Motion 1.29 -> 7.58.
2. Final A/B: "forcefully showing roads and mountains, without actual meaning ... rice show rice, fight show fight, court show
   judge inside court, MP show people lifestyle, export show people loading onto the ship". Fix = 9 literal insert clips
   (`frames/ins/`: rice_close, fight, load_close, load_wide, court_judge, court_calendar, mp_life, mp_life2, punjab_life2) and
   an EDL that maps each content word to its THING. Final C 17:52 (motion 7.46, 14 % low, -14.0 LUFS, 49.67 s) sent;
   final D 17:54 = C + fixed loading close-up + Punjab life (motion 7.52 PASS).
3. "you have 30 more minutes, fix" (18:07) -> final E2 18:17 in `final/`: SFX re-timed per word (coins, gavel, ship horn,
   clash, calendar pages; EV table in audio/make_audio.py, v1 mix in audio/v1_backup), courtroom scales of justice
   (delhi.py; national emblem deliberately avoided), MP village re-shot without crop (mp.py, ins/mp_life_v2).
   Motion 7.48 PASS.
4. Owner on E2/E3 MP women: "what are they wearing, these looks very bad", then "the pot is not moving with the
   characters ... same scene is there for 2 times". Fixed by 18:37 = final E7 in `final/`: round brass kalash pots
   driven by the head mesh's world matrix every frame, saris with borders, legs hidden inside saris/frock (toon cast
   knees clip through long skirts when walking), second MP word shows the MP map. No verdict on E7 yet.
Lessons: toon villagers in saris/frocks clip at the knees when walking; head props must follow the head every frame;
never reuse one insert for two mentions of the same word; the owner checks costumes close up, so check a full-size
frame of every close cast shot before sending.
Lesson (also in [[shorts-show-every-line]]): plan the word -> literal-picture list BEFORE building sets; a camera move over
scenery is not a picture of the word. Audio never listened to; SFX cues still on v1 timing.
