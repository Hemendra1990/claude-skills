# film.py - assembles "आख़िरी ट्रेन" into one .blend: platform set + cast + train + Kalu + props, keyed from shots.py.
#   Blender -b out/platform.blend --python film.py -- [--out out/film.blend] [--upto FRAME] [--preview]
# Everything a shot needs is data in shots.py (camera from/to/look/lens, actor keys and walks, train, dog, lamps, weather);
# this file turns it into keys. Arjun is excluded from every reflection (plane probe + glossy rays): the twist.
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
SK = os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts")
sys.path.insert(0, HERE); sys.path.insert(0, SK)
import poses, train, zd_compat as zc          # (vkit was imported here but unused; it needs the MPFB add-on)
from mathutils import Vector as V, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
sc = bpy.context.scene
FPS = 30; sc.render.fps = FPS
CAST = opt("--cast", os.environ.get("AAKHRI_CAST", "mpfb"))          # "anime": VRoid cast (cast_anime.py), else MPFB
CHARS = os.path.join(HERE, "out", "chars_anime.blend" if CAST == "anime" else "chars.blend")


# ------------------------------------------------------------------ cast
def load_cast():
    with bpy.data.libraries.load(CHARS, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith("CH_")]
    for c in dst.collections:
        sc.collection.children.link(c)
    for o in bpy.data.collections["CH_Arjun"].all_objects:          # sneakers: geometry above the ankle removed (it poked through the hems)
        if o.type == "MESH" and "shoes" in o.name.lower():
            vs = o.data.vertices; zs = [v.co.z for v in vs]; z0, z1 = min(zs), max(zs); cut = z0 + 0.42 * (z1 - z0)
            vg = o.vertex_groups.new(name="shoe_low"); vg.add([v.index for v in vs if v.co.z <= cut], 1.0, "REPLACE")
            mk = o.modifiers.new("hide_tops", "MASK"); mk.vertex_group = "shoe_low"
            o.modifiers.move(len(o.modifiers) - 1, 0)
    for o in bpy.data.collections["CH_Arjun"].all_objects:          # the twist: Arjun is never in a reflection
        if o.type == "MESH":
            o.hide_probe_plane = True; o.visible_glossy = False


class Actor:
    def __init__(self, name):
        coll = bpy.data.collections["CH_" + name]; self.name = name; self.coll = coll
        self.rig = [o for o in coll.all_objects if o.type == "ARMATURE"][0]
        self.body = next(o for o in coll.all_objects if o.type == "MESH" and o.data.shape_keys
                         and any(k.name.startswith("x_") for k in o.data.shape_keys.key_blocks))
        self.lift = {}; self.rig.rotation_mode = "XYZ"

    def key(self, f, pose, xy, z=0.0, facing=0.0, face=None, hold=False):
        """facing: degrees about Z, 0 = faces -Y (toward the station building), 90 = +X, 180 = +Y (the tracks), -90 = -X."""
        rig = self.rig; tag = pose.__name__
        if tag not in self.lift:
            ad = rig.animation_data; act = ad.action if ad else None
            if act is not None: ad.action = None
            rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0); poses.reset(rig); pose(rig); poses.ground(rig)
            self.lift[tag] = rig.location.z if abs(rig.location.z) < 5 else 0.0
            if CAST == "anime" and "sit" in tag:             # anime legs are shorter: benches 0.42 m (props_bk.SEAT), buttocks 2 cm into the seat
                pb = rig.pose.bones; hp = rig.matrix_world @ ((pb["upperleg01.L"].head + pb["upperleg01.R"].head) / 2)
                dg = bpy.context.evaluated_depsgraph_get(); low = None
                for o in rig.children:
                    if o.type != "MESH" or o.parent_type == "BONE" or o.hide_render: continue
                    oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
                    for v in me.vertices:
                        q = mw @ v.co
                        if abs(q.x - hp.x) < 0.25 and abs(q.y - hp.y) < 0.12 and q.z < hp.z: low = q.z if low is None else min(low, q.z)
                    oe.to_mesh_clear()
                if low is not None:
                    self.lift[tag] += 0.40 - low; print("SIT %s %s seat lift %+.3f" % (self.name, tag, 0.40 - low))
            if act is not None: ad.action = act
        poses.reset(rig); units = pose(rig) or {}
        rig.location = (xy[0], xy[1], z + self.lift[tag]); rig.rotation_euler = (0, 0, math.radians(facing))
        rig.keyframe_insert("location", frame=f); rig.keyframe_insert("rotation_euler", frame=f)
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=f); pb.keyframe_insert("location", frame=f)
        want = dict(units, **(face or {}))
        for k in self.body.data.shape_keys.key_blocks:
            if k.name.startswith("x_") and k.name not in ("x_mouth-open", "x_eye-left-closure", "x_eye-right-closure"):
                k.value = want.get(k.name[2:].replace("-", "_"), 0.0); k.keyframe_insert("value", frame=f)
        if hold:
            self.constant(f)

    def constant(self, f):
        for fc in zc.fcurves(self.rig):
            for kp in fc.keyframe_points:
                if abs(kp.co.x - f) < 0.5: kp.interpolation = "CONSTANT"

    def visible(self, ranges, last):
        """ranges: [(f0, f1)] where the actor renders; hidden elsewhere (hidden actors cost nothing in EEVEE)."""
        objs = [o for o in self.coll.all_objects]
        for o in objs:
            o.hide_render = True; o.keyframe_insert("hide_render", frame=0)
            for a, b in ranges:
                o.hide_render = False; o.keyframe_insert("hide_render", frame=a)
                o.hide_render = True; o.keyframe_insert("hide_render", frame=b + 1)
            for fc in zc.fcurves(o):
                if fc.data_path == "hide_render":
                    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

    def mouth(self, curves, f0, f1):
        """lip sync: every frame of the visible range gets the audio visemes; the pose's own corner/pursing value is
        kept as a base (a smile stays a smile) and the speech shapes are added on top"""
        kb = self.body.data.shape_keys.key_blocks
        for name, curve in curves.items():
            k = kb.get(name)
            if k is None: continue
            for f in range(f0, f1 + 1):
                v = curve[f] if f < len(curve) else 0.0
                prev = curve[f - 1] if 0 < f <= len(curve) else 0.0
                if name == "x_mouth-open" or v > 0.01 or prev > 0.01:      # extra shapes: key only around speech
                    k.value = min(1.0, v + (0.0 if name == "x_mouth-open" else self.base(name, f))); k.keyframe_insert("value", frame=f)

    def base(self, name, f):
        """the pose's own value of a face key at frame f (from the pose keys set at shot starts)"""
        sk = self.body.data.shape_keys
        for fc in zc.fcurves(sk):
            if fc.data_path == 'key_blocks["%s"].value' % name:
                if not hasattr(self, "_basecache"): self._basecache = {}
                if name not in self._basecache:
                    self._basecache[name] = sorted((kp.co.x, kp.co.y) for kp in fc.keyframe_points)
                pts = self._basecache[name]; val = 0.0
                for x, yv in pts:
                    if x <= f: val = yv
                    else: break
                return val
        return 0.0

    def blinks(self, f0, f1, seed):
        rnd = random.Random(seed); f = f0 + rnd.randint(10, 60)
        ks = self.body.data.shape_keys.key_blocks
        while f < f1 - 6:
            for df, v in ((0, 0.0), (2, 1.0), (4, 1.0), (6, 0.0)):
                for nm in ("x_eye-left-closure", "x_eye-right-closure"):
                    ks[nm].value = v; ks[nm].keyframe_insert("value", frame=f + df)
            f += rnd.randint(75, 150)


