# short.py - the whole Lingaraj short as one continuous shot (shots.md), on the set from temple.py and the cast from chars.py.
#   Blender -b out/set.blend --python short.py -- [--stills 1,55,126] [--pct 50] [--anim] [--save]
# Frames are 1-based: a word at t seconds starts on frame round(30 t) + 1 (voice_vs/words.json).
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import poses, sheetlib
import zd_compat as zc, scene_setup, animation_helpers as ah, create_camera as cc, material_setup as ms, graphics as gx
import render_setup as rs
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ROOT = os.path.dirname(HERE)
FPS, LAST = 30, 1252
sc = bpy.context.scene
SET = bpy.data.collections.get("SET")

# ---------------------------------------------------------------- scene settings
scene_setup.apply_render_preset(sc, "T1_EEVEE")
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = 1440, 2560
sc.frame_start, sc.frame_end = 1, LAST
sc.eevee.taa_render_samples = 32
sc.eevee.motion_blur_steps = 1
sc.render.use_motion_blur = False          # v2: EEVEE blur drew light outlines round trees against the cloud sky
scene_setup.set_png_output(sc, os.path.join(ROOT, "render", "frames"), compression=15)
sc.render.use_overwrite = False          # resumable: frames already on disk are skipped
sc.render.use_placeholder = True

# ---------------------------------------------------------------- cast
CHARS = os.path.join(HERE, "out", "chars.blend")
EXTRAS = ["FlowerSeller", "PotMan", "OldWoman", "Boy"]


def append(names):
    with bpy.data.libraries.load(CHARS, link=False) as (src, dst):
        dst.collections = ["CH_" + n for n in names]
    for c in dst.collections:
        sc.collection.children.link(c)
    return [c.name for c in dst.collections]


class Actor:
    def __init__(self, coll_name, base):
        coll = bpy.data.collections[coll_name]
        self.name, self.base = coll_name, base
        self.rig = [o for o in coll.all_objects if o.type == "ARMATURE"][0]
        self.body = None
        for o in coll.all_objects:
            sk = o.data.shape_keys if o.type == "MESH" else None
            if sk and any(k.name.startswith("x_") for k in sk.key_blocks):
                self.body = o
                break
        self.lift = {}

    def objects(self):
        return [self.rig] + list(self.rig.children_recursive)

    def key(self, f, pose, xy, z=0.0, facing=0.0, face=None, label=None, hold=False, ground=True):
        """Pose and key the whole character on frame f. pose: a function of the rig (may return face units).
        facing: degrees about Z (0 = faces -Y south, 90 = east, 180 = north, -90 = west). hold: CONSTANT to the next key."""
        rig = self.rig
        rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
        poses.reset(rig)
        tag = label or getattr(pose, "ground_label", pose.__name__)
        if ground and tag not in self.lift:
            ad = rig.animation_data
            act = ad.action if ad else None
            slot = getattr(ad, "action_slot", None) if ad else None
            if act is not None:
                ad.action = None
            poses.reset(rig); pose(rig)
            poses.ground(rig)
            if abs(rig.location.z) > 5.0:
                raise zc.ZDError("%s: ground lift %.1f m for pose %s; a mesh was hidden or missing while measuring"
                                 % (self.name, rig.location.z, tag))
            self.lift[tag] = rig.location.z
            if act is not None:
                ad.action = act
                if slot is not None and hasattr(ad, "action_slot"):
                    ad.action_slot = slot
            rig.location = (0, 0, 0)
        poses.reset(rig)
        units = pose(rig) or {}
        lift = self.lift.get(tag, 0.0) if ground else 0.0
        rig.location = (xy[0], xy[1], z + lift)
        rig.rotation_mode = "XYZ"
        rig.rotation_euler = (0, 0, math.radians(facing))
        rig.keyframe_insert("location", frame=f); rig.keyframe_insert("rotation_euler", frame=f)
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=f); pb.keyframe_insert("location", frame=f)
        if self.body is not None:
            want = dict(sheetlib.FACE.get(self.base, {}), **units, **(face or {}))
            ks = self.body.data.shape_keys.key_blocks
            for k in ks:
                if k.name.startswith("x_"):
                    k.value = want.get(k.name[2:].replace("-", "_"), 0.0)
                    k.keyframe_insert("value", frame=f)
        if hold:
            for fc in zc.fcurves(rig):
                if fc.data_path in ("location", "rotation_euler"):
                    for kp in fc.keyframe_points:
                        if abs(kp.co.x - f) < 0.5:
                            kp.interpolation = "CONSTANT"
        return self

    def show(self, ranges):
        SHOW_LATER.append((self.rig, ranges))


SHOW_LATER = []


def apply_visibility():
    for rig, ranges in SHOW_LATER:
        ah.visibility_keys(rig, ranges, include_children=True)


# ---------------------------------------------------------------- poses written for this short
FLAT = sheetlib.FLAT


def walk_pose(phase, keep=None):
    """phase 0: left foot forward on the ground; 1: passing; 2: right forward; 3: passing. keep: re-apply an arm pose."""
    def fn(rig):
        poses.reset(rig)
        poses.spine(rig, fwd=4.0)
        front, back = ("L", "R") if phase in (0, 1) else ("R", "L")
        if phase in (0, 2):
            poses.leg(rig, front, (0.03, -0.40, -1.0), (0.03, -0.16, -1.0), foot=(0.0, -0.97, -0.24))
            poses.leg(rig, back, (0.03, 0.20, -1.0), (0.03, 0.60, -1.0), foot=(0.0, -0.50, -0.87))
            poses.arm(rig, back, (0.12, -0.42, -1.0), (0.05, -0.80, -0.70), palm=(-1, 0, 0))
            poses.arm(rig, front, (0.14, 0.30, -1.0), (0.12, 0.10, -1.0), palm=(-1, 0, 0))
        else:
            poses.leg(rig, front, (0.03, 0.02, -1.0), (0.03, 0.02, -1.0), foot=FLAT)
            poses.leg(rig, back, (0.03, -0.12, -1.0), (0.03, 0.42, -1.0), foot=(0.0, -0.55, -0.83))
            for side in ("L", "R"):
                poses.arm(rig, side, (0.12, -0.02, -1.0), (0.08, -0.20, -1.0), palm=(-1, 0, 0))
        for side in ("L", "R"):
            poses.curl(rig, side, 22.0, thumb=8.0)
        if keep:
            keep(rig)
        return {}
    fn.__name__ = "walk%d%s" % (phase, ("_" + keep.__name__) if keep else "")
    return fn


def clerk_hold_arm(rig):
    poses.arm(rig, "L", (0.26, -0.04, -1.0), (0.14, -0.10, -1.0), palm=(-1, 0, 0))
    poses.curl(rig, "L", 52.0, thumb=30.0)


def clerk_offer(rig):
    sheetlib.clerk(rig)
    poses.arm(rig, "L", (0.16, -0.62, -0.78), (0.04, -0.98, 0.10), palm=(-1, 0, 0))
    poses.curl(rig, "L", 52.0, thumb=30.0)
    poses.spine(rig, fwd=5.0)
    return {"mouth_corner_puller": 0.4}


