---
name: history-doc-3d
description: Make a 10-12 minute 16:9 history or legend documentary as an acted cartoon film - flat 2D cartoon characters who speak with lip sync, acting inside a colourful three.js 3D world, relief maps with armies and boats travelling on them, a narrator plus character voices (Odia, Hindi or English, ElevenLabs), a 480p draft for the owner, then a 1080p master with YouTube kit, thumbnails and character reference sheets. Built from the owner-approved Kanchi Vijay film, with a ready project template, approved voices, sets, cast and sound. Use this whenever the user says /history-doc-3d, "like Kanchi Vijay", "like the last documentary", wants a documentary or history or legend video where characters speak or act, cartoon characters in a 3D world, "not a slideshow", or a long Odia or Hindi history video, even if they do not name this skill. history-doc-long is the narrator-over-archive Blender documentary for US/UK viewers; cartoon-3d-film is for a screenplay the user supplies.
---

# history-doc-3d: documentary as an acted cartoon film

The first film made this way was Kanchi Vijay (11:42, Odia, 2026-12-08). The owner had rejected an earlier cut of it
("no meaningful scenes, it just has slideshows") and said of the remake: "I loved the way you made it. so please make
it better next time". That film is the floor, not the target: see "Make it better" at the end.

## What the owner wants (each came from a correction)
- **Scenes are acted.** Every shot has someone or something doing what the line says. A held picture with a camera move is a slideshow.
- **Flat 2D cartoon cast inside a real, colourful 3D world.** Stylise the characters, never the world. No washed-out grade.
- **Characters speak,** with lip sync. They move for the verb being spoken, not to look busy; listeners look at the speaker.
- **A map is never alone:** an army, boat, rider or messenger travels on it.
- **Show what the words say, at scale** (an army is hundreds, a festival is a crowd).
- **Clear framing:** heads and mouths inside the frame and above the captions; nothing in front of the subject.
- **See before the long render:** script and cast first, then a **480p draft**, then **1080p**. Upload nothing without a yes.
- Grandfather in Odia is **ଅଜା**, never ଆଜା.

## Places
- Tools are not on PATH. Set these first, and keep `$P` absolute so commands still work after `cd $P/web`:
  ```
  PY=~/.cache/retention-short-venv/bin/python; S=~/.claude/skills/history-doc-3d/scripts
  P=/Volumes/Learning/KevitChannel2DAnimation/Projects/<slug>
  V=/Volumes/Learning/KevitChannel2DAnimation/Videos/Long/<date>/<slug>      # new_film.sh prints it
  ```
  `$S/mix.py` runs `history-doc-long/scripts/doc_mix.py`, so that skill must stay installed.
- Library (models, textures, sound, approved voices, node modules): `/Volumes/Learning/KevitChannel2DAnimation/Library/doc3d/`.
- Project (sources): `Projects/<slug>/`. Renders: `Videos/Long/<date>/<slug>/{final,thumb,docs,drafts,frames}` (never in the project).
- Worked examples to copy staging patterns from: `Projects/kanchi-vijay-3d/web/src/shots/` and `Projects/bisar-mridanga/web/src/shots/` (night, rain, boat, disguise, a prop that glows).

## Before starting
1. Read `references/lessons.md`. If `Research/` in the channel folder has a dated folder from `odia-yt-research`,
   read the newest one first: it says what the audience searches for and which topics are open.
2. Ask in one message only what the request does not say: topic, language (Odia unless told otherwise), length (10-12 min).
3. Check plan usage before each Fable or Opus spawn (budget guard in the project CLAUDE.md).

## The run

| # | Stage | Done when |
|---|---|---|
| 1 | Setup: `scripts/new_film.sh <slug>` | project and output folders exist |
| 2 | Facts: `docs/FACTS.md` | every claim sourced; MUST NOT SAY, legend vs record, name spellings, what objects look like |
| 3 | Story: `docs/story.json` | lint 0 errors, retention review and independent fact check fixed |
| **A** | **Owner: script + character sheet + voices** | **owner says yes** (voice credits are spent only after this) |
| 4 | Voice and timeline | every take transcribed and matched |
| 5 | Staging, act by act | `check.mjs` 0 errors, warnings looked at |
| 6 | Mix and 480p draft | `qa.py` PASS, `video-judge` findings fixed |
| **B** | **Owner: 480p draft + live preview** | **owner says render the final** |
| 7 | 1080p master | `qa.py` PASS |
| 8 | Kit: YouTube text, credits, thumbnails, references | files in `thumb/` and `docs/` |
| 9 | Learn | lessons and reusable pieces saved back |

### 2. Facts
Research in the main session: primary or strong secondary sources for every number, date, name and superlative. Write
down what things physically are (stone or copper plate, who rides which horse, costume), because staging and narration
both come from it. No topic yet: spawn `doc-topic-scout` and tell it the audience and language.

### 3. Story
Before the script, write `docs/PACKAGING.md`: 5 title options under 60 characters (language of the film) and 2 thumbnail
concepts (what is seen, the 2-4 words on it). The script's cold open has to pay off the chosen title.
Spawn `doc-story-architect`. Point it at FACTS.md and `references/story-format.md`, and tell it:
the film is acted (dialogue 20 %+ of runtime, no narration run over 45 s without a character), every shot names what the
viewer sees and what acts, the cold open puts the hook picture on frame 0 and its question within 15 s, legend and record
are kept apart, historical speakers are dramatisation, and no deity speaks unless the owner asks.
Then: `$PY $S/lint_story.py $P` until 0 errors; `film-retention-doctor` on the story (tell it to write nothing);
one **independent** fact check by an agent that did not write it, covering narration, dialogue, captions and every "see" line.

