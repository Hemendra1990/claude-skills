"""Macro shots: keys camera, light, rain, wetting, cracking and the plaster fall for frames 1014-1466 in out/macro.blend.

    blender -b --factory-startup out/macro.blend --python macro_shots.py                 # key + save in place
    blender -b --factory-startup out/macro.blend --python macro_shots.py -- stills 1020,1060 50 [OUTDIR]
    blender -b --factory-startup out/macro.blend -a                                      # full render -> frames/####.jpg

Beats (30 fps, frame = 1 + round(s * 30)):
  1014-1129  close slide down the hero broken edge (9 coats), ends over the folding rule on the ledge (warm raking sun)
  1130-1267  cut: overcast monsoon, rain; the skin darkens as the wet front spreads down and into the section, water
             reaches the stone at the edge; cracks from 1234, the slab sags
  1268-1343  rain stops, sun returns; plaster over niche 1 comes away at 1281, Shiva's face clear by 1301; the fall
             spreads sideways; slow push in
  1344-1466  lateral dolly: Shiva 1344, Ganesha 1359, Surya 1376, Vishnu 1395 / 1413 / 1430; arcs out to a wider view
"""
import math, os, random, sys
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
import zd_compat as zc
import world_kit as wk

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
F0, F1 = 1014, 1466
FRAMES_OUT = "/Users/hemendra/puri-jagannath-short/frames/####.jpg"
HERE = os.path.dirname(os.path.abspath(bpy.data.filepath)) if bpy.data.filepath else os.getcwd()
NICHE_X = [-3.3 + 1.45 * i for i in range(6)]
WORDS = {"shiva": 1344, "ganesha": 1359, "surya": 1376, "vishnu1": 1395, "vishnu2": 1413, "vishnu3": 1430}
CRACK_O = (-3.35, 2.75)
G = 9.81
DT = 1.0 / 30.0
sc = bpy.context.scene


# ---------------------------------------------------------------- helpers
def smooth_path(keys):
    """keys: [(frame, value tuple)] -> per-frame dict via Catmull-Rom on non-uniform frames (continuous velocity)."""
    out = {}
    fs = [k[0] for k in keys]
    vs = [Vector(k[1]) for k in keys]
    n = len(keys)

    def tangent(i):
        if i == 0:
            return (vs[1] - vs[0]) / (fs[1] - fs[0])
        if i == n - 1:
            return (vs[-1] - vs[-2]) / (fs[-1] - fs[-2])
        return (vs[i + 1] - vs[i - 1]) / (fs[i + 1] - fs[i - 1])
    for i in range(n - 1):
        f0, f1 = fs[i], fs[i + 1]
        m0, m1 = tangent(i) * (f1 - f0), tangent(i + 1) * (f1 - f0)
        for f in range(f0, f1 + 1):
            t = (f - f0) / (f1 - f0)
            h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t
            h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
            out[f] = vs[i] * h00 + m0 * h10 + vs[i + 1] * h01 + m1 * h11
    return out


def set_interp(idb, interp="LINEAR", data_path=None):
    for fc in zc.fcurves(idb):
        if data_path is None or fc.data_path == data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp


def ctl_nodes(name):
    """Every Value/RGB node called `name` in materials and the world."""
    out = []
    for m in list(bpy.data.materials) + list(bpy.data.worlds):
        if m.node_tree and name in m.node_tree.nodes:
            out.append((m.node_tree, m.node_tree.nodes[name]))
    return out


def key_ctl(name, keys, interp="BEZIER"):
    for nt, nd in ctl_nodes(name):
        sock = nd.outputs[0]
        for f, v in keys:
            sock.default_value = v
            sock.keyframe_insert("default_value", frame=f)
        path = 'nodes["%s"].outputs[0].default_value' % name
        for fc in zc.fcurves(nt):
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    kp.interpolation = interp
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
                fc.update()


def key_prop(idb, path, keys, interp="BEZIER", index=-1):
    for f, v in keys:
        if index >= 0:
            getattr(idb, path)[index] = v
        else:
            setattr(idb, path, v)
        idb.keyframe_insert(path, frame=f, index=index)
    for fc in zc.fcurves(idb):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()


def key_vis(ob, visible_ranges):
    """hide_render keyed CONSTANT: visible only inside [(f0, f1), ...]."""
    marks = {F0 - 1: True}
    for a, b in visible_ranges:
        marks[a] = False
        marks[b + 1] = True
    hid = True
    for f in sorted(marks):
        ob.hide_render = marks[f]
        ob.keyframe_insert("hide_render", frame=f)
    set_interp(ob, "CONSTANT", "hide_render")


