# Art direction (measured and tested)

The current world look is `lit_world.md` (real light, shadows, outlines, bloom). The lens, surface and grade lessons below still apply inside it; the painted doll-house worlds they were measured on are the older look.

Read this before building any world. The reference may or may not use three.js with Remotion (unconfirmed), but we use that stack, so the tool is not the gap. How it is used is.

## What actually made the difference
Tested on The Rats With No Tails. Each step was measured on the same frames.

| Change | Result |
|---|---|
| Painted surfaces (`templates/artkit.ts`) instead of flat colours | colour richness 3.4 to 4.0 in the final video (reference 4.4, floor 4.03) |
| Wide lens inside rooms instead of a telephoto from outside | visibly the biggest jump: floors recede, rooms have depth |
| Fine grain at 2x texture size, smaller repeating units | detail 19 to 24 (reference 33, floor 24), line density 0.047 to 0.066 |
| Painted props: rug, desk, pillars, moulding | removes the last flat colours |

Lighting contrast was never the main gap: value range and light shape were already in band. Do not spend effort there first.

## Lens: the rule that matters most
Long lenses flatten a set into a stage. We used fov 14-26 from outside to keep the camera clear of the floors, and that cost all the depth.
- Put the camera inside the room: z 1.2-4.9, fov 44-60, height 0.35-1.5 m. Low height makes the floor rush toward the lens.
- Portrait frames are narrow, so pull back and stage in depth rather than widening the lens further.
- To change rooms, step out past the open front during the move. `camAt` in `templates/story_continuous.ts` does this automatically when two keys are in different rooms.
- Close-ups: aim the look point at eye level. Looking up from a low lens at someone close crops the head out.

## Surfaces
Never leave a large surface one colour. Each wall or floor gets its own painted texture in this order:
1. Base pattern (`bricks`, `planks`, `cobbles`, `checks`, `damask`).
2. `mottle` with shifted hues, the single biggest gain in colour richness. Use neighbouring hues, not just darker versions.
3. Wear: `weather`, `specks`, moss, patches of brick through plaster.
4. Baked light: `corners` for occlusion, `shaft` for window light, `pool` for lamps.
5. `grain` at 1:1, after painting at 2x, so close-ups stay crisp.

Scale matters. Repeating units must be small: cobbles at 16 per tile looked like stepping stones, 40 reads as a street. Check scale from the actual lens.

Light shafts bleach quickly: alpha 0.14-0.3. Backgrounds should stay calm enough for the character to pop, so desaturate walls and save strong colour for the subject and one accent.

## Structure of a wall
A wall looks designed when it has a top, a middle and a bottom: cornice or picture rail, wallpaper or plaster, wainscot or brick base. A single material from floor to ceiling looks like a game prototype.

## Props
Every prop big enough to fill a tenth of the frame needs a painted material, not a flat `col`. Use the `mapped` helper in `world_dollhouse.ts`. Rugs earn their cost: a patterned floor adds detail and depth at once.

## Depth
`dofAt`: cInf 0.6 in wide shots, up to about 2.8 close in. Stronger blur erased the painted detail (detail fell from 20 to 17) and the user has rejected heavy blur. Real depth comes from the lens and from foreground objects.

## Grade
Fit it per world, on stills, before a full render. Baked light darkens a picture: the first painted render came out at 0.48 brightness. Final grade: brightness 1.27, contrast 1.2, saturation 0.96, light warm sepia 0.07, vignette 0.34.

## Check on stills first
`$PY scripts/art_metrics.py --stills out/x/a_*.jpg` takes seconds; a 2K render takes minutes. Half-scale stills read higher than the final video (detail 26 became 24, palette 4.29 became 4.0), so aim for detail above 27, palette above 4.4, flat_share below 0.1, value_range above 0.71.

## Hero props
Lathe-turned props work: `makeJar` in `templates/world_ship_hero_prop.ts` turns a profile with `LatheGeometry` and wraps it in a painted texture with fake reflection bands and engraving. It was the first time line density reached the reference band (0.075).

## Traps found on the ship short
- Floor slabs must not cast shadows (`slab.build(R, false)`), or every room below goes purple. Chandeliers too.
- A fixed look point at z = 0 makes near cameras tilt at the ceiling. `K0` now looks ahead when the camera is close.
- A parked hook loses the camera score and feels dead: add a slow travelling key from frame 1.
- Very loud hook hits make the other effects undetectable. Keep them about 1 dB over the voice reference level in the cue, not 6.
- Rooms need ceilings. Without one, sky shows above the wall on wide lenses.
- Never show a deity. Closed shrine doors, garlands and lamps carried the beat respectfully.

## Still missing
The reference's hero props are still richer: its golden dragons are sculpted, and our lathe jars cover only round objects. Organic hero props are the next upgrade. Our exteriors are also weaker than our interiors, and simple 2D cards read flatter than the world around them now.
