# vehicles.py - Gangasagar world VEHICLE props (Blender 5.2, run with -b --factory-startup).
#   taxi()          Kolkata yellow Ambassador taxi           (Taxi.body / Taxi.wheel_FL..RR)
#   train(cars=3)   Indian suburban EMU local                (Train.coach_<i>, Train.bogie_<n>, Train.wheelset_<n>_<a>, Train.pantograph)
#   track(length)   broad-gauge track (1.676 m)              (static)
#   buffer_stop()   red-and-white buffer stop                (static)
#   hovercraft()    Coast Guard rescue hovercraft            (Hover.skirt, Hover.fan_L/R, Hover.prop_L/R, Hover.rudder_L/R, Hover.ramp, Hover.radar)
# Usage:  Blender -b --factory-startup --python vehicles.py -- [taxi|train|track|hover|all]
import sys, math, os, random
sys.path.insert(0, "/Users/hemendra/gangasagar-short/world")
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import wkit as W

OUT = "/Users/hemendra/gangasagar-short/world/out"
HERE = "/Users/hemendra/gangasagar-short/world/props"
PI = math.pi


# =====================================================================================================  helpers
def M(name, *a, **k):
    return W.mat("veh_" + name, *a, **k)


def mats():
    return dict(
        yellow=M("taxi_yellow", "#f3b412", 0.28, spec=0.6, vary=0.05),
        black=M("black_paint", "#1d1e21", 0.35, vary=0.03),
        glass=M("glass", "#2a3947", 0.08, spec=0.8, vary=0.04),
        chrome=M("chrome", "#d9dde2", 0.12, metal=1.0, vary=0.0),
        tyre=M("tyre", "#26272a", 0.75, vary=0.06, vary_scale=12),
        well=M("wheelwell", "#141414", 0.9, vary=0.0),
        lamp=M("lamp", "#fff7dc", 0.1, emit=("#fff2cc", 0.6), vary=0.0),
        amber=M("amber", "#e8902a", 0.2, emit=("#e8902a", 0.3), vary=0.0),
        red_lamp=M("red_lamp", "#b5262a", 0.2, emit=("#b5262a", 0.4), vary=0.0),
        dark=M("dark_metal", "#3a3d42", 0.55, metal=0.3, vary=0.08),
        steel=M("steel", "#8e9399", 0.4, metal=0.8, vary=0.06),
    )


def smoothstep_cr(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def resample(keys, sub=6):
    """Catmull-Rom through key tuples (all numeric) -> dense list."""
    out = []
    n = len(keys)
    for i in range(n - 1):
        k0, k1, k2, k3 = keys[max(0, i - 1)], keys[i], keys[i + 1], keys[min(n - 1, i + 2)]
        for s in range(sub):
            t = s / sub
            out.append(tuple(smoothstep_cr(a, b, c, d, t) for a, b, c, d in zip(k0, k1, k2, k3)))
    out.append(tuple(keys[-1]))
    return out


def sect(hw, zb, zt, nt, nb, tumble, n):
    """Superellipse cross-section points (x, z, xn, zn); tumble narrows the top linearly."""
    zc, hh = (zb + zt) / 2, (zt - zb) / 2
    dense = []
    K = 1024
    for i in range(K):
        t = 2 * PI * i / K
        c, s = math.cos(t), math.sin(t)
        e = nt if s >= 0 else nb
        xn = math.copysign(abs(c) ** (2 / e), c)
        zn = math.copysign(abs(s) ** (2 / e), s)
        z = zc + hh * zn
        f = (z - zb) / max(1e-6, (zt - zb))
        dense.append((hw * xn * (1 - tumble * f), z, xn, zn))
    # resample to n points evenly spaced by arc length (no coarse faces on flat sides)
    cum = [0.0]
    for i in range(1, K + 1):
        a, b = dense[i - 1], dense[i % K]
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tot = cum[-1]
    pts, j = [], 0
    for i in range(n):
        L = tot * i / n
        while cum[j + 1] < L:
            j += 1
        a, b = dense[j], dense[(j + 1) % K]
        u = (L - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
        pts.append(tuple(a[k] + (b[k] - a[k]) * u for k in range(4)))
    return pts


def loft(name, keys, mlist, classify=None, n=48, sub=5, cap=True, coll=None):
    """keys: [(y, hw, zb, zt, nt, nb, tumble), ...] ordered by y. classify(center, normal, xn, zn) -> material index."""
    st = resample(keys, sub)
    b = bmesh.new()
    rings, meta = [], {}
    for (y, hw, zb, zt, nt, nb, tu) in st:
        ring = []
        for (x, z, xn, zn) in sect(hw, zb, zt, nt, nb, tu, n):
            v = b.verts.new((x, y, z)); meta[v] = (xn, zn); ring.append(v)
        rings.append(ring)
    for a, c in zip(rings, rings[1:]):
        for i in range(n):
            b.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i]))
    if cap:
        b.faces.new(list(reversed(rings[0]))); b.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.normal_update()
    if classify:
        for f in b.faces:
            c = f.calc_center_median()
            xn = sum(meta[v][0] for v in f.verts) / len(f.verts)
            zn = sum(meta[v][1] for v in f.verts) / len(f.verts)
            f.material_index = classify(c, f.normal, xn, zn)
    o = W._obj(name, b, None, smooth=True, coll=coll)
    for m in mlist:
        o.data.materials.append(m)
    return o


