---
name: inkcel-3d-short
description: Make a 60-90 s vertical story short where hand-inked old-cartoon-cel CHARACTERS (drawn fully in code - Python dip-pen ink kit, sepia ink, flat locked palette, caricature cast, ticks-and-dots texture, cut-out rigs) act inside a 3D ENVIRONMENT (the old-pipeline three.js lit world in Remotion, restyled to flat two-tone cel light with hard diagonal shadow edges and sepia ink), finished with an old-cartoon film pass (soft ink + pale rim, mottled fills, off-register chroma, warm lifted blacks, grain) and crisp yellow rounded captions burned on after. Built 2026-11-28 by merging a pasted "hand-inked cartoon cel" prompt with the cartoon-3d-short pipeline (which stays unchanged). Use this whenever the user asks for an "inked cel", "old cartoon", "hand-inked", "dip-pen", "1930s/old hand-drawn cartoon" or "cel look" short, 2D inked characters in a 3D world, "the new skill" / "inkcel", or a story short with caricature characters drawn in code, even if they do not name this skill. Plain bold-vector cards in the lit world stay with cartoon-3d-short; Blender toon-shaded casts use zelva-shorts-3d; long films use film-studio.
---

# Ink-cel characters in a 3D world (inkcel-3d-short)

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Two parents, one rule each:
- **Pipeline, voice, sound, gates, scoring, delivery = cartoon-3d-short + retention-story-short.** Read both SKILL.md files
  first; every user rule there applies here too (trend research, fact checks, VoiceStudio narrator, Thanjavur mix, score
  floor 22/24, motion check, visual gate, real-reference end card, 2K 1440x2560). Never edit cartoon-3d-short for this skill.
- **Look of the characters, props, set styling, acting, captions and finish = the ink-cel look bible below.** Where the two
  disagree, the table "Conflicts" decides.

The user wanted the ENVIRONMENT 3D and the CHARACTERS 2D (2026-11-28). So the pasted prompt's all-2D Python compositor is
replaced by the three.js world for sets and camera; the Python ink kit still draws every character, prop card and texture.

