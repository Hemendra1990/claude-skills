---
name: dharasana-telegram-long
description: 2026-12-06 5-hour autonomous long doc "The Telegram the British Empire Tried to Stop" (Dharasana 1930 + Webb Miller): photoreal Blender sets + owner's stickman cast, 12:43, delivered 16:00, not uploaded
metadata:
  type: project
---

Owner brief 2026-12-06 11:01 (away, 5 h): India freedom-struggle doc, history-doc-long + papercraft, cute stickmen in a photoreal 3D world. I picked Dharasana + Webb Miller (scout 31/35). /papercraft NOT used (conflicts with "realistic world").
Output: `Videos/Long/2026-12-06/dharasana-telegram/` (final/film_1080p.mp4 12:43 -14.1 LUFS, thumb A/B/C, docs/REPORT.md + YOUTUBE.md). Sources: `Projects/freedom-doc/` (RUNLOG.md has the whole timeline). Not uploaded; owner has not seen it.
**Why / lessons:**
- Colab exec flaky and pulls fail when one shot is split across slots on one VM; JPEG frames (FARM_FMT=jpg) cut transfer 5x; --every 2 (on twos) + cull.py halved cost. Set sync to VMs took 17 min per VM: avoid changing sets late.
- Hash seed: crowds seed with hash(): always run Blender with PYTHONHASHSEED=0.
- 24 'kept seed' stills (s01-s24) were never assigned to a builder until 14:35: assign EVERY row of the shot list before spawning builders.
- A bad archive image (webb_miller_portrait.jpg is a modern man, not Miller) nearly shipped: check archive stills by eye before compose.
- Compose chunks are keyed on edl hash only: re-run fallback/stills copy BEFORE composing; a corrupt PNG kills a whole act (scan frames with cv2 first).
**How to apply:** reuse cast/dharasana_cast.py + farm/ (render_shot.py contract, shot_farm.py, make_queue.py, fallback.py) for the next doc; see [[long-doc-pipeline-v2]], [[overnight-autonomous-no-phone]].

**v2 (2026-12-07):** alive cut rebuilt from the owner's 11-point feedback, final `Videos/Long/2026-12-06/dharasana-telegram-v2/final/film_v2_1080p.mp4` (12:43, not uploaded, owner asleep; v1 never to be uploaded with it). Retention doctor FAIL (blocker 0:36-1:24, needs narration trims), originality fixes applied. See [[long-doc-alive-feedback]] and the folder's docs/REPORT.md.
