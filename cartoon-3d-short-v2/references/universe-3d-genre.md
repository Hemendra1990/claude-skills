# Universe 3D world short (Sonnet Ice video style)

The fourth video type of this skill. It replaces Steps 1-9 of SKILL.md (those are Remotion/Katoon steps).

**Reference episode:** "Why America Sold Frozen Ponds to India" (3 December 2026), 57.9 s, 1080x1920, 30 fps, 13 worlds.
- Video and documents: `/Volumes/Learning/KevitChannel2DAnimation/Videos/Shorts/2026-12-03/ice-ship/`
  (`docs/PREPRODUCTION.md` is the model for section 12; `docs/REPORT.md` lists what was measured and what is weak).
- Source: `/Volumes/Learning/KevitChannel2DAnimation/whyalaya-universe/episodes/ice_ship/`.
- Honest baseline: -14.0 LUFS, true peak -1.5 dBFS, but its motion gate **failed** (4.79, minimum 5). Do better.

## What makes the style
- **Original creatures, never stickmen, humanoids or mascots.** Design law for every living thing: a glazed or glassy
  shell, a glowing core that shows the mood, one floating part that trails the body, bead eyes with shell lids.
  `lib/cast.py` has Kyu (the series guide, a living question mark; keep it), Barfi, Ghanti, Tudor, Garmi. Each new
  story invents the reaction creatures and antagonist it needs, under the same law.
- **A new maximalist world for nearly every sentence**, each with its own colour pair, three depth layers, living extras.
- **Words are solid 3D objects** the camera passes through, under or past; each word behaves like its meaning.
- **Joins are camera moves** (arch, iris, ripple, barn doors, frost), and the film closes into frame 0 as a loop.
- **No outro, subscribe card or photo end card.** Frame 0 is already in the middle of an event, with the hook text.
- All pictures and sound are made in code: Blender 5.2 EEVEE (headless, `-b --factory-startup`) and a numpy audio kit.
  No Remotion, Katoon mascot, `gate30` or 2K master. Delivery is 1080x1920.

## The brief
Read [`universe-3d-brief.md`](universe-3d-brief.md) in full before pre-production and again before final QC
(section 13: "Reject generic results"). A newer brief or words from the owner win. Length 35-55 s per the brief;
the owner allowed 58 s once. Above 55 s, ask.

## Hard rules
- Nothing is uploaded or published.
- ElevenLabs key stays in `cartoon/.env`, loaded by dotenv. Never print it or put it in code. Check credits first.
- The owner approves pre-production (brief section 12) and the cast sheets **before** any animation.
  With `dont ask question`: write the same documents, skip the waiting, and list the choices made in REPORT.md.
- If the owner hands over a script with facts, "keep out" or "check before upload" notes, they bind. A script line
  that fails fact-checking is changed only with the owner's approval.
- Delete nothing in `drafts/` or `frames/` without asking.
- A gate that fails is reported as FAIL, with the number.

## Where things live
| What | Path |
|---|---|
| Project, the source of truth (not a git repo) | `/Volumes/Learning/KevitChannel2DAnimation/whyalaya-universe/` : `lib/`, `audio/`, `sheets/`, `episodes/<slug_code>/` |
| Starter files for a new episode | `templates/universe-3d/episode/` |
| Restore copy of the shared `lib/`, `audio/`, `sheets/` | `templates/universe-3d/kit/` (copy newer project files back here after improving them) |
| Scripts | `scripts/universe/` |
| Output | `Videos/Shorts/<YYYY-MM-DD>/<slug>/{final,thumb,docs,drafts,frames}` |
| Python | `~/.cache/retention-short-venv/bin/python` |

## Stages

Below, `$S` = `~/.claude/skills/cartoon-3d-short-v2/scripts/universe`, `$PY` = `~/.cache/retention-short-venv/bin/python`; run from
the project folder, `EP` = `episodes/<slug_code>`, `<videos>` = the episode's output folder (`EP/episode.json`).

**1. Bootstrap**, on the day the video is started (it makes the folders and animates nothing; the documents below
go into them, and the output folder keeps this date).
```
python3 $S/new_episode.py <slug> --title "<title>"
$S/stills.sh episodes/<slug_code> "hello 0.0,0.6,2.0"      # smoke test: the starter world must render
```

**2. Facts.** Verify every number, date, name and claim against primary or authoritative sources, with an independent
checker subagent. Write `docs/FACTCHECK.md` (what may and may not be shown).

**3. Pre-production, then stop for approval.** `docs/PREPRODUCTION.md` with sections A concept, B character bible,
C world bible (about 10-14 worlds), D timed script (delivery, emphasis words, captions, visual action),
E storyboard (every field listed in brief section 12 E), F production plan. In the storyboard, name the **large moving
subject for every second**; see "Motion" below.

**4. Voice.** One take per line in `docs/voice_script.txt`; edit `EP/voice_config.py` (one `LINES` entry per line:
delivery tags, tempo, silence after; `BEATS` for scripted pauses). Then `$PY EP/voice_rec.py`; for a new take of
some lines `--redo 3,7`, and `--take 2`, `--take 3` for further ones. Pace is brisk, never slow.
- Default: ElevenLabs `eleven_v4`, voice Deekshith.
- Audition (if asked): `$PY EP/audition.py --dry-run` shows the credit cost, then run without `--dry-run`, send the
  files, set `VOICE` to the owner's pick.
- VoiceStudio: set `ENGINE = 'voicestudio'`, start the app (`curl localhost:3900/health`), set every `LINES` tempo to
  1.0 first and adjust by ear. This engine path has been tested only against a stand-in server, not the app itself.