# ------------------------------------------------------------------ poses for this film (rig -> face units)
FLAT = (0.0, -0.89, -0.46)
def p_stand(rig):
    poses.relaxed(rig, out=7.0, bend=12.0, legs=0.45); return {}
def p_stand_b(rig):          # weight shift + head tilt: the second standing pose so holds breathe
    poses.relaxed(rig, out=8.0, bend=14.0, legs=0.5, asym=0.4); poses.head(rig, tilt=4.0, nod=2.0); return {}
def p_look_down(rig):
    poses.relaxed(rig, out=6.0, bend=12.0, legs=0.45); poses.head(rig, nod=22.0); poses.spine(rig, fwd=6.0); return {"eyebrows_left_inner_up": 0.4, "eyebrows_right_inner_up": 0.4}
def p_look_left(rig):
    poses.relaxed(rig); poses.head(rig, yaw=35.0); return {}
def p_look_right(rig):
    poses.relaxed(rig); poses.head(rig, yaw=-35.0); return {}
def p_talk(rig):
    poses.relaxed(rig, out=8.0, bend=20.0, legs=0.45)
    poses.arm(rig, "R", (0.16, -0.30, -1.0), (0.12, -0.95, 0.15), palm=(0.2, 0.0, 1.0)); poses.curl(rig, "R", 18.0, thumb=8.0)
    poses.head(rig, nod=-3.0); return {}
def p_talk_b(rig):
    poses.relaxed(rig, out=9.0, bend=24.0, legs=0.45)
    poses.arm(rig, "L", (0.18, -0.35, -1.0), (0.20, -0.95, 0.25), palm=(-0.2, 0.0, 1.0)); poses.curl(rig, "L", 14.0, thumb=6.0)
    poses.head(rig, nod=2.0, tilt=-4.0); return {}
def p_angry(rig):
    poses.relaxed(rig, out=18.0, bend=30.0, legs=0.55); poses.spine(rig, fwd=8.0); poses.head(rig, nod=-6.0)
    for s in ("L", "R"): poses.curl(rig, s, 80.0, thumb=40.0)
    return {"eyebrows_left_down": 0.9, "eyebrows_right_down": 0.9, "mouth_compression": 0.3}
def p_point_down(rig):
    poses.relaxed(rig, out=6.0, bend=10.0, legs=0.45)
    poses.arm(rig, "R", (0.20, -0.75, -0.65), (0.10, -0.80, -0.60), palm=(0.0, 0.3, -1.0)); poses.curl(rig, "R", 70.0, fingers=(3, 4, 5), thumb=35.0)
    poses.head(rig, nod=18.0); return {"eyebrows_left_inner_up": 0.5, "eyebrows_right_inner_up": 0.5}
def p_sad(rig):
    poses.relaxed(rig, out=4.0, bend=8.0, legs=0.4); poses.head(rig, nod=16.0); poses.spine(rig, fwd=5.0)
    return {"eyebrows_left_inner_up": 0.8, "eyebrows_right_inner_up": 0.8, "mouth_depression": 0.5}
def p_scared(rig):
    poses.relaxed(rig, out=12.0, bend=40.0, legs=0.55); poses.spine(rig, fwd=-6.0); poses.head(rig, nod=-8.0)
    return {"eye_left_opened_up": 0.8, "eye_right_opened_up": 0.8, "eyebrows_left_up": 0.7, "eyebrows_right_up": 0.7}
def p_smile(rig):
    poses.relaxed(rig, out=7.0, bend=12.0, legs=0.45); poses.head(rig, tilt=6.0); return {"mouth_corner_puller": 0.55, "eye_left_slit": 0.2, "eye_right_slit": 0.2}
def p_lantern(rig):          # Ramesh: lantern held out in the right hand
    poses.relaxed(rig, out=6.0, bend=12.0, legs=0.45)
    poses.arm(rig, "R", (0.22, -0.30, -1.0), (0.10, -1.0, 0.05), palm=(-1.0, 0.0, 0.0)); poses.curl(rig, "R", 75.0, thumb=40.0); return {}
def p_nod_lantern(rig):
    u = p_lantern(rig); poses.head(rig, nod=14.0); poses.spine(rig, fwd=6.0); return {"mouth_corner_puller": 0.3}
def p_pour(rig):             # Mohan: both hands forward at the counter (kettle / cup)
    poses.relaxed(rig, out=6.0, legs=0.45); poses.spine(rig, fwd=10.0); poses.head(rig, nod=14.0)
    for s in ("L", "R"): poses.arm(rig, s, (0.12, -0.6, -0.78), (-0.12, -0.9, 0.32), palm=(0.0, 0.0, -1.0)); poses.curl(rig, s, 55.0, thumb=30.0)   # hands above the counter top (z 1.04)
    return {}
def p_pour_out(rig):         # Mohan tips the cup over the tracks
    poses.relaxed(rig, out=6.0, legs=0.45); poses.spine(rig, fwd=14.0); poses.head(rig, nod=22.0)
    poses.arm(rig, "R", (0.2, -0.85, -0.5), (0.1, -0.9, -0.4), palm=(1.0, 0.0, -0.4)); poses.curl(rig, "R", 55.0, thumb=30.0)
    return {"eyebrows_left_inner_up": 0.6, "eyebrows_right_inner_up": 0.6}
def p_hands_window(rig):     # Meera's palm on the coach window
    poses.relaxed(rig, out=6.0, legs=0.45)
    poses.arm(rig, "R", (0.38, -0.55, -0.25), (0.25, -0.45, 0.85), palm=(0.0, -1.0, 0.0)); return {"mouth_corner_puller": 0.35}   # palm on the glass beside her face
def p_sit_window(rig):      # Meera seated at the coach window, palm on the glass, a real smile
    p_sit(rig); poses.head(rig, nod=-4.0)
    poses.arm(rig, "R", (0.10, -0.6, -0.2), (0.05, -0.3, 0.95), palm=(0.0, -1.0, 0.0)); return {"mouth_corner_puller": 0.45}
def p_diya(rig):             # Meera sets the diya on the rail: both hands forward, low
    poses.relaxed(rig, out=4.0, legs=0.45); poses.spine(rig, fwd=18.0); poses.head(rig, nod=20.0)
    for s in ("L", "R"): poses.arm(rig, s, (0.06, -0.6, -0.75), (-0.2, -0.95, 0.05), palm=(0.0, 0.0, 1.0)); poses.curl(rig, s, 30.0, thumb=10.0)
    return {"eyebrows_left_inner_up": 0.4, "eyebrows_right_inner_up": 0.4}
