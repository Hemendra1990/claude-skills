---
name: rig-quality-complaint
description: User 2026-12-01 (Gangasagar stylised film) - characters "not properly rigged": bent legs, narrow hands, fingers in different directions, bent arms; wants better rigged, better working characters
metadata:
  type: feedback
---
User 2026-12-01 after the stylised MPFB + CMU-mocap draft: "characters are not properly rigged, everytime there is an issue,
legs are bent, hands are narrow and fingers are in different direction or arm is bent ... I want a better rigged and better working characters".

Found on the final frames: offered hand curled into a clump palm-down, hip hand with a sharp wrist snap, hands small/narrow
next to the enlarged stylised heads, fingers clawing instead of wrapping a bar.
Causes (in our motion layer, not MPFB skinning): CMU data has NO finger motion and our `relax_hands` curls every finger bone
on its local X (MPFB finger bones have different rolls -> fingers point different ways, thumb never posed); our hand-written
retarget aligns bone directions but only approximates forearm/wrist twist; no foot IK (knees bend, feet slide); hands never
scaled up with the 1.2-1.3x heads; hand-keyed sheet poses reused in shots.

**Why:** the user has now rejected MetaHuman (deformed), realistic scans (tearing) and this (bad hands/legs) - body mechanics
are the deciding quality bar, more than style.
**How to apply:** before any cast is used in shots, pass a hard-pose motion test (walk, sit, grip a rail, hold out a hand palm up,
lift a child, point) with 4-view close-ups of hands and knees; use cleaned mocap with finger animation (Mixamo-class) or
solved finger poses per finger axis, foot IK with contact locking, hands scaled with stylised heads.
Related: [[realistic-scan-cast-rejected]], [[metahuman-pipeline]], [[stylised-3d-film-skill]], [[finger-grip-method]].
