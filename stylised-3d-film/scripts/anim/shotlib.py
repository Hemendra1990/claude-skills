# shotlib.py - Gangasagar stylised film: everything a shot script needs.
# One shot = one script anim3d/shots/sNN.py building a scene for its own global frame range (30 fps, frame 1 = 0.0 s),
# rendering into ONE shared folder frames/<mode>/####.png so the finish step reads the film as one sequence.
#   Blender -b --factory-startup --python anim3d/shots/s09.py -- [--draft|--final] [--still F] [--save]
import bpy, sys, os, math, random, re
ROOT = "/Users/hemendra/gangasagar-short"
sys.path.insert(0, ROOT + "/world"); sys.path.insert(0, ROOT + "/cast/kit"); sys.path.insert(0, ROOT + "/anim3d")
import wkit as W, env as E, poses, sheetlib, retarget as RT
from mathutils import Vector, Euler, Quaternion, Matrix

FPS = 30
END_FRAME = 1686                                   # 56.2 s mix
PROPS = ROOT + "/world/props/%s.blend"
CAST = ROOT + "/cast/out/cast_all.blend"


def _shot_times():
    t = {}
    for m in re.finditer(r"@shot\((\d+),\s*([\d.]+),\s*([\d.]+)\)", open(ROOT + "/anim/animatic.py").read()):
        t[int(m.group(1))] = (float(m.group(2)), float(m.group(3)))
    return t


TIMES = _shot_times()


def frames(n):
    """Global frame range of shot n: starts at its t0, runs to the frame before the next shot (contiguous film)."""
    f0 = int(round(TIMES[n][0] * FPS)) + 1
    f1 = (int(round(TIMES[n + 1][0] * FPS))) if n + 1 in TIMES else END_FRAME
    return f0, f1


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = {"mode": "draft", "still": None, "save": "--save" in a}
    if "--final" in a:
        out["mode"] = "final"
    if "--still" in a:
        out["still"] = [int(x) for x in a[a.index("--still") + 1].split(",")]
    return out


# ---------------------------------------------------------------- scene
def new_shot(n, elev=40, rot=200, **sky):
    W.clear()
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    _COLL.clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    f0, f1 = frames(n)
    sc.frame_start, sc.frame_end = f0, f1
    sc.frame_set(f0)
    sc["shot"] = n
    E.sky(elev=elev, rot=rot, **sky)
    return f0, f1


_COLL = {}


def _append(blend, name):
    with bpy.data.libraries.load(blend, link=False) as (s, d):
        d.collections = [name]
    return d.collections[0]


def inst(blend, name, loc, yaw=0.0, tilt=(0.0, 0.0), scale=1.0):
    """Static prop as a collection instance (cheap; use for repeated, non-animated props)."""
    if name not in _COLL:
        c = _append(PROPS % blend, name)
        roots = [o for o in c.all_objects if o.parent is None]
        if roots:
            c.instance_offset = roots[0].location.copy()     # roots carry the side-by-side layout offset (matrix_world is stale)
        _COLL[name] = c
    e = bpy.data.objects.new(name + "_i", None); e.instance_type = "COLLECTION"; e.instance_collection = _COLL[name]
    bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw)); e.scale = (scale,) * 3
    return e


def prop(blend, name, loc, yaw=0.0, tilt=(0.0, 0.0)):
    """Animatable prop: a real copy linked into the scene. Returns (root, {short part name: object}), e.g. parts['wheel_FL']."""
    c = _append(PROPS % blend, name)
    bpy.context.scene.collection.children.link(c)
    root = [o for o in c.all_objects if o.parent is None][0]
    root.location = loc; root.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(yaw))
    parts = {o.name.split(".", 1)[1] if "." in o.name else o.name: o for o in c.all_objects if o is not root}
    for o in c.all_objects:
        for k in list(o.keys()):
            pass
    return root, parts


