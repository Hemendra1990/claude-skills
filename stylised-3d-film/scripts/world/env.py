# env.py - Gangasagar environment pieces: river water (tide z keyable), wet mud flats and sandbars, dry beach, mainland
# bank, far island strip, physical sky with sun, stylised cumulus clouds. Uses wkit (same look as the props).
import bpy, bmesh, math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wkit as W
from mathutils import Vector, noise

SUN = {"elev": 38.0, "rot": 205.0}         # degrees; rot = azimuth the sun comes FROM (0 = +Y, 90 = +X)


def _nodes(m):
    return m.node_tree.nodes, m.node_tree.links


# ---------------------------------------------------------------- materials
def water_mat(name="Water", deep="#3f6470", shallow="#7f8a6e", rough=0.06, ripple=0.35, speed=0.04):
    """Silty Muriganga water: muddy teal, glossy, small animated ripples (noise bump drifting with #frame).
    Shallow tint where the water is thin over mud (uses the 'depth' attribute if a mesh provides it, else deep)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = _nodes(m); b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["IOR"].default_value = 1.33
    b.inputs["Specular IOR Level"].default_value = 0.6
    b.inputs["Base Color"].default_value = W.srgb(deep)
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); L.new(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (0.35, 0.8, 1.0)
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.55
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    d = nz.inputs["W"].driver_add("default_value"); d.driver.expression = "frame * %f" % speed
    nz2 = N.new("ShaderNodeTexNoise"); nz2.noise_dimensions = "4D"; nz2.inputs["Scale"].default_value = 0.6; nz2.inputs["Detail"].default_value = 2.0
    L.new(mp.outputs["Vector"], nz2.inputs["Vector"])
    d2 = nz2.inputs["W"].driver_add("default_value"); d2.driver.expression = "frame * %f" % (speed * 0.3)
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.5
    L.new(nz.outputs["Fac"], mx.inputs[0]); L.new(nz2.outputs["Fac"], mx.inputs[2])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = ripple; bp.inputs["Distance"].default_value = 0.05
    L.new(mx.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    # broad colour drift so the river is not one flat tone
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = W.srgb(deep); cm.inputs[7].default_value = W.srgb(shallow)
    fac = N.new("ShaderNodeMapRange"); fac.inputs["From Min"].default_value = 0.35; fac.inputs["From Max"].default_value = 0.75
    fac.inputs["To Max"].default_value = 0.35
    L.new(nz2.outputs["Fac"], fac.inputs["Value"]); L.new(fac.outputs[0], cm.inputs["Factor"]); L.new(cm.outputs[2], b.inputs["Base Color"])
    return m


def mud_mat(name="Mud", dry="#8a7558", wet="#5e4f3e", wet_level=0.6, ripples=True):
    """Tidal mud: darker and glossy where wet (low), paler and matte where it has dried (high). 'wet_level' = world z
    of the wet/dry line, keyable via the node 'wetz' (Value node) for the falling tide."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = _nodes(m); b = N["Principled BSDF"]
    tc = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Position"], sep.inputs[0])
    wz = N.new("ShaderNodeValue"); wz.name = "wetz"; wz.outputs[0].default_value = wet_level
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; L.new(sep.outputs[2], sub.inputs[0]); L.new(wz.outputs[0], sub.inputs[1])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.05; mr.inputs["From Max"].default_value = 0.25
    L.new(sub.outputs[0], mr.inputs["Value"])                                   # 0 wet .. 1 dry
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = W.srgb(wet); cm.inputs[7].default_value = W.srgb(dry)
    L.new(mr.outputs[0], cm.inputs["Factor"]); L.new(cm.outputs[2], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.12; rr.inputs["To Max"].default_value = 0.85
    L.new(mr.outputs[0], rr.inputs["Value"]); L.new(rr.outputs[0], b.inputs["Roughness"])
    if ripples:                                                                  # wavy ripple marks left by the tide
        tco = N.new("ShaderNodeTexCoord")
        wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.inputs["Scale"].default_value = 0.9
        wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3.0
        L.new(tco.outputs["Object"], wv.inputs["Vector"])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.02
        L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def sand_mat(name="Sand", col="#c9a97a", wet="#9a8060", wet_z=0.06):
    m = W.mat(name, col, rough=0.92, vary=0.06, vary_scale=0.4)
    N, L = _nodes(m); b = N["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
    geo = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sp.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = wet_z - 0.12; mr.inputs["From Max"].default_value = wet_z + 0.04
    L.new(sp.outputs[2], mr.inputs["Value"])                                   # 0 wet .. 1 dry
    wm = N.new("ShaderNodeMix"); wm.data_type = "RGBA"; wm.inputs[6].default_value = W.srgb(wet)
    if src:
        L.new(src, wm.inputs[7])
    else:
        wm.inputs[7].default_value = W.srgb(col)
    L.new(mr.outputs[0], wm.inputs["Factor"]); L.new(wm.outputs[2], b.inputs["Base Color"])
    rr_ = N.new("ShaderNodeMapRange"); rr_.inputs["To Min"].default_value = 0.2; rr_.inputs["To Max"].default_value = 0.92
    L.new(mr.outputs[0], rr_.inputs["Value"]); L.new(rr_.outputs[0], b.inputs["Roughness"])
    tc = N.new("ShaderNodeTexCoord")
    wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 0.5; wv.inputs["Distortion"].default_value = 8.0
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12
    L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def grass_mat(name="Grass", col="#6f8f3f"):
    return W.mat(name, col, rough=0.85, vary=0.18, vary_scale=0.15)


# ---------------------------------------------------------------- meshes
def water(name="Water", size=(6000, 6000), z=0.0, mat=None, res=1):
    o = W.box(name, (0, 0, z - 0.05), (size[0], size[1], 0.1), mat or water_mat())
    o["tide_z"] = z
    return o


def terrain(name, size, res, height_fn, mat, loc=(0, 0, 0)):
    """Grid (size m, res verts per side) with z = height_fn(x, y) in world terms."""
    nx, ny = res
    sx, sy = size
    verts = []
    for j in range(ny):
        for i in range(nx):
            x = loc[0] - sx / 2 + sx * i / (nx - 1); y = loc[1] - sy / 2 + sy * j / (ny - 1)
            verts.append((x, y, height_fn(x, y)))
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    return W.from_pydata(name, verts, faces, mat)


def fbm(x, y, s=1.0, oct_=4, seed=0):
    v = 0.0; a = 1.0; f = s; tot = 0.0
    for k in range(oct_):
        v += a * noise.noise(Vector((x * f + seed * 17.3, y * f - seed * 9.1, seed * 3.7)))
        tot += a; a *= 0.5; f *= 2.0
    return v / tot


def sandbars(name="Sandbars", size=(800, 800), loc=(0, 0, 0), top=0.6, floor=-1.6, scale=0.004, seed=1, res=(180, 180), mat=None):
    """Tidal flats: smooth mounded bars rising to `top` above mean water and channels down to `floor`."""
    def h(x, y):
        n = fbm(x, y, scale, 4, seed)                        # -1..1
        t = max(0.0, min(1.0, (n + 0.32) / 0.45))
        t = t * t * (3 - 2 * t)
        return floor + (top - floor) * t
    return terrain(name, size, res, h, mat or mud_mat(name + ".mud", wet_level=top - 0.35), loc)


def bank(name="Bank", length=1200, depth=160, loc=(0, 0, 0), face=+1, beach=40, height=3.0, seed=3, mat_sand=None, mat_grass=None):
    """Shore: water edge (y = loc.y) -> sloping beach -> raised grassy bank. face=+1: land lies toward -Y, water toward +Y."""
    def h(x, y):
        d = (loc[1] - y) * face                               # distance inland
        if d < 0:
            return -1.2 + 0.02 * d
        if d < beach:
            return -0.3 + (d / beach) * 1.3 + 0.15 * fbm(x, y, 0.05, 2, seed)
        t = min(1.0, (d - beach) / 25.0)
        return 1.0 + t * (height - 1.0) + 0.6 * fbm(x, y, 0.02, 3, seed)
    o = terrain(name, (length, depth), (240, 80), h, mat_sand or sand_mat(name + ".sand"), (loc[0], loc[1] - face * (depth / 2 - 30), 0))
    o.data.materials.append(mat_grass or grass_mat(name + ".grass"))
    for p in o.data.polygons:                                 # grass where the bank is high
        if sum(o.data.vertices[v].co.z for v in p.vertices) / len(p.vertices) > 1.6:
            p.material_index = 1
    return o


def far_island(name="FarIsland", y=3000.0, width=9000.0, seed=5, trees=900, mat_sand=None):
    """The island on the horizon: a pale beach strip, a dark band of casuarina/palm silhouettes, low and long."""
    objs = [W.box(name + ".beach", (0, y + 30, 0.4), (width, 60, 1.0), mat_sand or sand_mat(name + ".sand", "#d8c39a"), bevel=0.0)]
    rr = random.Random(seed)
    tree = W.mat(name + ".trees", "#35553a", 0.9, vary=0.25, vary_scale=0.01)
    for i in range(trees):
        x = rr.uniform(-width / 2, width / 2); yy = y + rr.uniform(60, 220); hgt = rr.uniform(12, 22)
        objs.append(W.sphere(name + ".t", (x, yy, hgt * 0.55 + 1), (rr.uniform(6, 11), rr.uniform(6, 11), hgt * 0.5), tree, seg=8, rings=5))
    return W.join(objs, name)


# ---------------------------------------------------------------- sky + light
def sky(elev=None, rot=None, strength=1.0, sun_energy=3.0, sun_col=(1.0, 0.92, 0.80),
        horizon="#e2e6e0", mid="#9fc2e6", zenith="#4a80cc"):
    """Painted gradient sky (horizon warm haze -> clear blue zenith) lighting the scene, plus the sun lamp."""
    elev = SUN["elev"] if elev is None else elev; rot = SUN["rot"] if rot is None else rot
    sc = bpy.context.scene
    w = bpy.data.worlds.new("GS_Sky"); sc.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    bg = N["Background"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    # Generated on the world = view direction; z from -1..1 -> ramp
    cr = N.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = W.srgb(horizon); e[1].position = 0.32; e[1].color = W.srgb(zenith)
    mid_e = e.new(0.05); mid_e.color = W.srgb(mid)
    clamp = N.new("ShaderNodeMath"); clamp.operation = "MAXIMUM"; clamp.inputs[1].default_value = 0.0
    L.new(sep.outputs[2], clamp.inputs[0]); L.new(clamp.outputs[0], cr.inputs["Fac"])
    L.new(cr.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0 * strength
    sun = bpy.data.objects.get("GS_Sun") or bpy.data.objects.new("GS_Sun", bpy.data.lights.new("GS_Sun", "SUN"))
    if sun.name not in sc.collection.objects:
        sc.collection.objects.link(sun)
    sun.data.energy = sun_energy; sun.data.color = sun_col; sun.data.angle = math.radians(2.5)
    a = math.radians(rot); el = math.radians(elev)
    d = Vector((math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    return w, sun


def clouds(n=16, seed=7, dist=(2200, 5500), height=(450, 900), center=(0, 0), arc=(-70, 70), base_dir=0.0, scale=1.8):
    """Stylised cumulus from metaballs (one smooth blobby surface per cloud, flatter underside), sunlit white with soft
    blue-grey shading underneath."""
    rr = random.Random(seed)
    cm = bpy.data.materials.get("Cloud") or bpy.data.materials.new("Cloud"); cm.use_nodes = True
    N, L = _nodes(cm); b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0.0
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.6; mr.inputs["From Max"].default_value = 0.6
    L.new(sep.outputs[2], mr.inputs["Value"])
    cmix = N.new("ShaderNodeMix"); cmix.data_type = "RGBA"; cmix.inputs[6].default_value = W.srgb("#b9c4d6"); cmix.inputs[7].default_value = W.srgb("#ffffff")
    L.new(mr.outputs[0], cmix.inputs["Factor"]); L.new(cmix.outputs[2], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = W.srgb("#dfe8f5"); b.inputs["Emission Strength"].default_value = 0.35
    roots = []
    for k in range(n):
        ang = math.radians(base_dir + rr.uniform(*arc)); r = rr.uniform(*dist)
        cx = center[0] + math.sin(ang) * r; cy = center[1] + math.cos(ang) * r; cz = rr.uniform(*height)
        size = rr.uniform(110, 260) * scale
        mb = bpy.data.metaballs.new("cloud%d" % k); mb.resolution = size / 14; mb.render_resolution = size / 22; mb.threshold = 0.6
        for j in range(rr.randint(9, 16)):
            dx = rr.uniform(-1.5, 1.5) * size; dy = rr.uniform(-0.45, 0.45) * size
            t = 1.0 - abs(dx) / (1.6 * size)
            rad = size * rr.uniform(0.45, 0.75) * (0.6 + 0.5 * t)
            el = mb.elements.new(); el.co = (dx, dy, rad * 0.35 + rr.uniform(0, 0.25) * size * t); el.radius = rad; el.stiffness = 1.6
        ob = bpy.data.objects.new("Cloud%d" % k, mb); bpy.context.scene.collection.objects.link(ob)
        ob.location = (cx, cy, cz); ob.scale = (1.0, 1.0, 0.75)
        mb.materials.append(cm)
        roots.append(ob)
    return roots


def render_setup(res=(1080, 1920), samples=48, mist=(250.0, 9000.0), haze=0.32):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = samples
    for k in ("use_raytracing", "use_shadows", "use_gtao"):
        try:
            setattr(sc.eevee, k, True)
        except Exception:
            pass
    try:
        sc.eevee.ray_tracing_options.resolution_scale = "2"
    except Exception:
        pass
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Base Contrast"
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    vl = sc.view_layers[0]; vl.use_pass_mist = True
    w = sc.world
    if w:
        w.mist_settings.start = mist[0]; w.mist_settings.depth = mist[1]; w.mist_settings.falloff = "QUADRATIC"
    haze_compositor(amount=haze)


def haze_compositor(color=(0.78, 0.84, 0.88), amount=0.55):
    """Aerial perspective: blend toward a pale sky colour by the mist pass (a world volume renders black in EEVEE)."""
    sc = bpy.context.scene
    try:
        sc.use_nodes = True
        nt = sc.node_tree
    except Exception:
        nt = None
    if nt is None:
        try:
            nt = bpy.data.node_groups.new("GS_Comp", "CompositorNodeTree"); sc.compositing_node_group = nt
        except Exception:
            return
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new("CompositorNodeRLayers")
    mx = nt.nodes.new("CompositorNodeMixRGB") if hasattr(bpy.types, "CompositorNodeMixRGB") else nt.nodes.new("ShaderNodeMix")
    try:
        out = nt.nodes.new("CompositorNodeComposite")
    except Exception:
        out = nt.nodes.new("NodeGroupOutput"); nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    mul = nt.nodes.new("ShaderNodeMath") if not hasattr(bpy.types, "CompositorNodeMath") else nt.nodes.new("CompositorNodeMath")
    mul.operation = "MULTIPLY"; mul.inputs[1].default_value = amount
    nt.links.new(rl.outputs["Mist"], mul.inputs[0])
    if mx.bl_idname == "ShaderNodeMix":
        mx.data_type = "RGBA"
        nt.links.new(mul.outputs[0], mx.inputs["Factor"]); nt.links.new(rl.outputs["Image"], mx.inputs[6])
        mx.inputs[7].default_value = color + (1.0,); nt.links.new(mx.outputs[2], out.inputs[0])
    else:
        nt.links.new(mul.outputs[0], mx.inputs[0]); nt.links.new(rl.outputs["Image"], mx.inputs[1])
        mx.inputs[2].default_value = color + (1.0,); nt.links.new(mx.outputs[0], out.inputs[0])


def link_cast(names, blend="/Users/hemendra/gangasagar-short/cast/out/cast_all.blend"):
    """Append character collections CH_<name>; returns {name: rig}."""
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = ["CH_" + n for n in names if "CH_" + n in src.collections]
    out = {}
    for c in dst.collections:
        bpy.context.scene.collection.children.link(c)
        out[c.name[3:]] = [o for o in c.objects if o.type == "ARMATURE"][0]
    return out
