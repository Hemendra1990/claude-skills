---
name: blender-host-question
description: "User rule 2026-11-13: for every new short, film or long film, ask first whether Blender runs on Google Colab or on the local Mac"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 22a0422e-c3f4-4345-8d8a-515dc8f7e203
  modified: 2026-11-13T12:16:18.815Z
---

User 2026-11-13: "when I ask to create new shorts or film or long film just ask me where to use blender at the google colab or in the local machine."

- Ask in the FIRST reply, before any Blender work (SDF cast, BlenderKit, GLB export, renders). Combine it with any other opening question. Skip it if the request already says.
- Recommend Colab L4 for heavy work. Recommend local for live viewport work over the MCP socket (`bl.py --step`) or tiny jobs.
- Written into the skills retention-story-short, cartoon-3d-short, cartoon-3d-long, cartoon-3d-film and film-studio ("Blender host: ask first").

**Why:** the user wants Blender load off the 16 GB Mac ([[kevit-channel-films]] RAM limits) but chooses per project.
**How to apply:** Colab answer → follow skill `colab-blender` ([[colab-blender-workspace]]). Voice pace is still asked at the cast gate ([[shorts-voice-pace-question]]).
