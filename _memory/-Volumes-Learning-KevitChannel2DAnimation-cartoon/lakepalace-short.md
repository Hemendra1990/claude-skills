---
name: lakepalace-short
description: "Day 2 slot 1 short \"Why Guests Once Drove to Udaipur's Floating Palace\" (Lake Palace + 2005 dry Pichola); first Ramu-look ToonStudio cast as sprite cards in the three.js world; built 2026-11-17, 2K 22/24 + motion pass"
metadata:
  node_type: memory
  type: project
  originSessionId: 3256f10d-ece4-40c5-8fe0-61f244345e3a
  modified: 2026-11-17T11:14:41.877Z
---

Batch [[four-shorts-2026-11-17]], workbook sheet 1 No. 27 ("Why does Udaipur's Lake Palace look like it is floating?").
Folder ~/lakepalace-short (research/pages, SCRIPT.md fact table, voice_vs take 3 = 55.59 s, shots.md, YOUTUBE.md, blender/, cast/,
audio/lake_audio.py, final/, qa/). Code: elephants-bees src/videos/lakepalace (LakeShort.tsx, story.ts, world.ts, sprite.ts),
entry src/lakepalace-entry.tsx, public/lakepalace.

- Story (verified): palace covers its whole rocky island so marble meets water; legend "build your own" (Tata newsroom, "the story
  goes"); 1743-46; Pichola man-made 1362, monsoon-fed; ~2005 drought: Business Standard 29 Jan 2005 "reduced to a puddle", palace
  "anchored to its silted bottom"; Circle of Blue 2009 jeeps across the bed. Payoff "The lake was just visiting."
- Cast gate approved 2026-11-17 ("characters look good"), then the user's rule: every character in saturated colour (no white/cream
  garments), true-3D colourful world. 10 leads + 10 extras as ToonStudio ids lp_* (make_cast.py / make_cast2.py; royal ornaments by
  spec post-processing), sprites rendered on Colab with 3 time samples per gesture (motion) + walk cycles.
- World: Blender on Colab (lake_palace.py with --stage1743, town.py = City Palace + ghats + havelis + shikhara + Jag Mandir,
  props.py boats) + three.js terrain ridges, painted fbm sky, Reflector water, cracked-silt bed, canal ribbon, rain, scaffold, dam.
- DONE 2026-11-17 17:14: ~/lakepalace-short/final/Why_Guests_Once_Drove_to_Udaipurs_Floating_Palace_{2K,phone,share}.mp4 (55.8 s).
  Gates on the 2K: score 22/24 (bed + pitch only), hard cuts 4, motion 25.0 % secs loc<3 / loc mean 6.29, blink full 2 windows in one whip (24.7 s), lower 0. The independent A-M
  reviewer was NOT run (the fork could not start agents): qa/visual_gate.md asks the coordinator to run it.

**Why:** first short that combines the Ramu ToonStudio look with a lit 3D world; the user asked for this look on 2026-11-17.
**How to apply:** reuse the sprite-card pipeline (sprite.ts maths, lazy LRU loading) and the whip/jump rules in NOTES.md for any
ToonStudio-cast short. Related: [[shorts-scenes-not-stickers]], [[character-approval-gate]], [[shorts-score-floor-22]].

Visual-gate fix pass (2026-11-17 evening): coordinator's independent gate failed the 17:12 cut (riders through jeep roof, bare dam,
ghost reflection, wide puddle, caption on face, stick wakes, dark frames, flat hills, king tunic, etc.). All 16 items fixed;
FINAL = 20:10 render, 22/24 (colour richness 4.161), motion 25.0 %/6.01, blink as baseline (24.7 s whip only), 55.83 s.
Lessons: brightening the grade lowers ART colour richness (predict it on 56 half-scale stills); a dimmer "court" light on the brightest
scenes rescued it; check camera keys against terrain height; stand-up cards in an open jeep need an undercarriage occluder.
Report + checks: ~/lakepalace-short/qa/visual_gate.md, frames ~/lakepalace-short/qa/gate_fix/.

Round-2 gate fix (2026-11-17 night): FINAL = 22:15 render, 22/24 (colour 4.153, brightness 0.689 at the 0.69 ceiling), motion 23.2 %/6.83,
captions over faces 0/1,675 frames via faces.ts + scripts/lakepalace-capcheck.ts (reusable for any card short). New cast: lp_khurram,
lp_mg_a1/a2, lp_x_m5/m6, lp_x_w5/w6, lp_x_boy2, lp_x_girl2 (cartoon/assets/characters). Lessons in ~/shorts-day-2026-11-17/NOTES.md.
Round 3 (captions): FINAL 22:48 = 22:15 master + 943 re-rendered frames spliced; captions 0 over faces incl. end card, one band per shot; 22/24.
