---
name: inkcel-3d-short-skill
description: "New skill 2026-11-28: hand-inked old-cartoon-cel 2D characters (Python inkkit) in a 3D three.js cel world + finish_cel pass; cartoon-3d-short left untouched"
metadata:
  type: project
---

2026-11-28 user pasted a Twitter "hand-inked cartoon cel drawn fully in code" prompt and asked for a NEW skill merging it with
cartoon-3d-short, with "environment 3D and characters 2D", and "DO NOT modify cartoon-3d-short". Built `~/.claude/skills/inkcel-3d-short/`:
SKILL.md (look bible, structure rules, build, ink-cel checks, conflicts table vs house rules), scripts/inkkit.py (variable-width
filled ink polygons, never SVG stroke; ticks/dots/dashrow/fur/cracks/masonry/planks/scroll/medallion/eye/mouth/teeth/hand),
demo_sheet.py, finish_cel.py (old-cartoon pass + yellow Baloo captions after, ~0.33 s per 2K frame), lint_shots.py.

**Why:** user wants this cel look as a separate pipeline next to the old one.
**How to apply:** use it when the user asks for the inked/cel/old-cartoon look or "the new skill". Kit weak point: hand() fingers boxy.
First video with it: South Asia short (see [[overnight-batch-2026-11-29]]). Not yet added to the claude-skills git repo (no commit asked).
Related: [[cartoon-shorts-pipeline]], [[zelva-shorts-3d-skill]].
