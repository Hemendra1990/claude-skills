#!/bin/zsh
# assemble.sh - gather every frame (VM pulls + Mac) into $FINAL as symlinks to the first real copy (> 20 KB), check a
# sample decodes, exit 3 listing what is missing. Then run finish.py on $FINAL.
source ${FARM_ENV:-./farm.env}
rm -rf "${FINAL:?}"; mkdir -p $FINAL; missing=()
for f in $(seq 0 $((TOTAL - 1))); do
  n=$(printf "%05d.jpg" $f); src=""
  for d in $PUSH/frames $MAC_OUT; do
    if [ -s $d/$n ] && [ $(stat -f%z $d/$n) -gt 20000 ]; then src=$d/$n; break; fi
  done
  if [ -n "$src" ]; then ln -s $src $FINAL/$n; else missing+=$f; fi
done
echo "missing ${#missing} frames: ${missing[1,20]}"
[ ${#missing} -gt 0 ] && exit 3
~/.cache/depth-venv/bin/python -I - "$FINAL" <<'PY'
import cv2, glob, sys
bad = [f for f in sorted(glob.glob(sys.argv[1] + "/*.jpg"))[::25] if cv2.imread(f, cv2.IMREAD_REDUCED_GRAYSCALE_8) is None]
print("unreadable sampled:", bad[:10])
PY
