#!/bin/zsh
# keepalive.sh - Colab reclaims VMs whose kernel sees no activity (~25 min) even while detached renders run. Run in background.
source ${FARM_ENV:-./farm.env}
CB=~/.claude/skills/colab-blender/scripts/cb.py
while true; do
  for s in ${=SESSIONS}; do CB_SESSION=$s timeout 45 python3 $CB sh "echo ka" > /dev/null 2>&1 || echo "$(date +%H:%M) keepalive $s failed"; done
  sleep 180
done
