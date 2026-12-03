---
name: stickman-long-skill
description: "New skill stickman-long (2026-11-20): Flow stills (0 credits) -> Depth Anything V2 Small layers -> SVG stickmen OR Flow-drawn anime sprites; stickman proof + 51 s Hindi anime horror test rendered; full 8-min film not yet made"
metadata:
  node_type: memory
  type: project
  originSessionId: 5cf7ac63-92ad-4d81-b944-5d3820fa775f
  modified: 2026-11-20T10:40:59.169Z
---

User asked 2026-11-20 to evaluate the Gemini 4 Neon "one image -> live Three.js scene" X post (@ai_for_success) + Shinya Ramen showcase +
Depth Anything V2 for long-form (min 8 min) stickman videos with Google Flow images, and to build a skill.

- Verdict given: yes, but DA-V2 **Small only** (Apache-2.0); Base/Large/Giant are CC-BY-NC-4.0 (the post used Large). Depth only gives
  camera parallax; characters are our SVG stickman rig, placed in the depth band under their feet with occluder mattes.
- Skill `~/.claude/skills/stickman-long/` (SKILL.md + references evaluation/flow_images/depth_parallax/stickman_rig/plan_format, scripts
  depth_layers / plan_from_lines / stick_plan / mix_film / render_film / frames_sheet, templates/remotion). Whitelisted in the skills
  repo .gitignore; NOT committed.
- Remotion project `/Volumes/Learning/KevitChannel2DAnimation/stickman` (lean, CSS-transform layers, no three.js). Depth venv `~/.cache/depth-venv`.
- Proof `~/stickman-long-test/final/stickman-long-test_1080p.mp4` (19.8 s, Ravi/Meena/chaiwala, street/living/night jungle): 1080p renders
  at ~real time, -14 LUFS, bed 12 LU under. Flow project "Nov 20 - 15:42" holds the 4 test images.
- Fixed a shared bug: cartoon-3d-long `voice_cast.py` ASR crashed on PyAV 19 (`metadata_errors`); now decodes with ffmpeg like make_voice.py.

**Why:** user wants a scalable faceless long-form stickman format. **How to apply:** next request with a topic -> run the skill end to end
(gate first); the untested parts are 50-image Flow batches (anti-automation risk) and authoring ~130 shots. Related: [[singing-stone-short]],
[[cartoon-3d-long-skill]], [[character-approval-gate]], [[shorts-no-static-feel]].

- Same day, user asked "Test with actual anime characters" then a Hindi psychological-horror narration with situation tones:
  ~/anime-train-test/final/anime-train-test_1080p.mp4 (51.4 s, -14.1 LUFS, "आख़िरी ट्रेन": Meera in yellow raincoat, ghost Arjun
  who has no reflection). Original characters (no franchise anime IP). Anime mode = Flow edits of one picture (plate, eyes
  closed, mouth open, angry) -> anime_cast.py sprites/patches -> breathing, blink, lip flap from stem, face swap, ghost fade.
  Flow edits are pixel-stable (<0.5 px). Lessons: keep characters off thin structures (plate re-draws pillar into the
  cutout), check feet dot (floor reflections), bash not zsh arrays for renames. Not yet shown to the user's ear: Meera voice
  (Twinkle) and tone choices. English stickman proof re-voiced after the Kokoro bug ([[voicestudio-tones-engine]]).