def p_watch(rig):            # Arjun looks at his wrist watch
    poses.relaxed(rig, out=6.0, legs=0.45); poses.head(rig, nod=24.0)
    poses.arm(rig, "L", (0.25, -0.35, -0.9), (-0.55, -0.70, 0.40), palm=(0.0, 0.0, 1.0)); return {}
def p_phone(rig):
    poses.relaxed(rig, out=6.0, legs=0.45); poses.head(rig, nod=26.0)
    poses.arm(rig, "R", (0.2, -0.3, -0.95), (-0.3, -0.85, 0.45), palm=(0.0, 0.2, 1.0)); poses.curl(rig, "R", 35.0, thumb=10.0); return {}
def p_phone_ear(rig):
    poses.relaxed(rig, out=6.0, legs=0.45); poses.head(rig, tilt=-8.0)
    poses.arm(rig, "R", (0.55, -0.35, -0.75), (-0.42, 0.02, 0.9), palm=(-1.0, 0.0, 0.0)); poses.curl(rig, "R", 40.0, thumb=15.0); return {}   # hand at the ear, elbow out (was sunk into the shoulder)
def p_sit(rig):
    poses.reset(rig)
    for s in ("L", "R"): poses.leg(rig, s, (0.06, -0.97, 0.18), (0.04, 0.15, -1.0), foot=FLAT)   # knees a little above the hips: seated ON a 0.46 m bench, feet on the floor
    poses.spine(rig, fwd=4.0); poses.arm(rig, "L", (0.15, -0.3, -1.0), (0.1, -0.9, -0.3)); poses.arm(rig, "R", (-0.05, -0.3, -1.0), (-0.1, -0.9, -0.3)); return {}
def p_lie_dog(rig):
    return {}
def walk_pose(phase):
    def fn(rig):
        poses.reset(rig); poses.spine(rig, fwd=4.0)
        front, back = ("L", "R") if phase in (0, 1) else ("R", "L")
        if phase in (0, 2):
            poses.leg(rig, front, (0.03, -0.40, -1.0), (0.03, -0.16, -1.0), foot=(0.0, -0.97, -0.24))
            poses.leg(rig, back, (0.03, 0.20, -1.0), (0.03, 0.60, -1.0), foot=(0.0, -0.50, -0.87))
            poses.arm(rig, back, (0.12, -0.42, -1.0), (0.05, -0.80, -0.70), palm=(-1, 0, 0)); poses.arm(rig, front, (0.14, 0.30, -1.0), (0.12, 0.10, -1.0), palm=(-1, 0, 0))
        else:
            poses.leg(rig, front, (0.03, 0.02, -1.0), (0.03, 0.02, -1.0), foot=FLAT); poses.leg(rig, back, (0.03, -0.12, -1.0), (0.03, 0.42, -1.0), foot=(0.0, -0.55, -0.83))
            for s in ("L", "R"): poses.arm(rig, s, (0.12, -0.02, -1.0), (0.08, -0.20, -1.0), palm=(-1, 0, 0))
        for s in ("L", "R"): poses.curl(rig, s, 22.0, thumb=8.0)
        return {}
    fn.__name__ = "walk%d" % phase; return fn
def run_pose(phase):
    def fn(rig):
        poses.reset(rig); poses.spine(rig, fwd=14.0)
        front, back = ("L", "R") if phase in (0, 1) else ("R", "L")
        if phase in (0, 2):
            poses.leg(rig, front, (0.03, -0.75, -0.65), (0.03, 0.05, -1.0), foot=(0.0, -0.97, -0.24))
            poses.leg(rig, back, (0.03, 0.45, -0.9), (0.03, 0.95, -0.3), foot=(0.0, -0.3, -0.95))
            poses.arm(rig, back, (0.15, -0.55, -0.8), (0.05, -0.95, 0.3), palm=(-1, 0, 0)); poses.arm(rig, front, (0.15, 0.5, -0.85), (0.1, -0.2, -0.8), palm=(-1, 0, 0))
        else:
            poses.leg(rig, front, (0.03, -0.1, -1.0), (0.03, 0.6, -0.8), foot=FLAT); poses.leg(rig, back, (0.03, 0.2, -1.0), (0.03, 0.9, -0.4), foot=(0.0, -0.55, -0.83))
            for s in ("L", "R"): poses.arm(rig, s, (0.15, -0.1, -1.0), (0.1, -0.8, 0.2), palm=(-1, 0, 0))
        for s in ("L", "R"): poses.curl(rig, s, 40.0, thumb=15.0)
        return {"mouth_open": 0.3}
    fn.__name__ = "run%d" % phase; return fn
def climb_pose(phase):
    """stairs: like walking but the leading knee lifts onto the next step (risers 0.215 m)"""
    def fn(rig):
        poses.reset(rig); poses.spine(rig, fwd=8.0)
        front, back = ("L", "R") if phase in (0, 1) else ("R", "L")
        if phase in (0, 2):
            poses.leg(rig, front, (0.03, -0.88, -0.47), (0.03, 0.0, -1.0), foot=FLAT)        # knee up 62 deg: foot +0.24 m, +0.4 m forward
            poses.leg(rig, back, (0.03, 0.15, -1.0), (0.03, 0.32, -1.0), foot=(0.0, -0.55, -0.83))
        else:
            poses.leg(rig, front, (0.03, -0.35, -1.0), (0.03, 0.05, -1.0), foot=FLAT); poses.leg(rig, back, (0.03, 0.05, -1.0), (0.03, 0.2, -1.0), foot=FLAT)
        for s in ("L", "R"): poses.arm(rig, s, (0.12, -0.05, -1.0), (0.08, -0.25, -1.0), palm=(-1, 0, 0)); poses.curl(rig, s, 22.0, thumb=8.0)
        return {}
    fn.__name__ = "climb%d" % phase; return fn
def p_slip(rig):
    poses.reset(rig); poses.spine(rig, fwd=-25.0); poses.head(rig, nod=-20.0)
    poses.leg(rig, "L", (0.05, -0.9, -0.45), (0.03, -0.95, -0.2), foot=(0.0, -0.97, 0.2)); poses.leg(rig, "R", (0.03, 0.1, -1.0), (0.03, 0.4, -0.9))
    for s in ("L", "R"): poses.arm(rig, s, (0.6, 0.0, 0.8), (0.4, -0.3, 0.9))
    return {"eye_left_opened_up": 1.0, "eye_right_opened_up": 1.0, "mouth_open": 0.6}
POSES = {n[2:]: f for n, f in globals().items() if n.startswith("p_") and callable(f)}


def carrying(fn):
    """the same pose with the right arm held forward at chest height (Ramesh's lantern, lantern_through beat)"""
    def g(rig):
        u = fn(rig); poses.arm(rig, "R", (0.18, -0.75, -0.45), (0.05, -0.98, 0.1), palm=(-1.0, 0.0, 0.0)); return u
    g.__name__ = fn.__name__ + "_carry"; return g


