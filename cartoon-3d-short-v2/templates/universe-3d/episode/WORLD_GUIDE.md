# World build guide: __TITLE__ (universe-3d episode `__EP__`)

You are building animated 3D worlds for a vertical Short, procedurally in Blender 5.2 (EEVEE), Python only.
The owner's bar: original, maximalist, colourful, cinematic, never templated, not stickmen, humanoids or mascots.
Weak or generic scenes get redesigned.

## Read first
- `__VIDEOS__/docs/PREPRODUCTION.md`: sections B (characters), C (world bible), E (storyboard, your shots).
- `__VIDEOS__/docs/FACTCHECK.md`: what may and may not be shown.
- `__ROOT__/lib/core.py` (geometry, materials, eyes, lights, camera, text), `lib/cast.py` (existing characters and
  their `pose()`), `lib/anim.py`, `lib/type3d.py` (Word, Captions), `lib/fx.py` (Drift, Burst, Ring, Puffs, Twinkle,
  instance, hide_tree).
- `__ROOT__/episodes/__EP__/timeline.py` (shot windows, transitions, `T(line, word)`) and `voice/words.json`.
- Worked example of a finished episode, if present: `__ROOT__/episodes/ice_ship/worlds/boston.py` (animation, camera,
  captions) and `episodes/ice_ship/w1_boston.py` (its set).

## Module contract: `__ROOT__/episodes/__EP__/worlds/<name>.py`
See `worlds/hello.py`: a `RENDER` dict and a `class World` with `__init__` (build) and `frame(t)` (place everything,
then shoot).
- `frame(t)` is STATELESS, a pure function of film time: frames render in any order. No accumulation, no per-frame
  `random()`.
- It must work about 0.2 s outside your shot (transition overlap). Characters and sets face -Y; camera at negative y.
- Do NOT edit `lib/*`, `timeline.py`, `render.py`, `assemble.py` or other people's worlds. Put helpers in your own
  module. If you find a real bug in shared code, report it.

## Render and check (other agents may be rendering too)
```
cd __ROOT__
__SKILL__/scripts/universe/stills.sh episodes/__EP__ "<world> 8.0,8.6,9.3"     # 50 %, 16 samples, contact sheet
__SKILL__/scripts/universe/world_motion.sh episodes/__EP__ <world>             # small full-length pass + motion gate
```
Look at the sheet with the Read tool, criticise it honestly, fix, repeat. Time one frame at final quality with
`PCT=100 SAMPLES=48 __SKILL__/scripts/universe/stills.sh episodes/__EP__ "<world> 8.0"`: keep the FRAME seconds
under about 10. Do NOT render whole sequences at full size.
Delete nothing outside your own module; leave rendered files in place.
"Error: Not freed memory blocks" at exit is harmless. Materials are cached by name (use unique names).

## The bar for every shot
- Every spoken line has a typography action tied to its word time (`T(line, word)`), and the camera reacts to the
  words. Words are solid 3D: world-placed `Word` objects the camera moves past or through, or `Captions` (camera
  anchored, pixels in a 1080x1920 frame, kept inside x 80-940, y 260-1450). Hard swap on the spoken word. Let a word
  behave like its meaning (slam, shatter, melt, grow, saw, stack...).
- Caption words are the narration's words, in the narration's order, none dropped or added.
- Something new on screen at least every 1.5 s. Characters act: squash and stretch, anticipation, blinks, reactions,
  floating part trailing (`lag`).
- LARGE-AREA SUBJECT MOTION in every second: big things travel, fall, rise, pour, swing, crowd past, water heaves.
  The motion gate removes camera movement, so arcs, rolls and pushes alone do not pass. Plan it before building and
  check it with `world_motion.sh` early, not at the end.
- Three depth layers (foreground occluder, hero midground, busy far ground); six or more living extras in wide shots.
- One dominant colour pair per world. Key light, coloured rims, practicals and contact shadows; characters sit in the
  light.
- Hero readable on a phone: the lead's head at least 1/5 of frame width in close moments.
- The first and last 0.3 s compose well for the transition in `timeline.TRANS` (arch and iris open from the centre).

## Defects an independent reviewer caught before (check yours for each)
A word cut by the frame edge or safe zone; a character covering a caption or a label; a place label off frame; a
decoration that reads as a missing-font glyph; an empty or blank prop passing through frame; a figure or reveal
appearing before its line; text still unreadable when the transition starts; the frame filled by one flat colour
(camera flew through a letter); a flat clip-art looking figure.

## Facts and care
- No invented numbers, dates, quotes or events. Follow FACTCHECK.md.
- Real people: faceless, dignified silhouettes or clearly stylised characters, never an invented likeness. Real
  communities and places drawn with the same care and charm as everything else. No caricature, no religious imagery
  as gags.
- India maps use an official outline with its shape unmodified, e.g. DataMeet (CC BY 4.0, credit it).
- No downloads from the internet, no API keys, nothing uploaded or published.

## Report back
Files you wrote, sheet paths of your final stills, motion numbers, measured full-size seconds per frame, anything
weak you could not fix.
