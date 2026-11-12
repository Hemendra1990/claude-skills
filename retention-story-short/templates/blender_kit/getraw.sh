#!/bin/bash
# getraw.sh <assetBaseId prefix (8)>... : save the raw BlenderKit record of each asset into raw/<id8>.json (ids resolved from find*.json)
F="$(dirname "$0")"; for s in "$@"; do
  [ -f "$F/raw/$s.json" ] && continue
  id=$(python3 - "$s" "$FIND" <<'PY'
import json,sys,glob
s,d=sys.argv[1],sys.argv[2]
for f in glob.glob(d+'/find*.json'):
    for q,rows in json.load(open(f)).items():
        for r in rows:
            if r['id'].startswith(s): print(r['id']); sys.exit()
PY
)
  curl -s -m 40 "https://www.blenderkit.com/api/v1/search/?query=asset_base_id:$id&dict_parameters=1" | python3 -c "import json,sys;r=json.load(sys.stdin)['results'][0];json.dump(r,open('$F/raw/$s.json','w'));print('$s',r['name'])"
done
