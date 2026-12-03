---
name: cartoon-3d-long
description: Make a 5-10 minute landscape (16:9) cartoon story video in the same house style as the cartoon-3d-short shorts - bold rigged vector characters in a lit three.js world, the locked VoiceStudio narrator plus locked character voices with lip-sync, every spoken line shown literally, crowded backgrounds, chapters - rendered with Remotion in resumable chunks. Built 2026-11-09 from the hedge short ("Why 14,000 Men Guarded a Hedge") at the user's request. Use this whenever the user wants a long video, a 5-10 or 10 minute version, a YouTube long-form video, a full story video or documentary in the style of our cartoon shorts or "like the hedge / viking / bridge short but long", a long history or science story with cartoon characters in 3D, or says "cartoon long", "long cartoon 3d", or "make it a long video" about a short's topic, even if they do not name this skill. Vertical shorts use cartoon-3d-short with retention-story-short; the Kevit and Ramu series, ToonStudio films, or a request for the film crew use film-studio.
---

# Cartoon 3D long video

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Long`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

The shorts pipeline (`cartoon-3d-short` + `retention-story-short`) scaled to 5-10 minutes in landscape. Same look, same voice, same
standards; what changes is structure (chapters and an open-question chain), voices (characters speak, with lip-sync), framing
(16:9), code size (a module per chapter) and render length (chunked, resumable).

Read these first, in this order, then follow the pipeline below:
1. `retention-long-video/references/first_minute.md`: our long films lose viewers inside the first minute; it outranks everything.
2. `references/story_structure.md`: chapters, the question chain, narrator vs character lines, plan.json.
3. `retention-story-short/references/literal_visuals.md`: every line gets a literal moving picture (user rule 2026-11-09), with the
   billboard-crowd, time-lapse, hero-object, low-angle, travel and pour recipes.
4. `references/voices.md` and `references/landscape_build.md` when you reach those steps.

`cartoon-3d-short` stays the source for the look values, fact rules, VoiceStudio gotchas and render gotchas; this skill only
overrides what long form changes.

## Standing user rules (inherited)
- English by default (VoiceStudio narrator `ca2b8a4d`); Hindi only when asked.
- Our own stories, characters and voices. Jokes are researched real facts; real people get no invented quotes or actions.
- Bold, saturated, story-built vector cast (the approved house style), shown for approval before building.
- Every shot crowded: extras and set dressing in depth.
- The lit three.js world look (real sun shadows, N8AO, navy ink, bloom).
- Every spoken line shown literally, and the hero object built to look like its name.
- A real tune about 12 LU under the voice (audible on a phone), a sound for every action, our own audio library first.
- Captions on (lower-third phrases in landscape).
- Live internet research first: the topic answers what is working this week.

## Pipeline
`PY=~/.cache/retention-short-venv/bin/python`  `S=~/.claude/skills/cartoon-3d-long/scripts`  Video folder: `~/<slug>-long/`.

**Voice engine: ask first (user rule 2026-11-20).** In the same first reply to a new video, ask which voice engine to use: **ElevenLabs** (user's Starter plan, ~36k credits a month: check `python3 ~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py credits` first; library storytellers incl. Hindi; model `eleven_v4` with audio tags `[whispers]` `[laughs]` `[angry]`; key in the cartoon project's `.env`, never in code or chat; pick voices by ear with `cartoon-3d-film/scripts/eleven_audition.py`; record with `film_voice.py` using cast entries `{"engine": "elevenlabs", "voice_id": ...}`; a full 8-minute Hindi script is roughly 8-10k credits a pass) or **VoiceStudio** (local and free, locked clone profiles; every call must send `engine=omnivoice`). Tone guide for both: `stickman-long/references/voice_tones.md`.

**Blender host: ask first (user rule 2026-11-13).** In the first reply to a new long video request, before any Blender work, ask one question: run Blender on Google Colab (L4 GPU, skill `colab-blender`) or on this Mac. Combine it with any other opening question and skip it when the request already says. On Colab, follow `colab-blender` (`cb.py up`, push, run, pull, `down`).

0. **Trend research and topic.** As `cartoon-3d-short` step 0 (YouTube this-week search via Playwright, `templates/research/yt_trends.js`
   in that skill), adding long-form queries and checking which shorts topics have long versions doing well. A long topic needs 5-8
   escalating true episodes, a person with a hidden reason, and a payoff. Search the topic on YouTube to find an unused angle.
1. **Facts.** 30-60 numbered facts, each on two independent pages, in `SCRIPT.md` with sources and a "Not used" list.
2. **Packaging and first minute.** Title, thumbnail picture, and the first 60 s of script, from `first_minute.md`.
3. **Chapters, retention map, script.** `references/story_structure.md`. `script.txt` with `# CHAPTER n: title` and `SPEAKER:` lines;
   `YOUTUBE.md` (title, description with chapter timestamps filled in after the voice, thumbnail prompt, pinned comment).