## Questions (first reply to a new video)
Ask once, skip what the request answers, never while the user is asleep (then decide and log the choice):
1. Story (true event / legend / what-if / topic -> pitch 5 ideas), 2. length (default 60-90 s; a 10 s test scene is allowed),
3. voice (house VoiceStudio narrator by default; or user's own VO; or captions only at ~1.1 s per chunk),
4. sound-effects pack and reference frames to upload? (none -> our own library + synth, see cartoon-3d-short sound),
plus the house questions from cartoon-3d-short step 0 (pipeline Original/Old, voice engine, Blender host, pace).
If references are uploaded: study them at full size and zoomed to pixel level before drawing anything.

## Gates (wait for a yes at each unless the user said casts/gates are pre-approved or they are asleep)
1. Script + three titles. 2. Design sheet: cast (all heads, hands, poses) + sets + the locked palette swatch.
3. Shot list + contact sheet (one still per shot). Then render, and report everything weaker than planned.

## Look bible (fixed; only story, cast, sets, palette change)
**Line.** Dip-pen ink, 3-5 px at 1080 wide, swells with pressure, pointed ends, slight wobble. Ink `#170b08` (warm sepia-black,
never navy or #000). Finest strokes dark red `#4d140a` at ~72 % opacity. Never thick even sticker outlines. In code: every line
is `inkkit.stroke()` (filled variable-width polygon). Never SVG stroke.
**Colour.** Flat fills, no gradients on characters. Lock 4-5 colours per video from the story's world: one blue (cobalt or
periwinkle), ONE warm skin for the whole cast (hot pink, salmon or orange-red), one pale (cream or lilac), 1-2 accents (gold,
red, green). Skin gets one darker tone where something throws shade and one lighter where fat or bone catches light. Nothing
else. Write the palette into `PAL` at the top of the video's cast file and into the world's material table.
**Cast.** Caricature, not anatomy. One silhouette + one across-the-room feature per character (huge jaw, long nose,
moustache, gold teeth, hat, hairstyle). Big lumpy heads, small features crowded in the middle. Vary builds: one huge, one
thin, one short. Leads full detail; extras same line, fewer marks. Age/weight as structure: jowls, second chin, nose-to-jowl
folds, stacked eye bags, wrinkles following the skull. Small eyes, hooded lid, lilac whites, thick lash line. Facial hair
solid black or pale with barbed edges. Historical figures as caricatures are fine; never a real living person; never copy a
character from references or another channel. New cast every story; never reuse a cast or set.
**Texture.** Short ticks and dots, never long hatching. Dash rows for fur, wool, knit. Pores and ticks on skin, bristle
stubble. Real cloth pattern (plaid, brocade scrolls, medallions, florals). Stone: broken course lines + branching cracks.
Wood: grain ticks + plank seams. (`ticks dots dashrow fur stubble cracks masonry planks scroll medallion plaid florals`.)
**Hands.** Two separate hands, one lit (`skin_lt`) one in shade (`skin_dk`); padded joints, knuckle crease ticks, a short
dark nail that STOPS at the fingertip, knuckle bumps, a ring where the character would wear one (`hand()`).
**Sets (3D).** Built from the story. Light is two flat tones split by hard diagonal edges. Night: lit surfaces pink/salmon,
shadow cobalt, pale moon with a soft halo. Day: pale-blue sky, warm sunlit surfaces, blue-violet shadow. Interiors: one
shaft of light from a window/door, a warm patch on a cool room. One sparkle glint on any lamp, coin or blade. Behind a
close-up the set goes out of focus (lens blur from cartoon-3d-short).
**Props.** Every noun in the script gets a visual drawn in the same ink and flat colour (money, letters, weapons, food,
animals). Never leave a noun as a word on screen.
**Expressions.** Each lead >= 5 heads: neutral, blink, anger, smug/joy, shock (+ grief/fear when needed). Open mouths fully
drawn: lip rim, dark interior, tongue, both rows of teeth one by one, gums on a grin. Jaw drop moves chin, jowls and beard
(`mouth(drop=)` + move the chin points by the same drop). Shock = big lilac discs with pinprick pupils. Anger = small pupils,
brows driven down, flared nostrils.
**Finish.** Whole composed frame: soften ink ~1 px, unsharp radius 5 at 60 % (faint pale rim), slow slight mottling, chroma
blurred more than luma and shifted 2 px off-register, gentle bloom, warm tone, blacks lifted to deep brown, light vignette,
fine luma-only grain; fills stay smooth. Captions burned AFTER the finish (`scripts/finish_cel.py`).

## Structure rules
1. **Script.** Open in the middle of the worst or strangest moment, present tense, one line. Then who, what they wanted,
   the turn, the twist, one closing line that lands the point. Short sentences, almost no pauses. Check every fact; list what
   could not be confirmed. (Plus the retention-story-short formula: open loop by line 2, stakes, late payoff, comment trigger.)
2. **Titles.** Three options: "He [did X] for [Y]" or "How [someone] [outcome]" (a "Why ..." option is allowed for the house
   Why-India format).
3. **Shot list** (`shots.json`). **One scene per caption chunk (1-3 spoken words), user rule 2026-11-29: "for each word there
   should be a new scene".** Each scene: the words, what it SHOWS (a literal picture of those words, new every scene: the
   object, the place, the number as a crowd, the action), LEAD (main character or none), EXPRESSION, BODY ACTION, CAMERA MOVE
   (+ framing, location, background life). The same character stays on screen at most 2 s in a row, then cut to a place,
   object or other person. Reference that passed: Ramappa (80 word-beats in 50 s, `elephants-bees/src/videos/ramappa/cstory.ts`).
   The first inkcel short (28 shots in 60 s, poet on screen 3-8 s at a time) was called boring.
   Run `python3 scripts/lint_shots.py shots.json --words words.json` until PASS.
4. **Rhythm.** Cycle close-up, wide, prop insert, reaction; never the same framing twice in a row; a second character reacts
   on screen in >= 25 % of shots; >= 35 % of scenes show no lead at all (place, object, crowd, map in the world).
