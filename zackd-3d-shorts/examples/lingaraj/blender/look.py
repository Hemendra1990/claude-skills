"""Version 2 look for the Lingaraj set: CC0 photographic surfaces, a real cloud sky, colour in the lane.

Why: version 1 scored flat (half of all 54 px tiles had almost no tone change), pale (saturation 0.25 against a
0.43-0.54 band) and low on surface detail. Everything here is MINE; the textures and the sky are CC0 from Poly Haven
(ph/manifest.json lists them).

Projection: textures are drawn from world position, so linked copies scaled 6-10 times on one axis do not stretch.
Upright faces use u = position along the face's own horizontal direction (from the world normal) and v = height;
level faces use x, y. One image sample each, switched by how level the face is.
"""
import math
import os
import random

import bpy
import bmesh

import zd_compat as zc

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "ph")
HDRI = os.path.join(PH, "hdri", "sunflowers_puresky_8k.hdr")   # dense cumulus all round the horizon (kloofendal had flat blue gaps)
_IMG = {}


def ph_img(tex, kind):
    p = os.path.join(PH, "tex", "%s_%s.jpg" % (tex, kind))
    if not os.path.isfile(p):
        raise zc.ZDError("missing texture %s (run ph/fetch.py)" % p)
    if p not in _IMG:
        im = bpy.data.images.load(p, check_existing=True)
        if kind != "diff":
            im.colorspace_settings.name = "Non-Color"
        _IMG[p] = im
    return _IMG[p]


