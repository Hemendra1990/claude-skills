#!/bin/zsh
# farm_watch.sh TOTAL - every 4 min per VM: live Blender count + complete 100-frame groups; pull only groups complete
# on the VM and incomplete here. Exits on DONE / STALL (no new local frames for 3 checks) / HANG (VM query fails 3x running)
# / GONE (a VM has no Blender running while its groups are still missing locally).
setopt NULL_GLOB
CB=~/.claude/skills/colab-blender/scripts/cb.py; P=/Users/hemendra/aakhri-train-film; TOTAL=${1:-16475}
SESS=(${=FARM_SESS:-aakhri1 aakhri2}); prev=-1; same=0; typeset -A fail
need() { local g=$((10#$1)); local n=$(( TOTAL - g * 100 )); [ $n -gt 100 ] && n=100; echo $n; }
localcount() { find $P/colab_anime/frames $P/frames_mac_anime -name "${1}??.jpg" -size +20k 2>/dev/null | sed 's|.*/||' | sort -u | grep -c . ; }
while true; do
  for s in $SESS; do
    out=$(CB_SESSION=$s timeout 60 python3 $CB sh "echo B=\$(pgrep -fc '[b]lender -b'); cd $P/colab_anime/frames 2>/dev/null && find . -size +20k -name '*.jpg' | cut -c3-5 | sort | uniq -c | awk '{print \"G\" \$2 \":\" \$1}' | tr '\n' ' '; echo" 2>/dev/null)
    if ! echo "$out" | grep -q "B="; then fail[$s]=$(( ${fail[$s]:-0} + 1 )); echo "$(date +%H:%M) $s query failed (${fail[$s]})"
      [ ${fail[$s]} -ge 3 ] && { echo "HANG $s"; exit 2; }; continue; fi
    fail[$s]=0; b=$(echo "$out" | grep -o 'B=[0-9]*' | cut -d= -f2)
    groups=$(echo "$out" | grep -o 'G[0-9]*:[0-9]*'); vmn=0; pulled=""
    for gc in ${(f)groups}; do g=${${gc%%:*}#G}; c=${gc##*:}; vmn=$((vmn + c))
      if [ $c -ge $(need $g) ] && [ $(localcount $g) -lt $(need $g) ]; then
        CB_SESSION=$s timeout 600 python3 $CB pull $P/colab_anime --only "frames/${g}??.jpg" > /tmp/aakhri_pull_${s}_$g.log 2>&1 && pulled="$pulled $g" || echo "  pull $s $g failed"
      fi
    done
    echo "$(date +%H:%M) $s blenders $b vm_frames $vmn pulled:${pulled:- none}"
    [ "${b:-0}" -eq 0 ] && [ -f $P/farm_${s}.range ] && { r=($(cat $P/farm_${s}.range)); miss=0
      for g in $(seq -f "%03g" $(( r[1] / 100 )) $(( r[2] / 100 ))); do [ $(localcount $g) -lt $(need $g) ] && miss=1; done
      [ $miss -eq 1 ] && [ $vmn -gt 0 ] && echo "  $s idle with groups missing (checking pulls next round)"; }
  done
  uniq=$( (cd $P/colab_anime/frames && find . -size +20k -name '*.jpg'; cd $P/frames_mac_anime && find . -size +20k -name '*.jpg') | sed 's|./||' | sort -u | grep -c . )
  echo "$(date +%H:%M) covered $uniq/$TOTAL (local)"
  [ "$uniq" -ge "$TOTAL" ] && { echo DONE; exit 0; }
  [ "$uniq" -eq "$prev" ] && same=$((same+1)) || same=0; prev=$uniq
  [ $same -ge 3 ] && { echo STALL; exit 3; }
  sleep 240
done
