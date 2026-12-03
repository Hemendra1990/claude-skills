# chars_kurta.py - four Odia men in dhoti + kurta (crowd extras for the Puri Jagannath short; 1970s and today), realistic
# MPFB people with fitted cotton built on the Lingaraj / Dharmapada kit (vkit.py, poses.py, dkit.py = Dharmapada chars.py).
#   /Applications/Blender.app/Contents/MacOS/Blender -b --python chars_kurta.py -- [out/kurta_chars.blend] [--only KurtaElder,KurtaMid]
# (no --factory-startup: MPFB must load). One collection CH_<Name> per man, rig <Name>.rig at the origin facing -Y, rest pose.
# Material keys for recolouring: dhotis <Name>.dhoti, kurtas <Name>.kurta (+ .kurta_* trims in the same cloth), gamchha and
# stole <Name>.cloth*. Every .kurta material carries a Mix node labelled BASECOL whose inputs[6]/[7] hold the cloth colour.
#
# The kurta: the body's own torso + arms (vkit.shell: follows every pose exactly, skin under it masked), then
#   1. drape: below the armpits the cloth hangs from the fullest point above it, all round (chest, shoulder blades, sides),
#      and stays clear of the dhoti under it (ray tests against the built dhoti);
#   2. skirt: the hem ring is extruded down to the knee in 2 cm rings, outside the dhoti, weighted like the dhoti (pelvis ->
#      thighs by side), so a stride or a kneel moves kurta and dhoti together;
#   3. soft vertical folds that deepen toward the hem (point attribute 'crease' darkens the valleys), a waving hem;
#   4. side slits: the skirt is split at both sides from the hem up `slit` metres and the panels part a little.
import bpy, bmesh, sys, math, os, time, fnmatch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vkit, poses, dkit
from mathutils import Vector, Matrix

V = Vector
IND = {"african": 0.35, "asian": 0.22, "caucasian": 0.43}
IND2 = {"african": 0.42, "asian": 0.18, "caucasian": 0.40}
IND3 = {"african": 0.28, "asian": 0.27, "caucasian": 0.45}
TORSO_BONES = ["spine*", "clavicle.*", "breast.*", "root", "pelvis.*", "upperleg*"]
HAND_BONES = ["wrist.*", "finger*", "metacarpal*"]
BUILT = []
sm = dkit.sm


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
    rig["puri_kurta_char"] = name
    BUILT.append((name, rig))
    return rig


def arm_cut(rig, bone_a, bone_b, frac):
    """Cutting planes across both arms at `frac` of the way from bone_a's head to bone_b's head: {side: (point, axis)}."""
    B = rig.data.bones; out = {}
    for sd, sfx in ((1, ".L"), (-1, ".R")):
        a = B[bone_a + sfx].head_local; b = B[bone_b + sfx].head_local
        out[sd] = (a.lerp(b, frac), (b - a).normalized())
    return out


# ================================================================ materials
def kurta_mat(name, hexcol, rough=0.92, sheen=0.10, slub=0.06):
    """Plain handloom cotton: the kit's cloth (fine weave bump) plus a faint uneven slub in the colour. The colour Mix node
    is labelled BASECOL so the crowd bake can recolour a copy."""
    m = vkit.cloth_mat(name, hexcol, hexcol, "plain", rough=rough, sheen=sheen)
    N, L = m.node_tree.nodes, m.node_tree.links
    bsdf = N["Principled BSDF"]
    base = next(n for n in N if n.type == "MIX" and n.data_type == "RGBA" and not n.inputs[6].is_linked)
    base.label = "BASECOL"; base.name = "BASECOL"
    src = bsdf.inputs["Base Color"].links[0].from_socket
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (260.0, 260.0, 9.0)       # long slubs along the warp
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 2.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs[7].default_value = (0.86, 0.85, 0.83, 1.0)
    L.new(vkit._math(N, L, "MULTIPLY", vkit._math(N, L, "MAXIMUM", vkit._math(N, L, "SUBTRACT", nz.outputs["Fac"], 0.45), 0.0), slub * 6.0), mx.inputs["Factor"])
    L.new(src, mx.inputs[6]); L.new(mx.outputs[2], bsdf.inputs["Base Color"])
    vkit.crease_shade(m, 0.62, tint=(0.52, 0.50, 0.49))
    return m


