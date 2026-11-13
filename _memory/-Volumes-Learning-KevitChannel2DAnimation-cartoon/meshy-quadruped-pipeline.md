---
name: meshy-quadruped-pipeline
description: "Meshy for 3D animals/props (user asked for it 2026-11-13): design image -> image-to-3D; Meshy rig is humanoid-only, so quadrupeds are rigged + walked by our Blender script on Colab"
metadata:
  type: reference
---

Proven on the Hawa Mahal elephant (2026-11-13), the user asked: "can you ask meshy to genreate the model elephant pls".

- Meshy MCP rule: confirm the credit spend first (AskUserQuestion). Balance was 96; elephant cost 36 (nano-banana-2 design image 6 + image-to-3D
  meshy-7.1 geometry + meshy-7 texture, should_remesh 50k tris, 30). Prompt for: neutral standing pose, four legs straight and separated,
  trunk clear of the legs, plain background, costume (caparison) as part of the body. Image -> 3D kept the design faithfully (one 51k-tri mesh).
- `meshy_rig` / text-to-motion are humanoid (biped) only. Quadruped: `~/hawa-mahal-short/blender/meshy/ele_rig.py` (run on Colab L4, ~1 min):
  scale to real size, measure leg columns, build hips/chest/neck/head/trunk x6/ears/tail x3/legs x3 bones, bone heat on a 3.5 cm voxel proxy
  then nearest-face weight transfer (0 unweighted verts), and a lateral-sequence walk solved per frame with analytic 2-bone leg IK (hind knee
  forward, front elbow back, body vaults over stance legs, front wrist flexes in swing) + idle; exports clips "walk"/"idle" + a howdah.
- glTF default metallic is 1.0: set Principled metallic 0 / roughness ~0.78 before export. ele_probe.py renders 4 ortho views + leg clusters first.

Related: [[hawa-mahal-short]], [[colab-blender-workspace]], [[blender-blenderkit-pipeline]], [[shorts-3d-animal-framing]].
