# mela.py - Gangasagar Mela set pieces: Kapil Muni temple, pilgrim tents, flag poles, stalls, palms, casuarinas,
# and an assembled, instance-ready camp block. Blender 5.2, built with the shared kit world/wkit.py.
#   Blender -b --factory-startup --python mela.py -- build            # build_all() -> props/mela.blend
#   Blender -b --factory-startup --python mela.py -- preview temple   # previews -> out/mela_temple_*.png
#   (preview names: temple tent flag stall trees block aerial far)
# Conventions: metres, Z up, front = +Y, origin on the ground at the prop centre.
import sys, math, random, os
sys.path.insert(0, "/Users/hemendra/gangasagar-short/world")
import wkit as W
import bpy, bmesh
from mathutils import Vector, Matrix, Euler, noise

OUT = "/Users/hemendra/gangasagar-short/world/out"
BLEND = "/Users/hemendra/gangasagar-short/world/props/mela.blend"


# ================================================================ small helpers
def M(name, hexcol, rough=0.6, **kw):
    return W.mat("mela_" + name, hexcol, rough, **kw)


def mk(name, b, mats, smooth=True, recalc=True):
    if recalc:
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
    o = W._obj(name, b, mats[0] if mats else None, smooth=smooth)
    for m in mats[1:]:
        o.data.materials.append(m)
    return o


def J(objs, name):
    """W.join after a depsgraph update, so objects moved via .location are joined where they really are."""
    bpy.context.view_layer.update()
    return W.join(objs, name)


