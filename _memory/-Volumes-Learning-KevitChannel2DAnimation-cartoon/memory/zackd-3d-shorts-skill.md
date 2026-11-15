---
name: zackd-3d-shorts-skill
description: "Skill zackd-3d-shorts: Blender workflow for Zack D style 3D shorts from two tutorials; proven on the Lingaraj short; 2026-11-15 world kit (world_kit.py), finish tools, full-short playbook and Lingaraj worked example added (commit edc740d)"
metadata:
  node_type: memory
  type: reference
  originSessionId: ca797212-7878-475d-a15b-85367c3209aa
  modified: 2026-11-14T08:26:00.570Z
---

User 2026-11-14: pasted a six-phase brief (study two YouTube tutorials frame by frame, knowledge base, skills, bpy scripts, demo, QA) and said "please create a new skill called zackd-3d-shorts". One skill was built, not the five the paste sketched.

- Skill: `~/.claude/skills/zackd-3d-shorts/` (SKILL.md, references/, scripts/, demo/, examples/). Committed and pushed in the claude-skills repo (e32a75a, edc740d).
- Sources: osasart QN3BXWGj8kg (2:35:15, Blender 4.3.1, EEVEE 24 fps, one 289-frame take) and Zohraiz Studio 8-part "Man Freezes Legs" (5:15:46, 4.3.2, Cycles 30 fps, one .blend per shot). Method: 1080p download, 5 s contact sheets, 20 segment analysts, 2 consolidators, lead spot-checks (11 value groups, all matched).
- Both tutorials teach assemble-and-hand-key: library assets, stock rigs, poses every 6-12 frames, timing by sliding keys in the Timeline, no Graph Editor. Poses, camera transforms, sun rotations are NOT recoverable; only methods, panel values, key frames.
- Scripts (Blender 5.2.2): `selftest.py` 54 checks in about 8 s; `demo_scene.py` builds an original primitive shot (towel drop, arrows + X, frost wipe, glow) and rendered 96 frames at 540x960 in about 105 s on this Mac.
- Not installed here, so substitutes are labelled in the skill: Camera Shakify (noise-modifier stand-in), Human Generator, Sketchfab add-on. BlenderKit and MPFB are installed.

**Why:** the user wants a Claude-driven Blender production assistant for "a 60-second animated educational short".

**How to apply:** invoke the skill for realistic-3D explainer shorts; house rules (hook/script skills, cast gate, narrator, Blender host question) outrank the tutorials' TTS + CapCut steps.

Gotchas worth remembering beyond the skill text:
- `matrix_world` is stale until `view_layer.update()`; this silently wiped a rotation and hid the frost effect. Numeric checks passed; only a rendered still showed it. Always look at stills.
- Blender 5.x: `action.fcurves`, `scene.node_tree`, `cycles.feature_set`, `BLENDER_EEVEE_NEXT`, `sequence_editor.sequences` are gone; Glare/Lens Distortion settings are sockets; no Composite node.
- yt-dlp via `uvx yt-dlp --js-runtimes node`; subtitle fetches can 429 and abort the video download, so fetch video and captions separately. macOS `xargs -I` chokes on long commands; use a script file.
- ffmpeg `fps=1/5:round=down` contact sheets are labelled 5 s early.
- Study footage and frames were kept only in the session scratchpad, never in the skill.

**2026-11-15 (user: "update our skills ... so that it will help us building another video faster"):** added `scripts/world_kit.py`
(look, ground, haze, flag/bunting, recolour, camera_path + camera_report, aerial_clip, hide_offscreen, pack_for_colab; 12-check
`kit_selftest.py`), `scripts/tools/` (ph_fetch, grade, blink_scan, chunk_motion, config-driven finish_short matching the delivered
master, colab_render, colab_pull_frames: that wrapper itself never run), `references/workflows/full-short-playbook.md`, and
`examples/lingaraj/` (delivered build). Known open issue: the mist-pass haze draws a 1 px light rim on edges against sky (erode/dilate
did not fix it). The colab-blender edits from another session (parallel push, exec watchdog, safe bg restarts) were committed at the user's request as bf4fe66; its cb.py.bak files stay uncommitted.

Related: [[lingaraj-short]], [[zackd-ricks-wendy-study]], [[piplantri-short]], [[colab-blender-workspace]], [[blender-host-question]], [[shorts-3d-blender-cast]], [[retention-story-short-skill]].
