---
name: katoon-video-playbook
description: How Claude Code makes the Katoon channel's videos, written down so another agent (Antigravity) can reach the same quality. It covers the full loop - opening questions, the "Why + India" script, the cast gate, building in three.js/Remotion (cartoon-3d-short) or Blender (zackd-3d-shorts), looking at every frame, the four gates, delivery and the report - plus every rule the user has given and every fault the user has sent back. Read this FIRST for any new short, film or long video on this machine, before the build skills, even if the request only names cartoon-3d-short, retention-story-short, zackd-3d-shorts, cartoon-3d-film or anime-3d-film.
---

# Katoon video playbook (how Claude makes these videos)

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts` for vertical shorts, `Long` for long videos and films; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

You are building videos for the user's YouTube channel **Katoon** (@Katoon-n2e). The build skills
(`retention-story-short`, `cartoon-3d-short`, `zackd-3d-shorts`, `colab-blender`, `cartoon-3d-film`,
`anime-3d-film`) tell you HOW to build. This playbook tells you what the user expects, in what order Claude
works, and where quality is actually won. Claude has no shared memory with you, so everything that lives in
Claude's memory is copied or linked here.

## New channel rules (2026-11-25, owner) - read before any video
- The channel is now **Whyalaya** (same channel, renamed). Not monetized yet; YPP reviewers check for "inauthentic content"
  (mass-produced, repetitive). Every video, Short or long, follows
  `~/.claude/skills/history-doc-long/references/anti_slop.md`: no duplicate topics (check the Shorts list first; two Kedarnath
  boulder Shorts went out on 23 Nov), no stock AI phrases, rotate title openings and looks, sources and AI disclosure in
  every description.
- Long videos (documentaries) use `history-doc-long` v2: US/UK audience, Blender environments, exploded views, 10 gates,
  specialist `doc-*` agents. "Give me a video idea for long form" = spawn `doc-topic-scout`.
- Fewer, better Shorts: 3-5 uploads a day did not add hits (Nov 19-23: 1 of 15 over 1 lakh). Quality over volume.
- Channel facts and decisions: `~/.claude/skills/history-doc-long/references/channel_strategy.md`.
- The object the video is about must be clearly visible and visibly working in the opening shot: its recognisable face to
  camera, in focus, brightest thing in frame, moving parts in sync with their sound (Harrison doc: H4 lay dial-down,
  blurry, nothing ticked; owner caught it).
- Maps show the whole route from above for the whole shot: both ends and every label in frame, nothing under the
  captions (mapkit `"fit": true`). Zoomed maps that follow the ship cut the route off; owner caught it.

## Why your videos are not yet as good: read this first

Measured on your Horn OK Please short (2026-11-21, `~/hornok-short/Why_Every_Indian_Truck_Begs_You_to_Honk_1080p.mp4`):
`score_short.py` gave **22/24** - the same number as Claude's best shorts. But one look at the frames showed
faults the user has rejected before, which no metric can see:

| What the frames show | Rule it breaks |
|---|---|
| Opening frame is a wide road, no face | First 2 s: a lead's face at frame 0, hero object mid-act |
| Yellow "?" bubbles over the truck | Scenes, not stickers: explain inside the 3D world |
| Close-ups of nothing: a truck side panel ("YOU SEE"), a bare road ("NOW"), a sign pole ("OK") | Every key word gets a literal picture that shows that word |
| Topic chips ("THEORY 1 · 1940s") on most shots | Small date/place captions are fine, but they cannot carry the story |
| Delivered 1080p, no REPORT.md | Deliver 2K + phone + share copies, and write the report |

**The lesson: the scorer is necessary, not sufficient.** Claude's shorts score 22/24 too. They are better
because Claude renders stills at every spoken beat, opens each one at full size, compares it against what the
line says, and fixes what is wrong before rendering the video - usually two or three rounds. In the
2026-11-17 batch, all four of Claude's 22/24 shorts still FAILED the frame review on the first draft. Plan
for those rounds; do not skip them.

## Which build skill

| Request | Skill(s) to load after this one |
|---|---|
| Vertical "Why ..." short, cartoon cast in a 3D world (the default) | `retention-story-short` (owns script, gates, look) + `cartoon-3d-short` (three.js in Remotion build) |
| Vertical realistic-3D Blender short ("zackd", "Zack D style", monument/temple shorts) | `retention-story-short` (script, voice, gates) + `zackd-3d-shorts` (Blender build) |
| Blender work on Google Colab | add `colab-blender` |
| Supplied screenplay -> 5-10 min film, 2D cast | `cartoon-3d-film` |
| Long film with anime cast in 3D | `anime-3d-film` |
| Narrator-led 5-10 min facts video | `cartoon-3d-long` |

Load the SKILL.md fully, then every reference it names for the step you are on. Script paths inside the skills
point to `~/.claude/skills/<skill>/...` - use those originals, not the copies in `~/.gemini/config/skills`.
Python for the skill tools: `PY=~/.cache/retention-short-venv/bin/python` (system `python3` lacks the modules).

## Step 0: the first reply asks these, then waits

Ask all in ONE message (skip any the request already answers):
0. **Pipeline (user rule 2026-11-24, ask EVERY video, never assume):** Katoon Original (recommended) or Old pipeline.
   Original = follow `~/.claude/skills/_katoon_original/ORIGINAL.md`: Mor the 3D peacock mascot, teal ink, Baloo captions,
   format + narrator choice, no Zack D arrows/X marks, mute test, `score_short.py --bands katoon`. Old = this playbook as before.
1. **Blender host:** Google Colab L4 (`colab-blender`; recommended for heavy renders) or this Mac.
2. **Voice engine:** ElevenLabs or VoiceStudio.
   - ElevenLabs Starter plan: check credits first with `$PY ~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py credits`.
     Key is in `/Volumes/Learning/KevitChannel2DAnimation/cartoon/.env`. Never print it. No full generation before the user says yes to a test.
   - VoiceStudio (local, `http://localhost:3900`): English narrator "Shorts Narrator Bright Locked (EN)" id `ca2b8a4d`;
     Hindi narrator Deepak id `6c838cac` at speed 0.85. **Every call must send `engine=omnivoice`**, or the clone is ignored.