def place(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    return o


def tube(name, pts, radii, m=None, seg=8, cap=True, smooth=True):
    """Sweep a circle along a polyline; radii = float or per-point list."""
    pts = [Vector(p) for p in pts]; n = len(pts)
    if not hasattr(radii, "__len__"):
        radii = [radii] * n
    b = bmesh.new(); T = []
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        T.append(t.normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = T[0].cross(up).normalized(); rings = []
    for i in range(n):
        if i > 0:
            ax = T[i - 1].cross(T[i])
            if ax.length > 1e-7:
                N = Matrix.Rotation(T[i - 1].angle(T[i]), 3, ax.normalized()) @ N
        Bn = T[i].cross(N)
        rings.append([b.verts.new(pts[i] + (N * math.cos(a) + Bn * math.sin(a)) * radii[i])
                      for a in [2 * math.pi * k / seg for k in range(seg)]])
    for a, c in zip(rings, rings[1:]):
        for k in range(seg):
            b.faces.new((a[k], a[(k + 1) % seg], c[(k + 1) % seg], c[k]))
    if cap:
        b.faces.new(list(reversed(rings[0]))); b.faces.new(rings[-1])
    return mk(name, b, [m] if m else [], smooth=smooth, recalc=False)


def bamboo(name, p0, p1, r=0.05, node=0.7, m=None, seg=8):
    """Bamboo pole with swollen nodes (radius bumps) - cheap and readable."""
    p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length; d = (p1 - p0) / L
    pts, rr = [p0], [r * 1.05]
    s = node * 0.5
    while s < L - 0.08:
        for off, k in ((-0.035, 1.0), (0.0, 1.18), (0.035, 1.0)):
            pts.append(p0 + d * (s + off)); rr.append(r * k * (1 - 0.15 * s / L))
        s += node
    pts.append(p1); rr.append(r * 0.85)
    return tube(name, pts, rr, m or M("bamboo", "#cfa75c", 0.55, vary=0.12), seg=seg)


def lathe_closed(name, profile, m, seg=32, loc=(0, 0, 0), ribs=0, rib_amp=0.0):
    """Closed surface of revolution (caps at both ends); optional vertical ribs (amalaka, melon pots)."""
    b = bmesh.new(); rings = []
    for r, z in profile:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rr = r * (1 + rib_amp * abs(math.cos(ribs * a / 2))) if ribs else r
            ring.append(b.verts.new((loc[0] + rr * math.cos(a), loc[1] + rr * math.sin(a), loc[2] + z)))
        rings.append(ring)
    for a, c in zip(rings, rings[1:]):
        for i in range(seg):
            b.faces.new((a[i], a[(i + 1) % seg], c[(i + 1) % seg], c[i]))
    if profile[0][0] > 1e-4:
        b.faces.new(list(reversed(rings[0])))
    if profile[-1][0] > 1e-4:
        b.faces.new(rings[-1])
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    return mk(name, b, [m])


def capsule(loc=(0, 0, 0), h=1.7, r=0.22):
    prof = [(0.0005, 0)] + [(r * math.sin(a), r - r * math.cos(a)) for a in [math.pi / 2 * k / 6 for k in range(1, 7)]]
    prof += [(r * math.cos(a), h - r + r * math.sin(a)) for a in [math.pi / 2 * k / 6 for k in range(0, 6)]] + [(0.0005, h)]
    return lathe_closed("_scale_capsule", prof, W.mat("_cap", "#3f74c9", 0.4, vary=0), seg=24, loc=loc)


def arch_outline(xc, w, zb, zs, n=12):
    """Doorway outline in the XZ plane (rect + semicircle), ordered for a +Y facing ngon."""
    r = w / 2
    pts = [(xc + r, zb), (xc - r, zb)]
    pts += [(xc + r * math.cos(math.pi - math.pi * k / n), zs + r * math.sin(math.pi - math.pi * k / n)) for k in range(n + 1)]
    return pts


def arch_panel(name, xc, w, zb, zs, y, m, frame_m=None, frame_r=0.08):
    """Dark arched opening panel at y (facing +Y) with an optional rounded frame moulding."""
    pts = arch_outline(xc, w, zb, zs)
    o = W.from_pydata(name, [(x, y, z) for x, z in pts], [list(range(len(pts)))], m, smooth=False)
    objs = [o]
    if frame_m:
        fr = [(x, y + 0.02, z) for x, z in pts[1:]] + [(pts[0][0], y + 0.02, pts[0][1])]
        objs.append(tube(name + "_fr", fr, frame_r, frame_m, seg=6, cap=True))
    return objs


def arch_screen(name, width, n_open, pier_w, z0, zs, ztop, depth, m, k=12, trim=None):
    """Arcade wall in local XZ, front face at y=0, back at y=-depth: n arched openings between piers."""
    objs = []
    ow = (width - (n_open + 1) * pier_w) / n_open; r = ow / 2
    x = -width / 2
    for i in range(n_open + 1):
        objs.append(W.box(f"{name}_pier{i}", (x + pier_w / 2, -depth / 2, (z0 + ztop) / 2), (pier_w, depth, ztop - z0), m, bevel=0.03))
        if i < n_open:
            xc = x + pier_w + r
            b = bmesh.new(); F, B = [], []
            for kk in range(k + 1):
                a = math.pi - math.pi * kk / k
                px, pz = xc + r * math.cos(a), zs + r * math.sin(a)
                F.append((b.verts.new((px, 0, pz)), b.verts.new((px, 0, ztop))))
                B.append((b.verts.new((px, -depth, pz)), b.verts.new((px, -depth, ztop))))
            for kk in range(k):
                b.faces.new((F[kk][1], F[kk + 1][1], F[kk + 1][0], F[kk][0]))
                b.faces.new((B[kk][0], B[kk + 1][0], B[kk + 1][1], B[kk][1]))
                b.faces.new((F[kk][0], F[kk + 1][0], B[kk + 1][0], B[kk][0]))
            objs.append(mk(f"{name}_sp{i}", b, [m], smooth=False, recalc=False))
            if trim:
                arc = [(xc - r - 0.02, 0.03, z0 + 0.3)] + [(xc + (r + 0.02) * math.cos(math.pi - math.pi * kk / k), 0.03, zs + (r + 0.02) * math.sin(math.pi - math.pi * kk / k)) for kk in range(k + 1)] + [(xc + r + 0.02, 0.03, z0 + 0.3)]
                objs.append(tube(f"{name}_tr{i}", arc, 0.07, trim, seg=6))
            x += pier_w + ow
    return objs


def flag_cloth(name, length, height, m, nu=16, nv=6, amp=None):
    """Triangular pennant in the local XZ plane, hoist on the local Z axis (x = 0 = pole pivot), tip at +X.
    Wave modifier (travels along +X, displaces along the cloth normal) weighted 0 at the hoist -> it ripples as frames advance."""
    verts, faces = [], []
    for i in range(nu + 1):
        u = i / nu
        for j in range(nv + 1):
            v = j / nv - 0.5
            wgt = min(1.0, u ** 0.7 * 1.1)
            amp_ = amp if amp is not None else 0.16 * length
            # baked soft S-curve + half the wave height so the one-sided Wave displacement ripples both ways
            y = 0.05 * length * math.sin(u * math.pi * 1.6) * u + 0.5 * amp_ * wgt
            verts.append((u * length, y, v * height * (1 - 0.97 * u) - 0.04 * length * u * u))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            faces.append((a, a + nv + 1, a + nv + 2, a + 1))
    o = W.from_pydata(name, verts, faces, m)
    vg = o.vertex_groups.new(name="flutter")
    for i in range(nu + 1):
        vg.add([i * (nv + 1) + j for j in range(nv + 1)], min(1.0, (i / nu) ** 0.7 * 1.1), "REPLACE")
    add_wave(o, length, amp)
    return o


def add_wave(o, length, amp=None, phase=0.0):
    wv = o.modifiers.new("wave", "WAVE")
    wv.use_x, wv.use_y = True, False
    wv.use_normal = True; wv.use_normal_x, wv.use_normal_y, wv.use_normal_z = False, True, False
    wv.height = amp if amp is not None else 0.16 * length
    wv.width = 0.5 * length; wv.narrowness = 1.0; wv.speed = 0.035 * length
    wv.start_position_x = 0.0; wv.time_offset = -400.0 + phase
    wv.vertex_group = "flutter"
    return wv


# ================================================================ 1. temple
def shikhara(name, x, y, z0, height, hw, top=0.36, bands=9, m=None, mg=None):
    """Curved rekha-deul tower: stepped (pancharatha) square plan, curving inward to the top, horizontal bhumi bands."""
    face = [(-0.86, 0.86), (-0.62, 0.86), (-0.62, 0.93), (-0.3, 0.93), (-0.3, 1.0), (0.3, 1.0), (0.3, 0.93), (0.62, 0.93), (0.62, 0.86)]
    plan = []
    for q in range(4):
        c, s = math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)
        plan += [(px * c - py * s, px * s + py * c) for px, py in face]
    w = lambda t: hw * (1 - (1 - top) * t ** 2.0)
    b = bmesh.new(); rings, mats = [], []
    def ring(t, k):
        return [b.verts.new((x + px * w(t) * k, y + py * w(t) * k, z0 + t * height)) for px, py in plan]
    g = min(0.16, height / bands * 0.22) / height
    for j in range(bands):
        t0, t1 = j / bands, (j + 1) / bands
        rings += [ring(t0, 1.0), ring(t1 - g, 1.0), ring(t1 - g, 0.965), ring(t1, 0.965)]
        mats += [0, 0, 1, 0]
    n = len(plan)
    for i in range(len(rings) - 1):
        a, c = rings[i], rings[i + 1]
        for k in range(n):
            f = b.faces.new((a[k], a[(k + 1) % n], c[(k + 1) % n], c[k])); f.material_index = mats[i]
    b.faces.new(list(reversed(rings[0]))); b.faces.new(rings[-1])
    tw = w(1.0) * 0.965
    tower = mk(name, b, [m, mg], smooth=False)
    W.round_edges(tower, min(0.04, hw * 0.012), segments=1)
    zt = z0 + height
    neck = W.cyl(name + "_neck", (x, y, zt + 0.12 * tw), tw * 0.72, 0.25 * tw, m, seg=24)
    am = lathe_closed(name + "_amalaka", [(tw * 0.6, 0), (tw * 1.05, 0.12 * tw), (tw * 1.2, 0.3 * tw), (tw * 1.05, 0.48 * tw), (tw * 0.55, 0.6 * tw)],
                      mg, seg=48, loc=(x, y, zt + 0.24 * tw), ribs=24, rib_amp=0.07)
    ka = lathe_closed(name + "_kalash", [(tw * 0.42, 0), (tw * 0.55, 0.12 * tw), (tw * 0.5, 0.3 * tw), (tw * 0.25, 0.42 * tw), (tw * 0.3, 0.52 * tw),
                                         (tw * 0.18, 0.62 * tw), (tw * 0.22, 0.78 * tw), (tw * 0.04, 1.05 * tw), (0.0005, 1.12 * tw)],
                      M("gold", "#cfa349", 0.32, metal=0.85, vary=0.04), seg=24, loc=(x, y, zt + 0.82 * tw))
    return [tower, neck, am, ka], zt + 0.82 * tw + 1.12 * tw


def dochala(name, cx, cy, z0, wx, wy, h, m, wall_m, droop=0.45, nu=14, nv=8, thick=0.16):
    """Bengal do-chala curved roof (two curved slopes, eaves drooping at the corners) with gable walls."""
    b = bmesh.new(); G = []
    def zf(u, v):
        return z0 - droop * u * u + h * (1 - abs(v) ** 1.25) * (1 - 0.18 * u * u)
    for i in range(nu + 1):
        u = -1 + 2 * i / nu; row = []
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            row.append(b.verts.new((cx + u * wx / 2, cy + v * wy / 2, zf(u, v))))
        G.append(row)
    for i in range(nu):
        for j in range(nv):
            b.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    roof = mk(name, b, [m], recalc=False)
    sol = roof.modifiers.new("sol", "SOLIDIFY"); sol.thickness = thick; sol.offset = -1
    objs = [roof]
    for s in (-1, 1):
        pts = [(cx + s * wx / 2 * 0.97, cy + (-1 + 2 * j / nv) * wy / 2 * 0.95, zf(s, -1 + 2 * j / nv) - 0.05) for j in range(nv + 1)]
        base = z0 - droop - 0.6
        verts = pts + [(pts[-1][0], pts[-1][1], base), (pts[0][0], pts[0][1], base)]
        objs.append(W.from_pydata(f"{name}_gable{s}", verts, [list(range(len(verts)))], wall_m, smooth=False))
    # ridge finials
    for u in (-0.92, 0.0, 0.92):
        objs.append(lathe_closed(f"{name}_fin{u}", [(0.12, 0), (0.2, 0.12), (0.1, 0.3), (0.02, 0.55)],
                                 M("gold", "#cfa349", 0.32, metal=0.85, vary=0.04), seg=12,
                                 loc=(cx + u * wx / 2, cy, zf(u, 0) - 0.05)))
    return objs


def temple():
    cr = M("tm_cream", "#efe6cf", 0.55, vary=0.05)
    cr2 = M("tm_stone", "#dccfb3", 0.7, vary=0.1, vary_scale=6)
    sf = M("tm_saffron", "#e08a3e", 0.5, vary=0.06)
    sfd = M("tm_saffron_dk", "#b9642c", 0.55, vary=0.04)
    red = M("tm_maroon", "#9a4636", 0.55, vary=0.04)
    dk = M("tm_dark", "#3b2d27", 0.85, vary=0.0)
    P = []
    PH = 1.2                                         # plinth top
    P.append(W.box("plinth", (0, -0.5, PH / 2), (22, 19, PH), cr2, bevel=0.05))
    P.append(W.box("plinth_band", (0, -0.5, PH - 0.16), (22.12, 19.12, 0.16), red, bevel=0.02))
    P.append(W.box("plinth_foot", (0, -0.5, 0.12), (22.3, 19.3, 0.24), cr2, bevel=0.03))
    yf = 9.0                                          # plinth front face
    n = 6
    for k in range(1, n):
        zt = PH * (n - k) / n
        d = k * 0.34
        P.append(W.box(f"step{k}", (0, yf + d / 2, zt / 2), (9.0 + 0.0 * k, d, zt), cr2, bevel=0.02))
    for s in (-1, 1):                                 # stair cheek pedestals with saffron caps
        P.append(W.box(f"cheek{s}", (s * 4.85, yf + 0.9, 0.45), (0.7, 1.8, 0.9), cr, bevel=0.04))
        P.append(W.box(f"ped{s}", (s * 4.85, yf + 1.55, 1.15), (0.6, 0.6, 0.6), cr, bevel=0.04))
        P.append(lathe_closed(f"pedcap{s}", [(0.32, 0), (0.3, 0.12), (0.18, 0.35), (0.03, 0.6)], sf, seg=16, loc=(s * 4.85, yf + 1.55, 1.45)))
    # plinth parapet with saffron coping (gap at the stairs)
    for (cx, cy, sx, sy) in [(-7.75, yf - 0.15, 6.5, 0.3), (7.75, yf - 0.15, 6.5, 0.3), (0, -9.85, 22, 0.3), (-10.85, -0.5, 0.3, 19), (10.85, -0.5, 0.3, 19)]:
        P.append(W.box("par", (cx, cy, PH + 0.25), (sx, sy, 0.5), cr, bevel=0.04))
        P.append(W.box("parcap", (cx, cy, PH + 0.53), (sx + 0.08, sy + 0.12, 0.08), sf, bevel=0.02))
    # hall
    hx, hy, hcy, HH = 16.0, 12.0, -1.5, 6.5
    zt = PH + HH
    P.append(W.box("hall", (0, hcy, PH + HH / 2), (hx, hy, HH), cr, bevel=0.06))
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            P.append(W.box("pilaster", (sx_ * (hx / 2 - 0.35), hcy + sy_ * (hy / 2 - 0.35), PH + HH / 2), (0.9, 0.9, HH + 0.05), cr, bevel=0.05))
    P.append(W.box("dado", (0, hcy, PH + 0.3), (hx + 0.1, hy + 0.1, 0.6), red, bevel=0.03))
    P.append(W.box("string", (0, hcy, PH + 4.6), (hx + 0.16, hy + 0.16, 0.22), sf, bevel=0.03))
    P.append(W.box("cornice", (0, hcy, zt - 0.1), (hx + 0.5, hy + 0.5, 0.35), sf, bevel=0.06))
    P.append(W.box("cornice2", (0, hcy, zt + 0.15), (hx + 0.3, hy + 0.3, 0.18), cr, bevel=0.04))
    # roof parapet with little merlons
    for (cx, cy, sx, sy) in [(0, hcy + hy / 2 - 0.15, hx, 0.3), (0, hcy - hy / 2 + 0.15, hx, 0.3), (-hx / 2 + 0.15, hcy, 0.3, hy), (hx / 2 - 0.15, hcy, 0.3, hy)]:
        P.append(W.box("rpar", (cx, cy, zt + 0.5), (sx, sy, 0.7), cr, bevel=0.03))
        L = max(sx, sy); nm = int(L / 1.0)
        for i in range(nm):
            t = -L / 2 + (i + 0.5) * L / nm
            P.append(W.box("merlon", (cx + (t if sx > sy else 0), cy + (t if sy > sx else 0), zt + 0.95), (0.42, 0.42, 0.22), sf, bevel=0.05))
    # windows: arched dark openings with saffron frames
    for xw in (-6.5, 6.5):
        P += arch_panel("win_f", xw, 1.1, PH + 1.6, PH + 3.3, hcy + hy / 2 + 0.01, dk, sf)
    for xw in (-4.5, 0, 4.5):
        for o in arch_panel("win_b", xw, 1.1, PH + 1.6, PH + 3.3, 0.01, dk, sf):
            o.matrix_world = Matrix.Translation((0, hcy - hy / 2, 0)) @ Matrix.Rotation(math.pi, 4, "Z"); P.append(o)
    for s in (-1, 1):
        for yw in (-4.0, 0.0, 4.0):
            for o in arch_panel("win_s", yw * -s, 1.1, PH + 1.6, PH + 3.3, 0.01, dk, sf):
                o.matrix_world = Matrix.Translation((s * hx / 2, hcy, 0)) @ Matrix.Rotation(-s * math.pi / 2, 4, "Z"); P.append(o)
    # main doorway behind the porch
    P += arch_panel("door", 0, 2.4, PH, PH + 2.7, hcy + hy / 2 + 0.01, dk, sf, frame_r=0.12)
    # porch: triple-arched front, single arch on each side, do-chala roof
    py0, py1, pw = hcy + hy / 2, 8.3, 10.0
    pz = PH + 5.0
    P.append(W.box("porch_back", (0, py0 + 0.03, PH + 2.5), (pw - 0.4, 0.06, 5.0), M("tm_ochre", "#e7c48f", 0.6, vary=0.05)))
    for o in arch_screen("porch_f", pw, 3, 0.85, PH, PH + 3.1, pz, 0.6, cr, trim=sf):
        o.location.y += py1; P.append(o)
    for s in (-1, 1):
        for o in arch_screen(f"porch_s{s}", py1 - py0 - 0.6, 1, 0.6, PH, PH + 2.6, pz, 0.5, cr, trim=sf):
            o.matrix_world = Matrix.Translation((s * pw / 2, (py0 + py1 - 0.6) / 2, 0)) @ Matrix.Rotation(s * math.pi / 2, 4, "Z")
            P.append(o)
    P.append(W.box("porch_slab", (0, (py0 + py1) / 2 - 0.15, pz + 0.17), (pw + 0.5, py1 - py0 + 0.6, 0.34), sf, bevel=0.06))
    P.append(W.box("porch_band", (0, py1 + 0.02, pz - 0.25), (pw + 0.04, 0.08, 0.16), sf, bevel=0.02))
    P.append(W.box("porch_floor", (0, (py0 + py1) / 2, PH + 0.06), (pw - 0.2, py1 - py0 - 0.2, 0.12), cr2, bevel=0.02))
    P += dochala("porch_roof", 0, (py0 + py1) / 2 - 0.15, pz + 0.95, pw + 0.9, py1 - py0 + 1.2, 1.9, sf, cr, droop=0.55)
    # main tower on a drum over the sanctum, four corner towers
    P.append(W.box("drum", (0, hcy, zt + 0.55), (8.6, 8.6, 1.1), cr, bevel=0.06))
    P.append(W.box("drum_band", (0, hcy, zt + 1.05), (8.8, 8.8, 0.2), sfd, bevel=0.04))
    parts, ztop = shikhara("tower_main", 0, hcy, zt + 1.15, 9.4, 3.7, top=0.34, bands=14, m=sf, mg=sfd)
    P += parts
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            cx, cy = sx_ * 5.9, hcy + sy_ * 3.9
            P.append(W.box("cdrum", (cx, cy, zt + 0.45), (2.7, 2.7, 0.9), cr, bevel=0.04))
            parts, _ = shikhara("tower_c", cx, cy, zt + 0.9, 3.8, 1.2, top=0.4, bands=7, m=sf, mg=sfd)
            P += parts
    # flag pole on top of the kalash
    pole_top = ztop + 2.6
    P.append(W.cyl("fpole", (0, hcy, (ztop + pole_top) / 2 - 0.1), 0.05, pole_top - ztop + 0.2, M("gold", "#cfa349", 0.32, metal=0.85, vary=0.04), seg=10))
    P.append(W.sphere("fknob", (0, hcy, pole_top + 0.05), (0.09, 0.09, 0.09), M("gold", "#cfa349", 0.32, metal=0.85, vary=0.04), seg=10, rings=6))
    body = J(P, "Temple.body")
    fl = flag_cloth("Temple.flag", 2.0, 1.2, M("flag_saffron", "#e9873a", 0.65, vary=0.06))
    fl.location = (0.04, hcy, pole_top - 0.7)
    root = W.group("Temple", [body, fl])
    root["plinth_z"] = PH; root["porch_floor_z"] = PH
    root["stairs_bottom_y"] = yf + 5 * 0.34; root["stairs_width"] = 9.0
    root["door_y"] = round(hcy + hy / 2, 3); root["spire_top_z"] = round(ztop, 2); root["flag_z"] = round(pole_top - 0.7, 2)
    root["footprint_xy"] = [22.3, 19.3 + 5 * 0.34]
    return root


# ================================================================ 2. tents
CANVAS = {"cream": "#e3d7bc", "white": "#ebe6d9", "khaki": "#d3c4a0"}
TRIM = {"saffron": "#d9803a", "maroon": "#94443a", "teal": "#3f7f86", "green": "#5d8443"}


def tent(kind="ridge", variant=0, ropes=True):
    rnd = random.Random(variant * 7 + {"ridge": 1, "shamiana": 2, "dome": 3}[kind])
    if kind == "ridge":
        parts = _ridge_tent(rnd, variant, ropes)
    elif kind == "shamiana":
        parts = _shamiana(rnd, variant, ropes)
    else:
        parts = _dome_tent(rnd, variant)
    body = J(parts, f"Tent_{kind}.body")
    try:
        body.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    root = W.group(f"Tent_{kind}", [body])
    if kind == "ridge":
        root["size_xy"] = [4.0, 6.0]; root["height"] = 2.9; root["door_y"] = 3.0
    elif kind == "shamiana":
        root["size_xy"] = [8.0, 8.0]; root["height"] = 4.3; root["eave_z"] = 3.0; root["floor_z"] = 0.03
    else:
        root["size_xy"] = [2.9, 2.9]; root["height"] = 2.3; root["door_y"] = 1.43
    return root


def _canvas_grid(name, prof, ylen, ny, m, sag=0.05, panels=6):
    """Extrude a (x, z) cross-section along Y; canvas sags between the seams (every ylen/panels) so it is cloth, not a box."""
    b = bmesh.new(); G = []
    for j in range(ny + 1):
        v = j / ny; y = -ylen / 2 + v * ylen
        row = []
        for i, (x, z) in enumerate(prof):
            edge = i in (0, len(prof) - 1)
            s = 0 if edge else sag * abs(math.sin(math.pi * panels * v)) * (0.4 + 0.6 * math.sin(math.pi * v))
            if abs(x) > 1.9:                       # walls: bulge in slightly, flare out at the foot
                nx = x * (1 - 0.5 * s) + (0.06 * math.copysign(1, x) if z < 0.05 else 0)
                nz = z
            else:
                nx, nz = x, z - s
            row.append(b.verts.new((nx, y, nz)))
        G.append(row)
    for j in range(ny):
        for i in range(len(prof) - 1):
            b.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
    return mk(name, b, [m], recalc=False), G


def _ridge_tent(rnd, variant, ropes):
    cname = ["cream", "white", "khaki"][variant % 3]; tname = ["saffron", "maroon", "teal", "green"][variant % 4]
    cv = M("canvas_" + cname, CANVAS[cname], 0.85, vary=0.07, vary_scale=1.5)
    tr = M("trim_" + tname, TRIM[tname], 0.7, vary=0.05)
    sod = M("tent_sod", "#a99878", 0.9, vary=0.08)
    dk = M("tent_inside", "#4a3d33", 0.95, vary=0.0)
    rope = M("rope", "#b7a27a", 0.8, vary=0.05)
    wood = M("peg", "#7a5a3a", 0.7, vary=0.1)
    hx, hy, wz, rz = 2.0, 3.0, 1.25, 2.85
    prof = [(-hx, 0.0), (-hx, 0.25), (-hx, wz * 0.6), (-hx, wz), (-hx * 0.66, wz + (rz - wz) * 0.34), (-hx * 0.33, wz + (rz - wz) * 0.67), (0, rz),
            (hx * 0.33, wz + (rz - wz) * 0.67), (hx * 0.66, wz + (rz - wz) * 0.34), (hx, wz), (hx, wz * 0.6), (hx, 0.25), (hx, 0.0)]
    P = []
    shell, G = _canvas_grid("canvas", prof, hy * 2, 36, cv, sag=0.06, panels=6)
    P.append(shell)
    for s in (-1, 1):                                   # gable walls
        pts = [(x, s * hy, z) for x, z in prof]
        P.append(W.from_pydata(f"gable{s}", pts, [list(range(len(pts)))], cv, smooth=False))
    # sod cloth band along the foot of the walls
    for s in (-1, 1):
        P.append(W.box(f"sod{s}", (s * (hx + 0.02), 0, 0.13), (0.03, 2 * hy + 0.04, 0.26), sod))
        P.append(W.box(f"sodg{s}", (0, s * (hy + 0.02), 0.13), (2 * hx + 0.04, 0.03, 0.26), sod))
    # front door: shaded opening, flaps rolled back and tied
    yd = hy + 0.015
    P.append(W.from_pydata("door", [(0.5, yd, 0.0), (-0.5, yd, 0.0), (-0.3, yd, 1.55), (0, yd, 2.05), (0.3, yd, 1.55)], [[0, 1, 2, 3, 4]], dk, smooth=False))
    for s in (-1, 1):
        P.append(W.from_pydata(f"flap{s}", [(s * 0.5, yd + 0.02, 0.0), (s * 0.95, yd + 0.03, 0.0), (s * 0.12, yd + 0.03, 2.1)], [[0, 1, 2]], cv, smooth=False))
        P.append(tube(f"roll{s}", [(s * 0.55, yd + 0.07, 0.05), (s * 0.4, yd + 0.07, 1.05), (s * 0.13, yd + 0.07, 2.0)], [0.07, 0.085, 0.05], cv, seg=8))
        P.append(tube(f"tie{s}", [(s * 0.32, yd + 0.08, 1.05), (s * 0.52, yd + 0.08, 1.07)], 0.09, tr, seg=8))
    # scalloped eave valance on both long sides
    for s in (-1, 1):
        n = 12; pts = []
        for i in range(n * 4 + 1):
            t = i / (n * 4); y = -hy + 2 * hy * t
            pts.append((y, 0.3 - 0.12 * abs(math.sin(math.pi * n * t))))
        verts = [(s * (hx + 0.03), y, wz + 0.05) for y, _ in pts] + [(s * (hx + 0.03), y, wz + 0.05 - d) for y, d in pts]
        m_ = len(pts)
        P.append(W.from_pydata(f"val{s}", verts, [(i, i + 1, m_ + i + 1, m_ + i) for i in range(m_ - 1)], tr, smooth=False))
    P.append(tube("ridgecap", [(0, -hy - 0.05, rz + 0.02), (0, hy + 0.05, rz + 0.02)], 0.06, tr, seg=8))
    for s in (-1, 1):
        P.append(tube(f"gtrim{s}", [(-hx, s * (hy + 0.02), wz), (0, s * (hy + 0.02), rz), (hx, s * (hy + 0.02), wz)], 0.04, tr, seg=6, cap=True))
    pm = M("bamboo", "#cfa75c", 0.55, vary=0.12)
    for s in (-1, 1):
        P.append(W.cyl(f"pend{s}", (0, s * (hy + 0.12), rz + 0.02), 0.05, 0.3, pm, rot=(math.pi / 2, 0, 0), seg=8))
        P.append(W.cyl(f"ptop{s}", (0, s * (hy + 0.05), rz + 0.15), 0.035, 0.3, pm, seg=8))
        P.append(W.sphere(f"pknob{s}", (0, s * (hy + 0.05), rz + 0.32), (0.06, 0.06, 0.06), tr, seg=8, rings=5))
    if ropes:
        for sx in (-1, 1):
            for sy in (-1, 0.0, 1):
                a = Vector((sx * hx, sy * (hy - 0.15), wz)); g = Vector((sx * (hx + 0.7), sy * (hy + 0.15), 0.0))
                P.append(tube("rope", [a, (a + g) / 2 + Vector((0, 0, -0.04)), g], 0.012, rope, seg=4, cap=False))
                P.append(W.cyl("peg", g + Vector((0, 0, 0.08)), 0.025, 0.2, wood, seg=6))
        a = Vector((0, -(hy + 0.2), rz)); g = Vector((0, -(hy + 0.55), 0))
        P.append(tube("rope", [a, g], 0.012, rope, seg=4, cap=False))
        P.append(W.cyl("peg", g + Vector((0, 0, 0.08)), 0.025, 0.2, wood, seg=6))
    return P


def _shamiana(rnd, variant, ropes):
    col = ["#c4473b", "#de8237"][variant % 2]
    st_x = W._MATS.get(f"mela_sham_x{variant % 2}") or W.stripes_mat(f"mela_sham_x{variant % 2}", col, "#f1e9d8", width=0.5, axis="X", rough=0.75)
    st_y = W._MATS.get(f"mela_sham_y{variant % 2}") or W.stripes_mat(f"mela_sham_y{variant % 2}", col, "#f1e9d8", width=0.5, axis="Y", rough=0.75)
    W._MATS[f"mela_sham_x{variant % 2}"] = st_x; W._MATS[f"mela_sham_y{variant % 2}"] = st_y
    pm = M("bamboo", "#cfa75c", 0.55, vary=0.12)
    rope = M("rope", "#b7a27a", 0.8, vary=0.05)
    rug_a = W._MATS.get("mela_durrie") or W.stripes_mat("mela_durrie", "#4f6787", "#9a5043", width=0.35, axis="Y", rough=0.95)
    W._MATS["mela_durrie"] = rug_a
    H, E, half = 4.3, 3.0, 4.0
    P = []
    # canopy: pyramidal with sag between the pole lines
    n = 16; b = bmesh.new(); G = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            u, v = -1 + 2 * i / n, -1 + 2 * j / n
            m_ = max(abs(u), abs(v))
            z = E + (H - E) * (1 - m_) ** 1.2
            sag = 0.16 * abs(math.sin(math.pi * u)) * abs(math.sin(math.pi * v)) * (1 - 0.5 * m_)
            row.append(b.verts.new((u * half, v * half, z - sag)))
        G.append(row)
    for i in range(n):
        for j in range(n):
            b.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    can = mk("canopy", b, [st_x], recalc=False)
    sol = can.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
    P.append(can)
    # scalloped valance: front/back use X stripes, sides use Y stripes
    for side in range(4):
        nsc = 10; pts = []
        for i in range(nsc * 4 + 1):
            t = -1 + 2 * i / (nsc * 4)
            drop = 0.55 - 0.18 * abs(math.sin(math.pi * nsc * (t + 1) / 2))
            pts.append((t * half, drop))
        if side < 2:
            s = 1 if side == 0 else -1
            top = [(x, s * (half + 0.01), E + 0.02) for x, _ in pts]; bot = [(x, s * (half + 0.01), E + 0.02 - d) for x, d in pts]; mm = st_x
        else:
            s = 1 if side == 2 else -1
            top = [(s * (half + 0.01), y, E + 0.02) for y, _ in pts]; bot = [(s * (half + 0.01), y, E + 0.02 - d) for y, d in pts]; mm = st_y
        k = len(pts)
        P.append(W.from_pydata(f"val{side}", top + bot, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], mm, smooth=False))
    # bamboo poles: corners + mid sides + centre
    for x in (-half, 0, half):
        for y in (-half, 0, half):
            top = H + 0.15 if (x == 0 and y == 0) else E + 0.08
            if x == 0 and y == 0:
                P.append(bamboo("cpole", (0, 0, 0), (0, 0, top), 0.07, 0.8, pm))
            else:
                P.append(bamboo("pole", (x * 0.995, y * 0.995, 0), (x * 0.995, y * 0.995, top), 0.055, 0.75, pm))
    P.append(W.sphere("cknob", (0, 0, H + 0.2), (0.12, 0.12, 0.16), M("gold", "#cfa349", 0.32, metal=0.85, vary=0.04), seg=12, rings=8))
    if ropes:
        for x in (-half, half):
            for y in (-half, half):
                a = Vector((x, y, E)); g = Vector((x * 1.25, y * 1.25, 0))
                P.append(tube("rope", [a, g], 0.014, rope, seg=4, cap=False))
    # durrie on the ground
    P.append(W.box("durrie", (0, 0, 0.015), (6.6, 6.6, 0.03), rug_a))
    P.append(W.box("durrie_edge", (0, 0, 0.01), (6.9, 6.9, 0.02), M("durrie_edge", "#d8b763", 0.9, vary=0.05)))
    return P


