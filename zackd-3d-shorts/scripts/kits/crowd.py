"""1,200 builders as instanced crowds (Geometry Nodes) on the Konark set.

    import crowd; crowd.load_src(); crowd.make("Crowd Gather", crowd.gather_points(1200))

Source meshes CR_<base>_<pose> come from crowd_bake.py (5 men x 3 colour sets x 6 poses). Each crowd is a point mesh
with attributes base / anim / pfix / phase / rotz / scl; the GN tree picks instance base*6 + pose, where pose cycles
mallet up / down every 7 frames when anim = 1 (MINE)."""
import bpy, bmesh, math, os, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_BLEND = os.path.join(HERE, "out", "crowd_src.blend")
NB, NP = 15, 6
LOD_M = 22.0
TEMPLE = dict(x0=-27.5, x1=27.5, y0=-17.5, y1=17.5)      # Meshy footprint + margin (konark_set MESHY)
STAIRS = dict(x0=26.0, x1=34.0, y0=-6.0, y1=6.0)
DECK = 5.6
TOP = Vector((-12.8, 0.0, 29.0))                          # where everybody looks at night: the crown


def load_src():
    if "CROWD_SRC" in bpy.data.collections:
        return bpy.data.collections["CROWD_SRC"]
    with bpy.data.libraries.load(SRC_BLEND, link=False) as (src, dst):
        dst.collections = ["CROWD_SRC"]
    col = dst.collections[0]
    bpy.context.scene.collection.children.link(col)
    lc = bpy.context.view_layer.layer_collection.children[col.name]
    lc.exclude = False
    col.hide_render = True                                    # sources never render themselves
    col.hide_viewport = True
    return col


def ground_z(x, y):
    """Court is flat at 0 up to x 50 (court box), then the beach falls -0.045 per m (konark_set terrain)."""
    return 0.0 if x < 50 else -(x - 40) * 0.045


def in_rect(x, y, r, pad=0.0):
    return r["x0"] - pad < x < r["x1"] + pad and r["y0"] - pad < y < r["y1"] + pad


