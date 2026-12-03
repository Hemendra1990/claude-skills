---
name: colab-g4-first
description: "User rule 2026-11-26: Colab renders use G4 GPU first (cb.py up --gpu G4), L4 only as fallback when G4 is unavailable"
metadata:
  type: feedback
---

User 2026-11-26, during the Longwa render: "why aren't you using G4 GPU instead of L4? I need faster rendering", then "keep our first priority to G4, you can try now too". They sent a table that rates G4 as the best choice for Blender work.

**Why:** the user wants faster renders. L4 was only the colab-blender skill's default.

**How to apply:**
- For every Colab Blender job, request `cb.py up --gpu G4` first.
- If Colab answers Service Unavailable or TooManyAssignments (it did on 2026-11-24 and twice on 2026-11-26), fall back to L4 right away and keep retrying G4 in the background (`~/longwa-short/tools/g4_retry.sh`).
- When a G4 comes up, move the remaining ranges to it and stop an L4. Never run more than 2 VMs at once (a 3rd got VMs reclaimed).
- G4 costs more compute units; the balance was 533 on 2026-11-26.

2026-11-26 10:00: retries fail with TooManyAssignmentsError while 2 L4s run (the account limit is 2 VMs). To get a G4, stop an L4 first, then request the G4 before starting the job.
Related: [[colab-blender-workspace]], [[colab-watchdog]].
2026-11-26 20:44 (England batch): G4 = NVIDIA RTX PRO 6000 Blackwell Server Edition, 96 GB VRAM, 48 CPUs, 177 GB RAM. Got on try 5
after 4x TooManyAssignmentsError even with `colab sessions` empty; ~/england-shorts/g4_retry.sh + keepalive.sh.