def clerk_hug(rig):
    sheetlib.clerk(rig)
    poses.arm(rig, "L", (0.22, -0.30, -1.0), (-0.55, -0.80, 0.25), palm=(-1, 0, 0))
    poses.curl(rig, "L", 52.0, thumb=30.0)
    poses.spine(rig, fwd=-3.0)
    return {"eyebrows_left_down": 0.5, "eyebrows_right_down": 0.5, "mouth_compression": 0.5}


def g_stop(rig):
    sheetlib.gatekeeper(rig)
    poses.arm(rig, "R", (0.30, -0.55, -0.78), (0.06, -0.40, 0.92), palm=(0.0, -1.0, 0.15), hand=(0.04, -0.12, 1.0))
    poses.curl(rig, "R", -4.0, thumb=0.0)
    poses.head(rig, nod=2.0)
    return {"mouth_compression": 0.35}


def g_nod(rig):
    sheetlib.gatekeeper(rig)
    poses.head(rig, nod=14.0)
    return {"mouth_corner_puller": 0.25}


def look(base, yaw=0.0, nod=0.0):
    def fn(rig):
        u = base(rig)
        poses.head(rig, yaw=yaw, nod=nod)
        return u
    fn.__name__ = "%s_y%d_n%d" % (base.__name__, yaw, nod)
    fn.ground_label = getattr(base, "ground_label", base.__name__)
    return fn


def tip_low(rig):
    u = sheetlib.o_tiptoe(rig)
    return u


def flat_peer(rig):
    """The tiptoe pose with the heels down: the bob between peeks."""
    poses.reset(rig); poses.stance(rig, 0.5)
    poses.spine(rig, fwd=8.0); poses.head(rig, nod=-10.0)
    poses.arm(rig, "L", (0.20, -0.38, -1.0), (-0.08, -1.0, 0.30), palm=(0, 0, -1))
    poses.curl(rig, "L", 10.0, thumb=4.0)
    eye = poses.head_of(rig, "eye.R")
    poses.reach(rig, "R", eye + Vector((-0.085, -0.075, 0.030)), hint=(1.0, -0.15, -0.55))
    poses.palm_to(rig, "R", (0.0, 0.3, -1.0)); poses.aim(rig, "wrist.R", (1.0, -0.12, 0.10))
    poses.curl(rig, "R", 6.0, thumb=4.0)
    return {"eyebrows_left_up": 0.5, "eyebrows_right_up": 0.5}


def clerk_peer(rig):
    sheetlib.clerk(rig)
    poses.spine(rig, fwd=6.0)
    poses.head(rig, nod=-8.0, yaw=-6.0)
    return {"eyebrows_left_up": 0.6, "eyebrows_right_up": 0.6}


def visitor_point(rig):
    sheetlib.visitorw(rig)
    poses.arm(rig, "R", (0.10, -1.0, 0.25), (0.05, -1.0, 0.30), palm=(0.25, 0.0, -1.0), hand=(0.03, -1.0, 0.3))
    poses.curl(rig, "R", 78.0, fingers=(3, 4, 5), thumb=40.0)
    poses.head(rig, nod=-8.0)
    return {"mouth_corner_puller": 0.7, "mouth_open": 0.25}


def fs_carry(rig):
    sheetlib.carry(rig, lift=0.10, out=0.22, inward=0.02)


def pm_carry(rig):
    sheetlib.carry(rig, lift=0.55, out=0.10, inward=0.42)


def walk_path(actor, f0, f1, pts, step=7, keep=None, z_of=None, phase0=0):
    """Walk along a polyline from frame f0 to f1, one pose key every `step` frames, rig location LINEAR."""
    segs = [(Vector(a), Vector(b)) for a, b in zip(pts, pts[1:])]
    total = sum((b - a).length for a, b in segs)
    n = max(1, int(round((f1 - f0) / step)))
    keyed = []
    for i in range(n + 1):
        f = f0 + (f1 - f0) * i / n
        d = total * i / n
        for a, b in segs:
            L = (b - a).length
            if d <= L or (a, b) == segs[-1]:
                p = a + (b - a) * (min(d, L) / max(L, 1e-6)); dirv = (b - a)
                break
            d -= L
        facing = math.degrees(math.atan2(dirv.x, -dirv.y))         # 0 = -Y, +90 = +X
        z = z_of(p) if z_of else 0.0
        actor.key(int(round(f)), walk_pose((phase0 + i) % 4, keep), (p.x, p.y), z, facing)
        keyed.append(int(round(f)))
    for fc in zc.fcurves(actor.rig):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                if keyed[0] <= kp.co.x < keyed[-1]:
                    kp.interpolation = "LINEAR"
    return keyed


# ---------------------------------------------------------------- places (from temple.py)
LOOK_FROM = Vector(sc["lg_look_from"]); DECK = LOOK_FROM.z; GX = sc["lg_north_gate_x"]; TX = sc["lg_tower_x"]
OUTER = LOOK_FROM.y - 0.9                    # outer face of the north wall
STAIR_Y = 77.77                              # centre line of the platform stair
STAIR_FOOT_X, STAIR_TOP_X, RISE = 17.5, 11.5, 3.6


def stair_z(p):
    if p.x >= STAIR_FOOT_X:
        return 0.0
    if p.x <= STAIR_TOP_X:
        return DECK
    return (STAIR_FOOT_X - p.x) / (STAIR_FOOT_X - STAIR_TOP_X) * RISE


def build_cast():
    append(["Officer", "Clerk", "Gatekeeper", "VisitorW", "VisitorM"] + EXTRAS)
    dup = append(EXTRAS)                                       # a second set of devotees: eight extras in all
    A = {n: Actor("CH_" + n, n) for n in ["Officer", "Clerk", "Gatekeeper", "VisitorW", "VisitorM"] + EXTRAS}
    for c, n in zip(dup, EXTRAS):
        A[n + "2"] = Actor(c, n)
    # v2 (user: "Can we add more people please"): two more sets of devotees, recoloured so they are not twins
    for k, hue in (("3", 0.30), ("4", 0.62), ("5", 0.85)):
        more = append(EXTRAS)
        for c, n in zip(more, EXTRAS):
            A[n + k] = Actor(c, n)
            recolour(bpy.data.collections[c], hue)
    return A


CLOTH = ("sari", "dye0", "cloth", "dhoti", "shirt")


def recolour(coll, hue):
    """Give a copied extra its own clothes colour: a Hue/Saturation node in front of Base Color on every clothing material
    (single-user copies, so the first set keeps its colours)."""
    done = {}
    for o in coll.all_objects:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            m = slot.material
            if m is None or not any(k in m.name.lower() for k in CLOTH):
                continue
            if m.name not in done:
                c = m.copy(); c.name = m.name.split(".0")[0] + ".hue%d" % int(hue * 100)
                nt = c.node_tree
                bsdf = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
                if bsdf:
                    sock = bsdf[0].inputs["Base Color"]
                    hs = nt.nodes.new("ShaderNodeHueSaturation")
                    hs.inputs["Hue"].default_value = (0.5 + hue) % 1.0
                    hs.inputs["Saturation"].default_value = 1.1
                    if sock.is_linked:
                        src = sock.links[0].from_socket
                        nt.links.new(src, hs.inputs["Color"])
                    else:
                        hs.inputs["Color"].default_value = sock.default_value
                    nt.links.new(hs.outputs["Color"], sock)
                done[m.name] = c
            slot.material = done[m.name]


