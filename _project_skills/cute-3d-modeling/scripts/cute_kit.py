"""Reusable Blender 5.2 toolkit for cute, stylized 3D props and cozy isometric rooms.

Distilled from Andrew Woan's "Create a Cute Room Portfolio" workflow and updated
for Blender 5.2 LTS (safe node lookup, no deprecated Material.use_nodes, pure
bmesh Round Cube & Quad-Circle Hole helpers, and Object-coordinate shaders).
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Iterable, Sequence

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


# ---------------------------------------------------------------------------
# Color & Scene Helpers
# ---------------------------------------------------------------------------

def hex_to_linear_rgba(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    """Convert an sRGB hex string ('#D9CAD1') into linear RGBA floats for Blender."""
    s = hex_color.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6:
        raise ValueError(f"Expected 6-char hex color, got {hex_color!r}")
    r, g, b = (int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def _to_lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (_to_lin(r), _to_lin(g), _to_lin(b), alpha)


def clear_scene() -> None:
    """Reset the active Blender scene to an empty state (safe for headless scripts)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def ensure_collection(
    name: str,
    parent: bpy.types.Collection | None = None,
    hide: bool = False,
) -> bpy.types.Collection:
    """Return or create a collection linked under parent (or scene root)."""
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        target = parent if parent is not None else bpy.context.scene.collection
        target.children.link(coll)
    coll.hide_viewport = hide
    coll.hide_render = hide
    return coll


def link_to_collection(obj: bpy.types.Object, collection: bpy.types.Collection | None) -> None:
    """Move an object exclusively into the given collection (or scene root if None)."""
    target = collection if collection is not None else bpy.context.scene.collection
    if obj.name not in target.objects:
        target.objects.link(obj)
    for coll in list(obj.users_collection):
        if coll != target:
            coll.objects.unlink(obj)


# ---------------------------------------------------------------------------
# Transform, Normals, Origin & Placement Helpers
# ---------------------------------------------------------------------------

def apply_scale(obj: bpy.types.Object) -> bpy.types.Object:
    """Bake object scale into mesh data so obj.scale becomes (1, 1, 1) without ops context."""
    sx, sy, sz = obj.scale
    if abs(sx - 1.0) < 1e-6 and abs(sy - 1.0) < 1e-6 and abs(sz - 1.0) < 1e-6:
        return obj
    if obj.type == "MESH":
        mat = Matrix.Diagonal((sx, sy, sz, 1.0))
        obj.data.transform(mat)
        obj.scale = (1.0, 1.0, 1.0)
        if sx * sy * sz < 0:
            recalc_normals(obj)
        obj.data.update()
    elif obj.type in {"CURVE", "FONT"}:
        # Uniform-safe fallback for curves/text via single-object selection when needed
        prev_active = bpy.context.view_layer.objects.active
        prev_sel = list(bpy.context.selected_objects)
        for o in prev_sel:
            o.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        try:
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        finally:
            obj.select_set(False)
            for o in prev_sel:
                o.select_set(True)
            bpy.context.view_layer.objects.active = prev_active
    return obj


def recalc_normals(obj: bpy.types.Object) -> None:
    """Recalculate outward face normals on a mesh object using bmesh."""
    if obj.type != "MESH":
        return
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def set_smooth_shading(obj: bpy.types.Object, auto_angle_deg: float | None = None) -> None:
    """Smooth mesh polygons; optionally mark edges sharper than auto_angle_deg as sharp."""
    if obj.type != "MESH":
        return
    mesh = obj.data
    n_polys = len(mesh.polygons)
    if n_polys:
        mesh.polygons.foreach_set("use_smooth", [True] * n_polys)
    if auto_angle_deg is not None:
        thresh = math.radians(auto_angle_deg)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.edges.ensure_lookup_table()
        sharp_flags = []
        for e in bm.edges:
            is_sharp = len(e.link_faces) == 2 and e.calc_face_angle(0.0) > thresh
            sharp_flags.append(is_sharp)
        bm.free()
        if len(sharp_flags) == len(mesh.edges):
            mesh.edges.foreach_set("use_edge_sharp", sharp_flags)
    mesh.update()


