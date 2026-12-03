# Look bible: inked flat colour, two-colour light

Measured from the five references (palette by k-means on every 12th frame, captions masked) and read off
full-resolution stills. `scripts/zelva_look.py` implements it for Blender 5.2 EEVEE.

## Palette (observed hex, sRGB)
| Role | Hex | Notes |
|---|---|---|
| Ink | `#121219` | near-black with a blue cast, never pure black |
| Shade, deep / mid / light | `#334979` `#5C709C` `#8B98B9` | blue-violet; this is what "shadow" looks like, on walls, floors and skin alike |
| Sunlit surface | `#E6BD9A` | peach; floors and walls where the sun lands |
| Skin lit / shaded | `#E28787` `#9E555D` | bubblegum pink into mauve; never brown, never grey. Other skin tones appear, but lit by the same rule |
| Sky at dusk | `#E6A693` to `#8B98B9` | peach horizon into periwinkle |
| Fire | `#E77D4B` core `#F4BD3E` | fire and lamps are the only strong yellow |
| Night | `#2D2B36` `#101317` | navy, not black |
| Caption | about `#F2C417` on black | |

94-97 % of all coloured pixels are either warm (red, orange, rose, yellow) or cool (cyan to blue). Green is 0.3-3.9 %
and muted (one plaid shirt, one lawn, olive uniforms). Brightness averages 0.37-0.48: a dark-mid picture.

## Line
- Thin, even black outline on characters and near objects; no swelling line weight. About 2 px at 1080 wide.
- Short hatch ticks inside forms: creases on cloth, stubble as dots, hair as short strokes, wood grain, blush as a patch
  of red ticks on cheeks and nose.
- 0.9-3.1 % of pixels are ink. The older videos carry more line and harder shadow shapes; the newest (1080p) has a
  thinner line and softer, more painted backgrounds.

## Shading
- Characters: flat fill + one shadow tone with a hard edge + a thin warm rim on the light side. No gradients.
- Shadow colour is the fill pushed toward blue-violet, not darkened toward black.
- Sets: the same two tones, but large: whole walls in shade, hard-edged light patches with mullion shadows on floors.
  47-54 % of pixels sit inside a flat fill.
- Backgrounds beyond the action go soft: gradient skies, haze in light shafts, strong depth blur. Characters sit inside
  the blur (a foreground head goes soft), they are not pasted over it.

## Light recipes (name them in beats.json; `zl.LIGHTS` has the first four)
| Name | Key | Fill and shade | Where |
|---|---|---|---|
| golden | low peach-orange sun, 10-30 degrees, through windows or from behind | blue-violet everything else; dust in shafts | classrooms, forest clearings, adoption and medal scenes |
| dusk | sun on the horizon, pink sky | violet shade, gold rim on edges | beaches, rides into the distance |
| day | higher warm sun | hard violet cast shadows, pale sky | villages, forts, montage |
| night_fire | orange fire or lamp from behind or below | navy fill, orange rim line, embers | trains, bunkers, cabins; 42 of 65 beats in one film |
| moon | one saturated blue | - | hiding, waiting |
| underwater | teal-green, rays from above, bubbles | - | drowning beats |
| spotlight | warm cones with dust in a navy hall | - | ceremonies |

Shadows are never grey in any of the five.

## Characters (design rules, not designs to copy)
- **Silhouette first.** Adults 6-7 heads tall with huge box or barrel torsos, small low heads, small feet, oversized
  hands. Children about 3.7 heads, round skulls, big eyes. Villains long and thin or short and round.
- **Head is the identity** and never changes: one hair shape, one skin block, one or two props (glasses, moustache,
  cap). Costume changes mark chapters; age changes happen on a face-to-face cut.
- **Face kit:** thick straight brows, dot or small oval eyes with one highlight, a nose drawn as one hook line, a small
  mouth, blush ticks, stubble dots.
- **One bright garment per extra.** Crowds read as coloured blocks.
- **Design our own cast every film.** Never trace a reference character. Katoon Original rules (teal ink, Mor, own
  palette) replace this page's ink and caption colours when that pipeline is chosen.

## Captions
- Heavy geometric sans with a single-storey "a" (Futura Bold look; `/System/Library/Fonts/Supplemental/Futura.ttc`
  is on this Mac). Sentence case, punctuation kept.
- Yellow fill, thick black outline, small soft black shadow.
- One line, centred, centre at 78-81 % of frame height, block height 3.3-4.1 % of frame height including outline.
- 1-4 words per card, mean about 2.5; 85-95 cards in 85 s; on screen for 87-93 % of frames.
- In: one to three frames at half opacity (one film adds a slight scale-up). Out: hard, often one empty frame.
- Starts within 2 frames of the first spoken word of the card. No word-by-word highlight, no emoji, no colour change.
- Read the cards against the script before delivery: the references ship speech-recognition errors.

## In Blender (what `zelva_look.py` gives)
- `toon_material` / `toonify`: Diffuse > Shader to RGB > hard threshold > mix(shadow, lit) > Emission, with
  `shadow_tint`, `shadow_mix`, `warm_mix` and hatch `ticks`. Use `warm_mix` 0.1 on characters, 0.5-0.65 on floors and
  walls so sun patches go peach.
- `ink`: Freestyle silhouettes, borders, creases and material boundaries, even thickness. `no_ink(ob)` for far sets.
- `light(scene, "golden")`: sun + dim ambient + a gradient sky only the camera sees, so shade stays blue.
- `render_setup`: EEVEE, Standard view transform (so hex colours land as chosen), portrait.
- Threshold note: the split uses the luminance of the light that arrives. With the kit's lights 0.12 works; an orange sun
  has about half the luminance of a white one, so a threshold tuned under white light leaves the whole set in shade.
