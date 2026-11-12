---
name: github-repos-and-machine-move
description: "Where the work lives on GitHub after the 2026-11-12 machine move push - cartoon, elephants-bees (new private repo), claude-skills branch - and what is NOT on GitHub"
metadata:
  node_type: memory
  type: reference
  originSessionId: 90880bdc-0e00-4906-9d51-72e53bac78f6
  modified: 2026-11-12T08:30:24.986Z
---

On 2026-11-12 the user said: "Please commit all the changes and push to github. I am going to change the machine". All three repos are
private under github.com/Hemendra1990.

- **cartoon** (ToonStudio films, /Volumes/Learning/KevitChannel2DAnimation/cartoon): branch `film-7-more-than-a-smile`, commits
  8f3db28 (film 9) and a5d1566 (all other projects). `.gitignore` keeps out `gemini-key.textClipping` (a local API key file),
  `.playwright-mcp/`, `.mkm_sync/`, raw frame dumps and files over 100 MB.
- **elephants-bees** (Remotion + three.js shorts and films): had no remote until this day; created private
  `Hemendra1990/elephants-bees`, branches `main` and `calf-short` (work is on `calf-short`, commit d58ab7d). Its `stories/<name>/`
  folder mirrors each `~/<name>-short` or `~/<name>-film` story folder: script, YouTube kit, audio scripts, voice text, cast sheets;
  the two films also carry their `_sq` voice takes and the mountain film its song. Copy rule: scratchpad script `stories_sync.py`
  (text sources, `characters/*.jpg`, `voice_eq.wav` for shorts, `lines/*_sq.wav` for films, `song/*.mp3`; no renders, stems, venvs).
- **claude-skills** (~/.claude/skills): pushed on branch `machine-move-2026-11-12` (commit 86cdc6c), NOT merged to `main` (I branch
  first on a default branch). Its `.gitignore` is a whitelist: a new skill is invisible to git until its folder is added there
  (cartoon-3d-film, cartoon-3d-long and village-world-3d had been missing).

Not on GitHub (told to the user): masters and renders in the `~/*-short` and `~/*-film` folders (about 38 GB), VoiceStudio data with the
locked voice profiles (`~/Library/Application Support/VoiceStudio`, 3.8 GB), this memory folder, `~/.claude/agents`, and the ignored
big files in cartoon. Memory was deliberately not pushed: it holds notes about the user, and they had asked only for repo changes.

**How to apply:** after a new short or film, mirror its story folder into `elephants-bees/stories/` before committing; when adding a
skill, add it to the skills whitelist; on the new machine check whether `machine-move-2026-11-12` was merged before assuming `main`
is current.

Related: [[cartoon-shorts-pipeline]], [[cartoon-3d-film-skill]], [[mountain-man-film]].
