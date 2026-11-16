---
name: shorts-scenes-not-stickers
description: "User review of the yawn short (2026-11-15): explain with in-world scenes, not sticker bubbles or charts; no face held >1-1.5 s on a long line; venue aerial first; real fire; true 3D venue + varied camera angles"
metadata:
  node_type: memory
  type: feedback
  originSessionId: be36eede-2e0c-401a-8709-73a5d8d88a87
  modified: 2026-11-15T13:51:13.411Z
---

On 2026-11-15 the user reviewed the yawn short ([[yawn-short]]), which had scored 22/24 and passed the motion gate. They asked for a rework:
- **Explainers:** "it feels like a sticker, you must use scenes for explaining them clearly." This covered a round air-conditioner diagram bubble over a face and a "who catches a yawn first" bar chart card ("Not good showing this"). Explain a mechanism inside the 3D world instead: an in-world cutaway, real props, or a staged comparison (a wave of yawns spreading through family, then friends, then strangers).
- **Face holds:** "the character is being shown more than one second, yawning dialogue takes more time showing the same character." A kids line held one woman for more than 4 s. Do not hold one face through a long line. Cut or move across several characters and angles, with roughly 1-1.5 s per face unless it is the payoff.
- **Repetition and staging:** "characters are shown multiple times and lacks true 3D environment and camera angles are poorly used." Use varied extras from other shorts' casts, build a modelled venue in depth, and use drone, low, high, over-the-shoulder, dolly and crane angles.
- **Event shorts open place-first:** "first show the Mandap/convention center in aerial or drone view then to the chacha." This extends [[shorts-opening-place-first]] beyond monuments to event venues.
- **Light must match the line:** they wanted a morning environment where the line said morning. "One in the morning" (1 a.m.) read to them as morning, so the line became "By sunrise" with dawn light.
- **Fire:** "use the actual fire". Use real or realistic animated flames, not a cartoon blob.
- **Supplied designs:** the user supplied their own character sheets (Bunty Chacha, a wedding photographer). Rebuild those designs as our 2D vector rigs, and reuse existing models (a priest, crowd extras) when the user says they exist.
- **Meshy:** the user allowed Meshy for this short; the balance was 101 credits on 2026-11-15.

**Train X review (2026-11-15), same user standard:**
- The narrator naming a person ("Station master Pandey...") should show the place first, then bring the camera to him.
- Trains passing through people ("glitch").
- A flat-field drone shot "looks as a patch": add mountains and trees and shoot it cinematically.
- A track strip that "feels halfway cut".
- A man standing in a coach doorway in mid-air "is hanging, clearly specifies AI slop".
Check every frame for clipping, cut-off geometry and floating feet before delivery.

**Irula review (2026-11-16):**
- "the aeroplane seems to be broken": a procedural plane with detached engines and grey box "birds" reading as debris.
- "Landed from TamilNadu, show the TamilNadu state in India and use aeroplane to take them there": a travel line needs a map of the region and the journey, not a blurred sky.
- A flat top-down missile base: the launcher read as a stick and the python as a rope line.
- "snake inside table": a 3D animal intersecting a prop.
Use modelled vehicles (BlenderKit, Blender or Meshy). Run an intersection check for every 3D actor against props. Show the place named in each line.

**Irula review round 2 (2026-11-16):**
- "the trees and buildings doesn't look good": floating moss cards and blob trees. Use BlenderKit, Poly Haven or Quaternius trees.
- "motorboat in the water doesn't look like one": the user supplied a Meshy boat GLB.
- "for showing 16feet, please use camera above head": show a length with an overhead framing.
- "legs are inside the ground": crouch poses sank because the floor check tested a foot point, not the drawn pixels.
- The user then asked to "update the skill to check gate these visuals". That became retention-story-short `references/visual_gate.md` plus `scripts/beat_frames.py`: a mandatory gate (checklist A-L and an independent reviewer) before delivery.

**Why:** a short can pass every number and still read as flat. The user judges by eye, frame by frame.

**How to apply:** before the 2K of any short, review the frames for these points: no sticker explainers, no face longer than about 1.5 s on one line, the light matches the words, and the venue is shown in depth. Related: [[shorts-show-every-line]], [[shorts-no-static-feel]], [[shorts-crowded-background]].
