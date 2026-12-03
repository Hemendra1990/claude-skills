---
name: slothbear-short
description: "Sloth bear Why short started 2026-11-29: Katoon Original, Bhopal stickman cast + Blender-rigged bear in three.js, ElevenLabs, ~/slothbear-short"
metadata:
  node_type: memory
  type: project
  originSessionId: d4d98b58-caad-4170-bcee-dc0a0afec208
  modified: 2026-11-29T06:42:50.510Z
---

Started 2026-11-29 from /zackd-3d-shorts "Animals far more dangerous than they look". Folder `~/slothbear-short` (research, script, voice, cast, world).

User picks: pipeline = "stickman blender created or already available characters, safer for inauthentic-content rule" (read as Katoon Original
rules + the approved Bhopal stickman kit [[stickman-3d-cast-approved]]); one animal deep Why; sloth bear over slow loris; speakers = 3D stickman
humans with narrator (Bhopal style); ElevenLabs, pace 0.76 + gap 0.04; render = Blender-built models in three.js (Bhopal recipe), Colab G4/L4 + Mac.
User wants: full scenes, properly rigged characters, background alive; tools Blender, three.js, Sketchfab, Poly Haven, Polyfork.

Facts: Dhamorikar 2017 PLoS One (Kanha-Pench: sloth bears top human killer 2001-2015, 16 of 47 deaths) + NatGeo 2020. Grades in research/RESEARCH.md.
ElevenLabs is now Creator tier (131k/month; 118k left 2026-11-29). SDK lives in ~/.venvs/eleven/bin/python, not system python3.
Narrator Victor Nqq3Kr2AiGtk9G8OYzDp (Bhopal); Chotu + Dadi auditioned 2026-11-29.

