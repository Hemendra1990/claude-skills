#!/bin/zsh
# draft_check.sh - encode the quarter-size draft (+ a held end-card frame) with the mix, then run the motion gate and the scorer.
set -e
cd ~/lingaraj-short
n=$(ls render/draft/*.png | wc -l | tr -d ' ')
echo "draft frames: $n"
ffmpeg -v error -y -framerate 30 -start_number 1 -i render/draft/%04d.png -loop 1 -t 1.97 -framerate 30 -i endcard/frames/card_30.jpg \
  -i audio/mix.wav -filter_complex "[0:v]scale=360:640,setsar=1[a];[1:v]scale=360:640,setsar=1,fps=30[b];[a][b]concat=n=2:v=1[v]" \
  -map "[v]" -map 2:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest render/draft.mp4
~/.cache/retention-short-venv/bin/python ~/.claude/skills/retention-story-short/scripts/motion_check.py render/draft.mp4 render/motion_draft.json
python3 -c "
import json; d=json.load(open('render/motion_draft.json')); print(' '.join('%d:%.1f'%(i,x) for i,x in enumerate(d['loc'])))"
