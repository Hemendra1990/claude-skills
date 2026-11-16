"""Poly Haven CC0 fetch: textures (2k jpg), models (gltf 1k), hdris (4k hdr + tonemapped jpg). Generic UA only."""
import json, os, subprocess, sys
OUT = os.path.expanduser("~/ufo-short/assets/ph")
UA = "shorts-research/1.0"
def get(url):
    r = subprocess.run(["curl", "-sS", "-L", "--fail", "-m", "900", "-A", UA, url], capture_output=True)
    if r.returncode: raise SystemExit("fail %s %s" % (url, r.stderr[:200]))
    return r.stdout
def save(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "wb").write(get(url))
TEX = ["mud_cracked_dry_03", "dry_ground_01", "aerial_ground_rock", "asphalt_02", "box_profile_metal_sheet", "brushed_concrete",
       "beige_wall_001", "gravel_road", "rocks_ground_05", "red_sand", "worn_cracked_plaster", "dry_mud_field_001"]
MOD = ["didelta_spinosa", "searsia_lucida", "wild_rooibos_bush", "dead_quiver_branch_01", "dry_branches_medium_01",
       "namaqualand_boulder_02", "namaqualand_boulder_04", "namaqualand_rocks_01", "namaqualand_stones_01", "othonna_cerarioides",
       "Barrel_01", "barrel_03", "clipboard", "binder_notebook", "cardboard_box_01"]
HDR = {"evening_road_01_puresky": "4k", "qwantani_dusk_2_puresky": "4k", "rogland_clear_night": "4k", "aarfontein_pan": "4k", "belfast_sunset_puresky": "4k"}
for t in TEX:
    f = json.loads(get("https://api.polyhaven.com/files/" + t))
    for key, nm in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough"), ("Displacement", "disp")):
        if key in f and "2k" in f[key] and "jpg" in f[key]["2k"]:
            save(f[key]["2k"]["jpg"]["url"], "%s/tex/%s_%s.jpg" % (OUT, t, nm))
    print("tex", t, flush=True)
for m in MOD:
    f = json.loads(get("https://api.polyhaven.com/files/" + m)); g = f["gltf"]["1k"]["gltf"]
    save(g["url"], "%s/models/%s/%s.gltf" % (OUT, m, m))
    for rel, inc in g.get("include", {}).items(): save(inc["url"], "%s/models/%s/%s" % (OUT, m, rel))
    print("model", m, flush=True)
for h, res in HDR.items():
    f = json.loads(get("https://api.polyhaven.com/files/" + h))
    save(f["hdri"][res]["hdr"]["url"], "%s/hdri/%s_%s.hdr" % (OUT, h, res))
    save(f["tonemapped"]["url"], "%s/hdri/%s_tonemapped.jpg" % (OUT, h))
    print("hdri", h, flush=True)
print("PH DONE")