Related: [[bhopal-station-short]], [[katoon-original-pipeline]], [[voice-picks-by-ear]], [[character-approval-gate]], [[meshy-quadruped-pipeline]].
2026-11-29 ~12:20: voices locked by ear: CHOTU Bittu 4iqKdEXMW8NRF8USiS3Q, DADI Dulari wSMP2ehaozb5I36yi8vg, narrator Victor. Script approved
("Record as written"). Voice v1 recorded + LOCKED by user: ~/slothbear-short/voice/v1 (65.8 s, 2.64 w/s, 16 takes); ElevenLabs has no speed knob, natural
tempo matched the 2.6 w/s target. 3 builder agents started: bear (cast/bear), stickman cast (elephants-bees src/videos/slothbear/cast), world.
Beat plan: ~/slothbear-short/plan/beats.json (31 beats from voice/locked/words.json, cuts 2 frames before cue word, 2055 frames @30 fps incl. 2.6 s end tail).
2026-11-29 ~13:00 CAST APPROVED (stickmen + bear v2, user: "other casts are looking good"). World REJECTED in part: "add actual trees not low poly",
"make the environment as live as possible" -> low-poly blob trees banned for this look; realistic trees + max ambient life. World builder resumed for trees;
shot builder started in parallel.
Correction same turn: user "Bear, please import an actual bear downloaded which is already rigged" -> our built bear REJECTED; stickmen still approved.
User preference: realistic downloaded rigged animals + real trees over our own low-poly builds. Bear agent swapping to a downloaded rigged bear
(adapter src/videos/slothbear/bear.ts so shots don't change); world agent doing real trees; shot builder writing SlothBear.tsx in parallel.
2026-11-29 ~13:05 user supplied own Meshy bear (~/Downloads/Meshy_AI_A_large_black_bear_Arthur_Rackham_20250504_texture.glb/.fbx zip, copied to ~/slothbear-short/cast/bear_user/). NOT rigged (no armature in GLB or FBX), realistic black bear, open snarl mouth, 1.96 m. Bear agent told to rig it (quadruped IK) + sloth-bear texture edits, export sloth_bear_dl.glb.
2026-11-29 ~13:20 BEAR APPROVED ('Yes, use it'): user's Meshy bear rigged by us -> ~/slothbear-short/cast/bear/sloth_bear_dl.glb (sb_dl.py), 9 clips, cub 45 % in carry_walk. All cast now approved; waiting on real trees (world agent) + shots (shot agent).
World v2 (~13:25): real trees (Poly Haven bark/leaf atlas, impostor far forest), life2.ts (Sketchfab macaque-as-langur, goat, hornbill CC BY), 0.09 s/frame. Lead polish pass sent: realistic termite mound, Poly Haven rocks, real mahua flowers, textured village houses, realistic cow.
World v3 (~14:00): realistic mound (mound.ts), Poly Haven rocks, mahua corollas, textured houses + clutter, Sketchfab zebu (CC BY MilySonaManohar). World DONE; open: pale sunlit trunks, box houses, macaque langur.
Shots v1 (~13:50): SlothBear.tsx/shots.ts (44 shots, dissolves), draft ~/slothbear-short/final/draft2/slothbear_draft2_480.mp4 (render 84 s @480, ~137 ms/frame @2K). Lead review: Polyfork cat as tiger/leopard = toy -> fix round for downloaded rigged big cats, aerial opening, termite stream, bear tint. Sound agent started (mix_v3 template).
Mix v1 (~14:15): ~/slothbear-short/audio/mix.py (from bhopal mix_v3), -14.0 LUFS, TP -1.6, voice/bed median 11.4 LU, 87 SFX cues on frame; Freesound CC0 HQ previews; extra Chotu chant generated with his ElevenLabs voice (s29 line in mix.py). Not yet heard by user.
Draft3 (~14:25) sent to user: ~/slothbear-short/final/slothbear_draft3_phone.mp4 (480p + mix). Real tiger (kenchoo 'Tiger rebuilt'), jaguar as branch leopard, GremorySaiyan leopard run - CC BY, cast/animals_dl/CREDITS.md. forceMixerApply() fix in actors.ts; world/life.ts makeAnimal still lacks it. My open notes: shot 24 empty canopy, cub on back hard to read in 31a, chital low-poly.
User notes on draft3 (~14:35): tiger roar VFX; bear inside tree (shot 9); Chotu missing in Dadi's "quiet" shot; hands inside sari when picking; diya against body; walking/clapping needs wide + close; cub "looks like a spider"; Chotu cut off in "Dadi look"; background cows/dogs static; "looks not rendered and oversaturated, trees not normal". Told user: 2K = same renderer, look must be fixed now (halo sharpening, grade, trunks). Look pass -> world agent, staging -> shot agent; sound needs tiger roar update after.
~14:45 user on draft env: "whole environment looks like this. it must be natural" -> user chose MOVE TO BLENDER (photoreal world, Colab G4/L4 render) over pushing three.js.
Plan: world agent builds same layout in Blender (~/slothbear-short/blender/world, axis (x,y,z)_three -> (x,-z,y)_blender); shot agent bakes each three.js shot (camera, rigs, faces) to Blender via load_shot.py, so staging is kept.
~15:20 draft4 (8 staging fixes, tiger roar f121) + bake bridge done: bake.ts/SlothBearBake + scripts/slothbear-bake.mjs -> ~/slothbear-short/blender/shots/<id>/ (shot.glb + shot.json + faces), load_shot.py renders in Blender (EEVEE 33 % ~35 s/frame on Mac with world). All 44 shots baked. Lost in bridge: custom three.js shading, soft particles, diya halos, world-side life (Blender world must supply).
~15:45 Blender world done (~/slothbear-short/blender/world, build_world.py, packed colab/kanha_world_packed.blend 290 MB; Cycles 64 spp ~52 s/frame 2K on Mac, EEVEE worse). 2K Cycles test stills of shots (load_shot.py --out) look natural; sent with draft4 phone (mix v2: real tiger roar CC0 263115 f121). Gotcha: zsh `set -- $s` doesn't split words; use ${s%% *}. Disk ~30 GB free.
~15:55 user approved Blender look: 'Yes, render it'. Render farm agent (Colab 2 VMs G4/L4 + Mac, load_shot.py --range, frames ~/slothbear-short/final/frames/####.jpg) preparing; GO after GROUND_DONE (world agent) + POSE_DONE (shot agent, picking pose 15a-16b).
~16:30 GROUND_DONE (24.7k grass clumps, real-size litter, canopy-shade soil). Waiting POSE_DONE (16a head-in-torso fix) then READY_TO_RENDER + GO to farm agent.
~16:45 GO sent to render farm (READY_TO_RENDER). 16a accepted (reads standing-low). Known bug: load_shot material map made Dadi's white hair black - farm agent fixing before launch.
~17:05 render running: G4 (RTX PRO 6000, 2 workers ~2.7 s/frame), L4 (G4 refused TooManyAssignments) ~18 s, Mac ~18 s; 32 spp + OIDN; ETA 18:10; CU 246.5 burning 13.5/h. Finish agent started (captions, proof end card w/ Commons photo, gates, YOUTUBE.md). Note: Mor renders pastel blue in Blender (bridge material).
~17:30 758/2055 frames. Defect: load_shot particles render as hard orange balls (shot 4 f190) -> farm re-renders particle shots with load_shot_v2 after main pass; finish waits for frames/RENDER_DONE. Also noted: cloth colours read pastel in Blender (AgX), 15a still old bent pose.
~18:35 render DONE 2055 frames (2 G4 RTX PRO 6000 + Mac, 88 min, ~33 CU, 217 left). Lead check found: bear untextured grey in 21b/22, leopard on floating plain cylinder (22), stray icosphere (24) -> patch re-render; RENDER_DONE removed until patched.
~19:35 fix3 done (bear spec off, real branch shot 22, kites, icosphere deleted in loader). fix4 (coat gamma 1.35 x0.5) re-rendering bear shots 17b/21b/22/26a/26b on Mac (G4 refused); lead found fix4 crushes shaded bear to silhouette -> choose fix3/fix4 per shot, keep fix3 for 22. Lesson: user Meshy bear texture albedo ~0.03; test bear material in shade AND sun.
~19:40 user: 'please do it faster, my uploading time is going away' -> finishing v1 NOW from current frames (fix3), essential gates only (katoon score + motion), mute/blind after delivery; fix4 bear touch-up -> frames_swap for a quick re-encode later. Lesson: user has an upload deadline in the evening; deliver an uploadable version first, polish after.
~19:55 DELIVERED upload-ready v1: ~/slothbear-short/final/slothbear_2k.mp4 (68.5 s, 569 MB) + slothbear_phone.mp4 + YOUTUBE.md (title 'Why India's Goofy Sloth Bear Killed More People Than Tigers'). Score/motion gates running after delivery. G4 sbE kept alive per user rule; fix4 bear touch-up -> frames_swap, re-run finish/RUN_FINISH.sh (~12 min).
~20:00 USER APPROVED FINAL ('it looks good'). G4 sbE shut down, 0 active assignments, 209.30 CU left. Fix4 touch-up dropped. Final = ~/slothbear-short/final/slothbear_2k.mp4.
OUTCOME 2026-11-29 ~20:05: FINAL approved by user ("it looks good"), includes fix3 frames (real branch shot 22, kites, no sphere). Gates on final: katoon 17/24 (misses picture change 18.78, camera moves 3.5/10s, brightness 0.378, sat 0.371, voice-over-bed 26.6 dB [scorer can't hear real ambience], pitch 156.8 Hz, early transients), default 19/24, motion FAIL (84 % low, mean 1.81), blink 0, mute test look_ratio 1.94 PASS but blind reviewer called it "realistic 3D explainer like Zack D Films, with stickmen dropped in" = FAIL. ~40 CU total, 209.3 left.
Lessons: photoreal Blender forest = dim + calm -> brightness/motion/score misses; bake bridge kept staging but lost dissolves (re-added in finish) and custom shading; Meshy bear albedo 0.03 needs material work before render; 3 extra fix rounds came from issues a lead full-res frame check found only after the full render - check one still per shot at 2K BEFORE the farm. finish_short.py gained opt-in keys frame_offset, card_live_bg, card_dim, grade_before_blend.
Thumbnails 2026-11-29: ~/slothbear-short/thumbnail/thumb_B_split.jpg (tiger 'NOT HIM' / bear 'HIM!', recommended) + thumb_A_rearing.jpg, Baloo ExtraBold, teal stroke, from final frames 1180/1040/1575.
