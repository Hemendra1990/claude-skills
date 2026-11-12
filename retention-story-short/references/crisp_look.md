# The crisp look (version 2 of the house look, 2026-11-11)

The user compared our langur short with a new short from the reference channel and said: "his colors, texture, assets look crystal clear and more
better than us", "the dress has to be ornament ready and colourful and different colours", "objects clearly visible". Fourteen frames of that
short were studied privately (same rules as always: take technique, never designs, stories or shots).

Start every new short from `templates/crisp_world/` (the langur short after this pass, including `assets.ts` for real CC0 assets). It replaces `templates/lit_world/` as the default.
Before/after and the reference side by side: `approved_look/crisp_v2_before_after_reference.jpg`.

## What the reference does that we did not
| Their frame | Ours before | Fix (file in the template) |
|---|---|---|
| Every surface carries fine real detail: stone courses, wood grain, standing grass | Flat colours with a faint 256 px "paint" grain stretched over whole buildings; lawn texture at 6 px per metre | Tiling detail textures with bump maps at one texel density everywhere (`dworld.ts`: `blockTex`, `plankTex`, `lawnTex`, `leafTex`, `tileBox`, `tileCyl`, `tiled`) |
| Real grass blades around the feet | A green plane | Instanced grass tufts on the lawns where the story plays (about 9 per m2, 10-25 cm tall, five greens) |
| Round leafy trees | Faceted icosahedra | Detail-3 blobs with a leaf-dab texture used as map and bump |
| Clean, bright, natural colour; no grain | AgX tone map, grain 0.06, vignette 0.45, thick navy world lines | Neutral tone map, no grain, vignette 0.22, world ink 2.8 px near / 1.3 px far, final unsharp mask 0.45 (`LangurShort.tsx`) |
| Characters razor sharp in close-up | Actor canvas 770 px wide, upscaled 1.6x at 2K | Actor canvas scale 1.25, crowd atlas scale 0.5 |
| Clothes with quilting, studs, trims, belts; each person a different saturated colour | One flat garment colour; forty men in the same orange | Ornament system (`ornament.ts`, `cast.ts`, `monkey.ts`), below |
| The hero prop fills a third of the frame when it is named | Props a few percent of the frame | Staging sizes, below |

## Surface kit (three.js, `dworld.ts`)
- `tiled(material, textures, metresPerRepeat, bumpScale)` marks a `MeshStandardMaterial` with `userData.tile`. `box()` and `cyl()` then rescale UVs
  from the mesh's real size (`tileBox`, `tileCyl`), so a 160 m wall and a 2 m pillar show blocks of the same size. Merged or instanced geometry keeps
  0..1 UVs: fine for small props.
- `blockTex(base, cols, rows)` returns `[colour, bump]`: staggered courses, each block its own tone, dark mortar, a lit top edge, pitting.
  Sandstone: tile 6 m, bump 1.6. Cream ashlar: 3 x 6 blocks, tile 5 m. Interior walls and floors: 2 x 3 or 4 x 4 blocks, bump about 1.
- `plankTex(base, boards)`: boards with wavy grain, knots, nail heads. Benches, desks, panelling: tile 2.2-3.4 m.
- `lawnTex()`: 14,000 blade strokes at 1024 px, repeated every 9 m (was every 80 m). `paveTex` 512 px, one repeat per 5 m.
- Grass tufts: one merged tuft of six 3-sided cones, `InstancedMesh` with `setColorAt`, `receiveShadow` only, on the `NOINK` layer. Keep blades
  under 26 cm or they hide feet and low props; skip footpaths and platforms. About 25,000 tufts cost almost no render time.
- Shadow frustum 84 m (was 120 m) on the same 4096 map: tighter contact shadows.
- Point lights under a roof: 9-11 at 3 m below the ceiling; 14 at 1 m left a white blob on the ceiling.

