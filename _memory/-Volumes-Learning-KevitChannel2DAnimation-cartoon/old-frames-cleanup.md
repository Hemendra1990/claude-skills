---
name: old-frames-cleanup
description: "2026-11-27 user had render frames older than 3 days deleted for disk space; videos kept, old films need full re-render for segment splices"
metadata:
  node_type: memory
  type: project
  originSessionId: 755ac81e-9ab5-4228-bc22-3b1adca0ad5e
  modified: 2026-11-27T06:35:12.622Z
---

On 2026-11-27 the user, short of disk space, asked to delete render frames older than 3 days and keep the 2K/1080p videos. 129,023 frames (62.9 GB) were removed from projects that had a verified HD video (free space 4 -> 61 GB).

**Why:** frame sequences fill the 926 GB disk.

**How to apply:** for projects rendered before 2026-11-24, do not expect frames to exist; segment re-render / splice (e.g. splice.py) needs a fresh render. In future cleanups remove only render frames, only where an HD video newer than the frames exists; leave textures, sprites, public/ assets and git-tracked files.
