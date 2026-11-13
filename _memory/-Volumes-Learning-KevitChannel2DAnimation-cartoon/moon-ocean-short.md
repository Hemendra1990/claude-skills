---
name: moon-ocean-short
description: "User's dream project 2026-11-12: what-if Moon with air and oceans short; family day trip that lasts a month (one Moon day); v1 18/24 rejected as static; v2 DONE 2K 53.6 s 22/24 2026-11-12"
metadata:
  node_type: memory
  type: project
  originSessionId: b6ade328-647d-477f-a7f6-11b4b3429fad
  modified: 2026-11-12T14:17:02.302Z
---

User prompt 2026-11-12: "/cartoon-3d-short What if Moon had water and environment like us. This is my dream project, so think carefully. We will be taking people from Earth to moon, and show them a dreamy world."

Story: Dad (doubter, "a rock with a puddle, one day is plenty") books a day trip; one Moon day = 29.5 Earth days. Wonders: splash down in the Sea of Tranquility (astronomers thought it was water), kids jump a beach hut, ice cream falls slowly, taller slow waves, Gran flies on strapped wings, Earth fixed in the sky, two-week night under a full Earth; turn = tidal locking (dancer facing her partner); real-life line = volcanic atmosphere + polar ice; payoff "Then he booked another" loops to the hook. 215 words.

Folder ~/moon-ocean-short (SCRIPT.md with trends, facts, sources, not-used; voice.txt; characters/v1-v3, scene_v1-v2). Code elephants-bees src/videos/moon (copied from cockatoo), entry src/moon-entry.tsx.

Honesty decisions: Earth drawn at its true 1.9 deg size at 57 deg up; big-Earth shots use a long lens looking up. Flight is "might be possible" in the literature (Collins & Graham 1994), wings drawn large (about 6 m2). Wave height number not used.

Status: cast approved with "yes" 2026-11-12 (Earth kept true size, long-lens hero shots). Voice 52.0 s (ca2b8a4d seed 512 speed 0.97), total 54.5 s with end card. Build: world moonworld.ts + moonsets.ts (spaceport x 6000, space y 30000, cabin, beach), story mstory.ts (word-keyed, 7 white cloud dips between places), MoonShort.tsx; audio ~/moon-ocean-short/audio/moon_audio.py.

Lessons: a 3D orbit ring in space left a black band that survived disabling AO, ink and DOF; replaced with a 2D SVG diagram. A low sun hides behind the palm line; keep day sun el >= 0.5. Lathe rocket on its side looks wrong to a world-up camera; keep it upright and put the Moon above it. A curling wave lip hides the surfer; use a plain steep face and shoot from the side. Related: [[character-approval-gate]], [[retention-story-short-skill]], [[shorts-follow-camera]], [[shorts-show-every-line]].


DONE 2026-11-12: ~/moon-ocean-short/What_If_the_Moon_Had_Oceans_Like_Earth_2K.mp4 (+_phone, +_share 19 MB, subtitles_en.srt, YOUTUBE.md). Score 18/24: expected misses (end-card tail, audible music, narrator pitch) plus art misses line density, colour richness, flat areas (long-lens skies, space, cloud fly-through joins). No grain added to game them. 2K renders take about 70 s here. Every 2K render puts a solid white rectangle on 1-3 space frames (not in 0.4-scale stills); ~/moon-ocean-short/tools/fix_glitch.py finds and holds them. User verdict not in yet.

v2 2026-11-12 (user: "I dont like it, feels like Static images not like our last ones", then "get our score upto minimum 22-23, I cant negotiate"):
measured v1 motion (median optical flow 1.11 px at 180x320 vs cockatoo 2.25) and rebuilt the staging on the same voice: actors on paths/pose tracks,
zero-g cabin, two-pose animated extras, time-lapse beach, dance party, sea drains on camera, fire fountains, polar crater, kites, string lights,
dips cut to a third, follow pans. Narrator now reads the end card ("That's the real Moon. No oceans, but Dad's already packing."), spliced after
"another" so earlier timing holds. Final ~/moon-ocean-short/What_If_the_Moon_Had_Oceans_Like_Earth_2K.mp4 (+_phone, _share 31 MB, subtitles_en.srt);
v1 kept in ~/moon-ocean-short/v1/. Score 22/24 (only bed + pitch, the rule-forced misses); median flow 2.91. Line density 0.068 is the thinnest pass (min 0.067).
Gotchas: sun shadows in deep space blacked out the rocket body (turned off in space); LatheGeometry text came out rotated 180 deg (draw it flipped
in the canvas, u mirrored); mixML only mixed keys of the first preset (lost `space`); fliers offset along screen-down, not world-down, for a lens
looking 57 deg up. Related: [[shorts-score-floor-22]], [[shorts-no-static-feel]].
