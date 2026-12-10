#!/bin/bash
# Stills at chosen film times plus a contact sheet.
# usage: stills.sh EPDIR "world t,t,t" ["world2 t,t"] ...      env: PCT=50 SAMPLES=16
# Stills: <videos>/frames/wip/<world>/   sheet: <videos>/drafts/stills_<world>.jpg
# Prints build and per-frame seconds. Time a final-quality frame with: PCT=100 SAMPLES=48 stills.sh EPDIR "world 1.0"
set -u
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -ge 2 ] || { sed -n 2,5p "$0"; exit 2; }
shift
rc=0
for spec in "$@"; do
  w=${spec%% *}; times=${spec#* }
  log=$("$BLENDER" -b --factory-startup -P "$EP/render.py" -- "$w" "$VIDEOS/frames/wip" --pct "${PCT:-50}" --samples "${SAMPLES:-16}" --times "$times" 2>&1)
  if ! grep -q "^DONE $w " <<< "$log"; then
    echo "FAIL $w"; grep -E "Error|Traceback|File \"" <<< "$log" | tail -15; rc=1; continue
  fi
  grep -E "^(BUILD|FRAME) " <<< "$log"
  files=()
  for t in ${times//,/ }; do
    files+=("$VIDEOS/frames/wip/$w/$("$PY" -c 'import sys;print("f%05d.png"%int(round(float(sys.argv[1])*30)))' "$t")")
  done
  "$PY" "$ROOT/sheets/contact.py" "$VIDEOS/drafts/stills_$w.jpg" "${files[@]}" --cols 5 --w 270
done
exit $rc
