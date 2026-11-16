"""High-altitude dusk sky: the airliner at 20,000 ft, the U-2 above 60,000 ft, a sunset cloud sea, the ground below
in twilight with town lights, and the 'fiery object' glint. Planes come from out/planes.blend (U2 Root, CONNIE Root).
    blender -b --factory-startup --python sky.py -- [--stills]
Units: metres, but the vertical scale is compressed for EEVEE (clouds 0-1.2 km below the airliner layer) and the
separation of the two planes is staged per shot by the shot script (it moves the roots), not kept at 12 km.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, noise

sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import zd_compat as zc

HOME = os.path.expanduser("~/ufo-short")
OUT = HOME + "/blender/out"
STILLS = "--stills" in sys.argv
CLOUD_Z = 0.0          # cloud-sea top ~ z 0..+250
AIR_Z = 1400.0         # airliner layer


def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c


def cloud_material():
    """Cloud sea: bright diffuse + translucency, soft blue in shadow; height drives a little density-like tint."""
    m = bpy.data.materials.new("Cloud Sea")
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    dif = N.new("ShaderNodeBsdfDiffuse"); dif.inputs["Roughness"].default_value = 1.0
    tr = N.new("ShaderNodeBsdfTranslucent")
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -60.0; mr.inputs["From Max"].default_value = 260.0
    L.new(sep.outputs[2], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.36, 0.38, 0.58, 1)
    ramp.color_ramp.elements[1].color = (1.0, 0.93, 0.86, 1)
    L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], dif.inputs["Color"])
    tr.inputs["Color"].default_value = (1.0, 0.62, 0.42, 1)
    mix = N.new("ShaderNodeMixShader"); mix.inputs[0].default_value = 0.42
    L.new(dif.outputs[0], mix.inputs[1]); L.new(tr.outputs[0], mix.inputs[2])
    # tiny bump for the cauliflower texture
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.02; nz.inputs["Detail"].default_value = 8
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 8.0
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], dif.inputs["Normal"])
    L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def cloud_sea(c, size=60000.0, n=420):
    """Displaced grid: billowy tops (abs-noise 'cauliflower'), gaps where the noise dips under the floor."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        a = 0.0; f = 1.0 / 2600.0; amp = 1.0
        for _ in range(6):
            a += amp * abs(noise.noise(Vector((x * f, y * f, 0.3))))
            f *= 2.1; amp *= 0.5
        big = noise.noise(Vector((x / 9000.0, y / 9000.0, 4.0)))
        h = 420.0 * (a - 0.55) + 260.0 * big
        v.co.z = CLOUD_Z + max(-260.0, h)
    me = bpy.data.meshes.new("Cloud Sea"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Cloud Sea", me); c.objects.link(ob)
    me.materials.append(cloud_material())
    for p in me.polygons:
        p.use_smooth = True
    ob.visible_shadow = True
    return ob


def cloud_far(c, mat):
    """Coarse far cloud sheet out to 400 km so no edge shows at the horizon; sits a little lower than the near sea."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=160, y_segments=160, size=200000.0)
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        r = math.hypot(x, y)
        a = abs(noise.noise(Vector((x / 9000.0, y / 9000.0, 0.7)))) + 0.5 * abs(noise.noise(Vector((x / 3500.0, y / 3500.0, 1.9))))
        v.co.z = CLOUD_Z - 120.0 + 300.0 * (a - 0.4) - (0.0 if r > 26000 else 400.0)
    me = bpy.data.meshes.new("Cloud Far"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Cloud Far", me); c.objects.link(ob)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    ob.visible_shadow = False
    return ob


def ground_below(c):
    """Dark twilight land 2.5 km under the clouds, with clusters of warm town lights (seen through cloud gaps)."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=60000.0)
    me = bpy.data.meshes.new("Land"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Land", me); c.objects.link(ob); ob.location.z = -2600.0
    m = bpy.data.materials.new("Night Land"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (0.03, 0.035, 0.05, 1); p.inputs["Roughness"].default_value = 1
    me.materials.append(m)
    # town lights: icospheres scattered in clusters
    rnd = random.Random(3)
    bm = bmesh.new()
    for t in range(60):
        cx, cy = rnd.uniform(-25000, 25000), rnd.uniform(-25000, 25000)
        k = rnd.randint(20, 160)
        for _ in range(k):
            x = cx + rnd.gauss(0, 500); y = cy + rnd.gauss(0, 500)
            bmesh.ops.create_icosphere(bm, subdivisions=0, radius=rnd.uniform(6, 16), matrix=Matrix.Translation((x, y, -2590.0)))
    me = bpy.data.meshes.new("Town Lights"); bm.to_mesh(me); bm.free()
    tl = bpy.data.objects.new("Town Lights", me); c.objects.link(tl)
    em = bpy.data.materials.new("Town Glow"); em.use_nodes = True
    p = em.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (1.0, 0.62, 0.30, 1); p.inputs["Emission Strength"].default_value = 40.0
    p.inputs["Base Color"].default_value = (0, 0, 0, 1)
    me.materials.append(em)
    tl.visible_shadow = False
    return ob


def sky_world(sc):
    """Physically based multiple-scattering sky; altitude + sun elevation are keyed per shot by the shot script."""
    w = bpy.data.worlds.new("Dusk Sky"); w.use_nodes = True; sc.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.name = "Sky"
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_size = math.radians(1.2)
    sky.sun_intensity = 0.4
    sky.sun_elevation = math.radians(1.5)
    sky.sun_rotation = math.radians(270.0)
    sky.altitude = 6000.0
    sky.air_density = 1.0
    sky.aerosol_density = 1.6
    sky.ozone_density = 1.4
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.22
    return w, sky


def sun_lamp(sc):
    s = bpy.data.lights.new("Dusk Sun", "SUN"); s.energy = 5.0; s.color = (1.0, 0.62, 0.38); s.angle = math.radians(0.5)
    o = bpy.data.objects.new("Dusk Sun", s); sc.collection.objects.link(o)
    return o


def aim_sun(sun_ob, sky, el_deg, rot_deg=270.0):
    """Point the lamp and the sky's sun the same way. Sky rotation 270 deg puts the sun toward -X? (checked in stills)."""
    el = math.radians(el_deg)
    sky.sun_elevation = el
    sky.sun_rotation = math.radians(rot_deg)
    # Blender sky: sun direction = (sin(rot)cos(el)?) -> measured empirically below; keep lamp from the same side
    az = math.radians(rot_deg)
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el) * -1.0, math.sin(el)))
    sun_ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    return d


