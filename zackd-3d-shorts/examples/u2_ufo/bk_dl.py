"""Download free BlenderKit assets directly (no add-on): bk_dl.py id8 [id8...]; ids resolved from bk/bk_search*.json.
Saves ~/ufo-short/bk/blend/<id8>_<name>.blend (resolution_1K if offered, else the base blend)."""
import glob, json, os, re, subprocess, sys
B = os.path.expanduser("~/ufo-short/bk")
def curl(url, out=None):
    cmd = ["curl", "-sS", "-L", "--fail", "-m", "900", "-A", "shorts-research/1.0", url] + (["-o", out] if out else [])
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode()[:200])
    return r.stdout
ids = {}
for f in glob.glob(B + "/bk_search*.json"):
    for q, rows in json.load(open(f)).items():
        for r in rows: ids[r["id"][:8]] = r["id"]
os.makedirs(B + "/blend", exist_ok=True)
for s in sys.argv[1:]:
    try:
        full = ids[s]
        rec = json.loads(curl("https://www.blenderkit.com/api/v1/search/?query=asset_base_id:%s&dict_parameters=1" % full))["results"][0]
        name = re.sub(r"[^A-Za-z0-9]+", "_", rec["name"])[:30]
        out = "%s/blend/%s_%s.blend" % (B, s, name)
        if os.path.exists(out) and os.path.getsize(out) > 0: print("have", out); continue
        files = {f["fileType"]: f["downloadUrl"] for f in rec["files"]}
        key = "resolution_1K" if "resolution_1K" in files else "blend"
        d = json.loads(curl(files[key] + "?scene_uuid=6a1d2c3b-0000-4000-8000-000000000001"))
        curl(d["filePath"], out)
        print("got", key, round(os.path.getsize(out) / 1e6, 1), "MB", out, flush=True)
    except Exception as e:
        print("FAIL", s, e, flush=True)
print("BK DONE")
