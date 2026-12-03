---
name: u2-ufo-short
description: "Overnight 2026-11-16 USA short \"Why 1950s Pilots Kept Seeing Fire in the Sky\" (U-2 / Area 51 / UFOs), zackd-3d-shorts, no characters, 4 Blender sets built in parallel by agents; Colab VM losses"
metadata:
  node_type: memory
  type: project
  originSessionId: e83069e2-993c-443e-8b8a-c8fc17ac5ffe
  modified: 2026-11-16T00:52:50.771Z
---

User 2026-11-16 ~00:00, going to sleep: /zackd-3d-shorts, USA audience, most hyped topic, can be >1 min, best camera/light/grade,
rich env, use Downloads assets + BlenderKit + Poly Haven, Blender-made models, no approval waits, "characters should not
appear for more than one second in any frame".

- Topic pick: 2026 Pentagon PURSUE UFO-file releases (first 8 May 2026) as hook; CIA history (Pedlow & Welzenbach 1992,
  released 2013) says silver U-2 at 60,000 ft caught the sun after dusk -> airline pilots' "fiery objects". Title
  "Why 1950s Pilots Kept Seeing Fire in the Sky" (59 near-copy Shorts exist; "fire" angle least copied).
  Must-not-say: CIA told people aliens; black paint was for UFOs (it was vs MiGs); U-2 retired (still flying 2026).
- Folder ~/ufo-short: research/RESEARCH.md, voice/ (default pace 0.875, then atempo 1.045 to fit 65 s band -> 63.98 s),
  blender/{desert,sky,office,drivein,planes}.py + *_shots.py + timing.py (one 30 fps timeline, shots cut on words),
  audio/ufo_audio.py (agent), finish.json, YOUTUBE.md.
- No cast at all (environment-led): planes, office props, drive-in cars. Hook frame 0 = airliner + glint.
- Parallel agents built: planes (U-2 + Super Constellation, procedural), Blue Book office, 1950s drive-in (Gaz-13 x61,
  saucer B-movie on screen, Milky Way) - each ~60-80 min, all good on first delivery. I built desert + sky myself.
- Desert lessons: sun 7 deg sat BEHIND western mountains (whole base in shadow, flat look); grey HDRIs read overcast;
  fixed with MULTIPLE_SCATTERING sky + emissive cirrus sheet (gold toward sun, pink overhead) + mirror-ish salt flat.
  4500 scrub copies with decimate modifiers made stills 8 min -> apply modifiers on protos so copies share meshes.
- Blender 5.2 sky: sun_rotation 270 deg puts the sun toward -X (Cycles pano test).
- Colab: two of three VMs died/never set up; VM1 vanished ("Pruned stale local session") right after cb.py bg's
  "restarting the session kernel" retry, taking ~870 rendered frames with it (never pulled). Launch jobs with one
  `cb.py sh "(setsid nohup blender ... &)"` instead of bg retries; PULL frames every few minutes; `tail` hid md5 lines
  once (all files were there). cb.py push uploads parts fine but its unpack exec can hang: unpack by hand
  (cat /content/_xfer/push_N.* | tar -xzf - -C DIR). One L4 alone: sky 1.2 s/frame at 2K EEVEE 24 samples.

Related: [[zackd-3d-shorts-skill]], [[dharmapada-short]], [[colab-blender-workspace]], [[shorts-score-floor-22]].

- 2026-11-16 ~08:20 delivered ~/ufo-short/Why_1950s_Pilots_Kept_Seeing_Fire_in_the_Sky_{2K,share}.mp4 (63.9 s) at
  16/24 + motion FAIL (mean 1.63): BELOW the 22 floor, disclosed. Misses beyond bed/pitch: picture change 8.4, camera
  moves/10 s 2.8, line density 0.046, ART detail 22.9, richness 3.73, voice gaps 4 (was 3 on the previous pass).
  Root cause: clean dusk-sky shots (~44 % of runtime) are smooth and the planes move WITH the camera (no subject motion).
  Fixes that worked: photo-sky cloud luminance multiplied onto the physical sky (flat areas 0.23 -> 0.09), office f/2.8 ->
  f/7.1 (detail 13 -> 21), voice breath trim 0.16 s in the audio script (first word 0.21 -> 0.05), 14-frame dissolves
  (cuts 6 -> 5). Volume "wisps" looked like white blobs (rejected). Second Colab VM also vanished mid re-render.
  Next time: plan busy frames + subject motion from the shot list (near clouds, things crossing, crowds) for any
  sky/aerial-heavy short; check one graded still per set with art_metrics before the 2K render.

- User review 2026-11-16 ~08:30 (after the 16/24 cut): opening plane "static" (move clouds/sunlight), first 8 s boring
  (move cameras, blinking growing fire "UFO style"), desert line too slow/plain, "show pilot inside the plane and sees the
  bright light", Area 51 "show some aliens like things" + aerial. Rework: airliner 420 m (was 1,400) over a fine 10 m
  cloud strip, banking moving camera from frame 1, glint flicker keyed per frame (blinks to ~30 %, grows, orange->red);
  cockpit set + 2 MPFB pilots by agent (FO points, captain face lit by flicker key, <=1.8 s face); modern Area 51
  perimeter by agent (real WARNING sign text, grey alien statue, black mailbox "UFO"); low fast drone over a dense
  Joshua/scrub band + dirt road + jeep. Result 20/24 (misses: line density 0.053, richness 3.96 + bed/pitch), motion
  2.87 (fail, was 1.63). Heavy unsharp (2.4) passes both but draws halos - rejected; voice-gap check jitters 3<->4.
- Review 3 (2026-11-16 ~11:00): "trees are not connected" (desert.py joshua_tree started child branches one segment past
  the parent end -> fixed: start inside the parent end, matching radius) and "aeroplane running from runway to the sky
  feels very disconnected" (D4 runway -> K8 high sky cut) -> K8 moved into the desert set as ONE take: roll, lift-off,
  pogo wheels drop, 16 deg climbing left turn into the sunset, runway pan blending into a drone chase. Low D1 drone flew
  through a JT crown (frame 399, counted as a hard cut) -> sink JT instances within 9 m of the camera path.
  v3 delivered 2026-11-16 ~12:40 at 20/24 (line density 0.055, richness 4.014 vs 4.026), motion 2.99.
