---
name: railball-short
description: "Short 'Why Indian Railwaymen Carry a Rubber Ball in Summer' (2026-11-27), own take on the 7M bridge-gap short; DONE 2K 60 fps 22/24, ~/railheat-short; whip/strobe + tap-contact lessons"
metadata:
  node_type: memory
  type: project
  originSessionId: c389dc4d-0b05-475a-b136-1e4e67036bf0
  modified: 2026-11-27T06:25:28.725Z
---

2026-11-27 /cartoon-3d-short: user pasted youtube.com/shorts/NaNFrVI01EI (channel You Change History, invented story, 7M in 2 days) and
asked for "this exact video but improve it". Exact copy declined; user picked **True story, India**, "same pipeline as shown in the
video" (read as Old pipeline: three.js lit world + ink + 2D cards), VoiceStudio ca2b8a4d, Colab G4/L4. Mid-run: "analyse the video in 60fps and
create our own" -> source is only 30 fps on every format; all 2060 frames analysed; our render planned at **60 fps**.

Folder `~/railheat-short`: REFERENCE_ANALYSIS.md (their score 15/24; static holds up to 5.7 s), SCRIPT.md (facts + primary PDFs in facts/:
IRPWM June 2020, RDSO hot weather patrolling pamphlet, CAG report 45), voice.txt (173 words; "khut khut" spoken, caption "khat khat"),
characters/ (cast, patrolman beats, in-world frames).
Code: elephants-bees `src/videos/railball` (new "chunky gloss" cast: face3.ts + layered arms in cast.ts; world bworld.ts with profiled rails,
clips, buckle `setKink`, level crossing; post.tsx; poses.ts), entry `src/railball-entry.tsx`, stills `scripts/railball-stills.mjs`
(bundle: `node scripts/night-bundle.mjs src/railball-entry.tsx railball`).

**DONE 2026-11-27** (user "casts look good"; pace unanswered so 0.76): `~/railheat-short/Why_Indian_Railwaymen_Carry_a_Rubber_Ball_2K.mp4`
(1440x2560, 60 fps, 48.8 s) + `_share.mp4`. 22/24 (bed + pitch), motion PASS 20 % / 5.40, blink 0. Awaiting user's verdict. Render:
`render_2k.sh` (10 chunks, ~2 min total on this Mac).

Lessons:
- Camera moves over 15-20 m/s above sleepers strobe at 60 fps and the mid-frames look random. Fix: camera key `e:"sky"` in bstory.ts
  (tilt up, change place in pure sky, tilt down) or a clean cut. Measure speed per frame before the first render.
- A custom directional-blur effect turned characters black twice; dropped.
- score_short "% frames in real camera move" counts only >= 2 px per 15 fps frame without parallax: orbits and slow pans lower it.
  Hiding static props (km boards) also lowered it. Compare drafts per second before changing keys.
- Hand-held tool on a 2D card must be pinned to world coordinates for contact (cast.ts `tap:x:y:hit`).
- The reviewer only sees the frames you send: add a per-frame lens scan (project actors, flag huge or edge-cut faces).
- motion_check on a 60 fps file reads low; measure on a 30 fps copy.

Related: [[character-approval-gate]], [[facts-primary-sources]], [[loop-gallery-short]], [[shorts-score-floor-22]], [[shorts-voice-pace-question]].