def rootvals(root):
    return {k: (list(root[k]) if hasattr(root[k], "__len__") else root[k]) for k in root.keys() if not k.startswith("_")}


def ground_z(x, y, top=300.0, skip=()):
    dg = bpy.context.evaluated_depsgraph_get()
    o = Vector((x, y, top))
    for _ in range(6):
        ok, loc, nrm, idx, ob, m = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
        if not ok:
            return 0.0
        if ob and (ob.name in skip or ob.name.startswith("Water")):
            o = loc - Vector((0, 0, 0.01)); continue
        return loc.z
    return 0.0


# ---------------------------------------------------------------- cast
def cast(name, as_name=None):
    """Append a fresh copy of approved character `name` (CH_<name>); returns its rig. Copies get their own action."""
    c = _append(CAST, "CH_" + name)
    bpy.context.scene.collection.children.link(c)
    rig = [o for o in c.objects if o.type == "ARMATURE"][0]
    if as_name:
        rig.name = as_name + ".rig"
    rig["char"] = name
    return rig


def place(rig, x, y, yaw=0.0, z=None):
    """Feet on the surface at (x, y) (raycast) or at z. yaw 0 = facing -Y (MPFB), +90 = facing +X."""
    rig.location = (x, y, ground_z(x, y) if z is None else z)
    rig.rotation_euler = (0, 0, math.radians(yaw))
    return rig


def face_dir(dx, dy):
    """yaw (deg) that turns a character to face the direction (dx, dy)."""
    return math.degrees(math.atan2(dx, -dy))


# old CMU clip -> Mixamo clip (motion layer v2, approved 2026-12-01: fingers, twist split, foot lock)
CLIPMAP = {"02_01": "mx_walking", "09_02": "mx_running", "18_08": "mx_talking", "19_08": "mx_talking", "18_10": "mx_shrugging",
           "13_28": "mx_waving", "13_09": "mx_standing_idle", "02_06": "mx_lifting", "22_01": "mx_reaching_out",
           "22_02": "mx_reaching_out", "13_35": "mx_walking_up_the_stairs", "40_10": "mx_standing_idle", "77_02": "mx_standing_idle",
           "141_20": "mx_standing_idle", "79_69": "mx_cheering", "22_12": "mx_stumbling", "69_69": "mx_lifting", "74_07": "mx_lifting",
           "13_04": "mx_sitting_idle", "13_27": "mx_pointing_forward", "14_20": "mx_reaching_out", "13_10": "mx_reaching_out"}
ELDER_WALK = {"Meera", "CrowdW3", "CrowdM2", "Sadhu1"}
HAND_SCALE = 1.15


