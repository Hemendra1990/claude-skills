---
name: cinematic-camera-3d-sets
description: "Owner wants the 3D sets to be felt through cinematic camera movement (crane, dolly, arc), not flat frontal frames with hold-and-whip"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 01f11387-40f5-4e19-9a46-3790f26bb268
  modified: 2026-12-07T03:47:15.564Z
---

2026-12-07, Akbar frogs short (flat card cast in a three.js palace), owner mid-rework: "missing 3D environements, feels all like 3D [my reading: 2D]. my set want to be 3D with camera movements ... to feel like a cinema. cinematic movement is must for better showing."

**Why:** The film used mostly frontal close frames with a held camera and fast whips between them, so flat card characters in front of a wall read as a 2D cartoon even though the set was 3D.

**How to apply:**
- Per shot, one continuous camera path through the set: crane down or up, dolly through an arch or between columns, arc around the subject. No hold-then-whip. (What I did: monotone cubic through the camera keys, shots start and end moving.)
- Stage in depth: something near the lens (frogs, guards, a bed post, columns), the subject, and architecture behind; pull back to show a subject deep in an arch.
- Check the set layout first (column and wall positions from the GLB) so the path does not run through geometry; survey stills from several angles before writing keys.
- This is also the honest way to earn motion-gate numbers, see [[no-idle-bobbing-lip-sync]] and [[motion-gate-what-scores]]. Related: [[long-takes-preferred]].
