---
name: anime-3d-film-skill
description: "New skill anime-3d-film (2026-11-21, user asked for a skill 'as we use 3d and Anime together'): long films, VRoid anime cast in realistic zackd Blender sets, voices + lip sync, gates, Colab+Mac farm with balancer"
metadata:
  node_type: memory
  type: project
  originSessionId: 5cf7ac63-92ad-4d81-b944-5d3820fa775f
  modified: 2026-11-21T08:29:37.346Z
---

User 2026-11-21, after liking the anime cut of the Aakhri film: "shall we create a new skill for this as we use 3d and Anime
together?" → `~/.claude/skills/anime-3d-film/` (SKILL.md + references/anime-cast.md, film-engine.md, farm.md).

- scripts/: `anime_cast.py` (config-driven cast.json version of the Aakhri cast_anime.py), `cast_sheet.py` (`--spot/--turn` in a set
  or `--studio`), `compose_sheet.py`, `probe_vrm.py` (prints licence from the VRM meta), `poses.py`, `render_range.py`, `finish.py`
  (`--grade A-B:filters`), `farm/` (farm.env.example, farm_start/job/watch, balance.py, final_sweep, assemble, seam_check, keepalive,
  colab_render.py).
- examples/aakhri/: the whole Aakhri build as the template (film.py engine, shots.py, shotlib, set, props, gates, mix, finish, farm, thumb.html).
- Smoke-tested 2026-11-21: anime_cast on AvatarSample_B + HairSample_Male (16 face units each), cast_sheet --studio, compose,
  finish.py, seam_check, balance.py --dry, `--only` merge rebuild. A fresh-agent dry run (bus-stop ghost story) found 14 gaps; fixed: missing storm_local import, film.py edit points listed with line numbers, preview-build pack guard, cast.json example, cap_color. Still open: no bus/highway kit, no old-face VRM. Not yet used for a whole new film.
Related: [[anime-vrm-cast]], [[aakhri-train-film]], [[colab-watchdog]], [[film-checkpoints-before-render]].
