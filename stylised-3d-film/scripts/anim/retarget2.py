# retarget2.py - motion layer v2 (2026-12-01, after the user's "characters are not properly rigged" note).
# Mixamo FBX (full fingers, cleaned pro mocap, 30 fps) or CMU BVH -> MPFB "default" rig, world-space rotation transfer:
#  * every finger + thumb mapped (Mixamo); CMU has no fingers -> natural rest curl solved per finger joint axis
#  * rest roll matched per arm from the thumb side (palms face the way the actor's palms face)
#  * forearm / upper-arm twist split onto lowerarm02 / upperarm02 (no candy-wrap, no snapped wrist)
#  * per-frame grounding by the lowest joint (then shotlib.ground_fix drops soles onto the surface)
#  * foot_lock(): IK pins each foot while it is planted (no buckling knees, no sliding feet)
import bpy, math, os
from mathutils import Matrix, Quaternion, Vector

MIXAMO_DIR = "/Users/hemendra/rig-test/mixamo"
CMU_DIR = "/Users/hemendra/rig-test/mocap"

_BODY = {"Hips": "root", "Neck": "neck01", "Head": "head",
         "LeftShoulder": "clavicle.L", "LeftArm": "upperarm01.L", "LeftForeArm": "lowerarm01.L", "LeftHand": "wrist.L",
         "RightShoulder": "clavicle.R", "RightArm": "upperarm01.R", "RightForeArm": "lowerarm01.R", "RightHand": "wrist.R",
         "LeftUpLeg": "upperleg01.L", "LeftLeg": "lowerleg01.L", "LeftFoot": "foot.L",
         "RightUpLeg": "upperleg01.R", "RightLeg": "lowerleg01.R", "RightFoot": "foot.R"}
MAP_CMU = dict(_BODY, **{"LowerBack": "spine05", "Spine": "spine03", "Spine1": "spine01", "Neck1": "neck03"})
MAP_MX = dict(_BODY, **{"Spine": "spine05", "Spine1": "spine03", "Spine2": "spine01"})
for S, s in (("Left", "L"), ("Right", "R")):
    for k, f in (("Thumb", 1), ("Index", 2), ("Middle", 3), ("Ring", 4), ("Pinky", 5)):
        for j in (1, 2, 3):
            MAP_MX[f"{S}Hand{k}{j}"] = f"finger{f}-{j}.{s}"
SPINE = {"Hips", "LowerBack", "Spine", "Spine1", "Spine2", "Neck", "Neck1", "Head"}
THUMB = {"cmu": ("LThumb", "LeftFingerBase", "RThumb", "RightFingerBase"),
         "mx": ("LeftHandThumb1", "LeftHandMiddle1", "RightHandThumb1", "RightHandMiddle1")}
_SRC, _FK = {}, {}


def kind(clip):
    return "mx" if clip.startswith("mx_") else "cmu"


def load_src(clip):
    """Import a clip once (hidden from render, kept evaluated) and return its armature; Mixamo bones lose 'mixamorig:'."""
    if clip in _SRC and _SRC[clip].name in bpy.data.objects:
        return _SRC[clip]
    before = set(bpy.data.objects)
    if kind(clip) == "mx":
        bpy.ops.import_scene.fbx(filepath=os.path.join(MIXAMO_DIR, clip + ".fbx"), use_anim=True, ignore_leaf_bones=True)
    else:
        bpy.ops.import_anim.bvh(filepath=os.path.join(CMU_DIR, clip + ".bvh"), axis_forward="-Z", axis_up="Y", global_scale=1.0,
                                rotate_mode="NATIVE", use_fps_scale=False, update_scene_fps=False, update_scene_duration=False)
    new = [o for o in bpy.data.objects if o not in before]
    src = [o for o in new if o.type == "ARMATURE"][0]
    for o in new:
        if o is not src:
            bpy.data.objects.remove(o, do_unlink=True)
    for b in src.data.bones:
        if b.name.startswith("mixamorig:"):
            b.name = b.name.split(":", 1)[1]
    src.name = "src_" + clip
    src.hide_render = True
    _SRC[clip] = src
    return src


