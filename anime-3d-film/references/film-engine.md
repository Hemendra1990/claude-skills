# Film engine: voice timeline → shots → one keyed .blend

The Aakhri build (`examples/aakhri/`) is the template. A new film copies it, keeps the engine (`film.py` Actor, walk, cameras,
coverage, lip sync, holds) and rewrites the film-specific parts: the set, the places, the shots and the props.

## Contents
1. Files and their jobs
2. Data flow
3. shots.py: the shot list
4. The Actor (poses, holds, seats, visibility, lip sync, blinks)
5. Poses (scripts/poses.py)
6. Gates before the farm
7. Things that worked in the Aakhri film

## 1. Files and their jobs (examples/aakhri/blender)

| File | Job | Reuse |
|---|---|---|
| `platform_set.py` | the set built in code: platform, canopy, lamps, clock, station, stall, benches, footbridge, tracks, hills, fog, rain → `out/platform.blend` | rewrite per film; reuse its world_kit calls (box, photo, set_assets) and `storm_local.py` (rain, lightning) |
| `shotlib.py` | reads `voice_el/timeline.json`; place constants; `span()`, `cuts()`, `orbit()`, `subcams()` | keep the functions, replace the places |
| `shots.py` | the shot list (data only) | rewrite per film |
| `film.py` | builds the film: cast + set + props + keys from shots.py → `out/film.blend` | keep; edit `load_cast`, the actor list, the role→actor lip map and the film-specific props |
| `props_bk.py`, `train_bk.py` | swap stand-ins for producer-supplied models (credits in YOUTUBE.md) | pattern only |
| `day.py` | relights film.blend for one daytime shot + crowd → `out/day.blend` (rendered as the farm's SIDE_BLEND) | pattern |
| `audit.py`, `contact_check.py`, `train_set_check.py` | gates without rendering: occlusion/framing, floor/seat/inside-object contact, train vs set | keep |
| `lip_strips.py` + `lip_sheet.py` | lip-sync review strips: 16 frames of the loudest 1.1 s of each line with audio and mouth bars | keep |
| `review_stills.py` + `review_sheets.py` | one still per camera piece, tiled for the reviewers | keep |
| `state_hash.py` | fingerprint of what each frame shows (camera, poses, face keys, props), used to reuse frames across rebuilds | keep |
| `make_tex.py` | in-story textures drawn with PIL (newspaper, watch face, phone) | pattern |
| `../audio/mix.py` | voice stems + rain bed + drone + cue SFX placed on line ids → `audio/mix.wav` | pattern; own library first |
| `../finish.py` | frames + mix → mp4 with a flashback grade | prefer `scripts/finish.py --grade` |

`film.py` imports `poses`, `vkit` (the MPFB villager kit from the Piplantri/Lingaraj shorts, shared helpers), `train` (the
procedural stand-in train) and `zd_compat` (zackd-3d-shorts/scripts). All but zd_compat are in `examples/aakhri/blender/`;
copy them next to film.py (poses.py from `scripts/`, which is the same file).

## 2. Data flow

```
script.txt ──film_voice.py (cartoon-3d-film)──► voice_el/{lines/, stem_<ROLE>.wav, timeline.json, captions.json, report.txt}
                                                   │ timeline: fps, frames, items[id, role, f0, f1, text]
shotlib.py (ITEMS, ORDER, cuts) ◄──────────────────┘
shots.py: SHOTS = [shot(f0, f1, cam, {actor: [K(...), W(...)]}, train=..., clock=..., day=True, ...)]
film.py:  load cast + set → key every shot → coverage → holds → visibility → lip sync → props → POV/track cams → save
audio/mix.py: stems + SFX → mix.wav           farm → frames → finish.py → mp4; captions.json → SRT
```

**Script format** (cartoon-3d-film `film_voice.py`): `# SCENE n: title`, `ROLE: text`, `ROLE (mood): text` (moods become
ElevenLabs v4 audio tags), `[pause 600ms]`, and `@ 2.5 id: what happens` for silent action beats. Line ids are `s<scene>_<k>`.
The voice report flags pitch outliers ("PITCH 019 s2_2 ARJUN: 230 Hz against 154 -> re-roll with --only 19"); re-roll
them before any shot work, because every frame number comes from this timeline.

## 3. shots.py: the shot list

```python
from shotlib import *
C = dict(zip(ids, cuts(ids)))        # each line id -> (f0, f1); a scene's last shot runs to the next scene's first frame
f0, f1 = C["s1_2"]
shot(f0, f1, orbit(at(MS, HEAD_M), 125, 3, 1.3, 50, "arcR"),           # camera: subject, azimuth, elevation, distance, lens, move
     {"Meera": [K("stand_b", MS, 180)]}, train=T_stand(1.0), clock=(10, 58))
shot(f0, fm, {"from": (14, 1.2, 1.3), "to": (12.5, 1.0, 1.4), "look": (40, 4.3, 1.6), "look_to": (0, 4.3, 1.2), "lens": 30}, ...)
```
- `K(pose, xy, facing, f=offset, face={unit: v}, z=, hold=)` keys a pose; `W(f, f2, pts, run=, z_of=, carry=)` walks along points.
- facing: 0 = the character faces -Y, 90 = +X, 180 = +Y, -90 = -X. `face_to(a, b)` gives the facing from a to b.
- camera helpers: `orbit`, `track(prop_name, ...)` (aims at a prop mid-shot), `ots(fg, bg, ...)` (over the shoulder),
  `pov(prop, who, lens)` (the viewer's view of a prop).
- Long line-shots are covered from 2-4 angles automatically (`shotlib.subcams`: push / arc / drift variants every ~2.6 s).
  That is what keeps "picture changes per minute" up in the scorer.
- Extra shot keys the engine knows: `train` (x0, x1, doors, head, interior keys), `dog`, `diya`, `lamps`, `day`, `nocover`.

**Fixed bug to keep fixed:** `cuts()` must end a scene's last shot at the next scene's first frame; otherwise the frames
between scenes have no shot and hold the previous picture.

## 4. The Actor (film.py)

- `key(f, pose, xy, z, facing, face, hold)`: resets the rig, applies the pose, grounds it once per pose (cached lift), keys location,
  rotation and every pose bone, and keys the pose's face units plus `face` overrides. `hold=True` makes the key CONSTANT.
- **Hold to the cut:** a key whose next key falls in a later shot is CONSTANT, or actors drift through a whole shot toward
  their next position. Face keys get the same treatment except mouth-open and the blinks.
- **Anime seat lift:** for poses tagged `sit`, the lowest vertex under the hips is found and the rig is lifted so the buttocks
  rest 2 cm into a 0.42 m seat.
- `visible(ranges)`: actors render only in their shots (EEVEE then skips them). Everything is keyed through hide_render.
- **Lip sync** `mouth_curve(stem.wav)`: per-frame visemes from that role's own stem. Mouth-open follows loudness (fast attack, slower
  release); pursing comes on dark voiced sounds, corner on bright ones; shapes lead the audio by 2 frames. The visemes are added on top of
  the pose's own face values, so a smile stays a smile. The map from role to actor is in `build()`: change it per film.
- `blinks(f0, f1, seed)`: random blinks on the closure keys.
- **POV and track cameras** are solved after props_bk, at mid-shot, from where the prop really is.

## 5. Poses (`scripts/poses.py`)

Poses aim limbs along directions in character space (faces -Y, left = +X, up = +Z) instead of guessing local Euler
angles, so the same pose works on MPFB and anime rigs. API: `reset`, `relaxed(rig, out, fwd, bend, legs, curl_, asym)`,
`stance`, `arm(rig, side, upper, lower, palm=, hand=)`, `palm_to`, `curl(rig, side, amount)`, `leg(rig, side, upper, lower, foot)`,
`spine(rig, fwd, side, yaw)`, `head(rig, nod, yaw, tilt)`, `tiptoe`, `reach(rig, side, target)`, `aim_at`, `ground`,
`snapshot`/`restore`, `real(rig, name)` (False for missing or dummy bones). Pose functions
in film.py (`p_talk`, `p_sit`, `p_phone_ear`, `walk_pose(phase)`...) return face-unit values. Arm directions tuned for anime
sleeves: `p_phone_ear` arm `(0.55, -0.35, -0.75), (-0.42, 0.02, 0.9)`.

## 6. Gates before the farm (user rule 2026-11-20: "add reviewers in between ... so that rework time would be minimal")

Run them in this order on the built `out/film.blend`. The Aakhri anime build passed all of them before its 4.5 h render.
1. `audit.py`: every visible actor's head inside the frame, nothing blocking the head or chest.
2. `contact_check.py`: FLOOR (sunk < -4 cm, floating > +5 cm), SEAT, INSIDE (body inside a prop) at the first, middle and last frame of every shot.
3. `train_set_check.py` (or your vehicle's own): the vehicle against the set (platform edge, canopy, bridges).
4. `lip_strips.py` + `lip_sheet.py`: one row per line; the mouth bar must follow the audio bar.
5. `review_stills.py` → `review_sheets.py` → the `film-animation-reviewer` agent: one still per camera piece. In the Aakhri
   build it found the blocked POV inserts and the cap skin patch in about 4 minutes. Run it on every rebuild before the farm, not after.
6. A 30-60 s motion test at 480p of the hardest stretch, then show the user before the full render.

## 7. Things that worked in the Aakhri film

- **A twist built into the 3D:** the ghost is excluded from reflections (`hide_probe_plane = True`, `visible_glossy = False`),
  so every wet floor quietly shows no Arjun long before the story says it.
- **Frame 0 is the thumbnail picture:** the opening shot is the moment the title promises.
- **Retention scorer:** `long_metrics.py --score film.mp4 --audience general` (retention-long-video; run it with
  `~/.cache/retention-short-venv/bin/python`, which has librosa). Anime cut: 13/16. Saturation passes now, 240p detail misses
  (anime shading is flat), and first-30 s cuts miss unless the opening is cut faster.
