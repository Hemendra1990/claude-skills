#!/bin/zsh
# chunk_motion.sh - motion gate on the contiguous 2K frames rendered so far (scaled to 720x1280 like the share copy's input)
cd ~/lingaraj-short
n=0; while [ -s render/frames/$(printf %04d $((n+1))).png ] && [ $(stat -f %z render/frames/$(printf %04d $((n+1))).png) -gt 10000 ]; do n=$((n+1)); done
echo "contiguous frames: $n"
ffmpeg -v error -y -framerate 30 -start_number 1 -i render/frames/%04d.png -frames:v $n -vf scale=720:1280 -c:v libx264 -crf 18 -pix_fmt yuv420p render/chunk.mp4
~/.cache/retention-short-venv/bin/python ~/.claude/skills/retention-story-short/scripts/motion_check.py render/chunk.mp4 render/motion_chunk.json | head -1
python3 -c "
import json; d=json.load(open('render/motion_chunk.json')); v=json.load(open('render/motion_v1.json'))['loc']
print('sec v2/v1: ' + ' '.join('%d:%.1f/%.1f'%(i,x,v[i]) for i,x in enumerate(d['loc'])))"