5. **Pace.** New scene every 0.6-1.4 s (mean), none over 1.6 s except the 2 s hook; camera moving in every scene; something moves in >= 95 % of frames.
6. **Camera.** Never still: push-ins, drifts, orbits round a set, punch-ins on reveals. No hard cuts. Between locations a
   zoom-whip or blur-whip of 4-6 frames (inside the shot). Clamp the camera so it never sees past the set's edge.
7. **Acting.** Pose changes snap in ONE frame and overshoot on a spring (k~0.35, damping ~0.55, 6-10 f settle). Calm = slow
   breathing + blink. Smug = chin up, head cocked, silent chuckle. Shock = head back, body recoils, hands fly off what they hold.
   Anger = fist up, head forward, chest heaving. Grief = head down, shoulders drop, slow. Faces change every 0.3-0.8 s while
   a character is on screen (blinks, brow flicks, mouth shapes count).
8. **Background life.** Something always moves behind the action: smoke, embers, birds, water, flags, crowd.
9. **Captions.** Bold rounded yellow `#ffe21a`, dark outline, lower middle, 1-3 words, timed to the words; each chunk
   arrives dim for 3 frames then full (built into `finish_cel.py`; `--capy` moves them off faces and hands per time range).

## Build
Remotion project `/Volumes/Learning/KevitChannel2DAnimation/elephants-bees`; start from the latest old-pipeline short
(`src/videos/railball`: world, camera keys, cast cards, post). Copy to `src/videos/<name>/`, register a composition.
1. **Voice first.** VoiceStudio per-line generation + ASR word times (`cartoon-3d-short templates/voice/make_voice.py`,
   house narrator ca2b8a4d, pace per user rule). Every shot, action and caption hangs on `words.json`.
2. **Characters (Python, `scripts/inkkit.py`).** One cast file per video, `<video>/cast/draw_cast.py`, modelled on
   `scripts/demo_sheet.py`. Each lead is a jointed cut-out rig: body/torso, collar or shoulders, each upper arm + forearm,
   each hand (lit + shade versions), legs or skirt, one HEAD PER EXPRESSION (+ jaw-drop variants), plus a separately drawn
   part for every pose that changes the outline (a turned head, a bow, a fall). Each part on its own transparent PNG with
   its own pivot, rendered at 2x. Proven contract (inkcel1, 2026-11-28): draw EVERY part in one character space (design px,
   origin = ground point between the feet, x right, y DOWN), save each part on its own Doc, crop to alpha bbox + 12 px, and
   write `rig.json`: `{"char":"ravi","scale":2,"height":1000,"parts":[{"slot":"head","variant":"shock","png":"head_shock.png",
   "box":[x0,y0,w,h],"pivot":[px,py],"parent":"body","z":3}],"slots":{"head":[...],"handL":[...],"handR":[...]}}`
   (box and pivot in character space; slots body, head, armL_up/armL_lo/handL, armR_up/armR_lo/handR; all variants of a slot
   share pivot + parent). Because nothing is re-placed by hand, the loader and a PIL sheet can rebuild any pose from it.
   Extras: `extras/<name>_a.png|_b.png` + `extras.json` (`box` per variant in the same space).
   Extras: single drawings with a breathing bob (still drawn with the kit, fewer marks). Seed every part with a fixed string
   (`"ravi.head.shock"`); the same skull seed for every head so expressions never shimmer.
   Render the design sheet (all heads, hands, poses, palette swatch) and check it at full size BEFORE staging.
3. **Characters in three.js.** A rig loader (`inkrig.ts` in the video folder) builds one `THREE.Group` per character from
   `rig.json`: each part a textured plane with its pivot as the group origin, parent chain for arms, z-order by small depth
   offsets, all on the `NOINK` layer (they carry their own ink), unlit `MeshBasicMaterial` (flat colour must stay flat; do
   not re-light the cards). The card faces the camera (billboard around y). Per frame: pose joints (degrees), swap head and
   hand textures, spring overshoot on snaps, blink every 0.5-2.3 s, contact shadow ellipse under the feet in the shade tone.
