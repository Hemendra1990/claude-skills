#!/bin/bash
# usage: scripts/spy-tile.sh <name> <frames comma list> [scale] [cols] [cell_w]   -> out/langur/<name>.jpg (tiled stills with frame numbers)
name=$1; frames=$2; scale=${3:-0.3}
rm -rf out/langur/_$name; node scripts/langur-stills.mjs out/langur/_$name $frames $scale 2>&1 | grep -v "^frame" | tail -5
~/.cache/retention-short-venv/bin/python scripts/sheet.py out/langur/_$name out/langur/$name.jpg ${4:-6} ${5:-324}