def animate_cast(A):
    O, C, G, VW, VM = A["Officer"], A["Clerk"], A["Gatekeeper"], A["VisitorW"], A["VisitorM"]
    # ---- S1: the peek over the wall (frames 1-110), then off stage to the gate
    ox, oy, cx, cy = 7.65, 72.55, 8.6, 72.8
    for f, p in ((1, sheetlib.o_tiptoe), (40, flat_peer), (52, sheetlib.o_tiptoe), (70, flat_peer), (82, sheetlib.o_tiptoe),
                 (100, flat_peer)):
        O.key(f, p, (ox, oy), DECK, 0.0)
    for f, yaw in ((1, -6), (48, 8), (90, -4)):
        C.key(f, look(clerk_peer, yaw=yaw), (cx, cy), DECK, -10.0)
    # at the gate from frame 150 (the camera is on the tower), 1900
    O.key(149, sheetlib.o_tiptoe, (ox, oy), DECK, 0.0, hold=True)
    C.key(149, look(clerk_peer, yaw=-4), (cx, cy), DECK, -10.0, hold=True)
    GO, GC = (-3.4, 75.6), (-4.9, 76.2)
    O.key(150, sheetlib.o_offer, GO, 0, 25.0)
    C.key(150, clerk_offer, GC, 0, 40.0)
    # ---- S3: the money (frames 333-469)
    O.key(395, sheetlib.o_offer, GO, 0, 18.0)
    C.key(395, clerk_offer, GC, 0, 35.0)
    O.key(418, look(sheetlib.o_proud, yaw=8), GO, 0, 22.0)            # v2: more acting on the money beat
    C.key(418, look(clerk_offer, yaw=-12, nod=4), GC, 0, 36.0)
    O.key(440, look(sheetlib.o_proud, yaw=-10), GO, 0, 15.0)
    C.key(440, look(clerk_offer, yaw=-25, nod=-6), GC, 0, 40.0)
    # ---- S4: asks to come in; the gate stays shut (470-580)
    O.key(482, sheetlib.o_point, GO, 0, 5.0)
    O.key(510, sheetlib.o_point, (GO[0] - 0.15, GO[1] - 0.45), 0, 0.0)
    C.key(482, look(sheetlib.clerk, yaw=-15), GC, 0, 25.0)
    O.key(548, sheetlib.o_point, (GO[0] - 0.15, GO[1] - 0.45), 0, 0.0)
    O.key(566, look(sheetlib.officer, nod=-4), (GO[0] - 0.15, GO[1] - 0.45), 0, 0.0)
    # ---- S5: surprise (581-660), facing the gate side where the close-up camera is
    O.key(584, sheetlib.o_surprised, (GO[0] - 0.15, GO[1] - 0.45), 0, 0.0)
    for f, yw, nd in ((596, -14, 0), (606, 12, -4), (618, -8, 6)):     # v2 fix: head turns on "they paid for the repairs"
        O.key(f, look(sheetlib.o_surprised, yaw=yw, nod=nd), (GO[0] - 0.15, GO[1] - 0.45), 0, 0.0)
    O.key(630, sheetlib.o_surprised, (GO[0] - 0.15, GO[1] - 0.45), 0, 0.0)
    O.key(650, sheetlib.o_defeated, (GO[0] - 0.15, GO[1] - 0.45), 0, 0.0)
    C.key(600, look(sheetlib.clerk, yaw=10, nod=4), GC, 0, 20.0)
    # ---- S6: money back, they leave (669-758)
    C.key(684, clerk_offer, GC, 0, 20.0)
    C.key(700, clerk_hug, GC, 0, 20.0)
    O.key(694, look(sheetlib.o_crossed, yaw=8), (GO[0] - 0.15, GO[1] - 0.45), 0, 0.0)
    O.key(708, look(sheetlib.o_crossed, yaw=8), (GO[0] - 0.15, GO[1] - 0.45), 0, 40.0)
    walk_path(O, 712, 760, [(GO[0] - 0.15, GO[1] - 0.45), (GO[0] + 0.7, GO[1] + 0.6), (GO[0] + 1.6, GO[1] + 1.2)])
    walk_path(C, 712, 760, [GC, (GC[0] + 1.0, GC[1] + 0.7), (GC[0] + 1.9, GC[1] + 1.1)], keep=clerk_hold_arm, phase0=2)
    # off stage while the camera is in the courtyard: re-enter the lane west of the platform
    O.key(761, walk_pose(1), (GO[0] + 1.6, GO[1] + 1.2), 0, 90.0, hold=True)
    C.key(761, walk_pose(3, clerk_hold_arm), (GC[0] + 1.9, GC[1] + 1.1), 0, 90.0, hold=True)
    walk_path(O, 840, 992, [(4.2, 82.4), (10.3, 82.4)])
    walk_path(C, 840, 992, [(3.0, 83.0), (9.1, 83.0)], keep=clerk_hold_arm, phase0=2)
    O.key(1000, look(sheetlib.officer, yaw=-20), (10.3, 82.4), 0, 75.0)
    C.key(1000, look(sheetlib.clerk, yaw=10), (9.1, 83.0), 0, 80.0)
    O.key(1009, look(sheetlib.officer, yaw=-20), (10.3, 82.4), 0, 75.0, hold=True)
    C.key(1009, look(sheetlib.clerk, yaw=10), (9.1, 83.0), 0, 80.0, hold=True)
    walk_path(O, 1010, 1040, [(17.2, 81.6), (18.4, 79.1)])
    walk_path(C, 1010, 1040, [(16.4, 82.3), (19.2, 79.9)], keep=clerk_hold_arm, phase0=2)
    O.key(1044, look(sheetlib.officer, nod=-12), (18.4, 79.1), 0, -110.0)
    C.key(1044, look(sheetlib.clerk, nod=-10), (19.2, 79.9), 0, -120.0)
    O.key(1120, look(sheetlib.officer, nod=-18, yaw=8), (18.4, 79.1), 0, -110.0)
    C.key(1120, look(sheetlib.clerk, nod=-14, yaw=-6), (19.2, 79.9), 0, -120.0)
    for a in (O, C):
        a.show([(None, 1167)])                                   # "The Empire is long gone" @1165-1171
    # ---- Gatekeeper at the gate the whole time
    GK = (-5.0, 72.95)
    G.key(1, sheetlib.gatekeeper, GK, 0, 165.0)
    G.key(480, sheetlib.gatekeeper, GK, 0, 165.0)
    G.key(512, g_stop, GK, 0, 165.0)
    G.key(560, g_stop, GK, 0, 170.0)
    G.key(585, sheetlib.gatekeeper, GK, 0, 170.0)
    G.key(724, sheetlib.gatekeeper, GK, 0, 160.0)
    G.key(736, g_nod, GK, 0, 160.0)
    G.key(752, sheetlib.gatekeeper, GK, 0, 160.0)
    # ---- today: the visitors climb the stair (1097-1190), hidden before
    for a in (VW, VM):
        a.show([(1095, None)])
    walk_path(VW, 1095, 1150, [(15.6, STAIR_Y), (STAIR_TOP_X - 0.2, STAIR_Y)], z_of=stair_z, step=6)
    walk_path(VW, 1150, 1180, [(STAIR_TOP_X - 0.2, STAIR_Y), (9.2, 75.0), (8.2, 72.75)], z_of=lambda p: DECK, step=6)
    VW.key(1190, visitor_point, (8.2, 72.75), DECK, -8.0)
    VW.key(1252, visitor_point, (8.2, 72.75), DECK, -8.0)
    walk_path(VM, 1095, 1158, [(17.4, STAIR_Y), (STAIR_TOP_X - 0.2, STAIR_Y)], z_of=stair_z, step=6, phase0=2)
    walk_path(VM, 1158, 1190, [(STAIR_TOP_X - 0.2, STAIR_Y), (10.2, 75.2), (9.6, 72.85)], z_of=lambda p: DECK, step=6, phase0=2)
    VM.key(1200, look(sheetlib.visitorm, yaw=-20, nod=-6), (9.6, 72.85), DECK, -15.0)
    VM.key(1252, look(sheetlib.visitorm, yaw=-25, nod=-8), (9.6, 72.85), DECK, -15.0)
    VW.key(1094, walk_pose(0), (15.6, STAIR_Y), stair_z(Vector((15.6, STAIR_Y))), -90.0, hold=True)
    VM.key(1094, walk_pose(2), (17.4, STAIR_Y), 0.0, -90.0, hold=True)
    # ---- devotees: by the gate (1900, frames 300-760), in the courtyard (761-860), in the east lane after that
    # the gate shots look south-west, so the devotees stand along the wall west of the gate, where the camera sees them
    lane = {"FlowerSeller": ((-7.0, 74.6), 60), "OldWoman": ((-11.8, 73.4), 75), "PotMan": ((-13.6, 74.2), 50), "Boy": ((-9.0, 75.2), 100),
            "FlowerSeller2": ((-15.4, 73.3), 70), "OldWoman2": ((-12.6, 75.6), 95), "PotMan2": ((-16.8, 74.8), 40), "Boy2": ((-10.4, 76.4), 120)}
    court = {"FlowerSeller": [(-12.5, 33.0), (-13.4, 29.2)], "OldWoman": [(-14.2, 34.6), (-15.0, 31.0)],
             "PotMan": [(-10.8, 35.5), (-11.6, 31.6)], "Boy": [(-13.0, 37.0), (-13.6, 33.8)],
             "FlowerSeller2": [(-16.6, 37.5), (-17.2, 34.4)], "OldWoman2": [(-9.5, 38.8), (-10.2, 35.6)],
             "PotMan2": [(-15.4, 40.6), (-16.0, 37.3)], "Boy2": [(-11.8, 41.2), (-12.3, 38.4)]}
    east = {"FlowerSeller": ((22.5, 83.0), -60), "OldWoman": ((24.8, 84.6), -80), "PotMan": ((21.0, 86.5), -120), "Boy": ((20.0, 82.4), -100),
            "FlowerSeller2": ((0.5, 86.0), 120), "OldWoman2": ((-2.5, 85.5), 90), "PotMan2": ((2.5, 87.3), 160), "Boy2": ((-4.5, 84.2), 60)}
    rnd = random.Random(5)
    # v2: two of them cross the lane behind the officers during the money and the gate beats (moving background)
    walkers = {"PotMan2": ([(-16.8, 74.8), (-12.6, 76.9), (-8.4, 77.6)], 372, 566, pm_carry),
               "FlowerSeller2": ([(-15.4, 73.3), (-15.6, 76.3), (-11.6, 77.9)], 430, 560, fs_carry)}
    for n, ((x, y), fac) in lane.items():
        a = A[n]; base = sheetlib.POSE[a.base]
        wk = walkers.get(n)
        for i, f in enumerate(range(1, 761, 48)):
            if wk and wk[1] - 4 <= f <= wk[2] + 4:
                continue
            xy = (x, y) if not wk or f < wk[1] else wk[0][-1]
            a.key(f, look(base, yaw=rnd.choice((-12, -5, 6, 12)), nod=rnd.choice((-3, 0, 4))), xy, 0, fac + rnd.uniform(-6, 6))
        if wk:
            pts, f0, f1, carry = wk
            a.key(f0 - 1, base, (x, y), 0, fac, hold=True)
            walk_path(a, f0, f1, pts, keep=_arms_only(carry), phase0=rnd.randrange(4))
            a.key(f1 + 6, base, pts[-1], 0, 200.0)
        a.key(760, base, (x, y) if not wk else wk[0][-1], 0, fac, hold=True)
    for n, path in court.items():
        a = A[n]; base = sheetlib.POSE[a.base]
        keep = {"FlowerSeller": fs_carry, "PotMan": pm_carry}.get(a.base)
        walk_path(a, 761, 850, path, keep=None if keep is None else _arms_only(keep), phase0=rnd.randrange(4))
        a.key(851, base, path[-1], 0, 180.0, hold=True)
    # v2: sets 3 and 4 walk between the shrines during the opening flight, then join the courtyard walk on "You see"
    opening = {"FlowerSeller3": [(10.6, 46.0), (10.2, 41.0)], "OldWoman3": [(4.8, 42.5), (3.4, 38.5)],
               "PotMan3": [(10.0, 34.0), (6.0, 32.5)], "Boy3": [(-6.5, 36.0), (-9.5, 33.0)],
               "FlowerSeller4": [(-12.0, 33.5), (-16.5, 31.5)], "OldWoman4": [(-19.5, 26.5), (-20.5, 31.0)],
               "PotMan4": [(0.5, 38.0), (-3.5, 36.5)], "Boy4": [(12.5, 30.0), (9.0, 27.5)]}
    court2 = {"FlowerSeller3": [(-19.5, 40.0), (-20.2, 36.0)], "OldWoman3": [(-21.5, 37.5), (-22.0, 33.8)],
              "PotMan3": [(-4.5, 37.0), (-5.4, 33.2)], "Boy3": [(-6.5, 39.2), (-7.0, 35.6)],
              "FlowerSeller4": [(-17.8, 44.0), (-18.6, 40.2)], "OldWoman4": [(-3.0, 33.5), (-3.8, 29.8)],
              "PotMan4": [(-8.0, 34.5), (-8.6, 30.8)], "Boy4": [(-23.5, 42.5), (-24.0, 38.8)]}
    for n in opening:
        a = A[n]; base = sheetlib.POSE[a.base]
        keep = {"FlowerSeller": fs_carry, "PotMan": pm_carry}.get(a.base)
        kp = None if keep is None else _arms_only(keep)
        a.key(1, walk_pose(0, kp), opening[n][0], 0, 180.0, hold=True)
        walk_path(a, 96, 252, opening[n], keep=kp, phase0=rnd.randrange(4))
        a.key(253, base, opening[n][-1], 0, 180.0, hold=True)
        a.key(752, walk_pose(1, kp), court2[n][0], 0, 180.0, hold=True)
        walk_path(a, 761, 850, court2[n], keep=kp, phase0=rnd.randrange(4))
        a.key(851, base, court2[n][-1], 0, 180.0, hold=True)
        a.show([(None, 260), (750, 870)])
    # v2: set 5 stands still facing the temple (one key each, so they cost little to render)
    still = {"FlowerSeller5": ((-15.5, 27.5), -29.0), "OldWoman5": ((-9.0, 28.0), -40.0),
             "PotMan5": ((-18.0, 30.5), -25.0), "Boy5": ((-2.5, 41.0), -20.0)}
    for n, ((x, y), fac) in still.items():
        a = A[n]; base = sheetlib.POSE[a.base]
        a.key(1, look(base, nod=6), (x, y), 0, fac, hold=True)
        a.show([(None, 260), (750, 870)])
    for n, ((x, y), fac) in east.items():
        a = A[n]; base = sheetlib.POSE[a.base]
        for f in range(852, LAST + 1, 50):
            a.key(f, look(base, yaw=rnd.choice((-12, -5, 6, 12)), nod=rnd.choice((-3, 0, 4))), (x, y), 0, fac + rnd.uniform(-6, 6))
        a.key(LAST, base, (x, y), 0, fac)


