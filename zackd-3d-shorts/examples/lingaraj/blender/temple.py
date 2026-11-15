"""Lingaraj temple set: main temple, compound wall, small shrines, the viewing platform and the north lane.

    blender -b --python temple.py -- OUT.blend [--preview DIR]

Axes: X east, Y north, Z up. The temple faces east; its four parts stand on one east-west line with the tower at the
west end. The compound is centred on the origin.

Numbers marked SURVEY come from research/RESEARCH.md (IGNCA survey sheet unless noted). Numbers marked MINE are not
published anywhere I found and are choices made to look right against photographs.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import bpy
import bmesh
from mathutils import Vector

import zd_compat as zc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look
import scene_setup
import create_camera as cc
import lighting_setup as ls
import material_setup as ms
import render_setup as rs

# ---------------------------------------------------------------- measurements
WALL_X, WALL_Y = 158.49, 141.73          # SURVEY compound wall, taken as east-west by north-south (orientation MINE)
WALL_T = 2.3                             # 7.5 ft thick (Wikipedia citing Mohapatra, not opened)
WALL_H = 3.8                             # MINE: photographs from the platform look down over the wall top
TOWER_H = 45.11                          # SURVEY height of the tower
TOWER_BASE = 15.85                       # 52 ft square (Wikipedia citing Goswami, not opened)
JAGA = (16.76, 15.24, 28.96)             # 55 x 50 ft footprint; 28.96 m high (Odisha Review 2021)
NATA = (15.24, 15.24, 8.5)               # 50 x 50 ft, flat roof; height MINE
BHOGA = (17.15, 17.15, 16.0)             # 56.25 ft square; height MINE
PLINTH_H = 1.0                           # SURVEY: the two eastern halls stand on a 1 m platform
AXIS_LEN = 75.65                         # SURVEY overall length
PLATFORM = dict(x=8.0, deck=(7.0, 5.0), h=3.6, steps=20)   # MINE except "about 20 steps", counted from the 2017 photo
NORTH = WALL_Y / 2.0

random.seed(7)


# ---------------------------------------------------------------- materials

def stone(name, low_hex, high_hex, z0=0.0, z1=10.0, course=0.45, rough=0.9, speckle=0.35):
    """Coursed stone: colour runs from low_hex at z0 to high_hex at z1, with faint horizontal courses and mottling."""
    m = ms.principled(name, low_hex, roughness=rough)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = z0, z1
    nt.links.new(sep.outputs["Z"], rng.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = zc.hex_rgba(low_hex)
    ramp.color_ramp.elements[1].color = zc.hex_rgba(high_hex)
    nt.links.new(rng.outputs["Result"], ramp.inputs["Fac"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.9
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    fac = [s for s in mix.inputs if s.name == "Factor" and s.enabled][0]
    a = [s for s in mix.inputs if s.name == "A" and s.enabled][0]
    b = [s for s in mix.inputs if s.name == "B" and s.enabled][0]
    fac.default_value = speckle
    nt.links.new(ramp.outputs["Color"], a)
    nt.links.new(noise.outputs["Color"], b)
    nt.links.new([s for s in mix.outputs if s.enabled][0], p.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def blocks(name, block_hex, joint_hex, length=0.45, height=0.24, joint=0.07, rough=0.85):
    """Coursed blocks with painted joints, drawn from world position so they are right on every face.

    Side faces: horizontal courses from Z, upright joints from X + Y (so they show on faces looking any way), every
    other course shifted half a block. Level faces: a square grid from X and Y. A Brick Texture cannot do this: it
    only varies in one plane and turns the other faces into stripes.
    """
    m = ms.principled(name, block_hex, roughness=rough)
    nt = m.node_tree

    def mth(op, x, y=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((x, y)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    pos = nt.nodes.new("ShaderNodeSeparateXYZ")
    nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], pos.inputs["Vector"])
    nt.links.new(geo.outputs["Normal"], nrm.inputs["Vector"])
    x, y, z = pos.outputs["X"], pos.outputs["Y"], pos.outputs["Z"]
    course = mth("DIVIDE", z, height)
    row = mth("FLOOR", course)
    joint_z = mth("LESS_THAN", mth("FRACT", course), joint * length / height)
    along = mth("ADD", mth("DIVIDE", mth("ADD", x, y), length), mth("MULTIPLY", row, 0.5))
    joint_u = mth("LESS_THAN", mth("FRACT", along), joint)
    side = mth("MAXIMUM", joint_z, joint_u)
    top = mth("MAXIMUM", mth("LESS_THAN", mth("FRACT", mth("DIVIDE", x, length)), joint),
              mth("LESS_THAN", mth("FRACT", mth("DIVIDE", y, length)), joint))
    level = mth("GREATER_THAN", mth("ABSOLUTE", nrm.outputs["Z"]), 0.5)
    fac = mth("ADD", mth("MULTIPLY", side, mth("SUBTRACT", 1.0, level)), mth("MULTIPLY", top, level))
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    f = [k for k in mix.inputs if k.name == "Factor" and k.enabled][0]
    ca = [k for k in mix.inputs if k.name == "A" and k.enabled][0]
    cb = [k for k in mix.inputs if k.name == "B" and k.enabled][0]
    ca.default_value = zc.hex_rgba(block_hex)
    cb.default_value = zc.hex_rgba(joint_hex)
    nt.links.new(fac, f)
    nt.links.new([k for k in mix.outputs if k.enabled][0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def sky_world(scene, horizon=(0.80, 0.87, 0.95), zenith=(0.16, 0.38, 0.82), strength=1.15):
    """Graded daylight sky: pale at the horizon, deeper blue overhead. MINE; plain nodes so it renders in any engine."""
    w = bpy.data.worlds.new("LG Sky")
    w.use_nodes = True
    scene.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = 0.0, 0.55
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*horizon, 1.0)
    ramp.color_ramp.elements[1].color = (*zenith, 1.0)
    nt.links.new(coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], rng.inputs["Value"])
    nt.links.new(rng.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


MATS = {}


def mats():
    if MATS:
        return MATS
    MATS.update(
        tower=stone("LG Tower", "#70483A", "#2A2426", 0.0, TOWER_H, speckle=0.45),
        hall=stone("LG Hall", "#7A5646", "#3A3032", 0.0, 30.0, speckle=0.45),
        laterite=stone("LG Laterite", "#7A3122", "#3A1E19", 0.0, WALL_H, speckle=0.7, rough=0.95),
        paving=blocks("LG Paving", "#A69D8B", "#8A8272", length=1.3, height=1.3, joint=0.035, rough=0.9),
        earth=stone("LG Earth", "#8E7252", "#8E7252", 0.0, 1.0, speckle=0.55, rough=0.97),
        grass=ms.principled("LG Grass", "#4E6B33", roughness=0.95),
        deck=blocks("LG Platform Blocks", "#9E3A2A", "#E8E2D6", length=0.55, height=0.26, joint=0.07),
        column=ms.principled("LG Dark Stone", "#2E2A28", roughness=0.8),
        rail=ms.principled("LG Rail", "#C9CDD0", roughness=0.4, metallic=0.6),
        sign=ms.principled("LG Sign", "#2F5DA8", roughness=0.6),
        wood=ms.principled("LG Wood", "#5A3A22", roughness=0.8),
        planks=blocks("LG Planks", "#6B4326", "#2E1C10", length=0.34, height=40.0, joint=0.06, rough=0.8),
        copper=ms.principled("LG Copper", "#A5522E", roughness=0.35, metallic=0.8),
        red=ms.principled("LG Red", "#B8201A", roughness=0.7),
        white=ms.principled("LG White", "#EFECE4", roughness=0.8),
        plaster=ms.principled("LG Whitewash", "#E6E2D8", roughness=0.9),
        thatch=ms.principled("LG Thatch", "#9A7B3F", roughness=1.0),
        shrine=[stone("LG Shrine %d" % i, lo, hi, 0.0, 9.0, speckle=0.4) for i, (lo, hi) in enumerate(
            (("#B98274", "#8A5E55"), ("#CDB79A", "#9C8667"), ("#B89F7A", "#7E6A4E"), ("#6A4A4C", "#3E2E30"),
             ("#E6E2D8", "#CFC9BA")))],
    )
    MATS.update(look.set_materials(WALL_H, TOWER_H))          # version 2: CC0 photo surfaces over the same keys
    return MATS


# ---------------------------------------------------------------- mesh helpers

def obj_from_bm(name, bm, mat=None, smooth=False, collection=None):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    zc.link_object(ob, collection)
    if mat:
        ms.assign(ob, mat)
    return ob


def box(name, size, location, mat, collection=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
        v.co.z += size[2] / 2.0
    ob = obj_from_bm(name, bm, mat, collection=collection)
    ob.location = location
    return ob


def loft(bm, rings):
    """rings: list of lists of Vector, all the same length. Adds the side faces, and caps the top ring."""
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vr, vr[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(vr[-1])
    return vr


def ratha_outline(half, steps):
    """Square plan with stepped projections on each face (the 'ratha' plan of Kalinga temples).
    steps: [(inset from the corner along the face, how far it projects outward), ...] from the corner inward."""
    pts = []
    for face in range(4):
        ang = face * math.pi / 2.0
        ca, sa = math.cos(ang), math.sin(ang)
        prof = [(-half, 0.0)]
        x = -half
        depth = 0.0
        for inset, out in steps:
            x += inset
            prof.append((x, depth))
            depth = out
            prof.append((x, depth))
        mirror = [(-px, d) for px, d in reversed(prof)]
        for px, d in prof + mirror:
            lx, ly = px, half + d
            pts.append(Vector((lx * ca - ly * sa, lx * sa + ly * ca, 0.0)))
    out = []
    for p in pts:                                   # drop repeated points at the face joins
        if not out or (p - out[-1]).length > 1e-6:
            out.append(p)
    if (out[0] - out[-1]).length < 1e-6:
        out.pop()
    return out


def ring_at(outline, scale, z):
    return [Vector((p.x * scale, p.y * scale, z)) for p in outline]


def ribbed_disc(name, radius, height, ribs, mat, collection=None, squash=0.78):
    """Amalaka: a flattened disc with vertical ribs round its rim."""
    bm = bmesh.new()
    seg = ribs * 4
    rings = []
    for k in range(9):
        t = k / 8.0
        z = height * t
        bulge = math.sin(math.pi * t) ** 0.6
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            r = radius * (squash + (1 - squash) * bulge) * (1.0 + 0.07 * math.cos(ribs * a))
            ring.append(Vector((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    vr = loft(bm, rings)
    bm.faces.new(list(reversed(vr[0])))
    return obj_from_bm(name, bm, mat, smooth=True, collection=collection)


def lathe(name, profile, mat, seg=24, collection=None):
    """Turned shape from (radius, z) pairs: pots, caps, domes."""
    bm = bmesh.new()
    rings = [[Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)]
             for r, z in profile]
    vr = loft(bm, rings)
    bm.faces.new(list(reversed(vr[0])))
    return obj_from_bm(name, bm, mat, smooth=True, collection=collection)


# ---------------------------------------------------------------- temple parts

def rekha_tower(name, base, height, mat, collection=None, crown=True, detail=True):
    """Curved Kalinga spire: straight wall, then a spire curving inward, a neck, a ribbed disc, a cap and a pot.
    'height' is measured to the top of the pot."""
    half = base / 2.0 * 0.9
    outline = ratha_outline(half, [(half * 0.30, half * 0.05), (half * 0.30, half * 0.11)])
    wall_top = height * 0.30
    spire_top = height * 0.80
    bm = bmesh.new()
    rings = [ring_at(outline, 1.06, 0.0), ring_at(outline, 1.06, height * 0.03), ring_at(outline, 1.0, height * 0.035)]
    course = max(0.42, height / 100.0)
    z = height * 0.035
    while z < spire_top - course:
        if z < wall_top:
            s = 1.0
        else:
            t = (z - wall_top) / (spire_top - wall_top)
            s = 1.0 - 0.56 * (t ** 2.1)
        lip = course * 0.82
        rings += [ring_at(outline, s, z), ring_at(outline, s, z + lip),
                  ring_at(outline, s * 0.982, z + lip), ring_at(outline, s * 0.982, z + course)]
        z += course
    rings.append(ring_at(outline, 0.44, spire_top))
    loft(bm, rings)
    tower = obj_from_bm(name, bm, mat, collection=collection)
    parts = [tower]
    if crown:
        neck_r = half * 0.40
        parts.append(_at(lathe(name + " neck", [(neck_r, 0.0), (neck_r, height * 0.035)], mat, 20, collection), tower, spire_top))
        disc_h = height * 0.07
        parts.append(_at(ribbed_disc(name + " amalaka", half * 0.80, disc_h, 16 if detail else 10, mat, collection), tower,
                         spire_top + height * 0.03))
        cap_z = spire_top + height * 0.03 + disc_h
        parts.append(_at(lathe(name + " cap", [(half * 0.62, 0.0), (half * 0.55, height * 0.012), (half * 0.30, height * 0.03),
                                               (half * 0.12, height * 0.036)], mat, 24, collection), tower, cap_z))
        pot_z = cap_z + height * 0.034
        pot_h = height - pot_z
        parts.append(_at(lathe(name + " pot", [(half * 0.10, 0.0), (half * 0.26, pot_h * 0.25), (half * 0.30, pot_h * 0.5),
                                               (half * 0.20, pot_h * 0.78), (half * 0.07, pot_h * 0.88), (half * 0.11, pot_h * 0.95),
                                               (half * 0.02, pot_h)], mat, 20, collection), tower, pot_z))
    return tower, parts


def _at(ob, parent, z):
    ob.parent = parent
    ob.location = (0.0, 0.0, z)
    return ob


def pidha_hall(name, lx, ly, height, tiers, mat, collection=None, wall_frac=0.34, crown=True):
    """Hall with a stepped pyramid roof. tiers: slab counts from the bottom tier up, e.g. (9, 7)."""
    wall_h = height * wall_frac
    body = box(name, (lx, ly, wall_h), (0, 0, 0), mat, collection)
    roof_h = height * (0.46 if crown else 0.6)
    total = sum(tiers) + (len(tiers) - 1) * 1.6
    unit = roof_h / total
    z = wall_h
    s = 1.04
    for ti, n in enumerate(tiers):
        for k in range(n):
            slab = box("%s slab %d.%d" % (name, ti, k), (lx * s, ly * s, unit * 0.78), (0, 0, z), mat, collection)
            slab.parent = body
            z += unit
            s -= 0.82 / (sum(tiers) + 2)
        if ti < len(tiers) - 1:
            rec = box("%s recess %d" % (name, ti), (lx * s * 0.86, ly * s * 0.86, unit * 1.6), (0, 0, z), mat, collection)
            rec.parent = body
            z += unit * 1.6
    if crown:
        r = min(lx, ly) * s * 0.42
        left = height - z
        _at(lathe(name + " bell", [(r * 1.15, 0.0), (r * 1.2, left * 0.12), (r * 0.9, left * 0.3), (r * 0.6, left * 0.36)],
                  mat, 24, collection), body, z)
        _at(ribbed_disc(name + " disc", r * 0.95, left * 0.22, 12, mat, collection), body, z + left * 0.36)
        _at(lathe(name + " pot", [(r * 0.2, 0.0), (r * 0.5, left * 0.1), (r * 0.45, left * 0.22), (r * 0.12, left * 0.34),
                                  (r * 0.03, left * 0.42)], mat, 18, collection), body, z + left * 0.58)
    return body


def summit_emblem(tower, top_z, m):
    """What stands on the pot (seen in a 2024 photograph): an upright red bow-shaped emblem, a mast lashed to it, and two
    pennants: red above, white with a red device below."""
    col = tower.users_collection[0]
    bow = bpy.data.curves.new("LG Bow", "CURVE")
    bow.dimensions = "3D"
    bow.bevel_depth = 0.07
    sp = bow.splines.new("BEZIER")
    sp.bezier_points.add(2)
    for bp, co in zip(sp.bezier_points, ((0, 0, 0), (0.75, 0, 1.3), (0, 0, 2.6))):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    bob = bpy.data.objects.new("LG Bow", bow)
    zc.link_object(bob, col)
    bob.data.materials.append(m["red"])
    _at(bob, tower, top_z)
    mast = box("LG Mast", (0.07, 0.07, 6.5), (0, 0, 0), m["wood"], col)
    _at(mast, tower, top_z)
    for i, (mat, z, length) in enumerate(((m["red"], 5.2, 3.6), (m["white"], 3.6, 3.0))):
        bm = bmesh.new()
        n = 10
        top = [bm.verts.new((length * k / n, 0.02 * math.sin(k * 1.3), 0.9 - 0.25 * k / n)) for k in range(n + 1)]
        bot = [bm.verts.new((length * k / n, 0.02 * math.sin(k * 1.3), 0.0 + 0.2 * k / n)) for k in range(n + 1)]
        for k in range(n):
            bm.faces.new((bot[k], bot[k + 1], top[k + 1], top[k]))
        flag = obj_from_bm("LG Pennant %d" % i, bm, mat, collection=col)
        _at(flag, tower, top_z + z)
        flag["lg_flag"] = True
        # v2 (user: "can we make the flag wave"): a travelling wave along the pennant, still at the mast, strongest at the tip
        vg = flag.vertex_groups.new(name="flutter")
        for v in flag.data.vertices:
            vg.add([v.index], min(1.0, (v.co.x / length) ** 1.3), "REPLACE")
        sub = flag.modifiers.new("fine", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 2
        wv = flag.modifiers.new("flutter", "WAVE")
        wv.use_x, wv.use_y = True, False
        wv.use_normal = False                 # v3: up-and-down ripple in the pennant's own plane, so its outline waves
        wv.height = 0.42 if i == 0 else 0.36  # from any side (a ripple along the normal was invisible face-on)
        wv.width = 1.4
        wv.narrowness = 1.0
        wv.speed = 0.15                       # ripples run outward from the mast
        wv.start_position_x = 0.0
        wv.time_offset = -400.0 - 37.0 * i
        wv.lifetime = 0.0
        wv.damping_time = 0.0
        wv.vertex_group = "flutter"
        flag.data.materials[0].use_backface_culling = False
        fc = flag.driver_add("rotation_euler", 2)                # the whole pennant swings round the mast in the wind
        fc.driver.type = "SCRIPTED"
        fc.driver.expression = "sin(frame*0.19+%d)*0.28+sin(frame*0.53+%d)*0.08" % (i, 2 * i)
    return bob


def main_temple(col):
    m = mats()
    # positions along X: the tower's west face sits at the west end of the 75.65 m line, centred on X = 0
    x0 = -AXIS_LEN / 2.0
    gap = (AXIS_LEN - TOWER_BASE - JAGA[0] - NATA[0] - BHOGA[0]) / 3.0
    xt = x0 + TOWER_BASE / 2.0
    xj = xt + TOWER_BASE / 2.0 + gap + JAGA[0] / 2.0
    xn = xj + JAGA[0] / 2.0 + gap + NATA[0] / 2.0
    xb = xn + NATA[0] / 2.0 + gap + BHOGA[0] / 2.0
    tower, _ = rekha_tower("LG Deul", TOWER_BASE, TOWER_H, m["tower"], col)
    tower.location = (xt, 0, 0)
    summit_emblem(tower, TOWER_H, m)
    # four miniature spires stacked up each side band, shrinking upward (Puratattva, seen in photographs)
    half = TOWER_BASE / 2.0 * 0.9
    for face in range(4):
        ang = face * math.pi / 2.0
        for side in (-1, 1):
            for k in range(4):
                h = 4.6 * (0.86 ** k)
                zk = TOWER_H * 0.33 + sum(4.6 * (0.86 ** j) for j in range(k)) * 1.02
                t = (zk - TOWER_H * 0.30) / (TOWER_H * 0.5)
                s = 1.0 - 0.56 * (max(t, 0.0) ** 2.1)
                lx, ly = side * half * 0.55 * s, (half * 1.02) * s
                mini, _p = rekha_tower("LG mini %d%d%d" % (face, side, k), h * 0.42, h, m["tower"], col, detail=False)
                mini.parent = tower
                mini.location = (lx * math.cos(ang) - ly * math.sin(ang), lx * math.sin(ang) + ly * math.cos(ang), zk)
                mini.rotation_euler = (0, 0, ang)
    jag = pidha_hall("LG Jagamohana", JAGA[0], JAGA[1], JAGA[2], (9, 7), m["hall"], col)
    jag.location = (xj, 0, 0)
    plinth = box("LG Plinth", (NATA[0] + BHOGA[0] + gap + 4.0, BHOGA[1] + 4.0, PLINTH_H),
                 ((xn + xb) / 2.0, 0, 0), m["hall"], col)
    nat = box("LG Natamandira", NATA, (xn, 0, PLINTH_H), m["hall"], col)
    for i in range(5):                                   # pilasters, so the flat-roofed hall is not a bare box
        for sy in (-1, 1):
            p = box("LG pilaster", (0.9, 0.5, NATA[2]), (xn - NATA[0] / 2 + 1.6 + i * 3.0, sy * (NATA[1] / 2 + 0.2), PLINTH_H),
                    m["hall"], col)
            p.parent = nat
            p.location = (-NATA[0] / 2 + 1.6 + i * 3.0, sy * (NATA[1] / 2 + 0.2), 0)
    box("LG Nata cornice", (NATA[0] + 1.2, NATA[1] + 1.2, 0.7), (xn, 0, PLINTH_H + NATA[2]), m["hall"], col)
    bho = pidha_hall("LG Bhogamandapa", BHOGA[0], BHOGA[1], BHOGA[2], (4, 3), m["hall"], col)
    bho.location = (xb, 0, PLINTH_H)
    # the pillar in front, where the bull and Garuda sit side by side
    px = xb + BHOGA[0] / 2.0 + 7.0
    box("LG Pillar base", (1.6, 1.6, 0.8), (px, 0, 0), m["hall"], col)
    lathe("LG Pillar", [(0.38, 0.8), (0.34, 7.0), (0.6, 7.2), (0.6, 7.5)], m["column"], 12, col).location = (px, 0, 0)
    return dict(tower=tower, x_tower=xt, x_east=xb + BHOGA[0] / 2.0)


def compound_wall(col):
    m = mats()
    hx, hy = WALL_X / 2.0, WALL_Y / 2.0
    gate_e, gate_n = 7.0, 3.2
    gx = PLATFORM["x"] - 12.0                         # the closed north gate, a little west of the platform (MINE)
    segs = [
        ("S", (WALL_X, WALL_T), (0, -hy)),
        ("W", (WALL_T, WALL_Y), (-hx, 0)),
        ("E1", (WALL_T, (WALL_Y - gate_e) / 2.0), (hx, -(WALL_Y + gate_e) / 4.0)),
        ("E2", (WALL_T, (WALL_Y - gate_e) / 2.0), (hx, (WALL_Y + gate_e) / 4.0)),
        ("N1", (gx - gate_n / 2.0 + hx, WALL_T), ((gx - gate_n / 2.0 - hx) / 2.0, hy)),
        ("N2", (hx - gx - gate_n / 2.0, WALL_T), ((hx + gx + gate_n / 2.0) / 2.0, hy)),
    ]
    for name, (sx, sy), (x, y) in segs:
        w = box("LG Wall " + name, (sx, sy, WALL_H), (x, y, 0), m["laterite"], col)
        cope = box("LG Coping " + name, (sx + 0.5, sy + 0.5, 0.35), (x, y, WALL_H), m["laterite"], col)
        cope.parent = w
        cope.location = (0, 0, WALL_H)
    # closed wooden doors in the north gate
    doors = box("LG North Gate Doors", (gate_n, 0.22, WALL_H - 0.5), (gx, hy + WALL_T / 2.0 - 0.05, 0), m["planks"], col)
    for bz in (0.55, 1.65, 2.75):
        box("LG Gate Band", (gate_n, 0.05, 0.14), (gx, hy + WALL_T / 2.0 + 0.07, bz), m["column"], col)
    for rx in (-0.35, 0.35):
        box("LG Gate Ring", (0.16, 0.06, 0.16), (gx + rx, hy + WALL_T / 2.0 + 0.1, 1.25), m["copper"], col)
    box("LG Gate Seam", (0.04, 0.05, WALL_H - 0.5), (gx, hy + WALL_T / 2.0 + 0.07, 0), m["column"], col)
    lintel = box("LG North Gate Lintel", (gate_n + 1.6, WALL_T + 0.4, 0.9), (gx, hy, WALL_H - 0.5), m["laterite"], col)
    for sx in (-1, 1):
        box("LG North Gate Post", (0.9, WALL_T + 0.5, WALL_H + 1.2), (gx + sx * (gate_n / 2.0 + 0.45), hy, 0), m["hall"], col)
    # east gatehouse
    gh = pidha_hall("LG East Gate", 9.0, 6.0, 9.0, (3,), m["hall"], col, wall_frac=0.55, crown=False)
    gh.location = (hx, 0, 0)
    return dict(north_gate_x=gx, doors=doors)


def small_shrines(col, main, count=100):
    """About a hundred small shrines of mixed size and both roof types (the published counts disagree: 100 to 150)."""
    m = mats()
    protos = []
    for i, mat in enumerate(m["shrine"]):
        rk, _ = rekha_tower("LG proto rekha %d" % i, 3.2, 8.0, mat, col, detail=False)
        pd = pidha_hall("LG proto pidha %d" % i, 3.4, 3.4, 5.0, (4,), mat, col, wall_frac=0.45)
        protos.append((rk, pd))
    hx, hy = WALL_X / 2.0 - 6.0, WALL_Y / 2.0 - 6.0
    placed = []

    def clear(x, y, r):
        if abs(y) < 16.0 and -AXIS_LEN / 2.0 - 8.0 < x < main["x_east"] + 16.0:
            return False                                        # the main temple and its forecourt
        if y > WALL_Y / 2.0 - 16.0 and abs(x - PLATFORM["x"]) < 14.0:
            return False                                        # keep the view from the platform open near the wall
        return all((x - px) ** 2 + (y - py) ** 2 > (r + pr + 1.5) ** 2 for px, py, pr in placed)

    def copy_tree(src, scale, loc, rot):
        root = src.copy()
        col.objects.link(root)
        for ch in src.children_recursive:
            c = ch.copy()
            col.objects.link(c)
            c.parent = root if ch.parent == src else None
            if c.parent is None:                               # grandchildren: re-find the copied parent by name
                c.parent = root
        root.scale = (scale, scale, scale)
        root.location = loc
        root.rotation_euler = (0, 0, rot)
        return root

    # one much larger second tower north of the main hall (identified on Commons as the Parvati temple; position MINE)
    big = copy_tree(protos[3][0], 2.5, (-34.0, 40.0, 0.0), 0.0)
    big.name = "LG Second Tower"
    placed.append((-34.0, 40.0, 6.0))
    tries = 0
    while len(placed) < count + 1 and tries < 6000:
        tries += 1
        x, y = random.uniform(-hx, hx), random.uniform(-hy, hy)
        scale = min(1.9, max(0.35, random.lognormvariate(-0.15, 0.45)))
        r = 2.0 * scale
        if not clear(x, y, r):
            continue
        rk, pd = random.choice(protos)
        src = rk if random.random() < 0.6 else pd
        copy_tree(src, scale, (x, y, 0.0), random.choice((0, math.pi / 2)))
        placed.append((x, y, r))
    for rk, pd in protos:                                       # park the prototypes out of sight and out of the render
        for o in (rk, pd):
            for t in [o] + list(o.children_recursive):
                t.hide_render = True
                t.hide_viewport = True
    return len(placed)


def viewing_platform(col):
    """The platform against the outside of the north wall (after the 2017 Commons photograph): a brick-red deck with white
    joints, one straight stair up its side with a pale railing, four dark stone columns at the corners, a blue signboard."""
    m = mats()
    dx, dy = PLATFORM["deck"]
    h = PLATFORM["h"]
    x = PLATFORM["x"]
    y0 = NORTH + WALL_T / 2.0                                    # outer face of the wall
    cy = y0 + dy / 2.0
    deck = box("LG Platform", (dx, dy, h), (x, cy, 0), m["deck"], col)
    slab = box("LG Platform Slab", (dx + 0.4, dy + 0.4, 0.18), (x, cy, h), m["deck"], col)
    # stair along the north side, rising from east to west
    n = PLATFORM["steps"]
    rise, tread, width = h / n, 0.30, 1.5
    sx0 = x + dx / 2.0 + n * tread
    for i in range(n):
        box("LG Step %02d" % i, (tread, width, rise * (i + 1)), (sx0 - (i + 0.5) * tread, y0 + dy + width / 2.0, 0),
            m["deck"], col)
    land = box("LG Landing", (dx, width, h), (x, y0 + dy + width / 2.0, 0), m["deck"], col)
    # railings: posts and one top rail round the deck (open toward the stair landing) and down the stair
    def rail(p0, p1, posts=True):
        v = Vector(p1) - Vector(p0)
        length = v.length
        bar = box("LG Rail", (length, 0.05, 0.05), (0, 0, 0), m["rail"], col)
        bar.location = (Vector(p0) + Vector(p1)) / 2.0 + Vector((0, 0, 1.0))
        bar.rotation_euler = (0, -math.atan2(v.z, math.hypot(v.x, v.y)), math.atan2(v.y, v.x))
        if posts:
            k = max(2, int(length / 1.2))
            for j in range(k + 1):
                p = Vector(p0) + v * (j / k)
                box("LG Rail Post", (0.05, 0.05, 1.0), (p.x, p.y, p.z), m["rail"], col)
    w, e, s, nn = x - dx / 2.0, x + dx / 2.0, y0 + 0.25, y0 + dy + width
    top = h + 0.18
    rail((w, s, top), (e, s, top))                               # the side that looks over the wall
    rail((w, s, top), (w, nn, top))
    rail((e, s, top), (e, y0 + dy, top))
    rail((w, nn, top), (e, nn, top))
    rail((e, nn, top), (sx0, nn, 0.0))                           # down the stair, outer side
    for cx, cyy in ((w + 0.4, s + 0.2), (e - 0.4, s + 0.2), (w + 0.4, y0 + dy - 0.3), (e - 0.4, y0 + dy - 0.3)):
        lathe("LG Column", [(0.24, 0.0), (0.2, 0.1), (0.2, 2.4), (0.28, 2.5), (0.28, 2.7)], m["column"], 10, col).location = (cx, cyy, top)
    sign = box("LG Signboard", (0.9, 0.05, 0.6), (sx0 + 2.4, nn - 0.2, 1.1), m["sign"], col)
    for sxx in (-0.6, 0.6):
        box("LG Sign Post", (0.05, 0.05, 1.1), (sx0 + 2.4 + sxx * 0.65, nn - 0.2, 0), m["column"], col)
    return dict(deck=deck, deck_top=top, look_from=(x, y0 + 0.9, top), stair_foot=(sx0, nn - width / 2.0, 0.0),
                stair_top=(e, nn - width / 2.0, top))


def grounds(col):
    m = mats()
    # v2: a 4 km ground square (two plain triangles, like v1's 2.4 km box, which rendered cleanly) and four far rectangles
    # out to 100 km, 0.3 m lower, so the ground's edge sits below the true horizon. Tried and rejected: one 200 km plane
    # (sun shadow and lane/ground depth flickered on alternate frames, user: "screen blinks") and a 128-sided disc (its sliver
    # triangles hid the lane on Metal). Neither part casts shadows.
    gm = ground_material()
    H, F = 2000.0, 100000.0
    parts = (("LG Ground", (2 * H, 2 * H), (0.0, 0.0), 0.0),
             ("LG Ground Far N", (2 * F, F - H), (0.0, (F + H) / 2), -0.3), ("LG Ground Far S", (2 * F, F - H), (0.0, -(F + H) / 2), -0.3),
             ("LG Ground Far E", (F - H, 2 * H), ((F + H) / 2, 0.0), -0.3), ("LG Ground Far W", (F - H, 2 * H), (-(F + H) / 2, 0.0), -0.3))
    for name, (sx, sy), (cx, cy), z in parts:
        g = box(name, (sx, sy, 0.2), (cx, cy, z - 0.2), gm, col)
        g.visible_shadow = False
    box("LG Court", (WALL_X - WALL_T, WALL_Y - WALL_T, 0.06), (0, 0, 0.0), m["paving"], col)
    box("LG Lawn", (40, 16, 0.05), (20, 50, 0.04), m["grass"], col)          # a patch of lawn on the north side (photographs)
    lane = box("LG Lane", (WALL_X + 80, 13, 0.05), (0, NORTH + WALL_T / 2 + 6.5 + 6.5, 0.0), m["earth"], col)
    return lane


def lane_dressing(col):
    """Old Town along the lane, first pass: low whitewashed houses and thatched stalls. Trees are still to come from
    BlenderKit; none are faked here."""
    m = mats()
    y = NORTH + WALL_T / 2 + 13 + 7
    x = -WALL_X / 2 - 20
    while x < WALL_X / 2 + 20:
        w, d, h = random.uniform(6, 11), random.uniform(6, 9), random.uniform(3.2, 6.5)
        if abs(x + w / 2 - PLATFORM["x"]) > 9:
            house = box("LG House", (w, d, h), (x + w / 2, y + d / 2 + random.uniform(0, 2.5), 0),
                        random.choice(m["houses"]), col)
            roof = box("LG House Roof", (w + 0.8, d + 0.8, 0.3), (0, 0, h), m["thatch"] if h < 4.2 else m["roof_flat"], col)
            roof.parent = house
            door = box("LG Door", (1.0, 0.12, 2.0), (random.uniform(-w / 4, w / 4), -d / 2, 0), m["wood"], col)
            door.parent = house
        x += w + random.uniform(0.8, 3.0)
    awnings = [look.stripe_material("LG2 Awning %d" % i, a, b) for i, (a, b) in enumerate(
        (("#D7261E", "#F6F1E6"), ("#FF8C1A", "#FFD23F"), ("#1F5FBF", "#F6F1E6"), ("#1E8C45", "#FFD23F"), ("#C2185B", "#FFB3C7")))]
    stalls = [(-40 + i * 13 + random.uniform(-2, 2), NORTH + WALL_T / 2 + 11.2) for i in range(7)]       # far side of the lane
    stalls += [(x, NORTH + WALL_T / 2 + 2.6) for x in (-62.0, -50.0, -38.0, -26.0, -15.0, 30.0, 44.0, 58.0)]  # v2: near side
    for i, (sx, sy) in enumerate(stalls):
        if abs(sx - PLATFORM["x"]) < 7:
            continue
        for px in (-1.1, 1.1):
            for py in (-0.8, 0.8):
                box("LG Stall Post", (0.08, 0.08, 2.1), (sx + px, sy + py, 0), m["wood"], col)
        roof = box("LG Stall Roof", (2.8, 2.2, 0.06), (sx, sy, 2.1), awnings[i % len(awnings)], col)   # v2: striped cloth
        roof.rotation_euler = (math.radians(8 if sy > NORTH + 6 else -8), 0, 0)
        box("LG Stall Table", (2.2, 0.9, 0.8), (sx, sy, 0), m["wood"], col)
        for k in range(5):                                       # v2: heaps of marigold, turmeric, vermilion, greens on the table
            heap = box("LG2 Heap", (0.34, 0.5, 0.16), (sx - 0.85 + k * 0.42, sy, 0.8),
                       look.flag_mat(("#FF9F1C", "#FFD60A", "#E8231A", "#3FA34D", "#F5F5F0")[(i + k) % 5]), col)
    for x in (-58.0, -46.0, -34.0, -22.0, -12.0, 30.0, 40.0, 52.0, 64.0):      # v2: paper bunting across the lane
        look.bunting(col, (x, NORTH + WALL_T / 2 + 0.2, WALL_H + 0.6), (x + random.uniform(-3, 3), NORTH + WALL_T / 2 + 19.0, 4.9),
                     sag=0.7, seed=int(x * 7) % 997)
    for x0 in (-64.0, -36.0):                                    # and along the stalls on the far side
        look.bunting(col, (x0, NORTH + WALL_T / 2 + 9.8, 3.4), (x0 + 24.0, NORTH + WALL_T / 2 + 9.8, 3.4), sag=0.35,
                     seed=int(-x0) + 5)


ENV_KIT = os.path.expanduser("~/piplantri-short/blender/env")       # an earlier short's BlenderKit trees and props; read only


def dress_trees(col, main):
    """Real modelled trees, shrubs and clay pots, appended from an earlier short's kit and placed as linked copies
    (every copy shares one mesh). Positions are MINE. Sight lines the shots need are kept clear: from the platform to
    the tower, and along the lane past the platform and the north gate."""
    blend = os.path.join(ENV_KIT, "env.blend")
    if not os.path.isfile(blend):
        zc.log("no tree kit at %s; the set stays without trees" % blend)
        return {}
    want = ["SRC_tree_broadleaf", "SRC_tree_multistem", "SRC_matka", "SRC_shrub_02_a", "SRC_shrub_02_c"]
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in want if n in src.objects]
    got = {o.name: o for o in dst.objects if o is not None}
    fixed = 0
    for img in bpy.data.images:                       # the kit stores texture paths relative to its own folder
        if img.filepath.startswith("//"):
            p = os.path.join(ENV_KIT, img.filepath[2:])
            if os.path.isfile(p):
                img.filepath = p
                fixed += 1
    for o in got.values():
        o.location = (0, 0, -500)                      # sources parked out of sight, not rendered
        col.objects.link(o)
        o.hide_render = True
        o.hide_viewport = True

    def copy(name, loc, scale, rot):
        srcob = got.get(name)
        if srcob is None:
            return None
        c = srcob.copy()                               # linked duplicate: shares the mesh
        col.objects.link(c)
        c.hide_render = False
        c.hide_viewport = False
        c.location = loc
        c.scale = (scale, scale, scale)
        c.rotation_euler = (0, 0, rot)
        return c

    rnd = random.Random(11)
    px = PLATFORM["x"]
    n = 0
    lane_far = NORTH + WALL_T / 2 + 13 + 18            # behind the houses on the far side of the lane
    for i in range(13):                                # a broken line of trees behind the lane houses
        x = -105 + i * 17 + rnd.uniform(-4, 4)
        kind = "SRC_tree_multistem" if i % 3 == 0 else "SRC_tree_broadleaf"
        copy(kind, (x, lane_far + rnd.uniform(0, 14), 0), rnd.uniform(1.0, 1.6), rnd.uniform(0, 6.28)); n += 1
    for x, y, k, sc in ((px + 15.0, NORTH + 8.5, "SRC_tree_multistem", 1.25),      # the big street tree east of the platform
                        (-40.0, NORTH + 9.0, "SRC_tree_broadleaf", 1.3), (-72.0, NORTH + 9.5, "SRC_tree_multistem", 1.1),
                        (52.0, NORTH + 9.0, "SRC_tree_broadleaf", 1.2), (78.0, NORTH + 8.0, "SRC_tree_broadleaf", 1.0)):
        copy(k, (x, y, 0), sc, rnd.uniform(0, 6.28)); n += 1
    hx, hy = WALL_X / 2.0 - 9.0, WALL_Y / 2.0 - 9.0
    for x, y, sc in ((-hx, hy, 1.2), (-hx + 22, -hy, 1.3), (hx, -hy, 1.2), (hx - 6, hy - 4, 1.1), (44, 46, 1.0), (-58, -30, 1.25),
                     (40, -44, 1.15), (-66, 18, 1.0)):                             # inside the compound, off the sight lines
        copy("SRC_tree_broadleaf", (x, y, 0), sc, rnd.uniform(0, 6.28)); n += 1
    for i in range(16):                                # shrubs along the foot of the north wall and by the houses
        x = -70 + i * 9.5 + rnd.uniform(-2, 2)
        if abs(x - px) < 9 or abs(x - (px - 12)) < 4:
            continue
        copy(rnd.choice(("SRC_shrub_02_a", "SRC_shrub_02_c")), (x, NORTH + WALL_T / 2 + rnd.uniform(0.5, 1.1), 0), rnd.uniform(0.7, 1.2),
             rnd.uniform(0, 6.28))
    for i in range(7):                                 # clay pots on and beside the stalls
        sx = -40 + i * 13
        if abs(sx - px) < 7:
            continue
        for k in range(3):
            copy("SRC_matka", (sx - 0.7 + k * 0.6, NORTH + WALL_T / 2 + 11.2 - 0.1, 0.8), rnd.uniform(1.1, 1.6), rnd.uniform(0, 6.28))
        copy("SRC_matka", (sx + 1.6, NORTH + WALL_T / 2 + 10.4, 0.0), 2.0, 0.0)
    zc.log("trees: %d placed, kit objects found: %s" % (n, sorted(got)))
    return got


def old_town(col, kit):
    """The old town round the temple: several hundred low flat-roofed houses out to about 230 m, with gaps for lanes,
    and light trees among them. The research describes narrow winding lanes with houses pressed against temples;
    the layout itself is MINE. Houses are linked copies of four small meshes; far trees are a decimated copy of the
    kit's broadleaf tree, so hundreds of them stay cheap."""
    m = mats()
    rnd = random.Random(23)
    protos = []
    for i, (wall, roof) in enumerate([(hm, m["roof_flat"] if j % 3 else m["thatch"]) for j, hm in enumerate(m["houses"])]):   # v2 colours
        bm = bmesh.new()
        for size, z, mi in (((1.0, 1.0, 1.0), 0.0, 0), ((1.08, 1.08, 0.08), 1.0, 1)):
            geom = bmesh.ops.create_cube(bm, size=1.0)
            for v in geom["verts"]:
                v.co.x *= size[0]; v.co.y *= size[1]; v.co.z = (v.co.z + 0.5) * size[2] + z
            for f in {f for v in geom["verts"] for f in v.link_faces}:
                f.material_index = mi
        me = bpy.data.meshes.new("LG town house %d" % i)
        bm.to_mesh(me); bm.free()
        me.materials.append(wall); me.materials.append(roof)
        ob = bpy.data.objects.new("LG town house proto %d" % i, me)
        col.objects.link(ob)
        ob.location = (0, 0, -500); ob.hide_render = True; ob.hide_viewport = True
        protos.append(ob)

    far_tree = None
    srcob = kit.get("SRC_tree_broadleaf")
    if srcob is not None:
        tmp = srcob.copy(); tmp.data = srcob.data.copy()
        col.objects.link(tmp)
        tmp.hide_viewport = False; tmp.hide_render = False
        mod = tmp.modifiers.new("dec", "DECIMATE"); mod.ratio = 0.12
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.name = "LG far tree"
        bpy.data.objects.remove(tmp, do_unlink=True)
        far_tree = bpy.data.objects.new("LG far tree proto", me)
        col.objects.link(far_tree)
        far_tree.location = (0, 0, -500); far_tree.hide_render = True; far_tree.hide_viewport = True

    hx, hy = WALL_X / 2.0 + 5.0, WALL_Y / 2.0 + 5.0

    def free(x, y, pad=0.0):
        if abs(x) < hx + pad and abs(y) < hy + pad:
            return False                                   # the compound
        if abs(x) < hx + 45 and NORTH - 1 < y < NORTH + 34:
            return False                                   # the lane, its stalls and its own row of houses
        if x > hx - 4 and abs(y) < 22 and x < hx + 60:
            return False                                   # the open forecourt before the east gate
        return x * x + y * y < 232 ** 2

    houses = trees = 0
    cell = 13.0
    gx = -234.0
    while gx < 234.0:
        gy = -234.0
        while gy < 234.0:
            x, y = gx + rnd.uniform(-3, 3), gy + rnd.uniform(-3, 3)
            lane = (int((gx + 234) / cell) % 6 == 5) or (int((gy + 234) / cell) % 7 == 6)      # leave cross lanes open
            if free(x, y, 4.0) and not lane and rnd.random() > 0.14:
                h = rnd.choice(protos).copy()
                col.objects.link(h)
                h.hide_render = False; h.hide_viewport = False
                h.location = (x, y, 0)
                h.scale = (rnd.uniform(6.5, 10.5), rnd.uniform(6.0, 9.5), rnd.uniform(3.0, 6.2))
                h.rotation_euler = (0, 0, rnd.choice((0.0, math.pi / 2)) + rnd.uniform(-0.12, 0.12))
                houses += 1
            elif far_tree is not None and free(x, y, 2.0) and rnd.random() > 0.35:
                t = far_tree.copy()
                col.objects.link(t)
                t.hide_render = False; t.hide_viewport = False
                t.location = (x, y, 0)
                sc = rnd.uniform(1.1, 1.9)
                t.scale = (sc, sc, sc)
                t.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
                trees += 1
            gy += cell
        gx += cell
    if far_tree is not None:                               # a looser belt of trees beyond the houses
        for i in range(700):                               # tree belts across the fields beyond the houses
            a = rnd.uniform(0, 6.283); r = 236 + (900 - 236) * rnd.random() ** 1.6
            t = far_tree.copy()
            col.objects.link(t)
            t.hide_render = False; t.hide_viewport = False
            t.location = (r * math.cos(a), r * math.sin(a), 0)
            sc = rnd.uniform(1.6, 2.8)
            t.scale = (sc, sc, sc)
            t.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
            trees += 1
    zc.log("old town: %d houses, %d light trees%s" % (houses, trees, "" if far_tree else " (no tree kit)"))
    return houses, trees


