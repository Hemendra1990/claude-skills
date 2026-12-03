# boats.py - Gangasagar world: the two-deck passenger launch, the Bengal country boat (nouka) and the river jetty.
# Blender 5.2, run:  Blender -b --factory-startup --python boats.py -- [all | prev_launch | prev_boat | prev_jetty]
# Conventions (BRIEF.md): metres, Z up, front/bow = +Y, origin on the waterline (z = 0 = mean water), root EMPTY per prop.
import sys, math, random
sys.path.insert(0, "/Users/hemendra/gangasagar-short/world")
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import wkit as W

OUT = "/Users/hemendra/gangasagar-short/world/out"
BLEND = "/Users/hemendra/gangasagar-short/world/props/boats.blend"


# ====================================================================== small geometry helpers
def mk(name, verts, faces, mats, idx=None, smooth=True):
    """Mesh from pydata with several materials; idx = per-face material index list."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    for m in mats:
        me.materials.append(m)
    for i, p in enumerate(me.polygons):
        p.use_smooth = smooth
        if idx:
            p.material_index = idx[i]
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def tube(name, pts, r, m, seg=8, cap=True, smooth=True):
    """Round tube along a polyline (parallel-transport frames). r = float or list per point."""
    P = [Vector(p) for p in pts]; n = len(P)
    rs = r if isinstance(r, (list, tuple)) else [r] * n
    T = []
    for i in range(n):
        a = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        T.append(a.normalized())
    ref = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = T[0].cross(ref).normalized()
    verts, faces = [], []
    for i in range(n):
        if i > 0:
            N = (T[i - 1].rotation_difference(T[i]) @ N).normalized()
        B = T[i].cross(N)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            verts.append(P[i] + rs[i] * (math.cos(a) * N + math.sin(a) * B))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    if cap:
        faces.append(tuple(reversed(range(seg)))); faces.append(tuple(range((n - 1) * seg, n * seg)))
    return mk(name, verts, faces, [m], smooth=smooth)


def torus(name, R, r, loc, rot, mats, su=20, sv=8, matfn=None):
    M = Euler(rot).to_matrix()
    verts, faces, idx = [], [], []
    for i in range(su):
        u = 2 * math.pi * i / su
        for j in range(sv):
            v = 2 * math.pi * j / sv
            p = Vector(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v)))
            verts.append(M @ p + Vector(loc))
    for i in range(su):
        for j in range(sv):
            a = i * sv + j; b = i * sv + (j + 1) % sv; c = ((i + 1) % su) * sv + (j + 1) % sv; d = ((i + 1) % su) * sv + j
            faces.append((a, d, c, b)); idx.append(matfn(i) if matfn else 0)
    return mk(name, verts, faces, mats, idx)


def slab(name, ys, xl, xr, ztop, th, m, nc=4, camber=0.0, bm=None):
    """Deck plate following an outline: for each y, x from xl(y) to xr(y); top cambered by `camber` at the middle."""
    L = len(ys); C = nc + 1; verts = []
    for bot in (0, 1):
        for y in ys:
            a, b = xl(y), xr(y)
            for j in range(C):
                u = j / nc; x = a + (b - a) * u
                z = ztop + camber * (1 - (2 * u - 1) ** 2) - (th if bot else 0)
                verts.append((x, y, z))
    t = lambda i, j: i * C + j
    bo = lambda i, j: L * C + i * C + j
    F, I = [], []
    for i in range(L - 1):
        for j in range(nc):
            F.append((t(i, j), t(i, j + 1), t(i + 1, j + 1), t(i + 1, j))); I.append(0)
            F.append((bo(i, j), bo(i + 1, j), bo(i + 1, j + 1), bo(i, j + 1))); I.append(1 if bm else 0)
        F.append((t(i, nc), bo(i, nc), bo(i + 1, nc), t(i + 1, nc)))
        F.append((t(i, 0), t(i + 1, 0), bo(i + 1, 0), bo(i, 0)))
    for j in range(nc):
        F.append((t(0, j), bo(0, j), bo(0, j + 1), t(0, j + 1)))
        F.append((t(L - 1, j), t(L - 1, j + 1), bo(L - 1, j + 1), bo(L - 1, j)))
    I += [0] * (len(F) - len(I))
    return mk(name, verts, F, [m, bm] if bm else [m], I)


def ribbon(name, top, bot, m):
    """Vertical band between two polylines of equal length."""
    n = len(top); verts = list(top) + list(bot)
    F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    o = mk(name, verts, F, [m])
    s = o.modifiers.new("solid", "SOLIDIFY"); s.thickness = 0.03; s.offset = 0
    return o


def linspace(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def cosspace(a, b, n):
    return [a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * i / (n - 1))) for i in range(n)]


def resample(pl, n):
    """Resample a 2D polyline to n points evenly by arc length."""
    d = [0.0]
    for a, b in zip(pl, pl[1:]):
        d.append(d[-1] + math.dist(a, b))
    out = []
    for k in range(n):
        s = d[-1] * k / (n - 1)
        for i in range(len(pl) - 1):
            if d[i + 1] >= s - 1e-9:
                f = 0 if d[i + 1] == d[i] else (s - d[i]) / (d[i + 1] - d[i])
                out.append((pl[i][0] + (pl[i + 1][0] - pl[i][0]) * f, pl[i][1] + (pl[i + 1][1] - pl[i][1]) * f))
                break
    return out


def solidify(o, t, off=0.0):
    s = o.modifiers.new("solid", "SOLIDIFY"); s.thickness = t; s.offset = off; s.use_even_offset = True
    return o


def capsule(name, loc, h=1.7, r=0.22):
    prof = [(0.001, 0)] + [(r * math.sin(a), r - r * math.cos(a)) for a in linspace(0.2, math.pi / 2, 6)]
    prof += [(r * math.cos(a), h - r + r * math.sin(a)) for a in linspace(0, math.pi / 2 - 0.2, 6)] + [(0.001, h)]
    return W.lathe(name, prof, W.mat("_capsule", "#e0703a", 0.5, vary=0), loc=loc, seg=20)


# ====================================================================== materials
def band_mat(name, stops, zr=(-3.0, 8.0), interp="CONSTANT", rough=0.6, vary=0.07, streak=0.0, metal=0.0):
    """Colour by object-space Z (waterline bands, tide marks). stops = [(z, hex), ...] ascending.
    streak > 0 jitters the band edges vertically (drips / wet streaks)."""
    if name in W._MATS:
        return W._MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, Lk = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sep.inputs[0])
    zsock = sep.outputs[2]
    if streak > 0:
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (7.0, 7.0, 0.6)
        Lk.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 3.0
        Lk.new(mp.outputs[0], nz.inputs["Vector"])
        sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = 0.5
        Lk.new(nz.outputs["Fac"], sub.inputs[0])
        mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = streak
        Lk.new(sub.outputs[0], mul.inputs[0])
        add = N.new("ShaderNodeMath"); add.operation = "ADD"; Lk.new(zsock, add.inputs[0]); Lk.new(mul.outputs[0], add.inputs[1])
        zsock = add.outputs[0]
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = zr[0]; mr.inputs["From Max"].default_value = zr[1]
    Lk.new(zsock, mr.inputs["Value"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = interp
    el = cr.color_ramp.elements
    pos = [(z - zr[0]) / (zr[1] - zr[0]) for z, _ in stops]
    el[0].position = 0.0; el[0].color = W.srgb(stops[0][1])
    el[1].position = pos[1] if len(stops) > 1 else 1.0; el[1].color = W.srgb(stops[1][1] if len(stops) > 1 else stops[0][1])
    for p, (_, h) in zip(pos[2:], stops[2:]):
        e = el.new(p); e.color = W.srgb(h)
    Lk.new(mr.outputs[0], cr.inputs[0])
    col = cr.outputs[0]
    if vary > 0:
        nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 2.5; nz2.inputs["Detail"].default_value = 2.0
        Lk.new(tc.outputs["Object"], nz2.inputs["Vector"])
        mr2 = N.new("ShaderNodeMapRange"); mr2.inputs["To Min"].default_value = 1 - vary; mr2.inputs["To Max"].default_value = 1 + vary
        Lk.new(nz2.outputs["Fac"], mr2.inputs["Value"])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
        Lk.new(col, mx.inputs[6]); Lk.new(mr2.outputs[0], mx.inputs[7]); col = mx.outputs[2]
    Lk.new(col, b.inputs["Base Color"])
    W._MATS[name] = m
    return m


def weave_mat(name, a, b_, scale=28.0):
    """Bamboo matting: fine checker of two straw tones (reads as woven at film distance)."""
    if name in W._MATS:
        return W._MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, Lk = m.node_tree.nodes, m.node_tree.links
    bs = N["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.8
    tc = N.new("ShaderNodeTexCoord"); ck = N.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = W.srgb(a); ck.inputs["Color2"].default_value = W.srgb(b_)
    Lk.new(tc.outputs["Object"], ck.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; Lk.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.8; mr.inputs["To Max"].default_value = 1.12
    Lk.new(nz.outputs["Fac"], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    Lk.new(ck.outputs["Color"], mx.inputs[6]); Lk.new(mr.outputs[0], mx.inputs[7]); Lk.new(mx.outputs[2], bs.inputs["Base Color"])
    W._MATS[name] = m
    return m


LAUNCH_COLS = [  # hull, superstructure, antifouling, lower deck, upper deck
    ("#3e6d9e", "#ece8df", "#7a3d32", "#7f4c3c", "#7b8576"),
    ("#3f7d55", "#e9dcbc", "#7a3d32", "#7f4c3c", "#7b7f70"),
    ("#874536", "#eeeae2", "#4a4a4e", "#6d5a48", "#77807a"),
]


# ====================================================================== 1. the two-deck launch
L_DECK = 0.85      # lower deck top
L_UP = 3.20        # upper deck top
L_ROOF = 5.45      # underside of canopy roof
L_UP_Y = (-12.2, 8.6)   # upper deck extent


def l_hb(y):  # half-breadth at the sheer
    if y > 4.0:
        t = min(1.0, (y - 4.0) / 9.0); return max(0.05, 3.25 * (1 - t ** 1.9) ** 0.75)
    if y < -8.0:
        t = min(1.0, (-8.0 - y) / 5.0); return 3.25 * (1 - 0.55 * t ** 2.2) ** 0.5
    return 3.25


def l_zs(y):  # sheer height (top of hull plating / bulwark)
    z = 1.25
    if y > 3:
        z += 0.65 * ((y - 3) / 10) ** 2
    if y < -7:
        z += 0.2 * ((-7 - y) / 6) ** 2
    return z


def l_zb(y):  # bottom (keel line)
    if y > 5:
        return -1.2 + 1.45 * min(1, (y - 5) / 8) ** 2.2
    if y < -9:
        return -1.2 + 1.35 * min(1, (-9 - y) / 4) ** 1.6
    return -1.2


def l_vb(y):  # 0 = round bilge section, 1 = sharp V
    if y > 4:
        return min(1, (y - 4) / 9) ** 1.1
    if y < -9:
        return 0.3 * min(1, (-9 - y) / 4)
    return 0.0


def l_section(y, n=14):
    """Starboard half section from keel to sheer: n resampled points + the sheer point (top band = 0.22 m)."""
    hb, zs, zb = l_hb(y), l_zs(y), l_zb(y)
    ztop = zs - 0.22
    hbB = hb * 0.95; rb = max(0.05, min(0.55, (ztop - zb) * 0.4))
    rnd = [(0.0, zb), (max(0.0, hbB - rb) * 0.85, zb + 0.05)]
    for k in range(1, 7):
        a = -math.pi / 2 + (math.pi / 2) * k / 6
        rnd.append((hbB - rb + rb * math.cos(a), zb + rb + rb * math.sin(a)))
    rnd.append((hb, ztop))
    vee = [(hb * (s ** 0.75), zb + (ztop - zb) * s) for s in linspace(0, 1, 12)]
    A, B = resample(rnd, n), resample(vee, n); v = l_vb(y)
    pts = [(a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v) for a, b in zip(A, B)]
    pts.append((hb, zs))
    return pts


def l_hb_at(y, z):
    s = l_section(y)
    if z <= s[0][1]:
        return 0.0
    for (x0, z0), (x1, z1) in zip(s, s[1:]):
        if z0 <= z <= z1:
            return x0 + (x1 - x0) * ((z - z0) / (z1 - z0) if z1 > z0 else 0)
    return s[-1][0]


def launch(variant=0):
    hc, sc_, af, dlo, dup = LAUNCH_COLS[variant % 3]
    v = str(variant % 3)
    M = dict(
        hull=band_mat("L_hull" + v, [(-3, af), (-0.02, "#26272a"), (0.2, hc)], rough=0.45, vary=0.05),
        stripe=W.mat("L_stripe" + v, "#f1eee6", 0.45, vary=0.03),
        sup=W.mat("L_sup" + v, sc_, 0.5, vary=0.05),
        acc=W.mat("L_acc" + v, hc, 0.45, vary=0.05),
        dlo=W.mat("L_dlo" + v, dlo, 0.75, vary=0.1),
        dup=W.mat("L_dup" + v, dup, 0.75, vary=0.1),
        under=W.mat("L_under" + v, "#d9d4c8", 0.7, vary=0.06),
        dark=W.mat("L_dark", "#2b2c2f", 0.5, vary=0.04),
        tyre=W.mat("L_tyre", "#222224", 0.85, vary=0.08),
        rope=W.mat("L_rope", "#b49a6c", 0.9, vary=0.1),
        ringO=W.mat("L_ringO", "#e8742c", 0.45, vary=0.03),
        ringW=W.mat("L_ringW", "#f2efe8", 0.45, vary=0.02),
        glass=W.mat("L_glass", "#34505c", 0.12, vary=0.0),
        brass=W.mat("L_brass", "#b08a3a", 0.35, metal=0.8, vary=0.03),
        flag=W.mat("L_flag", "#e8892f", 0.6, vary=0.05),
        wood=W.mat("L_wood", "#5e3f2a", 0.7, vary=0.12),
    )
    st = []  # static parts (joined at the end)

    # ---- hull shell (lofted stations, open top) ----
    ys = cosspace(-13.0, 13.0, 66)
    rings = []
    for y in ys:
        s = l_section(y)
        half = [Vector((x, y, z)) for x, z in s]
        rings.append([Vector((-p.x, y, p.z)) for p in reversed(half[1:])] + half)
    K = len(rings[0]); verts = [p for r in rings for p in r]; F, I = [], []
    for i in range(len(rings) - 1):
        for k in range(K - 1):
            F.append((i * K + k, i * K + k + 1, (i + 1) * K + k + 1, (i + 1) * K + k))
            I.append(1 if k in (0, K - 2) else 0)
    # transom + stem caps with their own verts (flat shading edge)
    for ri, rev in ((0, True), (len(rings) - 1, False)):
        base = len(verts); verts += rings[ri]
        f = tuple(range(base, base + K)); F.append(tuple(reversed(f)) if rev else f); I.append(0)
    hull = mk("Launch.hull", verts, F, [M["hull"], M["stripe"]], I)
    solidify(hull, 0.05)
    # keel bar + aft skeg (supports rudder heel + shields the propeller)
    kp = [(0, y, l_zb(y) - 0.06) for y in linspace(-10.2, 11.5, 30)]
    st.append(tube("L_keel", kp, 0.08, M["hull"], seg=8))
    sk = [(0.0, -9.6, -1.25), (0.0, -10.6, -1.45), (0.0, -11.9, -1.62), (0.0, -12.55, -1.62)]
    skeg = W.from_pydata("L_skeg", [(0, -9.4, -1.15), (0, -10.6, -1.45), (0, -12.55, -1.62), (0, -12.55, -1.5), (0, -11.75, -1.5), (0, -10.6, -1.1)],
                         [(0, 1, 2, 3, 4, 5)], M["hull"], smooth=False)
    solidify(skeg, 0.12); st.append(skeg)
    st.append(tube("L_shaft", [(0, -9.6, -1.05), (0, -11.1, -1.18)], 0.06, M["brass"], seg=10))

    # rubbing strake all round at deck level (dark timber) + bulwark capping (white)
    def rim(z, off, y0=-12.9, y1=12.6):
        side = [(l_hb_at(y, z) + off, y, z) for y in cosspace(y0, y1, 40)]
        port = [(-x, y, zz) for x, y, zz in reversed(side)]
        tw = l_hb_at(-13.0, z) + off
        aft = [(x, -13.0 - off * 0.6, z) for x in linspace(-tw * 0.85, tw * 0.85, 6)]
        return port + aft + side
    st.append(tube("L_rubstrake", rim(0.62, 0.05), 0.085, M["wood"], seg=8))
    cap = []
    for y in cosspace(-12.95, 12.85, 46):
        cap.append((l_hb(y), y, l_zs(y) + 0.02))
    capP = [(-x, y, z) for x, y, z in reversed(cap)]
    st.append(tube("L_cap", capP + cap, 0.055, M["stripe"], seg=8, cap=False))

    # ---- lower deck ----
    dys = linspace(-12.75, 12.3, 46)
    st.append(slab("L_deck_lo", dys, lambda y: -(l_hb_at(y, L_DECK) - 0.02), lambda y: l_hb_at(y, L_DECK) - 0.02, L_DECK, 0.12, M["dlo"], nc=2))

    # ---- upper deck with stair opening (aft starboard) ----
    xo = lambda y: min(3.30, l_hb(y) + 0.05)
    SA, SB, SX = -11.75, -8.95, 1.45       # opening y-range and inner x
    st.append(slab("L_deck_up_a", linspace(L_UP_Y[0], SA, 4), lambda y: -xo(y), xo, L_UP, 0.16, M["dup"], nc=2, bm=M["under"]))
    st.append(slab("L_deck_up_m", linspace(SA, SB, 4), lambda y: -xo(y), lambda y: SX, L_UP, 0.16, M["dup"], nc=2, bm=M["under"]))
    st.append(slab("L_deck_up_f", linspace(SB, L_UP_Y[1], 24), lambda y: -xo(y), xo, L_UP, 0.16, M["dup"], nc=2, bm=M["under"]))
    # painted fascia plate round the upper deck edge (hull colour band - the launch's signature stripe)
    oy = linspace(L_UP_Y[0], L_UP_Y[1], 30)
    ring_pts = [(xo(y) + 0.02, y) for y in oy] + [(-xo(y) - 0.02, y) for y in reversed(oy)]
    ring_pts.append(ring_pts[0])
    st.append(ribbon("L_fascia_up", [(x, y, L_UP + 0.06) for x, y in ring_pts], [(x, y, L_UP - 0.34) for x, y in ring_pts], M["acc"]))

    # ---- canopy roof (cambered, overhanging) + fascia ----
    xc = lambda y: xo(y) + 0.18
    cy = linspace(L_UP_Y[0] - 0.3, L_UP_Y[1] + 0.35, 30)
    roof = slab("L_roof", cy, lambda y: -xc(y), xc, L_ROOF + 0.1, 0.08, M["under"], nc=8, camber=0.22)
    st.append(roof)
    rtop = slab("L_rooftop", cy, lambda y: -xc(y) - 0.01, lambda y: xc(y) + 0.01, L_ROOF + 0.135, 0.02, M["acc"], nc=8, camber=0.22)
    st.append(rtop)
    rp = [(xc(y) + 0.02, y) for y in cy] + [(-xc(y) - 0.02, y) for y in reversed(cy)]; rp.append(rp[0])
    st.append(ribbon("L_fascia_roof", [(x, y, L_ROOF + 0.16) for x, y in rp], [(x, y, L_ROOF - 0.12) for x, y in rp], M["sup"]))

    # ---- posts: lower deck -> upper deck, upper deck -> roof ----
    for y in linspace(-11.6, 8.3, 9):
        xp = min(l_hb_at(y, L_DECK) , l_hb(y)) - 0.16
        for s in (-1, 1):
            st.append(W.box("L_post_lo", (s * xp, y, (L_DECK + L_UP - 0.16) / 2), (0.13, 0.13, L_UP - 0.16 - L_DECK), M["sup"], bevel=0.02))
            st.append(W.box("L_post_up", (s * (xo(y) - 0.1), y, (L_UP + L_ROOF) / 2), (0.12, 0.12, L_ROOF - L_UP + 0.1), M["sup"], bevel=0.02))
    # knee brackets under the upper deck overhang
    for y in linspace(-11.6, 8.3, 9):
        xp = min(l_hb_at(y, L_DECK), l_hb(y)) - 0.16
        for s in (-1, 1):
            st.append(tube("L_knee", [(s * xp, y, L_UP - 0.75), (s * (xo(y) - 0.05), y, L_UP - 0.2)], 0.035, M["sup"], seg=6))

    # ---- railings ----
    def rail_line(pts2, zb_fn, h, posts_every=1.2, mids=(0.5,), r=0.032, mat=None, name="L_rail"):
        mat = mat or M["sup"]
        top = [(x, y, zb_fn(x, y) + h) for x, y in pts2]
        st.append(tube(name + "_top", top, r * 1.25, mat, seg=8))
        for f in mids:
            st.append(tube(name + "_mid", [(x, y, zb_fn(x, y) + h * f) for x, y in pts2], r, mat, seg=6))
        d = [0.0]
        for a, b in zip(pts2, pts2[1:]):
            d.append(d[-1] + math.dist(a, b))
        nposts = max(2, int(d[-1] / posts_every) + 1)
        for k in range(nposts):
            s_ = d[-1] * k / (nposts - 1)
            for i in range(len(pts2) - 1):
                if d[i + 1] >= s_ - 1e-9:
                    f = 0 if d[i + 1] == d[i] else (s_ - d[i]) / (d[i + 1] - d[i])
                    x = pts2[i][0] + (pts2[i + 1][0] - pts2[i][0]) * f; y = pts2[i][1] + (pts2[i + 1][1] - pts2[i][1]) * f
                    z0 = zb_fn(x, y)
                    st.append(tube(name + "_post", [(x, y, z0), (x, y, z0 + h)], r, mat, seg=6))
                    break

    # lower deck: rail on top of the bulwark, aft + both sides as far as the foredeck
    sideL = [(l_hb(y) - 0.02, y) for y in cosspace(-12.9, 11.0, 30)]
    aftL = [(x, -13.0) for x in linspace(-l_hb(-12.95) + 0.02, l_hb(-12.95) - 0.02, 5)]
    lowpath = [(-x, y) for x, y in reversed(sideL)] + aftL[1:-1] + sideL
    rail_line(lowpath, lambda x, y: l_zs(y) + 0.06, 0.62, posts_every=1.15, mids=(0.5,), name="L_rlo")
    # upper deck rail (all round except the wheelhouse front, which has its own)
    up_side = [(xo(y) - 0.06, y) for y in linspace(L_UP_Y[0] + 0.05, L_UP_Y[1] - 0.05, 26)]
    up_path = [(-x, y) for x, y in reversed(up_side)] + [(x, L_UP_Y[0] + 0.05) for x in linspace(-xo(L_UP_Y[0]) + 0.1, xo(L_UP_Y[0]) - 0.1, 5)][1:-1] + up_side
    rail_line(up_path, lambda x, y: L_UP, 1.0, posts_every=1.2, mids=(0.33, 0.66), name="L_rup")
    # guard rail round the stair opening on the upper deck
    rail_line([(SX - 0.04, SA + 0.05), (SX - 0.04, SB - 0.6)], lambda x, y: L_UP, 1.0, posts_every=1.0, mids=(0.5,), name="L_rst")
    rail_line([(SX - 0.04, SA + 0.05), (xo(SA) - 0.06, SA + 0.05)], lambda x, y: L_UP, 1.0, posts_every=1.0, mids=(0.5,), name="L_rst2")
    # foredeck rails on bow bulwark
    # ---- stair lower -> upper deck (rises forward, aft starboard) ----
    sx0, sx1 = SX + 0.08, 2.4
    y_bot, y_top = SA + 0.15, SB - 0.05
    nst = 11
    for k in range(nst):
        f = (k + 0.5) / nst
        yk = y_bot + (y_top - y_bot) * f; zk = L_DECK + (L_UP - L_DECK) * (k + 1) / (nst + 1)
        st.append(W.box("L_tread", ((sx0 + sx1) / 2, yk, zk), (sx1 - sx0, 0.26, 0.05), M["dup"], bevel=0.01))
    for xx in (sx0 - 0.04, sx1 + 0.04):
        st.append(tube("L_stringer", [(xx, y_bot - 0.1, L_DECK), (xx, y_top + 0.05, L_UP - 0.05)], 0.05, M["sup"], seg=6))
        st.append(tube("L_handrail", [(xx, y_bot - 0.05, L_DECK + 0.95), (xx, y_top, L_UP + 0.95), (xx, y_top + 0.45, L_UP + 0.95)], 0.03, M["sup"], seg=6))
        st.append(tube("L_handpost", [(xx, y_bot - 0.05, L_DECK), (xx, y_bot - 0.05, L_DECK + 0.95)], 0.03, M["sup"], seg=6))

    # ---- wheelhouse (bow end of upper deck): framed windows, open-ish, wheel inside ----
    wy0, wy1, wx = 5.0, L_UP_Y[1] - 0.15, 1.6
    wz0, wz1, wz2 = L_UP, L_UP + 0.95, L_ROOF - 0.25
    th = 0.07
    st.append(W.box("L_wh_front_lo", (0, wy1, (wz0 + wz1) / 2), (2 * wx, th, wz1 - wz0), M["sup"], bevel=0.02))
    st.append(W.box("L_wh_front_hi", (0, wy1, (wz2 + L_ROOF) / 2), (2 * wx, th, L_ROOF - wz2), M["acc"], bevel=0.02))
    for s in (-1, 1):
        st.append(W.box("L_wh_side_lo", (s * wx, (wy0 + wy1) / 2, (wz0 + wz1) / 2), (th, wy1 - wy0, wz1 - wz0), M["sup"], bevel=0.02))
        st.append(W.box("L_wh_side_hi", (s * wx, (wy0 + wy1) / 2, (wz2 + L_ROOF) / 2), (th, wy1 - wy0, L_ROOF - wz2), M["acc"], bevel=0.02))
    st.append(W.box("L_wh_back_hi", (0, wy0, (wz2 + L_ROOF) / 2), (2 * wx, th, L_ROOF - wz2), M["acc"], bevel=0.02))
    st.append(W.box("L_wh_back_l", (-0.75, wy0, (wz0 + wz2) / 2), (1.7, th, wz2 - wz0), M["sup"], bevel=0.02))
    st.append(W.box("L_wh_back_r", (1.35, wy0, (wz0 + wz2) / 2), (0.5, th, wz2 - wz0), M["sup"], bevel=0.02))
    # window glass + mullions
    for xm in linspace(-wx, wx, 5):
        st.append(W.box("L_mull", (xm, wy1, (wz1 + wz2) / 2), (0.07, 0.09, wz2 - wz1), M["sup"]))
    st.append(W.box("L_glassF", (0, wy1, (wz1 + wz2) / 2), (2 * wx, 0.02, wz2 - wz1), M["glass"]))
    for s in (-1, 1):
        for ym in linspace(wy0, wy1, 4):
            st.append(W.box("L_mull", (s * wx, ym, (wz1 + wz2) / 2), (0.09, 0.07, wz2 - wz1), M["sup"]))
        st.append(W.box("L_glassS", (s * wx, (wy0 + wy1) / 2, (wz1 + wz2) / 2), (0.02, wy1 - wy0, wz2 - wz1), M["glass"]))
    st.append(W.box("L_console", (0, wy1 - 0.45, wz0 + 0.5), (1.6, 0.5, 1.0), M["wood"], bevel=0.03))
    st.append(torus("L_wheel", 0.32, 0.03, (0, wy1 - 0.85, wz0 + 1.15), (math.pi / 2, 0, 0), [M["wood"]], su=24, sv=6))
    for a in range(8):
        ang = a * math.pi / 4
        st.append(tube("L_spoke", [(0, wy1 - 0.85, wz0 + 1.15), (0.42 * math.cos(ang), wy1 - 0.85, wz0 + 1.15 + 0.42 * math.sin(ang))], 0.02, M["wood"], seg=5))
    st.append(W.cyl("L_wheel_hub", (0, wy1 - 0.8, wz0 + 1.15), 0.06, 0.2, M["brass"], rot=(math.pi / 2, 0, 0), seg=12))
    # searchlight + horn on the roof front
    st.append(W.cyl("L_lamp", (0.7, L_UP_Y[1] - 0.5, L_ROOF + 0.55), 0.17, 0.32, M["sup"], rot=(math.pi / 2, 0, 0), seg=16, bevel=0.02))
    st.append(W.cyl("L_lamp_post", (0.7, L_UP_Y[1] - 0.6, L_ROOF + 0.4), 0.04, 0.3, M["dark"], seg=8))
    st.append(W.cyl("L_horn", (-0.6, L_UP_Y[1] - 0.6, L_ROOF + 0.5), 0.05, 0.4, M["brass"], rot=(-math.pi / 2, 0, 0), r2=0.12, seg=12))
    # mast with spar
    my = 6.3; mz0 = L_ROOF + 0.3; mz1 = L_ROOF + 3.0
    st.append(W.cyl("L_mast", (0, my, (mz0 + mz1) / 2), 0.07, mz1 - mz0, M["sup"], seg=12, r2=0.05))
    st.append(W.cyl("L_spar", (0, my, mz1 - 0.7), 0.035, 1.6, M["sup"], rot=(0, math.pi / 2, 0), seg=8))
    st.append(W.sphere("L_masthead", (0, my, mz1 + 0.04), (0.08, 0.08, 0.08), M["ringW"], seg=12, rings=6))
    # exhaust pipe at the stern (port side), through both decks
    st.append(W.cyl("L_exhaust", (-2.05, -10.7, (L_DECK + L_ROOF + 1.3) / 2), 0.14, L_ROOF + 1.3 - L_DECK, M["dark"], seg=14))
    st.append(W.cyl("L_exhaust_cap", (-2.05, -10.7, L_ROOF + 1.33), 0.24, 0.06, M["dark"], seg=14))

    # ---- foredeck kit: bollards, capstan, rope coil, anchor ----
    for y in (10.0, -12.3):
        for s in (-1, 1):
            xb = s * (l_hb_at(y, L_DECK) - 0.45)
            for dy in (-0.18, 0.18):
                st.append(W.cyl("L_bollard", (xb, y + dy, L_DECK + 0.2), 0.09, 0.4, M["dark"], seg=12, bevel=0.02))
            st.append(W.box("L_bollard_base", (xb, y, L_DECK + 0.03), (0.3, 0.6, 0.06), M["dark"], bevel=0.02))
    st.append(W.cyl("L_capstan", (0, 11.0, L_DECK + 0.25), 0.22, 0.5, M["dark"], seg=16, r2=0.16, bevel=0.03))
    for k in range(4):
        st.append(torus("L_coil", 0.32 - 0.02 * k, 0.03, (-0.95, 9.4, L_DECK + 0.03 + 0.055 * k), (0, 0, 0), [M["rope"]], su=18, sv=6))
    # anchor hanging at the bow (simple stockless)
    st.append(W.box("L_anchor", (0.45, 12.25, 1.2), (0.09, 0.14, 0.55), M["dark"], rot=(0, 0, math.radians(30)), bevel=0.02))

    # ---- tyre fenders + ropes ----
    for s in (-1, 1):
        for y in linspace(-9.5, 8.5, 9):
            xh = l_hb_at(y, 0.45)
            zc = 0.42
            st.append(torus("L_tyre", 0.33, 0.12, (s * (xh + 0.13), y, zc), (0, math.pi / 2, 0), [M["tyre"]], su=18, sv=8))
            st.append(tube("L_tyrerope", [(s * (xh + 0.13), y, zc + 0.42), (s * (xh + 0.1), y, l_zs(y) * 0.6 + zc * 0.4), (s * (l_hb(y) + 0.06), y, l_zs(y) + 0.04)], 0.02, M["rope"], seg=5))
    # tyres hung across the stern too
    for x in (-1.2, 0.0, 1.2):
        st.append(torus("L_tyre", 0.33, 0.12, (x, -13.15, 0.75), (math.pi / 2, 0, 0), [M["tyre"]], su=18, sv=8))

    # ---- orange life rings on the rails ----
    lr = lambda i: 1 if (i % 5) == 0 else 0
    for s in (-1, 1):
        for y in (-7.0, -1.5, 3.5):
            st.append(torus("L_lifering", 0.30, 0.075, (s * (xo(y) + 0.02), y, L_UP + 0.5), (0, math.pi / 2, 0), [M["ringO"], M["ringW"]], su=20, sv=8, matfn=lr))
        for y in (-4.5, 1.5):
            st.append(torus("L_lifering", 0.30, 0.075, (s * (l_hb(y) + 0.03), y, l_zs(y) + 0.32), (0, math.pi / 2, 0), [M["ringO"], M["ringW"]], su=20, sv=8, matfn=lr))

    # ---- join statics by kind ----
    body = W.join(st, "Launch.structure")

    # ---- moving parts ----
    # propeller (spins about +Y), pivot at hub
    pp = (0.0, -11.35, -1.15)
    blades = [W.sphere("L_hub", (0, 0, 0), (0.12, 0.2, 0.12), M["brass"], seg=12, rings=8)]
    for k in range(4):
        a = k * math.pi / 2
        bl = W.sphere("L_blade", (0, 0, 0.21), (0.13, 0.025, 0.2), M["brass"], seg=10, rings=6)
        bm = Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(math.radians(25), 4, "Z")
        bl.data.transform(bm)
        blades.append(bl)
    prop = W.join(blades, "Launch.prop"); prop.location = pp
    # rudder (yaws about Z), pivot at the stock
    rp_ = (0.0, -12.55, -0.6)
    rud = W.box("Launch.rudder", (0, -0.45, -0.45), (0.08, 0.9, 1.05), M["hull"], bevel=0.03)
    rud.location = rp_
    stock = W.cyl("L_stock", (0, 0, 0.35), 0.05, 0.75, M["dark"], seg=10); stock.location = rp_
    rud = W.join([rud, stock], "Launch.rudder"); rud.data.transform(Matrix.Translation(Vector(rp_) * -1)); rud.location = rp_
    # flag (pennant, flies aft), pivot at mast top
    fp = (0.0, my, mz1 - 0.25)
    fv, ff = [], []
    nu = 7
    for i in range(nu):
        u = i / (nu - 1)
        h = 0.26 * (1 - 0.85 * u)
        x = 0.05 * math.sin(u * 2.4 * math.pi)
        fv += [(x, -0.08 - 0.95 * u, h), (x, -0.08 - 0.95 * u, -h)]
    for i in range(nu - 1):
        ff.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    flag = W.from_pydata("Launch.flag", fv, ff, M["flag"]); solidify(flag, 0.01); flag.location = fp

    rname = "Launch" if variant == 0 else "Launch_v%d" % variant
    for o, n in ((hull, "hull"), (body, "structure"), (prop, "prop"), (rud, "rudder"), (flag, "flag")):
        o.name = rname + "." + n
    root = W.group(rname, [hull, body, prop, rud, flag])
    for o in (hull, body, prop, rud, flag):
        o.parent = root
    root["variant"] = variant
    root["length"] = 26.0; root["beam"] = 6.5; root["draft"] = 1.62; root["air_draft"] = round(mz1 + 0.1, 2)
    root["deck_lower_z"] = L_DECK; root["deck_upper_z"] = L_UP
    root["deck_lower_rect"] = [-2.75, 2.75, -8.6, 5.8]     # clear of stair (aft starboard), posts and bow taper
    root["deck_upper_rect"] = [-2.75, 2.75, -8.6, 4.7]     # aft of the wheelhouse
    root["foredeck_rect"] = [-1.4, 1.4, 6.0, 10.2]  # tapering bow, z = deck_lower_z (narrow end at +Y)
    root["stair_bottom"] = [round((sx0 + sx1) / 2, 2), round(y_bot - 0.3, 2), L_DECK]
    root["stair_top"] = [round((sx0 + sx1) / 2, 2), round(y_top + 0.4, 2), L_UP]
    root["boarding_xy_port"] = [-3.3, 0.0]; root["boarding_xy_stbd"] = [3.3, 0.0]
    root["helm"] = [0.0, round(wy1 - 1.3, 2), L_UP]
    root["moving_parts"] = "%s.prop (spin local Y), %s.rudder (yaw local Z), %s.flag (flutter/yaw)" % (rname, rname, rname)
    return root


# ====================================================================== 2. Bengal country boat (nouka)
B_L = 4.5


def b_hb(y):
    return max(0.035, 1.02 * (1 - min(1, abs(y) / B_L) ** 2.0) ** 0.7)


def b_zs(y):
    k = 1.2 if y < 0 else 1.0
    return 0.55 + 1.05 * k * max(0.0, (abs(y) - 1.6) / 2.9) ** 2.4


def b_zb(y):
    return -0.32 + 1.25 * min(1, abs(y) / B_L) ** 3.2


def b_pt(y, s):  # section point: s 0 keel -> 1 sheer
    return (b_hb(y) * s ** 0.55, b_zb(y) + (b_zs(y) - b_zb(y)) * s)


def b_hb_at(y, z):
    zb, zs = b_zb(y), b_zs(y)
    if z <= zb:
        return 0.0
    s = min(1.0, (z - zb) / (zs - zb))
    return b_hb(y) * s ** 0.55


def country_boat():
    wA = W.mat("B_woodA", "#6e4a30", 0.75, vary=0.12, vary_scale=6)
    wB = W.mat("B_woodB", "#5d3d27", 0.75, vary=0.12, vary_scale=6)
    wC = W.mat("B_woodC", "#7a5436", 0.75, vary=0.12, vary_scale=6)
    tealb = W.mat("B_band", "#3f7a74", 0.6, vary=0.08)
    redb = W.mat("B_red", "#a3473a", 0.6, vary=0.08)
    bam = W.mat("B_bamboo", "#c2a165", 0.6, vary=0.12, vary_scale=8)
    mat_ = weave_mat("B_mat", "#b8975e", "#9c7c48", scale=30)
    clay = W.mat("B_clay", "#a85d3c", 0.8, vary=0.08)
    rope = W.mat("B_rope", "#b49a6c", 0.9, vary=0.1)
    dark = W.mat("B_dark", "#3b2a1e", 0.7, vary=0.08)
    st = []

    # ---- clinker strakes: 7 per side, each lower edge lapped outward ----
    ys = cosspace(-B_L, B_L, 44)
    NS = 7; lap = 0.022
    smats = [wA, wB, wC, wA, wB, wC, tealb]
    for k in range(NS):
        s0, s1 = k / NS, (k + 1) / NS
        sub = linspace(s0, s1, 3)
        verts, F = [], []
        for y in ys:
            ring = []
            for j, s in enumerate(sub):
                x, z = b_pt(y, s)
                o = lap * (1 - j / 2) * min(1, b_hb(y) / 0.3)
                ring.append((x + o, y, z - o * 0.3))
            port = [(-x, y, z) for x, y, z in reversed(ring)]
            verts += port + ring
        C = 6
        for i in range(len(ys) - 1):
            for j in range(C - 1):
                if j == 2:  # keel gap between port and stbd halves handled by bottom strake
                    if k > 0:
                        continue
                F.append((i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j))
        o = mk("B_strake%d" % k, verts, F, [smats[k]])
        solidify(o, 0.035, -1.0 if False else 0.0)
        st.append(o)
    # keel + upswept stem and stern posts (curl above the sheer)
    st.append(tube("B_keel", [(0, y, b_zb(y) - 0.03) for y in linspace(-4.2, 4.2, 20)], 0.05, dark, seg=8))
    for sgn in (1, -1):
        ye = sgn * B_L
        path = [(0, sgn * 4.0, b_zb(sgn * 4.0) - 0.02), (0, sgn * 4.35, b_zb(sgn * 4.35)), (0, ye, (b_zb(ye) + b_zs(ye)) / 2),
                (0, ye + sgn * 0.02, b_zs(ye)), (0, ye + sgn * 0.0, b_zs(ye) + 0.18), (0, ye - sgn * 0.08, b_zs(ye) + 0.3)]
        st.append(tube("B_stem", path, [0.06, 0.06, 0.06, 0.055, 0.045, 0.035], dark, seg=8))
    # gunwale rails (red-painted cap over the teal sheer strake)
    gw = [(b_hb(y) + 0.02, y, b_zs(y) + 0.02) for y in cosspace(-4.42, 4.42, 40)]
    st.append(tube("B_gunwale", gw, 0.035, redb, seg=8))
    st.append(tube("B_gunwale", [(-x, y, z) for x, y, z in gw], 0.035, redb, seg=8))
    # ribs inside
    for y in linspace(-3.3, 3.3, 14):
        rib = [b_pt(y, s) for s in linspace(1, 0, 7)]
        pts = [(-x * 0.96, y, z + 0.02) for x, z in rib] + [(x * 0.96, y, z + 0.02) for x, z in reversed(rib[:-1])]
        st.append(tube("B_rib", pts, 0.03, wB, seg=6))
    # thwarts
    for y in (-1.9, 1.9, 3.0):
        z = b_zs(y) - 0.1; xw = b_hb_at(y, z) - 0.02
        st.append(W.box("B_thwart", (0, y, z), (2 * xw, 0.22, 0.05), wC, bevel=0.01))
    # floorboards and the raised stern standing platform (Gopal)
    st.append(slab("B_floor", linspace(-2.2, 2.2, 14), lambda y: -b_hb_at(y, -0.12) + 0.03, lambda y: b_hb_at(y, -0.12) - 0.03, -0.12, 0.04, wC, nc=3))
    STZ = 0.50
    st.append(slab("B_sterndeck", linspace(-3.4, -2.25, 6), lambda y: -b_hb_at(y, STZ) + 0.02, lambda y: b_hb_at(y, STZ) - 0.02, STZ, 0.05, wA, nc=3))
    for yy in (-2.3, -3.25):
        xw = b_hb_at(yy, STZ - 0.1) - 0.03
        st.append(W.box("B_deckbeam", (0, yy, STZ - 0.1), (2 * xw, 0.1, 0.14), wB, bevel=0.01))
    st.append(slab("B_bowdeck", linspace(2.9, 3.85, 5), lambda y: -b_hb_at(y, 0.62) + 0.02, lambda y: b_hb_at(y, 0.62) - 0.02, 0.62, 0.05, wA, nc=3))

    # ---- chhoi: hooped bamboo-and-matting canopy amidships ----
    cy0, cy1 = -1.45, 1.35
    th_ = linspace(0.0, math.pi, 15)
    def arch(y, a=0.0):
        hw = b_hb(y) * 0.93 + a
        return [(hw * math.cos(t), y, 0.52 + (1.15 + a) * math.sin(t)) for t in th_]
    rings = [arch(y) for y in linspace(cy0 - 0.08, cy1 + 0.08, 12)]
    C = len(th_); verts = [p for r in rings for p in r]
    F = [(i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j) for i in range(len(rings) - 1) for j in range(C - 1)]
    shell = mk("B_chhoi", verts, F, [mat_]); solidify(shell, 0.025)
    st.append(shell)
    for y in linspace(cy0, cy1, 9):
        st.append(tube("B_hoop", arch(y, 0.025), 0.022, bam, seg=6))
    for t in (math.pi / 2, math.pi / 4, 3 * math.pi / 4):
        st.append(tube("B_purlin", [(b_hb(y) * 0.93 * math.cos(t) * 1.03, y, 0.52 + 1.19 * math.sin(t)) for y in linspace(cy0 - 0.15, cy1 + 0.15, 6)], 0.02, bam, seg=6))
    for s in (-1, 1):
        st.append(tube("B_eave", [(s * (b_hb(y) * 0.93 + 0.03), y, 0.54) for y in linspace(cy0 - 0.1, cy1 + 0.1, 6)], 0.025, bam, seg=6))
    # lantern hanging under the front hoop, clay water pot, rope coil, rolled mat
    st.append(tube("B_lantern_cord", [(0, cy1, 1.65), (0, cy1, 1.4)], 0.006, rope, seg=4))
    st.append(W.cyl("B_lantern", (0, cy1, 1.3), 0.07, 0.2, W.mat("B_tin", "#7d8078", 0.4, metal=0.6, vary=0.05), seg=10))
    st.append(W.sphere("B_lantern_glass", (0, cy1, 1.3), (0.075, 0.075, 0.08), W.mat("B_lglass", "#f2d38a", 0.2, emit=("#ffcf7a", 0.6), vary=0.0), seg=10, rings=6))
    st.append(W.lathe("B_pot", [(0.001, 0), (0.12, 0.02), (0.18, 0.12), (0.17, 0.22), (0.08, 0.3), (0.07, 0.36), (0.09, 0.38)], clay, loc=(0.05, 2.0, -0.08), seg=20))
    for k in range(3):
        st.append(torus("B_coil", 0.22 - 0.02 * k, 0.025, (-0.1, 3.4, 0.65 + 0.045 * k), (0, 0, 0), [rope], su=16, sv=6))
    st.append(W.cyl("B_rolledmat", (-0.45, 2.0, -0.02), 0.11, 0.9, mat_, rot=(math.pi / 2, 0, 0.3), seg=14))
    # oar-rest post at the stern quarter (rowlock)
    rl = (0.42, -3.55, b_zs(-3.55) + 0.02)
    st.append(W.cyl("B_rowlock", (rl[0], rl[1], rl[2] + 0.12), 0.04, 0.3, dark, seg=8))
    st.append(torus("B_rowlock_loop", 0.07, 0.018, (rl[0], rl[1], rl[2] + 0.27), (0, math.pi / 2, 0), [rope], su=12, sv=5))

    body = W.join(st, "Boat.body")

    # ---- moving parts ----
    # steering oar (haal): origin at rowlock, handle forward-up to Gopal, blade aft-down in the water
    piv = Vector((rl[0], rl[1], rl[2] + 0.25))
    d = Vector((0.08, -0.85, -0.52)).normalized()
    shaft = tube("Boat.oar", [tuple(-1.45 * d), tuple(2.45 * d)], 0.035, bam, seg=8)
    blade = W.box("B_blade", (0, 0, 0), (0.035, 1.1, 0.34), wC, bevel=0.015)
    q = d.to_track_quat("Y", "Z")
    blade.data.transform(Matrix.Translation(2.55 * d) @ q.to_matrix().to_4x4())
    grip = W.cyl("B_oargrip", (0, 0, 0), 0.045, 0.3, dark, seg=8)
    grip.data.transform(Matrix.Translation(-1.3 * d) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    oar = W.join([shaft, blade, grip], "Boat.oar"); oar.location = piv
    # bamboo pole (lagi): origin at the hand grip; rests along the canopy ridge pointing forward
    gp = Vector((0.12, -0.55, 1.73))
    nodes = linspace(-1.0, 5.0, 9)
    pole = tube("Boat.pole", [(0, y, -0.012 * (y + 1.0)) for y in linspace(-1.0, 5.0, 10)], [0.038 - 0.0015 * i for i in range(10)], bam, seg=8)
    rings_ = [torus("B_node", 0.037 - 0.0008 * i, 0.008, (0, y, -0.012 * (y + 1.0)), (math.pi / 2, 0, 0), [bam], su=10, sv=4) for i, y in enumerate(nodes[1:-1])]
    pole = W.join([pole] + rings_, "Boat.pole"); pole.location = gp

    body.name = "Boat.body"; oar.name = "Boat.oar"; pole.name = "Boat.pole"
    root = W.group("CountryBoat", [body, oar, pole])
    for o in (body, oar, pole):
        o.parent = root
    root["length"] = 9.0 + 0.2; root["beam"] = round(2 * b_hb(0) + 0.07, 2); root["draft"] = 0.40
    root["stand_z"] = STZ; root["stand_xy"] = [0.0, -2.8]
    root["seat_z"] = round(b_zs(1.9) - 0.075, 2); root["floor_z"] = -0.08
    root["canopy_y"] = [cy0, cy1]; root["canopy_top_z"] = 1.67
    root["oar_pivot"] = list(map(lambda v: round(v, 3), piv)); root["oar_handle"] = list(map(lambda v: round(v, 3), piv - 1.3 * d))
    root["pole_grip"] = list(map(lambda v: round(v, 3), gp))
    root["moving_parts"] = "Boat.oar (pivot rowlock: yaw Z sweeps blade, pitch X lifts it), Boat.pole (pivot hand grip)"
    return root


# ====================================================================== 3. river jetty
def jetty(length=40):
    J = length / 2.0
    DZ = 3.5
    conc_tide = band_mat("J_conc_tide", [(-3, "#5a4a37"), (-2.1, "#3e4331"), (-0.7, "#4d6a3c"), (0.9, "#5a5a4f"), (1.6, "#878377"), (1.85, "#b8b3a6")],
                         interp="LINEAR", rough=0.85, vary=0.08, streak=0.35)
    wood_tide = band_mat("J_wood_tide", [(-3, "#4a3a2a"), (-2.1, "#3a3a28"), (-0.7, "#4a5f34"), (0.9, "#4d4032"), (1.6, "#6b5038"), (1.85, "#8b6a48")],
                         interp="LINEAR", rough=0.85, vary=0.1, streak=0.35)
    planks = [W.mat("J_plankA", "#9a7650", 0.8, vary=0.12, vary_scale=5), W.mat("J_plankB", "#8a6844", 0.8, vary=0.12, vary_scale=5),
              W.mat("J_plankC", "#a7845c", 0.8, vary=0.12, vary_scale=5)]
    beam_w = W.mat("J_beam", "#6b5038", 0.8, vary=0.1)
    conc = W.mat("J_conc", "#b8b3a6", 0.85, vary=0.07)
    railw = W.mat("J_rail", "#efe9dc", 0.6, vary=0.05)
    railb = W.mat("J_railB", "#3e6d9e", 0.5, vary=0.05)
    dark = W.mat("J_dark", "#2c2d2f", 0.6, vary=0.05)
    tyre = W.mat("L_tyre", "#222224", 0.85, vary=0.08)
    rope = W.mat("L_rope", "#b49a6c", 0.9, vary=0.1)
    lampm = W.mat("J_lamp", "#fff3d6", 0.3, emit=("#ffe6b0", 0.3), vary=0.0)
    random.seed(7)
    st = []
    y0, y1 = -J, J              # deck from the shore abutment to the seaward end
    HW = 2.0                    # half width of the stem
    head0 = J - 6.0             # T-head (berth) from here to the end
    HH = 3.6                    # half width of the head
    PTOP = DZ - 0.81            # top of piles (under headstock)
    tide = []                   # parts with tide-banded material (joined into one object; origin = root)

    # ---- bents: concrete piles + concrete headstock + timber X bracing ----
    bent_ys = [y0 + 1.5 + k * 5.0 for k in range(int((head0 - y0 - 1.5) / 5.0) + 1)] + [head0 + 0.3, head0 + 3.0, y1 - 0.3]
    for by in bent_ys:
        hw = HH if by >= head0 else HW
        xs = [-hw + 0.25, hw - 0.25] if by < head0 else [-hw + 0.25, -1.1, 1.1, hw - 0.25]
        for x in xs:
            tide.append(W.cyl("J_pile", (x, by, (PTOP - 2.5) / 2), 0.25, PTOP + 2.5, conc_tide, seg=16))
        tide.append(W.box("J_headstock", (0, by, PTOP + 0.22), (2 * hw + 0.2, 0.5, 0.45), conc_tide, bevel=0.04))
        # X bracing between outer piles (timber)
        for a, b in zip(xs, xs[1:]):
            for (za, zb) in ((-0.6, 2.4), (2.4, -0.6)):
                p0 = Vector((a, by - 0.3, za)); p1 = Vector((b, by - 0.3, zb)); c = (p0 + p1) / 2; dv = p1 - p0
                br = W.box("J_brace", (0, 0, 0), (dv.length, 0.08, 0.22), wood_tide, bevel=0.015)
                br.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.atan2(dv.z, dv.x), 4, "Y").inverted())
                tide.append(br)
            tide.append(W.box("J_wale", ((a + b) / 2, by - 0.3, 0.9), (abs(b - a) + 0.5, 0.1, 0.25), wood_tide, bevel=0.015))
    # abutment at the shore end
    tide.append(W.box("J_abutment", (0, y0 - 0.6, (DZ - 0.1 - 2.5) / 2), (2 * HW + 1.2, 1.6, DZ - 0.1 + 2.5), conc_tide, bevel=0.06))
    # timber stringers along the jetty
    for x in linspace(-HW + 0.3, HW - 0.3, 5):
        st.append(W.box("J_stringer", (x, (y0 + y1) / 2, DZ - 0.06 - 0.15), (0.16, y1 - y0, 0.3), beam_w, bevel=0.015))
    for x in linspace(-HH + 0.3, HH - 0.3, 8):
        st.append(W.box("J_stringer", (x, (head0 + y1) / 2, DZ - 0.06 - 0.15), (0.16, y1 - head0, 0.3), beam_w, bevel=0.015))
    # edge fascia beams (dark timber) along the stem sides
    for s in (-1, 1):
        st.append(W.box("J_edge", (s * (HW + 0.05), (y0 + head0) / 2, DZ - 0.15), (0.1, head0 - y0, 0.3), beam_w, bevel=0.015))
    # ---- plank deck ----
    y = y0 - 1.4; pw = 0.24
    while y < y1 - pw / 2:
        hw = HH if y > head0 else HW
        z = DZ - 0.03 + random.uniform(-0.008, 0.008)
        st.append(W.box("J_plank", (random.uniform(-0.02, 0.02), y + pw / 2, z), (2 * hw + 0.12 + random.uniform(-0.04, 0.04), pw - 0.025, 0.06),
                        planks[random.randrange(3)], bevel=0.01))
        y += pw

    # ---- railings: white timber posts, blue-painted rails ----
    def rail(pts2, posts_every=2.0):
        d = [0.0]
        for a, b in zip(pts2, pts2[1:]):
            d.append(d[-1] + math.dist(a, b))
        n = max(2, int(round(d[-1] / posts_every)) + 1)
        for k in range(n):
            s_ = d[-1] * k / (n - 1)
            for i in range(len(pts2) - 1):
                if d[i + 1] >= s_ - 1e-9:
                    f = 0 if d[i + 1] == d[i] else (s_ - d[i]) / (d[i + 1] - d[i])
                    x = pts2[i][0] + (pts2[i + 1][0] - pts2[i][0]) * f; yy = pts2[i][1] + (pts2[i + 1][1] - pts2[i][1]) * f
                    st.append(W.box("J_rpost", (x, yy, DZ + 0.55), (0.11, 0.11, 1.1), railw, bevel=0.015))
                    break
        for h in (1.02, 0.55):
            st.append(tube("J_rail", [(x, yy, DZ + h) for x, yy in pts2], 0.04, railb, seg=8))
    SY0, SY1 = 2.6, 3.9         # rail gap at the top of the stair (+X side)
    rail([(-HW + 0.05, y0 - 0.6), (-HW + 0.05, head0 - 0.05), (-HH + 0.05, head0 - 0.05), (-HH + 0.05, y1 - 2.0)])
    rail([(HW - 0.05, y0 - 0.6), (HW - 0.05, SY0)])
    rail([(HW - 0.05, SY1), (HW - 0.05, head0 - 0.05), (HH - 0.05, head0 - 0.05), (HH - 0.05, y1 - 2.0)])
    # ---- seaward berth: bollards, timber fender piles, tyres ----
    for x in (-2.6, 0.0, 2.6):
        st.append(W.cyl("J_bollard", (x, y1 - 0.5, DZ + 0.22), 0.14, 0.44, dark, seg=14, bevel=0.03))
        st.append(W.cyl("J_bollard_cap", (x, y1 - 0.5, DZ + 0.46), 0.19, 0.06, dark, seg=14, bevel=0.02))
    for x in linspace(-HH + 0.3, HH - 0.3, 7):
        tide.append(W.box("J_fender", (x, y1 + 0.18, (DZ + 0.2 - 2.5) / 2), (0.25, 0.25, DZ + 0.2 + 2.5), wood_tide, bevel=0.03))
    for x in linspace(-HH + 0.9, HH - 0.9, 5):
        for z in (2.3, 0.6):
            st.append(torus("J_tyre", 0.36, 0.13, (x, y1 + 0.45, z), (math.pi / 2, 0, 0), [tyre], su=18, sv=8))
            st.append(tube("J_tyrerope", [(x, y1 + 0.45, z + 0.45), (x, y1 + 0.32, DZ - 0.05)], 0.02, rope, seg=5))
    # ---- steps down to the water (+X side), concrete with landing at low water ----
    sx0, sx1 = HW + 0.05, HW + 1.35
    zt, zbot = DZ, -1.5
    nsteps = 27; rise = (zt - zbot) / (nsteps + 1); run = 0.3
    ys0 = SY1 + 0.1
    # top landing at deck level outside the rail gap
    st.append(W.box("J_toplanding", ((sx0 + sx1) / 2, (SY0 + ys0) / 2, DZ - 0.1), (sx1 - sx0, ys0 - SY0 + 0.1, 0.2), conc, bevel=0.02))
    st.append(tube("J_toprail", [(sx1 + 0.02, ys0, DZ + 1.0), (sx1 + 0.02, SY0, DZ + 1.0), (sx0, SY0, DZ + 1.0)], 0.035, railb, seg=8))
    for pt in ((sx1 + 0.02, SY0), (sx0 + 0.05, SY0), (sx1 + 0.02, ys0)):
        st.append(tube("J_toppost", [(pt[0], pt[1], DZ), (pt[0], pt[1], DZ + 1.0)], 0.035, railw, seg=6))
    for yy in ((SY0 + ys0) / 2,):
        tide.append(W.cyl("J_spile", (sx0 + 0.65, yy, (DZ - 0.2 - 2.5) / 2), 0.17, DZ - 0.2 + 2.5, conc_tide, seg=12))
    for k in range(nsteps):
        yk = ys0 + run * (k + 0.5); zk = zt - rise * (k + 1)
        tide.append(W.box("J_step", ((sx0 + sx1) / 2, yk, zk - 0.09), (sx1 - sx0, run + 0.02, 0.22), conc_tide, bevel=0.02))
    ylast = ys0 + run * nsteps
    tide.append(W.box("J_landing", ((sx0 + sx1) / 2, ylast + 0.7, zbot - 0.1), (sx1 - sx0 + 0.3, 1.4, 0.25), conc_tide, bevel=0.03))
    # stair stringer slab (sloping) + its piles
    p0 = Vector(((sx0 + sx1) / 2, ys0, zt - 0.3)); p1 = Vector(((sx0 + sx1) / 2, ylast, zbot - 0.3))
    c = (p0 + p1) / 2; dv = p1 - p0
    sl = W.box("J_stairslab", (0, 0, 0), (sx1 - sx0, dv.length, 0.25), conc_tide, bevel=0.03)
    sl.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.atan2(dv.z, dv.y), 4, "X"))
    tide.append(sl)
    for yy in (ys0 + 2.5, ys0 + 5.2, ylast + 0.7):
        zt_ = zt - (yy - ys0) / (ylast - ys0) * (zt - zbot) - 0.4 if yy < ylast else zbot - 0.2
        for x in (sx0 + 0.25, sx1 - 0.25):
            tide.append(W.cyl("J_spile", (x, yy, (zt_ - 2.5) / 2), 0.17, zt_ + 2.5, conc_tide, seg=12))
    # stair handrail on the outer side
    hr = [(sx1 + 0.02, ys0 - 0.2, zt + 0.95), (sx1 + 0.02, ylast, zbot + 0.95), (sx1 + 0.02, ylast + 1.3, zbot + 0.95)]
    st.append(tube("J_stairrail", hr, 0.035, railb, seg=8))
    for f in linspace(0, 1, 6):
        yy = ys0 + (ylast - ys0) * f; zz = zt - (zt - zbot) * f
        st.append(tube("J_stairpost", [(sx1 + 0.02, yy, zz), (sx1 + 0.02, yy, zz + 0.95)], 0.03, railw, seg=6))
    # ---- lamp posts (shore side) ----
    for ly in (y0 + 6, y0 + 18, head0 + 1.0):
        x = -HW + 0.25
        st.append(W.cyl("J_lamppost", (x, ly, DZ + 2.1), 0.06, 4.2, dark, seg=10, r2=0.045))
        st.append(tube("J_lamparm", [(x, ly, DZ + 4.1), (x + 0.25, ly, DZ + 4.35), (x + 0.6, ly, DZ + 4.3)], 0.03, dark, seg=6))
        st.append(W.cyl("J_lamphood", (x + 0.6, ly, DZ + 4.22), 0.16, 0.1, dark, seg=14, r2=0.05))
        st.append(W.sphere("J_lampbulb", (x + 0.6, ly, DZ + 4.15), (0.08, 0.08, 0.06), lampm, seg=10, rings=6))

    tideo = W.join(tide, "Jetty.piles")
    body = W.join(st, "Jetty.deck")
    root = W.group("Jetty", [tideo, body])
    for o in (tideo, body):
        o.parent = root
    root["deck_z"] = DZ; root["length"] = round(y1 - (y0 - 1.4), 2); root["width"] = 2 * HW; root["head_width"] = 2 * HH
    root["shore_y"] = round(y0 - 1.4, 2); root["head_y"] = [head0, y1]; root["berth_face_y"] = round(y1 + 0.45 + 0.5, 2)
    root["pile_bottom_z"] = -2.5; root["high_water_z"] = 1.6; root["mean_water_z"] = 0.0; root["low_water_z"] = -1.9; root["stair_landing_z"] = round(zbot + 0.03, 2)
    root["deck_rect"] = [-HW + 0.2, HW - 0.2, y0, y1 - 0.8]
    root["stair_top"] = [round((sx0 + sx1) / 2, 2), SY0 + 0.2, DZ]; root["stair_bottom"] = [round((sx0 + sx1) / 2, 2), round(ylast + 0.7, 2), round(zbot + 0.03, 2)]
    root["moving_parts"] = "none"
    return root


# ====================================================================== build + previews
def tri_count(root):
    dg = bpy.context.evaluated_depsgraph_get(); n = 0
    for o in root.children_recursive:
        if o.type == "MESH":
            me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); n += len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
    return n


def build_all():
    W.clear()
    out = []
    for v in range(3):
        r = launch(v); r.location = (v * 9.0, 0, 0); out.append(r)
    b = country_boat(); b.location = (30.0, 0, 0); out.append(b)
    j = jetty(); j.location = (-12.0, 0, 0); out.append(j)
    for r in out:
        print("TRIS", r.name, tri_count(r))
    W.save(BLEND)
    return out


def _lift(root, dz):
    root.location.z += dz


def prev_launch():
    W.clear(); r = launch(0)
    print("TRIS launch", tri_count(r))
    caps = [capsule("_cap", (3.9, 2.0, 0.0)), capsule("_cap1", (0.0, 0.0, L_DECK)), capsule("_cap2", (1.2, -4.0, L_UP)),
            capsule("_cap3", (-1.5, 3.0, L_DECK)), capsule("_cap4", (-1.0, -2.0, L_UP))]
    W.preview(OUT + "/boats_launch_34.png", yaw=38, pitch=14, ground="#5f7d78")
    W.preview(OUT + "/boats_launch_deck_lo.png", target=(0.6, 5.0, 1.55), dist=4.5, yaw=200, pitch=4, lens=22, ground="#5f7d78")
    W.preview(OUT + "/boats_launch_deck_up.png", target=(-0.8, 3.5, L_UP + 1.6), dist=4.0, yaw=200, pitch=6, lens=22, ground="#5f7d78")
    W.preview(OUT + "/boats_launch_detail.png", target=(3.1, -3.0, 1.6), dist=7.5, yaw=75, pitch=10, lens=40, ground="#5f7d78")
    W.preview(OUT + "/boats_launch_bow.png", target=(0.0, 9.0, 2.5), dist=16.0, yaw=150, pitch=12, lens=40, ground="#5f7d78")
    W.preview(OUT + "/boats_launch_stern.png", target=(0.0, -11.0, 2.5), dist=14.0, yaw=200, pitch=12, lens=40, ground="#5f7d78")
    for c in caps:
        c.location.z += 0
    _lift(r, 1.7)
    for c in caps[1:]:
        c.location.z += 1.7
    W.preview(OUT + "/boats_launch_hull.png", target=(0, 0, 1.5), dist=34, yaw=-62, pitch=6, lens=50)
    _lift(r, 3.0)
    W.preview(OUT + "/boats_launch_under.png", target=(0, -6, 3.4), dist=15, yaw=-50, pitch=-8, lens=35)
    W.clear()
    a = launch(1); a.location.x = -8; b = launch(2); b.location.x = 8
    W.preview(OUT + "/boats_launch_variants.png", yaw=30, pitch=20, ground="#5f7d78")


def prev_boat():
    W.clear(); r = country_boat()
    print("TRIS boat", tri_count(r))
    capsule("_cap", (0.0, -2.8, 0.5))
    capsule("_cap2", (2.2, 1.0, 0.0))
    W.preview(OUT + "/boats_country_34.png", yaw=40, pitch=16, ground="#5f7d78")
    W.preview(OUT + "/boats_country_detail.png", target=(0.3, -2.6, 1.0), dist=4.5, yaw=135, pitch=18, lens=35, ground="#5f7d78")
    _lift(r, 0.4); bpy.data.objects["_cap"].location.z += 0.4
    W.preview(OUT + "/boats_country_side.png", target=(0, 0, 1.0), dist=13, yaw=90, pitch=4, lens=45)


def prev_jetty():
    W.clear(); r = jetty()
    print("TRIS jetty", tri_count(r))
    capsule("_cap", (0.0, 0.0, 3.5)); capsule("_cap2", (2.75, 12.3, -1.5)); capsule("_cap3", (-1.0, 17.0, 3.5))
    W.preview(OUT + "/boats_jetty_34.png", yaw=55, pitch=16, ground="#5f7d78")
    _lift(r, 1.9)
    for n in ("_cap", "_cap2", "_cap3"):
        bpy.data.objects[n].location.z += 1.9
    W.preview(OUT + "/boats_jetty_piles.png", target=(1.0, 8.0, 2.4), dist=16, yaw=70, pitch=4, lens=35, ground="#6b5a44")
    W.preview(OUT + "/boats_jetty_detail.png", target=(2.6, 10.0, 2.2), dist=9, yaw=110, pitch=8, lens=35, ground="#6b5a44")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    for a in args:
        if a == "all":
            build_all()
        else:
            globals()[a]()
