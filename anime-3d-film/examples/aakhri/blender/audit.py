# audit.py - checks every shot of a built film blend without rendering:
#   occlusion: rays from the camera to each visible actor's head and chest; reports what blocks them
#   framing:   whether each actor's head projects inside the frame (with a margin) at the shot's middle frame
#   Blender -b out/film_test.blend --python audit.py -- [first_shot_index] [last]
import bpy, sys, os
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shots as S
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
lo = int(a[0]) if a else 0; hi = int(a[1]) if len(a) > 1 else len(S.SHOTS) - 1
sc = bpy.context.scene; cam = sc.camera
RIG = {}
for c in bpy.data.collections:
    if c.name.startswith("CH_"):
        r = [o for o in c.all_objects if o.type == "ARMATURE"]
        if r: RIG[c.name[3:]] = (r[0], {o.name for o in c.all_objects})
SKIP = ("rain", "fog", "haze", "Rain", "fog_wall", "floor_probe", "Key", "Rim")
def ray(dg, p0, p1, own):
    d = p1 - p0; L = d.length; d.normalize(); start = p0.copy(); hits = []
    for _ in range(6):
        ok, loc, nrm, idx, ob, mw = sc.ray_cast(dg, start, d, distance=L - (start - p0).length - 0.05)
        if not ok: return hits
        if ob.name in own: return hits
        if not any(ob.name.startswith(s) for s in SKIP) and not ob.hide_render:
            hits.append(ob.name); return hits
        start = loc + d * 0.02
    return hits
def line_of(f):
    for it in S.TL["items"]:
        if it["f0"] <= f <= it["f1"]: return it["id"]
    return "gap"
r0 = next(iter(RIG.values()))[0]; print("BONES", [b.name for b in r0.pose.bones if any(t in b.name for t in ("head", "spine", "wrist", "hand", "neck"))][:20])
bad = 0
ENTRIES = []
for k, s0 in enumerate(S.SHOTS):
    for (a_, b_, c_) in S.subcams(s0):
        e = dict(s0); e["f0"], e["f1"], e["cam"] = a_, b_, c_; ENTRIES.append((k, e))
print("AUDIT pieces", len(ENTRIES))
for k, s in ENTRIES:
    if k < lo or k > hi: continue
    f = (s["f0"] + s["f1"]) // 2; sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    cp = cam.matrix_world.translation.copy(); msgs = []
    for name in s.get("actors", {}):
        if name not in RIG: continue
        rig, own = RIG[name]
        if rig.hide_render or all(bpy.data.objects[o].hide_render for o in own if bpy.data.objects[o].type == "MESH"): continue
        for bone, tag in (("head", "head"), ("spine_fn", "chest"), ("spine.004", "chest")):
            pb = rig.pose.bones.get(bone)
            if not pb: continue
            p = rig.matrix_world @ ((pb.head + pb.tail) / 2)
            uv = world_to_camera_view(sc, cam, p)
            main = name == min(s["actors"], key=lambda nm: (V(RIG[nm][0].matrix_world.translation.xy) - V(s["cam"]["look"][:2])).length if nm in RIG else 1e9)
            if tag == "head" and main and s["cam"]["look"][2] > 1.0 and not s["cam"].get("track") and not (0.03 < uv.x < 0.97 and 0.03 < uv.y < 0.97 and uv.z > 0):
                msgs.append("%s head OUT of frame (%.2f, %.2f, z %.1f)" % (name, uv.x, uv.y, uv.z))
            if uv.z > 0 and 0 < uv.x < 1 and 0 < uv.y < 1:
                h = ray(dg, cp, p, own)
                if h: msgs.append("%s %s BLOCKED by %s" % (name, tag, h[0]))
            if tag == "chest": break
    if s.get("dog"):
        dg_ob = bpy.data.objects.get("dog_body")
        if dg_ob:
            p = dg_ob.matrix_world.translation + V((0, 0, 0.45)); uv = world_to_camera_view(sc, cam, p)
            if uv.z > 0 and 0 < uv.x < 1 and 0 < uv.y < 1:
                h = ray(dg, cp, p, {o.name for o in [dg_ob] + list(dg_ob.parent.children_recursive if dg_ob.parent else [])})
                if h: msgs.append("Kalu BLOCKED by %s" % h[0])
            else:
                msgs.append("Kalu OUT of frame")
    if msgs:
        bad += 1; print("AUDIT %3d %-16s f%d: %s" % (k, line_of(s["f0"]), f, "; ".join(msgs)))
print("AUDIT DONE %d of %d pieces flagged" % (bad, len(ENTRIES)))
