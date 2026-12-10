#!/bin/bash
# Render worlds, several Blender processes at a time.
# usage: render.sh EPDIR OUTNAME PCT SAMPLES [world ...]     (no worlds = all in the timeline)
# Frames: <videos>/frames/OUTNAME/<world>/f#####.png   logs: <videos>/frames/OUTNAME/logs/
# env: JOBS=2  EXTRA="--skip-existing" (resume) or "--step 2"
set -u
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -ge 4 ] || { sed -n 2,5p "$0"; exit 2; }
OUT="$VIDEOS/frames/$2"; PCT=$3; SAM=$4; shift 4
[ $# -gt 0 ] || set -- $(all_worlds)
mkdir -p "$OUT/logs"
one() {
  "$BLENDER" -b --factory-startup -P "$EP/render.py" -- "$1" "$OUT" --pct "$PCT" --samples "$SAM" ${EXTRA:-} > "$OUT/logs/$1.log" 2>&1
  if grep -q "^DONE $1 " "$OUT/logs/$1.log"; then
    echo "ok   $(grep "^DONE $1 " "$OUT/logs/$1.log")"
  else
    echo "FAIL $1  see $OUT/logs/$1.log"; return 1
  fi
}
export -f one; export BLENDER EP OUT PCT SAM; export EXTRA=${EXTRA:-}
KEEPAWAKE=$(command -v caffeinate >/dev/null && echo "caffeinate -i")
printf '%s\n' "$@" | $KEEPAWAKE xargs -P "${JOBS:-2}" -I{} bash -c 'one {}'
rc=$?
echo "frames in $OUT"
exit $rc
