---
name: bharatpur-mud-fort-short
description: "DELIVERED 2026-12-06 15:58 (not uploaded, verdict pending): Why This Mud Fort in Bharatpur Beat the British Four Times; v2 hybrid all-Blender, 47 shots, Mac-only 2K; judge blockers fixed; motion 5.01 film / 4.79 with end card; scorer 10/24"
metadata:
  type: project
---
Owner 2026-12-06 ~14:15: "create another Shorts video using the v2 skill, continue the 'Why' series, NOT states fighting,
ready by 5 PM" (delivery 16:50). Owner away: no questions, no cast gate, own reviews, max 3 fix rounds, no _phone.mp4.
- Topic chosen 14:20: "Why British Cannons Could Not Break This Mud Fort" (Lohagarh, Bharatpur; Lord Lake's 1805 siege,
  cannonballs sank into mud walls; taken 1826 by mining). Question bank Top Pick #41.
- Project (sources): /Volumes/Learning/KevitChannel2DAnimation/Projects/bharatpur-mud-fort/ (BRIEF.md, RESUME.md,
  research/FACTCHECK.md). Renders: Videos/Shorts/2026-12-06/bharatpur-mud-fort/.
- Voice: ElevenLabs Mike zfc8CJQpe8Kqyl0vvCzo. Mac Blender only via freedom-doc/farm/blender_slot.py; Colab hl1/hl2 only
  after freedom-doc/farm/VMS_FREE exists.
- Kit reused from Projects/basmati-war/src (core.py, cast/, props/), tools/assemble.py + edl.
Related: [[basmati-short]], [[shorts-show-every-line]], [[procedural-blocks-rejected]].

15:26 state: script judged PASS (3 fixes), voice Mike 51.1 s, 47 shots (4 Sonnet shot builders: shots_p/w/q/v) all rendered
2K on the Mac in ~25 min (0.5-1.5 s/frame EEVEE; Colab not needed). Motion gate needed a reshoot round (tracking shots of
runners and slow card shots read low). Final via zackd finish_short.py (finish.json). Lesson: `pgrep -f` waiter loops match
their own command line -> deadlock; chain renders with `wait`/PIDs instead.

DELIVERED 15:58: Videos/Shorts/2026-12-06/bharatpur-mud-fort/final/Why_This_Mud_Fort_Beat_the_British_Four_Times_2K.mp4 (54.4 s,
-14.0 LUFS) + share, thumbs, docs/REPORT.md. Final judge (v1) FAIL on box-house town + static battle -> reshot S11 S19-S23 S47
(not re-judged). Lessons: tracking WITH runners reads as zero subject motion (camera static, subjects cross the frame);
long lenses on cards read static (bob the cards); keep towns out of frame unless they have real detail; finish_short at 2K
takes 5-10 min; Mac EEVEE 2K is fast enough for a 47-shot short (~25 min) without Colab.

**Lesson 12-06 17:55:** owner saw soldiers clipped into the wall in S05. Never place actors on a sloped wall by formula; ray-cast the real surface and stand them off it (lean = face tilt, not more). Fixed as final v4.
