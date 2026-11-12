# Shaded cast (relief-lit character cards), 2026-11-12

First used on the mountain man short (`src/videos/mountain` of the Remotion project). The cast is still drawn in 2D on a canvas, but each card
takes the scene's real sun, sky and lamps, and receives real shadows, so the figures stop reading as stickers on a lit world.

How it works
- `makeRelief(canvas, 2)` builds a height map from the drawing itself with Canvas2D filters: opaque and not outline-dark = high, blurred at two
  radii (0.75 % and 2.7 % of the character's height). Every region enclosed by ink becomes its own soft dome: head, torso, each limb, each fold.
- `reliefShade(material, relief.tex)` turns that height into a tangent-space normal inside the card's MeshStandardMaterial (gradient taken in
  texture space, so the strength does not change with resolution or on-screen size; three's built-in bumpMap is screen-space and does change).
- Cards: `receiveShadow = true`, plane normals (0, 0.34, 0.94), colour x 0.8, emissive 0.14 (a little self-light keeps faces readable).
- The invisible shadow twin stands 0.6 m behind its card along the sun's horizontal direction (`SUN.dx`, `SUN.dz`, set once per frame), so a card
  never shadows itself. Call `relief.update()` after every redraw of an actor's canvas.
- `RELIEF.k` (default 3.2) is the strength. `CARD.tint` still dims the cast in storms or at night.

Files: `crowd.ts` (makeRelief, reliefShade, SUN, makeCrowd with relief), `actors.ts` (live actors with relief). Drop them over the same files of
`templates/crisp_world/`; the per-frame lines that set `SUN` and place the caster are in `MountainShort.tsx` of the mountain short.

Lessons from the mountain short
- A point light near a card (the lamp at the door) lights the relief beautifully: use a practical light in every dim scene.
- A portrait frame is narrow: at field of view 50-56 the usable half-width is about 0.254 x distance minus 0.5 m. Place every figure by
  distance and lateral offset from the camera axis and check it against that number before rendering; most first-pass faults were figures
  cut by the frame edge or standing in front of each other.
- Check each BlenderKit tree in a still: one "tree" in the kit had blue leaves.
- A road strip must follow the ground height (the cut floor sat 0.35 m above the village ground, so a flat strip buried the cast's feet).

## Blind panel verdict on the shaded cast (mountain short, 2026-11-12)
Two panels of eight: ours 48.2 then 50.6 against the reference's 57.6 and 56.3 of 80. The shaded cast did not close the gap; it scored lower than
the flat-cast langur short (53.1), because the world around it was weaker. Reviewers still wrote "flat outlined figures do not take the world's
light": relief at strength 3.2 to 4.4 is too subtle to be seen in a still. Costume finish and phone clarity were level or ahead.
What the reviewers punished, in order: one rock material filling the frame (no set, no layers), a hero whose skin and shirt match the rock's
hue, box-built market stalls, stretched or streaked rock texture, captions across a face or body, figures and signs cut by the frame edge,
one boulder model repeated in a row, stars showing in a day sky when a little of the night preset is mixed in, a crowded last frame.
What they praised: a practical light in a dim scene (the lamp at the door), real cast shadows, a one-point canyon perspective, ornamented costume.

Rules that follow
- Choose the hero's costume against the set's dominant hue at the cast gate (orange skin + yellow shirt on orange rock merged).
- A height-field rock needs true three-axis triplanar mapping (weights from the normal to the fourth power), a second finer sample divided by
  its own blurred mean for close-up detail, and a bump from luminance scaled in metres (see `assets_rock_triplanar.ts`, `macro(..., tri)`).
  A two-axis blend streaks on 45 degree slopes; a bump scaled in pixels changes with resolution.
- Never mix a small amount of the night preset into a daytime scene: the stars come with it.
- Any town set needs awnings with stripes, goods, sacks, pots, carts, trees and houses behind it before it is shot; box stalls on a plain
  were the single worst frame in both panels.
- The art scorer's colour richness falls when a film is one hue: fix it with real coloured things in the set (pennants, cloth, plants), not
  with the saturation grade (raising saturation lowered it).
