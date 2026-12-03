# Puri Jagannath short (2026-11-16/17): "Why Archaeologists Scraped the White Off Puri's Temple"

Realistic 3D, local Blender 5.2.2 EEVEE on the 16 GB Mac, 56 s (1683 frames at 30 fps: 1563 film + 120 end card).
Religious audience, so every line is sourced (`SCRIPT.md`, `YOUTUBE.md`). Copies of the delivered build scripts; the
live project is `~/puri-jagannath-short`. Hard-coded inputs from earlier shorts: `town_kit.tree_protos` reads
`~/piplantri-short/blender/env/env.blend`, `crowds.py` reads `~/dharmapada-short/blender/out/crowd_src.blend`.

## What is reusable here

| Part | File | Notes |
|---|---|---|
| Famous temple from the channel's Meshy GLB | `blender/temple_kit.py` | probe ground/top with numpy, turn model -Y to +X, plaster shell over the tower, Neelachakra + flags (wave) |
| Removable lime-plaster skin, 9 coats, rain soak, carvings revealed | `blender/macro_set.py`, `macro_shots.py` | 1:1 wall section, ~250 Voronoi plaster chunks, six niches |
| Indian coastal town around a temple | `blender/town_kit.py`, `fast.py` | 4,700 GN-instanced houses, Bada Danda road, palms; tree LOD with whole leaf cards |
| Realistic surf sea (Bay of Bengal) | `blender/sea_kit.py` | FFT near ocean + GN surf/swash, flat far plane with same shader, wet sand band, ships |
| Odia dhoti-kurta men + crowd bake | `blender/kurta/` (`dkit.py` dhoti/kurta/uttariya cloth kit) | 4 men x 3 colour sets x 6 poses, mixes with the Dharmapada/Lingaraj crowds via `crowds.py` |
| Narration-keyed shots, one timeline | `blender/main_shots.py` | `word("salty")` style cue lookups; LIGHT table = per-beat sun/sky keys |
| Proof end card + card SFX | `finish.json`, `audio/puri_audio.py` (search `rc = rng(1659)`) | sources as animated quote cards after the tag |

## Order that worked

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender
$BL -b --factory-startup --python blender/puri_set.py -- out/set.blend              # temple, town, sea, sky
$BL -b blender/kurta/out/kurta_chars.blend --python blender/kurta/crowd_bake_kurta.py -- ../out/crowd_kurta.blend
$BL -b out/set.blend --python blender/main_shots.py -- --save out/main.blend        # keys camera/light/crowds
$BL -b out/main.blend --python blender/fast.py -- out/main_fast.blend               # GN instancers
$BL -b out/main_fast.blend --python blender/render_main.py -- 1-1013 1467-1563 --samples 14   # ONE process
$BL -b --factory-startup --python blender/macro_set.py -- out/macro.blend
$BL -b --factory-startup out/macro.blend --python blender/macro_shots.py && $BL -b out/macro.blend -a
python3 audio/puri_audio.py --frames 1683 --out audio/mix_1683.wav
python3 ~/.claude/skills/zackd-3d-shorts/scripts/tools/finish_short.py finish.json
~/.cache/retention-short-venv/bin/python ~/.claude/skills/retention-story-short/scripts/score_short.py OUT_2K.mp4
```

## What the user sent back, and the fix (in order)

| User said | Cause | Fix (now in the kit) |
|---|---|---|
| "add people wearing dhoti Kurta", "realistic Sea", "wave the flag" | not planned | `kurta/`, `sea_kit.py`, `wk.wave_flag` on the temple flags |
| "light is blinking on the buildings" (blink_scan found 0) | house cornice slab top coplanar with the roof: z-fight on 4,700 roofs | no coplanar faces; `tools/flicker_map.py` finds it; SKILL.md row |
| "is it an actual fact? add reference" then "Noooo ... not inside the video. At the end I show sources. With animation and sfx" | I put source tags under each line | `finish_short.py` `"endcard": {"style": "proof"}`; card SFX after the tag (the per-word duck buried them under the voice) |
| "it looks very warm. And also trees are looking white" | golden low sun + AgX Punchy + grade sat 1.28 x post_sat 1.45 + warm split; Decimate shredded leaf cards (white twigs); mist haze drew white rims on alpha foliage; palm translucency glowed | neutral LIGHT table (sun ~1.0/0.94/0.86 at 28-48 deg, sky fill ~0.55), AgX Medium High Contrast, `grade.NATURAL`, `wk.leaf_lod` + `wk.leaf_tint`, `wk.haze(..., mist_erode=5)`, `wk.crisp_foliage` on palms |

## Render cost on the Mac (16 GB)

- Trees were the cost: 148 M tree faces at first; Decimate to 5 % made the white-twig look. Whole-card LOD landed at
  88 M faces, ~9.5 s per 1440x2560 frame at 14 samples.
- Three Blender processes in parallel with the dense trees thrashed (20 GB swap, CPU 65 % idle): one process over all
  ranges was faster. A killed render leaves <20 KB placeholder JPEGs (`use_overwrite False` + placeholders): move them
  aside before resuming or they are kept as frames.
- Waiting on a render with `pgrep -f "main_render"` matches the waiting shell itself; use `pgrep -f "[m]ain_render"`.
