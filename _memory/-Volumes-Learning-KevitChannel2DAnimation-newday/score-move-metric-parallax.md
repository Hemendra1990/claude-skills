---
name: score-move-metric-parallax
description: "score_short's '% frames in real camera move' fails parallax-heavy moves (orbits/dollies near a subject); zooms, pans and tilts pass"
metadata:
  type: project
---

Found on the Sanchi short (2026-11-14, renders 17-19): `score_short.py` estimates one similarity transform per frame pair
(goodFeaturesToTrack + LK + estimateAffinePartial2D, RANSAC inliers must be >= 45 %). An orbit or dolly a few metres from a subject gives
layered parallax (subject, near trunk, far trees), so every such frame scores 0 move; a growing/deforming set (time-lapse rise) fails the
same way. A fixed camera that zooms, pans or tilts passes. The probe that showed it: per-frame move for a time range at the scorer's 270x480 scale.

**Why:** an orbit around the Buddha dropped the metric from 34.5 % to 31.8 % although the camera moved more.

**How to apply:** when the move metric is short, convert close orbits/push-ins into zoom/tilt from a fixed spot (and switch off the
global follow-arc there), or put the dolly where the background is far away. Related: [[hook-no-long-face-hold]].
