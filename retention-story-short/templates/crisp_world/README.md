# crisp_world template (version 3 look, 2026-11-12: modelled assets, shaded cast, slab paving)

The langur men short ("Why India Pays Men to Scream Like Monkeys") after the crisp-look pass. Copy the .ts/.tsx files to
`src/videos/<name>/` of the Remotion project, `langur-entry.tsx` to `src/<name>-entry.tsx`, the scripts to `scripts/`, and rename.
Read `references/crisp_look.md` first.

- `dworld.ts`: world + crisp surface kit (blockTex, plankTex, lawnTex, leafTex, tileBox/tileCyl, tiled, grass tufts), light presets.
- `ornament.ts`, `cast.ts`, `monkey.ts`, `rig.ts`, `kit.ts`: rigged cast with fabric patterns, sashes, epaulettes, necklaces; monkeys on the people rig.
- `dstory.ts`: word-keyed camera, light, world state, cast. `dextras.ts`: crowds. `actors.ts`, `crowd.ts`: live actors and billboard crowds.
- `LangurShort.tsx`: post chain (neutral tone map, sharpen, no grain), captions, labels, the real-reference end card.
- `bk.ts`: modelled assets (BlenderKit GLB files in `public/<name>/assets/kit/`, made with `templates/blender_kit/`): instanced trees with
  leaf cards and tints, lamp posts, shrubs, vehicles, office props. `assets.ts`: Poly Haven textures, `macro` (repeat breaker, slab paving,
  puddles), `worldUV` (wall textures at true scale). `crowd.ts`: `formShade` (scene light on flat cards) and `CARD` (sun, strength, tint).
- `dstory.ts` also holds `kq` (a camera key swung round its look point for three-quarter views) and the `MOOD` table (sun per scene).
- `LangurSheet.tsx`: cast sheets. `story/`: timeline generator (with `REF_TAIL`), soundtrack script, script, shots, YouTube kit.
- `public/langur_real.jpg` is not included: fetch a freely licensed photo per story.
