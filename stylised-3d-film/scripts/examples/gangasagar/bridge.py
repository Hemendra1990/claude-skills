# bridge.py - BRIDGE CONSTRUCTION + RAIL SURVEY props for the Gangasagar stylised world (Blender 5.2).
# Run:  Blender -b --factory-startup --python bridge.py -- all          (build_all + save bridge.blend)
#       Blender -b --factory-startup --python bridge.py -- prev <names>  (previews: foundation crane pier span theo kit line)
# Conventions (BRIEF.md): metres, Z up, FRONT = +Y, origin at centre on ground / waterline, moving parts separate
# objects with origins at their pivots, attach points as custom properties on the root empty.
# Bridge axis = Y: piers sit at y = k * SPAN, a span's origin sits midway between two piers (y = k * SPAN + SPAN / 2).
import sys, math, os
sys.path.insert(0, "/Users/hemendra/gangasagar-short/world")
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import wkit as W

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "out")

SPAN = 45.0            # pier-to-pier spacing (m)
PIER_CAP_TOP = 14.6    # top of pier cap above the waterline
BEARING_Z = 14.95      # top of bearings = underside of every span


# ---------------------------------------------------------------- materials
def M(key):
    t = {
        "granite": ("#36312f", 0.16, 0.0, 0.06, 9.0),
        "granite_carve": ("#625a55", 0.55, 0.0, 0.05, 6.0),
        "plinth": ("#cdb898", 0.72, 0.0, 0.06, 2.0),
        "carpet": ("#8c3a30", 0.95, 0.0, 0.10, 4.0),
        "carpet_b": ("#c39a4c", 0.9, 0.0, 0.06, 4.0),
        "marigold_o": ("#e27a22", 0.75, 0.0, 0.10, 20.0),
        "marigold_y": ("#e8b231", 0.75, 0.0, 0.10, 20.0),
        "leaf": ("#4d7a34", 0.6, 0.0, 0.10, 8.0),
        "ribbon": ("#b8262c", 0.45, 0.0, 0.04, 6.0),
        "brass": ("#b58d4c", 0.32, 1.0, 0.05, 6.0),
        "coconut": ("#8a5e37", 0.9, 0.0, 0.14, 14.0),
        "coconut_tuft": ("#a87d4e", 0.95, 0.0, 0.1, 14.0),
        "terracotta": ("#b4633d", 0.85, 0.0, 0.08, 6.0),
        "kumkum": ("#c0392f", 0.9, 0.0, 0.05, 6.0),
        "pole": ("#b48a58", 0.75, 0.0, 0.08, 4.0),
        "soil": ("#7a5838", 0.97, 0.0, 0.14, 5.0),
        "steel": ("#a8aeb3", 0.32, 0.85, 0.05, 6.0),
        "wood": ("#9a693d", 0.7, 0.0, 0.10, 5.0),
        "crane_y": ("#d9a334", 0.5, 0.0, 0.08, 1.5),
        "dark": ("#2d2e30", 0.65, 0.2, 0.06, 4.0),
        "track": ("#3a3936", 0.8, 0.4, 0.08, 4.0),
        "glass": ("#3d5663", 0.08, 0.0, 0.03, 2.0),
        "rubber": ("#1f1f21", 0.85, 0.0, 0.03, 4.0),
        "rope": ("#3b3a37", 0.6, 0.6, 0.0, 1.0),
        "concrete": ("#978f83", 0.88, 0.0, 0.14, 1.2),
        "concrete_new": ("#aaa398", 0.85, 0.0, 0.10, 1.2),
        "concrete_wet": ("#6c665c", 0.75, 0.0, 0.10, 0.8),
        "rebar": ("#8a4e31", 0.65, 0.5, 0.10, 4.0),
        "scaffold": ("#8e979e", 0.4, 0.7, 0.04, 3.0),
        "plank": ("#a77c4d", 0.8, 0.0, 0.12, 3.0),
        "bearing": ("#2f2f31", 0.7, 0.0, 0.04, 2.0),
        "asphalt": ("#4a4a4c", 0.9, 0.0, 0.07, 0.4),
        "paint_w": ("#e9e6dc", 0.6, 0.0, 0.02, 1.0),
        "lamp": ("#8f969b", 0.4, 0.7, 0.03, 1.0),
        "lamp_lens": ("#f3ecd8", 0.3, 0.0, 0.0, 1.0),
        "truss": ("#9ea8ad", 0.45, 0.55, 0.05, 0.5),
        "ballast": ("#77736d", 0.98, 0.0, 0.18, 30.0),
        "sleeper": ("#a9a397", 0.85, 0.0, 0.06, 2.0),
        "rail": ("#6e6560", 0.35, 0.9, 0.04, 2.0),
        "ohe": ("#7f878c", 0.45, 0.7, 0.03, 1.0),
        "insul": ("#8a4a2c", 0.4, 0.0, 0.02, 1.0),
        "wire": ("#5f4a3a", 0.4, 0.8, 0.0, 1.0),
        "survey_y": ("#d8ac35", 0.5, 0.0, 0.06, 2.0),
        "alu": ("#b9bec2", 0.3, 0.85, 0.03, 2.0),
        "inst_w": ("#e8e6df", 0.4, 0.0, 0.03, 2.0),
        "inst_g": ("#3f8668", 0.45, 0.0, 0.05, 2.0),
        "screen": ("#33464d", 0.15, 0.0, 0.02, 2.0),
        "lens": ("#2c4c5e", 0.05, 0.3, 0.0, 1.0),
        "paper": ("#f1ede2", 0.9, 0.0, 0.02, 2.0),
        "board": ("#8b5a2f", 0.7, 0.0, 0.08, 3.0),
        "prism": ("#e07b2a", 0.45, 0.0, 0.04, 2.0),
        "tape": ("#e2c440", 0.5, 0.0, 0.04, 2.0),
        "plywood": ("#c7a271", 0.75, 0.0, 0.10, 3.0),
    }[key]
    return W.mat("br_" + key, t[0], rough=t[1], metal=t[2], vary=t[3], vary_scale=t[4])


def flame_mat():
    return W.mat("br_flame", "#ffb347", rough=0.5, vary=0.0, emit=("#ffa640", 6.0))


_STRIPES = {}


def stripes(key, a, b, width, axis="X", rough=0.7):
    if key not in _STRIPES:
        _STRIPES[key] = W.stripes_mat("br_" + key, a, b, width=width, axis=axis, rough=rough)
    return _STRIPES[key]


# ---------------------------------------------------------------- bmesh helpers
def _basis(d, ref=(1, 0, 0)):
    """4x4 rotation whose local Z = d and local X is as close to `ref` as possible."""
    z = Vector(d).normalized(); r = Vector(ref)
    if abs(z.dot(r)) > 0.95:
        r = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((0, 1, 0))
    x = (r - z * r.dot(z)).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_4x4()


def bm_strut(bm, p0, p1, r, seg=6, r2=None, ref=(1, 0, 0)):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    if d.length < 1e-6:
        return
    Mx = Matrix.Translation((p0 + p1) / 2) @ _basis(d, ref)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                          depth=d.length, matrix=Mx)