def _arms_only(carry_fn):
    """Keep the carrying arms of a pose while the legs walk."""
    def keep(rig):
        snap_legs = {pb.name: (tuple(pb.rotation_quaternion), tuple(pb.location)) for pb in rig.pose.bones
                     if any(k in pb.name for k in ("leg", "foot", "toe", "spine", "pelvis", "root"))}
        carry_fn(rig)
        for nm, (q, l) in snap_legs.items():
            rig.pose.bones[nm].rotation_quaternion = q; rig.pose.bones[nm].location = l
    keep.__name__ = "arms_" + carry_fn.__name__
    return keep


# ---------------------------------------------------------------- props
def mat(name):
    m = bpy.data.materials.get(name)
    if m is None:
        raise zc.ZDError("material %s missing from the set" % name)
    return m


def gold_glow():
    return bpy.data.materials.get("LG Gold Glow") or ms.principled("LG Gold Glow", "#FFC531", roughness=0.4,
                                                                     emission_hex="#FFB000", emission_strength=3.0)


def leaf(name, width, height, thick, hinge, sign, col):
    """A door leaf whose origin is its hinge: it extends `sign` along +X from the hinge."""
    import bmesh
    bm = bmesh.new()
    geom = bmesh.ops.create_cube(bm, size=1.0)
    for v in geom["verts"]:
        v.co.x = (v.co.x + 0.5) * width * sign; v.co.y *= thick; v.co.z = (v.co.z + 0.5) * height
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    ob.location = hinge
    ms.assign(ob, mat("LG Planks"))
    for bz in (0.55, 1.65, 2.75):
        band = bpy.data.objects.new(name + " band", bpy.data.meshes.new(name + " band"))
        bm = bmesh.new(); g = bmesh.ops.create_cube(bm, size=1.0)
        for v in g["verts"]:
            v.co.x = (v.co.x + 0.5) * width * sign; v.co.y = v.co.y * 0.05 + thick / 2 + 0.025; v.co.z = v.co.z * 0.14 + bz
        bm.to_mesh(band.data); bm.free(); col.objects.link(band); band.parent = ob
        ms.assign(band, mat("LG Dark Stone"))
    ring = bpy.data.objects.new(name + " ring", None); col.objects.link(ring)
    return ob


