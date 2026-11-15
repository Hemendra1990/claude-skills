#!/bin/bash
# build_sheet1.sh [nobuild]  - build chars.blend, render sheet 1, compose it
cd /Users/hemendra/lingaraj-short/blender
B=/Applications/Blender.app/Contents/MacOS/Blender
if [ "$1" != "nobuild" ]; then
$B -b --python chars.py -- out/chars.blend 2>&1 | grep -E "^(DONE|NOTE|HELMET|HAT|MUSTACHE)|Error|Traceback" -A8 | grep -v "OBJ import\|blendkit\|WARN" | cut -c1-300
fi
$B -b out/chars.blend --python sheet1.py 2>&1 | grep -E "SHEET1|Error|Traceback" -A8 | grep -v blendkit | cut -c1-300
python3 compose.py sheet1
