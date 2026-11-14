"""Camera for a vertical short: lens, dolly keys, aim, depth of field, and handheld shake.

What the tutorials do (all read on screen):
  - The lens is set once and never keyed. Tutorial 1 uses 25 mm, tutorial 2 uses 50 mm. Every "zoom" is a dolly:
    the camera object is moved and keyed.
  - Cameras are posed by flying the viewport with Camera to View / Lock Camera to View on, then keyed.
  - Tutorial 1 turns depth of field on late, focused on an Empty, F-Stop 1.6.
  - Tutorial 2 shakes the camera with the Camera Shakify extension. See add_shake() for what happens without it.

    import create_camera as cc
    cam = cc.add_camera(lens=25)
    cc.key_camera(cam, 1, (0, -6, 5), look_at=(0, 0, 0.5))
    cc.key_camera(cam, 25, (0, -8, 7), look_at=(0, 0, 0.5))
"""
import math
import bpy
from mathutils import Vector
import zd_compat as zc


def add_camera(name="Camera", lens=50.0, location=(0, -8, 1.6), look_at=(0, 0, 1.0), make_active=True,
               clip=(0.1, 1000.0), passepartout=1.0, collection=None):
    """Create a perspective camera and make it the scene camera.

    clip  0.1 to 1000 m is what tutorial 2 leaves (its road runs past 80 m). Tutorial 1 reads 0.1 to 100 m.
    """
    if lens <= 0:
        raise zc.ZDError("lens must be positive (mm)")
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.clip_start, data.clip_end = clip
    data.passepartout_alpha = passepartout      # tutorial 1 raises this to 1.0 to black out everything off-frame
    cam = bpy.data.objects.new(name, data)
    zc.link_object(cam, collection)
    cam.location = location
    if look_at is not None:
        aim(cam, look_at)
    if make_active:
        bpy.context.scene.camera = cam
    return cam


def aim(cam, target):
    """Rotate the camera to look at a point (or an object's origin). No constraint is left behind."""
    tgt = Vector(target.matrix_world.translation if hasattr(target, "matrix_world") else target)
    direction = tgt - Vector(cam.location)
    if direction.length < 1e-6:
        raise zc.ZDError("camera and target are at the same point")
    cam.rotation_mode = "XYZ"
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler("XYZ")
    return cam


def key_camera(cam, frame, location, look_at=None, rotation=None):
    """One camera key: location plus rotation. Give look_at (point or object) or an explicit rotation in radians."""
    cam.location = location
    if look_at is not None:
        aim(cam, look_at)
    elif rotation is not None:
        cam.rotation_mode = "XYZ"
        cam.rotation_euler = rotation
    cam.keyframe_insert("location", frame=frame)
    cam.keyframe_insert("rotation_euler", frame=frame)
    return cam


def dolly_keys(cam, keys, look_at=None):
    """keys: [(frame, (x, y, z)), ...]. A push-in or pull-out made by moving the camera, never by changing the lens.

    Tutorial 2 part 1 keys its dolly at frames 1, 20, 40, 130, 165; part 5 at 20, 50, 86, 110, 148.
    Repeat a location on two frames to make the camera hold.
    """
    for frame, loc in keys:
        key_camera(cam, frame, loc, look_at=look_at, rotation=None if look_at is not None else tuple(cam.rotation_euler))
    return cam


def track_to(cam, target, influence_keys=None, name="Track To"):
    """Aim with a Track To constraint. influence_keys [(frame, 0..1)] lets the camera let go of the target, as in
    tutorial 2 part 7 where the influence is keyed from 1 to 0."""
    con = cam.constraints.new("TRACK_TO")
    con.name = name
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    for frame, value in influence_keys or []:
        con.influence = value
        con.keyframe_insert("influence", frame=frame)
    return con


def focus_on(cam, target=None, fstop=1.6, distance=None):
    """Depth of field. Pass an object to focus on (tutorial 1 uses an Empty) or a distance in metres.

    Tutorial 1 tries F-Stop 2.8, 0.7 and 0.8 before keeping 1.6. Tutorial 2 leaves depth of field off.
    """
    d = cam.data.dof
    d.use_dof = True
    d.aperture_fstop = fstop
    if target is not None:
        d.focus_object = target
    elif distance is not None:
        d.focus_object = None
        d.focus_distance = distance
    else:
        raise zc.ZDError("focus_on needs a target object or a distance")
    return d


def shakify_available():
    """True when the Camera Shakify extension is enabled. Tutorial 2 uses it for every shake."""
    return any("shakify" in a.module.lower() for a in bpy.context.preferences.addons)


def add_shake(cam, strength=0.02, scale=10.0, rotation_strength=None, seed=0):
    """Handheld shake as Noise modifiers on the camera's location and rotation curves.

    THIS IS A SUBSTITUTE, not the tutorials' method. Tutorial 2 uses the Camera Shakify extension, which plays back
    recorded camera motion: preset "Bike On Gravel (2D)" with Influence 0.02, Scale 0.10, Speed 1.00 on the bike
    shot, and "Investigation" at 0.05 on the money shot. Those numbers belong to that add-on and do not map onto a
    Noise modifier. If shakify_available() is True, add the shake in its Camera data panel and skip this function.

    strength           location wobble in metres
    scale              frames per wobble; smaller is more nervous
    rotation_strength  radians; defaults to strength * 0.5
    The camera needs location and rotation keys first; one key on frame 1 is enough.
    """
    if not zc.find_fcurves(cam, "location") or not zc.find_fcurves(cam, "rotation_euler"):
        cam.keyframe_insert("location", frame=bpy.context.scene.frame_start)
        cam.keyframe_insert("rotation_euler", frame=bpy.context.scene.frame_start)
    rs = strength * 0.5 if rotation_strength is None else rotation_strength
    n = 0
    for fc in zc.fcurves(cam):
        if fc.data_path not in ("location", "rotation_euler"):
            continue
        m = fc.modifiers.new("NOISE")
        m.scale = scale
        m.strength = strength if fc.data_path == "location" else rs
        m.phase = seed * 37.0 + fc.array_index * 11.3 + (0 if fc.data_path == "location" else 53.7)
        m.depth = 1
        n += 1
    if n == 0:
        raise zc.ZDError("no camera curves to shake")
    return n


def frame_width_at(cam, distance, scene=None):
    """Width in metres that fits the frame at a distance, for placing subjects. Vertical 9:16 frames are narrow:
    a 50 mm lens at 5 m sees about 2 m across."""
    scene = scene or bpy.context.scene
    r = scene.render
    aspect = r.resolution_x / r.resolution_y
    sensor = cam.data.sensor_width
    # with Auto sensor fit, the sensor width spans the larger image dimension
    horiz = sensor if aspect >= 1 else sensor * aspect
    return 2 * distance * math.tan(math.atan(horiz / (2 * cam.data.lens)))
