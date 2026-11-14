"""Keyframe helpers for the hand-keyed, Timeline-only animation style both tutorials use.

Neither artist opens the Graph Editor. Timing is built by keying, then sliding, copying and holding keys. These
helpers do the same things from Python.

    import animation_helpers as ah
    ah.key_transform(bike, 1, location=(0, 0, 0))
    ah.key_transform(bike, 180, location=(0, 108.1, 0))
    ah.set_handles(bike, "VECTOR")            # constant speed, as on the bike and wheels in tutorial 2
"""
import math
import bpy
import zd_compat as zc


# ---------------------------------------------------------------- transform keys

def key_transform(obj, frame, location=None, rotation=None, scale=None):
    """Set and key any of location / rotation_euler (radians) / scale on one frame."""
    if location is not None:
        obj.location = location
        obj.keyframe_insert("location", frame=frame)
    if rotation is not None:
        obj.rotation_mode = "XYZ"
        obj.rotation_euler = rotation
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale if hasattr(scale, "__len__") else (scale, scale, scale)
        obj.keyframe_insert("scale", frame=frame)
    return obj


def hold(obj, from_frame, to_frame, paths=("location", "rotation_euler", "scale")):
    """Copy the pose at from_frame onto to_frame so nothing drifts between them (a 'hold' key pair)."""
    scene = bpy.context.scene
    cur = scene.frame_current
    scene.frame_set(from_frame)
    for p in paths:
        try:
            obj.keyframe_insert(p, frame=from_frame)
            obj.keyframe_insert(p, frame=to_frame)
        except (TypeError, RuntimeError):
            pass
    scene.frame_set(cur)


def shift_keys(id_block, offset, after_frame=None):
    """Slide keys in time. Tutorial 2 shifts baked mocap by +100 to make room for hand-keyed poses."""
    n = 0
    for fc in zc.fcurves(id_block):
        for k in fc.keyframe_points:
            if after_frame is None or k.co.x >= after_frame:
                k.co.x += offset
                k.handle_left.x += offset
                k.handle_right.x += offset
                n += 1
        fc.update()
    return n


def delete_keys(id_block, data_path_contains=None, frame_min=None, frame_max=None):
    """Remove keys, optionally only on paths containing a string (a bone name) and inside a frame window.

    Use before re-posing a Mixamo character: the imported clip keys every bone on every frame and fights new poses.
    """
    n = 0
    for fc in zc.fcurves(id_block):
        if data_path_contains and data_path_contains not in fc.data_path:
            continue
        for k in reversed(list(fc.keyframe_points)):
            if (frame_min is None or k.co.x >= frame_min) and (frame_max is None or k.co.x <= frame_max):
                fc.keyframe_points.remove(k)
                n += 1
        fc.update()
    return n


def set_handles(id_block, handle="VECTOR", interpolation="BEZIER", data_path=None):
    """Handle type on every key. 'VECTOR' gives straight segments (even speed). 'AUTO_CLAMPED' is Blender's default.

    interpolation may also be 'LINEAR', 'CONSTANT' or an easing such as 'BOUNCE' (used for the rider in tutorial 2).
    """
    n = 0
    for fc in zc.fcurves(id_block):
        if data_path and fc.data_path != data_path:
            continue
        for k in fc.keyframe_points:
            k.interpolation = interpolation
            k.handle_left_type = k.handle_right_type = handle
            n += 1
        fc.update()
    if n == 0:
        zc.log("set_handles: %s has no keys yet" % id_block.name)
    return n


# ---------------------------------------------------------------- visibility

def visibility_keys(obj, visible_ranges, include_children=True):
    """Make an object appear only inside the given frame ranges, in the viewport and in renders.

    visible_ranges  list of (first_visible_frame, last_visible_frame); use None for an open end.
                    [(None, 57)] shows it up to 57 and hides it from 58. [(208, 237)] shows it only for those frames.

    Children are keyed too by default: in tutorial 1 hiding an arrow did not hide the X parented to it, and each X
    had to be keyed separately. Visibility of a collection cannot be keyed this way.
    """
    targets = [obj] + (list(obj.children_recursive) if include_children else [])
    events = []                                   # (frame, hidden)
    for first, last in visible_ranges:
        if first is not None:
            events += [(first - 1, True), (first, False)]
        if last is not None:
            events += [(last, False), (last + 1, True)]
    if not events:
        raise zc.ZDError("visibility_keys needs at least one bounded range")
    events.sort()
    for t in targets:
        for frame, hidden in events:
            t.hide_viewport = hidden
            t.hide_render = hidden
            t.keyframe_insert("hide_viewport", frame=frame)
            t.keyframe_insert("hide_render", frame=frame)
        for fc in zc.fcurves(t):
            if fc.data_path in ("hide_viewport", "hide_render"):
                for k in fc.keyframe_points:
                    k.interpolation = "CONSTANT"
    return targets


