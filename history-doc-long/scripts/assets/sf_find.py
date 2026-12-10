"""sf_find.py out.json "query" ... : Sketchfab downloadable-model search (public API, no token)."""
import json, subprocess, sys, urllib.parse, os
OUT = sys.argv[1]; allr = json.load(open(OUT)) if os.path.exists(OUT) else {}
OK = {"cc0","by","by-sa"}
for q in sys.argv[2:]:
    url = "https://api.sketchfab.com/v3/search?type=models&downloadable=true&count=24&q=%s" % urllib.parse.quote(q)
    r = subprocess.run(["curl","-sS","-L","-m","60","-A","shorts-research/1.0",url],capture_output=True)
    try: rows = json.loads(r.stdout)["results"]
    except Exception: print("FAIL", q, r.stdout[:150]); continue
    out = []
    for x in rows:
        lic = (x.get("license") or {}).get("slug") if isinstance(x.get("license"), dict) else x.get("license")
        out.append(dict(uid=x["uid"], name=x["name"], lic=lic, user=(x.get("user") or {}).get("username"), uname=(x.get("user") or {}).get("displayName"),
                        faces=x.get("faceCount"), anims=x.get("animationCount"), url=x.get("viewerUrl"), likes=x.get("likeCount"), views=x.get("viewCount"),
                        thumb=max((x.get("thumbnails") or {}).get("images", []), key=lambda i: i.get("width", 0) if i.get("width",0) <= 1024 else 0, default={}).get("url")))
    allr[q] = out; print("==", q)
    for o in out:
        flag = "" if o["lic"] in OK else "  [LIC-NO]"
        print("  ", o["uid"][:10], (o["name"] or "")[:40].ljust(40), o["lic"], o["faces"], "anim%s" % o["anims"] if o["anims"] else "", o["likes"], o["user"], flag)
json.dump(allr, open(OUT, "w"), indent=1)