def act(rig, clip, f0, nframes=None, src=None, inplace=True, append=False, step=None, ground=True, mx=True):
    """Bake mocap onto rig from global frame f0 (motion layer v2 = retarget2). Old CMU names are mapped to the matching
    Mixamo clip (fingers animate, wrists twist cleanly); a clip shorter than the shot is looped. src (old CMU 120 fps frame)
    becomes a phase offset so crowds stay out of sync. mx=False keeps the CMU clip (with solved natural fingers)."""
    import retarget2 as R2
    c = CLIPMAP.get(clip, clip) if mx else clip
    if c == "mx_walking" and rig.get("char") in ELDER_WALK:
        c = "mx_old_man_walk"
    lo, hi = R2.frame_range(c)
    st = step or (1 if c.startswith("mx_") else 4)
    length = (hi - lo) // st + 1
    n = nframes or length
    phase = 0
    if src is not None:
        phase = ((src // 4) if c.startswith("mx_") and not clip.startswith("mx_") else src) % max(1, length - 1)
    if not c.startswith("mx_"):
        lo2, hi2, first = RT.clip_info(c)
        start = (first or lo2) + 30 if src is None else src
        a, k = R2.retarget(rig, c, start=start, step=st, inplace=inplace, frame0=f0, count=n, append=append)
        done = k
    else:
        done = 0; first = True
        while done < n:
            s0 = lo + (phase if first else 0) * st
            cnt = min(n - done, (hi - s0) // st + 1)
            a, k = R2.retarget(rig, c, start=s0, step=st, inplace=inplace, frame0=f0 + done, count=cnt, append=append or not first)
            done += k; first = False
    gs = dict(rig.get("gs_scale", {})); gs.setdefault("wrist.L", HAND_SCALE); gs.setdefault("wrist.R", HAND_SCALE); rig["gs_scale"] = gs
    keep_head_scale(rig)
    if ground:
        ground_fix(rig, f0, f0 + done - 1)
    return a, done


def lowest(rig):
    """Lowest point of the character's evaluated meshes, relative to the rig origin."""
    dg = bpy.context.evaluated_depsgraph_get(); m = float("inf")
    for b in [c for c in rig.children if c.type == "MESH"]:
        ev = b.evaluated_get(dg); me = ev.to_mesh()
        if len(me.vertices):
            mw = b.matrix_world
            m = min(m, min((mw @ v.co).z for v in me.vertices))
        ev.to_mesh_clear()
    return (m if m != float("inf") else rig.matrix_world.translation.z) - rig.matrix_world.translation.z


def ground_fix(rig, f0, f1, samples=7):
    """The CMU retarget leaves the soles 5-12 cm above the rig origin (lowest joint, not the mesh sole, is grounded;
    found by shot group A 2026-12-01). Push the character down by one offset (minimum over sampled frames) so the lowest
    vertex sits on the origin surface. Idempotent: resets delta_location first."""
    sc = bpy.context.scene; keep = sc.frame_current
    rig.delta_location = (0, 0, 0)
    lows = []
    for k in range(samples):
        sc.frame_set(int(f0 + (f1 - f0) * k / max(1, samples - 1))); lows.append(lowest(rig))
    rig.delta_location = (0, 0, -min(lows))
    sc.frame_set(keep)
    return min(lows)


def keep_head_scale(rig):
    for bn, s in dict(rig.get("gs_scale", {})).items():
        if bn in rig.pose.bones:
            rig.pose.bones[bn].scale = (s, s, s)


def hold_pose(rig, fn, f, *a, **kw):
    """Key a hand-made pose (poses.* / sheetlib.* function) on every bone at frame f."""
    fn(rig, *a, **kw)
    keep_head_scale(rig)
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=f)
    rig.pose.bones["root"].keyframe_insert("location", frame=f)


def walk_path(rig, pts, f0, f1, z_fn=None, turn=True):
    """Move the rig object along polyline pts [(x,y),...] from f0 to f1 at constant speed (use with an in-place walk clip).
    Feet follow the surface (raycast) unless z_fn given."""
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(a, b))
    tot = L[-1]
    for f in range(f0, f1 + 1, 2):
        s = tot * (f - f0) / max(1, f1 - f0)
        k = max(i for i in range(len(L)) if L[i] <= s) if s < tot else len(pts) - 2
        k = min(k, len(pts) - 2)
        t = (s - L[k]) / max(1e-6, L[k + 1] - L[k])
        x = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t; y = pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t
        z = z_fn(x, y) if z_fn else ground_z(x, y)
        rig.location = (x, y, z); rig.keyframe_insert("location", frame=f)
        if turn:
            dx, dy = pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]
            rig.rotation_euler = (0, 0, math.radians(face_dir(dx, dy))); rig.keyframe_insert("rotation_euler", frame=f)
    linear(rig)


