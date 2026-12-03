---
name: thanjavur-short
description: "Day 3 bank short 1 (2026-11-20): Thanjavur Big Temple noon shadow myth; zackd, user Meshy GLB, MPFB cast, voice 0.76, Colab+Mac split; user review round 1 fixes (gate opening, crowds, smooth shading, roads, trees)"
metadata:
  node_type: memory
  type: project
  originSessionId: 0186fbbd-fe3a-4fec-8eb5-9d9b6b2e4512
  modified: 2026-11-20T08:11:17.705Z
---

User 2026-11-20: /zackd-3d-shorts on sheet 1 Day 3 "Why does the shadow of Thanjavur's Big Temple tower seem to vanish at noon?".
Asked: visually appealing, better hook, 3D models for the world, faster pipeline (shorts were taking 8+ h).
Answers: Blender split Colab + Mac; temple = user's Meshy GLB (~/thanjavur-short/meshy/brihadeeswarar.glb, untextured);
cast realistic MPFB (Lepakshi approved cast reused); voice 1999 style 0.76 ("Tanjaavoor" respelling).

Research: height 59.82 m (UNESCO; "66 m" unsupported), zero-shadow days 17 Apr / 25 Aug (ASI), noon top-shadow on the
tower only ~mid-March to early Oct (inferred), finial no longer gold. Hook = the myth shrank each time it was photographed.
Title "Why Thanjavur's Giant Tower Hides Its Own Shadow".

Build: blender/set.py (Meshy GLB smooth-shaded, granite photo + AO, bronze finial blend, Puri town kit, court covers,
gate.py east gopuram + fenced path) + shots.py (13 shots from words.json) + motion.py (CMU walkers, kites, 690-person
GN crowd from Puri crowds.py) + stills.py + pack.py. Audio by agent: audio/thanjavur_audio.py, mix_1503.wav with tag
"Next time you're in Thanjavur, go at noon. Look down." (finish total 1499).

Scores: v1 15/24 motion FAIL; v2 21/24 (after grade) motion FAIL 54 %.
User review of v2 (2026-11-20): temple pixelated (flat shading + sharpen), open on an aerial (my own place-first rule,
broken), trees inside houses, stone-only frames in s11 (camera inside geometry), brown roads blink (road boxes under the
lawn top), "use lots of people", then a reference photo of the Keralantakan gateway: "make this opening shot with people moving".
All fixed in v3, delivered 2026-11-20 ~14:35: 21/24 (misses bed, pitch, colour richness 3.87), motion 28 % low PASS
but mean 4.24 < 5 FAIL (low: s11 look-up 35-39 s, end card). Awaiting user review.

**How to apply:** re-render, finish, score + motion gates, then send share copy. Lessons: never reuse a camera path near
Meshy geometry without a still at every key; z-check every road/lawn box top; check crowds rule before first render.
Related: [[why-question-bank]], [[zackd-3d-shorts-skill]], [[shorts-opening-place-first]], [[shorts-crowded-background]],
[[colab-watchdog]].
