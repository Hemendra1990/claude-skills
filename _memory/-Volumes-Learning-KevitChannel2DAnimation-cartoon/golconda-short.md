---
name: golconda-short
description: "Why India's Clap-Alarm Fort Fell Without a Sound" — Golconda clap alarm + 1687 bribed back door; procedural Blender fort (no Meshy), new horse + parakeet + bat puppets; DONE 2K 22/24, motion PASS (2026-11-15)
metadata:
  type: project
---

Day batch 2026-11-15 (coordinator + 4 builders, ~/shorts-day-2026-11-15/BRIEF.md), workbook sheet 1 No. 1. User approved the cast and the procedural
fort ("others looking good"); fixes asked at the gate: summit-path dark wedges, bigger Bala Hisar pavilion, horse redrawn to parakeet detail.
Story: a clap under the gate dome is heard ~1 km up at the Bala Hisar (the alarm); Aurangzeb's 1687 siege fails for 8 months; a bribed Golconda
noble opens a small back door at night; "It could hear a clap a kilometre away. It just never heard the money." Aurangzeb shown, never speaks,
no gestures; the noble stays unnamed (sources disagree: Sarandaz Khan / Abdullah Khan Pani).

Folder ~/golconda-short: SCRIPT.md (facts + sources + not used), voice.txt (215 words), voice_vs/ (ca2b8a4d seed 512, 0.875/0.035; 11 pauses
> 110 ms squeezed to 85 ms -> 55.7 s; *_orig kept), gen_timeline.py, audio/golconda_audio.py (Hawa pipeline + echo claps, creak, squawk,
tiptoes, 3 s loudness leveller for LRA), blender/golconda_build.py (fort GLB + info JSON with a height grid), shots.md, YOUTUBE.md,
subtitles_en.srt, characters/ (sheets 0-3, sheet_in_world, horse0000), qa/ (scores, movecheck2.py = per-second copy of the scorer's move metric).
Code elephants-bees src/videos/golconda (hawa kit copy + gworld.ts, story.ts, GolShort.tsx, GolWorld.tsx, GolSheet.tsx, horse.ts, bat.ts,
bird.ts parakeet palette), entry src/golconda-entry.tsx, scripts/golconda-render.mjs (chunked, silent) + golconda-stills.mjs; public/golconda.

DONE 2026-11-15 ~19:00 IST: ~/golconda-short/Why_Indias_Clap-Alarm_Fort_Fell_Without_a_Sound_2K.mp4 (1440x2560, 55.7 s, CRF 16, 560 MB:
detailed granite/crowds/flocks), _phone (1080p, 240 MB), _share (720p, 22 MB), subtitles_en.srt. score_short 22/24 (misses: voice over bed, pitch);
motion gate 18 % low seconds / mean 6.73; blink_scan 0 windows; 3 detected hard cuts; per-beat full-size check clean.
Coordinator fix pass (19:40): "show every line" for 20-45 s: Mughal camp (90 tents, 40 banners, 14 fires), a row of 6 siege guns, 4 elephants,
780 soldiers + cavalry; dense defenders + charging attackers at the wall; dusk camp seen from above the tents with the fort behind; a 2-abreast
column streaming in through the opened gate; a victory crowd on the walls and in the town; bottom-edge half faces removed (near crowds moved
>= 21 m out, nobody on the ground in front of the gate during the tilt). Edge check: qa/edge_contact.jpg (every 0.5 s, 18-46 s).

Lessons:
- A scripted Blender asset build (~50k tris) takes ~2 s on the Mac; Colab `cb.py up` stalled 15 min: for small builds skip Colab.
- Single slanted quads in Blender export double-sided and read as dark wedges from behind: build curbs as closed boxes.
- Hard cuts: 23 planned shots scored 18 cuts; one continuous camera (fly between places, ride the sound rings, crane over walls) got 4.
  The camera clipping a wall top or merlons scores as a cut AND as a blink (blink_scan): route cranes 5+ m above merlons/flags.
- "% frames in real camera move" counts only global moves >= 2 px per frame at 15 fps, 270x480, with >= 45 % RANSAC inliers: parallax rides
  and busy crowds fail it. What raised 28 -> 37 %: punch-in zooms on ~35 key words (in 8 frames, out in 12, 11 %), lateral trucks on far
  subjects, the ring-chase camera 16 m up / 42 m back, calmer army sway, a later end card.
- Motion gate (60 % -> 16 % low seconds): parakeet flocks crossing the upper frame by day, bats at night, soldiers marching past near the lens,
  time-lapse clouds; arcs round close-ups.
- Colour richness: a mild split tone (teal shadows, warm highlights) fixed stone-coloured frames; put saturation after it (split tone lowers mean S).
- Night torch PointLight above ~40 washes walls into daylight; keep it low.
- Effects vs faces (full-size check caught both): a clap burst at the hands sat on the beard (big-headed cast: hands-together = chin height) ->
  clap at chest height, burst beside the body at 0.6 size; a sound ring travelling up the hill behind a lead read as a halo round his head ->
  no ring trains during close-ups, rings glide high off the dome. A camera truck on the plain passed through a tree crown: clear trees
  from every camera path.

Related: [[hawa-mahal-short]], [[shorts-opening-place-first]], [[shorts-score-floor-22]], [[shorts-no-static-feel]], [[meshy-monuments]], [[four-shorts-2026-11-15]].

**FINAL (user, 2026-11-15 ~19:50):** "stop the pass and treat that version as final". The final files are the second cut: _2K, _phone and _share, dated 19:28-19:32, 55.7 s, 22/24, motion 18 % / 6.73. A third pass (sticker meters to scenes, real fire, noble coverage) was stopped mid-edit. src/videos/golconda (gworld.ts, story.ts, GolShort.tsx) and ~/golconda-short/audio/mix.wav now contain its unfinished edits, so they no longer match the final mp4. The source is untracked in git, so it could not be reverted. Re-check before re-rendering.