def world_bbox(obj: bpy.types.Object) -> tuple[Vector, Vector, Vector, Vector]:
    """Return (min_vec, max_vec, center_vec, size_vec) in world space (evaluated)."""
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(deps)
    corners = [eval_obj.matrix_world @ Vector(c) for c in eval_obj.bound_box]
    xs = [c.x for c in corners]
    ys = [c.y for c in corners]
    zs = [c.z for c in corners]
    vmin = Vector((min(xs), min(ys), min(zs)))
    vmax = Vector((max(xs), max(ys), max(zs)))
    return vmin, vmax, (vmin + vmax) * 0.5, vmax - vmin


def set_origin_bottom(obj: bpy.types.Object) -> bpy.types.Object:
    """Shift mesh geometry so origin lies at bottom-center (cx, cy, min_z)."""
    if obj.type != "MESH":
        return obj
    apply_scale(obj)
    mesh = obj.data
    if not mesh.vertices:
        return obj
    coords = [v.co for v in mesh.vertices]
    cx = 0.5 * (min(c.x for c in coords) + max(c.x for c in coords))
    cy = 0.5 * (min(c.y for c in coords) + max(c.y for c in coords))
    mz = min(c.z for c in coords)
    shift = Vector((-cx, -cy, -mz))
    mesh.transform(Matrix.Translation(shift))
    obj.location += obj.matrix_world.to_3x3() @ (-shift)
    mesh.update()
    return obj


def set_origin_point(obj: bpy.types.Object, world_point: Sequence[float]) -> bpy.types.Object:
    """Move a mesh object's origin to world_point without moving its visible geometry."""
    if obj.type != "MESH":
        return obj
    apply_scale(obj)
    target_w = Vector(world_point)
    delta_local = obj.matrix_world.inverted() @ target_w
    obj.data.transform(Matrix.Translation(-delta_local))
    obj.location = target_w
    obj.data.update()
    return obj


def place_on(
    child: bpy.types.Object,
    support: bpy.types.Object,
    x: float = 0.0,
    y: float = 0.0,
    rel_xy: bool = True,
    sink: float = 0.0005,
) -> bpy.types.Object:
    """Place child's bottom flush onto support's top face (never float!).

    When rel_xy is True, x and y are normalized offsets in [-0.5, 0.5] across
    support's X/Y footprint; when False, x and y are world coordinates.
    """
    bpy.context.view_layer.update()
    s_min, s_max, s_ctr, s_size = world_bbox(support)
    c_min, c_max, c_ctr, _ = world_bbox(child)

    if rel_xy:
        target_x = s_ctr.x + x * s_size.x
        target_y = s_ctr.y + y * s_size.y
    else:
        target_x = x
        target_y = y

    dx = target_x - c_ctr.x
    dy = target_y - c_ctr.y
    dz = (s_max.z - sink) - c_min.z
    child.location += Vector((dx, dy, dz))
    bpy.context.view_layer.update()
    return child


# ---------------------------------------------------------------------------
# Family 1: Hard-Surface + Plump Bevels
# ---------------------------------------------------------------------------