def bake(o):
    """Apply all modifiers (evaluated mesh becomes the data)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    old = o.data
    o.modifiers.clear()
    o.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return o


def boolean_cut(o, cutters, mat_transfer=True):
    """Exact boolean difference with one joined cutter object, then bake; cutter removed."""
    if not cutters:
        return o
    cut = W.join(cutters, o.name + "_cut") if len(cutters) > 1 else cutters[0]
    if cut.modifiers:
        bake(cut)
    md = o.modifiers.new("cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = cut
    md.solver = "EXACT"
    if mat_transfer:
        try:
            md.material_mode = "TRANSFER"
        except Exception:
            pass
    cut.hide_render = True; cut.hide_viewport = False
    bake(o)
    bpy.data.objects.remove(cut, do_unlink=True)
    return o


def set_origin(o, p):
    p = Vector(p)
    o.data.transform(Matrix.Translation(-p))
    o.location = p
    return o


def rod(name, p1, p2, r, m=None, seg=10):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    o = W.cyl(name, (0, 0, 0), r, d.length, m, seg=seg)
    q = d.to_track_quat("Z", "Y")
    o.data.transform(q.to_matrix().to_4x4())
    o.data.transform(Matrix.Translation((p1 + p2) / 2))
    return o


def lathe_axis(name, profile, m, axis="X", sign=1, seg=40):
    """Lathe about Z through origin, then turn its +Z to the given axis (sign = direction)."""
    o = W.lathe(name, profile, m, seg=seg)
    if axis == "X":
        o.data.transform(Matrix.Rotation(sign * PI / 2, 4, "Y"))
    elif axis == "Y":
        o.data.transform(Matrix.Rotation(-sign * PI / 2, 4, "X"))
    return o


def torus(name, R, r, m, seg=36, rseg=12):
    prof = [(R + r * math.cos(2 * PI * i / rseg), r * math.sin(2 * PI * i / rseg)) for i in range(rseg + 1)]
    return W.lathe(name, prof, m, seg=seg)


def place(o, loc=(0, 0, 0), rot=(0, 0, 0)):
    o.data.transform(Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4())
    return o


def surface_strip(name, body, pts_out, direction, width, m, lift=0.004):
    """Project a polyline (points outside the body, cast along `direction`) onto the body and lay a thin
    ribbon (trim, shut lines) on it."""
    bpy.context.view_layer.update()
    d = Vector(direction).normalized()
    hits = []
    for p in pts_out:
        ok, loc, nrm, _ = body.ray_cast(Vector(p), d, distance=10.0)
        if ok:
            hits.append((loc, nrm))
    if len(hits) < 2:
        return None
    verts, faces = [], []
    for i, (loc, nrm) in enumerate(hits):
        if i < len(hits) - 1:
            t = (hits[i + 1][0] - loc)
        else:
            t = (loc - hits[i - 1][0])
        side = nrm.cross(t).normalized() * (width / 2)
        c = loc + nrm * lift
        verts += [tuple(c - side), tuple(c + side)]
    for i in range(len(hits) - 1):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return W.from_pydata(name, verts, faces, m)


def capsule(loc):
    m = W.mat("veh_scale_capsule", "#d0603f", 0.5, vary=0.0)
    a = W.cyl("_cap_a", (loc[0], loc[1], 0.85), 0.22, 1.26, m)
    b = W.sphere("_cap_b", (loc[0], loc[1], 0.22), (0.22, 0.22, 0.22), m)
    c = W.sphere("_cap_c", (loc[0], loc[1], 1.48), (0.22, 0.22, 0.22), m)
    o = W.join([a, b, c], "_capsule")
    o.location.z += loc[2] if len(loc) > 2 else 0
    return o


def shot(path, root, target, dist, yaw, pitch, lens=50, cap=None, cap_z=0.0):
    """Render a preview of one prop (others hidden) with a 1.7 m capsule."""
    keep = set()
    stack = [root]
    while stack:
        o = stack.pop(); keep.add(o.name); stack.extend(o.children)
    extra = []
    if isinstance(root.get("_with"), str):
        for nm in root["_with"].split(","):
            r2 = bpy.data.objects.get(nm)
            if r2:
                st = [r2]
                while st:
                    o = st.pop(); keep.add(o.name); st.extend(o.children)
    hidden = []
    for o in bpy.context.scene.objects:
        if o.name not in keep and not o.hide_render:
            o.hide_render = True; hidden.append(o)
    cp = None
    if cap is not None:
        cp = capsule(cap); cp.location.z = cap_z
    W.preview(path, target=target, dist=dist, yaw=yaw, pitch=pitch, lens=lens)
    if cp:
        bpy.data.objects.remove(cp, do_unlink=True)
    for o in hidden:
        o.hide_render = False
    print("PREVIEW", path)


def tri_count(root):
    dg = bpy.context.evaluated_depsgraph_get()
    n = 0
    stack = [root]
    while stack:
        o = stack.pop(); stack.extend(o.children)
        if o.type == "MESH":
            me = o.evaluated_get(dg).to_mesh()
            me.calc_loop_triangles(); n += len(me.loop_triangles)
            o.evaluated_get(dg).to_mesh_clear()
    return n


def rounded_poly(corners, r, seg=5):
    """2D polygon with filleted corners (r scalar or per-corner list)."""
    n = len(corners)
    rs = r if isinstance(r, (list, tuple)) else [r] * n
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(corners[i - 1]), Vector(corners[i]), Vector(corners[(i + 1) % n])
        a, b = (p0 - p1).normalized(), (p2 - p1).normalized()
        rr = min(rs[i], (p0 - p1).length * 0.45, (p2 - p1).length * 0.45)
        s0, s1 = p1 + a * rr, p1 + b * rr
        for k in range(seg + 1):
            t = k / seg
            q = (1 - t) ** 2 * s0 + 2 * (1 - t) * t * p1 + t * t * s1
            out.append((q.x, q.y))
    return out


def window_cutter(name, body, pts_out, direction, glass, seal, inset=0.022, depth=0.8):
    """Raycast an outline onto `body`, fit a plane through the hits, and build a prism cutter whose inner face
    (inset below the deepest hit) becomes the glass pane after a TRANSFER boolean; side walls become the seal."""
    bpy.context.view_layer.update()
    d = Vector(direction).normalized()
    hits = []
    for p in pts_out:
        ok, loc, nrm, _ = body.ray_cast(Vector(p), d, distance=10.0)
        if ok:
            hits.append(loc.copy())
    if len(hits) < 3:
        print("window_cutter: missed", name); return None
    c = sum(hits, Vector()) / len(hits)
    nrm = Vector()
    for i in range(len(hits)):
        a, b = hits[i] - c, hits[(i + 1) % len(hits)] - c
        nrm += a.cross(b)
    nrm.normalize()
    if nrm.dot(-d) < 0:
        nrm = -nrm
    mind = min((h - c).dot(nrm) for h in hits)
    p0 = c + nrm * (mind - inset)
    base = [h - nrm * ((h - p0).dot(nrm)) for h in hits]
    top = [v + nrm * depth for v in base]
    n = len(base)
    verts = [tuple(v) for v in base + top]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    o = W.from_pydata(name, verts, faces, None, smooth=False)
    o.data.materials.append(glass); o.data.materials.append(seal)
    for k, f in enumerate(o.data.polygons):
        f.material_index = 0 if k < 2 else 1
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return o


def bar_sweep(name, path, w, h, m, seg=6):
    """Rounded-rectangle bar swept along a 3D polyline (bumpers, rails)."""
    sec = []
    for k in range(4 * seg):
        t = 2 * PI * k / (4 * seg)
        c, s_ = math.cos(t), math.sin(t)
        sec.append((w / 2 * math.copysign(abs(c) ** 0.5, c), h / 2 * math.copysign(abs(s_) ** 0.5, s_)))
    b = bmesh.new()
    rings = []
    P = [Vector(p) for p in path]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        side = t.cross(Vector((0, 0, 1))).normalized()
        rings.append([b.verts.new(p + side * u + Vector((0, 0, v))) for u, v in sec])
    n = len(sec)
    for a, c in zip(rings, rings[1:]):
        for i in range(n):
            b.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i]))
    b.faces.new(list(reversed(rings[0]))); b.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return W._obj(name, b, m, smooth=True)


# =====================================================================================================  TAXI
def _taxi_wheel(name, right):
    K = mats()
    w = 0.165
    tyre = [(0.205, -w / 2), (0.29, -w / 2), (0.318, -w / 2 + 0.018), (0.33, -0.045), (0.332, 0.0), (0.33, 0.045),
            (0.318, w / 2 - 0.018), (0.29, w / 2), (0.205, w / 2), (0.205, -w / 2)]
    rim = [(0.208, 0.05), (0.19, 0.055), (0.165, 0.04), (0.13, 0.045)]
    cap = [(0.135, 0.044), (0.13, 0.062), (0.105, 0.08), (0.06, 0.09), (0.0, 0.093)]
    back = [(0.0, -0.03), (0.207, -0.03)]
    parts = [W.lathe(name + "_t", tyre, K["tyre"], seg=40), W.lathe(name + "_r", rim, K["black"], seg=40),
             W.lathe(name + "_c", cap, K["chrome"], seg=40), W.lathe(name + "_b", back, K["black"], seg=40)]
    # tread grooves (two dark rings) to make the tyre read as a tyre, not a disc
    for zz in (-0.03, 0.03):
        g = torus(name + "_g", 0.331, 0.006, K["well"], seg=40, rseg=6); place(g, (0, 0, zz)); parts.append(g)
    o = W.join(parts, name)
    o.data.transform(Matrix.Rotation(PI / 2 if right else -PI / 2, 4, "Y"))
    return o


def taxi():
    K = mats()
    FA, RA, AZ = 1.30, -1.17, 0.33          # front / rear axle y, axle height
    TW = 0.685                               # wheel centre |x|
    # ---------------- lower body (bonnet, flanks, boot) - Ambassador: humped bonnet, round fenders, humped boot
    #        y      hw     zb    zt    nt   nb  tumble
    lk = [(-2.10, 0.66, 0.42, 0.66, 2.6, 3.0, 0.10),
          (-2.05, 0.77, 0.35, 0.79, 3.0, 4.0, 0.08),
          (-1.90, 0.82, 0.31, 0.90, 3.2, 5.0, 0.07),
          (-1.55, 0.835, 0.30, 0.97, 3.4, 6.0, 0.07),
          (-1.00, 0.835, 0.30, 1.00, 5.0, 6.0, 0.06),
          (0.00, 0.835, 0.29, 1.01, 5.5, 6.0, 0.06),
          (0.90, 0.835, 0.30, 1.00, 5.0, 6.0, 0.06),
          (1.45, 0.835, 0.30, 0.975, 3.0, 6.0, 0.07),
          (1.90, 0.82, 0.31, 0.93, 2.8, 5.0, 0.07),
          (2.06, 0.77, 0.35, 0.86, 2.6, 4.0, 0.08),
          (2.11, 0.68, 0.42, 0.76, 2.4, 3.0, 0.10)]
    body = loft("Taxi.lower", lk, [K["yellow"]], n=56, sub=6)
    # wheel arches: round cutters, dark wells
    cutters = []
    for y in (FA, RA):
        for s in (-1, 1):
            c = W.cyl("_arch", (s * 0.78, y, AZ), 0.405, 0.42, K["well"], rot=(0, PI / 2, 0), seg=40)
            cutters.append(c)
    boolean_cut(body, cutters)

    # ---------------- greenhouse (upright cabin, Ambassador: tall glass, thin pillars, rounded roof)
    gk = [(-1.27, 0.74, 0.90, 0.985, 6, 6, 0.20),
          (-1.12, 0.74, 0.90, 1.20, 6, 6, 0.20),
          (-0.96, 0.74, 0.90, 1.38, 6, 6, 0.20),
          (-0.72, 0.74, 0.90, 1.505, 6, 6, 0.20),
          (-0.40, 0.74, 0.90, 1.545, 6, 6, 0.20),
          (0.15, 0.74, 0.90, 1.55, 6, 6, 0.20),
          (0.44, 0.74, 0.90, 1.52, 6, 6, 0.20),
          (0.62, 0.74, 0.90, 1.39, 6, 6, 0.20),
          (0.80, 0.74, 0.90, 1.19, 6, 6, 0.20),
          (0.95, 0.74, 0.90, 0.99, 6, 6, 0.20)]
    gh = loft("Taxi.cabin", gk, [K["yellow"]], None, n=96, sub=8)
    # windows: clean-edged pockets cut into the cabin; pocket floor = flat glass pane, pocket walls = black seal
    seal = M("rubber_seal", "#151617", 0.6, vary=0.0)
    cuts = []
    for s_ in (-1, 1):
        fw = rounded_poly([(0.05, 1.08), (0.84, 1.08), (0.47, 1.45), (0.05, 1.45)], 0.035)
        rw = rounded_poly([(-0.035, 1.08), (-0.035, 1.45), (-0.62, 1.45), (-0.80, 1.08)], [0.035, 0.035, 0.12, 0.05])
        for poly in (fw, rw):
            c = window_cutter("_wc", gh, [(s_ * 1.5, y, z) for y, z in poly], (-s_, 0, 0), K["glass"], seal)
            if c: cuts.append(c)
    ws = rounded_poly([(-0.60, 1.08), (0.60, 1.08), (0.53, 1.46), (-0.53, 1.46)], 0.07)
    c = window_cutter("_wsc", gh, [(x, 3.0, z) for x, z in ws], (0, -1, 0), K["glass"], seal); cuts.append(c)
    rw = rounded_poly([(0.58, 1.08), (-0.58, 1.08), (-0.52, 1.44), (0.52, 1.44)], 0.08)
    c = window_cutter("_rwc", gh, [(x, -3.0, z) for x, z in rw], (0, 1, 0), K["glass"], seal); cuts.append(c)
    boolean_cut(gh, [c for c in cuts if c])

    parts = [body, gh]
    # ---------------- front: grille, round headlamps in the fenders, parking lamps, bumper with overriders
    yF = 2.115
    grille_bg = W.box("_gbg", (0, yF - 0.02, 0.60), (0.80, 0.06, 0.22), K["well"], bevel=0.03)
    grille_fr = W.box("_gfr", (0, yF - 0.005, 0.60), (0.86, 0.035, 0.27), K["chrome"], bevel=0.03)
    parts += [grille_fr, grille_bg]
    grille_fr.data.transform(Matrix.Translation((0, 0, 0)))
    # cut the frame's middle so it reads as a frame: put the dark bg slightly in front and chrome bars over it
    grille_bg.location.y += 0.02
    for i in range(5):
        parts.append(W.box("_gbar", (0, yF + 0.02, 0.52 + i * 0.04), (0.74, 0.02, 0.012), K["chrome"]))
    for s in (-1, 1):
        parts.append(W.box("_gvb", (s * 0.2, yF + 0.025, 0.60), (0.014, 0.02, 0.2), K["chrome"]))
    for s in (-1, 1):
        hx, hz = s * 0.555, 0.72
        ok, hl_loc, _, _ = body.ray_cast(Vector((hx, 3.0, hz)), Vector((0, -1, 0)), distance=5)
        hy = (hl_loc.y - 0.035) if ok else 2.0
        bez = lathe_axis("_hlb", [(0.0, 0.0), (0.118, 0.0), (0.124, 0.03), (0.112, 0.06), (0.098, 0.065)], K["chrome"], "Y", 1, 36)
        bez.data.transform(Matrix.Translation((hx, hy, hz)))
        lens_ = lathe_axis("_hll", [(0.099, 0.06), (0.08, 0.085), (0.04, 0.097), (0.0, 0.1)], K["lamp"], "Y", 1, 36)
        lens_.data.transform(Matrix.Translation((hx, hy, hz)))
        parts += [bez, lens_]
        pk = W.box("_park", (s * 0.53, yF - 0.0, 0.53), (0.12, 0.05, 0.06), K["amber"], bevel=0.02)
        parts.append(pk)
    # front bumper: chrome blade wrapping round the corners + rubber-tipped overriders
    def bumper(y0, sgn):
        pp = []
        path = []
        for k in range(21):
            x = -0.86 + 1.72 * k / 20
            u = max(0.0, abs(x) - 0.62) / 0.24
            path.append((x, y0 - sgn * 0.20 * u * u, 0.43))
        pp.append(bar_sweep("_bmp", path, 0.10, 0.14, K["chrome"]))
        for s in (-1, 1):
            ov = W.box("_ovr", (s * 0.36, y0 + sgn * 0.03, 0.47), (0.07, 0.1, 0.24), K["chrome"], bevel=0.03)
            tip = W.box("_ovt", (s * 0.36, y0 + sgn * 0.085, 0.50), (0.05, 0.03, 0.08), K["black"], bevel=0.012)
            pp += [ov, tip]
        return pp
    parts += bumper(2.17, 1)
    parts += bumper(-2.15, -1)
    # rear: small round-cornered tail lamps, boot handle
    for s in (-1, 1):
        parts.append(W.box("_tail", (s * 0.6, -2.075, 0.70), (0.13, 0.06, 0.12), K["red_lamp"], bevel=0.03))
        parts.append(W.box("_tailc", (s * 0.6, -2.065, 0.70), (0.155, 0.05, 0.145), K["chrome"], bevel=0.035))
    parts.append(W.box("_bootH", (0, -2.06, 0.80), (0.26, 0.05, 0.05), K["chrome"], bevel=0.02))
    # bonnet ornament ridge (chrome strip down the hump)
    bpy.context.view_layer.update()
    # side: chrome belt trim, door shut lines, handles, mirrors
    for s in (-1, 1):
        tr = surface_strip("_belt", body, [(s * 1.5, y, 0.93 if y < 0.9 else 0.93 - (y - 0.9) * 0.06) for y in [1.65 - i * 0.1 for i in range(30)]], (-s, 0, 0), 0.022, K["chrome"])
        if tr: parts.append(tr)
        for y0 in (0.92, 0.0, -0.86):
            ln = surface_strip("_shut", body, [(s * 1.5, y0, z) for z in [0.37 + i * 0.05 for i in range(12)]], (-s, 0, 0), 0.012, K["well"])
            if ln: parts.append(ln)
        # roof gutter/drip trim along the greenhouse at window top
        for y0, z0 in ((0.75, 0.0),):
            pass
        for yh in (0.12, -0.78):
            ok, loc, nrm, _ = body.ray_cast(Vector((s * 1.5, yh, 0.90)), Vector((-s, 0, 0)), distance=5)
            if ok:
                parts.append(W.box("_handle", (loc.x + s * 0.02, loc.y, loc.z), (0.03, 0.16, 0.035), K["chrome"], bevel=0.012))
        # door mirror: stalk + round head
        parts.append(rod("_mst", (s * 0.80, 0.80, 1.02), (s * 0.90, 0.80, 1.10), 0.012, K["chrome"]))
        mh = lathe_axis("_mh", [(0.0, -0.02), (0.06, -0.02), (0.065, 0.0), (0.06, 0.02), (0.0, 0.025)], K["chrome"], "Y", 1, 24)
        mh.data.transform(Matrix.Translation((s * 0.91, 0.80, 1.13)))
        parts.append(mh)
        # quarter-vent divider + door-window frames (chrome thin)
    # side glass frames: chrome strip at window bottom edge
    # roof sign box (black, no text) on two clamp feet
    parts.append(W.box("_signbox", (0, 0.05, 1.67), (0.62, 0.20, 0.17), K["black"], bevel=0.035))
    parts.append(W.box("_signtop", (0, 0.05, 1.757), (0.58, 0.16, 0.012), M("sign_top", "#2c2d30", 0.3, vary=0.0), bevel=0.004))
    for s in (-1, 1):
        parts.append(W.box("_signfoot", (s * 0.22, 0.05, 1.575), (0.05, 0.16, 0.04), K["chrome"], bevel=0.01))
    # windscreen wipers
    for s in (-1, 1):
        parts.append(rod("_wiper", (s * 0.08, 0.86, 1.05), (s * 0.48, 0.80, 1.11), 0.008, K["black"]))
    # underbody: dark floor pan + exhaust
    parts.append(W.box("_floor", (0, -0.05, 0.33), (1.3, 3.2, 0.06), K["well"]))
    parts.append(rod("_exh", (0.35, -1.6, 0.30), (0.35, -2.12, 0.30), 0.025, K["steel"]))

    bodyobj = W.join(parts, "Taxi.body")
    set_origin(bodyobj, (0, RA, AZ))                  # pivot at the rear axle -> nose dips when rotated -X
    wheels = []
    for nm, y, s in (("FL", FA, -1), ("FR", FA, 1), ("RL", RA, -1), ("RR", RA, 1)):
        w = _taxi_wheel("Taxi.wheel_" + nm, s > 0)
        w.location = (s * TW, y, AZ)
        wheels.append(w)
    root = W.group("Taxi", [bodyobj] + wheels)
    root["length"] = 4.39
    root["width"] = 1.66
    root["height"] = 1.76
    root["wheel_radius"] = 0.332
    root["axle_front_y"] = FA
    root["axle_rear_y"] = RA
    root["body_pivot"] = (0.0, RA, AZ)
    root["note"] = "Taxi.body pivots at the rear axle: nose dip = rotate Taxi.body local X by about -2..-3 deg. Wheels spin on local X."
    return root


# =====================================================================================================  TRAIN
CL, CG = 20.0, 0.6                  # coach body length, gap between coaches
FLOOR = 1.22                        # floor above rail top
WALL = 1.83                         # half body width (3.66 m)


def _coach_profile():
    """Right half outer profile (x, z) from bottom centre to roof centre."""
    p = [(0.0, 1.05), (1.70, 1.05), (1.79, 1.09), (1.825, 1.18), (1.83, 1.30), (1.83, 1.45), (1.83, 1.90), (1.83, 2.0),
         (1.83, 2.95), (1.83, 3.05), (1.83, 3.15), (1.83, 3.28)]
    for i in range(1, 11):
        t = (PI / 2) * i / 10
        e = 2.7
        p.append((1.83 * abs(math.cos(t)) ** (2 / e), 3.28 + 0.66 * abs(math.sin(t)) ** (2 / e)))
    p[-1] = (0.0, 3.94)
    return p


def _profile_ring():
    r = _coach_profile()
    left = [(-x, z) for x, z in reversed(r[1:-1])]
    return r + left          # closed loop: bottom centre -> right -> roof -> left -> (back to bottom)


def _coach_class(c):
    z = c.z
    if z < 1.12:
        return 1                          # underframe dark
    if 1.45 < z < 1.90 or 3.05 < z < 3.15:
        return 2                          # maroon bands
    if z > 3.30:
        return 3                          # roof
    return 0                              # cream


def _coach_mats():
    return [M("emu_cream", "#ece2cb", 0.45, vary=0.05), M("emu_under", "#33363a", 0.6, vary=0.06),
            M("emu_maroon", "#7a2a2e", 0.4, vary=0.05), M("emu_roof", "#9b9fa4", 0.5, metal=0.3, vary=0.08),
            M("emu_interior", "#a9b9ac", 0.7, vary=0.05)]


def _shell(name, y0, y1, MS):
    ring = _profile_ring()
    b = bmesh.new()
    rr = []
    for y in (y0, y1):
        rr.append([b.verts.new((x, y, z)) for x, z in ring])
    n = len(ring)
    for i in range(n):
        b.faces.new((rr[0][i], rr[0][(i + 1) % n], rr[1][(i + 1) % n], rr[1][i]))
    b.normal_update()
    # make normals point outward (side face at +x must have +x normal)
    f = [f for f in b.faces if f.calc_center_median().x > 1.8][0]
    if f.normal.x < 0:
        bmesh.ops.reverse_faces(b, faces=b.faces); b.normal_update()
    for f in b.faces:
        f.material_index = _coach_class(f.calc_center_median())
    o = W._obj(name, b, None, smooth=False)
    for m in MS:
        o.data.materials.append(m)
    for _ in range(3):
        o.data.materials.append(MS[4])
    sd = o.modifiers.new("solid", "SOLIDIFY"); sd.thickness = 0.06; sd.offset = -1
    sd.material_offset = 4; sd.material_offset_rim = 0; sd.use_even_offset = True
    return o


def _end_wall(name, y, MS):
    ring = _profile_ring()
    o = W.from_pydata(name, [(x * 0.995, y, z) for x, z in ring], [list(range(len(ring)))], MS[0], smooth=False)
    return o


def _profile_halfwidth(z):
    p = _coach_profile()
    best = 0.0
    for (x1, z1), (x2, z2) in zip(p, p[1:]):
        if min(z1, z2) <= z <= max(z1, z2) and z2 != z1:
            best = max(best, x1 + (x2 - x1) * (z - z1) / (z2 - z1))
    return best


def _cab(yc, sgn, MS, K):
    """Rounded driving cab nose on the coach end at yc + sgn*CL/2. Returns parts."""
    parts = []
    ring = _profile_ring()
    yE = yc + sgn * CL / 2
    RAKE = 0.42

    def ry(z, d):
        return yE + sgn * (d - RAKE * max(0.0, (z - 2.15)) / 1.8)
    sts = [(0.0, 1.0, 1.0), (0.18, 0.995, 1.0), (0.42, 0.975, 1.0), (0.62, 0.94, 0.985), (0.74, 0.89, 0.97)]
    b = bmesh.new()
    rings = []
    for d, kx, kz in sts:
        rr = []
        for x, z in ring:
            zz = 1.05 + (z - 1.05) * kz
            rr.append(b.verts.new((x * kx, ry(zz, d) if d > 0 else yE, zz)))
        rings.append(rr)
    n = len(ring)
    for a, c in zip(rings, rings[1:]):
        for i in range(n):
            b.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i]))
    # front face: fan from a centre vertex
    zc = 2.4
    cv = b.verts.new((0, ry(zc, sts[-1][0]), zc))
    for i in range(n):
        b.faces.new((rings[-1][i], rings[-1][(i + 1) % n], cv))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    for f in b.faces:
        c = f.calc_center_median()
        f.material_index = _coach_class(c) if f.verts[-1] is not cv and cv not in f.verts else 0
    nose = W._obj("_nose", b, None, smooth=True)
    for m in MS[:4]:
        nose.data.materials.append(m)
    parts.append(nose)
    dF, kxF, kzF = sts[-1]

    def fy(z, off):
        return ry(z, dF) + sgn * off

    def panel(name, x0, x1, z0, z1, off, m):
        v = [(x0, fy(z0, off), z0), (x1, fy(z0, off), z0), (x1, fy(z1, off), z1), (x0, fy(z1, off), z1)]
        if sgn < 0:
            v = [v[1], v[0], v[3], v[2]]
        return W.from_pydata(name, v, [(0, 1, 2, 3)], m, smooth=False)
    hwF = lambda z: _profile_halfwidth(1.05 + (z - 1.05) / kzF) * kxF
    # maroon bands across the face + black windscreen surround + two big windscreens
    for z0, z1 in ((1.45 * kzF + 1.05 * (1 - kzF), 1.90 * kzF + 1.05 * (1 - kzF)), (3.05, 3.13)):
        w = min(hwF(z0), hwF(z1)) - 0.02
        parts.append(panel("_fband", -w, w, z0, z1, 0.004, MS[2]))
    parts.append(panel("_wsur", -1.50, 1.50, 2.12, 3.0, 0.006, K["black"]))
    for s in (-1, 1):
        x0, x1 = (0.09, 1.40) if s > 0 else (-1.40, -0.09)
        parts.append(panel("_wscr", x0, x1, 2.2, 2.93, 0.012, K["glass"]))
        # wipers
        zz = 2.24
        parts.append(rod("_wip", ((x0 + x1) / 2 - 0.1 * s, fy(zz, 0.03), zz), ((x0 + x1) / 2 + 0.35 * s, fy(2.7, 0.03), 2.7), 0.012, K["black"]))
    # headlamp pod on top centre + twin lamps
    zH = 3.42
    pod = W.box("_hpod", (0, fy(zH, 0.06), zH), (0.75, 0.14, 0.30), K["black"], bevel=0.05)
    parts.append(pod)
    for s in (-1, 1):
        L = lathe_axis("_hl", [(0.0, 0.0), (0.105, 0.0), (0.11, 0.03), (0.09, 0.05), (0.0, 0.06)], K["lamp"], "Y", sgn, 28)
        L.data.transform(Matrix.Translation((s * 0.17, fy(zH, 0.12), zH)))
        parts.append(L)
    # marker lamps low (white + red pairs) and a lower centre plate
    for s in (-1, 1):
        for k, mm in ((0, K["lamp"]), (1, K["red_lamp"])):
            xx = s * (1.05 + 0.22 * k)
            L = lathe_axis("_mk", [(0.0, 0.0), (0.07, 0.0), (0.075, 0.025), (0.0, 0.04)], mm, "Y", sgn, 20)
            L.data.transform(Matrix.Translation((xx, fy(1.68, 0.01), 1.68)))
            parts.append(L)
    # coupler (centre buffer coupler), pilot / cattle guard, hoses, steps, grab handles
    parts.append(W.box("_cplr", (0, yE + sgn * 0.55, 1.0), (0.32, 0.6, 0.26), K["dark"], bevel=0.04))
    parts.append(W.box("_cplh", (0, yE + sgn * 0.88, 1.0), (0.42, 0.12, 0.36), K["dark"], bevel=0.04))
    pv = [(-1.3, yE + sgn * 0.2, 1.02), (1.3, yE + sgn * 0.2, 1.02), (1.15, yE + sgn * 0.72, 0.18), (-1.15, yE + sgn * 0.72, 0.18)]
    if sgn < 0:
        pv = [pv[1], pv[0], pv[3], pv[2]]
    pil = W.from_pydata("_pilot", pv, [(0, 1, 2, 3)], K["dark"], smooth=False)
    sd = pil.modifiers.new("s", "SOLIDIFY"); sd.thickness = 0.06
    parts.append(pil)
    for i in range(5):
        xx = -0.9 + i * 0.45
        parts.append(rod("_prib", (xx, yE + sgn * 0.24, 0.98), (xx * 0.9, yE + sgn * 0.75, 0.2), 0.03, M("pilot_yellow", "#d6b23e", 0.5)))
    for s in (-1, 1):
        parts.append(rod("_hose", (s * 0.55, yE + sgn * 0.2, 1.02), (s * 0.6, yE + sgn * 0.55, 0.72), 0.035, K["black"]))
        parts.append(rod("_grab", (s * 1.62, fy(1.4, 0.05), 1.35), (s * 1.62, fy(2.0, 0.05), 2.0), 0.02, K["steel"]))
    # horns on the roof front
    for s in (-1, 1):
        h = lathe_axis("_horn", [(0.03, -0.18), (0.035, 0.0), (0.06, 0.1), (0.09, 0.14)], K["steel"], "Y", sgn, 16)
        h.data.transform(Matrix.Translation((s * 0.45, yE - sgn * 0.3, 3.98)))
        parts.append(h)
    return parts


def _wheelset(name, MS, K):
    w = 0.13
    prof = [(0.0, -0.065), (0.43, -0.065), (0.46, -0.06), (0.465, 0.0), (0.46, 0.04), (0.49, 0.055), (0.49, 0.065), (0.0, 0.065)]
    parts = []
    for s in (-1, 1):
        wh = W.lathe("_wh", prof + [(0.0, -0.065)], K["steel"], seg=32)
        hub = W.lathe("_hb", [(0.0, 0.08), (0.12, 0.08), (0.14, 0.0), (0.12, -0.08), (0.0, -0.08)], K["dark"], seg=20)
        wj = W.join([wh, hub], "_whj")
        # flange (z=+0.06 side) must face the track centre
        wj.data.transform(Matrix.Rotation(-PI / 2 if s > 0 else PI / 2, 4, "Y"))
        wj.data.transform(Matrix.Translation((s * 0.873, 0, 0)))
        parts.append(wj)
    parts.append(W.cyl("_axle", (0, 0, 0), 0.075, 2.1, K["dark"], rot=(0, PI / 2, 0), seg=14))
    for s in (-1, 1):
        parts.append(W.box("_abox", (s * 1.1, 0, 0), (0.24, 0.32, 0.30), K["dark"], bevel=0.03))
    return W.join(parts, name)


def _bogie(name, K):
    parts = []
    dk = K["dark"]
    for s in (-1, 1):
        parts.append(W.box("_sf", (s * 1.1, 0, 0.22), (0.2, 3.7, 0.30), dk, bevel=0.05))
        parts.append(W.box("_sfl", (s * 1.1, 0, 0.0), (0.12, 1.2, 0.22), dk, bevel=0.04))
        for ya in (-1.45, 1.45):
            for dy in (-0.16, 0.16):
                sp = W.lathe("_spr", [(0.11, z * 0.02) for z in range(12)], K["steel"], seg=12)
                place(sp, (s * 1.1, ya + dy, 0.13))
                parts.append(sp)
        parts.append(W.box("_brk", (s * 0.95, 0.0, 0.05), (0.18, 0.4, 0.22), K["black"], bevel=0.03))
    parts.append(W.box("_bol", (0, 0, 0.32), (2.4, 0.55, 0.26), dk, bevel=0.05))
    parts.append(W.box("_trans", (0, 0.0, 0.14), (2.2, 0.25, 0.2), dk, bevel=0.04))
    for ya in (-1.45, 1.45):
        parts.append(W.box("_mot", (0, ya * 0.55, 0.05), (1.2, 0.45, 0.5), K["black"], bevel=0.06))
    for s in (-1, 1):
        sp = W.lathe("_asp", [(0.13, z * 0.025) for z in range(10)], K["steel"], seg=12)
        place(sp, (s * 1.0, 0, 0.45)); parts.append(sp)
    return W.join(parts, name)


def _pantograph(name, K):
    parts = []
    ins = M("insulator", "#8a4b36", 0.35)
    base_z = 3.94
    parts.append(W.box("_pbase", (0, 0, base_z + 0.30), (1.3, 1.6, 0.08), K["dark"], bevel=0.02))
    for x in (-0.55, 0.55):
        for y in (-0.65, 0.65):
            ii = W.lathe("_ins", [(0.06, 0.0), (0.06, 0.02)] + [(0.06 + 0.04 * (k % 2), 0.02 + 0.03 * k) for k in range(1, 8)] + [(0.05, 0.26)], ins, seg=14)
            place(ii, (x, y, base_z)); parts.append(ii)
    z0 = base_z + 0.36
    knee = (0, -1.05, z0 + 0.75)
    head = (0, 0.15, z0 + 1.55)
    for x in (-0.25, 0.25):
        parts.append(rod("_la", (x, 0.45, z0), (x * 0.4, knee[1], knee[2]), 0.035, K["steel"]))
    parts.append(rod("_ua", knee, (0, head[1], head[2] - 0.05), 0.03, K["steel"]))
    parts.append(rod("_ua2", (0, knee[1] + 0.05, knee[2] - 0.05), (0, head[1] - 0.05, head[2] - 0.1), 0.015, K["steel"]))
    parts.append(rod("_spring", (0, 0.4, z0 + 0.05), (0, 0.85, z0 + 0.05), 0.06, K["black"]))
    # pan head: two contact strips + curled horns
    for dy in (-0.12, 0.12):
        parts.append(W.box("_strip", (0, head[1] + dy, head[2]), (1.25, 0.06, 0.05), K["dark"], bevel=0.01))
    for s in (-1, 1):
        for dy in (-0.12, 0.12):
            parts.append(rod("_horn", (s * 0.62, head[1] + dy, head[2]), (s * 0.95, head[1] + dy, head[2] - 0.22), 0.022, K["steel"]))
    parts.append(rod("_hx", (0, head[1] - 0.14, head[2] - 0.04), (0, head[1] + 0.14, head[2] - 0.04), 0.03, K["steel"]))
    o = W.join(parts, name)
    return o


def train(cars=3):
    K = mats()
    MS = _coach_mats()
    seat = M("emu_seat", "#5f7d97", 0.6)
    pole = K["steel"]
    PITCH = CL + CG
    objs = []
    bogie_i = 0
    for ci in range(cars):
        yc = -ci * PITCH
        parts = []
        sh = _shell("_shell", yc - CL / 2, yc + CL / 2, MS)
        # doorway + window cutters (3 open doorways and 12 barred windows per side)
        cut = []
        doors = [yc + 6.6, yc, yc - 6.6]
        wins = []
        for seg0, seg1 in ((-5.95, -0.65), (0.65, 5.95)):
            for k in range(4):
                wins.append(yc + seg0 + 0.475 + 0.08 + k * (5.3 - 0.16) / 4 + 0.03)
        for seg0 in (7.30, -9.70):
            for k in range(2):
                wins.append(yc + seg0 + 0.55 + k * 1.25)
        for s in (-1, 1):
            for yd in doors:
                cut.append(W.box("_dc", (s * 1.83, yd, (FLOOR + 3.02) / 2), (0.5, 1.30, 3.02 - FLOOR), bevel=0.07))
            for yw in wins:
                cut.append(W.box("_wc", (s * 1.83, yw, 2.47), (0.5, 0.95, 0.90), bevel=0.09))
        bake(sh)
        boolean_cut(sh, cut, mat_transfer=False)
        parts.append(sh)
        # window bars + sills
        for s in (-1, 1):
            for yw in wins:
                for k in range(5):
                    zz = 2.13 + k * 0.15
                    parts.append(rod("_bar", (s * 1.80, yw - 0.475, zz), (s * 1.80, yw + 0.475, zz), 0.013, K["steel"], seg=6))
                parts.append(W.box("_sill", (s * 1.85, yw, 2.0), (0.05, 1.02, 0.04), MS[2], bevel=0.01))
            for yd in doors:
                # doorway centre pole, threshold plate, rain hood over the opening
                parts.append(rod("_dpole", (s * 1.68, yd, FLOOR), (s * 1.68, yd, 3.0), 0.022, pole))
                parts.append(W.box("_thr", (s * 1.78, yd, FLOOR - 0.01), (0.14, 1.3, 0.03), K["steel"]))
                parts.append(W.box("_hood", (s * 1.86, yd, 3.06), (0.08, 1.45, 0.04), MS[3], bevel=0.01))
                parts.append(W.box("_step", (s * 1.75, yd, 0.95), (0.2, 1.1, 0.04), K["dark"]))
        # interior: floor, benches facing each other, grab rails, ceiling fans
        parts.append(W.box("_floor", (0, yc, FLOOR - 0.06), (3.6, CL - 0.1, 0.12), M("emu_floor", "#6d6a63", 0.8)))
        for s in (-1, 1):
            parts.append(rod("_grail", (s * 0.55, yc - CL / 2 + 0.3, 3.15), (s * 0.55, yc + CL / 2 - 0.3, 3.15), 0.018, pole))
        for seg0, seg1 in ((-5.85, -0.75), (0.75, 5.85), (7.4, 9.8), (-9.8, -7.4)):
            y = seg0 + 0.35
            while y + 0.3 < seg1:
                for s in (-1, 1):
                    parts.append(W.box("_seat", (s * 1.18, yc + y, FLOOR + 0.42), (1.15, 0.48, 0.08), seat, bevel=0.02))
                    parts.append(W.box("_back", (s * 1.18, yc + y - 0.25, FLOOR + 0.75), (1.15, 0.07, 0.65), seat, bevel=0.02))
                    parts.append(W.box("_sbase", (s * 1.18, yc + y, FLOOR + 0.2), (1.0, 0.4, 0.4), MS[4]))
                y += 1.35
        for yf in (-8.5, -3.3, 3.3, 8.5):
            parts.append(W.cyl("_fan", (0, yc + yf, 3.62), 0.5, 0.04, K["dark"], seg=20))
        # ends: end walls with gangway (inner) or cabs (outer)
        for sgn in (1, -1):
            outer = (ci == 0 and sgn > 0) or (ci == cars - 1 and sgn < 0)
            if outer:
                parts += _cab(yc, sgn, MS, K)
            else:
                parts.append(_end_wall("_end", yc + sgn * (CL / 2 - 0.005), MS))
                if sgn < 0:     # gangway bellows to the next coach
                    parts.append(W.box("_gang", (0, yc - CL / 2 - CG / 2, FLOOR + 1.1), (1.3, CG + 0.1, 2.25), M("bellows", "#2c2e31", 0.8), bevel=0.06))
                parts.append(W.box("_cpl", (0, yc + sgn * (CL / 2 + 0.15), 1.0), (0.3, 0.3, 0.25), K["dark"], bevel=0.03))
        # roof: ventilators, conduit, rain gutters
        for k in range(8):
            yv = yc - 8.4 + k * 2.4
            v = W.sphere("_vent", (0, yv, 3.92), (0.32, 0.45, 0.16), MS[3], seg=16, rings=8)
            parts.append(v)
        for s in (-1, 1):
            parts.append(rod("_gut", (s * 1.80, yc - CL / 2 + 0.3, 3.33), (s * 1.80, yc + CL / 2 - 0.3, 3.33), 0.025, MS[3], seg=8))
        if ci == 0:
            parts.append(rod("_cond", (0.5, yc - 9.5, 3.97), (0.5, yc + 6.0, 3.97), 0.04, K["dark"], seg=8))
        # underframe equipment boxes between bogies
        for k, (yy, ww, hh) in enumerate(((-3.6, 1.4, 0.45), (-1.6, 1.0, 0.55), (0.2, 1.8, 0.5), (2.4, 1.2, 0.4), (4.0, 0.9, 0.5))):
            parts.append(W.box("_eq", (0.35 if k % 2 else -0.35, yc + yy, 1.05 - hh / 2), (2.2, ww, hh), K["dark"], bevel=0.04))
        coach = W.join(parts, "Train.coach_%d" % ci)
        objs.append(coach)
        # bogies + wheelsets
        for by in (yc + 7.0, yc - 7.0):
            bg = _bogie("Train.bogie_%d" % bogie_i, K)
            set_origin(bg, (0, 0, 0)); bg.location = (0, by, 0.46)
            objs.append(bg)
            for a, ya in enumerate((1.45, -1.45)):
                ws = _wheelset("Train.wheelset_%d_%d" % (bogie_i, a), MS, K)
                ws.parent = bg
                ws.location = (0, ya, 0)
                objs.append(ws)
            bogie_i += 1
    pan = _pantograph("Train.pantograph", K)
    set_origin(pan, (0, 0, 4.3)); pan.location = (0, -3.0, 4.3)
    objs.append(pan)
    root = W.group("Train", objs)
    nose = CL / 2 + 0.94
    tail = -(cars - 1) * PITCH - CL / 2 - 0.94
    root["cars"] = cars
    root["length"] = round(nose - tail, 2)
    root["nose_y"] = round(nose, 2)
    root["tail_y"] = round(tail, 2)
    root["coach_pitch"] = PITCH
    root["floor_z"] = FLOOR
    root["width"] = 3.66
    root["height_roof"] = 3.94
    root["wheel_radius"] = 0.465
    root["note"] = ("z=0 is RAIL TOP (place root at track root['rail_top_z']). Origin = centre of the cab coach; "
                    "coaches run along -Y. Wheelsets spin on local X (parented to their bogie).")
    return root


# =====================================================================================================  TRACK
GAUGE = 1.676
RAIL_X = GAUGE / 2 + 0.036
SLEEPER_TOP = 0.46
RAIL_H = 0.172
RAIL_TOP = SLEEPER_TOP + 0.015 + RAIL_H        # pad + rail


def ballast_mat():
    name = "veh_ballast"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.95
    tc = N.new("ShaderNodeTexCoord")
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 14.0
    L.new(tc.outputs["Object"], vo.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = W.srgb("#6f6a63"); ramp.color_ramp.elements[1].color = W.srgb("#a59c8e")
    e = ramp.color_ramp.elements.new(0.5); e.color = W.srgb("#8a7f72")
    L.new(vo.outputs["Color"], ramp.inputs["Fac"]) if "Color" in vo.outputs else None
    sep = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], sep.inputs[0]); L.new(sep.outputs[0], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.7
    L.new(vo.outputs["Distance"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def _rail(name, y0, y1, x, K):
    # flat-bottom rail profile (x, z) relative to the rail foot centre
    hp = [(-0.075, 0.0), (0.075, 0.0), (0.075, 0.012), (0.012, 0.03), (0.009, 0.125), (0.036, 0.135), (0.036, 0.172),
          (-0.036, 0.172), (-0.036, 0.135), (-0.009, 0.125), (-0.012, 0.03), (-0.075, 0.012)]
    b = bmesh.new()
    rr = [[b.verts.new((x + px, y, SLEEPER_TOP + 0.015 + pz)) for px, pz in hp] for y in (y0, y1)]
    n = len(hp)
    for i in range(n):
        b.faces.new((rr[0][i], rr[0][(i + 1) % n], rr[1][(i + 1) % n], rr[1][i]))
    b.faces.new(list(reversed(rr[0]))); b.faces.new(rr[1])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    for f in b.faces:
        c = f.calc_center_median()
        f.material_index = 1 if (c.z > RAIL_TOP - 0.005 and f.normal.z > 0.9) else 0
    o = W._obj(name, b, None, smooth=False)
    o.data.materials.append(M("rail_rust", "#6e4c38", 0.7, metal=0.4, vary=0.12, vary_scale=0.6))
    o.data.materials.append(M("rail_shine", "#c4c7cb", 0.2, metal=1.0, vary=0.0))
    return o


def track(length=120.0):
    K = mats()
    L2 = length / 2
    parts = []
    # ballast bed: trapezoid, top 3.6 m wide just under the sleeper tops, shoulders sloping to the ground
    prof = [(-2.9, 0.0), (2.9, 0.0), (1.85, 0.40), (-1.85, 0.40)]
    b = bmesh.new()
    rr = [[b.verts.new((x, y, z)) for x, z in prof] for y in (-L2, L2)]
    for i in range(4):
        b.faces.new((rr[0][i], rr[0][(i + 1) % 4], rr[1][(i + 1) % 4], rr[1][i]))
    b.faces.new(list(reversed(rr[0]))); b.faces.new(rr[1])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    bal = W._obj("_ballast", b, ballast_mat(), smooth=False)
    parts.append(bal)
    conc = M("sleeper", "#b9b3a6", 0.85, vary=0.1, vary_scale=6)
    clip = M("rail_clip", "#3b3f45", 0.5, metal=0.5)
    pad = M("rail_pad", "#2a2a2a", 0.8)
    n = int(length / 0.62)
    for i in range(n):
        y = -L2 + 0.31 + i * 0.62
        s = W.box("_sl", (0, y, SLEEPER_TOP - 0.105), (2.75, 0.26, 0.21), conc, bevel=0.025)
        s.modifiers[0].segments = 1
        parts.append(s)
        for sx in (-1, 1):
            parts.append(W.box("_pad", (sx * RAIL_X, y, SLEEPER_TOP + 0.0075), (0.17, 0.2, 0.015), pad))
            for d in (-1, 1):
                parts.append(W.box("_clip", (sx * RAIL_X + d * 0.1, y, SLEEPER_TOP + 0.03), (0.05, 0.12, 0.04), clip))
    # a few loose stones on the shoulders so the bed is not a smooth wedge
    rnd = random.Random(7)
    stone = M("stone", "#8d8478", 0.95, vary=0.1, vary_scale=10)
    for i in range(int(length * 3)):
        x = rnd.choice((-1, 1)) * rnd.uniform(1.75, 2.8)
        z = 0.40 - (abs(x) - 1.85) * (0.40 / 1.05)
        if z < 0:
            z = 0.02
        r = rnd.uniform(0.04, 0.09)
        parts.append(W.sphere("_st", (x, rnd.uniform(-L2, L2), max(0.0, z) + r * 0.3), (r, r * 1.2, r * 0.7), stone, seg=6, rings=4))
    for sx in (-1, 1):
        parts.append(_rail("_rail", -L2, L2, sx * RAIL_X, K))
    tr = W.join(parts, "Track.bed")
    root = W.group("Track", [tr])
    root["length"] = length
    root["gauge"] = GAUGE
    root["rail_top_z"] = round(RAIL_TOP, 3)
    root["rail_x"] = round(RAIL_X, 3)
    root["end_y"] = L2
    root["note"] = "Rails along Y from -length/2 to +length/2. Place the train root at z = rail_top_z."
    return root


def diag_stripes_mat(name, a, b_, width=0.25):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    bs = N["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.45
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L.new(sep.outputs[0], ad.inputs[0]); L.new(sep.outputs[2], ad.inputs[1])
    d = N.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = width * 2; L.new(ad.outputs[0], d.inputs[0])
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(d.outputs[0], fr.inputs[0])
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.5; L.new(fr.outputs[0], lt.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = W.srgb(a); mx.inputs[7].default_value = W.srgb(b_)
    L.new(lt.outputs[0], mx.inputs["Factor"]); L.new(mx.outputs[2], bs.inputs["Base Color"])
    return m


def buffer_stop():
    """Rail-built buffer stop. FRONT (+Y) = the buffer face. Its origin is on the ground under the buffer beam,
    on the track centre line; to stop a +Y-running train at the track's +Y end, rotate it 180 deg about Z."""
    K = mats()
    parts = []
    RT = RAIL_TOP
    BZ = RT + 1.105                        # IR buffer height above rail
    red = M("bs_red", "#b3302c", 0.45)
    white = M("bs_white", "#ecebe6", 0.45)
    beam_m = diag_stripes_mat("veh_bs_beam", "#b3302c", "#ecebe6", 0.22)
    rail_m = M("bs_frame", "#3d3f44", 0.5, metal=0.4)
    # buffer beam
    parts.append(W.box("_beam", (0, 0, BZ), (3.05, 0.42, 0.55), beam_m, bevel=0.04))
    # 2 side buffers + centre coupler pad
    for s in (-1, 1):
        x = s * 0.978
        parts.append(W.cyl("_bh", (x, 0.38, BZ), 0.14, 0.36, K["black"], rot=(PI / 2, 0, 0), seg=20, bevel=0.01))
        parts.append(W.cyl("_bp", (x, 0.62, BZ), 0.09, 0.18, K["steel"], rot=(PI / 2, 0, 0), seg=16))
        hd = lathe_axis("_bhead", [(0.0, 0.0), (0.24, 0.0), (0.25, 0.03), (0.24, 0.06), (0.0, 0.075)], white, "Y", 1, 28)
        hd.data.transform(Matrix.Translation((x, 0.71, BZ)))
        parts.append(hd)
    parts.append(W.box("_cpad", (0, 0.48, BZ - 0.1), (0.5, 0.6, 0.42), K["dark"], bevel=0.03))
    parts.append(W.box("_cpadf", (0, 0.785, BZ - 0.1), (0.56, 0.04, 0.48), K["black"], bevel=0.01))
    # front posts + raking struts down to the running rails, made of rail section (boxes)
    for s in (-1, 1):
        x = s * RAIL_X
        parts.append(W.box("_post", (x, 0.0, (RT + BZ + 0.25) / 2), (0.15, 0.18, BZ + 0.25 - RT), rail_m, bevel=0.02))
        parts.append(rod("_strut", (x, -0.15, BZ + 0.1), (x, -2.6, RT + 0.02), 0.085, rail_m, seg=8))
        parts.append(rod("_strut2", (x, -0.15, BZ - 0.3), (x, -1.5, RT + 0.02), 0.07, rail_m, seg=8))
        parts.append(W.box("_shoe", (x, -1.3, RT + 0.03), (0.17, 3.0, 0.06), rail_m))
    parts.append(rod("_brace", (-RAIL_X, -1.2, RT + 0.55), (RAIL_X, -1.2, RT + 0.55), 0.05, rail_m, seg=8))
    parts.append(rod("_brace2", (-RAIL_X, -1.2, RT + 0.55), (RAIL_X, -0.2, BZ - 0.2), 0.04, rail_m, seg=8))
    # stop disc lamp on a post (red disc with white rim, no text)
    parts.append(rod("_lpost", (0, -0.15, BZ + 0.27), (0, -0.15, BZ + 1.05), 0.04, rail_m, seg=10))
    disc = lathe_axis("_disc", [(0.0, 0.0), (0.27, 0.0), (0.27, 0.03), (0.0, 0.03)], white, "Y", 1, 32)
    disc.data.transform(Matrix.Translation((0, -0.12, BZ + 1.12)))
    disc2 = lathe_axis("_disc2", [(0.0, 0.0), (0.21, 0.0), (0.21, 0.035), (0.0, 0.035)], red, "Y", 1, 32)
    disc2.data.transform(Matrix.Translation((0, -0.115, BZ + 1.12)))
    lamp = lathe_axis("_lmp", [(0.0, 0.0), (0.07, 0.0), (0.07, 0.04), (0.0, 0.06)], K["red_lamp"], "Y", 1, 20)
    lamp.data.transform(Matrix.Translation((0, -0.09, BZ + 1.12)))
    parts += [disc, disc2, lamp]
    # short track stub with sleepers + earth/sand drag behind it so it stands on something
    soil = M("bs_soil", "#9c8566", 0.95, vary=0.1, vary_scale=2)
    parts.append(W.sphere("_mound", (0, -2.3, 0.0), (1.9, 1.9, 0.75), soil, seg=24, rings=12))
    bs = W.join(parts, "BufferStop.body")
    root = W.group("BufferStop", [bs])
    root["buffer_face_y"] = 0.785
    root["buffer_z"] = round(BZ, 3)
    root["depth_behind"] = 3.5
    root["note"] = ("Front (+Y) is the buffer face. At the track's +Y end: rotate 180 deg about Z and put the origin at "
                    "y = end_y - 0.8 so the buffer heads meet a train nose stopped at end_y - 1.6.")
    return root