def ikat_mat(name, width, base="#7c1b25", dark="#1c1414", light="#efe7d6", end_w=0.075):
    """Sambalpuri bandha (tie-dye ikat) stole on a shoulder strip (point attributes su along, sv across, metres): a dark
    border on each long edge with a row of light temple-spire triangles (phoda kumbha) pointing in, a maroon field with
    small light diamonds in dark outline, striped end panels; every edge feathered by a fine jitter (the ikat blur)."""
    m = vkit.cloth_mat(name, base, base, "plain", rough=0.9, sheen=0.12)
    N, L = m.node_tree.nodes, m.node_tree.links
    M_ = lambda op, a, b=None: vkit._math(N, L, op, a, b)
    bsdf = N["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    a1 = N.new("ShaderNodeAttribute"); a1.attribute_name = "su"
    a2 = N.new("ShaderNodeAttribute"); a2.attribute_name = "sv"
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 140.0; nz.inputs["Detail"].default_value = 3.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    jit = M_("MULTIPLY", M_("SUBTRACT", nz.outputs["Fac"], 0.5), 0.005)          # +-2.5 mm: the thread-dye bleed
    u = M_("ADD", a1.outputs["Fac"], jit)
    v = M_("ADD", a2.outputs["Fac"], M_("MULTIPLY", jit, 0.6))
    ln = N.new("ShaderNodeValue"); ln.name = "STOLE_LEN"; ln.outputs[0].default_value = 1.0
    e = M_("MINIMUM", v, M_("SUBTRACT", width, v))                               # distance from the nearer long edge
    bw = 0.024
    in_b = M_("LESS_THAN", e, bw)
    s = M_("DIVIDE", M_("SUBTRACT", e, 0.006), bw - 0.010)                      # 0 at the outer stripe .. 1 at the inner edge
    tri = M_("LESS_THAN", M_("MULTIPLY", M_("ABSOLUTE", M_("SUBTRACT", M_("FRACT", M_("DIVIDE", u, 0.016)), 0.5)), 2.0), M_("SUBTRACT", 1.0, s))
    tri = M_("MULTIPLY", tri, M_("MULTIPLY", M_("GREATER_THAN", e, 0.006), M_("LESS_THAN", e, bw - 0.004)))
    edge_line = M_("MAXIMUM", M_("LESS_THAN", e, 0.003), M_("MULTIPLY", M_("GREATER_THAN", e, bw - 0.004), in_b))
    lightb = M_("MAXIMUM", tri, edge_line)
    # field: diamonds on a half-drop grid
    pu, pv = 0.030, 0.026
    row = M_("FLOOR", M_("DIVIDE", v, pv))
    du = M_("ABSOLUTE", M_("SUBTRACT", M_("FRACT", M_("ADD", M_("DIVIDE", u, pu), M_("MULTIPLY", row, 0.5))), 0.5))
    dv = M_("ABSOLUTE", M_("SUBTRACT", M_("FRACT", M_("DIVIDE", v, pv)), 0.5))
    dd = M_("ADD", du, dv)
    dia_l = M_("LESS_THAN", dd, 0.17)
    dia_d = M_("MULTIPLY", M_("LESS_THAN", dd, 0.30), M_("SUBTRACT", 1.0, dia_l))
    # end panels: stripes across
    ue = M_("MINIMUM", u, M_("SUBTRACT", ln.outputs[0], u))
    in_e = M_("LESS_THAN", ue, end_w)
    fr = M_("FRACT", M_("DIVIDE", ue, 0.0125))
    st_d = M_("LESS_THAN", fr, 0.42)
    st_l = M_("MULTIPLY", M_("GREATER_THAN", fr, 0.55), M_("LESS_THAN", fr, 0.78))
    # mix: field -> diamonds -> ends -> border
    def mix(a, colhex, fac):
        n = N.new("ShaderNodeMix"); n.data_type = "RGBA"; n.inputs[7].default_value = vkit.srgb(colhex)
        L.new(a, n.inputs[6]); L.new(fac, n.inputs["Factor"])
        return n.outputs[2]
    notb = M_("SUBTRACT", 1.0, in_b); note = M_("SUBTRACT", 1.0, in_e)
    c = mix(src, dark, M_("MULTIPLY", dia_d, M_("MULTIPLY", notb, note)))
    c = mix(c, light, M_("MULTIPLY", dia_l, M_("MULTIPLY", notb, note)))
    c = mix(c, dark, M_("MULTIPLY", st_d, M_("MULTIPLY", in_e, notb)))
    c = mix(c, light, M_("MULTIPLY", st_l, M_("MULTIPLY", in_e, notb)))
    c = mix(c, dark, in_b)
    c = mix(c, light, M_("MULTIPLY", lightb, in_b))
    L.new(c, bsdf.inputs["Base Color"])
    return m


def sandal_mats(name, sole="#6b4426", strap="#4a2a16"):
    return (vkit.plain_mat(name + ".sole", sole, rough=0.65, bump=0.2, bump_scale=600), vkit.plain_mat(name + ".sandalstrap", strap, rough=0.5))


# ================================================================ the kurta
def kurta(bm, rig, name, mat, dhoti, sleeve="long", neck="band", hem_dz=0.03, slit=0.17, flare=0.018, folds=(10, 0.020), clr=0.009,
          ease=0.011, nbuttons=3, placket_len=0.23, button_mat=None):
    """Knee-length cotton kurta over the dhoti (see the header). sleeve: 'long' (to the wrist) or 'rolled' (rolled up to
    mid-forearm). neck: 'band' (a low stand collar open at the front) or 'round' (collarless, bound edge). Returns the
    kurta object and a Surf with everything on the body so far."""
    B = rig.data.bones
    H = vkit.height(bm); k = H / 1.75
    co = vkit.body_co(bm)
    tw = vkit.bone_weight(bm, TORSO_BONES); aw = vkit.bone_weight(bm, vkit.ARM_BONES); hw = vkit.bone_weight(bm, HAND_BONES)
    lw = vkit.bone_weight(bm, ["lowerarm*"])
    cuff = arm_cut(rig, "lowerarm01", "wrist", 0.95) if sleeve == "long" else arm_cut(rig, "lowerarm01", "wrist", 0.40)
    nk = B["neck01"].head_local
    zt = H * 0.598                                   # the dhoti's waist
    zh = B["upperleg01.L"].head_local.z + 0.03 * k   # the body part of the kurta ends here; the skirt hangs from it
    zk = B["lowerleg01.L"].head_local.z
    z_hem = zk + hem_dz * k
    if neck == "band":
        Pn = V((nk.x, nk.y, nk.z - 0.002)); nn = V((0, -0.30, 1.0)).normalized()
    else:
        Pn = V((nk.x, nk.y, nk.z - 0.012)); nn = V((0, -0.42, 1.0)).normalized()
    def at_neck(p):
        return (p.x - nk.x) ** 2 + (p.y - nk.y) ** 2 < (0.13 * k) ** 2 and nk.z - 0.07 < p.z < nk.z + 0.06
    def sel(i, p):
        if aw[i] >= 0.5:
            P, ax = cuff[1 if p.x > 0 else -1]
            return hw[i] < 0.6 and (p - P).dot(ax) <= 0.03
        if at_neck(p) and (p - Pn).dot(nn) <= 0.02:
            return True
        return p.z >= zh - 0.03 and (tw[i] + aw[i] >= 0.35 or p.z < zt)
    def snap(i, p):
        if aw[i] >= 0.5:
            P, ax = cuff[1 if p.x > 0 else -1]
            d = (p - P).dot(ax)
            return p - ax * d if d > 0 else None
        if at_neck(p) and (p - Pn).dot(nn) > 0:
            return p - nn * (p - Pn).dot(nn)
        return V((p.x, p.y, zh)) if p.z < zh else None
    shz = {sd: B["upperarm01" + sfx].head_local for sd, sfx in ((1, ".L"), (-1, ".R"))}
    z_ap0 = min(shz[1].z, shz[-1].z) - 0.085 * k
    def off(i, p):
        if aw[i] >= 0.5:
            # round 2: the shoulder cap lies close (a dome of eased cloth read as padding); the sleeve loosens below it
            P, ax = cuff[1 if p.x > 0 else -1]
            S = shz[1 if p.x > 0 else -1]
            s = max(0.0, min(1.0, (p - S).dot(ax) / max(0.05, (P - S).dot(ax))))
            return 0.0045 + 0.011 * sm(s / 0.45) + 0.004 * min(1.0, lw[i])
        return ease * (0.65 + 0.35 * sm((z_ap0 + 0.06 - p.z) / 0.12))
    ob = vkit.shell(bm, rig, name + ".kurta", sel, mat, offset=off, smooth=14, thick=0.0028, snap=snap,
                    flat_front=(zh, nk.z - 0.05 * k, 1.0))
    # the offset pass lifts the neckline edge off its cutting plane (a wavy raw edge showed above the binding, round 2):
    # lay it back onto the plane so the collar / binding covers it
    me_ = ob.data
    b_ = bmesh.new(); b_.from_mesh(me_)
    for v in b_.verts:
        if v.is_boundary and v.co.z > nk.z - 0.10 * k and abs(v.co.x - nk.x) < 0.16 * k:
            d = (v.co - Pn).dot(nn)
            if d > -0.004:
                v.co = v.co - nn * (d + 0.004)
    b_.to_mesh(me_); b_.free()
    _drape_and_skirt(ob, bm, rig, dhoti, zh, z_hem, zt, slit, flare, folds, clr, long_sleeve=(sleeve == "long"))
    surf = vkit.Surf(bm, extra=[ob, dhoti])
    # ---- neckline
    trim = []
    if neck == "band":
        n_ = V((0, -0.30, 1.0)).normalized()
        col = vkit.band(bm, rig, vkit.Surf(bm), name + ".kurta_collar", V((nk.x, nk.y + 0.004, nk.z + 0.008)), n_, V((0, -1, 0)), mat,
                        width=(-0.012, 0.017), nw=6, nu=96, arc=(9.0, 351.0), offset=0.0075, thick=0.003, pad=0.03, relax=8)
        trim.append(col)
    else:
        # a narrow bound edge lying round the neckline (round 2: piping along the shell's own edge came out ragged)
        pip = vkit.band(bm, rig, vkit.Surf(bm), name + ".kurta_neck", Pn + V((0, 0.004, 0)), nn, V((0, -1, 0)), mat,
                        width=(-0.011, 0.0045), nw=5, nu=110, offset=0.0090, thick=0.0025, pad=0.03, relax=10, crown=0.0012)
        trim.append(pip)
    surf.add(*trim)
    # ---- placket and buttons down the front
    zp1 = nk.z - (0.035 if neck == "band" else 0.06) * k
    pk = vkit.front_panel(surf, name + ".kurta_placket", lambda z: (-0.0135, 0.0135), zp1 - placket_len * k, zp1, nz=26, nx=5, offset=0.0025, relax=4)
    pk.data.materials.append(mat)
    vkit.copy_weights(pk, bm, rig)
    so = pk.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.002; so.offset = 1.0
    surf.add(pk)
    bmat = button_mat or vkit.plain_mat(name + ".button", "#efe9dc", rough=0.35)
    objs = []
    for j in range(nbuttons):
        z = zp1 - 0.025 * k - j * (placket_len - 0.06) * k / max(1, nbuttons - 1) if nbuttons > 1 else zp1 - 0.03
        h = surf.enter(V((0.0, -1, z)), V((0, 1, 0)))
        objs.append(vkit.prim("sphere", "kb%d" % j, (0.0, h[0].y - 0.0015, z), (0.0058, 0.0028, 0.0058), mat=bmat, seg=14, rings=7))
    if objs:
        bt = vkit.join(objs, name + ".kurta_buttons")
        vkit.copy_weights(bt, bm, rig, k=2)
    # ---- rolled sleeves: two turns of cloth round the forearm at the cut
    if sleeve == "rolled":
        for sd in (1, -1):
            roll = rolled_cuff(bm, rig, ob, name + ".kurta_roll" + ("L" if sd > 0 else "R"), cuff[sd], mat)
            if roll:
                surf.add(roll)
    return ob, surf


def _bvh_eval(ob):
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg); me = ev.to_mesh()
    mw = ob.matrix_world
    t = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    ev.to_mesh_clear()
    return t