def make_box(
    name: str,
    size: Sequence[float] = (1.0, 1.0, 1.0),
    loc: Sequence[float] = (0.0, 0.0, 0.0),
    bottom_origin: bool = True,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Create a clean quad box with baked scale and optional bottom-center origin."""
    sx, sy, sz = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bottom_origin:
        bmesh.ops.translate(bm, vec=(0.0, 0.0, sz * 0.5), verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    link_to_collection(obj, collection)
    return obj


def add_plump_bevel(
    obj: bpy.types.Object,
    width: float = 0.018,
    segments: int = 4,
    angle_deg: float = 30.0,
    profile: float = 0.5,
    weighted_normal: bool = True,
) -> bpy.types.Object:
    """Add Andrew Woan's signature plump bevel (MITER_ARC + harden_normals + WeightedNormal)."""
    apply_scale(obj)
    set_smooth_shading(obj, auto_angle_deg=angle_deg)

    bev = obj.modifiers.new(name="PlumpBevel", type="BEVEL")
    bev.width = width
    bev.segments = segments
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(angle_deg)
    bev.miter_outer = "MITER_ARC"
    bev.profile = profile
    bev.use_clamp_overlap = True
    bev.harden_normals = True

    if weighted_normal:
        wn = obj.modifiers.new(name="WeightedNormal", type="WEIGHTED_NORMAL")
        wn.keep_sharp = True
    return obj


# ---------------------------------------------------------------------------
# Family 2: Solidify + SubD Cushions, Ceramics & Plushies
# ---------------------------------------------------------------------------

def add_cushion_subd(
    obj: bpy.types.Object,
    levels: int = 2,
    render_levels: int | None = None,
    thickness: float = 0.0,
    offset: float = -1.0,
) -> bpy.types.Object:
    """Apply Solidify (even thickness, BEFORE Subsurf) + Subdivision Surface + Smooth."""
    apply_scale(obj)
    if thickness > 0.0:
        sol = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
        sol.thickness = thickness
        sol.offset = offset
        sol.use_even_offset = True

    sub = obj.modifiers.new(name="Subdivision", type="SUBSURF")
    sub.levels = levels
    sub.render_levels = render_levels if render_levels is not None else levels
    set_smooth_shading(obj)
    return obj


def make_vessel_from_profile(
    name: str,
    width: float = 0.22,
    depth: float = 0.22,
    height: float = 0.20,
    wall_thickness: float = 0.025,
    subd_levels: int = 2,
    loc: Sequence[float] = (0.0, 0.0, 0.0),
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Create a cute plump open pot/bowl/mug via hollow box + Solidify + SubD."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(width, depth, height), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0.0, 0.0, height * 0.5), verts=bm.verts)
    bm.faces.ensure_lookup_table()
    top_faces = [f for f in bm.faces if f.normal.z > 0.8]
    if top_faces:
        bmesh.ops.delete(bm, geom=top_faces, context="FACES")

    # Add horizontal mid-loop so silhouette is softly rounded rather than boxy
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-4], cuts=1)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    link_to_collection(obj, collection)
    add_cushion_subd(obj, levels=subd_levels, thickness=wall_thickness, offset=-1.0)
    return obj


# ---------------------------------------------------------------------------
# Family 3: Pure bmesh Round Cube & Quad-Circle Holes
# ---------------------------------------------------------------------------

def make_round_cube(
    name: str,
    radius: float = 0.5,
    size: Sequence[float] | None = None,
    cuts: int = 4,
    roundness: float = 1.0,
    bottom_origin: bool = True,
    loc: Sequence[float] = (0.0, 0.0, 0.0),
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build an all-quad Round Cube without Extra Mesh Objects addon (zero pole pinching)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=cuts, use_grid_fill=True)

    for v in bm.verts:
        if v.co.length > 1e-8:
            cube_pt = v.co * radius
            sphere_pt = v.co.normalized() * radius
            v.co = cube_pt.lerp(sphere_pt, roundness)

    if size is not None:
        sx, sy, sz = size
        cur = max(radius * 2.0, 1e-6)
        bmesh.ops.scale(bm, vec=(sx / cur, sy / cur, sz / cur), verts=bm.verts)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bottom_origin and bm.verts:
        min_z = min(v.co.z for v in bm.verts)
        bmesh.ops.translate(bm, vec=(0.0, 0.0, -min_z), verts=bm.verts)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    link_to_collection(obj, collection)
    set_smooth_shading(obj)
    return obj


