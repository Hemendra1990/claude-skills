---
name: ceaser-shorts-video
description: Make a vertical viral short in the "2.5D stickman" style from Caesar's X article "How To Make Viral 2.5D Stickman Animations With Claude" (flat 2D bean-head characters acting inside a thick-inked 3D world, camera always moving, word-timed picture and sound, captions one or two words at a time). Adds the article's 11-step pipeline, the 8-rule pre-render rulebook, the measured targets (96.6 % moving frames, no hard cuts, a new thing every ~1 s) and a gate list, on top of our own retention-story-short + cartoon-3d-short build. Use this whenever the user says "ceaser", "caesar", "caesar scales", "the 2.5D stickman article", "bean head cartoon", "2D characters in a 3D world like the jar video", asks for a short built from that article's method or rulebook, or wants a short checked against those rules, even if they do not name this skill. A short with no reference to this method uses retention-story-short; long films use film-studio.
---

# Ceaser shorts video

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Source: X article by Caesar (@caesarscales), "How To Make Viral 2.5D Stickman Animations With Claude (Free Kit Inside)", status 2125199782557991411, read 2026-11-27.
This skill turns the article's method into a checked workflow in OUR project. It builds nothing new in code: the build, voice, sound, score and visual gate already exist in `retention-story-short` and `cartoon-3d-short`. Read those two skills and follow their pipeline, except where this file overrides it.

What this skill adds: the article's order of work, its rulebook as a pre-render gate, its measured targets mapped to our scorer, and a list of where the article loses to rules the user already set.

## What the method is (one paragraph)
Characters are flat 2D cutouts drawn with code (never an image generator, so a face cannot change between shots). They act inside a real 3D world (houses, lamps, coins, smoke, paper) that wears the same thick ink outline. The camera never rests, something starts about every second, and every spoken clause is acted out on its own word. Full numbers and the 11 steps: `references/article_notes.md`.

Likely the same study family as `retention-story-short/references/STUDY.md` (20 videos, bean-head 2D-in-3D, ~33k frames vs our 20-video study). Inferred, not confirmed. Never name the reference channel in a video or description, never reuse its stories, scripts, characters or shots.

## First reply: ask, every video
One AskUserQuestion call (max 4 questions), skip any the request already answers:
1. **Pipeline:** Katoon Original (Recommended) or Old pipeline. Original = also follow `~/.claude/skills/_katoon_original/ORIGINAL.md`.
2. **Voice engine:** ElevenLabs (check `python3 ~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py credits` first, say the credit cost, make ONE take, no generation before the user says yes) or VoiceStudio (send `engine=omnivoice`; narrator `ca2b8a4d` for English, Deepak `6c838cac` at speed 0.85 for Hindi).
3. **Render path:** House path (Recommended): three.js world rendered in Remotion, our rigged vector cast, per `retention-story-short`. Article-literal path: Blender world + EEVEE render with canvas-drawn cutouts dropped into it (article steps 5-7).
4. **Blender host** (only on the article-literal path, or when a hero prop needs Blender): Google Colab (G4 first, L4 fallback, skill `colab-blender`) or this Mac (16 GB; RAM is the limit).
Voice pace is asked at the cast gate (step 5 below), same message.

## Workflow
Run tools with `PY=~/.cache/retention-short-venv/bin/python` and `S=~/.claude/skills/retention-story-short`.

