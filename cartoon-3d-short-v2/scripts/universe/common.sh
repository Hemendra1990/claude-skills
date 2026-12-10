# Sourced by the other universe scripts. $1 = episode folder -> sets EP, ROOT, VIDEOS, SLUG, SKILL, BLENDER, PY.
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
PY=${PY:-$HOME/.cache/retention-short-venv/bin/python}
SKILL=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
[ -f "${1:-}/episode.json" ] && [ -f "${1:-}/timeline.py" ] || { echo "not an episode folder: '${1:-}'"; exit 2; }
EP=$(cd "$1" && pwd)
ROOT=$(cd "$EP/../.." && pwd)
jget() { "$PY" -c 'import json,sys;print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$EP/episode.json" "$1"; }
VIDEOS=$(jget videos)
SLUG=$(jget slug)
[ -n "$VIDEOS" ] && [ -n "$SLUG" ] || { echo "episode.json has no videos or slug"; exit 2; }
all_worlds() { "$PY" -c 'import sys;sys.path.insert(0,sys.argv[1]);import timeline as t;print(" ".join(dict.fromkeys(s[1] for s in t.SHOTS)))' "$EP"; }
