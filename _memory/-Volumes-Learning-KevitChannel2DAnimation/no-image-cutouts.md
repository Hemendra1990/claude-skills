---
name: no-image-cutouts
description: "Owner bans image cutouts / pose-card flipbooks for characters in shorts — \"cutouts never work and look very ugly\""
metadata:
  node_type: memory
  type: feedback
  originSessionId: 92b2f824-2b35-4b1a-bd14-8331e8558210
  modified: 2026-12-10T10:38:01.097Z
---

Never animate characters by slicing still pose images (NB3 3x3 pose grids, sprite sheets) into cards and swapping them in a 3D world. Owner, 2026-12-10, Pather Panchali short: "cutouts never work and they look very ugly", already tried in the past.

**Why:** stepped pose swaps on flat cards read as cheap and choppy; the owner has seen it fail before.

**How to apply:** characters must move with real continuous motion — a generated video clip (Flow Omni/Veo), a rigged 3D model, or a fully rigged vector puppet. NB3 pose grids are fine as design/reference sheets and start frames, never as the animation itself. Raise the character-motion method with the owner before building. Related: [[cinema-why-series-nb3-hybrid]], [[no-idle-bobbing-lip-sync]].
