---
name: india-map-neighbours-land
description: "India floor maps in shorts must draw Pakistan/Nepal/China/Bangladesh as land, never sea; rasagola + hapus maps showed India as an island"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4075390c-8f77-4789-8a6c-26e1e1eea24a
  modified: 2026-12-03T14:41:32.980Z
---

Independent visual gate on the Gir lions short (2026-12-03) failed the India floor map: the segB_map code (copied from rasagola into hapus and girlion) fills everything outside india.json with sea waves, so India reads as an island and the area where Pakistan lies reads as "erased". India's own outline was correct; the neighbours were missing.

**Why:** a factual map error that viewers in India/Pakistan notice and comment on; same family of risk as the official-boundary rule.
**How to apply:** every India map/globe: neighbours as plain neutral land (no labels, no flags), sea only in the Arabian Sea / Bay of Bengal / Indian Ocean. Fixed version: elephants-bees `src/videos/girlion/segB_map.ts` (neighbour shapes from `segC_world.json`, Natural Earth admin-0 `_ind`, plus a seam ribbon under India). The published rasagola short and the delivered hapus cut still have the island map. Related: [[girlion-short]], [[hapus-short]], [[rasagola-short]].
