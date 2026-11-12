---
name: langur-men-short
description: "Short \"Why India Pays Men to Scream Like Monkeys\" (Delhi langur men); final DONE 2K 56.4 s 20/24 on 2026-11-12 (build 23 + banyan and PM two-shot fixes) with BlenderKit modelled assets; blind panels 53.1 vs reference 56.4 of 80 (8 reviewers), not passed"
metadata:
  node_type: memory
  type: project
  originSessionId: c65de5d0-80d5-49ac-a68c-7e6be38f65c1
  modified: 2026-11-11T17:54:30.311Z
---

User prompt 2026-11-11: "/cartoon-3d-short search internet and find best topic ... target at least 2 lakh views within 2 hours ... build the video".
I told them no script guarantees a view count. Topic after a YouTube scan: New Delhi's langur men (clones all under 20K views, no cartoon version).
Hook "India's capital once fired a monkey, and hired forty men to scream in his place"; ending "the best man for the job was a monkey"
(Nov 2012 ban, 2014 forty mimics, 2023 summit cutouts that monkeys now sit on, Jan 2026 tender asking for a real langur). Cast approved with a plain "yes".

DONE: ~/langur-men-short/Why_India_Pays_Men_to_Scream_Like_Monkeys_2K.mp4 (1440x2560, 64.8 s, -14.0 LUFS, 330 MB) + _phone (1080p) + _share (720p).
Score 22/24 (misses: voice over bed by the audible-music rule, narrator pitch). short_qa clean; the only pops are planned impacts.
- Story folder: SCRIPT.md (trends, clone check, facts with sources, not-used list), shots.md, YOUTUBE.md, voice.txt (253 words), gen_timeline.py,
  voice_vs/ (65.0 s, ca2b8a4d seed 512 speed 0.95), audio/langur_audio.py ("cheeky march" MONK in G + THIEF in E minor, 250 cues), characters/, qa/.
- Code elephants-bees src/videos/langur (entry src/langur-entry.tsx; scripts/langur-sheets.mjs, langur-stills.mjs, langur-tile.sh): monkey.ts
  (macaque + langur costumes on the person rig), cast.ts (looks mimic 1-4, clerk, officerF, chief, handler, ranger, delegate 1-3, feeder; props
  tiffin, phone, banana(s), torn, slip, rulebook, leash, box, cap), dworld.ts (avenue along x: Secretariat + council gate + notice board, round
  Parliament, office with open ground floor, metro, PM office, banyan, summit stretch, arch; cutouts, convoy, jail bars, paper bits),
  dextras.ts (crowds: 40 men, 185 macaques, patrol, fired queue, city walkers, delegates), dstory.ts (word-keyed), LangurShort.tsx, LangurSheet.tsx.

v2 (same day) after the user's review of v1: "The monkey color is not looking good. At last show the actual reference and try to keep the video
between 51 second to 58 seconds." Changes: langur recoloured from flat silver to the real animal (greige fur #BDB29C, golden cream ruff and belly);
script cut to 207 words (metro, window climb, tall/grey/tail, moving the cutouts removed); 2.6 s end card with a real langur photo
(Jakub Hałun, Commons, CC BY-SA 4.0, credit on screen and in YOUTUBE.md) and two typed headlines. Final 56.4 s, 20/24 (new misses are the end card:
tail after last word, % voiced). v1 files are in ~/langur-men-short/v1, voice_v1/, voice_v1.txt, audio/langur_audio_v1.py.

v3 (same day, mid-turn feedback about clarity, ornamented colourful costumes and visible objects, [[shorts-crisp-ornamented-look]]): crisp surface kit, grass tufts,
neutral tone map + sharpen, actor canvases at 1.25, ornament system, closer prop shots. Final ~/langur-men-short/Why_India_Pays_Men_to_Scream_Like_Monkeys_2K.mp4
(56.4 s, 452 MB at crf 15, 20/24, brightness 0.621, saturation 0.473, surface detail 57 vs 34 before); v2 files in v2/. Skills updated to version 2
(retention-story-short references/crisp_look.md, templates/crisp_world, SKILL.v1.bak.md backups). 
v5 (2026-11-12, user: "build one more time, and review with him"): painted cloud sky, softer daylight, depth of field on the look point, lit actor cards,
softer mortar / road / grass, bunting, langur in a navy vest with sash and epaulettes, props 1.6x, field of view x 0.9 on low cameras. Final
~/langur-men-short/Why_India_Pays_Men_to_Scream_Like_Monkeys_2K.mp4 (56.4 s, 276 MB, 20/24, brightness 0.641, saturation 0.521, all ART checks in band);
v2-v4 in their folders. Review against the reference short: qa/review/review_sheet_final.jpg; two independent reviewer agents scored ours
(first -> final) colour 6 -> 7, texture 4 -> 5, lighting 4 -> 5, depth 4 -> 6, costume 5 -> 7, props 3 -> 5, composition 6 -> 7, clarity 6 -> 7 against
the reference's 8-9. Remaining gaps are listed in retention-story-short references/crisp_look.md. 
v6 (2026-11-12, user: "i think he has used assets using threejs, can you try that too"): real CC0 assets from Poly Haven in three.js
(src/videos/langur/assets.ts, public/langur/assets 44 MB + manifest.json): photographic detail + normal + roughness maps tinted by our palette,
sky HDRI as scene.environment, GLTF bench / picnic table / planters / plants / crates / bananas; plus real asphalt with painted lane marks, thin
grass blades, blob contact shadows, warm office floor, coloured tiffin. Final 2K 56.4 s, 509 MB at crf 15, 20/24, brightness 0.639, saturation 0.535,
colour richness 4.19 (was 4.04). v5 kept in v5/. Third independent review (before the last fix pass): texture 6, lighting 5, depth 6, props 5,
composition 6, clarity 7 vs the reference 8-9. Trap: a delayRender hold created inside the three.js canvas is too late; stills showed no assets
while the video did (brightness 0.752). The hold now lives in the outer component. Awaiting the user's verdict on v6.

