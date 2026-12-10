# props_bk.py - swap the procedural stand-ins for the producer's supplied models (assets/incoming, credits in CREDITS.txt).
# Called from film.py after the shots are keyed:  import props_bk; props_bk.apply(A, dy)
import bpy, os, math, random
from mathutils import Vector as V, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); IN = os.path.join(os.path.dirname(HERE), "assets", "incoming")
sc = bpy.context.scene
SEAT = 0.46                     # bench seat height; film.py sets 0.42 for the anime cast (shorter legs)


def load(fname, cname, fit_axis="z", size=1.0, rot_z=0.0, ratio=None, keep=None, center=True):
    """import a GLB into a hidden source collection, normalised: bottom at z=0, centred on x/y (optional), the given axis
    scaled to `size` m, turned by rot_z. `keep` = substring filter for meshes to keep (drop backdrops/ground planes)."""
    src = bpy.data.collections.new(cname); sc.collection.children.link(src)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[cname]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(IN, fname))
    objs = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in objs if o.type == "MESH"]
    if keep == "small":
        bpy.context.view_layer.update()
        diag = {o.name: (V(o.matrix_world @ V(o.bound_box[6])) - V(o.matrix_world @ V(o.bound_box[0]))).length for o in ms}
        big = max(diag.values())
        drop = [o for o in ms if len(ms) > 1 and diag[o.name] > 0.4 * big]
        for o in drop:
            o.hide_render = True; o.hide_viewport = True
        ms = [o for o in ms if o not in drop]
    piv = bpy.data.objects.new(cname + "_pivot", None); src.objects.link(piv)
    for r in [o for o in objs if o.parent is None]: r.parent = piv
    def bounds():
        bpy.context.view_layer.update(); pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]
        return V((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts))), V((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts)))
    piv.rotation_euler = (0, 0, rot_z)
    mn, mx = bounds(); ax = "xyz".index(fit_axis); s = size / max(1e-6, (mx - mn)[ax])
    piv.scale = (s, s, s); mn, mx = bounds()
    piv.location = (-(mn.x + mx.x) / 2 if center else -mn.x, -(mn.y + mx.y) / 2 if center else -mn.y, -mn.z)
    if ratio:
        for o in ms:
            if len(o.data.polygons) > 2000:
                d = o.modifiers.new("dec", "DECIMATE"); d.ratio = ratio
    bpy.context.view_layer.layer_collection.children[cname].exclude = True
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
    mn, mx = bounds(); print("PROP %-22s %s tris %d" % (cname, tuple(round(v, 3) for v in (mx - mn)), sum(len(o.data.polygons) for o in ms)))
    return src, ms


def inst(name, src, loc, rot_z=0.0, scale=1.0, parent=None, coll=None):
    e = bpy.data.objects.new(name, None); e.instance_type = "COLLECTION"; e.instance_collection = src
    e.location = loc; e.rotation_euler = (0, 0, rot_z); e.scale = (scale, scale, scale)
    (coll or sc.collection).objects.link(e)
    if parent: e.parent = parent
    return e


def real_copies(name, ms, mw):
    """linked-duplicate meshes placed by matrix mw (benches: real meshes so contact checks see them)"""
    out = []
    for o in ms:
        c = bpy.data.objects.new("%s_%s" % (name, o.name), o.data); sc.collection.objects.link(c)
        c.matrix_world = mw @ o.matrix_world
        for m in o.modifiers: pass
        out.append(c)
    return out


def hide(objs):
    for o in objs:
        o.hide_render = True; o.hide_viewport = True
        for fc in zc.fcurves(o):          # Blender 5 layered actions have no action.fcurves: pin every hide key to hidden
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points: kp.co.y = 1.0
                fc.update()


def seat_top(ms):
    """the bench's seat height: highest surface hit straight down in the middle third of the bench, below 0.65 m"""
    best = None
    bpy.context.view_layer.update()
    for o in ms:
        mw = o.matrix_world; me = o.data
        for p in me.polygons:
            c = mw @ p.center; n = (mw.to_3x3() @ p.normal).normalized()
            if n.z > 0.8 and abs(c.x) < 0.3 and 0.25 < c.z < 0.65:
                best = c.z if best is None else max(best, c.z)
    return best


def copy_vis(src, dst):
    """dst shows/hides exactly when src does (instancers added after the visibility pass)"""
    import zd_compat as zc
    for fc in zc.fcurves(src):
        if fc.data_path == "hide_render":
            for kp in fc.keyframe_points:
                dst.hide_render = bool(kp.co.y); dst.keyframe_insert("hide_render", frame=int(kp.co.x))
            for fc2 in zc.fcurves(dst):
                if fc2.data_path == "hide_render":
                    for kp in fc2.keyframe_points: kp.interpolation = "CONSTANT"
            return True
    dst.hide_render = src.hide_render
    return False


