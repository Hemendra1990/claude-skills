---
name: one-render-worker-16gb
description: "This Mac (M5, 10 cores, 16 GB) renders heavy Blender EEVEE scenes fastest with ONE worker; parallel workers thrash memory"
metadata:
  node_type: memory
  type: reference
  originSessionId: 588129c9-641a-463c-b9c1-f8c11071b630
  modified: 2026-11-11T18:53:15.487Z
---

Measured 2026-11-12 on the Kevit 1987 lane set (Poly Haven trees, PBR textures, HDRI, raytraced EEVEE, 1920x1080, 16 samples): one Blender worker 2.4 s a frame; two workers together 6 frames in 90 s; four workers 30 to 190 s a frame each, with free memory down to 14 %. The machine has 16 GB.

Light sets (the first cut, built from flat-colour primitives) did run well with 5 workers, so the limit is memory per worker, not the GPU. Check `memory_pressure | tail -1` and frames per minute after starting more than one worker; do not run `sound.py` or other heavy jobs beside a render.
