# poses.py - posing for the MPFB "default" rig in character space (the character faces -Y, its left is +X, up is +Z).
# Limbs are aimed along directions instead of guessing local Euler axes; nothing here needs a depsgraph update.
import bpy, math
from mathutils import Vector, Matrix, Quaternion


def reset(rig):
    rig.data.pose_position = "POSE"
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)


def pmat(rig, name):
    """Armature-space pose matrix of a bone from the current channel values."""
    pb = rig.pose.bones[name]; b = pb.bone
    basis = Matrix.Translation(pb.location) @ pb.rotation_quaternion.to_matrix().to_4x4()
    if b.parent:
        return pmat(rig, b.parent.name) @ b.parent.matrix_local.inverted() @ b.matrix_local @ basis
    return b.matrix_local @ basis


def head_of(rig, name):
    return pmat(rig, name).translation.copy()


def tail_of(rig, name):
    return pmat(rig, name) @ Vector((0, rig.data.bones[name].length, 0))


def axis_y(rig, name):
    return (pmat(rig, name).to_3x3() @ Vector((0, 1, 0))).normalized()


def rot(rig, name, q):
    """Rotate a bone by quaternion q given in character space, about its own head."""
    pb = rig.pose.bones[name]; b = pb.bone
    pb.rotation_mode = "QUATERNION"
    M = pmat(rig, name)
    newR = q.to_matrix() @ M.to_3x3()
    pre = (pmat(rig, b.parent.name) @ b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local
    pb.rotation_quaternion = (pre.to_3x3().inverted() @ newR).to_quaternion()


def turn(rig, name, axis, deg):
    rot(rig, name, Quaternion(Vector(axis).normalized(), math.radians(deg)))


def aim(rig, name, d):
    rot(rig, name, axis_y(rig, name).rotation_difference(Vector(d).normalized()))


def twist(rig, name, deg):
    turn(rig, name, axis_y(rig, name), deg)


def real(rig, name):
    """bone exists and deforms (anime cast: MPFB-only bones are non-deforming dummies, bone["dummy"])"""
    b = rig.data.bones.get(name)
    return b is not None and not b.get("dummy")


def S(side):
    return ".L" if side in ("L", 1, +1) else ".R"


def sx(side):
    return 1.0 if side in ("L", 1, +1) else -1.0


def mir(d, side):
    """Directions are written for the LEFT limb; mirror x for the right."""
    return Vector((d[0] * sx(side), d[1], d[2]))


def arm(rig, side, upper, lower=None, palm=None, hand=None):
    """upper / lower / hand: directions written for the left arm (x mirrored automatically for the right).
    palm: direction the palm should face (also mirrored)."""
    s = S(side)
    aim(rig, "upperarm01" + s, mir(upper, side))
    if lower is not None:
        aim(rig, "lowerarm01" + s, mir(lower, side))
    if hand is not None:
        aim(rig, "wrist" + s, mir(hand, side))
    if palm is not None:
        palm_to(rig, side, mir(palm, side))
        if hand is not None:
            aim(rig, "wrist" + s, mir(hand, side))


def _palm_sign(rig, side):
    s = S(side); B = rig.data.bones
    across = B["finger5-1" + s].head_local - B["finger2-1" + s].head_local
    along = B["finger3-1" + s].head_local - B["wrist" + s].head_local
    n = across.cross(along)
    return -1.0 if n.z > 0 else 1.0          # in the rest pose the palms face down


def palm_normal(rig, side):
    s = S(side)
    across = head_of(rig, "finger5-1" + s) - head_of(rig, "finger2-1" + s)
    along = head_of(rig, "finger3-1" + s) - head_of(rig, "wrist" + s)
    return (across.cross(along) * _palm_sign(rig, side)).normalized()


def palm_to(rig, side, d, share=0.35):
    """Twist the forearm so the palm faces d as nearly as the forearm direction allows."""
    s = S(side)
    twist_bones = (("lowerarm01" + s, share), ("lowerarm02" + s, 1.0)) if real(rig, "lowerarm02" + s) else \
                  (("lowerarm01" + s, 0.5), ("wrist" + s, 1.0))          # no forearm twist bone: forearm half, then the hand
    for bone, part_ in twist_bones:
        a = axis_y(rig, "lowerarm01" + s)
        n = palm_normal(rig, side); n = (n - a * n.dot(a))
        t = Vector(d); t = (t - a * t.dot(a))
        if n.length < 1e-5 or t.length < 1e-5:
            return
        n.normalize(); t.normalize()
        ang = math.degrees(math.atan2(a.dot(n.cross(t)), n.dot(t)))
        turn(rig, bone, a, ang * part_)


def curl(rig, side, amount, fingers=(2, 3, 4, 5), thumb=None, spread=0.0):
    """Curl fingers toward the palm: amount in degrees per joint (list of 3 or one number)."""
    s = S(side)
    am = amount if isinstance(amount, (list, tuple)) else (amount, amount, amount * 0.8)
    for f in fingers:
        for j in (1, 2, 3):
            nm = "finger%d-%d%s" % (f, j, s)
            n = palm_normal(rig, side)
            d = axis_y(rig, nm)
            ax = d.cross(n)
            if ax.length > 1e-5:
                turn(rig, nm, ax, am[j - 1])
    if thumb is not None:
        for j in (1, 2, 3):
            nm = "finger1-%d%s" % (j, s)
            n = palm_normal(rig, side)
            d = axis_y(rig, nm)
            # the thumb closes across the palm, toward the index finger's base
            tgt = (head_of(rig, "finger3-1" + s) - head_of(rig, nm)).normalized() + n * 0.6
            ax = d.cross(tgt)
            if ax.length > 1e-5:
                turn(rig, nm, ax, thumb if j > 1 else thumb * 0.6)


def leg(rig, side, upper, lower=None, foot=None):
    s = S(side)
    aim(rig, "upperleg01" + s, mir(upper, side))
    if lower is not None:
        aim(rig, "lowerleg01" + s, mir(lower, side))
    if foot is not None:
        aim(rig, "foot" + s, mir(foot, side))


def spine(rig, fwd=0.0, side=0.0, yaw=0.0, bones=("spine04", "spine03", "spine02", "spine01")):
    """fwd: lean forward (deg, negative leans back); side: lean to the character's left; yaw: turn to its left."""
    bones = [b for b in bones if real(rig, b)]; n = len(bones)
    for b in bones:
        if fwd:
            turn(rig, b, (1, 0, 0), fwd / n)
        if side:
            turn(rig, b, (0, 1, 0), side / n)
        if yaw:
            turn(rig, b, (0, 0, 1), yaw / n)


def head(rig, nod=0.0, yaw=0.0, tilt=0.0):
    """nod: chin down (deg, negative looks up); yaw: turn to the character's left; tilt: ear to its left shoulder."""
    parts = [(b, f) for b, f in (("neck01", 0.2), ("neck02", 0.2), ("neck03", 0.2), ("head", 0.4)) if real(rig, b)]
    tot = sum(f for b, f in parts) or 1.0
    for b, f in ((b, f / tot) for b, f in parts):
        if nod:
            turn(rig, b, (1, 0, 0), nod * f)
        if yaw:
            turn(rig, b, (0, 0, 1), yaw * f)
        if tilt:
            turn(rig, b, (0, 1, 0), tilt * f)


def tiptoe(rig, deg=38.0):
    for s in (".L", ".R"):
        ax = Vector((1, 0, 0))
        turn(rig, "foot" + s, ax, deg)           # heel up: the foot points more steeply down
        for t in range(1, 6):
            nm = "toe%d-1%s" % (t, s)
            if nm in rig.pose.bones:
                turn(rig, nm, ax, -deg)


def ground(rig, objs=None):
    """Put the lowest posed vertex on the floor (call after posing). Uses the depsgraph."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    zmin = 1e9
    for o in (objs or [c for c in rig.children if c.type == "MESH" and c.parent_type != "BONE"]):
        if o.hide_render:
            continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        if len(me.vertices):
            mw = o.matrix_world
            zmin = min(zmin, min((mw @ v.co).z for v in me.vertices))
        ev.to_mesh_clear()
    rig.location.z -= zmin
    bpy.context.view_layer.update()
    return zmin


def snapshot(rig):
    return {pb.name: (tuple(pb.rotation_quaternion), tuple(pb.location)) for pb in rig.pose.bones
            if tuple(round(x, 6) for x in pb.rotation_quaternion) != (1, 0, 0, 0) or pb.location.length > 1e-7}


def restore(rig, snap):
    reset(rig)
    for n, (q, l) in snap.items():
        pb = rig.pose.bones[n]; pb.rotation_quaternion = q; pb.location = l


# ---------------------------------------------------------------- named poses
def relaxed(rig, out=9.0, fwd=4.0, bend=10.0, legs=0.55, curl_=14.0, asym=0.0):
    """Standing at ease: arms hanging a little off the body, elbows slightly bent, feet under the hips."""
    reset(rig)
    for side, k in (("L", 1.0), ("R", 1.0 - asym)):
        o = math.radians(out * k); f = math.radians(fwd)
        up = (math.sin(o), -math.sin(f), -math.cos(o))
        b = math.radians(bend)
        lo = (math.sin(o) * 0.6, -math.sin(f + b), -math.cos(b))
        arm(rig, side, up, lo, palm=(-1, 0.15, 0))
        curl(rig, side, curl_, thumb=6.0)
    stance(rig, legs)


def stance(rig, legs=0.55):
    """Bring the MakeHuman wide stance in: legs = fraction of the rest spread that remains."""
    B = rig.data.bones
    for side in ("L", "R"):
        s = S(side)
        hip = B["upperleg01" + s].head_local; ank = B["foot" + s].head_local
        d = ank - hip
        d2 = Vector((d.x * legs, d.y, d.z)).normalized()
        q = d.normalized().rotation_difference(d2)
        rot(rig, "upperleg01" + s, q)
        # keep the foot flat: undo the roll at the ankle
        rot(rig, "foot" + s, q.inverted())


def aim_at(rig, name, point):
    aim(rig, name, Vector(point) - head_of(rig, name))


def reach(rig, side, target, hint=(1.0, 0.0, -0.3)):
    """Two-bone reach: put the wrist at `target` (character space). hint: which way the elbow should bulge (written for
    the left arm, x mirrored for the right)."""
    s = S(side)
    Sh = head_of(rig, "upperarm01" + s); El = head_of(rig, "lowerarm01" + s); Wr = head_of(rig, "wrist" + s)
    L1 = (El - Sh).length; L2 = (Wr - El).length
    T = Vector(target); v = T - Sh
    d = min(v.length, (L1 + L2) * 0.995); u = v.normalized()
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, L1 * L1 - a * a))
    hv = mir(hint, side); hv = (hv - u * hv.dot(u)).normalized()
    elbow = Sh + u * a + hv * h
    aim(rig, "upperarm01" + s, elbow - Sh)
    aim(rig, "lowerarm01" + s, (Sh + u * d) - head_of(rig, "lowerarm01" + s))
