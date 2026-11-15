---
name: cartoon-shorts-pipeline
description: "Where the cartoon-3d-short vertical shorts live (Remotion project, story folders, voice, audio) and lessons from the elephant-ants short"
metadata:
  node_type: memory
  type: project
  originSessionId: ff39c713-079d-45cc-9814-8d1b427ee9ec
  modified: 2026-11-02T15:50:05.141Z
---

Vertical 3D-world cartoon shorts (cartoon-3d-short skill) are built in ONE Remotion project:
`/Volumes/Learning/KevitChannel2DAnimation/elephants-bees` (compositions `BeesShort` = src/videos/bees, `AntsShort` =
src/videos/ants, dev sheet `AntsSheet`). Stills: `REMOTION_TMP=/Volumes/Learning/remotion-tmp COMP=<Comp> node scripts/bridge-stills.mjs <prefix> <frames> 0.5`
(~1 s/still, bundle is fast). Story/voice/audio folders: `~/elephants-bees-short/`, `~/elephant-ants-short/` (SCRIPT.md, voice/, audio/).
Fact library: cartoon/SHORTS_FACTS.md.

Elephant-ants short (DONE 2026-11-02, final ~/elephant-ants-short/The_Ant_That_Picks_the_Lions_Dinner_2K.mp4, 68.3 s, 1440x2560): "The Ant That Picks the Lion's Dinner" (Kamaru et al. Science 2024 + Goheen & Palmer 2010).
Voice = macOS `say -v "Reed (English (US))" -r 255` + voice/tighten.py (pause cap 0.28 s) -> 67.3 s; words via faster-whisper
"small" (asr-venv in ~/elephants-bees-short). Hyphenated words ("hide-and-seek", "big-headed") are mis-spoken by `say`: write them
unhyphenated. Audio = one script `~/elephant-ants-short/audio/ants_audio.py` (score + SFX + mix, -15 LUFS / -1.2 dBTP).
New drawings: src/videos/ants/animals.ts (elephant2, lion, zebra, buffalo, ants, fx), all facing left, 1000x900 design.

**Why:** next short should start from the ants copy, not the bee copy (cleaner world + reusable animal cast).
**How to apply:** copy src/videos/ants to a new folder + register a composition in src/Root.tsx; avoid Lion-King-like
imagery (lion on a rock at sunset) — user's channel avoids third-party IP ([[kevit-channel-films]]).
Gotcha: 2K render needs `--scale 1.3333333333333333` (1.3333 gives a non-integer height and Remotion aborts).
Gotcha: dolly push-ins toward a far look point move a near-foreground camera past close subjects — use the `zoom` push for CU-foreground hooks.
Audit lessons: billboard ants need foot point ON the bark (brAt lift 0.03); music stabs/roars on punch words mask the voice — place hits in gaps and duck the bed -6 dB under punch words.
v2 (2026-11-02, after user feedback): ~/elephant-ants-short/The_Ant_That_Picks_the_Lions_Dinner_2K_v2.mp4 — VoiceStudio narrator, ToonStudio-look vector animals, ToonStudio kid sprites; strict Opus verifier still scored animals 4-7/10 at round 3 (limbs/zebra the weakest).

Truck-driver short (2026-11-03, "The Truck That Was Too Heavy to Hurry", ice-road critical speed): composition `TruckShort`
= src/videos/truck (lake.ts deforming ice from story.iceH, procedural truck.ts, fxdraw.ts effects, 2D gauge/boot inserts in
Bridge.tsx). Folder ~/truck-driver-short (SCRIPT.md, voice_vs, sprites, audio/truck_audio.py). New adult ToonStudio cast
member `dale` (trapper_hat + plaid_shirt features added to village_man_3q). Lessons: portrait frames are narrow (~0.56 x
height) - a 17.8 m truck never fits side-on, frame the cab; a smooth ice hump is invisible in toon shading - add a crest
ribbon + spindrift + low sun; fx cards are centred, so anchor their canvas bottom at the ground (y = h*(base-0.5));
per-word adaptive music duck fixed the voice-margin p10 (6.7 -> 9.1 dB).

