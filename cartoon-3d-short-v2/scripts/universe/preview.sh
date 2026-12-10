#!/bin/bash
# Live preview of a world in the Blender window (no render). Narration plays once voice/voice.wav or audio/mix.wav exists.
# usage: preview.sh EPDIR WORLD [--time 3.2] [--samples 16]
set -u
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -ge 2 ] || { sed -n 2,3p "$0"; echo "worlds: $(all_worlds)"; exit 2; }
shift
exec "$BLENDER" --factory-startup -P "$SKILL/scripts/universe/preview.py" -- "$EP" "$@"
