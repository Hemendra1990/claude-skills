#!/bin/zsh
# final_sweep.sh - pull every 100-frame group that still has missing frames, from every VM, into a temp folder; copy across
# only real frames (> 20 KB) so placeholders never overwrite rendered frames. Prints what is still missing.
source ${FARM_ENV:-./farm.env}
setopt NULL_GLOB
CB=~/.claude/skills/colab-blender/scripts/cb.py; T=$FILM/sweep_tmp
missing() { python3 - "$PUSH/frames" "$MAC_OUT" "$TOTAL" "$1" <<'PY'
import os, sys
a, b, total, mode = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; have = set()
for d in (a, b):
    for f in (os.listdir(d) if os.path.isdir(d) else []):
        if f.endswith(".jpg") and os.path.getsize(os.path.join(d, f)) > 20000: have.add(int(f[:5]))
miss = [f for f in range(total) if f not in have]
print(" ".join(sorted({"%03d" % (f // 100) for f in miss})) if mode == "groups" else "still missing %d %s" % (len(miss), miss[:30]))
PY
}
groups=$(missing groups); echo "groups with missing frames: $groups"
for g in ${=groups}; do
  for s in ${=SESSIONS}; do
    rm -rf $T/$s; mkdir -p $T/$s; CB_SESSION=$s timeout 600 python3 $CB pull $PUSH --to $T/$s --only "frames/${g}??.jpg" > /dev/null 2>&1
    for f in $T/$s/**/${g}??.jpg; do n=$PUSH/frames/${f:t}
      [ $(stat -f%z $f) -gt 20000 ] && [ $(stat -f%z $n 2>/dev/null || echo 0) -lt 20000 ] && cp $f $n; done
  done
done
missing list
