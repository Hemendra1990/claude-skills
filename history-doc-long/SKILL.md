---
name: history-doc-long
description: Make a 12-16 minute 16:9 YouTube documentary for US/UK/international viewers, built to hold an average view duration of 5:00+ - topic picked by measured YouTube demand, packaging (titles, thumbnails) drafted before the script, a retention-mapped script, a British or American ElevenLabs narrator (VoiceStudio fallback) with primary-source quotes, Blender 3D environments and exploded views of the machines and objects the story is about, designed by a Blender cinematographer, archive paintings with Ken Burns moves, animated maps, an anti-slop / YPP originality gate, and a full YouTube kit. Ten gates, specialist agents (doc-topic-scout, doc-packaging-lead, doc-story-architect, doc-cinematographer, doc-environment-artist, doc-mechanism-artist, doc-originality-reviewer). If the user wants cartoon characters who speak and act in a 3D world, says like Kanchi Vijay, or asks for an Odia or Hindi history video, use history-doc-3d instead. Use this whenever the user wants a documentary, a long-form video, a "History Channel style" video, a 10-15 minute explainer, a long version of one of our shorts, an exploded view or cutaway of a historical machine, or says "give me a video idea for long form", "documentary", "doc style", "make it long form", even if they do not name this skill. Cartoon long videos use cartoon-3d-long; dialogue story films use cartoon-3d-film or anime-3d-film; Kevit / Ramu films use film-studio; vertical shorts use retention-story-short or zackd-3d-shorts.
---

