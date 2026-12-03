"""Puri Jagannath temple from the user's Meshy GLB, plus the lime-plaster shell on the main tower (vimana).

Axes: X east (Lion Gate side), Y north, Z up. Ground z = 0. The sea lies to the south (-Y) as at Puri.
Model facts from meshy/probe.py: ground z -0.8006 (model units), vimana axis at model (x -0.0775, y 0.650),
Lion Gate at model y -0.95, flag tip z 0.80. Model -Y is turned to world +X (east).
"""
import math, os, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

GLB = os.path.expanduser("~/puri-jagannath-short/meshy/user_temple.glb")
S = 42.0                      # MINE: chakra top (model z ~0.74) -> ~64.6 m above ground, "about 65 m" (R, to confirm)
G0 = -0.8006                  # model ground
AX_M = (-0.0775, 0.650)       # model xy of the vimana axis


def m2w(mx, my, mz=G0):
    """model -> world (after +90 deg turn about Z, scale S, ground to 0)."""
    return Vector((-my * S, mx * S, (mz - G0) * S))


VIM = m2w(*AX_M)              # world xy of the vimana axis (z 0)
# vimana radius profile (model z, model r95) from probe.py -> world (z, r)
_PROF_M = [(-0.75, .389), (-0.60, .383), (-0.45, .355), (-0.30, .333), (-0.15, .367), (0.0, .365), (0.05, .26), (0.15, .243),
           (0.25, .219), (0.30, .186), (0.40, .204), (0.45, .154), (0.50, .125), (0.55, .089), (0.60, .067), (0.65, .048)]
PROF = [((z - G0) * S, r * S) for z, r in _PROF_M]
TOP_Z = (0.80 - G0) * S       # flag tip
CHAKRA_Z = (0.74 - G0) * S


def vim_radius(z):
    zs = [p[0] for p in PROF]; rs = [p[1] for p in PROF]
    return float(np.interp(z, zs, rs))


def import_temple(col):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB)
    new = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in new if o.type == "MESH"][0]
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    for o in new:
        for cc in list(o.users_collection):
            cc.objects.unlink(o)
    col.objects.link(ob)
    for o in new:
        if o is not ob:
            bpy.data.objects.remove(o)
    ob.name = "T Temple"
    M = Matrix.Translation((0, 0, -G0 * S)) @ Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Scale(S, 4) @ mw
    ob.parent = None
    ob.matrix_world = Matrix.Identity(4)
    ob.data.transform(M)
    ob.data.update()
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def vimana_faces(me, z_min=3.0, margin=1.2):
    """Indices of faces that belong to the main tower's outer skin (for the plaster shell)."""
    n = len(me.polygons)
    cen = np.empty(n * 3); me.polygons.foreach_get("center", cen); cen = cen.reshape(-1, 3)
    nor = np.empty(n * 3); me.polygons.foreach_get("normal", nor); nor = nor.reshape(-1, 3)
    d = np.hypot(cen[:, 0] - VIM.x, cen[:, 1] - VIM.y)
    zs = np.array([p[0] for p in PROF]); rs = np.array([p[1] for p in PROF])
    R = np.interp(cen[:, 2], zs, rs)
    sel = (d < R + margin) & (cen[:, 2] > z_min) & (cen[:, 2] < CHAKRA_Z - 9.0)
    # outward-facing only (skip roofs of the halls tucked against it, and inward faces)
    radial = np.stack([cen[:, 0] - VIM.x, cen[:, 1] - VIM.y], 1) / np.maximum(d[:, None], 1e-3)
    outward = (nor[:, 0] * radial[:, 0] + nor[:, 1] * radial[:, 1]) > -0.2
    return np.nonzero(sel & outward)[0]


