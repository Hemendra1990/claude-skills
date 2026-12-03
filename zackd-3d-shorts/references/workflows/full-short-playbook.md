# Full-short playbook (from the Lingaraj short, 2026-11-14/15)

The first real short made with this skill: "Why the British Had to Peek Over This Temple's Wall", 43.7 s, 9 MPFB
characters plus recoloured extras, about 2,500 set objects, one continuous camera over 1252 frames, 2K EEVEE.
Delivered at 22/24 with the motion gate passed, after three versions. Most of the time went on faults that
the kit now builds in from the start. Use this order for the next short.

## Where the time went

| Version | Result | Fault found | Cost | Now built in |
|---|---|---|---|---|
| v1 (2026-11-14, result 19:30) | 13/24, motion FAIL | pale flat look: plain gradient sky, untextured stone and ground, AgX + haze; camera swings showing only sky; static dialogue holds | a full 2K render plus a rebuild | `world_kit.photo`, `hdri_world`, `ground`, `haze`, `render_2k`, `tools/grade.py` (LINGARAJ); `camera_report` |
| v2 (done 22:40) | 22/24, motion PASS | user: "screen blinks" (gate and overhead), flag barely moves, too few people | user review round + rebuild | `world_kit.ground` (no giant plane), `tools/blink_scan.py`, `wave_flag`, `recolour` |
| v3 render (Colab) | | after the render: ground layers popped in during the opening aerial (frames 26-28) | 52 frames re-rendered | `world_kit.aerial_clip` in the build |
| v3 (done 2026-11-15 04:05) | 22/24, motion PASS, blink 0 | | | |

Render speed, measured: Mac M5 7.7-16 s a frame while another Blender job shared it; 4.2-6.3 s with the Mac to
itself (1252 frames in about 62 min); Colab L4 1.6-1.8 s a frame per job. Scene sync of the rigged cast, not
sampling, dominated on the Mac, so a quarter-size draft was no faster there.

## The order that works

1. **Script and gates from the house skills** (`retention-story-short`: hook, lint, voice pace question, cast gate).
   Ask Colab or Mac first. Say Colab for a full 2K render of a crowded set (1.6-1.8 s a frame against
   4.2-6.3 s on the Mac with the Mac to itself: 2.3-3.9x).
2. **Assets** in one go: `python3 scripts/tools/ph_fetch.py ASSETS --tex ... --hdri sunflowers_puresky` (CC0,
   Poly Haven, 2k textures and an 8k sky). Pick a sky with dense cloud all round the horizon: blue gaps kept the
   scorer's flat-areas metric high.
3. **Cast.** Realistic MPFB people with fitted period costume, built with `examples/lingaraj/blender/vkit.py` +
   `chars.py`, shown as three sheets (`sheet1-3.py`, `compose*.py`, `checks.py` for the head crops). The user's
   verdict was "cast look fantastic" after five named fixes. Design recoloured extras sets in the same pass: the
   v3 crowd was cast sets 3-5 run through `world_kit.recolour`.
4. **Set** with the look in from the start: `world_kit.ground`, `photo` materials on every big surface (world
   projection, so scaled copies do not streak), `hdri_world` + a sun lamp, `haze` with the colour sampled from
   the sky's horizon row, bunting and `wave_flag` on anything that should move in the wind. Check `--preview`
   stills from the air and from eye level before any animation. Daylight stays near-neutral (sun about
   1.0/0.94/0.86 at 28-48 deg, AgX Medium High Contrast); trees through `leaf_lod`/`leaf_tint`, palms through
   `crisp_foliage`, and `haze(..., mist_erode=5)` wherever foliage meets the sky. Check foliage at full size from
   the highest aerial (Puri: white twigs and white frond rims were missed at preview size).
5. **One continuous camera**: `world_kit.camera_path(KEYS)`. Then, before any render:
   `camera_report` (sky runs and whips), `clear_camera_path` (fly-throughs), `aerial_clip` for high frames.
   On Lingaraj, `camera_report` found all three whips that remained as brightness flips (25.6, 113.7 and
   45.5 degrees a frame) and flagged two look-ups at the 45 m tower (intended, so read every flag).
6. **Cast animation**: walk paths, poses every 6-12 frames, slow arcs round speakers and extras walking behind
   them (static two-shots fail the motion gate). Measure feet-to-floor before any visibility keys.
7. **Speed passes last**: `hide_offscreen` (after every other visibility pass and before props parented to
   characters), `render_2k` (32 samples, motion blur off, resumable).
8. **Stills, then a draft.** Stills at story frames at full size; a quarter-size draft with `draft_check.sh` for
   the motion gate (on Colab, where drafts are cheap).
9. **Render.** Mac: `--anim`, check `tools/chunk_motion.sh FRAMES png` while it runs. Colab:
   `world_kit.pack_for_colab(dst)`, push the folder with the packed file and `tools/colab_render.py`, start
   ~400-frame jobs with `cb.py bg`, pull with `tools/colab_pull_frames.sh`, then `cb.py down`.
10. **Blink scan on the raw frames** (`tools/blink_scan.py FRAMES`, about 8 s): any alternating run is a fault
    to fix before the finish. The score and motion gates cannot see it.
11. **Finish**: `tools/finish_short.py finish.json` (grade, captions, real-photo end card, mix, 720p share copy).
    Realistic shorts: `"grade": "natural"` and no `post_sat`. Sources only on the end card, `"style": "proof"`, with
    the quote cards (and their SFX in the mix) after the narrated tag; never citation tags inside the film.
    `--upto 300` for a quick check and `--card-only` to look at the card.
12. **Gates and full-size check**: `score_short.py` (target ≥ 22/24), `motion_check.py`, one frame per beat at full
    size plus 0-2 s, then deliver.

## Files to copy for the next short

`examples/lingaraj/` is the build as delivered, kept as a worked example. Paths in it are hard-coded to
`~/lingaraj-short`, so copy and adapt; the generic parts are already in `scripts/world_kit.py` and
`scripts/tools/`. See `examples/lingaraj/README.md` for what each file does and the commands in order.
`examples/puri_jagannath/` (2026-11-17) adds a Meshy temple with a plaster shell, a surf sea, an instanced town,
dhoti-kurta crowds and the natural look; its README lists each user complaint with the cause and fix.
