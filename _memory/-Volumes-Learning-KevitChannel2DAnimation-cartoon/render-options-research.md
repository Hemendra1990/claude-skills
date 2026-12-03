---
name: render-options-research
description: "2026-11-20 web research: where else to render Blender (EEVEE) besides Mac + Colab - SheepIt, RenderStreet, blender.farm, RunPod/Vast, Salad, Lightning; prices are vendor snapshots"
metadata:
  node_type: memory
  type: reference
  originSessionId: 5cf7ac63-92ad-4d81-b944-5d3820fa775f
  modified: 2026-11-20T14:26:11.300Z
---

User 2026-11-20 (Aakhri film): "use both Colab and Mac. But can you search which other system I can find in internet for rendering."
Snapshot from web search that day (vendor/aggregator pages, verify before paying):
- **SheepIt** (sheepit-renderfarm.com): free community farm, Cycles + EEVEE, Blender 5.x listed; you earn points by rendering
  others' frames; speed depends on volunteers. Uploads the .blend to strangers' machines (privacy of unreleased work).
- **RenderStreet** (render.st): EEVEE at $3/server-hour, per-minute billing. **blender.farm**: RTX 5090, ~$3/render-hour.
  **Blendergrid**: RenderPoints (~$1.18 each), sources disagree on EEVEE. **Renderjuice**: subscription from $49/mo.
- **Raw GPU rental** (run our own headless Blender like Colab): RunPod RTX 4090 ~$0.34/h community, ~$0.69-0.89 secure,
  L4 ~$0.59; Vast.ai RTX 4090 ~$0.27-0.49/h (marketplace, hosts can drop); SaladCloud consumer GPUs from very low $/h
  but preemptible, no Blender-specific offer found. Lightning AI free tier: monthly credits, Studios restart every 4 h.
- **Colab** for comparison: ~$0.08-0.10 per compute unit; L4 ~1.7-1.9 CU/h ≈ $0.15-0.19/h - cheapest reliable option we have.
- Kaggle cancels Blender (see [[balijatra-short]]).
Related: [[colab-blender-workspace]], [[colab-watchdog]], [[aakhri-train-film]].
