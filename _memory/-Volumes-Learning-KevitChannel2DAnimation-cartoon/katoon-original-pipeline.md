---
name: katoon-original-pipeline
description: "User rule 2026-11-24: ask Katoon Original vs Old pipeline EVERY video (cartoon-3d-short, zackd-3d-shorts); Original = ~/.claude/skills/_katoon_original (Mor 3D peacock mascot, teal ink, Baloo captions, mute test, own bands)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 83b8b813-fece-4a21-b2bd-d08ef13c2b4c
  modified: 2026-11-24T08:29:09.363Z
---

After a YouTube video warned that copying Ricks Clips risks losing monetisation (inauthentic content rule, July 2025), the user asked
for an originality layer: "make it a choice for me everytime I am going to generate the video", "use a 3D peacock as our mascot",
"You must confirm me to go with old or to add this pipeline". They mostly use cartoon-3d-short and zackd-3d-shorts.

**Why:** our three.js look and scorer bands were measured off Ricks Clips, the zackd look copies Zack D arrows/X marks, and shorts
shared one template; YPP reviewers can call that inauthentic.

**How to apply:** first reply to every new short asks "Katoon Original (Recommended) / Old pipeline" (AskUserQuestion, with the
voice engine, Blender host and pace questions); never assume. Original = follow `~/.claude/skills/_katoon_original/ORIGINAL.md`
(second question call: format + narrator). Step 0 blocks are in both SKILL.md files, retention-story-short and katoon-video-playbook.

Facts measured while building it (2026-11-24):
- Reference ink is warm plum (Lab a 11, b 1, hue 5 deg); maroon was rejected for the same hue; Original ink = peacock teal #0E3B43.
- Mute test (`scripts/mute_test.py`): old three.js shorts median look_ratio 1.56 (Hawa Mahal FAIL), Blender shorts 1.87; coarse, the
  blind reviewer is the real gate.
- `score_short.py --bands katoon` = our top 8 (Irula, Howrah, Dharmapada, Lingaraj, Kolkata, Puri, Sanchi, Trincomalee); leave-one-out
  22,22,22,22,22,20,16,16; Gir out-of-sample 22/24. Our narrator 138 Hz and voice-over-bed 11 LU are now in band.
- finish_short.py `"identity": "katoon"`, `caption_keys`, `wipes`; without them output is byte-identical to before.
- Mor built 2026-11-24 (user: "build Mor in Blender, name is fine, use sketchfab for model"), APPROVED by the user 2026-11-24 ("yes"); master copy in _katoon_original/mascot/ (mor.glb, packed mor.blend); build folder ~/mor-mascot
  (out/mor.glb 64 bones 13 clips, gate sheets out/gate/, out/mor_motion_preview.mp4, CREDITS.md). Body = Sketchfab "Indian Peacock -
  Fanned Tail Bird" by s8819296 CC BY 4.0 (credit every video); rig, eyes, beak hinge, ankle thread, 35-column feather fan (folded = rest
  pose) and clips are ours. Weak points: graphic eye-spots, flat fan back, plain lid. Details + gotchas in mascot/MASCOT.md.

Related: [[retention-story-short-skill]], [[zackd-3d-shorts-skill]], [[character-approval-gate]], [[voice-engine-question]], [[shorts-score-floor-22]].