def frame_range(clip):
    a = load_src(clip).animation_data.action
    return int(a.frame_range[0]), int(a.frame_range[1])


def _fk(src, frame):
    bpy.context.scene.frame_set(frame)
    return {pb.name: src.matrix_world @ pb.matrix for pb in src.pose.bones}


def _twist(q, axis=Vector((0, 1, 0))):
    """Twist part of q about axis (swing-twist decomposition)."""
    p = Vector((q.x, q.y, q.z)).dot(axis) * axis
    t = Quaternion((q.w, p.x, p.y, p.z))
    return t.normalized() if t.magnitude > 1e-8 else Quaternion()


def retarget(rig, clip, start=None, end=None, step=None, inplace=False, frame0=1, ground_lock=True, append=False, count=None,
             name=None, twist_split=0.6):
    """Bake clip[start:end] onto rig as an action starting at frame0. Mixamo clips are 30 fps (step 1), CMU 120 fps (step 4).
    Returns (action, number of frames)."""
    src = load_src(clip); K = kind(clip)
    MAP = MAP_MX if K == "mx" else MAP_CMU
    step = step or (1 if K == "mx" else 4)
    lo, hi = frame_range(clip)
    start = lo if start is None else max(start, lo)
    end = hi if end is None else min(end, hi)
    if count:
        end = min(end, start + step * (count - 1))
    s_rest = {b.name: src.matrix_world @ b.matrix_local for b in src.data.bones}
    t_rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
    LIMBS = {k for k in MAP if k not in SPINE}

    def facing(m):
        left = m["LeftUpLeg"].to_translation() - m["RightUpLeg"].to_translation()
        f = left.cross(Vector((0, 0, 1))); f.z = 0
        return f.normalized()
    f_tgt = Vector((0, -1, 0))
    A = Quaternion((0, 0, 1), math.atan2(f_tgt.y, f_tgt.x) - math.atan2(facing(s_rest).y, facing(s_rest).x))
    f_src = facing(_fk(src, start))
    Y = Quaternion((0, 0, 1), math.atan2(f_tgt.y, f_tgt.x) - math.atan2(f_src.y, f_src.x))
    # swing: target rest bone direction -> (yawed) source rest direction
    C = {}
    for sb, tb in MAP.items():
        if sb in LIMBS and sb in s_rest and tb in t_rest and src.data.bones[sb].children:
            sd = A @ (s_rest[sb].to_quaternion() @ Vector((0, 1, 0)))
            td = t_rest[tb].to_quaternion() @ Vector((0, 1, 0))
            C[tb] = td.rotation_difference(sd)
        elif tb in t_rest:
            C[tb] = Quaternion()
    # roll: turn each arm/hand/finger bone about its source direction so the thumb side matches the source's thumb side
    th_l, mid_l, th_r, mid_r = THUMB[K]
    for side, S, th, mid in (("L", "Left", th_l, mid_l), ("R", "Right", th_r, mid_r)):
        if not all(k in s_rest for k in (th, mid)) or f"finger1-1.{side}" not in t_rest:
            continue
        lat_s = A @ (s_rest[th].to_translation() - s_rest[mid].to_translation())
        lat_t = t_rest[f"finger1-1.{side}"].to_translation() - t_rest[f"finger3-1.{side}"].to_translation()
        chain = [(S + "Arm", f"upperarm01.{side}"), (S + "ForeArm", f"lowerarm01.{side}"), (S + "Hand", f"wrist.{side}")]
        chain += [(sb, tb) for sb, tb in MAP.items() if sb.startswith(S + "Hand") and sb != S + "Hand"]
        for sb, tb in chain:
            if tb not in C or sb not in s_rest:
                continue
            sd = (A @ (s_rest[sb].to_quaternion() @ Vector((0, 1, 0)))).normalized()
            v1 = C[tb] @ lat_t; v1 = v1 - sd * v1.dot(sd); v2 = lat_s - sd * lat_s.dot(sd)
            if v1.length < 1e-6 or v2.length < 1e-6:
                continue
            v1.normalize(); v2.normalize()
            C[tb] = Quaternion(sd, math.atan2(sd.dot(v1.cross(v2)), v1.dot(v2))) @ C[tb]
    sl = (s_rest["LeftUpLeg"].to_translation() - s_rest["LeftFoot"].to_translation()).length
    tl = (t_rest["upperleg01.L"].to_translation() - t_rest["foot.L"].to_translation()).length
    scale = tl / max(1e-6, sl)
    frames = list(range(start, end + 1, step))
    key = (clip, start, end, step)
    if key not in _FK:
        _FK[key] = [_fk(src, f) for f in frames]
    fk_all = _FK[key]
    hip0 = fk_all[0]["Hips"].to_translation()
    if not rig.animation_data:
        rig.animation_data_create()
    if append and rig.animation_data.action:
        act = rig.animation_data.action
    else:
        act = bpy.data.actions.new(name or f"{rig.name}:{clip}")
        rig.animation_data.action = act
    order = list(rig.data.bones)
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    feet = ("LeftLeg", "RightLeg", "LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase")
    for i, m in enumerate(fk_all):
        tf = frame0 + i
        want = {}
        for sb, tb in MAP.items():
            if sb in m and tb in t_rest:
                D = m[sb].to_quaternion() @ s_rest[sb].to_quaternion().inverted()
                want[tb] = (Y @ D @ A.inverted()) @ C[tb] @ t_rest[tb].to_quaternion()
        # twist split: part of the hand's twist about the forearm (and the forearm's about the upper arm) goes to the *02 bone
        for side in ("L", "R"):
            for a, b, c in ((f"lowerarm01.{side}", f"wrist.{side}", f"lowerarm02.{side}"),
                            (f"upperarm01.{side}", f"lowerarm01.{side}", f"upperarm02.{side}")):
                if a in want and b in want and c in t_rest:
                    r = want[a].inverted() @ want[b]
                    rel = t_rest[a].to_quaternion().inverted() @ t_rest[c].to_quaternion()
                    want[c] = want[a] @ Quaternion().slerp(_twist(r), twist_split) @ rel
        pose_rot = {}
        for b in order:
            n = b.name
            rest_q = t_rest[n].to_quaternion()
            if b.parent:
                p = b.parent.name
                rel = t_rest[p].to_quaternion().inverted() @ rest_q
                cur = want.get(n, pose_rot[p] @ rel)
                basis = rel.inverted() @ pose_rot[p].inverted() @ cur
            else:
                cur = want.get(n, rest_q)
                basis = rest_q.inverted() @ cur
            pose_rot[n] = cur
            pbn = rig.pose.bones[n]
            pbn.rotation_quaternion = basis
            if n in want or b.parent is None:
                pbn.keyframe_insert("rotation_quaternion", frame=tf, group=n)
        h = m["Hips"].to_translation()
        d = Y @ (h - hip0)
        low = min(m[j].to_translation().z for j in feet if j in m)
        dz = ((h.z - low) * scale + 0.055 - t_rest[order[0].name].to_translation().z) if ground_lock else (h.z - hip0.z) * scale
        delta = Vector((0 if inplace else d.x * scale, 0 if inplace else d.y * scale, dz))
        root = rig.pose.bones[order[0].name]
        root.location = t_rest[order[0].name].to_quaternion().inverted() @ delta
        root.keyframe_insert("location", frame=tf, group=order[0].name)
    if K == "cmu":
        natural_fingers(rig)
    return act, len(frames)


