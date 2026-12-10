# contact_check.py - "nobody inside anything" gate (producer rule 2026-11-20: persons standing or sitting must be perfect,
# never inside an object). For every shot at its first, middle and last frame, for every visible actor:
#   FLOOR  lowest point of the actor's meshes vs the ground the shot puts them on (sunk < -4 cm, floating > +5 cm)
#   HIT    triangle overlap (BVH) between the actor's deformed meshes and any other nearby object or actor
# Blender -b out/film.blend --python contact_check.py -- [first_shot] [last_shot]  -> prints CONTACT lines + a summary
import bpy, sys, os
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shots as S
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
lo = int(a[0]) if a else 0; hi = int(a[1]) if len(a) > 1 else len(S.SHOTS) - 1
sc = bpy.context.scene
ACT = {}
for c in bpy.data.collections:
    if c.name.startswith("CH_"):
        r = [o for o in c.all_objects if o.type == "ARMATURE"]
        if r: ACT[c.name[3:]] = (r[0], [o for o in c.all_objects if o.type == "MESH"])
OWN = {n: {o.name for o in ms} | {r.name} for n, (r, ms) in ACT.items()}
IGNORE = ("rain", "Rain", "fog", "haze", "floor_probe", "puddle", "edge_line", "end_line", "platform", "end_ramp", "coping",
          "lantern", "chai_cup", "phone", "watch", "newspaper", "notice_paper", "Key", "Rim", "diya", "lamp_pivot", "track",
          "sleeper", "rail", "ballast", "ground", "terrain", "hill", "sky", "moon")
def ignored(ob):
    return ob.name.startswith(IGNORE) or any(t in ob.name for t in ("ballast", "sleeper", "_rail", "terrain"))

def ground_z(shot, name, f):
    """the floor height the shot means for this actor at frame f: the key's z (stairs: fob_z), coach floor, else 0"""
    ks = shot["actors"].get(name, [])
    z = 0.0
    for k in ks:
        if "walk" in k:
            if k.get("z_of"):
                rig = ACT[name][0]; return getattr(S, k["z_of"])(rig.matrix_world.translation)
            continue
        if shot["f0"] + k.get("f", 0) <= f: z = k.get("z", 0.0)
    return z

_static_cache = {}
def bvh_of(ob, dg, static=False):
    """BVH in WORLD space (BVHTree.FromObject is local-space: comparing two objects with it is meaningless)"""
    if static and ob.name in _static_cache: return _static_cache[ob.name]
    try:
        oe = ob.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
        verts = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
        oe.to_mesh_clear()
        t = BVHTree.FromPolygons(verts, polys) if verts and polys else None
    except Exception:
        t = None
    if static: _static_cache[ob.name] = t
    return t

statics = []
VL = {o.name for o in bpy.context.view_layer.objects}        # hidden instancing sources (train) are not in the view layer
for ob in bpy.data.objects:
    if ob.type != "MESH" or ignored(ob) or any(ob.name in o for o in OWN.values()) or ob.name not in VL: continue
    statics.append(ob)
print("CONTACT statics", len(statics))
flags = 0; checked = 0
for k, s in enumerate(S.SHOTS):
    if k < lo or k > hi: continue
    for f in sorted({s["f0"] + 1, (s["f0"] + s["f1"]) // 2, s["f1"] - 1}):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        live = [n for n in s.get("actors", {}) if n in ACT and not all(m.hide_render for m in ACT[n][1])]
        for n in live:
            rig, meshes = ACT[n]
            meshes = [m for m in meshes if not m.hide_render]
            if not meshes: continue
            pts = []
            for m in meshes:
                me = m.evaluated_get(dg)
                bb = [me.matrix_world @ V(c) for c in me.bound_box]; pts += bb
            zmin = min(p.z for p in pts)
            lo_v = V((min(p.x for p in pts), min(p.y for p in pts), zmin)); hi_v = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            # precise floor contact: lowest evaluated vertex of the shoe/leg meshes
            low = 1e9
            for m in meshes:
                me = m.evaluated_get(dg); mw = me.matrix_world; mesh = me.to_mesh()
                if len(mesh.vertices):
                    low = min(low, min((mw @ v.co).z for v in mesh.vertices))
                me.to_mesh_clear()
            gz = ground_z(s, n, f); checked += 1
            msgs = []
            if low < gz - 0.04: msgs.append("FLOOR sunk %.2f m" % (gz - low))
            elif low > gz + 0.05 and not any(k_.get("pose") in ("slip",) for k_ in s["actors"][n] if "pose" in k_): msgs.append("FLOOR floating %.2f m" % (low - gz))
            # overlaps with anything else near the actor
            near = []
            cands = statics + [m for o, (r_, ms) in ACT.items() if o != n and o in live for m in ms if not m.hide_render]
            for ob in cands:
                if ob.hide_render: continue
                obe = ob.evaluated_get(dg)
                bb = [obe.matrix_world @ V(c) for c in obe.bound_box]
                if max(p.x for p in bb) < lo_v.x or min(p.x for p in bb) > hi_v.x or max(p.y for p in bb) < lo_v.y or min(p.y for p in bb) > hi_v.y \
                   or max(p.z for p in bb) < lo_v.z + 0.06 or min(p.z for p in bb) > hi_v.z:
                    continue
                near.append(ob)
            if near:
                mine = [t for t in (bvh_of(m, dg) for m in meshes) if t]
                for ob in near:
                    t2 = bvh_of(ob, dg, static=(ob in statics and not ob.animation_data and not (ob.parent and ob.parent.animation_data)))
                    if not t2: continue
                    hits = sum(len(t1.overlap(t2)) for t1 in mine)
                    if hits > 6: msgs.append("HIT %s (%d tri pairs)" % (ob.name, hits))
            if msgs:
                flags += 1; print("CONTACT shot %3d f%-6d %-7s %s" % (k, f, n, "; ".join(msgs[:4])))
print("CONTACT DONE %d flags in %d actor-frames" % (flags, checked))
