---
name: overnight-autonomous-no-phone
description: "User rule 2026-11-26 night (England batch): no questions while they sleep, render the videos by morning, no phone version"
metadata:
  node_type: memory
  type: feedback
  originSessionId: cfd3c0e4-4b06-457a-96de-625500bf615f
  modified: 2026-11-26T17:17:26.315Z
---

User 2026-11-26 ~23:00, going to sleep during the England-history batch: "please dont ask me questions, think carefully and sensibly.
I am going to sleep. do not wait for me. I want the videos to be rendered, and this time dont create phone version. make sure videos
are created while I wakeup".

**Why:** they want finished renders waiting in the morning, not a gate that blocks overnight work.
**How to apply:** when the user says they are away/asleep, skip approval gates (cast gate etc.) and decide sensibly; run my own
reviews instead and list every gate I skipped in the morning report. Deliver 2K (+ share if the finish makes it) but NO `_phone.mp4`.
Keep the Mac awake (`caffeinate -dimsu`), keep Colab keepalive running, watchdogs on every long job.
Related: [[england-history-batch]], [[colab-g4-first]], [[character-approval-gate]].

2026-12-04 (dabbawala): user again slept mid-build and capped it: "maximum 3 rounds of fix is allowed" -> each review/fix loop (sets, cast, shots, final) gets at most 3 rounds, then ship the best and note the leftovers.