# ---------------------------------------------------------------- parenting and attachment

def parent_keep_transform(child, parent):
    """Ctrl+P > Object (Keep Transform). Tutorial 2 parents the rider, camera and lights to the bike's empty.

    The view layer is updated first. matrix_world is only recomputed on an update, so a location or rotation set
    a line earlier would otherwise be read back stale and silently thrown away.
    """
    bpy.context.view_layer.update()
    m = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = m
    return child


def unparent_keep_transform(child):
    """Alt+P > Clear and Keep Transformation."""
    bpy.context.view_layer.update()
    m = child.matrix_world.copy()
    child.parent = None
    child.matrix_world = m
    return child


def child_of_bone(prop, armature, bone_name, influence=1.0):
    """Hold a prop in a hand: Child Of constraint to a bone, then Set Inverse so the prop stays where it is.

    Both tutorial 2 uses (chainsaw, cheque) press Set Inverse after picking the bone. Without it the prop jumps.
    """
    armature = zc.require_object(armature, "ARMATURE")
    if bone_name not in armature.pose.bones:
        close = [b.name for b in armature.pose.bones if bone_name.lower().split(":")[-1] in b.name.lower()]
        raise zc.ZDError("bone %r not in %s. Close matches: %s" % (bone_name, armature.name, close[:6]))
    con = prop.constraints.new("CHILD_OF")
    con.target = armature
    con.subtarget = bone_name
    con.influence = influence
    bpy.context.view_layer.update()
    bone_world = armature.matrix_world @ armature.pose.bones[bone_name].matrix
    con.inverse_matrix = bone_world.inverted()
    return con


def key_constraint_influence(obj, constraint_name, keys):
    """keys: [(frame, influence), ...]. Tutorial 2 part 7 keys a camera Track To from 1 to 0 this way."""
    con = obj.constraints.get(constraint_name)
    if con is None:
        raise zc.ZDError("%s has no constraint named %r (has: %s)" % (obj.name, constraint_name, [c.name for c in obj.constraints]))
    for frame, value in keys:
        con.influence = value
        con.keyframe_insert("influence", frame=frame)
    return con


# ---------------------------------------------------------------- vehicles

def spin_wheel(wheel, frame_start, frame_end, degrees, axis="X"):
    """Two rotation keys with Vector handles: the whole wheel method in tutorial 2.

    Part 1 reads about 2071 deg (front) and 2038 deg (rear) over frames 1 to 180 on local X. Set the wheel's origin
    to its own centre first (Object > Set Origin > Origin to Geometry) or it will orbit instead of spin.
    """
    i = "XYZ".index(axis.upper())
    wheel.rotation_mode = "XYZ"
    rot = list(wheel.rotation_euler)
    wheel.keyframe_insert("rotation_euler", index=i, frame=frame_start)
    rot[i] += math.radians(degrees)
    wheel.rotation_euler = rot
    wheel.keyframe_insert("rotation_euler", index=i, frame=frame_end)
    set_handles(wheel, "VECTOR", data_path="rotation_euler")
    return wheel


def wheel_degrees(distance_m, wheel_radius_m):
    """Rotation that matches a travelled distance, so the tyre does not skate. Not shown in the tutorials, which
    set the angle by eye; this is the arithmetic for it."""
    if wheel_radius_m <= 0:
        raise zc.ZDError("wheel radius must be positive")
    return math.degrees(distance_m / wheel_radius_m)


# ---------------------------------------------------------------- shape keys and bones

def key_shape(obj, key_name, keys):
    """keys: [(frame, value), ...] on a shape key. Creates the key (and a Basis) when missing.

    Tutorial 2 part 3 keys one hand-sculpted 'eyebrows' key 0 at about frame 15 and 1 at frame 40.
    """
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis")
    kb = obj.data.shape_keys.key_blocks.get(key_name) or obj.shape_key_add(name=key_name)
    for frame, value in keys:
        kb.value = value
        kb.keyframe_insert("value", frame=frame)
    return kb


def key_pose_bone(armature, bone_name, frame, location=None, rotation_euler=None):
    """Key one pose bone. Rotation in radians, XYZ. Rigify IK controls are moved with location."""
    armature = zc.require_object(armature, "ARMATURE")
    pb = armature.pose.bones.get(bone_name)
    if pb is None:
        raise zc.ZDError("bone %r not in %s" % (bone_name, armature.name))
    if location is not None:
        pb.location = location
        pb.keyframe_insert("location", frame=frame)
    if rotation_euler is not None:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = rotation_euler
        pb.keyframe_insert("rotation_euler", frame=frame)
    return pb


def key_frames_of(id_block):
    """Sorted list of frames that carry at least one key. Handy for a timing check against a planned beat sheet."""
    return sorted({int(round(k.co.x)) for fc in zc.fcurves(id_block) for k in fc.keyframe_points})
