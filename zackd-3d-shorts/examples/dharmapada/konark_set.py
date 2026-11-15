"""Konark Sun Temple as it stood c. 1250 CE (complete, on the night the crown went up), on the Bay of Bengal shore.

    blender -b --factory-startup --python konark_set.py -- out/set.blend [--preview DIR] [--pct 30]

Axes: X east (toward the sea), Y north, Z up. The temple faces east (sunrise over the sea).
Numbers marked R come from research/RESEARCH.md; MINE = chosen to look right against photographs and drawings.
"""
import math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import zd_compat as zc
import material_setup as ms
import world_kit as wk
import tkit
from tkit import box, lathe, ribbed_disc, rekha_tower, pidha_hall, obj_from_bm, loft, ratha_outline, ring_at

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv and not argv[0].startswith("--") else os.path.join(HERE, "out", "set.blend")
def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d

wk.set_assets(os.path.join(HERE, "ph"))
random.seed(1250)

# ---------------------------------------------------------------- measurements
PLAT_H = 4.0                 # MINE: chariot platform height (the 3 m wheels are carved on its sides)
DEULA_X, DEULA_BASE, DEULA_H = -20.0, 23.5, 70.0      # R: ~229 ft (70 m) main tower; base MINE
JAGA_X, JAGA_W, JAGA_H = 14.0, 30.0, 39.0             # R: jagamohana ~128 ft (39 m); ~100 ft square
PLAT_X0, PLAT_X1, PLAT_HW = -40.0, 34.0, 24.0         # MINE platform footprint
WHEEL_R = 1.5                                         # R: wheels ~3 m (9 ft 9 in) across; 24 wheels, 12 a side
NATA_X, NATA_W, NATA_H = 66.0, 20.0, 14.0             # MINE
SEA_Z_CALM, SEA_Z_STORM = -1.6, 0.6                   # MINE: storm surge brings the sea up to the steps
CROWN_Z = DEULA_H - 8.0                               # where the crowning stone sits (top of the spire neck)


