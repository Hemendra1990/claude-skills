#!/usr/bin/env python3
"""Search free BlenderKit models from the shell. bk_find.py "query one" "query two" [--n 10] [--json out.json]"""
import json, subprocess, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
API = "https://www.blenderkit.com/api/v1/search/"
args = sys.argv[1:]
n = int(args[args.index("--n") + 1]) if "--n" in args else 10
jout = args[args.index("--json") + 1] if "--json" in args else None
qs = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in ("--n", "--json"))]

def one(q):
    url = f"{API}?query={urllib.parse.quote_plus(q)}+asset_type:model+is_free:true&page_size={n}&dict_parameters=1"
    r = json.loads(subprocess.run(["curl", "-s", "-m", "30", url], capture_output=True, text=True).stdout)
    rows = []
    for a in r["results"]:
        p = a.get("dictParameters", {})
        rows.append({"name": a["name"], "id": a["assetBaseId"], "faces": p.get("faceCount"), "anim": p.get("animated"),
                     "rig": p.get("rig"), "style": p.get("modelStyle"), "mb": round((a.get("filesSize") or 0) / 1e6, 1),
                     "dims": [round(p.get(k, 0) or 0, 2) for k in ("dimensionX", "dimensionY", "dimensionZ")],
                     "thumb": a.get("thumbnailMiddleUrl"), "desc": (a.get("description") or "")[:120]})
    return q, r["count"], rows

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, qs))
for q, c, rows in res:
    print(f"== {q} ({c})")
    for r in rows:
        print(f"   {r['name'][:38]:38} {r['id'][:8]} f={r['faces']} rig={r['rig']} anim={r['anim']} {r['style']} {r['mb']}MB {r['dims']}")
if jout:
    json.dump({q: rows for q, c, rows in res}, open(jout, "w"), indent=1)