def _drape_and_skirt(ob, bm, rig, dhoti, zh, z_hem, zt, slit, flare, folds, clr, long_sleeve=True):
    B = rig.data.bones
    H = vkit.height(bm)
    me = ob.data
    for g in ("upperleg01.L", "upperleg01.R", "lowerleg01.L", "lowerleg01.R"):
        if g not in ob.vertex_groups:
            ob.vertex_groups.new(name=g)
    gname = {g.index: g.name for g in ob.vertex_groups}
    gidx = {g.name: g.index for g in ob.vertex_groups}
    arm_g = {i for i, n in gname.items() if any(fnmatch.fnmatch(n, p.replace("*", "*")) for p in vkit.ARM_BONES)}
    b = bmesh.new(); b.from_mesh(me)
    dl = b.verts.layers.deform.verify()
    cr = b.verts.layers.float.new("crease")
    def armw(v):
        return sum(w for g, w in v[dl].items() if g in arm_g)
    dtree = _bvh_eval(dhoti)
    # the hem ring of the body part: level at zh
    hem_e = [e for e in b.edges if e.is_boundary and all(v.co.z < zh + 0.05 and armw(v) < 0.3 for v in e.verts)]
    hem_v = list({v for e in hem_e for v in e.verts})
    for v in hem_v:
        v.co.z = zh
    cx = sum(v.co.x for v in hem_v) / len(hem_v); cy = sum(v.co.y for v in hem_v) / len(hem_v)
    def pol(p):
        return math.atan2(p.y - cy, p.x - cx), math.hypot(p.x - cx, p.y - cy)
    def r_dh(a, z):
        d = V((math.cos(a), math.sin(a), 0.0))
        h = dtree.ray_cast(V((cx, cy, z)) + d * 0.7, -d, 0.7)
        return 0.7 - h[3] if h[0] is not None else 0.0
    def put(v, a, r, z=None):
        v.co.x = cx + r * math.cos(a); v.co.y = cy + r * math.sin(a)
        if z is not None:
            v.co.z = z
    # ---- 1. drape: below the armpits the cloth hangs from the fullest point above, all the way round
    # the armpit: where the side seam starts (seeding the hang from the shoulders made a tent, round 1)
    k_ = H / 1.75
    z_ap = min(B["upperarm01.L"].head_local.z, B["upperarm01.R"].head_local.z) - 0.085 * k_
    tv = [v for v in b.verts if armw(v) < 0.12 and v.co.z < z_ap + 0.015]
    tv.sort(key=lambda v: -v.co.z)
    NB = 90; BW = 2 * math.pi / NB
    run = {}
    draped = []
    for v in tv:
        a, r = pol(v.co)
        bi = int(math.floor(a / BW)) % NB
        if v.co.z < z_ap:
            cand = max((run[(bi + kk) % NB] - 0.0016 * abs(kk) for kk in range(-3, 4) if (bi + kk) % NB in run), default=None)
            if cand is not None and cand - 0.003 > r:
                r = cand - 0.003
            t = sm((z_ap - v.co.z) / max(0.05, z_ap - zh))
            put(v, a, r + 0.006 * t)                          # eased out a little more toward the hips
            draped.append(v)
        run[bi] = max(run.get(bi, -9.0), r)
    # stay clear of the dhoti (its waist, pleats and folds are all inside the kurta)
    def clear_dhoti(vs, extra=0.0):
        for v in vs:
            if v.co.z < zt + 0.06:
                a, r = pol(v.co)
                need = r_dh(a, v.co.z) + clr + extra
                if need > r:
                    put(v, a, need)
    clear_dhoti(draped)
    dset = set(draped)
    inner = [v for v in draped if not v.is_boundary]
    for _ in range(3):
        bmesh.ops.smooth_vert(b, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=False)
        clear_dhoti(draped)
    for v in hem_v:
        v.co.z = zh
    # ---- 2. skirt: the hem ring extruded to the knee, hanging outside the dhoti
    root_pol = {v: pol(v.co) for v in hem_v}
    # the hem ring of the body shell is not always star-shaped round the axis (it can step back where it passes the top of a
    # thigh): walk it in order and make its angles strictly monotonic, so no skirt column folds back over its neighbour
    hset = set(hem_e)
    adj = {v: [e.other_vert(v) for e in v.link_edges if e in hset] for v in hem_v}
    loop = [hem_v[0]]; prev = None
    while len(loop) <= len(hem_v):
        nx_ = [u for u in adj[loop[-1]] if u is not prev and (len(loop) < 2 or u is not loop[-2])]
        if not nx_ or nx_[0] is loop[0]:
            break
        prev = loop[-1]; loop.append(nx_[0])
    if len(loop) == len(hem_v):
        ang = [root_pol[v][0] for v in loop]
        un = [ang[0]]
        for a in ang[1:]:
            d = (a - un[-1] + math.pi) % (2 * math.pi) - math.pi
            un.append(un[-1] + d)
        sgn = 1.0 if un[-1] > un[0] else -1.0
        fixed = 0
        for i in range(1, len(un)):
            if (un[i] - un[i - 1]) * sgn < 1e-3:
                un[i] = un[i - 1] + sgn * 1e-3; fixed += 1
        for v, a in zip(loop, un):
            root_pol[v] = (math.atan2(math.sin(a), math.cos(a)), root_pol[v][1])
        if fixed:
            print("HEM", ob.name, "angles made monotonic at", fixed, "of", len(loop))
    else:
        print("HEM", ob.name, "loop walk failed", len(loop), len(hem_v))
    nring = max(10, int(round((zh - z_hem) / 0.02)))
    first = {v: v for v in hem_v}
    tpar = {}
    rings = []
    edges = hem_e
    for st in range(1, nring + 1):
        t = st / nring
        ret = bmesh.ops.extrude_edge_only(b, edges=edges)
        newv = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
        nset = set(newv)
        edges = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMEdge) and all(v in nset for v in g.verts)]
        z = zh - (zh - z_hem) * t
        ring = []
        for v in newv:
            o = next(e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in nset)
            root = first[o]; first[v] = root
            a, r0 = root_pol[root]
            r = max(r0 + flare * t ** 1.3, r_dh(a, z) + clr + folds[1] * 0.5)
            put(v, a, r, z)
            tpar[v] = t
            ring.append(v)
        rings.append(ring)
    # relax each ring round the body (no notches where the dhoti's pleat fan pushes out), never inside the dhoti
    for ring in rings:
        ring.sort(key=lambda v: root_pol[first[v]][0])
        n = len(ring)
        for _ in range(4):
            rr = [pol(v.co)[1] for v in ring]
            sm_ = [(rr[i - 1] + 2 * rr[i] + rr[(i + 1) % n]) / 4 for i in range(n)]
            for v, r in zip(ring, sm_):
                a = root_pol[first[v]][0]
                put(v, a, max(r, r_dh(a, v.co.z) + clr + folds[1] * 0.5))
    # ---- 3. soft vertical folds, deeper toward the hem; the hem waves a little
    fn, fd = folds
    z_f0 = z_ap - 0.06
    for v in list(dset) + [v for r in rings for v in r]:
        if v.co.z > z_f0:
            continue
        a, r = pol(v.co)
        if v in tpar:
            a = root_pol[first[v]][0]
        t = max(0.0, min(1.0, (z_f0 - v.co.z) / (z_f0 - z_hem)))
        w = 0.55 * math.sin(fn * a + 1.7 + 0.9 * t) + 0.30 * math.sin(1.73 * fn * a + 0.4 - 0.6 * t) + 0.15 * math.sin(3.1 * fn * a + 2.2)
        w = w if w > 0 else -((-w) ** 0.7)
        amp = fd * (0.25 + 0.75 * t ** 0.6)
        put(v, a, r + amp * (0.5 + 0.5 * w))
        v[cr] = max(0.0, -w) * (0.2 + 0.8 * t)
        if v in tpar and tpar[v] > 0.7:
            v.co.z += 0.005 * w * ((tpar[v] - 0.7) / 0.3) ** 2
    # ---- 4. side slits: split the skirt at both sides from the hem up `slit`, the panels part a little
    z_sl = z_hem + slit
    for a_seam in (0.0, math.pi):
        def angd(a):
            return abs((a - a_seam + math.pi) % (2 * math.pi) - math.pi)
        rt = min(hem_v, key=lambda v: angd(root_pol[v][0]))
        col = [v for v in tpar if first[v] is rt]
        col.sort(key=lambda v: -v.co.z)
        cset = set(col)
        sp = [e for e in b.edges if all(v in cset for v in e.verts) and max(v.co.z for v in e.verts) <= z_sl + 1e-4
              and abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-4]
        if not sp:
            print("NO SLIT EDGES", ob.name, a_seam); continue
        bmesh.ops.split_edges(b, edges=sp)
        b.verts.ensure_lookup_table()
        # every vertex now on the seam below the slit top (the column sits exactly at its root's angle): push it toward the
        # panel its faces belong to
        a_rt = root_pol[rt][0]
        seam_v = [v for v in b.verts if v.is_boundary and v.co.z < z_sl - 1e-4 and v.co.z > z_hem - 0.03 and
                  abs((pol(v.co)[0] - a_rt + math.pi) % (2 * math.pi) - math.pi) < math.radians(0.3)]
        for v in seam_v:
            if not v.link_faces:
                continue
            fc = sum((f.calc_center_median() for f in v.link_faces), V()) / len(v.link_faces)
            fa = pol(fc)[0]
            sgn = 1.0 if ((fa - a_rt + math.pi) % (2 * math.pi) - math.pi) > 0 else -1.0
            a, r = pol(v.co)
            u = max(0.0, min(1.0, (z_sl - v.co.z) / slit))
            gap = 0.0075 * u ** 0.8
            put(v, a + sgn * gap / max(r, 0.05), r + 0.004 * u)
    # ---- 5. sleeves: soft folds along the arm, drag folds out of the armpit, and (long sleeves) a little bunching above the cuff
    for sd, sfx in ((1, ".L"), (-1, ".R")):
        S = B["upperarm01" + sfx].head_local; Wp = B["wrist" + sfx].head_local
        ax = (Wp - S).normalized(); Ltot = (Wp - S).length
        up = V((0, 0, 1)); up = (up - ax * up.dot(ax)).normalized(); fw = ax.cross(up)
        cut_s = max(((v.co - S).dot(ax) for v in b.verts if armw(v) >= 0.5 and v.co.x * sd > 0 and v.is_boundary), default=Ltot)
        for v in b.verts:
            if armw(v) < 0.5 or v.co.x * sd <= 0:
                continue
            d = v.co - S
            sl = d.dot(ax)
            s = sl / Ltot
            if s < 0.12:
                continue
            rv = d - ax * sl
            r = rv.length
            if r < 1e-4:
                continue
            ph = math.atan2(rv.dot(fw), rv.dot(up))
            w = 0.55 * math.sin(4.0 * ph + 5.0 * s + 0.7 * sd) + 0.30 * math.sin(7.0 * ph - 3.0 * s + 1.9) + 0.15 * math.sin(11.0 * ph + 2.2)
            w = w if w > 0 else -((-w) ** 0.7)
            amp = 0.0042 * sm((s - 0.12) / 0.25)
            # bunching above a long cuff: low rings round the sleeve in its last 9 cm
            dc = cut_s - sl
            bun = 0.0
            if long_sleeve and 0.0 < dc < 0.09:
                bun = 0.0028 * math.sin(2 * math.pi * dc / 0.032 + 0.6 * math.sin(2 * ph)) * sm(dc / 0.012) * sm((0.09 - dc) / 0.03)
            v.co = v.co + rv / r * (amp * (0.5 + 0.5 * w) + bun)
            v[cr] = max(v[cr], max(0.0, -w) * sm((s - 0.12) / 0.25), max(0.0, -bun / 0.0028) * 0.6)
    # ---- 6. weights of the skirt: like the dhoti's (pelvis -> thighs by side, shins at the bottom)
    kd, ws = vkit._wdata(bm, rig)
    zc = B["upperleg01.L"].head_local.z; zk = B["lowerleg01.L"].head_local.z
    for v in b.verts:
        if not (v.co.z < zh - 1e-3 and armw(v) < 0.3):        # the skirt (split seam copies included), not the sleeves
            continue
        p = v.co
        side = sm(0.5 + 0.5 * (p.x - cx) / 0.07)
        leg = sm((zc + 0.02 - p.z) / 0.16)
        low = sm((zk + 0.04 - p.z) / 0.12)
        acc = {}
        if leg < 1.0:
            for (c, i, dist) in kd.find_n(V((p.x, p.y, max(p.z, zc))), 4):
                for bn, w in ws[i].items():
                    if bn.startswith(("upperarm", "lowerarm", "wrist", "finger", "shoulder", "metacarpal")):
                        continue
                    acc[bn] = acc.get(bn, 0.0) + w / (dist + 0.004)
            s = sum(acc.values()) or 1.0
            acc = {bn: w / s * (1.0 - leg * 0.85) for bn, w in acc.items()}
        for sfx, share in ((".L", side), (".R", 1.0 - side)):
            acc["upperleg01" + sfx] = acc.get("upperleg01" + sfx, 0.0) + leg * 0.85 * share * (1.0 - low)
            acc["lowerleg01" + sfx] = acc.get("lowerleg01" + sfx, 0.0) + leg * 0.85 * share * low
        s = sum(acc.values()) or 1.0
        dv = v[dl]
        dv.clear()
        for bn, w in acc.items():
            if w / s > 0.005:
                if bn not in gidx:
                    gidx[bn] = ob.vertex_groups.new(name=bn).index
                dv[gidx[bn]] = w / s
    b.normal_update()
    b.to_mesh(me); b.free()
    for p in me.polygons:
        p.use_smooth = True
    print("KURTA", ob.name, "verts", len(me.vertices), "skirt rings", nring, "hem z %.3f slit to %.3f" % (z_hem, z_sl))


