---
name: shorts-voice-pace-question
description: "User rule 2026-11-13: ask the voice pace for every short, default (0.875) or 1999 style (cyclone, 0.76); asked at the cast gate; Himalaya short uses 1999 style"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 02e24b3d-66ba-4b95-9130-0ef007f87229
  modified: 2026-11-13T10:07:05.042Z
---

User 2026-11-13 (Himalaya short request): "The voice pace will be same as 1999 Super Cyclone. for voice now update skill to ask the pace: default or 1999 style".

- Default: make_voice.py `--speed 0.875 --gap 0.035`, ~3.7-4.1 w/s.
- 1999 style: `--speed 0.76 --gap 0.04`, ~3.1 w/s ([[odisha-cyclone-short]]).

**Why:** the user liked the slower cyclone read and wants to choose per short.
**How to apply:** ask in the same message as the cast gate ([[character-approval-gate]]) unless the request names the pace; written into retention-story-short SKILL.md (Narrator, "Voice pace") and cartoon-3d-short step 3. At 1999 style write ~175-190 words to stay under the scorer's 65 s band ([[shorts-score-floor-22]]).
