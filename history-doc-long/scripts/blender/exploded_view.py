"""exploded_view.py - exploded views for documentary mechanism shots (Blender 4.3-5.2).

Import inside a Blender script:
    import sys; sys.path += [os.path.expanduser("~/.claude/skills/history-doc-long/scripts/blender"),
                             os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts")]
    import exploded_view as ev
    plan = ev.explode(parts, start=24, duration=36, stagger=3, mode="axis", axis=(0, 0, 1), gap=0.06)
    ev.hold_and_reassemble(plan, hold=72, duration=30)
    ev.label(part, "Grasshopper escapement", cam, frame_in=60, frame_out=140)
    ev.focus(parts, keep=[part], frame=90, ghost_alpha=0.12)

Grammar (see references/blender_cinematography.md, "Exploded views"):
  1. Show the object whole and working first (2-4 s), 2. explode along ONE readable direction with a stagger
  (outer parts first), 3. hold while the VO names parts (labels appear one by one, never all at once),
  4. ghost everything except the part being explained, 5. reassemble or cut back to the working object.
"""
import math
import bpy
from mathutils import Vector

try:
    import zd_compat as zc  # Blender 5 slotted-action fcurve access
except Exception:  # pragma: no cover
    zc = None


def _world_center(objs):
    pts = []
    for o in objs:
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return (lo + hi) / 2, (hi - lo)


def _fcurves(obj):
    if obj.animation_data is None or obj.animation_data.action is None:
        return []
    if zc is not None:
        return list(zc.fcurves(obj))
    return list(obj.animation_data.action.fcurves)


def _ease(obj, kind="BEZIER", easing="EASE_IN_OUT"):
    for fc in _fcurves(obj):
        for k in fc.keyframe_points:
            k.interpolation = kind
            if kind == "BEZIER":
                k.easing = easing
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"


def _key_loc(obj, frame, loc):
    obj.location = loc
    obj.keyframe_insert("location", frame=frame)


def explode(parts, start=1, duration=36, stagger=3, mode="radial", axis=(0, 0, 1), distance=None,
            gap=0.05, center=None, order=None):
    """Animate parts from assembled to exploded.

    mode "radial": each part moves away from the assembly centre along (part centre - assembly centre).
    mode "axis":   parts spread along `axis` in stacking order (best for watches, engines, layered objects);
                   each part is offset by the summed sizes of the parts before it plus `gap`.
    distance: radial travel in metres (default: 0.6 x assembly size).
    order: optional list of parts in explode order (default: outermost first).
    Returns a plan dict used by hold_and_reassemble().
    """
    parts = [p for p in parts if p is not None]
    c0, size = _world_center(parts)
    c0 = Vector(center) if center is not None else c0
    span = max(size.x, size.y, size.z) or 1.0
    distance = distance if distance is not None else 0.6 * span
    ax = Vector(axis).normalized()
    home = {p.name: p.location.copy() for p in parts}
    target = {}
    if mode == "axis":
        stack = sorted(parts, key=lambda p: (_world_center([p])[0] - c0).dot(ax))
        thick = [abs(Vector((_world_center([p])[1].x * ax.x, _world_center([p])[1].y * ax.y,
                            _world_center([p])[1].z * ax.z)).length) for p in stack]
        step = gap + (sum(thick) / len(thick) if thick else 0.0)
        mid = (len(stack) - 1) / 2.0
        for i, p in enumerate(stack):
            target[p.name] = home[p.name] + ax * (i - mid) * step
        default_order = sorted(stack, key=lambda p: -abs((target[p.name] - home[p.name]).length))
    else:
        for p in parts:
            pc, _ = _world_center([p])
            d = pc - c0
            if d.length < 1e-6:
                d = ax.copy()
            target[p.name] = home[p.name] + d.normalized() * distance * (0.6 + 0.4 * min(1.0, d.length / (span / 2)))
        default_order = sorted(parts, key=lambda p: -(_world_center([p])[0] - c0).length)
    seq = order or default_order
    for i, p in enumerate(seq):
        f0 = start + i * stagger
        _key_loc(p, f0, home[p.name])
        _key_loc(p, f0 + duration, target[p.name])
        p.location = home[p.name]
        _ease(p)
    end = start + (len(seq) - 1) * stagger + duration
    return {"parts": seq, "home": home, "target": target, "end": end, "stagger": stagger}


def hold_and_reassemble(plan, hold=48, duration=30, stagger=None):
    """Hold the exploded state for `hold` frames, then reassemble in reverse order."""
    st = plan["stagger"] if stagger is None else stagger
    t0 = plan["end"] + hold
    for i, p in enumerate(reversed(plan["parts"])):
        f0 = t0 + i * st
        _key_loc(p, f0, plan["target"][p.name])
        _key_loc(p, f0 + duration, plan["home"][p.name])
        _ease(p)
    return t0 + (len(plan["parts"]) - 1) * st + duration


