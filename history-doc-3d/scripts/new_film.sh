#!/bin/bash
# new_film.sh <slug> : project in Projects/<slug>, outputs in Videos/Long/<today>/<slug>
set -euo pipefail
slug="${1:?usage: new_film.sh <slug>}"
[[ "$slug" =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "slug must be lowercase-with-hyphens"; exit 2; }
CH=/Volumes/Learning/KevitChannel2DAnimation
LIB="$CH/Library/doc3d"
T="$(cd "$(dirname "$0")/.." && pwd)/assets/template"
P="$CH/Projects/$slug"
V="$CH/Videos/Long/$(date +%F)/$slug"
[ -d "$LIB/public" ] || { echo "asset library missing: $LIB (it holds public/, node_modules/, sound/, voices.json; rebuild from Projects/kanchi-vijay-3d/web/public)"; exit 1; }
[ -e "$P" ] && { echo "$P already exists; pick another slug or work in it"; exit 1; }
mkdir -p "$P" "$V"/{final,thumb/ref,docs,drafts,frames}
cp -R "$T/web" "$T/docs" "$P/"
mkdir -p "$P/voice"
cp -c -R "$LIB/public" "$P/web/public"          # APFS clone: private copy, no extra disk
ln -s "$LIB/node_modules" "$P/web/node_modules"
cp "$LIB/ASSET_CREDITS.md" "$V/docs/CREDITS.md"
python3 - "$P" "$V" "$LIB" "$slug" <<'PY'
import json, os, sys
P, V, LIB, slug = sys.argv[1:]
json.dump({"slug": slug, "videos": V, "library": LIB}, open(f"{P}/docs/project.json", "w"), indent=1)
S = json.load(open(f"{LIB}/sound/sound.json"))
S = {k: {n: f"{LIB}/sound/{p}" for n, p in v.items()} for k, v in S.items()}
json.dump(S, open(f"{P}/docs/sound.json", "w"), indent=1)
PY
echo "project  $P"
echo "outputs  $V"
