#!/bin/zsh
# colab_pull_frames.sh REMOTE_PARENT [SUBDIR] [LAST_FRAME]
#   Pull rendered JPEG frames from the Colab VM in batches by frame prefix (frames/00*.jpg, frames/01*.jpg, ...),
#   up to 4 tries a batch: single big pulls failed with 503s. A batch whose `colab exec` client hangs (seen: 13 min)
#   can be killed with `pkill -f "cb.py pull"`; this loop then retries it.
#   Lingaraj, 2026-11-15: the same loop, written inline, pulled 1252 frames (1.1 GB). This wrapper itself has not
#   been run yet.
#   e.g. colab_pull_frames.sh /Users/hemendra/my-short/colab_push frames 1252
CB=~/.claude/skills/colab-blender/scripts/cb.py
R=${1:?remote parent folder, as pushed}; S=${2:-frames}; LAST=${3:-1252}
top=$(( LAST / 100 ))
for g in $(seq -f "%02g" 0 $top); do
  for t in 1 2 3 4; do
    if python3 $CB pull "$R" --only "$S/${g}*.jpg" > /tmp/kit_pull_$g.log 2>&1; then echo "ok $g"; break
    else echo "retry $g ($t)"; tail -2 /tmp/kit_pull_$g.log; fi
  done
done
n=$(ls "$R/$S" 2>/dev/null | grep -c '\.jpg$'); echo "frames here: $n of $LAST"
python3 - "$R/$S" "$LAST" <<'PY'
import sys, os, glob, cv2
d, last = sys.argv[1], int(sys.argv[2])
have = {int(os.path.basename(f)[:4]) for f in glob.glob(os.path.join(d, "*.jpg")) if os.path.getsize(f) > 10000}
bad = [f for f in sorted(glob.glob(os.path.join(d, "*.jpg"))) if cv2.imread(f, cv2.IMREAD_REDUCED_GRAYSCALE_8) is None]
print("missing", [i for i in range(1, last + 1) if i not in have][:20], "unreadable", bad[:10])
PY
