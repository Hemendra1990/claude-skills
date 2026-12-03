"""Main-world shots of the Puri short, keyed to the narration (voice_vs/words.json), one 30 fps timeline.

    blender -b out/set.blend --python main_shots.py -- [--stills 1,60,150 --pct 40] [--save out/main.blend] [--anim]

Renders frames 1-1013 and 1467-1563 (the macro set, built separately, renders 1014-1466) into ../frames/####.jpg.
Axes: X east, Y north, Z up. Vimana axis tk.VIM; Lion Gate x ~ +40; sea to the south (shore y -940).
"""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
sys.path.insert(0, HERE)
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import zd_compat as zc
import world_kit as wk
import temple_kit as tk
import town_kit as tw
import crowds as cr

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d

ROOT = os.path.expanduser("~/puri-jagannath-short")
FRAMES = os.path.join(ROOT, "frames")
wk.set_assets(os.path.join(ROOT, "assets"))
W = [w for w in json.load(open(os.path.join(ROOT, "voice_vs/words.json"))) if not w.get("tag")]
FPS = 30
V = tk.VIM
rnd = random.Random(1975)


def f(t):
    return 1 + int(round(t * FPS))


def wt(i):
    """frame of word i (0-based index into words.json)."""
    return f(W[i]["start"])


def word(text, nth=0):
    hits = [x for x in W if x["word"].strip(".,?!").lower() == text.lower()]
    return f(hits[nth]["start"])


LAST = f(W[-1]["end"]) + 1           # first frame after the last word
MACRO = (1014, 1466)                 # rendered by macro_set
sc = bpy.context.scene


# ---------------------------------------------------------------- helpers
def key(obj, path, frame, value, idx=None, interp="BEZIER"):
    if idx is None:
        setattr(obj, path, value) if not path.startswith('["') else obj.__setitem__(path[2:-2], value)
        obj.keyframe_insert(path, frame=frame)
    else:
        getattr(obj, path)[idx] = value
        obj.keyframe_insert(path, index=idx, frame=frame)


def set_interp(obj, interp="BEZIER", path=None):
    for fc in zc.fcurves(obj):
        if path and fc.data_path != path:
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def prop_keys(obj, prop, keys, interp="BEZIER"):
    for fr, v in keys:
        obj[prop] = v
        obj.keyframe_insert('["%s"]' % prop, frame=fr)
    for fc in zc.fcurves(obj):
        if fc.data_path == '["%s"]' % prop:
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def socket_keys(sock, keys):
    for fr, v in keys:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=fr)


# ---------------------------------------------------------------- plaster, scaffold
ctl = bpy.data.objects["Plaster Ctl"]
shell = bpy.data.objects["T Plaster Shell"]
TOPZ = 46.0
# reveal front (world z, plaster below it): hook sweep, centuries of coats, white era, 1975 chipping, stop, today
FRONT = [
    (1, 60.0), (word("archaeologists"), 52.0), (word("off") + 4, -3.0),            # hook: chip it all off
    (word("over") - 2, -3.0),                                                       # stone, as built
    (word("coat") + 4, 8.0), (word("after") + 6, 8.0), (word("coat", 1) + 8, 20.0), (word("of") + 6, 20.0),
    (word("lime") + 10, 34.0), (word("went") + 8, 34.0), (word("shield") + 6, 52.0),   # coat after coat goes on
    (word("scaffolding") + 30, 52.0), (word("chipping") + 2, 47.0), (word("away") + 12, 41.0),
    (word("court") + 4, 38.0), (word("stopped") + 2, 37.0),                         # court: work stops
    (MACRO[0] - 1, 37.0),
    (MACRO[1] + 1, -3.0), (LAST + 200, -3.0),                                       # today: bare stone
]
prop_keys(ctl, "front", FRONT)
# scaffold grows bottom-up on "scaffolding went up", gone after the macro part (today)
ctl["scaf"] = -5.0
SCAF = [(1, -5.0), (word("scaffolding") - 4, -5.0), (word("up") + 6, 50.0), (MACRO[0] - 1, 50.0), (MACRO[1] + 1, -5.0)]
prop_keys(ctl, "scaf", SCAF, "LINEAR")


def height_cut(mat, prop, below=True):
    """Dithered alpha: show the surface only below ctl[prop] (scaffold growing up)."""
    try:
        mat.surface_render_method = "DITHERED"
    except Exception:
        pass
    nt = mat.node_tree
    p = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    val = nt.nodes.new("ShaderNodeValue")
    d = val.outputs[0].driver_add("default_value")
    var = d.driver.variables.new(); var.name = "v"; var.type = "SINGLE_PROP"
    var.targets[0].id_type = "OBJECT"; var.targets[0].id = ctl; var.targets[0].data_path = '["%s"]' % prop
    d.driver.expression = "v"
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"
    nt.links.new(sep.outputs["Z"], lt.inputs[0]); nt.links.new(val.outputs[0], lt.inputs[1])
    nt.links.new(lt.outputs[0], p.inputs["Alpha"])