def walk(actor, f0, f1, pts, step=7, run=False, z_of=None, phase0=0, zfix=0.0, carry=False):
    segs = [(V((*a, 0)), V((*b, 0))) for a, b in zip(pts, pts[1:])]; total = sum((b - a).length for a, b in segs)
    n = max(1, int(round((f1 - f0) / step))); keyed = []
    for i in range(n + 1):
        f = int(round(f0 + (f1 - f0) * i / n)); d = total * i / n
        for a, b in segs:
            L = (b - a).length
            if d <= L or (a, b) == segs[-1]:
                p = a + (b - a) * (min(d, L) / max(L, 1e-6)); dv = b - a; break
            d -= L
        facing = math.degrees(math.atan2(dv.x, -dv.y))
        if z_of:                                         # on stairs the body rides on the LOWER foot's step
            u = dv.normalized() * 0.18 if dv.length > 1e-6 else V((0, 0, 0))
            za, zb = z_of(p - u), z_of(p + u)            # behind / ahead
            zz = min(za, zb) if zb >= za else max(za, zb)   # up: ride the lower step (front knee lifts); down: the upper step
            pose_fn = run_pose if run else climb_pose
        else:
            zz = zfix; pose_fn = run_pose if run else walk_pose
        pf = pose_fn((phase0 + i) % 4)
        actor.key(f, carrying(pf) if carry else pf, (p.x, p.y), zz, facing)
        keyed.append(f)
    for fc in zc.fcurves(actor.rig):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                if keyed[0] <= kp.co.x < keyed[-1]: kp.interpolation = "LINEAR"


# ------------------------------------------------------------------ props: Kalu, lantern, diya, cup, newspaper
def load_dog():
    bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/irula-short/blender/out_dog/dog.glb"))
    rig = bpy.data.objects["dog_rig"]; body = bpy.data.objects["dog_body"]
    for o in list(bpy.data.objects):
        if o.name.startswith("Icosphere"): bpy.data.objects.remove(o, do_unlink=True)
    k = bpy.data.materials.new("kalu_fur"); k.use_nodes = True; kb = k.node_tree.nodes["Principled BSDF"]   # Kalu: a black street dog
    kb.inputs["Base Color"].default_value = (0.008, 0.007, 0.007, 1); kb.inputs["Roughness"].default_value = 0.72
    kb.inputs["Specular IOR Level"].default_value = 0.1; kb.inputs["Sheen Weight"].default_value = 0.12; kb.inputs["Sheen Tint"].default_value = (0.3, 0.27, 0.25, 1)
    for ms in body.material_slots: ms.material = k
    rig.rotation_mode = "XYZ"
    return rig


def dog_act(rig, f0, f1, action, xy, facing):
    """NLA strip of a dog action over [f0, f1], repeated; location/heading keyed constant from f0."""
    act = bpy.data.actions.get(action)
    ad = rig.animation_data or rig.animation_data_create()
    tr = ad.nla_tracks.new(); st = tr.strips.new(action + "_%d" % f0, f0, act)
    L = act.frame_range[1] - act.frame_range[0]; st.repeat = max(1.0, (f1 - f0) / max(L, 1)); st.blend_in = 3
    rig.location = (xy[0], xy[1], 0.0); rig.rotation_euler = (0, 0, math.radians(facing))
    rig.keyframe_insert("location", frame=f0); rig.keyframe_insert("rotation_euler", frame=f0)


