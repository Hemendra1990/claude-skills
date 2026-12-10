---
name: remotion-concurrency-random-seeds
description: Math.random in a three.js scene + Remotion concurrency > 1 makes alternate frames differ (torch flicker); seeds must be deterministic
metadata:
  node_type: memory
  type: feedback
  originSessionId: b1cb5093-0514-45fe-aa2b-0f8978fc77af
  modified: 2026-12-09T17:00:08.994Z
---

Any Math.random() used when building a three.js world (flicker seeds, scatter, sway phases) gives each Remotion render tab its own values. With concurrency 2 the tabs' frames interleave, so lights or props jump on alternate frames. Stills and reviewers do not see it. gate30's flicker item caught it on akbar-tiger (torch seeds in props.ts/world.ts, 2026-12-09).

**Why:** frames from different tabs are cut together; any per-tab state that differs shows as frame-to-frame flicker.

**How to apply:** before a concurrency > 1 render, `grep -rn Math.random` the video's modules (and imports) and replace with counters/index-based seeds or the kit's rng(seed). Verify with a short 2-tab test render and per-frame YAVG (ffmpeg signalstats) on a torch-lit shot. Related: [[threejs-mixer-held-frame-additive]].