def glint(c):
    """The 'fiery object': a tiny hot emitter + soft halo card; compositor glare turns it into a star."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=6.0, location=(0, 0, 0))
    g = bpy.context.active_object
    for u in list(g.users_collection):
        u.objects.unlink(g)
    c.objects.link(g); g.name = "Glint"
    m = bpy.data.materials.new("Glint Fire"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (1, 0.6, 0.3, 1)
    p.inputs["Emission Color"].default_value = (1.0, 0.55, 0.22, 1); p.inputs["Emission Strength"].default_value = 400.0
    g.data.materials.append(m)
    g.visible_shadow = False
    return g


def compositor(sc):
    """Glare (fog glow for the bloom + streaks for the glint) + slight lens distortion; Blender 5.x sockets."""
    ng = bpy.data.node_groups.new("Sky Finish", "CompositorNodeTree")
    sc.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")
    out = ng.nodes.new("NodeGroupOutput")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    g1 = ng.nodes.new("CompositorNodeGlare")
    g2 = ng.nodes.new("CompositorNodeGlare")

    def setin(node, name, val):
        for i in node.inputs:
            if i.name == name:
                try:
                    i.default_value = val
                except Exception:
                    pass
                return True
        try:
            setattr(node, name.lower().replace(" ", "_"), val)
        except Exception:
            pass
    setin(g1, "Type", "Fog Glow"); setin(g1, "Threshold", 1.2); setin(g1, "Strength", 0.35); setin(g1, "Size", 0.6)
    setin(g2, "Type", "Streaks"); setin(g2, "Threshold", 90.0); setin(g2, "Strength", 0.8); setin(g2, "Streaks", 6)
    setin(g2, "Streaks Angle", math.radians(15)); setin(g2, "Fade", 0.92)
    for n in (g1, g2):
        for attr, v in (("glare_type", None),):
            pass
    try:
        g1.glare_type = "FOG_GLOW"; g2.glare_type = "STREAKS"
    except Exception:
        pass
    ng.links.new(rl.outputs["Image"], g1.inputs[0])
    ng.links.new(g1.outputs[0], g2.inputs[0])
    ng.links.new(g2.outputs[0], out.inputs[0])
    return ng


def append_planes(c):
    p = OUT + "/planes.blend"
    if not os.path.exists(p):
        print("NO PLANES YET")
        return None, None
    with bpy.data.libraries.load(p, link=False) as (s, d):
        d.objects = s.objects
    for o in d.objects:
        if o:
            c.objects.link(o)
    for m in bpy.data.materials:
        if "Nav" in m.name and m.use_nodes:
            p = m.node_tree.nodes.get("Principled BSDF")
            if p:
                p.inputs["Emission Strength"].default_value = 6.0
    return bpy.data.objects.get("U2 Root"), bpy.data.objects.get("CONNIE Root")


def look(sc):
    zc.set_engine(sc, "EEVEE")
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    e = sc.eevee
    e.use_raytracing = True; e.ray_tracing_method = "SCREEN"
    e.shadow_pool_size = "1024"
    e.taa_render_samples = 24
    sc.render.resolution_x, sc.render.resolution_y = 1440, 2560
    sc.render.fps = 30


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene; sc.name = "Sky"
    look(sc)
    C = coll("SKY")
    cs = cloud_sea(C)
    cloud_far(C, cs.data.materials[0])
    ground_below(C)
    w, sky = sky_world(sc)
    sun = sun_lamp(sc)
    aim_sun(sun, sky, 1.5)
    g = glint(C)
    g.location = (0, 3000, AIR_Z + 2600)
    compositor(sc)
    cp = coll("PLANES")
    u2, cn = append_planes(cp)
    cam = bpy.data.objects.new("Check Cam", bpy.data.cameras.new("Check Cam")); sc.collection.objects.link(cam)
    cam.data.lens = 30; cam.data.clip_start = 0.5; cam.data.clip_end = 120000
    sc.camera = cam
    if cn:
        cn.location = (0, 0, AIR_Z)
    if u2:
        u2.location = (400, 2500, AIR_Z + 2600)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + "/sky.blend")
    print("SKY SAVED")
    if STILLS:
        d = OUT + "/sky_check"; os.makedirs(d, exist_ok=True)
        sc.render.resolution_percentage = 50
        sc.render.image_settings.file_format = "JPEG"
        views = {"horizon": ((0, -60, AIR_Z + 8), (0, 2000, AIR_Z + 120), 28, 1.5),
                 "lookup": ((-20, -40, AIR_Z - 6), (0, 3000, AIR_Z + 2600), 35, 1.5),
                 "sunset_side": ((-90, -10, AIR_Z + 20), (0, 0, AIR_Z), 32, -0.5),
                 "high": ((300, 2400, AIR_Z + 2620), (400, 2500, AIR_Z + 2600), 35, 1.5)}
        for k, (loc, at, lens, el) in views.items():
            cam.location = loc; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
            cam.data.lens = lens
            aim_sun(sun, sky, el)
            sc.render.filepath = "%s/%s.jpg" % (d, k)
            bpy.ops.render.render(write_still=True)
            print("STILL", k)


main()