for nm in ("T Scaffold", "T Planks"):
    ob = bpy.data.objects[nm]
    m = ob.data.materials[0].copy(); ob.data.materials[0] = m
    height_cut(m, "scaf")


# ---------------------------------------------------------------- falling plaster chunks (deterministic GN)
def front_frame_curve():
    fc = [c for c in zc.fcurves(ctl) if c.data_path == '["front"]'][0]
    frames = np.arange(1, LAST + 60)
    vals = np.array([fc.evaluate(int(x)) for x in frames])
    return frames, vals


def debris(name, sector=None, n=2600, life=55, seed=11, lo=-1e9, hi=1e9):
    """Chunks leave the shell where the front passes downward (only between frames lo..hi), fall with gravity."""
    rr = np.random.default_rng(seed)
    me = shell.data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:-1]
    nr = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)[:-1]
    frames, vals = front_frame_curve()
    pts = []
    tries = 0
    while len(pts) < n and tries < n * 30:
        tries += 1
        i = rr.integers(len(co))
        p, nn = co[i], nr[i]
        ang = math.degrees(math.atan2(p[1] - V.y, p[0] - V.x))
        if sector and not (sector[0] <= ang <= sector[1]):
            continue
        z = p[2] + rr.uniform(-0.3, 0.3)
        # frames where the front crosses z going down
        down = np.nonzero((vals[:-1] > z) & (vals[1:] <= z) & (frames[:-1] >= lo) & (frames[:-1] <= hi))[0]
        if len(down) == 0:
            continue
        b = float(frames[down[0]]) + rr.uniform(-2, 2)
        v = nn * rr.uniform(0.02, 0.07) + np.array([0, 0, rr.uniform(0.0, 0.03)])
        pts.append((p + nn * 0.2, b, v, rr.uniform(0.35, 1.0), rr.uniform(-0.3, 0.3)))
    pm = bpy.data.meshes.new(name)
    pm.from_pydata([tuple(p[0]) for p in pts], [], [])
    for k, getter in (("birth", lambda q: q[1]), ("vx", lambda q: q[2][0]), ("vy", lambda q: q[2][1]), ("vz", lambda q: q[2][2]),
                      ("size", lambda q: q[3]), ("spin", lambda q: q[4])):
        a = pm.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", [float(getter(q)) for q in pts])
    ob = bpy.data.objects.new(name, pm); sc.collection.objects.link(ob)
    g = bpy.data.node_groups.new(name + " GN", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = g.nodes, g.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    def at(nm):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = "FLOAT"; a.inputs["Name"].default_value = nm
        return a.outputs["Attribute"]
    def mth(op, a, b=None):
        nd = N.new("ShaderNodeMath"); nd.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): nd.inputs[i].default_value = v
            else: L.new(v, nd.inputs[i])
        return nd.outputs[0]
    t = mth("SUBTRACT", N.new("GeometryNodeInputSceneTime").outputs["Frame"], at("birth"))
    gz = -9.81 / FPS / FPS
    dz = mth("ADD", mth("MULTIPLY", at("vz"), t), mth("MULTIPLY", 0.5 * gz, mth("MULTIPLY", t, t)))
    off = N.new("ShaderNodeCombineXYZ")
    L.new(mth("MULTIPLY", at("vx"), t), off.inputs["X"]); L.new(mth("MULTIPLY", at("vy"), t), off.inputs["Y"]); L.new(dz, off.inputs["Z"])
    sp = N.new("GeometryNodeSetPosition"); L.new(gi.outputs[0], sp.inputs["Geometry"]); L.new(off.outputs[0], sp.inputs["Offset"])
    pos = N.new("GeometryNodeInputPosition"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sep.inputs[0])
    dead = mth("MAXIMUM", mth("MAXIMUM", mth("LESS_THAN", t, 0.0), mth("GREATER_THAN", t, float(life))), mth("LESS_THAN", sep.outputs["Z"], 0.3))
    de = N.new("GeometryNodeDeleteGeometry"); de.domain = "POINT"
    L.new(sp.outputs[0], de.inputs["Geometry"]); L.new(dead, de.inputs["Selection"])
    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 0.22; ico.inputs["Subdivisions"].default_value = 1
    iop = N.new("GeometryNodeInstanceOnPoints"); L.new(de.outputs[0], iop.inputs["Points"]); L.new(ico.outputs[0], iop.inputs["Instance"])
    sc3 = N.new("ShaderNodeCombineXYZ")
    sz = at("size")
    L.new(sz, sc3.inputs["X"]); L.new(mth("MULTIPLY", sz, 0.55), sc3.inputs["Y"]); L.new(mth("MULTIPLY", sz, 0.8), sc3.inputs["Z"])
    L.new(sc3.outputs[0], iop.inputs["Scale"])
    rot = N.new("ShaderNodeCombineXYZ")
    L.new(mth("MULTIPLY", at("spin"), t), rot.inputs["X"]); L.new(mth("MULTIPLY", at("spin"), mth("MULTIPLY", t, 0.7)), rot.inputs["Y"])
    L.new(rot.outputs[0], iop.inputs["Rotation"])
    smat = N.new("GeometryNodeSetMaterial")
    cm = wk.photo("T Plaster Chunk", "white_rough_plaster", 0.6, "#EDE6DA", bump=0.8)
    smat.inputs["Material"].default_value = cm
    L.new(iop.outputs[0], smat.inputs["Geometry"]); L.new(smat.outputs[0], go.inputs[0])
    ob.modifiers.new("Debris", "NODES").node_group = g
    print("DEBRIS %s: %d chunks" % (name, len(pts)))
    return ob


