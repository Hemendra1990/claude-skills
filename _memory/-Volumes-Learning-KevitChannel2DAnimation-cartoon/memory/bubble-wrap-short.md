---
name: bubble-wrap-short
description: "Short \"The Wallpaper Nobody Wanted\" (bubble wrap began as failed wallpaper) — first FLAT VECTOR + BLENDER short, DONE 2026-11-06 at 2K, 20/24"
metadata:
  node_type: memory
  type: project
  originSessionId: 4658ec9c-0ec6-4168-b7b3-f6fa569aec40
  modified: 2026-11-06T08:09:33.118Z
---

User asked 2026-11-06: retention-story-short, "funny facts", **flat vector characters and flat vector geometric backgrounds**, then mid-task "use Blender for this". Cast approved ("okay 👍"). Ask before assuming flat vector / Blender carry to the next short.

Topic: 1957 Fielding & Chavannes sealed two shower curtains as wallpaper → flop → greenhouse flop → IBM 1401 packaging → 2015 iBubble Wrap that does not pop (ending). Facts in ~/bubble-wrap-short/SCRIPT.md (Forbes 2006 "Wrap Star"; no garage, no invented quotes).

Pipeline (~/bubble-wrap-short, all headless `Blender -b --python`):
- blender/cast_svg.py parametric flat puppets → export_parts.py PNG parts + parts.json; compose.py sheets via rsvg-convert.
- blender/lib.py: Eevee, Standard view, FlatToon group (Shader-to-RGB hard threshold), Puppet (empties at pivots, image planes, variant groups via hide_render keys), bubble_sheet mesh.
- world.py + world2.py: one doll-house (lab z0, living z3.7, greenhouse z7.4, basement z-3.7; IBM x9 z0, office x9 z3.7; macro bubble at x60).
- stage.py: every beat anchored with T("phrase", n) on words.json; renders 2K at ~0.8 s/frame (whole 60 s ≈ 25 min).
- audio/bubble_audio.py (swamp kit reused, new F-major jingle), assemble.py (HSV grade sat×1.55, value γ1.8, captions, mux, phone copy).
DONE 2026-11-06: ~/bubble-wrap-short/The_Wallpaper_Nobody_Wanted_2K.mp4 (62 MB) + _phone.mp4 (25 MB), 59.8 s, -14 LUFS. Score 13 → 19 (grade + wall motifs) → 20/24 (camera holds after keys with ≥30 f gaps; hook hits as bubble pops). Misses: voice over bed (louder BGM rule), pitch, ART surface detail 19 vs 24 and colour richness 3.3 vs 4.0 (flat vector). Unpublished.
- Hook-hit detector counts demucs-bed onsets vs the film's loudest hit: only sharp broadband pops register; per-word SFX ducking must be eased in the first 3 s.

Lessons:
- Blender 5.2 Python keyframes IGNORE the interpolation preference: set kp.interpolation per key via anim_utils.action_get_channelbag_for_slot, or teleports become slow glides.
- Audit every word anchor's occurrence ("does", "you", "walls" hit earlier words) with a script before staging.
- Floors coplanar with slab tops z-fight → marbled streaks; lift tiles 5 mm. Eevee motion blur smears flat tiles: keep off.
- Hairline must stay inside the head outline; add a hair-coloured back layer; brows above hair (z) so raised brows show.
- Hold poses: forearm angle is relative and outward-positive, so "arms forward holding a sheet" is (28, -118).
- Flat palette measured too bright/pale (0.78 / 0.30); HSV grade fixed both without losing the flat look.
- magick here has no FreeType/gs (compose labels via SVG+rsvg); Playwright MCP was locked → curl YouTube search.

Related: [[character-approval-gate]], [[retention-story-short-skill]], [[blender-blenderkit-pipeline]], [[shorts-bgm-audible]].