The aligner is English only. Fix every "ASR MISMATCHES" entry that is a real misread, and name hard words the owner
should listen to, since meters do not hear pronunciation. Then lock `DUR` in `timeline.py`.

**5. Timeline.** Write `SHOTS` and `TRANS` in `timeline.py` from the storyboard, every time taken from `T(line, word)`.

**6. Cast sheets and frame 0, then stop for approval.** Add new creatures to `lib/cast.py` (do not change how existing
ones look) and list every creature of the episode in `EP/cast_sheet.py` `SHEET`:
```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P EP/cast_sheet.py -- <videos>/drafts/cast
PCT=100 SAMPLES=48 $S/stills.sh EP "<hero_world> 0.0"
```
The first gives a hero view of each creature and the black silhouette test. The second needs the opening world built
far enough to show frame 0 (hook text readable, a real event in progress); it also prints the seconds per
final-quality frame. (`sheets/studio.py` and `compose.py` are the ice ship's own sheet makers, an example for a
richer bible with turnarounds and expressions.)

**7. Finish the hero world.** Motion from frame 1. It becomes the example for the other builders.

**8. The other worlds, in parallel.** One builder subagent per one or two worlds. Give each: the episode's
`WORLD_GUIDE.md` path, its storyboard shots, the hero world path. Builders edit only their own world modules.
Each runs `world_motion.sh` before reporting. Say the build is done only after **every** agent has reported.

**8b. Owner's live preview, before any render (asked 2026-12-05).** `$S/preview.sh EP <world>` opens the world in the
Blender window: Space plays with the narration, saving a file rebuilds the view, the header shows shot, time and
spoken word. One world at a time; joins between worlds and the full mix show only in the draft. Take the owner's
changes here, then draft.

**9. Draft and review (max 3 rounds).**
```
$S/render.sh EP draft 50 24
$PY EP/assemble.py <videos>/frames/draft <videos>/drafts/draft1_540.mp4 --size 540x960
$S/qc.sh <videos>/drafts/draft1_540.mp4 <videos>/drafts/qc
```
Then a fresh reviewer subagent with no builder context looks at full-size frames at every spoken word and join, with
the checklist below. The motion gate must PASS before the final render; if it still fails after three rounds, show the
owner the number and the quiet seconds and let them decide.

**10. Sound.** Edit the two EPISODE sections of `EP/audio/mix.py` (one cue per visible event, music that changes with
the story), run it, read `mix_stats.json`: -14 LUFS, true peak at most -1.2, voice about 9-10 dB over music and
effects (effects and music loud), quietest word margin about 6-7 dB or better. Worked example:
`episodes/ice_ship/audio/mix.py`.

**11. Final render and delivery.**
```
$S/render.sh EP full 100 48                    # resume after a stop: EXTRA=--skip-existing
$S/deliver.sh EP full                          # master, 720p share copy (<30 MB), thumbnail, measurements
```
Read the numbers of the **delivered** file, look at `loop_first_last.jpg`, open full-size frames at every moment a
reviewer or the flicker scan flagged. A flagged flicker is fine only if it is staged motion; say which.

**12. Hand over.** Write `docs/YOUTUBE.md` (title, description with sources and credits, AI and dramatisation
disclosure, pinned comment, tags, time), `docs/REPORT.md` (measured table, brief section 13 answers, weak spots in
order, what nobody has checked) and `docs/CREDITS.md`. Send the share copy. Ask before deleting drafts and frames
(the reference episode left about 7.6 GB).

## Motion: the lesson that cost three drafts
The gate measures **subject** motion after removing camera motion. The reference episode went 4.53, then 4.73 after
adding camera arcs, then 4.79 after rocking and sea swell: camera work hardly counts. What counts is large things
moving across the frame. Plan it per second in the storyboard, check each world with `world_motion.sh` the day it is
built, and fix calm worlds before assembling anything. A deliberately still moment is allowed only if the rest of the
film carries the average.

## Reviewer checklist (every one of these happened)
- Caption words differ from the narration, are out of order or dropped.
- A word cut by the frame edge or outside the safe zone (x 80-940, y 260-1450).
- A character covering a caption or a map label; a city label off frame.
- Decoration that reads as a missing-font glyph; a blank sign or prop dropping through frame.
- A figure or reveal appearing before its line; the final name unreadable when the last transition starts.
- Frame filled with one flat colour (camera flew through a letter).
- A `dip` transition reads as a black blink: use `iris`.
- A flat clip-art figure. Real people become faceless, dignified silhouettes, never an invented likeness; ask the
  owner for a cultural check where it matters.
- India maps: official outline, shape unmodified (DataMeet, CC BY 4.0, credited).

## Time and machine (measured on this Mac, reference episode)
| Pass | Per frame | Whole film |
|---|---|---|
| 540p, 24 samples | about 1-2.4 s | draft |
| 1080x1920, 48 samples, 2 Blender processes | about 3-10 s | 1,883 world frames in 83 min |

32 samples looked nearly the same as 48 (slight grain on ice). Time your own frames before telling the owner how long
a render will take. Check free disk first. Rendering this style on Google Colab (`colab-blender`) has **not been tried
yet**: if the owner picks it, render one world there and compare before sending the rest.

## Traps
- zsh does not split `$var` into words; keep render loops in the bash scripts.
- AAC at 192k raised the true peak from -1.6 (wav) to +0.6 dBTP. `assemble.py` uses 320k; still measure the mp4.
- Frames are files named by global frame, one folder per world: the same world cannot sit on both sides of a
  transition at two different times (`timeline.frames_for` raises).
- `frame(t)` must be a pure function of time, or resumed and parallel renders will not match.