def plaster_shell(temple, col, mat, voxel=0.32, push=0.32, smooth=10):
    """Copy the tower's skin, voxel-remesh and smooth it (lime plaster fills the carving), push it out a little."""
    me = temple.data
    idx = set(vimana_faces(me).tolist())
    bm = bmesh.new(); bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    drop = [f for f in bm.faces if f.index not in idx]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    sme = bpy.data.meshes.new("T Plaster Shell")
    bm.to_mesh(sme); bm.free()
    sh = bpy.data.objects.new("T Plaster Shell", sme)
    col.objects.link(sh)
    rm = sh.modifiers.new("remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = voxel; rm.use_smooth_shade = True
    sm = sh.modifiers.new("smooth", "SMOOTH"); sm.factor = 0.6; sm.iterations = smooth
    dp = sh.modifiers.new("push", "DISPLACE"); dp.strength = push; dp.mid_level = 0.0; dp.direction = "NORMAL"
    bpy.context.view_layer.objects.active = sh
    for m in list(sh.modifiers):
        with bpy.context.temp_override(object=sh, active_object=sh):
            bpy.ops.object.modifier_apply(modifier=m.name)
    sme.materials.append(mat)
    for p in sme.polygons:
        p.use_smooth = True
    print("SHELL faces", len(sme.polygons), "from", len(idx))
    return sh


def plaster_material(name, ctl, tex_diff=None, tint=(0.93, 0.90, 0.84)):
    """Lime plaster that disappears above the reveal front ctl['front'] (world z), with a ragged, darker broken edge.
    Alpha is dithered (EEVEE): 1 where z < front + noise, else 0."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 0.35; tex.inputs["Detail"].default_value = 8
    tex.inputs["Roughness"].default_value = 0.65
    nt.links.new(geo.outputs["Position"], tex.inputs["Vector"])
    fine = nt.nodes.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 4.0; fine.inputs["Detail"].default_value = 10
    nt.links.new(geo.outputs["Position"], fine.inputs["Vector"])
    # front value from driver
    fv = nt.nodes.new("ShaderNodeValue"); fv.name = "front"; fv.label = "front"
    d = fv.outputs[0].driver_add("default_value")
    var = d.driver.variables.new(); var.name = "f"; var.type = "SINGLE_PROP"
    var.targets[0].id_type = "OBJECT"; var.targets[0].id = ctl; var.targets[0].data_path = '["front"]'
    d.driver.expression = "f"
    # edge = front + (noise-0.5)*3 m ; alpha = z < edge
    def math(op, a, b=None, clamp=False):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    jag = math("ADD", math("MULTIPLY", math("SUBTRACT", tex.outputs["Fac"], 0.5), 6.0), math("MULTIPLY", math("SUBTRACT", fine.outputs["Fac"], 0.5), 1.2))
    edge = math("ADD", fv.outputs[0], jag)
    dz = math("SUBTRACT", edge, sep.outputs[2])             # >0 below the edge (plaster kept)
    alpha = math("GREATER_THAN", dz, 0.0)
    nt.links.new(alpha, p.inputs["Alpha"])
    # colour: plaster, grimy streaks lower down, darker raw band right at the broken edge
    base = nt.nodes.new("ShaderNodeRGB"); base.outputs[0].default_value = (*tint, 1)
    col = base.outputs[0]
    if tex_diff:
        ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(tex_diff, check_existing=True)
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.25, 0.25, 0.25)
        tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        ti.projection = "BOX"; ti.projection_blend = 0.3
        nt.links.new(mp.outputs[0], ti.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 0.55
        nt.links.new(col, mx.inputs[6]); nt.links.new(ti.outputs["Color"], mx.inputs[7])
        col = mx.outputs[2]
    streak = nt.nodes.new("ShaderNodeTexNoise"); streak.inputs["Scale"].default_value = 1.0; streak.inputs["Detail"].default_value = 6
    mp2 = nt.nodes.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (1.4, 1.4, 0.08)
    nt.links.new(geo.outputs["Position"], mp2.inputs["Vector"]); nt.links.new(mp2.outputs[0], streak.inputs["Vector"])
    grime = nt.nodes.new("ShaderNodeValToRGB")
    grime.color_ramp.elements[0].position = 0.35; grime.color_ramp.elements[0].color = (0.62, 0.58, 0.52, 1)
    grime.color_ramp.elements[1].position = 0.7; grime.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(streak.outputs["Fac"], grime.inputs[0])
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.blend_type = "MULTIPLY"; mx2.inputs[0].default_value = 0.45
    nt.links.new(col, mx2.inputs[6]); nt.links.new(grime.outputs[0], mx2.inputs[7])
    col = mx2.outputs[2]
    band = math("LESS_THAN", dz, 0.9)                         # fresh broken edge: rougher, darker, a little warmer
    mx3 = nt.nodes.new("ShaderNodeMix"); mx3.data_type = "RGBA"
    nt.links.new(band, mx3.inputs[0]); nt.links.new(col, mx3.inputs[6]); mx3.inputs[7].default_value = (0.70, 0.64, 0.55, 1)
    nt.links.new(mx3.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.92
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.05
    nt.links.new(fine.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def stone_detail(temple, tex_nor=None, tex_diff=None, amount=0.35):
    """Sharpen the Meshy 2K texture up close: multiply a world-projected photo stone into the base colour and add its
    bump, so close shots read as weathered khondalite instead of a soft bake."""
    for mat in temple.data.materials:
        if mat is None or not mat.use_nodes:
            continue
        nt = mat.node_tree
        pr = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
        if not pr:
            continue
        p = pr[0]
        p.inputs["Specular IOR Level"].default_value = 0.3
        if not tex_diff:
            continue
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.45, 0.45, 0.45)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(tex_diff, check_existing=True)
        ti.projection = "BOX"; ti.projection_blend = 0.35
        nt.links.new(mp.outputs[0], ti.inputs["Vector"])
        bc = p.inputs["Base Color"]
        if bc.is_linked:
            src = bc.links[0].from_socket
            ov = nt.nodes.new("ShaderNodeMix"); ov.data_type = "RGBA"; ov.blend_type = "OVERLAY"
            ov.inputs[0].default_value = amount
            nt.links.new(src, ov.inputs[6]); nt.links.new(ti.outputs["Color"], ov.inputs[7])
            nt.links.new(ov.outputs[2], bc)
        nrm = p.inputs["Normal"]
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.02
        nt.links.new(ti.outputs["Color"], bump.inputs["Height"])
        if nrm.is_linked:
            nt.links.new(nrm.links[0].from_socket, bump.inputs["Normal"])
        nt.links.new(bump.outputs["Normal"], nrm)


def plaster_shell_v2(temple, col, mat, offset=0.45, nth=240, dz=0.35, sig_th=1.6, sig_z=1.2, z0=2.5, z1=None, cap=1.10):
    """Measured shell: per (angle, height) bin the outer radius of the tower skin (98th pct), gaussian-smoothed (plaster
    fills the carving but keeps the ribs), pushed out by `offset` (the plaster's thickness), built as one grid mesh."""
    me = temple.data
    idx = vimana_faces(me, z_min=z0 - 1.0, margin=1.5)
    n = len(me.vertices)
    co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    # vertices of the selected faces
    loops = np.empty(len(me.loops), dtype=np.int64); me.loops.foreach_get("vertex_index", loops)
    ls = np.empty(len(me.polygons), dtype=np.int64); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(len(me.polygons), dtype=np.int64); me.polygons.foreach_get("loop_total", lt)
    vsel = np.unique(np.concatenate([loops[ls[i]:ls[i] + lt[i]] for i in idx]))
    P = co[vsel]
    x, y, z = P[:, 0] - VIM.x, P[:, 1] - VIM.y, P[:, 2]
    th = np.arctan2(y, x); r = np.hypot(x, y)
    z1 = z1 or (CHAKRA_Z - 10.5)
    nz = int((z1 - z0) / dz) + 1
    ti = ((th + math.pi) / (2 * math.pi) * nth).astype(int) % nth
    zi = np.clip(((z - z0) / dz).astype(int), 0, nz - 1)
    ok = (z >= z0) & (z <= z1) & (r < np.interp(z, [p[0] for p in PROF], [p[1] for p in PROF]) * cap + 0.5)
    grid = np.full((nz, nth), np.nan)
    order = np.lexsort((r[ok], zi[ok], ti[ok]))
    zz, tt, rr = zi[ok][order], ti[ok][order], r[ok][order]
    # max radius per bin (last after sort by r within bin)
    key = zz * nth + tt
    last = np.r_[key[1:] != key[:-1], True]
    flat = np.full(nz * nth, np.nan); flat[key[last]] = rr[last]
    grid = flat.reshape(nz, nth)
    # fill holes: per row interpolate around the circle, then per column
    for k in range(nz):
        row = grid[k]; good = ~np.isnan(row)
        if good.sum() >= 3:
            xs = np.nonzero(good)[0]
            grid[k] = np.interp(np.arange(nth), np.r_[xs - nth, xs, xs + nth], np.r_[row[good]] .repeat(1).tolist() * 3 if False else np.r_[row[good], row[good], row[good]])
    for j in range(nth):
        c = grid[:, j]; good = ~np.isnan(c)
        if good.sum() >= 2:
            grid[:, j] = np.interp(np.arange(nz), np.nonzero(good)[0], c[good])
    grid = np.nan_to_num(grid, nan=np.nanmean(grid))
    # gaussian smooth (wrap in theta)
    def g1(a, s, axis, wrap):
        rad = int(3 * s) + 1; k = np.exp(-0.5 * (np.arange(-rad, rad + 1) / s) ** 2); k /= k.sum()
        if wrap:
            pad = np.concatenate([a[:, -rad:], a, a[:, :rad]], 1) if axis == 1 else None
            out = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, pad)
            return out
        pad = np.concatenate([a[:1].repeat(rad, 0), a, a[-1:].repeat(rad, 0)], 0)
        return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, pad)
    sm = g1(g1(grid, sig_th, 1, True), sig_z, 0, False)
    sm = np.maximum(sm, grid * 0.0 + sm)  # keep
    R = sm + offset
    bm = bmesh.new()
    verts = []
    for k in range(nz):
        zc_ = z0 + k * dz
        row = []
        for j in range(nth):
            a = (j + 0.5) / nth * 2 * math.pi - math.pi
            row.append(bm.verts.new((VIM.x + R[k, j] * math.cos(a), VIM.y + R[k, j] * math.sin(a), zc_)))
        verts.append(row)
    for k in range(nz - 1):
        for j in range(nth):
            j2 = (j + 1) % nth
            bm.faces.new((verts[k][j], verts[k][j2], verts[k + 1][j2], verts[k + 1][j]))
    # top cap: pull the last ring in to a neck so the plaster tucks under the amalaka
    ctr = bm.verts.new((VIM.x, VIM.y, z1 + 0.6))
    for j in range(nth):
        bm.faces.new((verts[-1][j], verts[-1][(j + 1) % nth], ctr))
    sme = bpy.data.meshes.new("T Plaster Shell")
    bm.to_mesh(sme); bm.free()
    sme.materials.append(mat)
    for p in sme.polygons:
        p.use_smooth = True
    sh = bpy.data.objects.new("T Plaster Shell", sme)
    col.objects.link(sh)
    sh["nth"] = nth
    print("SHELL2 faces", len(sme.polygons), "rings", nz, "r range %.1f-%.1f" % (R.min(), R.max()))
    return sh


