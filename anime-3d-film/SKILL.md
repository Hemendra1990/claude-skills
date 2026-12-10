---
name: anime-3d-film
description: Make a long (5-15 min) 16:9 story film with anime characters acting in a realistic Blender 3D world. The cast is VRoid VRM avatars with a proper humanoid rig and clean anime mouths, re-rigged into our pose + lip-sync code and recoloured per character. The sets, real vehicles, rain and light come from the zackd kit, each role has its own ElevenLabs or VoiceStudio voice with lip sync, the gates run before any long render, and two Colab GPUs plus the Mac render it, balanced to the last frame. Proven on the Hindi horror film "आख़िरी ट्रेन" (9:09, 1080p, user "I like it"). Use this whenever the user wants a film, long video or episode with anime characters, "anime in 3D", "3D and anime together", "like the Aakhri train film", VRoid / VRM characters in Blender, or says realistic 3D characters look bad, uncanny, badly rigged or have "monster teeth" and asks for anime instead, even if they do not name this skill. Vertical shorts use zackd-3d-shorts; flat 2D cartoon casts use cartoon-3d-film; stickman videos use stickman-long; Kevit / Ramu cutout films use film-studio.
---

# Anime cast in a realistic 3D world (long films)

> **Render output location (user rule 2026-12-01, date-wise):** every rendered file of a video made with this skill goes to `/Volumes/Learning/KevitChannel2DAnimation/Videos/<Shorts|Long>/<YYYY-MM-DD>/<slug>/` (`Long`; the date is the day the video is started, e.g. `Videos/Shorts/2026-12-01/moscow-church-pool/`). Inside it: `final/` (2K/1080p masters + phone/share copies), `thumb/` (thumbnails), `docs/` (YOUTUBE.md, SCRIPT.md, REPORT.md, CREDITS.md, cue sheet, scene graph), `drafts/` (540p drafts, previews, test encodes), `frames/` (PNG/frame sequences, stills, gate packs). This overrides any `out/`, `~/<slug>-short/out`, `renders/`, `stills/` or `frames/` path written elsewhere in this skill or its scripts (pass the Videos path as the output argument; Colab pulls land there too). The project folder keeps only sources (scripts, voice takes, audio stems, code, .blend, GLBs) and never renders. Never put renders on the system disk or the home folder. After delivery: copy the docs into `docs/`, then ask before deleting `drafts/`, `frames/` and any render left in the project folder; keep `final/`, `thumb/` and `docs/`.

Born on 2026-11-21. The Aakhri film was first made with realistic MPFB people. The user liked the story, sets, train and
voices but not the people: "characters are not properly rigged, teeth are looking like monster teeth ... do it like Anime
character with proper rigging". Swapping only the cast for VRoid anime avatars, with everything else unchanged, got "I like it". This skill is that
pipeline: realistic, moody 3D places (zackd-3d-shorts world kit) + anime people (VRoid VRM) + real voices with lip sync.

Proof: `~/aakhri-train-film/aakhri_train_anime_1080p.mp4`, 9:09, 1920x1080, 16,475 frames, 115 voiced lines, 4 characters + a
dog + a train. Retention scorer 13/16 (misses: 240p surface detail, because anime shading is flat, and cuts in the first 30 s).
The full build is in `examples/aakhri/`; copy it as the template for a new film.

## Ask first (standing user rules), in the first reply, together

1. **Blender host:** Colab or this Mac. For a long film recommend hybrid: build and preview on the Mac, the long render on 2
   Colab L4 + the Mac (colab-blender skill).
2. **Voice engine:** ElevenLabs or VoiceStudio. The Aakhri voices were ElevenLabs and the user liked all of them. Then pick
   voices by ear: send an audition reel per role and wait for picks (see the voice-picks-by-ear memory).
3. If the user supplied no script: the story, length and language. Hindi films use Hindi script and voices; the narrator is
   whoever the story says.

If the user says "don't ask, go with your recommendations", skip all of these and use the defaults (hybrid, ElevenLabs, the
recommended voices).

## Pipeline

