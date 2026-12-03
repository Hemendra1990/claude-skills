---
name: cartoon-3d-short-v2
description: Make a high-energy, high-retention ~55-65 s vertical 3D animated story short (1440x2560 @ 30fps) with an upfront "how do we generate this video?" question (Hybrid colourful state-vs-state genre using every character style, or a single-style short) and a 5-style Character Picker (1. Pixar/Vinyl-Chibi 3D Stickman, 2. Simple/Classic 3D/2D Stickman, 3. Ramu Kaka / ToonStudio Style, 4. Bold Vector 2.5D Card Cast, 5. Hand-Inked Cel or Stylized Period Blender 3D Cast) AND a mandatory anti-still-frame Dynamic Motion Gate (540p draft must PASS motion_check.py before any 2K render). Use whenever the user asks for a new cartoon 3D short and wants to pick the character style, wants the Pixar/vinyl-chibi stickman look, wants to choose among the channel's 5 character styles, wants a state-vs-state "Why are two Indian states fighting over X" short like the rasagola, hapus or Gir lions videos, wants a hybrid of all character types, or invokes /cartoon-3d-short-v2. Does not modify cartoon-3d-short.
---

# Cartoon 3D Story Short v2 — Multi-Style Cast + Anti-Still-Frame Pipeline (`cartoon-3d-short-v2`)

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

This is a standalone upgrade over `cartoon-3d-short` (leaving `cartoon-3d-short` completely untouched). It combines:
1. **Upfront 5-Style Character Picker** — every new short explicitly lets the user choose which of the channel's 5 character styles to use (instead of silently defaulting to one look).
2. **NO DANCING PUPPETS — Mandatory Word-by-Word 3D Visualisation:**
   - **BANNED:** Characters standing in a line bobbing, bouncing, and waving their hands ("dancing puppets") while the narrator talks about something else.
   - **REQUIRED:** Every single spoken phrase (`1.5–2.5 s`) must have a **literal, animated 3D visualisation or physical transformation synced to those exact words**: growing/extending geometry (`drawRange`/curve growth), rapid piece-by-piece speed-builds, 3D relief maps with popping pins, rising gauges/counters, underground/anatomical cross-section cutaways, spreading rot/rust/fracture physics, route/market diagrams in 3D, or characters physically performing the exact verb spoken (digging, coiling a vine, hammering, leaping back from a snapping cable).
   - **Hard Pre-2K Motion Gate:** Prove it with a mandatory 540p `motion_check.py` PASS (`<= 45%` low seconds, `mean >= 5.0`) BEFORE rendering 2K.
3. **Full Katoon Quality & Delivery Standards** — follows `~/.claude/skills/katoon-video-playbook/SKILL.md` (fact-checked primary sources, VoiceStudio/ElevenLabs narration, Thanjavur `-14 LUFS` mix, 8-frame cross-dissolves, real-reference bokeh-blurred `TRUE FACT` EndCard, independent visual gate A–M, `gate30.py >= 25/30`, `YOUTUBE.md`, `REPORT.md`).

> **Rule of precedence:** Read `references/character-styles.md` for the chosen style's exact kit and `references/motion-playbook.md` before staging shots. If the user passes `dont ask question`, default to **Hybrid colourful state-vs-state** when the topic is an Indian state-vs-state / two-sides rivalry (the owner's liked genre, `references/hybrid-colourful-genre.md`), otherwise **Style 1 (Pixar / Vinyl-Chibi 3D Stickman)**, **Old pipeline** (or `Katoon Original` if requested), **VoiceStudio local free (`ca2b8a4d`, speed `0.76`, gap `0.04`)**, and **Mac Three.js/Remotion** unless overridden.


> **Proven run + reusable prompt (2026-12-01):** `references/proven-recipe-moscow.md` holds the copy-paste prompt that produced the Moscow church-pool short (24/24 katoon score, motion PASS, all owner beats met) and why each rule exists. When the user asks for "a video at this level", "same quality as the Moscow/church video" or gives no other brief, follow that recipe: peak-moment-first script, scene connection graph, every line shown literally in real 3D (no pictures of the thing), dense national-colour world, swimPose/foam for water, 540p motion gate, `score_short.py --bands katoon` >= 22 (scorer fixes listed there), independent visual gate, 3D-rendered thumbnails (9:16 + 16:9), tags.