def _cyl(bm, a, b, r, seg=6):
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    if L < 1e-4:
        return
    q = d.to_track_quat("Z", "Y")
    M = Matrix.Translation(a) @ q.to_matrix().to_4x4()
    ring0, ring1 = [], []
    for i in range(seg):
        t = i / seg * 2 * math.pi
        p = Vector((r * math.cos(t), r * math.sin(t), 0))
        ring0.append(bm.verts.new(M @ p))
        ring1.append(bm.verts.new(M @ (p + Vector((0, 0, L)))))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))


def scaffold(col, mat_bamboo, mat_plank, shell=None, a0=-150.0, a1=70.0, gap=1.6, z0=3.0, z1=46.0, lift=2.0, seed=4):
    """Bamboo scaffold hugging the tower over the sector a0..a1 (degrees, world: 0 = east, -90 = south), the way
    Odisha temple scaffolds are lashed: verticals ~2.4 m apart following the taper, ledgers every `lift` m, plank decks.
    Radius follows the measured plaster shell if given (else the probe profile) plus `gap`. Returns (poles, planks, decks)
    where decks = [(z, angle_deg, radius)] for placing workers."""
    rnd = random.Random(seed)
    def radius(z, ang):
        if shell is not None:
            return shell_radius(shell, z, ang) + gap
        return vim_radius(z) + gap + 0.6
    bm = bmesh.new(); pk = bmesh.new()
    zs = np.arange(z0, z1 + 0.01, lift)
    # verticals by arc length at the base, kept as angles
    rb = radius(z0, (a0 + a1) / 2)
    n = int(math.radians(a1 - a0) * rb / 2.4)
    angs = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    for a in angs:
        ar = math.radians(a)
        prev = None
        for z in np.arange(z0 - 3.0, z1 + 2.0, 1.5):
            r = radius(max(z, z0), a)
            p = Vector((VIM.x + r * math.cos(ar) + rnd.uniform(-.04, .04), VIM.y + r * math.sin(ar) + rnd.uniform(-.04, .04), z))
            if prev is not None:
                _cyl(bm, prev, p, 0.055)
            prev = p
    decks = []
    for k, z in enumerate(zs):
        ring = []
        for a in angs:
            ar = math.radians(a); r = radius(z, a)
            ring.append(Vector((VIM.x + r * math.cos(ar), VIM.y + r * math.sin(ar), z)))
        for p, q in zip(ring, ring[1:]):
            _cyl(bm, p, q, 0.045)
        # inner putlogs + plank deck every second lift
        if k % 2 == 1:
            for i, (p, q) in enumerate(zip(ring, ring[1:])):
                mid = (p + q) / 2
                inward = Vector((VIM.x - mid.x, VIM.y - mid.y, 0)).normalized()
                for t in (0.0,):
                    a_ = p - inward * 0.0
                _cyl(bm, p, p + inward * (gap - 0.25), 0.04)
                # plank: a thin quad strip between p and q, 0.9 m deep toward the tower
                w = inward * 0.95
                v = [pk.verts.new(p + Vector((0, 0, 0.06))), pk.verts.new(q + Vector((0, 0, 0.06))),
                     pk.verts.new(q + w + Vector((0, 0, 0.06))), pk.verts.new(p + w + Vector((0, 0, 0.06)))]
                f = pk.faces.new(v)
                bmesh.ops.solidify(pk, geom=[f], thickness=0.05) if False else None
                decks.append((z + 0.08, math.degrees(math.atan2((mid + w / 2).y - VIM.y, (mid + w / 2).x - VIM.x)),
                              (Vector(((mid + w / 2).x - VIM.x, (mid + w / 2).y - VIM.y))).length))
        # diagonal braces
        if k < len(zs) - 1:
            for i in range(0, len(ring) - 1, 4):
                z2 = zs[k + 1]
                a2 = angs[i + 1]; ar2 = math.radians(a2); r2 = radius(z2, a2)
                _cyl(bm, ring[i], Vector((VIM.x + r2 * math.cos(ar2), VIM.y + r2 * math.sin(ar2), z2)), 0.04)
    me = bpy.data.meshes.new("T Scaffold"); bm.to_mesh(me); bm.free()
    me.materials.append(mat_bamboo)
    po = bpy.data.objects.new("T Scaffold", me); col.objects.link(po)
    pm = bpy.data.meshes.new("T Planks"); pk.to_mesh(pm); pk.free()
    pm.materials.append(mat_plank)
    pl = bpy.data.objects.new("T Planks", pm); col.objects.link(pl)
    sol = pl.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.05
    print("SCAFFOLD verticals %d, lifts %d, decks %d" % (len(angs), len(zs), len(decks)))
    return po, pl, decks


