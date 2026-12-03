# wkit.py - shared look kit for the Gangasagar stylised world (Blender 5.2, run with -b --factory-startup).
# Conventions: metres, Z up, every prop's FRONT points +Y, origin at its centre on the ground / waterline (z = 0).
# Look: stylised animated film (soft rounded bevels, clean shapes, gentle colour variation), MODERATE saturation,
# natural warm daylight. No photo textures needed; materials are Principled + soft procedural variation.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler

_MATS = {}


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def mat(name, hexcol, rough=0.6, metal=0.0, spec=0.5, vary=0.08, vary_scale=3.0, emit=None, alpha=1.0):
    """Principled material with a soft large-scale colour variation (vary = +-fraction of value) so flat colours
    do not look like plastic. Cached by name."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    col = srgb(hexcol)
    if vary > 0:
        tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = vary_scale; nz.inputs["Detail"].default_value = 2.0
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
        mx.inputs[6].default_value = tuple(c * (1 - vary) for c in col[:3]) + (1,)
        mx.inputs[7].default_value = tuple(min(1.0, c * (1 + vary)) for c in col[:3]) + (1,)
        L.new(nz.outputs["Fac"], mx.inputs["Factor"]); L.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = col
    if emit:
        b.inputs["Emission Color"].default_value = srgb(emit[0]); b.inputs["Emission Strength"].default_value = emit[1]
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    _MATS[name] = m
    return m


def stripes_mat(name, a, b_, width=0.3, axis="X", rough=0.6):
    """Two-colour stripes along an object axis (awnings, tents, ranging rods, hazard bands)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    bs = N["Principled BSDF"]; bs.inputs["Roughness"].default_value = rough
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    d = N.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = width * 2
    L.new(sep.outputs["XYZ".index(axis)], d.inputs[0])
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(d.outputs[0], fr.inputs[0])
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.5; L.new(fr.outputs[0], lt.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = srgb(a); mx.inputs[7].default_value = srgb(b_)
    L.new(lt.outputs[0], mx.inputs["Factor"]); L.new(mx.outputs[2], bs.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- meshes (bmesh, no bpy.ops)
def _obj(name, b, m=None, smooth=True, coll=None):
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    if m:
        me.materials.append(m)
    return o


def _xf(b, loc, size, rot):
    M = Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal(Vector((*size, 1.0)))
    bmesh.ops.transform(b, matrix=M, verts=b.verts)


def box(name, loc, size, m=None, rot=(0, 0, 0), bevel=0.0, coll=None):
    """size = full dimensions (x, y, z). bevel in metres (rounded edges, the cartoon look)."""
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0)
    _xf(b, loc, size, rot)
    o = _obj(name, b, m, smooth=bevel > 0, coll=coll)
    if bevel > 0:
        round_edges(o, bevel)
    return o


def cyl(name, loc, radius, depth, m=None, rot=(0, 0, 0), seg=32, r2=None, bevel=0.0, coll=None):
    """Cylinder along local Z (depth = full length); r2 = top radius for a cone/frustum."""
    b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=True, segments=seg, radius1=radius, radius2=radius if r2 is None else r2, depth=depth)
    _xf(b, loc, (1, 1, 1), rot)
    o = _obj(name, b, m, coll=coll)
    if bevel > 0:
        round_edges(o, bevel)
    return o


def sphere(name, loc, size, m=None, rot=(0, 0, 0), seg=24, rings=12, coll=None):
    b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=rings, radius=1.0)
    _xf(b, loc, size, rot)
    return _obj(name, b, m, coll=coll)


def lathe(name, profile, m=None, loc=(0, 0, 0), seg=48, coll=None):
    """Surface of revolution about Z from [(r, z), ...] bottom to top."""
    b = bmesh.new(); rings = []
    for r, z in profile:
        rings.append([b.verts.new((loc[0] + r * math.cos(2 * math.pi * i / seg), loc[1] + r * math.sin(2 * math.pi * i / seg), loc[2] + z)) for i in range(seg)])
    for a, c in zip(rings, rings[1:]):
        for i in range(seg):
            b.faces.new((a[i], a[(i + 1) % seg], c[(i + 1) % seg], c[i]))
    return _obj(name, b, m, coll=coll)


def from_pydata(name, verts, faces, m=None, smooth=True, coll=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o)
    if m:
        me.materials.append(m)
    return o


def round_edges(o, width, segments=3):
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = width; bv.segments = segments; bv.limit_method = "ANGLE"
    bv.harden_normals = True
    try:
        o.data.shade_smooth()
    except Exception:
        pass
    return o


def join(objs, name):
    """Join meshes (materials kept) without bpy.ops; modifiers are applied first."""
    dg = bpy.context.evaluated_depsgraph_get()
    b = bmesh.new(); mats = []
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        t = bmesh.new(); t.from_mesh(me); ev.to_mesh_clear()
        bmesh.ops.transform(t, matrix=o.matrix_world, verts=t.verts)
        remap = {}
        for i, s in enumerate(o.material_slots):
            if s.material not in mats:
                mats.append(s.material)
            remap[i] = mats.index(s.material)
        for f in t.faces:
            f.material_index = remap.get(f.material_index, 0)
        tm = bpy.data.meshes.new("_t"); t.to_mesh(tm); t.free()
        b.from_mesh(tm); bpy.data.meshes.remove(tm)
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for m in mats:
        me.materials.append(m)
    out = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(out)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    return out


def group(name, objs, coll_name=None):
    """Parent objs under an empty `name` at the origin and put them in collection P_<coll_name or name>."""
    root = bpy.data.objects.new(name, None)
    col = bpy.data.collections.get("P_" + (coll_name or name)) or bpy.data.collections.new("P_" + (coll_name or name))
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    col.objects.link(root)
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None:
            o.parent = root
    return root


# ---------------------------------------------------------------- preview
def preview(path, target=(0, 0, 1.0), dist=None, yaw=35.0, pitch=18.0, lens=50.0, size=(1600, 900), ground="#cdb58c", samples=32):
    """Warm daylight EEVEE still of everything in the scene, 3/4 view. dist auto-fits the scene bounds."""
    sc = bpy.context.scene
    pts = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == "MESH" for c in o.bound_box]
    if pts and dist is None:
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        target = (mn + mx) / 2
        dist = (mx - mn).length * 1.9 * lens / 50.0
    g = box("_ground", (0, 0, -0.01), (4000, 4000, 0.02), mat("_ground", ground, 0.95, vary=0.05))
    w = bpy.data.worlds.new("_w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.76, 1.0, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sun = bpy.data.objects.new("_sun", bpy.data.lights.new("_sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy = 3.4; sun.data.color = (1.0, 0.93, 0.83); sun.data.angle = math.radians(3)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = lens; cam.data.clip_end = 20000
    a, p = math.radians(yaw), math.radians(pitch)
    T = Vector(target)
    cam.location = T + Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p))) * dist
    cam.rotation_euler = (T - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = samples
    for k in ("use_raytracing", "use_shadows", "use_gtao"):
        try:
            setattr(sc.eevee, k, True)
        except Exception:
            pass
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Base Contrast"
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in (g, sun, cam):
        bpy.data.objects.remove(o, do_unlink=True)


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def save(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)
