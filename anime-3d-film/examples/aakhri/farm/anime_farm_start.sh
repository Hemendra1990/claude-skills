#!/bin/zsh
# farm_start.sh SESSION UPLOG A1 B1 A2 B2 A3 B3 - wait for vm_setup, push the packed blends, start three render jobs
CB=~/.claude/skills/colab-blender/scripts/cb.py; S=$1; LOG=$2; shift 2
for i in $(seq 1 60); do grep -q "vm_setup" $LOG && break; sleep 8; done
grep -q "vm_setup" $LOG || { echo "$S setup never finished"; exit 2; }
pkill -f "CB_SESSION=$S" 2>/dev/null; ps -eo pid,command | grep "[c]olab exec -s $S" | awk '{print $1}' | xargs -r kill 2>/dev/null
for t in 1 2 3; do CB_SESSION=$S timeout 900 python3 $CB push /Users/hemendra/aakhri-train-film/colab_anime --exclude frames > push_$S.log 2>&1 && break; echo "$S push retry $t"; done
tail -1 push_$S.log
n=1; while [ $# -ge 2 ]; do ./anime_farm_job.sh $S r${S: -1}$n $1 $2 > /dev/null 2>&1; n=$((n+1)); shift 2; done
CB_SESSION=$S timeout 60 python3 $CB sh "pgrep -fa '[b]lender -b film' | grep -o '\-s [0-9]* -e [0-9]*'" 2>&1 | tail -3
