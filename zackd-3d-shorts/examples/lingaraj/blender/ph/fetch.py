# fetch.py - CC0 Poly Haven assets for the Lingaraj set (textures 2k jpg: diffuse, normal GL, roughness; one sky HDRI 8k).
import json, os, subprocess
UA = "shorts-research/1.0"
TEX = ["red_laterite_soil_stones", "large_sandstone_blocks_01", "red_sandstone_wall", "large_sandstone_blocks", "sandstone_blocks_08",
       "white_plaster_rough_02", "yellow_plaster", "blue_plaster_weathered", "red_plaster_weathered", "dry_ground_01"]
HDR = "kloofendal_48d_partly_cloudy_puresky"
def get(url):
    r = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", "600", "-A", UA, url], capture_output=True)
    if r.returncode: raise SystemExit("download failed %s: %s" % (url, r.stderr.decode()[:200]))
    return r.stdout
def save(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True); open(path, "wb").write(get(url))
man = {"textures": {}, "license": "CC0 (Poly Haven)"}
for t in TEX:
    f = json.loads(get("https://api.polyhaven.com/files/" + t)); got = {}
    for key, name in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
        if key in f and "2k" in f[key] and "jpg" in f[key]["2k"]:
            p = "tex/%s_%s.jpg" % (t, name); save(f[key]["2k"]["jpg"]["url"], p); got[name] = p
    man["textures"][t] = got; print("tex", t, sorted(got))
f = json.loads(get("https://api.polyhaven.com/files/" + HDR))
save(f["hdri"]["8k"]["hdr"]["url"], "hdri/%s_8k.hdr" % HDR); man["hdri"] = "hdri/%s_8k.hdr" % HDR
json.dump(man, open("manifest.json", "w"), indent=1); print("done")
