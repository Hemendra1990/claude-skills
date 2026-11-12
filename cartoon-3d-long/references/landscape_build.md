# Building a 5-10 minute landscape video

Start from `templates/vector3d/` (the hedge short's code: lit world, rigged vector cast, billboard crowds, thorn hero object,
travel sets, pour, time-lapse light) and `templates/vector3d/LongVideo.tsx` (the 16:9 main composition). The Remotion project is
`/Volumes/Learning/KevitChannel2DAnimation/elephants-bees`: copy to `src/videos/<name>/`, rename, register in `src/Root.tsx` at
1920 x 1080, 30 fps. Final at 1080p (`--scale 1`); 1440p (`--scale 1.3333333333333333`) only if asked, it doubles render time.

## Framing in 16:9
- Camera keys give a vertical fov: 36-46 in landscape (46-62 was portrait).
- Horizontal half-width is about 0.65 x distance at fov 40 (portrait was 0.29 x at fov 52): two people 3 m apart fit from 3 m away.
  Use the width: two-shots, a speaker and a listener, a crowd stretching sideways, travel along a line.
- Rule of thirds: the speaker on a third line, looking into the open side.
- Captions are lower-third phrases (84 % height): keep faces above 75 %. Character lines are tinted with the speaker's colour.
- Chapter card top-left for 2 s at each chapter start (from `chapters.json` and `chapter_titles.json`); nothing else covers the frame.
- Every frame stays crowded (standing rule): six or more extras behind wide and medium shots, two or more behind close-ups.
  Landscape shows more ground, so dress the sides of the frame too.

## Code organisation (a 60 s short's story.ts was 300 lines; a long video is 8x that)
- `world.ts`: one connected world with a place per chapter, plus far sets (z = 3000, 6000 ...) for travel and flashbacks. Hide far
  sets unless the camera is near; move the sky dome to the camera every frame.
- `story/chN.ts`: one module per chapter exporting its camera keys, cast function and light keys with frames relative to its
  beats; `story.ts` routes each frame to its chapter. Chapters can then be built, checked and fixed one at a time.
- Live rigged actors are canvases redrawn every frame: keep about 30 or fewer; crowds beyond that are billboard instancing
  (`world.crowd` pattern). Reuse actor ids across chapters with new looks per chapter if needed.
- Joins: continuous camera inside a chapter; between chapters a whip, a sky cut (tilt up, cut, tilt down) or a match on movement.
  Each hidden cut counts as a hard cut for the scorer; a few per chapter are fine in a long video.

## Pace
Target 20+ new pictures a minute (general audience) and no shot over 8 s: plan_check.py enforces it. A new picture can be a
camera move to a new subject, a big pose or expression change, a prop event, an insert. The long-video reference holds the camera
still more than we do and changes poses hugely on each beat; our user likes moving scenes, so do both: keep the camera travelling and
swap poses on beats (`mix()` between poses over 4-6 frames so close-ups do not pop).

## Checks while building
- Stills per beat: `node scripts/viking-stills.mjs OUT frames 0.5 <Comp>` (copy `templates/vector3d/viking-stills.mjs` into the
  project's `scripts/` if missing). Look at each at full size: subject in frame and matching its line, no half-faces at frame edges,
  no caption on a face, no prop in front of the lens, crowd present.
- Build and check one chapter at a time, then render a 0.4-scale preview of the first minute and watch it. This is a self-check, not
  a gate.

## Sound
`templates/audio/hedge_audio.py` is the one-file score + SFX + mix. For a long video: a theme per chapter (same tune, different
instrument and energy), music about 12 LU under the voice between words, per-word ducking, a sound for every action. Search our
library first: `python3 ~/.claude/skills/film-studio/scripts/audio_library.py <words>`. Mix to -14 LUFS, true peak -1 dBTP,
and pass the character stems so their lines duck the bed like narration.

## Render, score, fix
```
PY=~/.cache/retention-short-venv/bin/python; S=~/.claude/skills/cartoon-3d-long/scripts
$PY $S/render_long.py --project /Volumes/Learning/KevitChannel2DAnimation/elephants-bees --comp <Comp> --frames <TOTAL> \
    --out ~/<video>/<Title>_1080p.mp4 --audio ~/<video>/audio/mix.wav --chunk 900 --scale 1 --concurrency 3
```
Bundles once, renders 30 s chunks (resumable: finished chunks are kept), joins without re-encoding, muxes the mix. Expect about
5-7 minutes of render per minute of video at 1080p. To fix a shot after the final, delete only the chunks that contain it and re-run.
Then `$PY ~/.claude/skills/retention-long-video/scripts/long_metrics.py --score final.mp4 --audience general` and the full-size
frame check (first shot, last shot, each chapter start, the set piece).
