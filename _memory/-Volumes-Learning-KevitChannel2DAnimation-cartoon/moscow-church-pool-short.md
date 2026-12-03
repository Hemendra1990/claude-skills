---
name: moscow-church-pool-short
description: "Short 'Why Moscow Went Swimming Inside a Church' (Christ the Saviour -> Moskva Pool -> rebuilt), vinyl-chibi three.js, ElevenLabs Victor; v3 FINAL 2K delivered 2026-12-01 19:30, katoon 23/24, motion PASS, owner beats met"
metadata:
  type: project
---
User 2026-12-01: "/cartoon-3d-short church in Russia, make it beautiful, search Blender models"; then "don't ask questions", peak-moment-first
script ([[peak-moment-first-scene-graph]]), scene connection graph, deadline 7 PM. Cast style chosen by user: Pixar / vinyl-chibi stickman
(cartoon-3d-short-v2 Style 1). Pipeline Q answered with the style (no Mor). ElevenLabs Victor Nqq3Kr2AiGtk9G8OYzDp, Colab picked but
deadline forced three.js/Remotion (2K renders in ~1 min).

Files: ~/rus-church-short (SCRIPT.md facts+sources, voice.txt, voice_el/, audio/ (mix.wav = mix_v2 voice-EQ remix), graph/scene_graph_poster.png,
YOUTUBE.md, CREDITS.md, qa/, out/Moscow_Church_Pool_2K.mp4 + _share.mp4). Code: elephants-bees/src/videos/russchurch (shots.ts 33 shots,
cast/russ_cast.ts + vinyl_cast.ts with new ushanka/swimcap/headscarf/kepi/top_hat/moustache), world/moscow_world.ts (agent-built procedural
cathedral, scaled 0.62), entry src/russchurch-entry.tsx, stills script scripts/russchurch-stills.mjs, bundle night_russchurch_bundle.

**Why/lessons:** no free commercial model of Christ the Saviour exists (Sketchfab ones not downloadable/editorial; Meshy had 1 credit) -> procedural.
Fact-check fixed 4 lines: pool "torn out" (not drained), new domes titanium nitride ("shiny" not gold), "could barely see", museum "blamed".
Motion gate first FAIL 74 % -> per-shot parallax orbit+dolly around look target in RussChurch3D.tsx -> PASS 16 %. In-composition dissolves =
second RenderFrame of previous shot (frozen f0-1) with fading opacity. Scorer (katoon) 13/24: remaining misses = pale cream world (brightness 0.87,
colour richness, flat areas, surface detail), voice gaps/%voiced (ElevenLabs line pauses), bed transients. Independent gate round 1 FAIL 11 blockers.
**How to apply:** next pass = richer saturated textures on plaza/cathedral, squeeze voice pauses before timing, more SFX transients.
Final fixes: post grade eq gamma 0.82 sat 1.28 contrast 1.10 (+2 score), voice high-shelf +4 dB @2.5k + bed +1.6 dB (+2 score), 5-frame dissolves (8 showed ghosts on beat frames).

v3 polish (user notes 2026-12-01): open on ice-covered Moscow aerial diving to swimmer; real swimming (swimPose: root YXZ pitch 1.22 + windmill wrists + foam);
3D cathedral rising out of the pool (cathedral 0->1) instead of a postcard; red-steel bridge builds (bridgeBuild); dry empty pit; boiling (boil);
dense Moscow: Kremlin, St Basil's (Sketchfab CC-BY), Zaryadye churches, Seven Sisters (skyline). Scorer lessons: score_short caches demucs
stems BY FILENAME (rename to re-score audio); onset metric is normalised to the loudest onset, so soften card slaps/booms for hits to count;
V brightness only moves with lower light/env intensity (whites clip), not post grade; camera-move % = median flow, so add a lateral truck,
not bigger orbits; grain 0.034 fixes flat areas (2K file 360 MB at crf 20).

Reusable prompt for this quality level: ~/rus-church-short/NEXT_VIDEO_PROMPT.md (user asked 2026-12-01 "to reach at this level next time").

Storage 2026-12-01: deliverables moved to /Volumes/Learning/KevitChannel2DAnimation/Videos/Shorts/2026-12-01/moscow-church-pool/{final,thumb,docs}; renders deleted from ~/rus-church-short (sources kept).
