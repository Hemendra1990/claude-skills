"""Small shared helpers for the set shot scripts: camera keys from look-at points, eased keys, visibility windows."""
import bpy, math
from mathutils import Vector


def shot_cam(sc, name="Shot Cam", lens=35.0, clip=(0.02, 5000.0)):
    cam = bpy.data.objects.get(name)
    if not cam:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        sc.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.sensor_width = 36.0
    cam.data.sensor_fit = "AUTO"
    cam.data.clip_start, cam.data.clip_end = clip
    sc.camera = cam
    return cam


def look_rot(loc, at, roll=0.0):
    q = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y")
    e = q.to_euler()
    if roll:
        from mathutils import Matrix
        m = q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, "Z")
        e = m.to_euler()
    return e


def cam_keys(cam, keys, interp="BEZIER"):
    """keys: [(frame, loc, at, lens, focus_dist or None, roll_deg)]; Euler flips are unwrapped to the previous key."""
    prev = None
    for k in keys:
        fr, loc, at = k[0], k[1], k[2]
        lens = k[3] if len(k) > 3 else None
        foc = k[4] if len(k) > 4 else None
        roll = k[5] if len(k) > 5 else 0.0
        cam.location = loc
        e = look_rot(loc, at, roll)
        if prev is not None:
            e.make_compatible(prev)
        cam.rotation_euler = e
        prev = e.copy()
        cam.keyframe_insert("location", frame=fr)
        cam.keyframe_insert("rotation_euler", frame=fr)
        if lens:
            cam.data.lens = lens
            cam.data.keyframe_insert("lens", frame=fr)
        if foc:
            cam.data.dof.focus_distance = foc
            cam.data.dof.keyframe_insert("focus_distance", frame=fr)


def set_interp(idblock, kind="BEZIER", easing=None):
    import zd_compat as zc
    for fc in zc.fcurves(idblock):
        for kp in fc.keyframe_points:
            kp.interpolation = kind
            if easing:
                kp.easing = easing


def key_vis(ob, windows, first=1, last=99999):
    """visible (render) only inside [(a, b), ...]; hidden elsewhere. Keys hide_render with constant steps."""
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=first)
    for a, b in windows:
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=a)
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=b + 1)
    ob.hide_viewport = False


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)
