# Article notes (condensed, own words)

Source: X article by Caesar (@caesarscales), "How To Make Viral 2.5D Stickman Animations With Claude (Free Kit Inside)".
Tweet https://x.com/caesarscales/status/2125199782557991411, article id 2124988895905624064. Fetched 2026-11-27 through the public
fxtwitter JSON API (the article body arrives as 104 text blocks; images and videos were not viewed).
Everything below is the author's claim. Provenance: **observed** that the article says it; **unverified** that it is true.

## Claimed background
- A cartoon short about an ancient jar reached 32M views: a bean-head character inside a 3D world telling a story.
- The channel posts about 6 of these a week, 100M views in 30 days, about 8M average.
- The author measured 20 of its most viewed videos, about 33,000 frames one by one.

## The look
Flat 2D characters; the world is mostly real 3D (houses, lamps, coins, smoke, paper), all with a thick ink outline that matches the
characters. The camera never stops, something is always happening, so eyes get no frame to rest on.

## Measured numbers (author's)
| Measure | Article value |
|---|---|
| Frames with something moving | 96.6 % |
| Dead frames (nothing moves) | 3.4 % |
| Frames with camera movement | 83.5 % |
| Hard cuts in the median video | 0 |
| Picture changes about every | 2.1 s |
| Something new starts about every | 1 s |
| Narration speed | ~3.67 words/s, almost no pauses |

Our own comparable measurements live in `retention-story-short/references/STUDY.md` and `references/data/bands.json`. The scorer's
camera-move metric counts parallax-free motion only, so 83.5 % and our band are different quantities.

## The 11 steps
1. Pick a story and write the script; Claude cross-references the kit's formula.
2. Voiceover: ElevenLabs key, credit cost stated first, ONE take; ffmpeg speeds it up a little and cuts silences without clipping a word.
3. Time every word with Whisper; everything else is timed to those word times.
4. Characters drawn with code on an HTML canvas (circles, lines, colours), every pose and expression saved as a flat cutout, a new cast every video, design sheet shown and approved before building.
5. Plan every frame in three.js: camera path and character positions per frame (three.js used only as the planner).
6. A Python script builds each set in Blender from simple shapes, with cartoon lighting and a dark outline; coins, sparks, confetti and a car are real 3D objects.
7. Blender renders with EEVEE on the user's GPU: camera placed per plan, cutouts dropped into the world, one image per frame.
8. Sound from free sites (Mixkit, Pixabay): each effect on the exact frame of its action, whooshes on camera moves, chimes on reveals, thuds and squeaks on actions; about 8 per 10 s, all under the voice.
9. Captions: Python turns Whisper word times into bold captions, one or two words at a time.
10. ffmpeg joins frames, adds a soft glow on faces, burns captions, mixes sound.
11. Steps 5, 7 and 10 run on the user's PC, not in Claude's cloud: Claude hands over a Windows `.bat` to double-click.

## The rulebook (8 printed; the kit is said to hold 55)
- Every clause gets a story action and a camera move; an unactable sentence is rewritten.
- The character does what the narrator says, on that word.
- Faces change expression every 0.3-0.8 s, eyes dart, mouths move on quoted lines.
- Faces stay pure white; lighting never turns a character orange or blue.
- Three or more characters on screen in at least a quarter of the frames.
- The background is always alive: water, smoke, birds, crowds.
- Only characters are 2D; everything else is real 3D.
- Every noun in the script gets a visual.
- Before rendering, a contact sheet of stills from every shot is reviewed (empty frame, face out of shot).

## The author's own caveats
- The kit cannot supply a new idea; model-suggested ideas are recycled and unoriginal, a good topic makes a good video.
- Some videos flop however good they look.
- Voice costs ElevenLabs credits; rendering needs a decent GPU.
- YouTube pushes down mass-produced repetitive content: change story and cast every time.

## Not read
The free kit at stickstyle.pages.dev (55 rules, study, hook formulas, character renderer and roster, Blender world builder, render `.bat`,
voice/timing/caption/QA tools) was not fetched. Its contents may differ from this summary.