def clear_anim():
    for coll in (bpy.data.objects, bpy.data.materials, bpy.data.worlds, bpy.data.lights, bpy.data.cameras):
        for idb in coll:
            if idb.animation_data:
                idb.animation_data_clear()
            nt = getattr(idb, "node_tree", None)
            if nt is not None and nt.animation_data:
                nt.animation_data_clear()
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    for o in list(bpy.data.objects):
        if o.get("macro_fx"):
            bpy.data.objects.remove(o, do_unlink=True)


# ---------------------------------------------------------------- camera
CAM_B1 = [  # close slide down the hero edge; ends looking down over the rule on the ledge
    (1014, (-5.30, -1.02, 3.05), (-4.52, -0.22, 2.80)),
    (1050, (-5.27, -1.05, 2.62), (-4.54, -0.22, 2.32)),
    (1080, (-5.14, -1.10, 2.32), (-4.62, -0.24, 1.86)),
    (1102, (-5.00, -1.10, 2.22), (-4.71, -0.27, 1.61)),
    (1129, (-4.93, -1.04, 2.17), (-4.74, -0.28, 1.57)),
]


def cam_main():
    k = [(1130, (-6.05, -3.05, 2.50), (-4.25, 0.0, 2.30)),
         (1200, (-5.70, -3.20, 2.45), (-4.05, 0.0, 2.28)),
         (1268, (-4.95, -3.20, 2.36), (-3.70, 0.0, 2.24)),
         (1301, (-3.92, -3.14, 2.19), (-3.38, 0.08, 2.13)),
         (1330, (-3.58, -3.08, 2.10), (-3.31, 0.13, 2.06))]
    for name, f in WORDS.items():
        x = NICHE_X[["shiva", "ganesha", "surya", "vishnu1", "vishnu2", "vishnu3"].index(name)]
        k.append((f, (x - 0.12, -3.05, 2.07), (x, 0.15, 2.03)))
    k.append((1466, (5.05, -4.95, 2.45), (2.55, 0.3, 2.22)))
    return k


def build_camera():
    data = bpy.data.cameras.new("Macro Cam")
    data.lens = 40.0
    data.sensor_fit = "AUTO"
    data.clip_start, data.clip_end = 0.03, 200.0
    cam = bpy.data.objects.new("Macro Cam", data)
    cam["macro_fx"] = 1
    sc.collection.objects.link(cam)
    sc.camera = cam
    tgt = bpy.data.objects.new("Macro Cam Target", None)
    tgt["macro_fx"] = 1
    sc.collection.objects.link(tgt)
    con = cam.constraints.new("TRACK_TO"); con.target = tgt
    con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    p1 = smooth_path([(f, l) for f, l, a in CAM_B1]); t1 = smooth_path([(f, a) for f, l, a in CAM_B1])
    km = cam_main()
    p2 = smooth_path([(f, l) for f, l, a in km]); t2 = smooth_path([(f, a) for f, l, a in km])
    P = {**p1, **p2}; T = {**t1, **t2}
    for f in range(F0, F1 + 1):
        cam.location = P[f]; cam.keyframe_insert("location", frame=f)
        tgt.location = T[f]; tgt.keyframe_insert("location", frame=f)
    set_interp(cam, "LINEAR"); set_interp(tgt, "LINEAR")
    data.dof.use_dof = True
    data.dof.focus_object = tgt
    key_prop(data.dof, "aperture_fstop", [(F0, 4.0), (1129, 4.0), (1130, 6.3), (1466, 6.3)], "CONSTANT")
    return cam, tgt, P, T


# ---------------------------------------------------------------- light, sky, wetting
def sun_rot(d):
    return (-Vector(d).normalized()).to_track_quat("Z", "Y").to_euler()


