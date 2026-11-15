---
name: great-hedge-short
description: "Short \"Why 14,000 Men Guarded a Hedge\" (2026-11-09) - 1870s Inland Customs Line salt hedge, smugglers throw sacks over, salt-is-water turn, Moxham 1998 bank-of-dirt payoff; DONE 2K 20/24 2026-11-09"
metadata:
  node_type: memory
  type: project
  originSessionId: 5d6deb06-c4c2-4d93-ba17-5865ebe7675a
  modified: 2026-11-09T14:46:33.672Z
---

User prompt 2026-11-09: "use the cartoon short skill and make a short about 1800 history in india".
Trend pick: Raj-era oddity format (memsahib toilets 262K/5d, Patiala 365 queens 255K/3d); hedge topic has a 2.7M short plus ~6 clones, all
"they built a hedge for salt" explainers. Our angle: smuggler arms race (camels through, sacks over, 2k/3k/6k caught), "salt moves like water"
turn, payoff "Built so nobody could get through it. Now, nobody can even find it." Rejected: Everest 29,002 (legend + cloned), Nain Singh, Tudor ice.
Dropped as single-source: Hume's "impassable to man or beast" quote, 50% finder's-fee trick, ex-dacoit priest guide, two-months-wages.

Folder ~/great-hedge-short (SCRIPT.md facts/sources/not-used, voice.txt 238 words lint clean bar statement "Wait.", characters/ sheets
1_full_cast, 2_poses, 2b_camel_and_extras, 3_in_scene). Code elephants-bees src/videos/hedge: cast.ts (costume builder kurta/coat/shirt/sari/skirt,
pagri with crest + brass badge, topee, sunhat; camel puppet with hump union trick: stroke both paths then fill both), world.ts (hedge along z=0,
POST x0, HUME x34, side A village z>0, side B camp z<0, era(1998) toggle, mech water levels/jets/coins, tally board digits only), HedgeWorld
(test shots), HedgeSheet; scripts/hedge-sheets.mjs, hedge-world.mjs. Comps HedgeSheet, HedgeWorld.
Gotchas: props held up (sacks) must use front:true or the head covers them; salute = IK `at: [150,-540]`; plain Mesh with an instanced-colour
material renders white (use a coloured material); portrait frames: stage rows diagonally in depth.
Related: [[retention-story-short-skill]], [[character-approval-gate]], [[shorts-crowded-background]], [[viking-greenland-short]].

Cast approved 2026-11-09 ("Yes, build it"). Voice DONE: voice_vs/voice.wav 62.76 s (ca2b8a4d seed 512 speed 0.95 gap 0.035), word-perfect on padded
ASR; line 12 re-rolled seed 7 (pitch 2.7 -> 0.9 st), line 7 seed 99 (squeeze had turned "stopped bothering" into "stop authoring").
World updated: POST x0 gate, HUME x22 side B (growYoung(k) scales the new row), CAMEL x30 side B, BREACH x34-38.5 (burst lumps), POST2 x44
with tally board, BANK x40 for 1998, towers every 40 m, 16 flySacks. NEXT: gen_timeline.py (copy pink's; phrases in shots plan), story.ts
(KEYS camera, castAt ~25 actors, lightAt, fxAt), HedgeShort.tsx (copy VikingShort + Captions), Root registration, audio script (copy
pink_audio.py), 0.4 preview, 2K render, score, YOUTUBE.md.
Shot plan (continuous camera, one sky tilt-cut at "century"): hook guards saluting -> crane up thorns -> aerial line to horizon (towers) ->
swoop to gate salt check -> over the hedge to smugglers sneaking (side B) -> track to Hume, young row grows on "bigger" -> camel at x30,
mouth opens on "Crunchy" -> crane over breach, camels burst out to side A -> high side view, sacks arc over the top to catchers ->
POST2 tally 2,000/3,000/6,000 on the words -> "Wait." night ramp, sacks flying everywhere -> x-ray water levels (B high/cheap, A low/costly,
jets through gaps; "never flattens the hill" end-on view) -> levels even on "evened" -> golden, guards walk away -> tilt to sky, cut,
tilt down to 1998 -> writer with map through crowded fields -> stands on bank -> steps across on "through it" -> camel eats the last bush on "find it".

DONE 2026-11-09: ~/great-hedge-short/Why_14000_Men_Guarded_a_Hedge_2K.mp4 (+_phone), 62.9 s, -14 LUFS, 20/24 (misses: pitch, voice over bed by
BGM rule, camera moves/10 s 2.9 vs 3.14, ART colour richness 3.87 vs 4.03). Comp HedgeShort (story.ts KEYS/castAt/worldAt), audio
~/great-hedge-short/audio/hedge_audio.py (music 12.6 LU under voice, D-Bhairav-ish plucked march). 2K render ~10 min at concurrency 3.
Grade that scored: saturation -0.08, contrast 0.28, brightness -0.01, ink widthNear 5.0/far 2.8, grain 0.1 (first pass +0.3 sat read 0.65).
Gotchas: InstancedMesh lumps with random 3-axis rotation stand squashed lumps on end (use y-only rotation); a quad card placed within
~2 m of the hedge gets its head buried (hedge lumps reach z +-2.7); card faces: looking +z, design-left is world +x (screen left);
lv tail 0.3 s failed the scorer, 0.18 passes; check bottom-edge faces near the lens in every gate/crowd shot.

v2 2026-11-09 (user feedback on v1): opening rebuilt to show each line literally - drone over a ~1,000-card billboard crowd of saluting
guards (world.crowd, 3 painted variants, instanced, yaw-billboarded per frame), day/night time-lapse (tlDusk/tlNight/dawn presets +
sun/moon discs), low-angle giant-hedge reveal over two kids' heads, London (clock tower, Thames, bridge) -> fast flight -> Constantinople
(domes, minarets, Bosporus) set at z = 3000 with sky dome moved to the camera, salt pour close-up (instanced grains + heap).
User then asked "make the Giant Thorn Hedge": hedge is now a solid displaced leafy wall (wallSeg) + overlapping woody thorn arches with big
pale spikes, ribs over the top, a thorn tunnel at the gate, heart leaves (like their reference image); lumps/babool/pads removed.
Result 19/24 (new misses: 6 hard cuts from the travel sequence, flat areas). Share copy _share.mp4 720p 23 MB for phone delivery
(remote file limit 30 MB). Lesson: user wants each spoken line SHOWN literally (numbers -> crowds, places -> travel sets).