# =====================================================================================================  HOVERCRAFT
HL, HW = 10.0, 4.5          # hull half length / half width
DECK = 2.0


def rrect(hw, hl, rf, rr_, n=180):
    """Rounded-rectangle plan: list of (point, outward normal, arclength) CCW."""
    segs = []
    # corners: (cx, cy, r, a0)
    corners = [(hw - rf, hl - rf, rf, 0.0), (-hw + rf, hl - rf, rf, PI / 2), (-hw + rr_, -hl + rr_, rr_, PI), (hw - rr_, -hl + rr_, rr_, 1.5 * PI)]
    pts = []
    for (cx, cy, r, a0) in corners:
        for k in range(13):
            a = a0 + (PI / 2) * k / 12
            pts.append((Vector((cx + r * math.cos(a), cy + r * math.sin(a))), Vector((math.cos(a), math.sin(a)))))
    # densify straight runs
    out = []
    for i in range(len(pts)):
        p, nrm = pts[i]; q, nq = pts[(i + 1) % len(pts)]
        d = (q - p).length
        k = max(1, int(d / 0.35))
        for j in range(k):
            t = j / k
            nn = (nrm * (1 - t) + nq * t).normalized()
            out.append((p * (1 - t) + q * t, nn))
    s = 0.0
    res = []
    for i, (p, nn) in enumerate(out):
        if i:
            s += (p - out[i - 1][0]).length
        res.append((p, nn, s))
    return res


