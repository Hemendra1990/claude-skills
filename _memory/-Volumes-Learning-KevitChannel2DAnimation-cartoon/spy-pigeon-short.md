---
name: spy-pigeon-short
description: "Short \"Why India Jailed a Pigeon for 8 Months\" (Mumbai 2023 spy pigeon = lost Taiwan racing pigeon); open world Mumbai-ocean-Taiwan; DONE 2K 22/24 on 2026-11-11, unpublished; zoom-bubble insets, instanced flock"
metadata:
  node_type: memory
  type: project
  originSessionId: 8f768333-dac9-47f2-9dff-5f5b0bed3224
  modified: 2026-11-11T03:02:05.242Z
---

User prompt 2026-11-11: "the current video didnt perform well. please create another shorts funny one, with lots of open world env", then
"you dont wait for my approval ... for this session" (cast gate waived for that session only; [[character-approval-gate]] still stands otherwise).
Topic after a YouTube scan: the pigeon Mumbai police held about eight months as a suspected Chinese spy (May 2023 to 30 Jan 2024), which the
inquiry decided was probably a Taiwan sea-racing pigeon. One 1.8M-view news short, no cartoon version. Angle: "not a spy, a racing pigeon who
lost, by three thousand miles". Hero is a pigeon again (the bird was part of the Howrah hit, [[howrah-bridge-short]]).
Facts and sources: ~/spy-pigeon-short/SCRIPT.md (PTI, AP, RFA, Taiwan News, AFP 2010). Said with care: "most likely" from Taiwan; "Nobody knows
how. Maybe he rode a ship"; the 2010 guarded pigeon without naming Pakistan; no joke about race deaths.

Folder ~/spy-pigeon-short: SCRIPT.md, shots.md, YOUTUBE.md, voice.txt (248 words), voice_vs/ (61.0 s, ca2b8a4d seed 512 speed 0.95; lines 2, 4, 6
re-rolled), gen_timeline.py, finals Why_India_Jailed_a_Pigeon_for_8_Months_2K.mp4 (370 MB) / _phone / _share (21 MB), audio/spy_audio.py ("The Suspect", E minor sneak tune + G major race tune, 177 cues), characters/, qa/, finals.
Code elephants-bees src/videos/spy (own entry src/spy-entry.tsx; scripts/spy-stills.mjs, spy-sheets.mjs, spy-tile.sh): cast.ts (bus film kit +
police, vet, dock, Taiwan looks; props lens, file, stamp, keys, cash, seed, flag, binoc; puppets `racer` front view with rings / board / spy hat /
headband / bib / wing writing, `racerFly` side view, `legs` insert), sworld.ts (one map along x: Mumbai jetty, cranes, containers, police station,
arcaded animal hospital with the cage, skyline, arch, sea bridge; ocean islands, rock stacks, boats, storm; cargo ship, race ship with crate lids;
Taiwan town with rooftop lofts, temple, tiered tower, betting square, terraced mountains; 2010 guard room far west), sextras.ts (crowds,
`makeBirds` instanced 1,500-bird flock with two wing frames, zoom bubble, dotted ocean line, feathers, wakes), sstory.ts, SpyShort.tsx, SpySheet.tsx.

Lessons:
- Zoom bubble: a round canvas-textured disc held 2.2 m in front of the lens (depthTest off) shows an insert (leg rings, struck-out icons, a
  results board) with no cut. Keep it in the top third, the subject in the middle, the caption at 68 %.
- Camera keys can carry an anchor (jeep, ship, flock, hero): position and look are offsets from a moving point, so follow shots need no
  special code. The next key's look target must stay near the subject or the subject slides out of frame during the blend.
- Two adults flanking a small subject do not fit a portrait medium shot: keep them within 0.75 m of centre for wides (camera 4.5 m or
  more) and slide them out of frame for close-ups.
- A camera that looks across a fast flyer's path sees background signs for 2 frames. Slow the flyer for the gag (1 m per frame) and put
  the sign 25-30 m behind at 2.2x size.
- Glare that looked like the sun was the fill light's specular on the water (roughness 0.25); water at roughness 0.7, metalness 0 fixed it.
  A white ship deck also blooms at sunset.
- Green hemisphere ground colour turns cream walls olive in shade; use a warm ground colour and a point light under any roof.
- Map pins, masts and banner poles near a flight path fill the frame; check every flight frame.
- World ink lines draw over cards and over the bubble. A colourless twin disc (colorWrite false) on the inked layer hides them inside the
  bubble; moving the bubble itself to the inked layer made it vanish.
- A flyer landing on a ship must not cross its containers: path it relative to the bow (overtake high, come down ahead, settle back).
- Score 22/24 (misses: voice over bed by the audible-music rule, narrator pitch); 3 hard cuts; a 2K render took about 9 minutes.
- American "writing" is transcribed "riding" (flapped t): fix in the caption map, not by re-rolling.

Related: [[retention-story-short-skill]], [[shorts-crowded-background]], [[shorts-show-every-line]], [[kolkata-places-short]].
