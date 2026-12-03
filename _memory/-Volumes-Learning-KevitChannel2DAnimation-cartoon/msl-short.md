---
name: msl-short
description: "Day 2 short (bank sheet 2 No. 26) \"Why Kasara Station Writes 308 Under Its Name\": Kasara 308.42 -> Igatpuri 599.40, banker engines, Fufaji + Montu in the Ramu ToonStudio look in a three.js ghat world; cast approved 2026-11-17, 2K built same day"
metadata:
  node_type: memory
  type: project
  originSessionId: 3256f10d-ece4-40c5-8fe0-61f244345e3a
  modified: 2026-11-17T11:31:34.264Z
---

Built in the 2026-11-17 Day 2 batch ([[four-shorts-2026-11-17]]), question "Why do station name boards mention the height above sea level?".
Angle (TRENDS.md: "it's for loco pilots" explainer overused): the number changing along one real climb. Kasara board "MSL-308.42 M." and
Igatpuri "HT ABOVE M.S.L 599.40 M" (Commons, CC BY-SA 4.0, Superfast1111), Thal ghat 1 in 37 (~15 km), 2-3 bankers push from Kasara
and unhook at Igatpuri (PTI 2024 + Wikipedia). Invented Fufaji dials the board number; payoff "the number went up, so he says it is long distance".
Cast approved by the user ("characters look good ... colourful dresses"); then user rule [[shorts-ramu-look-colourful]].

- Files: ~/msl-short (SCRIPT.md facts, shots.md, YOUTUBE.md, voice_vs (v4 = v3 trimmed 0.08 s lead-in), audio/msl_audio.py + train_geo.json,
  world/make_ghat.py, cast/tools (designs.py, make_clips.py, render_clip.py, to_webp.py), finish.sh, qa/).
- Code: elephants-bees src/videos/msl: kworld.ts (Train X station + Indian platform shed, tiled-roof houses, no-mirror signs), kkit.ts
  (train GLB + Blender WAG-7 banker public/msl/banker.glb from ~/msl-short/blender/build_banker.py + ceiling fans), ghat.ts (Python
  heightmap terrain, track ribbon on the spline, OHE, tunnels, masonry viaducts, forest: 3D near the line + crossed billboards far,
  floor tower, sea x-ray gauges, string line), mstory.ts (word-keyed train/cast/camera; whips + drift; cont segments), MShort.tsx
  (sprite cards loaded per frame), entry src/msl-entry.tsx (MShort + MSweep frame-list composition), scripts/msl-train-geo.ts.
- Cast: 17 ToonStudio designs cartoon/assets/characters/msl_*; 71 clips rendered on Colab (render_clip.py, transparent, phone
  attachment) -> public/msl/sprites/<clip>/<k>.webp + meta.json.
- Scores: draft 18 -> 20 -> 21/24 at half scale (cuts 32 -> 9 -> 0; camera move 33.8); motion gate PASS (32 % secs loc<3, mean 7.9).

Lessons (all in ~/shorts-day-2026-11-17/NOTES.md too):
- Hard cuts: yawn-style whips (6 f, 0.36 rad, quadratic + light smear) only work between similar pictures; big place changes still
  count. Remove them by making joins continuous (drone dives back down, a fixed camera the train slides past, pull-backs).
- Invisible shadow-caster quads on the camera's layers get drawn by N8AO as pale veils: give them a layer only the sun's shadow camera sees.
- Copied worlds carry hidden props: Train X's translucent "missing coach" ghost box sat at the station until setGhost(false).
- Sprites: redraw the R3F canvas after textures load before continueRender.

**Why:** first short with Ramu-look ToonStudio cast as cards in a lit three.js world. **How to apply:** reuse the sprite-card + clip
pipeline and the MSweep composition for the next shorts in this look. Related: [[trainx-short]], [[character-approval-gate]].

Round 2 (2026-11-17 evening): v3/v4 2K scored 22/24 + motion PASS but the coordinator's independent visual gate FAILED it (pasted-on door
card, "30▯ m" gauge label, no sea on "above the sea", pink dusk sky, train coming out of the slope beside the tunnel, pale-blue staff,
frames 0.36-0.44 bright, RGB-split whips, cameras through walls, empty Kasara mediums, painted-arch facades, plain stall, one-pier viaduct).
Fixed in code (progress log ~/msl-short/qa/fix_round2.md; v4 source backups qa/*_v4.ts): real coach door openings + vestibule, coast
height poles in the surf, sprite cumulus, modelled facades (facade.ts), stall, cab interior inside the front loco, deeper terrain fixes in
make_ghat.py, smear removed, gamma 1.18. Lesson: score 22/24 + motion PASS does not mean the gate passes; look at every gate frame full size.
Round 2 result: FINAL v7 2K (render/msl_2k_v7.mp4 -> ~/msl-short/Why_Kasara_Station_Writes_308_Under_Its_Name_{2K,phone,share}.mp4) 22/24 (only bed + pitch miss), V 0.681 S 0.474 dip 0.048, hard cuts 0, motion PASS (29 % secs loc<3, mean 6.50),
blink 0 windows (an 8.1 s black frame present since v1 fixed); 56.07 s. Scorer brightness = HSV V, not gray (see NOTES.md).
Round 3 (coordinator gate on v7 failed tunnel wedge, twin extras, box houses): FINAL v9 (render/msl_2k_v9.mp4 -> same deliverable names)
22/24, V 0.684 S 0.468 dip 0.044, motion 31 %/6.56, blink 0; fixes: portal-plane hill mask, spread() extras, new house() builder in kworld.ts.
Round 3b FINAL v10 (render/msl_2k_v10.mp4 -> same deliverable names): 22/24, motion 31 %/6.57, blink 0. Twins on screen fixed in screen space:
palette variants (cast/tools/variants.py, sprites x_*__v1/__v2) + per-shot plan (src/videos/msl/crowdplan.ts) + every-frame audit
(elephants-bees/scripts/msl-dup-audit.ts, 0 duplicate frames). Reuse this for any crowd of repeated sprite designs.