def _emission_mat(name, rgba, strength=1.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = rgba
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def label(part, text, cam, frame_in, frame_out=None, offset=(0.0, 0.0, 0.0), size=None,
          color=(1.0, 0.92, 0.75, 1.0), line=True, side_dist=None):
    """A camera-facing text label with a leader line to `part`. Pops in at frame_in (scale 0 -> 1 in 6 frames)
    and out at frame_out. Labels are diegetic 3D objects so they sit in the shot's depth and parallax."""
    pc, ps = _world_center([part])
    span = max(ps.x, ps.y, ps.z) or 0.1
    size = size or max(0.02, span * 0.35)
    if any(offset):
        off = Vector(offset)
    else:  # beside the assembly, on the camera's right, so the label never covers a part
        right = (cam.matrix_world.to_quaternion() @ Vector((1, 0, 0))).normalized()
        off = right * (side_dist if side_dist else span * 2.5)
    pos = pc + off
    bpy.ops.object.text_add(location=pos)
    t = bpy.context.object
    t.name = "LBL_" + part.name
    t.data.body = text
    t.data.size = size
    t.data.align_x = "LEFT"
    t.data.align_y = "CENTER"
    t.data.materials.append(_emission_mat("lbl_text", color, 2.0))
    con = t.constraints.new("TRACK_TO")
    con.target = cam
    con.track_axis = "TRACK_Z"
    con.up_axis = "UP_Y"
    objs = [t]
    if line:
        cu = bpy.data.curves.new("LBLC_" + part.name, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = size * 0.035
        sp = cu.splines.new("POLY")
        sp.points.add(1)
        sp.points[0].co = (*pc, 1.0)
        sp.points[1].co = (*(pos - Vector((size * 0.2, 0, 0))), 1.0)
        lo = bpy.data.objects.new("LBLL_" + part.name, cu)
        bpy.context.scene.collection.objects.link(lo)
        cu.materials.append(_emission_mat("lbl_line", color, 1.2))
        objs.append(lo)
    for o in objs:
        o.scale = (0, 0, 0)
        o.keyframe_insert("scale", frame=frame_in)
        o.scale = (1, 1, 1)
        o.keyframe_insert("scale", frame=frame_in + 6)
        if frame_out:
            o.keyframe_insert("scale", frame=frame_out)
            o.scale = (0, 0, 0)
            o.keyframe_insert("scale", frame=frame_out + 6)
            o.scale = (1, 1, 1)
        _ease(o)
    return objs


def focus(parts, keep, frame, ghost_alpha=0.12, duration=10, frame_out=None):
    """Ghost every part except `keep` (material alpha fade) so the eye goes to the part the VO names.
    Works on Principled BSDF materials; each ghosted object gets its own material copy."""
    keep = set(p.name for p in keep)
    for p in parts:
        if p.name in keep or not p.data or not hasattr(p.data, "materials"):
            continue
        for i, m in enumerate(p.data.materials):
            if m is None or not m.use_nodes:
                continue
            g = m.copy()
            g.name = m.name + "_ghost_" + p.name
            p.data.materials[i] = g
            if hasattr(g, "surface_render_method"):
                g.surface_render_method = "BLENDED"
            elif hasattr(g, "blend_method"):
                g.blend_method = "BLEND"
            bsdf = next((n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is None:
                continue
            a = bsdf.inputs["Alpha"]
            a.default_value = 1.0
            a.keyframe_insert("default_value", frame=frame)
            a.default_value = ghost_alpha
            a.keyframe_insert("default_value", frame=frame + duration)
            if frame_out:
                a.keyframe_insert("default_value", frame=frame_out)
                a.default_value = 1.0
                a.keyframe_insert("default_value", frame=frame_out + duration)


def turntable(obj_or_empty, start, end, degrees=40.0, axis="Z"):
    """Slow reveal rotation of the whole assembly (parent all parts to an empty first)."""
    idx = {"X": 0, "Y": 1, "Z": 2}[axis]
    r0 = list(obj_or_empty.rotation_euler)
    obj_or_empty.keyframe_insert("rotation_euler", frame=start)
    r1 = r0[:]
    r1[idx] += math.radians(degrees)
    obj_or_empty.rotation_euler = r1
    obj_or_empty.keyframe_insert("rotation_euler", frame=end)
    obj_or_empty.rotation_euler = r0
    _ease(obj_or_empty)


def fit_camera(cam, objs, frame, margin=1.15, keep_direction=True):
    """Move `cam` along its view direction so every object in `objs` (as posed at `frame`) fits the frame.
    Use it on the exploded state; keyframe the result if the camera should push in/out between states."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    c, size = _world_center(objs)
    radius = 0.5 * size.length * margin
    fov = min(cam.data.angle_x, cam.data.angle_y) if hasattr(cam.data, "angle_x") else cam.data.angle
    dist = radius / math.tan(fov / 2.0)
    d = (cam.matrix_world.translation - c).normalized() if keep_direction else Vector((1, -1, 0.7)).normalized()
    cam.location = c + d * dist
    return cam.location.copy(), c