> **Hard-won QA learnings (`rootbridge-short`, 2026-12-01, `gate30 27/30 PASS`, `0` visual blockers):** Read [`references/rootbridge-qa-learnings.md`](references/rootbridge-qa-learnings.md) before writing world/shot code so you pass the independent visual gate on Round 1: full `±1.6 m` tree-footprint `minGroundY` grounding, per-frame dynamic anchoring of moving bridge/cable rods, hiding `worldBgGroup` on elevated dioramas, radial + camera-sightline clearance for map pins vs. trees, single-direction spaced deck walkers, 1:1 crop verification after any character nudge, fast surgical `--frames=f0-f1` shot patching, and text-free hero art + PIL channel typography for 9:16 & 16:9 thumbnails.
---

## Step 0: Opening Questions (Ask Once, Bundle Together)

Before researching or building any new short (skip anything the user already answered, or skip all if the user explicitly says `dont ask question`), ask questions 1, 3 and 4 in ONE `AskUserQuestion` call (max 4 questions, max 4 options each; "Other" is added automatically). Only when question 1 picks a single-style option, ask question 2 (plus question 5 if the style is a Blender one) in a short second call:

1. **How do we generate this video?** *(REQUIRED, user rule 2026-12-03: "ask us how we want to generate the video". Never silently assume!)*
   - **Hybrid colourful state-vs-state (Recommended for India rivalry topics)**: the genre the owner liked (rasagola, hapus, Gir lions). Every channel character style in one ink-outlined three.js world, each style with one story role (pill-card leads + crowds, vinyl-chibi experts, mocap stickman reporters/lawyers, ToonStudio villagers, inked-cel flashback, vector animals). Festive, crowded and feature-rich, with one colour palette per side and a two-language question ending. Recipe, kits, team and gate lessons: [`references/hybrid-colourful-genre.md`](references/hybrid-colourful-genre.md).
   - **Single-style story short (Moscow recipe)**: one character style for the whole film, peak-moment-first script, scene graph ([`references/proven-recipe-moscow.md`](references/proven-recipe-moscow.md)). Ask question 2 for the style.
   - **Single-style explainer/mechanism short**: one style plus cutaways, growth/build animation and maps for a "how/why it works" topic. Ask question 2 for the style.
2. **Character style** *(second call, only for a single-style answer to question 1; Hybrid uses every style, one story role each, so skip it)*:
   - **Pixar / Vinyl-Chibi 3D Stickman (Recommended)**: warm porcelain chibi heads, big glossy 3D oval eyes + dual catchlights, sculpted 3D hair/hats, smooth **jointless** matte-charcoal rubber-hose limbs, puffy off-white 5-finger gloved hands, plush sculpted 3D outfits (`vinyl_cast.ts` in Three.js or `vinyl_stickman.py` in Blender Cycles).
   - **Simple / Classic Stickman (Older)**: matte-white round heads with painted Canvas expressions, skinny black ball-jointed Mixamo-rigged 3D limbs driven by 37 CC0 mocap clips (`gangasagar3d/cast/stickman.ts`), or flat 2D SVG FK stickman (`stickman-long/.../rig.tsx`).
   - **Ramu Kaka / ToonStudio Style**: classic Indian cartoon anatomy, `#3A2416` dark-brown ink outlines, cel-shadow crescent, glossy sclera eyes, 9 mouth visemes, Ramu Kaka / village archetypes (2D cutout sprites via `render_sprites.py` / `toonstudio-cutout-pipeline` OR 3D toon-shaded Blender village cast via `village-world-3d/scripts/people.py`).
   - **Bold Vector 2.5D Cards (Royal / Lit-World)**: crisp Canvas2D flat-shaded vector people & animals (`royal_cast.ts`, `animals.ts`, `elephant_family.ts`, `farm_creatures.ts`) on lit `600×1000` billboards (`NOINK` layer) in a Three.js world (or the 2.5D bean-head variant per `ceaser-shorts-video`).
   - *(via "Other")* **Specialty**: **5A Hand-Inked Dip-Pen Cel 2D-in-3D** (`inkcel-3d-short`, sepia ink `#170b08`, caricatures) or **5B Stylized Period / Realistic Blender 3D** (`england-shorts/kits/lib/`, `zelva-shorts-3d`, `zackd-3d-shorts`, solved hand grips).
