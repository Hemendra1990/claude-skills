#!/bin/bash
# Measurements on a finished mp4: format, loudness and true peak, motion gate, flicker scan, first and last frame.
# usage: qc.sh VIDEO.mp4 OUTDIR
# Each run writes a new folder under OUTDIR. Nothing is deleted.
set -u
PY=${PY:-$HOME/.cache/retention-short-venv/bin/python}
V=${1:?usage: qc.sh VIDEO.mp4 OUTDIR}
Q="${2:?usage: qc.sh VIDEO.mp4 OUTDIR}/run_$(date +%m%d-%H%M%S)"
[ -f "$V" ] || { echo "no video $V"; exit 2; }
mkdir -p "$Q/blink_frames"
echo "== format"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,bit_rate -show_entries format=duration,size -of compact "$V"
echo "== loudness of this file (target I -14 LUFS, true peak at most -1.2 dBFS)"
ffmpeg -hide_banner -nostats -i "$V" -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary:/,$p' | grep -E "I:|LRA:|Peak:"
echo "== motion gate"
"$PY" "$HOME/.claude/skills/retention-story-short/scripts/motion_check.py" "$V" "$Q/motion.json"
echo "== flicker scan"
ffmpeg -v error -i "$V" -vf scale=540:-2 -q:v 3 "$Q/blink_frames/f%05d.jpg"
"$PY" "$HOME/.claude/skills/zackd-3d-shorts/scripts/tools/blink_scan.py" "$Q/blink_frames"
last=$(ls "$Q/blink_frames" | tail -1)
ffmpeg -v error -y -i "$Q/blink_frames/f00001.jpg" -i "$Q/blink_frames/$last" -filter_complex hstack -frames:v 1 -update 1 "$Q/loop_first_last.jpg"
echo "first and last frame side by side: $Q/loop_first_last.jpg"