def _project_loop_to_circle(
    bm: bmesh.types.BMesh,
    faces: list[bmesh.types.BMFace],
    radius: float,
) -> tuple[Vector, Vector]:
    """Project boundary verts of a planar face patch onto a circle of radius."""
    center = sum((f.calc_center_median() for f in faces), Vector((0, 0, 0))) / len(faces)
    normal = sum((f.normal for f in faces), Vector((0, 0, 0))).normalized()
    ref = Vector((0.0, 0.0, 1.0)) if abs(normal.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u = normal.cross(ref).normalized()
    v = normal.cross(u).normalized()

    face_set = set(faces)
    boundary_verts = set()
    for f in faces:
        for e in f.edges:
            if len([lf for lf in e.link_faces if lf in face_set]) == 1:
                boundary_verts.update(e.verts)

    for vert in boundary_verts:
        rel = vert.co - center
        pu = rel.dot(u)
        pv = rel.dot(v)
        ang = math.atan2(pv, pu)
        depth_offset = rel.dot(normal)
        vert.co = center + normal * depth_offset + (u * math.cos(ang) + v * math.sin(ang)) * radius

    return center, normal


def cut_quad_circle_hole(
    bm: bmesh.types.BMesh,
    target_faces: list[bmesh.types.BMFace],
    radius: float,
    guard_inset: float = 0.01,
    extrude_depth: float = 0.0,
    delete_inner: bool = False,
) -> list[bmesh.types.BMFace]:
    """Pure bmesh LoopTools-Circle replacement: circles a quad patch and insets/extrudes."""
    if not target_faces:
        return []
    _, normal = _project_loop_to_circle(bm, target_faces, radius)

    # Guard ring around the circle for clean shading & bevel flow
    if guard_inset > 0.0:
        res = bmesh.ops.inset_region(
            bm,
            faces=target_faces,
            thickness=guard_inset,
            depth=0.0,
            use_boundary=True,
            use_even_offset=True,
        )
        inner_faces = [f for f in target_faces if f.is_valid]
    else:
        inner_faces = [f for f in target_faces if f.is_valid]

    if delete_inner:
        bmesh.ops.delete(bm, geom=inner_faces, context="FACES")
        return []

    if abs(extrude_depth) > 1e-6:
        ext = bmesh.ops.extrude_face_region(bm, geom=inner_faces)
        ext_verts = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=ext_verts, vec=normal * extrude_depth)
        new_faces = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMFace)]
        return new_faces

    return inner_faces


# ---------------------------------------------------------------------------
# Family 4: Curves, Handles, Ropes & Room Shell
# ---------------------------------------------------------------------------

def make_cord(
    name: str,
    points: Sequence[Sequence[float]],
    radius: float = 0.01,
    bevel_res: int = 3,
    resolution_u: int = 16,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Create a smooth rounded tube curve with filled end caps (cables, ropes, handles)."""
    curve = bpy.data.curves.new(name=name, type="CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = resolution_u
    curve.bevel_depth = radius
    curve.bevel_resolution = bevel_res
    curve.use_fill_caps = True

    spline = curve.splines.new(type="NURBS")
    spline.points.add(len(points) - 1)
    for idx, pt in enumerate(points):
        spline.points[idx].co = (pt[0], pt[1], pt[2], 1.0)
    spline.use_endpoint_u = True
    spline.order_u = min(4, len(points))

    obj = bpy.data.objects.new(name, curve)
    link_to_collection(obj, collection)
    return obj


def make_l_room_shell(
    name: str = "Room_Shell",
    width: float = 4.2,
    depth: float = 4.2,
    height: float = 3.0,
    thickness: float = 0.18,
    bevel_width: float = 0.025,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build Andrew Woan's cutaway isometric L-room opening toward (+X, -Y) camera.

    Interior floor top lies at Z = 0, back wall runs along +Y (at y = +depth/2),
    and left wall runs along -X (at x = -width/2) so a camera at (+X, -Y, +Z) sees inside.
    """
    hx, hy = width * 0.5, depth * 0.5
    bm = bmesh.new()
    # Floor quad at Z=0
    v_fl = [
        bm.verts.new((-hx, -hy, 0.0)),
        bm.verts.new((hx, -hy, 0.0)),
        bm.verts.new((hx, hy, 0.0)),
        bm.verts.new((-hx, hy, 0.0)),
    ]
    bm.faces.new(v_fl)
    # Back wall at Y = +hy
    v_bw = [
        v_fl[3],
        v_fl[2],
        bm.verts.new((hx, hy, height)),
        bm.verts.new((-hx, hy, height)),
    ]
    bm.faces.new(v_bw)
    # Left wall at X = -hx
    v_lw = [
        v_fl[0],
        v_fl[3],
        v_bw[3],
        bm.verts.new((-hx, -hy, height)),
    ]
    bm.faces.new(v_lw)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Ensure normals point inward (+Z on floor, -Y on back wall, +X on left wall)
    # so Solidify(offset=1.0) thickens OUTWARD leaving interior exactly at x=-hx, y=hy, z=0!
    for f in bm.faces:
        c = f.calc_center_median()
        if abs(c.z) < 1e-4 and f.normal.z < 0:
            f.normal_flip()
        elif abs(c.y - hy) < 1e-4 and f.normal.y > 0:
            f.normal_flip()
        elif abs(c.x + hx) < 1e-4 and f.normal.x < 0:
            f.normal_flip()

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, collection)

    sol = obj.modifiers.new(name="WallThickness", type="SOLIDIFY")
    sol.thickness = thickness
    sol.offset = -1.0  # -1 pushes opposite inward normals => thickens outward!
    sol.use_even_offset = True

    add_plump_bevel(obj, width=bevel_width, segments=4, angle_deg=35.0, weighted_normal=True)
    return obj


