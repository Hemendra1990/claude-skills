---
name: retention-long-video
description: Keep viewers watching long videos (5-15 minutes) for any audience, kids, family or general. Built from a measured study of 20 HardToonz videos and an audit of our own films, whose viewers left after under a minute. Covers winning the first minute, the six causes of early exits, retention maps, pacing targets, a plan checker, a scorer, and learning from YouTube Studio data. Use this whenever the user mentions low retention, average view duration, viewers leaving early, weak hooks or slow openings, wants a long video to hold attention, wants a video like HardToonz, or asks to audit or score a long film, even if they do not name this skill. Vertical shorts use retention-story-short instead.
---

# Retention for long videos

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Long`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

This skill says what keeps people watching across 5-15 minutes and checks that a film does it. `film-studio` runs the production. **Start with `references/first_minute.md`:** our films lose viewers inside a minute, so nothing below matters until that is fixed. Pick a profile in `references/audience_profiles.md`.

The reference is private study material: take structure and numbers. Never reuse its jokes, characters, voices or scripts, and never name it in a video or description.

HardToonz is Hindi slapstick for teens. For a film aimed at children, `references/kids_adaptation.md` is binding.

## What holds people for ten minutes

Twenty videos, 5M subscribers, 6-38M views each. Evidence and limits are in `references/STUDY.md`.

1. **No resting state.** A new picture about every 1.35 s and a voice about 94 % of the time, and neither sags: picture change stays nearly flat from the first minute to the last.
2. **It is a chain of small payoffs, not one long promise.** Each video is dozens of small gags under one theme. Leaving costs little in any moment, but there is always another gag a few seconds away.
3. **A voice that is a companion.** One first-person narrator talks to the viewer like a friend, and breaks into many character voices.
4. **Pose beats motion.** The picture is held still 19 % of the time and the camera barely moves (8 %). It looks wild because poses and faces change hugely on each beat. This is cheap, which suits our cutout rigs.
5. **A big set piece around 50-70 %.** Replay peaks sit there (median 60 %), usually at physical action.
6. **A world worth returning to.** Recurring cast, a catchphrase viewers quote back, numbered series. The biggest video was the first episode of a series.

Unknown: YouTube's public data has no retention curve. "Most replayed" shows rewatching, not staying.

## How to use it

`PY=~/.cache/retention-short-venv/bin/python`

1. **Before the story:** write the title and thumbnail, then the first 60 seconds, from `references/first_minute.md`. Then build a retention map (below).
2. **After the shot plan:** `$PY scripts/plan_check.py production_plan.json family`. Fix every HARD failure. This costs seconds; finding the same problem after a render costs hours.
3. **After the draft and the final:** `$PY scripts/long_metrics.py --score film.mp4 --audience family --stems DIR`. Each MISS names a measured gap. Without stems, sound scores are estimates.
4. **After publishing:** read YouTube Studio's real audience retention. It is the only true measure, and it overrules these targets. `film-analyst` turns it into lessons.

Numbers do not see taste or safety. A film can score well and still fail a parent. Always watch it, as the shorts work proved.

## The retention map

Write this before the script, one row per 30 s of runtime:

| Time | What is new here? | Open question carrying the viewer forward | Picture change | Sound moment |

Rules:
- Every row needs something new. A blank cell is a place to lose people.
- A question opens in the first 15 s, and at least one stays open at every moment until the ending.
- Something changes every 60-90 s: place, goal, mood, or who is in trouble.
- Biggest sequence at 50-70 %. Do not spend it early.
- The last 10 % is where voice and picture fall away, and viewers leave. Keep the ending short and give it a reason to stay.

## Targets

Scored by `long_metrics.py`, set per audience in `references/audience_profiles.md`. All are judgement calls, set below the teen reference, not proven results.

| Measure | Teen reference | General | Family | Kids | Our films |
|---|---|---|---|---|---|
| Changes in first 30 s | 16 | 12+ | 10+ | 8+ | 3-4 |
| Changes per minute | 30.6 | 20-36 | 15-26 | 12-20 | 7-8 |
| Weakest stretch per minute | 23 | 14+ | 10+ | 8+ | 4-6 |
| Longest still moment | 7.3 s | under 8 | under 7 | under 6 | 8-11 s |
| Speech coverage | 94 % | 88 %+ | 85 %+ | 85 %+ | 60-90 % |

Pitch variety, sound hits, loudness and colour are also scored. Our gaps are the opening and picture pace, then the story's own structure. Voice coverage is close, but coverage is not speed or quality: film 8 was 85 % voiced and the producer still found its dialogue slow and disliked the voice. Treat `film-studio`'s voice reel and speech rate check as the first voice job, before any timing.
