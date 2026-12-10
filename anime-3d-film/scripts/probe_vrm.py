# probe_vrm.py - what each VRM gives us before it goes into a cast: licence (read from the file itself), height, bones,
# meshes, expression keys, materials.
#   Blender -b --python probe_vrm.py -- VRM_DIR [--detail NAME]       (needs the VRM add-on; see references/anime-cast.md)
# Licence lines come from the embedded glTF JSON: VRM 0.x extensions.VRM.meta, VRM 1.0 extensions.VRMC_vrm.meta. Check the
# commercial-use and violence fields against the film (a horror film needs violent use allowed or not restricted).
import bpy, sys, os, glob, json, struct
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DIR = os.path.expanduser(a[0]) if a else os.path.expanduser("~/aakhri-train-film/anime/vrm")
DETAIL = a[a.index("--detail") + 1] if "--detail" in a else None

def meta(path):
    with open(path, "rb") as f:
        f.read(12); ln, kind = struct.unpack("<II", f.read(8)); js = json.loads(f.read(ln))
    ext = js.get("extensions", {})
    if "VRMC_vrm" in ext:
        m = ext["VRMC_vrm"]["meta"]
        keys = ("name", "authors", "licenseUrl", "commercialUsage", "avatarPermission", "allowExcessivelyViolentUsage",
                "allowExcessivelySexualUsage", "allowPoliticalOrReligiousUsage", "creditNotation", "modification")
    else:
        m = ext.get("VRM", {}).get("meta", {})
        keys = ("title", "author", "licenseName", "commercialUssageName", "allowedUserName", "violentUssageName",
                "sexualUssageName", "otherPermissionUrl", "otherLicenseUrl")
    return {k: m[k] for k in keys if k in m}

for p in sorted(glob.glob(os.path.join(DIR, "*.vrm"))):
    name = os.path.basename(p)[:-4]
    try: print("LICENCE", name, json.dumps(meta(p), ensure_ascii=False))
    except Exception as e: print("LICENCE", name, "unreadable:", e)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    try: bpy.ops.import_scene.vrm(filepath=p)
    except Exception as e: print("IMPORT FAILED", name, e); continue
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if not arms: print("IMPORT FAILED", name, "(no armature)"); continue
    arm = arms[0]; ms = [o for o in bpy.data.objects if o.type == "MESH"]
    zs = [(o.matrix_world @ v.co).z for o in ms for v in o.data.vertices]
    face = max(ms, key=lambda o: len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0)
    fcl = [k.name for k in face.data.shape_keys.key_blocks if "Fcl_" in k.name] if face.data.shape_keys else []
    print("VRM", name, "height %.3f" % (max(zs) - min(zs)), "bones", len(arm.data.bones),
          "J_Bip", sum(b.name.startswith("J_Bip") for b in arm.data.bones), "Fcl keys", len(fcl),
          "meshes", [(o.name, len(o.data.vertices)) for o in ms])
    if DETAIL == name:
        print("BONES", [b.name for b in arm.data.bones])
        print("KEYS", fcl)
        print("MATS", sorted({m.name for o in ms for m in o.data.materials if m}))
