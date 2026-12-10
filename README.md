# claude-skills

Private. Everything Claude needs to make the Kevit channel shorts and films: every skill, the film crew agents, backups of
the claude.ai skills, the project memory, the Claude configuration, the voice profiles, and the Blender add-ons and data the
pipeline reads. This README is the restore guide for a new machine.

**Keep this repository private.** `references/` folders hold study frames from other channels, `_voices/` holds reference
recordings of real voices, and `_memory/` holds working notes.

Last full backup: 2026-12-10 (every skill; `.gitignore` is now a blacklist). Earlier ones: 2026-11-15, 2026-11-12.

## Quick start on another machine

```bash
brew install gh git && gh auth login
```

```bash
git clone https://github.com/Hemendra1990/claude-skills.git ~/.claude/skills
```

```bash
bash ~/.claude/skills/install.sh --plugins
```

If `~/.claude/skills` already exists and is not empty, clone into another folder and run that folder's `install.sh`: it copies
the skills across and keeps a `.bak_<time>` of any file it replaces. `--plugins` also installs the marketplace plugins; leave it
out to skip them. The script does skills, agents, the `~/.agents` links, the large assets, and the global `CLAUDE.md` and project
memory where none exist. API keys, MCP servers, voices, Blender add-ons and the project repositories are the manual steps below.

## What is here