def _dome_tent(rnd, variant):
    """Small saffron sadhu tent: rounded bell (short wall + domed roof), centre pole, seam ropes, scalloped valance, dhuni."""
    sf = M(f"dome_{variant % 2}", ["#d27a3a", "#c56a35"][variant % 2], 0.85, vary=0.08, vary_scale=2)
    tr = M("trim_maroon", TRIM["maroon"], 0.7, vary=0.05)
    dk = M("tent_inside", "#4a3d33", 0.95, vary=0.0)
    st = M("dhuni_stone", "#8e8579", 0.85, vary=0.15)
    ash = M("ash", "#b9b2a6", 0.95, vary=0.1)
    rope = M("rope", "#b7a27a", 0.8, vary=0.05)
    P = []
    R, WZ, H = 1.4, 0.85, 2.3
    prof = [(R * 1.03, 0.0), (R, 0.3), (R, WZ)]
    for k in range(1, 9):
        t = k / 9
        prof.append((R * (1 - t) ** 0.75 * (1 + 0.04 * math.sin(math.pi * t)), WZ + (H - WZ) * (1 - (1 - t) ** 1.6)))
    b = bmesh.new(); seg = 32; rings = []
    for r, z in prof:
        rr = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            pleat = 1 - 0.03 * abs(math.sin(4 * a)) * (1 if z > WZ else 0.3)     # cloth sags between the 8 seams
            rr.append(b.verts.new((r * pleat * math.cos(a), r * pleat * math.sin(a), z)))
        rings.append(rr)
    for a, c in zip(rings, rings[1:]):
        for i in range(seg):
            b.faces.new((a[i], a[(i + 1) % seg], c[(i + 1) % seg], c[i]))
    apex = b.verts.new((0, 0, H + 0.03))
    for i in range(seg):
        b.faces.new((rings[-1][i], rings[-1][(i + 1) % seg], apex))
    P.append(mk("dome", b, [sf], recalc=False))
    for i in range(8):                                        # seam ropes apex -> eave
        a = 2 * math.pi * i / 8 + math.pi / 8
        pts = [(r * 1.01 * math.cos(a), r * 1.01 * math.sin(a), z + 0.01) for r, z in prof[2:]] + [(0, 0, H + 0.03)]
        P.append(tube(f"seam{i}", pts, 0.022, tr, seg=5, cap=False))
    def band(nm, z_top, d_fn, rad):                           # strips around the tent, open at the door (+Y)
        n = 64; a0 = math.pi / 2 + 0.36; a1 = math.pi / 2 - 0.36 + 2 * math.pi
        top, bot = [], []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            top.append((rad * math.cos(a), rad * math.sin(a), z_top)); bot.append((rad * math.cos(a), rad * math.sin(a), z_top - d_fn(i)))
        k = len(top)
        return W.from_pydata(nm, top + bot, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], tr, smooth=True)
    P.append(band("valance", WZ + 0.08, lambda i: 0.24 - 0.1 * abs(math.sin(math.pi * i / 4)), R * 1.02))
    P.append(band("sod", 0.22, lambda i: 0.22, R * 1.035))
    # door at +Y: shaded opening with a rolled flap
    yd = R * 1.0 + 0.015
    P.append(W.from_pydata("ddoor", [(0.38, yd, 0.0), (-0.38, yd, 0.0), (-0.3, yd, 0.95), (0, yd, 1.3), (0.3, yd, 0.95)], [[0, 1, 2, 3, 4]], dk, smooth=False))
    P.append(tube("droll", [(0.4, yd + 0.05, 0.05), (0.36, yd + 0.05, 0.7), (0.12, yd + 0.05, 1.3)], [0.06, 0.07, 0.045], sf, seg=8))
    P.append(bamboo("dpole", (0, 0, H - 0.1), (0, 0, H + 1.1), 0.025, 0.4))
    P.append(W.from_pydata("dpen", [(0.02, 0, H + 1.05), (0.6, 0.03, H + 0.9), (0.02, 0, H + 0.72)], [[0, 1, 2]], M("flag_saffron", "#e9873a", 0.65, vary=0.06), smooth=False))
    for i in range(4):                                        # guy ropes to pegs
        a = 2 * math.pi * i / 4 + math.pi / 4
        P.append(tube("gr", [(R * math.cos(a), R * math.sin(a), WZ + 0.05), (R * 1.45 * math.cos(a), R * 1.45 * math.sin(a), 0)], 0.012, rope, seg=4, cap=False))
    for i in range(9):                                        # dhuni fire pit in front
        a = 2 * math.pi * i / 9
        P.append(W.sphere("stone", (0.42 * math.cos(a), R + 0.75 + 0.42 * math.sin(a), 0.06), (0.11, 0.09, 0.08), st, seg=8, rings=5))
    P.append(W.cyl("ash", (0, R + 0.75, 0.02), 0.34, 0.05, ash, seg=16))
    for i in range(3):
        a = rnd.random() * 6.28
        P.append(W.cyl("log", (0.12 * math.cos(a), R + 0.75 + 0.12 * math.sin(a), 0.07), 0.035, 0.5, M("peg", "#7a5a3a", 0.7, vary=0.1),
                       rot=(math.pi / 2, 0.15, a), seg=6))
    return P


