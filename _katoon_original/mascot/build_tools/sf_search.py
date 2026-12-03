"""Search Sketchfab for downloadable models; print licence, faces, animations. Public search, no token."""
import json, sys, urllib.request, urllib.parse
qs = sys.argv[1:] or ["peacock"]
seen = {}
for q in qs:
    url = "https://api.sketchfab.com/v3/search?" + urllib.parse.urlencode({"type": "models", "q": q, "downloadable": "true", "count": 24})
    for _ in range(3):
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "katoon-asset-search"}), timeout=30))
        for m in d.get("results", []):
            if m["uid"] in seen: continue
            lic = (m.get("license") or {}).get("label") if isinstance(m.get("license"), dict) else m.get("license")
            thumbs = sorted(m.get("thumbnails", {}).get("images", []), key=lambda i: i.get("width", 0))
            th = next((t["url"] for t in thumbs if t.get("width", 0) >= 400), thumbs[-1]["url"] if thumbs else None)
            seen[m["uid"]] = dict(uid=m["uid"], name=m["name"], user=m["user"]["username"], faces=m.get("faceCount"),
                                  anims=m.get("animationCount"), lic=lic, likes=m.get("likeCount"), thumb=th, q=q)
        url = d.get("next")
        if not url: break
json.dump(list(seen.values()), open(sys.stdout.fileno(), "w") if False else open("/Users/hemendra/mor-mascot/search.json", "w"), indent=1)
for m in sorted(seen.values(), key=lambda m: -(m["likes"] or 0)):
    print(f'{m["uid"]}  {str(m["lic"])[:22]:22} f={str(m["faces"]):>7} a={m["anims"]} ♥{m["likes"]:<4} {m["name"][:48]} / {m["user"]}')