def build_light():
    sun = bpy.data.objects["Macro Sun"]
    d1 = (0.80, 0.45, -0.42)        # beat 1: low warm raking from the left
    d3 = (0.40, 0.84, -0.38)        # beats 3-4: golden, from the left-front (jamb shadows stay off the figures)
    for f, d in ((F0, d1), (1129, d1), (1130, d3), (F1, d3)):
        sun.rotation_euler = sun_rot(d)
        sun.keyframe_insert("rotation_euler", frame=f)
    set_interp(sun, "CONSTANT", "rotation_euler")
    L = sun.data
    key_prop(L, "energy", [(F0, 4.6), (1129, 4.6), (1130, 0.18), (1266, 0.18), (1280, 1.4), (1300, 5.8), (F1, 6.0)], "BEZIER")
    for f, c in ((F0, (1.0, 0.80, 0.58)), (1129, (1.0, 0.80, 0.58)), (1130, (0.85, 0.9, 1.0)), (1268, (0.85, 0.9, 1.0)),
                 (1300, (1.0, 0.78, 0.52)), (F1, (1.0, 0.74, 0.47))):
        L.color = c; L.keyframe_insert("color", frame=f)
    fc_c = [fc for fc in zc.fcurves(L) if fc.data_path == "color"]
    for fc in fc_c:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if int(kp.co.x) == 1129 else "BEZIER"
    fill = bpy.data.objects["Macro Fill"]
    key_prop(fill.data, "energy", [(F0, 200.0), (1129, 200.0), (1130, 650.0), (1266, 650.0), (1300, 650.0), (F1, 650.0)])
    for fc in zc.fcurves(fill.data):
        for kp in fc.keyframe_points:
            if int(kp.co.x) == 1129:
                kp.interpolation = "CONSTANT"
    # sky: sunny -> overcast (cut) -> sunny
    key_ctl("CTL_overcast", [(F0, 0.0), (1129, 0.0), (1130, 1.0), (1268, 1.0), (1305, 0.1), (F1, 0.0)])
    key_ctl("CTL_sky", [(F0, 0.55), (1129, 0.55), (1130, 1.05), (1268, 1.05), (1305, 0.95), (F1, 0.95)])
    vs = sc.view_settings
    key_prop(vs, "exposure", [(F0, 0.0), (1129, 0.0), (1130, -0.12), (1262, -0.12), (1300, 0.0), (F1, 0.0)])
    # warm soft fill from the front-left once the sun is back: lifts the jamb-shadow side of each figure
    fd = bpy.data.lights.new("Macro Niche Fill", "AREA"); fd.size = 6.0; fd.color = (1.0, 0.86, 0.7); fd.use_shadow = False
    nf = bpy.data.objects.new("Macro Niche Fill", fd); nf["macro_fx"] = 1
    sc.collection.objects.link(nf)
    nf.location = (-6.5, -6.5, 3.2)
    nf.rotation_euler = (Vector((-1.0, 0.0, 2.0)) - nf.location).to_track_quat("-Z", "Y").to_euler()
    key_prop(fd, "energy", [(F0, 0.0), (1268, 0.0), (1300, 900.0), (F1, 900.0)])
    for nt, nd in ctl_nodes("CTL_overcast") + ctl_nodes("CTL_sky"):
        for fc in zc.fcurves(nt):
            for kp in fc.keyframe_points:
                if int(kp.co.x) == 1129:
                    kp.interpolation = "CONSTANT"
    # rain, wetting, drying, cracks
    key_ctl("CTL_rain", [(F0, 0.0), (1129, 0.0), (1130, 1.0), (1262, 1.0), (1286, 0.0), (F1, 0.0)])
    key_ctl("CTL_wet", [(F0, -0.3), (1150, -0.25), (1175, 0.12), (1200, 0.42), (1218, 0.72), (1236, 0.98), (1258, 1.25), (F1, 1.3)])
    key_ctl("CTL_wetamt", [(F0, 1.0), (1300, 1.0), (1420, 0.55), (F1, 0.5)])
    key_ctl("CTL_drip", [(1130, 0.0), (1300, 170 * 0.045)], "LINEAR")
    key_ctl("CTL_crack", [(F0, 0.0), (1232, 0.0), (1240, 0.6), (1250, 1.4), (1258, 2.2), (1267, 2.6), (1300, 3.4)])
    key_ctl("CTL_swet", [(F0, 0.0), (1214, 0.0), (1236, 0.16), (1262, 0.36), (1300, 0.40), (1420, 0.25)])
    key_ctl("CTL_rainwet", [(F0, 0.0), (1129, 0.0), (1130, 0.45), (1210, 0.75), (1268, 0.78), (1300, 0.3), (1325, 0.0), (F1, 0.0)])
    for nt, nd in ctl_nodes("CTL_rain") + ctl_nodes("CTL_rainwet"):
        for fc in zc.fcurves(nt):
            for kp in fc.keyframe_points:
                if int(kp.co.x) == 1129:
                    kp.interpolation = "CONSTANT"
    key_ctl("CTL_motes", [(F0, 0.0), (1280, 0.0), (1305, 0.25), (F1, 0.3)])
    key_ctl("CTL_motea", [(F0, 0.0), (1280, 0.0), (1305, 0.6), (F1, 0.6)])