## Post chain (in order, final values after the review round on 2026-11-12)
InkPass (#16224A, 2.8 / 1.3 px, crease 0.7, far opacity 0.35) -> N8AO (radius 1.3, intensity 1.15) -> depth of field (its own `EffectPass`)
-> bloom (0.7, threshold 0.97) -> tone map NEUTRAL -> gamma 0.96 -> saturation -0.12 -> brightness 0, contrast 0.07 -> vignette 0.2 ->
SharpenEffect 0.32. No noise pass.
Measure 12-24 stills against the scorer band before the full render: this chain gave V 0.59, saturation 0.47 on stills
(band: brightness 0.534-0.69, saturation 0.431-0.544; the video runs about 0.04 darker than a still sample).
The first try (gamma 1.12, saturation +0.04, contrast 0.16) measured saturation 0.67 and crushed the shadows: NEUTRAL keeps far more colour
than AgX, so the grade must pull back, not push.

## Subject separation and light (added after reviewing against the reference, 2026-11-12)
The reference's subjects pop because the background is soft and the shadows are light. Measured on six matched stills with `art_metrics.py --stills`:
depth separation ours 3.6 vs theirs 8.6, dark pixels 6.7 % vs 1.6 %, detail 51 vs 31 (ours was too busy, not too plain).
- **Depth of field:** `DepthOfFieldEffect` in its own `EffectPass` (it and the sharpen pass are both convolutions and cannot share a pass).
  Each frame: `worldFocusDistance` = camera-to-look distance, `worldFocusRange` = max(3.2, 1.1 x distance), `bokehScale` = 2.7 x k x height / 1920
  with k fading from 1 at 9 m to 0 at 18 m, so close shots get a soft background and wides and aerials stay sharp. 3.4 was too much:
  flat areas rose to 0.158 (band max 0.123) and colour richness fell.
- **Softer daylight:** sun 3.1, hemisphere 1.95 (sky #BFE4FF, warm ground #F0DCB4), fill 1.5, shadow radius 6, AO 1.15.
- **Lit cards:** actor cards are unlit, so a shader line adds a gradient across the card toward the sun and darkens the feet
  (`actors.ts`, `uLit` = cos of the angle between the card's x axis and the sun azimuth).
- **Painted sky:** five-octave noise clouds in the sky dome shader; the lumpy cloud meshes are hidden.
- **Calmer masonry and ground:** mortar only 9 % darker than the block with 3 px joints; asphalt with fine aggregate instead of grain;
  grass in seven less neon greens.
- **Bunting:** strings of coloured flags between lamp posts, across the avenue and under signs. It lifted colour richness from 4.02 to 4.04
  on video (4.10 to 4.18 on stills) and fills the crowded-background rule cheaply. Keep it off sign faces.
- **Props 1.6x:** small hand props are drawn 1.6 times larger (`BIGP` in `cast.ts`).
- **Tighter framing:** field of view x 0.9 when the camera is below 3 m (`camAt`); re-check every sign, board and two-shot after it.
Order of work that converged: textures, then measure against the reference stills, then depth of field, then re-tune the grade on 24 stills
(`art_metrics.py --stills` plus brightness and saturation) before every full render. Video brightness and saturation track the stills within 0.03.

## Real assets in three.js (added 2026-11-12, user: "he has used assets using threejs, can you try that too")
The reference world is built from ready-made textured assets. We now do the same with CC0 files from Poly Haven
(`scripts/polyhaven_get.py <public/<name>/assets>` downloads a list of textures, GLTF models and one HDRI through the public API with curl,
and writes `manifest.json`; Python's own HTTPS fails on this Mac for lack of a certificate store). Code: `templates/crisp_world/assets.ts`.
- **Photographic materials under our palette.** For each texture set make a "detail" map (photo divided by its mean colour, 45 % of its own
  hue kept, centred near 0.86) and let the material colour tint it; add the real normal and roughness maps. Used: red sandstone wall,
  white sandstone blocks, brown planks, oak planks, bark, plastered wall, concrete pavers, red sandstone pavement, leafy grass;
  asphalt normal and roughness under our painted road. Normal scale 0.45-0.5 on masonry (1.0 looked like scales). A mosaic marble floor read as
  white noise: check every set at shot distance and drop the ones that do.
- **Image-based light.** A sky HDRI (1k is enough) through `PMREMGenerator` as `scene.environment`, intensity 0.42 by day and faded with the
  night and storm presets. It adds to the lights: cut the hemisphere to about 1.05 and raise the sun to 3.6 so faces of buildings show a
  warm side and a shaded side, then re-grade (gamma 1.04, saturation -0.1, contrast 0.09). The first try (intensity 0.85, old grade) measured
  brightness 0.752 and saturation 0.418.
- **GLTF models** with `GLTFLoader`: benches, picnic tables, planters, potted plants, crates, bananas. Check `polycount` in the catalogue
  first: Poly Haven trees are 0.3-4.6 million triangles and were left out; keep our own trees with the real bark texture.
- **The load gate (the trap that cost two renders).** Create the `delayRender` hold in the OUTER composition component and pass a callback to
  the scene component; a hold created inside the three.js canvas comes too late, so stills are captured before the assets arrive while the video
  (whose later frames have them) looks different. Symptom: stills and video disagree by 0.1 in brightness. After loading, call
  `advance(performance.now())` and continue on the next animation frame. Compare one video frame with the same still before trusting any still.
- Result on the langur short: 20/24, colour richness 4.04 -> 4.22, brightness 0.65, value range 0.85.
- **After the third independent review (texture 5 -> 6, the rest unchanged):** real asphalt diffuse under separate painted lane-mark meshes
  (marks baked into a road texture smear under depth of field); grass tufts of ten 1.2 cm blades instead of six fat cones ("green thorns");
  a soft blob shadow under every actor (`actors.ts`), because cards only cast sun shadows and float indoors; a warm tiled floor so white props
  read; the hero sits in front of a bench model, never inside it; a steel prop gets a red frame and a brass tier so it is not grey on grey.
- Record every asset in SCRIPT.md (name, author if given, CC0, URL pattern https://polyhaven.com/a/<id>). CC0 needs no credit; give one anyway.

## Ornamented, colourful cast
Rule (user, 2026-11-11): costumes are "ornament ready", colourful, and different from each other. A crowd in one colour is a miss.
- `Look.pattern`: quilt, stripes, checks, dots, bandhani (diamonds), drawn inside the garment clip in `patC`. Saris take it on the skirt.
- `Look.sash` (diagonal band with a medal), `Look.epaul` (fringed shoulder boards), `Look.neck` (bead necklace with a pendant),
  `Look.garland` (marigolds). They are drawn on the bones in the costume's `over` hook, so they move with the pose and never float.
- Monkeys and other rig animals take `sash`, `epaul`, `vest`, `tie`, `scarf`, `cap`, `lanyard` in `MCfg`.
- A uniformed group keeps ONE shared element (the cap, the sash) and varies the garment colour and pattern per member:
  the forty langur men are orange quilt, teal stripes, magenta dots, purple checks.
- Every named character owns a colour nobody else in the shot wears. Check the cast sheet in greyscale too: silhouettes must still differ.
- Colour an animal from a real photo before the sheet: the first langur was flat silver, passed the sheet, and read as metal in the film.

## Objects clearly visible
- When a line names an object, that object is at least a quarter of the frame width at that word, in a colour that is not behind it.
- A held prop sits in the hand between the two characters, never on the arm that points off screen.
- Leads: head at least a fifth of the frame width in any medium shot. If two characters do not fit at that size, stack them in depth.
- Nothing small between a low camera and its subject (pots, flowers, tufts taller than a shin).

## Ending and length (user rules, 2026-11-11)
- Total length 51-58 s, end card included: about 200-210 words at the locked narrator's 3.9 words/s.
- The last 2.6 s are a real-reference end card over the dimmed final shot: "TRUE STORY", one freely licensed real photo with an on-screen
  credit, one or two real headlines typed as text with source and date (`Reference` in `LangurShort.tsx`, `REF_TAIL` in `gen_timeline.py`).
  Find the photo through the Wikimedia Commons API with `iiprop=extmetadata` and record author, licence and URL in SCRIPT.md and YOUTUBE.md.
  No news screenshots, logos or agency photos. The scorer then misses "tail after last word" and "% of time voiced": expected, report them as such.

## Check before delivery
1. Twelve stills measured against the band. 2. Cast sheet shows a pattern or ornament on every costume and no two leads in one colour.
3. A 1:1 crop of one close-up: the outline is sharp, the fabric pattern is readable. 4. Each named object passes the quarter-width test.
5. Side by side with `approved_look/crisp_v2_final_vs_reference.jpg` (and `crisp_v2_before_after_reference.jpg`), plus an independent reviewer
agent given only the sheet: say plainly where we are still behind (their props are modelled in finer 3D with real materials, their
hue variety per frame is higher: palette 5.2 vs our 4.3 on matched stills).

## Where we still trail the reference (two independent reviews of matched stills, 2026-11-12)
Scores ours / reference, first review (before depth of field and the fixes above) then second (final build):
colour 6 -> 7 / 8, texture 4 -> 5 / 9, lighting 4 -> 5 / 9, depth 4 -> 6 / 8.5, costume 5 -> 7 / 8, props 3 -> 5 / 9, composition 6 -> 7 / 8,
clarity 6 -> 7 / 8.5. Both reviews said our faces, expressions, character size and costume colour variety match or beat the reference.
Third review (asset build, before its last fix pass): colour 7, texture 6, lighting 5, depth 6, costume 7, props 5, composition 6, clarity 7,
against 8-9. Still open after that pass: lighting indoors, hero props as real 3D objects, bigger characters in interiors, a richer wide shot.
Do these first on the next short:
1. **Directional light on the world:** a warm key that visibly shades building faces, with firm contact shadows under every character.
2. **Hero props as real 3D objects** in a saturated colour against a contrasting surface, never grey on grey, never half behind an arm.
3. **A flat prop must look flat:** board thickness, a corrugated edge, a visible back strut and a cast shadow (the cutout read as a sticker).
4. **No outdoor dressing indoors** (grass tufts showed under a roof), and people in every wide shot.
5. **Captions clear of ornaments:** check the caption band against sashes, medals and badges, and put a darker or cooler backdrop behind a pale hero.

## Blind A/B review and the "surpass the reference" rounds (2026-11-12, builds 13-17 of the langur short)
The user asked for the look to beat the reference and said the scoring must not be faked. Method, kept as `scripts/blind_panel.py`:
six frames of ours and six of the reference, the same crop on both (it removes the player buttons and channel name), neutral names
(A1-A6, B1-B6), four reviewer agents who are not told which set is ours, order swapped between panels, two panels on the earlier
frame picks and two on an even time sample (frames at 8, 25, 41, 58, 74 and 91 % of the film). Report every panel as returned.

Totals out of 80, ours / reference, mean of the panels: build 13: 51.5 / 56.5; build 15: 53.5 / 59.9; build 16: 56.3 / 59.6;
build 17: 54.6 / 59.6. **We did not pass the reference.** We lead on phone clarity (about 8 against 6.6) and costume, tie on colour,
and trail on texture and materials (6.4 against 7.9), lighting (6.2 against 7.8), props (6.6 against 7.9) and depth.

What moved the score (keep):
- Real windows as instanced geometry (dark glass that mirrors the sky, dressed-stone surround, arch, sill) in place of painted facades.
- The stone's own photographed colour (`_col` maps: block tone calmed offline, lightly tinted) with normal and roughness maps. The
  palette-tinted detail map read as "blotchy, over-contrasted". One large-block ashlar for all walls; a plain ribbed dome (block
  textures stretch on a sphere).
- Sun azimuth per place (`azAt`: three-quarter light for the direction each scene is shot in) and a mood per scene (`MOOD`: low warm
  morning, noon, storm with rain, afternoon gold). A sun that grazes the facade the camera faces is the main cause of "flat light".
- Characters and crowds do not receive shadows: their own sun-facing shadow twin shadowed them in soft patches that read as smears
  and dulled faces. Tree shade is computed per actor from canopy spheres (`shadeSpheres`).
- Depth of field almost off (1.4), bloom threshold above 1 so only lamps glow, no vignette: blur and bloom were called smears and haze.
- Paved ground with visible slabs, terraces under indoor-outdoor shots, taller thin-bladed grass, canopies made of many small clumps.
- Shelves with real books, an awning and daylight windows to fill a ceiling, a plaque and bookcases behind an interior hero.
- Two-shots framed so both characters are inside the frame; a pan that reveals the second character lasts under ten frames.

What still loses, in the reviewers' words: "blob trees and bare cylinder trunks look like placeholder geometry", "the crowd is one
face and pose repeated", "the flat vector cast sits on photo-textured stone like stickers, with weak contact shadows",
"stone visibly tiles", "clip-art window". The reference's world is built from modelled asset kits in a game engine. Procedural boxes,
cylinders and spheres with good textures stop at about 55 / 80. To go past it the next short needs modelled assets: tree and plant
models, a modular building kit, prop models (through the Blender + BlenderKit pipeline or CC0 kits exported to GLB), more head and
body variants in every crowd, and soft scene shading on the cast.

## Modelled assets round (2026-11-12, builds 18-23 of the langur short)
After build 17 the user said "proceed" with modelled assets. Six more builds, each judged blind (prompt kept in
`scripts/blind_panel_prompt.txt`; builds 21-23 used eight reviewers, two per panel, because one reviewer's noise is about 3 points).
Ours / reference of 80: build 18: 53.8 / 56.9; 19: 51.0 / 56.9; 20: 53.3 / 57.1; 21: 51.9 / 55.6; 22: 52.2 / 56.4; 23: 53.1 / 56.4.
**The reference was not passed.** The gap fell from 5.0 to about 3.4 and stayed there. We lead on phone clarity (about 8 against 6.5)
and costume (7.5 against 6.5); we trail by about a point each on texture, lighting, depth and props. Only compare gaps across the
prompt change (builds 13-17 used an earlier wording).

Pipeline (kept in `templates/blender_kit/` and `templates/crisp_world/bk.ts`):
- `bk_find.py "query" ...` searches free BlenderKit models; `bk_thumbs.py` tiles thumbnails; `getraw.sh` saves the asset records;
  `fetch.py` downloads them one at a time into the open Blender (MCP add-on socket 9876), each into its own collection.
- `export.py` (run with `bl.py`) duplicates the meshes, applies modifiers, thins leaf cards by loose island (keep a fraction, grow the
  kept ones), decimates, rebuilds every material as one plain Principled with the leaf mask in the colour texture's alpha, and writes
  GLB. Set `ONLY=[...]` before `exec` to re-export a few. Excluding a parent collection in a view layer also excludes its children and
  including the parent again does not bring them back: walk the layer collections when rendering previews.
- `bk.ts` loads the GLBs: leaf cards get alpha test, normals blown out from the crown centre, darker inside, a custom depth material
  for shadows, per-instance tints (one blossom texture gives green, yellow, red and pink trees), the NOINK layer. Full model near the
  camera, thinned model beyond 70 m (the thinned one shows bare branches at 30 m).
- Licence: the assets used were `royalty_free` or `cc_zero` (see `public/<short>/assets/kit/manifest.json`).

What helped (keep):
- Modelled trees, lamp posts, cars, shrubs over hedge cores: reviewers stopped calling trees placeholder geometry.
- Form shading on flat cards (`formShade` in `crowd.ts`): the card's blurred alpha at three mip levels gives a soft outward normal;
  sun-side edges warm and brighten, far-side edges cool. A `CARD.tint` uniform dims and cools the whole cast in a storm.
- Three-quarter cameras at a facade (`kq` in `dstory.ts` swings a key round its look point): a frontal shot against one wall has no
  depth; swung 22-34 degrees the facade recedes and trees, lamps and sky layer behind the cast. Keep every key of one scene swung
  the same way, or the camera whips between frontal and angled (the scorer counts those as hard cuts).
- Paving drawn in the shader (`macro(..., slab)` in `assets.ts`): joints antialiased with `fwidth`, a tone per slab, a worn light
  edge, puddles in rain. A photographed flagstone at a grazing angle was called "stretched and blurry" in every panel.
- World-space UVs for panelling and plaster (`worldUV`): a box's own UVs stretch one tile over an 18 m wall.
- Low warm sun in every outdoor scene (elevation 0.33-0.68): "long cast shadows" was the one lighting note in our favour.
- A storm must change the light: dusk-level sun and sky, dense haze, lit windows (glass emissive), warm lamp pools, the cast dimmed.
  Rain streaks over a daylit set were called "a streak overlay" five builds running. No stars while it rains (they read as snow).
- Look lower so figures ride higher: the caption (68 %) then lands on legs and ground. Keep key props above 80 % of the height: the
  panel crop and the Shorts interface both cover the bottom.
- An interior shot along a colonnade (lamps, fans, awning, desks receding) instead of straight into a room.
- Notice boards with pinned notes, not large words, where the cast will stand in front (a cropped word draws the eye).
- Eight looks times eight poses in every crowd, a contact blob under each member.

What did not help or hurt: harder sun contrast (lower sky light), softening leaves with a mip bias ("smeared"), a camera pointing
down at a row so the building leaves the frame, a single reviewer per panel (noise as large as the effect).

What still loses, in the reviewers' words: "flat vector characters sit on photo-textured sets without taking scene light, pasted on",
"stone and brick visibly tile", "crowd is clones", "foliage is noisy speckle", "caption on the chest" in close-ups. The reference's
figures are shaded 3D, its light is global illumination. My reading: with flat outlined cards in a three.js world the ceiling is
about 53 on this panel; passing 56 needs either a cast that takes real light and shadow (3D or normal-mapped rigs) or a world
drawn in the cast's own flat style, plus baked global light. Decide that at the cast gate, not after the build.


## Shaded cast round (mountain short, 2026-11-12)
Relief-lit character cards (`templates/shaded_cast/`: crowd.ts, actors.ts, README.md) let the cast take real sun, lamps and shadows.
Blind panels of eight: 48.2 then 50.6 against the reference's 57.6 and 56.3 of 80, so the shaded cast alone does not pass and scored below
the flat-cast langur short (53.1): the set decides the score. Read `templates/shaded_cast/README.md` for the reviewers' faults and the rules
that follow (hero colour against the set, triplanar rock with detail and bump, no partial night in daytime, dressed town sets, colour from
real objects). Staging rule for portrait frames: usable half-width is about 0.254 x distance minus 0.5 m at field of view 50 to 56; place every
figure by distance and lateral offset from the camera axis and check it before rendering.