# ================================================================ 3. flag pole
FLAGCOL = {"saffron": "#e8873a", "red": "#c0443a", "yellow": "#e3b544", "white": "#efe9dc", "orange": "#ef9a3c"}


def flag_pole(color="saffron", height=9.0, seed=0):
    rnd = random.Random(seed)
    hexcol = FLAGCOL.get(color, color if str(color).startswith("#") else FLAGCOL["saffron"])
    P = []
    lean = Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), height))
    P.append(bamboo("fp", (0, 0, 0), lean, 0.06, 0.85))
    top = lean
    P.append(W.sphere("fk", top + Vector((0, 0, 0.06)), (0.07, 0.07, 0.07), M("gold", "#cfa349", 0.32, metal=0.85, vary=0.04), seg=10, rings=6))
    # base: earth mound with bricks
    P.append(lathe_closed("mound", [(0.42, 0), (0.36, 0.12), (0.2, 0.2), (0.07, 0.22)], M("mound", "#a98a62", 0.95, vary=0.15), seg=14))
    pole = J(P, "Flag.pole")
    cloth = flag_cloth("Flag.cloth", 1.9, 1.15, M("flag_" + str(color).strip("#"), hexcol, 0.65, vary=0.06))
    cloth.location = (top.x * 0.97, top.y * 0.97, height - 0.75)
    root = W.group("FlagPole", [pole, cloth])
    root["height"] = height; root["flag_z"] = height - 0.75; root["flag_len"] = 1.9
    return root


