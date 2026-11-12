# claude-skills

Private. Our own Claude Code skills for the Kevit channel shorts and films, plus the 24 `film-*` agents that `film-studio` uses.

| Skill | What it does |
|---|---|
| `retention-story-short` | High-retention vertical story shorts: script linter, voice check, scorer, cast gate, art direction |
| `cartoon-3d-short` | The render pipeline under it (three.js + Remotion, VoiceStudio narration, synth audio) |
| `film-studio` | Long films through 11 stages with maker + reviewer agents (`_agents/`) |
| `village-world-3d` | Blender Python village: leafy trees, six driven vehicles, the channel cast as jointed 3D figures |
| `retention-long-video` | Retention study, plan checker and scorer for 5-15 min videos |
| `mem-audit` | RAM audit for this Mac |
| `graphify` | Knowledge-graph skill used by the global CLAUDE.md rules |

`references/` folders contain private study frames from reference channels. Do not make this repository public.

## Install on another machine
```bash
git clone https://github.com/Hemendra1990/claude-skills.git ~/.claude/skills
mkdir -p ~/.claude/agents && cp ~/.claude/skills/_agents/*.md ~/.claude/agents/
bash ~/.claude/skills/retention-story-short/scripts/setup.sh   # analysis venv for the linter/scorer
```
Machine-specific paths inside the skills (VoiceStudio on localhost:3900, the Remotion project under /Volumes/Learning/...,
`~/elephants-bees-short/asr-venv`) must exist or be adjusted on the new machine.

Keep `_agents/` in sync after editing an agent: `cp ~/.claude/agents/film-*.md ~/.claude/skills/_agents/`.
