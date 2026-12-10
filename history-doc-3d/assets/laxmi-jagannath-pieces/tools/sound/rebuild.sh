#!/bin/zsh
# apply the cue sheet, rebuild the timeline, mix, measure
P=/Volumes/Learning/KevitChannel2DAnimation/Projects/laxmi-jagannath-untold; S=~/.claude/skills/history-doc-3d/scripts; PY=~/.cache/retention-short-venv/bin/python
cd $P/tools/sound
$PY $S/timeline.py $P 2>&1 | grep -v Warn | head -1
$PY cues.py 2>&1 | grep -v Warn
$PY $S/timeline.py $P 2>&1 | grep -v Warn | head -1
$PY $S/mix.py $P --music_under 4.5 2>&1 | grep -v Warn | grep -E "mix:|VO |voice|song laid"
$PY scenes_table.py 2>&1 | grep -v Warn > /private/tmp/claude-501/s/306100718158/scratchpad/table.txt