| # | Stage | Do | Gate before moving on |
|---|---|---|---|
| 1 | Story + script | `script.txt` in the cartoon-3d-film screenplay format (`# SCENE n`, `ROLE (mood): text`, `@ 2.5 id: action`). Packaging first: title, thumbnail moment = frame 0, the first minute (retention-long-video) | user reads the script |
| 2 | Voices | auditions: `cartoon-3d-film/scripts/eleven_audition.py` → the user picks by ear; then `cartoon-3d-film/scripts/film_voice.py script.txt voices/cast_eleven.json voice_el --lang hi` (entries `{"engine": "elevenlabs", "voice_id", "seed", "stability", "moods"}`, example in `examples/aakhri/cast_eleven.json`). Re-roll every PITCH outlier in `report.txt` with `--only N` | voice reel heard by the user; every line matched by ASR |
| 3 | Set + vehicles | the set built in code like `examples/aakhri/blender/platform_set.py` (zackd `world_kit`: box, photo materials, ground, haze, hdri_world; rain and lightning from `storm_local.py`, the zackd storm kit). Vehicles must look real: producer-supplied Sketchfab/BlenderKit models (`train_bk.py`), never toy primitives | look stills of the set at story frames |
| 4 | Anime cast | `scripts/anime_cast.py anime/cast.json` (example: `examples/aakhri/anime/cast.json`) → `chars_anime.blend`; `scripts/cast_sheet.py` in the set + `scripts/compose_sheet.py` | **cast sheet approved by the user** (house rule) |
| 5 | Shots + build | `shotlib.py` (timeline + places) + `shots.py` (shot list as data) → `film.py --cast anime` → `out/film.blend` (drafts: `--preview --out out/film_preview.blend`) | — |
| 6 | Checkpoints | `audit.py`, `contact_check.py`, vehicle-vs-set check, lip strips + a 12 s lip test per speaker (`render_range.py` on a close-up line at 67 %, muxed with the mix), one still per camera piece → `film-animation-reviewer` agent, a 30-60 s 480p motion test | **all clean + user sees the motion test** before the farm |
| 7 | Render farm | pack, push, 3 jobs per L4, Mac on the tail, `farm_watch.sh` + `balance.py` | `assemble.sh`: missing 0 frames |
| 8 | Sound | `audio/mix.py`: stems + ambience bed + score drone + SFX on line ids; own library first, real recorded SFX under vehicles (credit Pixabay authors) | -14 LUFS, voice clearly on top |
| 9 | Finish + QA | `scripts/finish.py` (grade spans, fade, TV range), `seam_check.py`, black/freeze scan, 24-frame contact sheet, `long_metrics.py --score`, thumbnail, SRT, YOUTUBE.md | look at the contact sheet yourself |
| 10 | Close | stop every VM, `colab sessions` empty, update the film's memory file | — |

Stage 6 also runs `zackd-3d-shorts/scripts/tools/inside_check.py` on `out/film.blend` (`--frames` per shot, `--movers "CH_*"`): exit 0 = no one inside, through, sunk into or floating above anything (2026-11-23).

Details:
- `references/anime-cast.md`: VRM setup, model choice, cast.json fields, what the re-rig does, and the problems seen.
- `references/film-engine.md`: the script → timeline → shots → film.blend data flow, the Actor, poses, lip sync and the gates.
- `references/farm.md`: Colab + Mac farm, the balancer, sweep, assemble, seams, finish and shutdown.

## Project layout (copy from examples/aakhri)

```
~/my-film/
  script.txt  GATE.md  YOUTUBE.md  farm.env
  voices/cast_eleven.json    voice_el/ (lines, stems, timeline.json, captions.json, report.txt)
  anime/cast.json  anime/vrm/*.vrm  anime/out/ (cast sheet, lip test)
  blender/ platform_set.py shotlib.py shots.py film.py poses.py props_bk.py ... out/{platform,chars_anime,film}.blend
  audio/mix.py  audio/mix.wav
  colab_push/ (film_packed.blend, colab_render.py, frames/)   frames_mac/   final_frames/
  thumb/thumb.html + bg.jpg      film_1080p.mp4  thumbnail.jpg  film_hi.srt
```
Copy `scripts/poses.py` and `examples/aakhri/blender/{train,storm_local}.py` into `blender/`, because film.py and
platform_set.py import them from their own folder. `examples/aakhri/GATE.md` is the realistic-cast gate as it stood
before the anime swap: read it for the structure only.

