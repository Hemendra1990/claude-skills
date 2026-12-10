#!/bin/zsh
# farm_job.sh SESSION NAME F0 F1 - start one fully detached render job on a Colab VM and return at once
# (cb.py bg leaves a waiting cell that blocks the kernel). Resumable: colab_render.py = no-overwrite + placeholders.
source ${FARM_ENV:-./farm.env}
CB=~/.claude/skills/colab-blender/scripts/cb.py; S=$1; N=$2; A=$3; B=$4; SIDE=""
if [ -n "$SIDE_BLEND" ] && [ $A -le $SIDE_F1 ] && [ $B -ge $SIDE_F0 ]; then
  SIDE="blender -b $SIDE_BLEND --python colab_render.py -s $SIDE_F0 -e $SIDE_F1 -a -- $PUSH/frames > /content/_logs/${N}_side.out 2>&1; "; fi
CB_SESSION=$S timeout 90 python3 $CB sh "mkdir -p /content/_logs; cd $PUSH && (setsid nohup bash -c '${SIDE}blender -b $BLEND --python colab_render.py -s $A -e $B -a -- $PUSH/frames' > /content/_logs/$N.log 2>&1 < /dev/null &) ; sleep 2; pgrep -fc '[b]lender -b'"