1. **Idea.** New story every video; the article itself says model-suggested ideas are recycled hundreds of times and YouTube pushes down mass-produced, repetitive channels. Run trend research (`cartoon-3d-short` step 0), search YouTube for the candidate, fact-check from primary sources (`facts-primary-sources` rule: Wikipedia is a pointer only). Format "Why [surprising true story]", India topic when one fits.
2. **Script.** Hook first (draft five), formula from `$S/references/script_craft.md` and `$S/references/retention_levers.md`, then `$PY $S/scripts/lint_script.py voice.txt`. Article test: every clause must be actable. A sentence that cannot be acted out gets rewritten.
3. **Voice.** Per the engine answer. ElevenLabs: one take, then ffmpeg tempo and silence trim without clipping a word. VoiceStudio: `$S/scripts/make_voice.py` + `voice_check.py`. Pace: see Conflicts row 1.
4. **Word times.** Whisper-class ASR on the final voice file; every beat, caption and sound cue hangs off those times (`$S/templates/gen_timeline_beats.py` writes `beats.json` + `captions.json`; re-run after every new take).
5. **Cast gate: stop, show, wait for a yes.** Design a NEW cast for this story (`$S/references/character_design.md`), draw it with code, never an image generator. Render the sheets, check every head, neck and prop grip at 1:1 (`cast-prop-grip-check` rule), open them for the user, ask the voice pace in the same message (1999 style 0.76 default, or faster). The user rejected the Ramu, VRoid and old vector looks on 2026-11-23: do not default to them, show style samples if no style is chosen.
6. **Plan every frame.** `shots.md`: time, beat, voice line, picture, camera move to next beat, light, sound. Camera path is a three.js plan (`$S/templates/story_continuous.ts`). Zero hard cuts in the plan unless listed with a reason.
7. **Build the world.** `$S/templates/crisp_world/` (house path) or Blender from simple shapes with toon light and an ink outline (article-literal path, see `colab-blender` and `zackd-3d-shorts`). Only the characters are 2D; ink on the world matches ink on the cast.
8. **Rulebook gate before any render** (next section) plus a contact sheet of one still per shot (`$S/scripts/beat_frames.py`). Fix an empty frame or an out-of-shot face now, while it costs nothing.
9. **Render 2K directly** (`shorts-delivery-rules`), Remotion in resumable chunks, or Blender on Colab. No Windows `.bat`: this machine is a Mac, the article's one-click step does not apply.
10. **Sound.** House audio engines, see Conflicts rows 2 and 6. Own audio first: search `film-studio/scripts/audio_library.py` before making or downloading anything; credit Pixabay/Mixkit in YOUTUBE.md.
11. **Captions** one or two words, hard swap per word, from the ASR word times (our `Captions` component).
12. **Score + gates.** `$PY $S/scripts/score_short.py final.mp4` (target >= 22/24, only voice-over-bed and narrator pitch may miss), `motion_check.py` (<= 45 % of seconds with subject motion < 3, mean >= 5), `$S/references/visual_gate.md` with an independent reviewer on every beat frame, `~/.claude/skills/zackd-3d-shorts/scripts/tools/blink_scan.py FRAMES` for rendered 3D. Report the score honestly; it cannot see taste.

## Rulebook gate (the article's 8 rules, run before render)
Answer each with evidence from `shots.md`, the story file or a frame, not from memory.
1. Every script clause has a story action AND a camera move.
2. The character does exactly what the narrator says, on that word (beats keyed to word times).
3. Faces change expression every 0.3-0.8 s, eyes dart, mouths move on quoted lines. Audit the pose track, count swaps per lead.
4. Scene light never tints a face (article: "pure white"). Translate to: face colour is unlit by scene colour. Do NOT whiten our cast's own skin tones unless the user asks.
5. Three or more characters on screen in at least a quarter of the frames, so someone always reacts. Count from the frame pack.
6. The background is always alive: water, smoke, birds, crowds. Same rule as our crowded-background rule.
7. Only characters are 2D; everything else is real 3D with a matching thick ink line.
8. Every noun in the script gets its own visual (our show-every-line rule, `$S/references/literal_visuals.md`).

## Conflicts: article vs rules the user already set (user rules win)
| # | Article says | House rule | Do |
|---|---|---|---|
| 1 | Narration ~3.67 words/s, almost no pauses | Pace asked every short; user said fast squeezed Hindi/English was "unable to understand" (Kedarnath 2026-11-23) | Ask pace. 3.67 w/s equals the "faster" option, never the default. Keep natural pauses, <= 0.24 s inside a line |
| 2 | ~8 sound effects every 10 s | "Decrease the SFX, add where necessary, otherwise it feels noisy" (2026-11-23); SFX beds not music | Few SFX on key actions, voice ~10 dB clear. Never add hits to please the scorer |
| 3 | Camera moves on 83.5 % of frames | Our scorer counts only parallax-free camera moves, reference band ~40 % | Targets are directional. Gate on our scorer + motion_check, not on 83.5 % |
| 4 | Soft glow on faces in ffmpeg | No heavy blur, no ghost overlays (`shorts-visual-feedback`) | Glow only if small and subtle; drop it if a frame reads soft on a phone |
| 5 | Windows `.bat`, "your GPU" | Mac 16 GB, Colab G4/L4 for Blender | Resumable render script or Colab, per the Blender host answer |
| 6 | Real SFX from Mixkit/Pixabay | Own audio first, credit sources | `audio_library.py` first |
| 7 | Whole pipeline run by Claude | Cast gate needs a yes; ElevenLabs needs a yes before the first generation | Both stay hard stops |

## Not covered (read this before promising anything)
- The article says its free kit (stickstyle.pages.dev) has 55 numbered rules, a character renderer, a Blender world builder, a render `.bat` and QA tools. Only the 8 rules and the numbers printed in the article are used here. The kit was NOT downloaded or read. If the user wants it, ask first (filename, source, size); it is third-party code, so read before running anything and never run its `.bat`.
- Article claims (32M-view jar short, 100M views in 30 days, 8M average) come from its author and are unverified.
- No short has been built with this skill yet; the workflow and mappings are untested end to end.