# ---------------------------------------------------------------- crowds and masons
CRW = bpy.data.collections.new("CROWDS"); sc.collection.children.link(CRW)


def masons():
    pts = []
    lo_z, hi_z = 27.0, 46.0
    show = (word("scaffolding") + 26, word("stopped") + 2)
    zs = np.arange(3.0, 46.01, 2.0)
    decks = [z for k, z in enumerate(zs) if k % 2 == 1 and lo_z <= z <= hi_z]
    for z in decks:
        for a in np.arange(-125.0, -15.0, rnd.uniform(14, 20)):
            if rnd.random() < 0.35:
                continue
            a2 = a + rnd.uniform(-3, 3)
            r = tk.shell_radius(shell, z, a2) + 1.6 - 0.45
            x, y = V.x + r * math.cos(math.radians(a2)), V.y + r * math.sin(math.radians(a2))
            pts.append(cr.person((x, y, z + 0.12), base=rnd.randrange(15), anim=1, phase=rnd.uniform(0, 14),
                                 face_to=(V.x, V.y), jitter=0.2, show=show, rnd=rnd))
    return cr.make("Masons 1975", "CROWD_SRC", pts, CRW, cyc=(0, 1), cyc_len=6.0)


def street_crowd(name, bases, show, n_danda=260, n_ring=120, n_fore=90, walkers=60, seed=5, look_at=None, poses=(0, 1, 3, 5)):
    r_ = random.Random(seed)
    pts = []
    x0, x1, y0, y1 = tw.COMP
    def pose_for(b):
        p = r_.choice(poses)
        if p == 2 and b in (3, 4, 5, 9, 10, 11):     # basket / pot carriers do not point
            p = 1
        return p
    # Bada Danda: denser near the gate
    for (x, y) in cr.poisson((x1 + 33, 420, -tw.DANDA_HW + 1, tw.DANDA_HW - 1), n_danda, 1.4, r_,
                             lambda x, y: r_.random() < math.exp(-(x - x1) / 160.0)):
        b = r_.choice(bases)
        pts.append(cr.person((x, y, 0.06), b, pose_for(b), face_to=look_at or (x1, 0), jitter=0.9, show=show, rnd=r_))
    # forecourt in front of the Lion Gate
    for (x, y) in cr.poisson((x1 + 2, x1 + 30, -18, 18), n_fore, 1.2, r_, lambda x, y: True):
        b = r_.choice(bases)
        pts.append(cr.person((x, y, 0.06), b, pose_for(b), face_to=look_at or (x1 - 5, 0), jitter=0.6, show=show, rnd=r_))
    # ring street (south and north sides)
    for (x, y) in cr.poisson((x0 - 12, x1 + 12, y0 - 13, y0 - 2), n_ring // 2, 1.3, r_, lambda x, y: not (V.x - 25 < x < V.x + 29 and y < -38)) + \
                  cr.poisson((x0 - 12, x1 + 12, y1 + 2, y1 + 13), n_ring // 2, 1.3, r_, lambda x, y: True):
        b = r_.choice(bases)
        pts.append(cr.person((x, y, 0.05), b, pose_for(b), face_to=look_at or (V.x, V.y), jitter=0.8, show=show, rnd=r_))
    # walkers along the Danda (stride pose gliding; far enough that feet do not read)
    for k in range(walkers):
        x, y = r_.uniform(x1 + 40, 380), r_.uniform(-tw.DANDA_HW + 2, tw.DANDA_HW - 2)
        sgn = r_.choice((-1, 1))
        sp = r_.uniform(0.035, 0.05)
        b = r_.choice(bases)
        pts.append(cr.person((x, y, 0.06), b, 5, rotz=(math.pi / 2 if sgn > 0 else -math.pi / 2), jitter=0.05,
                             v=(sgn * sp, 0.0), show=show, rnd=r_))
    return make_mixed(name, pts, r_)


KURTA_SHARE = 0.38


def make_mixed(name, pts, r_, share=KURTA_SHARE):
    """Split a crowd: about `share` of the people become Odia men in dhoti + kurta (CROWD_SRC_KURTA, 12 bases)."""
    if not cr.HAVE_KURTA:
        return cr.make(name, "CROWD_SRC_DEV", pts, CRW)
    dev, kur = [], []
    for p in pts:
        if r_.random() < share:
            q = dict(p); q["base"] = r_.randrange(12)
            if q["pfix"] == 2:                    # pointing up stays rare
                q["pfix"] = 1
            kur.append(q)
        else:
            dev.append(p)
    cr.make(name + " Kurta", "CROWD_SRC_KURTA", kur, CRW)
    return cr.make(name, "CROWD_SRC_DEV", dev, CRW)


def onlookers_1975():
    r_ = random.Random(77)
    show = (word("some") - 6, MACRO[0] - 1)
    pts = []
    for (x, y) in cr.poisson((V.x - 26, V.x + 30, -66, -40), 110, 1.1, r_, lambda x, y: math.hypot(x - HERO[0], y - HERO[1]) > 2.2 and y > -64):
        b = r_.choice(range(15))
        p = r_.choice((1, 1, 3, 2))
        if p == 2 and b in (3, 4, 5, 9, 10, 11):
            p = 1
        pts.append(cr.person((x, y, 0.05), b, p, face_to=(V.x, V.y), jitter=0.35, show=show, rnd=r_))
    hero_rig(show)
    return make_mixed("Onlookers 1975", pts, r_, share=0.5)


def hero_rig(show):
    """The older woman who carries "So why strip a holy temple at all?": the full-detail approved Lingaraj rig (the
    decimated crowd bake turned her hair bun into a grey blob at 1.5 m), posed looking up, hands at the chest."""
    blend = os.path.expanduser("~/lingaraj-short/blender/out/chars.blend")
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = ["CH_OldWoman"]
    c = dst.collections[0]
    sc.collection.children.link(c)
    rig = bpy.data.objects["OldWoman.rig"]
    sys.path.insert(0, os.path.join(HERE, "crowd"))
    import poses
    poses.reset(rig)
    poses.relaxed(rig, out=7.0, bend=12.0, legs=0.5)
    poses.spine(rig, fwd=-6.0)
    poses.head(rig, nod=-32.0)
    for sd in ("L", "R"):
        poses.arm(rig, sd, (0.12, -0.30, -0.94), (-0.55, -0.70, 0.45), palm=(0, 1, 0))
        poses.curl(rig, sd, 45, thumb=20)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    zmin = 1e9
    for o in c.objects:
        if o.type == "MESH" and not o.hide_render:
            ev = o.evaluated_get(dg)
            for v in ev.data.vertices:
                zmin = min(zmin, (o.matrix_world @ v.co).z)
    rig.location = (HERO[0], HERO[1], 0.05 - zmin)
    rig.rotation_euler = (0, 0, math.radians(185))
    for o in [rig] + list(c.objects):
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False; o.keyframe_insert("hide_render", frame=int(show[0]))
        o.hide_render = True; o.keyframe_insert("hide_render", frame=int(show[1]) + 1)
        for fc in zc.fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    print("HERO rig placed, feet lift %.3f" % -zmin)


# ---------------------------------------------------------------- ships
SHIP_MID = 556          # the frame the sea framing was composed for


def ships():
    """Ships sail WEST along the coast (their bows point -x in this file); positions at SHIP_MID unchanged."""
    out = {}
    for nm, vx in (("SHIP Dutch_Ship_Large_01", 0.12), ("SHIP Dutch_Ship_Large_02", 0.10), ("SHIP Dutch_Ship_Medium", 0.11)):
        s = bpy.data.objects.get(nm)
        if s is None:
            continue
        x0 = s.location.x + 2 * vx * SHIP_MID
        fx = s.driver_add("location", 0); fx.driver.expression = "%.2f-frame*%.3f" % (x0, vx)
        out[nm] = (x0, vx, s.location.y)
        fz = s.driver_add("location", 2); fz.driver.expression = "0.35*sin(frame*0.09+%d)-1.7" % len(nm)
        fr = s.driver_add("rotation_euler", 0); fr.driver.expression = "0.035*sin(frame*0.07+%d)" % len(nm)
        fp = s.driver_add("rotation_euler", 1); fp.driver.expression = "0.02*sin(frame*0.11+%d)" % (len(nm) * 3)
    for nm, (x0, vx, y0) in out.items():
        add_wake(x0, vx, y0, nm)
    return out


def add_wake(x0, vx, y0, nm, half=15.5, beam=4.4):
    """Foam on the water round a ship sailing -x: bow wave, hull wash and a Kelvin V trailing behind (+x side)."""
    for mname in ("S Bay of Bengal", "S Bay of Bengal Far"):
        m = bpy.data.materials.get(mname)
        if m is None:
            continue
        nt = m.node_tree; N, L = nt.nodes, nt.links
        mins = [n for n in N if n.type == "MATH" and n.operation == "MINIMUM" and n.label != "wake"]
        if not mins:
            continue
        fmin = mins[0]
        outs = [l.to_socket for l in fmin.outputs[0].links]
        def mth(op, a, b=None):
            n = N.new("ShaderNodeMath"); n.operation = op; n.label = "wake"
            for i, v in enumerate((a, b)):
                if v is None: continue
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: L.new(v, n.inputs[i])
            return n.outputs[0]
        def sstep(e0, e1, x):
            r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.clamp = True
            r.inputs["From Min"].default_value = e0; r.inputs["From Max"].default_value = e1; L.new(x, r.inputs["Value"])
            return r.outputs["Result"]
        geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
        sx = N.new("ShaderNodeValue"); sx.label = "wake"; sx.outputs[0].driver_add("default_value").driver.expression = "%.2f-frame*%.3f" % (x0, vx)
        dx = mth("SUBTRACT", sep.outputs["X"], sx.outputs[0])         # > 0 behind the stern
        ady = mth("ABSOLUTE", mth("SUBTRACT", sep.outputs["Y"], y0))
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.8; nz.inputs["Detail"].default_value = 8
        L.new(geo.outputs["Position"], nz.inputs["Vector"])
        brk = mth("MULTIPLY", mth("SUBTRACT", nz.outputs["Fac"], 0.3), 2.5)
        hull = mth("MULTIPLY", sstep(beam + 2.6, beam + 0.3, ady), sstep(half + 4, half - 2, mth("ABSOLUTE", dx)))
        bow = mth("MULTIPLY", sstep(-half - 7, -half + 1, dx), sstep(-half + 1, -half - 7, mth("MULTIPLY", dx, 1.0)))
        bow = mth("MULTIPLY", mth("MULTIPLY", sstep(-half - 8, -half - 1, dx), sstep(-half + 3, -half - 1, dx)), sstep(beam + 5, beam, ady))
        back = mth("SUBTRACT", dx, half)                              # metres behind the stern
        arm = mth("ABSOLUTE", mth("SUBTRACT", ady, mth("ADD", beam * 0.6, mth("MULTIPLY", back, 0.36))))
        kel = mth("MULTIPLY", mth("MULTIPLY", sstep(3.2, 0.6, arm), sstep(0.0, 6.0, back)), sstep(170.0, 30.0, back))
        cen = mth("MULTIPLY", mth("MULTIPLY", sstep(beam + 1.5, 0.5, ady), sstep(-2.0, 4.0, back)), sstep(110.0, 10.0, back))
        wake = mth("MAXIMUM", mth("MAXIMUM", hull, bow), mth("MAXIMUM", kel, mth("MULTIPLY", cen, 0.8)))
        wake = mth("MULTIPLY", wake, mth("MINIMUM", mth("MAXIMUM", brk, 0.0), 1.0))
        tot = mth("MINIMUM", mth("MAXIMUM", fmin.outputs[0], wake), 1.0)
        for sock in outs:
            L.new(tot, sock)


# ---------------------------------------------------------------- light, sky, rain
sun = bpy.data.objects["Sun"]
WT = sc.world.node_tree
MAP = [n for n in WT.nodes if n.type == "MAPPING"][0]
RNG = [n for n in WT.nodes if n.type == "MAP_RANGE"][0]          # To Min = sky light on the scene, To Max = seen sky


def sun_at(frame, elev, azim, energy, color):
    a, e = math.radians(azim), math.radians(elev)
    to_sun = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
    sun.keyframe_insert("rotation_euler", frame=frame)
    sun.data.energy = energy; sun.data.keyframe_insert("energy", frame=frame)
    sun.data.color = color; sun.data.keyframe_insert("color", frame=frame)


# user 2026-11-17: "very warm" -> neutral daylight (was GOLD 1.0/0.80/0.60 at 13-17 deg, orange everything)
GOLD = (1.0, 0.94, 0.86)          # morning: a touch warm only
DAY = (1.0, 0.97, 0.93)
GREY = (0.84, 0.89, 1.0)
LIGHT = [  # frame, elev, azim, energy, colour, sky light, sky seen, hdri rot
    (1, 30, 108, 5.0, GOLD, 0.56, 1.0, 0.0),
    (word("over") - 1, 30, 108, 5.0, GOLD, 0.56, 1.0, 0.0),
    (word("salty") - 1, 38, 200, 4.8, DAY, 0.56, 1.0, 95.0),     # time-lapse during "coat after coat"
    (word("salty"), 28, 118, 5.0, GOLD, 0.54, 1.0, 20.0),        # sea: clear morning (cut)
    (word("even") - 1, 28, 118, 5.0, GOLD, 0.54, 1.0, 20.0),
    (word("even"), 48, 150, 3.6, (1.0, 0.98, 0.96), 0.60, 0.95, 40.0),   # "plain": flat high light (cut)
    (word("then", 1) - 1, 48, 150, 3.6, (1.0, 0.98, 0.96), 0.60, 0.95, 40.0),
    (word("then", 1), 34, 135, 4.8, DAY, 0.56, 1.0, 40.0),       # 1975 bright day
    (word("stopped") - 2, 34, 135, 4.8, DAY, 0.56, 1.0, 40.0),
    (word("seven") + 2, 22, 210, 1.2, GREY, 0.34, 0.62, 160.0),  # seven years: clouds race, monsoon greys
    (MACRO[0] - 1, 25, 200, 1.6, GREY, 0.36, 0.70, 175.0),
    (MACRO[1] + 1, 26, 100, 5.2, (1.0, 0.93, 0.84), 0.54, 1.0, 10.0),    # today: clear morning from the east
    (LAST + 120, 25, 102, 5.2, (1.0, 0.93, 0.84), 0.54, 1.0, 14.0),
]


HSV = [n for n in WT.nodes if n.type == "HUE_SAT"][0]


def key_light():
    for fr, sat in ((1, 1.0), (word("seven") - 2, 1.0), (word("seven") + 10, 0.25), (MACRO[0] - 1, 0.3), (MACRO[1] + 1, 1.0)):
        HSV.inputs["Saturation"].default_value = sat; HSV.inputs["Saturation"].keyframe_insert("default_value", frame=fr)
    for fr, el, az, en, colr, lit, seen, rot in LIGHT:
        sun_at(fr, el, az, en, colr)
        RNG.inputs["To Min"].default_value = lit; RNG.inputs["To Min"].keyframe_insert("default_value", frame=fr)
        RNG.inputs["To Max"].default_value = seen; RNG.inputs["To Max"].keyframe_insert("default_value", frame=fr)
        MAP.inputs["Rotation"].default_value[2] = math.radians(rot); MAP.inputs["Rotation"].keyframe_insert("default_value", index=2, frame=fr)
    # hard switches at cuts: constant interpolation on the key just before each cut
    cuts = {word("salty") - 1, word("even") - 1, word("then", 1) - 1, MACRO[0] - 1}
    for idb in (sun, sun.data, WT):
        for fc in zc.fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT" if int(round(kp.co.x)) in cuts else "LINEAR"


def rain(cam):
    me = bpy.data.meshes.new("rain_src"); ob = bpy.data.objects.new("Rain", me); sc.collection.objects.link(ob)
    gn = bpy.data.node_groups.new("Rain GN", "GeometryNodeTree")
    gn.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gn.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g, gl = gn.nodes, gn.links
    out = g.new("NodeGroupOutput")
    box = (60, 60, 40)
    cube = g.new("GeometryNodeMeshCube"); cube.inputs["Size"].default_value = box
    m2v = g.new("GeometryNodeMeshToVolume"); gl.new(cube.outputs["Mesh"], m2v.inputs["Mesh"])
    dist = g.new("GeometryNodeDistributePointsInVolume"); dist.inputs["Density"].default_value = 0.06
    gl.new(m2v.outputs["Volume"], dist.inputs["Volume"])
    pos = g.new("GeometryNodeInputPosition"); sep = g.new("ShaderNodeSeparateXYZ"); gl.new(pos.outputs[0], sep.inputs[0])
    tm = g.new("GeometryNodeInputSceneTime")
    fall = g.new("ShaderNodeMath"); fall.operation = "MULTIPLY"; fall.inputs[1].default_value = -1.1; gl.new(tm.outputs["Frame"], fall.inputs[0])
    addz = g.new("ShaderNodeMath"); addz.operation = "ADD"; gl.new(sep.outputs["Z"], addz.inputs[0]); gl.new(fall.outputs[0], addz.inputs[1])
    wrap = g.new("ShaderNodeMath"); wrap.operation = "WRAP"; wrap.inputs[1].default_value = box[2] / 2; wrap.inputs[2].default_value = -box[2] / 2
    gl.new(addz.outputs[0], wrap.inputs[0])
    comb = g.new("ShaderNodeCombineXYZ"); gl.new(sep.outputs["X"], comb.inputs["X"]); gl.new(sep.outputs["Y"], comb.inputs["Y"]); gl.new(wrap.outputs[0], comb.inputs["Z"])
    setp = g.new("GeometryNodeSetPosition"); gl.new(dist.outputs["Points"], setp.inputs["Geometry"]); gl.new(comb.outputs[0], setp.inputs["Position"])
    # no streaks right at the lens (they read as white bars across the frame)
    pos2 = g.new("GeometryNodeInputPosition"); ln = g.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; gl.new(pos2.outputs[0], ln.inputs[0])
    near = g.new("ShaderNodeMath"); near.operation = "LESS_THAN"; near.inputs[1].default_value = 4.5; gl.new(ln.outputs["Value"], near.inputs[0])
    dl = g.new("GeometryNodeDeleteGeometry"); dl.domain = "POINT"; gl.new(setp.outputs[0], dl.inputs["Geometry"]); gl.new(near.outputs[0], dl.inputs["Selection"])
    setp = dl
    streak = g.new("GeometryNodeMeshCylinder"); streak.inputs["Vertices"].default_value = 3
    streak.inputs["Radius"].default_value = 0.012; streak.inputs["Depth"].default_value = 1.1
    inst = g.new("GeometryNodeInstanceOnPoints"); gl.new(setp.outputs[0], inst.inputs["Points"]); gl.new(streak.outputs["Mesh"], inst.inputs["Instance"])
    streak.inputs["Radius"].default_value = 0.008
    rot = g.new("ShaderNodeCombineXYZ"); rot.inputs["X"].default_value = math.radians(10); gl.new(rot.outputs[0], inst.inputs["Rotation"])
    rm = bpy.data.materials.new("Rain Streak"); rm.use_nodes = True
    rn = rm.node_tree.nodes; rn.remove(rn["Principled BSDF"])
    tr = rn.new("ShaderNodeBsdfTransparent"); em = rn.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.75, 0.82, 0.95, 1)
    em.inputs["Strength"].default_value = 0.6
    mx = rn.new("ShaderNodeMixShader")
    rm.node_tree.links.new(tr.outputs[0], mx.inputs[1]); rm.node_tree.links.new(em.outputs[0], mx.inputs[2])
    rm.node_tree.links.new(mx.outputs[0], rn["Material Output"].inputs[0])
    socket_keys(mx.inputs[0], [(1, 0.0), (word("seven") - 4, 0.0), (word("seven") + 6, 0.32), (MACRO[0] - 8, 0.32), (MACRO[0] - 1, 0.0)])
    try:
        rm.surface_render_method = "BLENDED"
    except AttributeError:
        pass
    sm = g.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = rm
    gl.new(inst.outputs[0], sm.inputs["Geometry"]); gl.new(sm.outputs[0], out.inputs[0])
    ob.modifiers.new("Rain", "NODES").node_group = gn
    ob.visible_shadow = False
    c = ob.constraints.new("COPY_LOCATION"); c.target = cam
    # only render while it rains (saves GN time elsewhere)
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1)
    ob.hide_render = False; ob.keyframe_insert("hide_render", frame=word("seven") - 4)
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=MACRO[0])
    return ob


