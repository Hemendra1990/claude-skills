#!/bin/zsh
# anime_farm_job.sh SESSION NAME F0 F1 - start one fully detached render job on a Colab VM and return at once
# (cb.py bg leaves a waiting cell that blocks the kernel). Resumable: no-overwrite + placeholders.
CB=~/.claude/skills/colab-blender/scripts/cb.py; P=/Users/hemendra/aakhri-train-film/colab_anime
S=$1; N=$2; A=$3; B=$4
DAY=""
if [ $A -le 406 ] && [ $B -ge 234 ]; then DAY="blender -b day_packed.blend --python colab_render.py -s 234 -e 406 -a -- $P/frames > /content/_logs/${N}_day.out 2>&1; "; fi
CB_SESSION=$S timeout 90 python3 $CB sh "mkdir -p /content/_logs; cd $P && (setsid nohup bash -c '${DAY}blender -b film_packed.blend --python colab_render.py -s $A -e $B -a -- $P/frames' > /content/_logs/$N.log 2>&1 < /dev/null &) ; sleep 2; pgrep -fc '[b]lender -b'"