def make_floor_planks(
    name: str = "Floor_Planks",
    width: float = 4.18,
    depth: float = 4.18,
    rows: int = 10,
    cols: int = 3,
    gap: float = 0.012,
    thickness: float = 0.032,
    bevel_width: float = 0.006,
    z: float = 0.0,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Build staggered wooden floor planks resting at Z=z (one clean joined mesh)."""
    bm = bmesh.new()
    plank_d = (depth - gap * (rows + 1)) / rows
    base_x0 = -width * 0.5
    base_y0 = -depth * 0.5

    for r in range(rows):
        y = base_y0 + gap + r * (plank_d + gap)
        # Alternate pattern: 3 planks vs 2+half-offset planks
        if r % 2 == 0:
            widths = [(width - gap * (cols + 1)) / cols] * cols
        else:
            unit = (width - gap * (cols + 2)) / (cols)
            widths = [unit * 0.5] + [unit] * (cols - 1) + [unit * 0.5]

        cur_x = base_x0 + gap
        for w in widths:
            cx = cur_x + w * 0.5
            cy = y + plank_d * 0.5
            cz = z + thickness * 0.5
            ret = bmesh.ops.create_cube(bm, size=1.0)
            verts = ret["verts"]
            bmesh.ops.scale(bm, vec=(w, plank_d, thickness), verts=verts)
            bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=verts)
            cur_x += w + gap

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, collection)
    add_plump_bevel(obj, width=bevel_width, segments=3, angle_deg=35.0, weighted_normal=True)
    return obj


# ---------------------------------------------------------------------------
# Family 5: Cleaned 3D Text
# ---------------------------------------------------------------------------

def make_3d_text(
    name: str,
    body: str,
    size: float = 0.24,
    extrude: float = 0.025,
    bevel_depth: float = 0.006,
    bevel_res: int = 2,
    loc: Sequence[float] = (0.0, 0.0, 0.0),
    rot_deg: Sequence[float] = (90.0, 0.0, 0.0),
    to_mesh: bool = True,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Create cute beveled 3D text; if to_mesh=True, merges duplicate font verts."""
    txt = bpy.data.curves.new(name=name, type="FONT")
    txt.body = body
    txt.size = size
    txt.extrude = extrude
    txt.bevel_depth = bevel_depth
    txt.bevel_resolution = bevel_res
    txt.align_x = "CENTER"
    txt.align_y = "CENTER"

    obj = bpy.data.objects.new(name, txt)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
    link_to_collection(obj, collection)

    if to_mesh:
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        eval_obj = obj.evaluated_get(deps)
        mesh = bpy.data.meshes.new_from_object(eval_obj)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.curves.remove(txt)

        obj = bpy.data.objects.new(name, mesh)
        obj.location = Vector(loc)
        obj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
        link_to_collection(obj, collection)
        set_smooth_shading(obj, auto_angle_deg=35.0)
    return obj


# ---------------------------------------------------------------------------
# Stylized Pastel Materials & Cozy Lighting
# ---------------------------------------------------------------------------

def pastel_material(
    name: str,
    hex_color: str,
    roughness: float = 0.78,
    metallic: float = 0.0,
    secondary_hex: str | None = None,
    gradient_axis: str = "Z",
    wood_grain: bool = False,
    emission_strength: float = 0.0,
    glass: bool = False,
) -> bpy.types.Material:
    """Create a Blender 5.2 node material using Object coordinates (safe under Ctrl+J joins)."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    if mat.node_tree is None:
        mat.use_nodes = True

    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (220, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    c1 = hex_to_linear_rgba(hex_color)
    if glass:
        bsdf.inputs["Base Color"].default_value = c1
        bsdf.inputs["Roughness"].default_value = 0.04
        bsdf.inputs["IOR"].default_value = 1.45
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.92
        return mat

    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = c1
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if wood_grain or secondary_hex is not None:
        c2 = hex_to_linear_rgba(secondary_hex or hex_color)
        if secondary_hex is None and wood_grain:
            # Darken primary subtly for cozy procedural wood planks
            c2 = (c1[0] * 0.62, c1[1] * 0.58, c1[2] * 0.54, 1.0)

        coord = nt.nodes.new("ShaderNodeTexCoord")
        coord.location = (-720, 0)
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.location = (-520, 0)
        # Always use Object coordinates so joining/duplicating never shifts procedural scale!
        nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])

        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.location = (-40, 60)
        ramp.color_ramp.elements[0].position = 0.15
        ramp.color_ramp.elements[0].color = c1
        ramp.color_ramp.elements[1].position = 0.85
        ramp.color_ramp.elements[1].color = c2

        if wood_grain:
            mapping.inputs["Scale"].default_value = (1.5, 8.0, 2.0)
            noise = nt.nodes.new("ShaderNodeTexNoise")
            noise.location = (-300, 120)
            noise.inputs["Scale"].default_value = 6.0
            noise.inputs["Detail"].default_value = 4.0
            noise.inputs["Distortion"].default_value = 1.4
            nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
            nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        else:
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            sep.location = (-300, 60)
            nt.links.new(mapping.outputs["Vector"], sep.inputs["Vector"])
            axis = gradient_axis.upper() if gradient_axis.upper() in {"X", "Y", "Z"} else "Z"
            nt.links.new(sep.outputs[axis], ramp.inputs["Fac"])

        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = c1

    return mat


def assign_material(obj: bpy.types.Object, mat: bpy.types.Material) -> bpy.types.Object:
    """Assign a single material cleanly to slot 0 of an object."""
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    return obj


def _enable_cycles_metal(scene: bpy.types.Scene) -> str:
    """Attempt to configure Cycles on Apple Silicon Metal; fall back to CPU cleanly."""
    try:
        scene.render.engine = "CYCLES"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE"
        return "BLENDER_EEVEE"

    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        enabled_any = False
        for d in prefs.devices:
            if d.type == "METAL":
                d.use = True
                enabled_any = True
        if enabled_any:
            scene.cycles.device = "GPU"
            return "CYCLES_METAL"
    except Exception:
        pass
    scene.cycles.device = "CPU"
    return "CYCLES_CPU"


def setup_cozy_lighting_and_camera(
    bg_hex: str = "#D9CAD1",
    cam_loc: Sequence[float] = (6.6, -6.6, 4.9),
    cam_target: Sequence[float] = (-0.1, 0.1, 1.05),
    lens: float = 42.0,
    samples: int = 48,
    res: tuple[int, int] = (1280, 960),
    collection: bpy.types.Collection | None = None,
) -> tuple[bpy.types.Object, str]:
    """Configure cozy pastel world, 3-point Area lights, Cycles Metal, and 3/4 camera."""
    scene = bpy.context.scene
    backend = _enable_cycles_metal(scene)
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.02
        try:
            scene.cycles.use_denoising = True
        except Exception:
            pass

    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    for vt in ("AgX", "Filmic"):
        try:
            scene.view_settings.view_transform = vt
            break
        except TypeError:
            continue
    try:
        scene.view_settings.look = "None"
    except TypeError:
        pass
    scene.view_settings.exposure = 0.15

    # World background
    if scene.world is None:
        scene.world = bpy.data.worlds.new("CozyWorld")
    if scene.world.node_tree is None:
        scene.world.use_nodes = True
    w_nt = scene.world.node_tree
    bg = next((n for n in w_nt.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs["Color"].default_value = hex_to_linear_rgba(bg_hex)
        bg.inputs["Strength"].default_value = 1.15

    def _add_area(name: str, loc: Sequence[float], target: Sequence[float], energy: float, size: float, hex_c: str):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = hex_to_linear_rgba(hex_c)[:3]
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        link_to_collection(lobj, collection)
        return lobj

    # Warm window sun key from +X, -Y high side
    _add_area("Key_WarmSun", (4.8, -3.6, 5.2), cam_target, energy=420.0, size=3.4, hex_c="#FFF0DC")
    # Soft pastel lavender-blue fill from front-left
    _add_area("Fill_PastelSky", (-3.2, -5.5, 3.4), cam_target, energy=180.0, size=4.5, hex_c="#E6DCFF")
    # Gentle top bounce so ceiling shadows stay soft
    _add_area("Bounce_Top", (0.5, -0.5, 4.6), (0.0, 0.0, 0.5), energy=150.0, size=4.2, hex_c="#FFEAF2")

    cam_data = bpy.data.cameras.new("MainCamera")
    cam_data.lens = lens
    cam_data.clip_start = 0.1
    cam_data.clip_end = 100.0
    cam_obj = bpy.data.objects.new("MainCamera", cam_data)
    cam_obj.location = Vector(cam_loc)
    cam_dir = Vector(cam_target) - Vector(cam_loc)
    cam_obj.rotation_euler = cam_dir.to_track_quat("-Z", "Y").to_euler()
    link_to_collection(cam_obj, collection)
    scene.camera = cam_obj

    return cam_obj, backend


def render_diagnostic_angles(
    out_dir: str | Path,
    target_center: Sequence[float] = (0.0, 0.0, 1.0),
    distance: float = 7.5,
    res: int = 640,
    samples: int = 16,
) -> list[Path]:
    """Render 4 diagnostic angles (three_quarter, front, side, top) into out_dir."""
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene

    orig_cam = scene.camera
    orig_rx, orig_ry = scene.render.resolution_x, scene.render.resolution_y
    orig_samples = getattr(scene.cycles, "samples", samples) if scene.render.engine == "CYCLES" else samples
    orig_filepath = scene.render.filepath

    diag_cam_data = bpy.data.cameras.new("_DiagCam")
    diag_cam_data.lens = 38.0
    diag_cam = bpy.data.objects.new("_DiagCam", diag_cam_data)
    scene.collection.objects.link(diag_cam)
    scene.camera = diag_cam

    scene.render.resolution_x = res
    scene.render.resolution_y = res
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = samples

    tgt = Vector(target_center)
    views = {
        "01_three_quarter": Vector((0.75, -0.78, 0.55)).normalized() * distance + tgt,
        "02_front_cutaway": Vector((0.25, -1.0, 0.28)).normalized() * distance + tgt,
        "03_right_side": Vector((1.0, -0.25, 0.28)).normalized() * distance + tgt,
        "04_top_down": Vector((0.25, -0.25, 1.0)).normalized() * (distance * 1.05) + tgt,
    }

    written: list[Path] = []
    try:
        for label, pos in views.items():
            diag_cam.location = pos
            diag_cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
            fp = out_path / f"{label}.png"
            scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            written.append(fp)
    finally:
        scene.camera = orig_cam
        scene.render.resolution_x, scene.render.resolution_y = orig_rx, orig_ry
        if scene.render.engine == "CYCLES":
            scene.cycles.samples = orig_samples
        scene.render.filepath = orig_filepath
        bpy.data.objects.remove(diag_cam, do_unlink=True)
        bpy.data.cameras.remove(diag_cam_data)

    return written


def export_glb(filepath: str | Path, draco: bool = True) -> Path:
    """Export visible scene meshes cleanly as a Three.js-ready .glb file."""
    out = Path(filepath)
    out.parent.mkdir(parents=True, exist_ok=True)
    kwargs = {
        "filepath": str(out),
        "export_format": "GLB",
        "use_visible": True,
        "export_apply": True,
        "export_yup": True,
        "export_materials": "EXPORT",
        "export_cameras": False,
        "export_lights": False,
    }
    if draco:
        kwargs["export_draco_mesh_compression_enable"] = True
        kwargs["export_draco_mesh_compression_level"] = 6
    bpy.ops.export_scene.gltf(**kwargs)
    return out