def build_rain(P, T):
    rain = bpy.data.objects["Rain"]
    for f in range(1128, 1292):
        if f not in P:
            continue
        c, t = Vector(P[f]), Vector(T[f])
        d = (t - c); d.z = 0; d.normalize()
        rain.location = (c + d * 1.9) + Vector((0, 0, 0.6))
        rain.location.z = 2.6
        rain.keyframe_insert("location", frame=f)
    set_interp(rain, "LINEAR", "location")
    key_vis(rain, [(1130, 1290)])
    motes = bpy.data.objects["Dust Motes"]
    key_vis(motes, [(1278, F1)])
    key_prop(motes, "location", [(1278, (0.0, 0.0, 0.0)), (F1, (0.18, -0.05, -0.12))], "LINEAR")


def build_rule_vis():
    rule = bpy.data.objects["Folding Rule"]
    for o in [rule] + list(rule.children):
        key_vis(o, [(F0, 1129)])


# ---------------------------------------------------------------- the plaster fall
PAB = [(0.24, -0.66), (0.52, -0.60), (0.64, -0.55), (0.82, -0.52), (1.05, -0.42)]


def wall_front(z):
    """Most projecting stone y at height z below the plaster band (the pabhaga), else the jangha face."""
    if z < 0:
        return 99.0
    for zt, y in PAB:
        if z <= zt:
            return y
    return -0.10


def quat_axis(axis, ang):
    return Quaternion(Vector(axis).normalized(), ang)


def release_frame(ob, rnd):
    """Flakes peel bottom-up, outer coats first. Niche 1: everything in front of the niche is down and out of the
    figure's height by ~1300; the inner coats of the band above it stay (see build_fall)."""
    x, z, k = ob.location.x, ob.location.z, ob["layer"]
    if x < -2.62:
        if z > 2.95:
            return 1277 + int((z - 2.95) * 1.0 + rnd.uniform(0, 1.5))
        return 1279 + int((z - 1.05) * 1.2 + k + rnd.uniform(0, 1.2))
    if x < -1.17:                                         # niche 2 goes early too, so Shiva's frame is calm after ~1305
        return 1283 + int((x + 2.62) * 2.0 + (z - 1.05) * 1.5 + 2 * k + rnd.uniform(0, 2))
    base = 1296 + (x + 2.62) / 1.45 * 7.0                 # the rest spreads sideways out of shot
    return int(base + (z - 1.05) * 2.0 + 2 * k + rnd.uniform(0, 3))


def chunk_verts(ob):
    return [v.co.copy() for v in ob.data.vertices]


LEDGE = {}          # basanta-top debris: x bin -> number of flakes lying there


