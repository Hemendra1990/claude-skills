"""bk_find.py out.json "query" ... : BlenderKit free model search with rig/style/licence/author/dims. Results also merged into bk/bk_search_find.json for bk_dl.py."""
import json, subprocess, sys, urllib.parse, os
OUT = sys.argv[1]; res_all = json.load(open(OUT)) if os.path.exists(OUT) else {}
for q in sys.argv[2:]:
    url = "https://www.blenderkit.com/api/v1/search/?query=%s+asset_type:model+is_free:true&dict_parameters=1&page_size=40" % urllib.parse.quote(q)
    r = subprocess.run(["curl","-sS","-L","-m","60","-A","shorts-research/1.0",url],capture_output=True)
    try: rows = json.loads(r.stdout)["results"]
    except Exception: print("FAIL", q); continue
    out = []
    for x in rows:
        d = x.get("dictParameters") or {}; a = x.get("author") or {}
        out.append(dict(id=x["id"], name=x["name"], lic=x.get("license"), author=a.get("fullName") or ((a.get("firstName") or "")+" "+(a.get("lastName") or "")).strip(),
            rig=d.get("rig"), anim=d.get("animated"), style=d.get("modelStyle"), faces=d.get("faceCount"), dims=[d.get("dimensionX"),d.get("dimensionY"),d.get("dimensionZ")],
            cat=x.get("category"), thumb=x.get("thumbnailMiddleUrl")))
    res_all[q] = out
    print("==", q)
    for o in out:
        flt = os.environ.get("RIGONLY")
        if flt and not o["rig"]: continue
        print("  ", o["id"][:8], (o["name"] or "")[:38].ljust(38), o["style"], "rig" if o["rig"] else "-", "anim" if o["anim"] else "-", o["faces"], o["lic"], [round(v,2) if v else v for v in o["dims"]])
json.dump(res_all, open(OUT, "w"), indent=1)
