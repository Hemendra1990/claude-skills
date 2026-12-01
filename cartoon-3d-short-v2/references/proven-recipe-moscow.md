# Proven recipe: "Why Moscow Went Swimming Inside a Church" (2026-12-01)

Result: 64.5 s 2K, `score_short.py --bands katoon` 24/24 on the share copy (23/24 on the final), motion PASS (12 % low, mean 6.2), independent visual gate met all 7 owner beats.
Sources: `~/rus-church-short/` (SCRIPT.md, voice, audio, scripts, graph). Renders + deliverables: `/Volumes/Learning/KevitChannel2DAnimation/Videos/Shorts/2026-12-01/moscow-church-pool/` (final/, thumb/, docs/). Code: `elephants-bees/src/videos/russchurch/` (template for the next Style-1 three.js short).

## Reusable prompt (copy, fill the two placeholders, paste as the first message)

```text
/cartoon-3d-short-v2 Make a new vertical Short about: <TOPIC / PLACE>. Don't ask questions; decide and keep going. Deadline: <TIME or "none">.

DECISIONS (already made, don't ask):
- Cast: Style 1 Pixar / vinyl-chibi 3D stickman, three.js + Remotion (vinyl_cast.ts). Copy src/videos/russchurch as the template (shots.ts, RussChurch3D.tsx, cast/russ_cast.ts with swimPose/splash/act helpers, warp.json time warp, russchurch-stills.mjs).
- Voice: ElevenLabs narrator Victor (Nqq3Kr2AiGtk9G8OYzDp), one take per line, ASR word check, then squeeze pauses inside lines (> 0.11 s -> 0.07 s) and 0.05 s between lines.
- Old pipeline (no Mor), English, captions on, 2K 1440x2560 final.

STORY + SCRIPT:
1. Live YouTube trend scrape (month + Shorts filters) and pick a "Why + surprising true story" with physical cause and effect.
2. Independent error-hunting fact-check against primary sources before any voice. Fix every line it flags; list single-source claims under "Not used".
3. PEAK MOMENT FIRST: line 1 and frame 0 show the most impossible or emotional payoff image (the glue lifting the table), then "rewind" and show how. ~170 words, about 62 s. Lint with lint_script.py (question before 70 %, pivot at 58-92 %).
4. Last line calls back to the hook with a laugh. YOUTUBE.md gets the title, description, sources, credits, pinned comment and tags (under 500 characters).

PICTURISATION:
5. Before building, make a scene connection graph (graph/scene_graph.mmd -> PNG poster): about 33 shots, every edge names its transition (push-through, follow the object, match on action, scale match, whip, sound bridge). Send it to me.
6. Every spoken line must LITERALLY show its words with real 3D objects, never a picture or postcard of the thing:
   - The place itself is in 3D: a city aerial with snow or weather matching the line, then the camera moves down to the person.
   - Actions are acted for real: real swimming strokes with splashes, real construction, boiling water that bubbles, an empty pit that is empty, a bridge actually built.
   - A transformation happens on screen: a building rises out of or sinks into the spot.
7. A dense, beautiful location in the place's proper national colours: many buildings and landmarks in every direction, real CC0/CC-BY models (Sketchfab, Poly Pizza, BlenderKit), licence-checked and credited in CREDITS.md. Run the world build as a parallel agent with an exact state API (one parameter per story beat).
8. Staging rules:
   - no face cut by the frame edge, no caption over a face
   - props held in front of the face, never through the head (check hats, visors, binoculars)
   - feet on the ground
   - extras in separate lanes so heads never overlap
   - camera never inside walls or behind lamp posts

QUALITY GATES (run in this order and loop until passed):
9. Stills of every shot first, then a full 540p draft (about 30-60 s render).
10. motion_check.py PASS (<= 45 % low seconds, mean >= 5).
11. score_short.py --bands katoon >= 22/24; aim for 24. Known fixes:
    - Rename the file before re-scoring audio: stems are cached by filename.
    - Brightness: lower the light and environment intensities and the finish "bright" value (about 0.55); a post grade can't fix clipped whites.
    - Camera-move %: add a lateral truck (camera and target slide together), not bigger orbits.
    - Flat areas and colour richness: textured ground (granite or setts), grain about 0.034, saturated façades.
    - Bed transients: a whoosh plus a click on every cut, 3 hits in the first 3 s, and soften the few loudest onsets (card slaps, booms).
    - Voice: high-shelf +4 dB at 2.5 kHz, bed +1.6 dB, compressor, -14 LUFS.
    - Hard cuts: 5-frame dissolves that finish 6 frames before each line; hard cuts only on impacts.
    - End card 2.1 s.
12. Independent visual reviewer (fresh agent, no build context) on the beat-frame pack against visual_gate.md, checking my requested beats one by one. Fix the blockers, re-check those frames, maximum 3 rounds.

DELIVER:
13. Renders ONLY under /Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/ with final/ (2K crf 20 + phone copy < 30 MB), thumb/, docs/, drafts/, frames/. Send me both videos. After delivery copy SCRIPT/REPORT/YOUTUBE/CREDITS/cues/graph into docs/ and ask before deleting drafts/, frames/ and any render in the project folder.
14. Thumbnails rendered from the 3D world, not a video frame: vertical 1080x1920 plus wide 1280x720, a curiosity-question headline in Baloo 2 ExtraBold with a thick outline, and a small place/fact badge.
15. YouTube tags, REPORT.md with the real scores, and memory notes.
```

## Why each rule is there (what failed before it existed)
- Postcard / picture of the landmark -> owner: "church is not shown as an artifact, just image". Show the real 3D thing (cathedral rose out of the pool, then sank back).
- Swimmers standing upright in water read as "walking on water" -> `swimPose()` in `cast/russ_cast.ts` (root order YXZ, pitch 1.22, windmill wrists, foam spheres).
- Narration said "empty pit" over a pond, "railway bridges" over steel coming down -> every line literal: dry pit, `bridgeBuild` state assembles the bridge, `boil` state bubbles.
- Pale cream world scored 7/24 (brightness 0.91, saturation 0.29, flat areas) -> granite paving texture, lower light/env intensity + finish `bright` ~0.55, grain 0.034, dense national-colour skyline (Kremlin, St Basil's CC-BY, onion domes, ochre/pink/mint facades).
- Motion gate first FAIL (74 % low) -> per-shot parallax orbit + dolly in the composition; camera-move % needed a lateral truck on top.
- 8-frame dissolves landed on line starts and showed ghosts in the gate -> 5-frame dissolves led 6 frames before each line; hard cuts only on the two booms.
- Scorer audio looked unchanged after fixes -> `score_short.py` caches demucs stems by file name; rename before re-scoring.
- Cut whooshes did not count as transients -> onset detection is normalised to the loudest onset: add short clicks on cuts and soften card slaps/booms.
- Voice gaps (13 > 150 ms) -> squeeze pauses inside each ElevenLabs line, then map new frames to the authored timeline with `warp.json` + `toOld()` instead of re-timing every shot.
- Reviewer blockers on the last pass: face at frame edge, visor clipping through hair, caption over a face, character floating after a scaffold was removed.