# ---------------------------------------------------------------- camera
T = lambda z=0.0: (V.x, V.y, z)
GATE = (40.0, 0.0)
HERO = (V.x + 3.0, -55.0)            # the devotee whose face carries "So why strip a holy temple at all?"
SHIP = bpy.data.objects.get("SHIP Dutch_Ship_Large_01")


def cam_keys():
    s = word
    K = [
        # L0 hook: aerial SE, hold ~2 s (drift), then push in while the plaster is chipped off
        (1, (125, 135, 78), (-18, -8, 28)),
        (62, (119, 129, 75), (-19, -8, 29)),
        (s("chip") + 16, (55, 72, 52), (V.x, V.y, 30)),
        # L1 "This is the Jagannath temple in Puri" -> over the Bada Danda to the Lion Gate, crowd below
        (s("this", 1) + 4, (66, 46, 40), (V.x + 20, V.y, 26)),
        (s("odisha") + 4, (128, -8, 19), (38, 0, 15)),
        (s("main") + 2, (100, -8, 17), (30, -2, 24)),
        # crane over the gate and the halls, up the tower to the Neelachakra on "65 metres"
        (s("century") + 2, (42, -26, 34), (V.x, V.y, 44)),
        (s("65") + 2, (-6, -26, 60), (V.x, V.y, 64)),
        (s("over") - 2, (-12, -21, 67), (V.x, V.y, 66)),
        # L2 coats of lime: orbit south and out while the plaster climbs; end looking south to the sea
        (s("coat") + 2, (8, 4, 58), (V.x, V.y, 38)),
        (s("lime") + 2, (2, 42, 52), (V.x, V.y, 34)),
        (s("shield"), (-14, 82, 58), (V.x, V.y - 20, 28)),
        (s("salty") - 1, (-30, 128, 74), (V.x, V.y - 60, 16)),
        # "salty sea wind" (cut): in the surf, breakers rolling to the beach, boats, palms, the white tower beyond;
        # then one pull-back over the waves out to sea to the Dutch ship (L3)
        (s("salty"), (-150, -962, 2.4), (-60, -10, 30)),
        (s("sailors"), (-205, -1060, 3.6), (-80, -60, 28)),
        (s("steered"), (-330, -1270, 4.4), (-170, -650, 24)),
        (s("pagoda") + 6, (-410, -1390, 5.0), (-185, -700, 23)),
        (s("even") - 1, (-416, -1398, 5.2), (-186, -700, 23)),
        # L4 plain (cut): slow rise along the smooth white plaster
        (s("even"), (V.x - 46, V.y - 48, 24), (V.x, V.y, 29)),
        (s("then", 1) - 1, (V.x - 62, V.y - 20, 30), (V.x, V.y, 33)),
        # L5 1975 (cut): scaffold goes up, masons; rise alongside
        (s("then", 1), (V.x + 34, V.y - 44, 14), (V.x, V.y, 24)),
        (s("workers"), (V.x + 24, V.y - 34, 30), (V.x, V.y, 36)),
        (s("away") + 8, (V.x + 20, V.y - 28, 40), (V.x, V.y, 40)),
        # L6 court / seven years: down to the street behind the onlookers, looking up
        (s("court") + 6, (V.x + 12, V.y - 70, 4.0), (V.x, V.y, 30)),
        (s("seven") + 10, (HERO[0] + 0.9, HERO[1] - 1.7, 1.75), (V.x, V.y, 34)),
        # L7 "So why strip a holy temple": orbit from over her shoulder round to her face (3/4), looking up in the rain
        (s("so") + 4, (HERO[0] + 1.7, HERO[1] - 0.4, 1.62), (HERO[0] - 0.4, HERO[1] + 2.0, 2.6)),
        (s("so") + 30, (HERO[0] + 1.45, HERO[1] + 1.1, 1.52), (HERO[0], HERO[1] + 0.15, 1.56)),
        (MACRO[0] - 1, (HERO[0] + 1.2, HERO[1] + 1.35, 1.5), (HERO[0], HERO[1], 1.52)),
        # L12 today (cut): golden evening, rise and pull back into the aerial
        (MACRO[1] + 1, (V.x + 20, V.y + 24, 26), (V.x, V.y, 36)),
        (s("hidden", 1), (V.x + 52, V.y + 60, 42), (V.x, V.y, 34)),
        (LAST, (92, 118, 64), (-14, -10, 28)),
        (LAST + 90, (98, 124, 67), (-14, -10, 28)),
    ]
    return K


