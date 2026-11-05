#!/bin/zsh
# Creates the analysis venv outside the skill folder (torch is large). Safe to re-run.
V=~/.cache/retention-short-venv
[ -d $V ] || python3 -m venv $V
$V/bin/pip -q install numpy scipy opencv-python-headless librosa soundfile demucs torchcodec 2>&1 | grep -v notice
$V/bin/python -c "import cv2,librosa,demucs;print('ready:','$V/bin/python')"