3. **Pipeline:** `Katoon Original` (`~/.claude/skills/_katoon_original/ORIGINAL.md`, Mor mascot, teal ink, Baloo captions) or `Old pipeline` (standard bright cartoon look).
4. **Voice engine & pace:** `VoiceStudio local free (0.76 pace)` (default `ca2b8a4d` EN / `6c838cac` HI, `engine=omnivoice`), `VoiceStudio faster (0.875 pace)`, or `ElevenLabs` (check credits first).
5. **Render host (second call, only if using Blender Styles 1-Blender, 3-Blender, or 5B):** `This Mac` or `Google Colab GPU` (`colab-blender`). *(Three.js/Remotion styles, Hybrid included, run fast locally on Mac.)*

See [`references/character-styles.md`](references/character-styles.md) for full specs, code entry points, strengths, and visual rules of all 5 styles.

---

## Step 1–2: Topic, Primary-Source Fact-Check & High-Velocity Beat Script

1. **Topic & Independent Fact-Check:**
   - Pick a fresh **"Why + surprising real story"** (prefer India topics when fitting; verify zero duplicates in `history-doc-long/references/channel_log.json`).
   - Verify EVERY number, date, place, and scientific/historical claim against at least two primary/authoritative sources (Wikipedia is a pointer only). Run an independent fact-checker subagent on the draft script before generating audio.
2. **Script (`voice.txt`, ~155–185 words, 52–62 s) + Action Beat Sheet (`SCRIPT.md`):**
   - Lint with `$PY ~/.claude/skills/retention-story-short/scripts/lint_script.py voice.txt` -> **100% HARD & SOFT PASS**.
   - **Word-by-Word Visualisation Table (NO Dancing Puppets!):** Before writing a single line of Three.js/Blender code, map EVERY 1.5–2.5 s clause in `SCRIPT.md` to a **literal animated 3D visual transformation** synced to the exact words:
     1. **Literal animated phenomenon** (e.g. roots physically elongating via curve growth, planks flying in for a 3-day speed-build, 3D map zooming & lighting up 76 pins, glass rain gauge filling past 11,000 mm, rust spreading & steel strands snapping with sparks, underground soil cutaway showing roots branching, anatomical cross-section merging two cores into one — NEVER "characters standing and waving while narrator explains"!),
     2. **Purposeful character verb** (characters ONLY appear when doing the exact physical verb — digging, coiling a root, recoiling from a break, walking loaded to market — or are omitted cleanly during pure map/cutaway/mechanism shots), and
     3. **Camera energy** (fast zoom-in, tracking follow along growing object, orbit around cutaway, crane reveal, impact shake `KICKS`).
   - Aim for **24–36 distinct visual beats/shots** across 60 seconds (average **1.6–2.4 s per beat**, NEVER a 4–5 s static puppet hold!).

---

## Step 3: Voice, Word Timings & Mastered Audio Mix

1. **VoiceStudio (`http://localhost:3900`, `engine=omnivoice`):**
   - Generate **one line per call** (`make_voice.py`), check every line with `voice_check.py` (re-roll seeds if any word mispronounces or drifts > 2 st; verify homophones like `routes` vs `roots` in `captions.json`!), squeeze pauses `<= 0.15 s`, level to `-16 LUFS`.
   - Build exact word-synced `captions.json` (1–2 words per pop, zero typos, zero untranslated tofu glyphs — ASCII `-` not `·` if font lacks middle dot).
2. **Audio Mix (`audio/mix.wav`, 48 kHz stereo):**
   - Master to **`-14.0 LUFS`**, true peak **`<= -1.2 dBTP`**, `LRA 1.7–2.5 LU`.
   - Keep music + ambience bed calibrated so `voice over bed dB` lands cleanly inside **`19.3–22.5 dB`** (ducked per word), with **3–4 broadband hook hits in the first 3 s** and crisp foley synced to every physical action + unducked EndCard card-slap SFX.

---

## Step 4: Cast Setup & Approval Gate (Matching the Chosen Style)

Load the exact kit for the user's chosen style from [`references/character-styles.md`](references/character-styles.md):

