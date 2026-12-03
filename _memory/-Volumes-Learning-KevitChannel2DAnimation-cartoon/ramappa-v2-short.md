---
name: ramappa-v2-short
description: "Ramappa short v2 (2026-11-28): outside+inside temple, BLOCK-AVATAR cast (user's Roblox-style prompt, generic, no IP), ElevenLabs voice, Old pipeline, 9:16, Colab G4 else 3x L4; folder ~/ramappa-short-2"
metadata:
  node_type: memory
  type: project
  originSessionId: 2eca6051-1552-42fc-b31f-c5c74a6a60bf
  modified: 2026-11-28T05:14:13.569Z
---

User re-asked Ramappa 2026-11-28 ("better script, show temple inside and outside"). Answers: Old pipeline, ElevenLabs (no VoiceStudio), pace 1999,
Colab G4 preferred else L4 x3, cast = block avatars (their pasted prompt: cylinder heads, block bodies, flat face textures, hair/clothes layers,
one-word centre captions with red keys, first-person VO, no lip-sync, cuts 1-2 s). Format = 9:16 Short ~70-80 s with THEIR 15-shot treatment
(brick float -> temple reveal -> aerial -> enter hall -> pillars/dancers/ceiling -> underground sandbox cutaway -> climb to brick tower -> kiln ->
microscopic pores -> UNESCO -> sculptor -> callback float + temple reflection).
Folder `~/ramappa-short-2` (SCRIPT.md, voice/voice.txt 176 words lint clean). v1 = `~/ramappa-short` (clay cast, procedural temple.py GLB).

Facts: user's correction table applied (qualify sawdust "experts think", no 1/3-1/4 number in VO, ceiling = "stories from the old Hindu epics"
not Ramayana, no "taller than a house", name = "Locals say"). Pillars 4 dolerite ~15 ft round a circular rangabhumika (Wikipedia/Gullapalli, secondary).

Constraints found: Meshy balance 1 credit (resets 2026-12-10) -> no Meshy temple; Sketchfab has NO downloadable Ramappa model (checked
ramappa/rudreshwara/kakatiya) -> temple built procedurally from v1 temple.py + photos, extend with interior. ElevenLabs needs venv:
`~/.venvs/eleven/bin/python` (python-dotenv + elevenlabs installed 2026-11-28), 131,000 credits left.
Gates owed: cast sheets approval, voice audition by ear (ElevenLabs English narrator), temple accuracy vs reference photos.
Related: [[ramappa-short]], [[zackd-3d-shorts-skill]], [[voice-picks-by-ear]], [[character-approval-gate]], [[meshy-monuments]].

**Progress 2026-11-28:** cast v1 of 8 block avatars built (`~/ramappa-short-2/blender/avatar.py`, `faces.py`, `cast.py`, `sheet.py`; sheets `cast/CAST_front.jpg`, `CAST_3q.jpg`, `cast/r6/sheet3_expressions.png`). Face = PIL decal on arc strip over cylinder head, 7 expressions, swap via `set_face`. Waiting on user cast approval + ElevenLabs voice pick. Next: temple exterior/interior in Blender, cutaway, kiln/pores, Colab render.

**Voice LOCKED 2026-11-28:** user chose ElevenLabs voice `zfc8CJQpe8Kqyl0vvCzo` = "Mike - 2D & 3D POV/Storytime" (American male, professional library voice). Recorded 13 lines via
`~/ramappa-short-2/voice/record.py` (eleven_v4, seed 512, stability .5, lang en), assembled with a local copy of make_voice.py (`--skip-gen --gap 0.12`):
`voice/voice.wav` 58.1 s, -16 LUFS, 173 words (2.8 w/s native, no tempo change), `words.json` + `lines.json` for timing. ~1,000 credits per full take.
4 set builders launched (exterior / interior / underground / workshop) writing `~/ramappa-short-2/sets/*`; contract in `CONTRACT.md`.