### Gate A
Send one message with: the script as a readable table (speaker, line, what we see), the character sheet
(`cd $P/web && node shoot.mjs "charref.html?v=cast" $V/drafts/cast.png`; run `$S/voice.py $P --guide` and
`$S/timeline.py $P` first so the page knows the cast), and the voices. Reuse the approved voices in the library's `voices.json` by role; audition only roles
it does not have. New costumes go in `web/src/cast/looks.js` before the sheet.

### 4. Voice and timeline
```
$PY $S/voice.py $P --dry      # characters and rough credits
$PY $S/voice.py $P            # records, transcribes, compares, re-rolls rejected pronunciations
$PY $S/timeline.py $P
```
Listen to every id on the "to listen to" list. To fix pronunciation without touching a caption, give the scene a `"say"`
field (and `"voice_mood": ""` if a mood tag is causing it), then `--only <ids> --bump`.
While waiting for Gate A, `voice.py --guide` gives placeholder timing so staging can start.

### 5. Staging
Read `references/staging.md`. Write one file per act in `web/src/shots/`, delete `demo.js`, look at a contact sheet after
every 8-10 shots (`node shoot.mjs "sheetfilm.html?items=S010,S011&cols=3&f=0.2,0.8" sheet.png`), then:
```
cd $P/web && node check.mjs --sheet $V/drafts/flagged.png
```
It renders every shot and fails on a speaker out of frame, a mouth behind the caption, a missing speaker or a mouth that
does not move. Clear every error; open the sheet for warnings (cut heads, hidden faces) and fix the real ones.
Live preview for the owner: `npm run dev` in `web/`, then `http://127.0.0.1:5190/film.html`.

### 6. Mix and 480p draft
```
$PY $S/mix.py $P
cd $P/web && node render.mjs --out $V/drafts --name <slug>_480p.mp4 --w 854 --audio $V/drafts/mix/mix.m4a
$PY $S/qa.py $P $V/drafts/<slug>_480p.mp4
```
Then the judge and editor passes in `references/judge.md` (sinking, faces, camera angles, every frame by machine,
sheets by eye), and `video-judge` on the draft, all **before** the owner sees it. On the first film the judge ran after
the owner had approved, so real defects shipped.

### Gate B
Send the 480p file and the preview address, with the length and anything you chose on the owner's behalf. After changes,
run the same render command again: only the chunks that changed are rendered. Changes under `web/public/`
(a model, texture or the map) are not detected: add `--fresh`. Wait for the yes.

### 7. 1080p
`node render.mjs --out $V/final --name <slug>_1080p.mp4 --w 1920 --audio $V/drafts/mix/mix.m4a` (background),
then `$S/qa.py` on it. Also run `~/.claude/skills/history-doc-long/scripts/originality_check.py check` (see that skill's
`references/anti_slop.md`). Delete `$V/final/chunks` once the owner has the master.

### 8. Kit
These two live in `$V/docs/`, not in the project.
- `YOUTUBE.md`: title and two alternates, description with the chapter times `timeline.py` printed, tags, pinned
  comment, disclosure (dramatised dialogue; AI voices and music), credits.
- `CREDITS.md`: already there, starts from the library's list; add every new asset with title, author, licence and link.
- Thumbnails: `web/public/thumb.json`, then `node shoot.mjs "thumb.html?v=A" $V/thumb/thumb_A.png` (and B).
  Spec: `{"A": {"shot": "S010_1", "f": 0.9, "crop": [0,0,1920,1080], "lines": [["TEXT", "#FFD21F", 176]], "x": 48, "y": [300, 500], "maxW": 690, "shade": "left"}}`
- Owner asked for both after the first film: character reference sheets (`charref.html?v=one&id=<look>` and `v=cast`) plus
  a clean scene (`thumb.html?v=A&clean=1`) into `thumb/ref/`, and `THUMBNAIL_PROMPT.md` from `references/thumbnail_prompt.md`.
- `SHORTS.md`: mark 2 moments of 30-55 s that stand alone as vertical Shorts (start, end, hook line, why).
- End of film: a references page (`refs` card in story.json, see `references/story-format.md`).
- The owner uploads or asks you to. Never upload on your own.

### 9. Learn
Append what the owner said and what broke to `references/lessons.md`. Copy reusable new sets, looks, props and fixes from
the project back into `assets/template/`, new voices into the library `voices.json`, new assets (with credits) and sounds
into the library. This is how the next film starts ahead of this one.

## Make it better
Pick at least one upgrade before staging, tell the owner which, and judge it at Gate B. Ideas not yet tried:
listener reactions on every line; walk-and-talk shots instead of standing pairs; an exploded view of the story's key
object (the rath models have named parts); a second crowd behaviour (bargaining, drumming, running); over-the-shoulder
coverage in long conversations; weather that changes with the act; hand-drawn map labels that grow along routes.

## Reference files
- `references/story-format.md`: story.json fields. Read before writing or briefing the story.
- `references/staging.md`: shot API, helpers, sets, cast, poses. Read before staging.
- `references/lessons.md`: defects and gotchas, with how they are now caught.
- `references/judge.md`: the machine passes, the judge and editor briefs, how to report them.
- `references/thumbnail_prompt.md`: image-generator prompt template.
