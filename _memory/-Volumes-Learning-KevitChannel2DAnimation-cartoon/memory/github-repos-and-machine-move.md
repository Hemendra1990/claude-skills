---
name: github-repos-and-machine-move
description: "Where all the video work lives on GitHub (9 private repos, release bundles, no exported videos) after the 2026-11-12 machine move and the 2026-11-15 laptop-replacement backup; the claude-skills README is the restore guide; gotchas; what is not on GitHub"
metadata:
  node_type: memory
  type: reference
  originSessionId: 90880bdc-0e00-4906-9d51-72e53bac78f6
  modified: 2026-11-15T23:10:00.000Z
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
| newday-google-babu | .../newday/google_babu | main | new 2026-11-15; `assets` is a symlink to ../kevit_1987/assets |
| newday-indian-3d-asset-library | .../newday/Indian_3D_Asset_Library | main | |
| blender-demos | .../KevitChannel2DAnimation/blender-demos | main | |

Exported videos are NOT to be pushed. Mid-upload the user said: "dont push the videos", then "but push the videos which are required,
our exported one videos are not required". I had started uploading 17.8 GB of finals as release assets; stopped at 3.6 GB, and on the
user's request ("Delete the partial exported-video uploads") both releases and their tags were deleted the same day. A scan found no project that needs a video as input. Required files over git's 100 MB limit are release
assets: VoiceStudio app zip (`claude-skills` / `machine-move-2026-11-12`), `utkal_full_village_movie.blend` (`cartoon` /
`large-files-2026-11-12`), `jacaranda_tree.bin` (`newday-kevit-1987` / `assets-2026-11-12`).

Facts learned on the way:
- Voice profiles are NOT in VoiceStudio's 3.7 GB runtime folder; they are `~/Library/Application Support/OmniVoice/`
  (`omnivoice.db`, `voices/*.wav`, `prefs.json`, 18 MB). Backed up in `claude-skills/_voices/`.
- The skills repo `.gitignore` is a whitelist; a new skill needs `!<name>/` and `!<name>/**` or git never sees it.
- Story sources copy rule (text sources, `characters/*.jpg`, `voice_eq.wav` for shorts, `lines/*_sq.wav` for films, `song/*.mp3`).
- I branch first on a default branch; for claude-skills the user asked for the skills to be in the repo, so the branch
  `machine-move-2026-11-12` was fast-forwarded into `main`.

Not on GitHub: API key files (`cartoon/gemini-key.textClipping`, `newday/meshy-key.textClipping`, keys in `~/.claude.json`), render
intermediates, Claude memory of non-video projects, anything outside KevitChannel2DAnimation and the home story folders (not checked).

**How to apply:** after a new short or film, mirror its story folder into `elephants-bees/stories/` with
`python3 elephants-bees/scripts/mirror_story.py ~/<story-folder>` (added 2026-11-13; applies the copy rule), attach a file to a
release only if it is a required source file (never the exported video), refresh `claude-skills/_memory` and `_voices` (README section "Add or change a skill later"), then commit and push. On a new
machine follow `claude-skills/README.md`.

Related: [[cartoon-shorts-pipeline]], [[cartoon-3d-film-skill]], [[mountain-man-film]], [[blender-blenderkit-pipeline]].

2026-11-13 push (user: "please commit and push, work from other sessions too which are completed"): elephants-bees 82b2a35 on calf-short
(8 new shorts + stories mirrors), claude-skills c1a0cb0 on main. Skipped newday-kevit-1987: its src was being edited by the busy
newday session that morning (in progress, not completed). Agent backups in _agents differ from ~/.claude/agents on purpose (tools line dropped).

2026-11-14 push (user: "commit and push" after Hawa rev 3): elephants-bees 6ea39fc on calf-short (Hawa), then 90123c4 Himalaya sources (WIP, user asked),
claude-skills 7db27f3 on main (colab-blender, ink skinning, ask rules, _memory). _memory layout is flat: rsync memory/ into _memory/<project>/, not into a memory/ subfolder.

2026-11-15 backup before the laptop is replaced (user: "commit entire KevitChannel2DAnimation along with claude skills for video
generations, all the skills to github along with assets"). Commits: elephants-bees efc3559 + a45fbe6 (+ a last snapshot) on calf-short,
newday-kevit-1987 e843484, newday-google-babu 06d4edd (new repo), claude-skills f4e2e78 + a README/_memory commit. cartoon (b010266) and
blender-demos (f0cc418) were already clean and pushed. New releases: elephants-bees `blender-sources-2026-11-15` (Dharmapada with the
136 MB Meshy Konark GLB, Lingaraj, Piplantri scene zips, 1.6 GB, unzip in ~), claude-skills `pipeline-assets-2026-11-15` (Blender 5.2
user folder with MCP add-on, BlenderKit, MPFB extension + its CC0 human assets; CMU mocap + sky HDRI from remotion-tmp).
Lessons and gotchas:
- Saved research web pages (`research/*.html`) carry the news sites' embed keys (AIza..., apiKey); mirror_story.py now skips .html.
  Its copy rule was widened the same day: cast/feedback/research/endcard/ref/meshy images, voice_eq.wav (else voice.wav),
  line_NN_sq.wav, songs, Meshy GLBs under 95 MB (bigger ones are printed for a release).
- OmniVoice db is live while VoiceStudio runs: snapshot with `sqlite3 ... ".backup"`, never copy db + stale -wal (removed from _voices).
- Realistic Blender shorts read MPFB assets from ~/Library/Application Support/Blender/5.2/extensions/.user/user_default/mpfb/data,
  Piplantri reads /Volumes/Learning/remotion-tmp/{cmu,mpfb_dl/sky.hdr}, and Lingaraj's scene reads Piplantri's env textures.
- /Volumes/Learning/remotion-pub holds only symlinks into elephants-bees/public (night-bundle.mjs bundles from it).
- The old ASR venv (~/elephants-bees-short/asr-venv) is gone; faster-whisper now lives in ~/.cache/retention-short-venv.
- claude-skills now whitelists every folder: synced/, reverse-engineer-anything/, _agent_skills/ (real copies of ~/.agents/skills),
  _project_skills/ (cute-3d-modeling from GeminiBlenderAsset). _config gained known_marketplaces.json, settings.local.json and
  mcp_servers.redacted.json (rea, meshy, elevenlabs with keys removed).
Follow-up needed: yawn (rendering), irula (just started) and india-two-wheelers (GeminiBlenderAsset, finishing) were snapshotted
mid-work; mirror and commit them again when they finish. Found but NOT backed up (outside the brief): /Volumes/Learning/CarbonCartoons
(separate three.js studio, no git, ~4.7 GB with node_modules and a 516 MB mp4) and /Volumes/Learning/GeminiBlenderAsset/demo.

**Rendered videos (user, 2026-11-15):** "I dont need the rendered videos in git, we can ignore them." All 9 repos got `*.mp4 *.mov *.webm *.mkv *.avi` in .gitignore. The rule sits at the end of claude-skills' whitelist. Videos tracked from earlier commits stayed tracked: cartoon has 275 (finals, drafts and raw shot clips), blender-demos 227, super_mamu 2 and skills 1. Removing them from history would need a force-push, which only happens if the user asks.