def apply(A, dy):
    rnd = random.Random(7)
    # --- benches: Classic Park Bench (cast-iron legs, wooden slats), seat 0.46 m, back toward the wall (-Y)
    src, ms = load("classic_park_bench_low_poly.glb", "SRC_BENCH", "x", 2.0)
    bpy.context.view_layer.layer_collection.children["SRC_BENCH"].exclude = False; bpy.context.view_layer.update()
    st = seat_top(ms) or 0.45
    # which side is the backrest? the side whose upper part (z > 0.7) is: back half y sign
    ys = [(o.matrix_world @ V(c)).y for o in ms for c in o.bound_box if (o.matrix_world @ V(c)).z > 0.75]
    back_neg = (sum(ys) / max(1, len(ys))) < 0
    bpy.context.view_layer.layer_collection.children["SRC_BENCH"].exclude = True
    k = 0
    for i in range(12):
        slats = [o for o in bpy.data.objects if o.name.startswith("bench_%d_" % i)]
        if not slats: continue
        xs = [(o.matrix_world @ V(c)).x for o in slats for c in o.bound_box]
        cx = (min(xs) + max(xs)) / 2
        s = SEAT / st
        rz = math.pi if back_neg else 0.0                # backrest to the wall (-Y): measured side was inverted (spot still s3_17)
        mw = Matrix.Translation((cx, -2.88, 0.0)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((s, s, s, 1.0))
        real_copies("bench%d" % i, ms, mw); hide(slats); k += 1
    print("PROP benches", k, "seat_top", round(st, 3), "scale", round(SEAT / st, 3), "back_neg", back_neg)
    # --- pines: every cone pine on the hills becomes a real pine of the same height
    src, ms = load("pine_tree.glb", "SRC_PINE", "z", 1.0)
    groups = {}
    for o in bpy.data.objects:
        if o.name.startswith("pine_") and "_c" in o.name:
            groups.setdefault(o.name.rsplit("_c", 1)[0], []).append(o)
    pc = bpy.data.collections.new("PINES_REAL"); sc.collection.children.link(pc)
    for g, cones in groups.items():
        pts = [o.matrix_world @ V(c) for o in cones for c in o.bound_box]
        z0 = min(p.z for p in pts); h = max(p.z for p in pts) - z0
        x = sum(p.x for p in pts) / len(pts); y = sum(p.y for p in pts) / len(pts)
        inst(g + "_real", src, (x, y, z0 - 0.3), rnd.uniform(0, 6.28), h * rnd.uniform(1.0, 1.25), coll=pc); hide(cones)
    print("PROP pines", len(groups))
    # --- chai stall: kerosene stove with its aluminium kettle; Indian chai glasses on the counter and in Mohan's hand
    src, ms = load("kerosene_stove.glb", "SRC_STOVE", "z", 0.42)
    stv = bpy.data.objects.get("stove")
    if stv:
        p = stv.matrix_world.translation; inst("stove_real", src, (p.x, p.y, 1.04), rnd.uniform(0, 6.28))
        hide([stv] + [o for o in (bpy.data.objects.get("kettle"),) if o])
    src, ms = load("tea_glass__chai_glass_indian_style.glb", "SRC_GLASS", "z", 0.085, keep="small")
    for i in range(12):
        g = bpy.data.objects.get("glass_%d" % i)
        if g:
            p = g.matrix_world.translation; inst("chai_glass_%d" % i, src, (p.x, p.y, 1.04)); hide([g])
    cup = bpy.data.objects.get("chai_cup")
    if cup:
        e = inst("chai_cup_real", src, (0, 0, 0)); e.parent = cup; e.location = (0, 0, -0.045); e.scale = (1, 1, 1); copy_vis(cup, e)
        cup.hide_render = False
        for sl in cup.material_slots: pass
        cup.display_type = "WIRE"; cup.visible_camera = False; cup.visible_shadow = False
    # --- Ramesh's lantern: the old hurricane lantern, our light stays at its flame
    lan = bpy.data.objects.get("lantern")
    if lan:
        src, ms = load("old_lantern.glb", "SRC_LANTERN", "z", 0.34)
        e = inst("lantern_real", src, (0, 0, -0.11)); e.parent = lan; copy_vis(lan, e)
        for c in lan.children:
            if c.type == "MESH": c.visible_camera = False; c.visible_shadow = False; c.visible_glossy = False
        lt = bpy.data.objects.get("lantern_light")
        if lt: lt.location = (0, 0, 0.0)
        # the lantern lives in Ramesh's collection: keep it hidden when he is
        A["Ramesh"].coll.objects.link(e) if e.name not in A["Ramesh"].coll.objects else None
        if e.name in sc.collection.objects: sc.collection.objects.unlink(e)
    # --- Meera's diya
    if dy:
        src, ms = load("diwali_diya.glb", "SRC_DIYA", "x", 0.11, ratio=0.03)
        e = inst("diya_real", src, (0, 0, -0.035)); e.parent = dy; copy_vis(dy, e)
        for k_ in ("hide_render",):
            pass
    # --- an Indian Railways station house at the west end of the platform, behind the canopy line
    src, ms = load("indian_railway_station_building_game-ready.glb", "SRC_STATION", "x", 17.7, rot_z=math.pi)
    inst("station_house", src, (-31.0, -9.7, 0.0))
    pm = bpy.data.materials.get("platform")
    import bmesh
    me = bpy.data.meshes.new("station_house_plinth"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(18.6, 11.6, 1.6), verts=bm.verts); bmesh.ops.translate(bm, vec=(-31.0, -9.7, -0.8), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    if pm: me.materials.append(pm)
    sc.collection.objects.link(bpy.data.objects.new("station_house_plinth", me))
    print("PROP done")