**Real assets search 2026-11-28 (user asked "get actual model assets from sketchfab or polyhaven"):** the ONLY real Ramappa 3D model on Sketchfab is
"Ramappa - Ramalingeshwara Temple, Telangana" by **Sthapatya** (uid 262417e45982437aa8b8e8eb54be89db, 6.2M faces photogrammetry, **NOT downloadable**, no licence)
-> needs the author's permission (user would message them). Other Kakatiya hits: Warangal Fort Gateway (not dl), Kakatiya Thoranam (CC-BY dl, downloaded).
Downloaded CC-BY to `~/ramappa-short-2/assets/` (credit in YOUTUBE.md, `CREDITS.md`): Nandi Bull (danielpett, 1M faces: decimate), Kakatiya Thoranam (vncv),
Brass oil lamp (Akhil JM). Poly Haven has NO temple models; fetched CC0 2k textures red_sandstone_wall, brown_mud_dry, castle_brick_02_white, brick_wall_001 (`assets/ph/tex`).
Sketchfab API tip: signed download URL must be fetched WITHOUT the Authorization header (else S3 "Only one auth mechanism").
Exterior set DONE (builder report + my check): `sets/exterior/` stylised match ok; weak: tower plain, trough reflection shows roof (lake view reflection is clean).

**RENDERED 2026-11-28 ~13:45 (user said draft "looks very good"):** `~/ramappa-short-2/Why_This_Temple_Floats_Ramappa_2K.mp4` (1440x2560, 30 fps, 60.6 s, 87 MB) + `_share.mp4`; YOUTUBE.md written.
Pipeline that worked: 4 parallel set-builder agents (exterior/interior/underground/workshop) -> each keyed its own shots + `render_shots.py --res 2k` -> ONE Colab L4 (G4 + 2 other L4s refused "Service Unavailable") rendered all 1,740 frames in ~65 min
(1.4-4 s/frame) -> VM converts PNG->JPG q95 (`tools/vm_convert.py`) -> two parallel pull loops (`tools/pull_loop.py SES MOD REM`) -> `frames_all_2k` symlinks -> finish_short.py (one_word captions key added to the skill script) 92 s.
Audio by an agent: original synth score + library SFX, -14 LUFS, voice 11.9 LU over music (`audio/ramappa_audio.py`).
GATES (honest): score_short 8/24 (misses: 18 hard cuts [user asked cuts every 1-2 s], voice gaps>150ms 12, voiced 87 %, voice over bed 12.5 dB, pitch 138 Hz [ElevenLabs Mike], ART flat areas .27/detail/colour, brightness, saturation); motion_check FAIL mean 3.98 (min 5), 44 % low seconds (max 45).
Low-motion seconds: 4-7 tower/aerial, 21-24 ceiling, 26-28 dig, 32-37 tower rise+balance, 49-54 pullout, 56-60 lake+end card. blink_scan: 0 full-frame, 10 lower-half windows = chisel sparks (intended).
Not run: independent visual gate / blind panel; not listened to the mix by me.

**v2 FINAL 2026-11-28 (user said captions mid-screen "very bad"):** `~/ramappa-short-2/Why_This_Temple_Floats_Ramappa_v2_2K.mp4` + `_share.mp4`, 56.5 s, config `finish_final3.json`.
Captions moved to `caption_y 0.70`; grade dict + 838-1197 gain 0.75 (kills the 50-70 % brightness dip); voice re-assembled tight (53.97 s) and picture retimed to it via `tools/retime.py`
(`shot_sources.json` maps shot -> frame dir). Gates: score 14/24 (was 8), motion PASS mean 6.12, 14 % low seconds (was FAIL 3.98). Still MISS: tail 1.46 (end card), voiced 91.9 %, LRA 1.6,
voice-over-bed 14.8, pitch 147 Hz (ElevenLabs Mike), bed transients first 3 s, ART colour richness + flat areas, % camera-move 31.9. blink_scan: 1 full window at ~51 s (unchecked), 15 lower-half windows (sparks).
Not run: independent visual gate, listening to mix. Colab ramappa-r2 stopped.
