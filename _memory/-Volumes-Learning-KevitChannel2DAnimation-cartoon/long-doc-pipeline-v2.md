---
name: long-doc-pipeline-v2
description: User rules 2026-11-25 for long videos - US/UK audience, AVD 5:00+, Blender environments, exploded views, doc-* expert agents, 10 gates, anti-slop/YPP gate, topic by demand, full YouTube kit
metadata:
  type: feedback
---

On 2026-11-25 the user set the long-video pipeline (history-doc-long v2, skill rewritten that day; old SKILL saved as SKILL.v1.2026-11-22.md.bak):
- Audience USA/UK/other non-India; target average view duration 5:00+ (Trincomalee long got 2:25).
- "Give me a video idea for long form" = spawn `doc-topic-scout` (agent in ~/.claude/agents) to research demand; never pick by gut.
- Blender for environments; camera angles and storytelling first, via expert agents: doc-cinematographer, doc-environment-artist,
  doc-mechanism-artist, doc-story-architect, doc-packaging-lead, doc-originality-reviewer (all effort high).
- Models from Sketchfab (token SKETCHFAB_API_TOKEN in cartoon/.env) and other free sources; licence check, CREDITS.md.
- Exploded view of the item whenever the narration describes it (scripts/blender/exploded_view.py, self-tested in Blender 5.2).
- Not repetitive / no AI slop for YPP: scripts/originality_check.py + reviewer; channel_log.json holds past videos.
- Google Flow only when necessary; music/SFX free first, generate only if nothing free fits.
- Title, thumbnail, description = full YouTube kit gate (references/youtube_kit.md).
- Voice: ElevenLabs, fall back to VoiceStudio if ElevenLabs fails. Blender host for this film: Colab L4 + Mac.
- "Remove AI slop" = pipeline rules only; published videos untouched.

**Why:** Trincomalee long lost 70 % of viewers in the first 5 min; channel audience is 75 % India and unmonetized; YPP "inauthentic content" risk.
**How to apply:** for any long video load history-doc-long and follow its gates; keep the owner gate (Gate 6) before voice credits and final renders.
Related: [[trincomalee-long-doc]], [[katoon-channel-stats]], [[facts-primary-sources]], [[free-models-many-sources]], [[flow-minimal-own-3d]], [[agent-effort-high]].
