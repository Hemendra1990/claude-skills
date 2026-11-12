# Character design

The user judges a short by its characters first. A strong world cannot rescue a weak cast, and no scorer sees this. The approval gate in SKILL.md exists because of a real failure: a Maharaja with pearls drawn across his chin, a jewel floating above his turban, and crowns on 1970s men in casual shirts, one still wearing a hard hat. The video scored 20/24.

## What makes a character appealing (from close study of the reference)
Overall frame saturation does not explain it: our failed hook frame measured more saturated than theirs. The appeal comes from how colour sits on the character:
- A big, simple face: the cleanest, highest-contrast thing in the frame.
- One pure garment colour, plus one accent. Little fussy detail.
- A thick near-black outline, so the character separates from any background.
- A large head: about 1/3 of body height. ToonStudio is about 1/4.
- A costume that belongs to the story's world.

Take these principles, not the designs. Never use egg heads or stick limbs: the user rejected those for this channel, and they are the reference's signature. Ours have real skin tones, real facial character, proper arms, hands and legs.

## The approved look
The user approved this style on 2026-11-05: `approved_cast/royal_cast_sheet.jpg`, with poses and in-scene frames beside it. Treat it as the channel's house style for shorts and start every new cast from `templates/cast_vector_example.ts` (library copy: `cartoon-3d-short/templates/characters/royal_cast.ts`). Reuse faces, head shape, outline weight and helpers; design new costumes for each story. Reusable characters: Maharaja, priest, Edward VII, duke, prince, queen, sailor, surgeon.

## Ornament and colour (version 2, user rule 2026-11-11)
"The dress has to be ornament ready and colourful and different colours." A plain single-colour garment is no longer enough.
- Give every costume a fabric pattern or an ornament: `pattern` (quilt, stripes, checks, dots, bandhani), `sash`, `epaul`, `neck`, `garland`
  on a `Look`; `sash`, `epaul`, `vest`, `tie`, `scarf` on a rig animal. Code: `templates/crisp_world/ornament.ts`.
- No two leads in one colour. A uniformed group shares one element (cap, sash) and varies garment colour and pattern.
- Colour an animal from a real photo before the sheet (the flat silver langur read as metal).
- Draw actors at canvas scale 1.25 so patterns stay sharp in a 2K close-up.

## Rules
- Design the cast for this story. Every character's costume must be right for the place and period. Never put a period prop on a modern sprite, and never reuse a sprite whose clothes do not belong.
- Real people should look like themselves in spirit: Edward VII gets a grey beard and stout build. Keep them dignified.
- Avoid national or ethnic costume jokes. Use uniforms, gowns and rank instead.
- Never paste a jewel, hat or necklace over a finished sprite by guessing coordinates. Build ornaments into the character, so they move with it and sit where they belong.
- Every character needs a silhouette you can tell apart at phone size.
- Women must read as women through design, not a recoloured male template.
- Hands must be visible. Arms in front of the body are drawn after the coat (`front: true`).
- Turban and hat brims stay above the eyes. Beards and moustaches stay below them.

## Construction checks (the user caught the first one; check all of them before showing a sheet)
- **Every head has a neck.** Draw neck and collar inside the head function so a head can never float above its body. The user's words: "their neck is not connected".
- Clip eyes, brows and cheeks to the head outline, then redraw the outline, so nothing spills past the face.
- Brows are the character's main expression tool. Hats and turbans must leave them fully visible.
- Crop and zoom every head and neck from a 1:1 render. Do this even when the full sheet looks fine: two rounds of full-sheet review missed the floating heads.
- Leave room between rows so hats do not hit labels.

## How to build one
`templates/cast_vector_example.ts` is the tested method: Canvas2D characters on a 600 x 1000 card, feet at y 975, with `ink`, `cel` and `gloss` helpers and pose parameters. A pose has an expression, two arm angles and a step. Use `who`-style routing so old staging code can map onto the new cast (see `royal` in `src/videos/kings/cast.ts`).
ToonStudio stays for the channel's long films; it cannot do robes or period costume without new rig work.

## Staging the cast
- Nothing crosses a face: no props, letters or crowds in front of the lead, during camera moves as well as at rest. Test a beat on three frames across the move.
- Check that crowds do not block the hero prop from the camera on its beat.
- A prop that only flashes in a corner is worse than none. Remove it.
- The last frame needs its subject facing the camera and readable with the caption on it. Lying figures read better propped up with the face frontal than rotated 90 degrees: `patient` in `templates/cast_staging_example.ts` draws the real character's head and collar over a pillow, so he stays himself.

## The sheets to show
Include the background extras on sheet 1 (at least four, period-correct; recoloured variants are fine), because every shot's background is crowded (SKILL.md, Crowded backgrounds).

Make three images and show all three:
1. Full cast on a plain background, with names.
2. The lead in eight expressions and poses, including one for each key beat.
3. The cast placed in real frames from this video's world. A sheet alone hides mismatches: characters must be judged in their scenes.

Review them yourself at full size before showing them. Contact-sheet thumbnails hid every fault listed at the top.
