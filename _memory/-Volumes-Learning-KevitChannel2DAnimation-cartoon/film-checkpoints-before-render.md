---
name: film-checkpoints-before-render
description: "User rule 2026-11-20 (Aakhri film): real-looking vehicles, correct lip sync, nobody inside objects, reviewer checkpoints before any long render so rework stays small"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 5cf7ac63-92ad-4d81-b944-5d3820fa775f
  modified: 2026-11-20T17:31:17.311Z
---

User 2026-11-20, mid full-render of the Aakhri film: "please make sure, the trains are looking actual trains, persons lyp sync
is correct. Persons standing or sitting should be perfect must not be inside any object. while generating this should be taken
care so that I wont have to regenerate and wait for such long dureation, add reviewers in between to review so that we will have
a checkpoint and I think rework time would be minimal".

**Why:** a full 1080p film render takes hours across Colab + Mac; finding a box-like train, flapping mouths or a man inside a
counter after the render means doing it all again.
**How to apply (Blender films, zackd pipeline):**
1. Automatic gates on every build, before any farm render: audit.py (camera rays/framing), contact_check.py (BVH overlap of every
   visible person vs set/props/other people + feet vs expected floor; sunk > 4 cm, floating > 5 cm), lip_strips.py + lip_sheet.py
   (voice level vs mouth key per frame on dialogue close-ups).
2. Reviewer agent on one still per camera piece (review_stills.py + review_sheets.py) for intersections, broken poses, unreal
   vehicles/props, faces hidden by hair, heads cut; fix, re-check only changed pieces.
3. User checkpoint: a short 480p reel of the key moments (vehicle, dialogue with sound, the twist) before the full render.
4. Reuse frames across rebuilds with state_hash.py (per-frame fingerprints): re-render only shots whose fingerprint changed.
Vehicles: no box models; real proportions, hollow interiors, bogies/wheels, lettering (Aakhri train2.py rebuilt by an agent).
Lip sync: audio visemes (open/pursing/spread/closure), 2-frame lead, every frame (film.py mouth_curve).
Related: [[aakhri-train-film]], [[film-review-time-limit]], [[blind-panel-honest-review]].