Exploding-whale short (IN PROGRESS 2026-11-04, "The Town That Blew Up a Whale", Florence OR 1970): folder
~/exploding-whale-short (SCRIPT.md facts+status, voice_vs/ VoiceStudio take 66.85 s), composition folder
src/videos/whale (copied from truck; creatures.ts = whale/gull/blubber; WhaleSheet dev comp). New cast hank/gus/ray/bud/lou/timmy
in cartoon/assets/characters; `hard_hat` headwear added to village_man_3q (opt-in). Lou needed beard/beard_light palette keys
(mustache_short_beard) or Blender KeyError 'beard'. User tried ElevenLabs MCP (free tier "busy"), then chose local VoiceStudio.
Whale-short build lessons (2026-11-04): portrait frame horizontal half-FOV is only ~12 deg at fov 40 - two subjects 3 m apart
need >= 9 m lens distance; cameras over dunes must be ground-relative (story.ts Gp() over terrain.ts landH, kept in its
own module to avoid story<->beach import cycles); thin inked geometry (grass cones) becomes black specks at distance -> put
it on the NOINK layer; painted tiling textures need periodic sin terms (sin(x/S*TAU*k)) or tile seams show as squares;
golden light turns sand orange and lots purple - use day + a warm CSS vignette for flashbacks; 2D inserts must reuse rig
renders for body parts (cropped timmy sprite legs) - never draw limbs by hand. Draft render at --scale 0.5 runs ~1 fps.
Exploding-whale short DONE 2026-11-04: ~/exploding-whale-short/The_Town_That_Blew_Up_a_Whale_2K.mp4 (1440x2560, 68.2 s,
-14 LUFS, QA clean). User flow that worked: 480p preview (render 0.5 draft, patch changed frame ranges with --frames,
splice + scale 480x854 + mux) -> user approval -> 2K. 2K render took ~65 min (~0.5 fps, slowest on full-frame 2D inserts).

Elephant-calf short (DONE 2026-11-04, "The Baby That Tripped on Its Own Nose", ~/elephant-calf-short/The_Baby_That_Tripped_on_Its_Own_Nose_2K.mp4, 1440x2560, 62.7 s, -14 LUFS, QA clean): folder ~/elephant-calf-short (SCRIPT.md, voice_vs,
audio/calf_audio.py, sheets), composition CalfShort = src/videos/calf (copied from whale; terrain.ts waterhole, savanna.ts, herd.ts calf + cows).
User approved the 480p preview, then 2K. Draft and 2K renders (--concurrency 3, --gl=angle) took only ~2-5 min here, far faster than whale (~65 min), so full re-renders are cheap on this cast-only scene. Lessons: make_voice's >= 0.9 match
misses dropped/clipped words, so ASR each line with padded silence word for word; whisper on a full mix can mishear one line, re-test it in a short window
before chasing masking; a transparent water plane shows ground streaks through it (opacity 0.9); the high overhead rescue shot was unreadable, two ground-level
shots read instantly; calf `from` + `blend` pose mixing removes pose-snap pops.

Goat + lemon shorts (DONE 2026-11-05, 2K, 68.4 / 68.5 s, -14 LUFS, automated QA clean, independent review fixes applied to both): compositions GoatShort = src/videos/goat
(farm.ts, goat.ts puppets, ~/fainting-goat-short/Please_Do_Not_Clap_2K.mp4) and LemonShort = src/videos/lemon (town.ts interior sets, CCTV overlay + 2D inserts in Bridge.tsx/fx.ts,
~/lemon-juice-short/But_I_Wore_the_Juice_2K.mp4). Topics picked from YouTube this-week search (dramatic animals; caught-on-camera fails). Render speed: 2K about 25 min for both at --concurrency 3 --gl=angle.
Shared helpers ~/shorts-cast (render_cast.py, wordcheck.py, sheet.py, frames.py). Shell is zsh: `set -- $spec` does not word-split; use a function with explicit args.

- Disk (2026-11-12): every Remotion render or stills run leaves a ~600 MB remotion-webpack-bundle-* in $TMPDIR (56 of them = 30 GB filled the disk, ENOSPC mid-session). Clean with `find $TMPDIR /Volumes/Learning/remotion-tmp -maxdepth 1 -name "remotion-webpack-bundle-*" -type d -exec rm -rf {} +` (a zsh rm glob aborts when one path has no match).
