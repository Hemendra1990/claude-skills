---
name: zelva-shorts-3d-skill
description: "Skill zelva-shorts-3d made 2026-11-27 from 5 Zelva shorts: they are AI film (not rigged 3D); skill = own Blender toon+ink path, 3 checkers; cast style unsolved, no short built yet"
metadata:
  type: project
---

User 2026-11-27 attached five Zelva Studio shorts (@ZelvaStudio) and asked: analyse each frame by frame (3D environments, rigging, dialogue + narrator, lighting, sound), "I want to create exactly like this", make a new skill `zelva-shorts-3d`.

- Premise corrected: the shorts are **AI-generated film**, not rigged 3D. Evidence: zelva.tv labels work "AI FILM" and its About page lists Midjourney/Seedream/Nano Banana + Seedance/Kling/Minimax/ComfyUI; frames show prop and costume drift, cloned crowds, garbled lettering. Files are 24 fps, not 30.
- Skill: `~/.claude/skills/zelva-shorts-3d/` (SKILL.md, references STUDY / script_formula / camera_grammar / look_bible / sound / build_paths / 5 shotlogs / lookdev image, scripts zelva_lint.py, zelva_beats.py, zelva_measure.py, zelva_look.py, lookdev_test.py). README row + .gitignore whitelist added in the skills repo; NOT committed or pushed.
- Format numbers: 85-105 s, 2.6-2.8 words/s, voice at 0.0 s, 2-7 character lines, a new composition every 1.5-1.8 s, 60-71 % of them reached by camera move, 0.8-1.3 visible cuts per 10 s, camera moving on 66-76 % of frames, peach-orange light vs blue-violet shade, yellow Futura Bold captions at 80 % height, mix -15 to -17 LUFS with a low drone bed.
- Default build path = own 3D (Blender EEVEE toon shader + Freestyle ink + MPFB cast via the Lingaraj vkit), because of [[flow-minimal-own-3d]]. Generated-film path is documented but needs the user to lift the 300-credit Flow cap.
- Look test (7 s per 540x960 frame on this Mac): sets, sun patches, ink work; MPFB man with big-head scaling reads as an inked cartoon, not the reference's caricature. Cast style is the open question ([[new-cast-style-search]]); three options are listed in build_paths.md for the cast gate.
- `finish_short.py` (zackd tools) gained an optional `font_caption_index` key (Futura Bold = 2); default unchanged.
- Five analyst agents were used; three hit the weekly usage limit at hand-back (logs were already on disk).

**Why:** user is looking for a new cast and video style and likes this channel's hero-story format.
**How to apply:** on a Zelva-style request invoke the skill; first reply asks pipeline (Original/Old), build path, voice engine, Blender host, and says in one sentence that the references are AI film and ours will be inked 3D. Untested end to end: no short built with it. Related: [[zackd-3d-shorts-skill]], [[katoon-original-pipeline]], [[character-approval-gate]], [[voice-picks-by-ear]].
