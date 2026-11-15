---
name: dharmapada-short
description: "Short \"Why 1,200 Builders Feared a 12-Year-Old's Perfect Work\" (Konark, Dharmapada legend, zackd-3d-shorts): Meshy temple, storm sea kit, 1,200 crowd; DONE 22/24 2026-11-15 after ~9 h"
metadata:
  node_type: memory
  type: project
  originSessionId: e83069e2-993c-443e-8b8a-c8fc17ac5ffe
  modified: 2026-11-15T04:48:00.134Z
---

User 2026-11-15: /zackd-3d-shorts Dharmapada, Konark; eye-catching world, professional light + camera, Bay of Bengal sea properly
simulated, dark night + lightning. Answers: Blender on Colab L4; voice 1999 style (0.76).

- Folder `~/dharmapada-short`: research/RESEARCH.md (7 retellings graded), SCRIPT.md (fact table, must-not-say), voice_vs/ (voice.wav 52.75 s,
  words.json; TTS spellings "Dharma pada", "Bishu Maha-rana", "Narasingha Deva", "Oh-dee-sha" verified by ASR), blender/ (konark_set.py,
  storm.py, night_test.py, tkit.py, chars.py + vkit kit), meshy/ (konark_meshy.glb, task 01a1dd75, 35 credits; balance left 1), cast/ sheets.
- Policy: death never shown or placed (no edge, fall, sea, river; line "The legend says he gave his life, so that 1,200 men could keep theirs");
  upload "not made for kids"; boy crowns the PORCH (oldest versions), not a main tower.
- Set: Meshy model scale 28 (30.5 m), stairs face east (+X), crown = top 0.075 units split into "K Crown" (keyable), neck cap; FFT Ocean
  (JONSWAP swell + Phillips chop, foam) + Shore GN (waves damp, surface dives under sand at Shore X); storm kit: world blends storm deck/moon
  into sunrise HDRI by `dawn`, `flash` envelope drives bolts/lights/clouds, camera rain, glow+haze finish. Flames = crossed flame cards.
- Status 2026-11-15 ~10:40: cast + world look shown at the gate, waiting for yes. Next: shots (14 planned), CMU clips fetched to
  /Volumes/Learning/remotion-tmp/cmu (ladder 13_33/14_33, hammer 62_07, rope 81_07, scared 79_73, happy 79_69, crying 80_45...).

- User 2026-11-15: "For 1200 Builders...show as crowded in Drone view". Built crowd_bake.py (5 sculptors x 3 colour sets x 6 poses ->
  90 meshes, ~14.7k faces, 18 s) + crowd.py (GN Instance on Points, pick index base*6+pose, mallet cycle every 7 frames; gather /
  work / kneel layouts). 1,200 at 0.82 m spacing packs the court; drone stills out/crowd2/drone_1200.jpg sent. Mac 50 % still ~60 s.

- Cast approved 2026-11-15 ("yes, approved"); agent then fixed king scarf/crown, hair moustaches, beard, folds, barakoli fruit.
- Build: blender/short.py (13 shots, one timeline, cuts on lightning/time jumps) -> pack.py -> colab_push/short_packed.blend;
  3 Colab L4 VMs (kevit-blender, -2, -3) render 2K at ~5.7 s/frame (EEVEE 16 samples) into colab_push/frames; finish.json
  (labels "ODIA LEGEND", card_caption_y 0.90). Audio by agent: audio/dharma_audio.py (-14 LUFS, 0 voice gaps after compaction).
- Lessons: (1) iterating col.all_objects while keying hide_render stops after 2 objects -> use list(); characters/scaffold
  were visible in every shot. (2) 9:16 + sensor 36 mm AUTO fit => 30 mm lens sees only ~37 deg across: two-shots need ~8 m.
  (3) 25 shadow-casting torch lights + 1,200-man crowd: 35 s/frame -> shadows only on suns/keys, crowd LOD (C1_ decimated copies
  beyond 22 m via GN camera distance), rain as instances, temple decimated 0.4 -> 5.7 s at 2K. (4) Colab: a stale job kept
  rendering (10 Blenders on one GPU) - kill with pkill -9 -f '[b]lender -b'; check md5 of the pushed blend; cb.py bg/sh clients
  hang often but the VM job still starts. (5) voice gaps compacted AFTER keying -> retime() shifts every action key by the map.

- 2026-11-15 ~14:50: first full master 22/24 after finish-only fixes (soften strikes, dissolves, grade search, voice EQ in
  script); motion gate share 42 % PASS but mean 4.24 FAIL and an empty frame at 31 s (boy walked out of S8) -> fix render
  of S3/S5/S8/S9/S11/S12 with arc + tracking cameras into colab_v2/frames (finish.json prefers colab_v2, colab_s9, colab_push).

- DONE 2026-11-15 ~15:20: ~/dharmapada-short/Why_1200_Builders_Feared_a_12_Year_Olds_Perfect_Work_{2K,share}.mp4, 54.3 s,
  22/24 (misses only bed + pitch), motion share 40 % PASS but mean 4.35 FAIL (disclosed). User asked why it took ~9 h:
  the renders were ~1 h of it; the rest was 4 rounds of staging stills (my framing/visibility bugs), Colab client hangs,
  and scorer fixes. Next time: grey-box Workbench animatic of the whole film on the Mac first, keep one VM's Blender server
  open for stills instead of re-pushing 850 MB, score a half-res draft before the 2K.

Related: [[konark-short]], [[lingaraj-short]], [[meshy-monuments]], [[zackd-3d-shorts-skill]], [[character-approval-gate]].
