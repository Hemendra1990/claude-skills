---
name: github-repos-and-machine-move
description: "Where all the video work lives on GitHub after the 2026-11-12 machine-move backup (8 private repos + releases with the finished videos), what the claude-skills README covers, and what is not on GitHub"
metadata:
  node_type: memory
  type: reference
  originSessionId: 90880bdc-0e00-4906-9d51-72e53bac78f6
  modified: 2026-11-12T09:02:23.666Z
---

On 2026-11-12 the user said: "Please commit all the changes and push to github. I am going to change the machine", then "commit the
claude skills too ... All my video generation related skills, Also add a readme there how to add those skills later in claude", then
"please make sure nothing is left otherwise I will be doomed". All repositories are private under github.com/Hemendra1990.

| Repo | Local folder | Branch | Notes |
|---|---|---|---|
| cartoon | /Volumes/Learning/KevitChannel2DAnimation/cartoon | film-7-more-than-a-smile | ToonStudio films, score engine |
| elephants-bees | .../KevitChannel2DAnimation/elephants-bees | calf-short | had no remote before; `stories/<name>/` mirrors each story folder's sources |
| claude-skills | ~/.claude/skills | main | skills, `_agents`, `_claude_ai_skills`, `_memory`, `_config`, `_voices`, setup README |
| newday-village-vehicles | .../newday/village_vehicles | meshy-assets | `assets_3d/` is git-ignored there: new Meshy props need `git add -f` |
| newday-super-mamu | .../newday/super_mamu | main | |
| newday-kevit-1987 | .../newday/kevit_1987 | main | was not under git before |
| newday-indian-3d-asset-library | .../newday/Indian_3D_Asset_Library | main | |
| blender-demos | .../KevitChannel2DAnimation/blender-demos | main | |

Finished videos (too big for git) are release assets: `elephants-bees` release `finals-2026-11-12` (every story folder's top-level mp4,
named `<story folder>__<file>`), `cartoon` release `masters-2026-11-12`, `newday-village-vehicles` `finals-2026-11-12`,
`newday-super-mamu` and `newday-kevit-1987` `final-2026-11-12`, and the VoiceStudio 0.5.7 app in `claude-skills` release
`machine-move-2026-11-12`. Upload script: scratchpad `upload_finals.py` (smallest first, retries, skips what is there).

Facts learned on the way:
- Voice profiles are NOT in VoiceStudio's 3.7 GB runtime folder; they are `~/Library/Application Support/OmniVoice/`
  (`omnivoice.db`, `voices/*.wav`, `prefs.json`, 18 MB). Backed up in `claude-skills/_voices/`.
- The skills repo `.gitignore` is a whitelist; a new skill needs `!<name>/` and `!<name>/**` or git never sees it.
- Story sources copy rule (text sources, `characters/*.jpg`, `voice_eq.wav` for shorts, `lines/*_sq.wav` for films, `song/*.mp3`).
- I branch first on a default branch; for claude-skills the user asked for the skills to be in the repo, so the branch
  `machine-move-2026-11-12` was fast-forwarded into `main`.

Not on GitHub: API key files (`cartoon/gemini-key.textClipping`, `newday/meshy-key.textClipping`, keys in `~/.claude.json`), render
intermediates, Claude memory of non-video projects, anything outside KevitChannel2DAnimation and the home story folders (not checked).

**How to apply:** after a new short or film, mirror its story folder into `elephants-bees/stories/`, attach its finished videos to a
release, refresh `claude-skills/_memory` and `_voices` (README section "Add or change a skill later"), then commit and push. On a new
machine follow `claude-skills/README.md`.

Related: [[cartoon-shorts-pipeline]], [[cartoon-3d-film-skill]], [[mountain-man-film]], [[blender-blenderkit-pipeline]].
