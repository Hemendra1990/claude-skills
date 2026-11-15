---
name: trainx-short
description: "Why One Missing Letter Stops Indian Trains" (X on the last coach), day batch 2026-11-15; Blender ICF coach + WAP-7 GLB; v2 after "fix them all" review (place-first hook, Bihar landscape, embankment track, chai on the cess)
metadata:
  type: project
---

Short from the Why question bank (sheet 2, No. 1), built 2026-11-15 in the four-shorts day batch ([[four-shorts-2026-11-15]]).
Title "Why One Missing Letter Stops Indian Trains". Hook = consequence (Pandey stops a line of trains because one passed without its X);
the trend check showed the plain "X = last coach" explainer was saturated (2.6M + 402K that week), the missing-X angle open.

- Files: ~/trainx-short (SCRIPT.md facts table, shots.md as built, YOUTUBE.md, voice_vs, audio/trainx_audio.py, blender/build_train.py),
  code elephants-bees src/videos/trainx (xstory.ts timeline, xworld.ts world, XShort.tsx), public/trainx/train.glb.
- Final: ~/trainx-short/Why_One_Missing_Letter_Stops_Indian_Trains_2K.mp4 (+ _phone, _share 21.5 MB), 55.8 s, score 22/24
  (bed + pitch miss), motion 23 % secs loc<3 / mean 5.32, blink 0.
- Facts: Ministry of Railways tweet 5 Mar 2023; General Rules 4.16/4.17 (tail board/lamp, what the SM must do); GR 8.01 absolute block;
  RDSO/SPN/200 flashing tail lamp; Magadh Express split at Buxar 8 Sep 2024 (13 coaches went on, 9 stayed, PTI). Pandey, Chai Uncle,
  Bholapur/Sitapur/Rampur invented; end card says "TRUE FACT" (not "true story") because the lead is invented.
- User feedback this build: the box-made train was rejected ("please use better train") -> Blender-built ICF sleeper (3 variants: through,
  last with X/LV board/red drum tail lamp, parted with bellows + hanging coupler) + WAP-7 loco; approved "train yes".
- Voice: "Pandey" read as "Pandy"; respelled "Paan-day" (and "Paanday ji") for TTS, captions keep "Pandey"; user heard it and accepted.
- Yawn-review rules applied mid-build (no sticker explainers, faces <= ~1.5 s on long lines, varied angles, night lines at night,
  varied extras): blocks explained by real signals turning red/green on a night drone, guard hangs the LV board in-world.

- v2 (2026-11-15, user "fix them all for train video"): place-first station crane onto Pandey by 1.5 s; "train passes through
  characters" was the camera dolly riding the train along the platform through a pillar and Pandey (now rides from the track side);
  everyone >= 1 m from platform edges (clipcheck.ts); embankment track, both lines full length; Bihar rebuilt (terrain + mountains,
  crop textures, canal, road traffic, huts, ~1,400 trees, warm light, look-along-the-line drone for the 9 stranded coaches);
  Chai Uncle pours on the cess with a doorway sitter and passengers; Pandey medium shots, fewer big faces.
- Audio pass (user: "add train running sound effects wherever possible"): Pixabay running train (Sandro Lima) + horn (Aman Kumar),
  credited in YOUTUBE.md; audio/trains.py drives gain/pan/Doppler from per-frame train geometry (audio/train_geo.json); horns only in
  voice gaps; remuxed onto the same v2 picture, still 22/24.

**Why:** reference for the next railway/India explainer and for reusing the train GLB (coach_through/last/parted, loco_wap7).
**How to apply:** clone slots from train.glb via xkit.ts loadTrain; keep passing-train speeds at a multiple of the 1.12 m window pitch
(blink_scan), no loco side close to the lens; render half-scale drafts first (fast and predictive).