def simulate_fall(ob, f_rel, rnd, push=0.0, use_ledge=True, force_ledge=False):
    """Bottom row (on the basanta): peel over the ledge edge. Others: drop forward-down with a slowly ramping roll.
    A flake that comes down over the basanta (z 1.05, y > -0.42) lies there (at most two per 0.3 m), the rest reach
    the ground. Returns ({frame: (loc, quat)}, where) with where in ("ground", "ledge", None)."""
    loc0 = ob.location.copy()
    vl = chunk_verts(ob)
    world = [loc0 + v for v in vl]
    zmin = min(p.z for p in world)
    yfront = min(p.y for p in world)
    fast = loc0.x < -1.17
    out = {}
    f = f_rel
    if zmin < 1.1:
        pivot = Vector((loc0.x, yfront, zmin))
        axis = Vector((1.0, 0.0, rnd.uniform(-0.25, 0.25))).normalized()
        phid, wd, T = rnd.uniform(1.62, 1.85), rnd.uniform(2.2, 3.2), rnd.uniform(0.24, 0.34)
        a = (3 * phid - wd * T) / T ** 2
        b = (wd * T - 2 * phid) / T ** 3
        t = 0.0
        while t < T:
            phi = a * t * t + b * t ** 3
            q = quat_axis(axis, phi)
            out[f] = (pivot + q @ (loc0 - pivot), q)
            f += 1; t += DT
        q_d = quat_axis(axis, phid)
        c_d = pivot + q_d @ (loc0 - pivot)
        v = (axis * wd).cross(c_d - pivot) + Vector((rnd.uniform(-0.15, 0.15), -push - rnd.uniform(0.1, 0.3), 0.0))
        rot0, om, alpha = phid, wd * 0.6, 0.0
    else:
        c_d = loc0.copy()
        axis = Vector((rnd.uniform(-0.45, 0.45), 1.0, rnd.uniform(-0.3, 0.3))).normalized()   # roll in the wall plane
        down = rnd.uniform(0.7, 1.2) if fast else rnd.uniform(0.0, 0.3)
        v = Vector((rnd.uniform(-0.1, 0.1), -(0.3 + push) - rnd.uniform(0.0, 0.3), -down))
        rot0, om, alpha = 0.0, 0.0, rnd.uniform(5.0, 10.0)
    spin2 = Vector((1.0, rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4))).normalized()      # forward tip, top out
    om2 = rnd.uniform(1.0, 2.6)
    t2 = 0.0
    landed, where = None, None
    out[f] = (c_d.copy(), quat_axis(axis, rot0))
    while True:
        t2 += DT
        f += 1
        c = c_d + v * t2 + Vector((0, 0, -0.5 * G * t2 * t2))
        ang = rot0 + om * t2 + 0.5 * alpha * t2 * t2
        q = quat_axis(spin2, om2 * t2 * min(1.0, t2 / 0.25)) @ quat_axis(axis, ang)
        pts = [c + q @ p for p in vl]
        zlow = min(p.z for p in pts)
        on_ledge = any(p.z <= 1.05 and p.y > -0.42 for p in pts)
        if on_ledge and use_ledge:
            bin_ = int(math.floor(c.x / 0.3))
            if LEDGE.get(bin_, 0) < 1 or force_ledge or zmin < 1.1:
                landed, where = (f, c, q), "ledge"
                out[f] = (c, q)
                break
            return out, None                               # ledge full here: caller pushes it further out
        if zlow <= 0.0:
            c.z -= zlow
            out[f] = (c, q)
            landed, where = (f, c, q), "ground"
            break
        out[f] = (c, q)
        if f > F1 + 60:
            break
    if landed:
        f, c, q = landed
        best = None
        for qa in (quat_axis((1, 0, 0), math.pi / 2), quat_axis((1, 0, 0), -math.pi / 2)):
            qq = quat_axis((0, 0, 1), rnd.uniform(-0.6, 0.6)) @ qa
            dd = abs(q.dot(qq))
            if best is None or dd > best[0]:
                best = (dd, qq)
        qr = best[1]
        if where == "ledge":
            bin_ = int(math.floor(c.x / 0.3))
            base_z = 1.05 + 0.02 * min(1, LEDGE.get(bin_, 0))
            target_y = rnd.uniform(-0.29, -0.22)
            slide = Vector((rnd.uniform(-0.04, 0.04), target_y - c.y, 0))
        else:
            base_z = 0.0
            slide = Vector((rnd.uniform(-0.05, 0.05), -rnd.uniform(0.03, 0.12), 0))
        for i in range(1, 7):
            s = 1 - (1 - i / 6.0) ** 2
            qi = q.slerp(qr, s)
            ci = c + slide * s
            pts = [ci + qi @ p for p in vl]
            ci.z += base_z - min(p.z for p in pts) if i == 6 else max(0.0, base_z - min(p.z for p in pts))
            out[f + i] = (ci, qi)
    return out, where


def check_clear(ob, path):
    """True if no vertex passes into the pabhaga below the basanta, or back into the wall, on the way down."""
    vl = chunk_verts(ob)
    ys = ob.get("ystone", ob["yback"])
    for f, (c, q) in path.items():
        for p in vl[::2]:
            w = c + q @ p
            if w.z < 1.05 - 1e-4 and w.y > wall_front(w.z) - 0.01:
                return False
            lim = -0.045 if w.z < 1.35 else ys + 0.025
            if w.z >= 1.05 and w.y > lim and w.y > ob["yback"] + 0.025:
                return False
    return True


def key_chunk(ob, path_frames):
    ob.rotation_mode = "QUATERNION"
    prev = None
    for f in sorted(path_frames):
        c, q = path_frames[f]
        q = q.copy()
        if prev is not None and q.dot(prev) < 0:
            q.negate()
        prev = q
        ob.location = c; ob.rotation_quaternion = q
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_quaternion", frame=f)
    set_interp(ob, "LINEAR")


def validate_remnants(chunks):
    falling = [o for o in chunks if not o["remnant"]]
    for r in chunks:
        if not r["remnant"]:
            continue
        for o in falling:
            ov = min(r["bx1"], o["bx1"]) - max(r["bx0"], o["bx0"])
            if ov > 0.04 and o["bz0"] > r["bz0"] + 0.05:
                r["remnant"] = 0
                falling.append(r)
                break