_SHELL_CACHE = {}


def shell_radius(shell, z, ang_deg):
    """Radius of the plaster shell at height z and world angle (from its stored grid)."""
    key = shell.name
    if key not in _SHELL_CACHE:
        me = shell.data
        n = len(me.vertices)
        co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:-1]
        nth = shell["nth"]; nz = len(co) // nth
        g = co.reshape(nz, nth, 3)
        r = np.hypot(g[:, :, 0] - VIM.x, g[:, :, 1] - VIM.y)
        _SHELL_CACHE[key] = (g[:, 0, 2], r, nth)
    zs, r, nth = _SHELL_CACHE[key]
    j = int(((math.radians(ang_deg) + math.pi) / (2 * math.pi) * nth)) % nth
    js = [(j + d) % nth for d in range(-3, 4)]
    return float(np.interp(z, zs, r[:, js].max(1)))


def flag_mesh(name, length, height, tail=0.35, segs=24, rows=6):
    """Pennant in the local XZ plane: pole edge at x 0 (z -h/2..h/2), narrowing to a swallow-tail at x = length."""
    bm = bmesh.new()
    grid = []
    for i in range(segs + 1):
        u = i / segs
        h = height * (1.0 - 0.55 * u)
        row = []
        for j in range(rows + 1):
            v = j / rows - 0.5
            z = v * h
            x = u * length
            if u > 0.85:                                   # swallow tail notch
                x -= (1 - abs(v) * 2) * tail * (u - 0.85) / 0.15
            row.append(bm.verts.new((x, 0.0, z - (height - h) * 0.0)))
        grid.append(row)
    for i in range(segs):
        for j in range(rows):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def replace_flags(temple, col, wk):
    """Cut the Meshy model's static pennant and drape off the crown; add a mast and waving flags (Patitapabana colours
    from the user's reference sheet: red #D71920, saffron-yellow #F6C21A). Wind from the sea (south-east)."""
    me = temple.data
    bm = bmesh.new(); bm.from_mesh(me)
    kill = []
    # core radius of the kalasa per 0.5 m band, from its east-west extent (the Meshy drape hangs to the north, +y)
    core = {}
    for v in bm.verts:
        if 53.0 < v.co.z < 61.0 and math.hypot(v.co.x - VIM.x, v.co.y - VIM.y) < 6:
            k = int(v.co.z * 2)
            core[k] = max(core.get(k, 0.0), abs(v.co.x - VIM.x))
    for f in bm.faces:
        c = f.calc_center_median()
        dx, dy = c.x - VIM.x, c.y - VIM.y
        r = math.hypot(dx, dy)
        if c.z > 60.4 and r < 6:
            kill.append(f)                                    # the Meshy crown-like ornament, flag and pole: rebuilt below
        elif 53.5 < c.z <= 60.4 and r < 6 and math.hypot(dx, max(0.0, dy)) > core.get(int(c.z * 2), 2.0) + 0.18 and dy > 0.6:
            kill.append(f)                                    # drape shreds outside the kalasa silhouette
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(me); bm.free()
    neelachakra(col)
    pole_m = wk.flat_material("T Flag Pole", "#5A4632", roughness=0.6)
    def cloth(name, hexc):
        m = wk.flat_material(name, hexc, roughness=0.75, backface=False)
        nt = m.node_tree; p = nt.nodes["Principled BSDF"]
        if "Sheen Weight" in p.inputs:
            p.inputs["Sheen Weight"].default_value = 0.6
        if "Subsurface Weight" in p.inputs:
            p.inputs["Subsurface Weight"].default_value = 0.0
        if "Transmission Weight" in p.inputs:
            p.inputs["Transmission Weight"].default_value = 0.0
        # weave + soft creases: noise darkening and a fine bump
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
        rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (0.62, 0.62, 0.62, 1)
        nt.links.new(nz.outputs["Fac"], rp.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        mx.inputs[6].default_value = p.inputs["Base Color"].default_value
        nt.links.new(rp.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], p.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
        return m
    red = cloth("T Flag Red", "#C8141C")
    yel = cloth("T Flag Yellow", "#F2A813")
    bmp = bmesh.new()
    _cyl(bmp, (VIM.x - 0.35, VIM.y, 60.2), (VIM.x - 0.35, VIM.y, 70.8), 0.1, seg=8)
    pme = bpy.data.meshes.new("T Flag Mast"); bmp.to_mesh(pme); bmp.free(); pme.materials.append(pole_m)
    mast = bpy.data.objects.new("T Flag Mast", pme); col.objects.link(mast)
    flags = []
    for k, (L_, H_, z, mat, yaw) in enumerate(((7.6, 2.5, 69.4, red, 72.0), (5.4, 1.7, 67.0, yel, 84.0), (3.8, 1.2, 65.4, red, 60.0))):
        fm = flag_mesh("T Flag %d" % k, L_, H_)
        fm.materials.append(mat)
        fo = bpy.data.objects.new("T Flag %d" % k, fm); col.objects.link(fo)
        fo.location = (VIM.x - 0.35, VIM.y, z - H_ / 2 + 0.05)
        fo.rotation_euler = (0, 0, math.radians(yaw))
        wk.wave_flag(fo, L_, index=k, height=0.6 * H_, width=1.7, speed=0.3, sway=(0.26, 0.09))
        # the driver from wave_flag sways rotation z around 0: add the base yaw back
        fc = fo.animation_data.drivers.find("rotation_euler", index=2)
        fc.driver.expression = "%.4f+" % math.radians(yaw) + fc.driver.expression
        flags.append(fo)
    print("FLAGS replaced: cut %d faces" % len(kill))
    return mast, flags



def neelachakra(col, z_c=62.7, R=1.75):
    """Nila Chakra: the eight-spoked wheel of eight metals (ashtadhatu) crowning the tower (R: 8 spokes, 8 metals,
    Pattanayak 2010; size MINE ~3.5 m across, weakly sourced, not narrated). Face toward the east (+x), dark blue-grey
    metal with a warm sheen; a short stem joins it to the kalasa."""
    m = bpy.data.materials.new("T Nila Chakra"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.20, 0.24, 0.30, 1); p.inputs["Metallic"].default_value = 0.85
    p.inputs["Roughness"].default_value = 0.38
    bm = bmesh.new()
    def ring(rad, thick, n=72):
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            _cyl(bm, (VIM.x, VIM.y + rad * math.cos(a0), z_c + rad * math.sin(a0)), (VIM.x, VIM.y + rad * math.cos(a1), z_c + rad * math.sin(a1)), thick, seg=8)
    ring(R, 0.13); ring(R * 0.86, 0.06); ring(0.42, 0.09, 36)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        _cyl(bm, (VIM.x, VIM.y + 0.42 * math.cos(a), z_c + 0.42 * math.sin(a)), (VIM.x, VIM.y + R * math.cos(a), z_c + R * math.sin(a)), 0.07, seg=6)
        # small petal knob on the rim at each spoke
        _cyl(bm, (VIM.x - 0.08, VIM.y + (R + 0.12) * math.cos(a), z_c + (R + 0.12) * math.sin(a)), (VIM.x + 0.08, VIM.y + (R + 0.12) * math.cos(a), z_c + (R + 0.12) * math.sin(a)), 0.14, seg=8)
    _cyl(bm, (VIM.x - 0.12, VIM.y, z_c), (VIM.x + 0.12, VIM.y, z_c), 0.2, seg=12)     # hub
    _cyl(bm, (VIM.x, VIM.y, 59.6), (VIM.x, VIM.y, z_c - R + 0.05), 0.26, seg=12)        # stem on the kalasa
    me = bpy.data.meshes.new("T Nila Chakra"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for pl in me.polygons:
        pl.use_smooth = True
    ob = bpy.data.objects.new("T Nila Chakra", me); col.objects.link(ob)
    return ob
