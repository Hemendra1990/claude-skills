---
name: blind-panel-honest-review
description: When the user asks whether a short's look beats a reference, judge it with blind A/B reviewer panels and report every number as returned
metadata:
  type: feedback
---

On 2026-11-12, about the langur short, the user wrote: "try and surpass the Reference levels. You can't fake it, I am going to watch you doing it ... My channel is at stake. So I can't rank below him."

**Why:** my own side-by-side scores had been read as generous; the user wants proof that cannot be steered.

**How to apply:** for any "is ours as good as / better than X" look question, build blind panels with retention-story-short `scripts/blind_panel.py` (same crop on both sets, neutral names, reviewers not told which is ours, order swapped, one panel on an even time sample so frames are not hand-picked), and report each panel's totals even when we lose. Do not call a look "surpassed" on the scorer or on my own eye. Related: [[langur-men-short]], [[shorts-crisp-ornamented-look]].

Added 2026-11-12 (builds 18-23): one reviewer's total moves about 3 points on the same frames (56 / 53 and 53.5 / 60.5 on one panel),
so use eight reviewers (two per panel) before reading a difference between builds, keep the prompt fixed
(`scripts/blind_panel_prompt.txt`), and compare gaps, not raw totals, across a prompt change.

