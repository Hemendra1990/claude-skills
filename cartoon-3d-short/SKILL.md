---
name: cartoon-3d-short
description: Make a ~55-70 s vertical cartoon story short in the "2D characters in a colourful 3D world" style (proper 2D cartoon characters in the channel's ToonStudio look - bezier silhouettes, cel shading, glossy eyes - as cards in a painted 3D world with black ink lines, saturated sky, depth-of-field backgrounds, gliding cameras, VoiceStudio narration (continuous, loud, gap-free), synthesized SFX + march-style music), rendered with three.js inside Remotion. Proven on "The Bridge That Fell for a Song" (2026-10-31) and "The Ant That Picks the Lion's Dinner" (2026-11-02, v2 cast + VoiceStudio). Use when the user asks for another video "like the bridge video", "like the soldiers/bridge short", "in that cartoon 3D style", a history/science story short with cartoon characters in 3D, or says "use the cartoon short skill".
---

# Cartoon 3D story short (three.js + Remotion)

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Shorts`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Proven example: **The Bridge That Fell for a Song**. It is an original 67 s short about the 1831 Broughton bridge and 74 soldiers marching in step.
- Code: `src/videos/bridge/` of your Remotion project (composition `BridgeShort`, 1080x1920, 30 fps).
- Script, voice and sound: `~/bridge-short/`.
- Style research: `references/`.

The style reference is a channel studied privately (`references/`: STYLE_BIBLE.md, reports/*.md, frames/).
- Those videos are private study material. Never upload, publish or send them.
- Never copy their scripts, characters or shots. Story, characters and voice are always OUR OWN.
- Never say the channel's name in a voice-over or description.

## Step 0: Old pipeline or Katoon Original? Ask EVERY video (user rule 2026-11-24)
Before any research or building, the first reply to a new short asks with AskUserQuestion and waits:
**"Pipeline for this video?" -> Katoon Original (Recommended) / Old pipeline.** Bundle it with the house questions (voice engine,
Blender host, voice pace) in the same call. Never assume the answer or reuse the last video's.
- **Katoon Original:** read `~/.claude/skills/_katoon_original/ORIGINAL.md` first and follow it on top of this skill: Mor the 3D
  peacock mascot, own palette and teal ink (#0E3B43, never the navy reference ink), Baloo captions, format and narrator choice (second question call), mute test and
  `score_short.py --bands katoon`. Where ORIGINAL.md and this file disagree, ORIGINAL.md wins for that video.
- **Old pipeline:** this file exactly as before; ignore ORIGINAL.md.
Why: YouTube's "inauthentic content" rule (July 2025) and our look being measured off other channels (ORIGINAL.md, Why).

User rules that apply:
- **Visual gate before delivery (user rule 2026-11-16):** run retention-story-short `references/visual_gate.md` on every 2K: floor check on drawn pixels, intersection and card-plane checks, the `beat_frames.py` frame pack and an independent reviewer answering checklist A-M. Vehicles, trees and buildings must be modelled assets, never stand-ins. Metrics do not catch these faults.
- **Version 2 (2026-11-11):** total length 51-58 s; the last 2.6 s are a real-reference end card (real photo with credit + real headlines as text);
  the look is the crisp look in retention-story-short `references/crisp_look.md` (detailed textures, standing grass, sharpened neutral grade,
  ornamented costumes in different colours, objects at least a quarter of the frame when named); start from retention-story-short
  `templates/crisp_world/`. Where older lines below give 55-70 s, "cut after the last word" or the lit/painted world, this bullet wins.
- Captions ON for new shorts (user decision 2026-11-05, see the retention-story-short skill). Older rule was none.
- English only.
- Voice: one steady tone, generated with **VoiceStudio** (never macOS `say`). Continuous and loud: no gaps or silences
  between words or sentences (internal pauses <= ~0.15 s), even level throughout.
- Characters: **proper 2D cartoon characters** in the channel's ToonStudio look (see step 6). Bean heads, stick limbs
  and ellipse/capsule "primitive" animals are rejected by the user - never use them.
- Jokes are researched real facts.
- Standard mix for new shorts: the Thanjavur levels (user rule 2026-11-20): -14 LUFS, music ~12 LU under the voice, per-word duck; see retention-story-short "Default mix levels". (The 2026-11-05 19 LU bed was too quiet on a phone; older rule was music +3 dB, SFX -6 dB.)
- Final export 2K vertical: 1440x2560, `--scale 1.3333333333333333` (a shorter value gives a non-integer height and Remotion aborts). Render it straight away: no 480p preview gate and no approval step (user rules 2026-11-05).
- Opus max verifies every check.
- Save after every step.
- "Just do it": once the user asks for a short, research and write without waiting. **One exception (user rule 2026-11-05): design the characters first, show them, and wait for approval before building or rendering.** See the retention-story-short skill, then render and deliver the 2K.
- Every short starts from live internet research (step 0) and passes the engagement checklist (step 2b).
- Backgrounds are always crowded: extras and dense set dressing behind the action in every shot (user rule 2026-11-08; the bar is in retention-story-short SKILL.md, Crowded backgrounds).
- World look for new shorts: the lit three.js world in retention-story-short `references/lit_world.md` (real sun shadows, N8AO, thin navy outlines, bloom), which replaces the two-tone painted world below (user feedback 2026-11-08).
- Trees, plants, vehicles and furniture are modelled assets (BlenderKit to GLB, retention-story-short `templates/blender_kit/` and `templates/crisp_world/bk.ts`), never sphere-and-cylinder stand-ins (blind reviews 2026-11-12).

## Pipeline
**Voice engine: ask first (user rule 2026-11-20).** In the same first reply to a new video, ask which voice engine to use: **ElevenLabs** (user's Starter plan, ~36k credits a month: check `python3 ~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py credits` first; library storytellers incl. Hindi; model `eleven_v4` with audio tags `[whispers]` `[laughs]` `[angry]`; key in the cartoon project's `.env`, never in code or chat; pick voices by ear with `cartoon-3d-film/scripts/eleven_audition.py`; record with `film_voice.py` using cast entries `{"engine": "elevenlabs", "voice_id": ...}`; a full 8-minute Hindi script is roughly 8-10k credits a pass) or **VoiceStudio** (local and free, locked clone profiles; every call must send `engine=omnivoice`). Tone guide for both: `stickman-long/references/voice_tones.md`.

**Blender host: ask first (user rule 2026-11-13).** In the first reply to a new short request, before any Blender work, ask one question: run Blender on Google Colab (L4 GPU, skill `colab-blender`) or on this Mac. Combine it with any other opening question and skip it when the request already says. On Colab, follow `colab-blender` (`cb.py up`, push, run, pull, `down`).

0. **Trend research (every short, never skip).** The topic must answer what is working on YouTube THIS WEEK.
   - Read YouTube itself: navigate Playwright to a search page, run `templates/research/yt_trends.js` in `browser_evaluate` (this-week filter, a dozen queries). WebSearch alone gives stale listicles, not a ranking; say so if YouTube is unreachable.
   - Rank by views per day, ignore spam, politics and kids-channel farms. Extract the FORMAT that is working ("dramatic animals", "caught on camera", "worst day ever"), not a video to imitate. Never copy a trending video's content, characters or jokes.
   - Add one WebSearch for this week's news hook, then match 3-5 true stories to the format and pick the one with the best opening image. Record the trend evidence (title, views, age) at the top of SCRIPT.md.
1. **Topic and facts.** Pick one surprising true story with a physical cause and effect (it should be visual), plus a simple everyday analogy that explains it.
   - Write the facts with their source at the top of `SCRIPT.md`.
   - Check every specific against a primary or independent page (fetch it, do not trust a search summary). Popular retellings are often wrong (seen: Wheeler "arrested the same night" was really 3 months later). Single-source details are dropped from the voice-over and listed under "Not used".
   - Hunt for the funniest true detail: the best jokes were found in the sources, not invented (the beret, the $36, "Tinsley took his cow and vanished").
2. **Script** (~3.7 words/s, 55-70 s). Beat formula from the bridge short:
   - **Hook:** the absurd fact in one line ("Seventy-four soldiers knocked down an iron bridge just by walking across it.").
   - **Setting:** year, place, pride.
   - **Action:** escalation over three or four beats, each a little bigger.
   - **Snap:** the moment it breaks.
   - **Deadpan double line:** "Luckily ... / Unluckily ...".
   - **Explanation:** one physics idea through an everyday analogy (the kid on a swing).
   - **Consequence:** the rule it created.
   - **Callback twist:** the ending.
   - Never describe on screen what the viewer already sees.
2b. **Engagement checklist (fix the script before any voice is generated).**
   - **First 2 seconds:** the absurd image is on screen with the first word; no title card, no slow establishing shot. The hook shows the gag happening, it does not describe it.
   - **Gag rate:** a new visual joke, reveal or escalation at least every 5 s. Write the shot list next to the script and cut any beat with no new picture. Physical comedy beats narrated comedy: it survives muted phones and translation.
   - **Open loop:** plant a question early and hold the answer ("But here's the crazy part...") around the 40 % mark, where retention falls.
   - **Rule of three, then break it:** repeated structure with a twist ("Timber! Timber! Timber! ... Dinner time? Too exciting! Timber!").
   - **Deadpan double line** and **one quotable line** a viewer would repeat in the comments.
   - **Payoff in the last 3 s:** the last line calls back to the hook and lands a laugh, and the last frame still has a visual button after the voice ends (the loop point). Prefer an ending that makes viewers rewatch or comment. Never end on a moral or a "subscribe".
   - **Length:** 55-68 s; cut anything that only explains. Write `TITLE`, `DESCRIPTION` and a thumbnail idea into YOUTUBE.md as a curiosity gap that does not lie.
3. **Voice (VoiceStudio).** Ask the voice pace every short (user rule, confirmed 2026-11-20): 1999 style (`--speed 0.76 --gap 0.04`) is the default option, faster 0.875 the other (retention-story-short Narrator); skip the question only when the request names it.
   The VoiceStudio app (`/Applications/VoiceStudio.app`, local OmniVoice backend on
   `http://localhost:3900`, check `curl localhost:3900/health`; ask the user to open the app if it is down) generates the
   narration with the saved profile **"Shorts Narrator (EN)"** (id `3fd58826`: design voice "male, middle-aged, low pitch,
   american accent", seed 42) so every short has the same narrator. Run `templates/voice/make_voice.py voice.txt` in the
   short's `voice_vs/` folder (one script line per line of voice.txt):
   - one `POST /generate` per LINE (`profile_id`, `seed`, `num_step=32`, `speed` ~1.07). Long-form single takes drop or
     garble whole sentences (seen: "moved to a new plant", a missing 25-word stretch) - never generate the script in one call.
   - every line is checked by faster-whisper against its text (word match >= 0.9) and regenerated with a new seed if it
     drifts; numbers are spelled as words in voice.txt ("two thousand three"), hyphenated words unhyphenated.
   - pauses inside each line are squeezed to <= 70 ms, lines are joined with a 60 ms breath, then a slow leveller +
     4:1 compressor + peak limiter give an even, loud read at -16 LUFS, peak -1.5 dBFS (the mix masters to -15).
   - word timings come from ASR on each line separately (no initial_prompt: it makes whisper invent words) shifted by
     the line offset -> `words.json` (+ `lines.json`). Check the printed transcript against the script.
   - If the voice is replaced after the picture is built, do not re-time every literal: build a beat-locked time warp
     (`timewarp.json`, new s -> authoring s, anchors on matched words, every story-beat word forced in, others >= 0.7 s
     apart) and map frames through `toOld()` in story.ts / Bridge.tsx; the audio script remaps its beats with the
     inverse warp `W()` (see `templates/audio/short_audio.py`).
4. **Shot plan** in `story.ts`: copy `templates/bridge/` (the final bridge source, same as `src/videos/bridge/` of your Remotion project) to `src/videos/<name>/`, register a new composition next to `BridgeShort` in `src/Root.tsx`, and rename it.
   - `SHOTS`: id, a/b frames, light day/golden, crowd mode, `tau` story time.
   - `XFADE`: crossfades at place/time changes.
   - `FLASH_AT`: a white flash after the hook.
   - `CAMS`: per-shot keys `{f, dur?, cut?, s: f => {pos, look, fov, roll}}`.
   - `KICKS`: impact flip-shakes.
   - `DOF`/`dofAt`: lens blur per beat.
   - `FOREGROUND`: near framing props.
   - Every visual reaction lands 0-3 frames before its word.
5. **World.**
   - `lights.ts`: LIGHTS plus the LOOK sky/river/cloud palette per light.
   - `shade.ts`: two-tone shading and `untone()`.
   - `build.ts`: town, houses and Kenney CC0 kit props, recoloured, with sight-line culling of anything blocking a camera.
   - `paint.ts`: HD Canvas2D painted textures with seams painted in as dark tints.
   - `world.ts`: sky shader, fog = horizon colour, river, per-frame posing, sun frozen per shot and camera-relative.
6. **Characters (proper 2D cartoon cast, ToonStudio look).** The bar is the channel's ToonStudio reference sheets
   (e.g. `cartoon/build/sheets/gajju_reference_sheet.png`): clean bezier silhouettes with real anatomy, one dark-brown
   outline `#3A2416` of constant weight (~0.9 % of character height), flat colour + a cel-shadow crescent away from an
   upper-left key + a soft highlight, big glossy eyes (white sclera, large dark iris `#231815`, two white glints, lids for
   expressions, thick brows), blush `#D07A62`, shaped mouths (inside `#5E1A1A`, tongue `#D8605A`, teeth `#FFFDF5`).
   - **People (and any existing channel character):** render the channel's own ToonStudio rigs as transparent sprites
     with Blender and use them as cards (`templates/characters/render_sprites.py`; run from the cartoon repo with
     `TOONSTUDIO_BLENDER=/Applications/Blender.app/Contents/MacOS/Blender PYTHONPATH=$PWD uv run python ...`; pick
     pose gestures wave/point/shrug/hands_on_hips + expressions happy/laugh/sad/angry/surprised/thinking/scared). Copy
     the PNGs to `public/<name>/sprites/`, preload them with the kit (`templates/characters/sprites.ts`) and draw them on
     the 600x1000 person card (feet at y 975).
   - **Bold vector cast (approved house style for shorts, 2026-11-05):** `templates/characters/royal_cast.ts` (sheets `royal_cast_sheet.jpg`, `royal_cast_poses_sheet.jpg`, dev comp `RoyalCastSheet.tsx`): Canvas2D people on the 600 x 1000 card with big clean faces, one pure garment colour, a thick outline, and necks built into `head()`. Characters: maharaja, priest, edward, duke, prince, queen, sailor, surgeon. Start new shorts from this, per the character gate in retention-story-short; ToonStudio sprites stay for long films.
   - **Animals / new creatures:** layered vector puppets in `templates/characters/animals.ts` (elephant, lion, zebra,
     buffalo, two ant species): drawing kit `tube()` (jointed limbs along Catmull-Rom centre lines), `cel()`, `eye()`,
     `brow()`, `mouth()`, `blush()`, `legChain()` gaits (stand/walk/run/crouch/pounce/sit/graze/brace/back); 1000 x 900
     design canvas, soles at y 870, facing left, legs drawn BEFORE the body so it covers the hips. New species follow
     the same construction. `templates/characters/beach_creatures.ts` (sheet: `beach_creatures_sheet.jpg`) adds a
     sperm whale (1400 x 700, belly y 640; expr/bloat/mouth/fluke), a seagull (500 x 500, feet y 470;
     stand/walk/peck/fly/flee + flap phase) and fx: blubber chunks, stink lines, dynamite bundle; its kit is exported.
     `templates/characters/elephant_family.ts` (sheets `elephant_family_sheet_*.jpg`) adds a baby-proportioned calf + adult
     cows (mum/aunt/gran): 6-point trunk poses TR_* blendable with `mixPts`, calf poses stand/walk/run/trip/plant/sit/kneel/
     belly/cling with `from` + `blend` for smooth pose changes, `mud`/`wet` coats (transparent canvas), tongue, tusks.
   - `templates/characters/farm_creatures.ts` (sheet `farm_creatures_sheet.jpg`): goatFront (head-on, tips over sideways in
     the card plane, `stiff`, `ripped`, `old`, `sweat`, `quiver`), goatSide (stand/walk/run/graze/stiff), zebu (sacred cow), dog.
     **Comedy trick: a head-on card rolled about its outer foot falls like a plank and keeps its eyes on the viewer; a side-view card cannot do this.**
   - **Reusable people already built** (cartoon/assets/characters/<id>): dale (trucker),
     hank (engineer, yellow `hard_hat`), gus (grey veteran), ray (cameraman), bud / lou (1970s American onlookers),
     timmy (kid), tinsley (old man, `beret`), mayberry (country doctor), mcarthur (big confident man, yellow shirt),
     clifton (skinny sly friend), prof (professor, glasses), officer_pitt (US police, `police_cap`).
     New looks: write character.json, then `expand_design` -> puppet.json; `render_cast_example.py` renders a cast list. Gestures worth knowing: clap, cheer, hero_pose, gloat, hold_phone, rub_eyes, hands_on_cheeks, pound_door, read_book, tap_board, hand_up. Western looks come from village_man_3q with collar_shirt/plaid_shirt + trousers and palette hair/skin;
     `mustache_short_beard` needs `beard`/`beard_light` palette keys.
   - **Reference sheet first:** render every character x pose x expression on the dev composition
     (`templates/characters/Sheet.tsx`, `COMP=<Name>Sheet POST_TOGGLES='{"page":0}' node scripts/bridge-stills.mjs`)
     and fix it until it reads like the ToonStudio sheets BEFORE staging any shot.
   - `cast.ts`: camera-facing billboards, crowds, effect cards, blinks, walk cycles. All billboards go on the `NOINK` layer.
   - `cardshade.ts`: cards lit by the scene light, no emissive.
   - Foot points sit ON the surface (ants on a branch: on the bark, not above it).
7. **Post** (`Bridge.tsx` + `ink.ts` + `lensblur.ts` + `grade.ts`).
   - Composer order: ink → lens pre → lens main → bloom → NEUTRAL tone map → grade (MSAA 4).
   - Every pixel parameter scales with output height / 1920.
8. **Sound** (`templates/audio/`: one-file pipeline `short_audio.py` = score + SFX cue list + mix, using dsp.py,
   instruments.py, sfx_gen.py; the bridge's split timeline/sfx/music/mix scripts are the older form).
   - The voice is continuous, so music hits always overlap words: keep stabs soft or after the punch word, duck the music
     5 dB and SFX events 4 dB under speech, and a further 6 dB under the punch words; check every word's voice-vs-bed
     margin (median >= 11 LU, 90 % of words >= 8 LU).
   - Event table → synthesized SFX plus an original score ducked under the voice.
   - Output: mix.wav (48 kHz, exact length), stems and cues.md.
   - Lock the picture's time constants before the sound is made. Any later timing change means re-running the sound.
9. **Look checks.** Run `node scripts/bridge-stills.mjs out/<name>/x_ 100,400 0.5`.
   - Set `BRIDGE_ENTRY=src/sandboxes/<n>/index.tsx` to render a sandbox copy.
   - Make side-by-sides against reference frames with `python scripts/sbs_sheet.py out.jpg --ours ... --ref ...`.
   - Send them to an Opus max verifier: 1-3 images, a ≤200-word verdict.
10. **Final render (2K, no approval gate).**
    - `npx remotion render src/index.ts <Comp> out/<name>/video.mp4 --codec h264 --crf 16 --gl=angle --concurrency 3 --scale 1.3333333333333333`
    - Mux with `-map 0:v:0 -map 1:a:0` (Remotion writes a silent audio track).
    - QA: `python scripts/short_qa.py final.mp4 out/<name>/qa shots.json` checks every frame for black, white, frozen and pop frames, plus loudness and sheets.
    - Fix anything it finds, then run a deep Opus audit.
11. **Deliver.** SendUserFile the final mp4, update memory, write notes.

## Final look values (bridge after 4 verifier rounds; all in `templates/bridge/`)
Start every new short from `templates/bridge/` (copy to `src/videos/<name>/`): the look lives in these values, the
story lives in story.ts / build.ts layout / cast.ts roles. Opus max scores at the end: colour day 7, golden 5-6,
lighting 5-6, ink 6, textures 5-6, characters 7, depth 6-7, composition 6-7 (from 5/3/4/5/4/7/4/6 at the start).
- **Light presets** (`lights.ts`, sun camera-relative and frozen per shot):
  - day: az 75 / el 48, lit [1.58,1.5,1.33], shade [.30,.29,.36], lift [.05,.06,.11] (cool tint ONLY in shade), sky
    top #3e7fd2 → horizon #b8d0ec, fog = horizon, 25→300 m, uSat 1.08, ~15 % blue haze past 60 m.
  - golden: az 6 / el 7 (backlit low sun), key toward #FFB36B ×1.5, violet-blue shade (facade ≈ #444380), sky
    #ffc47c → #8a6f8a, peach fog only past 50 m, sun disc #ffcf9e + bloom, contact blobs + real card shadows.
- **Albedos** (`paint.ts`/`build.ts`): muted brick / cream / ochre / terracotta houses with plinth, cornice, sills,
  hoods, door step, chimney + pot, heights 7 / 8.4 / 9.8 m; warm grey/beige stone (saturation −35 % from "storybook");
  ochre wood deck C* ~51-58 with near-black seams; iron dark and desaturated. Never lemon, never lavender lit faces.
- **Ink** (`ink.ts`): #030303, 5.1 px near (6 m) → 3.3 px far (90 m) at 1080x1920, creases ×0.8 from 35°, depth
  jumps from 1 %, fog tint 0.3 only far; character cards on layer `NOINK` (they carry their own plum ink).
- **Lens** (`lensblur.ts` + `dofAt` in story.ts): cInf px at 1080: hook/river CU 15-16, close-ups 12-14, MS 10-12,
  park 7, golden sway 5, wides/aerials 0. Focus on the eyes of the front row.
- **Post** (`Bridge.tsx`): ink → lens pre → lens main → bloom (thr 1.0, int .5, 6 levels, radius .6) → NEUTRAL tone
  map → grade; MSAA 4. Film grain exists but is OFF (reference measures no grain; it quadruples the file size).
- **Characters (v2, current):** ToonStudio look - see step 6. The bridge values below are the retired v1 bean cast:
  bean heads h/w .94, plum ink #241726, eyes .26 W apart, no blush,
  14 expressions; adults 3.5 head-heights; walk bob 5 %, lean 1-7°, planted 0.8 m stride; blinks 0.5-2.3 s; tight
  contact shadow ~.5 under the feet + sun-direction tail by day; golden rim inner only (never an offset outer copy).
- **Camera** (`story.ts`): cuts on big jumps, smootherstep glides 18-40 f, every hold creeps (no static hold ≥4 f),
  flip kicks decaying over 7 f on impacts, 4-4.6° rolls, foreground props (`FOREGROUND`) in ~1/3 of shots.

## Look targets (measured from the reference; see references/reports/)
- **Ink:**
  - World lines: about 3 px at 1080 wide, near-black #0b0a0c, nearly constant with distance. Silhouettes, depth jumps and normal creases only. No line on wall/floor joins or the horizon. Character cards are never outlined by the world ink.
  - Character ink: dark plum #201628-#2f1d28, thicker on the bottom/shadow side.
- **Colour:**
  - Day median luma ~.57. Non-ink p5 ~.23 (no crushed blacks). Lit chroma C* p90 ~55. Day sky top ~#5e93d9, horizon 1.28x brighter.
  - Golden: peach horizon #ffd08a, violet-blue shadows (never brown), backlit sun.
- **Depth:**
  - DOF on about 1/3 of screen time (CU, MS, inserts), cInf 10-16 px at 1080, focus on the eyes. Establishing and wide shots stay sharp.
  - Fog = horizon colour, 25→420 m day, 20→360 m golden.
  - Bloom only on HDR emissives: threshold 1.0.
- **Camera:**
  - Hard cuts on big jumps. Everything else is a smootherstep glide of 18-40 f, peak ≤ 25 px/f at 720p.
  - Every hold pushes in 0.15-0.35 %/f, with 0.6 %/f on punch words.
  - Rolls of 4-5°.
  - No hand-held float. Impact shakes flip sign every frame and decay over 7 f.
- **Characters:** the reference channel's bean-head / stick-limb measurements are NOT used any more (user verdict
  2026-11-02: "characters are very bad"). Our cast follows the ToonStudio look in step 6. Keep only the motion habits:
  walk bob 3-7 %, planted feet, blinks every 0.5-2.3 s lasting 4 f.

## Look-match loop (how the bridge look was reached; reuse for any "make it look like X" pass)
1. **Measure the reference first.** One analysis agent per topic (motion, depth, textures, characters, lighting, outlines, grade), each writing numbers, not adjectives, to `references/reports/<topic>.md`. Shared brief: `compare/CONTEXT.md`. Reports are the source of truth for every agent after.
2. **Sandboxes, one owner per file.** Copy the project folder to `src/videos/<name>_{cam,world,mat,char,post}` with entries `src/sandboxes/<n>/index.tsx` (same `index.tsx` as main, only the import path changed). Ownership used for the bridge:
   - cam: story.ts (camera keys, cuts, kicks, DOF table, foreground props)
   - world: world.ts, lights.ts, shade.ts, grade.ts (sun, sky, fog, river, colour, grade)
   - mat: paint.ts, build.ts (painted textures, buildings, props)
   - char: toon.ts, cast.ts, cardshade.ts (character drawing, posing, card lighting, fx cards)
   - post: ink.ts, Bridge.tsx, lensblur.ts (outline pass, composer, lens blur, bloom)
   Agents only edit their own files in their own sandbox and render stills with `BRIDGE_ENTRY=src/sandboxes/<n>/index.tsx node scripts/bridge-stills.mjs out/<name>/<n>/x_ <frames> 0.5`.
3. **Merge** with `python scripts/bridge_merge.py [cam,world,mat,char,post]` (backs main up to `backup/bridge_<time>/`, copies owned files only). Then `npx tsc --noEmit` (filter to the project folder), then **re-sync every sandbox from main** (`cp -f src/videos/<name>/* src/videos/<name>_<n>/`) before the next round.
4. **Verify** with a fresh Opus max agent: side-by-side sheets (`python scripts/sbs_sheet.py out.jpg --ours a b --ref r1 r2`), score each area out of 10 (colour day / golden, lighting, ink, textures, characters, depth, composition) plus a numbered fix list with frame numbers. Map each fix to the file owner and resume that owner's agent with SendMessage (keeps its context). Bridge scores: round 1 5/3/4/5/4/7/4/6 → round 2 5/4/5/6/4/7/6/6 → round 3 see notes.
5. Contracts between owners live in exported constants (e.g. `NOINK` layer from ink.ts, `dofAt`/`FOREGROUND` from story.ts, `LIGHTS`/`LOOK` from lights.ts). Changing a contract means telling every owner that reads it.

## Comedy staging that worked (goat + lemon, 2026-11-05)
- Portrait width is only 0.41 x distance at fov 40: a two-shot 2.2 m apart needs >= 7 m of lens distance. Check every two-shot; narrow frames are the top bug.
- Stack subjects in depth or shoot along a row (domino falls) instead of spreading them across x.
- Boards, charts and posters must fit a portrait frame: about 4 m wide at 12 m distance, never 8 m.
- Music cuts dead for every fall or reality check, so the sound of the gag owns the moment.
- Foreground fences near a lens block the shot: keep them behind the action or 5 m off the camera path.
- Open-fronted rooms: 8 m walls so a portrait frame never sees the top, `build(R, false)` so walls cast no shadow, a camera-relative sun at az 138 lights them.
- `who()` with a `juice`-style overlay stays on the head only; keep glints off the eyes.
- Sprite head centre on the 900 x 1248 render is near (445, 175), not the sheet's visual centre: measure before cropping for inserts.
- Security-camera look: CSS saturate/contrast on the root, scan lines, four corner brackets, a blinking red dot, no text.
- Voice: ASR-check with `templates/voice/wordcheck.py <voice_vs dir>`: it compares word for word with 1 s of padded silence. A dropped first word ("Yes.") only shows here.

## Gotchas
- Soft effect cards clip hard at their canvas edge: keep every gradient inside the card and place dust BEHIND the character. short_qa.py cannot see this: zoom into a crop of each effect before the final render.
- VoiceStudio: one long `/generate` call silently drops or garbles sentences; generate per line + ASR check (step 3).
  The >= 0.9 word match still lets a dropped or clipped word through (seen: second "Perfect!" gone, "thumb" cut to "th"):
  after the take, ASR each line with 1 s of padded silence and compare WORD FOR WORD; regenerate misses with a new seed
  (lines ending in "." clip less than "!"), and trim trailing silence of regenerated lines before reassembling.
  The >= 0.9 word match still lets a dropped or clipped word through (seen: second "Perfect!" gone, "thumb" cut to "th"):
  after the take, ASR each line with 1 s of padded silence and compare WORD FOR WORD; regenerate misses with a new seed
  (lines ending in "." clip less than "!"), and trim trailing silence of regenerated lines before reassembling.
  Whisper with an `initial_prompt` invents words on stitched audio - time words per line without a prompt.
- Sprites from ToonStudio are already shaded: do not re-light them strongly; 560 units tall on the person card is a kid.
- Kenney nature-kit materials are teal: recolour them by material name in build.ts.
- Cameras end up inside houses: the sight-line culler in build.ts/world.ts removes anything blocking any camera ray.
- Ink in the same merged effect pass as DOF gets overwritten. Ink must be its own pass before the blur.
- Pixel-sized post parameters must scale with resolution: stills are at 0.5, the final at 1.333. R3F clamps dpr to ≥ 1, so `--scale 0.5` stills still render a 1080x1920 buffer.
- **Disk:** every Remotion bundle copies `public/` (~1.3 GB) into `the temp folder\remotion-webpack-bundle-*` and never deletes it. 60+ GB filled the system drive during the bridge passes and a render died with ENOSPC. Always render with `export TEMP='<big drive>/remotion-tmp' TMP='<big drive>/remotion-tmp'` (bridge-stills.mjs sets it itself) and ask the user before deleting old bundle folders in the shared the temp folder (auto mode blocks the sweep). <big drive>/remotion-tmp fills too (~500 folders / 110 GB after the 4 bridge rounds): when a project is finished and nothing is rendering, delete its `remotion-webpack-bundle-*` and `puppeteer_dev_chrome_profile-*` folders there.
- In JS strings write `"<big drive>/remotion-tmp"`, never `"<big drive>\remotion-tmp"` (`\r` becomes a carriage return).
- Remotion writes a silent audio track: mux with `-map 0:v:0 -map 1:a:0`.
- Sub-agents can't write report files in this harness: ask them for a ≤150-word final message and save it yourself to `out/<name>/<n>/REPORT.md`.
- Scratch `.ts` files inside `out/` break `tsc`: name them `.txt`.
- 2K renders run ~4 fps (≈10 min for 67 s). Stills at 0.5 take 3-8 s each after a ~40 s bundle.
- Film grain at 2.5 % made the 2K file 910 MB instead of ~250 MB and will turn to mush on YouTube; the reference has none. Keep it off.

## Lit-world traps (hedge short, 2026-11-09)
- Every spoken line needs its own literal moving picture (user rule): see retention-story-short `references/literal_visuals.md` for the billboard crowd, time-lapse, hero-object, low-angle reveal, travel-set and pour recipes.
- The sky dome is centred on the origin: a set built far away (z = 3000) renders against black until the dome follows the camera each frame.
- Instanced lumps with random rotation on all three axes stand squashed shapes on end; rotate around y only.
- A camel or any quad card within about 2 m of a wall gets its head buried in the wall; cards are planes at their own depth.
- Tail after the last word: 0.3 s failed the scorer, 0.18 s passed (`gen_timeline.py`: `W[-1]['end'] + 0.18`).
- Grade that landed in band on a sunny desert world: HueSaturation -0.08, contrast 0.28, brightness -0.01, ink 5.0 px near / 2.8 far, grain 0.1 (+0.3 saturation measured 0.65, over the band).

## Readability traps the verifier caught (check every new prop/shot for these)
- **A swing drawn as one rope that disappears behind the kid reads as a HANGING.** Always two ropes to a wide plank
  with the kid between them (`swingKid` in toon.ts), and a frame whose legs clear the arc (A-frame at each end).
- Props or flotsam closer than ~2 m to a lens become huge cut-off blobs at the frame edge. When a camera moves, re-check
  every prop near its new position (the river cameras moved into the floating hats).
- A foreground bush cut by the frame edge reads as a "green ball"; a foreground prop must be recognisable or gone.
- Flags: red + yellow star/diamond reads as Vietnam's. Use a period-correct flag (St George's cross for England 1831).
- Painted signs lit by a side sun go grey-blue and unreadable: give the sign face an unlit material.
- Golden rim light done as an offset outer copy turns every hat into a picture frame: inner rim only, head/torso only.
- Balcony/railing rails at chest height through characters: put the lens ~2.5 m up so rails cross legs, not torsos.
- Flat holds read as freezes in QA (frozen span ≥12 f): every hold needs a creeping push-in.