**film.py is the Aakhri engine, not a generic one.** The shot, Actor, coverage, hold, lip-sync and POV code is reusable;
these parts are wired to the Aakhri story and must be edited for a new film (line numbers in `examples/aakhri/blender/film.py`):
- `load_cast` :21: per-character mesh fixes (Arjun's shoe mask, the no-reflection twist);
- `load_dog` :291 (imports `~/irula-short/.../dog.glb`), `lantern` :314, `diya` :341, `load_train` :379 (needs `out/train_bk.blend`) and `swing_lamps` :523;
- `ROLE_ACTOR` :439 and the second role map in `build()` :700 (lip sync), plus `ROLE` in `lip_strips.py:8`;
- `passengers` :543 (extras in the coaches, copies of CH_Mohan and CH_Ramesh);
- `build()` :613-615: the actor list and which props load;
- `props_bk.apply` loads seven producer GLBs from `assets/incoming` (bench, pines, stove, chai glass, lantern, diya, station).
Remove or replace each of these; everything else is data in shots.py. A road vehicle (a bus) follows the train pattern: one
root empty moved along X or along a path, with custom properties (doors, head, interior) keyed per shot.

## Commands

```bash
BL=/Applications/Blender.app/Contents/MacOS/Blender; K=~/.claude/skills/anime-3d-film/scripts
$BL -b --python $K/probe_vrm.py -- anime/vrm                     # licence (from the file), height, bones, keys of each VRM
$BL -b --python $K/anime_cast.py -- anime/cast.json               # -> the cast .blend named in cast.json
$BL -b blender/out/platform.blend --python $K/cast_sheet.py -- blender/out/chars_anime.blend anime/out --spot 4,-1.1 --turn 180
python3 $K/compose_sheet.py anime/out anime/out/cast_sheet.jpg    # one approval image
cd blender && $BL -b out/platform.blend --python film.py -- --cast anime --out out/film.blend      # drafts: --preview --out out/film_preview.blend
$BL -b out/film.blend --python $K/render_range.py -- OUTDIR PCT SAMPLES F0 F1 [--only A-B,...]   # resumable, skips frames > 20 KB
python3 $K/finish.py final_frames audio/mix.wav film_1080p.mp4 --sat 1.22 --grade "A-B:eq=saturation=0.35,vignette=PI/4.5"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars --window-size=1280,720 \
   --screenshot=$PWD/thumb/thumb.png "file://$PWD/thumb/thumb.html"        # thumbnail = a film frame as bg.jpg + Hindi title text
```

Smoke test of the cast tools on a new machine or Blender version (about 2 min): run `anime_cast.py` on a two-character cast.json
using AvatarSample_B and HairSample_Male, then `cast_sheet.py --studio` and `compose_sheet.py`. Expect "face units 16" per character
and a lineup with both characters recoloured.

## What matters most (each one cost a re-render or a gate round)

- **Same build everywhere.** The Mac and every VM render one state (film.blend → film_packed.blend) with the same samples. After
  any fix, restart all machines on the new build instead of mixing old and new frames.
- **Gates before the farm, not after.** The reviewer found the blocked POV inserts and the cap's skin patch in about 4 minutes on
  stills. Finding them after a 4.5 h render would have cost another render.
- **Anime bodies are not MPFB bodies.** Shorter legs (benches 0.42 m + seat lift), wide sleeves and bangs in front of the
  eyes (POV inserts hide the viewer's own non-Body meshes), no teeth to show (that is the point). Check every pose that touches a
  seat, a prop or the face.
- **Lip sync from each role's own stem**, added on top of the pose's face values, leading the audio by 2 frames. Test it on a
  12 s 720p clip per character before the farm.
- **Story clues live in the 3D.** The ghost is excluded from reflections, his scarf stays dry in the rain and his watch is stuck at 10:58.
  Plan these in the script and build them in the set or cast.
- **Status questions are frequent during the render.** Answer with frames per machine, the percentage and an ETA from the
  measured rates, and say what you changed (for example the Mac taking a slow job's tail).
- **Stop the VMs** only after `assemble.sh` reports 0 missing frames, then check that `colab sessions` is empty.

## Not covered yet

- No old people, children or adult women in saris among the free VRoid samples (`references/anime-cast.md` §2). For those
  roles, ask before installing VRoid Studio to make new avatars.
- No mouth closures (m/b/p): VRoid has no lip-press key.
- Crowds of anime extras: the Aakhri daytime crowd reused recoloured cast copies (`day.py`); a real crowd system is not built.
- Vehicles other than the train, and sets other than the hill-station platform: build them per film (pattern above).
