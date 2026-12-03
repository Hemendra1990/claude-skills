"""Download a Sketchfab model as GLB into dl/<uid>/ (token from the cartoon project's .env, never printed)."""
import json, os, sys, urllib.request, subprocess
tok = None
for line in open("/Volumes/Learning/KevitChannel2DAnimation/cartoon/.env"):
    if line.startswith("SKETCHFAB_API_TOKEN="):
        tok = line.split("=", 1)[1].strip().strip('"').strip("'")
assert tok, "no SKETCHFAB_API_TOKEN"
for uid in sys.argv[1:]:
    req = urllib.request.Request(f"https://api.sketchfab.com/v3/models/{uid}/download", headers={"Authorization": f"Token {tok}", "User-Agent": "katoon-asset-dl"})
    d = json.load(urllib.request.urlopen(req, timeout=60))
    fmt = "glb" if "glb" in d else "gltf"
    out = os.path.join("dl", uid); os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, f"model.{'glb' if fmt == 'glb' else 'zip'}")
    print(uid, fmt, round(d[fmt].get("size", 0) / 1e6, 1), "MB", flush=True)
    subprocess.run(["curl", "-sSfL", "-o", dst, d[fmt]["url"]], check=True)
    if fmt != "glb":
        subprocess.run(["unzip", "-oq", dst, "-d", out], check=True)
    print("  ->", dst, os.path.getsize(dst))
