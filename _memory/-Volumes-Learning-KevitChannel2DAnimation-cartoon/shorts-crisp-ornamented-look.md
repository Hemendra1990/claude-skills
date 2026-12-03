---
name: shorts-crisp-ornamented-look
description: User rule 2026-11-11 - shorts must look crystal clear (detailed textures, sharp, bright) with ornamented costumes in different colours and clearly visible objects; version 2 of the skills holds the recipe
metadata:
  type: feedback
---

Shorts must look "crystal clear": detailed surface textures, sharp picture, and costumes that are "ornament ready and colourful and different colours", with "objects clearly visible".

**Why:** on 2026-11-11 the user compared the langur short with a new short from the reference channel (youtube.com/shorts/i4hYq1oSXTg, "How One Cart Stopped an Entire Army") and wrote "his colors, texture, assets look crystal clear and more better than us, please think carefully and improve ours also improve the skils", then "after your research you create a new version of the skill". Their verdict on the upgraded v3 is not in yet.
On 2026-11-12 they added "i think he has used assets using threejs, can you try that too please": real CC0 assets (Poly Haven PBR textures, sky HDRI, GLTF models) are now part of the recipe.
**How to apply:** follow retention-story-short `references/crisp_look.md` and start from `templates/crisp_world/` (tiling stone/wood/lawn/leaf textures with bump maps at one texel density, grass tufts, neutral tone map + sharpen, no grain, thin world ink, actor canvas scale 1.25, `ornament.ts` patterns / sashes / epaulettes / necklaces, a different colour per lead and varied crowd colours, named object at least a quarter of the frame). My own reading of where we are still behind: finer 3D props, painted cloud skies, softer bounce light, bigger characters in frame. Related: [[langur-men-short]], [[retention-story-short-skill]], [[character-approval-gate]], [[shorts-length-51-58]], [[shorts-real-reference-ending]].
Tools (skills version 2): real CC0 assets are fetched with retention-story-short `scripts/polyhaven_get.py` and loaded through `templates/crisp_world/assets.ts`.
