"""Groom Lake, Nevada, 1955 (the U-2 test base later called Area 51) at sunset.
    blender -b --factory-startup --python desert.py -- [--stills]
Writes out/desert.blend. +Y = north, sun sets in the west (-X). Base origin (0,0); hangar doors face west onto the
apron; runway along Y at x = -260; the dry lake spreads north/east of the base; mountains ring the valley 7-15 km out.
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, noise

sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import zd_compat as zc
import world_kit as wk

HOME = os.path.expanduser("~/ufo-short")
OUT = HOME + "/blender/out"
PH = HOME + "/assets/ph"
BK = HOME + "/bk/blend"
wk.set_assets(PH)
random.seed(7)
STILLS = "--stills" in sys.argv

LAKE_C = Vector((-3900.0, 700.0))      # dry lake centre (west of the base, toward the sunset)
LAKE_R = (3000.0, 2600.0)              # semi-axes x, y
SUN_AZ = math.radians(180.0)           # compass-ish: direction the light comes FROM, measured from +X counter-clockwise
SUN_EL = math.radians(4.0)


# ------------------------------------------------------------------ helpers
def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c


def link(ob, c):
    for u in list(ob.users_collection):
        u.objects.unlink(ob)
    c.objects.link(ob)
    return ob


def mesh_ob(name, verts, faces, c, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def emit_mat(name, rgb, strength):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Emission Color"].default_value = (*rgb, 1)
    p.inputs["Emission Strength"].default_value = strength
    return m


def plain(name, rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m


def append_blend(path, c, scale=1.0, loc=(0, 0, 0), rot_z=0.0, name=None):
    """Append every object of a BlenderKit blend under a new empty; returns the empty."""
    with bpy.data.libraries.load(path, link=False) as (s, d):
        d.objects = s.objects
    root = bpy.data.objects.new(name or os.path.basename(path)[:20], None)
    c.objects.link(root)
    obs = [o for o in d.objects if o]
    for o in obs:
        c.objects.link(o)
    for o in obs:
        if o.parent is None:
            o.parent = root
    root.scale = (scale, scale, scale)
    root.location = loc
    root.rotation_euler.z = rot_z
    return root


def gltf(path, c):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        link(o, c)
    return new


def img(path, nonc=False):
    im = bpy.data.images.load(path, check_existing=True)
    if nonc:
        im.colorspace_settings.name = "Non-Color"
    return im


# ------------------------------------------------------------------ materials
def ground_material():
    """One terrain material: salt-crust lakebed / desert floor / rocky mountains, picked by the 'lake' attribute,
    slope and height. Textures projected from world XY at two scales to break tiling."""
    m = bpy.data.materials.new("Desert Ground")
    m.use_nodes = True
    nt = m.node_tree
    N = nt.nodes
    L = nt.links
    p = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    nsep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nsep.inputs[0])

    warp = N.new("ShaderNodeTexNoise"); warp.inputs["Scale"].default_value = 0.004; warp.inputs["Detail"].default_value = 3
    L.new(geo.outputs["Position"], warp.inputs["Vector"])
    wv = N.new("ShaderNodeVectorMath"); wv.operation = "MULTIPLY_ADD"
    wv.inputs[1].default_value = (37.0, 37.0, 0.0); L.new(warp.outputs["Color"], wv.inputs[0]); L.new(geo.outputs["Position"], wv.inputs[2])

    def uv(scale):
        mp = N.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0 / scale, 1.0 / scale, 1.0 / scale)
        mp.inputs["Rotation"].default_value = (0, 0, scale * 0.37)
        L.new(wv.outputs[0], mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def tex(name, kind, scale):
        t = N.new("ShaderNodeTexImage")
        t.image = img("%s/tex/%s_%s.jpg" % (PH, name, kind), kind != "diff")
        L.new(uv(scale), t.inputs["Vector"])
        return t.outputs["Color"]

    def mix(fac, a, b, blend="MIX"):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = blend
        if isinstance(fac, float):
            x.inputs[0].default_value = fac
        else:
            L.new(fac, x.inputs[0])
        L.new(a, x.inputs[6]) if not isinstance(a, tuple) else None
        if isinstance(a, tuple):
            x.inputs[6].default_value = a
        if isinstance(b, tuple):
            x.inputs[7].default_value = b
        else:
            L.new(b, x.inputs[7])
        return x.outputs[2]

    # lakebed: cracked mud brightened to a pale salt crust, with large slow blotches
    lake_a = tex("mud_cracked_dry_03", "diff", 6.0)
    lake_b = tex("mud_cracked_dry_03", "diff", 37.0)
    lake = mix(0.5, lake_a, lake_b)
    hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.45; hsv.inputs["Value"].default_value = 1.75
    L.new(lake, hsv.inputs["Color"])
    blot = N.new("ShaderNodeTexNoise"); blot.inputs["Scale"].default_value = 0.0012; blot.inputs["Detail"].default_value = 4
    L.new(geo.outputs["Position"], blot.inputs["Vector"])
    lake = mix(blot.outputs["Fac"], (0.80, 0.76, 0.70, 1), hsv.outputs["Color"], "MULTIPLY")
    # desert floor
    des = mix(0.45, tex("dry_ground_01", "diff", 4.0), tex("aerial_ground_rock", "diff", 60.0), "MIX")
    des = mix(1.0, des, (0.96, 0.86, 0.74, 1), "MULTIPLY")
    patch = N.new("ShaderNodeTexNoise"); patch.inputs["Scale"].default_value = 0.0035; patch.inputs["Detail"].default_value = 5
    L.new(geo.outputs["Position"], patch.inputs["Vector"])
    pr = N.new("ShaderNodeValToRGB")
    pr.color_ramp.elements[0].color = (0.62, 0.50, 0.42, 1); pr.color_ramp.elements[1].color = (1.18, 1.05, 0.92, 1)
    pr.color_ramp.elements[0].position = 0.35; pr.color_ramp.elements[1].position = 0.65
    L.new(patch.outputs["Fac"], pr.inputs["Fac"])
    des = mix(1.0, des, pr.outputs["Color"], "MULTIPLY")
    sand = tex("red_sand", "diff", 7.0)
    sm = N.new("ShaderNodeTexNoise"); sm.inputs["Scale"].default_value = 0.006; L.new(geo.outputs["Position"], sm.inputs["Vector"])
    smr = N.new("ShaderNodeMapRange"); smr.inputs["From Min"].default_value = 0.52; smr.inputs["From Max"].default_value = 0.62
    L.new(sm.outputs["Fac"], smr.inputs["Value"])
    des = mix(smr.outputs["Result"], des, sand)
    rock = mix(0.5, tex("rocks_ground_05", "diff", 9.0), tex("aerial_ground_rock", "diff", 140.0), "MIX")
    rock = mix(1.0, rock, (0.78, 0.62, 0.50, 1), "MULTIPLY")
    # masks
    attr = N.new("ShaderNodeAttribute"); attr.attribute_name = "lake"
    slope = N.new("ShaderNodeMapRange"); slope.inputs["From Min"].default_value = 0.93; slope.inputs["From Max"].default_value = 0.80
    L.new(nsep.outputs[2], slope.inputs["Value"])
    hgt = N.new("ShaderNodeMapRange"); hgt.inputs["From Min"].default_value = 60.0; hgt.inputs["From Max"].default_value = 260.0
    L.new(sep.outputs[2], hgt.inputs["Value"])
    rmask = N.new("ShaderNodeMath"); rmask.operation = "MAXIMUM"; rmask.use_clamp = True
    L.new(slope.outputs[0], rmask.inputs[0]); L.new(hgt.outputs[0], rmask.inputs[1])
    col = mix(rmask.outputs[0], des, rock)
    col = mix(attr.outputs["Fac"], col, lake)
    L.new(col, p.inputs["Base Color"])
    rr = tex("dry_ground_01", "rough", 4.0)
    rm = N.new("ShaderNodeMath"); rm.operation = "MULTIPLY_ADD"; rm.inputs[1].default_value = 0.3; rm.inputs[2].default_value = 0.65
    L.new(rr, rm.inputs[0])
    rl = N.new("ShaderNodeMix"); rl.data_type = "FLOAT"; L.new(attr.outputs["Fac"], rl.inputs[0])
    L.new(rm.outputs[0], rl.inputs[2]); rl.inputs[3].default_value = 0.24
    L.new(rl.outputs[0], p.inputs["Roughness"])
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.35; b.inputs["Distance"].default_value = 0.05
    L.new(lake_a, b.inputs["Height"]); L.new(b.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Specular IOR Level"].default_value = 0.25
    return m


def world_proj(name, tex, size, tint=(1, 1, 1), rough_add=0.0, bump=0.4):
    m = wk.photo(name, tex, size, rough_add=rough_add, bump=bump)
    if tint != (1, 1, 1):
        p = m.node_tree.nodes["Principled BSDF"]
        src = p.inputs["Base Color"].links[0].from_socket
        mx = m.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        m.node_tree.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1)
        m.node_tree.links.new(mx.outputs[2], p.inputs["Base Color"])
    return m


def metal_sheet(name, rgb):
    """Galvanised corrugated sheet: grey metal, texture only drives grime + bump (the Poly Haven sheet is red paint)."""
    m = wk.photo(name, "box_profile_metal_sheet", 3.0, bump=0.8)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0; hs.inputs["Value"].default_value = 2.2
    nt.links.new(src, hs.inputs["Color"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    nt.links.new(hs.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (*rgb, 1)
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    p.inputs["Metallic"].default_value = 0.55
    return m


# ------------------------------------------------------------------ terrain
def fbm(x, y, oct=6, lac=2.0, gain=0.5):
    a, f, s = 1.0, 1.0, 0.0
    for _ in range(oct):
        s += a * noise.noise(Vector((x * f, y * f, 0.37 * f)))
        a *= gain
        f *= lac
    return s


def ridged(x, y, oct=6):
    a, f, s = 1.0, 1.0, 0.0
    for _ in range(oct):
        n = 1.0 - abs(noise.noise(Vector((x * f, y * f, 1.7))))
        s += a * n * n
        a *= 0.5
        f *= 2.05
    return s


def lake_d(x, y):
    """>0 outside the lake ellipse (approx metres beyond the shore), <0 inside."""
    dx = (x - LAKE_C.x) / LAKE_R[0]
    dy = (y - LAKE_C.y) / LAKE_R[1]
    wob = 0.07 * noise.noise(Vector((x * 0.0007, y * 0.0007, 3.0)))
    return (math.sqrt(dx * dx + dy * dy) - 1.0 - wob) * min(LAKE_R)


def height(x, y):
    d = lake_d(x, y)
    if d < 0:
        return 0.0
    fan = 0.012 * d + 6.0 * fbm(x * 0.0009, y * 0.0009, 4)
    vx = (x + 1600.0) / 7600.0
    vy = (y - 300.0) / 7000.0
    v = math.sqrt(vx * vx + vy * vy) + 0.12 * fbm(x * 0.00015, y * 0.00015, 3)
    base = max(0.0, min(1.0, (v - 0.78) / 0.32))
    base = base * base * (3 - 2 * base)
    mtn = base * (620.0 * ridged(x * 0.00045, y * 0.00045, 7) + 420.0 * (0.6 + fbm(x * 0.00011, y * 0.00011, 3)))
    west = max(0.0, min(1.0, (-x - 5000.0) / 3000.0))          # low hills toward the sunset so the sun reaches the base
    mtn *= 1.0 - 0.72 * west
    h = max(0.0, fan) + max(0.0, mtn)
    # pad under the base: keep it 0.4 m below the fine ground
    r = max(abs(x - 0.0), abs(y - 0.0))
    if r < 1150:
        k = max(0.0, min(1.0, (r - 950.0) / 200.0))
        h = h * k - 0.4 * (1 - k)
    return h


def terrain(c):
    S, n = 30000.0, 360
    xs = np.linspace(-S / 2, S / 2, n + 1) - 1500.0
    ys = np.linspace(-S / 2, S / 2, n + 1) + 300.0
    verts, lake = [], []
    for y in ys:
        for x in xs:
            verts.append((x, y, height(x, y)))
            lake.append(1.0 if lake_d(x, y) < 25.0 else 0.0)
    faces = []
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    ob = mesh_ob("Valley Terrain", verts, faces, c, ground_material())
    at = ob.data.attributes.new("lake", "FLOAT", "POINT")
    at.data.foreach_set("value", lake)
    for pl in ob.data.polygons:
        pl.use_smooth = True
    ob.visible_shadow = True
    return ob


def base_ground(c, mat):
    """Fine ground 2.2 km square under the base, 7 m cells with a little relief, skirt dropped at the edge."""
    S, n = 2200.0, 300
    verts = []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -S / 2 + S * i / n
            y = -S / 2 + S * j / n
            edge = max(abs(x), abs(y))
            z = 0.25 * fbm(x * 0.01, y * 0.01, 3) + 0.15
            if edge > S / 2 - 1:
                z = -1.2
            verts.append((x, y, z))
    faces = []
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    ob = mesh_ob("Base Ground", verts, faces, c, mat)
    lake = []
    for v in verts:
        lake.append(1.0 if lake_d(v[0], v[1]) < 25.0 else 0.0)
    at = ob.data.attributes.new("lake", "FLOAT", "POINT")
    at.data.foreach_set("value", lake)
    for pl in ob.data.polygons:
        pl.use_smooth = True
    return ob


def ground_z(x, y):
    if max(abs(x), abs(y)) < 1090:
        return 0.25 * fbm(x * 0.01, y * 0.01, 3) + 0.15
    return height(x, y)


# ------------------------------------------------------------------ base buildings
def box(name, size, loc, mat, c, bevel=0.0):
    ob = wk.box(name, size, loc, mat, c)
    if bevel:
        b = ob.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3
    return ob


def hangar(c, name, loc, w=42.0, d=34.0, h=11.0, roof=5.0):
    """Gable-roof steel hangar, corrugated walls, two sliding door leaves on the west face (local -X)."""
    wall = bpy.data.materials.get("Hangar Metal") or metal_sheet("Hangar Metal", (0.62, 0.63, 0.62))
    roofm = bpy.data.materials.get("Hangar Roof") or metal_sheet("Hangar Roof", (0.42, 0.42, 0.43))
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    root.location = loc
    # walls as a shell: back + sides, west face open with header above the doors
    t = 0.4
    parts = [((t, w, h), (d / 2 - t / 2, 0, 0)),
             ((d, t, h), (0, w / 2 - t / 2, 0)), ((d, t, h), (0, -w / 2 + t / 2, 0)),
             ((t, w, 2.2), (-d / 2 + t / 2, 0, h - 2.2))]
    for i, (sz, p) in enumerate(parts):
        o = box("%s Wall %d" % (name, i), sz, p, wall, c)
        o.parent = root
    # gable roof
    bm = bmesh.new()
    vs = [(-d / 2 - 0.6, -w / 2 - 0.6, h), (d / 2 + 0.6, -w / 2 - 0.6, h), (d / 2 + 0.6, 0, h + roof), (-d / 2 - 0.6, 0, h + roof),
          (-d / 2 - 0.6, w / 2 + 0.6, h), (d / 2 + 0.6, w / 2 + 0.6, h)]
    V = [bm.verts.new(v) for v in vs]
    bm.faces.new((V[0], V[1], V[2], V[3])); bm.faces.new((V[3], V[2], V[5], V[4]))
    # gable ends
    bm.faces.new((V[0], V[3], V[4])); bm.faces.new((V[1], V[5], V[2]))
    me = bpy.data.meshes.new(name + " Roof"); bm.to_mesh(me); bm.free()
    ro = bpy.data.objects.new(name + " Roof", me); c.objects.link(ro); ro.parent = root
    me.materials.append(roofm)
    so = ro.modifiers.new("solid", "SOLIDIFY"); so.thickness = 0.3
    # floor slab + doors
    slab = box(name + " Slab", (d, w, 0.3), (0, 0, -0.15), bpy.data.materials.get("Apron Concrete"), c); slab.parent = root
    doors = []
    for s in (-1, 1):
        dr = box("%s Door %s" % (name, "L" if s < 0 else "R"), (0.35, w / 2, h - 2.2), (0, 0, 0), wall, c)
        dr.parent = root
        dr.location = (-d / 2 - 0.25, s * w / 4, 0)
        doors.append(dr)
    # interior light (warm, keyable) + strip lights under the roof
    li = bpy.data.lights.new(name + " Inside", "AREA"); li.shape = "RECTANGLE"; li.size = d * 0.8; li.size_y = w * 0.8
    li.energy = 60000.0; li.color = (1.0, 0.82, 0.6); li.use_shadow = False
    lo = bpy.data.objects.new(name + " Inside", li); c.objects.link(lo); lo.parent = root; lo.location = (0, 0, h - 0.6)
    strip = emit_mat("Hangar Strip", (1.0, 0.9, 0.75), 12.0)
    for k in range(5):
        o = box("%s Strip %d" % (name, k), (d * 0.7, 0.25, 0.12), (0, -w / 2 + w * (k + 0.5) / 5, h - 0.4), strip, c)
        o.parent = root
    # big painted number on the roof slope facing south? keep it clean: none (secret base)
    return root, doors


def water_tower(c, loc, h=18.0):
    steel = plain("Tower Steel", (0.62, 0.63, 0.65), 0.45, 0.6)
    tank = plain("Tower Tank", (0.78, 0.78, 0.76), 0.35, 0.5)
    root = bpy.data.objects.new("Water Tower", None); c.objects.link(root); root.location = loc
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=3.4, depth=5.0, location=(0, 0, h + 2.5))
    t = bpy.context.active_object; link(t, c); t.parent = root; t.data.materials.append(tank); t.name = "Tower Tank"
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=3.6, radius2=0.2, depth=1.6, location=(0, 0, h + 5.8))
    t2 = bpy.context.active_object; link(t2, c); t2.parent = root; t2.data.materials.append(tank)
    for a in range(4):
        ang = math.pi / 4 + a * math.pi / 2
        x, y = 3.0 * math.cos(ang), 3.0 * math.sin(ang)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.18, depth=h + 0.6, location=(x * 1.12, y * 1.12, h / 2))
        lg = bpy.context.active_object; link(lg, c); lg.parent = root; lg.data.materials.append(steel)
        lg.rotation_euler = (-math.atan2(y * 0.12, h) if False else 0, 0, 0)
    # horizontal braces between neighbouring legs (legs sit at 45/135/225/315 deg, radius 3.36)
    R = 3.36
    for z in (h * 0.33, h * 0.66):
        for a in range(4):
            a0 = math.pi / 4 + a * math.pi / 2
            p0 = Vector((R * math.cos(a0), R * math.sin(a0), z))
            p1 = Vector((R * math.cos(a0 + math.pi / 2), R * math.sin(a0 + math.pi / 2), z))
            mid = (p0 + p1) / 2
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=(p1 - p0).length, location=mid)
            br = bpy.context.active_object; link(br, c); br.parent = root; br.data.materials.append(steel)
            br.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    return root


def trailer(c, name, loc, rot, lit=True):
    body = plain("Trailer Skin", (0.80, 0.80, 0.78), 0.3, 0.7)
    root = bpy.data.objects.new(name, None); c.objects.link(root); root.location = loc; root.rotation_euler.z = rot
    b = box(name + " Body", (11.0, 2.5, 2.6), (0, 0, 0.55), body, c, bevel=0.35); b.parent = root
    stripe = plain("Trailer Stripe", (0.55, 0.13, 0.10), 0.5)
    s = box(name + " Stripe", (11.05, 2.55, 0.25), (0, 0, 1.25), stripe, c); s.parent = root
    win = emit_mat("Window Warm", (1.0, 0.72, 0.38), 6.0) if lit else plain("Window Dark", (0.05, 0.06, 0.08), 0.1)
    for k in range(4):
        w = box("%s Win %d" % (name, k), (1.2, 2.56, 0.8), (-3.6 + k * 2.4, 0, 1.75), win, c); w.parent = root
    return root


def tower(c, loc):
    con = bpy.data.materials.get("Apron Concrete")
    root = bpy.data.objects.new("Control Tower", None); c.objects.link(root); root.location = loc
    b = box("Tower Base", (5, 5, 9), (0, 0, 0), plain("Tower Paint", (0.82, 0.80, 0.74), 0.7), c); b.parent = root
    cab = box("Tower Cab", (6, 6, 3), (0, 0, 9), emit_mat("Cab Glow", (0.65, 0.85, 1.0), 2.5), c); cab.parent = root
    rf = box("Tower Roof", (6.8, 6.8, 0.4), (0, 0, 12), plain("Roof Dark", (0.12, 0.12, 0.13), 0.6), c); rf.parent = root
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.05, depth=5, location=(0, 0, 14.5))
    a = bpy.context.active_object; link(a, c); a.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(0, 0, 17.1))
    bl = bpy.context.active_object; link(bl, c); bl.parent = root; bl.data.materials.append(emit_mat("Beacon Red", (1.0, 0.08, 0.04), 40.0))
    bl.name = "Tower Beacon"
    return root


def pole_light(c, loc, h=12.0):
    root = bpy.data.objects.new("Flood Pole", None); c.objects.link(root); root.location = loc
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.14, depth=h, location=(0, 0, h / 2))
    p = bpy.context.active_object; link(p, c); p.parent = root; p.data.materials.append(plain("Pole Wood", (0.25, 0.18, 0.12), 0.8))
    hd = box("Flood Head", (0.6, 1.2, 0.5), (0.0, 0, h - 0.2), emit_mat("Flood Glow", (1.0, 0.86, 0.62), 25.0), c); hd.parent = root
    return root


def runway(c):
    asp = world_proj("Runway Asphalt", "asphalt_02", 6.0, (0.85, 0.82, 0.8))
    paint = plain("Runway Paint", (0.85, 0.83, 0.78), 0.6)
    rw = box("Runway", (46.0, 1700.0, 0.12), (-260.0, 0.0, 0.18), asp, c)
    for k in range(0, 1700, 60):
        y = -850 + 30 + k
        box("CL %d" % k, (0.9, 30.0, 0.02), (-260.0, y, 0.30), paint, c)
    for s in (-1, 1):
        for k in range(8):
            box("Thr %d %d" % (s, k), (1.8, 30.0, 0.02), (-260 - 18 + k * 5.0, s * (850 - 25), 0.30), paint, c)
    edge = emit_mat("Runway Edge", (1.0, 0.86, 0.55), 30.0)
    bm = bmesh.new()
    for s in (-1, 1):
        for k in range(0, 1700, 50):
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.22, matrix=__import__("mathutils").Matrix.Translation((-260 + s * 24.5, -850 + k, 0.5)))
    me = bpy.data.meshes.new("Runway Lights"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("Runway Lights", me); c.objects.link(o); me.materials.append(edge)
    # taxiway apron -> runway
    box("Taxiway", (180.0, 26.0, 0.1), (-150.0, 0.0, 0.17), asp, c)
    return rw


def utility_line(c, p0, p1, n=14, h=9.0):
    wood = plain("Pole Wood", (0.25, 0.18, 0.12), 0.8)
    pts = []
    for i in range(n):
        t = i / (n - 1)
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = ground_z(x, y)
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.13, depth=h, location=(x, y, z + h / 2))
        p = bpy.context.active_object; link(p, c); p.data.materials.append(wood)
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + math.pi / 2
        cb = box("Crossbar", (2.4, 0.15, 0.15), (x, y, z + h - 0.6), wood, c); cb.rotation_euler.z = ang
        pts.append((x, y, z + h - 0.45, ang))
    cu = bpy.data.curves.new("Wires", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.012
    for off in (-1.0, 0.0, 1.0):
        for i in range(n - 1):
            a, b = pts[i], pts[i + 1]
            sp = cu.splines.new("POLY"); sp.points.add(8)
            for k in range(9):
                t = k / 8
                x = a[0] + (b[0] - a[0]) * t + off * math.cos(a[3])
                y = a[1] + (b[1] - a[1]) * t + off * math.sin(a[3])
                z = a[2] + (b[2] - a[2]) * t - 0.9 * math.sin(math.pi * t)
                sp.points[k].co = (x, y, z, 1)
    w = bpy.data.objects.new("Power Wires", cu); c.objects.link(w)
    cu.materials.append(plain("Wire", (0.03, 0.03, 0.03), 0.5))


# ------------------------------------------------------------------ joshua trees
def joshua_tree(c, name, seed):
    """Procedural Joshua tree: forking trunk tubes (curve bevel) + spiky leaf balls at the tips."""
    rnd = random.Random(seed)
    cu = bpy.data.curves.new(name + " Trunk", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0
    cu.bevel_resolution = 3; cu.use_fill_caps = True
    tips = []

    def branch(p, d, r, depth):
        L = rnd.uniform(0.9, 1.6) * (1.6 if depth == 0 else 1.0)
        sp = cu.splines.new("POLY"); sp.points.add(3)
        cur = Vector(p)
        dd = Vector(d).normalized()
        for k in range(4):
            sp.points[k].co = (*cur, 1); sp.points[k].radius = r * (1 - 0.18 * k)
            dd = (dd + Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), 0.18))).normalized()
            cur = cur + dd * L / 3
        if depth < 3 and (depth == 0 or rnd.random() < 0.85):
            nb = 2 if depth < 2 else rnd.choice((1, 2))
            for b in range(nb):
                ang = rnd.uniform(0, 2 * math.pi)
                nd = (dd * 0.5 + Vector((math.cos(ang), math.sin(ang), 0.55)) * 0.8).normalized()
                branch(cur, nd, r * 0.72, depth + 1)
        else:
            tips.append((cur.copy(), dd.copy()))

    branch((0, 0, 0), (0, 0, 1), 0.22, 0)
    t = bpy.data.objects.new(name, cu); c.objects.link(t)
    cu.materials.append(bpy.data.materials.get("Joshua Bark") or bark_mat())
    # leaf clusters: icosphere-based spiky balls (cone leaves) merged into one mesh
    bm = bmesh.new()
    from mathutils import Matrix
    for (pos, dd) in tips:
        for k in range(70):
            v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized()
            q = v.to_track_quat("Z", "Y")
            m = Matrix.Translation(pos + v * 0.05) @ q.to_matrix().to_4x4()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=3, radius1=0.04, radius2=0.0, depth=0.42, matrix=m @ Matrix.Translation((0, 0, 0.21)))
    me = bpy.data.meshes.new(name + " Leaves"); bm.to_mesh(me); bm.free()
    lv = bpy.data.objects.new(name + " Leaves", me); c.objects.link(lv); lv.parent = t
    me.materials.append(bpy.data.materials.get("Joshua Leaf") or plain("Joshua Leaf", (0.24, 0.30, 0.13), 0.55))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tm = bpy.data.meshes.new_from_object(t.evaluated_get(dg), depsgraph=dg)
    bm2 = bmesh.new(); bm2.from_mesh(tm)
    off = len(tm.materials)
    lm = lv.data.copy()
    for pl in lm.polygons:
        pl.material_index = off
    bm2.from_mesh(lm)
    allm = bpy.data.meshes.new(name + " Mesh"); bm2.to_mesh(allm); bm2.free()
    for m in tm.materials:
        allm.materials.append(m)
    allm.materials.append(lv.data.materials[0])
    ob = bpy.data.objects.new(name + " M", allm); c.objects.link(ob)
    bpy.data.objects.remove(lv); bpy.data.objects.remove(t)
    return ob


def bark_mat():
    m = bpy.data.materials.new("Joshua Bark"); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 40; n.inputs["Detail"].default_value = 8
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (0.10, 0.08, 0.06, 1); r.color_ramp.elements[1].color = (0.38, 0.32, 0.24, 1)
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.8
    nt.links.new(n.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.9
    return m


# ------------------------------------------------------------------ scatter
def scatter(c, protos, n, region, avoid, seed, scale=(0.7, 1.4), name="Scrub"):
    """Linked duplicates of prototype collections' top objects, dropped on ground_z. region: (x0, x1, y0, y1)."""
    rnd = random.Random(seed)
    out = []
    tries = 0
    while len(out) < n and tries < n * 20:
        tries += 1
        x = rnd.uniform(region[0], region[1]); y = rnd.uniform(region[2], region[3])
        if any(a[0] <= x <= a[1] and a[2] <= y <= a[3] for a in avoid):
            continue
        if lake_d(x, y) < 40:
            continue
        src = rnd.choice(protos)
        o = src.copy()
        if o.data and o.type == "MESH":
            pass
        c.objects.link(o)
        o.location = (x, y, ground_z(x, y) - 0.05)
        o.rotation_euler = (0, 0, rnd.uniform(0, 6.283))
        s = rnd.uniform(*scale); o.scale = (s, s, s * rnd.uniform(0.85, 1.15))
        out.append(o)
    return out