def build_props(A):
    col = zc.get_collection("SHORT")
    # ---- the north gate: two leaves that swing shut (the set's single door block is hidden)
    for o in list(bpy.data.objects):
        if o.name.startswith(("LG North Gate Doors", "LG Gate Band", "LG Gate Ring", "LG Gate Seam")):
            o.hide_render = True; o.hide_viewport = True
    gate_w, gate_h, y_door = 3.2, 3.3, OUTER - 0.12
    L = leaf("Gate Leaf L", gate_w / 2, gate_h, 0.18, (GX - gate_w / 2, y_door, 0), +1, col)
    R = leaf("Gate Leaf R", gate_w / 2, gate_h, 0.18, (GX + gate_w / 2, y_door, 0), -1, col)
    for f, ang in ((1, 32.0), (551, 32.0), (562, -2.0), (566, 0.0)):
        L.rotation_euler = (0, 0, math.radians(-ang)); R.rotation_euler = (0, 0, math.radians(ang))
        L.keyframe_insert("rotation_euler", frame=f); R.keyframe_insert("rotation_euler", frame=f)
    # inside, dark: a plane behind the opening so the half-open doors show a shadowed passage, not the sky
    # ---- bamboo scaffold west of the gate ("for repairs"), 1900 only
    bam = bpy.data.materials.get("LG Bamboo") or ms.principled("LG Bamboo", "#B79A55", roughness=0.7)
    poles = []
    x0, y0 = GX - 6.2, OUTER + 0.55
    def pole(a, b, r=0.04):
        a, b = Vector(a), Vector(b)
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, vertices=10, location=(a + b) / 2)
        o = bpy.context.object
        o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        ms.assign(o, bam); zc.link_object(o, col); poles.append(o)
    for dx in (0.0, 1.5, 3.0):
        pole((x0 + dx, y0, 0), (x0 + dx, y0, 4.9)); pole((x0 + dx, y0 + 0.9, 0), (x0 + dx, y0 + 0.9, 4.6))
    for z in (1.2, 2.4, 3.6):
        pole((x0 - 0.2, y0, z), (x0 + 3.2, y0, z)); pole((x0 - 0.2, y0 + 0.9, z), (x0 + 3.2, y0 + 0.9, z))
        for dx in (0.0, 1.5, 3.0):
            pole((x0 + dx, y0 - 0.05, z), (x0 + dx, y0 + 0.95, z), r=0.03)
    pole((x0, y0 + 0.9, 0.2), (x0 + 3.0, y0 + 0.9, 3.6), r=0.03)
    for o in poles:
        ah.visibility_keys(o, [(None, 1094)], include_children=False)
    # ---- the rupee counter above the box
    def label(text, size, loc, material, name):
        cu = bpy.data.curves.new(name, "FONT"); cu.body = text; cu.size = size; cu.extrude = 0.02
        cu.align_x = "CENTER"; cu.align_y = "CENTER"
        ob = bpy.data.objects.new(name, cu); col.objects.link(ob); ob.location = loc
        cu.materials.append(material)
        con = ob.constraints.new("TRACK_TO"); con.target = CAM; con.track_axis = "TRACK_Z"; con.up_axis = "UP_Y"
        return ob
    glow = gold_glow()
    c_loc = Vector((-4.15, 75.9, 2.25))
    counts = [("Rs 100", 399, 404, 703), ("Rs 200", 405, 410, 700), ("Rs 300", 411, 416, 697), ("Rs 400", 417, 468, 694)]
    for text, f_on, f_off, f_back in counts:
        ob = label(text, 0.30, c_loc, glow, "Counter " + text)
        ranges = [(f_on, f_off)]
        if text == "Rs 400":
            ranges = [(f_on, 446)]                                       # v2 fix: off before the tilt clips it
        ranges.append((f_back - (8 if text == "Rs 400" else 2), f_back))   # the count runs back down as the money is taken
        ah.visibility_keys(ob, ranges, include_children=False)
        for f, s in ((f_on, 0.6), (f_on + 2, 1.15), (f_on + 4, 1.0)):
            ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=f)
    yr = label("A YEAR", 0.17, c_loc + Vector((0, 0, -0.30)), glow, "Counter year")
    ah.visibility_keys(yr, [(434, 446)], include_children=False)
    # ---- the floor arrow into the gate, with its X, on "shut"
    arrow = gx.make_arrow("Arrow Gate", location=(GX - 1.0, OUTER + 1.6, 0.03), rotation_z_deg=-90.0, scale=0.55)   # v2 fix: beside the officer
    xm = gx.add_x_mark(arrow, offset=(1.09, 1.82, 4.73), scale=1.0, face_heading_deg=180.0)    # v2: big X over the doorway, 2.6 m up
    zc.link_object(arrow, col)
    gx.show_only(arrow, [(566, 662)])
    for f, s in ((566, 0.2), (569, 0.62), (572, 0.55)):
        arrow.scale = (s, s, s); arrow.keyframe_insert("scale", frame=f)
    # ---- X over the cash box and over the helmet ("not for money", "not for the men in charge")
    for actor, off, f_on, name in ((A["Clerk"], (0.30, -0.25, 1.15), 885, "X money"), (A["Officer"], (0.0, 0.0, 2.45), 905, "X officer")):
        ob = label("X", 0.85, (0, 0, 0), ms.arrow_materials()[0], name)          # v2 fix: readable on a phone
        ob.parent = actor.rig; ob.location = off
        ah.visibility_keys(ob, [(f_on, 940)], include_children=False)
        for f, s in ((f_on, 0.3), (f_on + 3, 1.25), (f_on + 6, 1.0)):
            ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=f)
    # ---- the name tag
    white = bpy.data.materials.get("LG Sign White") or ms.principled("LG Sign White", "#FFFFFF", roughness=0.5,
                                                                         emission_hex="#FFFFFF", emission_strength=1.2)
    blue = bpy.data.materials.get("LG Sign Blue") or ms.principled("LG Sign Blue", "#1E4C9A", roughness=0.6)
    tag = label("CURZON MANDAP", 0.62, (9.0, 77.6, 6.9), white, "Tag Curzon")
    import bmesh
    me = bpy.data.meshes.new("Tag Board"); bm = bmesh.new(); g = bmesh.ops.create_cube(bm, size=1.0)
    for v in g["verts"]:
        v.co.x *= 5.4; v.co.y *= 1.05; v.co.z = v.co.z * 0.06 - 0.06
    bm.to_mesh(me); bm.free()
    board = bpy.data.objects.new("Tag Board", me); col.objects.link(board); board.parent = tag; ms.assign(board, blue)
    ah.visibility_keys(tag, [(958, 993)], include_children=True)         # v2: gone before the pan west crops it
    for f, s in ((958, 0.4), (962, 1.12), (966, 1.0)):
        tag.scale = (s, s, s); tag.keyframe_insert("scale", frame=f)
    # ---- the platform sinks away and is built again, course by course ("this was built" @1058-1067)
    plat = [o for o in bpy.data.objects if o.name.startswith(("LG Platform", "LG Landing")) and o.type == "MESH"]
    steps = sorted([o for o in bpy.data.objects if o.name.startswith("LG Step")], key=lambda o: -o.location.x)
    tops = [o for o in bpy.data.objects if o.name.startswith(("LG Rail", "LG Column", "LG Platform Slab"))]
    for o in plat:
        if o.name.startswith("LG Platform Slab"):
            continue
        for f, s in ((1050, 1.0), (1054, 0.02), (1057, 0.02)):
            o.scale.z = s; o.keyframe_insert("scale", index=2, frame=f)
        for i, f in enumerate(range(1058, 1074, 2)):
            o.scale.z = (i + 1) / 8.0; o.keyframe_insert("scale", index=2, frame=f)
        for fc in zc.fcurves(o):
            if fc.data_path == "scale":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if kp.co.x >= 1057 else "BEZIER"
    for i, o in enumerate(steps):
        ah.visibility_keys(o, [(None, 1051), (1058 + i, None)], include_children=False)
    for o in tops:
        ah.visibility_keys(o, [(None, 1051), (1074, None)], include_children=False)
    return col


