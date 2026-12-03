# retarget.py - CMU (MotionBuilder-friendly BVH, cgspeed 2010 conversion) motion onto an MPFB "default" rig.
# World-space delta method: each mapped target bone gets the source bone's rotation since rest, with a per-bone swing that
# turns the MPFB A-pose limb onto the CMU T-pose limb, and a yaw that turns the source's facing onto the target's.
import bpy, math
from mathutils import Matrix, Quaternion, Vector

CMU_DIR = "/Users/hemendra/rig-test/mocap"
MAP = {
    "Hips": "root", "LowerBack": "spine05", "Spine": "spine03", "Spine1": "spine01",
    "Neck": "neck01", "Neck1": "neck03", "Head": "head",
    "LeftShoulder": "clavicle.L", "LeftArm": "upperarm01.L", "LeftForeArm": "lowerarm01.L", "LeftHand": "wrist.L",
    "RightShoulder": "clavicle.R", "RightArm": "upperarm01.R", "RightForeArm": "lowerarm01.R", "RightHand": "wrist.R",
    "LeftUpLeg": "upperleg01.L", "LeftLeg": "lowerleg01.L", "LeftFoot": "foot.L",
    "RightUpLeg": "upperleg01.R", "RightLeg": "lowerleg01.R", "RightFoot": "foot.R",
}
LIMBS = {k for k in MAP if k not in ("Hips", "LowerBack", "Spine", "Spine1", "Neck", "Neck1", "Head")}
_SRC = {}
_FK = {}


def load_bvh(name):
    """Import a CMU clip once (kept hidden) and return its armature object."""
    if name in _SRC and _SRC[name].name in bpy.data.objects:
        return _SRC[name]
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=f"{CMU_DIR}/{name}.bvh", axis_forward="-Z", axis_up="Y", global_scale=1.0,
                            rotate_mode="NATIVE", use_fps_scale=False, update_scene_fps=False, update_scene_duration=False,
                            use_cyclic=False)
    src = [o for o in bpy.data.objects if o not in before][0]
    src.name = "bvh_" + name
    src.hide_render = True          # NOT hide_viewport: a viewport-hidden armature is not evaluated, so every frame read the same pose
    _SRC[name] = src
    return src


def _fk(src, frame):
    bpy.context.scene.frame_set(frame)
    return {pb.name: src.matrix_world @ pb.matrix for pb in src.pose.bones}


