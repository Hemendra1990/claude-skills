#!/usr/bin/env bash
# Set up these skills on a machine. Clone the repo anywhere (ideally ~/.claude/skills), then:
#   bash install.sh              skills, agents, ~/.agents skills, large assets, global rules and memory if absent
#   bash install.sh --plugins    the same, and add the plugin marketplaces and plugins with the `claude` CLI
# Safe to re-run. A file that differs is copied to <file>.bak_<time> before it is replaced.
# CLAUDE_HOME and AGENTS_HOME override ~/.claude and ~/.agents (used to test the script).
set -euo pipefail

REPO="Hemendra1990/claude-skills"
ASSET_RELEASE="skills-assets-2026-12-10"
ASSET_FILE="directing-stickman-assets.zip"

CLAUDE="${CLAUDE_HOME:-$HOME/.claude}"
AGENTS="${AGENTS_HOME:-$HOME/.agents}"
DEST="$CLAUDE/skills"
SRC="$(cd "$(dirname "$0")" && pwd -P)"
STAMP="$(date +%Y%m%d%H%M%S)"

mkdir -p "$DEST" "$CLAUDE/agents" "$AGENTS/skills"
DEST="$(cd "$DEST" && pwd -P)"

# 1. Put the repo at ~/.claude/skills, if it was cloned somewhere else.
if [ "$SRC" != "$DEST" ]; then
  if [ -d "$DEST/.git" ]; then
    echo "$DEST is already a git clone. Run 'git pull' there, then its install.sh." >&2
    exit 1
  fi
  rsync -a --backup --suffix=".bak_$STAMP" "$SRC/" "$DEST/"
  echo "skills copied to $DEST"
fi

# 2. Agents used by film-studio, history-doc-long and the writer/judge pipeline.
for f in "$DEST"/_agents/*.md; do
  t="$CLAUDE/agents/$(basename "$f")"
  if [ -f "$t" ] && ! cmp -s "$f" "$t"; then cp "$t" "$t.bak_$STAMP"; fi
  cp "$f" "$t"
done
echo "agents installed: $(ls "$DEST"/_agents/*.md | wc -l | tr -d ' ')"

# 3. Skills that live in ~/.agents/skills and are linked into ~/.claude/skills.
for d in "$DEST"/_agent_skills/skills/*/; do
  n="$(basename "$d")"
  [ -e "$AGENTS/skills/$n" ] || cp -R "${d%/}" "$AGENTS/skills/$n"
  # archify is a real folder in the repo, so it needs no link.
  [ -e "$DEST/$n" ] || [ -L "$DEST/$n" ] || ln -s "$AGENTS/skills/$n" "$DEST/$n"
done
[ -e "$AGENTS/.skill-lock.json" ] || cp "$DEST/_agent_skills/.skill-lock.json" "$AGENTS/"

# 4. Large assets from the release.
if [ ! -d "$DEST/directing-stickman-videos/assets" ]; then
  if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
    tmp="$(mktemp -d)"
    gh release download "$ASSET_RELEASE" -R "$REPO" -p "$ASSET_FILE" -D "$tmp"
    unzip -q "$tmp/$ASSET_FILE" -d "$DEST/directing-stickman-videos"
    rm -rf "$tmp"
    echo "directing-stickman-videos assets installed"
  else
    echo "WARNING: install gh, run 'gh auth login', then re-run to get the directing-stickman-videos assets." >&2
  fi
fi

# 5. Global rules and project memory, only where nothing exists yet.
[ -e "$CLAUDE/CLAUDE.md" ] || cp "$DEST/_config/CLAUDE.md" "$CLAUDE/CLAUDE.md"
for k in "$DEST"/_memory/*/; do
  m="$CLAUDE/projects/$(basename "$k")/memory"
  mkdir -p "$m"
  for f in "$k"*; do
    [ -e "$m/$(basename "$f")" ] || cp -R "$f" "$m/"
  done
done

# 6. Plugins (opt-in: this downloads third-party code).
if [ "${1:-}" = "--plugins" ]; then
  for r in anthropics/claude-plugins-official JuliusBrussee/caveman typesafe-ai/skills \
           nextlevelbuilder/ui-ux-pro-max-skill 21st-dev/claude-code-plugin; do
    claude plugin marketplace add "$r" || echo "could not add marketplace $r" >&2
  done
  for p in frontend-design@claude-plugins-official code-review@claude-plugins-official \
           playwright@claude-plugins-official mattpocock-skills@claude-plugins-official \
           caveman@caveman typesafe@typesafe-ai ui-ux-pro-max@ui-ux-pro-max-skill 21st@21st; do
    claude plugin install "$p" || echo "could not install $p" >&2
  done
fi

cat <<EOF

Done. Start a new Claude Code session and type /skills.
Still by hand (see README.md): API keys and MCP servers, VoiceStudio voices (_voices/), Blender add-ons,
the project repos, and: bash "$DEST/retention-story-short/scripts/setup.sh"
EOF
