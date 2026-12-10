---
name: render-hybrid-mac-colab-g4
description: Owner wants slow renders split across the Mac and a Colab G4; measured 6 Dec 2026, G4 was not faster, so bench first
metadata:
  type: feedback
---

When a render takes long, the owner wants the Mac and a Colab G4 VM used together (said 6 Dec 2026 on the Sky Father short: "use G4 and Mac both for rendering if its taking time"; the render-host answer at the start was "Hybrid").

**Why:** the Mac is shared with other work and the owner wants speed.
**How to apply:** measured the same day with the tool in elephants-bees/src/videos/skyfather_vector/film/farm/ (farm.py, README.md): the Canvas2D film and three.js test scenes up to 12,000 meshes ran faster on the Mac (17-30 fps) than on the G4 (13-27 fps), the whole film takes about 1-2 min on the Mac, and a Mac+G4 split was slower (76 s). So time a 60-frame range on both hosts (`farm.py bench`) before using Colab; split only when the Mac is slow, for example a truly heavy 3D film. G4 costs about 12.35 compute units/hour (108 units left on 6 Dec); only gl `angle-egl` works on the VM; macOS fonts must be copied to it; the VM was "Service Unavailable" for 46 min once. Always run `farm.py down` and check `colab sessions`. Related: [[preview-before-render]].
