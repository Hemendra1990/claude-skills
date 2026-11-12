# claude-skills

Private. Everything Claude needs to make the Kevit channel shorts and films: our own skills, the film crew agents, backups of
the video skills kept in the claude.ai account, the project memory, the Claude configuration and the voice profiles.

**Keep this repository private.** `references/` folders hold study frames from other channels, `_voices/` holds reference
recordings of real voices, and `_memory/` holds working notes.

Last full backup: 2026-11-12 (before a machine change).

## What is here

| Folder | What it is | Where it goes on a machine |
|---|---|---|
| `cartoon-3d-short/` | Render pipeline for vertical shorts (three.js + Remotion, VoiceStudio narration, synth audio) | `~/.claude/skills/` |
| `retention-story-short/` | High-retention shorts: script linter, voice check, scorer, cast gate, lit world kit, crisp look, blind panel, Blender kit | `~/.claude/skills/` |
| `cartoon-3d-long/` | 5-10 minute narrator-led 16:9 videos in the shorts' look | `~/.claude/skills/` |
| `cartoon-3d-film/` | Supplied screenplay to a long dialogue film (character voices, lip-sync, chunked render) | `~/.claude/skills/` |
| `film-studio/` | Long films through 11 stages with maker and reviewer agents | `~/.claude/skills/` |
| `retention-long-video/` | Retention study, plan checker and scorer for 5-15 minute videos | `~/.claude/skills/` |
| `village-world-3d/` | Blender Python village: trees, vehicles, the cast as jointed 3D figures | `~/.claude/skills/` |
| `mem-audit/`, `graphify/` | RAM audit; knowledge-graph skill used by the global rules | `~/.claude/skills/` |
| `_agents/` | The 24 `film-*` agents that `film-studio` uses | `~/.claude/agents/` |
| `_config/agents_installed/` | The same agents exactly as installed on the old machine (they still carry a fixed `tools:` line that `_agents/` dropped on 9 November; use these if an agent misbehaves) | `~/.claude/agents/` |
| `_claude_ai_skills/` | Backup copies of `film-director` and `cartoon-scene-builder` (they live in the claude.ai account) | see step 5 |
| `_memory/` | Claude's project memory for the three video project folders | `~/.claude/projects/<same name>/memory/` |
| `_config/` | Global `CLAUDE.md`, `settings.json`, hooks, plugin list, Python package lists, tool versions | `~/.claude/` (see step 6) |
| `_voices/` | VoiceStudio voice profiles: database, reference recordings, the list in `profiles.md` | `~/Library/Application Support/OmniVoice/` |

The other repositories (all private, account `Hemendra1990`):

| Repository | What it holds | Clone to | Branch |
|---|---|---|---|
| `elephants-bees` | Remotion + three.js project with every short and film; `stories/` has the script, YouTube kit, audio scripts, voice text and cast sheets of each story | `/Volumes/Learning/KevitChannel2DAnimation/elephants-bees` | `calf-short` |
| `cartoon` | ToonStudio films, the score engine (`toonstudio/film/music.py`), Blender village projects | `/Volumes/Learning/KevitChannel2DAnimation/cartoon` | `film-7-more-than-a-smile` |
| `newday-village-vehicles` | Village family films (Blender + Meshy) and the 3D asset library the newday films share | `.../KevitChannel2DAnimation/newday/village_vehicles` | `meshy-assets` |
| `newday-super-mamu` | Super Mamu film | `.../KevitChannel2DAnimation/newday/super_mamu` | `main` |
| `newday-kevit-1987` | Kevit 1987 Mein film | `.../KevitChannel2DAnimation/newday/kevit_1987` | `main` |
| `newday-indian-3d-asset-library` | Asset library tools and catalogue | `.../KevitChannel2DAnimation/newday/Indian_3D_Asset_Library` | `main` |
| `blender-demos` | Hindi Blender demos v1-v7 and live stage tools | `.../KevitChannel2DAnimation/blender-demos` | `main` |

The newday films read each other's assets by relative path (`../village_vehicles`, `../super_mamu`), so keep those folder names.