def natural_fingers(rig, curl=(18.0, 24.0, 18.0), thumb=10.0):
    """CMU has no finger data: curl each finger joint about ITS OWN flexion axis (the axis perpendicular to the finger and the
    palm normal), so all fingers bend the same way toward the palm (the old relax_hands bent each about its local X)."""
    for side in ("L", "R"):
        B = rig.data.bones
        if f"finger3-1.{side}" not in B:
            continue
        pal = (B[f"finger2-1.{side}"].head_local - B[f"finger5-1.{side}"].head_local).cross(
            B[f"finger3-1.{side}"].head_local - B[f"wrist.{side}"].head_local).normalized()
        if side == "R":
            pal = -pal
        for f in (2, 3, 4, 5):
            for j in (1, 2, 3):
                n = f"finger{f}-{j}.{side}"
                if n not in rig.pose.bones:
                    continue
                bone = B[n]; ax_w = (bone.matrix_local.to_3x3() @ Vector((0, 1, 0))).cross(pal).normalized()
                ax_l = bone.matrix_local.to_3x3().inverted() @ ax_w
                pb = rig.pose.bones[n]; pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = Quaternion(ax_l, math.radians(curl[j - 1]))
        n = f"finger1-2.{side}"
        if n in rig.pose.bones:
            pb = rig.pose.bones[n]; pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(thumb))


