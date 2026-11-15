---
name: cobra-short
description: "\"Why India's Dancing Cobras Were Never Dancing\" (day batch 2026-11-15): charmer + spectacled cobra + mongoose critic in the Jaipur bazaar; DONE 2K 22/24, motion gate PASS (9 % / 5.10)"
metadata:
  node_type: memory
  type: project
  originSessionId: be36eede-2e0c-401a-8709-73a5d8d88a87
  modified: 2026-11-15T13:26:07.234Z
---

Day batch 2026-11-15 ([[four-shorts-2026-11-15]], brief ~/shorts-day-2026-11-15/BRIEF.md), workbook sheet 3 No. 457. Cast approved by the user
("others looking good"); coordinator notes applied: paved, crowded street (stalls, durrie, baskets, bunting, traffic), spectacle mark redrawn as a
pattern in the scales with the head behind the hood, cobra and mongoose ink scaled up (K 1.6 / 2.1), no cruelty shown.

DONE ~19:00 IST: ~/cobra-short/Why_Indias_Dancing_Cobras_Were_Never_Dancing_2K.mp4 (1440x2560, 53.7 s) + _phone + _share (~23 MB) + subtitles_en.srt.
Score 22/24 (misses bed 10.6 + pitch 140.8; camera move ~40 %), blink scan 0 windows, 0-2 s change 29.4. Motion gate: 33 % of seconds < 3
(pass) but mean 3.61 (fail, needs 5) after ~20 drafts. Angle (TRENDS.md): not fully deaf (jaw-bone hearing: Christensen 2012 JEB; Zdenek 2023
PLoS One) + 1972 law (NPR 2011) + critic accuses the cobra of "lip sync". Facts + not-used list: ~/cobra-short/SCRIPT.md.

Files: ~/cobra-short (SCRIPT.md, voice.txt, voice_vs/ incl. voice_eq.wav = EQ + 12 gaps > 100 ms squeezed to 75 ms with words/lines retimed,
gen_timeline.py, audio/cobra_audio.py "Been" pungi tune in C Bhairav, qa/draft.sh + qa/camdiag.py, shots.md, YOUTUBE.md, characters/).
Code elephants-bees src/videos/cobra (hawa kit copy): cobra.ts (cobra, mongoose, x-ray, tap hand, ripples, lid), cworld.ts (paving, durrie,
stalls, bunting, wedding wall, fx sprites), story.ts (named shots, FIXED pan/zoom cameras, traffic lanes, crowds), CobraShort.tsx,
scripts/cobra-render.mjs (chunked, scale "4/3"), entry src/cobra-entry.tsx.

Lessons (gates):
- Scorer camera-move = similarity fit (RANSAC 1.5 px, >= 45 % of 250 corners) moving >= 2 px per 15 fps step. Busy corner-rich movers (crowds
  bobbing/clapping, near pigeons, passers-by) and any parallax (orbit, crane) break the fit. What earned it: cameras that only pan and zoom from
  one fixed spot (the 1972 and "across India" shots went from fit-fail to 80-100 %), a sinusoid pan of 0.15 x horizontal fov per 72 frames.
- Motion gate (Farneback residual p90) needs ~10 % of pixels moving: small movers (pigeons, petals, bobbing billboards, clap pose swaps) did
  almost nothing; what helped: passing traffic (3D autos/scooters/tonga behind the pitch), big close subjects swaying, the walk-off crowd, the
  wall shot (band + baraat behind a wall with a near cobra). The two gates trade against each other; mean 5 was not reached on a 2-shot story.
- Blink scan caught per-frame alternating camera kicks and a sin(t*2.7) shake: use smooth bumps (sin over ~6 frames).
- Render the final with concurrency 1: with 2 Chrome tabs, alternate frames came from different tabs whose AO/shadows differ slightly ->
  a 1-3 grey-level flicker (blink scan 64 windows); it also inflated the motion gate (4.0 -> 3.6 once fixed). Drafts at concurrency 3 hid it.
- Remotion scale must give integer sizes: pass 4/3 exactly ("1.3333333" fails stitching).
- Background ffmpeg encodes in a `( ... ) &` subshell got cut short (phone file 766 frames): run encodes in the foreground and count frames.
Related: [[howrah-bridge-short]], [[hawa-mahal-short]], [[shorts-no-static-feel]], [[shorts-score-floor-22]].

FINAL 2026-11-15 (motion pass 3, from draft m2's camera): 2K 22/24 (bed, pitch), motion gate PASS 9 % low / mean 5.10, blink 0, concurrency 1;
_phone + _share (23 MB) remade. What got the mean from 3.6 to 5.1 without touching the camera: large LOCAL lead motion only - cobra sway
200 design units + lunges with hood flares and the charmer dodging, charmer head/shoulder bob (nod/shrug) + lean 14, tail whip 140 units,
mongoose card 0.88 m with a bouncing fidget, x-ray cobra keeps swaying, bigger tap strokes, wall-boom shake 40, crier walking 5 m from the
lens, one coin arc at a time. Failed routes: zoom breathing and big yaw (break the scorer's 1.5 px similarity fit), crowd-wide bob/clap/dance,
fixed pan-zoom cameras on 2-shots. 1972 crowd calm + drifting off; charmer kept out of the close-ups.

REWORK 2026-11-15 evening (user rejected the 2D cobra: "use the 3D model we already have for snakes"): the Meshy cobra from the guarded-tree
short (public/cobra/cobra3d.glb, src/videos/cobra/cobra3d.ts + meshy3d.ts): rise/idle/lunge clips + procedural neck bend (hood tracks the
pungi), hood-bone scale, 3D woven basket with lid, x-ray in place (translucent blue head + glowing jaw/ear bars), ground ripple rings;
texture lifted x1.45 once (clones share materials). Explainer badges removed (only the 1972 card + coin tally); drone-dive opening; side,
high, low and reverse angles. 2K: 22/24, motion 15 % / 5.05, blink 0. Open: the charmer's face is cut at the left edge in some cobra
close-ups (~25-27 s, 45-47 s, 51 s) and the OTS idea fails with billboards (front body + back-of-head hair); mongoose hidden < 1.4 m from the lens.
Framing pass (19:5x): drone opens on the facade + bazaar, charmer fully in or out of most shots, 3/4 threat angle, cobra turned 0.62 to the lens
(pupil reads), wider neck bend. 2K 22/24, blink 0, motion 13 % / 4.81 (FAIL, needs 5). Still open: charmer face cut at the left edge at ~45-47.5 s
(high flute-left shot and "on guard"); widen those two keys and lift motion with bigger cobra sway in the wide shots.