4. **Cast and voices to approve.** Design the cast (`retention-story-short/references/character_design.md`; three sheets incl.
   in-scene frames, extras included), audition each character voice (`make_character_voice.py audition`), record the first minute
   with the narrator (`voice_cast.py` on a first-minute script).
5. **Approval gate (the only one).** Show the producer, together: title + thumbnail idea, the chapter outline and first-minute
   script, the three cast sheets, the first-minute narration and the character auditions. Wait for a clear yes; change what they ask
   and show again. Nothing is built or recorded in full before this yes. Everything after runs without asking.
6. **Voice.** Lock the chosen voices (`make_character_voice.py lock`), record the full script (`voice_cast.py`), re-roll every
   flagged line, then `lipsync.py` and `gen_timeline_long.py` (beats keyed to phrases, captions, chapter frames).
7. **Shot plan.** `plan.json` from the real timings, one literal picture per line, then `$PY $S/plan_check.py plan.json general`
   and fix every HARD failure before building.
8. **Build, chapter by chapter.** `references/landscape_build.md`: copy `templates/vector3d/` into the Remotion project, 16:9
   composition (`LongVideo.tsx`), one story module per chapter, stills per beat checked at full size, a 0.4-scale preview of the first
   minute watched before going on.
9. **Sound.** `templates/audio/hedge_audio.py` adapted: theme per chapter, SFX on every action, character stems ducked like the narrator.
10. **Render.** `render_long.py` at 1080p in 30 s chunks (resumable; re-render only chunks with fixes). Then
    `long_metrics.py --score --audience general` and the full-size frame check (first shot, last shot, each chapter start, set piece).
11. **Deliver.** The 1080p master path, a 720p copy of the first two minutes under 30 MB through SendUserFile (larger files do not
    reach the user's phone), YOUTUBE.md with real chapter timestamps, scores with their misses explained. Update memory with the
    video's notes and lessons, and add any reusable code back to `templates/`.

## Budgets
- Voice: about 3.3-3.8 words a second while speaking, 85 %+ of time voiced; 8 min is about 1,400-1,700 words.
- Pictures: 20+ per minute, none over 8 s, 12+ in the first 30 s (plan_check.py).
- Live rigged actors: about 30; crowds beyond that as billboard instancing.
- Render: estimated 5-7 minutes per minute of video at 1080p (from the hedge short's 2K render); run it in the background and use
  the wait for the YouTube kit.
- Machine: 16 GB RAM. One Remotion render at a time, concurrency 3 (4 crashed Chromium on a heavy scene).

## Gotchas carried from the shorts (details in cartoon-3d-short and retention-story-short)
- One `/generate` call per line; a long single take drops sentences. Squeezing pauses can garble a word: the word check runs on the
  squeezed take. A word-perfect line can still be a different-sounding speaker: re-roll pitch-flagged lines.
- Captions must never sit on a face; extras close to a moving camera become half-faces at the frame edge.
- A card standing within about 2 m of a wall or hedge gets its head buried in it.
- Far sets render against black unless the sky dome follows the camera.
- Render with `TEMP`/`TMP` on the big drive (`render_long.py` does); Remotion bundles fill the system drive otherwise.
- Remotion writes a silent audio track: mux with `-map 0:v:0 -map 1:a:0` (`render_long.py` does).

## Files
| Path | What |
|---|---|
| `scripts/make_character_voice.py` | audition a designed character voice, then lock it as a clone profile in `voices/cast.json` |
| `scripts/voice_cast.py` | record a multi-speaker script line by line with word checks, pitch checks, stems, words/lines/chapters json |
| `scripts/lipsync.py` | per-speaker mouth-open curve per frame for the rig |
| `scripts/gen_timeline_long.py` | beats keyed to phrases, lower-third captions with speaker, chapter frames |
| `scripts/plan_check.py` | retention and literal-picture checks on plan.json before building |
| `scripts/render_long.py` | bundle once, chunked resumable render, lossless join, audio mux |
| `templates/vector3d/` | the hedge short's working code (world, cast, rig, actors, story, crowd, thorns, travel sets) + `LongVideo.tsx` (16:9) |
| `templates/audio/` | the hedge short's score + SFX + mix pipeline |
