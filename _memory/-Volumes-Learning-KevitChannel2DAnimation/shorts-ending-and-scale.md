---
name: shorts-ending-and-scale
description: "Owner rejects cut-off loop endings and small-looking worlds; wants vast rivers, real waves + surf SFX, drone shots with traffic, real animal motion"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e573c55a-e4af-4c4f-a48b-36549c3bb1d5
  modified: 2026-12-08T11:06:05.304Z
---

Owner notes on the Luni short (2026-12-08):
- A last line that hangs on a comma to loop into line 1 felt like the video "ends unexpectedly": end on a complete sentence that falls on its last word, then a ~1 s held outro with the music resolving.
- A 6 m river "looks like a drain or small canal": show rivers at real scale (wide water, boats).
- A flat sea with no waves is wrong; when the sea is on screen, real swell + surf sound.
- Chase/journey beats: close-up first, then rise into a drone aerial over lots of trees, roads and moving vehicles.
- Animals must move like real animals: properly rigged run cycles (no fake hop), birds that really fly (no toy-like rise), real-looking species (actual peacock), key animals clearly in frame.
- Check every shot for characters cut by the frame or hidden behind props ("camera angle is not correct").
- Drinking beats (second note, same day): "they are drinking water on the land instead of near to the water"; "the camera [should] show where he is drinking and what". Kneel/stand at the real waterline (where ground meets water, not the nominal river width), cup and muzzles in the water with ripples, and the water itself on screen and reading as water (not a transparent sheet over the bed).
- Check drinkers by measurement, not by eye: the drinking fix that only placed animals "at the waterline" failed the judge again because the Eating clip holds the muzzle ~0.2 m above the hooves and the banks are shallow. Measure muzzle/beak height vs the water surface on skinned vertices, and have animals wade into the shallows until it is under; put ripples at the muzzle.
- Rigged animal GLBs: confirm the body mesh is skinned (glTF node has "skin") before trusting a clip; the chinkara/blackbuck bodies had silently lost theirs.

**Why:** these were all listed as defects in a delivered final that had passed the judge.

**How to apply:** check these before the draft gate on every short; video-judge passes do not catch them. Related: [[picture-matches-line-show-event-scale]], [[shorts-new-places-camera]], [[cinematic-camera-3d-sets]].