def proto_from_gltf(path, c_hidden, tint=None, decimate=None):
    obs = gltf(path, c_hidden)
    meshes = [o for o in obs if o.type == "MESH"]
    for o in obs:
        o.parent = None
    bpy.context.view_layer.update()
    res = []
    for o in meshes:
        o.matrix_world = o.matrix_world
        o.location = (0, 0, 0)
        if decimate:
            d = o.modifiers.new("dec", "DECIMATE"); d.ratio = decimate
            dg = bpy.context.evaluated_depsgraph_get()
            me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            o.modifiers.clear(); o.data = me2
        if tint:
            for m in o.data.materials:
                p = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
                if p and p.inputs["Base Color"].is_linked:
                    src = p.inputs["Base Color"].links[0].from_socket
                    hs = m.node_tree.nodes.new("ShaderNodeHueSaturation")
                    hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = tint
                    m.node_tree.links.new(src, hs.inputs["Color"]); m.node_tree.links.new(hs.outputs["Color"], p.inputs["Base Color"])
        res.append(o)
    for o in obs:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    return res


# ------------------------------------------------------------------ jeep + dust
def jeep(c):
    p = os.path.expanduser("~/Downloads/Meshy_AI_Olive_Open_Top_Jeep_1110150117_texture.glb")
    obs = gltf(p, c)
    root = bpy.data.objects.new("Jeep", None); c.objects.link(root)
    for o in obs:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    # Meshy model is 2.0 m long along X; a Willys-style jeep is ~3.4 m
    root.scale = (1.7, 1.7, 1.7)
    # dust plume: stretched volume box behind, parented
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    du = bpy.context.active_object; link(du, c); du.name = "Jeep Dust"
    du.parent = root; du.location = (-6.5, 0, 1.2); du.scale = (6.0, 1.6, 1.1)
    m = bpy.data.materials.new("Dust Volume"); m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.78, 0.62, 0.48, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    grad = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], grad.inputs[0])
    # fade toward the far end (x -0.5) and the box edges
    fx = nt.nodes.new("ShaderNodeMapRange"); fx.inputs["From Min"].default_value = -0.5; fx.inputs["From Max"].default_value = 0.45
    nt.links.new(grad.outputs[0], fx.inputs["Value"])
    ry = nt.nodes.new("ShaderNodeMath"); ry.operation = "ABSOLUTE"; nt.links.new(grad.outputs[1], ry.inputs[0])
    fy = nt.nodes.new("ShaderNodeMapRange"); fy.inputs["From Min"].default_value = 0.5; fy.inputs["From Max"].default_value = 0.1
    nt.links.new(ry.outputs[0], fy.inputs["Value"])
    rz = nt.nodes.new("ShaderNodeMath"); rz.operation = "ABSOLUTE"; nt.links.new(grad.outputs[2], rz.inputs[0])
    fz = nt.nodes.new("ShaderNodeMapRange"); fz.inputs["From Min"].default_value = 0.5; fz.inputs["From Max"].default_value = 0.0
    nt.links.new(rz.outputs[0], fz.inputs["Value"])
    a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; nt.links.new(fx.outputs[0], a1.inputs[0]); nt.links.new(fy.outputs[0], a1.inputs[1])
    a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; nt.links.new(a1.outputs[0], a2.inputs[0]); nt.links.new(fz.outputs[0], a2.inputs[1])
    ns = nt.nodes.new("ShaderNodeMapRange"); ns.inputs["From Min"].default_value = 0.42; ns.inputs["From Max"].default_value = 0.7
    nt.links.new(nz.outputs["Fac"], ns.inputs["Value"])
    a3 = nt.nodes.new("ShaderNodeMath"); a3.operation = "MULTIPLY"; nt.links.new(a2.outputs[0], a3.inputs[0]); nt.links.new(ns.outputs[0], a3.inputs[1])
    a4 = nt.nodes.new("ShaderNodeMath"); a4.operation = "MULTIPLY"; a4.inputs[1].default_value = 0.9
    nt.links.new(a3.outputs[0], a4.inputs[0]); nt.links.new(a4.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    du.data.materials.append(m)
    du.visible_shadow = False
    return root


# ------------------------------------------------------------------ world, sun, look
def sky_and_sun(sc):
    """Physically based sunset sky (sun toward -X, 4 deg) + matching lamp + a sheet of sunset-lit cirrus."""
    w = bpy.data.worlds.new("Desert Sunset Sky"); w.use_nodes = True; sc.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.name = "Sky"
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True; sky.sun_size = math.radians(1.6); sky.sun_intensity = 0.5
    sky.sun_elevation = SUN_EL; sky.sun_rotation = math.radians(270.0)
    sky.altitude = 1400.0; sky.air_density = 1.2; sky.aerosol_density = 2.2; sky.ozone_density = 1.5
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.30
    sun = bpy.data.lights.new("Sunset Sun", "SUN")
    sun.energy = 6.0; sun.color = (1.0, 0.64, 0.38); sun.angle = math.radians(0.8)
    so = bpy.data.objects.new("Sunset Sun", sun); sc.collection.objects.link(so)
    d = Vector((math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL)))
    so.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sun.use_shadow = True
    cirrus(sc)
    return so