def retarget(rig, clip, start=0, end=None, step=4, inplace=False, align="start", name=None, frame0=1, ground_lock=True, append=False, count=None):
    """Bake clip[start:end] (source frames, 120 fps) onto rig as a new action, one target frame per `step` source frames.
    align: 'start' turns the clip so the subject faces the rig's forward at the first frame; 'rest' uses the T-pose facing.
    inplace: drop horizontal hip travel (move the rig object yourself). Returns the action and the frame count."""
    src = load_bvh(clip)
    sc = bpy.context.scene
    act_src = src.animation_data.action
    f_lo, f_hi = int(act_src.frame_range[0]), int(act_src.frame_range[1])
    end = min(end or f_hi, f_hi)
    start = max(start, f_lo)
    # --- rest frames
    s_rest = {b.name: src.matrix_world @ b.matrix_local for b in src.data.bones}
    t_rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}          # armature space of the rig
    # facing
    def facing(mats):
        left = mats["LeftUpLeg"].to_translation() - mats["RightUpLeg"].to_translation()
        f = left.cross(Vector((0, 0, 1))); f.z = 0
        return f.normalized()
    # A: lines the source REST (T-pose) up with the target rest (both facing -Y); Y: turns the source's heading at the first
    # used frame to -Y. Target pose = Y * delta * A^-1 * target rest. (Using Y on both sides kept the actor's own heading:
    # characters came out sideways or backwards whenever a clip did not start facing its T-pose direction, 2026-11-14.)
    f_tgt = Vector((0, -1, 0))
    f_rest = facing(s_rest)
    A = Quaternion((0, 0, 1), math.atan2(f_tgt.y, f_tgt.x) - math.atan2(f_rest.y, f_rest.x))
    f_src = facing(_fk(src, start)) if align == "start" else f_rest
    Y = Quaternion((0, 0, 1), math.atan2(f_tgt.y, f_tgt.x) - math.atan2(f_src.y, f_src.x))
    # swing per limb: target rest direction -> (yawed) source rest direction
    C = {}
    for sb, tb in MAP.items():
        if sb in LIMBS and sb in s_rest and tb in t_rest:
            sd = A @ (s_rest[sb].to_quaternion() @ Vector((0, 1, 0)))
            td = t_rest[tb].to_quaternion() @ Vector((0, 1, 0))
            C[tb] = td.rotation_difference(sd)
        else:
            C[tb] = Quaternion()
    # twist: the swing above only lines up bone directions; the arm can still be rolled (palms came out facing up/forward,
    # 2026-11-14 user notes). Turn each arm bone about its source direction so the thumb side matches the source thumb side.
    for side, S, th in (("L", "Left", "LThumb"), ("R", "Right", "RThumb")):
        need = (th, S + "FingerBase", S + "Hand")
        if not all(k in s_rest for k in need) or "finger1-1." + side not in t_rest or "finger3-1." + side not in t_rest:
            continue
        lat_s = A @ (s_rest[th].to_translation() - s_rest[S + "FingerBase"].to_translation())
        lat_t = t_rest["finger1-1." + side].to_translation() - t_rest["finger3-1." + side].to_translation()
        for sb, tb in ((S + "Arm", "upperarm01." + side), (S + "ForeArm", "lowerarm01." + side), (S + "Hand", "wrist." + side)):
            if tb not in C or sb not in s_rest:
                continue
            sd = (A @ (s_rest[sb].to_quaternion() @ Vector((0, 1, 0)))).normalized()
            v1 = C[tb] @ lat_t
            v1 = v1 - sd * v1.dot(sd); v2 = lat_s - sd * lat_s.dot(sd)
            if v1.length < 1e-6 or v2.length < 1e-6:
                continue
            v1.normalize(); v2.normalize()
            ang = math.atan2(sd.dot(v1.cross(v2)), v1.dot(v2))
            C[tb] = Quaternion(sd, ang) @ C[tb]
    # scale from leg length
    sl = (s_rest["LeftUpLeg"].to_translation() - s_rest["LeftFoot"].to_translation()).length + \
         (s_rest["LeftUpLeg"].to_translation() - s_rest["LeftLeg"].to_translation()).length * 0
    tl = (t_rest["upperleg01.L"].to_translation() - t_rest["foot.L"].to_translation()).length
    scale = tl / max(1e-6, sl)
    # ground: lowest foot over the clip; standing hip height above it
    if count:
        end = min(end, start + step * (count - 1))
    frames = list(range(start, end + 1, step))
    key = (clip, start, end, step)
    if key not in _FK:
        _FK[key] = [_fk(src, f) for f in frames]
    fk_all = _FK[key]
    ground = min(min(m["LeftToeBase"].to_translation().z, m["RightToeBase"].to_translation().z,
                     m["LeftFoot"].to_translation().z, m["RightFoot"].to_translation().z) for m in fk_all)
    hip0 = fk_all[0]["Hips"].to_translation()
    s_stand = s_rest["Hips"].to_translation().z - min(s_rest["LeftToeBase"].to_translation().z, s_rest["LeftFoot"].to_translation().z)
    # --- bake
    if not rig.animation_data:
        rig.animation_data_create()
    if append and rig.animation_data.action:
        act = rig.animation_data.action
    else:
        act = bpy.data.actions.new(name or f"{rig.name}:{clip}")
        rig.animation_data.action = act
    order = [b for b in rig.data.bones]          # bones are stored parent-first
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    for i, m in enumerate(fk_all):
        tf = frame0 + i
        want = {}
        for sb, tb in MAP.items():
            if sb not in m or tb not in t_rest:
                continue
            D = m[sb].to_quaternion() @ s_rest[sb].to_quaternion().inverted()
            Dy = Y @ D @ A.inverted()
            want[tb] = Dy @ C[tb] @ t_rest[tb].to_quaternion()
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
        # root translation
        h = m["Hips"].to_translation()
        d = Y @ (h - hip0)
        # ground contact per frame: the lowest of knees, ankles and toes touches the ground (a clip-wide ground floated
        # standing people 30 cm in the air when the clip also kneels, 2026-11-14)
        low = min(m[j].to_translation().z for j in ("LeftLeg", "RightLeg", "LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase") if j in m)
        if ground_lock:
            dz = (h.z - low) * scale + 0.055 - t_rest[order[0].name].to_translation().z
        else:
            dz = (h.z - hip0.z) * scale
        delta = Vector((0 if inplace else d.x * scale, 0 if inplace else d.y * scale, dz))
        root = rig.pose.bones[order[0].name]
        root.location = t_rest[order[0].name].to_quaternion().inverted() @ delta
        root.keyframe_insert("location", frame=tf, group=order[0].name)
    # unmapped bones stay at rest (identity basis), which the hierarchy above assumes
    for pb in rig.pose.bones:
        if pb.name not in MAP.values() and pb.parent is not None:
            pb.rotation_quaternion = Quaternion()
    return act, len(frames)


