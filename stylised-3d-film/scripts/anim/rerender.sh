#!/bin/zsh
# re-render draft shots after the shotlib fixes (ground_fix, spray, wake); one Blender at a time
cd ~/gangasagar-short
for n in "$@"; do
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python anim3d/shots/s$n.py -- > anim3d/s$n.log 2>&1
  r=$(grep -c "RENDERED" anim3d/s$n.log)
  f0=$(python3 -c "import sys;sys.argv=['x'];exec(open('anim3d/shotlib.py').read().split('# ---------------------------------------------------------------- scene')[0].replace('import wkit as W, env as E, poses, sheetlib, retarget as RT',''));print(frames(int('$n'))[0])" 2>/dev/null)
  ffmpeg -y -loglevel error -framerate 30 -start_number $f0 -i frames/draft/%04d.jpg -frames:v 400 -pix_fmt yuv420p anim3d/s${n}_draft.mp4 2>/dev/null
  echo "$(date +%H:%M) s$n rendered=$r"
done
echo ALLDONE
