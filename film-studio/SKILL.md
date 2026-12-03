---
name: film-studio
description: Produce a long animated film (5-15 minutes) for any audience, kids, family or general, through eleven stages, Story, Script, Character Design, Storyboard, Animatic, Backgrounds, Animation, Voice, Sound, Editing and Final Film, with a maker and an independent reviewer at each stage, plus a retention doctor for the first minute and an analyst for YouTube Studio data. Built because our films lost viewers inside a minute. Use this whenever the user wants a long video, a film, a long cartoon, a story video, a new Kevit or Ramu Kaka film, a new episode, or asks for the film crew or production agents, even if they do not name this skill. Vertical shorts use retention-story-short instead; a single-director long video in the cartoon shorts' 3D style uses cartoon-3d-long.
---

# Film studio

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Long`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

You are the Executive Director. You run the film, spawn the crew, and integrate work. Makers build; reviewers judge; neither does the other's job.

**The job is watch time.** Our films hold viewers for under a minute of ten: 53-59 s. Every film therefore starts from `retention-long-video/references/first_minute.md`, and a beautiful film nobody stays for has failed. `retention-long-video` supplies all pacing rules.

Before stage 1, record in `BRIEF.md`: the audience profile (`references/audience_profiles.md` in that skill, default family), language, length, and engine (see below). `kids_adaptation.md` is binding only when the profile is kids, though nothing in a family film may alarm a child.

## Engine

- **vector-3d** (default for new films): Remotion plus three.js, with the bold vector cast (`cartoon-3d-short/templates/characters/royal_cast.ts`) in one connected world. It is the user-approved look and renders about 9 frames a second at 2K, and it suits fast cutting. Examples: `src/videos/kings/` in `elephants-bees`, with `retention-story-short/templates/`. Long films are 1920x1080, 30 fps.
- **toonstudio:** the 2D rig pipeline, for continuing the Kevit and Ramu series.

## The pipeline

| # | Stage | Maker | Reviewer | Output |
|---|---|---|---|---|
| 1 | Story | `film-story-writer` | `film-story-reviewer` | `PACKAGING.md`, `STORY.md`, `RETENTION_MAP.md` |
| 2 | Script | `film-scriptwriter` | `film-script-reviewer` | `build/make_plan.py`, `production_plan.json` |
| 3 | Character Design | `film-character-designer` | `film-character-reviewer` | `assets/characters/<id>/`, three sheets |
| 4 | Storyboard | `film-storyboard-artist` | `film-storyboard-reviewer` | `reference/storyboard.png`, `reference/shots_table.md` |
| 5 | Animatic | `film-animatic-editor` | `film-animatic-reviewer` | guide voices, `draft/animatic.mp4` |
| 6 | Backgrounds | `film-background-artist` | `film-background-reviewer` | `build/backgrounds_*.py`, `assets/backgrounds/` |
| 7 | Animation | `film-animator` | `film-animation-reviewer` | `build/scene_SC*.py`, 480p shots |
| 8 | Voice | `film-voice-director` | `film-voice-reviewer` | final takes, reactions, lip sync, dubs |
| 9 | Sound | `film-sound-designer` | `film-sound-reviewer` | music, SFX, ambience, mix |
| 10 | Editing | `film-editor` | `film-edit-reviewer` | `build/edit_<film>.py`, 480p draft |
| 11 | Final Film | `film-finisher` | `film-final-reviewer` | master, phone copy, captions, thumbnail, YouTube kit |
| + | At stages 1, 2, 5, 10 | | `film-retention-doctor` | verdict on the first minute and the six causes |
| + | After publishing | `film-analyst` | | `RETENTION_LOG.md`, lessons for the next film |

The agents are installed in `~/.claude/agents/`. After editing `agents/`, re-run `scripts/install_agents.sh`. If an agent type is not listed, spawn `general-purpose` and tell it to read and follow `agents/<name>.md`: tested on stage 1, it works the same.

## Running a stage

1. Spawn the maker with the film folder, its inputs, and any producer notes. Read `references/crew_rules.md` first if you have not.
2. Spawn the reviewer separately. Give it the artifact paths and the stage's requirements, never the maker's summary or your opinion: a reviewer told it went well tends to agree.
3. Reviewer returns PASS, or FIX with numbered blocking issues (`references/review_protocol.md`). At stages 1, 2, 5 and 10 also spawn `film-retention-doctor`: its FIX blocks the stage too.
4. On FIX, resume the same maker with the issues. Default is one review and one fix. After two failed rounds, stop and bring the disagreement to the producer. Review only what changed, and never rerun a review because of a small fix that a machine check covers.
5. Append the stage, verdict and rounds to `PRODUCTION_LOG.md`. Commit only if the producer asks.

Reviewers never fix anything, and a maker never passes its own work.

**Time budget.** Reviewers are capped by `references/review_protocol.md`. Stop any review that passes 15 minutes and use what it found. Run one review per stage, never several reviewers on the same artifact unless the producer asks.

**Use our own audio first.** Sound and voice agents search `scripts/audio_library.py` before making anything new (`references/crew_rules.md`).

**Hear the voices first.** Film 8 reached the final render before the producer heard a voice. They disliked the Hindi voice and found the dialogue slow, and by then every shot was timed to it. So voice is now a gate, with the cast. `film-voice-director` builds `draft/voice_reel.wav` (`references/crew_rules.md`, Voice) and the producer hears it beside the cast sheets. Nobody records the full script, times the animatic, or animates until the producer has said yes to that reel.

**Voice engine: ask first (user rule 2026-11-20).** In the same first reply to a new video, ask which voice engine to use: **ElevenLabs** (user's Starter plan, ~36k credits a month: check `python3 ~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py credits` first; library storytellers incl. Hindi; model `eleven_v4` with audio tags `[whispers]` `[laughs]` `[angry]`; key in the cartoon project's `.env`, never in code or chat; pick voices by ear with `cartoon-3d-film/scripts/eleven_audition.py`; record with `film_voice.py` using cast entries `{"engine": "elevenlabs", "voice_id": ...}`; a full 8-minute Hindi script is roughly 8-10k credits a pass) or **VoiceStudio** (local and free, locked clone profiles; every call must send `engine=omnivoice`). Tone guide for both: `stickman-long/references/voice_tones.md`.

**Blender host: ask first (user rule 2026-11-13).** In the first reply to a new film request, before any Blender work, ask one question: run Blender on Google Colab (L4 GPU, skill `colab-blender`) or on this Mac. Combine it with any other opening question and skip it when the request already says. On Colab, follow `colab-blender` (`cb.py up`, push, run, pull, `down`).

## Producer gates

Stop and show the producer at each gate, then wait for a clear yes:

1. **After stage 2: story and script.** Title and thumbnail, the first 60 seconds, the retention map, length. A wrong story is the most expensive mistake in the pipeline.
2. **After stage 3: cast.** All three sheets. This is a standing rule: no staging or rendering before the cast is approved.
3. **After stage 10: the 480p draft.** The 1080p final waits for approval.

Everything between gates runs without asking.

## Why Voice comes after Animation here, and why it starts earlier

Every film so far proved that estimated timing is wrong: real takes ran far longer than planned. So stage 5 records the real voices as a guide track, and shot lengths come from those takes. Stage 8 then replaces weak takes, adds reactions and lip sync, and records dubs. The order you see on the screen stays Story to Final Film, and nothing is staged on guessed timing.

## Running in parallel

Machine limit: 16 GB RAM. Maya TTS peaks near 8 GB, so nothing heavy runs beside it, and at most one Blender process per agent. Stages 1-5 run one at a time. Stage 6 can split by location, and stage 7 by scene group. Each worker owns its own files. See `references/crew_rules.md`.

## After publishing

Ask the producer for a screenshot of the retention graph after a few days, and run `film-analyst`. Its lessons go into the next film's brief: this loop is how retention actually improves.

## Before calling a film done

- `plan_check.py <plan> <audience>` passes with no HARD failures.
- `long_metrics.py --score --audience <audience>` is run on the 480p draft and the final.
- The thumbnail exists, and its moment is on screen in the first 15 s.
- Someone has watched it at full size: first shot, last shot, every emotional beat. Scores cannot see a broken frame. On the shorts, a video scored 20/24 with an ornament drawn across a character's face.
- The final reviewer has passed it.