def bm_bar(bm, p0, p1, w, h, ref=(1, 0, 0)):
    """Rectangular member from p0 to p1: w along the ref axis, h across."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    Mx = Matrix.Translation((p0 + p1) / 2) @ _basis(d, ref) @ Matrix.Diagonal((w, h, d.length, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Mx)


def bm_box(bm, loc, size, rot=(0, 0, 0)):
    Mx = Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Mx)


def bm_cyl(bm, loc, r, depth, rot=(0, 0, 0), seg=16, r2=None):
    Mx = Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth, matrix=Mx)


def bm_ico(bm, loc, r, sub=1, scale=(1, 1, 1), jitter=0.0, seed=0):
    Mx = Matrix.Translation(Vector(loc)) @ Matrix.Diagonal((*scale, 1))
    res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r, matrix=Mx)
    if jitter:
        c = Vector(loc)
        for i, v in enumerate(res["verts"]):
            k = 1 + jitter * math.sin(seed * 12.9898 + i * 78.233) * math.cos(i * 3.7 + seed)
            v.co = c + (v.co - c) * k


def mk(name, bm, m, smooth=False, bevel=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = W._obj(name, bm, m, smooth=smooth)
    if bevel > 0:
        W.round_edges(o, bevel, 2)
    return o


def extrude(name, pts, a0, a1, m, plane="XZ", bevel=0.0, smooth=False):
    """Prism from a 2D polygon. plane 'XZ': pts=(x,z) extruded along Y from a0 to a1; 'YZ': pts=(y,z) along X."""
    bm = bmesh.new()

    def P(u, v, a):
        return (u, a, v) if plane == "XZ" else (a, u, v)
    r0 = [bm.verts.new(P(u, v, a0)) for u, v in pts]
    r1 = [bm.verts.new(P(u, v, a1)) for u, v in pts]
    n = len(pts)
    bm.faces.new(r0); bm.faces.new(list(reversed(r1)))
    for i in range(n):
        bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
    return mk(name, bm, m, smooth=smooth, bevel=bevel)


def polyline_resample(pts, step):
    pts = [Vector(p) for p in pts]
    out = [pts[0]]; acc = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = (b - a).length; t = step - acc
        while t <= seg:
            out.append(a.lerp(b, t / seg)); t += step
        acc = seg - (t - step)
    return out


def smooth_curve(ctrl, n=60):
    """Catmull-Rom through control points."""
    P = [Vector(c) for c in ctrl]; P = [P[0]] + P + [P[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return out


def sag(a, b, depth, n=12, bulge=(0, 0, 0)):
    a, b, bu = Vector(a), Vector(b), Vector(bulge)
    return [a.lerp(b, i / n) + Vector((0, 0, -depth)) * 4 * (i / n) * (1 - i / n) + bu * 4 * (i / n) * (1 - i / n) for i in range(n + 1)]


def tris(o):
    dg = bpy.context.evaluated_depsgraph_get(); n = 0
    for c in [o] + list(o.children_recursive):
        if c.type == "MESH":
            me = c.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); n += len(me.loop_triangles)
            c.evaluated_get(dg).to_mesh_clear()
    return n


def J(objs, name, angle=50):
    """W.join + mark sharp edges by angle so flat faces stay flat next to rounded bevels."""
    o = W.join(objs, name)
    try:
        o.data.set_sharp_from_angle(angle=math.radians(angle))
    except Exception as e:
        print("sharp-from-angle failed", e)
    return o


# ================================================================ 1. foundation stone set
def _garland(bmo, bmy, path, r=0.042, step=0.05, run=(7, 3)):
    """Marigold rope: faceted icospheres along a path, orange/yellow runs."""
    pts = polyline_resample(smooth_curve(path, 30), step)
    for i, p in enumerate(pts):
        k = i % (run[0] + run[1])
        rr = r * (0.92 + 0.16 * ((i * 7) % 5) / 4)
        bm_ico(bmo if k < run[0] else bmy, p, rr, 2, (1, 1, 0.92), jitter=0.16, seed=i)


def _ribbon_loop(bm, c, rx, rz, tilt, th=0.012, inner=0.5, n=20):
    """Flat elliptical ribbon loop (annulus) in the XZ plane, tilted about Y."""
    c = Vector(c); R = Matrix.Rotation(tilt, 3, "Y")
    o0, o1, i0, i1 = [], [], [], []
    for k in range(n):
        a = 2 * math.pi * k / n; co = Vector((rx * math.cos(a), 0, rz * math.sin(a)))
        ci = co * inner
        o0.append(bm.verts.new(c + R @ (co + Vector((0, -th, 0))))); o1.append(bm.verts.new(c + R @ (co + Vector((0, th, 0)))))
        i0.append(bm.verts.new(c + R @ (ci + Vector((0, -th, 0))))); i1.append(bm.verts.new(c + R @ (ci + Vector((0, th, 0)))))
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((o1[k], o1[j], i1[j], i1[k])); bm.faces.new((o0[k], i0[k], i0[j], o0[j]))
        bm.faces.new((o0[k], o0[j], o1[j], o1[k])); bm.faces.new((i0[k], i1[k], i1[j], i0[j]))


def _shovel(name, loc, tilt, yaw):
    """Shovel with origin at blade tip, standing along +Z before tilt (lean about X) and yaw (about Z)."""
    bl = bmesh.new()
    out2 = [(-0.115, 0.31), (0.115, 0.31), (0.12, 0.09), (0.0, 0.0), (-0.12, 0.09)]
    f = [bl.verts.new((x, 0.01, z)) for x, z in out2]; b = [bl.verts.new((x, -0.01, z)) for x, z in out2]
    bl.faces.new(f); bl.faces.new(list(reversed(b)))
    for i in range(5):
        j = (i + 1) % 5; bl.faces.new((f[i], b[i], b[j], f[j]))
    bm_cyl(bl, (0, 0, 0.36), 0.03, 0.12, seg=10, r2=0.022)
    blade = mk(name + "_blade", bl, M("steel"), bevel=0.004)
    hb = bmesh.new()
    bm_cyl(hb, (0, 0, 0.83), 0.019, 0.9, seg=10)
    bm_strut(hb, (-0.07, 0, 1.30), (0.07, 0, 1.30), 0.017, 8)
    bm_strut(hb, (-0.07, 0, 1.30), (-0.03, 0, 1.22), 0.016, 8); bm_strut(hb, (0.07, 0, 1.30), (0.03, 0, 1.22), 0.016, 8)
    bm_cyl(hb, (0, 0, 1.24), 0.03, 0.05, seg=10)
    handle = mk(name + "_h", hb, M("wood"), smooth=True)
    rb = bmesh.new(); bm_cyl(rb, (0, 0, 0.95), 0.024, 0.05, seg=10)
    ribbon = mk(name + "_r", rb, M("ribbon"))
    o = J([blade, handle, ribbon], name)
    o.location = loc; o.rotation_euler = (tilt, 0, yaw)
    return o


def foundation_stone():
    objs = []
    # durrie / carpet under the canopy
    objs.append(W.box("FS.carpet_border", (0, 0.3, 0.006), (5.6, 5.0, 0.012), M("carpet_b")))
    objs.append(W.box("FS.carpet", (0, 0.3, 0.012), (5.2, 4.6, 0.014), M("carpet")))
    z0 = 0.02
    # plinth: two tiers of pale sandstone, polished black granite slab with carved border, capping moulding
    objs.append(W.box("FS.tier1", (0, 0, z0 + 0.12), (2.1, 1.1, 0.24), M("plinth"), bevel=0.035))
    objs.append(W.box("FS.tier2", (0, -0.05, z0 + 0.38), (1.3, 0.62, 0.28), M("plinth"), bevel=0.03))
    zs0, zs1 = z0 + 0.52, z0 + 1.62
    sy = -0.05; fy = sy + 0.09                                    # slab centre y, slab front face y
    objs.append(W.box("FS.slab", (0, sy, (zs0 + zs1) / 2), (0.9, 0.18, zs1 - zs0), M("granite"), bevel=0.012))
    objs.append(W.box("FS.cap", (0, sy, zs1 + 0.035), (1.0, 0.25, 0.07), M("granite"), bevel=0.015))
    objs.append(W.box("FS.cap2", (0, sy, zs1 + 0.085), (0.84, 0.19, 0.04), M("granite"), bevel=0.012))
    objs.append(W.box("FS.base_mould", (0, sy, zs0 + 0.03), (0.98, 0.24, 0.06), M("granite"), bevel=0.012))
    # carved border = raised bead frame + inner groove frame, both on the front face
    for (ins, wd, pr, mm) in ((0.065, 0.035, 0.012, "granite_carve"), (0.12, 0.012, 0.006, "granite_carve")):
        x0, x1, zb, zt = -0.45 + ins, 0.45 - ins, zs0 + ins + 0.06, zs1 - ins
        yy = fy + pr / 2
        objs.append(W.box("FS.border", (0, yy, zt), (x1 - x0 + wd, pr, wd), M(mm), bevel=0.003))
        objs.append(W.box("FS.border", (0, yy, zb), (x1 - x0 + wd, pr, wd), M(mm), bevel=0.003))
        objs.append(W.box("FS.border", (x0, yy, (zb + zt) / 2), (wd, pr, zt - zb), M(mm), bevel=0.003))
        objs.append(W.box("FS.border", (x1, yy, (zb + zt) / 2), (wd, pr, zt - zb), M(mm), bevel=0.003))
    # red ribbon wrapped round the slab low down, bow at the front
    zr = zs0 + 0.36
    objs.append(W.box("FS.ribbon_band", (0, sy, zr), (0.918, 0.212, 0.07), M("ribbon"), bevel=0.004))
    bb = bmesh.new()
    _ribbon_loop(bb, (-0.1, fy + 0.035, zr + 0.02), 0.10, 0.055, math.radians(-18))
    _ribbon_loop(bb, (0.1, fy + 0.035, zr + 0.02), 0.10, 0.055, math.radians(18))
    for s in (-1, 1):   # tails
        p = [Vector((0.01 * s, fy + 0.03, zr)), Vector((0.07 * s, fy + 0.035, zr - 0.12)), Vector((0.11 * s, fy + 0.03, zr - 0.22))]
        for a, b_ in zip(p, p[1:]):
            bm_bar(bb, a, b_, 0.055, 0.008, ref=(1, 0, 0))
    bm_box(bb, (0, fy + 0.045, zr + 0.01), (0.05, 0.03, 0.065))
    objs.append(mk("FS.bow", bb, M("ribbon"), bevel=0.004))
    # marigold garlands: front swag over the cap, two long side strings, a swag along tier 2
    bo, by = bmesh.new(), bmesh.new()
    top = zs1 + 0.13
    _garland(bo, by, [(-0.40, sy - 0.15, zs1 - 0.12), (-0.40, sy - 0.05, top), (-0.40, fy + 0.05, zs1 - 0.06)]
             + [tuple(p) for p in sag((-0.40, fy + 0.05, zs1 - 0.12), (0.40, fy + 0.05, zs1 - 0.12), 0.48, 8)[1:-1]]
             + [(0.40, fy + 0.05, zs1 - 0.06), (0.40, sy - 0.05, top), (0.40, sy - 0.15, zs1 - 0.12)])
    for s in (-1, 1):
        _garland(bo, by, [(0.47 * s, sy + 0.02, zs1 + 0.06), (0.51 * s, fy + 0.03, zs1 - 0.35), (0.52 * s, fy + 0.07, zs0 + 0.3),
                          (0.58 * s, fy + 0.18, z0 + 0.56), (0.62 * s, fy + 0.22, z0 + 0.50)])
    _garland(bo, by, sag((-0.62, sy + 0.34, z0 + 0.55), (0.62, sy + 0.34, z0 + 0.55), 0.16, 10, bulge=(0, 0.02, 0)), r=0.04)
    objs.append(mk("FS.marigold_o", bo, M("marigold_o")))
    objs.append(mk("FS.marigold_y", by, M("marigold_y")))
    # brass kalash with mango leaves and a coconut, on the lower tier (right of the stone)
    kx, ky, kz = 0.83, 0.14, z0 + 0.24
    prof = [(0.0, 0.0), (0.055, 0.0), (0.065, 0.012), (0.055, 0.03), (0.085, 0.055), (0.118, 0.10), (0.128, 0.15),
            (0.118, 0.20), (0.085, 0.24), (0.055, 0.265), (0.05, 0.28), (0.062, 0.295), (0.078, 0.305), (0.07, 0.312)]
    kal = W.lathe("FS.kalash", [(r, z) for r, z in prof], M("brass"), loc=(kx, ky, kz), seg=40)
    kal.data.shade_smooth(); objs.append(kal)
    th = bmesh.new(); bm_cyl(th, (kx, ky, kz + 0.272), 0.054, 0.012, seg=24)
    objs.append(mk("FS.mauli", th, M("ribbon")))
    lb = bmesh.new()
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3
        Mx = (Matrix.Translation((kx + 0.07 * math.cos(a), ky + 0.07 * math.sin(a), kz + 0.33)) @ Matrix.Rotation(a, 4, "Z")
              @ Matrix.Rotation(math.radians(-55), 4, "Y") @ Matrix.Diagonal((0.12, 0.035, 0.007, 1)))
        bmesh.ops.create_uvsphere(lb, u_segments=10, v_segments=6, radius=1.0, matrix=Mx @ Matrix.Translation((0.7, 0, 0)))
    objs.append(mk("FS.mango_leaves", lb, M("leaf"), smooth=True))
    cb = bmesh.new()
    bmesh.ops.create_uvsphere(cb, u_segments=20, v_segments=12, radius=1.0, matrix=Matrix.Translation((kx, ky, kz + 0.40)) @ Matrix.Diagonal((0.085, 0.085, 0.105, 1)))
    objs.append(mk("FS.kalash_coconut", cb, M("coconut"), smooth=True))
    tb = bmesh.new(); bm_cyl(tb, (kx, ky, kz + 0.52), 0.018, 0.05, seg=8, r2=0.004)
    objs.append(mk("FS.kalash_tuft", tb, M("coconut_tuft")))
    # brass thali in front of the stone: a coconut, loose marigolds, kumkum, a lit clay diya
    tx, ty = -0.72, 0.78
    thali = W.lathe("FS.thali", [(0.0, 0.0), (0.19, 0.0), (0.205, 0.01), (0.215, 0.028), (0.205, 0.03), (0.19, 0.012), (0.0, 0.012)],
                    M("brass"), loc=(tx, ty, 0.026), seg=40)
    thali.data.shade_smooth(); objs.append(thali)
    cb = bmesh.new()
    bmesh.ops.create_uvsphere(cb, u_segments=20, v_segments=12, radius=1.0,
                              matrix=Matrix.Translation((tx - 0.04, ty - 0.02, 0.12)) @ Matrix.Rotation(1.3, 4, "Y") @ Matrix.Diagonal((0.08, 0.08, 0.1, 1)))
    objs.append(mk("FS.coconut", cb, M("coconut"), smooth=True))
    fo, fy_ = bmesh.new(), bmesh.new()
    for i, (dx, dy) in enumerate(((0.1, 0.06), (0.12, -0.05), (0.03, 0.12), (-0.12, 0.09), (0.06, -0.13))):
        bm_ico(fo if i % 2 else fy_, (tx + dx, ty + dy, 0.075), 0.04, 2, (1, 1, 0.7), jitter=0.16, seed=i)
    objs.append(mk("FS.thali_flowers_o", fo, M("marigold_o"))); objs.append(mk("FS.thali_flowers_y", fy_, M("marigold_y")))
    kb = bmesh.new(); bm_cyl(kb, (tx + 0.13, ty + 0.06, 0.06), 0.03, 0.02, seg=16, r2=0.018)
    objs.append(mk("FS.kumkum", kb, M("kumkum")))
    diya = W.lathe("FS.diya", [(0.0, 0.0), (0.035, 0.0), (0.05, 0.02), (0.055, 0.035), (0.045, 0.03), (0.0, 0.025)], M("terracotta"),
                   loc=(tx + 0.36, ty + 0.06, 0.026), seg=24)
    objs.append(diya)
    fl = bmesh.new()
    bmesh.ops.create_uvsphere(fl, u_segments=10, v_segments=8, radius=1.0, matrix=Matrix.Translation((tx + 0.36, ty + 0.06, 0.09)) @ Matrix.Diagonal((0.012, 0.012, 0.03, 1)))
    objs.append(mk("FS.diya_flame", fl, flame_mat(), smooth=True))
    # striped shamiana canopy on four poles
    half, ez, az = 2.45, 2.55, 3.6
    for sx in (-1, 1):
        for sy_ in (-1, 1):
            objs.append(W.cyl("FS.pole", (sx * half, 0.3 + sy_ * half, ez / 2), 0.045, ez, M("pole"), seg=12))
            objs.append(W.sphere("FS.finial", (sx * half, 0.3 + sy_ * half, ez + 0.08), (0.07, 0.07, 0.09), M("brass"), seg=12, rings=8))
    n = 24; verts = []; faces = []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -half + 2 * half * i / n; y = -half + 2 * half * j / n
            m = max(abs(x), abs(y)) / half
            z = ez + (az - ez) * (1 - m) ** 1.25
            z -= 0.06 * math.sin(math.pi * (x + half) / (2 * half)) * math.sin(math.pi * (y + half) / (2 * half)) * 0  # flat panels
            verts.append((x, y + 0.3, z))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i; faces.append((a, a + 1, a + n + 2, a + n + 1))
    can = W.from_pydata("FS.canopy", verts, faces, stripes("shamiana", "#b4473b", "#eee2c6", 0.32, "X"), smooth=True)
    sol = can.modifiers.new("solid", "SOLIDIFY"); sol.thickness = 0.02
    objs.append(can)
    # scalloped valance all round
    vv, vf = [], []
    per = 8 * half; ns = 160
    for k in range(ns + 1):
        t = per * k / ns; side = min(int(t // (2 * half)), 3); u = t - side * 2 * half - half
        x, y = [(u, -half), (half, u), (-u, half), (-half, -u)][side]
        bot = ez - 0.30 - 0.07 * abs(math.sin(math.pi * t / 0.5))
        vv += [(x * 1.004, y * 1.004 + 0.3, ez + 0.01), (x * 1.004, y * 1.004 + 0.3, bot)]
    for k in range(ns):
        a = 2 * k; vf.append((a, a + 2, a + 3, a + 1))
    val = W.from_pydata("FS.valance", vv, vf, stripes("valance", "#d2a03e", "#a8392f", 0.16, "X"), smooth=False)
    sol = val.modifiers.new("solid", "SOLIDIFY"); sol.thickness = 0.012
    objs.append(val)
    # earth mound with three ceremonial shovels (separate objects, origin at blade tip)
    mx, my = 1.55, 1.55
    mb = bmesh.new()
    bmesh.ops.create_uvsphere(mb, u_segments=24, v_segments=12, radius=1.0, matrix=Matrix.Translation((mx, my, -0.05)) @ Matrix.Diagonal((0.62, 0.5, 0.3, 1)))
    for v in mb.verts:
        v.co.z += 0.025 * math.sin(v.co.x * 23) * math.cos(v.co.y * 19)
    objs.append(mk("FS.mound", mb, M("soil"), smooth=True))
    shovels = [_shovel("FS.shovel_%d" % (i + 1), (mx + dx, my + dy, 0.02), tl, yw)
               for i, (dx, dy, tl, yw) in enumerate(((-0.25, 0.05, math.radians(-14), 0.3), (0.05, -0.05, math.radians(-8), -0.1),
                                                     (0.3, 0.08, math.radians(-16), -0.5)))]
    for s in shovels:
        s.location.z += 0.12   # blade half buried in the mound
    base = J(objs, "FS.set")
    root = W.group("FoundationStone", [base] + shovels)
    root["stone_front_y"] = round(fy, 3); root["stone_top_z"] = round(zs1 + 0.105, 3)
    root["stone_face_centre"] = [0.0, round(fy, 3), round((zs0 + zs1) / 2, 3)]
    root["canopy_top_z"] = az; root["footprint"] = [5.6, 5.0]
    return root


# ================================================================ 2. crawler crane
def _stadium(L, H, n=10):
    R = H / 2; yc = L / 2 - R; pts = []
    for k in range(n + 1):
        a = -math.pi / 2 + math.pi * k / n; pts.append((yc + R * math.cos(a), R + R * math.sin(a)))
    for k in range(n + 1):
        a = math.pi / 2 + math.pi * k / n; pts.append((-yc + R * math.cos(a), R + R * math.sin(a)))
    return pts


def crane(luff_deg=60.0, boom_len=30.0):
    Y, D = M("crane_y"), M("dark")
    base = []
    # crawler tracks
    for sx in (-1, 1):
        x0 = sx * 2.25
        base.append(extrude("Crane.track", _stadium(7.0, 1.15), x0 - 0.45, x0 + 0.45, M("track"), plane="YZ", bevel=0.05))
        sh = bmesh.new()
        pts = _stadium(7.0, 1.15, 14); per = polyline_resample([Vector((0, y, z)) for y, z in pts] + [Vector((0, pts[0][0], pts[0][1]))], 0.27)
        for i in range(len(per) - 1):
            p, q = per[i], per[i + 1]; t = (q - p).normalized(); nrm = Vector((0, t.z, -t.y))
            c = (p + q) / 2 + nrm * 0.03 + Vector((x0, 0, 0))
            Mx = Matrix.Translation(c) @ Matrix((Vector((1, 0, 0)), t, nrm)).transposed().to_4x4() @ Matrix.Diagonal((0.95, 0.17, 0.07, 1))
            bmesh.ops.create_cube(sh, size=1.0, matrix=Mx)
        base.append(mk("Crane.shoes", sh, M("track")))
        sf = [(y * 0.93, 0.575 + (z - 0.575) * 0.62) for y, z in _stadium(7.0, 1.15)]
        xo = x0 + sx * 0.45
        base.append(extrude("Crane.sideframe", sf, xo - 0.02 * sx - 0.05, xo + 0.02 * sx, Y, plane="YZ", bevel=0.03))
        rb = bmesh.new()
        for k in range(7):
            bm_cyl(rb, (xo + sx * 0.03, -2.4 + 0.8 * k, 0.36), 0.15, 0.06, rot=(0, math.pi / 2, 0), seg=16)
        for yy in (-2.92, 2.92):
            bm_cyl(rb, (xo + sx * 0.04, yy, 0.575), 0.34, 0.06, rot=(0, math.pi / 2, 0), seg=24)
            bm_cyl(rb, (xo + sx * 0.08, yy, 0.575), 0.12, 0.06, rot=(0, math.pi / 2, 0), seg=12)
        base.append(mk("Crane.rollers", rb, D))
    base.append(W.box("Crane.carbody", (0, 0, 0.78), (3.6, 2.8, 0.62), Y, bevel=0.1))
    base.append(W.box("Crane.carbody2", (0, 0, 1.12), (2.4, 2.4, 0.2), D, bevel=0.04))
    base.append(W.cyl("Crane.slewring", (0, 0, 1.30), 1.35, 0.2, D, seg=40, bevel=0.03))
    base_o = J(base, "Crane.base")

    # ---- upper works (local coords, origin = slew centre on top of the ring)
    up = []
    up.append(W.box("u.deck", (0, -0.65, 0.2), (3.3, 6.7, 0.4), Y, bevel=0.06))
    up.append(W.box("u.house", (0.35, -1.45, 1.35), (2.6, 3.7, 1.9), Y, bevel=0.16))
    up.append(W.box("u.house_roof", (0.35, -1.45, 2.33), (2.4, 3.5, 0.08), D, bevel=0.03))
    # side louvres / grilles on the house
    gb = bmesh.new()
    for k in range(6):
        bm_box(gb, (1.66, -2.4 + 0.05, 0.85 + 0.16 * k), (0.04, 1.6, 0.07))
        bm_box(gb, (-0.96, -2.2, 0.85 + 0.16 * k), (0.04, 1.4, 0.07))
    up.append(mk("u.grilles", gb, D))
    # cab with glazing, roof visor and beacon
    up.append(W.box("u.cab", (-1.12, 1.45, 1.45), (1.05, 2.0, 2.1), Y, bevel=0.13))
    up.append(W.box("u.cab_glass_f", (-1.12, 2.46, 1.78), (0.82, 0.04, 1.0), M("glass"), bevel=0.02))
    up.append(W.box("u.cab_glass_s", (-1.655, 1.5, 1.8), (0.04, 1.55, 0.85), M("glass"), bevel=0.02))
    up.append(W.box("u.cab_glass_s2", (-0.585, 1.75, 1.8), (0.04, 1.0, 0.85), M("glass"), bevel=0.02))
    up.append(W.box("u.cab_glass_r", (-1.12, 1.45, 2.51), (0.75, 1.5, 0.03), M("glass"), bevel=0.01))
    up.append(W.box("u.cab_visor", (-1.12, 2.5, 2.42), (1.1, 0.28, 0.05), D, bevel=0.015))
    up.append(W.box("u.cab_step", (-1.7, 0.9, 0.62), (0.3, 0.6, 0.05), D))
    bc = W.sphere("u.beacon", (-1.3, 0.75, 2.6), (0.08, 0.08, 0.08), W.mat("br_beacon", "#ff9a2e", 0.3, vary=0, emit=("#ff8a1e", 2.0)), seg=12, rings=8)
    up.append(bc)
    # engine hood at right front
    up.append(W.box("u.hood", (1.05, 1.35, 1.0), (1.1, 2.1, 1.2), Y, bevel=0.12))
    gb = bmesh.new()
    for k in range(5):
        bm_box(gb, (1.61, 1.35, 0.68 + 0.15 * k), (0.04, 1.5, 0.06))
    up.append(mk("u.hood_grille", gb, D))
    up.append(W.cyl("u.exhaust", (1.35, 0.6, 1.95), 0.06, 0.75, D, seg=12))
    # hoist drums between cab and hood, boom foot lugs
    up.append(W.cyl("u.drum", (0, 0.95, 0.95), 0.42, 1.0, M("rope"), rot=(0, math.pi / 2, 0), seg=28))
    for sx in (-1, 1):
        up.append(W.cyl("u.drum_flange", (sx * 0.52, 0.95, 0.95), 0.5, 0.06, D, rot=(0, math.pi / 2, 0), seg=28))
        up.append(W.box("u.lug", (sx * 0.5, 2.15, 0.95), (0.08, 1.1, 1.1), Y, bevel=0.03))
    up.append(W.cyl("u.boompin", (0, 2.2, 1.3), 0.12, 1.2, D, rot=(0, math.pi / 2, 0), seg=16))
    # counterweight slabs (rear)
    for k in range(3):
        up.append(W.box("u.cw", (0, -3.85, 0.62 + 0.52 * k), (3.3, 1.1, 0.5), Y, bevel=0.05))
    # gantry (A-frame) carrying the boom pendants
    gk = bmesh.new()
    apex = Vector((0, -2.1, 5.3))
    for sx in (-1, 1):
        bm_strut(gk, (sx * 0.95, -0.35, 2.3), (sx * 0.65, apex.y, apex.z), 0.09, 10)
        bm_strut(gk, (sx * 0.95, -3.0, 2.3), (sx * 0.65, apex.y, apex.z), 0.09, 10)
        bm_strut(gk, (sx * 0.9, -0.9, 3.2), (sx * 0.8, -2.6, 3.2), 0.05, 8)
    bm_strut(gk, (-0.75, apex.y, apex.z), (0.75, apex.y, apex.z), 0.11, 12)
    up.append(mk("u.gantry", gk, Y, smooth=True))
    up.append(W.cyl("u.gantry_sheave", (0, apex.y, apex.z), 0.25, 1.1, D, rot=(0, math.pi / 2, 0), seg=20))
    # handrails along the house roof
    hr = bmesh.new()
    for sx in (-0.9, 1.6):
        for yy in (-3.1, -2.1, -1.1, 0.2):
            bm_strut(hr, (sx, yy, 2.3), (sx, yy, 3.0), 0.025, 6)
        bm_strut(hr, (sx, -3.1, 3.0), (sx, 0.2, 3.0), 0.025, 6)
        bm_strut(hr, (sx, -3.1, 2.65), (sx, 0.2, 2.65), 0.02, 6)
    up.append(mk("u.rails", hr, Y))
    upper = J(up, "Crane.upper")
    upper.location = (0, 0, 1.4)
    # counterweight hazard band (separate so its object-space stripes run diagonally)
    hz = W.box("Crane.cw_stripes", (0, 0, 0), (3.0, 0.03, 0.42), stripes("hazard", "#d9a334", "#2a2a2a", 0.16, "X", rough=0.5))
    me = hz.data
    Rm = Matrix.Rotation(math.radians(45), 4, "Y")
    me.transform(Rm); hz.rotation_euler = (0, math.radians(-45), 0)
    hz.location = (0, -4.415, 1.25); hz.parent = upper

    # ---- boom (local: foot pin at origin, lattice runs along +Y; rotation X = luff angle)
    L = boom_len
    def wh(s):
        if s < 3.0:
            f = s / 3.0; return 0.36 + 0.44 * f, 0.30 + 0.50 * f
        if s > L - 3.0:
            f = (L - s) / 3.0; return 0.45 + 0.35 * f, 0.40 + 0.40 * f
        return 0.8, 0.8
    ss = [0.0] + [1.5 * k for k in range(1, int(L / 1.5))] + [L]
    ch, lc = bmesh.new(), bmesh.new()
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for (a, b) in zip(ss, ss[1:]):
        wa, ha = wh(a); wb, hb = wh(b)
        Pa = [Vector((cx * wa, a, cz * ha)) for cx, cz in corners]
        Pb = [Vector((cx * wb, b, cz * hb)) for cx, cz in corners]
        for k in range(4):
            bm_strut(ch, Pa[k], Pb[k], 0.085, 8)
            j = (k + 1) % 4
            if int(a / 1.5) % 2 == 0:
                bm_strut(lc, Pa[k], Pb[j], 0.04, 6)
            else:
                bm_strut(lc, Pa[j], Pb[k], 0.04, 6)
        for k in range(4):
            bm_strut(lc, Pa[k], Pa[(k + 1) % 4], 0.03, 5)
    boom_ch = mk("b.chords", ch, Y, smooth=True)
    boom_lc = mk("b.lacing", lc, Y, smooth=True)
    bp = []
    bp.append(W.cyl("b.footpin", (0, 0, 0), 0.14, 0.9, D, rot=(0, math.pi / 2, 0), seg=16))
    for sx in (-1, 1):
        bp.append(W.box("b.head_plate", (sx * 0.38, L + 0.1, 0.0), (0.06, 1.2, 1.0), Y, bevel=0.03))
    for sx in (-0.15, 0.15):
        bp.append(W.cyl("b.sheave", (sx, L + 0.35, 0.05), 0.42, 0.1, D, rot=(0, math.pi / 2, 0), seg=28))
    bp.append(W.cyl("b.sheave_pin", (0, L + 0.35, 0.05), 0.08, 0.86, M("steel"), rot=(0, math.pi / 2, 0), seg=12))
    bp.append(W.box("b.tip_band", (0, L - 0.9, 0), (1.05, 0.5, 1.05), M("paint_w"), bevel=0.04))
    boom = J([boom_ch, boom_lc] + bp, "Crane.boom")
    boom.parent = upper; boom.location = (0, 2.2, 1.3); boom.rotation_euler = (math.radians(luff_deg), 0, 0)
    tip = bpy.data.objects.new("Crane.tip", None); bpy.context.scene.collection.objects.link(tip)
    tip.empty_display_size = 0.5; tip.parent = boom; tip.location = (0, L + 0.35, 0.05)

    # ---- hook block (origin at the top where the cable attaches; follows the tip in X,Y, animator keys local Z)
    hk = []
    hk.append(W.box("h.block", (0, 0, -0.42), (0.36, 0.30, 0.62), M("crane_y"), bevel=0.08))
    hk.append(W.box("h.cheek", (0, 0, -0.42), (0.46, 0.2, 0.5), stripes("hookband", "#d9a334", "#2a2a2a", 0.09, "Z", rough=0.5), bevel=0.06))
    hk.append(W.cyl("h.sheave", (0, 0, -0.18), 0.17, 0.32, D, rot=(0, math.pi / 2, 0), seg=20))
    hk.append(W.cyl("h.swivel", (0, 0, -0.80), 0.07, 0.18, M("steel"), seg=14))
    hb = bmesh.new()
    cz, R = -1.08, 0.15
    arc = [Vector((R * math.sin(a), 0, cz + R * math.cos(a))) for a in [math.radians(d) for d in range(0, 300, 20)]]
    bm_strut(hb, (0, 0, -0.88), arc[0], 0.06, 12)
    for i, (p, q) in enumerate(zip(arc, arc[1:])):
        r = 0.06 - 0.03 * i / len(arc)
        bm_strut(hb, p, q, r, 12, r2=r * 0.95)
        bm_ico(hb, q, r * 0.98, 1)
    hk.append(mk("h.hook", hb, M("steel"), smooth=True))
    lt = bmesh.new(); bm_strut(lt, (0.0, 0, -0.93), arc[-1], 0.012, 6)
    hk.append(mk("h.latch", lt, M("crane_y")))
    hook = J(hk, "Crane.hook")
    hook.parent = upper
    hook.location = (0, 2.2 + (L + 0.35) * math.cos(math.radians(luff_deg)), 7.6)
    c = hook.constraints.new("COPY_LOCATION"); c.target = tip; c.use_z = False

    # ---- stretchable ropes: unit-length meshes along +Y, Stretch To their targets
    def rope(name, xs, r, target, origin_target=None, loc=(0, 0, 0)):
        rb = bmesh.new()
        for x in xs:
            bm_strut(rb, (x, 0, 0), (x, 1, 0), r, 6)
        o = mk(name, rb, M("rope"))
        o.parent = upper; o.location = loc
        if origin_target:
            cl = o.constraints.new("COPY_LOCATION"); cl.target = origin_target
        st = o.constraints.new("STRETCH_TO"); st.target = target; st.rest_length = 1.0; st.volume = "NO_VOLUME"
        return o
    cable = rope("Crane.cable", (-0.07, 0.07), 0.022, hook, origin_target=tip)
    pend = rope("Crane.pendant", (-0.55, 0.55), 0.03, tip, loc=(0, apex.y, apex.z))
    hoist = rope("Crane.hoistline", (0.0,), 0.022, tip, loc=(0, 1.05, 1.36))

    upper.parent = None
    root = W.group("Crane", [base_o, upper, hz, boom, tip, hook, cable, pend, hoist])
    for o in (base_o, upper):
        o.parent = root
    root["tip"] = [0.0, round(L + 0.35, 3), 0.05]          # boom-local position of the rope sheave
    root["boom_foot"] = [0.0, 2.2, 2.7]                     # root-local at slew 0 (upper z 1.4 + 1.3)
    root["slew_z"] = 1.4; root["luff_deg"] = luff_deg; root["boom_len"] = L
    root["hook_note"] = "Crane.hook follows Crane.tip in X/Y (Copy Location); key its local Z (upper space) to raise/lower"
    return root


# ================================================================ 3. pier
def pier(stage=2, lod=False):
    seg = 10 if lod else 32
    parts = []
    cap_top = 0.6
    # bored-pile group (under water) and pile cap at the waterline (wet lower band, dry upper band)
    if not lod:
        pb = bmesh.new()
        for x in (-4.2, -1.4, 1.4, 4.2):
            for y in (-1.8, 1.8):
                bm_cyl(pb, (x, y, -5.4), 0.7, 7.2, seg=16)
        parts.append(mk("p.piles", pb, M("concrete_wet"), smooth=True))
    parts.append(W.box("p.cap_wet", (0, 0, -0.85), (11.0, 6.4, 1.9), M("concrete_wet"), bevel=0 if lod else 0.12))
    parts.append(W.box("p.cap", (0, 0, 0.35), (11.0, 6.4, 0.5), M("concrete"), bevel=0 if lod else 0.12))
    xs = (-3.2, 3.2)
    if stage == 0:
        rb = bmesh.new()
        for x in xs:
            for k in range(20):
                a = 2 * math.pi * k / 20
                bm_strut(rb, (x + 1.05 * math.cos(a), 1.05 * math.sin(a), cap_top - 0.1), (x + 1.05 * math.cos(a), 1.05 * math.sin(a), cap_top + 1.6), 0.028, 4)
            for zz in (cap_top + 0.5, cap_top + 1.1):
                for k in range(20):
                    a0, a1 = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20
                    bm_strut(rb, (x + 1.08 * math.cos(a0), 1.08 * math.sin(a0), zz), (x + 1.08 * math.cos(a1), 1.08 * math.sin(a1), zz), 0.02, 4)
        parts.append(mk("p.starters", rb, M("rebar")))
    elif stage == 1:
        ztop = cap_top + 6.0
        for x in xs:
            parts.append(W.cyl("p.col", (x, 0, (cap_top + ztop) / 2), 1.2, ztop - cap_top, M("concrete_new"), seg=seg))
            parts.append(W.cyl("p.col_lift", (x, 0, cap_top + 3.0), 1.207, 0.05, M("concrete_wet"), seg=seg))   # lift joint
            parts.append(W.cyl("p.col_splash", (x, 0, cap_top + 0.6), 1.206, 1.2, M("concrete_wet"), seg=seg))
        rb = bmesh.new()
        for x in xs:
            for k in range(22):
                a = 2 * math.pi * k / 22; h = 2.0 + 0.25 * ((k * 5) % 3)
                bm_strut(rb, (x + 1.0 * math.cos(a), 1.0 * math.sin(a), ztop - 0.2), (x + 1.0 * math.cos(a), 1.0 * math.sin(a), ztop + h), 0.032, 4)
            for zz in (ztop + 0.45, ztop + 1.05, ztop + 1.6):
                for k in range(22):
                    a0, a1 = 2 * math.pi * k / 22, 2 * math.pi * (k + 1) / 22
                    bm_strut(rb, (x + 1.03 * math.cos(a0), 1.03 * math.sin(a0), zz), (x + 1.03 * math.cos(a1), 1.03 * math.sin(a1), zz), 0.022, 4)
        parts.append(mk("p.rebar", rb, M("rebar")))
        # tube-and-plank scaffold round each column
        sc, pl = bmesh.new(), bmesh.new()
        for x in xs:
            hw = 1.95; posts = [(-hw, -hw), (0, -hw), (hw, -hw), (hw, 0), (hw, hw), (0, hw), (-hw, hw), (-hw, 0)]
            for px, py in posts:
                bm_strut(sc, (x + px, py, cap_top), (x + px, py, ztop + 1.2), 0.045, 6)
            for zz in [cap_top + 2.0 * k for k in range(1, 4)] + [ztop + 1.1]:
                for i in range(8):
                    a, b = posts[i], posts[(i + 1) % 8]
                    bm_strut(sc, (x + a[0], a[1], zz), (x + b[0], b[1], zz), 0.04, 6)
            for k in range(3):   # facade diagonals on the front and back faces
                z0_, z1_ = cap_top + 2.0 * k, cap_top + 2.0 * (k + 1)
                for py in (-hw, hw):
                    bm_strut(sc, (x - hw, py, z0_), (x, py, z1_), 0.035, 6)
                    bm_strut(sc, (x + hw, py, z0_), (x, py, z1_), 0.035, 6)
            for zz in (cap_top + 4.0, ztop - 0.05):   # plank decks (ring of boards around the column)
                for py in (-1.6, 1.6):
                    bm_box(pl, (x, py, zz + 0.06), (3.9, 0.7, 0.06))
                for px in (-1.6, 1.6):
                    bm_box(pl, (x + px, 0, zz + 0.06), (0.7, 2.5, 0.06))
            # ladder on the front face
            for sx in (-0.25, 0.25):
                bm_strut(sc, (x + sx, hw + 0.25, cap_top), (x + sx, hw + 0.25, ztop), 0.03, 6)
            for k in range(int((ztop - cap_top) / 0.35)):
                bm_strut(sc, (x - 0.25, hw + 0.25, cap_top + 0.3 + 0.35 * k), (x + 0.25, hw + 0.25, cap_top + 0.3 + 0.35 * k), 0.018, 4)
        parts.append(mk("p.scaffold", sc, M("scaffold"), smooth=True))
        parts.append(mk("p.planks", pl, M("plank")))
    else:
        zc = 12.6
        for x in xs:
            parts.append(W.cyl("p.col", (x, 0, (cap_top + zc) / 2 + 0.05), 1.2, zc - cap_top + 0.1, M("concrete"), seg=seg))
            parts.append(W.cyl("p.col_splash", (x, 0, cap_top + 0.6), 1.206, 1.2, M("concrete_wet"), seg=seg))
            if not lod:
                for zz in (cap_top + 4.0, cap_top + 8.0):
                    parts.append(W.cyl("p.col_lift", (x, 0, zz), 1.207, 0.05, M("concrete_wet"), seg=seg))
        prof = [(-6.0, 13.75), (-4.7, 12.6), (4.7, 12.6), (6.0, 13.75), (6.0, PIER_CAP_TOP), (-6.0, PIER_CAP_TOP)]
        parts.append(extrude("p.piercap", prof, -1.4, 1.4, M("concrete"), plane="XZ", bevel=0 if lod else 0.08))
        if not lod:
            bb = bmesh.new()
            for x in (-2.5, 2.5):
                for y in (-0.75, 0.75):
                    bm_box(bb, (x, y, PIER_CAP_TOP + 0.1), (1.0, 0.8, 0.2))
            parts.append(mk("p.pedestals", bb, M("concrete_new")))
            bb = bmesh.new()
            for x in (-2.5, 2.5):
                for y in (-0.75, 0.75):
                    bm_box(bb, (x, y, BEARING_Z - 0.075), (0.75, 0.6, 0.15))
            parts.append(mk("p.bearings", bb, M("bearing")))
            for sx in (-1, 1):
                parts.append(W.box("p.stopper", (sx * 5.6, 0, PIER_CAP_TOP + 0.4), (0.6, 2.4, 0.8), M("concrete"), bevel=0.05))
    o = J(parts, "Pier.s%d%s" % (stage, "_lod" if lod else ""))
    root = W.group("Pier_s%d%s" % (stage, "_lod" if lod else ""), [o])
    root["stage"] = stage; root["lod"] = 1 if lod else 0
    root["cap_top_z"] = cap_top; root["pier_cap_top_z"] = PIER_CAP_TOP; root["bearing_z"] = BEARING_Z
    root["span"] = SPAN; root["axis"] = "Y"; root["column_x"] = list(xs)
    return root


# ================================================================ 4. spans
def span(kind="road"):
    Lh = SPAN / 2 - 0.05
    z = BEARING_Z
    parts, extra = [], {}
    if kind == "road":
        prof = [(-2.8, 0), (2.8, 0), (3.3, 2.2), (6.0, 2.38), (6.0, 2.62), (-6.0, 2.62), (-6.0, 2.38), (-3.3, 2.2)]
        parts.append(extrude("s.girder", [(x, z + v) for x, v in prof], -Lh, Lh, M("concrete"), bevel=0.06))
        top = z + 2.62
        parts.append(W.box("s.asphalt", (0, 0, top + 0.03), (10.6, 2 * Lh, 0.06), M("asphalt")))
        deck = top + 0.06
        # lane markings: edge lines + dashed centre line
        pm = bmesh.new()
        for x in (-4.9, 4.9):
            bm_box(pm, (x, 0, deck + 0.004), (0.15, 2 * Lh, 0.01))
        for k in range(int(2 * Lh / 7.5)):
            bm_box(pm, (0, -Lh + 2.0 + 7.5 * k, deck + 0.004), (0.15, 3.0, 0.01))
        parts.append(mk("s.markings", pm, M("paint_w")))
        # New-Jersey crash barriers with a steel top rail
        for sx in (-1, 1):
            nj = [(5.3, 0), (6.0, 0), (6.0, 1.0), (5.72, 1.0), (5.62, 0.32), (5.34, 0.08)]
            parts.append(extrude("s.barrier", [(sx * x, top + v) for x, v in (nj if sx > 0 else list(reversed(nj)))],
                                 -Lh, Lh, M("concrete_new"), bevel=0.03))
            rb = bmesh.new()
            bm_strut(rb, (sx * 5.86, -Lh, top + 1.25), (sx * 5.86, Lh, top + 1.25), 0.05, 8)
            for k in range(int(2 * Lh / 3.0) + 1):
                bm_strut(rb, (sx * 5.86, -Lh + 3.0 * k + 0.5, top + 1.0), (sx * 5.86, -Lh + 3.0 * k + 0.5, top + 1.25), 0.035, 6)
            parts.append(mk("s.toprail", rb, M("lamp"), smooth=True))
        # lamp posts (two per side, staggered)
        lp, lh = bmesh.new(), bmesh.new()
        for sx, yy in ((-1, -11.25), (-1, 11.25), (1, -11.25), (1, 11.25)):
            x0 = sx * 5.86
            bm_cyl(lp, (x0, yy, top + 1.0 + 4.5), 0.11, 9.0, seg=12, r2=0.07)
            R, bz_ = 0.9, top + 10.0
            arc = [Vector((x0 - sx * R * (1 - math.cos(a)), yy, bz_ + R * math.sin(a))) for a in [k * math.pi / 12 for k in range(7)]]
            arc.append(Vector((x0 - sx * 1.75, yy, bz_ + R)))
            for p, q in zip(arc, arc[1:]):
                bm_strut(lp, p, q, 0.06, 10); bm_ico(lp, q, 0.06, 1)
            hx = x0 - sx * 1.9
            bm_box(lp, (hx, yy, top + 10.85), (0.75, 0.32, 0.12))
            bm_box(lh, (hx, yy, top + 10.78), (0.6, 0.24, 0.03))
            bm_box(lp, (x0, yy, top + 1.1), (0.35, 0.35, 0.2))
        parts.append(mk("s.lampposts", lp, M("lamp"), smooth=True))
        parts.append(mk("s.lamplens", lh, W.mat("br_lamplens", "#f3ecd8", 0.3, vary=0, emit=("#fff1cf", 0.6))))
        # expansion joints
        ej = bmesh.new()
        for y in (-Lh + 0.05, Lh - 0.05):
            bm_box(ej, (0, y, deck + 0.005), (10.6, 0.1, 0.012))
        parts.append(mk("s.joints", ej, M("bearing")))
        extra = {"deck_z": round(deck, 3), "rail_z": None}
    else:
        # steel deck-type Warren truss carrying one broad-gauge ballasted track
        tz0, tz1 = z + 0.0, z + 4.0           # chord centrelines: bottom ~ bearing, top 4 m up
        bt = bmesh.new()
        npan = 10; pl = 2 * Lh / npan
        for sx in (-2.5, 2.5):
            bm_bar(bt, (sx, -Lh, tz0 + 0.3), (sx, Lh, tz0 + 0.3), 0.55, 0.6, ref=(1, 0, 0))
            bm_bar(bt, (sx, -Lh, tz1), (sx, Lh, tz1), 0.6, 0.6, ref=(1, 0, 0))
            for k in range(npan):
                y0, y1 = -Lh + pl * k, -Lh + pl * (k + 1); ym = (y0 + y1) / 2
                bm_bar(bt, (sx, y0, tz0 + 0.3), (sx, ym, tz1), 0.45, 0.32, ref=(1, 0, 0))
                bm_bar(bt, (sx, ym, tz1), (sx, y1, tz0 + 0.3), 0.45, 0.32, ref=(1, 0, 0))
                bm_bar(bt, (sx, ym, tz0 + 0.3), (sx, ym, tz1), 0.35, 0.22, ref=(1, 0, 0))
            for y in (-Lh + 0.3, Lh - 0.3):
                bm_bar(bt, (sx, y, tz0 + 0.3), (sx, y, tz1), 0.55, 0.5, ref=(1, 0, 0))
        for k in range(npan + 1):            # cross frames + bottom lateral bracing
            y = -Lh + pl * k if 0 < k < npan else (-Lh + 0.3 if k == 0 else Lh - 0.3)
            bm_bar(bt, (-2.5, y, tz0 + 0.3), (2.5, y, tz0 + 0.3), 0.3, 0.3, ref=(0, 0, 1))
            bm_bar(bt, (-2.5, y, tz1), (2.5, y, tz1), 0.3, 0.4, ref=(0, 0, 1))
            if k < npan:
                y1 = -Lh + pl * (k + 1)
                bm_bar(bt, (-2.5, y, tz0 + 0.3), (2.5, y1, tz0 + 0.3), 0.18, 0.18, ref=(0, 0, 1))
        truss = mk("s.truss", bt, M("truss"), bevel=0.03)
        parts.append(truss)
        # deck slab, ballast with kerbs, sleepers, rails
        dz = tz1 + 0.3
        parts.append(W.box("s.deck", (0, 0, dz + 0.15), (6.6, 2 * Lh, 0.3), M("concrete"), bevel=0.04))
        bz = dz + 0.3
        bal = extrude("s.ballast", [(-2.35, bz), (2.35, bz), (1.75, bz + 0.38), (-1.75, bz + 0.38)], -Lh, Lh, M("ballast"))
        parts.append(bal)
        for sx in (-1, 1):
            parts.append(W.box("s.kerb", (sx * 2.5, 0, bz + 0.2), (0.25, 2 * Lh, 0.4), M("concrete_new"), bevel=0.03))
        sl = bmesh.new()
        for k in range(int(2 * Lh / 0.6)):
            bm_box(sl, (0, -Lh + 0.3 + 0.6 * k, bz + 0.38 + 0.04), (2.75, 0.26, 0.2))
        parts.append(mk("s.sleepers", sl, M("sleeper")))
        rz = bz + 0.38 + 0.14
        rl = bmesh.new()
        g = 1.676 / 2 + 0.036
        for sx in (-g, g):
            bm_box(rl, (sx, 0, rz + 0.012), (0.14, 2 * Lh, 0.025))
            bm_box(rl, (sx, 0, rz + 0.07), (0.03, 2 * Lh, 0.1))
            bm_box(rl, (sx, 0, rz + 0.135), (0.072, 2 * Lh, 0.045))
        parts.append(mk("s.rails", rl, M("rail")))
        rail_top = rz + 0.158
        # walkways + handrails both sides
        hr = bmesh.new()
        for sx in (-1, 1):
            bm_box(hr, (sx * 3.05, 0, dz + 0.33), (0.9, 2 * Lh, 0.06))
            for k in range(int(2 * Lh / 2.5) + 1):
                bm_strut(hr, (sx * 3.45, -Lh + 2.5 * k + 0.2, dz + 0.33), (sx * 3.45, -Lh + 2.5 * k + 0.2, dz + 1.45), 0.035, 6)
            for hz_ in (dz + 0.9, dz + 1.45):
                bm_strut(hr, (sx * 3.45, -Lh, hz_), (sx * 3.45, Lh, hz_), 0.03, 6)
        parts.append(mk("s.handrail", hr, M("truss"), smooth=True))
        # OHE: one mast near the pier end, cantilever, contact + messenger wire along the full span
        oh, ins, wr = bmesh.new(), bmesh.new(), bmesh.new()
        my_ = -Lh + 1.5; mxp = -3.75
        bm_box(oh, (mxp, my_, dz + 0.1), (0.7, 0.7, 0.3))                 # bracket on the deck edge
        bm_box(oh, (mxp, my_, rail_top + 3.6), (0.26, 0.26, 8.0))
        hw_, cw = rail_top + 7.0, rail_top + 5.6
        bm_strut(oh, (mxp, my_, hw_), (0.2, my_, hw_ + 0.05), 0.05, 8)
        bm_strut(oh, (mxp, my_, cw + 0.3), (0.2, my_, cw + 0.3), 0.05, 8)
        bm_strut(oh, (mxp, my_, hw_ - 0.1), (-1.2, my_, cw + 0.3), 0.03, 6)
        bm_strut(oh, (0.2, my_, cw + 0.3), (0.35, my_, cw + 0.02), 0.025, 6)
        for p in ((mxp + 0.4, my_, hw_), (mxp + 0.4, my_, cw + 0.3)):
            for k in range(4):
                bm_cyl(ins, (p[0] + 0.06 * k, p[1], p[2]), 0.09, 0.03, rot=(0, math.pi / 2, 0), seg=12)
        for xw, zw in ((0.25, hw_ - 0.05), (0.3, cw)):
            bm_strut(wr, (xw, -Lh, zw), (xw, Lh, zw), 0.012, 5)
        for k in range(1, 9):
            yk = -Lh + 2 * Lh * k / 9
            bm_strut(wr, (0.27, yk, cw), (0.27, yk, hw_ - 0.05 - 1.0 * math.sin(math.pi * k / 9) * 0), 0.006, 4)
        parts.append(mk("s.ohe_mast", oh, M("ohe"), smooth=True))
        parts.append(mk("s.ohe_insulators", ins, M("insul"), smooth=True))
        parts.append(mk("s.ohe_wires", wr, M("wire")))
        extra = {"deck_z": round(dz + 0.3, 3), "rail_z": round(rail_top, 3), "contact_wire_z": round(cw, 3),
                 "gauge": 1.676, "track_x": 0.0}
    o = J(parts, "Span.%s" % kind)
    root = W.group("Span_%s" % kind, [o])
    root["kind"] = kind; root["length"] = SPAN; root["bearing_z"] = BEARING_Z; root["axis"] = "Y"
    root["deck_z"] = extra["deck_z"]
    if extra.get("rail_z") is not None:
        for k, v in extra.items():
            root[k] = v
    root["place_note"] = "root z = waterline; put span roots at y = pier_y + %.1f" % (SPAN / 2)
    return root


# ================================================================ 5. theodolite / total station on tripod
def theodolite():
    SY = M("survey_y")
    tp = []
    hz0 = 1.17
    tp.append(W.cyl("t.headplate", (0, 0, hz0 + 0.02), 0.1, 0.05, M("alu"), seg=24, bevel=0.008))
    tp.append(W.cyl("t.headbody", (0, 0, hz0 - 0.03), 0.12, 0.06, SY, seg=3, bevel=0.015))
    lb, lm, ls = bmesh.new(), bmesh.new(), bmesh.new()
    for i in range(3):
        a = math.radians(90 + 120 * i)
        top = Vector((0.1 * math.cos(a), 0.1 * math.sin(a), hz0 - 0.03))
        foot = Vector((0.58 * math.cos(a), 0.58 * math.sin(a), 0.0))
        d = (foot - top); dn = d.normalized()
        side = Vector((-math.sin(a), math.cos(a), 0))
        mid = top + d * 0.58
        for s in (-1, 1):   # twin wooden rails of the upper leg
            bm_bar(lb, top + side * 0.028 * s, mid + side * 0.022 * s, 0.022, 0.035, ref=side)
        bm_bar(lb, top + d * 0.3 - side * 0.03, top + d * 0.3 + side * 0.03, 0.03, 0.03, ref=dn)
        bm_bar(lm, mid - d * 0.1, top + d * 0.94, 0.03, 0.03, ref=side)            # sliding lower leg
        bm_box(ls, tuple(mid), (0.055, 0.055, 0.045))                               # leg clamp (steel)
        bm_strut(ls, top + d * 0.93, foot + Vector((0, 0, -0.03)), 0.017, 8, r2=0.003)
        bm_strut(ls, top + d * 0.9 - side * 0.0, top + d * 0.9 + Vector((math.cos(a), math.sin(a), 0)) * 0.07, 0.012, 6)  # foot peg
    tp.append(mk("t.legs_wood", lb, SY, bevel=0.006))
    tp.append(mk("t.legs_low", lm, M("alu")))
    tp.append(mk("t.shoes", ls, M("steel"), smooth=True))
    pb = bmesh.new()
    bm_strut(pb, (0, 0, hz0 - 0.06), (0, 0, 0.28), 0.0025, 4)
    bm_cyl(pb, (0, 0, 0.25), 0.022, 0.06, seg=12, r2=0.0)
    tp.append(mk("t.plumb", pb, M("brass")))
    tripod = J(tp, "Theo.tripod")
    # instrument head: tribrach (static, on the tripod) + alidade (pans on Z) + telescope (tilts on X)
    tr = []
    tr.append(W.cyl("i.tribrach", (0, 0, hz0 + 0.065), 0.075, 0.03, M("dark"), seg=3, bevel=0.012))
    for i in range(3):
        a = math.radians(30 + 120 * i)
        tr.append(W.cyl("i.screw", (0.06 * math.cos(a), 0.06 * math.sin(a), hz0 + 0.095), 0.018, 0.035, M("dark"), seg=12))
    tr.append(W.cyl("i.base", (0, 0, hz0 + 0.12), 0.07, 0.03, M("inst_g"), seg=32, bevel=0.006))
    tribrach = J(tr, "Theo.tribrach")
    pz = hz0 + 0.135                                      # pan pivot
    tz = 1.55                                             # trunnion axis = eyepiece height
    hd = []
    hd.append(W.cyl("i.panbase", (0, 0, 0.012), 0.072, 0.024, M("dark"), seg=32, bevel=0.005))
    hd.append(W.box("i.body", (0, 0, 0.09), (0.17, 0.15, 0.15), M("inst_w"), bevel=0.025))
    for sy_ in (-1, 1):
        hd.append(W.box("i.panel", (0, sy_ * 0.076, 0.09), (0.13, 0.012, 0.1), M("inst_g"), bevel=0.006))
        hd.append(W.box("i.screen", (0.0, sy_ * 0.083, 0.11), (0.08, 0.004, 0.045), M("screen"), bevel=0.002))
        kb = bmesh.new()
        for i in range(4):
            for j in range(2):
                bm_box(kb, (-0.03 + 0.02 * i, sy_ * 0.084, 0.065 - 0.016 * j), (0.012, 0.004, 0.009))
        hd.append(mk("i.keys", kb, M("dark")))
    tl = tz - pz                                          # trunnion height in head space
    for sx in (-1, 1):
        hd.append(W.box("i.standard", (sx * 0.075, 0, (0.13 + tl + 0.06) / 2), (0.035, 0.11, tl + 0.06 - 0.13), M("inst_w"), bevel=0.012))
        hd.append(W.cyl("i.knob", (sx * 0.1, 0, tl), 0.022, 0.02, M("dark"), rot=(0, math.pi / 2, 0), seg=16))
    hb = bmesh.new()
    for sx in (-0.075, 0.075):
        bm_strut(hb, (sx, 0, tl + 0.05), (sx, 0, tl + 0.1), 0.012, 8)
    bm_strut(hb, (-0.075, 0, tl + 0.1), (0.075, 0, tl + 0.1), 0.014, 8)
    hd.append(mk("i.handle", hb, M("dark"), smooth=True))
    head = J(hd, "Theo.head")
    head.location = (0, 0, pz); head.parent = tripod
    sc = []
    sc.append(W.cyl("s.tube", (0, 0.01, 0), 0.042, 0.17, M("inst_w"), rot=(math.pi / 2, 0, 0), seg=28, bevel=0.006))
    sc.append(W.cyl("s.objective", (0, 0.1, 0), 0.046, 0.03, M("inst_g"), rot=(math.pi / 2, 0, 0), seg=28, bevel=0.004))
    sc.append(W.cyl("s.lensglass", (0, 0.116, 0), 0.036, 0.004, M("lens"), rot=(math.pi / 2, 0, 0), seg=28))
    sc.append(W.cyl("s.eyetube", (0, -0.1, 0), 0.022, 0.06, M("dark"), rot=(math.pi / 2, 0, 0), seg=20))
    sc.append(W.cyl("s.eyecup", (0, -0.132, 0), 0.026, 0.016, M("rubber"), rot=(math.pi / 2, 0, 0), seg=20, bevel=0.004))
    sc.append(W.box("s.sight", (0, 0.0, 0.052), (0.014, 0.08, 0.016), M("dark"), bevel=0.003))
    sc.append(W.cyl("s.trunnion", (0, 0, 0), 0.016, 0.15, M("dark"), rot=(0, math.pi / 2, 0), seg=12))
    scope = J(sc, "Theo.scope")
    scope.parent = head; scope.location = (0, 0, tz - pz)
    root = W.group("Theodolite", [tripod, tribrach, head, scope])
    for o in (tripod, tribrach):
        o.parent = root
    tribrach.parent = tripod
    root["eyepiece"] = [0.0, -0.14, tz]
    root["pan_pivot_z"] = round(pz, 3); root["tilt_axis_z"] = tz; root["sight_dir"] = "+Y (scope), eyepiece at -Y"
    return root


# ================================================================ 6. ranging rod + survey kit
def ranging_rod():
    rb = bmesh.new(); bm_cyl(rb, (0, 0, 1.0), 0.02, 2.0, seg=16)
    rod = mk("Rod.pole", rb, stripes("rod", "#c8372f", "#efece4", 0.5, "Z", rough=0.45), smooth=True)
    sb = bmesh.new()
    bm_cyl(sb, (0, 0, 0.04), 0.0225, 0.08, seg=16)                 # steel collar
    bm_cyl(sb, (0, 0, -0.06), 0.0, 0.12, seg=16, r2=0.0225)        # pointed shoe, planted below ground
    bm_cyl(sb, (0, 0, 2.003), 0.0205, 0.008, seg=16)
    shoe = mk("Rod.shoe", sb, M("steel"), smooth=True)
    o = J([rod, shoe], "Rod")
    root = W.group("RangingRod", [o])
    root["length"] = 2.0; root["top_z"] = 2.007; root["bands"] = 0.5; root["shoe_tip_z"] = -0.12
    return root


def survey_kit():
    objs = []
    # folding table
    tz = 0.72
    objs.append(W.box("k.top", (0, 0, tz), (0.8, 0.5, 0.025), M("plywood"), bevel=0.008))
    objs.append(W.box("k.apron", (0, 0, tz - 0.035), (0.76, 0.46, 0.045), M("alu"), bevel=0.005))
    lg = bmesh.new()
    for sx in (-0.33, 0.33):
        bm_strut(lg, (sx, -0.2, tz - 0.05), (sx, 0.2, 0.0), 0.014, 8)
        bm_strut(lg, (sx, 0.2, tz - 0.05), (sx, -0.2, 0.0), 0.014, 8)
        bm_strut(lg, (sx, -0.22, 0.01), (sx, 0.22, 0.01), 0.012, 8)
    objs.append(mk("k.legs", lg, M("alu"), smooth=True))
    # clipboard + paper + pencil
    objs.append(W.box("k.clipboard", (-0.15, 0.0, tz + 0.018), (0.24, 0.33, 0.008), M("board"), bevel=0.003))
    objs.append(W.box("k.paper", (-0.15, -0.012, tz + 0.023), (0.21, 0.28, 0.002), M("paper")))
    objs.append(W.box("k.clip", (-0.15, 0.15, tz + 0.03), (0.1, 0.03, 0.015), M("steel"), bevel=0.004))
    objs.append(W.cyl("k.pencil", (-0.07, -0.05, tz + 0.03), 0.004, 0.17, M("survey_y"), rot=(math.pi / 2, 0, 0.4), seg=6))
    # closed-case fibreglass measuring tape (round yellow case, dark hub, fold-out crank, tape end with ring)
    rx, ry, rz = 0.2, 0.04, tz + 0.0125
    case = W.lathe("k.tape_case", [(0.0, 0.0), (0.085, 0.0), (0.095, 0.008), (0.098, 0.022), (0.095, 0.036), (0.085, 0.044), (0.0, 0.044)],
                   M("tape"), loc=(rx, ry, rz), seg=40)
    case.data.shade_smooth(); objs.append(case)
    objs.append(W.cyl("k.tape_hub", (rx, ry, rz + 0.046), 0.04, 0.008, M("dark"), seg=28, bevel=0.003))
    fb = bmesh.new()
    bm_bar(fb, (rx, ry, rz + 0.052), (rx + 0.065, ry + 0.02, rz + 0.052), 0.012, 0.018, ref=(0, 0, 1))    # crank arm
    bm_cyl(fb, (rx + 0.065, ry + 0.02, rz + 0.07), 0.009, 0.035, seg=10)                                  # crank knob
    bm_box(fb, (rx - 0.1, ry, rz + 0.022), (0.02, 0.03, 0.03))                                            # tape mouth
    objs.append(mk("k.tape_parts", fb, M("dark"), smooth=True))
    tb_ = bmesh.new()
    bm_box(tb_, (rx - 0.135, ry - 0.01, rz + 0.003), (0.06, 0.016, 0.003), rot=(0, 0, 0.2))                 # tape end lying out
    objs.append(mk("k.tape_strip", tb_, M("paper")))
    rg = W.lathe("k.tape_ring", [(0.012, 0.0), (0.018, 0.0), (0.018, 0.004), (0.012, 0.004)], M("brass"), loc=(rx - 0.175, ry - 0.02, rz), seg=16)
    objs.append(rg)
    # field umbrella (8 red / white panels) on a pole beside the table
    ux, uy, uh = 0.55, 0.25, 2.15
    objs.append(W.cyl("k.u_pole", (ux, uy, uh / 2), 0.016, uh, M("alu"), seg=10))
    objs.append(W.cyl("k.u_stand", (ux, uy, 0.04), 0.03, 0.08, M("dark"), seg=10))
    ub_r, ub_w = bmesh.new(), bmesh.new()
    R, nseg = 1.05, 8
    for i in range(nseg):
        a0, a1 = 2 * math.pi * i / nseg, 2 * math.pi * (i + 1) / nseg
        b = ub_r if i % 2 == 0 else ub_w
        apex = b.verts.new((ux, uy, uh + 0.3))
        rows = 6; prev = [apex]
        for r in range(1, rows + 1):
            f = r / rows; zz = uh + 0.3 - 0.42 * f ** 1.6
            ring = []
            for k in range(5):
                a = a0 + (a1 - a0) * k / 4
                dip = 0.05 * f * math.sin(math.pi * k / 4) * 0.8
                rr = R * f * (1 - 0.06 * math.sin(math.pi * k / 4) * f)
                ring.append(b.verts.new((ux + rr * math.cos(a), uy + rr * math.sin(a), zz - dip * 0)))
            if r == 1:
                for k in range(4):
                    b.faces.new((apex, ring[k], ring[k + 1]))
            else:
                for k in range(4):
                    b.faces.new((prev[k], ring[k], ring[k + 1], prev[k + 1]))
            prev = ring
    for b, mm, nm in ((ub_r, W.mat("br_umb_r", "#c3423a", 0.7, vary=0.05), "k.umb_red"), (ub_w, W.mat("br_umb_w", "#eee8da", 0.7, vary=0.04), "k.umb_white")):
        o = mk(nm, b, mm, smooth=True); s = o.modifiers.new("solid", "SOLIDIFY"); s.thickness = 0.008; objs.append(o)
    rb = bmesh.new()
    for i in range(nseg):
        a = 2 * math.pi * i / nseg
        bm_strut(rb, (ux, uy, uh + 0.3), (ux + R * math.cos(a), uy + R * math.sin(a), uh + 0.3 - 0.42), 0.006, 4)
        bm_strut(rb, (ux, uy, uh - 0.25), (ux + 0.45 * math.cos(a), uy + 0.45 * math.sin(a), uh + 0.3 - 0.42 * 0.4 ** 1.6 - 0.01), 0.005, 4)
    bm_ico(rb, (ux, uy, uh + 0.33), 0.025, 1)
    objs.append(mk("k.umb_ribs", rb, M("dark"), smooth=True))
    # prism pole on a tripod stand
    px, py = -1.25, 0.55
    objs.append(W.cyl("k.pp_low", (px, py, 0.55), 0.0165, 1.1, stripes("pp_band", "#c8372f", "#efece4", 0.1, "Z", rough=0.45), seg=14))
    objs.append(W.cyl("k.pp_up", (px, py, 1.55), 0.014, 0.95, M("survey_y"), seg=14))
    objs.append(W.cyl("k.pp_clamp", (px, py, 1.1), 0.025, 0.05, M("dark"), seg=14))
    objs.append(W.cyl("k.pp_bubble", (px + 0.035, py, 1.32), 0.025, 0.03, M("dark"), seg=14))
    objs.append(W.cyl("k.pp_bubble_g", (px + 0.035, py, 1.336), 0.019, 0.004, W.mat("br_bubble", "#9ad08a", 0.1, vary=0), seg=14))
    pz = 2.08
    objs.append(W.cyl("k.prism_hous", (px, py, pz), 0.065, 0.045, M("prism"), rot=(math.pi / 2, 0, 0), seg=28, bevel=0.008))
    objs.append(W.cyl("k.prism_glass", (px, py + 0.024, pz), 0.05, 0.006, M("lens"), rot=(math.pi / 2, 0, 0), seg=28))
    objs.append(W.box("k.prism_yoke", (px, py, pz - 0.07), (0.03, 0.03, 0.07), M("dark"), bevel=0.005))
    objs.append(W.box("k.prism_target", (px, py - 0.03, pz + 0.12), (0.12, 0.006, 0.12), stripes("target", "#d8ac35", "#2a2a2a", 0.03, "X"), bevel=0.003))
    tb = bmesh.new()
    for i in range(3):
        a = math.radians(90 + 120 * i)
        bm_strut(tb, (px, py, 1.08), (px + 0.5 * math.cos(a), py + 0.5 * math.sin(a), 0.0), 0.012, 8)
    objs.append(mk("k.pp_tripod", tb, M("alu"), smooth=True))
    o = J(objs, "Kit.set")
    root = W.group("SurveyKit", [o])
    root["table_top_z"] = tz + 0.013; root["clipboard"] = [-0.15, 0.0, tz + 0.025]; root["prism"] = [px, py, pz]
    root["umbrella"] = [ux, uy, uh + 0.3]
    return root


# ================================================================ previews
def capsule(loc):
    c = W.cyl("_cap", (loc[0], loc[1], 0.85), 0.21, 1.28, W.mat("_capm", "#4f6fa8", 0.5, vary=0), seg=20)
    a = W.sphere("_capa", (loc[0], loc[1], 1.49), (0.21, 0.21, 0.21), W.mat("_capm", "#4f6fa8"), seg=20, rings=10)
    b = W.sphere("_capb", (loc[0], loc[1], 0.21), (0.21, 0.21, 0.21), W.mat("_capm", "#4f6fa8"), seg=20, rings=10)
    return [c, a, b]


def shot(path, ground="#cdb58c", **kw):
    bpy.context.view_layer.update()
    if W._MATS.get("_ground_col", "#cdb58c") != ground:
        m = W._MATS.pop("_ground", None)
        if m:
            bpy.data.materials.remove(m)
        W._MATS["_ground_col"] = ground
    W.preview(os.path.join(OUT, path), ground=ground, **kw)
    print("WROTE", path)


def reset():
    W.clear()
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)


def prev(name):
    reset()
    if name == "foundation":
        r = foundation_stone(); print("tris", tris(r)); capsule((-1.5, 1.6))
        shot("bridge_foundation_34.png", yaw=215, pitch=14)
        shot("bridge_foundation_detail.png", target=(0.1, 0.1, 1.0), dist=3.6, yaw=200, pitch=10)
    elif name == "crane":
        r = crane(); print("tris", tris(r)); capsule((3.6, 2.5))
        shot("bridge_crane_34.png", yaw=230, pitch=12)
        shot("bridge_crane_detail.png", target=(0, 0.5, 2.2), dist=14, yaw=215, pitch=12)
        bpy.data.objects["Crane.upper"].rotation_euler.z = math.radians(70)
        bpy.data.objects["Crane.boom"].rotation_euler.x = math.radians(45)
        bpy.data.objects["Crane.hook"].location.z = 3.0
        shot("bridge_crane_slewed.png", yaw=160, pitch=10)
        shot("bridge_crane_rear.png", target=(0, -2, 2.0), dist=14, yaw=-30, pitch=12)
    elif name == "pier":
        for st in (0, 1, 2):
            reset(); r = pier(st); print("pier", st, "tris", tris(r)); capsule((6.0, 3.6))
            shot("bridge_pier_s%d.png" % st, ground="#56707a", target=(0, 0, 7.5), dist=52, yaw=215, pitch=12)
        reset(); r = pier(2, lod=True); print("pier lod tris", tris(r))
        reset(); pier(1); capsule((-3.2, 2.6)); capsule((-1.0, 3.6))
        shot("bridge_pier_detail.png", ground="#56707a", target=(-3.2, 0, 6.0), dist=16, yaw=200, pitch=12)
    elif name == "span":
        for kind in ("road", "rail"):
            reset()
            a = pier(2); a.location.y = -SPAN / 2
            b = pier(2); b.location.y = SPAN / 2
            s = span(kind); print(kind, "tris", tris(s), dict(s.items()))
            cap = capsule((-1.2 if kind == 'road' else 2.9, -6.0)); dz = s["deck_z"] if kind == "road" else s["deck_z"] + 0.06
            for o in cap:
                o.location.z += dz
            cap2 = capsule((7.5, -24.0))
            shot("bridge_span_%s_34.png" % kind, ground="#56707a", target=(0, 0, 10), dist=95, yaw=240, pitch=10)
            shot("bridge_span_%s_detail.png" % kind, ground="#56707a", target=(0, -8, dz + 1.5), dist=20, yaw=215, pitch=14)
    elif name == "theo":
        r = theodolite(); print("tris", tris(r)); capsule((-0.25, -0.7))
        rod = ranging_rod(); rod.location = (1.0, 0.6, 0)
        shot("bridge_theodolite_34.png", target=(0.2, 0, 0.95), dist=4.6, yaw=215, pitch=8)
        shot("bridge_theodolite_detail.png", target=(0, 0, 1.42), dist=0.95, yaw=235, pitch=10)
    elif name == "kit":
        r = survey_kit(); print("tris", tris(r)); capsule((1.4, -0.6))
        for i, x in enumerate((-2.2, -2.8)):
            rd = ranging_rod(); rd.location = (x, 1.2 + 0.4 * i, 0)
        shot("bridge_surveykit_34.png", yaw=205, pitch=12)
        shot("bridge_surveykit_detail.png", target=(0.05, 0, 0.8), dist=2.0, yaw=200, pitch=25)
    elif name == "line":
        stages = [2, 2, 2, 1, 1, 0]
        for i, st in enumerate(stages):
            r = pier(st, lod=(i == 2)); r.location.y = SPAN * i
        for i in range(2):
            s = span("road"); s.location.y = SPAN * i + SPAN / 2
        capsule((7.0, -3.5))
        shot("bridge_pierline.png", ground="#56707a", target=(0, 120, 6), dist=150, yaw=25, pitch=16, lens=40)


def build_all():
    reset()
    lay = [(foundation_stone, (0, 0)), (crane, (14, 0)), (theodolite, (-4, 0)), (ranging_rod, (-5, 0)),
           (survey_kit, (-7, 0)), (lambda: pier(0), (40, 0)), (lambda: pier(1), (55, 0)), (lambda: pier(2), (70, 0)),
           (lambda: pier(2, lod=True), (85, 0)), (lambda: span("road"), (70, -60)), (lambda: span("rail"), (90, -60))]
    for fn, (x, y) in lay:
        r = fn(); r.location = (x, y, 0); print(r.name, "tris", tris(r))
    W.save(os.path.join(HERE, "bridge.blend"))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    if argv[0] == "all":
        build_all()
    elif argv[0] == "prev":
        for n in argv[1:]:
            prev(n)