# ================================================================ 4. stall
def stall(seed=0, lite=False):
    """lite=True: fewer rings on garlands / pots (block use, seen from a distance)."""
    rnd = random.Random(seed)
    gs, gstep, ps = (6, 0.0167, 14) if lite else (8, 0.0125, 22)
    pm = M("bamboo", "#cfa75c", 0.55, vary=0.12)
    tarp = M(f"tarp_{seed % 3}", ["#3e6c9c", "#c9653a", "#5f8a4a"][seed % 3], 0.65, vary=0.1, vary_scale=2)
    wood = M("stall_wood", "#8c6440", 0.7, vary=0.12)
    cloth = M(f"stall_cloth_{seed % 2}", ["#a8443a", "#d1a23e"][seed % 2], 0.85, vary=0.06)
    brass = M("brass", "#c99a3e", 0.3, metal=0.9, vary=0.05)
    mari = M("marigold", "#e9902e", 0.7, vary=0.12, vary_scale=12)
    mari_y = M("marigold_y", "#e8b73a", 0.7, vary=0.12, vary_scale=12)
    rose = M("rose", "#c23b4a", 0.7, vary=0.1, vary_scale=12)
    leaf = M("stall_leaf", "#56813c", 0.7, vary=0.1)
    W_, D, HF, HB = 3.0, 2.0, 2.45, 2.15
    P = []
    for x in (-W_ / 2, W_ / 2):
        P.append(bamboo("post", (x, D / 2, 0), (x, D / 2, HF), 0.045, 0.6, pm))
        P.append(bamboo("post", (x, -D / 2, 0), (x, -D / 2, HB), 0.045, 0.6, pm))
        P.append(bamboo("side", (x, -D / 2, HB - 0.05), (x, D / 2, HF - 0.05), 0.035, 0.5, pm))
    P.append(bamboo("beamf", (-W_ / 2 - 0.1, D / 2, HF - 0.08), (W_ / 2 + 0.1, D / 2, HF - 0.08), 0.04, 0.6, pm))
    # tarp roof with sag + front overhang flap
    n = 8; b = bmesh.new(); G = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            u, v = i / n, j / n
            x = -W_ / 2 - 0.15 + u * (W_ + 0.3); y = -D / 2 - 0.15 + v * (D + 0.75)
            z = HB + (HF - HB) * min(1, v * (D + 0.75) / (D + 0.15)) + 0.04
            if y > D / 2:
                z = HF + 0.04 - (y - D / 2) * 0.6
            z -= 0.08 * math.sin(math.pi * u) * math.sin(math.pi * min(v * 1.2, 1))
            row.append(b.verts.new((x, y, z)))
        G.append(row)
    for i in range(n):
        for j in range(n):
            b.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    roof = mk("tarp", b, [tarp], recalc=False)
    roof.modifiers.new("sol", "SOLIDIFY").thickness = 0.025
    P.append(roof)
    # counter with cloth skirt
    P.append(W.box("counter", (0, D / 2 - 0.45, 0.85), (W_ - 0.2, 0.8, 0.08), wood, bevel=0.02))
    for x in (-W_ / 2 + 0.2, W_ / 2 - 0.2):
        P.append(W.box("leg", (x, D / 2 - 0.45, 0.42), (0.08, 0.7, 0.84), wood, bevel=0.01))
    skirt = []
    for i in range(41):
        t = i / 40; x = -W_ / 2 + 0.1 + t * (W_ - 0.2)
        skirt.append((x, D / 2 - 0.03 + 0.03 * math.sin(t * math.pi * 14)))
    k = len(skirt)
    P.append(W.from_pydata("skirt", [(x, y, 0.8) for x, y in skirt] + [(x, y, 0.06) for x, y in skirt],
                           [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], cloth))
    # back shelf
    P.append(W.box("shelf", (0, -D / 2 + 0.25, 1.15), (W_ - 0.3, 0.4, 0.06), wood, bevel=0.01))
    # brass pots (lota + kalash shapes) on counter and shelf
    def lota(loc, s):
        return lathe_closed("lota", [(0.05 * s, 0), (0.09 * s, 0.03 * s), (0.12 * s, 0.1 * s), (0.1 * s, 0.17 * s), (0.05 * s, 0.21 * s),
                                     (0.07 * s, 0.25 * s), (0.065 * s, 0.26 * s)], brass, seg=ps, loc=loc)
    xs = [-1.15, -0.85, 0.7, 1.0, 1.2]
    for i, x in enumerate(xs):
        P.append(lota((x, D / 2 - 0.45 + rnd.uniform(-0.15, 0.15), 0.89), rnd.uniform(0.9, 1.4)))
    for i in range(7):
        P.append(lota((-1.2 + i * 0.4, -D / 2 + 0.25, 1.18), rnd.uniform(0.8, 1.2)))
    # flower heaps on leaf plates
    for (x, mm) in ((-0.35, mari), (0.05, mari_y), (0.42, rose)):
        y0 = D / 2 - 0.45
        P.append(W.cyl("plate", (x, y0, 0.9), 0.2, 0.02, leaf, seg=16))
        for i in range(14):
            a = rnd.random() * 6.28; r = rnd.random() ** 0.6 * 0.15
            P.append(W.sphere("fl", (x + r * math.cos(a), y0 + r * math.sin(a), 0.93 + (0.15 - r) * 0.5), (0.045, 0.045, 0.04), mm, seg=6 if lite else 8, rings=4 if lite else 5))
    # hanging marigold garlands from the front beam
    for i in range(7):
        x = -1.25 + i * 0.42; L = rnd.uniform(0.55, 0.85); mm = [mari, mari_y][i % 2]
        pts, rr = [], []
        nk = int(L / gstep)
        for kk in range(nk + 1):
            t = kk / nk
            pts.append((x + 0.04 * math.sin(t * 3), D / 2 + 0.06, HF - 0.12 - t * L)); rr.append(0.02 + 0.028 * abs(math.sin(math.pi * t * L / 0.05)))
        P.append(tube("garland", pts, rr, mm, seg=gs))
        P.append(W.sphere("tassel", (x + 0.04 * math.sin(3), D / 2 + 0.06, HF - 0.16 - L), (0.05, 0.05, 0.07), rose, seg=8, rings=5))
    # swag garland across the top
    pts, rr = [], []
    nsw = int(W_ * 1.1 / gstep)
    for kk in range(nsw + 1):
        t = kk / nsw
        pts.append((-W_ / 2 + t * W_, D / 2 + 0.09, HF - 0.1 - 0.25 * math.sin(math.pi * t * 3) ** 2)); rr.append(0.022 + 0.03 * abs(math.sin(math.pi * t * 3.4 / 0.055)))
    P.append(tube("swag", pts, rr, mari, seg=gs))
    # stool for the vendor
    P.append(W.cyl("stool", (0.0, -0.1, 0.4), 0.2, 0.06, wood, seg=12))
    for i in range(3):
        a = i * 2.09
        P.append(W.cyl("sleg", (0.13 * math.cos(a), -0.1 + 0.13 * math.sin(a), 0.19), 0.02, 0.38, wood, seg=6))
    body = J(P, "Stall.body")
    root = W.group("Stall", [body])
    root["size_xy"] = [W_, D]; root["counter_z"] = 0.89; root["vendor_xy"] = [0.0, -0.1]; root["customer_y"] = D / 2 + 0.6
    return root


