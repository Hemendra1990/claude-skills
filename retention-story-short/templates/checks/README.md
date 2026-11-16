# In-engine visual checks (visual gate, steps 1a-1c of references/visual_gate.md)

These are working examples from the 2026-11-16 Irula short and the 2026-11-15 yawn short. Copy them into a new short and rename the
imports (`src/videos/<slug>/...`). Each check prints counts, and the gate is **0**. A check must prove itself once: break the scene
deliberately (`--nolift` in the card check) and confirm that the check fails. Full write-up: `IRULA_VISUAL_CHECKS.md`.

| File | What it catches | How it runs |
|---|---|---|
| `FloorCheck_example.tsx` + `floorcard_render_example.mjs` | The lowest **drawn** pixel of every 2D card (legs and whole card) is off the surface under it, more than 3 cm below it, or the drawing is **clipped by its own canvas** (this was the real cause of "legs inside the ground"). | A Remotion composition that draws each placed card as in the short and logs per-frame JSON; `renderFrames` with `imageFormat: "none"` reads it (about 10 s for 1,700 frames). |
| `floor_anchor_example.mts` | Actor anchors, dog paws, crowd points and python joints against one shared `floorAt(x, z)` surface function (levee, pads, pits, airstairs, porch, marsh). | `npx tsx`, with a DOM stub at the top. |
| `floor_raised_surfaces_example.mts` | Actors standing on raised surfaces (a Meshy mandap plinth measured at 0.68 m, steps, a 0.45 m stool), and crowd members wrongly placed on them. | `npx tsx`. |
| `intersections_example.mts` | 3D animals against props, every frame: boxes for tables, shelves, houses and pit curbs, a capsule for an inclined launcher and missile, python joints with body radius, dogs as oriented boxes, a cobra as coil plus neck. Also python against dog, and feet or crowd points inside props. | `npx tsx`. |

Rules learned:
- Measure the drawn result, not the anchor. A card clipped by its canvas looks sunk while every anchor test passes.
- Keep one surface function (`floorAt`) shared by the renderer and the checks, so they cannot disagree.
- Read raised-surface heights from the model's real geometry (raycast or a measured json), never from a guess.
- Moving vehicles crossing cards (the train through people in trainx) need the same box test against every card position.
