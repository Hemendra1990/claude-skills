---
name: stickman-long
description: Make 8+ minute landscape (16:9) stickman videos for YouTube - Google Flow (Nano Banana) paints every background for 0 credits, Depth Anything V2 Small turns each still into a 2.5D layer stack with real parallax camera moves (the "one image -> live 3D scene" trick from the Gemini/Shinya Ramen post, automated), and our own SVG stickman rig acts inside the picture (walk, run, point, shrug, scared, sit... with faces, costumes, lip flap), occluded correctly by things in front of it. Second cast mode: drawn ANIME characters from Flow, cut out with Flow edits (clean plate, eyes closed, mouth open, angry face) and animated anime-TV style (breathing, blinks, lip flap from the voice, face swaps, slides, ghost fades); proven on a 51 s Hindi psychological-horror test (~/anime-train-test). Includes the measured guide to VoiceStudio situation tones (laugh, anger, whisper, sigh, gasp, dread pauses) in Hindi and English. VoiceStudio narrator, captions, music bed, SFX, chunked Remotion render at about real time. Built and proven 2026-11-20 on a 20 s test (~/stickman-long-test). Use this whenever the user wants a stickman video, stick figure animation, a faceless stickman channel, a long stickman explainer / story / "what if" / psychology / history video, wants to animate Flow or AI still images into a long video, mentions Depth Anything, 2.5D parallax, "animate this image like the ramen post", anime characters / an anime story / anime horror video from Flow images, voice emotions or tones (laugh, angry, whisper) in VoiceStudio, or asks for a long video built from Google Flow images, even if they do not name this skill. Long films in our vector-cartoon look use cartoon-3d-long or film-studio; vertical shorts use cartoon-3d-short.
---

