---
name: cartoon-3d-film
description: Turn a supplied screenplay (scenes, characters, dialogue, any language, Hindi included) into a 5-10 minute landscape (16:9) animated story film in the house look of our viral cartoon shorts - bold rigged vector characters living in a lit three.js world, every character with its own locked VoiceStudio voice and lip-sync, automatic shot/reverse-shot coverage from the dialogue, captions, an original score and sound, rendered with Remotion in resumable chunks. Use this whenever the user pastes or attaches a story script, screenplay, scene list or dialogue and wants it made into a video, says "make a film / long video from this story", "animate this script", "test with this story", wants a kids or family story film with talking characters "like the Howrah / Kolkata short but long", or a Hindi story video with character voices, even if they do not name this skill. A narrator-led true-facts long video with no supplied script uses cartoon-3d-long; vertical shorts use cartoon-3d-short with retention-story-short; Kevit and Ramu series films or a request for the film crew use film-studio.
---

# Cartoon 3D film (from a supplied screenplay)

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Long`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Proven on **"Gaon ki bus ka anokha safar"** (2026-11-10/11): the user's Hindi screenplay, 12 scenes, 12 voiced roles, 100 takes,
6:40 at 1080p. Film folder `~/gaon-ki-bus-film/`, code `templates/busfilm/` (a copy of `src/videos/busfilm/` in the Remotion project).

The user brings the story. The job is to stage it faithfully in the house look and keep it moving. This differs from
`cartoon-3d-long` in three ways: the script is given (no trend research, no fact table), the film is carried by dialogue between
many characters, and scenes play in places with blocking (who sits where) rather than along one travelling camera.

Read when you reach them: `references/directing.md` (the engine, blocking, cameras, review loop - read before step 6),
`cartoon-3d-short/SKILL.md` (look values, VoiceStudio and render gotchas), `retention-story-short/references/character_design.md`
and `lit_world.md`, `retention-long-video/references/first_minute.md`. Standing user rules apply: bold saturated story-built cast
shown for approval, crowded backgrounds, captions on, a real tune under the voice, our own audio first, nothing committed unless asked.

`PY=~/.cache/retention-short-venv/bin/python`  `S=~/.claude/skills/cartoon-3d-film/scripts`  Film folder `~/<slug>-film/`.
Code in `<remotion project>/src/videos/<name>/` with its own entry file (`src/<name>-entry.tsx`): another session can be
mid-build in the same project and break the shared bundle.

## Pipeline

**Voice engine: ask first (user rule 2026-11-20).** In the same first reply to a new video, ask which voice engine to use: **ElevenLabs** (user's Starter plan, ~36k credits a month: check `python3 ~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py credits` first; library storytellers incl. Hindi; model `eleven_v4` with audio tags `[whispers]` `[laughs]` `[angry]`; key in the cartoon project's `.env`, never in code or chat; pick voices by ear with `cartoon-3d-film/scripts/eleven_audition.py`; record with `film_voice.py` using cast entries `{"engine": "elevenlabs", "voice_id": ...}`; a full 8-minute Hindi script is roughly 8-10k credits a pass) or **VoiceStudio** (local and free, locked clone profiles; every call must send `engine=omnivoice`). Tone guide for both: `stickman-long/references/voice_tones.md`.

**Blender host: ask first (user rule 2026-11-13).** In the first reply to a new film request, before any Blender work, ask one question: run Blender on Google Colab (L4 GPU, skill `colab-blender`) or on this Mac. Combine it with any other opening question and skip it when the request already says. On Colab, follow `colab-blender` (`cb.py up`, push, run, pull, `down`).

0. **Intake.** Save the user's text untouched as `source_script.md`.
   `$PY $S/parse_screenplay.py source_script.md parsed --roles roles.json` writes `parsed/script.txt` and lists every speaker; fill
   `roles.json` (source name -> ROLE id, merging spellings) and run again. It prints lines, words and speech-only minutes.
   Keep the user's dialogue. Splitting a long line into two takes is fine; anything that changes the story is the user's call.
1. **Plan** (`PLAN.md`): places on ONE map so vehicles and cameras really travel (the bus film: one straight road, every set at a
   journey distance S); the hero object and whether scenes play inside it; main roles, speaking extras, background extras,
   animals, props; the first minute. Estimate length honestly: speech at the measured pace plus about 70 % again for action.
   The bus script claimed 9-10 minutes and held 3.6 minutes of speech; it made a 6:40 film. Say so at the gate, do not pad.
2. **Cast.** Extend `cast.ts` (LOOKS on the skeletal rig; one hue per main character). Render four sheets (main cast, acting poses
   from real story moments, speaking extras and animals, background extras), build the hero object and one or two sets, and render
   five or six in-scene frames including an interior.
3. **Voices.** `$PY $S/voice_audition.py voices/cands.json voices --lang hi --prefix "<Film>"`: two candidates per main role, each
   locked as a clone and heard on a real line; `$PY $S/voice_reel.py voices pics.json voice_reel.mp4 --tempo-sample ROLE:A,...`
   builds the reel (role picture, name and letter on screen). Minor roles get one design each, locked the same way, after the gate.
4. **The one approval gate.** Show together: the four sheets, the in-scene frames, the voice reel with your pick per role and the
   measurement behind it, the running-time estimate. Wait for a yes. Everything after runs without asking.
   If the yes names no voices, ask once for the picks, role by role, before recording: voices are chosen by ear, and pitch in Hz
   does not predict the choice. On the bus film "looks good" was taken as agreement with the recommended voices; after watching, the
   producer changed four of five roles to the other candidate and the film was recorded and rendered twice.
5. **Directing script and recording.** Build `script.txt` with a small script like `templates/make_script.py`: the parsed
   dialogue interleaved with `@ seconds id: action` lines (ids are what cameras and sounds key on).
   `$PY $S/film_voice.py script.txt voices/cast.json voice --lang hi` records every take, checks it by speech recognition
   (retries with new seeds), flags lines more than 3 semitones off their speaker, and writes `voice.wav`, stems,
   `timeline.json` and `captions.json`. Re-roll flags with `--only 47,86 --bump 2`. Emotions per line (2026-11-20):
   `ROLE (angry|whisper|slow): text` with `"moods"` in cast.json (angry = an emotion-paired clone + `position_temperature`,
   whisper = same voice whisperized, slow = speed down and pauses kept) and inline `[laughter]`, `[pause 700ms]`,
   `[surprise-ah]`, `[sigh]` (never captioned); measured guide in `stickman-long/references/voice_tones.md`. Every call
   forces `engine=omnivoice` (the app's active engine can be Kokoro, which ignores clones). Then
   `$PY $S/lipsync.py voice <src>/mouth.json` and copy `timeline.json` + `captions.json` into the code folder.
   Recording 100 Hindi takes took about 25 minutes, most of it speech recognition: stage on a provisional timeline meanwhile.
6. **Direct.** Copy `templates/busfilm/` and `templates/project/` into the Remotion project. Keep `film.ts`, `Stage.tsx`, `rig.ts`,
   `actors.ts`, `crowd.ts`, `ink.ts`, `kit.ts`; rewrite `cast.ts` looks, the world file and `scenes.ts`. Follow
   `references/directing.md`. Review every scene with `scripts/busfilm-review.sh <scenes>` until no frame has a blocked speaker.
7. **Sound.** Adapt `templates/audio/bus_audio.py`: five moods of one theme keyed to scenes and actions, a cue for every action,
   laughs / gasps / cheers / rain / murmur from our audio library, engine and weather beds, per-phrase ducking. Target -14 LUFS,
   every phrase about 10 dB over the bed.
8. **Render.** `$PY $S/render_long.py --project . --entry src/<name>-entry.tsx --comp <Film> --frames N --out out/<name>/final/film.mp4`.
   N is `frames` in the timeline.json that sits in the code folder (read it, do not remember it: after a re-roll the film was
   four frames shorter and the last chunk failed on the old number). The bus film rendered at about 1.3 minutes per 30 s chunk. A fix only needs the affected chunk deleted and the command re-run.
   Mux: `ffmpeg -i film.mp4 -i audio/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -shortest out.mp4`.
9. **Check and deliver.** Tile two frames a second from every chunk (`ffmpeg -vf "fps=2,scale=320:-1,tile=10x6"`), look at each
   sheet, then at full size: first frame, each scene start, the reveal, the last frame. Deliver the master, a share copy under
   30 MB through SendUserFile, `YOUTUBE.md` with real chapter times, what was checked and what is weak. Update memory.

## What a dialogue film needs that a narrated short does not

**Backs of heads.** Cards are flat, but `pose.back` (set by the engine from each actor's `dir`) redraws the head as hair with no
face. That gives over-the-shoulder shots, people walking away and a crowd seen from behind. Bodies still show their front, so
keep a back view cropped above the chest or behind a seat.

**An interior set is built round the cast, not round reality.**
- Build it 1.2x life size (`K` in `Stage.tsx`): heads are half a metre wide and two do not fit a real double seat.
- A window pillar behind every seat row, grille bars and sill below chin height (sill at floor + 0.8), seat backs under the shoulders.
- Children sit 0.22 m higher (`seatPos`); a child standing in the aisle disappears, so stand them on the seat.
- Leave the two front rows on the heroes' side empty: that is where their cameras stand.
- A cabin point light (intensity about 5) or faces go grey under the roof.
- Coplanar faces (a dashboard against the front wall, a band against a panel) shimmer as a chequer pattern: keep 3 cm between them.
- No hanging decoration near the windscreen: seen from the driver camera a garland became a row of giant balls.

**Bus-space coordinates.** Anyone riding is placed in vehicle-local metres (`space: "bus"`), so blocking works wherever the
vehicle is. `seatPos`, `standPos`, `headOf`, `aim` do the arithmetic; aim close-ups at `headOf`, never at a guessed height.

**Screen direction.** Decide travel direction and home camera side once. The door is on the left (Indian traffic) and the story
needs boarding, so the home camera is on the door side and the bus crosses the screen right to left in every exterior.

**Voices.**
- A design voice can come back as noise, and a clone of that is noise for the whole film: `voice_audition.py` checks the
  reference by speech recognition and re-rolls (3 of 11 first takes were noise; seed 42 failed most).
- Hindi takes run 3.6-5.0 words a second: do not apply tempo 1.15 by habit; the producer hears both in the reel.
- A two-word question pitches up as much as 7 semitones. Write `caption text || spoken text` in `script.txt` to have the voice
  read it as a statement ("क्या सुना? || क्या सुना।").
- A clone can still drift line to line (Dadi: 175-300 Hz). Re-roll twice, then accept and say so; measurements are not ears.
- Check Hindi with Whisper `large-v3-turbo` and lenient Devanagari matching. Captions come from the script text, not from recognition.
- Laughs and gasps come from the audio library, not from the voice engine.

**Continuity the script will not tell you.** Read for objects that change hands. Munni holds Sheru's collar, so the puppy is
drawn without it until she has him back. Nobody hands over a prop unless a scene shows it.

**Text in pictures.** Devanagari on signs and captions draws correctly with the font stack in `signTex` / `BusFilm.tsx`
(`'Kohinoor Devanagari', 'Devanagari MT', ...`); check each sign in a still.

## Files
| Path | What |
|---|---|
| `scripts/parse_screenplay.py` | Markdown screenplay -> `script.txt` + `roles.json`, with line, word and length counts |
| `scripts/voice_audition.py`, `voice_reel.py` | auditions with reference check and locking; the reel video for the gate |
| `scripts/film_voice.py` | records every take, checks words and pitch, builds `voice.wav`, stems, `timeline.json`, `captions.json` |
| `scripts/lipsync.py`, `render_long.py` | mouth curves per speaker; chunked resumable render |
| `templates/make_script.py`, `script.txt` | how the directing script was built, and the result |
| `templates/busfilm/` | `film.ts` (engine), `Stage.tsx` (world + actors + post), `scenes.ts` (12 scenes), `cast.ts`, `rig.ts` (`sit`, `back`), `bworld.ts`, `crowd.ts`, sheets and dev shots |
| `templates/project/` | entry file, stills / sheets / world scripts, `busfilm-review.sh`, `sheet.py` |
| `templates/audio/` | `bus_audio.py` (score, cues, beds, mix) with its dsp, instruments and sound-generator modules |
| `references/directing.md` | the engine in detail: Ctx, blocking, `dir`, cameras, sight lines, journey, review loop |
