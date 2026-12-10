---
name: night-light-realism
description: "Night scenes must look lit by real light, not glowing lines (\"Matrix\"); hero must be whole and clearly visible from frame 0; deep focus so worlds feel 3D"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d6aa3cc6-f269-4a6e-b337-13535b66df2f
  modified: 2026-12-05T04:18:42.156Z
---

Moth-loop owner feedback (2026-12-05), approved after fixes ("Looks good"):
- "Night doesn't feel actual light, feels like Matrix, more lines on screen": the cause was self-glowing rain streaks plus neon tracks and long light trails.
- "At the beginning the moth is not clearly visible": the hero was cropped at the frame edge or tiny.
- "Backgrounds overlapping": flat glowing bars, scrim boxes and a duplicate 3D word were stacked over each other.
- "Initial 10 seconds feel like 2D": shallow depth of field (f/4-f/8 at macro range) melted the world into bokeh.

**Why:** they want believable night light and a readable 3D world, not graphic overlays.

**How to apply:**
- Rain and particles get lit materials with no emission, so they show only where a real light hits them.
- Keep emissive lines (trails, tracks, bars) few, thin and dim.
- Keep the hero whole and large in the first seconds.
- Use deep focus (f/16-22 at macro) so the set keeps its shapes and parallax.
- Don't put dark boxes behind captions.
- Kit function in moth_loop: `lit_rain_mat` in worlds/mothkit.py.
- Related: [[universe-shorts-originality]].
