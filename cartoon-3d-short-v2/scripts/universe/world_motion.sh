#!/bin/bash
# Early motion check for ONE world: a small full-length pass of its frames, then the channel's motion gate.
# usage: world_motion.sh EPDIR WORLD        env: PCT=25 SAMPLES=8
# The seconds listed are counted along that world's own frames, not film time.
# Each run writes a new folder under <videos>/frames/motion/, so older frames never mix in. Nothing is deleted.
set -eu
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
w=${2:?usage: world_motion.sh EPDIR WORLD}
OUT="$VIDEOS/frames/motion/${w}_$(date +%m%d-%H%M%S)"
mkdir -p "$OUT"
"$BLENDER" -b --factory-startup -P "$EP/render.py" -- "$w" "$OUT" --pct "${PCT:-25}" --samples "${SAMPLES:-8}" > "$OUT/$w.log" 2>&1 || true
grep -q "^DONE $w " "$OUT/$w.log" || { echo "FAIL render, see $OUT/$w.log"; exit 1; }
ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$OUT/$w/f*.png" -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -pix_fmt yuv420p -crf 18 "$OUT/$w.mp4"
"$PY" "$HOME/.claude/skills/retention-story-short/scripts/motion_check.py" "$OUT/$w.mp4"
echo "clip: $OUT/$w.mp4"
