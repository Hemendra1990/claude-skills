"""ph_dl.py name ... : Poly Haven CC0 models as gltf at 1k (2k if asked via RES=2k) into assets/polyhaven/<name>/"""
import json, os, subprocess, sys
R = os.path.join(os.environ.get("PROJ", os.getcwd()), "assets/polyhaven"); RES = os.environ.get("RES", "1k")
def get(url, out=None):
    r = subprocess.run(["curl","-sS","-L","--fail","-m","600","-A","shorts-research/1.0",url] + (["-o", out] if out else []), capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode()[:150])
    return r.stdout
for m in sys.argv[1:]:
    try:
        f = json.loads(get("https://api.polyhaven.com/files/" + m)); g = f["gltf"][RES]["gltf"]; d = f"{R}/{m}"; os.makedirs(d, exist_ok=True)
        get(g["url"], f"{d}/{m}.gltf"); n = os.path.getsize(f"{d}/{m}.gltf")
        for rel, inc in g.get("include", {}).items():
            p = f"{d}/{rel}"; os.makedirs(os.path.dirname(p), exist_ok=True); get(inc["url"], p); n += os.path.getsize(p)
        info = json.loads(get("https://api.polyhaven.com/info/" + m))
        json.dump({"url": "https://polyhaven.com/a/" + m, "authors": info.get("authors"), "licence": "CC0"}, open(d + "/source.json", "w"))
        print("got", m, round(n / 1e6, 1), "MB", flush=True)
    except Exception as e: print("FAIL", m, e, flush=True)
print("PH DONE")