def rolled_cuff(bm, rig, garment, name, cut, mat):
    """Two turns of rolled-up sleeve round the forearm at the sleeve's cut edge."""
    P, ax = cut
    me = garment.data
    pts = [garment.matrix_world @ v.co for v in me.vertices]
    b = bmesh.new(); b.from_mesh(me)
    ring = [garment.matrix_world @ v.co for v in b.verts if v.is_boundary and abs((garment.matrix_world @ v.co - P).dot(ax)) < 0.02
            and (garment.matrix_world @ v.co - P).length < 0.09]
    b.free()
    if len(ring) < 6:
        print("NO CUFF RING", name); return None
    c = sum(ring, V()) / len(ring)
    u = (ring[0] - c); u = (u - ax * u.dot(ax)).normalized(); w = ax.cross(u)
    ring.sort(key=lambda q: math.atan2((q - c).dot(w), (q - c).dot(u)))
    objs = []
    for k, (dz, rr) in enumerate(((-0.004, 0.0075), (0.011, 0.0068))):
        pts_ = []; nr = []
        for q in ring:
            d = (q - c); d = (d - ax * d.dot(ax)); dn = d.normalized()
            pts_.append(q + ax * dz + dn * (rr * 0.65 + 0.001 * k))
            nr.append(dn)
        tb = vkit.tube_mesh(name + "_%d" % k, pts_, nr, rr, nseg=10, closed=True,
                            rfn=None)
        tb.scale = (1, 1, 1)
        objs.append(tb)
    ob = vkit.join(objs, name)
    ob.data.materials.clear(); ob.data.materials.append(mat)
    at = ob.data.attributes.new("crease", "FLOAT", "POINT")
    vkit.copy_weights(ob, bm, rig, k=4)
    return ob