# ================================================================ 5. trees
def palm(seed=0, height=None):
    rnd = random.Random(seed)
    H = height or rnd.uniform(8.5, 11.0)
    bark = M("palm_bark", "#8c7a63", 0.85, vary=0.1, vary_scale=8)
    fr = M("palm_frond", "#5b863a", 0.65, vary=0.14, vary_scale=0.8)
    frd = M("palm_dry", "#a98b4e", 0.75, vary=0.1)
    nut = M("coconut", "#6f8a35", 0.5, vary=0.12)
    P = []
    # curved trunk with leaf-scar rings
    lean = rnd.uniform(1.0, 2.2); ang = rnd.uniform(0, 6.28)
    dirv = Vector((math.cos(ang), math.sin(ang), 0))
    pts, rr = [], []
    nseg = 70
    for i in range(nseg + 1):
        t = i / nseg
        off = dirv * lean * (t ** 1.6)
        pts.append(Vector((0, 0, t * H)) + off)
        base = 0.26 * (1 - 0.3 * t) + 0.12 * max(0, 0.15 - t) / 0.15
        rr.append(base * (1 + 0.07 * (1 if (i % 3) == 0 else 0)))
    P.append(tube("trunk", pts, rr, bark, seg=12))
    top = pts[-1]
    tdir = (pts[-1] - pts[-3]).normalized()
    P.append(W.sphere("crown", top + tdir * 0.1, (0.3, 0.3, 0.35), M("palm_crown", "#6b6a3c", 0.8, vary=0.1), seg=12, rings=8))
    # coconuts
    for i in range(7):
        a = rnd.random() * 6.28
        P.append(W.sphere("nut", top + Vector((0.32 * math.cos(a), 0.32 * math.sin(a), -0.25 - rnd.random() * 0.2)), (0.14, 0.14, 0.16), nut, seg=10, rings=7))
    # fronds
    nf = 15
    for f in range(nf):
        a = 2 * math.pi * f / nf + rnd.uniform(-0.15, 0.15)
        dry = f % 7 == 3
        elev = rnd.uniform(0.15, 0.75) if not dry else -0.9
        L = rnd.uniform(3.6, 4.6)
        d0 = Vector((math.cos(a) * math.cos(elev), math.sin(a) * math.cos(elev), math.sin(elev)))
        rach = []; p = top.copy(); d = d0.copy(); n = 16
        for k in range(n + 1):
            rach.append(p.copy())
            d = (d + Vector((0, 0, -0.085 * (1 + k / n)))).normalized()
            p = p + d * (L / n)
        P.append(tube("rachis", rach, [0.05 * (1 - 0.8 * k / n) + 0.01 for k in range(n + 1)], frd if dry else fr, seg=5))
        # leaflets
        verts, faces = [], []
        for k in range(2, n + 1):
            t = k / n
            tg = (rach[min(k + 1, n)] - rach[k - 1]).normalized()
            side = tg.cross(Vector((0, 0, 1)))
            if side.length < 1e-4:
                side = Vector((1, 0, 0))
            side.normalize()
            ll = 1.15 * math.sin(math.pi * (0.15 + 0.85 * t)) ** 0.6 * (0.85 if dry else 1.0)
            for s in (-1, 1):
                dirl = (side * s * 0.75 + tg * 0.45 + Vector((0, 0, -0.55 - (0.3 if dry else 0)))).normalized()
                base = rach[k]
                tip = base + dirl * ll
                wv = dirl.cross(tg).normalized() * 0.055
                i0 = len(verts)
                verts += [tuple(base), tuple(base + dirl * ll * 0.45 + wv), tuple(tip), tuple(base + dirl * ll * 0.45 - wv + Vector((0, 0, 0.03)))]
                faces.append((i0, i0 + 1, i0 + 2, i0 + 3))
        P.append(W.from_pydata("leaflets", verts, faces, frd if dry else fr, smooth=True))
    body = J(P, "Palm.body")
    root = W.group("Palm", [body])
    root["height"] = round(H, 2); root["crown_xyz"] = [round(top.x, 2), round(top.y, 2), round(top.z, 2)]
    return root


