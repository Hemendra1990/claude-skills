#!/bin/bash
# build_sheet2.sh [pose numbers]  - render the Officer pose tiles from out/chars.blend and compose sheet 2
cd /Users/hemendra/lingaraj-short/blender
B=/Applications/Blender.app/Contents/MacOS/Blender
if [ -n "$1" ]; then A="-- $@"; fi
$B -b out/chars.blend --python sheet2.py $A 2>&1 | grep -E "SHEET2|MISSING|Error|Traceback" -A8 | grep -v blendkit | cut -c1-300
python3 compose.py sheet2