# ---------------------------------------------------------------- light
def animate_light():
    sun = bpy.data.objects["Sun"]
    wmr = [n for n in sc.world.node_tree.nodes if n.bl_idname == "ShaderNodeMapRange"][0]   # v2: To Min = lighting, To Max = seen
    haze = [n for n in sc.compositing_node_group.nodes if n.bl_idname == "ShaderNodeMix"][0]
    hz = [k for k in haze.inputs if k.enabled][2]
    base_rot = sun.rotation_euler.z
    day = (4.0, zc.hex_rgba("#FFF1D6")[:3], 1.15, 1.0)
    dim = (1.5, zc.hex_rgba("#C8D6FF")[:3], 0.55, 0.55)
    warm = (4.6, zc.hex_rgba("#FFDDB0")[:3], 1.1, 0.95)

    def light(f, s):
        e, col, ws, hk = s
        sun.data.energy = e; sun.data.color = col
        sun.data.keyframe_insert("energy", frame=f); sun.data.keyframe_insert("color", frame=f)
        for nm, v in (("To Min", 0.55 * ws / 1.15), ("To Max", 1.0 * min(1.0, ws / 1.15 + 0.15))):
            wmr.inputs[nm].default_value = v; wmr.inputs[nm].keyframe_insert("default_value", frame=f)
        hz.default_value = (0.47 * hk, 0.51 * hk, 0.48 * hk, 1.0); hz.keyframe_insert("default_value", frame=f)   # v2: the cloud sky's own horizon colour
    for f, s in ((1, day), (598, day), (626, dim), (756, dim), (772, warm), (1090, warm), (1110, day), (LAST, day)):
        light(f, s)
    # time-lapse spins: "900 years old" @176-201 and "long gone" @1158-1171
    for f, turns in ((1, 0), (168, 0), (214, 1), (1148, 1), (1186, 2), (LAST, 2)):   # v3: 38-frame turn (16 frames strobed like a blink)
        sun.rotation_euler.z = base_rot + turns * 2 * math.pi
        sun.keyframe_insert("rotation_euler", index=2, frame=f)


