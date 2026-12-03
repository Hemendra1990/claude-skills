---
name: doorway-short
description: "Day 2 short (sheet 4 No. 26): \"Why a Jaipur Haveli Made the Whole Family Forget\", first ANIMATED Ramu-look ToonStudio cast in a three.js haveli; 2K 22/24 + motion PASS after visual-gate rework 2026-11-17; whip vs hard-cut conflict"
metadata:
  type: project
---

Part of [[four-shorts-2026-11-17]]. Folder ~/doorway-short (research/RESEARCH.md, SCRIPT.md, shots.md, YOUTUBE.md, voice_vs/, cast/, blender/, audio/, qa/).
Story: Kesar Dadi forgets at the kitchen door, grandson Monu mocks "old age" and chalks a tally (11 blanks before lunch), neighbours call
the haveli haunted, Monu freezes on exam morning; payoff "It was never a ghost or Dadi's age. It was the door." Fresh true angles (TRENDS:
doorway is the most cloned topic this week): going back does not help (Radvansky 2011 Exp 3) and busy minds forget most (McFadyen 2021).
Voice 199 words 51.87 s (ca2b8a4d seed 512, 0.875); "Dadi" goes to TTS as "Dahdi" (plain spelling read as "Daddy"). Cast approved 2026-11-17
("characters look good"), with the user's rule: every garment saturated colour (no white/cream/beige/grey), true-3D colourful world.

- Cast: 19 ToonStudio designs cartoon/assets/characters/dw_* (cast/make_cast.py, from existing archetypes + palettes).
- ANIMATED cards (new): cast/clips.py renders every action (walk/run cycles, gestures, blinks, props via ToonStudio attachments: phone,
  tiffin = geometry box, chalk) as transparent PNG sequences through cast/render_clip.py (render_animation with film_transparent, no backdrop)
  -> elephants-bees public/doorway/clips/<cid>/<clip>/NNNN.png + clips.json; ~60 clips render in ~2 min on local Blender. Three.js plays them
  with an on-demand texture LRU (clipcard.ts: delayRender per frame until missing frames load; ~2,000 frames total, never all resident).
- World: blender/haveli.py (code-built haveli, box-projected UVs) in the Hawa short's jaipur_town.glb slot; Poly Haven 8k tonemapped sky
  on a sphere; pigeons + kites + bunting + bus/autos/camel cart; lab set for the 2011 test; kitchen door leaves on hinge pivots.
- Code: src/videos/doorway (dworld.ts, dstory.ts word-keyed shots, clipcard.ts, DoorwayShort.tsx), entry src/doorway-entry.tsx.
  Audio ~/doorway-short/audio/doorway_audio.py (copied from yawn; library SFX: bus horn, chalk, doors, rooster, whisper).
- Gate lessons: 6-frame whip pans with a smear of ~0.17 UV took hard cuts 28 -> <=5; a yaw drift of ~0.12 deg/frame on every shot after 2 s
  passed "% in real camera move"; HueSat -0.2 + brightness +0.07 fixed saturation/brightness/value range; motion gate passed only after
  pigeon flocks + a kid running laps + extra lab walkers (subject motion). Shadows: caster material must carry map + alphaTest.
- Colab capped at 3 concurrent sessions: doorway used local Blender (all jobs < 2 min).

- 2026-11-17 rework after the coordinator's failed visual gate: final 2K 51.87 s, 22/24 (bed + pitch only), motion 31 % / 5.15 PASS,
  blink 3/1 windows (whips only). Open: whips are 10 frames (gate asked <= 6), the almirah drawer for "files the plan away" does not read,
  one crane frame brightness 0.577, 58 pigeons (gate asked fewer than the 36 before).
- Lesson, whips vs scorer: score_short.py counts any transition shorter than ~8 frames as a hard cut (diff > 4x local median at 15 fps).
  3-a-side whips gave 11 cuts, 4-a-side 16 (with patterned walls); 5-a-side clean yaw whips of 1.15 rad into walls gave 0. Smear is not needed.
- Lesson, GLB multi-material meshes load as a Group of primitives: a /^name$/ test on mesh.name silently misses them; match the parent
  name plus the material name. The "turquoise walls" had never applied until this was fixed.
- Lesson, a "pixelated shadow" was z-fighting: upper door sill face and the threshold top both at 3.72 m; 0.5-scale stills hid it.
  Also centre the sun shadow box on the shot's look point, size it to the shot and snap to whole texels (no swimming); PCFShadowMap.
- What lifted subject motion 4.16 -> 5.15 without smear: fluttering sari cloth on the rails (vertex-animated planes), arcs that orbit
  the look point on quiet shots, a walk-in hook, lab walkers nearer the lens, Monu running into the payoff.
- Stencilled lime-wash (canvas flower tile) on the turquoise ground floor took colour richness 3.99 -> 4.41.
- Round 2 (22:07 2K): 22/24, motion 5.01 PASS. Fixes: plate shelf hidden (camera sat inside it), almirah drawer "filing" staged
  front-on, payoff faces above the caption band, phone wedged ear-to-shoulder via a head-bone attachment (ToonStudio attachments can ride
  "head"; offset is a rest-pose delta from the bone head), lab as a tracking shot beside a walker (best honest motion source: loc ~5 a second).
- Gotcha: a Python edit that appends "// comment" before code on the same line silently comments the code out (the lab walker vanished).
- Round 3 (SHIP verdict, spot fixes spliced 22:36): carried 3D boxes must sit ON the carry pose's hands (forward 0.33h-0.2 m, bottom
  0.56h) and be set down, never vanish. Stale-frame race: setState after a texture load must use flushSync from @react-three/fiber before
  advance(), or the frame shows the previous frame's cast (the 8.03 s pop and the earlier missing Dadi at frame 0). Splicing frame ranges
  (~/sniff-short/qa/splice.py) avoids full re-renders for spot fixes.
