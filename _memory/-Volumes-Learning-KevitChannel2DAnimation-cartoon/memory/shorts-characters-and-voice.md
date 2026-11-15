---
name: shorts-characters-and-voice
description: User rejects bean-head/primitive cartoon characters and macOS say voices for shorts; wants ToonStudio-quality 2D characters and VoiceStudio narration that is continuous and loud
metadata:
  node_type: memory
  type: feedback
  originSessionId: ff39c713-079d-45cc-9814-8d1b427ee9ec
  modified: 2026-11-02T17:20:11.635Z
---

For the cartoon shorts (cartoon-3d-short skill), characters must be proper 2D cartoon characters at the level of the
channel's ToonStudio reference sheets (bezier silhouettes, #3A2416 outline, cel shading, glossy eyes, blush). The
user called the bean-head / ellipse-and-capsule animals "very bad" (2026-11-02). Narration must come from VoiceStudio
(local app, localhost:3900, profile "Shorts Narrator (EN)" id 3fd58826) and be continuous and loud — no gaps or
silences between words/sentences.

**Why:** the shorts carry the channel's brand; primitive characters and robotic gappy TTS read as low quality.
**How to apply:** humans = render ToonStudio rigs as sprites via Blender; animals = vector puppets from the skill's
templates/characters/animals.ts; always show a reference sheet before staging; voice via templates/voice/make_voice.py
(per-line generation + ASR check, pauses <= 70 ms, -16 LUFS). Skill updated accordingly ([[cartoon-shorts-pipeline]]).

User wants every new character kept as a reusable channel asset (2026-11-04): people live in
cartoon/assets/characters/<id> (character.json + puppet.json + reference_sheet.png, committed); 2D creature puppets
go into the skill library (templates/characters/*.ts + sheet jpg) and are listed in the skill's step 6.

Update 2026-11-05: new shorts use the brighter locked profile ca2b8a4d, not 3fd58826, and captions are now on (user approved). See [[retention-story-short-skill]].

Update 2026-11-05: for shorts, the user-approved bold saturated vector cast replaces ToonStudio sprites: see [[character-approval-gate]].