Builds 13-17 (2026-11-12, user: "try and surpass the Reference levels. You can't fake it ... I can't rank below him"): real window geometry,
natural photographed stone colour, flagstone avenue, terraces, taller grass, clump canopies, per-scene sun direction and mood (sunrise, noon,
rain storm, afternoon gold), PM office rebuilt (plaque, bookcases, rug, chandelier), cartoon cardboard box, steel tiffin without the wire frame,
summit banners on poles, eight men variants, metro replaced by a garden, cameras restaged (hook two-shot, bench two-shot, patrol low).
Characters no longer receive shadows (their shadow twins smeared them); tree shade per actor. Final file is build 17 (20/24, brightness 0.651,
saturation 0.49); builds 13, 15, 16 are in v13/, v15/, v16/. Blind panels (four reviewers per build, not told which is ours), ours / reference of 80:
build 13 51.5 / 56.5, build 15 53.5 / 59.9, build 16 56.3 / 59.6, build 17 54.6 / 59.6. Not passed; I reported that plainly.
We lead on phone clarity and costume; we trail on texture, lighting, props. My reading: procedural geometry tops out near 55; the next
step is modelled asset kits (Blender + BlenderKit to GLB). The Blender socket 9876 was closed in this session. Method and lessons:
retention-story-short references/crisp_look.md (last section) and scripts/blind_panel.py. Sheets: ~/langur-men-short/qa/blind2, blind3, blind4.

Builds 18-23 (2026-11-12, user said "proceed" after my point list of why we trail; Blender was open): modelled assets from BlenderKit
(trees, shrubs, banyan root flare, lamp posts, cartoon car, sedan, coach, jeep, ceiling fans, filing cabinets, paper, telephones) exported
to GLB by elephants-bees/blender/langur/steps/export.py and loaded by src/videos/langur/bk.ts (manifest with licences in
public/langur/assets/kit/manifest.json); form shading on the flat cast; sixteen faces for the men, four langur variants; three-quarter
cameras at the gate; slab paving drawn in the shader; world-space wall UVs; low warm sun everywhere; storm as dusk with lit windows,
haze, puddles; office shot along the colonnade; framing with captions on legs. Final file is build 23 (523 MB, 20/24, brightness 0.681,
saturation 0.527); builds 18-22 in ~/langur-men-short/v18..v22, build 17 in v17. Blind panels, ours / reference of 80 (reworded prompt
from build 18, so compare gaps only): 18: 53.8 / 56.9; 19: 51.0 / 56.9; 20: 53.3 / 57.1; 21: 51.9 / 55.6; 22: 52.2 / 56.4; 23: 53.1 / 56.4
(builds 21-23 with eight reviewers). Not passed; gap about 3.4, steady for four builds. I reported every panel as returned.
My reading: flat outlined cards in a three.js world top out near 53 on this panel; passing needs a cast that takes real light or a
world in the cast's flat style, decided at the cast gate. Sheets: ~/langur-men-short/qa/blind5..blind10. Lessons: retention-story-short
references/crisp_look.md (last section), templates/blender_kit, templates/crisp_world/bk.ts.

Lessons:
- Colour an animal character from a real photo before the cast sheet: the silver-grey langur passed the gate on a sheet but read as metal in the film.
- To shorten after the build: keep unchanged takes, re-record only changed lines, `make_voice.py --skip-gen`, keep old beat names by mapping them to
  new words in gen_timeline (leash=one, temp=until, thieves=men), then delete the segments of removed beats; about an hour including the re-render.
- A parked prop is still in the world: the metro train "away" at +70 m sat inside the PM office.
- Monkeys as rig costumes (rig.ts `noNose`, `mouthY`) get every human gesture and prop for free; a black face needs pale brows and a lighter muzzle.
- VoiceStudio can hang mid-job (health stays ok, /generate never returns); stop the job, wait a minute, regenerate only the cut line, then
  `make_voice.py --skip-gen`. The 0.9 match fails on "lungoors / grey / thirty" although the take is word-perfect: read the transcript first.
- The narrator reads "langur" as "Langer"; "lungoor" gives the Indian pronunciation (captions map it back; "Deli" -> "Delhi").
- `mergeGeometries([])` throws "reading 'index'": guard lists built inside conditional loops.
- Grade for this sunny sandstone world: Gamma 1.25, saturation -0.14, brightness 0.05, contrast 0.38 (spy's 1.45 / -0.08 scored brightness 0.494 and
  saturation 0.581, both out of band). Measure 24 stills before the full render; video brightness ran about 0.04 under the stills.
- Caption line (68 %) vs faces: when the camera tilts up past a standing character his face crosses the caption; hold the look low until the
  word ends, or turn him away (`back: true`).
- A hand prop on the arm that points off-screen is cut by the portrait frame; hold it in the hand between the two characters.
- Pots, flowers or any small prop between a kerb-level camera and its subject become giant blobs; keep the near kerb clear.
- Voice brightness passed after equalizer +3.4 dB at 2.6 kHz plus a +1.5 dB shelf at 5 kHz.
- A 2K render of this world took about 8 minutes at concurrency 3.

Related: [[howrah-bridge-short]], [[spy-pigeon-short]], [[retention-story-short-skill]], [[shorts-crowded-background]], [[character-approval-gate]].
