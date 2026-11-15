---
name: irula-short
description: "\"Why Florida Flew In Two Snake Catchers From India\" (2017 Irula trackers Masi Sadaiyan + Vadivel Gopal, Everglades pythons, Key Largo missile base): Meshy 3D python + 3D Labradors rigged in Blender, three.js Everglades; DONE 2K 22/24 + motion PASS 2026-11-16"
metadata:
  node_type: memory
  type: project
  originSessionId: be36eede-2e0c-401a-8709-73a5d8d88a87
  modified: 2026-11-16T01:00:00.000Z
---

Replacement for the rejected snake-charmer short, chosen by the user 2026-11-15; cast gate passed ("yes, casts look good proceed"); the user then
asked for 3D dogs ("you can go with 3D dogs") and a natural tracker's crouch for Masi.

Story: a month-long 2016 contest, over 1,000 hunters, 106 pythons; Jan 2017 FWC + UF/IFAS bring two Irula snake catchers (+ two translators,
tire irons); they read the ground while Auburn detection dogs follow the scent; 14 pythons in two weeks, four in an old Cold War (Nike
Hercules) missile base on Key Largo, one a 16-foot female; Irula co-op (1978) milks venom for India's antivenom; payoff "America built
that base to guard the sky. Two men from Tamil Nadu just checked the ground." End card: PIB Padma Shri photos (GODL-India) + Miami Herald
and USFWS headlines. Real people shown only doing documented things; the gadget hunter is invented (labelled in YOUTUBE.md).
Facts + not-used list: ~/irula-short/SCRIPT.md (68 pythons was 2013, not 2015; Metzger's 7-of-14 single-origin; 27-foot shaft dropped).

Files: ~/irula-short (SCRIPT.md, voice.txt, voice_vs/ incl. local make_voice.py, gen_timeline.py, audio/irula_audio.py, shots.md, YOUTUBE.md,
characters/ sheets + tests, meshy/ (design pngs, raw GLBs, tasks.json), blender/python_rig.py + dog_rig.py + rigkit.py, qa/ (draft.sh,
gates.sh, final.sh)). Code elephants-bees src/videos/irula: places.ts (coordinates), eworld.ts (Everglades: water with base hole, marsh
texture, levee, instanced sawgrass with wind sway, hammocks, airboat, lights), sets.ts (contest pad + tally board, porch tank, missile base
with pits + launcher rail, Tamil Nadu village + co-op, jet, egrets), python3d.ts (track-following spine solver: trailTrack, polyTrack,
coilTrack), dog3d.ts (walk/sniff/alert/idle, black coat recolour in the shader), story.ts (27 word-keyed shots, whips, cast, 3D states),
IrulaShort.tsx, IrulaSheet.tsx, IrulaWorld.tsx; entry src/irula-entry.tsx; scripts/irula-render.mjs, irula-stills.mjs, irula-floor.mts;
public/irula (python.glb, dog.glb, assets/ Poly Haven, real_*.jpg).

Meshy: 40 credits (python 6 + 15, Labrador 4 + 15), meshy-t2.5 smart topology 20k + meshy-n1.

Delivered 2026-11-16: ~/irula-short/Why_Florida_Flew_In_Two_Snake_Catchers_From_India_2K.mp4 (1440x2560, 1708 frames, 56.9 s) + _phone
(1080p, 96 MB, crf 19 capped 14M; crf 17 uncapped gave 304 MB because of the sawgrass detail) + _share (720p 2-pass 3 Mbit/s, 21 MB);
subtitles_en.srt; YOUTUBE.md. Gates: score 22/24 (misses only voice over bed 9.5 and pitch 136.4), motion 16 % low secs / mean 5.30,
blink 0/0 whole + lower half, floor check 0 events, every beat frame checked at full size (no face cut at an edge). Whole 2K render
~5 min on this Mac (6 chunks of 300 frames, concurrency 1); Colab never needed (Blender rig jobs took seconds locally).

Lessons:
- Long snake from Meshy: ask for it lying straight (side view, 16:9); rig one spine chain from the snout; in three.js aim each bone at the next
  joint on any track with parallel-transported twist: slither on a fixed wavy trail (no sliding), coils, hauled along hands, over a tank rim.
- Quadruped (cow_rig.py pattern) works for a dog: lower the neck pivot to the chest or the nose cannot reach the ground when sniffing.
- A 3D object created after the first React render sits at the origin with visible=true in stills: run the per-frame 3D update once right
  after the assets load (update3D in IrulaShort.tsx).
- make_voice squeeze cut stop closures ("snake catchers" -> "hatchers"): keep quiet runs <= 110 ms.
- Planes crossing a pit: cut the marsh texture (destination-out needs an opaque fillStyle) and give the water plane a ShapeGeometry hole;
  pit walls must not be coplanar with the extruded hole faces.
- Portrait frames: line things up in depth (carriers, haul line), not across x; launcher read as two sticks until it became one wide
  beam with a single hydraulic arm, seen from the side.
- Motion gate rose from 4.66 to 5.46 with dolly moves past near objects, walking extras, sawgrass wind sway, a crowd that mills
  (fast in the time-lapse), bigger cobra sway, and drifting leaves over the end card.
- Squatting rig cards (SQ_R) draw their body and pointing arm to the right of the anchor: a row of three squatters needs ~0.9 m spacing,
  fov 48 and a camera ~7 m away, or the end ones get cut at the frame edges in portrait.
