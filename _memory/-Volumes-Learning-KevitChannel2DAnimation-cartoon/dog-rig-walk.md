---
name: dog-rig-walk
description: "2026-11-22 Blender dog built from metaballs, IK-rigged quadruped walk cycle; code in cartoon/projects/dog, gotchas for quadruped rigs via bl.py"
metadata:
  node_type: memory
  type: project
  originSessionId: af50c5b3-d1d3-4311-9077-5e86d33fa632
  modified: 2026-11-22T12:55:34.236Z
---

User asked "connect to blender computer skills, create a DOG" then "Rig and walk" (2026-11-22). Result lives in
`cartoon/projects/dog/`: `build_dog.py` (metaball body -> mesh, vertex-colour markings, eyes/ears/tongue/collar/tail),
`rig_dog.py` (armature + IK + weights + 5-cycle lateral-sequence walk), `walk_render.py` (tracking camera, frame list or
full animation), `frame_view.py`, `dog.blend`. Run via `projects/village_play/tools/bl.py <file>` (absolute paths inside
`-c` strings: Blender's cwd is not the project). Order: build_dog.py then rig_dog.py (both re-runnable).

**Why:** reusable recipe for any quadruped walk in Blender 5.2 over the 9876 socket (see [[blender-blenderkit-pipeline]]).
**How to apply / gotchas:**
- Metaball surface sits at ~0.57 x element size (measured); scale element sizes by ~1.6.
- `bpy.ops.object.transform_apply` defaults bake location+rotation: pass `location=False, rotation=False, scale=True`.
- Keyframe pref `keyframe_new_interpolation_type` did NOT make keys linear; root motion must be keyed every cycle on a straight
  line with extra keys beyond both ends (auto-clamped Bezier is then exactly linear). Bezier ease on the root made planted paws slide.
- IK feet: unparented controller bone with the same head/tail as the paw, paw gets COPY_ROTATION from it; set pose location
  with `bone.matrix_local.to_3x3().inverted() @ world_offset`. Sink the pelvis ~0.07 m so 2-bone legs have bend (straight legs cannot reach).
- Pole angle: try 0/90/180/-90 and keep the one whose knee bends furthest +Y (back); evaluate via `arm.evaluated_get(depsgraph)`.
- Skin weights: distance-falloff + preserve-volume beat Blender heat-map (heat creased the torso). Markings (bib, socks, muzzle) as
  vertex colour on the body, not separate spheres (spheres get swallowed by the deforming chest).
- Colab/zackd rules not involved; computer-use only screenshots Blender, and cannot move its window into a full-screen Space.