| Style | Primary Runtime | Starting Kit / Reference Code | Hand-Grip Rule |
|---|---|---|---|
| **1. Pixar / Vinyl-Chibi 3D Stickman** | Three.js/Remotion OR Blender Cycles | `elephants-bees/src/videos/rootbridge/cast/vinyl_cast.ts` · `vinyl-stickman-test/scripts/vinyl_stickman.py` | `setWorldGripHand` (Three.js) / `hand-grips.md` (Blender) |
| **2. Simple / Classic Stickman (Older)** | Three.js/Remotion (37 mocap clips) OR 2D SVG | `elephants-bees/src/videos/gangasagar3d/cast/stickman.ts` · `stickman-long/.../rig.tsx` | Clip + wrist socket alignment |
| **3. Ramu Kaka / ToonStudio Style** | 2D Cutout Sprites in 3D OR Blender Village 3D | `cartoon-3d-short/templates/characters/render_sprites.py` + `sprites.ts` · `village-world-3d/scripts/people.py` | Puppet hand swaps / `people.py` hand-in-torso space |
| **4. Bold Vector 2.5D Card Cast** | Three.js/Remotion (`NOINK` billboards) | `cartoon-3d-short/templates/characters/royal_cast.ts` + `animals.ts` / `farm_creatures.ts` | Drawn inside Canvas2D pose |
| **5A. Hand-Inked Dip-Pen Cel** | Python dip-pen cards in Three.js world | `elephants-bees/src/videos/inkcel1/cast/draw_cast.py` (`inkcel-3d-short`) | Drawn in `inkkit.stroke()` |
| **5B. Stylized Period / Blender 3D** | Blender 5.2 (EEVEE / Cycles) | `~/england-shorts/kits/lib/{ckit,gkit,tkit,vkit,grips}.py` · `englandusa3d/cast/rig.ts` | Strict `katoon-video-playbook/references/hand-grips.md` |

- **Hybrid genre:** one CAST builder makes every style's ids and poses behind the single `makeX(id) / pose / place` API (copy `elephants-bees/src/videos/girlion/cast_*.ts` + `CAST_API.md`), plus a `lineup_world.jpg` with all styles in one world. Shot builders never edit cast files. See `references/hybrid-colourful-genre.md`.
- **Cast Sheet Gate:** Render a full cast turnaround/pose/expression sheet (`1080×1920` or `900 px` hand-grip sheet for prop holders), open at full size to verify zero detached trims, zero rail/head/prop collisions, and clean prop grips. Show to the user for approval (unless the user said `dont ask question`).

---

## Step 5: World Build & Anti-Still-Frame Staging (Read `references/motion-playbook.md`!)

1. **Zero Stand-In Worlds:** Use modelled GLB flora/buildings/vehicles (`assets.ts` / BlenderKit), procedural bark/rust/water/stone CanvasTextures, grounded assets (sink trees deep into sloped banks, NEVER floating trunks/rails/rocks), and bright daylight exposure (`HSV V >= 0.60` on every beat).
2. **Non-Negotiable Dynamic Motion Rules (Why Shorts Never Feel Boring):**
   - **Never park leads stationary for > 1.5 s:** Characters must actively **walk/run across frame, leap, duck, point-and-turn, build, dig, pour, throw, or react with big torso leans & full-arm sweeps** (visible silhouette displacement every second!).
   - **Cut / Reframe Every 1.5–2.2 s:** Break every spoken sentence into 2–3 contrasting angles (wide establishing action -> tight expressive reaction CU -> dynamic prop/mechanism insert -> sweeping crane/orbit).
   - **Active Multi-Layer World Motion:** Every exterior shot needs at least 2 continuous background/foreground movers — briskly walking crowds crossing lanes, flowing textured water/rapids, driving vehicles/boats, falling rain/embers/sparks, swaying trees/banners, gliding birds, or animated 3D cutaway mechanisms.
   - **Varied Camera Moves + Beat Kicks:** Alternate fast whip-zooms, tracking dollies, orbits, vertical cranes, and 7-frame impact camera shakes (`KICKS`) on physical hits. Never hold a flat static frame `>= 4` frames!
   - **First 2 Seconds Rule:** Open immediately on action + unobstructed expressive faces + the core story hook prop; do NOT cross-dissolve across `t = 2.00 s` (`S01a` ends `>= f=68` so `00.00s..02.00s` has zero dissolve ghosting).
   - **EndCard Rule (Last ~2.8 s):** Real verified documentary photograph with license credit + 2 fast-typing primary-source cards over a **Gaussian bokeh-blurred (`radius >= 14 px`) bright frosted backdrop** so zero sharp faces are sliced by cards and EndCard brightness stays `>= 0.62 V`.

