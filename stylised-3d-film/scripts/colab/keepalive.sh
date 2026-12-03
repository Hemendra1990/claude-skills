#!/bin/zsh
# Keep Colab VMs from being reclaimed while idle (kernel needs activity every < ~25 min). KA_SESS="eng1 eng2"
CB=~/.claude/skills/colab-blender/scripts/cb.py
while true; do
  for s in ${=KA_SESS:-eng1}; do CB_SESSION=$s timeout 45 python3 $CB sh "echo ka" > /dev/null 2>&1 || echo "$(date +%H:%M) keepalive $s failed"; done
  sleep 180
done