# ================================================================ small pieces
def tilak(bm, rig, name, col="#d9bf86"):
    """A thin upright line of sandalwood paste on the forehead, from between the brows up 4.5 cm, soft-edged."""
    fp = vkit.face_profile(bm, rig); tree = fp["tree"]; cx = fp["cx"]; ez = fp["eye_z"]
    y0 = rig.data.bones["eye.L"].head_local.y - 0.4
    rows = []
    nz, nx = 20, 5
    for kk in range(nz + 1):
        t = kk / nz
        z = ez + 0.010 + 0.040 * t
        hw = 0.0019 + 0.0011 * t
        row = []
        for j in range(nx):
            x = cx + hw * (2.0 * j / (nx - 1) - 1.0)
            h = tree.ray_cast(V((x, y0, z)), V((0, 1, 0)), 0.8)
            row.append(V((x, (h[0].y if h[0] is not None else 0.0) - 0.0007, z)))
        rows.append(row)
    ob = vkit.grid_mesh(name, rows, outward=lambda i, j: V((0, -1, 0)))
    at = ob.data.attributes.new("tv", "FLOAT", "POINT")
    for kk in range(nz + 1):
        for j in range(nx):
            t = kk / nz
            ends = sm(min(t / 0.12, (1.0 - t) / 0.25, 1.0))
            at.data[kk * nx + j].value = (1.0 - abs(2.0 * j / (nx - 1) - 1.0)) * ends
    m = bpy.data.materials.new(name); m.use_nodes = True
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    N, L = m.node_tree.nodes, m.node_tree.links
    bs = N["Principled BSDF"]; bs.inputs["Base Color"].default_value = vkit.srgb(col); bs.inputs["Roughness"].default_value = 0.8
    bs.inputs["Specular IOR Level"].default_value = 0.2
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "tv"
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.05; mr.inputs["From Max"].default_value = 0.55
    mr.inputs["To Max"].default_value = 0.62
    L.new(a.outputs["Fac"], mr.inputs["Value"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(mr.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(bs.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    ob.data.materials.append(m)
    vkit.copy_weights(ob, bm, rig, k=3)
    return ob


def scalp_cover(bm, rig, name, dark, light, hairline=0.050):
    """A hair-coloured layer over the whole scalp, by region (dkit.scalp_cap's ray test left bands of bare skin under the
    combed-back short04 cut): the skull above the forehead hairline, the back of the head down to the nape, ears clear."""
    hi = vkit.head_info(bm, rig, 0.0)
    hw = vkit.bone_weight(bm, ["head"]); nw = vkit.bone_weight(bm, ["neck*"])
    ez = hi["eye_z"]
    def sel(i, p):
        if abs(p.x - hi["cx"]) > hi["a"] * 0.80 and ez - 0.07 < p.z < ez + 0.045 and abs(p.y - hi["cy"]) < 0.05:
            return False                                       # ears
        if hw[i] + nw[i] < 0.6:
            return False
        if p.y > hi["cy"] + 0.01:                              # back of the head, down to the nape hairline
            return p.z > ez - 0.075
        rise = hairline + 0.02 * ((p.x - hi["cx"]) / max(0.03, hi["a"])) ** 2      # temples sit a little higher
        return p.z > ez + rise
    ob = vkit.shell(bm, rig, name, sel, dkit.streak_mat(name, dark, light), offset=0.0022, smooth=0, thick=0.0, subdiv=1, hide=True)
    # the skin under the layer is masked (the crown's skin came through it, round 2); erode the mask by one ring so the
    # faces it removes stay under the layer, with no notches at its edge
    vg = bm.vertex_groups.get("LK_" + name.split(".")[-1])
    if vg:
        me = bm.data
        hid = {v.index for v in me.vertices if any(g.group == vg.index and g.weight > 0.5 for g in v.groups)}
        nb = {}
        for e in me.edges:
            a, c = e.vertices; nb.setdefault(a, []).append(c); nb.setdefault(c, []).append(a)
        keep = {i for i in hid if all(j in hid for j in nb.get(i, []))}
        vg.remove(list(hid - keep))
        print("SCALP mask", len(hid), "->", len(keep))
    # match the body's subdivision, or the finer skin surface comes through the coarser layer at the crown
    bsub = next((m for m in bm.modifiers if m.type == "SUBSURF"), None)
    if bsub:
        sd_ = ob.modifiers.get("sub"); sd_.levels = bsub.levels; sd_.render_levels = bsub.render_levels
        print("SCALP subdiv", bsub.levels, bsub.render_levels)
    at = ob.data.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    for v in ob.data.vertices:
        at.data[v.index].vector = v.co
    return ob


def side_part(hair, bm, rig, side=1.0, off=0.026):
    """A side parting on a short cut: a thin line of scalp colour, the hair pressed in along it."""
    hi = vkit.head_info(bm, rig, 0.0)
    vkit.hair_parting(hair, hi["cx"] + side * off, hi["front"], hi["cy"] + 0.01, hi["eye_z"] + 0.055, width=0.0011, groove=0.0016, scalp="#3b2a20")


def dhoti(name, spec, cloth, border, hem=lambda r: r.data.bones["foot.L"].head_local.z + 0.012, band_w=0.026, pleat=(-90.0, 24.0, 7, 0.026)):
    """Ankle-length dhoti with front pleats (Dharmapada round-2 folds, back fold valley)."""
    # dkit.dhoti_man, but with 64 rings (round 2: with the default 38, a 2-3 cm woven border was smeared over a 2.5 cm ring
    # step into a pink haze)
    bm, rig = vkit.make_human(spec)
    vkit.add_expressions2(bm, "asian")
    H = vkit.height(bm)
    mat = vkit.border_mat(name + ".dhoti", cloth[0], cloth[1], "plain", band=border[0], line=border[1], motif=border[2], pitch=0.028)
    zt = H * 0.598
    vkit.crease_shade(mat, 0.55, tint=(0.50, 0.48, 0.47))
    hem_z = hem(rig) if callable(hem) else hem
    full = (zt - hem_z) / zt
    vkit.wrap(bm, rig, name + ".dhoti", zt, hem_z, mat, edge=-128.0, border=band_w, edge_border=0.022, pleat=pleat, folds=(8, 0.022), taper=0.22,
              gap=0.014, valley=(0.034 * min(1.0, full * 1.4), 30.0), nrings=64, nseg=240)
    return bm, rig, H, zt, dkit.dhoti_obj(rig, name)


# ================================================================ 1. Elder (~65)
def elder():
    name = "KurtaElder"
    bm, rig, H, zt, dh = dhoti(name, {"name": name, "sex": "male", "age": 0.82, "weight": 0.34, "muscle": 0.42, "height": 0.42, "hair": "short01",
                                      "haircol": "#ffffff", "browcol": "#cfcac0", "brows": "eyebrow011", "skin": "middleage_asian_male",
                                      "tint": (0.56, 0.41, 0.32), "race": IND3, "face_seed": 611, "face_amount": 1.05,
                                      "targets": [("head", "head-age-incr", 0.35), ("cheek", "l-cheek-bones-incr", 0.3), ("cheek", "r-cheek-bones-incr", 0.3)]},
                               ("#f3f0e6", "#e7e2d4"), ("#7d1622", "#a8252c", "#7d1622"), band_w=0.030)
    vkit.blend_skin(bm, "old_asian_male", 0.45)                      # the lines of age without the old skin's orange
    vkit.hair_tone(vkit.part(rig, "short01"), "#77726b", "#dcd8d0")
    dkit.fuzzy_mustache(bm, rig, name + ".mustache", "#9a9387", "#dcd6ca", light_share=0.6, count=420, width=0.036, full=0.85, droop=0.007,
                        tip_up=0.0, length=0.0065)
    km = kurta_mat(name + ".kurta", "#ece6d5")
    ob, surf = kurta(bm, rig, name, km, dh, sleeve="long", neck="band", nbuttons=3,
                     button_mat=vkit.plain_mat(name + ".button", "#e8e2d2", rough=0.4))
    # Odia gamchha (red check with cream lines) over the right shoulder
    chk = vkit.check_mat(name + ".cloth", "#b62126", "#f1e3c2", "#f1e3c2", pitch=0.034, lw=0.11)
    dkit.shoulder_cloth(bm, rig, surf, name + ".cloth", -1, chk, zt, width=0.080, front=0.12, back=0.30, thick=0.003)
    return finish(rig, name)


# ================================================================ 2. Middle-aged (~45)
def mid():
    name = "KurtaMid"
    bm, rig, H, zt, dh = dhoti(name, {"name": name, "sex": "male", "age": 0.655, "weight": 0.60, "muscle": 0.55, "height": 0.46, "hair": "short04",
                                      "haircol": "#ffffff", "browcol": "#120d0a", "brows": "eyebrow005", "skin": "middleage_asian_male",
                                      "tint": (0.54, 0.37, 0.26), "race": IND2, "face_seed": 633,
                                      "targets": [("stomach", "stomach-pregnant-incr", 0.22), ("neck", "neck-scale-horiz-incr", 0.2)]},
                               ("#ede2c4", "#e0d3ae"), ("#5c2d14", "#c9a24a", "#ede2c4"), band_w=0.03)
    hair = vkit.part(rig, "short04")
    vkit.hair_tone(hair, "#0e0b09", "#4f4943")
    scalp_cover(bm, rig, name + ".scalp", "#0e0b09", "#3a342f")
    dkit.fuzzy_mustache(bm, rig, name + ".mustache", "#16120f", "#4a423b", light_share=0.12, count=420, length=0.0058, width=0.035, full=1.0, droop=0.006)
    km = kurta_mat(name + ".kurta", "#d99a2b")
    ob, surf = kurta(bm, rig, name, km, dh, sleeve="long", neck="round", nbuttons=2, placket_len=0.15,
                     button_mat=vkit.plain_mat(name + ".button", "#5a3a20", rough=0.4))
    so, st = sandal_mats(name, "#5e3b22", "#3f2414")
    for sd in (1, -1):
        vkit.sandal(bm, rig, sd, so, st)
    return finish(rig, name)


# ================================================================ 3. Young man (~25)
def young():
    name = "KurtaYoung"
    bm, rig, H, zt, dh = dhoti(name, {"name": name, "sex": "male", "age": 0.50, "weight": 0.32, "muscle": 0.58, "height": 0.52, "hair": "short02",
                                      "haircol": "#120d0a", "browcol": "#120d0a", "brows": "eyebrow003", "skin": "young_asian_male",
                                      "tint": (0.62, 0.44, 0.31), "race": IND, "face_seed": 702,
                                      "targets": [("cheek", "l-cheek-volume-decr", 0.3), ("cheek", "r-cheek-volume-decr", 0.3)]},
                               ("#f4f1e8", "#e9e5d8"), ("#20232a", "#a8252c", "#20232a"), band_w=0.026)
    side_part(vkit.part(rig, "short02"), bm, rig, side=1.0)
    km = kurta_mat(name + ".kurta", "#a3c3de")
    ob, surf = kurta(bm, rig, name, km, dh, sleeve="rolled", neck="band", nbuttons=3,
                     button_mat=vkit.plain_mat(name + ".button", "#f2efe8", rough=0.35))
    so, st = sandal_mats(name, "#7a5232", "#4d2f19")
    for sd in (1, -1):
        vkit.sandal(bm, rig, sd, so, st)
    return finish(rig, name)


# ================================================================ 4. Devotee / pilgrim (~50)
def pilgrim():
    name = "KurtaPilgrim"
    bm, rig, H, zt, dh = dhoti(name, {"name": name, "sex": "male", "age": 0.69, "weight": 0.48, "muscle": 0.45, "height": 0.43, "hair": "short01",
                                      "haircol": "#ffffff", "browcol": "#17120f", "brows": "eyebrow007", "skin": "middleage_caucasian_male",
                                      "tint": (0.60, 0.42, 0.31), "race": IND3, "face_seed": 677},
                               ("#f4f1e8", "#e8e3d5"), ("#a8182c", "#d1a33a", "#a8182c"), band_w=0.034)
    vkit.blend_skin(bm, "old_asian_male", 0.2)
    vkit.hair_tone(vkit.part(rig, "short01"), "#16120f", "#7d776f")
    km = kurta_mat(name + ".kurta", "#f1eee5")
    ob, surf = kurta(bm, rig, name, km, dh, sleeve="long", neck="round", nbuttons=2, placket_len=0.16,
                     button_mat=vkit.plain_mat(name + ".button", "#f4f1ea", rough=0.35))
    B = rig.data.bones
    # Sambalpuri ikat stole over both shoulders, the ends down the front to the hips
    # (round 1 read as a waistcoat: now close to the neck and worn unevenly - the left end long in front, the right end
    # short in front and thrown back over the shoulder)
    W = 0.095
    ik = ikat_mat(name + ".cloth_stole", W)
    vkit.crease_shade(ik, 0.35)
    strips = []
    xs = abs(B["upperarm01.L"].head_local.x)
    shz = B["shoulder01.L"].head_local.z
    x_out = xs - 0.030; x_in = x_out - W; xc = (x_in + x_out) / 2
    for sd, fr in ((-1, -0.04), (1, -0.14)):
        def xfn(jf, part_, z):
            # gathered narrow over the shoulder, opening out below; the front ends drift a little toward the middle; on
            # the back both halves slant in to cross low between the shoulder blades (the stole lies round the back)
            if part_ == "front":
                g = sm((shz - 0.03 - z) / 0.22)
                return (0.5 - jf) * 0.040 * (1.0 - g) - 0.016 * sm((shz - 0.14 - z) / 0.35)
            if part_ == "top":
                return (0.5 - jf) * 0.040
            g = sm((shz - 0.02 - z) / 0.17)
            return (0.5 - jf) * 0.040 * (1.0 - g) - (xc - 0.012) * g
        st_ = vkit.shoulder_strip(bm, rig, surf, name + ".cloth_stole" + ("L" if sd > 0 else "R"), sd, x_in, x_out, zt + fr, shz - 0.20, ik,
                                  ncol=15, offset=0.005, thick=0.0025, xfn=xfn, folds=4, fold_h=0.006, ripple=0.0035)
        strips.append(st_)
        surf.add(st_)
    L_ = max(max(d.value for d in s_.data.attributes["su"].data) for s_ in strips)
    ik.node_tree.nodes["STOLE_LEN"].outputs[0].default_value = L_
    # tulsi mala hanging to the chest
    pts, dirs = dkit.hang_loop(bm, rig, surf, B["neck01"].head_local.z - 0.20 * H / 1.72, offset=0.004, lift=0.0045)
    tul = vkit.plain_mat(name + ".tulsi", "#7d5b3c", rough=0.6, bump=0.6, bump_scale=2500)
    bd = vkit.beads(name + ".tulsi_mala", pts, 0.0034, tul, spacing=0.0074)
    vkit.copy_weights(bd, bm, rig, k=3)
    tilak(bm, rig, name + ".tilak")
    return finish(rig, name)


BUILDERS = {"KurtaElder": elder, "KurtaMid": mid, "KurtaYoung": young, "KurtaPilgrim": pilgrim}

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv and not argv[0].startswith("--") else os.path.join(HERE, "out", "kurta_chars.blend")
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
