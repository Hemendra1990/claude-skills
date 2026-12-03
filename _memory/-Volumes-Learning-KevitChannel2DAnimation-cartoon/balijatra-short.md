---
name: balijatra-short
description: "Why Is It Called Bali Jatra?" zackd Blender short (series short 3, posting 2026-11-21); FINAL 22/24 + motion PASS sent 2026-11-18 22:58 after 18 h day; render-farm, Kaggle, colour-richness, whip lessons
metadata:
  type: project
---

Bali Jatra short (stories/balijatra-short, zackd-3d-shorts pipeline, Colab L4). User spent ~10 h on it and asked for 7:30 pm delivery; cut 4 sent 20:12 on 2026-11-18.

- Final: `Why_Is_It_Called_Bali_Jatra_2K.mp4` / `_share.mp4`, frames `blender/frames_v6`, 65.2 s. Cut 3 kept as `*_cut3.mp4`.
- Gates cut 4: score 17/24 (misses: hard cuts 13 because dissolve_len 4, voice gaps, bed, pitch, tail, voiced, colour richness), motion FAIL 50 % low seconds (max 45), blink 0. Not at the 22/24 floor; told user honestly.
- User caught after first send: lamp boat set down on dry sand in D1 (shore at y 29.95, Pua was at 28.6). Fix: probe the shoreline with ray_cast before placing anything "on the water".

**Why:** render farm lessons cost time today.
**How to apply:**
- Kaggle GPU (user's 30 h/month, CLI installed, token ~/.kaggle/access_token) cancels Blender kernels ~70 s after the render starts (twice, no error). Do not use Kaggle for rendering; do not try to disguise the process.
- guard script cycles slow to ~10 min when pulling many groups; near the end, kill it and pull groups in parallel per VM.
- Cap a running render range by creating 0-byte stub files on that VM (no-overwrite skips them).
- Small re-renders (<100 light frames) are faster on the Mac than starting a new VM (~10 min setup).
- Related: [[colab-blender-workspace]], [[zackd-3d-shorts-skill]], [[shorts-score-floor-22]]

FINAL 2026-11-18 22:58: frames_v7, 1940 frames (narrated end card "That's the real Bali Jatra gate in Cuttack, lit up for the fair."), 22/24, motion PASS 26 % / 5.13. Earlier cuts kept as *_cut3/_cut5/_cut6.mp4.
User feedback this round: porters walked too fast ("strain to the eye"); "show Bali monuments clearly" -> user's Meshy Balinese temple + rice terrace GLBs in B1; "length can increase, I want a Visual MasterPiece".
- Colour richness (ART palette = HSV-bin entropy) cannot be fixed by grading (tested 8 grades); fix in content: festive twilight sky ramp (orange-magenta-violet-blue), multi-colour panels, coloured props.
- Narrated end card fixes tail + % voiced (2 of the 4 "allowed" misses) -> needed for 22.
- finish_short.py now has "whips": [[cut_frame, 14], ...] (wrapped pan, blended midpoint): fixed camera-move % and moves/10 s; an un-blended midpoint swap counted as hard cuts.

ROUND 6 FINAL 2026-11-19 02:01: frames_v8, 22/24, motion PASS 26 % / 5.06, blink 0. User asks this round: real-fair night opening (neon rides, 3 wheels incl. green star wheel, pirate-ship swing, carousel, drop tower), country boats with rowers, Hare Krishna kirtan (Sounova Music, Pixabay) under Chaitanya's walk, user's Pixabay crackers + Peru fireworks, background SFX louder (SFX +4 dB, beds +5 dB), legend drummer visible + trees, dawn families moving before Pua floats the boat.
- Whip length is a trade: 16 frames -> camera move 34.2 (miss) / motion 5.07; 18 -> 34.7 / 5.00 (fail); 17 frames at all 12 cuts passed both.
- Copy unchanged shots' frames from the previous frames folder instead of re-rendering (sea/map/bali here).

ROUND 7 FINAL 2026-11-19 09:23: frames_v9, 22/24, motion PASS 5.07. User fixes: F9 origami hall too bright (cause: a round-6 neon arch stood inside the pandal and the camera flew through it, frames 1637-1647 white; also F9 exposure keyed -0.1), F10 gate text unreadable (dark navy board + gold letters emit 3.5), M1 map line -> boita sailing with fading wake. Whips alternate 18/17 frames.
- Lesson: after adding big emissive set dressing, raycast from every shot camera (or render the whole shot at low res) before rendering; stills missed a fly-through.
- Colab connections dropped repeatedly in the morning: recreate the session (down + up) instead of waiting.