def sweep(name, plan, prof, m, closed_prof=False, mod=None):
    b = bmesh.new()
    rings = []
    for p, nn, s in plan:
        ring = []
        for (o, z) in prof:
            oo = o + (mod(s, z) if mod else 0.0)
            ring.append(b.verts.new((p.x + nn.x * oo, p.y + nn.y * oo, z)))
        rings.append(ring)
    n = len(prof)
    for a, c in zip(rings, rings[1:] + rings[:1]):
        for i in range(n - (0 if closed_prof else 1)):
            b.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return W._obj(name, b, m, smooth=True)


def hover_body_mat():
    """White hull paint with the diagonal orange + blue racing stripe (no insignia). Object coords of Hover.hull."""
    name = "veh_hover_paint"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.35
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = -0.75
    L.new(sep.outputs[2], mul.inputs[0])
    s = N.new("ShaderNodeMath"); s.operation = "ADD"; L.new(sep.outputs[1], s.inputs[0]); L.new(mul.outputs[0], s.inputs[1])

    def band(lo, hi):
        a = N.new("ShaderNodeMath"); a.operation = "GREATER_THAN"; a.inputs[1].default_value = lo; L.new(s.outputs[0], a.inputs[0])
        c = N.new("ShaderNodeMath"); c.operation = "LESS_THAN"; c.inputs[1].default_value = hi; L.new(s.outputs[0], c.inputs[0])
        d = N.new("ShaderNodeMath"); d.operation = "MULTIPLY"; L.new(a.outputs[0], d.inputs[0]); L.new(c.outputs[0], d.inputs[1])
        return d
    o_b = band(1.3, 2.9)
    b_b = band(0.55, 1.05)
    sn = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sn.inputs[0])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(sn.outputs[0], ab.inputs[0])
    side = N.new("ShaderNodeMath"); side.operation = "GREATER_THAN"; side.inputs[1].default_value = 0.45; L.new(ab.outputs[0], side.inputs[0])
    masked = []
    for bb in (o_b, b_b):
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        L.new(bb.outputs[0], mm.inputs[0]); L.new(side.outputs[0], mm.inputs[1])
        masked.append(mm)
    o_b, b_b = masked
    mx1 = N.new("ShaderNodeMix"); mx1.data_type = "RGBA"
    mx1.inputs[6].default_value = W.srgb("#eeeeea"); mx1.inputs[7].default_value = W.srgb("#e0702e")
    L.new(o_b.outputs[0], mx1.inputs["Factor"])
    mx2 = N.new("ShaderNodeMix"); mx2.data_type = "RGBA"
    L.new(mx1.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = W.srgb("#24508f")
    L.new(b_b.outputs[0], mx2.inputs["Factor"])
    L.new(mx2.outputs[2], b.inputs["Base Color"])
    return m


def _prop_blades(name, K, R=1.55, nb=5):
    parts = []
    bl = M("prop_blade", "#2d2f33", 0.4, metal=0.2)
    for i in range(nb):
        a = 2 * PI * i / nb
        # blade: tapered, twisted plate from the hub out to R (along local +Z then rotated about Y axis)
        verts, faces = [], []
        st = 8
        for k in range(st + 1):
            r = 0.22 + (R - 0.22) * k / st
            ch = 0.62 - 0.22 * k / st + 0.1 * math.sin(PI * k / st)
            tw = math.radians(30 - 16 * k / st)
            for e in (-1, 1):
                for th in (-1, 1):
                    x = e * ch / 2 * math.cos(tw) - th * 0.025 * math.sin(tw)
                    y = e * ch / 2 * math.sin(tw) + th * 0.025 * math.cos(tw)
                    verts.append((x, y, r))
        for k in range(st):
            o0, o1 = 4 * k, 4 * (k + 1)
            # quad faces around the 4 corners (order: (-1,-1),(-1,1),(1,-1),(1,1))
            ring = [0, 2, 3, 1]
            for j in range(4):
                a0, a1 = ring[j], ring[(j + 1) % 4]
                faces.append((o0 + a0, o0 + a1, o1 + a1, o1 + a0))
        faces.append(tuple(4 * st + j for j in (0, 1, 3, 2)))
        o = W.from_pydata("_blade", verts, faces, bl, smooth=True)
        # blade local frame: span along +Z, chord in XY -> rotate so the span is radial in the XZ plane, axis Y
        o.data.transform(Matrix.Rotation(PI / 2, 4, "X"))          # span +Z -> -Y? keep span radial: rotate about X then fix
        o.data.transform(Matrix.Rotation(-PI / 2, 4, "X"))
        o.data.transform(Matrix.Rotation(a, 4, "Y"))
        parts.append(o)
    hub = lathe_axis("_hub", [(0.0, -0.35), (0.26, -0.3), (0.3, 0.0), (0.26, 0.2), (0.12, 0.42), (0.0, 0.48)], K["dark"], "Y", -1, 24)
    parts.append(hub)
    return W.join(parts, name)


def hovercraft():
    K = mats()
    paint = hover_body_mat()
    deck_m = M("hover_deck", "#8c9196", 0.8, vary=0.06)
    rubber = M("hover_skirt", "#202124", 0.6, vary=0.06, vary_scale=1.5)
    white = M("hover_white", "#eeeeea", 0.35)
    orange = M("hover_orange", "#e0702e", 0.4)
    parts = []
    plan = rrect(HW, HL, 2.6, 1.4)
    # ---------------- hull: plan extruded from z 1.15 to DECK, deck grey on top
    b = bmesh.new()
    bot = [b.verts.new((p.x, p.y, 1.15)) for p, _, _ in plan]
    top = [b.verts.new((p.x, p.y, DECK)) for p, _, _ in plan]
    n = len(plan)
    for i in range(n):
        b.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
    b.faces.new(top); b.faces.new(list(reversed(bot)))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    for f in b.faces:
        f.material_index = 1 if f.normal.z > 0.7 else 0
    hull = W._obj("_hull", b, None, smooth=False)
    hull.data.materials.append(paint); hull.data.materials.append(deck_m)
    W.round_edges(hull, 0.12, 3)
    parts.append(hull)
    # rubbing strake along the deck edge
    parts.append(sweep("_strake", plan, [(math.cos(a) * 0.09 + 0.02, DECK - 0.05 + math.sin(a) * 0.09) for a in [2 * PI * k / 8 for k in range(9)]], K["black"]))
    # ---------------- cabin: loft with wrap-around windows, then raised wheelhouse
    ck = [(-3.6, 3.45, DECK - 0.05, 4.22, 8, 8, 0.08),
          (-3.35, 3.55, DECK - 0.05, 4.30, 8, 8, 0.08),
          (0.0, 3.6, DECK - 0.05, 4.30, 8, 8, 0.08),
          (4.8, 3.6, DECK - 0.05, 4.30, 8, 8, 0.08),
          (6.1, 3.5, DECK - 0.05, 4.22, 7, 8, 0.10),
          (6.85, 3.3, DECK - 0.05, 3.85, 6, 8, 0.12),
          (7.3, 3.0, DECK - 0.05, 3.05, 5, 8, 0.14)]
    cab = loft("_cabin", ck, [paint], None, n=80, sub=6)
    seal = M("rubber_seal", "#151617", 0.6, vary=0.0)
    cuts = []
    for sx in (-1, 1):
        for k in range(7):
            y0 = -2.75 + k * 1.22
            pts = rounded_poly([(y0, 2.95), (y0 + 1.02, 2.95), (y0 + 1.02, 3.78), (y0, 3.78)], 0.12)
            cuts.append(window_cutter("_cw", cab, [(sx * 6.0, y, z) for y, z in pts], (-sx, 0, 0), K["glass"], seal))
    for k in range(4):
        x0 = -2.5 + k * 1.27
        pts = rounded_poly([(x0, 2.92), (x0 + 1.12, 2.92), (x0 + 1.12, 3.62), (x0, 3.62)], 0.1)
        cuts.append(window_cutter("_cf", cab, [(x, 12.0, z) for x, z in pts], (0, -1, 0), K["glass"], seal))
    for sx in (-1, 1):
        pts = rounded_poly([(sx * 0.6, 2.95), (sx * 1.9, 2.95), (sx * 1.9, 3.75), (sx * 0.6, 3.75)], 0.1)
        if sx < 0:
            pts = list(reversed(pts))
        cuts.append(window_cutter("_cr", cab, [(x, -12.0, z) for x, z in pts], (0, 1, 0), K["glass"], seal))
    boolean_cut(cab, [c for c in cuts if c])
    parts.append(cab)
    wk = [(1.6, 2.2, 4.15, 5.25, 8, 8, 0.12), (1.85, 2.3, 4.15, 5.40, 8, 8, 0.12), (4.4, 2.3, 4.15, 5.40, 8, 8, 0.12),
          (5.3, 2.2, 4.15, 5.10, 6, 8, 0.16), (5.8, 1.95, 4.15, 4.45, 5, 8, 0.2)]
    wh = loft("_wheelhouse", wk, [white], None, n=64, sub=6)
    cuts = []
    for sx in (-1, 1):
        for y0, y1 in ((2.05, 3.15), (3.3, 4.6)):
            pts = rounded_poly([(y0, 4.55), (y1, 4.55), (y1, 5.12), (y0, 5.12)], 0.1)
            cuts.append(window_cutter("_ww", wh, [(sx * 5.0, y, z) for y, z in pts], (-sx, 0, 0), K["glass"], seal))
    for k in range(3):
        x0 = -1.55 + k * 1.05
        pts = rounded_poly([(x0, 4.45), (x0 + 0.95, 4.45), (x0 + 0.95, 4.95), (x0, 4.95)], 0.08)
        cuts.append(window_cutter("_wf", wh, [(x, 12.0, z) for x, z in pts], (0, -1, 0), K["glass"], seal))
    boolean_cut(wh, [c for c in cuts if c])
    parts.append(wh)
    # roof rails, mast, searchlight, horn
    for s in (-1, 1):
        for k in range(8):
            y = -3.2 + k * 1.05
            parts.append(rod("_stan", (s * 3.1, y, 4.3), (s * 3.1, y, 4.75), 0.025, K["steel"], seg=8))
        parts.append(rod("_rail", (s * 3.1, -3.2, 4.75), (s * 3.1, 4.15, 4.75), 0.03, K["steel"], seg=8))
    parts.append(rod("_mast", (0, 3.0, 5.4), (0, 3.0, 7.0), 0.07, white, seg=12))
    parts.append(rod("_yard", (-0.9, 3.0, 6.6), (0.9, 3.0, 6.6), 0.04, white, seg=8))
    for s, mm in ((-1, K["red_lamp"]), (1, M("green_lamp", "#2f9a4a", 0.2, emit=("#2f9a4a", 0.4)))):
        parts.append(W.sphere("_nav", (s * 0.95, 3.0, 6.68), (0.07, 0.07, 0.09), mm, seg=12, rings=6))
    parts.append(W.sphere("_mtop", (0, 3.0, 7.08), (0.09, 0.09, 0.12), K["lamp"], seg=12, rings=6))
    sl = lathe_axis("_srch", [(0.0, -0.2), (0.2, -0.18), (0.24, 0.1), (0.2, 0.16), (0.0, 0.16)], K["dark"], "Y", 1, 20)
    sl.data.transform(Matrix.Translation((1.0, 5.0, 5.62))); parts.append(sl)
    sll = lathe_axis("_srchl", [(0.0, 0.0), (0.2, 0.0), (0.0, 0.02)], K["lamp"], "Y", 1, 20)
    sll.data.transform(Matrix.Translation((1.0, 5.17, 5.62))); parts.append(sll)
    parts.append(rod("_srp", (1.0, 5.0, 5.4), (1.0, 5.0, 5.45), 0.05, K["dark"]))
    # life rings on the cabin sides
    for s in (-1, 1):
        for y in (-1.6, 4.4):
            lr = torus("_lr", 0.32, 0.075, orange, seg=24, rseg=8)
            lr.data.transform(Matrix.Rotation(PI / 2, 4, "Y"))
            lr.data.transform(Matrix.Translation((s * 3.62, y, 3.15)))
            parts.append(lr)
            for a in range(4):
                band = W.box("_lrb", (s * 3.63, y + 0.32 * math.cos(a * PI / 2 + PI / 4), 3.15 + 0.32 * math.sin(a * PI / 2 + PI / 4)),
                             (0.17, 0.09, 0.09), white)
                parts.append(band)
    # cabin side door (rear) frame
    for s in (-1, 1):
        parts.append(W.box("_door", (s * 3.56, -2.4, 3.0), (0.06, 0.9, 1.75), M("hover_door", "#d9dad6", 0.4), bevel=0.04))
    # foredeck + side deck railings
    for p, nn, s_ in plan[::3]:
        if p.y > -7.0 and (abs(p.x) > 3.85 or p.y > 7.6) and not (abs(p.x) < 1.75 and p.y > 8):
            q = Vector((p.x, p.y, 0)) - Vector((nn.x, nn.y, 0)) * 0.22
            parts.append(rod("_dstan", (q.x, q.y, DECK), (q.x, q.y, DECK + 0.95), 0.025, K["steel"], seg=6))
    rail_pts = [Vector((p.x, p.y, 0)) - Vector((nn.x, nn.y, 0)) * 0.22 for p, nn, s_ in plan if p.y > -7.0 and (abs(p.x) > 3.85 or p.y > 7.6)]
    # connect the rail points in plan order, skipping the bow gap where the ramp goes down
    seq = [(p, nn) for p, nn, s_ in plan]
    prev = None
    for p, nn in seq:
        ok = p.y > -7.0 and (abs(p.x) > 3.85 or p.y > 7.6) and not (abs(p.x) < 1.75 and p.y > 8)
        q = Vector((p.x, p.y, 0)) - Vector((nn.x, nn.y, 0)) * 0.22
        if ok and prev is not None and (q - prev).length < 1.0:
            for h in (0.5, 0.95):
                parts.append(rod("_drail", (prev.x, prev.y, DECK + h), (q.x, q.y, DECK + h), 0.022, K["steel"], seg=6))
        prev = q if ok else None
    # lift-fan intakes on the aft deck, engine housings feeding the props
    for s in (-1, 1):
        parts.append(W.cyl("_intk", (s * 1.6, -5.2, DECK + 0.25), 0.85, 0.5, white, seg=32, bevel=0.06))
        parts.append(W.cyl("_intg", (s * 1.6, -5.2, DECK + 0.51), 0.72, 0.03, K["well"], seg=32))
        for k in range(5):
            parts.append(W.box("_grl", (s * 1.6, -5.2 - 0.56 + k * 0.28, DECK + 0.53), (1.3 - abs(k - 2) * 0.25, 0.03, 0.03), K["steel"]))
    parts.append(W.box("_eng", (0, -6.4, DECK + 0.55), (2.0, 2.6, 1.1), white, bevel=0.2))
    # duct pylons
    DZ, DY, DX = DECK + 2.15, -8.05, 2.45
    for s in (-1, 1):
        parts.append(W.box("_pyl", (s * DX, DY, DECK + 0.2), (1.6, 1.1, 0.5), white, bevel=0.1))
        parts.append(rod("_shaft", (s * DX * 0.4, -6.6, DECK + 0.9), (s * DX, DY + 0.3, DZ), 0.08, K["dark"]))
    # mooring bollards, bow fender
    for s in (-1, 1):
        for y in (8.2, -8.8):
            parts.append(W.cyl("_bol", (s * 3.9, y, DECK + 0.12), 0.1, 0.25, K["dark"], seg=12, bevel=0.02))
    hullobj = W.join(parts, "Hover.hull")

    # ---------------- skirt (separate): bag + fingers sweeping around the hull edge
    prof = [(-0.25, 1.45), (0.2, 1.55), (0.62, 1.42), (0.92, 1.12), (1.02, 0.78), (0.92, 0.45), (0.68, 0.18), (0.42, 0.02), (0.15, 0.0), (-0.35, 0.05)]

    def fingers(s, z):
        if z > 0.55:
            return 0.0
        k = (0.55 - z) / 0.55
        return -0.16 * k * abs(math.sin(PI * s / 0.55))
    skirt = sweep("_skirt_bag", plan, prof, rubber, mod=fingers)
    # bag / finger seam: a slightly lighter rubber bead round the skirt, plus finger seams every 0.55 m
    seam_m = M("hover_seam", "#3b3d42", 0.5, vary=0.0)
    seam = sweep("_seam", plan, [(0.955 + 0.035 * math.cos(a), 0.56 + 0.035 * math.sin(a)) for a in [2 * PI * k / 6 for k in range(7)]], seam_m)
    sk_parts = [skirt, seam]
    acc = 0.0
    for i, (p, nn, s_) in enumerate(plan):
        if s_ - acc >= 0.55:
            acc = s_
            pts = []
            for z in (0.52, 0.36, 0.2, 0.06):
                # follow the finger profile (same interpolation as prof below 0.55 m, minus the scallop)
                o = 0.92 + (0.42 - 0.92) * (0.45 - z) / 0.43 if z <= 0.45 else 0.95
                pts.append(p.to_3d() + nn.to_3d() * (o + 0.01) + Vector((0, 0, z)))
            for a_, b_ in zip(pts, pts[1:]):
                sk_parts.append(rod("_fs", a_, b_, 0.018, seam_m, seg=5))
    skirt = W.join(sk_parts, "Hover.skirt")
    # bag seam band (slightly lighter) is skipped; give it a skirt-to-hull lip in dark grey
    # ---------------- ducts, props, rudders
    duct_prof = [(1.66, -0.7), (1.88, -0.72), (2.0, -0.5), (2.02, 0.3), (1.95, 0.62), (1.82, 0.7), (1.66, 0.6), (1.62, 0.0), (1.66, -0.7)]
    objs = [hullobj, skirt]
    for nm, s in (("L", -1), ("R", 1)):
        d = lathe_axis("_duct", duct_prof, white, "Y", 1, 48)
        # orange lip band on the duct
        band = lathe_axis("_dband", [(2.025, -0.12), (2.035, 0.0), (2.025, 0.12)], orange, "Y", 1, 48)
        grill = []
        for k in range(-3, 4):
            grill.append(rod("_gv", (k * 0.45, 0.66, -math.sqrt(max(0, 1.66 ** 2 - (k * 0.45) ** 2))), (k * 0.45, 0.66, math.sqrt(max(0, 1.66 ** 2 - (k * 0.45) ** 2))), 0.02, K["steel"], seg=6))
            grill.append(rod("_gh", (-math.sqrt(max(0, 1.66 ** 2 - (k * 0.45) ** 2)), 0.66, k * 0.45), (math.sqrt(max(0, 1.66 ** 2 - (k * 0.45) ** 2)), 0.66, k * 0.45), 0.02, K["steel"], seg=6))
        # stator struts holding the shaft bearing
        for a in range(3):
            ang = PI / 2 + a * 2 * PI / 3
            grill.append(rod("_stat", (0, 0.35, 0), (1.66 * math.cos(ang), 0.35, 1.66 * math.sin(ang)), 0.05, white, seg=8))
        nac = lathe_axis("_nac", [(0.0, 0.35), (0.28, 0.4), (0.3, 0.7), (0.2, 1.0), (0.0, 1.05)], white, "Y", 1, 20)
        duct = W.join([d, band, nac] + grill, "Hover.fan_" + nm)
        set_origin(duct, (0, 0, 0)); duct.location = (s * DX, DY, DZ)
        objs.append(duct)
        pr = _prop_blades("Hover.prop_" + nm, K)
        pr.location = (s * DX, DY, DZ)
        objs.append(pr)
        vanes = []
        vg = M("hover_rudder", "#c9ccd0", 0.4)
        for dx in (-1.05, 0.0, 1.05):
            hgt = 2 * math.sqrt(max(0.0, 1.95 ** 2 - dx * dx)) - 0.3
            v = W.cyl("_vane", (0, 0, 0), 0.5, hgt, vg, seg=16)
            v.data.transform(Matrix.Diagonal((0.09, 1.0, 1.0, 1.0)))
            v.data.transform(Matrix.Translation((dx, -0.35, 0.0)))
            vanes.append(v)
        for zz in (-1.35, 1.35):
            vanes.append(rod("_vlink", (-1.1, -0.15, zz), (1.1, -0.15, zz), 0.03, K["dark"]))
        rud = W.join(vanes, "Hover.rudder_" + nm)
        rud.location = (s * DX, DY - 0.75, DZ)
        objs.append(rud)
    # ---------------- bow ramp: hinged at its bottom edge on the bow deck, closed = upright
    rp = []
    RW, RH = 3.0, 1.55
    rp.append(W.box("_rpl", (0, 0.07, RH / 2), (RW, 0.14, RH), paint, bevel=0.05))
    rp.append(W.box("_rtop", (0, 0.07, RH + 0.02), (RW + 0.04, 0.2, 0.08), K["black"], bevel=0.03))
    for k in range(5):                                  # anti-slip cleats on the walking (inner, -Y) face
        rp.append(W.box("_rrib", (0, -0.01, 0.2 + k * 0.28), (RW - 0.3, 0.04, 0.05), K["steel"]))
    for k in range(4):                                  # structural stiffeners on the outer (+Y) face
        rp.append(W.box("_rst", (-1.05 + k * 0.7, 0.16, RH / 2), (0.09, 0.08, RH - 0.15), deck_m, bevel=0.02))
    rp.append(W.box("_rsth", (0, 0.16, RH * 0.5), (RW - 0.2, 0.08, 0.09), deck_m, bevel=0.02))
    rp.append(W.box("_rbot", (0, 0.07, 0.04), (RW + 0.04, 0.2, 0.08), K["black"], bevel=0.03))
    for s in (-1, 1):
        rp.append(W.box("_rside", (s * (RW / 2 - 0.05), 0.07, RH / 2), (0.1, 0.2, RH), K["dark"], bevel=0.02))
        rp.append(W.cyl("_hinge", (s * 1.1, 0.0, 0.0), 0.08, 0.5, K["dark"], rot=(0, PI / 2, 0), seg=12))
        rp.append(rod("_chain", (s * 1.42, -0.05, RH - 0.1), (s * 1.7, -1.0, 0.95), 0.018, K["dark"], seg=6))
    ramp = W.join(rp, "Hover.ramp")
    ramp.location = (0, 9.45, DECK)
    objs.append(ramp)
    # ---------------- radar scanner (spins on local Z) on the mast
    rd = [W.box("_rbar", (0, 0, 0.12), (1.6, 0.16, 0.12), white, bevel=0.04), W.cyl("_rped", (0, 0, 0.0), 0.12, 0.16, K["dark"], seg=12)]
    radar = W.join(rd, "Hover.radar"); radar.location = (0, 3.0, 7.25)
    objs.append(radar)
    root = W.group("Hover", objs)
    root["length"] = 2 * HL + 2.0
    root["width"] = 2 * HW + 2.0
    root["deck_z"] = DECK
    root["cabin_roof_z"] = 4.3
    root["ramp_hinge"] = (0.0, 9.45, DECK)
    root["ramp_size"] = (3.0, 1.55)
    root["bow_deck_y"] = (7.4, 9.6)
    root["side_deck_x"] = 4.05
    root["note"] = ("Skirt bottom at z=0 (on cushion). Hover.prop_L/R spin on local Y; Hover.rudder_L/R turn on local Z; "
                    "Hover.ramp hinges on local X (closed upright; lower forward = rotate X about -95 deg); Hover.radar spins on Z.")
    return root


# =====================================================================================================  build
def _detail(name, root, tgt, dist, yaw, pitch, lens, cap, capz=0.0):
    """tgt / cap are in the prop's local frame (root location added)."""
    L = root.location
    tgt = (tgt[0] + L.x, tgt[1] + L.y, tgt[2] + L.z)
    if cap is not None:
        cap = (cap[0] + L.x, cap[1] + L.y)
    shot(os.path.join(OUT, "vehicles_%s.png" % name), root, tgt, dist, yaw, pitch, lens, cap, capz)


# yaw: 0 = camera behind (-Y) looking forward, 180 = camera in front (+Y), 90 = from +X
def preview_taxi(r):
    _detail("taxi_34", r, (0, 0.1, 0.8), 8.5, 145, 12, 50, (1.6, -1.6))
    _detail("taxi_front", r, (0, 1.9, 0.72), 3.8, 200, 6, 50, None)
    _detail("taxi_side", r, (0, 0, 0.8), 9.0, 90, 4, 50, (1.3, -2.8))
    _detail("taxi_rear", r, (0, -1.2, 0.8), 6.5, 35, 14, 50, None)


def preview_train(r):
    z = -r.location.z            # capsule stands on the ground, not on the rail-top origin
    _detail("train_34", r, (0, -4.0, 1.6), 58.0, 158, 9, 40, (3.4, 12.5), 0.0)
    _detail("train_cab", r, (0, 9.5, 2.0), 13.0, 140, 6, 40, (3.0, 9.5), 0.0)
    _detail("train_side", r, (0, -2.0, 1.8), 11.0, 95, 4, 40, (2.9, -1.0), 0.0)
    _detail("train_bogie", r, (0, -7.0, 0.7), 5.5, 65, 6, 40, (2.6, -8.8), 0.0)


def preview_track(tr, bs):
    _detail("track_34", tr, (0, 50.0, 0.6), 14.0, 155, 25, 40, (2.6, 54.0))
    _detail("buffer_stop", bs, (0, -0.6, 1.3), 7.5, 330, 10, 40, (-2.2, -2.0))


def preview_hover(r):
    _detail("hover_34", r, (0, 0.0, 2.8), 42.0, 145, 14, 50, (5.8, 9.5))
    _detail("hover_rear", r, (0, -8.0, 3.4), 16.0, 30, 10, 40, (4.2, -11.5))
    _detail("hover_front", r, (0, 7.0, 2.4), 15.0, 205, 8, 40, (2.8, 12.3))


def build(which):
    W.clear()
    done = {}
    if which in ("taxi", "all"):
        r = taxi(); done["taxi"] = r
        print("TRIS taxi", tri_count(r))
        preview_taxi(r)
    if which in ("train", "track", "all"):
        tr = track(120); done["track"] = tr
        bs = buffer_stop(); done["bs"] = bs
        bs.rotation_euler.z = PI
        bs.location = (0, tr["end_y"] - 0.8, 0)
        print("TRIS track", tri_count(tr), "buffer", tri_count(bs))
        bs["_with"] = "Track"
        preview_track(tr, bs)
        del bs["_with"]
        if which != "track":
            t = train(3); done["train"] = t
            face = bs.location.y - bs["buffer_face_y"]
            t.location = (0, face - t["nose_y"] - 0.02, tr["rail_top_z"])
            print("TRIS train", tri_count(t))
            t["_with"] = "Track,BufferStop"
            preview_train(t)
            del t["_with"]
    if which in ("hover", "all"):
        h = hovercraft(); done["hover"] = h
        print("TRIS hover", tri_count(h))
        preview_hover(h)
    return done


def build_all():
    """Build every vehicle side by side and save world/props/vehicles.blend (one collection per prop)."""
    d = build("all")
    d["taxi"].location = (-12, 0, 0)
    d["hover"].location = (20, 0, 0)
    W.save(os.path.join(HERE, "vehicles.blend"))
    return d


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    which = argv[0] if argv else "all"
    if which == "all":
        build_all()
    else:
        build(which)
