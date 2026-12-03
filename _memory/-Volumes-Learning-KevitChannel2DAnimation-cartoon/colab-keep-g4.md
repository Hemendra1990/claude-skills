---
name: colab-keep-g4
description: "User rule 2026-11-29: once a Colab G4 is obtained, keep it (keepalive) until the video is final; G4 is rarely available"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d4d98b58-caad-4170-bcee-dc0a0afec208
  modified: 2026-11-29T14:11:25.257Z
---

User 2026-11-29 (sloth bear short): "dont leave the G4 unless the video is complete as it is not available most of the times".

**Why:** G4 requests fail with TooManyAssignments most of the time (3+ refusals in one evening); after the main render the VMs were shut down and
the fix re-renders then crawled on the Mac while G4 was refused again.

**How to apply:** after a render pass, do NOT `cb.py down` the G4; keep it with a keepalive and the world/shots still pushed, until the user has
the final video (fix passes come after review). Shut it down only once the video is declared final. Applies to every Blender render brief.
Related: [[colab-g4-first]], [[colab-watchdog]], [[slothbear-short]].
