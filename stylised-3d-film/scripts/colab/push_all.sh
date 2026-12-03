#!/bin/zsh
CB=~/.claude/skills/colab-blender/scripts/cb.py; export CB_SESSION=gs-vm
P() { echo "$(date +%H:%M:%S) push $1"; timeout 1200 python3 $CB push "$@" 2>&1 | tail -2; }
P /Users/hemendra/gangasagar-short/anim3d --exclude ./blend ./stills "*.mp4" "*.log" __pycache__
P /Users/hemendra/gangasagar-short/world --exclude ./out ./tests __pycache__
P /Users/hemendra/gangasagar-short/cast --exclude ./out/look ./out/sheet "./out/t*.blend" "*.jpg" "*.log" __pycache__
P /Users/hemendra/gangasagar-short/anim --exclude "*.jpg" "*.png" ./out
P /Users/hemendra/rig-test/mocap
P /Users/hemendra/rig-test/mixamo
P /Users/hemendra/england-shorts/kits --exclude "*.blend" "*.png" "*.jpg"
P "/Users/hemendra/Library/Application Support/Blender/5.2/extensions/.user/user_default/mpfb/data"
echo PUSHDONE $(date +%H:%M:%S)
