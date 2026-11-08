# The lit world (house look for new shorts, 2026-11-08)

The painted doll-house worlds read as flat to the user ("his world looks stunning, ours is very bad"). The reference frames read as a real lit 3D render with a cartoon edge. This recipe closed most of that gap on "The Roller Coaster You Paid to Watch" (21/24, ART checks all in band). Compare: `approved_look/old_vs_lit_vs_reference.jpg` (old painted world, lit world, two reference frames) and `approved_look/loop_short_beats_*.jpg`.

Start every new short from `templates/lit_world/` (copied from `elephants-bees/src/videos/loop/`). The look lives in these files; the story lives in `world.ts` places and `story.ts` keys.

## The recipe (what the reference frames show, zoomed 3x)
| Element | Setting | File |
|---|---|---|
| Materials | `MeshStandardMaterial` on every surface, each with a fine painted canvas texture (wood grain, paint grain, stripes); never a flat colour | `world.ts` `woodTex`, `paintTex`, `stripeTex` |
| Sun | low warm `DirectionalLight` (3.2), real PCFSoft shadows, 4096 map, radius 4, following the camera | `world.ts`, `story.ts` `applyWorld` |
| Fill | `HemisphereLight` (sky lilac, ground warm) 1.5 plus a soft front fill 1.3 so prop faces read | `world.ts` |
| Contact darkness | N8AO post pass (radius 1.6, intensity 2.2, plum tint) | `LoopShort.tsx` |
| Outlines | `InkPass` recoloured dark navy `#20183A`, 2.8 px near to 1.5 px far, creases 0.75, fades by 220 m | `LoopShort.tsx`, `ink.ts` |
| Glow | emissive bulbs (intensity 6-7) + mipmap bloom, threshold 0.95 | `world.ts`, `LoopShort.tsx` |
| Colour | AgX tone map, saturation +0.22, contrast +0.18, overlay grain 0.06, vignette 0.45 | `LoopShort.tsx` |
| Sky | gradient dome shader on the `NOINK` layer with dusk / day / night palettes mixed per frame, matching `Fog` colour | `world.ts`, `story.ts` light presets |
| Cast | Canvas2D vector cast exported as transparent PNG cards (`LoopSprite.tsx` + `loop-sprites.mjs`, 1600 x 2000, design centred so gestures never clip). Cards are `MeshBasicMaterial` with `alphaTest`, plus a `MeshDepthMaterial` alpha map so they cast real shadows; they face the camera, sway and breathe | `world.ts` `makeCard`, `LoopShort.tsx` |
| Rides and vehicles | a card moving along a track centre line in the plane of the track, rotated by the tangent (`makeTrack().at(u)`) | `world.ts`, `story.ts` `carsAt` |

Render cost: about 1 s per half-scale still, about 25 min for a 62 s 2K render. A Blender Eevee version of the same scene looked worse and rendered about 6x slower; stay in three.js.

## Light carries the story
Presets in `story.ts` (`dusk`, `flash` with CSS sepia for flashbacks, `night` for the worst moment, `xray` for the mechanism view, `day` for the present), keyed to words with smooth ramps. The x-ray view dims everything, adds a faint grid overlay, glows the mechanism and shows a number climbing on screen (`1x ... 6x YOUR WEIGHT`).

## Crowded backgrounds
Every shot's background is busy with life, as in the reference (see SKILL.md, Crowded backgrounds). In this template, add extras as more cards from `castAt`: a recoloured `onlooker()` from `people.ts` gives a new extra in one line, and period and modern variants exist. Place them in depth (2-30 m behind the action), give each a pose key and a slow drift so the crowd moves. Fill travel moves too: a camera gliding along a boardwalk passes strollers, not empty planks.

## Traps found on the loop short
- **Track parameter:** `u` runs over lead-in + loop + lead-out, so the loop's bottom is not at u 0.92 (for a circle of height 8 with 8 m leads the loop spans about u 0.2-0.8). Compute the loop's span before keying a car to "the bottom", or the beat plays with an empty frame.
- **Supports through a loop read as a cage.** Hold the crown from an arch frame behind the loop and keep posts under the lower half only.
- **Captions sit at 66.5 % of height.** For a face close-up, put the look point slightly below head height so the face lands above the caption.
- **Signs:** `signTex` shrinks text to fit; check every sign at full size, and check that the camera never ends up inside a sign or a lamp post near its path.
- **Hot/cold track highlights** must follow contiguous runs of the loop's own points, not the flat lead track.
- **N8AO** has no type declarations: import it under `// @ts-expect-error`.
- **Blender Eevee 5.2:** a world volume blacks out every surface; use a volume box (density ~0.0025) if Blender is ever needed again.