# ---------------------------------------------------------------- foot lock
def foot_lock(rig, f0, f1, **kw):
    return foot_lock_many([rig], f0, f1, **kw)


def foot_lock_many(rigs, f0, f1, h_tol=0.035, v_tol=0.012, min_len=4, ramp=3):
    """Pin each foot while it is planted: an IK constraint (lowerleg02 chain) reaches a target empty that holds the foot's
    planted world position, influence keyed on during contacts. One sweep over the frames for all rigs (fast in crowds).
    Run AFTER the rigs' object motion (walk_path, place)."""
    sc = bpy.context.scene
    pos = {(r.name, s): [] for r in rigs for s in ("L", "R")}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for r in rigs:
            for s in ("L", "R"):
                pos[(r.name, s)].append(r.matrix_world @ r.pose.bones[f"foot.{s}"].head)
    for r in rigs:
        for s in ("L", "R"):
            P = pos[(r.name, s)]
            zmin = min(p.z for p in P)
            planted = [p.z < zmin + h_tol and ((P[i] - P[i - 1]).length if i else (P[min(1, len(P) - 1)] - P[0]).length) < v_tol
                       for i, p in enumerate(P)]
            segs, i = [], 0
            while i < len(planted):
                if planted[i]:
                    j = i
                    while j + 1 < len(planted) and planted[j + 1]:
                        j += 1
                    if j - i + 1 >= min_len:
                        segs.append((i, j))
                    i = j + 1
                else:
                    i += 1
            if not segs:
                continue
            tgt = bpy.data.objects.new(f"{r.name}.footlock.{s}", None); sc.collection.objects.link(tgt)
            bone = f"lowerleg02.{s}" if f"lowerleg02.{s}" in r.pose.bones else f"lowerleg01.{s}"
            con = r.pose.bones[bone].constraints.new("IK")
            con.target = tgt; con.chain_count = 4 if bone.startswith("lowerleg02") else 2; con.use_tail = True
            con.influence = 0.0; con.keyframe_insert("influence", frame=f0)
            for (a, b) in segs:
                hold = sum((P[k] for k in range(a, b + 1)), Vector()) / (b - a + 1)
                for k, infl in ((a - ramp, 0.0), (a, 1.0), (b, 1.0), (b + ramp, 0.0)):
                    kk = max(0, min(len(P) - 1, k)); f = f0 + kk
                    tgt.location = hold if infl > 0 else P[kk]
                    tgt.keyframe_insert("location", frame=f)
                    con.influence = infl; con.keyframe_insert("influence", frame=f)
    sc.frame_set(f0)