Exported videos (the finished shorts and films) are deliberately **not** backed up on GitHub: the sources rebuild them, and the
published ones are on the channel. No project needs a video as an input. (An upload of the exports was started on 2026-11-12 and
stopped on request; the release `finals-2026-11-12` on `elephants-bees` and `final-2026-11-12` on `newday-super-mamu` hold a partial
set. Do not rely on them.)

Required files over git's 100 MB limit are release assets:

| Release | File | Goes to |
|---|---|---|
| `claude-skills` / `machine-move-2026-11-12` | `VoiceStudio-0.5.7-macOS.zip` | `/Applications` (step 7) |
| `cartoon` / `large-files-2026-11-12` | `utkal_full_village_movie.blend` | the `cartoon` repository root |
| `newday-kevit-1987` / `assets-2026-11-12` | `jacaranda_tree.bin` | `kevit_1987/assets/polyhaven/models/jacaranda_tree/` |

Download, for example: `gh release download large-files-2026-11-12 -R Hemendra1990/cartoon`.

## Set up a new machine

Paths matter. The skills, the memory and several scripts name `/Volumes/Learning/KevitChannel2DAnimation/...` and `/Users/hemendra/...`.
The simplest way is to recreate the same paths: use the same macOS user name (`hemendra`), and in Disk Utility add an APFS volume
called `Learning` (it shares the disk's space, no partitioning) so that `/Volumes/Learning` exists. If you choose other paths, search
the skills for the old ones and change them, and see step 4 for the memory.

### 1. Tools

Versions on the old machine are in `_config/versions.txt`.

```bash
# Claude Code, then:
brew install ffmpeg git gh
# Node 24 through nvm, Python 3.13 from python.org, Blender 5.2 LTS, VoiceStudio 0.5.7
gh auth login
```

### 2. The projects

```bash
mkdir -p /Volumes/Learning/KevitChannel2DAnimation && cd /Volumes/Learning/KevitChannel2DAnimation
git clone -b film-7-more-than-a-smile https://github.com/Hemendra1990/cartoon.git
git clone -b calf-short https://github.com/Hemendra1990/elephants-bees.git
git clone https://github.com/Hemendra1990/blender-demos.git
mkdir -p newday && cd newday
git clone -b meshy-assets https://github.com/Hemendra1990/newday-village-vehicles.git village_vehicles
git clone https://github.com/Hemendra1990/newday-super-mamu.git super_mamu
git clone https://github.com/Hemendra1990/newday-kevit-1987.git kevit_1987
git clone https://github.com/Hemendra1990/newday-indian-3d-asset-library.git Indian_3D_Asset_Library
cd ..
cd elephants-bees && npm install
mkdir -p /Volumes/Learning/remotion-tmp          # render scratch space the scripts expect
```

To go on with one story, copy its folder back to where the skills look for it, for example
`cp -R elephants-bees/stories/mountain-man-film ~/mountain-man-film`. Renders, audio stems and masters are not in git; they are rebuilt
from these sources (or copied from the old disk).

### 3. Skills and agents

```bash
git clone https://github.com/Hemendra1990/claude-skills.git ~/.claude/skills
mkdir -p ~/.claude/agents && cp ~/.claude/skills/_agents/*.md ~/.claude/agents/
bash ~/.claude/skills/retention-story-short/scripts/setup.sh      # analysis venv at ~/.cache/retention-short-venv
```

If `~/.claude/skills` already exists, clone somewhere else and copy the skill folders into it instead.
The full package list of the old venv is `_config/requirements-retention-short-venv.txt`
(`~/.cache/retention-short-venv/bin/pip install -r ...` if `setup.sh` leaves something out). The word-timing venv
(`faster-whisper`) is listed in `_config/requirements-asr-venv.txt`; the skills expect it at `~/elephants-bees-short/asr-venv`.

Start a new Claude Code session; it reads `~/.claude/skills/<name>/SKILL.md` at start, so the skills appear without any further step.
Check with `/skills` or by asking "which skills do you have?".

### 4. Memory

Claude keeps memory per project folder, in a folder named after the project's path.

```bash
for k in ~/.claude/skills/_memory/*; do mkdir -p ~/.claude/projects/$(basename $k)/memory && cp $k/* ~/.claude/projects/$(basename $k)/memory/; done
```

This works as it stands only when the projects sit at the same paths as before. With a different path, copy the files into the folder
Claude creates for the new path (`~/.claude/projects/<path with slashes turned into dashes>/memory/`).

### 5. Skills from the claude.ai account

`film-director` and `cartoon-scene-builder` belong to the claude.ai account and arrive by themselves when Claude Code is signed in with
that account. `_claude_ai_skills/` is only a backup. If one is missing: copy its folder into `~/.claude/skills/`, or in claude.ai add it
under Settings, Capabilities, Skills as a zip of the folder (menu names written from memory; they may have moved).

### 6. Configuration

```bash
cp ~/.claude/skills/_config/CLAUDE.md ~/.claude/CLAUDE.md          # the global working rules
mkdir -p ~/.claude/hooks && cp ~/.claude/skills/_config/hooks/* ~/.claude/hooks/
```

`_config/settings.json` is the old settings file. Do not copy it blindly: its hooks name the old Node path
(`~/.nvm/versions/node/v20.11.0/bin/node`) and the graphify collectors under `/Volumes/Learning/claude-graphify`. Take from it what
you want (plugin list, hooks, status line) and fix the paths. Plugins to reinstall are listed in `_config/installed_plugins.json`
(marketplaces: `JuliusBrussee/caveman`, `typesafe-ai/skills`, `nextlevelbuilder/ui-ux-pro-max-skill`, `21st-dev/claude-code-plugin`, and
the official one).

API keys are in no repository. Re-enter them by hand: Meshy (`MESHY_API_KEY` for the Meshy MCP server), ElevenLabs, Gemini, BlenderKit
login inside Blender.

### 7. Voices

Every narrator and character voice is a VoiceStudio profile. The profiles are small and are all in `_voices/OmniVoice/`
(the list with ids is `_voices/profiles.md`).

1. Install VoiceStudio 0.5.7 (a zip of the app is attached to this repository's release `machine-move-2026-11-12`), start it once so
   it builds its runtime and downloads its models, then quit it.
2. `cp -R ~/.claude/skills/_voices/OmniVoice/ ~/Library/Application\ Support/OmniVoice/`
3. Start it again and check: `curl -s localhost:3900/profiles | head -c 300` must list the profiles, for example the Hindi narrator
   `6c838cac` and the English narrator `ca2b8a4d`.

### 8. Blender

Blender 5.2 with two add-ons: BlenderKit (log in), and "MCP for Blender" by ahujasid listening on `127.0.0.1:9876`. The scripts that
drive it are in the repositories (`elephants-bees/blender/`, `cartoon/projects/village_play/tools/`,
`retention-story-short/templates/blender_kit/`).

## Add or change a skill later

1. Make the folder `~/.claude/skills/<name>/` with a `SKILL.md` (front matter `name` and `description`, then the instructions).
   Claude Code loads it in the next session.
2. This repository's `.gitignore` is a whitelist: a new folder is invisible to git until you add two lines for it,
   `!<name>/` and `!<name>/**`. Three skills were missing from GitHub for this reason until 2026-11-12.
3. `cd ~/.claude/skills && git add -A && git commit -m "<what changed>" && git push`
4. After editing an agent: `cp ~/.claude/agents/film-*.md ~/.claude/skills/_agents/` and commit.
5. To refresh the backups before the next move: copy `~/.claude/projects/<project>/memory/` into `_memory/`, copy
   `~/Library/Application Support/OmniVoice/` (`omnivoice.db`, `voices/`, `prefs.json`) into `_voices/OmniVoice/`, and commit.

## Not on GitHub at all

- Exported videos: the masters, phone and share copies in the story folders (`~/*-short`, `~/*-film`, `~/funny-series`) and the
  film masters that `cartoon` ignores. Copy by disk if you want the files.
- API key files: `cartoon/gemini-key.textClipping`, `newday/meshy-key.textClipping`, and the keys inside `~/.claude.json`. Carry them by hand.
- Render intermediates (frames, stems, drafts): about 60 GB across the story folders and the repositories' ignored folders. All of
  it is rebuilt from the sources.
- Claude memory of projects other than the three video folders (`~/.claude/projects/*/memory`), and anything outside
  `/Volumes/Learning/KevitChannel2DAnimation` and the story folders in the home folder. These were not looked at.