def relax_hands(rig, curl=18):
    """MPFB rest fingers are spread flat: bend them a little so hands read as relaxed."""
    for pb in rig.pose.bones:
        if pb.name.startswith("finger") and not pb.name.startswith("finger1"):
            pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(curl), 0, 0)


def clip_info(clip):
    """Frame range and the first frame after the calibration T-pose (left arm hanging, held for 1 s)."""
    src = load_bvh(clip)
    a = src.animation_data.action
    lo, hi = int(a.frame_range[0]), int(a.frame_range[1])
    first = None
    zs = []
    for f in range(lo, hi + 1, 6):
        m = _fk(src, f)
        v = (m["LeftForeArm"].to_translation() - m["LeftArm"].to_translation()).normalized()
        zs.append((f, v.z))
    for i, (f, z) in enumerate(zs):
        if all(zz < -0.45 for _, zz in zs[i:i + 20]):
            first = f
            break
    return lo, hi, first


def offset_bone(rig, bone, euler_deg, f0, f1, ramp=6):
    """Compose an extra local rotation onto a baked bone between f0 and f1 (ramped in/out): e.g. bend the spine to reach a table."""
    from mathutils import Euler
    act = rig.animation_data.action
    fcs = [fc for fc in _fcurves(act) if fc.data_path == f'pose.bones["{bone}"].rotation_quaternion']
    if len(fcs) != 4:
        return
    fcs.sort(key=lambda fc: fc.array_index)
    frames = sorted({int(k.co.x) for k in fcs[0].keyframe_points})
    off = Euler(tuple(math.radians(a) for a in euler_deg), "XYZ").to_quaternion()
    for f in frames:
        if f < f0 - ramp or f > f1 + ramp:
            continue
        w = 1.0 if f0 <= f <= f1 else max(0.0, 1 - min(abs(f - f0), abs(f - f1)) / ramp)
        q = Quaternion([fc.evaluate(f) for fc in fcs])
        q2 = q @ Quaternion().slerp(off, w)
        for i, fc in enumerate(fcs):
            for k in fc.keyframe_points:
                if int(k.co.x) == f:
                    k.co.y = q2[i]
            fc.update()


def _fcurves(act):
    try:
        return list(act.fcurves)
    except AttributeError:                      # Blender 5 layered actions
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out += list(bag.fcurves)
        return out