HORIZON = (0.80, 0.87, 0.95)
SKY_STRENGTH = 1.15


def ground_material():
    """Dry earth round the temple and town, crop fields beyond about 250 m (MINE: open fields read better than a bare
    plain from the air)."""
    m = ms.principled("LG Ground", "#8E7252", roughness=0.96)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    flat = nt.nodes.new("ShaderNodeVectorMath"); flat.operation = "MULTIPLY"; flat.inputs[1].default_value = (1, 1, 0)
    dist = nt.nodes.new("ShaderNodeVectorMath"); dist.operation = "LENGTH"
    nt.links.new(geo.outputs["Position"], flat.inputs[0]); nt.links.new(flat.outputs["Vector"], dist.inputs[0])
    far = nt.nodes.new("ShaderNodeMapRange")
    far.inputs["From Min"].default_value, far.inputs["From Max"].default_value = 220.0, 330.0
    nt.links.new(dist.outputs["Value"], far.inputs["Value"])
    cells = nt.nodes.new("ShaderNodeTexVoronoi"); cells.inputs["Scale"].default_value = 0.018
    nt.links.new(geo.outputs["Position"], cells.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp; cr.interpolation = "CONSTANT"
    cr.elements[0].position, cr.elements[0].color = 0.0, zc.hex_rgba("#6E7B3E")
    cr.elements[1].position, cr.elements[1].color = 0.25, zc.hex_rgba("#8C8452")
    for pos, hx in ((0.45, "#56702F"), (0.7, "#9A8A5C"), (0.85, "#617A35")):
        e = cr.elements.new(pos); e.color = zc.hex_rgba(hx)
    nt.links.new(cells.outputs["Color"], ramp.inputs["Fac"])
    grain = nt.nodes.new("ShaderNodeTexImage"); grain.image = look.ph_img("dry_ground_01", "diff")     # v2: CC0 dry earth, 4 m
    gsc = nt.nodes.new("ShaderNodeVectorMath"); gsc.operation = "MULTIPLY"; gsc.inputs[1].default_value = (0.25, 0.25, 0.0)
    nt.links.new(geo.outputs["Position"], gsc.inputs[0]); nt.links.new(gsc.outputs["Vector"], grain.inputs["Vector"])
    gb = nt.nodes.new("ShaderNodeBump"); gb.inputs["Strength"].default_value = 0.6; gb.inputs["Distance"].default_value = 0.03
    nt.links.new(grain.outputs["Color"], gb.inputs["Height"]); nt.links.new(gb.outputs["Normal"], p.inputs["Normal"])
    earth = nt.nodes.new("ShaderNodeMix"); earth.data_type = "RGBA"; earth.blend_type = "MULTIPLY"
    ea = [k for k in earth.inputs if k.enabled]
    ea[0].default_value = 1.0; ea[1].default_value = zc.hex_rgba("#E8C8A0")
    nt.links.new(grain.outputs["Color"], ea[2])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mi = [k for k in mix.inputs if k.enabled]
    nt.links.new(far.outputs["Result"], mi[0])
    nt.links.new([o for o in earth.outputs if o.enabled][0], mi[1])
    nt.links.new(ramp.outputs["Color"], mi[2])
    nt.links.new([o for o in mix.outputs if o.enabled][0], p.inputs["Base Color"])
    return m


def atmosphere(scene, start=30.0, depth=2000.0, strength=1.35):
    """Distance haze from the mist pass, mixed toward the sky's horizon colour. The sky itself is left out (its mist value
    is exactly 1), so its gradient survives. Blender 5.x compositor: a node group on the scene, using the shader-style
    Mix and Math nodes (the old Compositor Mix and Math nodes no longer exist)."""
    w = scene.world
    w.mist_settings.start, w.mist_settings.depth, w.mist_settings.falloff = start, depth, "QUADRATIC"
    for vl in scene.view_layers:
        vl.use_pass_mist = True
    ng = bpy.data.node_groups.new("LG Haze", "CompositorNodeTree")
    scene.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")
    out = ng.nodes.new("NodeGroupOutput")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    is_geo = ng.nodes.new("ShaderNodeMath"); is_geo.operation = "LESS_THAN"; is_geo.inputs[1].default_value = 0.9995
    amt = ng.nodes.new("ShaderNodeMath"); amt.operation = "MULTIPLY"; amt.inputs[1].default_value = strength; amt.use_clamp = True
    fac = ng.nodes.new("ShaderNodeMath"); fac.operation = "MULTIPLY"
    ng.links.new(rl.outputs["Mist"], is_geo.inputs[0]); ng.links.new(rl.outputs["Mist"], amt.inputs[0])
    ng.links.new(amt.outputs[0], fac.inputs[0]); ng.links.new(is_geo.outputs[0], fac.inputs[1])
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mi = [k for k in mix.inputs if k.enabled]
    ng.links.new(fac.outputs[0], mi[0]); ng.links.new(rl.outputs["Image"], mi[1])
    mi[2].default_value = (HORIZON[0] * SKY_STRENGTH, HORIZON[1] * SKY_STRENGTH, HORIZON[2] * SKY_STRENGTH, 1.0)
    res = [o for o in mix.outputs if o.enabled][0]
    ng.links.new(res, out.inputs[0])
    viewer = ng.nodes.new("CompositorNodeViewer"); ng.links.new(res, viewer.inputs[0])
    return ng


# ---------------------------------------------------------------- scene

def build():
    scene = zc.new_file()
    scene_setup.setup_shot("T1_EEVEE", 150, fps=30)
    col = zc.get_collection("SET")
    grounds(col)
    main = main_temple(col)
    wall = compound_wall(col)
    n = small_shrines(col, main)
    plat = viewing_platform(col)
    lane_dressing(col)
    kit = dress_trees(col, main)
    old_town(col, kit)
    # daylight: a warm sun and a sky-coloured world. These are MINE; the tutorials' flat-bright values suit a studio set.
    ls.sun("Sun", strength=4.0, angle_deg=2.0, color_hex="#FFF1D6", rotation_deg=(52, 0, 205))
    look.hdri_world(scene)                                       # v2: CC0 cloud sky (was a flat gradient)
    atmosphere(scene, start=70.0, depth=2600.0, strength=0.75)   # v2: lighter haze
    scene["lg_look_from"] = plat["look_from"]
    scene["lg_stair_foot"] = plat["stair_foot"]
    scene["lg_stair_top"] = plat["stair_top"]
    scene["lg_north_gate_x"] = wall["north_gate_x"]
    scene["lg_tower_x"] = main["x_tower"]
    zc.log("set built: %d shrines, %d objects" % (n - 1, len(scene.objects)))
    return scene, main, plat, wall


PREVIEWS = {
    # name: (camera location, look-at, lens)
    "aerial": ((95.0, 150.0, 85.0), (-10.0, 20.0, 12.0), 28.0),
    "lane": ((PLATFORM["x"] + 16.0, NORTH + 17.0, 1.7), (PLATFORM["x"] - 8.0, NORTH - 20.0, 16.0), 24.0),
    "from_platform": ((PLATFORM["x"], NORTH + 2.2, PLATFORM["h"] + 1.8), (-25.0, 0.0, 16.0), 24.0),
}


def main_cli(argv):
    if not argv:
        print(__doc__)
        return 1
    out = os.path.abspath(os.path.expanduser(argv[0]))
    scene, main, plat, wall = build()
    cam = cc.add_camera("Preview Cam", lens=28.0, clip=(0.1, 3000.0))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    zc.log("saved %s" % out)
    if "--preview" in argv:
        d = os.path.abspath(os.path.expanduser(argv[argv.index("--preview") + 1]))
        for name, (loc, look, lens) in PREVIEWS.items():
            cam.data.lens = lens
            cam.location = loc
            cc.aim(cam, look)
            zc.log("preview: %s" % rs.render_still(1, os.path.join(d, "set_%s.png" % name), scene, percentage=50))
    return 0


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    try:
        code = main_cli(args)
    except zc.ZDError as e:
        zc.log("ERROR: %s" % e)
        code = 2
    if code:
        sys.exit(code)
