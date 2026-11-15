#!/bin/zsh
# chunk_motion.sh FRAMES_DIR [png|jpg] [OUT_DIR]
#   Motion gate on the contiguous frames rendered so far (scaled to 720x1280 like the share copy), printed per second,
#   so a weak second is found while the render is still running (Lingaraj v2: per-chunk checks caught static seconds
#   early). Uses the house motion_check.py from retention-story-short.
D=${1:?frames folder}; EXT=${2:-png}; OUT=${3:-$D/..}
n=0; while [ -s $D/$(printf %04d $((n+1))).$EXT ] && [ $(stat -f %z $D/$(printf %04d $((n+1))).$EXT) -gt 10000 ]; do n=$((n+1)); done
echo "contiguous frames: $n"
[ $n -lt 60 ] && { echo "need at least 2 s of frames"; exit 1; }
ffmpeg -v error -y -framerate 30 -start_number 1 -i $D/%04d.$EXT -frames:v $n -vf scale=720:1280 -c:v libx264 -crf 18 -pix_fmt yuv420p $OUT/chunk.mp4
~/.cache/retention-short-venv/bin/python ~/.claude/skills/retention-story-short/scripts/motion_check.py $OUT/chunk.mp4 $OUT/motion_chunk.json | head -1
python3 -c "
import json; d=json.load(open('$OUT/motion_chunk.json'))
print('per second: ' + ' '.join('%d:%.1f' % (i, x) for i, x in enumerate(d['loc'])))"
