---
name: no-extreme-closeups-meshy
description: "User finds Meshy characters deformed/unfinished when the camera zooms in; keep faces at head-and-shoulders or wider, no hand close-ups"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4fa13bec-df67-4f6b-91a9-eeddfc810487
  modified: 2026-11-11T02:03:10.581Z
---

On 2026-11-11, reviewing the first "Super Mamu" film, the user said: "when zooming into the character they look deformed or unfinished", and circled a blown-up Kevit face in the thumbnail as "face is not clear". They also flagged a phone prop sitting "inside hand" and a jump-catch whose contact looked wrong.

**Why:** the Meshy family models are ~30k faces with 2K painted textures; a test showed faces are clean at about 1.6 m with an 85 mm lens but smear closer, hands are low-poly, and a subdivision modifier cracks the mesh at UV seams (my test, see [[meshy-for-characters]]).

**How to apply:** in films with these models, never frame closer than head-and-shoulders (the engine clamp is dist >= lens * 0.0175 m), replace hand inserts with medium shots, render thumbnails from 4K stills rather than upscaled crops, and avoid staging that needs exact body contact (catches, lifts) or check it frame by frame.
