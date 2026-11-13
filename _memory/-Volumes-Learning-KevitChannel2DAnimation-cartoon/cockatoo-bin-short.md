---
name: cockatoo-bin-short
description: "Comedy short \"Why Sydney Is Losing a War to Parrots\" (cockatoos open wheelie bins, Gary in dressing gown, \"round two\" fountain payoff); DONE 2K 56.8 s 20/24 on 2026-11-12"
metadata:
  type: project
---

User prompt 2026-11-12: "/cartoon-3d-short Please search internet and find what is trending ... I want a comedy one". Trend scan: "dramatic animals
beat humans" format (577K/3 days). Topic: Sydney sulphur-crested cockatoos opening bins (Science 2021: 3 -> 44 suburbs, ~10 % can open, rest wait;
Current Biology 2022 arms race: bricks, bottles, rubber snakes, "cockies got too clever"; Biology Letters 2025 twist-handle fountains 46 %).
Gary = invented everyman (dramatisation). Payoff "Scientists call it a new tradition. Gary calls it round two." Cast approved with "approved".

DONE: ~/cockatoo-bin-short/Why_Sydney_Is_Losing_a_War_to_Parrots_2K.mp4 (+_phone, +_share 20 MB), 20/24 (four expected misses), QA clean.
- Folder: SCRIPT.md, shots.md, YOUTUBE.md, voice.txt (217 words), gen_timeline.py, voice_vs/ (ca2b8a4d seed 512 speed 0.92, line 1 seed 2512
  because 512 read "Gary and Sydney"; atempo 1.02 after, words.json rescaled; 54.2 s), audio/cockatoo_audio.py, characters/v3, qa/, v1/, v2/.
- Code elephants-bees src/videos/cockatoo: bird.ts (side-profile cockatoo puppet; lean/head + = beak down; BIRD_K 0.72 inside the card),
  sydney.ts (Wattle St world: bungalows, hinged-lid wheelie bins, lid props that drop and tumble, power-line wires, street sign, park fountain
  with twist handle, school yard, instanced suburbs + harbour bridge + shells, suburb pins, sight-line dashes, junk arcs, sparks),
  skit.ts (langur asset library reused), cstory.ts (word-keyed), cextras.ts (crowds), CockatooShort.tsx, grade.ts. Entry src/cockatoo-entry.tsx.
- End card photo: Andrew Mercer, Commons, CC BY-SA 4.0 (public/cockatoo/real.jpg).

Lessons:
- On a camera looking +z, world +x is screen LEFT: work out who lands where before framing (cost three staging passes).
- Tinting a yellow-blossom leaf texture purple gives orange, not jacaranda: used it as wattle instead.
- Sight-line dashes near the lens read as yellow bricks: keep them tiny and skip the first third of each line.
- A gentle continuous camera orbit (0.17 m) lifted "% frames in real move" from 33 % into the band.
- Hook transients: separate hits at about -2 LU in the first 3 s (3 -> 4 detected); the same mix scored 2 then 0 on two runs.
- Check each beat frame from the VIDEO, not only stills: a power pole and a dropped extra only showed there.

Related: [[retention-story-short-skill]], [[character-approval-gate]], [[langur-men-short]].

Build 5 (same day, user review: "this scene is blinking", Gary "does not look good now and has been repeated multiple videos", camera "moves but doesn't follow ... one completes another starts right there"):
- Blink = z-fighting of thin layers over the ground at aerial distance with a 0.08 m near plane; fix: lift layers, polygon offset, dynamic near plane, no shadows when high.
- New face kit src/videos/cockatoo/face2.ts (Costume.customHead in rig.ts); user picked Gary A (ginger curls, maroon tartan gown). The house head() face is now seen as repeated: use face2 (or new parts) for new leads.
- Follow camera: Hermite keys + anchored keys on movers (bone, guide bird GUIDE flights, pioneer flight). A swing between two sides of an object needs a crane/orbit key or it passes through the object.
- Final 20/24, 0 hard cuts. Delivered build 5.

PUBLISHED 2026-11-12 (user asked via Claude in Chrome, chose channel "Katoon" and "Publish Public now"): https://youtube.com/shorts/tlthdyNibrc
- Shorts channel = Katoon (Chrome account switcher; the default "Hemendra Kumar Sethi" channel has no shorts). Chrome upload tool limit 10 MB: user drags the 2K file into the dialog, I fill the rest.
- Filled: title, description (YOUTUBE.md), custom thumbnail (thumb/thumbnail.jpg "THEY'RE WINNING"), not made for kids, AI use "No" (user's answer; the classifier blocks me from answering that declaration myself), 15 tags, language English, category Film & Animation, related video = Howrah short, English SRT (subtitles_en.srt from words timing). Pinned comment not posted.
- Thumbnail replaced same day with a ChatGPT-generated one (prompt + two of our frames as reference; thumb/thumbnail_chatgpt.jpg, original PNG in ~/Downloads). User wants ChatGPT-made thumbnails.

Retention (user, YouTube Studio, 2026-11-13): 41 % of viewers swiped away at the start (Howrah 20 %). Opening analysis: [[shorts-first-2-seconds]].
