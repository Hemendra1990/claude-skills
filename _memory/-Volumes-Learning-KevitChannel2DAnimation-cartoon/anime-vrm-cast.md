---
name: anime-vrm-cast
description: "User 2026-11-21 rejected realistic MPFB cast in Aakhri film (bad rigging, \"monster teeth\"); anime VRoid VRM cast pipeline built and dropped into the same pose/lip-sync code"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 5cf7ac63-92ad-4d81-b944-5d3820fa775f
  modified: 2026-11-21T01:30:42.413Z
---

User 2026-11-21 after the realistic Aakhri film: "characters are not properly rigged, teeth are looking like monster teeth.
Can we do it like Anime character with proper rigging ... the story line is very good but just that the characters are not
good". Story, sets, train, voices were fine; only the realistic MPFB cast failed.

**Why:** MPFB faces in open-mouth visemes show realistic teeth/tongue that read as monstrous at film size; realistic people
fall into uncanny valley. Anime VRM avatars carry a proper humanoid rig + VRoid expression keys (A/I/U/E/O, blink, sorrow,
angry, surprised) with clean anime mouths.

**How to apply (Blender films):**
- Blender VRM add-on (extensions.blender.org "vrm" 4.10.5, installed user_default; Blender online access is off, so
  `Blender -c extension install-file -r user_default -e ZIP`).
- VRoid sample avatars from github madjin/vrm-samples (AvatarSample_A/B/C, HairSample_Male CC0, Vita CC0; read the embedded
  VRM meta for licence before use; masc_vroid.vrm fails to import).
- ~/aakhri-train-film/anime/cast_anime.py: import, rename J_Bip bones to MPFB names (vertex groups follow), add non-deforming
  dummy bones (bone["dummy"]) for MPFB-only names, copy Fcl_ expressions into x_ face units (split L/R by vertex x),
  recolour MToon textures per character with numpy (Indian skin, black/grey hair, brown iris, costume hue) on copied images,
  props as toon-shaded meshes (scarf, peaked cap that masks hair inside it, round glasses). Procedural moustache looked like
  a cigarette: dropped. poses.py `real()` skips dummies (head/spine shares renormalised, palm twist on forearm + hand).
- film.py `--cast anime` loads out/chars_anime.blend; everything else unchanged. Cast sheet: anime/cast_sheet.py.
Related: [[aakhri-train-film]], [[character-approval-gate]], [[film-checkpoints-before-render]].

Gate lessons (Aakhri anime build, 2026-11-21): anime legs are shorter, so seated actors either sink or dangle: benches
0.42 m for anime (props_bk.SEAT) + auto seat lift in film.Actor.key. POV prop inserts (watch, phone) were blocked by the
viewer's own anime bangs/face/scarf and wide VRoid sleeves: hide the POV actor's non-Body meshes for the insert, lift the
prop past the sleeve, camera 0.17 m from the prop. keyframe_insert("hide_render") silently missed on Python-made prop
objects: write keys with fcurve.keyframe_points.insert(REPLACE). Cap crown must clear the skull top (max z of Face/Body).
Reviewer found these on one still per camera piece in ~4 min; run it before the farm, not after.