def casuarina(seed=0, height=None):
    """Casuarina (jhau): tall straight trunk, narrow open crown, branches that rise then let wispy needle-strands hang down."""
    rnd = random.Random(seed)
    H = height or rnd.uniform(11, 15)
    bark = M("cas_bark", "#6e5a4a", 0.85, vary=0.12, vary_scale=6)
    fol = M("cas_needles", "#667a52", 0.8, vary=0.2, vary_scale=0.9)
    core = M("cas_core", "#46583c", 0.9, vary=0.15, vary_scale=1.5)
    P = []
    trunk_at = lambda t: Vector((0.1 * math.sin(t * 5 + seed), 0.1 * math.cos(t * 4 + seed), t * H))
    P.append(tube("trunk", [trunk_at(i / 20) for i in range(21)], [0.2 * (1 - 0.85 * i / 20) + 0.02 for i in range(21)], bark, seg=9))
    clumps = []
    nb = 16
    for i in range(nb):
        t = 0.25 + 0.7 * i / nb + rnd.uniform(-0.02, 0.02)
        a = i * 2.4 + rnd.uniform(-0.3, 0.3)
        reach = (1 - t) ** 0.9 * H * 0.24 + 0.5
        base = trunk_at(t)
        tip = base + Vector((math.cos(a) * reach, math.sin(a) * reach, reach * 0.6))
        P.append(tube("branch", [base, (base + tip) / 2 + Vector((0, 0, 0.12)), tip], [0.07 * (1 - t) + 0.025, 0.05 * (1 - t) + 0.018, 0.012], bark, seg=5))
        for k in (0.5, 1.0):
            clumps.append((base.lerp(tip, k), (0.7 + 0.7 * (1 - t)) * rnd.uniform(0.85, 1.15), a))
    clumps.append((trunk_at(1.0) + Vector((0, 0, 0.2)), 0.75, 0.0))
    clumps.append((trunk_at(0.93), 0.95, 1.0))
    # needle strands: thin tapering ribbons hanging from each clump, plus a small dark core for density
    b = bmesh.new()
    for ci, (c, sz, a) in enumerate(clumps):
        ns = 56
        for s in range(ns):
            u = rnd.random() * 2 * math.pi; rr_ = sz * math.sqrt(rnd.random())
            o = c + Vector((math.cos(u) * rr_ * 1.25, math.sin(u) * rr_ * 1.25, rnd.uniform(-0.15, 0.25) * sz))
            out = Vector((math.cos(u), math.sin(u), 0))
            L = rnd.uniform(0.6, 1.3) * (0.7 + 0.5 * sz)
            pts = [o, o + out * 0.18 * L + Vector((0, 0, -0.25 * L)), o + out * 0.26 * L + Vector((0, 0, -0.62 * L)), o + out * 0.3 * L + Vector((0, 0, -L))]
            side = out.cross(Vector((0, 0, 1))).normalized()
            wv = [0.07, 0.06, 0.04, 0.008]
            vs = [(b.verts.new(p + side * w), b.verts.new(p - side * w)) for p, w in zip(pts, wv)]
            for k in range(3):
                b.faces.new((vs[k][0], vs[k][1], vs[k + 1][1], vs[k + 1][0]))
    needles = mk("needles", b, [fol], recalc=False)
    P.append(needles)
    for ci, (c, sz, a) in enumerate(clumps):
        bb = bmesh.new(); bmesh.ops.create_icosphere(bb, subdivisions=2, radius=1.0)
        for v in bb.verts:
            p = v.co.copy(); r = 1 + 0.3 * noise.noise(p * 1.7 + Vector((ci * 3.1, ci * 1.3, 0)))
            v.co = c + Vector((p.x * 0.62, p.y * 0.62, p.z * 0.5 - 0.75)) * r * sz
        P.append(mk("core", bb, [core]))
    body = J(P, "Casuarina.body")
    root = W.group("Casuarina", [body])
    root["height"] = round(H + 0.9, 2)
    return root


# ================================================================ 6. mela block
_PROTO = {}


def _proto(key, fn):
    """Build a prop once, keep its meshes for linked duplicates (block instancing)."""
    if key in _PROTO:
        return _PROTO[key]
    root = fn()
    out = {}
    for ch in root.children:
        out[ch.name.split(".")[1]] = (ch.data, tuple(ch.location))
    col = root.users_collection[0]
    for ch in list(root.children):
        bpy.data.objects.remove(ch, do_unlink=True)
    bpy.data.objects.remove(root, do_unlink=True)
    if len(col.all_objects) == 0:            # keep a stand-alone copy of the same prop if one was built earlier
        bpy.data.collections.remove(col)
    _PROTO[key] = out
    return out