| Folder | What it is | Where it goes on a machine |
|---|---|---|
| `short/` | One-word start for any new short (2026-12-05): `/short` asks topic (or suggests 4 unused ones via `scripts/topic_ideas.py` from the 4000-question sheet and state-fight research), then the kind of short, then hands off to the right shorts skill with the model pipeline filled in | `~/.claude/skills/` |
| `cartoon-3d-short/` | Render pipeline for vertical shorts (three.js + Remotion, VoiceStudio narration, synth audio) | `~/.claude/skills/` |
| `cartoon-3d-short-v2/` | Vertical short that first asks the video type: Hybrid, single-style (5-style character picker; Style 1 = Pixar / vinyl-chibi 3D stickman in three.js) or Universe 3D world (Sonnet Ice video style, Blender: `references/universe-3d-genre.md`), with a 540p motion gate. `references/proven-recipe-moscow.md` = copy-paste prompt + lessons from the Moscow church-pool short (2026-12-01, katoon 24/24, motion PASS) | `~/.claude/skills/` |
| `retention-story-short/` | High-retention shorts: script linter, voice check, scorer, cast gate, lit world kit, crisp look, blind panel, Blender kit | `~/.claude/skills/` |
| `ceaser-shorts-video/` | Caesar's 2.5D stickman article (2026-11-27): 11-step pipeline, 8-rule pre-render gate, measured targets, conflict table vs our user rules; layered on `retention-story-short`; the article's free kit was not downloaded | `~/.claude/skills/` |
| `zelva-shorts-3d/` | True-hero-story shorts in the inked flat-colour format (2026-11-27): frame-by-frame study of five reference shorts (which are AI-generated film), script formula, camera grammar, look bible, Blender toon + ink look kit, three checkers (script, beat plan, finished video); built on `zackd-3d-shorts`; cast style unsolved, no full short made yet | `~/.claude/skills/` |
| `stylised-3d-film/` | Stylised (Pixar-like) 3D animated short entirely in Blender (2026-12-01, Gangasagar): storyboard + grey-box animatic gates, stylised MPFB cast (big heads/eyes, soft skin, shell hair, Indian costume kit), world kit (water, mud, sand, painted sky, metaball clouds), parallel prop + shot builders on a shared shot library with CMU mocap, 540p draft, Colab G4 final (~0.6 s/frame); `scripts/new_film.sh SLUG` bootstraps a project | `~/.claude/skills/` |
| `cartoon-3d-long/` | 5-10 minute narrator-led 16:9 videos in the shorts' look | `~/.claude/skills/` |
| `cartoon-3d-film/` | Supplied screenplay to a long dialogue film (character voices, lip-sync, chunked render) | `~/.claude/skills/` |
| `film-studio/` | Long films through 11 stages with maker and reviewer agents; `scripts/audio_library.py` indexes our own sounds | `~/.claude/skills/` |
| `retention-long-video/` | Retention study, plan checker and scorer for 5-15 minute videos | `~/.claude/skills/` |
| `village-world-3d/` | Blender Python village: trees, vehicles, the cast as jointed 3D figures | `~/.claude/skills/` |
| `zackd-3d-shorts/` | Blender workflow for Zack D style realistic 3D shorts: script library, world kit, crowd and storm kits, finish tools, Lingaraj and Dharmapada worked examples | `~/.claude/skills/` |
| `_katoon_original/` | Katoon Original layer (2026-11-24): identity values, Mor peacock mascot brief, Baloo 2 font (OFL), rangoli wipe, mute test, our own scorer bands; `cartoon-3d-short` and `zackd-3d-shorts` ask Original vs Old at step 0 | `~/.claude/skills/` |
| `colab-blender/` | Runs our Blender work on a Google Colab GPU VM through the `colab` CLI (`scripts/cb.py`) | `~/.claude/skills/` |
| `mem-audit/`, `graphify/` | RAM audit; knowledge-graph skill used by the global rules | `~/.claude/skills/` |
| `reverse-engineer-anything/` | Comes with the REA plugin; kept here as a copy | `~/.claude/skills/` (or reinstall the plugin) |
| other folders | Also here since 2026-12-10: `history-doc-3d`, `history-doc-long`, `anime-3d-film`, `inkcel-3d-short`, `stickman-long`, `directing-stickman-videos` (MIT, `kaomei/stickman-video-director`), `katoon-video-playbook`, `odia-yt-research`, `tripo-studio-mcp`, the `threejs-*` set, and the Blender asset, style, world and game-genre skills (with `references/`) | `~/.claude/skills/` |
| `synced/` | The claude.ai account's skills as Claude Code synced them (docx, pdf, film-director, cartoon-scene-builder and others) | arrives by itself when signed in; this is a copy |
| `_claude_ai_skills/` | Our own claude.ai skills as plain folders: `film-director`, `cartoon-scene-builder`, `mom-generator`, `whatsapp-flow-json`, `cartoon-audio-short`, `youtube-format-reverse-engineer` | see step 5 |
| `_agent_skills/` | Real copies of the skills installed in `~/.agents/skills` (`archify`, `design-taste-frontend`, `find-skills`, `papercraft`) and their `.skill-lock.json` | `~/.agents/` (step 3) |
| `_project_skills/` | `cute-3d-modeling`, a project skill from `/Volumes/Learning/GeminiBlenderAsset/.agents/skills/` | that folder |
| `_agents/` | The 24 `film-*` agents that `film-studio` uses, the 7 `doc-*` agents of `history-doc-long`, and `video-writer` (Fable) + `video-judge` (Opus) for single-director skills. Each carries `model:` and `effort:` (model pipeline, 2026-12-05) | `~/.claude/agents/` |
| `_config/project/KevitChannel2DAnimation-CLAUDE.md` | Model pipeline rules (who runs on Fable / Opus / Sonnet, budget guard, token hygiene) | `/Volumes/Learning/KevitChannel2DAnimation/CLAUDE.md` |
| `_config/agents_installed/` | The same agents exactly as installed (they still carry a fixed `tools:` line that `_agents/` dropped on 9 November; use these if an agent misbehaves) | `~/.claude/agents/` |
| `_memory/` | Claude's project memory for the three video project folders, one folder per project | `~/.claude/projects/<same name>/memory/` |
| `_config/` | Global `CLAUDE.md`, `settings.json`, `settings.local.json`, hooks, plugin and marketplace lists, MCP servers with keys removed (`mcp_servers.redacted.json`), the analysis venv's package list, colab-cli settings, tool versions | `~/.claude/` (step 6) |
| `_voices/` | VoiceStudio voice profiles: database, reference recordings, preferences, the list in `profiles.md` (62 profiles on 2026-11-15) | `~/Library/Application Support/OmniVoice/` |

### Repositories

All private, account `Hemendra1990`.