CUTS = lambda: [word("salty"), word("even"), word("then", 1), MACRO[0], MACRO[1] + 1]
LENS = lambda: [(1, 30.0), (word("salty") - 1, 28.0), (word("salty"), 36.0), (word("steered"), 50.0), (word("pagoda"), 60.0), (word("even") - 1, 60.0), (word("even"), 40.0),
                (MACRO[1] + 1, 30.0), (LAST + 90, 30.0)]


def build_camera():
    cam, tgt = wk.camera_path(cam_keys(), lens=30.0, clip=(0.3, 9000.0), name="Shot Cam")
    for fr, ln in LENS():
        cam.data.lens = ln; cam.data.keyframe_insert("lens", frame=fr)
    for fc in zc.fcurves(cam.data):
        for kp in fc.keyframe_points:
            fr = int(round(kp.co.x))
            kp.interpolation = "LINEAR" if word("salty") <= fr < word("even") - 1 else "CONSTANT"
    cuts = set(CUTS())
    for ob in (cam, tgt):
        for fc in zc.fcurves(ob):
            for kp in fc.keyframe_points:
                fr = int(round(kp.co.x))
                if fr + 1 in cuts or fr in cuts:
                    kp.handle_left_type = kp.handle_right_type = "VECTOR"
                if fr + 1 in cuts:
                    kp.interpolation = "CONSTANT"
            fc.update()
    cam.data.dof.use_dof = False
    return cam, tgt


