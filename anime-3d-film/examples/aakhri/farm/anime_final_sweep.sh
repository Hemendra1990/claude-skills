#!/bin/zsh
# final_sweep.sh - pull every 100-frame group that still has missing frames, from both VMs, into a temp folder;
# copy across only real frames (> 20 KB) so placeholders never overwrite rendered frames.
setopt NULL_GLOB
CB=~/.claude/skills/colab-blender/scripts/cb.py; P=/Users/hemendra/aakhri-train-film; TOTAL=16475; T=$P/sweep_tmp_anime
groups=$(python3 - <<PY
import os
P = "$P"; have = set()
for d in (P + "/colab_anime/frames", P + "/frames_mac_anime"):
    for f in os.listdir(d):
        if f.endswith(".jpg") and os.path.getsize(os.path.join(d, f)) > 20000: have.add(int(f[:5]))
print(" ".join(sorted({"%03d" % (f // 100) for f in range($TOTAL) if f not in have})))
PY
)
echo "groups with missing frames: $groups"
for g in ${=groups}; do
  for s in aakhri1 aakhri2; do
    mkdir -p $T/$s; CB_SESSION=$s timeout 600 python3 $CB pull $P/colab_anime --to $T/$s --only "frames/${g}??.jpg" > /dev/null 2>&1
    for f in $T/$s/frames/${g}??.jpg; do [ $(stat -f%z $f) -gt 20000 ] && [ ! -s $P/colab_anime/frames/$(basename $f) -o $(stat -f%z $P/colab_anime/frames/$(basename $f) 2>/dev/null || echo 0) -lt 20000 ] && cp $f $P/colab_anime/frames/; done
  done
done
python3 - <<PY
import os
P = "$P"; have = set()
for d in (P + "/colab_anime/frames", P + "/frames_mac_anime"):
    for f in os.listdir(d):
        if f.endswith(".jpg") and os.path.getsize(os.path.join(d, f)) > 20000: have.add(int(f[:5]))
miss = [f for f in range($TOTAL) if f not in have]
print("still missing", len(miss), miss[:30])
PY