# ---------------------------------------------------------------- camera
CAM = None
CAM_KEYS = [  # frame, camera location, look-at point (version 2: no pans through empty sky, arcs on the dialogue beats)
    (1, (95, 150, 85), (-10, 20, 12)),
    (19, (88, 141, 78), (-8, 22, 11)),
    (34, (40, 95, 32), (4, 62, 5)),
    (46, (14, 66, 8.5), (8.2, 73, 5.2)),
    (56, (9.4, 68.4, 4.02), (8.25, 72.6, 5.15)),       # the peek: a slow arc right to left across the two faces
    (78, (8.3, 69.0, 4.25), (8.2, 72.6, 5.2)),
    (100, (6.9, 68.2, 4.9), (8.0, 72.6, 5.3)),
    (105, (7.0, 67.6, 5.4), (16.0, 66.5, 3.5)),       # whip east along the horizon, not down over the wall top
    (110, (7.2, 66.8, 6.0), (7.0, 60.0, 1.5)),        # tilt down south of the wall face (v2 first try saw the wall up close)        # rise and tilt down over the courtyard (ground, not sky)
    (122, (7.4, 57.0, 4.0), (0.0, 38.0, 4.0)),        # low flight between the shrines toward the tower
    (134, (7.6, 47.0, 3.0), (-8.0, 26.0, 8.0)),
    (146, (7.4, 37.0, 2.6), (-16.0, 14.0, 14.0)),
    (158, (2.0, 31.0, 2.4), (-24, 4, 20)),
    (168, (-2.0, 31.0, 2.2), (-29, 0, 17)),          # v2 fix: lower aim so the shrines sweep past in the lower frame
    (190, (-9.0, 28.3, 2.3), (-29, 0, 16.5)),
    (212, (-16.0, 25.0, 2.4), (-29, 0, 18)),
    (220, (-15.0, 28.0, 3.0), (-38, 24, 7)),          # swing west, then north, along the horizon
    (230, (-13.0, 36.0, 5.0), (-32, 46, 9)),
    (242, (-8.0, 48.0, 8.0), (2, 70, 5)),
    (255, (4, 66, 14), (10, 80, 3)),
    (290, (24, 88, 6), (10, 76, 3)),
    (308, (21.0, 87.4, 3.2), (10.5, 75.8, 2.8)),
    (327, (17.0, 86.8, 2.2), (10.0, 75.5, 2.6)),
    (345, (12.0, 86.0, 2.0), (5, 75, 2.4)),
    (372, (5.0, 82.8, 1.9), (-3, 74.5, 1.6)),
    (399, (0.6, 79.6, 1.65), (-4.4, 74.6, 1.6)),      # the money: arc round the pair
    (420, (-0.6, 80.0, 1.7), (-4.5, 74.7, 1.7)),
    (440, (-1.9, 80.2, 1.75), (-4.6, 74.5, 1.75)),
    (458, (-3.5, 79.0, 2.4), (-8.2, 72.5, 2.6)),
    (482, (-1.6, 78.6, 1.85), (-4.3, 73.3, 1.6)),     # asks to come in: arc behind the Officer's shoulders
    (512, (-2.4, 78.9, 1.85), (-4.2, 72.8, 1.65)),
    (540, (-3.1, 79.0, 1.8), (-4.2, 72.6, 1.7)),
    (566, (-3.3, 78.6, 1.85), (-4.0, 72.3, 2.0)),
    (576, (-1.7, 75.0, 1.85), (-3.55, 75.15, 1.7)),   # whip round his east side to his face for "Wait"
    (586, (-3.0, 73.9, 1.75), (-3.55, 75.15, 1.68)),
    (614, (-3.3, 73.7, 1.95), (-3.55, 75.15, 1.6)),
    (630, (-3.4, 72.8, 5.2), (-3.5, 75.5, 1.6)),
    (648, (-3.8, 70.7, 7.0), (-3.8, 75.6, 1.1)),      # dim: from inside the wall, travelling east above it
    (668, (-0.6, 70.4, 7.3), (-3.9, 75.6, 1.0)),
    (686, (1.0, 71.0, 6.6), (-4.6, 75.8, 1.3)),
    (698, (-1.5, 77.5, 2.2), (-5.0, 76.0, 1.35)),
    (712, (-2.3, 77.9, 2.0), (-4.8, 75.6, 1.4)),
    (732, (-2.5, 76.6, 4.0), (-5.0, 72.6, 3.5)),
    (756, (-3.5, 74.8, 8.5), (-24, 10, 38)),
    (778, (-6, 62, 9), (-16, 30, 6)),
    (802, (-6.5, 44, 2.2), (-15, 28, 1.6)),           # courtyard: sideways past the devotees and shrines
    (826, (-8.5, 43.0, 2.0), (-15.3, 27, 1.7)),
    (848, (-11.0, 43.5, 2.1), (-15.5, 26, 1.7)),
    (862, (-6, 50, 6.5), (2, 75, 3)),
    (874, (-1, 66, 8.0), (6, 80, 2.0)),
    (882, (0.5, 76.0, 6.2), (4.5, 80.5, 1.7)),
    (892, (2.0, 88.5, 4.2), (5.2, 82.6, 1.6)),        # v2 fix: round them from the north-west, not over the Clerk's hat
    (906, (10.6, 88.4, 2.5), (6.6, 82.6, 1.65)),      # travelling with the two as they walk east, close, past a stall
    (920, (11.8, 87.4, 2.2), (7.6, 82.7, 1.6)),
    (936, (13.4, 86.6, 2.1), (8.8, 82.7, 1.6)),
    (966, (20.8, 89.6, 3.6), (9.0, 76.0, 4.6)),       # v2 fix: arc across the platform on its name (was nearly still)
    (984, (16.4, 88.6, 3.0), (8.5, 75.8, 4.4)),
    (1004, (12, 86, 2.2), (-3.5, 73.5, 2.2)),
    (1042, (4.5, 83.5, 1.9), (-4.0, 72.6, 2.0)),
    (1054, (10, 87, 4.0), (8.5, 75.5, 2.5)),
    (1076, (14.5, 85.0, 3.8), (8.0, 75.0, 3.2)),
    (1086, (12.4, 78.0, 5.2), (5, 77.6, 5.0)),
    (1092, (10.4, 77.6, 5.4), (-10, 40, 14)),
    (1098, (9.2, 74.6, 5.45), (TX, 0, 22)),
    (1108, (11.0, 79.6, 6.0), (14.5, 77.8, 3.0)),
    (1124, (16.8, 84.6, 3.0), (13.6, 77.8, 2.3)),
    (1146, (17.6, 85.0, 2.8), (15.0, 78.2, 2.6)),     # v2 fix: the officers at the stair foot are in frame when they vanish
    (1162, (18.0, 85.5, 3.0), (17.6, 78.9, 1.9)),
    (1188, (17.0, 86.5, 4.0), (11.0, 76.5, 3.6)),
    (1252, (30, 102, 18), (0, 58, 8)),
]


