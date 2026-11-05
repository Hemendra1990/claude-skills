# Picture and sound targets (what `cartoon-3d-short` should change)

Numbers are medians over the 20 references. "Ours" = the last 4 delivered shorts (goat, lemon, calf, whale), same tools.

## Camera: the largest gap
Ours cuts 34 times a video. The reference cuts about twice. New places are reached by moving through space, so the eye is never reset.
- Link beats with continuous moves: crane over a wall, tilt from sky to ground, follow a thrown object, push through a window or a hole,
  drop through a floor into a cutaway. Vertical moves outnumber horizontal about 2.5:1 (ours too, so keep that).
- Keep about 40 % of frames in a real move and about 4.6 moves per 10 s. Slow creeping alone does not count: ours creeps 69 % of the time and truly
  moves only 12 %.
- If two places cannot be connected, use a dissolve of 6-8 frames, or a whip through an object. Use a hard cut only as a deliberate gag punctuation.
- Implementation: in story.ts, join neighbouring shots into one `CAMS` path; place the two sets close in the world, or hide the switch behind a passing
  foreground object. `XFADE` stays for the rare place jump, at 6 f (ours runs 10 f).

## Picture density
Frame-to-frame change is 13.8 against our 5.9, with captions masked out, so captions do not explain it. Beyond the camera, it comes from character performance:
- Characters almost never stand still: frequent pose and expression changes with squash and stretch; head tilts count (not measured as a rate; see `sheets/`).
- Every sentence is shown literally. If the voice says "a gallon of white", a gallon of white is on screen.

## Recurring devices
- **One hero object per video**, visible from the first frame to the last: the viewer tracks it like a character.
- **In-world readable props** carrying the joke: a sign, a certificate, a newspaper, a scoreboard. Up close and legible.
- **The mechanism view** at the reveal: cross-section, x-ray, blueprint, opening the machine. It changes the visual grammar exactly when the explanation starts.

## Colour and light
Mean brightness 0.64 (ours 0.76) and line density 0.082 (ours 0.052): ours is paler and emptier. Add real darks (shadow pools, window light, night) and more drawn detail.
Light follows the story, but less rigidly than the averages suggest:
- 14 of 20 dim at 50-70 %, by about 0.05 (ours: 2 of 4). Treat this as the default for the worst moment.
- 8 of 20 also swing cool there, then warm again as the reveal lands (ours: 0 of 4). A strong option, not a law.
Set these in `SHOTS` light keys before staging. One saturated accent per scene against a complementary field (pink on teal, orange on blue) is a visual habit from the sheets, not a measurement.

## Sound
| Metric | Reference | Ours | Action |
|---|---|---|---|
| Loudness | -14.1 LUFS, LRA 2.1 | -14.0, LRA 1.5 | Level matched. Ours is slightly over-compressed: ease the compressor so LRA reaches about 2. |
| First word | 0.0 s | 0.0 s | Keep. |
| After last word | 0.33 s | 1.49 s | (The scorer reads 0.12 and 1.27 because it uses voice energy, not word timings.) Cut the picture about 0.3 s after the last word. This replaces the "visual button after the voice ends" advice in the base skill. |
| Voiced time | 95 % | 88 % | Tighten: fewer pauses, no breath lines. |
| Word gaps > 100 ms | 24 | 39 | Same. |
| Voice pitch | about 196 Hz | about 88 Hz | One octave lower. The biggest audible gap; see the narrator section in SKILL.md. Pitch range is similar (12 vs 8-13 semitones), so ours is low, not monotone. |
| Voice brightness | 1793 Hz | 1159 Hz | Follows from pitch; a gentle lift of 2-5 kHz helps on phones. |
| Music + SFX level | -36 LUFS | -31 LUFS | Reference bed is about 19 LU under the voice. Now the default (`SFX_DB -9`, `MUSIC_TRIM -1`, punch ducks removed). |
| Bed level over time | flat | 3.5 ducks/drops per video | Reference bed almost never dips. Duck less, keep it steady. |
| Bed transients in first 3 s | 3 | 1.5 | Put 2-3 sound events in the hook. |

Music: quiet, tonal, mostly minor (D minor in 11 of 20, E minor in 4), roughly 95-125 BPM. Two videos may share a track (chroma correlation 0.73 against a median
0.32), so a small reusable library is plausibly enough. Keep ours original.
SFX sync: bed transients line up with fast camera moves only slightly above chance (20 % vs 14 %), so do not hit-sync every move. Tie sounds to on-screen actions.

## Captions
White heavy rounded sans, thick black stroke with soft shadow, centred horizontally, centre at about 70 % of height, 1-2 words at a time, swapped on each word,
cap height about 3-4 % of frame height (measured from one frame). 20 of 20 references use them.

## If you borrow character habits
The reference cast is egg heads on stick limbs. The user rejected that for this channel, so keep ToonStudio and take only the habits that are design-independent:
one strong outfit colour, one identity prop or hat, an oversized face in close-ups, thick readable outline, big pose changes.
