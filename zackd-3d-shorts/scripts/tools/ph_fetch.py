"""Fetch CC0 Poly Haven textures and a sky HDRI for world_kit (generalised from the Lingaraj ph/fetch.py).

    python3 ph_fetch.py ASSETS --tex dry_ground_01 red_sandstone_wall --hdri sunflowers_puresky [--res 2k] [--hdri-res 8k]

Writes ASSETS/tex/<name>_{diff,nor,rough}.jpg, ASSETS/hdri/<name>_<res>.hdr and ASSETS/manifest.json.
Existing files are kept. Generic User-Agent only (never personal details). Lingaraj used 2k textures and the
8k `sunflowers_puresky` sky (an 8k HDR is about 150-200 MB: fetch it on the Colab VM if rendering there).
Find names at https://polyhaven.com (the asset id is the last part of its URL).
"""
import argparse
import json
import os
import subprocess

UA = "shorts-research/1.0"


def get(url):
    r = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", "900", "-A", UA, url], capture_output=True)
    if r.returncode:
        raise SystemExit("download failed %s: %s" % (url, r.stderr.decode()[:200]))
    return r.stdout


def save(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return os.path.getsize(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    b = get(url)
    open(path, "wb").write(b)
    return len(b)


ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--tex", nargs="*", default=[])
ap.add_argument("--hdri", nargs="*", default=[])
ap.add_argument("--res", default="2k")
ap.add_argument("--hdri-res", default="8k")
a = ap.parse_args()
mp = os.path.join(a.out, "manifest.json")
man = json.load(open(mp)) if os.path.isfile(mp) else {"textures": {}, "hdris": {}, "license": "CC0 (Poly Haven)"}
total = 0
for t in a.tex:
    f = json.loads(get("https://api.polyhaven.com/files/" + t))
    got = {}
    for key, name in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
        if key in f and a.res in f[key] and "jpg" in f[key][a.res]:
            p = "tex/%s_%s.jpg" % (t, name)
            total += save(f[key][a.res]["jpg"]["url"], os.path.join(a.out, p))
            got[name] = p
    if "diff" not in got:
        raise SystemExit("%s has no %s diffuse jpg (is it a texture id?)" % (t, a.res))
    man["textures"][t] = got
    print("tex", t, sorted(got))
for h in a.hdri:
    f = json.loads(get("https://api.polyhaven.com/files/" + h))
    p = "hdri/%s_%s.hdr" % (h, a.hdri_res)
    total += save(f["hdri"][a.hdri_res]["hdr"]["url"], os.path.join(a.out, p))
    man.setdefault("hdris", {})[h] = p
    print("hdri", h, p)
json.dump(man, open(mp, "w"), indent=1)
print("done, %.1f MB" % (total / 1e6))