def build_fall():
    rnd = random.Random(1975)
    LEDGE.clear()
    chunks = sorted(bpy.data.collections["PLASTER_CHUNKS"].objects, key=lambda o: o.name)
    # niche 1: the middle and inner coats of the band above the niche stay on the wall (nothing drops past Shiva later)
    for ob in chunks:
        if ob.location.x < -2.62 and ob.location.z > 2.95 and ob["layer"] >= 1:
            ob["remnant"] = 1
    validate_remnants(chunks)
    order = []
    for ob in chunks:
        if not ob["remnant"]:
            order.append((release_frame(ob, rnd), ob))
    order.sort(key=lambda t: (t[0], t[1].name))
    rel = {ob.name: f for f, ob in order}
    events = []
    stats = {"fall": 0, "rem": 0, "pushed": 0, "ledge": 0, "ground": 0, "unlanded": 0}
    for ob in [o for o in chunks if o["remnant"]] + [o for f, o in order]:
        loc0 = ob.location.copy()
        q0 = Quaternion()
        frames = {F0: (loc0.copy(), q0)}
        cur_loc, cur_q = loc0.copy(), q0
        # beat 2: crack front reaches it -> small differential sag / bulge (same for all flakes of one chunk)
        sr = random.Random(int(ob["cid"]) * 7 + 3)
        r = math.hypot(loc0.x - CRACK_O[0], loc0.z - CRACK_O[1])
        RF = [(1232, 0.0), (1240, 0.6), (1250, 1.4), (1258, 2.2), (1267, 2.6), (1300, 3.4)]
        onset = None
        for (fa, ra), (fb, rb) in zip(RF, RF[1:]):
            if ra <= r <= rb:
                onset = int(fa + (r - ra) / (rb - ra) * (fb - fa)); break
        if onset is not None and onset < 1276:
            w = max(0.15, 1.0 - r / 3.2)
            low = ob["bz0"] < 1.07
            dz = -(0.003 + 0.010 * w) * sr.uniform(0.6, 1.2) * (0.25 if low else 1.0)
            dy = -(0.002 + 0.008 * w) * sr.uniform(0.5, 1.2)
            ax = Vector((sr.uniform(-1, 1), sr.uniform(-0.3, 0.3), sr.uniform(-1, 1))).normalized()
            ang = math.radians(sr.uniform(0.25, 0.9) * w)
            frames[onset] = (loc0.copy(), q0)
            for i in range(1, 6):
                s = 1 - (1 - i / 5.0) ** 2
                frames[onset + i] = (loc0 + Vector((0, dy, dz)) * s, quat_axis(ax, ang * s))
            cur_loc = loc0 + Vector((0, dy * 1.35, dz * 1.35)); cur_q = quat_axis(ax, ang * 1.3)
            frames[1275] = (cur_loc.copy(), cur_q)
        if ob["remnant"]:
            stats["rem"] += 1
            frames[F1] = (cur_loc.copy(), cur_q)
            key_chunk(ob, frames)
            continue
        f_rel = rel[ob.name]
        if onset is not None and onset + 6 > f_rel:
            f_rel = onset + 6
        ob.location = cur_loc
        path, where = None, None
        for push in (0.0, 0.35, 0.7, 1.1, 1.6, 2.2):
            st = rnd.getstate()
            path, where = simulate_fall(ob, f_rel, rnd, push)
            if where is not None and check_clear(ob, path):
                if push:
                    stats["pushed"] += 1
                break
            rnd.setstate(st)
        if where is None:                                  # never leave a piece hanging: settle it on the basanta
            path, where = simulate_fall(ob, f_rel, rnd, 0.0, force_ledge=True)
            stats["forced"] = stats.get("forced", 0) + 1
        if where == "ledge":
            b = int(math.floor(path[max(path)][0].x / 0.3))
            LEDGE[b] = LEDGE.get(b, 0) + 1
        if cur_q != q0:
            path = {f: (c, q @ cur_q) for f, (c, q) in path.items()}
        frames[f_rel - 1] = (cur_loc.copy(), cur_q)
        frames.update(path)
        last = max(path)
        if last < F1:
            frames[F1] = path[last]
        land_f = last - 6 if last - 6 in path else last
        stats[where or "unlanded"] += 1
        key_chunk(ob, frames)
        stats["fall"] += 1
        ob["release"] = f_rel
        ob["land"] = land_f
        ob["where"] = where or ""
        events.append((f_rel, "wall", Vector((loc0.x, -0.36, loc0.z)), ob))
        if where == "ground":
            events.append((land_f, "ground", path[land_f][0].copy(), ob))
    print("FALL", stats)
    return events