def cirrus(sc):
    """High streaky cloud sheet: golden toward the sun (-X), pink overhead, lilac away from it."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=4, y_segments=4, size=30000.0)
    me = bpy.data.meshes.new("Cirrus"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Cirrus", me); sc.collection.objects.link(ob)
    ob.location = (-6000.0, 0.0, 6500.0)
    m = bpy.data.materials.new("Cirrus Glow"); m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    nt = m.node_tree; N = nt.nodes; L = nt.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    geo = N.new("ShaderNodeNewGeometry")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.00012, 0.00045, 1.0)
    L.new(geo.outputs["Position"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 9
    nz.inputs["Distortion"].default_value = 0.6
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    a = N.new("ShaderNodeMapRange"); a.inputs["From Min"].default_value = 0.50; a.inputs["From Max"].default_value = 0.72
    a.inputs["To Max"].default_value = 0.85
    L.new(nz.outputs["Fac"], a.inputs["Value"])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    gx = N.new("ShaderNodeMapRange"); gx.inputs["From Min"].default_value = -16000.0; gx.inputs["From Max"].default_value = 9000.0
    L.new(sep.outputs[0], gx.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (1.0, 0.62, 0.22, 1)
    e[1].position = 1.0; e[1].color = (0.42, 0.34, 0.55, 1)
    mid = e.new(0.45); mid.color = (1.0, 0.42, 0.40, 1)
    L.new(gx.outputs["Result"], ramp.inputs["Fac"])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 2.2
    L.new(ramp.outputs["Color"], em.inputs["Color"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader")
    L.new(a.outputs["Result"], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    me.materials.append(m)
    ob.visible_shadow = False
    return ob


def look(sc):
    zc.set_engine(sc, "EEVEE")
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    e = sc.eevee
    e.use_raytracing = True
    e.ray_tracing_method = "SCREEN"
    e.shadow_pool_size = "1024"
    e.volumetric_tile_size = "8"
    e.volumetric_end = 600.0
    e.use_volumetric_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = 1440, 2560
    sc.render.fps = 30
    e.taa_render_samples = 24


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    sc.name = "Desert"
    look(sc)
    C = coll("DESERT")
    CT = coll("Terrain", C); CB = coll("Base", C); CP = coll("Props", C); CS = coll("Scrub", C); CH = coll("Protos", C)
    bpy.data.materials.get("Apron Concrete") or world_proj("Apron Concrete", "brushed_concrete", 4.0, (0.92, 0.9, 0.86))
    gm = ground_material()
    terr = terrain(CT)
    terr.data.materials.clear(); terr.data.materials.append(gm)
    bg = base_ground(CT, gm)
    # apron
    box("Apron", (140.0, 230.0, 0.12), (-95.0, 0.0, 0.17), bpy.data.materials["Apron Concrete"], CB)
    runway(CB)
    # hangars: doors face west (-X); three in a row along Y
    H = []
    for i, y in enumerate((-70.0, 0.0, 70.0)):
        r, doors = hangar(CB, "Hangar %d" % (i + 1), (0.0, y, 0.2))
        H.append((r, doors))
    # quonset huts (BlenderKit arched hangar, half scale) as barracks behind the hangars
    for i, (x, y) in enumerate(((70, -120), (70, -60), (70, 0), (70, 60))):
        q = append_blend(BK + "/16ce132d_Arched_hangar.blend", CB, 0.55, (x, y, 0.2), math.pi / 2, "Quonset %d" % i)
    for o in CB.all_objects:
        if o.type == "LIGHT" and o.name.startswith("Quonset") is False and "Inside" not in o.name:
            o.hide_render = True
    water_tower(CB, (40.0, 140.0, ground_z(40, 140)))
    tower(CB, (-60.0, 150.0, 0.2))
    for i in range(7):
        trailer(CB, "Trailer %d" % i, (110.0 + (i % 2) * 6, -140.0 + i * 22.0, ground_z(110, -140 + i * 22) + 0.1), math.radians(90 + random.uniform(-4, 4)), lit=(i % 3 != 1))
    for k, (x, y) in enumerate(((-40, -125), (-40, 125), (-170, -110), (-170, 110), (30, -150), (-120, 40))):
        pole_light(CB, (x, y, 0.2))
    for k, (x, y, r) in enumerate(((-30, -112, 0.3), (-28, 108, 1.2), (60, 150, 2.0), (95, -165, 0.4))):
        append_blend(BK + "/d0f1fb5d_WW2_American_Military_Fuel_Dru.blend", CP, 1.0, (x, y, 0.2), r, "Drums %d" % k)
    ws = append_blend(BK + "/ad1269b0_Windsock_mast.blend", CP, 1.0, (-300.0, 120.0, 0.15), math.radians(200), "Windsock")
    utility_line(CB, (130.0, -1080.0), (120.0, -170.0))
    jp = jeep(CP)
    jp.location = (-150.0, -300.0, ground_z(-150, -300) + 0.05)
    # scrub + rocks
    protos = []
    for nm, tint, dec in (("wild_rooibos_bush", (0.52, 0.55, 0.85), 0.25), ("othonna_cerarioides", (0.5, 0.6, 1.1), 0.25),
                          ("searsia_lucida", (0.47, 0.45, 0.75), 0.15), ("namaqualand_boulder_02", None, 0.5),
                          ("namaqualand_rocks_01", None, None)):
        protos += proto_from_gltf("%s/models/%s/%s.gltf" % (PH, nm, nm), CH, tint, dec)
    CH.hide_render = True
    bpy.context.view_layer.layer_collection.children["DESERT"].children["Protos"].exclude = True
    avoid = [(-300, 130, -260, 260), (-290, -230, -880, 880), (-210, 40, -40, 40), (-60, 160, -200, 200)]
    scatter(CS, protos, 4500, (-1050, 1050, -1050, 1050), avoid, 11, (0.6, 1.5))
    scatter(CS, protos, 3000, (140, 1080, -760, 160), avoid, 12, (0.8, 1.8))
    # joshua trees
    jt = [joshua_tree(CH, "JT Proto %d" % k, 100 + k) for k in range(5)]
    rnd = random.Random(5)
    n = 0
    while n < 300:
        x = rnd.uniform(-1050, 1080) if n < 150 else rnd.uniform(150, 1080)
        y = rnd.uniform(-1050, 600) if n < 150 else rnd.uniform(-760, 160)
        if any(a[0] <= x <= a[1] and a[2] <= y <= a[3] for a in avoid) or lake_d(x, y) < 80:
            continue
        src = rnd.choice(jt)
        t = src.copy(); CS.objects.link(t)
        s = rnd.uniform(1.6, 2.6)
        t.scale = (s, s, s); t.location = (x, y, ground_z(x, y) - 0.1); t.rotation_euler.z = rnd.uniform(0, 6.28)
        n += 1
    sun = sky_and_sun(sc)
    wk.haze(sc, (0.95, 0.66, 0.50), start=500.0, depth=15000.0, strength=0.55)
    # placeholder camera for stills
    cam = bpy.data.objects.new("Check Cam", bpy.data.cameras.new("Check Cam")); sc.collection.objects.link(cam)
    cam.data.lens = 26; cam.data.clip_start = 0.5; cam.data.clip_end = 60000
    sc.camera = cam
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + "/desert.blend")
    print("DESERT SAVED", len(bpy.data.objects), "objects")
    if STILLS:
        stills(sc, cam)


def aim(cam, loc, at):
    cam.location = loc
    cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def stills(sc, cam):
    d = OUT + "/desert_check"
    os.makedirs(d, exist_ok=True)
    sc.render.resolution_percentage = 50
    views = {"drone": ((1500.0, -700.0, 330.0), (-2500.0, 400.0, 0.0), 24),
             "base": ((420.0, -380.0, 80.0), (-120.0, 30.0, 5.0), 28),
             "hangar": ((-75.0, -18.0, 2.0), (0.0, 0.0, 6.0), 24),
             "runway": ((-262.0, -700.0, 1.6), (-255.0, 400.0, 8.0), 35)}
    for k, (loc, at, lens) in views.items():
        aim(cam, loc, at); cam.data.lens = lens
        sc.render.filepath = "%s/%s.jpg" % (d, k)
        sc.render.image_settings.file_format = "JPEG"
        bpy.ops.render.render(write_still=True)
        print("STILL", k)


main()