# Stickman long video (Flow stills -> depth layers -> acting stickmen)

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Long`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Read `references/evaluation.md` once (what the post did, what we kept, licences, measured speeds). Then follow the pipeline.

## What the pieces are
- **Backgrounds**: Google Flow, Image mode, 16:9, **Nano Banana 2.1 = 0 credits** on the user's ULTRA plan, downloaded as **2K Upscaled** (2752x1536). Empty sets (no people): the stickmen are ours. Driven through Claude in Chrome: `references/flow_images.md`.
- **Depth**: `scripts/depth_layers.py` runs **Depth-Anything-V2-Small (Apache-2.0)** on the Mac's MPS (0.1-0.5 s an image), snaps depth to the drawing's edges (guided filter), cuts 4 layers, inpaints what each layer hides, writes `layers/<bg>/L0..L3.png`, `depth.png`, `layers.json`, `grid.jpg` (placement grid). **Never Base/Large/Giant: CC-BY-NC-4.0, not allowed on a monetised channel** (the post used Large; the script refuses it).
- **Stickmen**: `templates/remotion/src/stick/rig.tsx`, 2D FK rig drawn in SVG; 31 poses, 8 expressions, blink, mouth, costumes (shirt/pants colour, hats, hair, glasses, tie, dress, beard). Poses auto-ground (lowest foot on the floor), walk/run phase comes from distance so feet do not skate. `references/stickman_rig.md`.
- **Renderer**: Remotion project `/Volumes/Learning/KevitChannel2DAnimation/stickman` (lean: no three.js, small public/). Layers are fronto-parallel cards under a pinhole camera, so every frame is plain CSS transforms: **1080p renders at about real time** (20 s film in 14-20 s, M5, concurrency 4). `references/depth_parallax.md`.
- **Anime cast mode** (instead of stickmen): Flow draws the characters; Flow edits of the same picture give a clean plate and face variants; `scripts/anime_cast.py` aligns them and cuts sprites + blink/talk/face patches; the renderer animates them limited-animation style. `references/anime_cast.md`.
- **Voice tones**: VoiceStudio OmniVoice only: emotion-paired clones (angry), `[laughter]`, whisperize, `[pause Nms]`, `[surprise-ah]`, `[sigh]`; always `engine=omnivoice`. `references/voice_tones.md`. Hindi lines record with `cartoon-3d-film/scripts/film_voice.py` (moods per line).
- **The film is data**: one `plan.json` (backgrounds, cast, shots with camera moves, actor keys, fx, sfx) -> `stick_plan.py resolve` -> `props.json` -> render. `references/plan_format.md`.

## Standing user rules that apply here
English by default (VoiceStudio narrator `ca2b8a4d`, seed 512, speed 0.95 for long form); ask the pace if unsure. Our own stories and
characters, no third-party IP. Cast + voice reel approved before the full build (character gate). Every spoken line gets its own
literal picture; nothing static (every shot has a camera move, `hold` still drifts); no bubble / chart stickers, explain in the
scene. Captions on. Music bed ~12 LU under the voice (mix_film.py measures after ducking), a sound for every action, our audio
library first (`python3 ~/.claude/skills/film-studio/scripts/audio_library.py <words>`). First minute decides retention: read
`~/.claude/skills/retention-long-video/references/first_minute.md`. True-story topics: every fact on two independent pages.

## Pipeline
`F=~/<slug>-stick` (film folder)  `S=~/.claude/skills/stickman-long/scripts`  `DPY=~/.cache/depth-venv/bin/python -I`
`VPY=~/.cache/retention-short-venv/bin/python`  `L=~/.claude/skills/cartoon-3d-long/scripts`  Project: `P=/Volumes/Learning/KevitChannel2DAnimation/stickman`

**Voice engine: ask first (user rule 2026-11-20).** In the same first reply to a new video, ask which voice engine to use: **ElevenLabs** (user's Starter plan, ~36k credits a month: check `python3 ~/.claude/skills/cartoon-3d-film/scripts/eleven_tts.py credits` first; library storytellers incl. Hindi; model `eleven_v4` with audio tags `[whispers]` `[laughs]` `[angry]`; key in the cartoon project's `.env`, never in code or chat; pick voices by ear with `cartoon-3d-film/scripts/eleven_audition.py`; record with `film_voice.py` using cast entries `{"engine": "elevenlabs", "voice_id": ...}`; a full 8-minute Hindi script is roughly 8-10k credits a pass) or **VoiceStudio** (local and free, locked clone profiles; every call must send `engine=omnivoice`). Tone guide for both: `stickman-long/references/voice_tones.md`.

0. **Opening question (one message)**: topic/niche if not given (stickman niches that work: what-if, survival, psychology, history, explainers), and voice pace. Do trend research as `cartoon-3d-long` step 0 when the topic is open.
1. **Script** `F/script.txt`: `# CHAPTER n: title` headers, one line per take, 1,600-1,900 words for 8-9 min at 3.3-3.8 words/s. Packaging + first 60 s from `first_minute.md`. `F/YOUTUBE.md` (title, description with chapters, thumbnail idea).
2. **Gate (the only one)**: show together - title/thumbnail idea, chapter outline + first-minute script, the cast (render `PoseSheet` with the cast's looks, plus 2-3 stills of the cast inside real Flow backgrounds), the first-minute narration. Wait for a clear yes.
3. **Voice**: `cast.json` = `{"NARRATOR": {"profile": "ca2b8a4d", "seed": 512, "speed": 0.95}}` (+ characters via `$L/make_character_voice.py`); `$VPY $L/voice_cast.py script.txt cast.json voice`; re-roll flagged lines with `--only`. Captions: `$VPY $L/gen_timeline_long.py voice beats.txt .` (writes captions.json, chapters.json). VoiceStudio down -> `open -a /Applications/VoiceStudio.app`, wait for `curl localhost:3900/health`.
4. **Shot skeleton**: `$DPY $S/plan_from_lines.py voice F/plan.json` -> one shot per phrase (max 5 s), timed to the words, camera moves rotated. ~110-140 shots for 8 min.
5. **Background list**: group shots into sets; 40-60 backgrounds for 8 min (reuse a set across 2-4 shots with different moves and actors; same set + same move back to back is flagged). Write each prompt with the style anchor (`flow_images.md`). Variants of one set (night, rain, empty, closer) = Flow **edits** of the set, so it stays the same place.
6. **Flow**: generate in batches of 4, download 2K, move into `F/flow/<name>.jpg`. 0 credits. Never upload local images (rights dialog needs the user's yes).
7. **Depth**: `$DPY $S/depth_layers.py street=F/flow/street.jpg ... --out F/layers`. Look at every `preview_layers.jpg` (layer split) and use `grid.jpg` to place feet. Set each background's `horizon` (eye-level line, 0..1 from top) in plan.json: it sizes the stickmen.
8. **Fill the plan**: cast looks, per shot `bg`, `actors` keys (feet x/y from grid.jpg, pose, expr, dir), `fx`, `sfx`, `amb`, `trans`; `music` cues. Then `$DPY $S/stick_plan.py check F` (fix every HARD) and `$DPY $S/stick_plan.py resolve F`.
9. **Preview**: `python3 $S/render_film.py F --frames 0-1799` (first minute), watch it, `$DPY $S/frames_sheet.py F render/preview_0-1799.mp4` and read the sheets. Fix, re-resolve, re-preview only what changed.
10. **Sound**: `$VPY $S/mix_film.py F` (prints voice / bed LU / final -14 LUFS).
11. **Render + QA**: `python3 $S/render_film.py F` (chunks of 60 s, resumable) -> `F/final/<slug>_1080p.mp4`; `frames_sheet.py F` and read every sheet at full size; loudness check `ffmpeg -i ... -af ebur128=peak=true -f null -`.
12. **Deliver**: master path, a 720p copy of the first 2 minutes under 30 MB, YOUTUBE.md with real chapter times, what is weak. Memory: film notes + lessons; reusable code back into `templates/remotion/` (the project copy and the template must match).

## Budgets for 8 minutes (measured on the 20 s proof, extrapolated)
| Step | Time | Note |
|---|---|---|
| Flow backgrounds, 50 images | ~50-70 min browser time | ~20-30 s each + 2K upscale ~8 s; batches of 4 |
| Depth layers, 50 images | ~2 min | 0.1-0.5 s depth + layer writing |
| Voice, 1,700 words | ~10-15 min | per-line takes + ASR word check |
| Render 1080p | ~8-12 min | real time at concurrency 4 |
| Writing the plan (~130 shots) | the real cost | skeleton is auto; Claude fills actors/bg per shot |

## Gotchas found while building it (2026-11-20)
- `hue-rotate` in an actor filter recolours costumes (blue shirt went orange at night). Use `actorTint: [r, g, b]` (colour multiply).
- Soft depth edges make a halo + ghost copy of near objects when layers slide: needs `opencv-contrib-python-headless` (guided filter); the script warns if it is missing.
- Near layers sliding past the frame edge uncover the inpainted smear: cover zoom is computed over every layer (scene.tsx), so big lateral moves zoom in a little.
- Inside one depth band an actor draws over the whole band (it walked in front of a plant pot): `resolve` writes an occluder matte per actor (band pixels nearer than its feet); keep it.
- `voice_cast.py` ASR broke on PyAV 19 (`metadata_errors`): fixed 2026-11-20 by decoding with ffmpeg, as make_voice.py already did.
- Flow: a "what's new" dialog opens on a new project (Escape, then page through and "Get started"); `find "2K Upscaled"` gives the menu ref; the download lands in ~/Downloads with a long name.
- Remotion bundles pile up in /Volumes/Learning/remotion-tmp; render_film.py deletes them after each run.
- VoiceStudio's ACTIVE engine was MLX/Kokoro: every call without `engine=omnivoice` ignored the clone profile (HTTP 200, wrong voice). Fixed in all our voice scripts 2026-11-20; the first stickman proof had to be re-voiced.
- The audio library index can point at deleted files (heartbeat_low): mix_film.py stops with "cannot read audio"; `ls` a sound before using it.
- zsh arrays start at 1: a rename loop shifted every Flow file name by one. Use bash or check a labelled contact sheet.

## Files
| Path | What |
|---|---|
| `scripts/depth_layers.py` | Flow still -> depth (DA-V2-Small) -> 4 RGBA layers, depth.png, layers.json, preview + placement grid |
| `scripts/plan_from_lines.py` | voice words/lines -> timed shot skeleton |
| `scripts/stick_plan.py` | `check` (retention + continuity) and `resolve` (depth band + z per actor key, occluders, copy layers, props.json) |
| `scripts/mix_film.py` | voice + music cues + ambience + SFX -> mix.wav (-14 LUFS, bed 12 LU under after ducking) |
| `scripts/render_film.py` | bundle once, chunked resumable render with props, audio mux, `--frames A-B` previews |
| `scripts/frames_sheet.py` | per-shot contact sheets for QA |
| `scripts/anime_cast.py` | Flow shot + plate + edits -> aligned sprites, blink/talk/face patches, feet (`--feet`, `--trim` overrides) |
| `scripts/horror_bed.py` | original horror score: drone, wind, detuned music-box motif in A minor, stings at given times |
| `templates/remotion/` | the Remotion project source (rig, scene, film, pose sheet); copy to a new project or keep `$P` in sync |
| `templates/example_plan.json`, `example_script.txt` | the stickman proof's plan and script |
| `templates/example_plan_anime_hindi.json`, `script_hi.txt`, `cast_hi.json` | the anime Hindi horror test: sprites, moods, voice_dir |
| `references/*.md` | evaluation, Flow recipe, depth/parallax method, rig, plan format |