3. **Voice pace:** "1999 style" (default, recommended): `make_voice.py --speed 0.76 --gap 0.04`, about 3.1-3.5 words/s;
   or faster: `--speed 0.875 --gap 0.035`.
4. **Character voices (films / speaking characters):** offer A/B samples per role and let the user pick by ear.
5. **Cast style (user rule 2026-11-30, ask EVERY video):** MetaHuman real humans (recommended; Unreal 5.8, proven clean rig)
   / stickman rig cast / pro-rigged realistic downloads. Never auto-rigged scans for posed leads (they tear). After the script,
   ask a per-lead design round (preset look, hair/beard, costume and where it comes from, story actions), then show a cast
   pose sheet of those actions. Recipe: `zackd-3d-shorts/references/workflows/metahuman-cast.md`.
   The user overruled Claude's pitch-based picks on 4 of 5 roles once, which cost a full re-record.

Language: English narration unless the user asks for Hindi (Hindi did not reach an audience).

## Step 1: topic and script (Claude's method)
- **Retention levers (2026-11-26):** average % viewed fell from ~70 % to 45-50 %. Before voice, every script passes
  `~/.claude/skills/retention-story-short/references/retention_levers.md`: open loop by line 2, stakes by ~10 s, no
  background/identity lines between 3 and 20 s, a turning point every 8-10 s, payoff in the last third + kicker, a fair
  two-sided comment question (spoken or pinned), 40-50 s target, a pattern interrupt every 2-4 s in the edit.

- **Format:** title starts "Why ...", a true and surprising story, India topics first. Data: Why + India shorts
  median 16K views vs 1.5K for non-Why titles. Question bank: `/Volumes/Learning/KevitChannel2DAnimation/Katoon_4000_Why_Questions.xlsx`
  (never edit it unless the user asks).
- **Fact-check the premise before writing.** Keep a facts table with a source per claim. Drop anything you cannot
  source (officer names, fine amounts, section numbers) and list what you dropped.