def _m(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _xyz(nt, x, y):
    c = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(x, c.inputs[0])
    nt.links.new(y, c.inputs[1])
    return c.outputs[0]


def _mix(nt, fac, a, b, blend="MIX"):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    n.blend_type = blend
    ins = [k for k in n.inputs if k.enabled]
    for sock, v in zip(ins, (fac, a, b)):
        if isinstance(v, (int, float)):
            sock.default_value = v
        elif isinstance(v, tuple):
            sock.default_value = v
        else:
            nt.links.new(v, sock)
    return [o for o in n.outputs if o.enabled][0]


def photo(name, tex, size, tint="#FFFFFF", grad=None, bump=0.5, rough_add=0.0, sat=1.0, val=1.0, hue=0.5):
    """A world-projected photographic material. size: metres one image covers. tint: multiplied in (sRGB hex).
    grad: (z0, z1, low_hex, high_hex) multiplied in, for tall stone that darkens upward."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    P = nt.nodes.new("ShaderNodeSeparateXYZ")
    N = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], P.inputs[0])
    nt.links.new(geo.outputs["Normal"], N.inputs[0])
    px, py, pz = P.outputs[0], P.outputs[1], P.outputs[2]
    nx, ny, nz = N.outputs[0], N.outputs[1], N.outputs[2]
    L = _m(nt, "SQRT", _m(nt, "ADD", _m(nt, "MULTIPLY", nx, nx), _m(nt, "ADD", _m(nt, "MULTIPLY", ny, ny), 1e-6)))
    u = _m(nt, "DIVIDE", _m(nt, "SUBTRACT", _m(nt, "MULTIPLY", nx, py), _m(nt, "MULTIPLY", ny, px)), L)
    k = 1.0 / size
    side = _xyz(nt, _m(nt, "MULTIPLY", u, k), _m(nt, "MULTIPLY", pz, k))
    top = _xyz(nt, _m(nt, "MULTIPLY", px, k), _m(nt, "MULTIPLY", py, k))
    w = nt.nodes.new("ShaderNodeMapRange")
    w.clamp = True
    w.inputs["From Min"].default_value, w.inputs["From Max"].default_value = 0.55, 0.75
    nt.links.new(_m(nt, "ABSOLUTE", nz), w.inputs["Value"])
    wt = w.outputs["Result"]

    def sample(kind):
        img = ph_img(tex, kind)
        outs = []
        for vec in (side, top):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = img
            nt.links.new(vec, t.inputs["Vector"])
            outs.append(t.outputs["Color"])
        return _mix(nt, wt, outs[0], outs[1])

    raw = sample("diff")
    col = raw
    if (hue, sat, val) != (0.5, 1.0, 1.0):
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = hue, sat, val
        nt.links.new(col, hs.inputs["Color"])
        col = hs.outputs["Color"]
    if tint and tint.upper() != "#FFFFFF":
        col = _mix(nt, 1.0, col, tuple(zc.hex_rgba(tint)), "MULTIPLY")
    if grad:
        z0, z1, lo, hi = grad
        rng = nt.nodes.new("ShaderNodeMapRange")
        rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = z0, z1
        nt.links.new(pz, rng.inputs["Value"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = zc.hex_rgba(lo)
        ramp.color_ramp.elements[1].color = zc.hex_rgba(hi)
        nt.links.new(rng.outputs["Result"], ramp.inputs["Fac"])
        col = _mix(nt, 1.0, col, ramp.outputs["Color"], "MULTIPLY")
    nt.links.new(col, p.inputs["Base Color"])
    r = sample("rough")
    nt.links.new(_m(nt, "ADD", r, rough_add, clamp=True), p.inputs["Roughness"])
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = bump
    b.inputs["Distance"].default_value = 0.03
    nt.links.new(raw, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Specular IOR Level"].default_value = 0.35
    return m


def hdri_world(scene, strength=1.0, light=0.55, rot_z_deg=29.0, sat=1.15):
    """Real cloud sky. The camera sees it at `strength` (slightly more saturated); the scene is lit by it at `light`
    (the sun lamp does the direct light, so the sky's own sun is not extracted). rot_z turns the sky so its sun sits
    near the lamp's bearing (sun lamp azimuth 115 degrees, sky sun 144 degrees)."""
    if not os.path.isfile(HDRI):
        raise zc.ZDError("missing sky %s (run ph/fetch.py)" % HDRI)
    w = bpy.data.worlds.new("LG Cloud Sky")
    w.use_nodes = True
    scene.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_z_deg))
    nt.links.new(coord.outputs["Generated"], mp.inputs["Vector"])
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDRI, check_existing=True)
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = sat
    nt.links.new(env.outputs["Color"], hs.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    s = nt.nodes.new("ShaderNodeMapRange")                    # strength: light when lighting, strength when seen
    s.inputs["To Min"].default_value, s.inputs["To Max"].default_value = light, strength
    nt.links.new(lp.outputs["Is Camera Ray"], s.inputs["Value"])
    nt.links.new(hs.outputs["Color"], bg.inputs["Color"])
    nt.links.new(s.outputs["Result"], bg.inputs["Strength"])
    w.sun_threshold = 1.0e4                                   # keep the lamp as the only sun
    return w


# ---------------------------------------------------------------- materials for the set

PLASTER = (  # (texture, tint, hue, sat, val): painted house fronts of an Odisha old town (colours MINE)
    ("white_plaster_rough_02", "#F4EFE4", 0.5, 0.25, 1.25),
    ("yellow_plaster", "#FFD27A", 0.5, 1.4, 1.15),
    ("blue_plaster_weathered", "#7FD0E6", 0.5, 1.3, 1.0),
    ("red_plaster_weathered", "#F2A08F", 0.47, 1.0, 1.15),
    ("blue_plaster_weathered", "#B8F0A8", 0.38, 1.2, 1.05),
    ("red_plaster_weathered", "#FFB070", 0.53, 1.3, 1.1),
    ("yellow_plaster", "#FFF2C0", 0.5, 0.6, 1.25),
)


def set_materials(WALL_H, TOWER_H):
    """Photo versions of temple.py's material table. Keys match mats()."""
    out = dict(
        tower=photo("LG2 Tower", "large_sandstone_blocks", 3.0, "#E3A27C", grad=(0.0, TOWER_H, "#FFFFFF", "#8A7468"), bump=0.8),
        hall=photo("LG2 Hall", "large_sandstone_blocks", 3.0, "#E8AE88", grad=(0.0, 30.0, "#FFFFFF", "#9A8278"), bump=0.8),
        laterite=photo("LG2 Laterite", "red_sandstone_wall", 1.6, "#E0704A", sat=1.3, bump=0.9),
        paving=photo("LG2 Paving", "large_sandstone_blocks_01", 3.0, "#F0D8C0", bump=0.7),
        earth=photo("LG2 Lane", "red_laterite_soil_stones", 2.0, "#FFD0B0", sat=1.1, val=1.1, bump=0.9),
        shrine=[photo("LG2 Shrine %d" % i, "sandstone_blocks_08", 2.2, t, bump=0.6) for i, t in enumerate(
            ("#E8A890", "#F2DCC0", "#E6C79A", "#A07070", "#FFFFFF"))],
        roof_flat=photo("LG2 Roof", "dry_ground_01", 4.0, "#D8C8B0", bump=0.4),
        houses=[photo("LG2 House %d" % i, t, 1.6 if "white" in t else 2.0, tint, hue=h, sat=s, val=v, bump=0.6)
                for i, (t, tint, h, s, v) in enumerate(PLASTER)],
        ground=photo("LG2 Ground", "dry_ground_01", 4.0, "#E0C8A8", bump=0.6),
        grass=photo("LG2 Grass", "dry_ground_01", 3.0, "#9CC46A", sat=1.2, bump=0.5),
    )
    return out


def stripe_material(name, a_hex, b_hex, width=0.25):
    """Awning cloth: two-colour stripes along local X (MINE)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    band = _m(nt, "LESS_THAN", _m(nt, "FRACT", _m(nt, "DIVIDE", sep.outputs[0], 2 * width)), 0.5)
    col = _mix(nt, band, tuple(zc.hex_rgba(a_hex)), tuple(zc.hex_rgba(b_hex)))
    nt.links.new(col, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.85
    return m


FLAG_COLOURS = ("#E8231A", "#FF9F1C", "#FFD60A", "#1E9E4A", "#1F6FD1", "#E83E8C", "#FFFFFF")


def bunting(col, p0, p1, sag=0.6, spacing=0.42, size=0.28, seed=0, wave=True):
    """A string of triangular paper flags between two points, sagging in the middle, one mesh with a flag colour per
    face; a Wave modifier keeps it moving with no keys (MINE)."""
    rnd = random.Random(seed)
    mats = []
    for hx in FLAG_COLOURS:
        nm = "LG2 Flag %s" % hx
        mm = bpy.data.materials.get(nm)
        if mm is None:
            mm = bpy.data.materials.new(nm)
            mm.use_nodes = True
            pr = mm.node_tree.nodes["Principled BSDF"]
            pr.inputs["Base Color"].default_value = zc.hex_rgba(hx)
            pr.inputs["Roughness"].default_value = 0.7
            mm.use_backface_culling = False
        mats.append(mm)
    bm = bmesh.new()
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    length = math.dist(p0, p1)
    n = max(2, int(length / spacing))
    dx, dy = (x1 - x0) / length, (y1 - y0) / length
    for i in range(n):
        t0, t1 = (i + 0.1) / n, (i + 0.9) / n
        pts = []
        for t in (t0, t1):
            z = z0 + (z1 - z0) * t - sag * 4 * t * (1 - t)
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z))
        tm = (t0 + t1) / 2
        zt = z0 + (z1 - z0) * tm - sag * 4 * tm * (1 - tm) - size
        tip = (x0 + (x1 - x0) * tm + rnd.uniform(-0.03, 0.03) * dy, y0 + (y1 - y0) * tm - rnd.uniform(-0.03, 0.03) * dx, zt)
        f = bm.faces.new([bm.verts.new(pts[0]), bm.verts.new(pts[1]), bm.verts.new(tip)])
        f.material_index = i % len(mats)
    me = bpy.data.meshes.new("LG2 bunting")
    bm.to_mesh(me)
    bm.free()
    for mm in mats:
        me.materials.append(mm)
    ob = bpy.data.objects.new("LG2 Bunting", me)
    col.objects.link(ob)
    if wave:
        sub = ob.modifiers.new("fine", "SUBSURF")              # wave needs vertices inside each flag
        sub.subdivision_type = "SIMPLE"
        sub.levels = sub.render_levels = 2
        wv = ob.modifiers.new("wind", "WAVE")
        wv.use_normal = True
        wv.height = 0.06
        wv.width = 0.35
        wv.speed = 0.06
        wv.narrowness = 1.2
        wv.start_position_x = rnd.uniform(-5, 5)
        wv.time_offset = rnd.uniform(-200, 0)
        wv.lifetime = 0.0
        wv.damping_time = 0.0
    return ob


def flag_mat(hx):
    """A plain saturated colour, shared by name (flags, heaps of goods)."""
    nm = "LG2 Flag %s" % hx
    mm = bpy.data.materials.get(nm)
    if mm is None:
        mm = bpy.data.materials.new(nm)
        mm.use_nodes = True
        pr = mm.node_tree.nodes["Principled BSDF"]
        pr.inputs["Base Color"].default_value = zc.hex_rgba(hx)
        pr.inputs["Roughness"].default_value = 0.75
        mm.use_backface_culling = False
    return mm