def build_crumbs(events):
    """Small chips that spray off as chunks come away (only where the camera looks during the fall)."""
    rnd = random.Random(77)
    mat = bpy.data.materials["Lime Plaster"]
    srcs = []
    for k in range(5):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in bm.verts:
            v.co *= rnd.uniform(0.6, 1.3)
            v.co.x *= rnd.uniform(0.6, 1.4); v.co.z *= rnd.uniform(0.5, 1.2)
        me = bpy.data.meshes.new("Crumb %d" % k); bm.to_mesh(me); bm.free()
        a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", [c for v in me.vertices for c in (v.co.x * 0.02 - 3.0, v.co.y * 0.02 - 0.33, v.co.z * 0.02 + 2.0)])
        for poly in me.polygons:
            poly.use_smooth = True
        me.materials.append(mat)
        srcs.append(me)
    col = bpy.data.collections["FX"]
    n = 0
    for f_rel, kind, p, ob in events:
        if kind != "wall" or p.x > -0.9 or f_rel > 1345:
            continue
        for k in range(2 if ob["layer"] == 0 else 1):
            cr = bpy.data.objects.new("Crumb.%03d" % n, rnd.choice(srcs)); n += 1
            cr["macro_fx"] = 1
            col.objects.link(cr)
            s = rnd.uniform(0.012, 0.035)
            cr.scale = (s, s, s)
            start = Vector((p.x + rnd.uniform(-0.15, 0.15), -0.47, ob["bz0"] + rnd.uniform(0.0, 0.05)))
            v = Vector((rnd.uniform(-0.4, 0.4), -rnd.uniform(0.3, 0.9), -rnd.uniform(0.3, 1.0)))
            fs = f_rel + rnd.randint(1, 5)
            spin = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
            cr.rotation_mode = "XYZ"
            t = 0.0; f = fs
            while True:
                c = start + v * t + Vector((0, 0, -0.5 * G * t * t))
                done = c.z <= s * 0.8
                if done:
                    c.z = s * 0.8
                cr.location = c; cr.keyframe_insert("location", frame=f)
                cr.rotation_euler = spin * (t * 8.0); cr.keyframe_insert("rotation_euler", frame=f)
                if done or f > F1:
                    break
                f += 1; t += DT
            set_interp(cr, "LINEAR")
            key_vis(cr, [(fs, F1)])
    print("CRUMBS", n)


def build_dust(events, P):
    """Assign the puff pool: dust off the wall where pieces come away, and ground puffs where they land."""
    rnd = random.Random(31)
    pool = sorted([o for o in bpy.data.collections["FX"].objects if o.name.startswith("Puff")], key=lambda o: o.name)
    wall = sorted([e for e in events if e[1] == "wall"], key=lambda e: e[0])
    ground = sorted([e for e in events if e[1] == "ground" and e[0] <= F1], key=lambda e: e[0])
    # thin out: one wall puff per ~0.5 m of wall and 6 frames; ground puffs fewer
    chosen = []
    for e in wall:
        if all(abs(e[0] - c[0]) > 3 or (e[2] - c[2]).length > 0.55 for c in chosen):
            chosen.append(e)
    gch = []
    for e in ground:
        if all(abs(e[0] - c[0]) > 4 or (e[2] - c[2]).length > 0.9 for c in gch):
            gch.append(e)
    n_w = min(len(chosen), int(len(pool) * 0.78))
    step = len(chosen) / float(max(1, n_w))
    wsel = [chosen[int(i * step)] for i in range(n_w)]
    picks = wsel + gch[-(len(pool) - n_w):]
    for ob, (f, kind, p, src) in zip(pool, picks):
        life = rnd.randint(45, 75) if kind == "wall" else rnd.randint(45, 70)
        f0 = f + (2 if kind == "wall" else 0)
        zs = p.z - 0.15
        if kind == "wall" and p.x < -1.6:
            zs = min(zs, 1.25)                                        # Shiva's frame: dust only below the figure
        start = Vector((p.x + rnd.uniform(-0.1, 0.1), -0.5 if kind == "wall" else p.y, zs if kind == "wall" else 0.15))
        drift = Vector((rnd.uniform(-0.2, 0.3), -rnd.uniform(0.05, 0.25), -rnd.uniform(0.25, 0.6) if kind == "wall" else 0.25))
        s0, s1 = (0.35, rnd.uniform(1.3, 1.9)) if kind == "wall" else (0.3, rnd.uniform(1.6, 2.4))
        peak = rnd.uniform(0.06, 0.11) if kind == "wall" else rnd.uniform(0.15, 0.25)
        ob.rotation_euler = (0, rnd.uniform(-0.3, 0.3), 0)
        for i, (u, a) in enumerate(((0.0, 0.0), (0.07, peak), (0.3, peak * 0.75), (0.65, peak * 0.3), (1.0, 0.0))):
            fr = int(f0 + u * life)
            e = 1 - (1 - u) ** 2.2
            ob.location = start + drift * e
            s = s0 + (s1 - s0) * e
            ob.scale = (s, s, s * 0.85)
            ob.color = (a, a, a, 1.0)
            ob.keyframe_insert("location", frame=fr); ob.keyframe_insert("scale", frame=fr); ob.keyframe_insert("color", frame=fr)
        key_vis(ob, [(f0, min(F1, f0 + life))])
    print("PUFFS", len(picks), "wall", n_w)


