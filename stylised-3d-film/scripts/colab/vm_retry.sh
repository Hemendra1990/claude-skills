#!/bin/zsh
# G4 first (user rule), L4 fallback; every 4 min until one is READY. Session gs-vm.
CB=~/.claude/skills/colab-blender/scripts/cb.py; LOG=~/gangasagar-short/colab/up_retry.log
for i in $(seq 1 40); do
  for g in G4 L4; do
    if CB_SESSION=gs-vm timeout 900 python3 $CB up --gpu $g > $LOG 2>&1 && grep -q "READY" $LOG; then
      echo "READY $g try $i $(date +%H:%M)"; grep -iE '"gl"|nvidia' $LOG | tail -2; exit 0
    fi
    echo "$(date +%H:%M) try $i $g: $(grep -o -m1 -E 'Service Unavailable|TooMany[A-Za-z]*|quota[^,]*' $LOG)"
  done
  sleep 240
done
echo GIVEUP; exit 1
