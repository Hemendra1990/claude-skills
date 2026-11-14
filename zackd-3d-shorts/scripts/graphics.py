"""In-scene instruction graphics: arrows and X marks, as real 3D objects.

Tutorial 1 (1:59:01 to 2:19:54) builds these as rigid extruded meshes that slide on location keys and switch on
and off with visibility keys. Nothing bends, grows or fades: no curves, no modifiers, no alpha.

  arrow   a 2 m plane cut to an arrow outline, extruded 0.045638 m, object scale 0.292 (never applied)
  X mark  a Text object "X", Extrude 0.03 m, scale 0.540, parented to its arrow
  timing  first group visible to frame 57, hidden from 58; a later arrow visible 208 to 237

The arrow's outline proportions were not readable, so they are parameters here.

    import graphics as gx
    a = gx.make_arrow("Arrow Behind", location=(0, -1.5, 0.02), rotation_z_deg=90)
    gx.add_x_mark(a)
    gx.slide(a, 0, 44, (0, -2.5, 0.02), (0, -1.5, 0.02))
    gx.show_only(a, [(None, 57)])
"""
import math
import bpy
import bmesh
import zd_compat as zc
import material_setup as ms
import animation_helpers as ah


def make_arrow(name="Arrow", length=2.0, shaft_width=0.6, head_length=0.8, head_width=1.4, thickness=0.045638,
               scale=0.292, location=(0, 0, 0), rotation_z_deg=0.0, glow=True, collection=None):
    """Flat arrow pointing along +X, lying on the ground plane, with its origin at the centre.

    glow=True uses the bright emissive red (the "do this" arrows and every X); False uses the dull dark red
    (the "never" arrows).
    """
    if head_length >= length or shaft_width >= head_width:
        raise zc.ZDError("arrow needs head_length < length and shaft_width < head_width")
    half, sw, hw = length / 2.0, shaft_width / 2.0, head_width / 2.0
    neck = half - head_length
    outline = [(-half, -sw), (neck, -sw), (neck, -hw), (half, 0.0), (neck, hw), (neck, sw), (-half, sw)]
    bm = bmesh.new()
    top = [bm.verts.new((x, y, thickness)) for x, y in outline]
    bot = [bm.verts.new((x, y, 0.0)) for x, y in outline]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((top[j], top[i], bot[i], bot[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    zc.link_object(ob, collection)
    ob.location = location
    ob.rotation_euler = (0.0, 0.0, math.radians(rotation_z_deg))
    ob.scale = (scale, scale, scale)
    glow_mat, dark_mat = ms.arrow_materials()
    ms.assign(ob, glow_mat if glow else dark_mat)
    return ob


def add_x_mark(arrow, offset=(0.0, 0.0, 0.3), extrude=0.03, scale=0.54, upright=True, face_heading_deg=0.0,
               name=None):
    """A red X parented to an arrow, so it travels with it. Always the glowing material, as in the tutorial.

    upright           stands the X up (the tutorial rotates it 90 degrees about X).
    face_heading_deg  which way the upright X faces, as a world rotation about Z: 0 faces -Y, toward a camera
                      looking along +Y. The arrow's own heading is cancelled out, so an X on an arrow turned 90
                      degrees does not end up edge-on to the camera.
    scale is the X's world size; the arrow's own scale is divided out because of the parenting.
    """
    cu = bpy.data.curves.new(name or (arrow.name + " X"), "FONT")
    cu.body = "X"
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new(cu.name, cu)
    zc.link_object(ob, arrow.users_collection[0] if arrow.users_collection else None)
    ob.parent = arrow
    ob.location = offset
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = (math.radians(90) if upright else 0.0, 0.0,
                         math.radians(face_heading_deg) - arrow.rotation_euler.z)
    ob.scale = (scale / arrow.scale.x,) * 3 if arrow.scale.x else (scale,) * 3
    glow_mat, _ = ms.arrow_materials()
    cu.materials.append(glow_mat)
    return ob


def slide(obj, frame_in, frame_arrive, start, end, frame_leave=None, frame_gone=None, exit_to=None):
    """Location keys: enter from start to end, optionally hold, then leave to exit_to.

    Tutorial 1 timings: arrows arrive over 19 to 44 frames (keys at 0 or 2, then 23, 25, 35 or 44) and leave over
    7 to 11 frames (49 to 56, 49 to 60, 51 to 58).
    """
    ah.key_transform(obj, frame_in, location=start)
    ah.key_transform(obj, frame_arrive, location=end)
    if frame_leave is not None:
        if frame_gone is None or exit_to is None:
            raise zc.ZDError("slide: frame_leave needs frame_gone and exit_to as well")
        ah.key_transform(obj, frame_leave, location=end)
        ah.key_transform(obj, frame_gone, location=exit_to)
    return obj


def bob(obj, frames, amplitude=0.08, axis=2):
    """Small up-down keys on the given frames, like the last arrow in tutorial 1 (keys near 209, 217, 225, 231, 237)."""
    base = list(obj.location)
    for i, f in enumerate(frames):
        loc = list(base)
        loc[axis] += amplitude if i % 2 else 0.0
        ah.key_transform(obj, f, location=loc)
    return obj


def show_only(obj, visible_ranges):
    """Visibility keys on the arrow and its X children. See animation_helpers.visibility_keys.

    Hide a frame or two after the object has finished leaving: in the tutorial one arrow is hidden at 58 while its
    exit move runs to 60, so it pops off mid-slide.
    """
    return ah.visibility_keys(obj, visible_ranges, include_children=True)
