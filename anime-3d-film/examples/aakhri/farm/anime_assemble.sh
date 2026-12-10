#!/bin/zsh
# assemble.sh - gather every frame (Colab pulls + Mac) into final_frames_anime/ as symlinks, verify, then finish.py -> mp4
setopt NULL_GLOB
P=/Users/hemendra/aakhri-train-film; OUT=$P/final_frames_anime; TOTAL=16475
rm -rf "${OUT:?}"; mkdir -p $OUT; missing=()
for f in $(seq 0 $((TOTAL - 1))); do
  n=$(printf "%05d.jpg" $f); src=""
  for d in $P/colab_anime/frames $P/frames_mac_anime; do
    if [ -s $d/$n ] && [ $(stat -f%z $d/$n) -gt 20000 ]; then src=$d/$n; break; fi
  done
  if [ -n "$src" ]; then ln -s $src $OUT/$n; else missing+=$f; fi
done
echo "missing ${#missing} frames: ${missing[1,20]}"
[ ${#missing} -gt 0 ] && exit 3
~/.cache/depth-venv/bin/python -I - <<PY
import cv2, glob
bad = [f for f in sorted(glob.glob("$OUT/*.jpg"))[::25] if cv2.imread(f, cv2.IMREAD_REDUCED_GRAYSCALE_8) is None]
print("unreadable sampled:", bad[:10])
PY
cd $P && python3 finish.py final_frames_anime audio/mix.wav aakhri_train_anime_1080p.mp4 --f0 0 --f1 $((TOTAL - 1)) && ffprobe -v error -show_entries format=duration:stream=width,height,nb_frames -of compact aakhri_train_anime_1080p.mp4
