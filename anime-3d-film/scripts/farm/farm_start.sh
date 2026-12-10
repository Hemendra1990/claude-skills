#!/bin/zsh
# farm_start.sh SESSION A1 B1 [A2 B2 ...] - push $PUSH (not its frames) to a VM made with `cb.py up`, check the blend's md5
# there, then start one detached job per range. Three jobs per L4 keep its GPU busy (EEVEE ~30 frames/min at 1080p).
source ${FARM_ENV:-./farm.env}
CB=~/.claude/skills/colab-blender/scripts/cb.py; HERE=${0:A:h}; S=$1; shift
for t in 1 2 3; do CB_SESSION=$S timeout 900 python3 $CB push $PUSH --exclude frames > $FILM/push_$S.log 2>&1 && break; echo "$S push retry $t"; done
want=$(md5 -q $PUSH/$BLEND); got=$(CB_SESSION=$S timeout 120 python3 $CB sh "md5sum $PUSH/$BLEND" 2>/dev/null | grep -o '^[0-9a-f]\{32\}')
[ "$want" = "$got" ] || { echo "$S md5 mismatch ($got vs $want): if the push hung at unpack, the parts are in /content/_xfer"; exit 2; }
n=1; while [ $# -ge 2 ]; do $HERE/farm_job.sh $S j$n $1 $2 > /dev/null 2>&1; n=$((n+1)); shift 2; done
CB_SESSION=$S timeout 60 python3 $CB sh "pgrep -fa '[b]lender -b $BLEND' | grep -o '\-s [0-9]* -e [0-9]*' | sort -u"