def build_camera():
    global CAM
    CAM = cc.add_camera("Shot Cam", lens=28.0, clip=(0.05, 4000.0), passepartout=1.0, look_at=None)
    tgt = zc.new_empty("Shot Target", (0, 0, 0), size=0.5)
    con = CAM.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    for f, loc, at in CAM_KEYS:
        CAM.location = loc; CAM.keyframe_insert("location", frame=f)
        tgt.location = at; tgt.keyframe_insert("location", frame=f)
    for ob in (CAM, tgt):
        for fc in zc.fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()
    return CAM, tgt


def clear_camera_path(margin=0.9):
    """Hide small shrines the camera would pass through; report anything else in its way."""
    fcs = {fc.array_index: fc for fc in zc.fcurves(CAM) if fc.data_path == "location"}
    pts = [Vector((fcs[0].evaluate(f), fcs[1].evaluate(f), fcs[2].evaluate(f))) for f in range(1, LAST + 1)]
    hidden, blockers = set(), set()
    for o in SET.all_objects if SET else []:
        if o.type != "MESH" or o.hide_render:
            continue
        mw = o.matrix_world
        cs = [mw @ Vector(c) for c in o.bound_box]
        lo = Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))) - Vector((margin,) * 3)
        hi = Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs))) + Vector((margin,) * 3)
        if hi.x - lo.x > 120 or hi.y - lo.y > 120:
            continue                                   # ground, court, lane: the camera stays above them
        for i, p in enumerate(pts):
            if lo.x <= p.x <= hi.x and lo.y <= p.y <= hi.y and lo.z <= p.z <= hi.z:
                root = o
                while root.parent is not None:
                    root = root.parent
                if "proto" in root.name or root.name.startswith("LG mini"):
                    hidden.add(root.name)
                else:
                    blockers.add("%s @%d" % (o.name, i + 1))
                break
    for n in hidden:
        r = bpy.data.objects[n]
        for o in [r] + list(r.children_recursive):
            o.hide_render = True; o.hide_viewport = True
    zc.log("camera path: hid %d small shrines in its way; other objects within %.1f m: %s" % (len(hidden), margin, sorted(blockers)))
    return blockers


def hide_offscreen(A, margin_deg=16.0, pad=10):
    """Render-hide each character while it is well outside the camera's view, so its rig and cloth are not evaluated.
    Uses the keyed curves directly (no frame changes). Combined with each actor's story visibility (SHOW_LATER)."""
    cfc = {fc.array_index: fc for fc in zc.fcurves(CAM) if fc.data_path == "location"}
    tgt = bpy.data.objects["Shot Target"]
    tfc = {fc.array_index: fc for fc in zc.fcurves(tgt) if fc.data_path == "location"}
    r = sc.render
    half_w = math.atan((CAM.data.sensor_width * r.resolution_x / r.resolution_y / 2.0) / CAM.data.lens)
    half_h = math.atan((CAM.data.sensor_width / 2.0) / CAM.data.lens)
    story = {rig.name: ranges for rig, ranges in SHOW_LATER}
    saved = 0
    for a in A.values():
        lfc = {fc.array_index: fc for fc in zc.fcurves(a.rig) if fc.data_path == "location"}
        rng = story.get(a.rig.name, [(None, None)])
        def wanted(f):
            return any((lo is None or f >= lo) and (hi is None or f <= hi) for lo, hi in rng)
        inview = []
        for f in range(1, LAST + 1):
            c = Vector([cfc[i].evaluate(f) for i in range(3)]); t = Vector([tfc[i].evaluate(f) for i in range(3)])
            p = Vector([lfc[i].evaluate(f) if i in lfc else 0.0 for i in range(3)]) + Vector((0, 0, 0.9))
            d = (t - c).normalized(); v = p - c
            if v.length < 4.0:
                inview.append(True); continue
            right = d.cross(Vector((0, 0, 1))).normalized(); up = right.cross(d)
            x, y, z = v.dot(right), v.dot(up), v.dot(d)
            ok = z > 0 and abs(math.atan2(x, z)) < half_w + math.radians(margin_deg) and abs(math.atan2(y, z)) < half_h + math.radians(margin_deg)
            inview.append(ok and v.length < 400)
        vis = [False] * (LAST + 1)
        for i, ok in enumerate(inview):
            if ok:
                for g in range(max(1, i + 1 - pad), min(LAST, i + 1 + pad) + 1):
                    vis[g] = True
        vis = [vis[f] and wanted(f) for f in range(LAST + 1)]
        objs = a.objects()
        for o in objs:                                     # drop the old story keys, then key the combined state
            if o.animation_data and o.animation_data.action:
                for fc in [fc for fc in zc.fcurves(o) if fc.data_path in ("hide_render", "hide_viewport")]:
                    while fc.keyframe_points:
                        fc.keyframe_points.remove(fc.keyframe_points[0])
        prev = None
        for f in range(1, LAST + 1):
            if vis[f] != prev:
                for o in objs:
                    o.hide_render = not vis[f]; o.hide_viewport = not vis[f]
                    o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
                prev = vis[f]
        for o in objs:
            for fc in zc.fcurves(o):
                if fc.data_path in ("hide_render", "hide_viewport"):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
        saved += sum(1 for f in range(1, LAST + 1) if not vis[f])
    zc.log("off-screen hiding: %d character-frames skipped of %d" % (saved, len(A) * LAST))


# ---------------------------------------------------------------- main
def build():
    A = build_cast()
    build_camera()
    animate_cast(A)
    apply_visibility()
    clear_camera_path(margin=0.25)
    hide_offscreen(A)          # before build_props: props parented to a character keep their own visibility keys
    build_props(A)
    animate_light()
    import clip_fix            # v3: near clip keyed for the aerial, so paving/lawn/lane do not fight the ground
    clip_fix.aerial_clip(sc, last=48)
    sc.frame_set(1)
    return A


A = build()
pct = int(ARGS[ARGS.index("--pct") + 1]) if "--pct" in ARGS else None
if "--save" in ARGS:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "out", "short.blend"))
    zc.log("saved out/short.blend")
if "--stills" in ARGS:
    for f in [int(x) for x in ARGS[ARGS.index("--stills") + 1].split(",")]:
        zc.log("still %s" % rs.render_still(f, os.path.join(ROOT, "render", os.environ.get("LG_STILLS", "stills"), "f%04d.png" % f), sc, percentage=pct))
if "--draft" in ARGS:                       # v2: quick low-res pass to measure motion before the 2K render
    sc.eevee.taa_render_samples = 4
    scene_setup.set_png_output(sc, os.path.join(ROOT, "render", "draft"), compression=15)
    sc.render.use_overwrite = True
    rs.render_animation(sc, force=True, percentage=25)
if "--anim" in ARGS:
    rs.report(rs.preflight(sc, expect_fps=FPS, expect_res=(1440, 2560)))
    rs.render_animation(sc, force=True, percentage=pct)