def col(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in [x.name for x in (parent or bpy.context.scene.collection).children]:
        (parent or bpy.context.scene.collection).children.link(c)
    return c


# ---------------------------------------------------------------- materials
M = {}


def mats():
    if M:
        return M
    M.update(
        khond=wk.photo("K Khondalite", "large_sandstone_blocks", 3.2, "#B9A08A", grad=(0.0, DEULA_H, "#FFFFFF", "#7E746E"), bump=0.9),
        khond_dark=wk.photo("K Khondalite Dark", "large_sandstone_blocks_01", 2.6, "#8E7B6C", bump=0.9),
        carve=wk.photo("K Carved Band", "castle_wall_slates", 1.4, "#A8907A", bump=1.4),
        laterite=wk.photo("K Laterite", "red_sandstone_wall", 1.6, "#C8603E", sat=1.2, bump=0.9),
        chlorite=wk.photo("K Chlorite", "rock_wall_08", 1.4, "#5E5A55", bump=1.0),
        sand=wk.photo("K Beach Sand", "coast_sand_01", 5.0, "#E2CDAA", bump=0.6),
        wet=wk.photo("K Wet Sand", "damp_beach_sand_02", 4.0, "#9C8A72", bump=0.5, rough_add=-0.35),
        bamboo=ms.principled("K Bamboo", "#6E5530", roughness=0.8),
        rope=ms.principled("K Rope", "#8A6E44", roughness=0.9),
        thatch=wk.photo("K Thatch", "dry_ground_01", 1.2, "#C49A52", bump=1.2, sat=1.1),
        wood=ms.principled("K Wood", "#5A3A22", roughness=0.75),
        cloth_r=ms.principled("K Cloth Red", "#B0261C", roughness=0.85),
        cloth_s=ms.principled("K Cloth Saffron", "#E0761A", roughness=0.85),
        gold=ms.principled("K Gold", "#D9A53A", roughness=0.28, metallic=1.0),
    )
    M["fire"] = fire_material()
    return M


def fire_material():
    """Flame card: teardrop alpha from a spherical gradient squashed upward, licked by moving noise; white-yellow core to
    deep orange tips. Used on two crossed planes per flame (MINE)."""
    m = bpy.data.materials.new("K Fire")
    m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except AttributeError:
        pass
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.remove(N["Principled BSDF"])
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sep.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 3.5; nz.inputs["Detail"].default_value = 4
    nz.inputs["W"].driver_add("default_value").driver.expression = "frame*0.22"
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 0.6, 1.0)
    L.new(tc.outputs["UV"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    # wobble x with noise, stronger toward the tip
    wob = N.new("ShaderNodeMath"); wob.operation = "MULTIPLY_ADD"; wob.inputs[2].default_value = -0.5 * 0.35
    L.new(nz.outputs["Fac"], wob.inputs[0]); L.new(sep.outputs["Y"], wob.inputs[1])
    ux = N.new("ShaderNodeMath"); ux.operation = "SUBTRACT"; L.new(sep.outputs["X"], ux.inputs[0]); ux.inputs[1].default_value = 0.5
    ux2 = N.new("ShaderNodeMath"); ux2.operation = "SUBTRACT"; L.new(ux.outputs[0], ux2.inputs[0]); L.new(wob.outputs[0], ux2.inputs[1])
    # half-width of the teardrop at height y: wide at the base, sharp tip
    hw = N.new("ShaderNodeFloatCurve")
    cv = hw.mapping.curves[0]
    cv.points[0].location = (0.0, 0.15); cv.points[1].location = (1.0, 0.0)
    cv.points.new(0.18, 0.42); cv.points.new(0.5, 0.26)
    hw.mapping.update()
    L.new(sep.outputs["Y"], hw.inputs["Value"])
    ax = N.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"; L.new(ux2.outputs[0], ax.inputs[0])
    d = N.new("ShaderNodeMath"); d.operation = "DIVIDE"; L.new(ax.outputs[0], d.inputs[0]); L.new(hw.outputs[0], d.inputs[1])
    a = N.new("ShaderNodeMapRange"); a.inputs["From Min"].default_value, a.inputs["From Max"].default_value = 1.0, 0.45
    L.new(d.outputs[0], a.inputs["Value"])
    nb = N.new("ShaderNodeMapRange"); nb.inputs["From Min"].default_value, nb.inputs["From Max"].default_value = 0.25, 0.6
    L.new(nz.outputs["Fac"], nb.inputs["Value"])
    al = N.new("ShaderNodeMath"); al.operation = "MULTIPLY"; L.new(a.outputs["Result"], al.inputs[0]); L.new(nb.outputs["Result"], al.inputs[1])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (1.0, 0.85, 0.45, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.9, 0.18, 0.02, 1)
    L.new(sep.outputs["Y"], ramp.inputs["Fac"])
    em = N.new("ShaderNodeEmission"); L.new(ramp.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = 9.0
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(al.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs[0])
    return m


def flame_card_mesh():
    if "K Flame Card" in bpy.data.meshes:
        return bpy.data.meshes["K Flame Card"]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for rot in (0.0, math.pi / 2):
        ca, sa = math.cos(rot), math.sin(rot)
        vs = [bm.verts.new((x * ca * 0.5, x * sa * 0.5, z)) for x, z in ((-1, 0), (1, 0), (1, 1.6), (-1, 1.6))]
        f = bm.faces.new(vs)
        for l, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l[uv].uv = (u, v)
    me = bpy.data.meshes.new("K Flame Card")
    bm.to_mesh(me); bm.free()
    me.materials.append(mats()["fire"])
    return me


# ---------------------------------------------------------------- the chariot platform
def moulding_stack(name, x0, x1, hw, z0, z1, mat, c, bands=7):
    """Platform side as stacked moulded bands (alternating projection), the way Kalinga plinths read in silhouette."""
    parts = []
    h = (z1 - z0) / bands
    for i in range(bands):
        out = 0.35 if i % 2 == 0 else 0.0
        if i in (0, bands - 1):
            out = 0.6
        b = box("%s band %d" % (name, i), (x1 - x0 + 2 * out, 2 * hw + 2 * out, h * 0.98), ((x0 + x1) / 2, 0, z0 + i * h), mat, c)
        parts.append(b)
    return parts


def wheel_mesh():
    """One carved chariot wheel (R: 8 broad + 8 thin spokes, beaded rim, hub with axle pin) as a mesh in the XZ plane, facing -Y."""
    if "K Wheel" in bpy.data.meshes:
        return bpy.data.meshes["K Wheel"]
    bm = bmesh.new()
    R = WHEEL_R

    def ring(r0, r1, depth, seg=64, y0=0.0):
        vs = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            for r in (r0, r1):
                for y in (y0, y0 - depth):
                    vs.append(bm.verts.new((r * math.cos(a), y, r * math.sin(a))))
        for k in range(seg):
            i, j = 4 * k, 4 * ((k + 1) % seg)
            q = [(0, 2, 3, 1), (1, 3, 3, 1)]
            bm.faces.new((vs[i + 0], vs[j + 0], vs[j + 2], vs[i + 2]))   # inner
            bm.faces.new((vs[i + 1], vs[i + 3], vs[j + 3], vs[j + 1]))   # outer
            bm.faces.new((vs[i + 1], vs[j + 1], vs[j + 0], vs[i + 0]))   # back
            bm.faces.new((vs[i + 2], vs[j + 2], vs[j + 3], vs[i + 3]))   # front
    ring(R * 0.84, R, 0.42)                # rim
    ring(R * 0.80, R * 0.84, 0.30)         # inner lip
    ring(R * 0.18, R * 0.30, 0.55)         # hub ring
    # beads on the rim face
    for k in range(48):
        a = 2 * math.pi * k / 48
        ret = bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=0.055,
                                        matrix=Matrix.Translation((R * 0.92 * math.cos(a), -0.44, R * 0.92 * math.sin(a))))
    # spokes: 8 broad (with a carved medallion), 8 thin between
    for k in range(16):
        a = 2 * math.pi * k / 16 + math.pi / 16
        broad = k % 2 == 0
        w = 0.20 if broad else 0.08
        d = 0.34 if broad else 0.24
        L = R * 0.84 - R * 0.28
        mid = R * 0.28 + L / 2
        mat = Matrix.Translation((mid * math.cos(a), -d / 2, mid * math.sin(a))) @ Matrix.Rotation(-a, 4, "Y")
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat @ Matrix.Diagonal((L, d, w, 1.0)))
        if broad:
            mm = Matrix.Translation((mid * math.cos(a), -d - 0.02, mid * math.sin(a))) @ Matrix.Rotation(math.pi / 2, 4, "X")
            bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.17, radius2=0.12, depth=0.08, matrix=mm)
    # hub disc + axle pin
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=R * 0.19, radius2=R * 0.16, depth=0.5,
                          matrix=Matrix.Translation((0, -0.25, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.09, radius2=0.07, depth=0.5,
                          matrix=Matrix.Translation((0, -0.6, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("K Wheel")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    return me


def platform(c):
    m = mats()
    moulding_stack("K Platform", PLAT_X0, PLAT_X1, PLAT_HW, 0.0, PLAT_H, m["khond_dark"], c, bands=9)
    top = box("K Platform Top", (PLAT_X1 - PLAT_X0, 2 * PLAT_HW, 0.3), ((PLAT_X0 + PLAT_X1) / 2, 0, PLAT_H - 0.3), m["khond_dark"], c)
    me = wheel_mesh()
    if not me.materials:
        me.materials.append(m["khond"])
    xs = [PLAT_X0 + 4.0 + i * (PLAT_X1 - PLAT_X0 - 8.0) / 11 for i in range(12)]
    wheels = []
    for side in (-1, 1):
        for i, x in enumerate(xs):
            w = bpy.data.objects.new("K Wheel %s%02d" % ("S" if side < 0 else "N", i), me)
            c.objects.link(w)
            w.location = (x, side * (PLAT_HW + 0.95), WHEEL_R + 0.25)
            w.rotation_euler = (0, 0, 0 if side < 0 else math.pi)
            wheels.append(w)
    # east staircase (between the horses) up to the jagamohana door
    for k in range(14):
        box("K Step %d" % k, (0.8, 9.0, PLAT_H * (14 - k) / 14), (PLAT_X1 + 0.4 + k * 0.8, 0, 0), m["khond_dark"], c)
    return wheels


def horses(c):
    """Seven horses at the east steps (R: seven horses pull the Sun god's chariot). Poly Haven horse_statue_01 (CC0)
    re-materialled as weathered stone."""
    path = os.path.join(HERE, "ph", "models", "horse_statue_01", "horse_statue_01.gltf")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    src = meshes[0]
    for o in new:
        for cc in list(o.users_collection):
            cc.objects.unlink(o)
    # normalise: height 3.4 m, facing +X (east), feet on z 0
    bpy.context.view_layer.update()
    bb = [src.matrix_world @ Vector(v) for v in src.bound_box]
    h = max(v.z for v in bb) - min(v.z for v in bb)
    k = 3.4 / h
    stone = mats()["khond"]
    src.data.materials.clear()
    src.data.materials.append(stone)
    out = []
    spots = [(-1, 0), (-1, 1), (-1, 2), (1, 0), (1, 1), (1, 2), (1, 3)]
    for i, (side, j) in enumerate(spots):
        o = bpy.data.objects.new("K Horse %d" % i, src.data)
        c.objects.link(o)
        o.scale = (k, k, k)
        o.rotation_euler = src.rotation_euler.copy()
        o.rotation_euler.z += math.radians(-90 + side * 4)
        o.location = (PLAT_X1 + 3.0 + j * 3.4, side * (6.2 + (j % 2) * 0.6), 0.0)
        out.append(o)
    bpy.context.view_layer.update()
    for o in out:
        bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
        o.location.z -= min(v.z for v in bb)
    return out


# ---------------------------------------------------------------- temple bodies
def deula(c):
    m = mats()
    tower, parts = rekha_tower("K Deula", DEULA_BASE, DEULA_H - PLAT_H, m["khond"], c, crown=False)
    tower.location = (DEULA_X, 0, PLAT_H)
    half = DEULA_BASE / 2.0 * 0.9
    H = DEULA_H - PLAT_H
    for face in range(4):                        # anga-shikharas: stacked miniature spires up each face band
        ang = face * math.pi / 2.0
        for side in (-1, 1):
            for k in range(5):
                h = 7.0 * (0.85 ** k)
                zk = H * 0.30 + sum(7.0 * (0.85 ** j) for j in range(k)) * 1.0
                t = (zk - H * 0.30) / (H * 0.5)
                s = 1.0 - 0.56 * (max(t, 0.0) ** 2.1)
                lx, ly = side * half * 0.55 * s, (half * 1.02) * s
                mini, _ = rekha_tower("K mini %d%d%d" % (face, side, k), h * 0.42, h, m["khond"], c, detail=False)
                mini.parent = tower
                mini.location = (lx * math.cos(ang) - ly * math.sin(ang), lx * math.sin(ang) + ly * math.cos(ang), zk)
                mini.rotation_euler = (0, 0, ang)
    # spire neck stub, open on top: the crown is a separate group so it can be absent, hoisted and set
    neck_r = half * 0.40
    neck = lathe("K Deula Neck", [(neck_r, 0.0), (neck_r, 2.2)], m["khond"], 24, c)
    neck.location = (DEULA_X, 0, PLAT_H + H * 0.80)
    return tower, PLAT_H + H * 0.80 + 2.2


def crown(c, base_z):
    """The crowning stone(s): ribbed amalaka + cap + kalasa (pot). One parent empty 'K Crown' so it can be keyed."""
    m = mats()
    half = DEULA_BASE / 2.0 * 0.9
    H = DEULA_H - PLAT_H
    root = bpy.data.objects.new("K Crown", None)
    c.objects.link(root)
    root.location = (DEULA_X, 0, base_z)
    disc_h = H * 0.07
    a = ribbed_disc("K Crown Amalaka", half * 0.80, disc_h, 20, m["khond"], c)
    a.parent = root
    cap = lathe("K Crown Cap", [(half * 0.62, 0.0), (half * 0.55, H * 0.012), (half * 0.30, H * 0.03), (half * 0.12, H * 0.036)], m["khond"], 32, c)
    cap.parent = root; cap.location.z = disc_h
    pot_h = H * 0.06
    pot = lathe("K Crown Kalasa", [(half * 0.10, 0.0), (half * 0.26, pot_h * 0.25), (half * 0.30, pot_h * 0.5), (half * 0.20, pot_h * 0.78),
                                   (half * 0.07, pot_h * 0.88), (half * 0.11, pot_h * 0.95), (half * 0.02, pot_h)], m["gold"], 24, c)
    pot.parent = root; pot.location.z = disc_h + H * 0.034
    return root


def jagamohana(c):
    m = mats()
    body = pidha_hall("K Jagamohana", JAGA_W, JAGA_W, JAGA_H - PLAT_H, (6, 5, 4), m["khond"], c, wall_frac=0.33)
    body.location = (JAGA_X, 0, PLAT_H)
    # doorway on the east face with chlorite frame (R: the doors faced the sunrise)
    box("K Jaga Door", (0.6, 5.0, 8.0), (JAGA_X + JAGA_W / 2 + 0.05, 0, PLAT_H), m["chlorite"], c)
    box("K Jaga Door Dark", (0.65, 3.6, 6.6), (JAGA_X + JAGA_W / 2 + 0.1, 0, PLAT_H), ms.principled("K Void", "#050403", roughness=1.0), c)
    # musician statues on the terraces between the tiers: simple upright figures in silhouette
    fig = figure_mesh()
    for tier_z, inset in ((PLAT_H + (JAGA_H - PLAT_H) * 0.52, 0.80), (PLAT_H + (JAGA_H - PLAT_H) * 0.70, 0.62)):
        for face in range(4):
            ang = face * math.pi / 2
            for s in (-0.6, -0.2, 0.2, 0.6):
                lx, ly = s * JAGA_W / 2 * inset, JAGA_W / 2 * inset
                o = bpy.data.objects.new("K Musician", fig)
                c.objects.link(o)
                o.location = (JAGA_X + lx * math.cos(ang) - ly * math.sin(ang), lx * math.sin(ang) + ly * math.cos(ang), tier_z)
                o.rotation_euler = (0, 0, ang)
    return body


def figure_mesh():
    if "K Figure" in bpy.data.meshes:
        return bpy.data.meshes["K Figure"]
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.55, radius2=0.35, depth=1.6, matrix=Matrix.Translation((0, 0, 0.8)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.35, radius2=0.42, depth=1.0, matrix=Matrix.Translation((0, 0, 2.1)))
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.3, matrix=Matrix.Translation((0, 0, 2.9)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.12, radius2=0.12, depth=1.2,
                          matrix=Matrix.Translation((0.45, 0, 2.2)) @ Matrix.Rotation(0.5, 4, "Y"))   # drum / arm
    me = bpy.data.meshes.new("K Figure")
    bm.to_mesh(me); bm.free()
    me.materials.append(mats()["khond"])
    return me


def natamandira(c):
    m = mats()
    moulding_stack("K Nata Plinth", NATA_X - NATA_W / 2 - 2, NATA_X + NATA_W / 2 + 2, NATA_W / 2 + 2, 0, 4.0, m["carve"], c, bands=5)
    for i in range(6):
        for j in range(6):
            if 0 < i < 5 and 0 < j < 5:
                continue
            x = NATA_X - NATA_W / 2 + 1 + i * (NATA_W - 2) / 5
            y = -NATA_W / 2 + 1 + j * (NATA_W - 2) / 5
            box("K Nata Pillar", (1.0, 1.0, 7.0), (x, y, 4.0), m["khond"], c)
    roof = pidha_hall("K Nata Roof", NATA_W + 1, NATA_W + 1, NATA_H - 11.0 + 6.0, (3, 2), m["khond"], c, wall_frac=0.12)
    roof.location = (NATA_X, 0, 11.0)
    for k in range(10):
        box("K Nata Step %d" % k, (0.8, 6.0, 4.0 * (10 - k) / 10), (NATA_X + NATA_W / 2 + 2 + k * 0.8, 0, 0), m["khond_dark"], c)


# ---------------------------------------------------------------- construction: bamboo scaffold, hoist, ladders
def pole(name, a, b, r, mat, c):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.name = name
    for cc in list(o.users_collection):
        cc.objects.unlink(o)
    c.objects.link(o)
    o.data.materials.append(mat)
    return o


def scaffold(c, top_z):
    """Bamboo scaffold round the upper spire (MINE), lashed poles + ledgers + a ladder line on the north face, and a
    timber hoist at the top with ropes to the crown."""
    m = mats()
    H = DEULA_H - PLAT_H
    objs = []
    z0 = PLAT_H + H * 0.50
    for face in (1, 2):                            # north and west faces only: the ladder side and the hoist side
        ang = face * math.pi / 2
        ca, sa = math.cos(ang), math.sin(ang)
        for s in (-1.0, -0.5, 0.0, 0.5, 1.0):
            pts = []
            for k in range(9):
                z = z0 + (top_z - z0) * k / 8
                t = (z - PLAT_H - H * 0.30) / (H * 0.5)
                sc = 1.0 - 0.56 * (max(min(t, 1.0), 0.0) ** 2.1)
                half = DEULA_BASE / 2.0 * 0.9 * sc + 1.6
                lx, ly = s * half * 0.9, half
                pts.append(Vector((DEULA_X + lx * ca - ly * sa, lx * sa + ly * ca, z)))
            for p, q in zip(pts, pts[1:]):
                objs.append(pole("K Bamboo", p + Vector((random.uniform(-.1,.1),random.uniform(-.1,.1),0)), q, 0.09, m["bamboo"], c))
        # ledgers every 3 m
        z = z0
        while z < top_z:
            t = (z - PLAT_H - H * 0.30) / (H * 0.5)
            sc = 1.0 - 0.56 * (max(min(t, 1.0), 0.0) ** 2.1)
            half = DEULA_BASE / 2.0 * 0.9 * sc + 1.6
            a = Vector((DEULA_X + (-half) * ca - half * sa, -half * sa + half * ca, z))
            b = Vector((DEULA_X + half * ca - half * sa, half * sa + half * ca, z))
            objs.append(pole("K Bamboo Ledger", a, b, 0.06, m["bamboo"], c))
            # plank deck on every other ledger
            if int(z) % 6 < 3:
                d = box("K Plank", ((b - a).length * 0.9, 0.9, 0.06), ((a + b) / 2) + Vector((0, 0, 0.05)), m["wood"], c)
                d.rotation_euler = (0, 0, ang)
                d.location += Vector((-sa, ca, 0)) * 0.3
                objs.append(d)
            z += 3.0
    # hoist (MINE): two raking timbers + a cross beam over the neck, with a pulley rope down to the crown
    hz = top_z + 9.0
    for s in (-1, 1):
        objs.append(pole("K Hoist Leg", (DEULA_X - 8, s * 6, top_z - 6), (DEULA_X, s * 1.0, hz), 0.22, m["wood"], c))
    objs.append(pole("K Hoist Beam", (DEULA_X, -1.4, hz), (DEULA_X, 1.4, hz), 0.24, m["wood"], c))
    return objs


# ---------------------------------------------------------------- ground, shore, camp
def terrain(c):
    """Beach and dunes: one grid, sand rising inland, sloping to the sea in the east (MINE). Shoreline at the calm sea
    level sits about x = 95; the storm surge brings it to about x = 45."""
    m = mats()
    bm = bmesh.new()
    N = 120
    S = 900.0
    verts = {}
    for i in range(N + 1):
        for j in range(N + 1):
            x = -S / 2 + S * i / N + 150
            y = -S / 2 + S * j / N
            # inland dune height, beach slope to the east
            zb = 0.0 if x < 40 else -(x - 40) * 0.045
            zb = max(zb, -14.0)
            if x < -150:
                zb += 2.5 * (0.5 + 0.5 * math.sin(y * 0.03 + x * 0.02))
            verts[i, j] = bm.verts.new((x, y, zb))
    for i in range(N):
        for j in range(N):
            bm.faces.new((verts[i, j], verts[i + 1, j], verts[i + 1, j + 1], verts[i, j + 1]))
    g = obj_from_bm("K Beach", bm, m["sand"], smooth=True, collection=c)
    g.visible_shadow = False
    sub = g.modifiers.new("sub", "SUBSURF"); sub.levels = 0; sub.render_levels = 1
    # flat paved court round the temple
    box("K Court", (110, 110, 0.2), (-5, 0, -0.18), m["khond_dark"], c)
    return g


def hut(c, x, y, rot, s=1.0):
    m = mats()
    w, d, h = 5.0 * s, 4.0 * s, 2.4 * s
    body = box("K Hut", (w, d, h), (x, y, 0), m["laterite"], c)
    body.rotation_euler.z = rot
    bm = bmesh.new()
    ov = 0.8
    v = [bm.verts.new(p) for p in ((-w / 2 - ov, -d / 2 - ov, 0), (w / 2 + ov, -d / 2 - ov, 0), (w / 2 + ov, d / 2 + ov, 0),
                                    (-w / 2 - ov, d / 2 + ov, 0), (-w * 0.25, 0, 2.0 * s), (w * 0.25, 0, 2.0 * s))]
    bm.faces.new((v[0], v[1], v[5], v[4])); bm.faces.new((v[2], v[3], v[4], v[5]))
    bm.faces.new((v[1], v[2], v[5])); bm.faces.new((v[3], v[0], v[4]))
    roof = obj_from_bm("K Hut Roof", bm, m["thatch"], collection=c)
    roof.parent = body
    roof.location = (0, 0, h)
    return body


def fire(c, x, y, z=0.0, size=1.0, name="K Fire"):
    m = mats()
    f = bpy.data.objects.new(name, flame_card_mesh())
    c.objects.link(f)
    f.location = (x, y, z - 0.1 * size)
    f.scale = (size, size, size)
    f.rotation_euler.z = random.uniform(0, 1.5)
    f.visible_shadow = False
    ld = bpy.data.lights.new(name + " Light", "POINT")
    ld.energy = 2500 * size
    ld.color = (1.0, 0.48, 0.16)
    ld.shadow_soft_size = 0.35
    lo = bpy.data.objects.new(name + " Light", ld)
    c.objects.link(lo)
    lo.location = (x, y, z + 1.4 * size)
    d = ld.driver_add("energy").driver
    d.expression = "%.0f*(0.82+0.18*sin(frame*1.7+%.2f)*sin(frame*0.63))" % (2500 * size, x)
    return f, lo


def torch_pole(c, x, y, z=0.0, h=3.2):
    m = mats()
    pole("K Torch Pole", (x, y, z), (x, y, z + h), 0.06, m["wood"], c)
    return fire(c, x, y, z + h, 0.45, "K Torch")


def camp(c):
    """Artisans' camp south-west of the temple (MINE): huts, fires, stone blocks, a carving yard."""
    m = mats()
    rnd = random.Random(7)
    for i in range(26):
        a = rnd.uniform(-2.6, -0.9)
        r = rnd.uniform(70, 150)
        hut(c, -10 + r * math.cos(a), r * math.sin(a), rnd.uniform(0, 3.1), rnd.uniform(0.85, 1.2))
    for i in range(9):
        a = rnd.uniform(-2.6, -0.9)
        r = rnd.uniform(60, 120)
        fire(c, -10 + r * math.cos(a), r * math.sin(a), 0, rnd.uniform(0.8, 1.3), "K Campfire")
    # cut stone blocks in rows (the stone yard)
    for i in range(60):
        x = rnd.uniform(-75, -45); y = rnd.uniform(-45, 45)
        b = box("K Block", (rnd.uniform(1.0, 2.4), rnd.uniform(0.8, 1.4), rnd.uniform(0.6, 1.1)), (x, y, 0), m["khond"], c)
        b.rotation_euler.z = rnd.uniform(-0.2, 0.2)
    return
    # (procedural-temple version) torches round the platform edge
    for x in (PLAT_X0 - 2, -10, 10, PLAT_X1 + 1):
        for s in (-1, 1):
            torch_pole(c, x, s * (PLAT_HW + 4.5))
    for k in (0, 1):
        torch_pole(c, PLAT_X1 + 12.5, (k * 2 - 1) * 5.0)
    # fire bowls on the platform deck (MINE): warm key light on the tower and hall walls through the night work
    for x, y in ((DEULA_X - 15, -19), (DEULA_X - 15, 19), (DEULA_X + 15, -19), (DEULA_X + 15, 19), (JAGA_X + 18, -19), (JAGA_X + 18, 19)):
        lathe("K Fire Bowl", [(0.2, 0.0), (0.5, 0.6), (0.9, 0.9), (0.95, 1.0)], m["khond_dark"], 16, c).location = (x, y, PLAT_H)
        fire(c, x, y, PLAT_H + 0.9, 2.4, "K Bowl Fire")


def trees(c):
    """Palms and casuarinas behind the beach (BlenderKit palms exported for the cyclone short, GLB)."""
    kit = "/Volumes/Learning/KevitChannel2DAnimation/elephants-bees/public/cyclone/kit"
    srcs = []
    for f in ("palm_b.glb", "palm_bent.glb"):
        p = os.path.join(kit, f)
        if not os.path.isfile(p):
            continue
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        new = [o for o in bpy.data.objects if o not in before]
        holder = bpy.data.collections.new("K src " + f)
        for o in new:
            for cc in list(o.users_collection):
                cc.objects.unlink(o)
            holder.objects.link(o)
        srcs.append(holder)
    if not srcs:
        return
    rnd = random.Random(11)
    n = 0
    for i in range(160):
        x = rnd.uniform(-260, 40); y = rnd.uniform(-300, 300)
        if abs(y) < 75 and -110 < x < 90:
            continue
        inst = bpy.data.objects.new("K Palm", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = srcs[i % len(srcs)]
        s = rnd.uniform(2.2, 3.4)
        inst.scale = (s, s, s)
        inst.rotation_euler.z = rnd.uniform(0, 6.28)
        inst.location = (x, y, 0)
        c.objects.link(inst)
        n += 1
    print("palms", n)


def boats(c):
    p = "/Volumes/Learning/KevitChannel2DAnimation/elephants-bees/public/cyclone/kit/boat.glb"
    if not os.path.isfile(p):
        return
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    holder = bpy.data.collections.new("K src boat")
    for o in new:
        for cc in list(o.users_collection):
            cc.objects.unlink(o)
        holder.objects.link(o)
    for i, (x, y, r) in enumerate(((58, -70, 0.4), (62, -78, 0.1), (55, 82, -0.3), (64, 90, 0.2))):
        inst = bpy.data.objects.new("K Boat", None)
        inst.instance_type = "COLLECTION"; inst.instance_collection = holder
        inst.location = (x, y, -(x - 40) * 0.045 + 0.1); inst.rotation_euler.z = r; inst.scale = (1.6, 1.6, 1.6)
        c.objects.link(inst)


# ---------------------------------------------------------------- sea (FFT ocean, R&D in rnd/sea_test.py)
def sea(c):
    """Bay of Bengal: Ocean modifier (JONSWAP spectrum, foam), keyed level SEA_Z_* via the object's Z."""
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0))
    s = bpy.context.object
    s.name = "K Sea"
    for cc in list(s.users_collection):
        cc.objects.unlink(s)
    c.objects.link(s)
    om = s.modifiers.new("Ocean", "OCEAN")
    om.geometry_mode = "GENERATE"
    om.spectrum = "JONSWAP"
    om.resolution = 16
    om.viewport_resolution = 6
    om.spatial_size = 140
    om.repeat_x, om.repeat_y = 5, 7
    om.wave_scale = 3.2
    om.wave_scale_min = 0.01
    om.choppiness = 1.9
    om.wind_velocity = 30
    om.wave_alignment = 0.4
    om.wave_direction = math.radians(180)        # wind and swell from the sea (east) onto the shore
    om.depth = 60
    om.use_normals = True
    om.use_foam = True
    om.foam_coverage = 0.45
    om.foam_layer_name = "foam"
    om.random_seed = 7
    d = om.driver_add("time").driver
    d.expression = "frame/30*1.1"
    ch = s.modifiers.new("Chop", "OCEAN")              # short wind chop riding on the swell (MINE)
    ch.geometry_mode = "DISPLACE"
    ch.spectrum = "PHILLIPS"
    ch.resolution = 14
    ch.viewport_resolution = 5
    ch.spatial_size = 22
    ch.wave_scale = 0.55
    ch.choppiness = 1.6
    ch.wind_velocity = 14
    ch.wave_alignment = 0.2
    ch.wave_direction = math.radians(165)
    ch.use_normals = True
    ch.use_foam = True
    ch.foam_coverage = 0.35
    ch.foam_layer_name = "foam2"
    ch.random_seed = 21
    ch.driver_add("time").driver.expression = "frame/30*1.4"
    s.location = (40.0 + om.spatial_size / 2, -om.spatial_size * om.repeat_y / 2 + om.spatial_size / 2, SEA_Z_STORM)
    s.data.polygons.foreach_set("use_smooth", [True] * len(s.data.polygons))
    shore_gn(s)
    s.data.materials.append(sea_material())
    far = box("K Far Sea", (40000, 40000, 0.1), (20000 + 40 + om.spatial_size * om.repeat_x - 20, 0, SEA_Z_STORM - 0.6),
              bpy.data.materials["K Storm Sea"], c)
    far.visible_shadow = False
    return s


def shore_gn(s):
    """After the Ocean modifier: waves flatten toward the shoreline and the surface dives under the sand west of it,
    so the beach makes a clean, moving shoreline. Input 'Shore X' (world x) is driven from Storm Ctl 'calm'
    (storm surge at the horses' steps .. calm sea down the beach) by the shot file."""
    gn = bpy.data.node_groups.new("Shore GN", "GeometryNodeTree")
    gn.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    sx = gn.interface.new_socket("Shore X", in_out="INPUT", socket_type="NodeSocketFloat")
    sx.default_value = 46.0
    gn.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    g, L = gn.nodes, gn.links
    gi, go = g.new("NodeGroupInput"), g.new("NodeGroupOutput")
    pos = g.new("GeometryNodeInputPosition")
    sep = g.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sep.inputs[0])
    wx = g.new("ShaderNodeMath"); wx.operation = "ADD"; wx.inputs[1].default_value = s.location.x
    L.new(sep.outputs["X"], wx.inputs[0])
    damp = g.new("ShaderNodeMapRange"); damp.clamp = True
    damp.inputs["To Min"].default_value, damp.inputs["To Max"].default_value = 0.3, 1.0
    L.new(wx.outputs[0], damp.inputs["Value"]); L.new(gi.outputs["Shore X"], damp.inputs["From Min"])
    far = g.new("ShaderNodeMath"); far.operation = "ADD"; far.inputs[1].default_value = 40.0
    L.new(gi.outputs["Shore X"], far.inputs[0]); L.new(far.outputs[0], damp.inputs["From Max"])
    dz = g.new("ShaderNodeMath"); dz.operation = "MULTIPLY"; L.new(sep.outputs["Z"], dz.inputs[0]); L.new(damp.outputs[0], dz.inputs[1])
    dive = g.new("ShaderNodeMapRange"); dive.clamp = True; dive.interpolation_type = "SMOOTHSTEP"
    dive.inputs["To Min"].default_value, dive.inputs["To Max"].default_value = -9.0, 0.0
    lo = g.new("ShaderNodeMath"); lo.operation = "SUBTRACT"; lo.inputs[1].default_value = 12.0
    L.new(gi.outputs["Shore X"], lo.inputs[0])
    L.new(wx.outputs[0], dive.inputs["Value"]); L.new(lo.outputs[0], dive.inputs["From Min"]); L.new(gi.outputs["Shore X"], dive.inputs["From Max"])
    z2 = g.new("ShaderNodeMath"); z2.operation = "ADD"; L.new(dz.outputs[0], z2.inputs[0]); L.new(dive.outputs["Result"], z2.inputs[1])
    comb = g.new("ShaderNodeCombineXYZ")
    L.new(sep.outputs["X"], comb.inputs["X"]); L.new(sep.outputs["Y"], comb.inputs["Y"]); L.new(z2.outputs[0], comb.inputs["Z"])
    sp = g.new("GeometryNodeSetPosition")
    L.new(gi.outputs["Geometry"], sp.inputs["Geometry"]); L.new(comb.outputs[0], sp.inputs["Position"])
    L.new(sp.outputs[0], go.inputs[0])
    m = s.modifiers.new("Shore", "NODES"); m.node_group = gn
    return m


def sea_material():
    def lin(h):
        return tuple(zc.hex_rgba(h))
    wm = bpy.data.materials.new("K Storm Sea")
    wm.use_nodes = True
    nt = wm.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    bsdf.inputs["IOR"].default_value = 1.333
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    tc = N.new("ShaderNodeTexCoord")
    osep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], osep.inputs[0])
    hmap = N.new("ShaderNodeMapRange")
    hmap.inputs["From Min"].default_value, hmap.inputs["From Max"].default_value = -1.4, 2.4
    L.new(osep.outputs["Z"], hmap.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = lin("#02090D")
    ramp.color_ramp.elements[1].color = lin("#1C6A6C")
    L.new(hmap.outputs["Result"], ramp.inputs["Fac"])
    fa0 = N.new("ShaderNodeAttribute"); fa0.attribute_type = "GEOMETRY"; fa0.attribute_name = "foam"
    fb = N.new("ShaderNodeAttribute"); fb.attribute_type = "GEOMETRY"; fb.attribute_name = "foam2"
    fa = N.new("ShaderNodeMath"); fa.operation = "MAXIMUM"
    L.new(fa0.outputs["Fac"], fa.inputs[0]); L.new(fb.outputs["Fac"], fa.inputs[1])
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 0.35; noise.inputs["Detail"].default_value = 10
    L.new(geo.outputs["Position"], noise.inputs["Vector"])
    fmul = N.new("ShaderNodeMath"); fmul.operation = "MULTIPLY"
    L.new(fa.outputs[0], fmul.inputs[0]); L.new(noise.outputs["Fac"], fmul.inputs[1])
    # shore break: a foam band where the water meets the beach (beach z = -(x-40)*0.045), widened by noise
    beach = N.new("ShaderNodeMath"); beach.operation = "MULTIPLY_ADD"
    L.new(sep.outputs["X"], beach.inputs[0]); beach.inputs[1].default_value = -0.045; beach.inputs[2].default_value = 1.8
    depth = N.new("ShaderNodeMath"); depth.operation = "SUBTRACT"
    L.new(sep.outputs["Z"], depth.inputs[0]); L.new(beach.outputs[0], depth.inputs[1])
    shore = N.new("ShaderNodeMapRange"); shore.inputs["From Min"].default_value, shore.inputs["From Max"].default_value = 0.9, 0.05
    L.new(depth.outputs[0], shore.inputs["Value"])
    sn = N.new("ShaderNodeTexNoise"); sn.inputs["Scale"].default_value = 1.2; sn.inputs["Detail"].default_value = 8
    L.new(geo.outputs["Position"], sn.inputs["Vector"])
    sh2 = N.new("ShaderNodeMath"); sh2.operation = "MULTIPLY"
    L.new(shore.outputs["Result"], sh2.inputs[0]); L.new(sn.outputs["Fac"], sh2.inputs[1])
    fsum = N.new("ShaderNodeMath"); fsum.operation = "MAXIMUM"
    L.new(fmul.outputs[0], fsum.inputs[0]); L.new(sh2.outputs[0], fsum.inputs[1])
    fmr = N.new("ShaderNodeMapRange")
    fmr.inputs["From Min"].default_value, fmr.inputs["From Max"].default_value = 0.30, 0.55
    L.new(fsum.outputs[0], fmr.inputs["Value"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(fmr.outputs["Result"], mix.inputs[0]); L.new(ramp.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = lin("#D2DEE2")
    L.new(mix.outputs[2], bsdf.inputs["Base Color"])
    rmix = N.new("ShaderNodeMapRange")
    rmix.inputs["To Min"].default_value, rmix.inputs["To Max"].default_value = 0.05, 0.8
    L.new(fmr.outputs["Result"], rmix.inputs["Value"])
    L.new(rmix.outputs["Result"], bsdf.inputs["Roughness"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.3
    wn = N.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 2.2; wn.inputs["Detail"].default_value = 8
    L.new(geo.outputs["Position"], wn.inputs["Vector"])
    L.new(wn.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return wm


# ---------------------------------------------------------------- Meshy temple (user 2026-11-15: "generate the suntemple from Meshy")
MESHY_GLB = os.path.expanduser("~/dharmapada-short/meshy/konark_meshy.glb")
T_SCALE = 28.0                     # MINE: 1.088-unit model -> 30.5 m tall, 53 m long; its wheels come out ~6 m (the reference draws them big)
T_GROUND = -0.536                  # model units: ground level (probe.py)
T_TOP = 0.552
CROWN_CUT = 0.075                  # model units below the top: the amla cap + kalasa come off as the crown (~2.1 m)
DOME_Y = 0.457                     # model y of the dome axis (-> world x after the turn)
T_DECK = (0.2) * T_SCALE           # platform deck ~0.2 units above ground = 5.6 m


def mx(model_y):
    """model y -> world x after the +90 deg turn (stairs at model -y face east, +x)."""
    return -model_y * T_SCALE


MESHY = dict(top=(T_TOP - T_GROUND) * T_SCALE, dome_x=mx(DOME_Y), deck=T_DECK, stair_x=mx(-0.95), x0=mx(0.95), hw=0.59 * T_SCALE)


def meshy_temple(c, crown_col):
    import numpy as np
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=MESHY_GLB)
    new = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in new if o.type == "MESH"][0]
    for o in new:
        for cc in list(o.users_collection):
            cc.objects.unlink(o)
    c.objects.link(ob)
    for o in new:
        if o is not ob:
            bpy.data.objects.remove(o)
    ob.name = "K Temple Meshy"
    bpy.context.view_layer.update()
    M = Matrix.Translation((0, 0, -T_GROUND * T_SCALE)) @ Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Scale(T_SCALE, 4) @ ob.matrix_world
    ob.parent = None
    ob.matrix_world = Matrix.Identity(4)
    ob.data.transform(M)
    ob.data.update()
    # split the crown: every face whose lowest vertex is above the cut
    cut = (T_TOP - CROWN_CUT - T_GROUND) * T_SCALE
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    crown_faces = [f for f in bm.faces if min(v.co.z for v in f.verts) > cut]
    cbm = bmesh.new()
    vmap = {}
    uv_src = bm.loops.layers.uv.active
    uv_dst = cbm.loops.layers.uv.new("UVMap") if uv_src else None
    for f in crown_faces:
        vs = []
        for v in f.verts:
            if v not in vmap:
                vmap[v] = cbm.verts.new(v.co)
            vs.append(vmap[v])
        try:
            nf = cbm.faces.new(vs)
        except ValueError:
            continue
        if uv_src:
            for l_new, l_old in zip(nf.loops, f.loops):
                l_new[uv_dst].uv = l_old[uv_src].uv
    bmesh.ops.delete(bm, geom=crown_faces, context="FACES_ONLY")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(me); bm.free()
    root_at = Vector((MESHY["dome_x"], 0.0, cut))
    for v in cbm.verts:
        v.co -= root_at                      # crown mesh local to its root, so keying the root moves it cleanly
    cme = bpy.data.meshes.new("K Crown Mesh")
    cbm.to_mesh(cme); cbm.free()
    for mat in me.materials:
        cme.materials.append(mat)
    for p in cme.polygons:
        p.use_smooth = True
    croot = bpy.data.objects.new("K Crown", None)
    crown_col.objects.link(croot)
    croot.location = (MESHY["dome_x"], 0.0, cut)
    cob = bpy.data.objects.new("K Crown Mesh", cme)
    crown_col.objects.link(cob)
    cob.parent = croot
    # cap the opening left on the dome top, so the bare neck reads as unfinished stone, not a hole
    bpy.context.view_layer.update()
    ring = [v.co for v in me.vertices if abs(v.co.z - cut) < 0.5 and (Vector((v.co.x, v.co.y)) - Vector((MESHY["dome_x"], 0))).length < 4.0]
    r = max(((Vector((p.x, p.y)) - Vector((MESHY["dome_x"], 0))).length for p in ring), default=2.4)
    cap = lathe("K Neck Cap", [(r * 0.98, -0.6), (r * 0.98, 0.05), (r * 0.6, 0.12), (0.01, 0.14)], m_cap(), 32, c)
    cap.location = (MESHY["dome_x"], 0.0, cut)
    # material: keep Meshy's base colour, roughen it like weathered khondalite, a touch warmer
    for mat in me.materials:
        nt = mat.node_tree
        pr = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
        if pr:
            pr[0].inputs["Specular IOR Level"].default_value = 0.3
    print("MESHY temple: %d faces, crown %d faces, cut z %.2f, top %.2f" % (len(me.polygons), len(cme.polygons), cut, MESHY["top"]))
    return ob, croot, cut


def m_cap():
    return mats()["khond_dark"]


def scaffold_meshy(c, cut):
    """Bamboo scaffold stepped round the porch's top tiers (north and west faces), and a timber hoist over the crown."""
    m = mats()
    cx = MESHY["dome_x"]
    steps = [(MESHY["deck"] + 6.0, 13.5), (17.0, 11.0), (21.0, 9.0), (24.5, 7.2), (cut + 0.3, 4.6)]   # (z, half width) MINE from probe.py
    objs = []
    for (z0, h0), (z1, h1) in zip(steps, steps[1:]):
        for face in (1, 2):
            ang = face * math.pi / 2
            ca, sa = math.cos(ang), math.sin(ang)
            for s in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0):
                for (za, ha), (zb, hb) in (((z0, h0), (z1, h0)),):
                    pa = Vector((cx + s * ha * ca - ha * sa, s * ha * sa + ha * ca, za))
                    pb = Vector((cx + s * ha * ca - ha * sa, s * ha * sa + ha * ca, zb))
                    objs.append(pole("K Bamboo", pa + Vector((random.uniform(-.08, .08), random.uniform(-.08, .08), 0)), pb, 0.08, m["bamboo"], c))
            for zz in (z0 + 0.1, (z0 + z1) / 2, z1 - 0.1):
                a = Vector((cx - h0 * ca - h0 * sa, -h0 * sa + h0 * ca, zz))
                b = Vector((cx + h0 * ca - h0 * sa, h0 * sa + h0 * ca, zz))
                objs.append(pole("K Bamboo Ledger", a, b, 0.065, m["bamboo"], c))
            d = box("K Plank", (2 * h0 * 0.95, 1.0, 0.07), Vector((cx, 0, z1 - 0.05)) + Vector((-sa, ca, 0)) * (h0 - 0.4), m["wood"], c)
            d.rotation_euler = (0, 0, ang)
            objs.append(d)
    # lashed ladders between levels on the north face
    for (z0, h0), (z1, h1) in zip(steps, steps[1:]):
        x = cx - h0 * 0.3
        for side in (-0.35, 0.35):
            objs.append(pole("K Ladder Rail", (x + side, h0 + 0.3, z0), (x + side, h1 + 0.3, z1 + 0.6), 0.05, m["bamboo"], c))
        n = int((z1 - z0) / 0.35)
        for k in range(1, n):
            t = k / n
            y = h0 + 0.3 + (h1 - h0) * t
            objs.append(pole("K Ladder Rung", (x - 0.35, y, z0 + (z1 + 0.6 - z0) * t), (x + 0.35, y, z0 + (z1 + 0.6 - z0) * t), 0.03, m["bamboo"], c))
    # timber hoist: two raking legs from the west ledge to an apex above the crown, a cross beam and a rope down
    hz = cut + 7.5
    for s in (-1, 1):
        objs.append(pole("K Hoist Leg", (cx - 8.5, s * 5.0, 21.0), (cx - 0.6, s * 0.9, hz), 0.2, m["wood"], c))
    objs.append(pole("K Hoist Beam", (cx - 0.6, -1.2, hz), (cx - 0.6, 1.2, hz), 0.22, m["wood"], c))
    return objs


def meshy_dressing(c):
    """Torches and fire bowls placed for the Meshy temple's footprint."""
    m = mats()
    deck = MESHY["deck"]
    for x in (-22.0, -2.0, 16.0):
        for y in (-13.5, 13.5):
            lathe("K Fire Bowl", [(0.2, 0.0), (0.5, 0.6), (0.9, 0.9), (0.95, 1.0)], m["khond_dark"], 16, c).location = (x, y, deck)
            fire(c, x, y, deck + 0.9, 2.4, "K Bowl Fire")
    for x in (-32.0, -12.0, 8.0, 28.0):
        for y in (-21.0, 21.0):
            torch_pole(c, x, y)
    for y in (-7.0, 7.0):
        torch_pole(c, MESHY["stair_x"] + 3.0, y)


# ---------------------------------------------------------------- build
def build():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    T = col("TEMPLE"); W = col("WHEELS"); HO = col("HORSES"); SC = col("SCAFFOLD"); CR = col("CROWN")
    G = col("GROUND"); CA = col("CAMP"); TR = col("TREES"); SE = col("SEA")
    mats()
    temple, croot, neck_top = meshy_temple(T, CR)
    scaffold_meshy(SC, neck_top)
    meshy_dressing(CA)
    terrain(G)
    camp(CA)
    trees(TR)
    boats(G)
    sea(SE)
    sc["neck_top"] = neck_top
    print("NECK TOP %.2f" % neck_top)
    return sc


def preview(sc, outdir, pct):
    """Quick look stills under a plain dusk light (the night/storm rig lives in the shot file)."""
    import lighting_setup as ls
    os.makedirs(outdir, exist_ok=True)
    zc.set_engine(sc, "EEVEE")
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 2560, pct
    sc.eevee.taa_render_samples = 16
    w = bpy.data.worlds.new("Preview Sky"); w.use_nodes = True; sc.world = w
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.35, 0.42, 0.55, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
    sd = bpy.data.lights.new("Preview Sun", "SUN"); sd.energy = 3.0; sd.angle = math.radians(3)
    so = bpy.data.objects.new("Preview Sun", sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(120))
    cd = bpy.data.cameras.new("PCam"); cam = bpy.data.objects.new("PCam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.clip_end = 20000
    views = {"aerial_se": ((130, -120, 80), (0, 0, 14), 24), "low_east": ((80, -18, 2.5), (0, 0, 16), 22),
             "wheel": ((8, -30, 2.0), (2, -17, 3.5), 30), "top": ((MESHY["dome_x"] + 14, -12, 33), (MESHY["dome_x"], 0, 28), 28)}
    for name, (loc, look, lens) in views.items():
        cam.location = loc
        d = Vector(look) - Vector(loc)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cd.lens = lens
        sc.render.filepath = os.path.join(outdir, name + ".jpg")
        sc.render.image_settings.file_format = "JPEG"
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    sc = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    if opt("--preview"):
        preview(sc, opt("--preview"), int(opt("--pct", "30")))
    print("SET DONE")
