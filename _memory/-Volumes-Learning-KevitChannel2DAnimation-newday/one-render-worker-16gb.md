---
name: one-render-worker-16gb
description: "This Mac (M5, 10 cores, 16 GB) renders heavy Blender EEVEE scenes fastest with ONE worker; parallel workers thrash memory"
metadata:
  node_type: memory
  type: reference
  originSessionId: 588129c9-641a-463c-b9c1-f8c11071b630
  modified: 2026-11-13T07:45:38.992Z
---

Measured 2026-11-12 on the Kevit 1987 lane set (Poly Haven trees, PBR textures, HDRI, raytraced EEVEE, 1920x1080, 16 samples): one Blender worker 2.4 s a frame; two workers together 6 frames in 90 s; four workers 30 to 190 s a frame each, with free memory down to 14 %. The machine has 16 GB.

Light sets (the first cut, built from flat-colour primitives) did run well with 5 workers, so the limit is memory per worker, not the GPU. Check `memory_pressure | tail -1` and frames per minute after starting more than one worker; do not run `sound.py` or other heavy jobs beside a render.

2026-11-13, measured with `footprint <pid>`:
- A gali87 (lane) Blender takes 11 GB and renders at 5.4 s a frame.
- An indoor set (home, room87) takes about 4.3 GB and renders at 1-2 s a frame.
- Docker's VM holds about 5.6 GB wired.

One lane worker plus one indoor worker together ran at 5.9 and 2.3 s a frame, so that pair is a gain. Swap reached 13.9 of 14.3 GB, at the limit, so never run two lane workers together.

When the user asks for more workers, pair heavy and light sets in separate queues (see `queue2.sh` pattern: one queue per weight class, each waiting on a pid).
