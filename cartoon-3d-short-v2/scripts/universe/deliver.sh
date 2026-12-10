#!/bin/bash
# Assemble the full-size frames with the mix into the master, make the phone share copy and thumbnail, then measure.
# usage: deliver.sh EPDIR OUTNAME          OUTNAME = the frames folder rendered at 100 % (e.g. full)
set -eu
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
FR="$VIDEOS/frames/${2:?usage: deliver.sh EPDIR OUTNAME}"
[ -d "$FR" ] || { echo "no frames folder $FR"; exit 2; }
[ -f "$EP/audio/mix.wav" ] || { echo "no mix: run $EP/audio/mix.py first"; exit 2; }
NAME=${SLUG//-/_}
M="$VIDEOS/final/${NAME}_1080x1920.mp4"
S="$VIDEOS/final/${NAME}_720p_share.mp4"
mkdir -p "$VIDEOS/final" "$VIDEOS/thumb" "$VIDEOS/drafts"
"$PY" - "$EP" "$FR" <<'PYEOF'
import sys, os
from PIL import Image
sys.path.insert(0, sys.argv[1]); import timeline as t
want = [f'{sys.argv[2]}/{w}/f{g:05d}.png' for w in dict.fromkeys(s[1] for s in t.SHOTS) for g, _ in t.frames_for(w)]
missing = [p for p in want if not os.path.exists(p)]
if missing:
    sys.exit(f'{len(missing)} frames missing, first: {missing[:3]}  (render.sh with EXTRA=--skip-existing fills them)')
size = Image.open(want[0]).size
if size != (1080, 1920):
    sys.exit(f'frames are {size[0]}x{size[1]}, not 1080x1920: render at PCT 100 before delivering')
PYEOF
"$PY" "$EP/assemble.py" "$FR" "$M" --size 1080x1920 --audio "$EP/audio/mix.wav"
ffmpeg -v error -y -i "$M" -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v 3300k -maxrate 4200k -bufsize 6000k -pix_fmt yuv420p -c:a copy -movflags +faststart "$S"
ffmpeg -v error -y -i "$M" -frames:v 1 -update 1 -q:v 2 "$VIDEOS/thumb/thumbnail_vertical_1080x1920.jpg"
ls -lh "$M" "$S"
"$SKILL/scripts/universe/qc.sh" "$M" "$VIDEOS/drafts/qc"
