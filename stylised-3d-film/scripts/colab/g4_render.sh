#!/bin/zsh
# g4_render.sh [--final] NN [NN ...]  - render shots on the Colab G4 (session gs-vm) instead of this Mac.
# Pushes anim3d (scripts/libs), renders each shot there (draft 540x960 JPEG by default, --final 1080x1920 PNG -> JPEG q95),
# pulls the shot's frames back into frames/draft (or frames/final_jpg) and encodes anim3d/sNN_draft.mp4 for drafts.
# Several builders may run this at once: the G4 has 48 CPUs / 96 GB VRAM, renders run in parallel there.
set -u
CB=~/.claude/skills/colab-blender/scripts/cb.py; export CB_SESSION=gs-vm
R=/Users/hemendra/gangasagar-short; MODE=draft; ARG=""
[[ "${1:-}" == "--final" ]] && { MODE=final; ARG="--final"; shift; }
timeout 600 python3 $CB push $R/anim3d --exclude ./blend ./stills ./tests/out "*.mp4" "*.log" __pycache__ > /dev/null 2>&1 || echo "push retry";
for n in "$@"; do
  read f0 f1 <<< $(cd $R/anim3d && python3 -c "
import re
t={int(m.group(1)):float(m.group(2)) for m in re.finditer(r'@shot\((\d+),\s*([\d.]+),\s*([\d.]+)\)', open('$R/anim/animatic.py').read())}
n=int('$n'); f0=int(round(t[n]*30))+1; f1=int(round(t[n+1]*30)) if n+1 in t else 1686; print(f0, f1)")
  echo "$(date +%H:%M:%S) s$n frames $f0-$f1 on G4 ($MODE)"
  CONV=""
  [[ $MODE == final ]] && CONV=" && python3 -c \"from PIL import Image; import os
[Image.open('frames/final/%04d.png'%i).convert('RGB').save('frames/final_jpg/%04d.jpg'%i,quality=95) for i in range($f0,$f1+1) if os.path.exists('frames/final/%04d.png'%i)]\""
  CLEAN="python3 -c \"import os
for d in ('frames/$MODE','frames/final_jpg' if '$MODE'=='final' else 'frames/draft'):
    for i in range($f0,$f1+1):
        for e in ('png','jpg'):
            p='%s/%04d.%s'%(d,i,e)
            if os.path.exists(p): os.remove(p)\""
  DIRL=$R/frames/draft; [[ $MODE == final ]] && DIRL=$R/frames/final_jpg
  for ((i=f0; i<=f1; i++)); do rm -f $DIRL/$(printf %04d $i).jpg; done
  timeout 3600 python3 $CB job r$n$MODE "cd $R && mkdir -p frames/final_jpg frames/$MODE && $CLEAN && blender -b --factory-startup --python anim3d/shots/s$n.py -- $ARG > /content/_logs/s${n}_$MODE.txt 2>&1; grep -c RENDERED /content/_logs/s${n}_$MODE.txt" 2>&1 | tail -2
  if [[ $MODE == final ]]; then
    timeout 600 python3 $CB job c$n "cd $R && python3 -c \"from PIL import Image; import os
[Image.open('frames/final/%04d.png'%i).convert('RGB').save('frames/final_jpg/%04d.jpg'%i,quality=95) for i in range($f0,$f1+1) if os.path.exists('frames/final/%04d.png'%i)]
print('converted')\"" 2>&1 | tail -1
  fi
  DIR=$R/frames/draft; [[ $MODE == final ]] && DIR=$R/frames/final_jpg
  mkdir -p $DIR
  PATS=(); for ((i=f0; i<=f1; i++)); do PATS+=("$(printf %04d $i).jpg"); done
  timeout 900 python3 $CB pull $DIR --all --only "${PATS[@]}" > /dev/null 2>&1
  got=0; for ((i=f0; i<=f1; i++)); do [[ -f $DIR/$(printf %04d $i).jpg ]] && got=$((got+1)); done
  echo "$(date +%H:%M:%S) s$n pulled $got/$((f1-f0+1))"
  if [[ $MODE == draft ]]; then
    ffmpeg -y -loglevel error -framerate 30 -start_number $f0 -i $DIR/%04d.jpg -frames:v $((f1-f0+1)) -pix_fmt yuv420p $R/anim3d/s${n}_draft.mp4 && echo "clip anim3d/s${n}_draft.mp4"
  fi
done