| Repository | What it holds | Local folder | Branch |
|---|---|---|---|
| `claude-skills` | this one | `~/.claude/skills` | `main` |
| `elephants-bees` | Remotion + three.js project with every short and film (`src/videos/<slug>`, `public/<slug>` with the GLBs, render scripts); `stories/` mirrors each story folder's sources | `/Volumes/Learning/KevitChannel2DAnimation/elephants-bees` | `calf-short` (GitHub's default branch is `main`; use `calf-short`) |
| `cartoon` | ToonStudio films, the score engine (`toonstudio/film/music.py`), Blender village projects, the sound library that `audio_library.py` indexes (`projects/*/audio`), the silent Donut Panic film | `/Volumes/Learning/KevitChannel2DAnimation/cartoon` | `film-7-more-than-a-smile` |
| `blender-demos` | Hindi Blender demos v1-v7 and live stage tools | `/Volumes/Learning/KevitChannel2DAnimation/blender-demos` | `main` |
| `newday-village-vehicles` | Village family films (Blender + Meshy) and the 3D asset library the newday films share | `/Volumes/Learning/KevitChannel2DAnimation/newday/village_vehicles` | `meshy-assets` |
| `newday-super-mamu` | Super Mamu film | `/Volumes/Learning/KevitChannel2DAnimation/newday/super_mamu` | `main` |
| `newday-kevit-1987` | Kevit 1987 Mein film (with the end-credits song) | `/Volumes/Learning/KevitChannel2DAnimation/newday/kevit_1987` | `main` |
| `newday-google-babu` | Google Babu, the Kevit 1987 spin-off; its `assets` is a symlink to `../kevit_1987/assets` | `/Volumes/Learning/KevitChannel2DAnimation/newday/google_babu` | `main` |
| `newday-indian-3d-asset-library` | Asset library tools and catalogue | `/Volumes/Learning/KevitChannel2DAnimation/newday/Indian_3D_Asset_Library` | `main` |

The newday films read each other's assets by relative path (`../village_vehicles`, `../super_mamu`, `../kevit_1987`), so keep those
folder names.

Exported videos (the finished shorts and films, drafts, chunks, `_2K`/`_phone`/`_share` copies, QA renders) are deliberately **not** on
GitHub: the sources rebuild them, and the published ones are on the channel. No project needs a video as an input.

### Release assets (files too big for git, or bundles)

| Release | Files | Unpack to |
|---|---|---|
| `claude-skills` / `machine-move-2026-11-12` | `VoiceStudio-0.5.7-macOS.zip` | `/Applications` (step 7) |
| `claude-skills` / `skills-assets-2026-12-10` | `directing-stickman-assets.zip`: the 548 MB `assets/` folder of `directing-stickman-videos` | `~/.claude/skills/directing-stickman-videos/` (`install.sh` does it) |
| `claude-skills` / `pipeline-assets-2026-11-15` | `blender-5.2-user-addons-mpfb.zip`: Blender 5.2 user folder (preferences, the MCP add-on, BlenderKit and MPFB extensions, the MPFB CC0 human assets the realistic shorts read); `remotion-tmp_cmu-mocap-and-sky.zip`: CMU mocap BVH clips and the sky HDRI the Piplantri scripts read | `~/Library/Application Support/Blender/` and `/Volumes/Learning/remotion-tmp/` (step 8) |
| `elephants-bees` / `assets-2026-12-10` | binary files added 2026-11-15 to 12-10 (models, textures, audio, baked frames, newer story `.blend` sets), about 6 GB | the repository root (`scripts/fetch_assets.sh` does it) |
| `elephants-bees` / `blender-sources-2026-11-15` | `dharmapada-short_blender-sources.zip` (scene, set, cast, crowd, Poly Haven files, the paid Meshy Konark GLB), `lingaraj-short_blender-sources.zip`, `piplantri-short_blender-sources.zip` | the home folder (`cd ~ && unzip ...`; Lingaraj's scene also reads Piplantri's textures) |
| `cartoon` / `large-files-2026-11-12` | `utkal_full_village_movie.blend` | the `cartoon` repository root |
| `newday-kevit-1987` / `assets-2026-11-12` | `jacaranda_tree.bin` | `kevit_1987/assets/polyhaven/models/jacaranda_tree/` |

Download, for example: `gh release download pipeline-assets-2026-11-15 -R Hemendra1990/claude-skills -D ~/Downloads`.

## Set up a new machine