def mela_block(seed=1, size=(120.0, 120.0)):
    """One instance-ready camp block: 3x3 cells of tents separated by 5 m lanes (2.5 m half-lanes on the block edges so
    tiled blocks meet in full lanes). Every repeated prop is a linked duplicate of one prototype mesh."""
    rnd = random.Random(seed)
    SX, SY = size; lane = 5.0; mg = lane / 2
    cw, ch = (SX - 3 * lane) / 3, (SY - 3 * lane) / 3
    name = f"MelaBlock_s{seed}"
    objs = []

    def put(key, fn, loc, yaw=0.0, s=1.0, part="body"):
        mesh, off = _proto(key, fn)[part]
        o = bpy.data.objects.new(f"{name}.{key}", mesh)
        bpy.context.scene.collection.objects.link(o)
        o.location = Vector(loc) + Matrix.Rotation(yaw, 3, "Z") @ Vector(off) * s
        o.rotation_euler = (0, 0, yaw); o.scale = (s, s, s)
        objs.append(o)
        return o

    wind = math.radians(rnd.uniform(-20, 20))       # all flags stream the same way (sea breeze toward +X)

    def flag(x, y, h=None):
        col = rnd.choices(["saffron", "orange", "red", "yellow", "white"], [60, 15, 9, 10, 6])[0]
        hh = h or rnd.choice([8.0, 9.0, 10.0])
        key = f"flag_{col}_{int(hh)}"
        fn = lambda: flag_pole(col, hh, seed=int(hh) * 13 + len(col))
        yaw = wind + rnd.uniform(-0.25, 0.25)
        put(key, fn, (x, y, 0), yaw, part="pole")
        c = put(key, fn, (x, y, 0), yaw, part="cloth")
        add_wave(c, 1.9, phase=rnd.uniform(0, 60))

    def tent_at(kind, x, y, yaw, s=1.0):
        v = rnd.randrange(6) if kind == "ridge" else rnd.randrange(2)
        put(f"tent_{kind}{v}", lambda: tent(kind, v), (x, y, 0), yaw, s)

    cells = []
    for i in range(3):
        for j in range(3):
            cells.append((-SX / 2 + mg + i * (cw + lane), -SY / 2 + mg + j * (ch + lane), i, j))
    kinds = ["rows"] * 5 + ["mixed"] * 3 + ["square"]
    rnd.shuffle(kinds)
    for (x0, y0, ci, cj), kind in zip(cells, kinds):
        ix0, iy0, iw, ih = x0 + 1.0, y0 + 1.0, cw - 2.0, ch - 2.0     # 1 m margin kept for flag poles / palms
        if kind in ("rows", "mixed"):
            ys = []
            rows_h = 4 * 6 + 2 * 1.2 + 3.0
            yb = iy0 + (ih - rows_h) / 2 + 3.0
            ys = [(yb, -1), (yb + 7.2, 1), (yb + 16.2, -1), (yb + 23.4, 1)]
            if kind == "mixed":                                   # stall row facing the lane on the high-Y edge
                ys = ys[:3]
                nst = int(iw // 3.3)
                for k in range(nst):
                    sx = ix0 + (iw - nst * 3.3) / 2 + 1.65 + k * 3.3
                    put(f"stall{k % 3}", lambda k=k: stall(k % 3, lite=True), (sx, iy0 + ih - 1.1, 0), 0.0)
                ys = [(y - 1.5, d) for y, d in ys]
            ntx = int((iw + 1.3) // 5.3)
            for (yc, d) in ys:
                for k in range(ntx):
                    tx = ix0 + (iw - (ntx * 5.3 - 1.3)) / 2 + 2.0 + k * 5.3
                    r = rnd.random()
                    yaw = (0 if d > 0 else math.pi) + rnd.uniform(-0.04, 0.04)
                    if r < 0.08:
                        tent_at("dome", tx, yc + d * 1.2, yaw)
                    elif r < 0.11:
                        s_ = rnd.randrange(3)
                        put("palm%d" % s_, lambda s_=s_: palm(s_), (tx, yc, 0), rnd.uniform(0, 6.28), rnd.uniform(0.9, 1.1))
                    else:
                        tent_at("ridge", tx, yc, yaw, rnd.uniform(0.95, 1.05))
            # flags in the gaps between back-to-back rows
            for (yc, d) in ys[1::2]:
                for k in range(0, ntx - 1, 2):
                    gx = ix0 + (iw - (ntx * 5.3 - 1.3)) / 2 + 2.0 + k * 5.3 + 2.65
                    flag(gx, yc - d * 3.6, rnd.choice([9.0, 10.0]))
        else:                                                      # open square: shamianas, sadhu domes, tall flags
            cx, cy = ix0 + iw / 2, iy0 + ih / 2
            tent_at("shamiana", cx, cy, rnd.choice([0, math.pi / 2]))
            for (dx, dy) in ((-10.5, 9.5), (10.5, -9.5)):
                tent_at("shamiana", cx + dx, cy + dy, 0, 0.85)
            for k in range(10):
                a = 2 * math.pi * k / 10 + 0.3
                px, py = cx + 10.0 * math.cos(a), cy + 10.0 * math.sin(a)
                if abs(px - cx - 10.5) < 5 and abs(py - cy + 9.5) < 5 or abs(px - cx + 10.5) < 5 and abs(py - cy - 9.5) < 5:
                    continue
                tent_at("dome", px, py, math.atan2(cy - py, cx - px) - math.pi / 2)
            for (dx, dy) in ((-6, -6), (6, 6), (-6, 6), (6, -6)):
                flag(cx + dx, cy + dy, 11.0)
            for k in range(14):                                      # outer ring of ridge tents facing the square
                a = 2 * math.pi * k / 14 + 0.1
                px, py = cx + 15.0 * math.cos(a), cy + 14.5 * math.sin(a)
                if abs(px - cx - 10.5) < 6 and abs(py - cy + 9.5) < 6 or abs(px - cx + 10.5) < 6 and abs(py - cy - 9.5) < 6:
                    continue
                tent_at("dome" if k % 3 == 0 else "ridge", px, py, math.atan2(cy - py, cx - px) - math.pi / 2, 0.9)
        # flags + palms along the cell margins (lane edges)
        for k in range(4):
            t = (k + 0.5) / 4
            for (fx, fy) in ((x0 + 0.5 + t * (cw - 1), y0 + 0.5), (x0 + 0.5, y0 + 0.5 + t * (ch - 1))):
                if rnd.random() < 0.75:
                    flag(fx, fy)
        flag(x0 + 0.5, y0 + 0.5, 10.0)
        if ci in (0, 2) or cj in (0, 2):                          # palms / casuarinas toward the block edges
            for k in range(rnd.randint(1, 3)):
                edge = rnd.choice([e for e in ("l", "r", "b", "t") if (e == "l" and ci == 0) or (e == "r" and ci == 2) or (e == "b" and cj == 0) or (e == "t" and cj == 2)])
                t = rnd.uniform(0.1, 0.9)
                px = {"l": x0 + 0.5, "r": x0 + cw - 0.5}.get(edge, x0 + t * cw)
                py = {"b": y0 + 0.5, "t": y0 + ch - 0.5}.get(edge, y0 + t * ch)
                if rnd.random() < 0.7:
                    s_ = rnd.randrange(3)
                    put(f"palm{s_}", lambda s_=s_: palm(s_), (px, py, 0), rnd.uniform(0, 6.28), rnd.uniform(0.9, 1.1))
                else:
                    s_ = rnd.randrange(2)
                    put(f"cas{s_}", lambda s_=s_: casuarina(s_), (px, py, 0), rnd.uniform(0, 6.28), rnd.uniform(0.9, 1.1))
    root = W.group(name, objs)
    xs = [-SX / 2 + mg + cw + lane / 2, -SX / 2 + mg + 2 * cw + 1.5 * lane]
    ys_ = [-SY / 2 + mg + ch + lane / 2, -SY / 2 + mg + 2 * ch + 1.5 * lane]
    root["lanes"] = [[x, -SY / 2, x, SY / 2] for x in xs] + [[-SX / 2, y, SX / 2, y] for y in ys_]
    root["edge_lanes"] = [[-SX / 2, -SY / 2, -SX / 2, SY / 2], [SX / 2, -SY / 2, SX / 2, SY / 2], [-SX / 2, -SY / 2, SX / 2, -SY / 2], [-SX / 2, SY / 2, SX / 2, SY / 2]]
    root["lane_width"] = lane; root["edge_lane_half_width_inside"] = mg; root["size_xy"] = [SX, SY]
    root["cell_size_xy"] = [cw, ch]
    return root


# ================================================================ build all
def build_all():
    W.clear()
    r = temple(); r.location = (0, 0, 0)
    x = 20
    for k in ("ridge", "shamiana", "dome"):
        r = tent(k); r.location = (x, 0, 0); x += 10
    r = flag_pole("saffron"); r.location = (x, 0, 0); x += 5
    r = stall(); r.location = (x, 0, 0); x += 6
    r = palm(0); r.location = (x, 0, 0); x += 6
    r = casuarina(0); r.location = (x, 0, 0)
    for s in (1, 2):
        r = mela_block(s); r.location = (60 + (s - 1) * 125, 140, 0)
    W.save(BLEND)


# ================================================================ previews
def tri_count(objs):
    dg = bpy.context.evaluated_depsgraph_get(); n = 0
    for o in objs:
        if o.type != "MESH":
            continue
        me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); n += len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
    return n


def report(root):
    bpy.context.view_layer.update()
    ch = [o for o in root.children_recursive if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in ch for c in o.bound_box]
    mn = [min(p[i] for p in pts) for i in range(3)]; mx = [max(p[i] for p in pts) for i in range(3)]
    print(f"REPORT {root.name}: tris={tri_count(ch)} dims=({mx[0]-mn[0]:.2f}, {mx[1]-mn[1]:.2f}, {mx[2]-mn[2]:.2f}) "
          f"min={[round(v,2) for v in mn]} max={[round(v,2) for v in mx]} props={ {k: root[k] for k in root.keys()} }")


def shot(name, **kw):
    kw["yaw"] = kw.get("yaw", 35.0) + 180.0          # yaw measured from the FRONT (+Y) of the props
    W.preview(os.path.join(OUT, f"mela_{name}.png"), **kw)


def run_preview(which):
    W.clear()
    bpy.context.scene.frame_set(24)
    if which == "temple":
        r = temple(); report(r)
        capsule((2.0, 11.3, 0)); capsule((1.2, 8.9, 1.2)); capsule((-12.5, 3, 0))
        shot("temple_3q", yaw=30, pitch=14)
        shot("temple_detail", target=(0, 7.5, 3.5), dist=17, yaw=22, pitch=8)
    elif which == "far":
        r = temple(); capsule((2.0, 11.3, 0))
        shot("temple_far2km", target=(0, 0, 10), dist=2000, yaw=25, pitch=4, lens=200)
    elif which == "tent":
        a = tent("ridge", 0); b = tent("shamiana", 0); c = tent("dome", 0); d = tent("ridge", 1); e = tent("shamiana", 1)
        for r in (a, b, c):
            report(r)
        b.location = (8, -1, 0); c.location = (-5, 2, 0); d.location = (-0.3, -8, 0); e.location = (12, -11, 0)
        capsule((1.5, 3.8, 0)); capsule((8.5, 2, 0)); capsule((-3.0, 2.6, 0))
        shot("tent_3q", yaw=28, pitch=16)
        shot("tent_detail", target=(0.5, 3.0, 1.3), dist=8.5, yaw=25, pitch=8)
        shot("tent_dome_detail", target=(-5, 2.5, 1.0), dist=6.5, yaw=-20, pitch=10)
    elif which == "flag":
        r = flag_pole("saffron"); report(r)
        r2 = flag_pole("red", 8.0, seed=3); r2.location = (3, -2, 0)
        capsule((0.8, 0.4, 0))
        bpy.context.scene.frame_set(30)
        shot("flag_3q", target=(1.5, -1, 4.6), dist=30, yaw=40, pitch=6)
        shot("flag_detail", target=(0.9, 0, 8.2), dist=5.0, yaw=55, pitch=6)
        # frame-advance check: cloth must ripple
        cl = bpy.data.objects["Flag.cloth"]; dg = bpy.context.evaluated_depsgraph_get()
        for f in (1, 12, 24, 48):
            bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            me = cl.evaluated_get(dg).to_mesh(); ys = [v.co.y for v in me.vertices]
            print(f"WAVE frame {f}: y range {min(ys):.3f}..{max(ys):.3f} tip y {me.vertices[-1].co.y:.3f} hoist y {me.vertices[0].co.y:.3f}")
            cl.evaluated_get(dg).to_mesh_clear()
    elif which == "stall":
        r = stall(0); report(r)
        r2 = stall(1); r2.location = (3.4, 0, 0)
        capsule((-1.0, 2.0, 0))
        shot("stall_3q", yaw=25, pitch=12)
        shot("stall_detail", target=(0, 1.0, 1.2), dist=4.2, yaw=18, pitch=10)
    elif which == "trees":
        a = palm(0); b = palm(1); c = casuarina(0); d = casuarina(1)
        for r in (a, c):
            report(r)
        b.location = (5, -3, 0); c.location = (-6, 0, 0); d.location = (-11, -3, 0)
        capsule((1.0, 1.0, 0)); capsule((-5, 1.2, 0))
        shot("trees_3q", yaw=20, pitch=6)
        shot("trees_palm_detail", target=(0.8, 0, 8.5), dist=9, yaw=20, pitch=8)
    elif which == "block":
        r = mela_block(1); report(r)
        print("LANES", list(map(list, r["lanes"])))
        for (x0, y0, x1, y1) in r["lanes"]:
            for t in (0.2, 0.5, 0.8):
                capsule((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0))
        shot("block_3q", yaw=30, pitch=35)
        shot("block_lane", target=(-20, -5, 2.5), dist=28, yaw=8, pitch=12)
        shot("block_drone", target=(0, 30, 3), dist=60, yaw=170, pitch=18, lens=28)
    elif which == "aerial":
        t = temple(); t.location = (0, 75, 0)
        b1 = mela_block(1); b2 = mela_block(2)
        b1.location = (-62, -10, 0); b2.location = (62, -10, 0)
        for (src, loc) in ((b1, (-62, -135, 0)), (b2, (62, -135, 0))):
            inst = bpy.data.objects.new(src.name + "_inst", None); inst.instance_type = "COLLECTION"
            inst.instance_collection = src.users_collection[0]
            bpy.context.scene.collection.objects.link(inst)
            inst.location = Vector(loc) - src.location      # collection instance shows members at world pos + offset
        for k in range(30):
            capsule((random.uniform(-15, 15), random.uniform(90, 100), 0))
        shot("aerial_4blocks_temple", target=(0, -20, 0), dist=330, yaw=20, pitch=32, lens=35)
        shot("aerial_drone_low", target=(0, 55, 4), dist=70, yaw=5, pitch=14, lens=24)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
    if argv[0] == "build":
        build_all()
    elif argv[0] == "preview":
        for w_ in argv[1:]:
            run_preview(w_)
