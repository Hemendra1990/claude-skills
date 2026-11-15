---
name: shorts-reuse-3d-animals
description: "User 2026-11-15: the 2D vector cobra was rejected (\"use the 3d model we already have for snakes\"); when a rigged 3D Meshy animal already exists, use it as the hero animal"
metadata:
  node_type: memory
  type: feedback
  originSessionId: be36eede-2e0c-401a-8709-73a5d8d88a87
  modified: 2026-11-15T14:54:55.967Z
---

On 2026-11-15 the user rejected the cobra short ([[cobra-short]]), even though it scored 22/24 and passed the motion gate: "No the Cobra still fails to meet the expectations, use the 3d model we already have for snakes."
The model they meant is `elephants-bees/public/sanchi/cobra.glb`. It is a Meshy cartoon Indian cobra rigged in Blender (root coil, neck0..7, head, two hood bones; clips idle, rise and lunge) and loaded by `src/videos/sanchi/meshy3d.ts`. It comes from the guarded-tree short, which had 30K views. The same short also left a rigged cow, a scorpion and a guard (sheet `stories/sanchi-tree-short/meshy/cast3d_sheet.jpg`).

**Why:** the user rates a rigged 3D hero animal above our 2D vector animal puppets. They remember which models we have already built.

**How to apply:** before drawing an animal as a 2D puppet, search the disk for an existing rigged GLB (`public/*/` kits, `stories/*/meshy/`), check the Meshy balance, and use the 3D model for the hero animal. People stay in the 2D vector cast unless the user says otherwise. Frame 3D animals by [[shorts-3d-animal-framing]], and mention which models exist when planning a cast. Related: [[meshy-quadruped-pipeline]], [[shorts-scenes-not-stickers]].