- **Wikipedia is a pointer, not a source (user 2026-11-22: viewers say the videos get facts wrong).** On the Gairsoppa
  script, Wikipedia said "84 lascars"; the crew list (uboat.net) has 70 Indian of 86 aboard. Before the voice is recorded:
  1. Every number, date, name and "first / biggest / deepest / only" claim needs a primary or strong secondary source
     (government release, the organisation's own release, museum, archive, crew list, major newspaper).
  2. Run an INDEPENDENT fact-check (a fresh agent or conversation told to find errors, not to confirm) on the final
     voice.txt; fix every WRONG / NEEDS REWORD line.
  3. Records go stale: say "at the time" unless you checked the record still stands. Where sources disagree (dates,
     death tolls, tonnage) say less ("one night", "every one of them") rather than pick one.
  4. Put the line-by-line sources in YOUTUBE.md so viewers can check.
- **Story shape:** mystery hook naming what frame 0 shows -> invented but plausible characters living it -> the
  real answer, clever or warm -> a payoff line that calls back the hook. Characters are invented; the end card says "TRUE FACT".
- Write `SCRIPT.md` (titles, facts table, dropped claims), `voice.txt` (one line per narration line) and
  `shots.md` (per line: the literal picture for EVERY key word, camera, light, sound, extras).
- Run `$PY ~/.claude/skills/retention-story-short/scripts/lint_script.py voice.txt` until every HARD rule passes.
  Re-run after any edit.

### How to write shots.md (where most quality is won)
For each line, underline every noun, number, action and place, and give each its own moving picture inside the world:
- a count ("14,000 men") -> a drone shot of that crowd (instanced extras);
- a time ("every night") -> a time-lapse of the light;
- a place or journey -> the place from the air, then travel there (a map plus a vehicle for long journeys);
- an object -> that object, close, built to look like its name ("a giant thorn hedge" has real thorns);
- a mechanism -> a cutaway or a staged comparison in the 3D world, never a bubble, chart or badge card.
If you cannot say what picture a word gets, the shot is not ready. A close-up of an empty panel is not a picture.
**Hard numbers (owner, 2026-11-29):** one new scene per caption chunk (1-3 spoken words), mean 0.6-1.4 s, none over 1.6 s except
the ~2 s hook; the same character on screen at most 2 s in a row; >= 35 % of scenes show no lead (place, object, crowd); the camera
visibly moves in every scene. Two shorts that held one character 3-8 s were called "boring, no camera movement" even though they
passed motion_check and scored 22/24; the Ramappa short (80 word-beats in 50 s) passed. Check the plan with
`inkcel-3d-short/scripts/lint_shots.py` and look at a 2 fps contact sheet of the render before delivery.

## Step 2: voice

Copy `make_voice.py` and `voice_check.py` from `retention-story-short/scripts/` into the project's `voice/` folder.
Generate per line, run the ASR word check and `voice_check.py`, regenerate every DRIFT line. Word one lands on frame 0.
Respell hard names for the TTS and check them by ear. Write `words.json` (word timings drive the edit and captions).
Narration is continuous: gaps between lines about 0.04 s, no long silences. Punctuation (! ...) gives the read energy.

## Step 3: CAST GATE (the one stop for approval)

- **Cast style chosen in the opening questions wins** (item 5). For MetaHuman / realistic casts, the gate is the per-lead
  design round plus a **pose sheet of the story's own actions** with full-res hand/shoulder close-ups - never a standing lineup.
  The Ramu 2D look below applies only when the user picks a 2D cartoon cast.

- **Look:** new story-built characters in the **Ramu Kaka ToonStudio 2D look**. Look bar:
  `/Volumes/Learning/KevitChannel2DAnimation/cartoon/docs/films/ramu_monkey_doctor/cast/sheet1_full_cast.png`, `sheet2_leads_key_beats.png`,
  `sheet3_cast_together.png`. Rigs: `cartoon/toonstudio`; save each new character in `cartoon/assets/characters/<prefix>_<name>/`.
- Never reuse the locked Ramu series cast as leads (ramu_kaka, munni, chhotu, golu, bhola, kamla, ramesh). A story
  "Chhotu" is a NEW design with a new id.
- **Every garment saturated and ornamented** (borders, patterns, sashes); no dominant white, cream, beige, grey or black.
  Uniforms and lab coats get colour or coloured borders. Each lead a different colour.
- **Cast by pipeline:** cartoon three.js shorts = the 2D ToonStudio cast above. Realistic Blender (zackd) shorts =
  realistic MPFB people in fitted period costume, approved on Lingaraj ("cast look fantastic"), Lepakshi,
  Trincomalee ("looks good") and Ice House ("cast looks great", `~/icehouse-short/`): reuse the kit in `~/lepakshi-short/blender/` (vkit.py, ckit.py, chars.py, poses.py,
  sheet scripts; read `~/lepakshi-short/cast/CAST.md`), as `~/trincomalee-short/BRIEF_cast.md` did. Narrated only:
  no open-mouth talking close-ups (MPFB teeth read as "monster teeth" in the Aakhri film, which was rejected).
- Rejected casts: 3D clay Blender people, bean-head primitives, ornaments pasted over a sprite, MPFB lip-sync close-ups.
- **Hero animals** are 3D rigged models: search disk first (`elephants-bees/public/*/` e.g. `public/sanchi/cobra.glb`,
  `stories/*/meshy/`), else Meshy (ask the user with the credit cost first). Big animals carrying riders = Meshy rigged.
- **Hands holding props (rejected 2026-11-26, four fix rounds):** read `references/hand-grips.md` before posing anyone with
  a prop. Pose the arm first, then solve the hand on the prop, then Child Of; re-solve after every pose change; one
  front/side/top + hand close-up review sheet per holding character, every sheet opened at full size by a second reviewer.
- Design the extras at the same time (recoloured sets). Show three sheets (full cast, leads in key poses, cast
  together) plus one in-scene test frame at final look. Zoom every head and neck at 1:1 first (a floating neck was the
  first complaint once). **Wait for a clear yes.** Ask the voice pace here if not asked yet.

After the yes there is no further approval: build and render the 2K directly.

## Step 4: build

### World (both pipelines)
- True 3D, outdoor, colourful, **crowded**: at least 6 extras in wide/medium shots, at least 2 behind close-ups, all
  moving (walking, two poses swapped). Dense set dressing near, middle and far. Indoor sets were rejected.
- Vehicles, aircraft, boats, trees and buildings are **modelled assets** (BlenderKit on the Mac, Poly Haven, Quaternius,
  our GLB kits in `elephants-bees/public/`, Meshy). Never boxes, blob trees, cone hills, floating moss cards.
  Named monuments: Meshy multi-image from a 4-view reference (procedural Konark was rejected).
- Crisp look: `retention-story-short/references/crisp_look.md`, `lit_world.md`; textures with real detail, no grain,
  no heavy blur on hero action (lens blur kept small).
- Light matches the words (morning line = dawn light). Real animated fire, liquids that look liquid.

### Camera and opening
- **Wide first (user 2026-12-03):** most shots are wide: full bodies on ground inside a colourful world (near, middle and
  far layers), a third or more high or drone, indoor beats as open pavilions; about 5 close-ups per short at most, <= 1.2 s.
- **First 2 seconds:** frame 0 = a lead's face (three-quarter, head at least a fifth of frame width) plus the hero
  object mid-act. Hold that one composition to about frame 60 (push of 5 % at most). Nothing crosses the lens.
  Word one names what frame 0 shows. Hero sound hit at frame 0, 3-4 hits in the first 3 s.
  Compare frames 0/15/30/45/60 with `~/shorts-openings-study/howrah_0-3s.jpg`.
  - Exception: monument, city or event shorts open on the PLACE from the air, then one continuous dive to the
    characters by about 1.7 s. 3D animal casts open on an aerial of the group, not a face.
- After 2 s the **follow camera** rides a mover (vehicle, animal, thrown prop) into each new place; no glide-and-hold.
  Varied angles: drone, low, high, over the shoulder, dolly, crane. Fewer than 6 hard cuts.
- **No face held more than about 1-1.5 s** on a long line: cut across characters and angles.
- Staging must make physical sense: people inside windows (behind the sill), carried things have carriers,
  animals have real anatomy and gait, feet on the floor, nothing inside anything.

### Sound
- Start the mix from `~/thanjavur-short/audio/thanjavur_audio.py` (+ `cues.md`): -14 LUFS, -1.2 dBTP, a real tune
  about 12 LU under the voice with per-word ducking, voice shelf +2.5 dB at 2.4 kHz.
- **Real recorded SFX under every moving vehicle or machine** (Pixabay; look in `~/Downloads` and old shorts'
  `audio/` folders first, e.g. `~/trainx-short/audio/`). Vehicle beds about 7 LU under the voice, horns only in voice
  gaps, credit every Pixabay author in YOUTUBE.md. Search `audio_library.py` before making new sound.

### Ending and captions
- Last ~2.6 s: narrated end card "TRUE FACT", one freely licensed real photo (Wikimedia Commons, credit on screen),
  one or two real headlines typed as text with source and date. Keep `endcard.card_at` tight (e.g. `[4, 14, 24]` on a ~2.6 s hold) so all stacked proof cards finish sliding in before the final second (`v28`/`v29`). The narrator reads a short tag on the card (a silent card fails the scorer's tail check).
- Captions on: 1-2 words, heavy white with black stroke, never over a face or walker heads in the bottom-third caption band (`y ≈ 0.72-0.79`). Verify clearance on the rendered `beat_frames` (with captions burned in), not just raw stills.

### Mechanics (shared Mac, 16 GB)
- three.js shorts: Remotion project `/Volumes/Learning/KevitChannel2DAnimation/elephants-bees`. Your code in
  `src/videos/<slug>/`, entry `src/<slug>-entry.tsx`, assets in `public/<slug>/`. Copy shared modules from other
  videos (howrah, trainx, lakepalace, doorway, msl, sniff are good recent ones), never edit them.
- Bundle once per code change: `node scripts/night-bundle.mjs src/<slug>-entry.tsx <slug>`; render from the bundle with
  `TEMP=TMP=/Volumes/Learning/remotion-tmp`, concurrency 1-2. Wrap renders in `~/shorts-day-2026-11-17/lock.sh render <cmd>`
  (`lock.sh voice` / `lock.sh blender` for the others). Run `python3 ~/shorts-day-2026-11-17/disk_guard.py` before every render.
- 2K = 1440x2560 (Remotion `--scale 1.3333333333333333`).
- Blender shorts: follow `zackd-3d-shorts/references/workflows/full-short-playbook.md` in order, start from
  `scripts/world_kit.py` and copy from `examples/` (lingaraj, puri_jagannath, dharmapada).
- Colab: timeout on every `cb.py` call; for targeted re-renders pack only changed `.blend` files (`unpacked=0`), wait for `cb.py push` exit 0 before starting `cb.py job`, pull with `cb.py pull DIR --all` and verify local frame count/size, then immediately run `cb.py down` and confirm `colab sessions` prints `No active sessions found on server.`. BlenderKit only works on the Mac. On macOS CLI use `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup`, strictly 1 Blender process at a time on 16 GB RAM.

## Step 5: the look-and-fix loop (do not skip)

This is the step that separates Claude's videos from yours.
1. **Before the first full render**, render one still per spoken line (two for lines over 3.5 s) plus frames
   0/15/30/45/60, at full size.
2. **Before opening each still, write down what it should show** (from shots.md and the line). Then open the image
   and compare. A frame that only "looks nice" but does not show the word is a fail.
3. Answer checklist A-M from `~/.claude/skills/retention-story-short/references/visual_gate.md` for every frame:
   nothing broken or stand-in, grounded, no interpenetration, no face cut by the edge, no caption over a face, no long
   face hold, scenes not stickers, picture matches words, crowded, colourful, lit, etc.
4. Also check every item in `references/rejections.md` (this skill): each one is a fault the user actually sent back.
5. Fix, re-render only the changed shots, look again. Expect two or three rounds. Trimming walkers or slowing a mid-shot camera pan during visual fixes can nudge `motion_check.py` below `5.0` (e.g. `4.99`), so always re-run `motion_check.py` after targeted shot edits and patch only the dipped shot ranges if needed.
6. Get an **independent** review of the frame pack (see `references/independent-review.md`): your own review is
   anchored on your intent. If you cannot run one, do it yourself and tell the user it was a self-review.

## Step 6: gates on the final 2K (all must pass)

**From 2026-11-24 the gate is `references/review-gate-30.md`: run `scripts/gate30.py`, PASS = 25/30 and no hard blocker,
then STOP and deliver. Obey `references/anti-loop.md` (full draft by cycle 3, max 3 gate rounds, 2 tries per fix,
`qa/LOOP_LOG.md`). The tools below are what gate30 runs; you still need the beat_frames pack for the reviewer.**

```bash
PY=~/.cache/retention-short-venv/bin/python
S=~/.claude/skills/retention-story-short/scripts
$PY $S/score_short.py FINAL_2K.mp4            # >= 22/24; only "voice over bed" and "voice pitch" may miss
$PY $S/motion_check.py FINAL_2K.mp4           # <= 45 % of seconds with subject motion < 3, mean >= 5
$PY ~/.claude/skills/zackd-3d-shorts/scripts/tools/blink_scan.py FRAMES_DIR   # Blender PNG frames: no alternating flicker runs
$PY $S/beat_frames.py FINAL_phone.mp4 VOICE_DIR OUT_DIR                       # frame pack for the visual gate
```
Then the visual gate (step 5) on the final file's frame pack. Score a half-scale draft first; it predicts the 2K
within about 1 point. Report every number as measured, including misses. Never call a look "better than" a
reference from your own eye or the scorer; that claim needs the blind panels (`blind_panel.py`).

## Step 7: deliver

- Files: `<Title>_2K.mp4` (1440x2560), `<Title>_phone.mp4` (1080p), `<Title>_share.mp4` (720p, about 20-25 MB).
- `YOUTUBE.md`: title, description with sources, "dramatisation" note (characters invented), Pixabay credits, tags.
- `REPORT.md` in the project folder, using `references/report-template.md`. Claude reads it to learn from your run.
- Tell the user: paths, length, score with its misses, motion numbers, visual-gate result (independent or self).

## Boundaries
- Your files only: your project folder `~/<slug>-short/`, your `src/videos/<slug>/`, entry and `public/<slug>/`,
  and new `cartoon/assets/characters/<prefix>_*`. Do not edit other videos, `src/Root.tsx`, skill files, Claude's memory, or the workbook.
- No git commits, uploads or publishing. Ask before anything that costs money or credits (Meshy, ElevenLabs, Colab beyond the plan).
- Another session may be rendering at the same time: check `ps` before heavy jobs, never kill other processes, never touch other sessions' Colab VMs.
- Delete only your own superseded renders.

## Where the detail lives
- `references/review-gate-30.md` - the 30-point gate (PASS >= 25, no hard blocker).
- `references/anti-loop.md` - round budget, stop rules, mistakes not to repeat. Read before Step 4.
- `references/rejections.md` - every fault the user sent back, with the fix. Read it before step 3 and again at step 5.
- `references/hand-grips.md` - how hands hold props (order of work, grip types, wrap-angle check, review sheets, kit code).
- `references/independent-review.md` - how to get a fresh reviewer from inside Antigravity.
- `references/report-template.md` - REPORT.md format.
- Claude's memory (read-only for you, background and per-short lessons):
  `/Users/hemendra/.claude/projects/-Volumes-Learning-KevitChannel2DAnimation-cartoon/memory/`. `MEMORY.md` is the
  index. Most useful: `four-shorts-2026-11-17.md`, `shorts-scenes-not-stickers.md`, `lakepalace-short.md`,
  `msl-short.md`, `doorway-short.md`, `sniff-short.md`, `trainx-short.md`, `lingaraj-short.md`, `dharmapada-short.md`.
  Memory is what was true when written; check a path exists before relying on it.