4. **3D sets (three.js).** Restyle the railball world to cel: MeshToonMaterial (or the world's material table) with a
   2-step gradient map so every surface is exactly lit-tone or shade-tone; sun shadows with a hard edge (PCF off, VSM off,
   radius 0) cast diagonally; palette-locked albedos (lit warm / shade blue-violet by day; salmon / cobalt at night);
   world ink pass colour `#170b08`, 3-4 px near at 1080; texture surfaces with Canvas2D or inkkit-rendered tiles
   (masonry, planks, cracks, dash-row grass) instead of photo textures. Modelled assets (BlenderKit/GLB, Colab or Mac) are
   fine for architecture, vehicles and trees, recoloured flat to the palette. Depth layers (foreground, mid, back, sky
   card) so camera moves give parallax. Background life as instanced cards (birds, smoke puffs, flags, crowd extras).
5. **Render without captions** (Remotion captions OFF), 2K straight: `--scale 1.3333333333333333`, 30 fps.
6. **Finish + captions:** `python3 scripts/finish_cel.py raw.mp4 final_noaudio.mp4 --words words.json [--capy capy.json]`
   (~0.33 s per 2K frame on the Mac, ~10 min a minute). Then mux the mix with the video stream copied.
7. **Sound.** User's pack if given; else our library (`film-studio/scripts/audio_library.py`) + synth: one effect per event
   (whoosh on each whip, sting on a shock, hit under an impact, chime on a reveal), peak on the impact frame, ~8 per 10 s,
   all under the voice; Thanjavur mix levels.
8. **Gates before delivery:** `score_short.py` >= 22/24, `motion_check.py` PASS, visual gate with an independent reviewer
   (cartoon-3d-short), plus the ink-cel checks below. If the user gave references: side-by-side stills at pixel level, an
   honest % closeness per still (never rounded up), and a list of what still gives it away.

## Ink-cel checks (look at full-size crops, not thumbnails)
- Ink is sepia-brown-black, pointed ends, visible swell; no even-width outline anywhere on a character.
- Palette: count distinct fill colours on a character crop (ignore ink/AA): only the locked set + skin dark/light.
- Every lead has >= 5 heads used on screen; every open mouth shows teeth one by one.
- Hands: nails stop inside the fingertip (a nail past the tip makes a claw); two hands differ (lit/shade).
- Captions never over a face or hand (check each caption chunk's frame).
- No shimmer between expressions (diff two neutral frames: only the moving part changes).
- Finish visible at 100 %: pale rim on strokes, off-register chroma on coloured edges, brown blacks, grain only in luma.

## Conflicts with house rules (house rules win unless the user says otherwise)
| Ink-cel prompt | House rule | Use |
|---|---|---|
| ~3.5 words/s, 60 s = 210 words | pace question, default 0.76 (~2.6-3.1 w/s) | house pace; length grows instead |
| No photos, no stock art | real-reference end card (free-licence photo + credit) | end card stays; it sits after the story, un-inked |
| All-2D Python compositor | user: environment 3D, characters 2D | three.js world; Python draws characters/props |
| Gate wait at script, design, shot list | casts pre-approved / user asleep | skip, log every skipped gate in MORNING.md |
| Hard cuts banned, whips 4-6 f | continuous camera, whips | same; no hard cuts at all |
| Captions yellow rounded | house captions | this skill's yellow #ffe21a Baloo 2 ExtraBold (OFL, `fonts/`) |
| Sound pack | our own audio first | pack if given, else our library + synth |

## Gotchas (from the prompt + kit tests 2026-11-28)
- Thick brush outlines -> sticker art. Normal face proportions -> generic cartoon: exaggerate heads, shrink features.
- Long hatching is wrong: ticks, dots, dash rows only.
- Two characters with one silhouette get confused: change build, hat or hair.
- A beard/moustache covers a grin unless the smile is wider than the moustache (`mouth(w=)` > `moustache(w=)*0.65`).
- Tight close-ups hide hands and raised arms: pull wider whenever the body acts.
- A cut-out rig cannot turn a head or change a silhouette: every outline-changing pose needs its own drawn part.
- Whole drawing shimmers between expressions -> a part is not reseeded (seed strings must not include the expression for
  the skull, jaw, ears, hair).
- SVG clipPath ids must be unique per document (`clip()` numbers them; a duplicate id silently clips to the wrong shape -
  seen: teeth vanished in the joy/shock mouths).
- `blob()` smooths corners: give rectangles 6-8 points (corners doubled) if they must stay square.
- The kit's `hand()` is the weakest part (fingers read boxy); improve it per cast and check the nail rule.
- Unlit cards in a lit world: keep the card material unlit so flat fills stay flat; tint the whole card a little toward the
  shade tone only when the character stands in a set shadow (one multiply, no gradient).
- Finish pass at 2K takes ~0.33 s/frame; run it once at the end, test on `--frames 0:60` first.

## Worked example: "One Poet, Two Anthems" (first video with this skill, 2026-11-28, built overnight unattended)
Tagore wrote the anthems of India and Bangladesh; the Bangladesh one was written to stop Bengal splitting. 28 shots in six
places of one three.js map (veranda, map plaza, city street, village road, tree school, cricket ground), 4 rigged leads +
9 extras, 60 s, house narrator ca2b8a4d at 0.76. Files: `~/inkcel-southasia-short/` (SCRIPT, shots.json, MORNING.md, qa/),
code `elephants-bees/src/videos/inkcel1/` (cast/draw_cast.py, cast/draw_props.py, inkrig.ts, world.ts, story.ts, InkCel.tsx),
entry `src/inkcel1-entry.tsx`, stills `scripts/inkcel1-stills.mjs`. Reusable: `templates/inkrig.ts` (rig loader + extras).
Timings on the 16 GB Mac: cast (subagent) ~27 min, props/tiles 2 s, 2K raw render ~70 s for 1800 frames (30 fps, chunks of
300), finish_cel ~10 min, score + motion ~6 min.

### Recipes that worked first time
- **Cel world light:** `MeshToonMaterial` + a 2-texel gradient map (0 / 255, NearestFilter), `AmbientLight(0.42,0.42,0.66)*PI`
  + `DirectionalLight(0.66,0.6,0.42)*PI`, `gl.toneMapping = NoToneMapping`, `BasicShadowMap`: every surface is exactly lit
  tone (~palette) or blue-violet shade tone, shadows hard. Sun camera-relative (from upper-left, el ~42) so shadows always
  fall diagonally across the frame.
- **Ink-kit tiles beat photo textures:** facades (arched windows, louvres, balconies, cornice bands), masonry, dash-row grass,
  road ticks, pitch stripes, a stadium-crowd tile; all drawn with inkkit at 1024 px and tiled. The world ink pass (`ink.ts`
  colour #170b08, 4.2 px near) outlines the boxes, so plain boxes + an ink tile read as drawn architecture.
- **GLB trees/palms flat:** keep the leaf texture for its ALPHA only (`diffuseColor.a *= texture2D(map, vMapUv).a` in
  onBeforeCompile) on a toon material with a flat palette green: leaves stay flat, silhouettes stay modelled.
- **Prop pinned to a hand:** `Actor.attach(slot, ...)` parents a card to a joint (the viceroy's giant pen).
- **Place changes = sky-whips** (railball `e:"sky"` recipe: tilt to ~69 deg into pure sky, switch place at mid, tilt
  down, 0.6 s, CSS blur peaking mid) and same-place shot changes = 0.5 s glides centred on the shot change. Never 0.05 s
  key pairs: 17 of them scored 23 "hard cuts" on the first draft.
- **Shortening voice pauses after the picture is built:** cut the extra silence from the MIX only (warp.json), and map the
  picture through `toOld()` (0.7 s speed-ramp window round each cut); captions use the exact audio clock.

### Lessons (fix these before the first full render next time)
- **Motion gate failed hard on the first draft (70 % low seconds, mean 2.4):** a keyed cut-out pose plus breathing is a
  still image to `motion_check`. Build in from the start: continuous gesture swings on every lead (arms +-12 deg at 3-4 Hz,
  sway, nods), extras that sway/hop/alternate a-b, and a sideways arc of the lens inside every shot (parallax).
- **Two scorer metrics pull against each other:** `motion_check` (subject motion = flow left after removing the median)
  rises with lens parallax, while score_short's "% frames in real camera move" counts only parallax-free (affine) motion
  and FALLS with parallax and with static captions outside its 0.60-0.78 mask. Measured on this short: arc 0.30*d ->
  motion 5.30 / camera-move 27.8 (fail); arc 0.12*d -> 4.51 (fail) / ok; arc 0.20*d + a slow follow pan
  (look offset d*0.035*sin(1.6 t)) -> 5.07 PASS / 36.5 ok. Keep captions in the band and add pans, not bigger arcs.
- **Brightness/saturation:** cream walls + pale sky measured 0.72 mean brightness and 0.39 saturation (bands 0.53-0.69 /
  0.43-0.54). Light level ~0.9, a bluer sky and +0.2 saturation in the composer; dim the twist section for the 50-70 % dip.
- **Captions over faces/hands** (independent gate FAIL, 7 spots): this look gives the whole cast ONE skin, so
  `finish_cel.py --autocapy '#skin,#skin_dk,#skin_lt'` tests each chunk's box against the skin tones on the raw frame and
  moves it (0.70 -> 0.64 -> 0.76 -> 0.86 -> 0.40 -> 0.14). Keep it inside 0.60-0.78 when possible: top captions on 44
  chunks dropped score_short's "% frames in real camera move" from 35 to 28 (the scorer masks only 0.60-0.78).
  `--capy` ranges still win (hook at the top over an empty wall; end card 0.935 over a dark bottom bar).
- **End card layout:** the photo card must not sway over the TRUE STORY badge, and fact cards must start below the
  photo's credit line (photo 66vw tall from 12.5 %, fact cards from 68 %).
- **Raised arm over the face:** with continuous acting (+-19 deg) an arm keyed at [150, 40] swings across the head; key
  raised arms out to the side ([118-128, 4-22]) and pass `act: 0.6` for that shot.
- **A billboard next to a 3D desk** rotates into it as the lens orbits: keep cards >= half their width from set props.
- **Per-place light level** (`lightK` by location): shade under a big tree read 0.49-0.56 brightness (gate floor 0.58).
- **Finish grain inflates the file** (0.014 at crf 17 = 700 MB for 60 s at 2K): `--grain 0.009 --crf 20`.
- A gap in a ground-plane prop (the split map) reads as a road until a dark "chasm" plane sits under it.
- Library GLB `banyan_base` is only a stump; check every GLB in a still before staging round it.
- A flying card (pen, sheet) that ends within ~1 m of the lens fills the frame: clamp card paths away from the camera.
- Historical lead who died before later beats (Tagore d. 1941): keep him OUT of the 1950/1971 scenes; carry those beats
  with a recurring everyman (the postman) and the hero prop (the song sheet, the pen).
- Draw a near arm across the chest with a NEGATIVE lower-arm angle (clockwise = outward for the viewer-left arm).

## Files
- `scripts/inkkit.py` - ink line + the whole drawing kit (stroke, fine, blob, shade, clip, ticks, dots, dashrow, fur,
  stubble, cracks, masonry, planks, scroll, medallion, plaid, florals, glint, eye, bags, brow, teeth_row, mouth, nostrils,
  moustache, hand, Doc.save via rsvg-convert).
- `scripts/demo_sheet.py` - smoke test and pattern for a lead (6 heads, two hands, texture swatches).
- `scripts/finish_cel.py` - old-cartoon finish + captions on a rendered mp4.
- `scripts/lint_shots.py` - shot list checker (`"endcard": true` exempts the real-reference card from the length rules).
- `templates/inkrig.ts` - three.js rig loader for rig.json + extras.json (pose springs, blinks, continuous acting, attach).
- `fonts/Baloo2-ExtraBold.ttf` (OFL).
- Worked example: section above + project memory `inkcel-tagore-anthems-short.md`.
