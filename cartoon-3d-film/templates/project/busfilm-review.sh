#!/bin/bash
# usage: scripts/busfilm-review.sh <scene numbers comma list> [scale]   -> out/busfilm/rv<scene>/sheet.jpg (one or two frames per timeline item)
set -e
for SC in ${1//,/ }; do
  F=$(python3 -c "
import json; t=json.load(open('src/videos/busfilm/timeline.json')); o=[]
for i in t['items']:
    if i['scene']!=$SC: continue
    d=i['f1']-i['f0']; o.append(i['f0']+max(1,int(d*0.5)))
    if d>110: o.insert(-1,i['f0']+int(d*0.15)); o.append(i['f0']+int(d*0.85))
print(','.join(str(x) for x in sorted(set(o))))")
  rm -rf out/busfilm/rv$SC; node scripts/busfilm-stills.mjs out/busfilm/rv$SC $F ${2:-0.34} 2>&1 | grep -v "^frame" | tail -5
  ~/.cache/retention-short-venv/bin/python scripts/sheet.py out/busfilm/rv$SC out/busfilm/rv$SC/sheet.jpg 5 384
done