Paths matter. The skills, the memory and many scripts name `/Volumes/Learning/KevitChannel2DAnimation/...`, `/Volumes/Learning/remotion-tmp`
and `/Users/hemendra/...`. The simplest way is to recreate the same paths: use the same macOS user name (`hemendra`), and in Disk Utility
add an APFS volume called `Learning` (it shares the disk's space, no partitioning) so that `/Volumes/Learning` exists. If you choose
other paths, search the skills for the old ones and change them, and see step 4 for the memory.

### 1. Tools

Versions on the old machine are in `_config/versions.txt` (macOS 27.0, Python 3.13.5, Node 24.19, ffmpeg 8.1.2, Blender 5.2.2 LTS,
VoiceStudio 0.5.7, Remotion 4.0.527, google-colab-cli 0.8.0).

```bash
# Claude Code, then:
brew install ffmpeg git gh uv
# Node 24 through nvm, Python 3.13 from python.org, Blender 5.2 LTS, VoiceStudio 0.5.7 (step 7)
gh auth login
uv tool install google-colab-cli      # the colab-blender skill; sign in by running `colab sessions` in your own Terminal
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
git clone https://github.com/Hemendra1990/newday-google-babu.git google_babu
git clone https://github.com/Hemendra1990/newday-indian-3d-asset-library.git Indian_3D_Asset_Library
cd ..
cp elephants-bees/stories/_topic-bank/Katoon_4000_Why_Questions.xlsx .   # the Why-question bank
cd elephants-bees && npm install && bash scripts/fetch_assets.sh && cd ..   # assets come from a release, about 6 GB
mkdir -p /Volumes/Learning/remotion-tmp          # render scratch space the scripts expect
# remotion-pub is only symlinks into elephants-bees/public (scripts/night-bundle.mjs bundles from it):
mkdir -p /Volumes/Learning/remotion-pub && for f in "$PWD"/elephants-bees/public/*; do ln -sfn "$f" /Volumes/Learning/remotion-pub/; done
```

Story folders: the skills work in `~/<slug>-short` (and `~/<name>-film`). Each one's sources are mirrored in
`elephants-bees/stories/<name>/` (script, shots, YouTube text, gen_timeline, audio and voice scripts, cast and Meshy design sheets,
research text and images, feedback images, finished voice and line takes). To go on with one: `cp -R elephants-bees/stories/<name> ~/<name>`.
Mixes, stems, renders and masters are not in git; they are rebuilt from these sources. `viking-sword-short` (the only story folder
inside KevitChannel2DAnimation) is mirrored there too. `india-two-wheelers-short` lived in `/Volumes/Learning/GeminiBlenderAsset/`.

### 3. Skills and agents

```bash
git clone https://github.com/Hemendra1990/claude-skills.git ~/.claude/skills
bash ~/.claude/skills/install.sh --plugins
bash ~/.claude/skills/retention-story-short/scripts/setup.sh      # analysis venv at ~/.cache/retention-short-venv
~/.cache/retention-short-venv/bin/pip install -r ~/.claude/skills/_config/requirements-retention-short-venv.txt
mkdir -p /Volumes/Learning/GeminiBlenderAsset/.agents/skills && cp -R ~/.claude/skills/_project_skills/cute-3d-modeling /Volumes/Learning/GeminiBlenderAsset/.agents/skills/
```

The venv list includes `faster-whisper` (word timings for the captions); the old separate `~/elephants-bees-short/asr-venv` no
longer exists, and `_config/requirements-asr-venv.txt` is kept only for reference.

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

`film-director`, `cartoon-scene-builder`, `mom-generator` and `whatsapp-flow-json` belong to the claude.ai account and arrive by
themselves (into `synced/`) when Claude Code is signed in with that account. `_claude_ai_skills/` is a backup. If one is missing: copy its
folder into `~/.claude/skills/`, or in claude.ai add it under Settings, Capabilities, Skills as a zip of the folder (menu names written
from memory; they may have moved).

### 6. Configuration

```bash
cp ~/.claude/skills/_config/CLAUDE.md ~/.claude/CLAUDE.md          # the global working rules
mkdir -p ~/.claude/hooks && cp ~/.claude/skills/_config/hooks/* ~/.claude/hooks/
cp ~/.claude/skills/_config/statusline-command.sh ~/.claude/
```

`_config/settings.json` is the old settings file. Do not copy it blindly: its hooks name the old Node path
(`~/.nvm/versions/node/v20.11.0/bin/node`) and the graphify collectors under `/Volumes/Learning/claude-graphify` (not backed up here).
Take from it what you want (plugin list, hooks, status line) and fix the paths. Plugins to reinstall are in
`_config/installed_plugins.json` and their marketplaces in `_config/known_marketplaces.json` (`JuliusBrussee/caveman`,
`typesafe-ai/skills`, `nextlevelbuilder/ui-ux-pro-max-skill`, `21st-dev/claude-code-plugin`, and the official one).

MCP servers: `_config/mcp_servers.redacted.json` has the `rea` and `meshy` servers (user scope) and the `elevenlabs` one (cartoon
project scope). Add them back with `claude mcp add` or by pasting them into `~/.claude.json`, with your own keys.

API keys are in no repository. Re-enter them by hand: Meshy (`MESHY_API_KEY` for the Meshy MCP server; the old
`newday/meshy-key.textClipping`), ElevenLabs, Gemini (the old `cartoon/gemini-key.textClipping`), BlenderKit login inside Blender, Colab
sign-in.

### 7. Voices

Every narrator and character voice is a VoiceStudio profile. The profiles are small and are all in `_voices/OmniVoice/`
(the list with ids is `_voices/profiles.md`).

1. Install VoiceStudio 0.5.7 (a zip of the app is attached to the release `machine-move-2026-11-12`), start it once so
   it builds its runtime and downloads its models, then quit it.
2. `cp -R ~/.claude/skills/_voices/OmniVoice/ ~/Library/Application\ Support/OmniVoice/`
3. Start it again and check: `curl -s localhost:3900/profiles | head -c 300` must list the profiles, for example the Hindi narrator
   `6c838cac` and the English narrator `ca2b8a4d`.

`omnivoice.db` is a consistent SQLite snapshot (`sqlite3 ... ".backup ..."`, taken while VoiceStudio was running); there is no `-wal`
file to copy with it.

### 8. Blender

```bash
gh release download pipeline-assets-2026-11-15 -R Hemendra1990/claude-skills -D /tmp/pa
mkdir -p ~/Library/Application\ Support/Blender && unzip -q /tmp/pa/blender-5.2-user-addons-mpfb.zip -d ~/Library/Application\ Support/Blender/
unzip -q /tmp/pa/remotion-tmp_cmu-mocap-and-sky.zip -d /Volumes/Learning/remotion-tmp/
gh release download blender-sources-2026-11-15 -R Hemendra1990/elephants-bees -D /tmp/bs && cd ~ && for z in /tmp/bs/*.zip; do unzip -q -o "$z"; done
```

That brings back the add-ons (BlenderKit, MPFB 2.0, "MCP for Blender" listening on `127.0.0.1:9876`), the preferences and the MPFB
human assets. Log in to BlenderKit inside Blender. The BlenderKit download cache (`~/blenderkit_data`) and the Poly Haven files are not
backed up apart from the copies in the story bundles: they download again (`polyhaven_get.py`, BlenderKit with the account). The
scripts that drive Blender are in the repositories (`elephants-bees/blender/`, `cartoon/projects/village_play/tools/`,
`retention-story-short/templates/blender_kit/`, `zackd-3d-shorts/scripts/`, each story's `blender/` folder in `stories/`).

## Add or change a skill later

1. Make the folder `~/.claude/skills/<name>/` with a `SKILL.md` (front matter `name` and `description`, then the instructions).
   Claude Code loads it in the next session.
2. Nothing else to register: `.gitignore` lists only what to leave out, so a new folder is picked up by `git add -A`.
   A new symlinked skill needs its real copy in `_agent_skills/skills/`; a folder over about 100 MB belongs in a release.
3. `cd ~/.claude/skills && git add -A && git commit -m "<what changed>" && git push`
4. After editing an agent: `cp ~/.claude/agents/film-*.md ~/.claude/skills/_agents/` and commit.
5. To refresh the backups before the next move: `rsync -a ~/.claude/projects/<project>/memory/ _memory/<project>/` (flat, no `memory/`
   subfolder); `sqlite3 ~/Library/Application\ Support/OmniVoice/omnivoice.db ".backup '_voices/OmniVoice/omnivoice.db'"` and
   `rsync -a ~/Library/Application\ Support/OmniVoice/voices/ _voices/OmniVoice/voices/`; then commit.
6. After a new short or film: `python3 elephants-bees/scripts/mirror_story.py ~/<story-folder>` (applies the copy rule; a Meshy GLB
   over 95 MB is listed for a release instead), commit and push elephants-bees.

## Not on GitHub at all

- Exported videos and QA renders (see above). Copy them by disk if you want the files.
- API key files and keys: `cartoon/gemini-key.textClipping`, `newday/meshy-key.textClipping`, the keys inside `~/.claude.json`. Carry them by hand.
- Render intermediates (frames, stems, mixes, Colab push folders, packed Colab copies of scenes, test and debug `.blend` files): tens of
  GB across the story folders, `/Volumes/Learning/remotion-tmp` and the repositories' ignored folders. All of it is rebuilt from the sources.
- Saved web pages in the story `research/` folders (they carry the sites' own embed keys); the research text extracts are mirrored.
- Claude memory of projects other than the three video folders, and anything outside `/Volumes/Learning/KevitChannel2DAnimation`, the
  story folders and the paths named above. Known video work outside them that is NOT backed up: `/Volumes/Learning/CarbonCartoons`
  (a separate three.js studio, no git) and `/Volumes/Learning/GeminiBlenderAsset/demo`.
