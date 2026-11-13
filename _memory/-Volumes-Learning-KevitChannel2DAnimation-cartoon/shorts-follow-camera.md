---
name: shorts-follow-camera
description: User rule 2026-11-12 - the camera must FOLLOW (ride a mover from place to place, each move handing straight into the next), not glide-and-hold; and leads must not reuse the repeated house face
metadata:
  type: feedback
---

On the cockatoo short the user said: "our camera moves but doesn't follows, In RicksClips and others copying his strategy, they actually follows the camera, one completes another starts right there." Also Gary "does not look good now and has been repeated multiple videos".

**Why:** glide-and-hold keys with per-segment easing stop at each key; scene changes used whips/dips. The reference rides a subject (a thrown thing, a bird, a character) into the next place.
**How to apply:** join camera keys with a Hermite spline (cstory.ts `flow`), anchor keys to movers (`ka(anchor, f, offset, lookOffset)`), and plan a mover for every place change (a guide animal, a thrown prop, a vehicle). Design leads with the face2 kit (face2.ts) or new parts, not the default head(). Related: [[cockatoo-bin-short]], [[retention-story-short-skill]].

Exception (2026-11-13): the follow camera starts after about 2 s. The first 2 s hold one shot with the action moving inside it ([[shorts-first-2-seconds]]); Sydney, which travelled from frame 0, lost 41 % at the start.
