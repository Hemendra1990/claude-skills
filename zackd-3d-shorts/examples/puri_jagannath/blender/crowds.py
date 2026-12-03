"""Crowds for the Puri set: Geometry Nodes instancing of baked, approved cast meshes.

Sources (baked static meshes, feet at z 0, facing -Y):
  CROWD_SRC      ~/dharmapada-short/blender/out/crowd_src.blend   C0_<b>_<p> / C1_ (LOD): 15 sculptors x 6 poses
                 poses 0 mallet up, 1 mallet down, 2 look up, 3 point, 4 carry, 5 kneel
  CROWD_SRC_DEV  out/crowd_dev.blend                              D0_<b>_<p> / D1_: 21 devotees (7 people x 3 colour sets)
                 bases 0-2 Gatekeeper, 3-5 FlowerSeller, 6-8 OldWoman, 9-11 PotMan, 12-14 Boy, 15-17 VisitorM, 18-20 VisitorW
                 poses 0 relaxed, 1 look up hands at chest, 2 point up, 3 head turned up, 4 kneel, 5 stride
Point attributes: base, anim (1 = cycle poses a/b), pfix (fixed pose), phase, rotz, scl, vx, vy (m per frame: walkers),
show0/show1 (frame window the person exists in).
"""
import bpy, math, os, random
from mathutils import Vector

SRC = {
    "CROWD_SRC": (os.path.expanduser("~/dharmapada-short/blender/out/crowd_src.blend"), 15, 6),
    "CROWD_SRC_DEV": (os.path.expanduser("~/puri-jagannath-short/blender/out/crowd_dev.blend"), 21, 6),
    "CROWD_SRC_KURTA": (os.path.expanduser("~/puri-jagannath-short/blender/out/crowd_kurta.blend"), 12, 6),
}
HAVE_KURTA = os.path.isfile(SRC["CROWD_SRC_KURTA"][0])
LOD_M = 30.0
PERIOD_BASES = list(range(0, 15))            # devotees in period dress (no modern visitors)
TODAY_BASES = list(range(0, 21))


def load_src(colname):
    if colname in bpy.data.collections:
        return bpy.data.collections[colname]
    blend = SRC[colname][0]
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [colname]
    col = dst.collections[0]
    bpy.context.scene.collection.children.link(col)
    col.hide_render = True
    col.hide_viewport = True
    return col


def gn_tree(colname, cyc_a=0, cyc_b=1, cyc_len=7.0):
    name = "Crowd GN %s %d%d" % (colname, cyc_a, cyc_b)
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    _, NB, NP = SRC[colname]
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = g.nodes, g.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")

    def attr(nm):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = "FLOAT"; a.inputs["Name"].default_value = nm
        return a.outputs["Attribute"]

    def m(op, a, b=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    t = N.new("GeometryNodeInputSceneTime")
    fr = t.outputs["Frame"]
    cyc = m("FLOORED_MODULO", m("FLOOR", m("DIVIDE", m("ADD", fr, attr("phase")), cyc_len)), 2.0)
    pose_c = m("ADD", float(cyc_a), m("MULTIPLY", cyc, float(cyc_b - cyc_a)))
    an = attr("anim")
    p = m("ADD", m("MULTIPLY", an, pose_c), m("MULTIPLY", m("SUBTRACT", 1.0, an), attr("pfix")))
    idx0 = m("ADD", m("MULTIPLY", attr("base"), float(NP)), p)
    # walkers: offset by velocity * frame
    sp = N.new("GeometryNodeSetPosition")
    off = N.new("ShaderNodeCombineXYZ")
    L.new(m("MULTIPLY", attr("vx"), fr), off.inputs["X"]); L.new(m("MULTIPLY", attr("vy"), fr), off.inputs["Y"])
    L.new(gi.outputs["Geometry"], sp.inputs["Geometry"]); L.new(off.outputs[0], sp.inputs["Offset"])
    # existence window
    alive = m("MULTIPLY", m("GREATER_THAN", fr, m("SUBTRACT", attr("show0"), 0.5)), m("LESS_THAN", fr, m("ADD", attr("show1"), 0.5)))
    dele = N.new("GeometryNodeDeleteGeometry"); dele.domain = "POINT"
    L.new(sp.outputs[0], dele.inputs["Geometry"]); L.new(m("LESS_THAN", alive, 0.5), dele.inputs["Selection"])
    oi = N.new("GeometryNodeObjectInfo"); oi.transform_space = "ORIGINAL"
    if bpy.context.scene.camera:
        oi.inputs["Object"].default_value = bpy.context.scene.camera
    pos = N.new("GeometryNodeInputPosition")
    dist = N.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"
    L.new(pos.outputs[0], dist.inputs[0]); L.new(oi.outputs["Location"], dist.inputs[1])
    far = m("GREATER_THAN", dist.outputs["Value"], LOD_M)
    idx = m("ADD", idx0, m("MULTIPLY", far, float(NB * NP)))
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = bpy.data.collections[colname]
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    ci.transform_space = "ORIGINAL"
    iop = N.new("GeometryNodeInstanceOnPoints")
    L.new(dele.outputs[0], iop.inputs["Points"]); L.new(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True
    L.new(idx, iop.inputs["Instance Index"])
    rot = N.new("ShaderNodeCombineXYZ"); L.new(attr("rotz"), rot.inputs["Z"])
    L.new(rot.outputs[0], iop.inputs["Rotation"])
    L.new(attr("scl"), iop.inputs["Scale"])
    L.new(iop.outputs[0], go.inputs[0])
    return g


KEYS = ("base", "anim", "pfix", "phase", "rotz", "scl", "vx", "vy", "show0", "show1")


def person(co, base, pose=0, face_to=None, rotz=None, anim=0, phase=0, scl=1.0, v=(0, 0), show=(-1e6, 1e6), jitter=0.25, rnd=None):
    rnd = rnd or random
    if rotz is None:
        if face_to is not None:
            # rest pose faces -Y; rotate so -Y points at face_to
            dx, dy = face_to[0] - co[0], face_to[1] - co[1]
            rotz = math.atan2(dy, dx) + math.pi / 2
        else:
            rotz = rnd.uniform(0, 6.283)
        rotz += rnd.uniform(-jitter, jitter)
    return dict(co=co, base=base, anim=anim, pfix=pose, phase=phase, rotz=rotz, scl=scl, vx=v[0], vy=v[1], show0=show[0], show1=show[1])


def make(name, colname, pts, collection=None, cyc=(0, 1), cyc_len=7.0):
    load_src(colname)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p["co"] for p in pts], [], [])
    for key in KEYS:
        a = me.attributes.new(key, "FLOAT", "POINT")
        a.data.foreach_set("value", [float(p[key]) for p in pts])
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    md = ob.modifiers.new("Crowd", "NODES"); md.node_group = gn_tree(colname, cyc[0], cyc[1], cyc_len)
    print("CROWD %s: %d people" % (name, len(pts)))
    return ob


def poisson(region, n, rmin, rnd, accept, tries=80000):
    pts, grid = [], {}
    x0, x1, y0, y1 = region
    for _ in range(tries):
        if len(pts) >= n:
            break
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if not accept(x, y):
            continue
        gx, gy = int(x // rmin), int(y // rmin)
        if any((px - x) ** 2 + (py - y) ** 2 < rmin * rmin for i in range(gx - 1, gx + 2) for j in range(gy - 1, gy + 2)
               for (px, py) in grid.get((i, j), ())):
            continue
        pts.append((x, y)); grid.setdefault((gx, gy), []).append((x, y))
    return pts
