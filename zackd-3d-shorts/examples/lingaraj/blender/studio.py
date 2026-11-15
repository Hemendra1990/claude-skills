# studio.py - plain light studio (cyclorama, soft even light, EEVEE) used by the Lingaraj cast sheets and probes.
import bpy, math
from mathutils import Vector


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def setup(bg="#e6e3dc", samples=48, sun=2.2, amb=0.85):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("studio"); sc.world = w; w.use_nodes = True
    b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (1, 1, 1, 1); b.inputs[1].default_value = amb
    col = bpy.data.collections.new("STUDIO"); sc.collection.children.link(col)
    # cyclorama: floor running into a curved back wall
    prof = [(-30, 0.0)]
    R = 3.0; y0 = 6.0
    for k in range(13):
        a = math.pi / 2 * k / 12
        prof.append((y0 + R * math.sin(a), R - R * math.cos(a)))
    prof.append((y0 + R, 40))
    verts, faces = [], []
    for (y, z) in prof:
        verts += [(-60, y, z), (60, y, z)]
    for k in range(len(prof) - 1):
        a = 2 * k; faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new("cyc"); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    cyc = bpy.data.objects.new("cyc", me); col.objects.link(cyc)
    m = bpy.data.materials.new("cyc"); m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = srgb(bg); bs.inputs["Roughness"].default_value = 1.0
    bs.inputs["Specular IOR Level"].default_value = 0.0
    me.materials.append(m)
    def light(name, kind, loc, energy, size=None, target=(0, 0, 1.0), color=(1, 1, 1)):
        d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
        if kind == "AREA": d.shape = "DISK"; d.size = size
        if kind == "SUN": d.angle = math.radians(size)
        o = bpy.data.objects.new(name, d); col.objects.link(o); o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return o
    light("key", "SUN", (-3.0, -6.0, 7.0), sun, 25, color=(1.0, 0.97, 0.93))
    light("fill", "SUN", (5.0, -6.0, 3.0), sun * 0.45, 40, color=(0.93, 0.96, 1.0))
    light("rim", "SUN", (2.0, 6.0, 5.0), sun * 0.35, 30)
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = samples
    for k, v in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True)):
        try: setattr(sc.eevee, k, v)
        except Exception: pass
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
    cam.data.clip_start = 0.05; cam.data.clip_end = 200
    return cam


def shoot(cam, path, target, loc, lens, rx, ry, ortho=None):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.resolution_percentage = 100
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho: cam.data.ortho_scale = ortho
    cam.data.lens = lens; cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
