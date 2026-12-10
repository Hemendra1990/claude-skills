# train_set_check.py - the parked train (at TRAIN_STOP) against the set: platform, coping, canopy, footbridge, lamps
import bpy, sys, os
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shots as S
sc = bpy.context.scene
f = next(s["f0"] + 5 for s in S.SHOTS if s.get("train", {}).get("x0") == S.STOP and s["train"].get("x1") == S.STOP)
sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
t = bpy.data.objects["TRAIN"]; print("TSET frame", f, "train x", round(t.matrix_world.translation.x, 2))
tr = []
for inst in dg.object_instances:
    ob = inst.object
    if ob.type != "MESH": continue
    par = inst.parent.original if inst.is_instance and inst.parent else ob.original
    if not (par.name == "TRAIN" or par.parent and par.parent.name == "TRAIN" or (par.parent and par.parent.parent and par.parent.parent.name == "TRAIN")):
        continue
    me = ob.to_mesh() if not inst.is_instance else ob.data
    mw = inst.matrix_world.copy()
    verts = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
    if verts and polys: tr.append((par.name + "/" + ob.name, BVHTree.FromPolygons(verts, polys)))
print("TSET train meshes", len(tr))
names = ("platform", "platform_coping", "roof_1", "valance_1", "rafter", "bracket", "fob_", "lamp", "pillar", "end_ramp", "edge_line")
hits = {}
for o in bpy.data.objects:
    if o.type != "MESH" or o.hide_render or not o.name.startswith(names): continue
    oe = o.evaluated_get(dg); me2 = oe.to_mesh(); mw2 = oe.matrix_world
    t2 = BVHTree.FromPolygons([mw2 @ v.co for v in me2.vertices], [tuple(p.vertices) for p in me2.polygons]); oe.to_mesh_clear()
    for nm, t1 in tr:
        n = len(t1.overlap(t2))
        if n: hits[(o.name, nm.split("/")[0])] = hits.get((o.name, nm.split("/")[0]), 0) + n
for (a, b), n in sorted(hits.items(), key=lambda kv: -kv[1])[:25]: print("TSET HIT %-22s x %-18s %d" % (a, b, n))
print("TSET DONE", len(hits), "pairs")
