# dkit.py - copy of ~/dharmapada-short/blender/chars.py (2026-11-15), imported for its helpers (moustache, shoulder cloth, necklace loop, dhoti). Do not run.
# chars.py - builds the cast of the Dharmapada short (Konark, Odisha, Eastern Ganga period, c. 1250 CE): realistic MPFB
# people + fitted period costume geometry, into one .blend: one collection CH_<Name> per character, rig at the origin facing
# -Y, rest pose stored. Hand props are parented to the hand bones (placed in the sheet pose from sheetlib.POSE).
#   /Applications/Blender.app/Contents/MacOS/Blender -b --python chars.py -- [out/chars.blend] [--only Dharmapada,Bisu]
# (no --factory-startup: MPFB must load). Characters: Dharmapada Bisu King Elder Guard1 Guard2 Artisan1 Artisan2 Artisan3 Artisan4
# Clothing materials keep the .dhoti / .cloth / .turban suffixes that world_kit.recolour() looks for.
import bpy, bmesh, sys, math, os, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vkit, poses
from mathutils import Vector, Matrix, Quaternion

V = Vector
IND = {"african": 0.35, "asian": 0.22, "caucasian": 0.43}
IND2 = {"african": 0.42, "asian": 0.18, "caucasian": 0.40}
IND3 = {"african": 0.28, "asian": 0.27, "caucasian": 0.45}
EYES = vkit.MPFB_USER + "/eyes/materials/%s_eye.png"
BUILT = []
FACE_BONES = ["head", "jaw", "special*", "oris*", "levator*", "risorius*", "temporalis*", "oculi*", "orbicularis*"]


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def finish(rig, name):
    col = bpy.data.collections.new("CH_" + name)
    bpy.context.scene.collection.children.link(col)
    for o in [rig] + list(rig.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    poses.reset(rig)
    for c in rig.children:
        if c.name == name:
            vkit.skin_natural(c)
            print("NOTE height %s %.3f m" % (name, vkit.height(c)))
    rig["dharmapada_char"] = name
    BUILT.append((name, rig))
    return rig


def bone_parent(ob, rig, bone, world):
    """Parent a prop to a bone so that, in the rig's CURRENT pose (channel values, no depsgraph), it sits at `world`."""
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
    ob.matrix_parent_inverse = Matrix.Identity(4)
    pm = rig.matrix_world @ poses.pmat(rig, bone) @ Matrix.Translation((0, rig.data.bones[bone].length, 0))
    ob.matrix_basis = pm.inverted() @ world


def perp(ax):
    ax = V(ax).normalized()
    ref = V((0, 0, 1)) if abs(ax.z) < 0.9 else V((1, 0, 0))
    return (ref - ax * ref.dot(ax)).normalized()


def frame_z(z_axis, x_hint, origin):
    """4x4 with local Z along z_axis, local X as close to x_hint as possible, at origin."""
    z = V(z_axis).normalized(); x = V(x_hint); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = V(origin)
    return M


# ================================================================ materials
def gold_mat(name, hexcol="#d6a744", rough=0.32, bump=0.12):
    m = vkit.metal_mat(name, hexcol, rough)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 300.0; nz.inputs["Detail"].default_value = 3.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def crown_mat(name, petals=28, pitch=0.0215, z0=0.0):
    """Repousse gold for the mukuta (producer 2026-11-15): rows of lotus petals with engraved outlines and a centre vein,
    a dotted bead band under each row, dark gold in every recess (pattern lines + ambient occlusion), roughness 0.34.
    Pattern coordinates come from point attributes pu (turns round the crown) and pz (height), stable under animation."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.34
    M_ = lambda op, a, c=None: vkit._math(N, L, op, a, c)
    au = N.new("ShaderNodeAttribute"); au.attribute_name = "pu"; az = N.new("ShaderNodeAttribute"); az.attribute_name = "pz"
    u = M_("MULTIPLY", au.outputs["Fac"], float(petals)); v = M_("DIVIDE", M_("SUBTRACT", az.outputs["Fac"], z0), pitch)
    fu = M_("MULTIPLY", M_("ABSOLUTE", M_("SUBTRACT", M_("FRACT", u), 0.5)), 2.0)        # 0 at the petal centre, 1 between
    fv = M_("FRACT", v)                                                                 # 0 at the bottom of a row
    shape = M_("ADD", M_("POWER", fu, 1.4), M_("MULTIPLY", fv, 0.95))                   # < 1 inside a pointed petal
    inside = M_("LESS_THAN", shape, 0.93)
    outline = M_("MULTIPLY", M_("GREATER_THAN", shape, 0.86), M_("LESS_THAN", shape, 1.0))
    vein = M_("MULTIPLY", M_("LESS_THAN", fu, 0.07), M_("LESS_THAN", fv, 0.62))
    du = M_("SUBTRACT", M_("FRACT", M_("MULTIPLY", u, 2.0)), 0.5); dv = M_("MULTIPLY", M_("SUBTRACT", fv, 0.05), 3.2)
    dots = M_("LESS_THAN", M_("ADD", M_("MULTIPLY", du, du), M_("MULTIPLY", dv, dv)), 0.07)
    height = M_("ADD", M_("SUBTRACT", M_("MULTIPLY", inside, 0.7), M_("ADD", outline, M_("MULTIPLY", vein, 0.6))), M_("MULTIPLY", dots, 0.9))
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.75; bp.inputs["Distance"].default_value = 0.0009
    L.new(height, bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.012
    recess = M_("MAXIMUM", M_("MULTIPLY", M_("ADD", outline, vein), 0.85), M_("MULTIPLY", M_("SUBTRACT", 1.0, ao.outputs["AO"]), 1.2))
    recess = M_("MINIMUM", M_("ADD", recess, M_("MULTIPLY", M_("SUBTRACT", 1.0, inside), 0.25)), 1.0)
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = vkit.srgb("#d8a540"); cm.inputs[7].default_value = vkit.srgb("#5a3c10")
    L.new(recess, cm.inputs["Factor"]); L.new(cm.outputs[2], b.inputs["Base Color"])
    rr = M_("ADD", 0.30, M_("MULTIPLY", recess, 0.18)); L.new(rr, b.inputs["Roughness"])
    return m


def gem_mat(name, hexcol):
    m = vkit.plain_mat(name, hexcol, rough=0.06, spec=1.0)
    b = m.node_tree.nodes["Principled BSDF"]
    try:
        b.inputs["Coat Weight"].default_value = 0.6
    except KeyError:
        pass
    return m


def silk_mat(mat, rough=0.58, sheen=0.22, spec=0.26):
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    try:
        b.inputs["Sheen Weight"].default_value = sheen
    except KeyError:
        pass
    return mat


def rope_mat(name, base="#b8935a", dark="#7a5a32"):
    m = vkit.cloth_mat(name, base, dark, "stripes", scale=260.0, rough=0.9, sheen=0.05)
    return m


def iron_mat(name):
    return vkit.plain_mat(name, "#3b3936", rough=0.42, metallic=0.85, bump=0.35, bump_scale=420)


def wood(name, base="#8a5a2e", dark="#5a3418"):
    return vkit.wood_mat(name, base, dark)


# ================================================================ body-following ornaments
def limb_point(rig, a_bone, b_bone, frac, side):
    s = ".L" if side > 0 else ".R"
    A = rig.data.bones[a_bone + s].head_local; Bp = rig.data.bones[b_bone + s].head_local
    return A.lerp(Bp, frac), (Bp - A).normalized()


def ring_loop(surf, P, ax, offset, nu=72, relax=3):
    rows, dirs, closed = vkit.band_loop(surf, P, ax, perp(ax), width=(0.0, 0.0001), nu=nu, nw=2, offset=offset, relax=relax, pad=0.0)
    return [r[0] for r in rows], dirs


def metal_band(bm, rig, surf, name, P, ax, mat, width=0.022, offset=0.003, rims=0.0016, gem=None, gem_dir=None, nu=72, crown=0.0016):
    """Armlet / cuff hugging a limb: a crowned band with a round wire at both edges and an optional gem on a disc."""
    rows, dirs, closed = vkit.band_loop(surf, P, ax, perp(ax), width=(-width / 2, width / 2), nu=nu, nw=5, offset=offset, relax=4, pad=0.0)
    nw = 5
    for i, r in enumerate(rows):
        for j in range(nw):
            f = 1.0 - (2.0 * j / (nw - 1) - 1.0) ** 2
            r[j] = r[j] + dirs[i] * crown * f
    parts = [vkit.grid_mesh(name + "_b", rows, closed=True, outward=lambda i, j: dirs[i])]
    parts[0].data.materials.append(mat)
    if rims:
        for j in (0, nw - 1):
            t = vkit.tube_mesh(name + "_r%d" % j, [r[j] for r in rows], dirs, rims, nseg=8, closed=True)
            t.data.materials.append(mat); parts.append(t)
    if gem is not None:
        gd = V(gem_dir); gd = (gd - V(ax) * gd.dot(V(ax))).normalized()
        i = max(range(len(dirs)), key=lambda k: dirs[k].dot(gd))
        c = rows[i][nw // 2] + dirs[i] * (crown + 0.002)
        M = frame_z(dirs[i], V(ax), c)
        disc = vkit.prim("cyl", name + "_disc", (0, 0, 0), (0.0085, 0.0085, 0.0018), mat=mat, seg=20)
        g = vkit.prim("sphere", name + "_gem", (0, 0, 0.0028), (0.0062, 0.0062, 0.0042), mat=gem, seg=16, rings=8)
        for o in (disc, g):
            o.data.transform(M); o.data.update()
        parts += [disc, g]
    ob = vkit.join(parts, name)
    vkit.copy_weights(ob, bm, rig, k=4)
    return ob


def armlet(bm, rig, surf, name, side, mat, frac=0.42, **kw):
    P, ax = limb_point(rig, "upperarm01", "lowerarm01", frac, side)
    kw.setdefault("gem_dir", (side * 1.0, -0.5, 0.0))
    return metal_band(bm, rig, surf, name, P, ax, mat, **kw)


def wrist_rings(bm, rig, surf, name, side, mat, n=2, frac=0.86, pitch=0.009, radius=0.0021, offset=0.005):
    objs = []
    for k in range(n):
        P, ax = limb_point(rig, "lowerarm01", "wrist", frac - k * pitch / 0.26, side)
        pts, dirs = ring_loop(surf, P, ax, offset + radius)
        t = vkit.tube_mesh(name + "_%d" % k, pts, dirs, radius, nseg=10, closed=True)
        t.data.materials.append(mat); objs.append(t)
    ob = vkit.join(objs, name)
    vkit.copy_weights(ob, bm, rig, k=4)
    return ob


def sacred_thread(bm, rig, surf, name, zt, radius=0.0022):
    """The janeu: left shoulder to right hip, a full loop round the back (as on the Lingaraj gatekeeper)."""
    B = rig.data.bones
    neck = B["neck01"].head_local
    rx, ry, c = vkit.ring_radius(bm, zt)
    top = surf.enter(V((0.088 * vkit.height(bm) / 1.72, neck.y + 0.01, 2.4)), V((0, 0, -1)), 2.4)[0]
    P1 = V((top.x, c.y, top.z)); P2 = V((-rx * 0.97, c.y, zt + 0.035))
    ax = (P1 - P2).normalized(); pn = V((0, 1, 0)).cross(ax).normalized()
    rows, dirs, closed = vkit.band_loop(surf, (P1 + P2) / 2, pn, V((0, -1, 0)), width=(0.0, 0.0001), nu=160, nw=2, offset=0.0035, relax=3)
    th = vkit.tube_mesh(name, [r[0] for r in rows], dirs, radius, nseg=8, closed=True)
    th.data.materials.append(vkit.cloth_mat(name, "#f4f1e8", "#d8d2c2", "stripes", scale=900, rough=0.9, sheen=0.1))
    vkit.copy_weights(th, bm, rig)
    surf.add(th)
    return th


def neck_beads(bm, rig, surf, name, mat, radius=0.0048, drop=0.035, spacing=None):
    neck = rig.data.bones["neck01"].head_local
    lp = vkit.neck_loop(surf, V((neck.x, neck.y + 0.02, neck.z - drop)), n=96, lift=radius - 0.0002)
    bd = vkit.beads(name, lp, radius, mat, spacing=spacing)
    vkit.copy_weights(bd, bm, rig, k=3)
    return bd


def hang_loop(bm, rig, surf, front_z, drop=0.035, offset=0.003, n_front=60, side_s=-0.15, lift=0.0035):
    """A necklace as it really hangs: round the base of the neck at the back and sides, then down over the chest in a U
    whose bottom is at front_z (each front point laid onto the chest or anything worn on it)."""
    neck = rig.data.bones["neck01"].head_local
    T = V((neck.x, neck.y + 0.02, neck.z - drop))
    n = 120
    lp = vkit.neck_loop(surf, T, n=n, lift=lift)
    ths = [2 * math.pi * i / n for i in range(n)]
    back = [i for i in range(n) if math.sin(ths[i]) >= side_s]          # sin < 0 is the front
    # contact points: the last back points on each side
    iL = min(back, key=lambda i: (lp[i].x < 0, abs(math.sin(ths[i]) - side_s)))
    iR = min(back, key=lambda i: (lp[i].x > 0, abs(math.sin(ths[i]) - side_s)))
    PL, PR = lp[iL], lp[iR]
    # back arc from left contact round the back to the right contact
    order = []
    i = iL
    while True:
        order.append(i)
        if i == iR:
            break
        i = (i + 1) % n
        if len(order) > n:
            break
    if any(math.sin(ths[k]) < side_s - 0.05 for k in order):          # went round the front: go the other way
        order = []
        i = iL
        while True:
            order.append(i)
            if i == iR:
                break
            i = (i - 1) % n
    pts = [lp[k] for k in order]
    front = []
    for k in range(1, n_front):
        t = k / n_front
        x = PR.x + (PL.x - PR.x) * t
        zc = PR.z + (PL.z - PR.z) * t
        dep = 1.0 - abs(2.0 * t - 1.0) ** 1.7
        z = zc - (zc - front_z) * dep
        h = surf.enter(V((x, -1.0, z)), V((0, 1, 0)))
        y = h[0].y if h else (front[-1].y if front else PR.y)
        front.append(V((x, y - offset, z)))
    ys = vkit._relax([p.y for p in front], 6, closed=False, mode=min)
    front = [V((p.x, y, p.z)) for p, y in zip(front, ys)]
    loop = pts + front
    nrm = []
    c = sum(loop, V()) / len(loop)
    for p in loop:
        d = p - c; d.z = max(d.z, 0.0) + 0.3; nrm.append(d.normalized())
    return loop, nrm


def chest_loop(bm, rig, surf, front_z, back_dz=0.01, offset=0.003, nu=180, relax=5):
    """A necklace that hangs: the curve where a plane through the nape and a point on the chest meets the body."""
    neck = rig.data.bones["neck01"].head_local
    zb = neck.z + back_dz
    yb = surf.enter(V((0, 1.0, zb)), V((0, -1, 0)))[0].y
    yf = surf.enter(V((0, -1.0, front_z)), V((0, 1, 0)))[0].y
    Pb = V((0, yb, zb)); Pf = V((0, yf, front_z))
    D = (Pf - Pb).normalized()
    n = V((1, 0, 0)).cross(D).normalized()
    rows, dirs, closed = vkit.band_loop(surf, (Pb + Pf) / 2, n, V((0, -1, 0)), width=(0.0, 0.0001), nu=nu, nw=2, offset=offset, relax=relax, pad=0.05)
    return [r[0] for r in rows], dirs


def twisted_band(bm, rig, surf, name, z, mat, width=0.034, twists=34, amp=0.0035, crown=0.004, offset=0.005, nu=200, nw=7, thick=0.0025):
    """A cloth rolled and twisted into a band round the waist (a gamchha or a sash tied on)."""
    rx, ry, c = vkit.ring_radius(bm, z)
    C = V((c.x, c.y, z))
    rows, dirs, closed = vkit.band_loop(surf, C, V((0, 0, 1)), V((0, -1, 0)), width=(-width / 2, width / 2), nu=nu, nw=nw, offset=offset, relax=6, pad=0.07)
    cre = []
    for i, r in enumerate(rows):
        u = i / nu
        for j in range(nw):
            v = j / (nw - 1)
            f = 1.0 - (2.0 * v - 1.0) ** 2
            s = math.sin(2 * math.pi * (u * twists + v * 0.9))
            r[j] = r[j] + dirs[i] * (crown * f ** 0.6 + amp * (0.5 + 0.5 * s) * f ** 0.5)
            cre.append(max(0.0, -s) * (0.4 + 0.6 * f))
    ob = vkit.grid_mesh(name, rows, closed=closed, outward=lambda i, j: dirs[i])
    at = ob.data.attributes.new("crease", "FLOAT", "POINT")
    for k, v in enumerate(cre):
        at.data[k].value = v
    ob.data.materials.append(mat)
    vkit.copy_weights(ob, bm, rig)
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    surf.add(ob)
    return ob, C


def waist_knot(bm, rig, surf, name, z, x, mat, tail=0.17, tail_w=0.032, ripple=0.003, ends=2):
    """The knot of a waist cloth on the front of the hip and its two short ends hanging down over the dhoti."""
    h = surf.enter(V((x, -1.0, z)), V((0, 1, 0)))[0]
    parts = [vkit.prim("sphere", "k1", (x, h.y - 0.012, z), (0.026, 0.016, 0.019), rot=(0, 0.5, 0.2), mat=mat, seg=28, rings=16),
             vkit.prim("sphere", "k2", (x + 0.012, h.y - 0.010, z - 0.006), (0.017, 0.013, 0.015), rot=(0.3, 0, -0.4), mat=mat, seg=24, rings=14)]
    for o, c0 in zip(parts, (V((x, h.y - 0.012, z)), V((x + 0.012, h.y - 0.010, z - 0.006)))):
        cr = o.data.attributes.new("crease", "FLOAT", "POINT")
        for i, v in enumerate(o.data.vertices):           # gathered cloth: twisted folds over the knot, not a smooth ball
            d = v.co - c0
            w = math.sin(220 * d.x + 160 * d.z + 1.3) * math.sin(140 * d.z - 90 * d.x)
            v.co = c0 + d * (1.0 + 0.16 * w + 0.05 * math.sin(400 * d.y))
            cr.data[i].value = max(0.0, -w)
    tails = []
    for k, (dx, ln) in enumerate(((-0.018, tail), (0.016, tail * 0.78))[:ends]):
        x0 = x + dx
        pn = vkit.front_panel(surf, name + "_end%d" % k, lambda zz, x0=x0: (x0 - tail_w / 2, x0 + tail_w / 2), z - 0.012 - ln, z - 0.008, nz=16, nx=5, offset=0.008, relax=4)
        for v in pn.data.vertices:
            t = (z - v.co.z) / ln
            v.co.y -= ripple * math.sin(v.co.x * 260 + t * 6.0) * t + 0.004 * t
            v.co.x += 0.004 * math.sin(t * 4.0) * (1 if k else -1)
        pn.data.materials.append(mat); tails.append(pn)
    ob = vkit.join(parts + tails, name)
    vkit.copy_weights(ob, bm, rig, k=4, drop=lambda b: b.startswith(("lowerleg", "foot")))
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.003; so.offset = 1.0
    return ob


def silk_drape(bm, rig, surf, name, zt, mat, scale_w=0.56):
    """Uttariya thrown across the chest (producer 2026-11-15): from under the sash at the right hip, up across the chest
    in soft lengthwise pleats, gathered over the left shoulder, and its end falling down the back (the sari drape route
    of the Lingaraj women, narrowed for a man's silk scarf). Gold border along both long edges and across the end."""
    B = rig.data.bones
    rx, ry, c = vkit.ring_radius(bm, zt)
    top = surf.enter(V((0.10, c.y, 2.4)), V((0, 0, -1)), 2.4)[0]
    P1 = V((top.x, c.y, top.z)); P2 = V((-rx * 0.9, c.y, zt + 0.01))
    ax = (P1 - P2).normalized(); pn = V((0, 1, 0)).cross(ax).normalized()
    Cc = (P1 + P2) / 2
    arc = (12.0, -183.0)
    def wfn(u):
        ang = arc[0] + (arc[1] - arc[0]) * u
        k = max(0.0, min(1.0, (-ang - 98.0) / 42.0)); k = k * k * (3 - 2 * k)
        k0 = max(0.0, min(1.0, (ang + 40.0) / 52.0))
        lo = -0.105 * (1.0 - 0.25 * k0) * (1.0 - k) + 0.004 * k
        hi = 0.115 * (1.0 - 0.25 * k0) * (1.0 - k) + 0.072 * k
        return (lo * scale_w, hi * scale_w)
    nu, nw = 110, 17
    rows, dirs, closed = vkit.band_loop(surf, Cc, pn, V((-1, 0, -0.6)), nu=nu, nw=nw, offset=0.006, arc=arc, relax=7, wfn=wfn, pad=0.05)
    for i, r in enumerate(rows):                                                    # soft pleats along the drape
        for j in range(nw):
            r[j] = r[j] + dirs[i] * (0.0055 * math.sin(j * 1.35 + 0.6 + i * 0.03) + 0.0060)
    for r in rows:                                                                  # tucked under the sash at the hip
        for j in range(nw):
            if r[j].z < zt + 0.004:
                q = r[j]; d = V((q.x - c.x, q.y - c.y, 0.0))
                d = d.normalized() if d.length > 1e-6 else V((0, -1, 0))
                r[j] = V((q.x, q.y, min(q.z, zt - 0.04))) - d * 0.05
    dr = vkit.grid_mesh(name + "_drape", rows, outward=lambda i, j: dirs[i])
    L = [0.0]
    for i in range(1, len(rows)):
        L.append(L[-1] + (rows[i][nw // 2] - rows[i - 1][nw // 2]).length)
    for nm, fn in (("hem", lambda i, j: 1.0 if (j >= nw - 3 or j <= 2) else 0.0), ("hemv", lambda i, j: (nw - 1 - j) / 2.0 if j >= nw - 3 else j / 2.0),
                   ("hemu", lambda i, j: L[i]), ("crease", lambda i, j: max(0.0, -math.sin(j * 1.35 + 0.6 + i * 0.03)))):
        at = dr.data.attributes.new(nm, "FLOAT", "POINT")
        for i in range(len(rows)):
            for j in range(nw):
                at.data[i * nw + j].value = fn(i, j)
    dr.data.materials.append(mat)
    vkit.copy_weights(dr, bm, rig)
    so = dr.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.0025; so.offset = 1.0
    sd = dr.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    surf.add(dr)
    xs = abs(B["upperarm01.L"].head_local.x)
    shz = B["shoulder01.L"].head_local.z
    def xfn(jf, part_, z):
        if part_ != "back":
            return 0.0
        t = max(0.0, min(1.0, (shz - 0.12 - z) / 0.35))
        return (jf - 0.75) * 0.08 * t
    fall = vkit.shoulder_strip(bm, rig, surf, name + "_fall", +1, xs - 0.095, xs - 0.025, None, zt - 0.14, mat, ncol=15, offset=0.010,
                               thick=0.0025, xfn=xfn, arc_from=38.0, folds=4, fold_h=0.007, ripple=0.0035)
    strip_borders(fall, side_w=0.010, end_w=0.065)
    surf.add(fall)
    return dr, fall


def strip_borders(ob, side_w=0.01, end_w=0.065):
    """Woven border along both long edges and across both ends of a shoulder strip (a silk stole)."""
    su = ob.data.attributes["su"].data; sv = ob.data.attributes["sv"].data
    smax = max(d.value for d in su); vmax = max(d.value for d in sv)
    A = {k: (ob.data.attributes.get(k) or ob.data.attributes.new(k, "FLOAT", "POINT")) for k in ("hem", "hemv", "hemu")}
    for i in range(len(su)):
        u, v = su[i].value, sv[i].value
        hm = hv = 0.0; hu = u
        e = min(u, smax - u)
        if e < end_w:
            hm = 1.0; hv = e / end_w; hu = v
        elif min(v, vmax - v) < side_w:
            hm = 1.0; hv = min(v, vmax - v) / side_w
        A["hem"].data[i].value = hm; A["hemv"].data[i].value = hv; A["hemu"].data[i].value = hu


def strip_ends(ob, end_w=0.07):
    """Woven border across both ends of a shoulder strip (su runs from the front end to the back end)."""
    su = ob.data.attributes["su"].data; sv = ob.data.attributes["sv"].data
    smax = max(d.value for d in su)
    A = {k: (ob.data.attributes.get(k) or ob.data.attributes.new(k, "FLOAT", "POINT")) for k in ("hem", "hemv", "hemu")}
    for i in range(len(su)):
        u, v = su[i].value, sv[i].value
        hm = hv = 0.0; hu = u
        if u < end_w:
            hm = 1.0; hv = u / end_w; hu = v
        elif u > smax - end_w:
            hm = 1.0; hv = (smax - u) / end_w; hu = v
        A["hem"].data[i].value = hm; A["hemv"].data[i].value = hv; A["hemu"].data[i].value = hu


def shoulder_cloth(bm, rig, surf, name, side, mat, zt, width=0.085, front=0.10, back=0.30, thick=0.003, inset=0.028, folds=3):
    B = rig.data.bones
    sfx = ".L" if side > 0 else ".R"
    xs = abs(B["upperarm01" + sfx].head_local.x)
    x_out = xs - inset; x_in = x_out - width
    shz = B["shoulder01" + sfx].head_local.z
    vkit.crease_shade(mat, 0.35)
    ob = vkit.shoulder_strip(bm, rig, surf, name, side, x_in, x_out, zt + front, shz - back, mat, ncol=15, offset=0.005, thick=thick,
                             folds=folds, fold_h=0.0045, ripple=0.0030)
    surf.add(ob)
    return ob


def cross_band(bm, rig, surf, name, zt, mat, width=0.05, folds=0.0025):
    """A cloth band across the chest, left shoulder to right hip (the ends tuck under the waist cloth)."""
    B = rig.data.bones
    rx, ry, c = vkit.ring_radius(bm, zt)
    shz = max(B["shoulder01.L"].head_local.z, B["clavicle.L"].tail_local.z)
    P1 = V((0.10 * vkit.height(bm) / 1.72, c.y, shz)); P2 = V((-rx * 0.85, c.y, zt - 0.02))
    ax = (P1 - P2).normalized()
    pn = ax.cross(V((0, 1, 0))).normalized()
    nw = 6
    rows, dirs, closed = vkit.band_loop(surf, (P1 + P2) / 2, pn, V((0, -1, 0)), width=(-width / 2, width / 2), nu=160, nw=nw, offset=0.005, relax=3, pad=0.06)
    ok = [sum(q.z for q in r) / len(r) >= zt - 0.025 for r in rows]
    n_ = len(rows)
    st0 = next(i for i in range(n_) if ok[i] and not ok[i - 1])
    run = []
    i = st0
    while ok[i % n_] and len(run) < n_:
        run.append(i % n_); i += 1
    sel = [rows[i] for i in run]
    cre = []
    for k, r in enumerate(sel):                     # lengthwise folds of a folded cloth
        for j in range(nw):
            v = j / (nw - 1)
            s = math.sin(v * math.pi * 2.0 + 0.4) * math.sin(k * 0.07)
            r[j] = r[j] + dirs[run[k]] * folds * (0.5 + 0.5 * s)
            cre.append(max(0.0, -s))
    ob = vkit.grid_mesh(name, sel, outward=lambda i, j: dirs[run[i]])
    at = ob.data.attributes.new("crease", "FLOAT", "POINT")
    for k, v in enumerate(cre):
        at.data[k].value = v
    ob.data.materials.append(mat)
    vkit.copy_weights(ob, bm, rig, k=3)
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.003; so.offset = 1.0
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    surf.add(ob)
    return ob


# ================================================================ heads: hair, beards, wraps, turbans, crown, earrings
def streak_mat(name, dark, light, coord="rest", scale=(700.0, 25.0, 700.0), rough=0.45, spec=0.35):
    """Combed hair as a surface: streaks running one way (low frequency along `scale`'s small axis), strong bump."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    if coord == "rest":
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "rest"; vec = at.outputs["Vector"]
    else:                                     # (su, sv) along / across a tube
        a1 = N.new("ShaderNodeAttribute"); a1.attribute_name = "su"; a2 = N.new("ShaderNodeAttribute"); a2.attribute_name = "sv"
        cx = N.new("ShaderNodeCombineXYZ"); L.new(a1.outputs["Fac"], cx.inputs[0]); L.new(a2.outputs["Fac"], cx.inputs[1]); vec = cx.outputs[0]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; L.new(vec, mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 6.0; nz.inputs["Roughness"].default_value = 0.6
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.72
    L.new(nz.outputs["Fac"], mr.inputs["Value"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = vkit.srgb(dark); cm.inputs[7].default_value = vkit.srgb(light)
    L.new(mr.outputs[0], cm.inputs["Factor"]); L.new(cm.outputs[2], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.0015
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def scalp_cap(bm, rig, hair, name, dark, light, reach=0.03):
    """A thin hair-coloured layer on the scalp under the hair cards, so no skin shows through gaps between the cards or
    where the ponytail's tail was hidden: every scalp point that has a hair card over it (along the skin normal), plus
    the whole back of the skull down to the nape hairline. It sits 1 mm off the skin, under the cards."""
    tree = vkit._bvh_of([hair])                       # evaluated: the clipped tail is already gone
    co = vkit.body_co(bm); isb = vkit.body_mask(bm)
    hw = vkit.bone_weight(bm, ["head"]); nw = vkit.bone_weight(bm, ["neck*"])
    hi = vkit.head_info(bm, rig, 0.0)
    vis = [hair.matrix_world @ v.co for v in hair.data.vertices]
    back = [q for q in vis if q.y > hi["cy"] + 0.02 and abs(q.x - hi["cx"]) < 0.05 and tree.find_nearest(q, 0.001)[0] is not None]
    z_nape = (min(q.z for q in back) + 0.012) if back else hi["eye_z"] - 0.06
    nrm = {}
    mw3 = bm.matrix_world.to_3x3()
    for v in bm.data.vertices:
        nrm[v.index] = (mw3 @ v.normal).normalized()
    def sel(i, p):
        if abs(p.x - hi["cx"]) > hi["a"] * 0.78 and hi["eye_z"] - 0.065 < p.z < hi["eye_z"] + 0.05 and abs(p.y - hi["cy"]) < 0.045:
            return False                               # the ears stay skin
        if p.y > hi["cy"] + 0.015 and p.z > z_nape and hw[i] + nw[i] > 0.6:
            return True
        if hw[i] < 0.5:
            return False
        h = tree.ray_cast(p + nrm[i] * 0.0005, nrm[i], reach)
        return h[0] is not None
    ob = vkit.shell(bm, rig, name, sel, streak_mat(name, dark, light), offset=0.0016, smooth=0, thick=0.0, subdiv=1, hide=False)
    at = ob.data.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    for v in ob.data.vertices:
        at.data[v.index].vector = v.co
    return ob


def hair_coil(rig, name, centre, axis, dark, light, R=0.024, r=0.0095, turns=2.2, dome=0.013):
    """A knot of hair: a thick strand wound in a domed spiral (a coiled bun), streaked along the strand."""
    ax = V(axis).normalized(); u = perp(ax); w = ax.cross(u)
    n = 90; pts = []; nr = []
    for i in range(n):
        t = i / (n - 1)
        a = 2 * math.pi * turns * t
        rad = R * (0.18 + 0.82 * t)
        h = dome * (1.0 - t ** 1.6)
        pts.append(V(centre) + (u * math.cos(a) + w * math.sin(a)) * rad + ax * h)
        nr.append(((u * math.cos(a) + w * math.sin(a)) * 0.6 + ax).normalized())
    nseg = 10
    ob = vkit.tube_mesh(name, pts, nr, r, nseg=nseg, closed=False, rfn=lambda f: r * (0.65 + 0.35 * min(1.0, f * 4)) * (1.0 - 0.3 * max(0.0, f - 0.85) / 0.15))
    su = [0.0]
    for i in range(1, n):
        su.append(su[-1] + (pts[i] - pts[i - 1]).length)
    a1 = ob.data.attributes.new("su", "FLOAT", "POINT"); a2 = ob.data.attributes.new("sv", "FLOAT", "POINT")
    for i in range(n):
        for k in range(nseg + 1):
            a1.data[i * (nseg + 1) + k].value = su[i]; a2.data[i * (nseg + 1) + k].value = 2 * math.pi * r * k / nseg
    ob.data.materials.append(streak_mat(name, dark, light, coord="tube", scale=(40.0, 900.0, 1.0)))
    vkit.add_weights(ob, rig, lambda p: {"head": 1.0})
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    return ob


def tied_hair(bm, rig, name, dark, light, key="ponytail01", knot_dz=0.010, bun=(0.036, 0.029, 0.034), parting=False):
    """Long hair combed straight back off the forehead and over the ears and tied in a knot at the back of the head
    (period men and boys): MakeHuman's ponytail with its tail hidden (everything that stands off the skull) and a bun
    where the tail began - the route the Lingaraj older woman used."""
    hair = vkit.part(rig, key)
    vkit.hair_tone(hair, dark, light)
    hi = vkit.head_info(bm, rig, 0.0)
    kd, ws = vkit._wdata(bm, rig)
    hmn, hmx = vkit.head_frame(bm)
    zcut = hi["eye_z"] + knot_dz - 0.035
    # hide the tail (all that stands off the skull) and the loose strands left hanging at the nape below the knot
    vkit.clip_hair(hair, lambda p: kd.find(p)[2] > 0.03 or (p.z < zcut and p.y > hi["cy"] + 0.01 and kd.find(p)[2] > 0.008))
    if parting:
        vkit.hair_parting(hair, hi["cx"], hi["front"], hi["cy"] + 0.02, hi["eye_z"] + 0.045)
    scalp_cap(bm, rig, hair, name + ".scalp", dark, light)
    bn = None
    if bun:
        # the knot sits where the ponytail's tail began: the gathered hair standing a little off the back of the skull
        st = [hair.matrix_world @ v.co for v in hair.data.vertices]
        st = [q for q in st if 0.012 < kd.find(q)[2] < 0.035 and q.y > hi["cy"] + 0.04]
        if st:
            c = sum(st, V()) / len(st)
            c = V((hi["cx"], c.y, c.z + knot_dz * 0.3))
        else:
            c = V((hi["cx"], hmx.y, hi["eye_z"] + knot_dz))
        hb = vkit.Surf(bm).enter(V((c.x, 1.0, c.z)), V((0, -1, 0)))[0]
        c = V((c.x, hb.y + 0.006, c.z))
        print("KNOT", name, "at z %.3f (eye %+.3f), %d tail-start points" % (c.z, c.z - hi["eye_z"], len(st)))
        bn = hair_coil(rig, name + ".bun", c, (0, 1, 0.35), dark, light, R=bun[0] * 0.62, r=bun[1] * 0.52, dome=bun[1] * 1.1, turns=2.2)
    return hair, bn


def mouth_chin(fp):
    """Turning points of the centre-line profile below the upper lip: mouth slit, lower lip, sulcus, chin, chin bottom, neck."""
    tree, cx, zl = fp["tree"], fp["cx"], fp["lip"][0]
    prof = []
    for k in range(150):
        z = zl - 0.0007 * k
        h = tree.ray_cast(V((cx, -0.8, z)), V((0, 1, 0)), 1.2)
        prof.append((z, h[0].y if h[0] is not None else 9.0))
    ys = [p[1] for p in prof]
    def nxt(i0, want_max, win):
        rng = [i for i in range(i0, len(prof)) if prof[i0][0] - prof[i][0] <= win]
        return max(rng, key=lambda i: ys[i]) if want_max else min(rng, key=lambda i: ys[i])
    i_slit = nxt(0, True, 0.010)
    i_low = nxt(i_slit, False, 0.014)
    i_sul = nxt(i_low, True, 0.016)
    i_chin = nxt(i_sul, False, 0.022)
    y_neck = ys[min(len(ys) - 1, i_chin + int(0.05 / 0.0007))]
    i_cb = next((i for i in range(i_chin, len(prof)) if ys[i] > ys[i_chin] + 0.6 * (y_neck - ys[i_chin])), i_chin + 20)
    out = {"slit": prof[i_slit], "lowlip": prof[i_low], "sulcus": prof[i_sul], "chin": prof[i_chin], "cb": prof[i_cb], "y_neck": y_neck}
    print("MOUTHCHIN", {k: (tuple(round(x, 4) for x in v) if isinstance(v, tuple) else round(v, 4)) for k, v in out.items()})
    return out


def edge_distance(ob):
    """Per-vertex distance (metres, along the mesh) to the nearest open edge."""
    import heapq
    me = ob.data
    b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table()
    dist = [1e9] * len(b.verts); pq = []
    for v in b.verts:
        if v.is_boundary:
            dist[v.index] = 0.0; heapq.heappush(pq, (0.0, v.index))
    while pq:
        d, i = heapq.heappop(pq)
        if d > dist[i]:
            continue
        v = b.verts[i]
        for e in v.link_edges:
            o = e.other_vert(v); nd = d + e.calc_length()
            if nd < dist[o.index]:
                dist[o.index] = nd; heapq.heappush(pq, (nd, o.index))
    b.free()
    return dist


def beard_mat(name, dark, light, fade=0.012):
    """Hair, not a mask: fine streaks running down the face from the rest-pose position, strong bump, and edges that thin
    out into ragged single hairs (alpha from the distance to the beard's edge times a hair-fine noise)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    nt = m.node_tree; N, L = nt.nodes, nt.links
    out = N["Material Output"]; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55; b.inputs["Specular IOR Level"].default_value = 0.35
    rest = N.new("ShaderNodeAttribute"); rest.attribute_name = "rest"
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (520.0, 520.0, 34.0)
    L.new(rest.outputs["Vector"], mp.inputs["Vector"])
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.0; n1.inputs["Detail"].default_value = 6.0; n1.inputs["Roughness"].default_value = 0.65
    L.new(mp.outputs["Vector"], n1.inputs["Vector"])
    mp2 = N.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (90.0, 90.0, 14.0)
    L.new(rest.outputs["Vector"], mp2.inputs["Vector"])
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1.0; n2.inputs["Detail"].default_value = 3.0
    L.new(mp2.outputs["Vector"], n2.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.30; mr.inputs["From Max"].default_value = 0.72
    L.new(n1.outputs["Fac"], mr.inputs["Value"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = vkit.srgb(dark); cm.inputs[7].default_value = vkit.srgb(light)
    L.new(mr.outputs[0], cm.inputs["Factor"]); L.new(cm.outputs[2], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.85; bp.inputs["Distance"].default_value = 0.002
    L.new(n1.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    # alpha: thin toward the edge, broken up by the strand noise
    ed = N.new("ShaderNodeAttribute"); ed.attribute_name = "bedge"
    e01 = vkit._math(N, L, "MINIMUM", vkit._math(N, L, "DIVIDE", ed.outputs["Fac"], fade), 1.0)
    rag = vkit._math(N, L, "ADD", vkit._math(N, L, "MULTIPLY", n1.outputs["Fac"], 0.9), vkit._math(N, L, "MULTIPLY", n2.outputs["Fac"], 0.5))
    a = vkit._math(N, L, "SUBTRACT", vkit._math(N, L, "MULTIPLY", e01, 2.2), vkit._math(N, L, "SUBTRACT", 1.15, rag))
    a = vkit._math(N, L, "MINIMUM", vkit._math(N, L, "MAXIMUM", a, 0.0), 1.0)
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(a, mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    return m


def strand_mat(name, dark, light, light_share=0.5, spec=0.22):
    """Per-strand colour: `light_share` of the hairs are the light colour (grey streaks in a dark beard), the rest vary
    a little round the dark one."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.62; b.inputs["Specular IOR Level"].default_value = spec
    hi = N.new("ShaderNodeHairInfo")
    mr = N.new("ShaderNodeMapRange"); mr.clamp = True
    mr.inputs["From Min"].default_value = 1.0 - light_share - 0.04; mr.inputs["From Max"].default_value = 1.0 - light_share + 0.04
    L.new(hi.outputs["Random"], mr.inputs["Value"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = vkit.srgb(dark); cm.inputs[7].default_value = vkit.srgb(light)
    L.new(mr.outputs[0], cm.inputs["Factor"]); L.new(cm.outputs[2], b.inputs["Base Color"])
    return m


def beard(bm, rig, name, dark, light, chin=0.012, cheek=0.0035, cheek_top=-0.032, side_back=-0.012, fade=0.010, strands=5000,
          strand_len=0.010, goatee_only=False, light_share=0.5, below=0.012, shell_light=None, strand_kw=None):
    """A short full beard built on the jaw: a shell over the cheeks, chin and under the chin (lips left clear), its own
    streaky hair material that thins to single hairs at the edges, plus real particle strands on top for a soft outline."""
    fp = vkit.face_profile(bm, rig); mc = mouth_chin(fp)
    hi = vkit.head_info(bm, rig, 0.0)
    cx, ez, zl = fp["cx"], fp["eye_z"], fp["lip"][0]
    z_low = (mc["lowlip"][0] + mc["sulcus"][0]) / 2 - 0.002     # just under the lower lip
    z_cb = mc["cb"][0]; y_neck = mc["y_neck"]
    mw = 0.024 * hi["a"] / 0.083                 # half width of the mouth
    fw = vkit.bone_weight(bm, FACE_BONES)
    y_ear = hi["cy"] + side_back
    def zu(dx):
        if dx < mw + 0.003:
            return z_low
        if goatee_only:
            return z_low - 0.02 * sm((dx - mw) / 0.02)
        t = sm((dx - (mw + 0.003)) / 0.040)
        return (zl - 0.003) + (ez + cheek_top - (zl - 0.003)) * t
    def sel(i, p):
        dx = abs(p.x - cx)
        if p.y > y_ear or p.z > zu(dx):
            return False
        if dx > hi["a"] * 0.78 and p.y > hi["cy"] - 0.03:
            return False
        if goatee_only and dx > mw + 0.012:
            return False
        if p.z < z_cb - below:
            return False
        if fw[i] >= 0.55:
            return True
        return p.z > z_cb - 0.006 and p.y < y_neck - 0.006
    def off(i, p):
        dx = abs(p.x - cx)
        w = sm((z_low - p.z) / 0.030) * (1.0 - sm((dx - 0.015) / 0.055))
        return cheek + (chin - cheek) * w
    mat = beard_mat(name, dark, shell_light or light, fade)
    ob = vkit.shell(bm, rig, name, sel, mat, offset=off, smooth=2, thick=0.0, subdiv=1, hide=False)
    me = ob.data
    ed = edge_distance(ob)
    a1 = me.attributes.new("bedge", "FLOAT", "POINT"); a2 = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    vg = ob.vertex_groups.new(name="bdens")
    for v in me.vertices:
        a1.data[v.index].value = ed[v.index]; a2.data[v.index].vector = v.co
        dx = abs(v.co.x - cx)
        lipk = sm((z_low - v.co.z) / 0.010) if dx < mw + 0.008 else 1.0      # short and sparse right under the lip
        vg.add([v.index], sm(ed[v.index] / (fade * 1.4)) * (0.25 + 0.75 * lipk), "REPLACE")
    print("BEARD", name, len(me.vertices), "verts")
    if strands:
        smat = strand_mat(name + "_strand", dark, light, light_share)
        me.materials.append(smat)
        hair_strands(ob, name, strands, strand_len, 2, vgroup="bdens", **(strand_kw or {}))
    return ob


def hair_strands(ob, name, count, length, slot, vgroup=None, down=1.1, out=0.45, seed=0, radius=0.00013, clump=0.15, kink_amp=0.18,
                 rough=0.10, clump_shape=-0.2, children=6):
    """Real hair strands on a beard / moustache mesh: fine, tapered, lying down the face, curled a little and clumped,
    so the outline is soft hair instead of a hard surface."""
    ob.modifiers.new("hair", "PARTICLE_SYSTEM")
    ps = ob.particle_systems[-1]; st = ps.settings; st.name = name + "_hair"
    st.type = "HAIR"; st.count = count; st.hair_length = length; st.emit_from = "FACE"; st.use_emit_random = True
    st.use_advanced_hair = True
    # Blender grows hair for 4 time units: strand length = 4 x the velocity factors (Hair Length shows 4 x normal factor)
    f = length / 4.0 / math.hypot(out, down)
    st.normal_factor = out * f; st.object_align_factor = (0.0, 0.0, -down * f)
    st.factor_random = 0.25 * f
    st.child_type = "INTERPOLATED"; st.child_percent = children; st.rendered_child_count = children; st.child_length = 0.85; st.child_length_threshold = 0.3
    st.clump_factor = clump; st.clump_shape = clump_shape
    if kink_amp:
        st.kink = "CURL"; st.kink_amplitude = length * kink_amp; st.kink_frequency = 2.5
    st.roughness_1 = length * rough; st.roughness_1_size = 1.0; st.roughness_endpoint = length * rough * 1.2; st.roughness_end_shape = 1.0
    st.material = slot
    st.root_radius = 1.0; st.tip_radius = 0.0; st.radius_scale = radius; st.use_close_tip = True
    st.display_step = 3; st.render_step = 4
    if vgroup:
        ps.vertex_group_density = vgroup; ps.vertex_group_length = vgroup
    ps.seed = (seed or abs(hash(name))) % 1000
    return ps


def fuzzy_mustache(bm, rig, name, dark, light, light_share=0.3, count=500, length=0.006, width=0.036, full=1.0, droop=0.006,
                   tip_up=0.0, bushy=False, fade=0.0035):
    """A moustache that grows out of the upper lip instead of sitting on it (producer 2026-11-15: "less stuck-on"): a
    hair shell made from the skin between the nose and the lip, following the lip's curve and drooping toward the
    corners, thick in the middle and thinning to single hairs at every edge (alpha into the skin), plus fine strands
    falling over the lip."""
    fp = vkit.face_profile(bm, rig); cx = fp["cx"]; tree = fp["tree"]
    zu0, zl0 = fp["base"][0] - 0.0006, fp["lip"][0] - 0.0016
    zc0 = (zu0 + zl0) / 2; h0 = (zu0 - zl0) / 2
    fw = vkit.bone_weight(bm, FACE_BONES)
    thick = (0.0042 if bushy else 0.0032) * full
    def band(dx):
        f = min(1.0, dx / width)
        zc = zc0 - droop * f ** 1.3 + tip_up * max(0.0, f - 0.7) / 0.3
        return zc, h0 * (1.0 - 0.35 * f ** 2) + 0.0012
    def sel(i, p):
        dx = abs(p.x - cx)
        if dx > width * 1.04 or fw[i] < 0.5:
            return False
        zc, hh = band(dx)
        if abs(p.z - zc) > hh:
            return False
        h = tree.ray_cast(V((p.x, p.y - 0.3, p.z)), V((0, 1, 0)), 0.6)
        return h[0] is None or p.y < h[0].y + 0.004                    # skin seen from the front only (no nostril insides)
    def off(i, p):
        dx = abs(p.x - cx); zc, hh = band(dx)
        v = 1.0 - min(1.0, abs(p.z - zc) / hh)
        return 0.0010 + thick * (1.0 - 0.55 * (dx / width) ** 2) * v ** 0.6
    ob = vkit.shell(bm, rig, name, sel, beard_mat(name, dark, light, fade), offset=off, smooth=1, thick=0.0, subdiv=1, hide=False)
    me = ob.data
    ed = edge_distance(ob)
    a1 = me.attributes.new("bedge", "FLOAT", "POINT"); a2 = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    vg = ob.vertex_groups.new(name="bdens")
    for v in me.vertices:
        a1.data[v.index].value = ed[v.index]; a2.data[v.index].vector = v.co
        vg.add([v.index], 0.35 + 0.65 * sm(ed[v.index] / (fade * 1.5)), "REPLACE")
    print("MUSTACHE", name, len(me.vertices), "verts")
    me.materials.append(strand_mat(name + "_strand", dark, light, light_share))
    hair_strands(ob, name, int(count * 1.6), length * 1.2, 2, vgroup="bdens", down=1.3, out=0.35, kink_amp=0.06, rough=0.05, clump=0.3)
    return ob


def head_roll(bm, rig, hair, name, rise, mat, r=0.012, back_drop=0.03, twists=16, nu=120, nv=12, gap=0.002, squash=0.75, front_dip=0.0, side_tilt=0.0,
              ridge=0.16):
    """One roll of twisted cloth round the head, following the head (and hair) at brow level, lower at the back."""
    hi = vkit.head_info(bm, rig, rise, hair=hair)
    surf = vkit.Surf(bm, extra=[hair] if hair else [])
    cx, cy, ez = hi["cx"], hi["cy"], hi["eye_z"]
    Rs = []
    for i in range(nu):
        th = 2 * math.pi * i / nu
        d = V((math.cos(th), math.sin(th), 0.0))
        z = ez + rise - back_drop * (0.5 + 0.5 * math.sin(th)) - front_dip * max(0.0, -math.sin(th)) ** 2 + side_tilt * math.cos(th)
        R = surf.exit(V((cx, cy, z)), d, pad=0.05)
        Rs.append((R if R is not None else (Rs[-1][0] if Rs else 0.09), z))
    Rr = vkit._relax([R for R, _ in Rs], 4, True)
    rows, su, sv, cre, cens = [], [], [], [], []
    for i in range(nu):
        th = 2 * math.pi * i / nu
        d = V((math.cos(th), math.sin(th), 0.0)); z = Rs[i][1]
        cen = V((cx, cy, z)) + d * (Rr[i] + gap + r * squash)
        cens.append(cen)
        ring = []
        for k in range(nv + 1):
            ph = 2 * math.pi * k / nv
            s = math.sin(twists * th + 2.0 * ph)
            rr = r * (1.0 + ridge * max(0.0, s) ** 1.5)
            ring.append(cen + d * (math.cos(ph) * rr * squash) + V((0, 0, math.sin(ph) * rr)))
            su.append(th * (Rr[i] + r)); sv.append(ph * r); cre.append(max(0.0, -s))
        rows.append(ring)
    ob = vkit.grid_mesh(name, rows, closed=True, outward=lambda i, j: rows[i][j] - cens[i])
    for nm, arr in (("su", su), ("sv", sv), ("crease", cre)):
        at = ob.data.attributes.new(nm, "FLOAT", "POINT")
        for k, v in enumerate(arr):
            at.data[k].value = v
    ob.data.materials.append(mat)
    return ob, hi, Rr


def head_wrap(bm, rig, hair, name, mat, rise=0.034, r=0.011, back_drop=0.03, knot=True):
    """A gamchha twisted and tied round the head as a band, the knot and two short ends at the back."""
    ob, hi, Rr = head_roll(bm, rig, hair, name + "_roll", rise, mat, r=r, back_drop=back_drop, squash=0.6, twists=11, ridge=0.28)
    parts = [ob]
    if knot:
        th = math.radians(115.0)                    # back, a little to the left
        d = V((math.cos(th), math.sin(th), 0.0))
        z = hi["eye_z"] + rise - back_drop * (0.5 + 0.5 * math.sin(th))
        R = Rr[int(round(th / (2 * math.pi) * len(Rr))) % len(Rr)]
        c = V((hi["cx"], hi["cy"], z)) + d * (R + r * 1.4)
        parts.append(vkit.prim("sphere", "kn", c, (0.019, 0.016, 0.017), mat=mat, seg=16, rings=10))
        for k, (dx, ln) in enumerate(((-0.012, 0.075), (0.012, 0.06))):
            pts = []
            for t in range(9):
                f = t / 8
                pts.append(c + V((dx * (1 + f), 0.004 + 0.01 * f, -ln * f)))
            st = vkit.ribbon(name + "_end%d" % k, pts, [d] * len(pts), 0.026)
            st.data.materials.append(mat); parts.append(st)
        for o in parts[1:]:                  # checked-cloth coordinates for the knot and the ends (else they show line colour)
            for nm in ("su", "sv"):
                at = o.data.attributes.new(nm, "FLOAT", "POINT")
                for i, v in enumerate(o.data.vertices):
                    at.data[i].value = (v.co.z * 1.0 + v.co.x * 0.3 + 0.011) if nm == "su" else (v.co.x * 1.0 - v.co.y * 0.5 + 0.017)
    out = vkit.join(parts, name)
    vkit.add_weights(out, rig, lambda p: {"head": 1.0})
    sd = out.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    return out, hi


def turban(bm, rig, hair, name, mat, layers=4, r=0.014):
    """A wrapped cloth turban: rolls laid round the head one above the other, alternately tilted so they cross at the
    front, over a cloth cap that covers the crown; the hair inside is hidden."""
    parts = []
    his = []
    for k in range(layers):
        rise = 0.026 + k * r * 1.30
        st_ = 0.016 if k % 2 == 0 else -0.016
        ob, hi, Rr = head_roll(bm, rig, hair, name + "_l%d" % k, rise, mat, r=r * (1.0 - 0.04 * k), back_drop=0.022, twists=9 + 2 * k,
                               gap=0.001 + 0.004 * k, squash=0.55, side_tilt=st_, ridge=0.22)
        parts.append(ob); his.append(hi)
    hi0 = his[0]
    # cap: the cloth over the top of the head, from the top roll up
    surf = vkit.Surf(bm, extra=[hair] if hair else [])
    cx, cy = hi0["cx"], hi0["cy"]
    zc = hi0["eye_z"] + 0.026 + (layers - 1) * r * 1.30
    rows = []; cre = []
    nseg, ne = 96, 14
    for i in range(nseg):
        th = 2 * math.pi * i / nseg
        row = []
        for j in range(ne + 1):
            e = math.radians(4.0 + 84.0 * j / ne)
            d = V((math.cos(e) * math.cos(th), math.cos(e) * math.sin(th), math.sin(e)))
            R = surf.exit(V((cx, cy, zc - 0.03)), d, pad=0.05) or 0.09
            w = math.sin(9 * th + 3.0 * e) * (1 - j / ne)
            row.append(V((cx, cy, zc - 0.03)) + d * (R + 0.009 + 0.004 * (1 - j / ne) + 0.0025 * w))
            cre.append(max(0.0, -w))
        rows.append(row)
    cap = vkit.grid_mesh(name + "_cap", rows, closed=True, outward=lambda i, j: V((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0.5)))
    at = cap.data.attributes.new("crease", "FLOAT", "POINT")
    for k, v in enumerate(cre):
        at.data[k].value = v
    cap.data.materials.append(mat)
    parts.append(cap)
    out = vkit.join(parts, name)
    vkit.add_weights(out, rig, lambda p: {"head": 1.0})
    sd = out.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    if hair:
        zlo = hi0["eye_z"] + 0.026 - 0.035
        vkit.clip_hair(hair, lambda p: p.z > zlo - 0.012 or (p.z > zlo - 0.03 and p.y > hi0["cy"] + 0.03))
    return out


def ear_lobe(bm, rig, side):
    hi = vkit.head_info(bm, rig, 0.0)
    co = vkit.body_co(bm); isb = vkit.body_mask(bm); ez = hi["eye_z"]
    pts = [co[i] for i in range(len(co)) if isb[i] and co[i].x * side > hi["a"] * 0.80 and ez - 0.08 < co[i].z < ez + 0.04
           and abs(co[i].y - hi["cy"]) < 0.035]
    lo = min(pts, key=lambda p: p.z)
    return lo


def earrings(bm, rig, name, mat, gem=None, R=0.0095, r=0.0020):
    objs = []
    for side in (1, -1):
        lo = ear_lobe(bm, rig, side)
        c = lo + V((side * 0.002, 0.0, -R + 0.002))
        ring = vkit.prim("torus", "er", c, (1, 1, 1), rot=(0, math.radians(90), 0), mat=mat, R=R, r=r, seg=28, rseg=8)
        objs.append(ring)
        objs.append(vkit.prim("sphere", "ed", c + V((0, 0, -R - 0.006)), (0.0045, 0.0045, 0.006), mat=gem or mat, seg=14, rings=8))
    ob = vkit.join(objs, name)
    vkit.add_weights(ob, rig, lambda p: {"head": 1.0})
    return ob


def mukuta(bm, rig, hair, name, gold, red, green, pearl):
    """Tall Odishan crown (karanda mukuta, as on the Konark king reliefs): a jewelled band fitted to the head, five stacked
    tiers narrowing to a lotus-bud finial, a pointed front crest with a large ruby, gems round the band, pearl rows."""
    hi = vkit.head_info(bm, rig, 0.04, hair=hair)
    surf = vkit.Surf(bm, extra=[hair] if hair else [])
    cx, cy, ez = hi["cx"], hi["cy"], hi["eye_z"]
    nseg = 96
    zf, zbk = ez + 0.046, ez + 0.020                    # band bottom at the front / back (it sits down over the occiput)
    def zb(th):
        return zf + (zbk - zf) * (0.5 + 0.5 * math.sin(th))
    R0 = []
    for i in range(nseg):
        th = 2 * math.pi * i / nseg
        d = V((math.cos(th), math.sin(th), 0.0))
        R = surf.exit(V((cx, cy, zb(th) + 0.01)), d, pad=0.05)
        R0.append((R or 0.09) + 0.005)
    R0 = vkit._relax(R0, 6, True)
    Rm = sum(R0) / len(R0)
    H = 0.034                                           # band height
    tiers = 5; top = 0.215                              # height of the finial base above the band bottom
    bead_rows = []
    prof = [(0.0, 1.03, 1.0), (0.004, 1.05, 1.0), (0.010, 1.03, 1.0), (H - 0.006, 1.03, 1.0), (H - 0.002, 1.06, 1.0), (H + 0.003, 1.02, 1.0)]
    # tiers: each a rounded ring (pot rim) with a neck between, radius falling toward the top; oval -> round
    for k in range(tiers):
        h0 = H + 0.006 + k * (top - H - 0.006) / tiers
        h1 = H + 0.006 + (k + 1) * (top - H - 0.006) / tiers
        f0 = 1.0 - 0.80 * ((h0 - H) / (top - H)) ** 1.05
        f1 = 1.0 - 0.80 * ((h1 - H) / (top - H)) ** 1.05
        for t, bulge in ((0.0, 0.0), (0.25, 0.10), (0.5, 0.13), (0.75, 0.08), (0.95, -0.02)):
            h = h0 + (h1 - h0) * t
            f = f0 + (f1 - f0) * t
            if t == 0.0:
                bead_rows.append(len(prof))
            prof.append((h, f * (1.0 + bulge * (1.0 - 0.3 * k / tiers)), max(0.0, 1.0 - (h - H) / 0.06)))
    # lotus bud finial
    for h, f in ((top + 0.004, 0.17), (top + 0.012, 0.13), (top + 0.022, 0.16), (top + 0.034, 0.14), (top + 0.044, 0.08), (top + 0.052, 0.02), (top + 0.054, 0.0)):
        prof.append((h, f, 0.0))
    rows = []
    for i in range(nseg):
        th = 2 * math.pi * i / nseg
        row = []
        for h, f, ov in prof:
            R = (R0[i] * ov + Rm * (1.0 - ov)) * f
            z = zb(th) * ov + (zf * 0.5 + zbk * 0.5) * (1.0 - ov) + h
            row.append(V((cx + R * math.cos(th), cy + R * math.sin(th), z)))
        rows.append(row)
    body = vkit.grid_mesh(name + "_body", rows, closed=True, outward=lambda i, j: V((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0.2)))
    cmat = crown_mat(name + "_repousse", z0=zf)
    def pattern_attrs(ob, crest=False):
        a1 = ob.data.attributes.new("pu", "FLOAT", "POINT"); a2 = ob.data.attributes.new("pz", "FLOAT", "POINT")
        for v in ob.data.vertices:
            a1.data[v.index].value = (0.25 + (v.co.x - cx) / 0.5) if crest else math.atan2(v.co.x - cx, v.co.y - cy) / (2 * math.pi)
            a2.data[v.index].value = v.co.z
    pattern_attrs(body)
    body.data.materials.append(cmat)
    parts = [body]
    # bead bands at the foot of every tier (repousse beading), small gold balls on the surface
    for k, j in enumerate(bead_rows):
        pts = []
        for i in range(nseg):
            d = V((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0.0))
            pts.append(rows[i][j] + d * 0.0016)
        parts.append(vkit.beads(name + "_tb%d" % k, pts, 0.0020, gold, spacing=0.0048, seg=8, rings=5))
    # wires along the band edges and round each tier rim
    for j in (1, 4):
        pts = [rows[i][j] for i in range(nseg)]
        dirs = [V((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0)) for i in range(nseg)]
        t = vkit.tube_mesh(name + "_w%d" % j, pts, dirs, 0.0022, nseg=8, closed=True); t.data.materials.append(gold); parts.append(t)
    # pearls along the lower edge of the band
    pts = [rows[i][0] + V((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0)) * 0.002 + V((0, 0, 0.004)) for i in range(nseg)]
    parts.append(vkit.beads(name + "_pearls", pts, 0.0032, pearl, spacing=0.0072))
    # gems round the band, alternately ruby and emerald, each on a gold disc
    ng = 14
    for g in range(ng):
        th = 2 * math.pi * (g + 0.5) / ng - math.pi / 2
        i = int(round(th / (2 * math.pi) * nseg)) % nseg
        if abs(math.degrees((th + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)) < 16:
            continue                                     # the crest covers the front
        d = V((math.cos(th), math.sin(th), 0))
        c = V((cx, cy, 0)) + d * (R0[i] * 1.04 + 0.002); c.z = zb(th) + H * 0.5
        M = frame_z(d, V((0, 0, 1)), c)
        disc = vkit.prim("cyl", "gd", (0, 0, 0), (0.0075, 0.0075, 0.0015), mat=gold, seg=20)
        gm = vkit.prim("sphere", "gg", (0, 0, 0.0022), (0.0055, 0.0055, 0.0040), mat=red if g % 2 else green, seg=16, rings=8)
        for o in (disc, gm):
            o.data.transform(M); o.data.update()
        parts += [disc, gm]
    # front crest: a pointed leaf-shaped plate rising from the band, following the crown's curve
    th0 = -math.pi / 2
    i0 = int(round(th0 / (2 * math.pi) * nseg)) % nseg
    fz = [(q.z, cy - q.y) for q in rows[i0]]                  # front radius of the crown body at each height
    def front_r(z):
        best = 0.0
        for (z1, r1), (z2, r2) in zip(fz, fz[1:]):
            if min(z1, z2) - 0.004 <= z <= max(z1, z2) + 0.004:
                best = max(best, r1, r2)                     # never inside a bulging tier
        return best or fz[0][1]
    crest_rows = []
    nzc, nxc = 26, 11
    h_lo, h_hi = 0.004, 0.150
    for k in range(nzc + 1):
        v = k / nzc
        h = h_lo + (h_hi - h_lo) * v
        w = 0.040 * max(0.0, math.sin(math.pi * (0.10 + 0.90 * v))) ** 0.65 * (1.0 - 0.15 * v)
        rr = front_r(zf + h) + 0.0035
        row = []
        for j in range(nxc):
            u = -1.0 + 2.0 * j / (nxc - 1)
            x = cx + u * w
            yy = cy - math.sqrt(max(1e-6, rr ** 2 - (u * w) ** 2))
            row.append(V((x, yy, zf + h)))
        crest_rows.append(row)
    for j in range(nxc):                                      # smooth the plate's profile (no steps from the tiers)
        ys = vkit._relax([crest_rows[k][j].y for k in range(nzc + 1)], 4, closed=False, mode=min)
        for k in range(nzc + 1):
            crest_rows[k][j] = V((crest_rows[k][j].x, ys[k], crest_rows[k][j].z))
    crest = vkit.grid_mesh(name + "_crest", crest_rows, outward=lambda i, j: V((0, -1, 0)))
    crest.data.materials.append(gold)
    back = vkit.grid_mesh(name + "_crestb", [[p + V((0, 0.003, 0)) for p in r] for r in crest_rows], outward=lambda i, j: V((0, 1, 0)))
    back.data.materials.append(gold)
    pattern_attrs(crest, True); pattern_attrs(back, True)
    crest.data.materials.clear(); crest.data.materials.append(cmat)
    parts += [crest, back]
    # crest rim wire and gems: a big ruby in the middle, emeralds above and below
    rim = [crest_rows[k][0] for k in range(nzc + 1)] + [crest_rows[k][nxc - 1] for k in range(nzc, -1, -1)]
    t = vkit.tube_mesh(name + "_crestrim", [p + V((0, -0.002, 0)) for p in rim], [V((0, -1, 0))] * len(rim), 0.0018, nseg=8, closed=True)
    t.data.materials.append(gold); parts.append(t)
    for v_, rad, gm_ in ((0.36, 0.0105, red), (0.64, 0.0065, green), (0.14, 0.0060, green), (0.82, 0.0048, red)):
        k = int(round(v_ * nzc)); p = crest_rows[k][nxc // 2]
        M = frame_z(V((0, -1, 0.15)), V((1, 0, 0)), p + V((0, -0.002, 0)))
        disc = vkit.prim("cyl", "cd", (0, 0, 0), (rad * 1.35, rad * 1.35, 0.0016), mat=gold, seg=24)
        gm = vkit.prim("sphere", "cg", (0, 0, rad * 0.35), (rad, rad, rad * 0.65), mat=gm_, seg=18, rings=10)
        for o in (disc, gm):
            o.data.transform(M); o.data.update()
        parts += [disc, gm]
    ob = vkit.join(parts, name)
    vkit.add_weights(ob, rig, lambda p: {"head": 1.0})
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    if hair:
        vkit.clip_hair(hair, lambda p: p.z > zb(math.atan2(p.y - cy, p.x - cx)) + 0.004)
    print("CROWN", name, "band front z %.3f back z %.3f mean radius %.3f top %.3f" % (zf, zbk, Rm, zf + top + 0.054))
    return ob


# ================================================================ props
def tool_place(ob, rig, side, along=0.0, roll=0.0):
    """Put a tool built along +Z with its grip at the origin into a closed fist: the tool axis runs through the curled
    fingers (from the little finger toward the index), so the +Z end comes out above the thumb."""
    s = poses.S(side)
    grip = (poses.head_of(rig, "finger3-2" + s) + poses.head_of(rig, "finger3-1" + s)) / 2 + poses.palm_normal(rig, side) * 0.018
    across = (poses.head_of(rig, "finger2-1" + s) - poses.head_of(rig, "finger5-1" + s)).normalized()
    fwd = (poses.head_of(rig, "finger3-1" + s) - poses.head_of(rig, "wrist" + s)).normalized()
    if roll:
        fwd = Quaternion(across, math.radians(roll)) @ fwd
    M = frame_z(across, fwd, grip + across * along)
    bone_parent(ob, rig, "wrist" + s, rig.matrix_world @ M)
    return grip, across


def chisel(name):
    ir = iron_mat(name + ".iron")
    parts = [vkit.prim("cyl", "shaft", (0, 0, 0.005), (0.0085, 0.0085, 0.075), mat=ir, seg=8, smooth=False),
             vkit.prim("cyl", "head", (0, 0, 0.088), (0.0105, 0.0105, 0.012), mat=ir, seg=12, r2=0.82),
             vkit.prim("cyl", "taper", (0, 0, -0.088), (0.0085, 0.0085, 0.018), mat=ir, seg=8, r2=0.5, smooth=False),
             vkit.prim("cube", "blade", (0, 0, -0.115), (0.0095, 0.0022, 0.012), mat=ir, smooth=False)]
    return vkit.join(parts, name)


def mallet(name, head_r=0.042, head_l=0.13):
    w = wood(name + ".wood", "#8f5f33", "#5e3a1c"); w2 = wood(name + ".wood2", "#a87645", "#6e4524")
    parts = [vkit.prim("cyl", "handle", (0, 0, 0.06), (0.0135, 0.0135, 0.15), mat=w, seg=12),
             vkit.prim("cyl", "head", (0, 0, 0.21 + head_r * 0.2), (head_r, head_r, head_l / 2), rot=(0, math.radians(90), 0), mat=w2, seg=24)]
    return vkit.join(parts, name)


def spear(name, length=2.25, grip_h=1.0):
    bam = vkit.plain_mat(name + ".bamboo", "#b89a5a", rough=0.55, bump=0.2, bump_scale=200)
    knot = vkit.plain_mat(name + ".knot", "#8e7240", rough=0.5)
    ir = iron_mat(name + ".iron")
    z0 = -grip_h
    parts = [vkit.prim("cyl", "pole", (0, 0, z0 + length / 2), (0.0145, 0.0145, length / 2), mat=bam, seg=14)]
    for k in range(1, 7):
        parts.append(vkit.prim("cyl", "n%d" % k, (0, 0, z0 + k * length / 7), (0.0158, 0.0158, 0.004), mat=knot, seg=14))
    zt = z0 + length
    parts += [vkit.prim("cyl", "socket", (0, 0, zt + 0.03), (0.0155, 0.0155, 0.04), mat=ir, seg=12, r2=0.8),
              vkit.prim("sphere", "blade", (0, 0, zt + 0.14), (0.026, 0.0065, 0.09), mat=ir, seg=16, rings=12),
              vkit.prim("cyl", "tip", (0, 0, zt + 0.25), (0.012, 0.004, 0.035), mat=ir, seg=4, r2=0.0, smooth=False),
              vkit.prim("cyl", "butt", (0, 0, z0 + 0.02), (0.016, 0.016, 0.02), mat=ir, seg=12)]
    return vkit.join(parts, name)


def shield(name, R=0.26):
    hide = vkit.plain_mat(name + ".hide", "#6b4426", rough=0.62, bump=0.5, bump_scale=60)
    br = vkit.metal_mat(name + ".brass", "#c9972e", 0.3)
    prof = [(0.0, 0.050), (0.35, 0.046), (0.70, 0.034), (0.92, 0.016), (1.0, 0.004), (1.03, 0.0), (1.0, -0.006), (0.0, -0.004)]
    body = vkit.lathe(name + "_b", [(r * R, z) for r, z in prof], nseg=64)
    body.data.materials.append(hide)
    parts = [body]
    for k in range(4):                                   # four brass bosses round a central one
        a = math.pi / 4 + k * math.pi / 2
        parts.append(vkit.prim("sphere", "bs%d" % k, (math.cos(a) * R * 0.45, math.sin(a) * R * 0.45, 0.042), (0.022, 0.022, 0.016), mat=br, seg=16, rings=8))
    parts.append(vkit.prim("sphere", "bc", (0, 0, 0.054), (0.04, 0.04, 0.022), mat=br, seg=20, rings=10))
    rim = vkit.prim("torus", "rim", (0, 0, 0.002), (1, 1, 1), mat=br, R=R * 1.0, r=0.006, seg=64, rseg=8)
    parts.append(rim)
    return vkit.join(parts, name)


def plumb_bob(name, cord=0.24):
    br = vkit.metal_mat(name + ".brass", "#c9972e", 0.28)
    cd = vkit.plain_mat(name + ".cord", "#e6dcc4", rough=0.9)
    parts = [vkit.prim("cyl", "cord", (0, 0, -cord / 2), (0.0011, 0.0011, cord / 2 + 0.02), mat=cd, seg=6)]
    prof = [(0.0, 0.0), (0.006, 0.0), (0.006, -0.008), (0.016, -0.014), (0.017, -0.028), (0.012, -0.045), (0.004, -0.062), (0.0, -0.068)]
    bob = vkit.lathe(name + "_bob", [(r, z - cord) for r, z in prof], nseg=32)
    bob.data.materials.append(br)
    parts.append(bob)
    return vkit.join(parts, name)


def palm_leaf_book(name, L=0.36, W=0.046, n=26):
    """Palm-leaf manuscript (pothi): long thin leaves in a stack between two wooden boards, tied with a cord."""
    rnd = random.Random(11)
    leaf = vkit.plain_mat(name + ".leaf", "#cdb071", rough=0.7, bump=0.25, bump_scale=900)
    leaf2 = vkit.plain_mat(name + ".leaf2", "#b9975a", rough=0.7, bump=0.25, bump_scale=900)
    bw = wood(name + ".board", "#6a3f1f", "#3f2410")
    cd = vkit.plain_mat(name + ".cord", "#8a2a1c", rough=0.85)
    parts = []
    t = 0.0011
    z = 0.0075
    parts.append(vkit.prim("cube", "b0", (0, 0, z / 2), (L / 2 + 0.006, W / 2 + 0.002, z / 2), mat=bw, bevel=0.002, smooth=False))
    zz = z
    for k in range(n):
        parts.append(vkit.prim("cube", "l%d" % k, (rnd.uniform(-0.003, 0.003), rnd.uniform(-0.0015, 0.0015), zz + t / 2), (L / 2, W / 2 - 0.0005, t / 2),
                               rot=(0, 0, rnd.uniform(-0.008, 0.008)), mat=leaf if k % 3 else leaf2, smooth=False))
        zz += t * 1.05
    parts.append(vkit.prim("cube", "b1", (0, 0, zz + z / 2), (L / 2 + 0.006, W / 2 + 0.002, z / 2), mat=bw, bevel=0.002, smooth=False))
    zz += z
    for xx in (-L * 0.28, L * 0.28):                     # cord wound round the stack twice
        for k in range(2):
            ring = [V((xx + k * 0.0055, (W / 2 + 0.0024) * math.cos(a), zz / 2 + (zz / 2 + 0.0024) * math.sin(a))) for a in [2 * math.pi * q / 32 for q in range(32)]]
            nr = [V((0, math.cos(2 * math.pi * q / 32), math.sin(2 * math.pi * q / 32))) for q in range(32)]
            t = vkit.tube_mesh("c%d" % k, ring, nr, 0.0016, nseg=6, closed=True); t.data.materials.append(cd); parts.append(t)
    ob = vkit.join(parts, name)
    for v in ob.data.vertices:                            # centre it on its thickness
        v.co.z -= zz / 2
    return ob


def cloth_bundle(name, mat, R=0.13):
    """A traveller's bundle: a cloth gathered round its load and knotted at the top, the four corners standing up."""
    rnd = random.Random(5)
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=40, v_segments=24, radius=1.0)
    for v in b.verts:
        p = v.co.copy()
        zt = p.z
        pinch = sm((zt - 0.35) / 0.65)                 # gathered toward the top
        rs = (1.0 - 0.88 * pinch) * (1.0 + 0.07 * math.sin(7 * math.atan2(p.y, p.x) + 2.0 * zt) * (1 - pinch) + 0.05 * math.sin(13 * math.atan2(p.y, p.x)) * pinch)
        flat = 0.82 if zt < -0.5 else 1.0
        ang = math.atan2(p.y, p.x)
        wr = 1.0 + 0.035 * math.sin(11 * ang + 5 * zt) * (0.3 + pinch) + 0.025 * math.sin(5 * ang - 9 * zt + 1.3) + 0.02 * rnd.uniform(-1, 1) * pinch
        v.co = V((p.x * R * rs * wr, p.y * R * 0.82 * rs * wr, (zt * R * 0.85) * flat + (pinch * 0.04)))
    me = bpy.data.meshes.new(name + "_s"); b.to_mesh(me); b.free()
    sack = bpy.data.objects.new(name + "_s", me); bpy.context.scene.collection.objects.link(sack)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    top = R * 0.85 + 0.04
    parts = [sack, vkit.prim("sphere", "knot", (0, 0, top - 0.004), (0.030, 0.024, 0.022), mat=mat, seg=16, rings=10)]
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2 + rnd.uniform(-0.2, 0.2)
        parts.append(vkit.prim("cyl", "ear%d" % k, (math.cos(a) * 0.022, math.sin(a) * 0.018, top + 0.028), (0.016, 0.006, 0.034),
                               rot=(math.sin(a) * -0.6, math.cos(a) * 0.6, a), mat=mat, seg=10, r2=0.25))
    ob = vkit.join(parts, name)
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
    return ob, top


def handloom_mat(name, base, line, line2, pitch=0.032, lw=0.16, fade=0.25):
    """Faded handwoven cotton: a check of thick and thin lines in two directions (object x and z), uneven fading, a
    coarse weave bump."""
    m = vkit.cloth_mat(name, base, base, "plain", rough=0.95, sheen=0.06)
    N, L = m.node_tree.nodes, m.node_tree.links
    bsdf = N["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    M_ = lambda op, a, c=None: vkit._math(N, L, op, a, c)
    def ln(x, w):
        return M_("LESS_THAN", M_("FRACT", M_("DIVIDE", x, pitch)), w)
    a = M_("MAXIMUM", ln(sp.outputs["X"], lw), ln(sp.outputs["Z"], lw))
    b2 = M_("MAXIMUM", ln(M_("ADD", sp.outputs["X"], pitch * 0.5), lw * 0.35), ln(M_("ADD", sp.outputs["Z"], pitch * 0.5), lw * 0.35))
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs[7].default_value = vkit.srgb(line)
    L.new(src, c1.inputs[6]); L.new(M_("MULTIPLY", a, 0.8), c1.inputs["Factor"])
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs[7].default_value = vkit.srgb(line2)
    L.new(c1.outputs[2], c2.inputs[6]); L.new(M_("MULTIPLY", b2, 0.7), c2.inputs["Factor"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0; nz.inputs["Detail"].default_value = 2.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    c3 = N.new("ShaderNodeMix"); c3.data_type = "RGBA"; c3.inputs[7].default_value = (0.75, 0.70, 0.62, 1.0)
    L.new(c2.outputs[2], c3.inputs[6]); L.new(M_("MULTIPLY", nz.outputs["Fac"], fade), c3.inputs["Factor"])
    L.new(c3.outputs[2], bsdf.inputs["Base Color"])
    return m


def barakoli(name, r=0.0145, length=0.034):
    """Indian jujube (ber): about 3 cm, round-oval, glossy skin, yellow-green blushing to reddish-brown, a stem dimple."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.22; b.inputs["Specular IOR Level"].default_value = 0.6
    try:
        b.inputs["Coat Weight"].default_value = 0.35; b.inputs["Subsurface Weight"].default_value = 0.08
    except KeyError:
        pass
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 55.0; nz.inputs["Detail"].default_value = 3.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    blush = vkit._math(N, L, "ADD", vkit._math(N, L, "MULTIPLY", sp.outputs["X"], 28.0), vkit._math(N, L, "MULTIPLY", nz.outputs["Fac"], 1.4))
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.55; mr.inputs["From Max"].default_value = 1.15
    L.new(blush, mr.inputs["Value"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = vkit.srgb("#b2b43c"); cm.inputs[7].default_value = vkit.srgb("#8a3b1c")
    L.new(mr.outputs[0], cm.inputs["Factor"]); L.new(cm.outputs[2], b.inputs["Base Color"])
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 900.0
    L.new(tc.outputs["Object"], n2.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08
    L.new(n2.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    body = vkit.prim("sphere", name + "_b", (0, 0, 0), (r, r, length / 2), mat=m, seg=28, rings=18)
    for v in body.data.vertices:                         # a shallow dimple at the stem end
        t = v.co.z / (length / 2)
        if t > 0.75:
            v.co.z -= 0.004 * (t - 0.75) / 0.25
    stem = vkit.prim("cyl", "stem", (0, 0, length / 2 - 0.0035), (0.0012, 0.0012, 0.0025), mat=vkit.plain_mat(name + ".stem", "#4a3420", rough=0.7), seg=8)
    return vkit.join([body, stem], name)


def rope_coil(name, R=0.13, turns=5, r=0.0065):
    m = rope_mat(name + ".rope")
    objs = []
    rnd = random.Random(3)
    for k in range(turns):
        rr = R * (1.0 + rnd.uniform(-0.05, 0.05)); dz = rnd.uniform(-0.01, 0.01); dx = (k - turns / 2) * r * 1.6
        objs.append(vkit.prim("torus", "t%d" % k, (dx, 0, dz), (1, 1, 1), rot=(0, math.radians(90), 0.7 + rnd.uniform(-0.1, 0.1)), mat=m, R=rr, r=r, seg=64, rseg=8))
    return vkit.join(objs, name)


def rope_across(bm, rig, surf, name, zt, n=4, r=0.0065):
    """A coil of rope worn across the body, left shoulder to right hip."""
    B = rig.data.bones
    rx, ry, c = vkit.ring_radius(bm, zt + 0.05)
    shz = max(B["shoulder01.L"].head_local.z, B["clavicle.L"].tail_local.z)
    P1 = V((0.11 * vkit.height(bm) / 1.72, c.y, shz)); P2 = V((-rx * 1.0, c.y, zt - 0.02))
    ax = (P1 - P2).normalized(); pn = V((0, 1, 0)).cross(ax).normalized()
    m = rope_mat(name + ".rope")
    objs = []
    for k in range(n):
        rows, dirs, closed = vkit.band_loop(surf, (P1 + P2) / 2 + pn * ((k - n / 2) * r * 1.7), pn, V((0, -1, 0)), width=(0.0, 0.0001), nu=150, nw=2,
                                            offset=r + 0.003 + (0.004 if k % 2 else 0.0), relax=4, pad=0.07)
        t = vkit.tube_mesh(name + "_%d" % k, [rr[0] for rr in rows], dirs, r, nseg=8, closed=True)
        t.data.materials.append(m); objs.append(t)
    ob = vkit.join(objs, name)
    vkit.copy_weights(ob, bm, rig, k=4)
    return ob


def sword(name, gold, grip_mat, iron):
    """Straight sword (khanda) in a gold scabbard; built along -Z from the pommel at the origin."""
    L = 0.66
    parts = [vkit.prim("sphere", "pommel", (0, 0, 0.0), (0.040, 0.040, 0.012), mat=gold, seg=24, rings=10),
             vkit.prim("cyl", "spike", (0, 0, 0.034), (0.007, 0.007, 0.026), mat=gold, seg=10, r2=0.1),
             vkit.prim("cyl", "grip", (0, 0, -0.062), (0.019, 0.019, 0.052), mat=grip_mat, seg=14),
             vkit.prim("sphere", "g1", (0, 0, -0.012), (0.025, 0.025, 0.013), mat=gold, seg=18, rings=8),
             vkit.prim("sphere", "g2", (0, 0, -0.112), (0.025, 0.025, 0.013), mat=gold, seg=18, rings=8),
             vkit.prim("cube", "guard", (0, 0, -0.128), (0.075, 0.022, 0.012), mat=gold, bevel=0.004, smooth=False),
             vkit.prim("sphere", "gq1", (0.076, 0, -0.128), (0.014, 0.014, 0.014), mat=gold, seg=14, rings=8),
             vkit.prim("sphere", "gq2", (-0.076, 0, -0.128), (0.014, 0.014, 0.014), mat=gold, seg=14, rings=8)]
    prof_w = lambda t: 0.040 * (1.0 - 0.22 * t)
    rows = []
    nz = 24
    for k in range(nz + 1):
        t = k / nz
        z = -0.135 - L * t
        w = prof_w(t); d = 0.017
        rows.append([V((w * math.cos(a), d * math.sin(a), z)) for a in [2 * math.pi * j / 16 for j in range(16)]])
    cols = [[rows[k][j] for k in range(nz + 1)] for j in range(16)]
    sc = vkit.grid_mesh(name + "_sc", cols, closed=True)
    sc.data.materials.append(gold)
    parts.append(sc)
    for z, h in ((-0.15, 0.03), (-0.135 - L * 0.5, 0.012), (-0.135 - L + 0.04, 0.05)):
        parts.append(vkit.prim("cyl", "band", (0, 0, z), (0.046, 0.021, h / 2), mat=gold, seg=16))
    parts.append(vkit.prim("sphere", "chape", (0, 0, -0.135 - L), (0.032, 0.017, 0.026), mat=gold, seg=16, rings=8))
    return vkit.join(parts, name)


# ================================================================ shared: dhoti men
def dhoti_man(name, spec, dhoti, hem_z, border, pleat=(-90.0, 24.0, 7, 0.026), folds=(8, 0.026), taper=0.22, tuck=0.0, gap=0.014,
              edge_border=0.032, band_w=0.05, silk=False, pitch=0.028):
    bm, rig = vkit.make_human(spec)
    vkit.add_expressions2(bm, "asian")
    H = vkit.height(bm)
    mat = vkit.border_mat(name + ".dhoti", dhoti[0], dhoti[1], "plain", band=border[0], line=border[1], motif=border[2], pitch=pitch)
    if silk:
        silk_mat(mat)
    zt = H * 0.598
    vkit.crease_shade(mat, 0.55, tint=(0.50, 0.48, 0.47))
    if callable(hem_z):
        hem_z = hem_z(rig)
    full = (zt - hem_z) / zt
    vkit.wrap(bm, rig, name + ".dhoti", zt, hem_z, mat, edge=-128.0, border=band_w, edge_border=edge_border, pleat=pleat, folds=folds, taper=taper,
              tuck=tuck, gap=gap, valley=(0.034 * min(1.0, full * 1.4), 30.0))
    return bm, rig, H, zt


def calf(rig, f=0.5):
    B = rig.data.bones
    return B["lowerleg01.L"].head_local.z * (1 - f) + B["foot.L"].head_local.z * f


def dhoti_obj(rig, name):
    return bpy.data.objects[name + ".dhoti"]


# ================================================================ 1. Dharmapada (lead, 12)
def dharmapada():
    name = "Dharmapada"
    spec = {"name": name, "sex": "male", "age": 0.19, "weight": 0.36, "muscle": 0.42, "height": 0.56, "hair": "ponytail01",
            "haircol": "#ffffff", "browcol": "#120d0a", "brows": "eyebrow009", "skin": "young_asian_male",
            "tint": (0.66, 0.46, 0.33), "race": IND, "face_seed": 211, "face_amount": 0.45,
            "targets": [("head", "head-round", 0.35), ("eyes", "l-eye-scale-incr", 0.35), ("eyes", "r-eye-scale-incr", 0.35),
                        ("nose", "nose-scale-vert-decr", 0.25), ("nose", "nose-scale-horiz-decr", 0.15), ("chin", "chin-prominent-decr", 0.2),
                        ("cheek", "l-cheek-volume-incr", 0.25), ("cheek", "r-cheek-volume-incr", 0.25), ("mouth", "mouth-scale-horiz-decr", 0.15)]}
    bm, rig = vkit.make_human(spec)
    vkit.add_expressions2(bm, "asian")
    eyes = vkit.child(bm, "high-poly")
    vkit.eye_tone(eyes, grey=0.0, value=1.0)
    H = vkit.height(bm); B = rig.data.bones
    zt = H * 0.60
    # knee-length off-white cotton dhoti with a red woven border
    mat = vkit.border_mat(name + ".dhoti", "#f3efe2", "#e7e1cf", "plain", band="#b3122e", line="#e2b23a", motif="#f3efe2", pitch=0.022)
    vkit.crease_shade(mat, 0.55, tint=(0.50, 0.48, 0.47))
    knee = B["lowerleg01.L"].head_local.z
    dh = vkit.wrap(bm, rig, name + ".dhoti", zt, knee - 0.02, mat, edge=-128.0, border=0.032, edge_border=0.024, pleat=(-90.0, 22.0, 6, 0.019), taper=0.12,
                   nrings=26, gap=0.013, top_gap=0.005, folds=(8, 0.020), tuck=0.035, valley=(0.022, 30.0))
    surf = vkit.Surf(bm, extra=[dh])
    # long hair drawn back to a small knot at the back of the head
    tied_hair(bm, rig, name, "#0c0908", "#2e2520", knot_dz=0.004, bun=(0.031, 0.026, 0.029))
    # sacred thread, a short string of dark beads, a copper armlet on the left upper arm
    sacred_thread(bm, rig, surf, name + ".thread", zt, radius=0.0019)
    neck_beads(bm, rig, surf, name + ".beads", vkit.plain_mat(name + ".beadm", "#2a1a12", rough=0.3, bump=0.3, bump_scale=900), radius=0.0040, drop=0.030)
    armlet(bm, rig, vkit.Surf(bm), name + ".armlet", +1, vkit.metal_mat(name + ".copper", "#b5653a", 0.32), frac=0.40, width=0.014, offset=0.0025,
           rims=0.0014, gem=None)
    # saffron gamchha: rolled round the waist, knotted at the front, its end up over the left shoulder
    safc = vkit.check_mat(name + ".cloth", "#e3901f", "#b4421a", "#8f2a12", pitch=0.024, lw=0.09)
    saf = vkit.cloth_mat(name + ".cloth_roll", "#df8b1d", "#c97519", "plain", rough=0.9, sheen=0.12)
    vkit.crease_shade(saf, 0.45)
    shoulder_cloth(bm, rig, surf, name + ".cloth_end", +1, safc, zt - 0.02, width=0.070, front=0.0, back=0.22, inset=0.040, thick=0.0025, folds=2)
    twisted_band(bm, rig, surf, name + ".cloth_waist", zt - 0.012, saf, width=0.024, twists=26, amp=0.0026, crown=0.0022, offset=0.003)
    waist_knot(bm, rig, surf, name + ".cloth_knot", zt - 0.016, 0.060 * H / 1.4, saf, ends=1, tail=0.075, tail_w=0.026)
    # travel bundle (blue-grey cotton) hanging from the left hand by its knot
    import sheetlib
    sheetlib.POSE[name](rig)
    bmat = handloom_mat(name + ".bundle_cloth", "#a8503a", "#c99a4e", "#6e2a1c")
    bun_ob, top = cloth_bundle(name + ".bundle", bmat, R=0.105)
    s = ".L"
    grip = (poses.head_of(rig, "finger3-2" + s) + poses.head_of(rig, "finger3-1" + s)) / 2 + poses.palm_normal(rig, "L") * 0.016
    bone_parent(bun_ob, rig, "wrist.L", Matrix.Translation(grip + V((0, 0, -top - 0.006))))
    # barakoli (Indian jujube) resting in the cupped right palm
    fr = barakoli(name + ".fruit")
    s = ".R"
    c = (poses.head_of(rig, "finger3-1" + s) * 0.55 + poses.head_of(rig, "wrist" + s) * 0.45) + poses.palm_normal(rig, "R") * 0.024
    bone_parent(fr, rig, "wrist.R", frame_z(V((0.15, -0.2, 1.0)), V((1, 0, 0)), c))
    return finish(rig, name)


# ================================================================ 2. Bisu Maharana (father, master builder)
def bisu():
    name = "Bisu"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.64, "weight": 0.62, "muscle": 0.72, "height": 0.44, "hair": "ponytail01",
                                      "haircol": "#ffffff", "browcol": "#16120f", "brows": "eyebrow004", "skin": "middleage_asian_male",
                                      "tint": (0.55, 0.38, 0.27), "race": IND2, "face_seed": 233,
                                      "targets": [("head", "head-square", 0.35), ("neck", "neck-scale-horiz-incr", 0.3)]},
                               ("#f2eee2", "#e6e0cd"), 0.075, ("#6b1022", "#d1a33a", "#f2eee2"), band_w=0.055)
    vkit.blend_skin(bm, "old_asian_male", 0.25)
    B = rig.data.bones
    tied_hair(bm, rig, name, "#0e0b09", "#6b6660", bun=(0.037, 0.030, 0.035))
    fuzzy_mustache(bm, rig, name + ".mustache", "#1d1916", "#77716a", light_share=0.25, width=0.037, full=1.0, droop=0.006, tip_up=0.0, bushy=True)
    beard(bm, rig, name + ".beard", "#110e0c", "#6f6a63", chin=0.0045, cheek=0.0024, cheek_top=-0.036, strands=2600, strand_len=0.009,
          light_share=0.25, below=0.002, shell_light="#3a3530")
    surf = vkit.Surf(bm, extra=[dhoti_obj(rig, name)])
    sacred_thread(bm, rig, surf, name + ".thread", zt)
    rud = vkit.plain_mat(name + ".rudraksha", "#5a3018", rough=0.55, bump=1.2, bump_scale=2200)
    maroon = vkit.cloth_mat(name + ".cloth", "#7a1526", "#6a1020", "plain", rough=0.88, sheen=0.12)
    shoulder_cloth(bm, rig, surf, name + ".cloth", +1, maroon, zt, width=0.090, front=0.06, back=0.34, inset=0.030, thick=0.0035)
    pts, dirs = hang_loop(bm, rig, surf, B["neck01"].head_local.z - 0.21 * H / 1.72, offset=0.0055, lift=0.0055)
    bd = vkit.beads(name + ".rudraksha_mala", pts, 0.0058, rud, spacing=0.0122)
    vkit.copy_weights(bd, bm, rig, k=3)
    import sheetlib
    sheetlib.POSE[name](rig)
    # palm-leaf manuscript lying on the left palm, along the forearm
    bk = palm_leaf_book(name + ".manuscript")
    s = ".L"
    c = (poses.head_of(rig, "finger3-1" + s) + poses.head_of(rig, "wrist" + s)) / 2 + poses.palm_normal(rig, "L") * 0.032
    along = (poses.head_of(rig, "finger3-1" + s) - poses.head_of(rig, "wrist" + s)).normalized()
    nrm = poses.palm_normal(rig, "L")
    M = frame_z(nrm, along, c - along * 0.03)
    bone_parent(bk, rig, "wrist.L", M)
    # plumb bob hanging from the right fist
    pb = plumb_bob(name + ".plumb")
    s = ".R"
    grip = (poses.head_of(rig, "finger3-2" + s) + poses.head_of(rig, "finger3-1" + s)) / 2 + poses.palm_normal(rig, "R") * 0.016
    bone_parent(pb, rig, "wrist.R", Matrix.Translation(grip))
    return finish(rig, name)


# ================================================================ 3. King Narasimhadeva I
def king():
    name = "King"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.62, "weight": 0.52, "muscle": 0.62, "height": 0.54, "hair": "ponytail01",
                                      "haircol": "#ffffff", "browcol": "#0e0a08", "brows": "eyebrow006", "skin": "young_asian_male",
                                      "tint": (0.68, 0.49, 0.36), "race": IND, "face_seed": 251,
                                      "targets": [("chin", "chin-prominent-incr", 0.25), ("nose", "nose-hump-incr", 0.25)]},
                               ("#8a0f1c", "#a3182a"), 0.05, ("#d9a93a", "#f3cf6a", "#8a0f1c"), band_w=0.10, edge_border=0.06, silk=True,
                               pleat=(-90.0, 26.0, 9, 0.026), folds=(13, 0.011), pitch=0.034)
    B = rig.data.bones
    hair, _ = tied_hair(bm, rig, name, "#0b0807", "#2c2420", knot_dz=-0.030, bun=(0.040, 0.031, 0.037))
    fuzzy_mustache(bm, rig, name + ".mustache", "#120e0c", "#3a322c", light_share=0.1, count=420, length=0.0055, width=0.038, full=1.0, droop=0.004, tip_up=0.007)
    gold = gold_mat(name + ".gold")
    red = gem_mat(name + ".ruby", "#a3081c"); green = gem_mat(name + ".emerald", "#0d6a3a"); pearl = vkit.plain_mat(name + ".pearl", "#f1ece0", rough=0.25, spec=0.6)
    mukuta(bm, rig, hair, name + ".crown", gold, red, green, pearl)
    earrings(bm, rig, name + ".earrings", gold, gem=red)
    dh = dhoti_obj(rig, name)
    surf = vkit.Surf(bm, extra=[dh])
    # gold waist sash with hanging ends, sword at the left hip
    sash = vkit.cloth_mat(name + ".sash_cloth", "#c99a2e", "#e2b64c", "stripes", scale=160.0, rough=0.36, sheen=0.2)
    sash.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.55
    vkit.crease_shade(sash, 0.4)
    twisted_band(bm, rig, surf, name + ".sash_cloth", zt - 0.01, sash, width=0.040, twists=34, amp=0.003, crown=0.0028, offset=0.004)
    waist_knot(bm, rig, surf, name + ".sash_knot", zt - 0.016, 0.0, sash, tail=0.30, tail_w=0.040)
    # saffron silk uttariya over both shoulders, ends hanging in front
    saf = vkit.border_mat(name + ".cloth", "#dd7410", "#e8861c", "plain", band="#d9a93a", line="#8a0f1c", motif="#f3cf6a", pitch=0.026)
    silk_mat(saf, rough=0.5, sheen=0.3)
    vkit.crease_shade(saf, 0.35)
    neck = B["neck01"].head_local
    silk_drape(bm, rig, surf, name + ".cloth", zt, saf)
    # three gold necklaces: a beaded collar, a chain with a ruby pendant, a long bead string
    neck_beads(bm, rig, surf, name + ".necklace1", gold, radius=0.0042, drop=0.032)
    for k, (fz, rad) in enumerate(((0.13, 0.0024), (0.21, 0.0034))):
        pts, dirs = hang_loop(bm, rig, surf, neck.z - fz * H / 1.72, offset=0.002 + rad, lift=0.002 + rad)
        if k == 0:
            ch = vkit.tube_mesh(name + ".necklace2", pts, dirs, rad, nseg=8, closed=True); ch.data.materials.append(gold)
            low = min(range(len(pts)), key=lambda i: pts[i].z)
            p = pts[low] + dirs[low] * 0.004
            pend = vkit.join([vkit.prim("sphere", "pd", p + V((0, -0.004, -0.014)), (0.011, 0.006, 0.014), mat=gold, seg=16, rings=10),
                              vkit.prim("sphere", "pg", p + V((0, -0.0095, -0.014)), (0.0075, 0.004, 0.0095), mat=red, seg=16, rings=10)], name + ".pendant")
            vkit.copy_weights(ch, bm, rig, k=3); vkit.copy_weights(pend, bm, rig, k=3, rigid_at=p)
        else:
            bd = vkit.beads(name + ".necklace3", pts, rad, gold, spacing=rad * 2.3)
            vkit.copy_weights(bd, bm, rig, k=3)
    # armlets with rubies, two gold bangles on each wrist
    s2 = vkit.Surf(bm)
    for side in (1, -1):
        armlet(bm, rig, s2, name + ".armlet%s" % ("L" if side > 0 else "R"), side, gold, frac=0.40, width=0.026, offset=0.003, gem=red)
        wrist_rings(bm, rig, s2, name + ".bangles%s" % ("L" if side > 0 else "R"), side, gold, n=2, radius=0.0026, offset=0.0045)
    # sword in its scabbard at the left hip, hung from the sash
    rx, ry, c = vkit.ring_radius(bm, zt - 0.08)
    grip_m = vkit.plain_mat(name + ".grip", "#5a0d16", rough=0.6, bump=0.4, bump_scale=600)
    sw = sword(name + ".sword", gold, grip_m, iron_mat(name + ".iron"))
    top = V((rx + 0.022, c.y - 0.095, zt + 0.07))
    rig["sword_hilt"] = tuple(top)                    # sheetlib.king rests the right hand on it
    d = V((0.07, 0.75, -1.0)).normalized()
    M = frame_z(-d, V((0, -1, 0)), top)
    sw.data.transform(M); sw.data.update()
    vkit.copy_weights(sw, bm, rig, k=6, rigid_at=(rx * 0.9, c.y, zt - 0.05), drop=lambda b: b.startswith(("upperleg", "lowerleg", "foot")))
    import sheetlib
    sheetlib.POSE[name](rig)
    return finish(rig, name)


# ================================================================ 4. Elder sculptor
def elder():
    name = "Elder"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.86, "weight": 0.30, "muscle": 0.40, "height": 0.40, "hair": "ponytail01",
                                      "haircol": "#ffffff", "browcol": "#d8d4cc", "brows": "eyebrow011", "skin": "old_asian_male",
                                      "tint": (0.58, 0.44, 0.36), "race": IND3, "face_seed": 277, "face_amount": 1.1,
                                      "targets": [("head", "head-age-incr", 0.4), ("cheek", "l-cheek-bones-incr", 0.4), ("cheek", "r-cheek-bones-incr", 0.4)]},
                               ("#efebdf", "#e2dbc8"), lambda r: calf(r, 0.55), ("#4d4a42", "#efebdf", "#efebdf"), band_w=0.03, pleat=(-90.0, 22.0, 6, 0.020))
    tied_hair(bm, rig, name, "#8d8880", "#e9e6df", knot_dz=0.016, bun=(0.034, 0.028, 0.031))
    fuzzy_mustache(bm, rig, name + ".mustache", "#a69e90", "#ddd6c8", light_share=0.6, width=0.039, full=1.0, droop=0.009, tip_up=0.0, bushy=True,
                   length=0.010)
    beard(bm, rig, name + ".beard", "#a69e90", "#ddd6c8", chin=0.009, cheek=0.0028, cheek_top=-0.032, strands=2400, strand_len=0.032,
          light_share=0.6, below=0.012, shell_light="#c7bfb1",
          strand_kw=dict(down=1.6, out=0.3, kink_amp=0.035, rough=0.035, clump=0.6, clump_shape=0.3, children=8, radius=0.00016))
    surf = vkit.Surf(bm, extra=[dhoti_obj(rig, name)])
    chk = vkit.check_mat(name + ".cloth", "#b4574a", "#e8dccb", "#7d2f27", pitch=0.026, lw=0.14)
    shoulder_cloth(bm, rig, surf, name + ".cloth", -1, chk, zt, width=0.078, front=0.14, back=0.30)
    import sheetlib
    sheetlib.POSE[name](rig)
    tool_place(chisel(name + ".chisel"), rig, "L", along=0.01)
    tool_place(mallet(name + ".mallet"), rig, "R", along=0.0)
    return finish(rig, name)


# ================================================================ 5. Royal guards
def guard(name, turb, turb2, dhoti, border, band_col, seed, age, tint, hcol="#0d0a08", stache=True):
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": age, "weight": 0.48, "muscle": 0.85, "height": 0.58, "hair": "short02",
                                      "haircol": hcol, "brows": "eyebrow001", "skin": "young_asian_male", "tint": tint, "race": IND2, "face_seed": seed},
                               dhoti, lambda r: r.data.bones["lowerleg01.L"].head_local.z + 0.01, border, band_w=0.03, pleat=(-90.0, 18.0, 5, 0.016),
                               folds=(8, 0.016), taper=0.3, gap=0.010, tuck=0.14, edge_border=0.026)
    # kachha: knee length, the back of the hem pulled up between the legs (tuck)
    B = rig.data.bones
    dh = dhoti_obj(rig, name)
    hair = vkit.part(rig, "short02")
    if stache:
        fuzzy_mustache(bm, rig, name + ".mustache", "#14100d", "#3a322c", light_share=0.1, count=420, length=0.0055, width=0.036, full=1.0, droop=0.006, tip_up=0.004, bushy=True)
    tm = vkit.cloth_mat(name + ".turban", turb, turb2, "plain", rough=0.86, sheen=0.18)
    vkit.crease_shade(tm, 0.5)
    turban(bm, rig, hair, name + ".turban", tm, layers=4, r=0.0125)
    surf = vkit.Surf(bm, extra=[dh])
    bmat = vkit.cloth_mat(name + ".cloth", band_col, band_col, "plain", rough=0.88, sheen=0.12)
    vkit.crease_shade(bmat, 0.35)
    cross_band(bm, rig, surf, name + ".cloth_band", zt, bmat, width=0.048)
    twisted_band(bm, rig, surf, name + ".cloth_waist", zt - 0.01, bmat, width=0.040, twists=32, amp=0.004, crown=0.005, offset=0.005)
    waist_knot(bm, rig, surf, name + ".cloth_knot", zt - 0.016, 0.08 * H / 1.72, bmat, tail=0.16, tail_w=0.032)
    brass = vkit.metal_mat(name + ".brass", "#c9972e", 0.3)
    armlet(bm, rig, vkit.Surf(bm), name + ".armlet", -1, brass, frac=0.40, width=0.020, offset=0.003, gem=None)
    import sheetlib
    sheetlib.POSE[name](rig)
    s = ".R"
    grip = (poses.head_of(rig, "finger3-2" + s) + poses.head_of(rig, "finger3-1" + s)) / 2 + poses.palm_normal(rig, "R") * 0.018
    sp = spear(name + ".spear", length=2.1, grip_h=grip.z - 0.005)
    bone_parent(sp, rig, "wrist.R", Matrix.Translation(grip))
    # shield on the outside of the left forearm, facing out and forward
    sh = shield(name + ".shield")
    a = poses.head_of(rig, "lowerarm01.L"); b = poses.head_of(rig, "wrist.L")
    mid = a.lerp(b, 0.55)
    out = V((1.0, -0.35, 0.10)).normalized()
    M = frame_z(out, V((0, 0, 1)), mid + out * 0.072)
    bone_parent(sh, rig, "lowerarm01.L", M)
    return finish(rig, name)


def guard1():
    return guard("Guard1", "#b3161f", "#8f0f18", ("#efe9d8", "#e1d9c2"), ("#8f0f18", "#d9a92e", "#d9a92e"), "#9c1a20", 301, 0.50, (0.58, 0.40, 0.29))


def guard2():
    return guard("Guard2", "#e48a14", "#c86e0e", ("#e9dcbc", "#dccb9f"), ("#2c4f7a", "#e3b23c", "#e3b23c"), "#2c4f7a", 323, 0.56, (0.63, 0.45, 0.32),
                 stache=True)


# ================================================================ 6. Sculptors (extras)
def artisan1():
    name = "Artisan1"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.43, "weight": 0.40, "muscle": 0.66, "height": 0.48, "hair": "ponytail01",
                                      "haircol": "#ffffff", "browcol": "#120d0a", "brows": "eyebrow003", "skin": "young_asian_male",
                                      "tint": (0.62, 0.44, 0.31), "race": IND, "face_seed": 341},
                               ("#f0eadb", "#e3dbc6"), 0.30, ("#c7741c", "#5a2a12", "#f0eadb"), band_w=0.035, tuck=0.06)
    tied_hair(bm, rig, name, "#0d0a08", "#2f2620")
    surf = vkit.Surf(bm, extra=[dhoti_obj(rig, name)])
    chk = vkit.check_mat(name + ".cloth", "#c8352b", "#f1e6d0", "#f1e6d0", pitch=0.030, lw=0.12)
    shoulder_cloth(bm, rig, surf, name + ".cloth", +1, chk, zt, width=0.072, front=0.12, back=0.28)
    import sheetlib
    sheetlib.POSE[name](rig)
    tool_place(chisel(name + ".chisel"), rig, "L", along=0.01)
    tool_place(mallet(name + ".mallet", head_r=0.038, head_l=0.12), rig, "R")
    return finish(rig, name)


def artisan2():
    name = "Artisan2"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.66, "weight": 0.50, "muscle": 0.6, "height": 0.42, "hair": "ponytail01",
                                      "haircol": "#ffffff", "browcol": "#15100c", "brows": "eyebrow005", "skin": "middleage_asian_male",
                                      "tint": (0.57, 0.40, 0.29), "race": IND2, "face_seed": 363},
                               ("#d9a75a", "#c99547"), 0.20, ("#5a2e14", "#e8cf8a", "#e8cf8a"), band_w=0.04, tuck=0.05)
    hair, _ = tied_hair(bm, rig, name, "#0f0c0a", "#4a423b", bun=None)
    fuzzy_mustache(bm, rig, name + ".mustache", "#1c1612", "#4a423b", light_share=0.12, count=380, length=0.0055, width=0.034, full=0.9, droop=0.007, tip_up=0.0)
    wrap_m = vkit.check_mat(name + ".cloth", "#efe6d2", "#b8352a", "#b8352a", pitch=0.034, lw=0.10)
    vkit.crease_shade(wrap_m, 0.35)
    head_wrap(bm, rig, hair, name + ".cloth_head", wrap_m, rise=0.034, r=0.012, back_drop=0.03)
    import sheetlib
    sheetlib.POSE[name](rig)
    rc = rope_coil(name + ".rope", R=0.14, turns=5)
    s = ".R"
    grip = (poses.head_of(rig, "finger3-2" + s) + poses.head_of(rig, "finger3-1" + s)) / 2 + poses.palm_normal(rig, "R") * 0.016
    bone_parent(rc, rig, "wrist.R", Matrix.Translation(grip + V((0, 0, -0.14 + 0.004))))
    return finish(rig, name)


def artisan3():
    name = "Artisan3"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.58, "weight": 1.0, "muscle": 0.45, "height": 0.44, "hair": "ponytail01",
                                      "haircol": "#ffffff", "browcol": "#0f0b09", "brows": "eyebrow007", "skin": "young_asian_male",
                                      "tint": (0.60, 0.42, 0.30), "race": IND3, "face_seed": 389, "targets": [("neck", "neck-double-incr", 0.5), ("stomach", "stomach-pregnant-incr", 0.45),
                                                                                         ("torso", "measure-waist-circ-incr", 0.5), ("head", "head-fat-incr", 0.4)]},
                               ("#efe9da", "#e2dac6"), 0.24, ("#2a6a3a", "#d9a92e", "#efe9da"), band_w=0.04, tuck=0.05)
    hair, _ = tied_hair(bm, rig, name, "#0d0a08", "#2f2620", bun=None)
    fuzzy_mustache(bm, rig, name + ".mustache", "#15110e", "#3a322c", light_share=0.1, count=400, length=0.0055, width=0.035, full=1.0, droop=0.005, tip_up=0.003)
    wrap_m = vkit.check_mat(name + ".cloth", "#d48f2c", "#7a3a12", "#5a2a0e", pitch=0.030, lw=0.10)
    vkit.crease_shade(wrap_m, 0.35)
    head_wrap(bm, rig, hair, name + ".cloth_head", wrap_m, rise=0.036, r=0.013, back_drop=0.032)
    surf = vkit.Surf(bm, extra=[dhoti_obj(rig, name)])
    rope_across(bm, rig, surf, name + ".rope", zt)
    import sheetlib
    sheetlib.POSE[name](rig)
    return finish(rig, name)


def artisan4():
    name = "Artisan4"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.80, "weight": 0.34, "muscle": 0.45, "height": 0.40, "hair": "ponytail01",
                                      "haircol": "#ffffff", "browcol": "#9a958d", "brows": "eyebrow010", "skin": "old_asian_male",
                                      "tint": (0.56, 0.43, 0.36), "race": IND2, "face_seed": 411},
                               ("#ebe4d2", "#ddd4bd"), 0.16, ("#2a4f8a", "#e9e2cf", "#e9e2cf"), band_w=0.03, tuck=0.05)
    tied_hair(bm, rig, name, "#3e3a35", "#c9c4bb", bun=(0.032, 0.027, 0.030))
    fuzzy_mustache(bm, rig, name + ".mustache", "#a9a398", "#dedbd4", light_share=0.6, count=400, length=0.006, width=0.035, full=0.9, droop=0.008, tip_up=0.0)
    surf = vkit.Surf(bm, extra=[dhoti_obj(rig, name)])
    chk = vkit.check_mat(name + ".cloth", "#3f7d4a", "#efe4cc", "#efe4cc", pitch=0.028, lw=0.12)
    shoulder_cloth(bm, rig, surf, name + ".cloth", -1, chk, zt, width=0.070, front=0.10, back=0.30)
    import sheetlib
    sheetlib.POSE[name](rig)
    tool_place(mallet(name + ".mallet", head_r=0.044, head_l=0.14), rig, "R")
    return finish(rig, name)


BUILDERS = {"Dharmapada": dharmapada, "Bisu": bisu, "King": king, "Elder": elder, "Guard1": guard1, "Guard2": guard2,
            "Artisan1": artisan1, "Artisan2": artisan2, "Artisan3": artisan3, "Artisan4": artisan4}

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv and not argv[0].startswith("--") else os.path.join(HERE, "out", "chars.blend")
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else list(BUILDERS)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    T0 = time.time()
    for nm in only:
        t = time.time()
        BUILDERS[nm]()
        print("BUILT", nm, "%.1f s" % (time.time() - t))
    for nm, rig in BUILT:
        poses.reset(rig)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("DONE", OUT, [n for n, _ in BUILT], "total %.1f s" % (time.time() - T0))
