---
name: shorts-generation-mode-question
description: "User rule 2026-12-03 - every new short first asks \"how do we generate this video?\" (Hybrid colourful state-vs-state genre vs single-style); the hybrid genre is a liked one"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4075390c-8f77-4789-8a6c-26e1e1eea24a
  modified: 2026-12-03T16:03:14.066Z
---

After shipping the Gir lions short (2026-12-03) the user said: "Please update the shorts pipeline to ask us how we want to generate the video. this is one of the genre I liked it."

**Why:** the hybrid colourful state-vs-state genre worked for them in three shorts: rasagola (published, 13K+ in a day), hapus and Gir lions ([[girlion-short]], [[rasagola-short]], [[hapus-short]]). They want to pick it on purpose each time instead of having the agent default to one character style.

**How to apply:** the first question call of every new short asks "How do we generate this video?". The options are Hybrid colourful state-vs-state (all character styles, one story role each), Single-style story (Moscow recipe), or Single-style explainer. The character-style question follows only for single-style. This is written into `~/.claude/skills/cartoon-3d-short-v2/SKILL.md` Step 0. The recipe is in `references/hybrid-colourful-genre.md` (kits in `elephants-bees/src/videos/girlion/`). With "dont ask", pick Hybrid for an Indian two-sides rivalry topic. This sits alongside [[katoon-original-pipeline]], [[character-design-question]] and [[voice-engine-question]].