# history-doc-long (v2, 2026-11-25)

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Long`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

A documentary is an **argument told through a person**, carried by a narrator, proven with documents and made visible in 3D.
Every image is evidence (a painting, a plan, a letter, a photo), a labelled reconstruction of what no image shows, or an
exploded view that explains how a thing works. Read `references/channel_strategy.md` (why we work this way) and
`references/doc_craft.md` once per film (rules 1-39 below refer to it).

Working folder `~/<topic>-long/`: `research/`, `archive/`, `shots/`, `blender/`, `voice/`, `sound/`, `thumbs/`, `out/`.
Python: `~/.cache/retention-short-venv/bin/python` (numpy, cv2, PIL, soundfile, scipy, elevenlabs SDK).
Scripts: `~/.claude/skills/history-doc-long/scripts/` (`blender/`, `assets/`). Blender 5.2: `/Applications/Blender.app/Contents/MacOS/Blender`.
Agents run at effort **high**, with lean briefs that point at files (user rule). Never let two agents share a render folder.

## The gates

| Gate | What | Who | Passes when | Owner |
|---|---|---|---|---|
| 0 Topic | pick by demand | `doc-topic-scout` | report with evidence, score >= 28/35, no kill rule | picks / approves |
| 1 Packaging | 3 title + thumbnail pairs | `doc-packaging-lead` | each pair a different promise, primary chosen | sees at Gate 6 |
| 2 Facts | FACTS.md, visuals, archive | facts agent (Step 2) | every claim VERIFIED / CONFLICT / MYTH with a source | - |
| 3 Story | outline, retention map, doc.json | `doc-story-architect`, review by `film-retention-doctor` + independent fact check | doc_plan_check 0 FAIL, fact check fixed | sees at Gate 6 |
| 4 Shots | shot list + Blender previz animatic | `doc-cinematographer` | shot list rules met, previz cut to guide voice | sees at Gate 6 |
| 5 Build | sets, mechanisms, exploded views | `doc-environment-artist`, `doc-mechanism-artist` | look tests match references, CREDITS.md complete | - |
| **6 OWNER** | packaging + outline + narration + previz animatic + voice A/B reel | main session | **owner says yes** | **yes** |
| 7 Originality | anti-slop + YPP | `doc-originality-reviewer` + `originality_check.py` | PASS on the draft and on the final | sees result |
| 8 Kit | YOUTUBE.md, 3 thumbnails, A/B plan | `doc-packaging-lead` | youtube_kit.md checklist complete | approves upload |
| 9 Publish + learn | upload, A/B test, related links, 48-72 h review | main session, `film-analyst` | lessons in RETENTION_LOG.md, channel_log updated | yes |

Voice credits and final renders are spent only after Gate 6. Nothing is uploaded or changed on YouTube without the owner's yes.

## Step 0 - ask first (one message, user rules)
Ask together, skipping what the request already answers: **voice engine** (ElevenLabs recommended; VoiceStudio is the
fallback if ElevenLabs fails), **Blender host** (Colab L4 + Mac recommended / Mac only / Colab only), **length** (12-14 min
recommended), **narrator accent** (British for British topics, American for American topics).

## Step 1 - Gate 0 topic (when the owner says "give me a video idea for long form", start here)
Spawn `doc-topic-scout` with the channel facts (channel_strategy.md). Method and history: `references/topic_scout.md`.
Show the owner the top 3 with evidence and the pick; record the choice in topic_scout.md.

## Step 2 - Gate 1 packaging and Gate 2 facts (two agents in parallel, effort high)
1. `doc-packaging-lead` -> `PACKAGING.md` (Gate 1 section of its brief).
2. **Facts** -> `research/FACTS.md`. Primary or strong secondary sources for every number, date, name and superlative
   (user rule: Wikipedia is only a pointer). Each claim gets an id (`F1.3a`), a status VERIFIED / CONFLICT / MYTH and its source.
   Also: a "MUST NOT SAY" list, cliffhanger facts, 3+ verbatim quotes for the reader voice, a `research/src/visuals.json` of
   public-domain or CC images (subject, title, creator_date, licence, file_url, page_url), mechanism notes for every object the
   film explains (parts, how they move, sources), and reference photos/plans for every set.
3. Fetch the archive: `archive_fetch.py research/src/visuals.json archive` (re-run until no FAIL; writes `archive/credits.json`).
If the film grows out of one of our shorts, compare the short's narration with FACTS.md and tell the user what it got wrong.

## Step 3 - Gate 3 story (`doc-story-architect`)
- Driving question in one sentence (rule 1). Bookend (rule 2): open on the subject today or on the thumbnail image, be in the
  past by 0:20, return to the present for the last 60 s. Cold open 20-40 s (rule 3): hero image at frame 0, first word by
  1.5 s, the thumbnail's promise by 15 s, a question as the last line, no logo. 4-5 acts (rule 4), a person in every act (rule 5),
  end on the opening image with new meaning (rule 6).
- **Retention targets (12-14 min, AVD 5:00+):** 70 %+ at 0:30, 55 %+ at 2:00, 45 %+ at 5:00, 35 %+ plateau. Our first long video
  had 62 / 43 (3:00) / 30 %. `RETENTION_MAP.md` lists the open question carrying every minute; a new or sharper question every
  60-90 s; no context dump before 2:00; the 5:00 mark lands on a turn plus a promise; every exploded view answers a question the
  viewer was just made to ask.
- Script as `doc.json` (format `references/doc_json.md`; mark mechanism beats with `"explode": "<object>"`):

| what | target | rule |
|---|---|---|
| words per runtime minute | 115-125 overall (narrator reads at 150-165 wpm; gaps make up the rest) | 7 |
| VO share of runtime | 65-80 %; at least 6 gaps of 3 s+ per 10 min; one 8-15 s music-only moment per act | 8 |
| sentences | average 12-16 words, none over 25, one idea each, active verbs, no slop phrases (anti_slop.md) | 10 |
| reader-voice quotes | at least 3, each 8-25 s, verbatim, with an on-screen citation | 13 |
| still or painting hold | 6-12 s, move ends on what the VO names, never the same move twice in a row | 15, 16 |
| overall median shot | 5-8 s; cold open 2-4 s per shot; exploded views and final act may hold up to 20 s | 20 |
| supers | "PLACE, REGION, YEAR", at least 3.5 s | 23 |

Narration: past tense unless a place-and-date line opens a present-tense scene (12); never describe what is plainly on screen,
say why or point to the hidden detail (11). Every era jump gets three cues: a dip or dissolve, a date card or map move, a change
of sound motif (21). US/UK rules: `references/audience_us_uk.md`.
Run `doc_plan_check.py doc.json --facts research/FACTS.md` until 0 FAIL. Then `film-retention-doctor` reviews OUTLINE,
RETENTION_MAP and the narration (first two minutes above all). Tell it the film is a documentary and that it should write
nothing: save its review to `RETENTION_REVIEW.md` yourself.
Harrison review lessons (2026-11-25): no title card + act card stack after the cold open (9 s of dead air predicted the
0:47 exit). The first body line comes within 1-2 s and is NEW information, never a retelling of the cold open's event.
No old-text read-out on one still across 2:00. The title's key word ("rules") must be spoken in the body before 2:30 and
again before 4:30. The cold open opens the later acts' questions; it must not answer them.

**Independent fact check before any voice (user rule, never skip).** Spawn one agent (effort high) that did not write the script,
with doc.json narration, FACTS.md and research/src: hunt errors against primary sources (numbers, dates, names, superlatives,
causal claims, "at the time" for records, contested points flagged as contested (38)). Fix everything, re-run plan_check.
Trincomalee lessons: a cut quote that changes the meaning, a generic custom told as one recorded day, a promise told as a grant,
an MP's words spoken as fact by the narrator, a wrong author in a citation. Every cut inside a quote gets an ellipsis.

## Step 4 - Gate 4 shots and previz (`doc-cinematographer`)
Shot list, Blender greybox previz and previz animatic per `references/blender_cinematography.md`. Archive stills, documents and
maps stay in the mix (they are evidence); CG carries the places and the machines. Animatic: `doc_timeline.py doc.json`
(estimates timing at 160 wpm), `doc_compose.py edl.json --contact out/contact.jpg`, `doc_compose.py edl.json out/animatic.mp4 --scale 0.5`.

## Step 5 - Gate 5 build (`doc-environment-artist`, `doc-mechanism-artist`, in parallel)
- Assets from free sources with licences checked (`references/assets_sourcing.md`, `scripts/assets/`); every asset in CREDITS.md.
- Exploded views with `scripts/blender/exploded_view.py` (self-test: `Blender -b --factory-startup --python
  scripts/blender/exploded_view_selftest.py -- OUTDIR`, renders 6 frames: whole, exploding, exploded+label+ghost, reassembled).
- Heavy renders on the Colab L4 (`colab-blender`; watchdog, timeout every call). Max 2 Blenders on the Mac.
- Final CG renders: `scripts/farm/doc_farm.py QUEUE.json --vms h1:L4,h2:L4 --mac` (format in its docstring). Shot-level
  queue across Colab VMs + the Mac, pull on finish, keepalive every 3 min, lost-VM requeue, stale `colab exec` reaping,
  VMs stopped when the queue empties. Tested 2026-11-25. `cb.py up` can hang after the VM is ready: the farm reuses a VM
  whose Blender answers a ping, so boot VMs ahead with `cb.py up` and let the farm pick them up. This account holds about
  2 VMs at once (a 3rd got the others reclaimed, 2026-11-21).
- Google Flow only for shots Blender cannot do in time (300 credits per film at most); mark them in the disclosure.

## Step 6 - Gate 6, the owner gate (before voice credits and final renders)
Show in one message: the primary title + thumbnail mock and the 2 alternates; the outline (question, acts, act-outs); the
retention map summary; the full narration; the previz animatic (or its contact sheet) with exploded-view previz; a voice A/B reel
(3-4 narrators, 2 readers, cold open + one quote: `doc_voice.py doc.json voice --audition "..." --voices ID1,ID2`). The owner picks
voices by ear (user rule). Wait for yes.

## Step 7 - record the voices
1. `doc_voice.py doc.json voice --dry` prints characters and estimated credits (about 0.45-0.5 per character on eleven_v4).
2. `doc_voice.py doc.json voice` records one call per beat with neighbouring text, checks each take with Scribe v2 (match >= 0.95,
   else a new seed), keeps natural pauses (`maxpause` 0.35 s), writes `voice/beats.json`. Re-roll with `--only id1,id2 --bump 1`;
   pronunciations in `"pronounce"`, ASR spellings in `"asr_alias"`.
3. If ElevenLabs fails (credits, outage, quality), fall back to VoiceStudio: always send `engine=omnivoice` (memory
   voicestudio-tones-engine), pick a British/American voice by ear, same beat structure.

## Step 8 - picture
- Timeline: `doc_timeline.py doc.json voice` -> `edl.json`. The recorded durations drive everything.
- Archive stills `kind: still` (`fit: contain` for portraits, `crop` to isolate a figure, `layers` for 2.5D parallax);
  documents `kind: doc` with `cite` (14); maps `kind: map` (sea waypoints so routes never cross land; check one still).
- CG `kind: seq` with `tag: "Reconstruction"` (35), from `blender/renders/<shot>/`. Faceless or distant people unless a rigged
  realistic cast has passed review (sketchfab-rigged-people memory). CG gets the `cg` grade, archive the `archive` grade (36).
- CG look lesson (Trincomalee): reused short sets looked like a clean game render (purple skies, toy-orange roofs, cotton-ball smoke).
  The `cg` grade fixes some of that in post, but Blender sets must be lit for the shot's mood from the start; explosions need a real
  fireball (emission/blackbody volume plus dark smoke).
- Render while CG finishes: `--acts 3,4,5` for acts without pending shots. Do not edit `doc_compose.py` while chunks render (the chunk
  key hashes the file). A shot re-rendered in place may not change its folder's mtime: delete that act's chunk by hand.
- Cards: act cards auto-insert from each act's `card`/`title`; `kind: card, style: date` for a big year, `style: title` for the title.
- Checks: `doc_compose.py edl.json --still T` and `--contact sheet.jpg`; read at full size before any long render; supers must read on a phone (33).
- Render: `doc_compose.py edl.json out/FILM.mp4 --audio sound/mix.wav --jobs 3` (one chunk per act, resumable, about 1x real time with 2 jobs).

## Step 9 - sound (`sound/sound.json` + `doc_mix.py`)
- Our own library first (user rule): `python3 ~/.claude/skills/film-studio/scripts/audio_library.py <words>`; then free/PD sources
  (assets_sourcing.md "Music and SFX"); generate with ElevenLabs Music/SFX or Google Flow only when nothing free fits, and disclose it.
- Score: period-appropriate PD/CC0 recordings plus drones; a motif per place (27); swell in the music-only moments; silence is allowed.
- Ambience bed on every shot plus 1-3 spot SFX (25); real recordings under ships, sea, workshops and crowds; mechanical foley
  (ticks, ratchets, clicks) under every exploded view.
- `doc_mix.py edl.json sound/sound.json sound/out`: VO -16 LUFS per clip, music 13 LU under VO (5 LU in gaps), ambience -4 dB under VO,
  master -14 LUFS, limiter -2.2 dBFS; target VO-over-music 12-15 LU (26, 28).

## Step 10 - Gate 7 originality, Gate 8 kit, Gate 9 publish
1. Draft render -> `doc-originality-reviewer` + `originality_check.py check ...` (`references/anti_slop.md`). Fix, then final render.
2. Measure the final: `ffmpeg -i out/FILM.mp4 -af ebur128=peak=true -f null -` (I -14 ±1, TP <= -1); `doc_plan_check.py doc.json edl.json`;
   watch the whole film once (the first 60 s twice); `originality_check.py check` on the final must PASS.
3. `doc-packaging-lead` finishes `YOUTUBE.md` and `thumbs/` (`references/youtube_kit.md`).
4. After the owner's yes: upload (ngrok route from `trincomalee-short`, never compress the master), set up the thumbnail A/B test,
   chapters, playlist, end screen, cards, related-video links on matching Shorts.
5. Then `originality_check.py add --title ... --script doc.json --video out/FILM.mp4 --style ... --url ...`.
6. 48-72 h later: Studio numbers -> `film-analyst` -> lessons in `references/RETENTION_LOG.md` and channel_strategy.md.
7. Clean render leftovers of the finished film (frames, chunks, drafts; keep masters, sources, .blend sets, voices) after the owner's yes.

## Gotchas
- `doc_voice.py` uses the eleven_tts helper from `cartoon-3d-film/scripts`. The ElevenLabs key is in `cartoon/.env`, loaded
  before import; never print it. The Sketchfab token (`SKETCHFAB_API_TOKEN`) is in the same file.
- Variable fonts (Cinzel, EB Garamond, OFL) in `assets/fonts`; PIL selects weights with `set_variation_by_name`.
- `mapkit` rasterises the camera path's bounding box at the closest zoom, capped at 120 MP; split very long zooms into two shots.
- `mapkit` extras (2026-11-25): `"lanes": [{"route": [...], "u": 0.7, "alpha": 0.5}]` draws faint dashed lanes with no ship (the rest of
  a voyage, a route not taken) and counts in the fit; longitudes may run past 180 (land is drawn with +-360 copies), so a
  circumnavigation is one unwrapped route (Cook 1772-75: Plymouth -4 ... Spithead 358.9).
- Commons downloads can stall in Python urllib on this Mac; `archive_fetch.py` uses curl.
- ElevenLabs Music costs about 12.5 credits per second and returns 429 `system_busy` under load; retry. Commercial use on the
  Starter plan is unverified: flag it in YOUTUBE.md.
- CC BY-SA images that are cropped, moved or graded may count as adaptations: list them; prefer public domain when there is a choice.
- Royal Museums Greenwich items are PD-art on Commons but RMG sells licences: credit "National Maritime Museum, Greenwich, London"
  and rely on the Commons PD status.
- Blender 5.x: actions are slotted; read fcurves through `zd_compat.fcurves(obj)` (exploded_view.py does).
- The retention-long-video `plan_check.py` reads cartoon-film plans only, not doc.json.
- Harrison run lessons (2026-11-25):
  - Wikimedia Commons cut this Mac off (curl 56, connection reset) after about 20 downloads and stayed blocked for hours.
    Fetch the archive on day 1 with `archive_fetch.py ... --width 3000 --sleep 12`, BEFORE shots are assigned, and let
    the cinematographer use only images already in `archive/`. Replacing 12 missing stills cost an hour.
  - Map shots: `"fit": true` plus `route` [[lon,lat],...] and `labels`. The user saw routes cut off by the frame ("show
    the whole lane from above"): fit keeps the whole lane, every port and every label inside the safe box all shot long,
    draws the full lane dashed from frame 0 and grows the red track over it. Hand-set `view` only for a deliberate move
    that never hides the route; mapkit has no named views. Check frames at u = 0, 0.5, 1 of every map before compositing.
  - The hero object must read on a phone in the opening (user, 2026-11-25: "the clock is not clearly visible and its not
    clearly ticking"). Show its recognisable face (H4 dial-up in its case, not the movement back with the balance hidden
    under the cock), put the focus ON it (macro depth of field is millimetres: f/11-f/32 in Blender), light it as the
    brightest thing in frame, and make the working part visibly move in sync with its sound (`K.h4_dial(tick_phase=...)`
    steps the seconds hand on the tick5hz onsets). Look at frame 1 of every hero shot at 480p before rendering.
  - No frozen shots (user, 2026-11-25: "the screen is freeze for more than 4 seconds", "the scene is stuck"). Every CG shot
    needs an action inside it plus a motivated camera move; a slow creep over a still set or a 10 s music-only hold reads as a
    frozen player. Never reuse the same frames for two beats (render one long take and give the second beat a later `in`).
    Run `scripts/motion_scan.py edl.json out/<film>.mp4` on the first full cut: fix everything under 4.5 before showing the user.
  - Compute camera targets after `view_layer.update()`: reading `matrix_local` right after parenting gave a stale
    value and aimed the camera 2.7 cm below the dial.
  - `quote_text` overlays only on pictures without legible text; on a CG document that already shows the passage the
    words appear twice.
  - A CG shot shorter than its voiced beat: set `"speed"` on the seq (0.83-0.98 is invisible on slow moves) instead of re-rendering.
  - Render handles of 1.5 s, not 0.5 s: recorded beats ran up to 1.8 s longer than the estimate.
  - Farm: a hung `colab exec` during a pull blocked a VM 20 min; the reaper now kills clients older than 9 min.
    G4 rendered about 1.3x faster than L4 (14.6K frames in 1 h 41 min on G4 + L4 + Mac).
- New agent files in `~/.claude/agents/` register only when a session starts. In the session that created them, spawn
  `general-purpose` with "Read your role file ~/.claude/agents/<name>.md and follow it".
- Previous version of this skill: `SKILL.v1.2026-11-22.md.bak`.