def setup_render():
    os.makedirs(FRAMES, exist_ok=True)
    wk.render_2k(sc, os.path.join(FRAMES, "####"), samples=int(opt("--samples", 24)))
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 95
    sc.frame_start, sc.frame_end = 1, LAST + 90
    sc.view_settings.exposure = float(opt("--exposure", 0.3))
    sc.render.fps = FPS


def sea_visibility():
    """The FFT ocean is only evaluated where it is seen: the sea shot."""
    a, b = word("salty"), word("even") - 1
    far = bpy.data.materials["S Bay of Bengal Far"].node_tree.nodes["near_on"].outputs[0]
    for fr, v in ((1, 0.0), (a, 1.0), (b + 1, 0.0)):
        far.default_value = v; far.keyframe_insert("default_value", frame=fr)
    for fc in zc.fcurves(bpy.data.materials["S Bay of Bengal Far"].node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    for o in [bpy.data.objects["S Sea Near"]]:
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False; o.keyframe_insert("hide_render", frame=a)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=b + 1)
        for fc in zc.fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def build():
    setup_render()
    sea_visibility()
    cam, tgt = build_camera()
    debris("Debris Hook", n=2600, lo=1, hi=word("over"))
    debris("Debris 1975", sector=(-150, 70), n=900, lo=word("then", 1), hi=MACRO[0], seed=21)
    masons()
    street_crowd("Crowd Period", list(range(15)), (1, MACRO[0] - 1), seed=5)
    street_crowd("Crowd Today", list(range(21)), (MACRO[1] + 1, LAST + 200), seed=9, n_danda=320, n_fore=110)
    onlookers_1975()
    ships()
    key_light()
    rain(cam)
    print("LAST", LAST, "cuts", CUTS())
    return cam


def stills(frames, pct):
    out = os.path.join(HERE, "out", "stills")
    os.makedirs(out, exist_ok=True)
    sc.render.resolution_percentage = pct
    sc.render.use_overwrite = True; sc.render.use_placeholder = False
    for fr in frames:
        sc.frame_set(fr)
        sc.render.filepath = os.path.join(out, "s_%04d.jpg" % fr)
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build()
    if opt("--stills"):
        stills([int(x) for x in opt("--stills").split(",")], int(opt("--pct", 30)))
    if opt("--save"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--save")))