---

## Step 6: Stills Inspection + MANDATORY 540p Pre-2K Motion Gate

**NEVER jump straight to 2K without passing BOTH checks below:**

1. **Full-Size Beat Stills Audit (`RootbridgeSheet` / `<Slug>Sheet`):**
   - Render 1 mid-frame still per shot + opening `0, 15, 30, 45, 60` + EndCard mid/end (~15 s total).
   - Open EVERY still at full size with `read_file` and verify: zero floating props/trees/rails, zero edge-sliced faces, zero caption/badge overlap on faces, zero interpenetration, every shot literally shows its spoken words.
   - Run geometric grounding check (`check_grounding.py` / `inside_check.py`) -> write `qa/inside_<slug>.json` with `0` issues.
2. **HARD 540p Draft Motion Gate (`motion_check.py` — takes ~45 s!):**
   - Render a fast full-length `540×960` draft (`--concurrency 4 --crf 22`) and run:
     ```bash
     PY=~/.cache/retention-short-venv/bin/python
     $PY ~/.claude/skills/retention-story-short/scripts/motion_check.py out/draft_540p.mp4
     ```
   - **PASS requirement:** `seconds with subject motion < 3 <= 45%` **AND** `mean subject motion >= 5.0`!
   - **If FAIL:** Inspect the exact `low seconds:` list. Do NOT add fake ugly confetti or bird swarms over faces; fix the actual dull seconds using `references/motion-playbook.md` (add real walking/running paths, prop crashes/builds, faster camera orbits/zooms, cutaway animations, or split long holds into 2 punchy beats). Re-render the 45 s 540p draft until **`motion_check.py` prints `PASS`**.

---

## Step 7–9: 2K Final Render, Independent Visual Gate, `gate30.py` & Delivery

1. **Check disk first** (`df -h` / `disk_guard.py`; always set `TEMP=/Volumes/Learning/remotion-tmp TMP=/Volumes/Learning/remotion-tmp`).
2. **Render 2K + Dissolve Handles + Finish:**
   - Render `1440×2560` @ 30 fps (`--crf 16 --gl=angle --concurrency 2`) + 8-frame dissolve handles.
   - Composite smooth 8-frame cross-dissolves (0 hard cuts), crisp word-synced captions, ASCII badges, bokeh-blurred live `TRUE FACT` EndCard, and mastered `audio/mix.wav` (`-14.0 LUFS`).
   - Encode `*_2K.mp4` (`1440×2560`), `*_phone.mp4` (`1080×1920`, CRF 18), and `*_share.mp4` (`720×1280`, ~20–24 MB).
3. **Independent Visual Gate + `gate30.py`:**
   - Extract 30 final beat frames (`beat_frames.py`) from `*_phone.mp4` into `qa/frames/`.
   - Launch a **fresh independent visual reviewer subagent** (`invoke_subagent(TypeName="self", ...)`, zero builder context) to audit every full-size frame against `visual_gate.md` (A–M) and `rejections.md`, writing `qa/visual_gate_review.md` with header `VERDICT: PASS|FAIL` / `REVIEWER: independent` / `BLOCKERS: N`.
   - Fix any blockers (max 3 rounds, log every round in `qa/LOOP_LOG.md`), then run:
     ```bash
     $PY ~/.claude/skills/katoon-video-playbook/scripts/gate30.py FINAL_2K.mp4 \
       --voice voice.txt --review qa/visual_gate_review.md \
       --inside qa/inside_<slug>.json --out qa/gate30_final.json
     ```
   - **Ship condition:** `gate30 >= 25/30`, **0 hard blockers**, AND **`motion_check.py` PASS**.
4. **Deliver:** Write `YOUTUBE.md` (verified sources, CC photo credit, AI/dramatisation disclosure, two-sided pinned comment) and `REPORT.md` (verbatim `gate30.py` table, `motion_check.py` numbers, visual-gate verdict, open misses).
