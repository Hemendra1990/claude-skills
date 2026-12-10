---
name: preview-before-render
description: "Before rendering a video, show drafts live (three.js in the browser with WebGL, Blender scenes in the Blender window) and take changes there"
metadata:
  type: feedback
---

The user wants to look at drafts live before any render: three.js / Remotion videos in the browser (WebGL), Blender videos inside the Blender app window. Asked on 2026-12-05 during the Sky Father Universe short.

**Why:** changes found before rendering save the re-render time that after-render changes cost.

**How to apply:** after the scenes are built and before the draft or final render, open the live preview, wait for the user's changes, then render. Universe / Blender: `~/.claude/skills/cartoon-3d-short-v2/scripts/universe/preview.sh <episode_dir> <world>` (rebuilds when a file is saved). Remotion types: Remotion Studio in the browser. Related: [[universe-shorts-originality]].