def poisson(region, n, rmin, rnd, accept, tries=60000):
    pts = []
    grid = {}
    cell = rmin
    x0, x1, y0, y1 = region
    for _ in range(tries):
        if len(pts) >= n:
            break
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if not accept(x, y):
            continue
        gx, gy = int(x // cell), int(y // cell)
        ok = True
        for i in range(gx - 1, gx + 2):
            for j in range(gy - 1, gy + 2):
                for (px, py) in grid.get((i, j), ()):
                    if (px - x) ** 2 + (py - y) ** 2 < rmin * rmin:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            pts.append((x, y))
            grid.setdefault((gx, gy), []).append((x, y))
    return pts


def face(x, y, tx, ty, jitter, rnd):
    return math.atan2(ty - y, tx - x) + math.pi / 2 + rnd.uniform(-jitter, jitter)


def gather_points(n=1200, seed=3):
    """Night: everyone out on the court round the temple, packed toward the east front, looking up at the crown."""
    rnd = random.Random(seed)
    def acc(x, y):
        if in_rect(x, y, TEMPLE, 1.5) or in_rect(x, y, STAIRS, 0.5):
            return False
        # denser toward the east front: reject some far west points
        return not (x < -20 and rnd.random() < 0.75)
    pts = poisson((-36.0, 47.0, -36.0, 36.0), n, 0.82, rnd, acc)
    out = []
    for x, y in pts:
        out.append(dict(co=(x, y, ground_z(x, y)), base=rnd.randrange(NB), anim=0, pfix=3 if rnd.random() < 0.12 else 2,
                        phase=0.0, rotz=face(x, y, TOP.x, TOP.y, 0.25, rnd), scl=rnd.uniform(0.94, 1.06)))
    return out


def work_points(n=1200, seed=5):
    """Day: men carving the walls all round the base and on the deck (facing the stone), carriers bringing blocks from the
    west stone yard, a few on the stairs."""
    rnd = random.Random(seed)
    out = []
    # ring round the base, facing the wall
    ring = poisson((-31.0, 31.0, -21.0, 21.0), int(n * 0.38), 0.95, rnd,
                   lambda x, y: (not in_rect(x, y, TEMPLE, 0.6)) and in_rect(x, y, TEMPLE, 3.4) and not in_rect(x, y, STAIRS, 0.3))
    for x, y in ring:
        tx = min(max(x, TEMPLE["x0"]), TEMPLE["x1"]); ty = min(max(y, TEMPLE["y0"]), TEMPLE["y1"])
        out.append(dict(co=(x, y, 0.0), base=rnd.randrange(NB), anim=1, pfix=0, phase=rnd.uniform(0, 14),
                        rotz=face(x, y, tx, ty, 0.2, rnd), scl=rnd.uniform(0.94, 1.06)))
    # on the deck: carving the upper walls, facing the tower body (centre x -12.8)
    deck = poisson((-25.0, 25.0, -16.0, 16.0), int(n * 0.22), 1.0, rnd,
                   lambda x, y: abs(y) > 12.5 or x > 18 or x < -24)
    for x, y in deck:
        out.append(dict(co=(x, y, DECK), base=rnd.randrange(NB), anim=1, pfix=0, phase=rnd.uniform(0, 14),
                        rotz=face(x, y, -12.8 if x < 18 else -30, 0.0, 0.3, rnd), scl=rnd.uniform(0.94, 1.06)))
    # stone yard (west) carvers and carriers on the path to the temple
    yard = poisson((-80.0, -32.0, -45.0, 45.0), int(n * 0.28), 1.1, rnd, lambda x, y: True)
    for x, y in yard:
        carry = rnd.random() < 0.35
        out.append(dict(co=(x, y, 0.0), base=rnd.randrange(NB), anim=0 if carry else 1, pfix=4 if carry else 0,
                        phase=rnd.uniform(0, 14), rotz=face(x, y, 0, y * 0.4, 0.4, rnd) if carry else rnd.uniform(0, 6.28),
                        scl=rnd.uniform(0.94, 1.06)))
    # east court: rope teams and onlookers
    rest = n - len(out)
    east = poisson((34.0, 48.0, -40.0, 40.0), rest, 1.0, rnd, lambda x, y: not in_rect(x, y, STAIRS, 1.0))
    for x, y in east:
        out.append(dict(co=(x, y, ground_z(x, y)), base=rnd.randrange(NB), anim=1, pfix=0, phase=rnd.uniform(0, 14),
                        rotz=rnd.uniform(0, 6.28), scl=rnd.uniform(0.94, 1.06)))
    return out


def kneel_points(n=1200, seed=9, king=(30.0, 0.0), x0=36.0):
    """Dusk: rows kneeling on the east court and beach, facing the king at the top of the stairs."""
    rnd = random.Random(seed)
    pts = poisson((x0, x0 + 44.0, -46.0, 46.0), n, 0.95, rnd, lambda x, y: (x - king[0]) ** 2 + y * y > 64 and not in_rect(x, y, STAIRS, 0.5))
    return [dict(co=(x, y, ground_z(x, y)), base=rnd.randrange(NB), anim=0, pfix=5, phase=0.0,
                 rotz=face(x, y, king[0], king[1], 0.12, rnd), scl=rnd.uniform(0.94, 1.06)) for x, y in pts]


def gn_tree():
    if "Crowd GN" in bpy.data.node_groups:
        return bpy.data.node_groups["Crowd GN"]
    g = bpy.data.node_groups.new("Crowd GN", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = g.nodes, g.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")

    def attr(name, typ="FLOAT"):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = typ; a.inputs["Name"].default_value = name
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
    cyc = m("FLOORED_MODULO", m("FLOOR", m("DIVIDE", m("ADD", t.outputs["Frame"], attr("phase")), 7.0)), 2.0)
    an = attr("anim")
    p = m("ADD", m("MULTIPLY", an, cyc), m("MULTIPLY", m("SUBTRACT", 1.0, an), attr("pfix")))
    idx0 = m("ADD", m("MULTIPLY", attr("base"), float(NP)), p)
    # level of detail: far instances (beyond LOD_M from the camera) pick the decimated copies, which sort after the full ones
    oi = N.new("GeometryNodeObjectInfo"); oi.transform_space = "ORIGINAL"
    cam = bpy.context.scene.camera
    if cam:
        oi.inputs["Object"].default_value = cam
    pos = N.new("GeometryNodeInputPosition")
    dist = N.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"
    L.new(pos.outputs[0], dist.inputs[0]); L.new(oi.outputs["Location"], dist.inputs[1])
    far = m("GREATER_THAN", dist.outputs["Value"], LOD_M)
    idx = m("ADD", idx0, m("MULTIPLY", far, float(NB * NP)))
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = bpy.data.collections["CROWD_SRC"]
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    ci.transform_space = "ORIGINAL"
    iop = N.new("GeometryNodeInstanceOnPoints")
    L.new(gi.outputs["Geometry"], iop.inputs["Points"]); L.new(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True
    L.new(idx, iop.inputs["Instance Index"])
    rot = N.new("ShaderNodeCombineXYZ"); L.new(attr("rotz"), rot.inputs["Z"])
    L.new(rot.outputs[0], iop.inputs["Rotation"])
    L.new(attr("scl"), iop.inputs["Scale"])
    L.new(iop.outputs[0], go.inputs[0])
    return g


def make(name, pts, collection=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([p["co"] for p in pts], [], [])
    for key, typ in (("base", "FLOAT"), ("anim", "FLOAT"), ("pfix", "FLOAT"), ("phase", "FLOAT"), ("rotz", "FLOAT"), ("scl", "FLOAT")):
        a = me.attributes.new(key, typ, "POINT")
        a.data.foreach_set("value", [float(p[key]) for p in pts])
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    md = ob.modifiers.new("Crowd", "NODES"); md.node_group = gn_tree()
    print("CROWD %s: %d people" % (name, len(pts)))
    return ob