# ---------------------------------------------------------------- render settings
def render_settings(samples=28):
    wk.render_2k(sc, FRAMES_OUT, samples=samples)
    sc.frame_start, sc.frame_end = F0, F1
    sc.render.fps = 30
    im = sc.render.image_settings
    im.file_format = "JPEG"; im.quality = 95; im.color_mode = "RGB"
    e = sc.eevee
    e.use_raytracing = True
    e.ray_tracing_method = "SCREEN"
    try:
        e.ray_tracing_options.resolution_scale = "2"
    except Exception:
        pass
    e.use_shadows = True
    e.shadow_ray_count = 2
    e.shadow_step_count = 8
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = 0.0


def cut_keys(frame=1129):
    """Every key on the last frame before the cut holds (CONSTANT) so nothing eases across it."""
    ids = list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.cameras)
    ids += [m.node_tree for m in list(bpy.data.materials) + list(bpy.data.worlds) if m.node_tree]
    for idb in ids:
        for fc in zc.fcurves(idb):
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) == frame:
                    kp.interpolation = "CONSTANT"


def shiva_clear_report(f0=1300, f1=1343):
    """Frames where a moving plaster piece or crumb is between the camera and the Shiva figure (screen overlap)."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    shiva = [o for o in bpy.data.collections["DEITIES"].objects if "budda" in o.name][0]
    movers = [o for o in bpy.data.collections["PLASTER_CHUNKS"].objects if not o["remnant"]]
    movers += [o for o in bpy.data.collections["FX"].objects if o.name.startswith("Crumb")]
    bad = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        cam = sc.camera
        sb = [w2c(sc, cam, shiva.matrix_world @ Vector(c)) for c in shiva.bound_box]
        sx0, sx1 = min(p.x for p in sb), max(p.x for p in sb); sy0, sy1 = min(p.y for p in sb), max(p.y for p in sb)
        sd = min(p.z for p in sb)
        for o in movers:
            if o.hide_render:
                continue
            ob = [w2c(sc, cam, o.matrix_world @ Vector(c)) for c in o.bound_box]
            if min(p.z for p in ob) >= sd:
                continue
            ox0, ox1 = min(p.x for p in ob), max(p.x for p in ob); oy0, oy1 = min(p.y for p in ob), max(p.y for p in ob)
            if ox1 > sx0 and ox0 < sx1 and oy1 > sy0 and oy0 < sy1:
                bad.append((f, o.name))
    fr = sorted({b[0] for b in bad})
    print("SHIVA CLEAR: %d overlapping (frame, piece) pairs in %d-%d; frames %s" % (len(bad), f0, f1, fr[:20]))
    print("   first:", bad[:6])
    sc.frame_set(F0)


def build():
    clear_anim()
    cam, tgt, P, T = build_camera()
    build_light()
    build_rain(P, T)
    build_rule_vis()
    events = build_fall()
    build_crumbs(events)
    build_dust(events, P)
    cut_keys(1129)
    for fc in zc.fcurves(sc):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) == 1129:
                kp.interpolation = "CONSTANT"
    shiva_clear_report()
    render_settings()
    rep = wk.camera_report(cam, F0, F1)
    print("CAMERA REPORT", rep)
    sc.frame_set(F0)
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
    print("SAVED", bpy.data.filepath)


def stills(frames, pct, outdir):
    os.makedirs(outdir, exist_ok=True)
    r = sc.render
    r.resolution_percentage = pct
    r.use_overwrite = True; r.use_placeholder = False
    for f in frames:
        sc.frame_set(f)
        r.filepath = os.path.join(outdir, "%04d.jpg" % f)
        bpy.ops.render.render(write_still=True)
        print("STILL", f)


if argv and argv[0] == "stills":
    fr = [int(x) for x in argv[1].split(",")]
    pct = int(argv[2]) if len(argv) > 2 else 50
    od = argv[3] if len(argv) > 3 else os.path.join(HERE, "macro_stills")
    stills(fr, pct, od)
else:
    build()
