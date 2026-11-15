#!/bin/bash
# run.sh Name [pose]  - build one character into out/t_Name.blend and render its turnaround (development)
B=/Applications/Blender.app/Contents/MacOS/Blender
cd /Users/hemendra/lingaraj-short/blender
$B -b --python chars.py -- out/t_$1.blend --only $1 2>&1 | grep -E "^(BUILT|DONE|HELMET|MUSTACHE|HAT|NOTE|WARN2)|Error|Traceback" -A12 | grep -v "OBJ import" | cut -c1-500
$B -b out/t_$1.blend --python look.py -- $1 $2 2>&1 | grep -E "LOOKDONE|Error|Traceback" -A12 | cut -c1-400
cd probe && magick look_$1_f.png look_$1_q.png look_$1_s.png look_$1_b.png +append look_$1_body.png && magick look_$1_hf.png look_$1_hq.png look_$1_hs.png +append look_$1_head.png