def lantern(ramesh):
    """hurricane lantern: warm glass chimney, dark tin base, cap and hook; lives in Ramesh's collection (hidden with him)"""
    import bmesh
    def m_(name, col, emit=0.0, ecol=None, metal=0.0, rough=0.5, alpha=1.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = col; b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
        if emit: b.inputs["Emission Color"].default_value = ecol; b.inputs["Emission Strength"].default_value = emit
        return m
    glass = m_("lantern_glass", (1.0, 0.85, 0.6, 1), 3.5, (1.0, 0.6, 0.24, 1), rough=0.1)
    tin = m_("lantern_tin", (0.05, 0.045, 0.04, 1), metal=0.7, rough=0.45)
    coll = ramesh.coll
    def part(name, r1, r2, h, z, mat):
        me = bpy.data.meshes.new(name); bb = bmesh.new()
        bmesh.ops.create_cone(bb, cap_ends=True, segments=16, radius1=r1, radius2=r2, depth=h)
        bmesh.ops.translate(bb, vec=(0, 0, z), verts=bb.verts); bb.to_mesh(me); bb.free(); me.materials.append(mat)
        o = bpy.data.objects.new(name, me); coll.objects.link(o); return o
    root = bpy.data.objects.new("lantern", None); coll.objects.link(root)
    for nm, r1, r2, h, z, mt in (("lantern_glass", 0.05, 0.042, 0.13, 0.0, glass), ("lantern_base", 0.068, 0.068, 0.045, -0.085, tin),
                                 ("lantern_cap", 0.068, 0.018, 0.06, 0.095, tin), ("lantern_hook", 0.006, 0.006, 0.09, 0.165, tin),
                                 ("lantern_guard_a", 0.056, 0.056, 0.008, 0.035, tin), ("lantern_guard_b", 0.056, 0.056, 0.008, -0.035, tin)):
        part(nm, r1, r2, h, z, mt).parent = root
    ld = bpy.data.lights.new("lantern_light", "POINT"); ld.energy = 25; ld.color = (1.0, 0.62, 0.3); ld.shadow_soft_size = 0.05
    lo = bpy.data.objects.new("lantern_light", ld); coll.objects.link(lo); lo.parent = root
    root.parent = ramesh.rig; root.parent_type = "BONE"; root.parent_bone = "wrist.R"; root.location = (0, 0.12, -0.2)
    return root


def diya():
    m = bpy.data.materials.new("diya_flame"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1.0, 0.7, 0.3, 1)
    b.inputs["Emission Color"].default_value = (1.0, 0.6, 0.18, 1); b.inputs["Emission Strength"].default_value = 9.0
    import bmesh; me = bpy.data.meshes.new("diya"); bb = bmesh.new(); bmesh.ops.create_uvsphere(bb, u_segments=12, v_segments=8, radius=0.009)
    for v in bb.verts:                                   # a small teardrop flame (reviewer: glowing ball)
        if v.co.z > 0: v.co.z *= 2.6; v.co.x *= 1 - 0.5 * v.co.z / 0.0234; v.co.y *= 1 - 0.5 * v.co.z / 0.0234
    bb.to_mesh(me); bb.free(); me.materials.append(m)
    ob = bpy.data.objects.new("diya_flame", me); sc.collection.objects.link(ob)
    ld = bpy.data.lights.new("diya_light", "POINT"); ld.energy = 6; ld.color = (1.0, 0.55, 0.2); ld.shadow_soft_size = 0.02
    lo = bpy.data.objects.new("diya_light", ld); sc.collection.objects.link(lo); lo.parent = ob
    return ob


# ------------------------------------------------------------------ camera
def make_cam():
    cd = bpy.data.cameras.new("Film Cam"); cd.clip_start = 0.05; cd.clip_end = 3000; cd.sensor_width = 36
    cam = bpy.data.objects.new("Film Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    return cam


def cam_keys(cam, f0, f1, frm, to, look, look_to, lens, lens_to, shake=0.0):
    def put(f, loc, lk, ln, ref=None):
        q = (V(lk) - V(loc)).to_track_quat("-Z", "Y")
        e = q.to_euler("XYZ", ref) if ref is not None else q.to_euler()     # compatible Euler: no 360-degree spin mid-shot
        cam.location = loc; cam.rotation_euler = e; cam.data.lens = ln
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cam.data.keyframe_insert("lens", frame=f)
        return e.copy()
    e0 = put(f0, frm, look, lens); put(f1, to or frm, look_to or look, lens_to or lens, ref=e0)
    # a cut: the key that ends the previous shot is CONSTANT so no frame interpolates across the cut
    for fc in list(zc.fcurves(cam)) + list(zc.fcurves(cam.data)):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - f1) < 0.5: kp.interpolation = "CONSTANT"
            elif abs(kp.co.x - f0) < 0.5: kp.interpolation = "BEZIER"; kp.easing = "AUTO"


# ------------------------------------------------------------------ the train: producer's Sketchfab GP7 + 3 Mark 3 coaches
TRAIN_Y, RAIL_TOP = 4.72, -0.76
def load_train():
    with bpy.data.libraries.load(os.path.join(HERE, "out", "train_bk.blend"), link=False) as (src, dst):
        dst.collections = ["TRAIN"]
    sc.collection.children.link(dst.collections[0])
    t = bpy.data.objects["TRAIN"]; t.location = (400.0, TRAIN_Y, RAIL_TOP)
    print("TRAIN loaded length %.1f coach0_x %.2f pitch %.2f" % (t["length"], t["coach0_x"], t["coach_pitch"]))
    return t


# ------------------------------------------------------------------ camera safety + per-shot character light
LAMPS_XY = [(-27 + 6 * i, (1.3 if i % 2 == 0 else -2.3)) for i in range(10)]
LAMPS_XY[5] = (3, 1.4)
PILLARS_X = list(range(-30, 15, 6))
def safe(pos, s):
    x, y, z = pos
    tr = s.get("train")
    if tr and min(tr["x0"], tr.get("x1", tr["x0"])) < 150:
        for tx in (tr["x0"], tr.get("x1", tr["x0"])):
            if tx - 1.0 <= x <= tx + 110.0 and 2.9 < y < 6.6 and z < 4.8:
                y = 2.85
    for lx, ly in LAMPS_XY:
        if abs(x - lx) < 0.5 and abs(y - ly) < 0.5 and abs(z - 2.85) < 0.55:
            z -= 0.75
    for px in PILLARS_X:
        if abs(x - px) < 0.35 and abs(y + 0.45) < 0.35 and z < 3.5:
            x = px + (0.45 if x >= px else -0.45)
    if y < -3.45 and z < 4.6:
        y = -3.45
    if -33.0 < x < 15.5 and -4.1 < y < 3.2:           # under the canopy: below the rafters (ridge 3.85, eaves 3.35) and brackets
        yedge = -4.1 if y < -0.45 else 3.2
        rz = 3.85 - 0.5 * abs(y + 0.45) / abs(yedge + 0.45) - 0.4
        if abs(y + 0.45) < 1.4: rz = min(rz, 2.45)
        z = min(z, rz)
    return (x, y, z)


def light_rig():
    out = {}
    for nm, col, size, sh in (("Key", (1.0, 0.78, 0.55), 1.0, True), ("Rim", (0.62, 0.72, 1.0), 1.2, False)):
        ld = bpy.data.lights.new(nm, "AREA"); ld.color = col; ld.size = size; ld.use_shadow = sh; ld.shape = "DISK"
        ob = bpy.data.objects.new(nm, ld); sc.collection.objects.link(ob); out[nm] = ob
    return out


def light_shot(rig, f0, cam_pos, subj, wide):
    """Warm key 50 deg off the camera axis from the lamp side, up and in front; cool rim behind the subject."""
    S, C = V(subj), V(cam_pos)
    d = (C - S); d.z = 0
    if d.length < 1e-3: d = V((0, -1, 0))
    d.normalize(); side = V((-d.y, d.x, 0))
    k = S + d * 1.6 + side * 1.4 + V((0, 0, 1.0)); r = S - d * 2.2 - side * 0.6 + V((0, 0, 1.4))
    for nm, pos, e in (("Key", k, 260 if wide else 150), ("Rim", r, 320 if wide else 200)):
        ob = rig[nm]; ob.location = pos; ob.rotation_euler = (S - pos).to_track_quat("-Z", "Y").to_euler(); ob.data.energy = e
        ob.keyframe_insert("location", frame=f0); ob.keyframe_insert("rotation_euler", frame=f0); ob.data.keyframe_insert("energy", frame=f0)
    for ob in rig.values():
        for fc in list(zc.fcurves(ob)) + list(zc.fcurves(ob.data)):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


# ------------------------------------------------------------------ life: idle sway, speech gestures, handheld camera, swinging lamps
ROLE_ACTOR = {"MEERA": "Meera", "ARJUN": "Arjun", "STATIONMASTER": "Ramesh", "CHAIWALA": "Mohan"}
IDLE = {"spine03": 0.03, "neck02": 0.03, "head": 0.07, "clavicle.L": 0.02, "clavicle.R": 0.02, "upperarm01.L": 0.025, "upperarm01.R": 0.025}
GEST = {"head": 0.10, "neck02": 0.05, "spine03": 0.04, "upperarm01.L": 0.09, "upperarm01.R": 0.11, "lowerarm01.L": 0.11, "lowerarm01.R": 0.13}


def _noise(fc, strength, scale, phase, f0=None, f1=None, blend=6):
    m = fc.modifiers.new("NOISE"); m.strength = strength; m.scale = scale; m.phase = phase; m.depth = 1
    if f0 is not None:
        m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1; m.blend_in = blend; m.blend_out = blend
    return m


def act_layer(A, S, cam):
    """Static-feel fix (house gate: subject motion): every actor breathes and sways all the time; the speaking actor
    gestures (head + arms) through each of their lines; the camera floats a little like a hand-held one."""
    rnd = random.Random(11)
    for name, a in A.items():
        fcs = {(fc.data_path, fc.array_index): fc for fc in zc.fcurves(a.rig)}
        for bone, st in IDLE.items():
            for ix in (1, 2, 3):
                fc = fcs.get(('pose.bones["%s"].rotation_quaternion' % bone, ix))
                if fc: _noise(fc, st, rnd.uniform(45, 80), rnd.uniform(0, 500))
        for it in S.TL["items"]:
            if ROLE_ACTOR.get(it.get("role")) != name: continue
            for bone, st in GEST.items():
                for ix in (1, 2, 3):
                    fc = fcs.get(('pose.bones["%s"].rotation_quaternion' % bone, ix))
                    if fc: _noise(fc, st, rnd.uniform(16, 28), rnd.uniform(0, 500), it["f0"], it["f1"], 8)
    for fc in zc.fcurves(cam):
        if fc.data_path == "rotation_euler" and fc.array_index in (0, 2): _noise(fc, 0.008, 50, rnd.uniform(0, 500))
        if fc.data_path == "location": _noise(fc, 0.02, 65, rnd.uniform(0, 500))
    print("ACT layer on", len(A), "actors")


SKIPRAY = ("rain", "Rain", "fog", "haze", "floor_probe", "Key", "Rim", "lamp_pivot")
def _clear(dg, p0, p1, own):
    d = p1 - p0; L = d.length; d.normalize(); start = p0.copy()
    for _ in range(6):
        ok, loc, nrm, idx, ob, mw = sc.ray_cast(dg, start, d, distance=L - (start - p0).length - 0.05)
        if not ok or ob.name in own: return True
        if not ob.name.startswith(SKIPRAY) and not ob.hide_render: return False
        start = loc + d * 0.02
    return True


def pick_coverage(A, S, cam, rig_l, shots, dog):
    """For each extra coverage angle, key the first candidate whose camera sees the main subject (clear ray, in frame);
    if none does, hold the previous angle across that piece (no cut)."""
    from bpy_extras.object_utils import world_to_camera_view
    owns = {n: {o.name for o in a.coll.all_objects} for n, a in A.items()}
    dogown = {o.name for o in [dog] + list(dog.children_recursive)}
    changed = held = 0
    for s in shots:
        pieces = S.subcams(s)
        if len(pieces) < 2: continue
        names = [n for n in s.get("actors", {}) if n in A]
        for j, (a_, b_, c0) in enumerate(pieces):
            if j == 0 or not c0.get("alts"): continue
            look = V(c0["look"]); mid = (a_ + b_) // 2; ok_c = None
            for c in c0["alts"]:
                frm = safe(c["from"], s); to = safe(c.get("to") or c["from"], s)
                cam_keys(cam, a_, b_, frm, to, c["look"], c.get("look_to"), c.get("lens", 32), c.get("lens_to"), 0)
                sc.frame_set(mid); dg = bpy.context.evaluated_depsgraph_get(); cp = cam.matrix_world.translation.copy()
                good = True
                if names:
                    main = min(names, key=lambda n: (A[n].rig.matrix_world.translation.xy - look.xy).length)
                    rg = A[main].rig; hb = rg.pose.bones["head"]; hp = rg.matrix_world @ ((hb.head + hb.tail) / 2)
                    target = hp if look.z > 1.0 else look
                    uv = world_to_camera_view(sc, cam, target)
                    good = uv.z > 0.3 and 0.06 < uv.x < 0.94 and 0.06 < uv.y < 0.94 and _clear(dg, cp, target, owns[main])
                if good and s.get("dog"):
                    dp = dog.matrix_world.translation + V((0, 0, 0.4)); uv = world_to_camera_view(sc, cam, dp)
                    good = not (0 < uv.x < 1 and 0 < uv.y < 1 and uv.z > 0) or _clear(dg, cp, dp, dogown)
                if good:
                    ok_c = (frm, c); break
            if ok_c:
                light_shot(rig_l, a_, ok_c[0], ok_c[1]["look"], (V(ok_c[0]) - V(ok_c[1]["look"])).length > 5.0); changed += 1
            else:                                         # no clean angle: continue the previous piece's camera (no cut)
                pc = pieces[j - 1][2]; frm = safe(pc["from"], s); to = safe(pc.get("to") or pc["from"], s)
                cam_keys(cam, a_, b_, to, to, pc.get("look_to") or pc["look"], pc.get("look_to") or pc["look"], pc.get("lens", 32), None, 0)
                light_shot(rig_l, a_, to, pc["look"], (V(to) - V(pc["look"])).length > 5.0); held += 1
    print("COVERAGE angles", changed, "held", held)


def swing_lamps():
    """hanging lanterns under the canopy sway in the wind: their light and shadows move (lamps 0-7; 8-9 are on posts)"""
    rnd = random.Random(5)
    for i in range(8):
        parts = [bpy.data.objects.get(n % i) for n in ("lamp_rod_%02d", "lamp_cage_%02d", "lamp_glass_%02d", "lampL_%02d")]
        if not all(parts): continue
        x, y = parts[1].matrix_world.translation.x, parts[1].matrix_world.translation.y
        pv = bpy.data.objects.new("lamp_pivot_%02d" % i, None); pv.location = (x, y, 3.52); sc.collection.objects.link(pv)
        bpy.context.view_layer.update()
        for o in parts:
            mw = o.matrix_world.copy(); o.parent = pv; o.matrix_parent_inverse = pv.matrix_world.inverted(); o.matrix_world = mw
        pv.rotation_mode = "XYZ"; pv.keyframe_insert("rotation_euler", frame=0)
        for fc in zc.fcurves(pv):
            if fc.array_index in (0, 1): _noise(fc, 0.11, rnd.uniform(45, 70), rnd.uniform(0, 500))
    for ng in bpy.data.node_groups:                     # rain closer to the lens (was a 3 m rain-free zone)
        for n in ng.nodes:
            if n.bl_idname == "ShaderNodeMath" and n.operation == "LESS_THAN" and abs(n.inputs[1].default_value - 3.0) < 1e-3:
                n.inputs[1].default_value = 0.8; print("RAIN clear zone 0.8 m in", ng.name)


def passengers(t, shots):
    """Life in the train: three passengers (recoloured Mohan/Ramesh copies) walk along the coaches behind the window gap,
    in every shot where the train stands at the platform. Parented to the TRAIN empty, so coordinates are train-local."""
    import world_kit as wk
    spans = [(t["coach0_x"] + k * t["coach_pitch"] + 3.2, t["coach0_x"] + k * t["coach_pitch"] + 19.8) for k in range(3)]
    stand = [s_ for s_ in shots if s_.get("train") and s_["train"].get("x0") == s_["train"].get("x1") and s_["train"]["x0"] < 100]
    if not spans or not stand: print("PASSENGERS none", len(spans), len(stand)); return
    rnd = random.Random(21); out = []
    for k, src in enumerate(("CH_Mohan", "CH_Ramesh", "CH_Mohan")):
        with bpy.data.libraries.load(CHARS, link=False) as (srcs, dst):
            dst.collections = [src]
        c = dst.collections[0]; sc.collection.children.link(c); wk.recolour(c, (0.2, 0.55, 0.8)[k])
        for o in c.all_objects:
            if o.animation_data: o.animation_data_clear()
        a = Actor(c.name[3:]); a.rig.parent = t; a.rig.matrix_parent_inverse.identity()
        ly = (0.0, 0.05, -0.05)[k]; vis = []
        for j, s_ in enumerate(stand):
            x0, x1 = spans[(k + j) % len(spans)]; dur = (s_["f1"] - s_["f0"]) / 30.0
            dist = min(x1 - x0, 1.15 * dur); start = rnd.uniform(x0, x1 - dist)
            pts = [(start, ly), (start + dist, ly)] if (j + k) % 2 == 0 else [(start + dist, ly), (start, ly)]
            walk(a, s_["f0"], s_["f1"], pts, phase0=k, zfix=getattr(S, "COACH_FLOOR", 0.49))
            vis.append((s_["f0"], s_["f1"]))
        out.append((a, vis))
    print("PASSENGERS", len(out), "in", len(stand), "train shots")
    return out


# ------------------------------------------------------------------ lip sync from the voice stems
def mouth_curve(wav, frames, lead=2):
    """Audio visemes per frame (30 fps): dict of shape-key name -> list. open = jaw from loudness (fast attack, slower
    release); pursing = rounded lips on dark voiced sounds (o/u); corner = slight spread on bright ones (i/e);
    compression = lips pressed at sharp energy dips inside speech (m/b/p). Shapes lead the audio by `lead` frames."""
    import subprocess, numpy as np
    sr = 16000; hop = sr // FPS
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", wav, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); n = min(frames, len(y) // hop)
    win = np.hanning(hop * 2); freqs = np.fft.rfftfreq(hop * 2, 1 / sr)
    rms = np.zeros(n); cen = np.zeros(n); zcr = np.zeros(n)
    for i in range(n):
        seg = y[max(0, i * hop - hop // 2): i * hop - hop // 2 + hop * 2]
        if len(seg) < hop * 2: seg = np.pad(seg, (0, hop * 2 - len(seg)))
        rms[i] = np.sqrt(np.mean(seg ** 2) + 1e-12)
        sp = np.abs(np.fft.rfft(seg * win)); band = (freqs > 80) & (freqs < 4000)
        cen[i] = (sp[band] * freqs[band]).sum() / (sp[band].sum() + 1e-9)
        zcr[i] = np.mean(np.abs(np.diff(np.sign(seg)))) / 2
    voiced_ref = np.percentile(rms[rms > 1e-3], 90) if np.any(rms > 1e-3) else 1.0
    db = 20 * np.log10(rms / voiced_ref)
    target = np.clip((db + 24) / 18, 0, 1)
    op = np.zeros(n); v = 0.0
    for i in range(n):                                   # attack fast, release slower (jaw)
        v = v + (target[i] - v) * (0.75 if target[i] > v else 0.45); op[i] = v
    speech = target > 0.12
    pur = np.where(speech & (cen < 1150) & (zcr < 0.12), np.clip((1150 - cen) / 500, 0, 1) * 0.55, 0.0)
    cor = np.where(speech & (cen > 1900) & (zcr < 0.2), np.clip((cen - 1900) / 900, 0, 1) * 0.25, 0.0)
    fric = speech & (zcr > 0.25)                         # s/sh/f: teeth nearly together
    op = np.where(fric, np.minimum(op, 0.22), op)
    comp = np.zeros(n)
    for i in range(2, n - 2):                            # closures: a dip >= 9 dB below both neighbours inside speech
        if db[i] < min(db[i - 2], db[i + 2]) - 9 and (speech[i - 2] or speech[i + 2]):
            op[i] = min(op[i], 0.05); comp[i] = 0.45
    sm = lambda a_: np.convolve(a_, [0.2, 0.6, 0.2], "same")
    out = {"x_mouth-open": 0.8 * sm(op), "x_mouth-pursing": sm(pur), "x_mouth-corner-puller": sm(cor), "x_mouth-compression": sm(comp)}
    for k_ in out:
        arr = np.concatenate([out[k_][lead:], np.zeros(lead)]) if lead else out[k_]
        out[k_] = list(arr) + [0.0] * (frames - n)
    return out


def build(shots_mod):
    S = shots_mod
    load_cast(); A = {n: Actor(n) for n in ("Meera", "Arjun", "Ramesh", "Mohan")}
    dog = load_dog(); lan = lantern(A["Ramesh"]); dy = diya(); dy.hide_render = True
    t = load_train()
    cam = make_cam(); rig_l = light_rig()
    ng = sc.compositing_node_group                  # haze: amount from the nearest mist within 3 px (no outline on ridges)
    if ng is not None:
        rl = next((n for n in ng.nodes if n.bl_idname == "CompositorNodeRLayers"), None)
        amt = next((n for n in ng.nodes if n.bl_idname == "ShaderNodeMath" and n.operation == "MULTIPLY" and n.use_clamp), None)
        if rl and amt:
            er = ng.nodes.new("CompositorNodeDilateErode"); er.inputs["Size"].default_value = -3
            ng.links.new(rl.outputs["Mist"], er.inputs[0]); ng.links.new(er.outputs[0], amt.inputs[0]); print("HAZE erode on")
    sc.view_settings.exposure = 0.6
    if ng is not None:                                  # fog glow at full resolution (Medium made 16 px blocks on bright surfaces)
        for n_ in ng.nodes:
            if n_.bl_idname == "CompositorNodeGlare":
                for k_, v_ in (("Quality", "High"),):
                    try: n_.inputs[k_].default_value = v_
                    except Exception:
                        try: n_.quality = "HIGH"
                        except Exception: pass
    shots = S.SHOTS
    last = max(s["f1"] for s in shots)
    sc.frame_start, sc.frame_end = 0, last
    vis = {n: [] for n in A}; dvis = []
    for s in shots:
        f0, f1 = s["f0"], s["f1"]
        for (a_, b_, c) in S.subcams(s):                  # long line-shots are covered from 2-4 angles
            frm = safe(c["from"], s); to = safe(c.get("to") or c["from"], s)
            cam_keys(cam, a_, b_, frm, to, c["look"], c.get("look_to"), c.get("lens", 32), c.get("lens_to"), c.get("shake", 0))
            light_shot(rig_l, a_, frm, c["look"], (V(frm) - V(c["look"])).length > 5.0)
        for name, keys in s.get("actors", {}).items():
            a = A[name]; vis[name].append((f0, f1))
            for k in keys:
                if k.get("walk"):
                    walk(a, f0 + k["f"], f0 + k["f2"], k["walk"], run=k.get("run", False), z_of=getattr(S, k["z_of"]) if k.get("z_of") else None, carry=k.get("carry", False))
                else:
                    a.key(f0 + k.get("f", 0), POSES[k["pose"]], k["xy"], k.get("z", 0.0), k.get("facing", 0.0), k.get("face"), hold=k.get("hold", False))
            a.blinks(f0, f1, hash((name, f0)) % 1000)
        if s.get("dog"):
            d = s["dog"]; dog_act(dog, f0, f1, d["action"], d["xy"], d.get("facing", 0)); dvis.append((f0, f1))
        tr = s.get("train", {"x0": 400.0, "x1": 400.0, "doors": [(0, 0.0)]})      # parked out of sight when a shot has no train
        if True:
            t.location.x = tr["x0"]; t.keyframe_insert("location", frame=f0)
            t.location.x = tr.get("x1", tr["x0"]); t.keyframe_insert("location", frame=f1)
            for prop in ("doors", "head", "interior"):
                for (rf, v) in tr.get(prop, []):
                    t[prop] = v; t.keyframe_insert('["%s"]' % prop, frame=f0 + rf)
        if "diya" in s:
            dy.location = s["diya"]; dy.hide_render = False; dy.keyframe_insert("hide_render", frame=f0); dy.keyframe_insert("location", frame=f0)
            dy.hide_render = True; dy.keyframe_insert("hide_render", frame=f1 + 1)
        for (rf, i, e) in s.get("lamps", []):        # lamps going out: (frame, lamp index, energy)
            lo = bpy.data.objects.get("lampL_%02d" % i)
            if lo: lo.data.energy = e; lo.data.keyframe_insert("energy", frame=f0 + rf)
    # train and its door/light props jump at cuts like the camera (the key that ends a shot is CONSTANT)
    ends = {s["f1"] for s in shots}
    for fc in zc.fcurves(t):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in ends: kp.interpolation = "CONSTANT"
    # a key holds until the cut: when the next key lies in a later shot, this one is CONSTANT (else actors drift
    # through their whole shot toward where the next shot puts them)
    pax = passengers(t, shots) or []
    for a_, v_ in pax:
        A[a_.name] = a_; vis[a_.name] = v_
    import bisect
    starts = sorted({s["f0"] for s in shots})
    def hold_to_cut(fcs, skip=()):
        for fc in fcs:
            if any(k in fc.data_path for k in skip): continue
            kps = fc.keyframe_points
            for i in range(len(kps) - 1):
                j = bisect.bisect_right(starts, kps[i].co.x + 0.5)
                if j < len(starts) and starts[j] <= kps[i + 1].co.x + 0.5: kps[i].interpolation = "CONSTANT"
    for n, a in A.items():
        hold_to_cut(zc.fcurves(a.rig))
        hold_to_cut(zc.fcurves(a.body.data.shape_keys), skip=("x_mouth-open", "closure"))
    hold_to_cut(zc.fcurves(dog))
    act_layer(A, S, cam)
    pick_coverage(A, S, cam, rig_l, shots, dog)
    for n, a in A.items():
        a.visible(vis[n], last)
    # dog visibility
    for o in [dog] + list(dog.children_recursive):
        o.hide_render = True; o.keyframe_insert("hide_render", frame=0)
        for a_, b_ in dvis:
            o.hide_render = False; o.keyframe_insert("hide_render", frame=a_); o.hide_render = True; o.keyframe_insert("hide_render", frame=b_ + 1)
    # lip sync: every speaking role's stem drives that actor's mouth across the shots it is in
    VD = os.path.join(FILM, getattr(S, "VOICE_DIR", "voice_el"))
    for role, name in (("MEERA", "Meera"), ("ARJUN", "Arjun"), ("STATIONMASTER", "Ramesh"), ("CHAIWALA", "Mohan")):
        st = os.path.join(VD, "stem_%s.wav" % role)
        if os.path.exists(st):
            curve = mouth_curve(st, last + 1)
            for f0, f1 in vis[name]:
                A[name].mouth(curve, f0, f1)
            hold_to_cut(zc.fcurves(A[name].body.data.shape_keys), skip=("x_mouth-open", "closure"))
    getattr(S, "extra", lambda *_: None)(A, t, dog, cam, dy)
    swing_lamps()
    import props_bk; props_bk.SEAT = 0.42 if CAST == "anime" else 0.46; props_bk.apply(A, dy)                # producer's supplied models replace the stand-ins
    # cameras that track a prop (watch, phone): aim at where the prop really is mid-shot
    for s in shots:
        c = s["cam"]
        if not c.get("track"): continue
        ob = bpy.data.objects.get(c["track"])
        if ob is None: print("TRACK missing", c["track"]); continue
        sc.frame_set((s["f0"] + s["f1"]) // 2); p = ob.matrix_world.translation.copy() + V((0, 0, c.get("dz", 0.0)))
        az, el, dist, lens, move, amt = c["orbit"]
        if c.get("pov"):
            rg = A[c["pov"]].rig; hb = rg.pose.bones["head"]; eye = rg.matrix_world @ (hb.head + (hb.tail - hb.head) * 0.45)
            d = (p - eye).normalized(); frm = eye + d * 0.2 + V((0, 0, 0.02)); to = frm + d * 0.05     # in front of the face
            if CAST == "anime":                             # anime bangs, face and scarf sit between the eyes and the prop: hidden for the insert
                frm = p - d * 0.17 + V((0, 0, 0.01)); to = p - d * 0.15          # and the camera comes in past the wide sleeve
                for o in A[c["pov"]].coll.all_objects:
                    if o.type != "MESH" or o.name.endswith(".Body"): continue
                    fcs_ = [f for f in zc.fcurves(o) if f.data_path == "hide_render"]
                    if not fcs_:
                        o.hide_render = False; o.keyframe_insert("hide_render", frame=0)
                        fcs_ = [f for f in zc.fcurves(o) if f.data_path == "hide_render"]
                    for f in fcs_:                          # write the keys into every hide curve (keyframe_insert missed the props)
                        after = f.evaluate(s["f1"] + 1)
                        f.keyframe_points.insert(s["f0"], 1.0, options={"REPLACE"}); f.keyframe_points.insert(s["f1"] + 1, after, options={"REPLACE"})
                        for kp in f.keyframe_points: kp.interpolation = "CONSTANT"
                        f.update()
            cam_keys(cam, s["f0"], s["f1"], tuple(frm), tuple(to), tuple(p), tuple(p), lens, None, 0)
            light_shot(rig_l, s["f0"], tuple(frm), tuple(p), False); print("POV", c["track"], tuple(round(v, 2) for v in p)); continue
        if c.get("rel"):                                    # az relative to the prop's owner's facing
            az += math.degrees(A[c["rel"]].rig.rotation_euler.z)
        o = S.orbit((p.x, p.y, p.z), az, el, dist, lens, move, amt)
        frm, to = safe(o["from"], s), safe(o["to"], s)
        cam_keys(cam, s["f0"], s["f1"], frm, to, o["look"], o["look_to"], lens, None, 0)
        light_shot(rig_l, s["f0"], frm, o["look"], False)
        print("TRACK", c["track"], "at", tuple(round(v, 2) for v in p))
    print("FILM BUILT", len(shots), "shots,", last + 1, "frames")


if __name__ == "__main__":
    import importlib
    S = importlib.import_module(opt("--shots", "shots"))
    build(S)
    if "--preview" in argv:
        sc.render.resolution_percentage = 44          # 845x475 drafts
    bpy.ops.wm.save_as_mainfile(filepath=opt("--out", os.path.join(HERE, "out", "film.blend")))
    print("SAVED")