def linear(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    for fc in RT._fcurves(ad.action):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def key(ob, f, loc=None, rot=None, scale=None, ease=True):
    """Key object transform at frame f (rot in degrees). Bezier keys ease in/out (motivated camera/prop moves)."""
    if loc is not None:
        ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None:
        ob.rotation_euler = tuple(math.radians(r) for r in rot); ob.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        ob.scale = scale if hasattr(scale, "__len__") else (scale,) * 3; ob.keyframe_insert("scale", frame=f)
    if not ease:
        linear(ob)


def smile(rig, v=0.6, f=None, open_=0.0):
    body = [c for c in rig.children if c.type == "MESH" and c.data.shape_keys and "x_mouth-corner-puller" in c.data.shape_keys.key_blocks]
    for b in body:
        ks = b.data.shape_keys.key_blocks
        for k, val in (("x_mouth-corner-puller", v), ("x_eye-left-slit", v * 0.25), ("x_eye-right-slit", v * 0.25), ("x_mouth-open", open_)):
            if k in ks:
                ks[k].value = val
                if f is not None:
                    ks[k].keyframe_insert("value", frame=f)


def blink(rig, frames_):
    body = [c for c in rig.children if c.type == "MESH" and c.data.shape_keys and "x_eye-left-closure" in c.data.shape_keys.key_blocks]
    for b in body:
        ks = b.data.shape_keys.key_blocks
        for f in frames_:
            for k in ("x_eye-left-closure", "x_eye-right-closure"):
                for ff, v in ((f - 2, 0.0), (f, 1.0), (f + 3, 0.0)):
                    ks[k].value = v; ks[k].keyframe_insert("value", frame=ff)


# ---------------------------------------------------------------- camera
def camera(keys, lens=28.0, name="Cam", shake=0.0, seed=1):
    """keys: [(frame, (x,y,z), (tx,ty,tz)), ...] eased Bezier moves toward a tracked target; lens may also be a list
    [(frame, mm), ...]. shake = handheld wobble (m) for action beats."""
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0; cam.data.clip_start = 0.05; cam.data.clip_end = 40000
    tgt = bpy.data.objects.new(name + ".target", None); bpy.context.scene.collection.objects.link(tgt)
    tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    for f, p, t in keys:
        key(cam, f, loc=p); key(tgt, f, loc=t)
    if isinstance(lens, (list, tuple)):
        for f, mm in lens:
            cam.data.lens = mm; cam.data.keyframe_insert("lens", frame=f)
    else:
        cam.data.lens = lens
    if shake > 0:
        for ob in (cam,):
            n = ob.animation_data.action
            for fc in RT._fcurves(n):
                if fc.data_path == "location":
                    m = fc.modifiers.new("NOISE"); m.scale = 18.0; m.strength = shake; m.phase = seed * 7.0 + fc.array_index * 13.0
    return cam


# ---------------------------------------------------------------- effects
def foam_mat(name="Foam"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1); b.inputs["Roughness"].default_value = 0.6
    b.inputs["Emission Color"].default_value = (0.9, 0.95, 1.0, 1); b.inputs["Emission Strength"].default_value = 0.15
    return m


def spray(emitter_obj, f0, f1, rate=2500, size=0.12, speed=(6.0, 3.0), life=22, name="Spray", gravity=1.0):
    """White droplet spray from an emitter mesh (e.g. a plane at a hull's bow / under a hovercraft skirt), particles
    rendered as small spheres. speed = (normal velocity, random)."""
    ps_mod = emitter_obj.modifiers.new(name, "PARTICLE_SYSTEM")
    ps = ps_mod.particle_system; st = ps.settings
    st.count = int(rate * (f1 - f0) / FPS); st.frame_start = f0; st.frame_end = f1; st.lifetime = life; st.lifetime_random = 0.5
    st.normal_factor = speed[0]; st.factor_random = speed[1]; st.effector_weights.gravity = gravity
    st.particle_size = size; st.size_random = 0.6
    drop = bpy.data.objects.get("_drop")
    if drop is None:                                   # mesh centred on its origin; the object (not the mesh) is parked away
        drop = W.sphere("_drop", (0, 0, 0), (1, 1, 1), foam_mat(), seg=8, rings=5)
        drop.location = (0, 0, -500)
    drop.hide_render = False
    ps.point_cache.frame_start = f0 - 5; ps.point_cache.frame_end = f1 + 5      # default cache stops at frame 250
    st.render_type = "OBJECT"; st.instance_object = drop
    st.use_rotations = False
    emitter_obj.show_instancer_for_render = False
    return ps


def emitter(name, loc, size=(1, 1), rot=(0, 0, 0), parent=None):
    o = W.box(name, loc, (size[0], size[1], 0.01), None, rot=rot)
    if parent:
        mw = o.matrix_world.copy(); o.parent = parent; o.matrix_world = mw
    o.hide_render = False
    return o


def wake(parent, length=60.0, width=7.0, f0=None, f1=None, name="Wake", z=0.03, y0=-12.0, bow=None):
    """Foam wake for a moving boat: a Kelvin V from the bow plus a prop-wash band from the stern (y0), lying on the
    water and following the boat. (The first version rendered invisible - foam fell below its threshold near the hull;
    this uses shot group B's foam_v, found 2026-12-01.)"""
    import lib_b
    bow = (-y0 - 0.5) if bow is None else bow
    return lib_b.foam_v(name, parent, (0.0, bow), half_angle=19.0, length=length + (bow - y0), w0=0.6, w1=width * 0.6, z=z,
                        wash=(y0, length * 0.6, width * 0.3, width * 0.8))


# ---------------------------------------------------------------- render
def lock_feet():
    """Pin planted feet of every free-standing character (not parented to a moving boat, not hidden) - motion layer v2."""
    import retarget2 as R2
    sc = bpy.context.scene
    rigs = [o for o in sc.objects if o.type == "ARMATURE" and o.get("char") and o.parent is None and not o.get("no_footlock")
            and not any(c.hide_render for c in o.users_collection) and o.animation_data and o.animation_data.action]
    if rigs:
        try:
            R2.foot_lock_many(rigs, sc.frame_start, sc.frame_end)
        except Exception as e:
            print("FOOTLOCK skip", e)


def render(opts, look_haze=0.3):
    sc = bpy.context.scene
    n = sc["shot"]
    if not sc.get("feet_locked"):
        lock_feet(); sc["feet_locked"] = 1
    res = (1080, 1920) if opts["mode"] == "final" else (540, 960)
    E.render_setup(res=res, samples=48 if opts["mode"] == "final" else 16, haze=look_haze)
    sc.render.use_motion_blur = False
    out = os.path.join(ROOT, "frames", opts["mode"])
    os.makedirs(out, exist_ok=True)
    if opts["save"]:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "anim3d", "blend", "s%02d.blend" % n))
    if opts["still"]:
        for f in opts["still"]:
            sc.frame_set(f); sc.render.filepath = os.path.join(ROOT, "anim3d", "stills", "s%02d_%04d.png" % (n, f))
            bpy.ops.render.render(write_still=True)
            print("STILL", n, f)
        return
    sc.render.filepath = out + "/"
    sc.render.image_settings.file_format = "JPEG" if opts["mode"] == "draft" else "PNG"
    if opts["mode"] == "draft":
        sc.render.image_settings.quality = 88
    bpy.ops.render.render(animation=True)
    print("RENDERED", n, sc.frame_start, sc.frame_end)


def cut_gap(obj, lo, hi):
    """Delete the part of obj (this shot's own copy of the mesh) inside the local box lo..hi - e.g. open a boarding gate
    in a ferry's railing."""
    import bmesh
    obj.data = obj.data.copy()
    b = bmesh.new(); b.from_mesh(obj.data)
    kill = [v for v in b.verts if all(lo[i] <= v.co[i] <= hi[i] for i in range(3))]
    bmesh.ops.delete(b, geom=kill, context="VERTS")
    b.to_mesh(obj.data); b.free()
    return len(kill)
