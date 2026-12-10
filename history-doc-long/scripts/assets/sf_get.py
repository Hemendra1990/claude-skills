"""Sketchfab: licence check + download glTF zip. Token read from cartoon/.env, never printed."""
import json, os, sys, urllib.request
TOK = [l.split("=", 1)[1].strip() for l in open("/Volumes/Learning/KevitChannel2DAnimation/cartoon/.env") if l.startswith("SKETCHFAB_API_TOKEN=")][0]
H = {"Authorization": "Token " + TOK}
def get(url, auth=True):
    r = urllib.request.Request(url, headers=H if auth else {})
    return json.load(urllib.request.urlopen(r, timeout=60))
out = sys.argv[1]
for uid in sys.argv[2:]:
    m = get(f"https://api.sketchfab.com/v3/models/{uid}", auth=False)
    lic = (m.get("license") or {}).get("label")
    print(uid, "|", m["name"], "|", m["user"]["username"], "|", lic, "| downloadable", m.get("isDownloadable"), "| faces", m.get("faceCount"))
    if not m.get("isDownloadable"):
        continue
    try:
        d = get(f"https://api.sketchfab.com/v3/models/{uid}/download")
    except Exception as e:
        print("  download api error", e); continue
    g = d.get("gltf") or d.get("glb")
    dst = os.path.join(out, uid + (".zip" if "gltf" in d else ".glb"))
    urllib.request.urlretrieve(g["url"], dst)
    json.dump({"uid": uid, "name": m["name"], "author": m["user"]["username"], "license": lic, "url": m["viewerUrl"]}, open(dst + ".json", "w"))
    print("  saved", dst, os.path.getsize(dst) // 1024, "KB")
