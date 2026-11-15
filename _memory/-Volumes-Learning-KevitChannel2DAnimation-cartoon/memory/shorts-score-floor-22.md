---
name: shorts-score-floor-22
description: User rule 2026-11-12 - every short must score at least 22/24 on score_short.py ("I cant negotiate"); how the moon short got there without breaking other rules
metadata:
  type: feedback
---

After the moon short scored 18/24 the user said: "try to get our score upto minimum 22-23, I cant negotiate in that".

**Why:** the scorer is the user's quality bar; 22/24 shorts (Howrah, spy pigeon) are the ones that worked.
**How to apply:** only two misses are acceptable, and only because other user rules force them: voice over bed (audible-music rule, [[shorts-bgm-audible]])
and narrator pitch (locked narrator ca2b8a4d). Everything else must pass on the final 2K file:
- Tail after last word (max 0.23 s) fails with a silent end card: have the narrator read the card (a short true tag + callback), spliced after the payoff so earlier word times hold ([[shorts-real-reference-ending]]).
- Line density (Canny at 270x480, mean), colour richness (HSV-bin entropy, median), flat areas (54 px tiles with std < 3, median) fail on sky-only, space and
  dark frames: add real detail (crisp toon clouds, nebula, kites, string lights, sea glints, planks, denser crowds, stronger ink), never grain.
- "% frames in real camera move" counts only parallax-free motion (RANSAC affine of 2 px per frame at 15 fps): ride-alongs fail it; use follow pans
  (fixed camera turning with the mover) and a slow drift on long lenses.
- Saturation is a band (max 0.544): add hue variety, not intensity. Score a half-scale (0.5) draft first; it predicts the 2K result within about 0.001-1 point.
If 23 is wanted, the only routes break a rule (music 19 LU under, or a different narrator): ask first. Related: [[retention-story-short-skill]], [[moon-ocean-short]].
