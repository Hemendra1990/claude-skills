# chars.py - builds the cast of the Lingaraj short (realistic MPFB people + fitted costume geometry) into one .blend:
# one collection CH_<Name> per character, rig at the origin facing -Y, rest pose stored.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --python chars.py -- [out/chars.blend] [--only Officer,Clerk]
# (no --factory-startup: MPFB must load). Characters: Officer Clerk Gatekeeper VisitorW VisitorM FlowerSeller PotMan OldWoman Boy
import bpy, sys, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vkit, poses
from mathutils import Vector, Matrix

V = Vector
CAU = {"african": 0.0, "asian": 0.0, "caucasian": 1.0}
IND = {"african": 0.35, "asian": 0.22, "caucasian": 0.43}
EAS = {"african": 0.0, "asian": 1.0, "caucasian": 0.0}
AFR = {"african": 0.8, "asian": 0.0, "caucasian": 0.2}
EYES = vkit.MPFB_USER + "/eyes/materials/%s_eye.png"
BUILT = []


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
    rig["lingaraj_char"] = name
    BUILT.append((name, rig))
    return rig


def torso_c(bm, z):
    rx, ry, c = vkit.ring_radius(bm, z)
    return rx, ry, c


def bone_parent(ob, rig, bone, world):
    """Parent a prop to a bone so that, in the rig's CURRENT pose (channel values, no depsgraph), it sits at `world`."""
    ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
    ob.matrix_parent_inverse = Matrix.Identity(4)
    pm = rig.matrix_world @ poses.pmat(rig, bone) @ Matrix.Translation((0, rig.data.bones[bone].length, 0))
    ob.matrix_basis = pm.inverted() @ world


def rigid(ob, bm, rig, at):
    vkit.copy_weights(ob, bm, rig, rigid_at=at)
    return ob


def brass(name):
    return vkit.metal_mat(name, "#c9972e", 0.3)


# ================================================================ 1. Officer
TORSO_BONES = ["spine*", "clavicle.*", "breast.*", "root", "pelvis.*", "upperleg*"]
HAND_BONES = ["wrist.*", "finger*", "metacarpal*"]


def arm_cut(rig, bone_a, bone_b, frac):
    """Cutting planes across both arms: at `frac` of the way from bone_a's head to bone_b's head. Returns {side: (point, axis)}."""
    B = rig.data.bones; out = {}
    for sd, sfx in ((1, ".L"), (-1, ".R")):
        a = B[bone_a + sfx].head_local; b = B[bone_b + sfx].head_local
        out[sd] = (a.lerp(b, frac), (b - a).normalized())
    return out


def officer():
    name = "Officer"
    bm, rig = vkit.make_human({"name": name, "sex": "male", "age": 0.80, "weight": 1.0, "muscle": 0.45, "height": 0.51, "hair": "short01",
                               "haircol": "#ffffff", "browcol": "#ffffff", "brows": "eyebrow006", "mhclothes": ["male_casualsuit05", "shoes03"],
                               "skin": "middleage_caucasian_male", "tint": (1.0, 0.86, 0.77), "race": CAU, "face_seed": 41,
                               "targets": [("head", "head-age-incr", 0.5), ("head", "head-fat-incr", 0.45), ("cheek", "l-cheek-volume-incr", 0.4),
                                           ("cheek", "r-cheek-volume-incr", 0.4), ("neck", "neck-double-incr", 0.5), ("chin", "chin-jaw-drop-incr", 0.25)]})
    vkit.add_expressions2(bm, "caucasian")
    vkit.blend_skin(bm, "old_caucasian_male", 0.38)                 # faint lines of a man near fifty
    eyes = vkit.child(bm, "high-poly")
    vkit.set_image(eyes, EYES % "blue"); vkit.eye_tone(eyes, grey=0.38, value=0.82)
    hair = vkit.part(rig, "short01")
    vkit.hair_tone(hair, "#6a645c", "#dcd8d0")                      # grey at the temples (all that shows under the helmet)
    vkit.hair_tone(vkit.child(bm, "eyebrow"), "#5e564c", "#a89f92")
    B = rig.data.bones
    neck = B["neck01"].head_local
    co = vkit.body_co(bm)
    # the padded MakeHuman jacket is dropped; only its trousers stay
    suit = vkit.part(rig, "casualsuit")
    vkit.dye_parts(suit, [(lambda d: d["mn"].z < 0.5, {"base": "#9c8658", "keep": 0.3}), (lambda d: True, {"delete": True})])
    ttop = max((suit.matrix_world @ v.co).z for v in suit.data.vertices)
    bm.vertex_groups["Delete.male_casualsuit05"].remove([v.index for v in bm.data.vertices if co[v.index].z > ttop - 0.015])
    vkit.dye_parts(vkit.part(rig, "shoes"), [(lambda d: True, {"base": "#6a3d20", "keep": 0.85, "rough": 0.4, "sheen": 0.0})])
    zb = B["root"].head_local.z + 0.135
    rx, ry, c = torso_c(bm, zb)
    KH = "#a58c58"
    kh = vkit.cloth_mat(name + ".khaki", KH, KH, "plain", rough=0.88, sheen=0.08)
    kh2 = vkit.cloth_mat(name + ".khaki_flap", "#9a824f", "#9a824f", "plain", rough=0.88, sheen=0.08)
    # tailored tunic: the torso and arms of the body itself, relaxed and eased out, cuffs square at the wrist
    tw = vkit.bone_weight(bm, TORSO_BONES); aw = vkit.bone_weight(bm, vkit.ARM_BONES); hw = vkit.bone_weight(bm, HAND_BONES)
    cuff = arm_cut(rig, "lowerarm01", "wrist", 0.93)
    zcut = zb - 0.035
    Pn = V((neck.x, neck.y, neck.z + 0.004)); nn = V((0, -0.30, 1.0)).normalized()
    def at_neck(p):
        return (p.x - neck.x) ** 2 + (p.y - neck.y) ** 2 < 0.13 ** 2 and neck.z - 0.07 < p.z < neck.z + 0.06
    def sel(i, p):
        if aw[i] >= 0.5:
            P, ax = cuff[1 if p.x > 0 else -1]
            return hw[i] < 0.6 and (p - P).dot(ax) <= 0.03
        if at_neck(p) and (p - Pn).dot(nn) <= 0.02:
            return True
        return tw[i] + aw[i] >= 0.35 and p.z >= zcut - 0.03
    def snap(i, p):
        if aw[i] >= 0.5:
            P, ax = cuff[1 if p.x > 0 else -1]
            d = (p - P).dot(ax)
            return p - ax * d if d > 0 else None
        if at_neck(p) and (p - Pn).dot(nn) > 0:
            return p - nn * (p - Pn).dot(nn)
        return V((p.x, p.y, zcut)) if p.z < zcut else None
    tunic = vkit.shell(bm, rig, name + ".tunic", sel, kh, offset=lambda i, p: 0.013 + 0.005 * min(1.0, aw[i] * 1.5), smooth=10, thick=0.003, snap=snap)
    # the skirt of the tunic hangs from the belt line over the trousers
    zc = B["upperleg01.L"].head_local.z
    skirt = vkit.wrap(bm, rig, name + ".tunic_skirt", zb - 0.004, zc - 0.075, kh, gap=0.027, top_gap=0.016, nseg=144, nrings=14, taper=-0.14,
                      pleat=(-90.0, 20.0, 1, 0.0), folds=(5, 0.002), edge=None, border=0.0, hide=False)
    surf = vkit.Surf(bm, extra=[tunic, skirt, suit])
    hem = zc - 0.075
    # button placket down the front
    pl = vkit.front_panel(surf, name + ".placket", lambda z: (-0.020, 0.024), hem + 0.012, neck.z - 0.03, nz=46, nx=5, offset=0.003, relax=6)
    pl.data.materials.append(kh2)
    vkit.copy_weights(pl, bm, rig)
    so = pl.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.002; so.offset = 1.0
    br = brass(name + ".brass")
    # four flat patch pockets with flaps
    zc1 = neck.z - 0.165
    for sd in (1, -1):
        xa, xb = (0.050, 0.150) if sd > 0 else (-0.150, -0.050)
        vkit.patch_pocket(bm, rig, surf, name + ".pocket_chest" + ("L" if sd > 0 else "R"), xa, xb, zc1 - 0.115, zc1, kh, kh2, br, flap=0.034)
        xa, xb = (0.055, 0.175) if sd > 0 else (-0.175, -0.055)
        vkit.patch_pocket(bm, rig, surf, name + ".pocket_hip" + ("L" if sd > 0 else "R"), xa, xb, zb - 0.185, zb - 0.052, kh, kh2, br, flap=0.04)
    surf.add(pl)
    # stand collar: one clean band round the neck, its lower edge level on the tunic
    n = V((0, -0.30, 1.0)).normalized()
    vkit.band(bm, rig, surf, name + ".collar", V((neck.x, neck.y + 0.004, neck.z + 0.012)), n, V((0, -1, 0)), kh2, width=(-0.024, 0.027),
              nw=6, offset=0.004, thick=0.004, pad=0.03, relax=8)
    # belt + buckle
    leather = vkit.plain_mat(name + ".leather", "#5a3118", rough=0.5, bump=0.15, bump_scale=500, spec=0.25)
    vkit.band(bm, rig, surf, name + ".belt", V((c.x, c.y, zb)), V((0, 0, 1)), V((0, -1, 0)), leather, width=(-0.022, 0.022), nu=120,
              nw=5, offset=0.006, thick=0.004, relax=10, pad=0.06)
    hf = surf.enter(V((c.x, -1, zb)), V((0, 1, 0)))
    yb = hf[0].y - 0.014
    buck = vkit.join([vkit.prim("cube", "b1", (c.x, yb, zb), (0.030, 0.004, 0.029), mat=br, bevel=0.003, smooth=False),
                      vkit.prim("cube", "b2", (c.x, yb - 0.003, zb), (0.019, 0.004, 0.018), mat=leather, smooth=False),
                      vkit.prim("cube", "b3", (c.x, yb - 0.006, zb), (0.004, 0.003, 0.024), mat=br, smooth=False)], name + ".buckle")
    rigid(buck, bm, rig, (c.x, hf[0].y + 0.03, zb))
    # cross strap: belt at the left hip, up over the right shoulder, down the back. It takes the weights of the body right
    # under it - the same weights the tunic has - so it stays on the shoulder whatever the arm does.
    shz = max(B["shoulder01.R"].head_local.z, B["clavicle.R"].tail_local.z)
    P1 = V((-0.105, c.y, shz)); P2 = V((rx * 0.80, c.y, zb + 0.035))
    ax = (P1 - P2).normalized()
    pn = ax.cross(V((0, 1, 0))).normalized()
    rows, dirs, closed = vkit.band_loop(surf, (P1 + P2) / 2, pn, V((0, -1, 0)), width=(-0.014, 0.014), nu=120, nw=4, offset=0.004, relax=2, pad=0.06)
    ok = [sum(q.z for q in r) / len(r) >= zb + 0.006 for r in rows]
    n_ = len(rows)
    st0 = next(i for i in range(n_) if ok[i] and not ok[i - 1])
    run = []
    i = st0
    while ok[i % n_] and len(run) < n_:
        run.append(i % n_); i += 1
    strap = vkit.grid_mesh(name + ".strap", [rows[i] for i in run], outward=lambda i, j: dirs[run[i]])
    strap.data.materials.append(leather)
    vkit.copy_weights(strap, bm, rig, k=3)
    so = strap.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.003; so.offset = 1.0
    sd_ = strap.modifiers.new("sub", "SUBSURF"); sd_.levels = 1; sd_.render_levels = 1
    # four brass buttons down the front, between the collar and the belt
    zt = neck.z - 0.075
    bobjs = []
    for k in range(4):
        z = zt - (zt - (zb + 0.055)) * k / 3.0
        h = surf.enter(V((0.002, -1, z)), V((0, 1, 0)))
        bobjs.append(vkit.prim("sphere", "bt%d" % k, (0.002, h[0].y - 0.003, z), (0.0125, 0.006, 0.0125), mat=br, seg=16, rings=8))
    btn = vkit.join(bobjs, name + ".buttons")
    vkit.copy_weights(btn, bm, rig, k=2)
    vkit.pith_helmet(bm, rig, hair)
    vkit.mustache2(bm, rig, "#8d8478", width=0.040, droop=0.0065, tip_up=0.0, bushy=True)
    return finish(rig, name)


# ================================================================ 2. Clerk
def clerk():
    name = "Clerk"
    bm, rig = vkit.make_human({"name": name, "sex": "male", "age": 0.52, "weight": 0.28, "muscle": 0.4, "height": 0.465, "hair": "short02",
                               "haircol": "#ffffff", "browcol": "#7a5a34", "brows": "eyebrow003", "mhclothes": ["male_elegantsuit01", "shoes04"],
                               "skin": "young_caucasian_male", "tint": (1.0, 0.93, 0.9), "race": CAU, "face_seed": 52})
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "blue")
    hair = vkit.part(rig, "short02")
    vkit.hair_tone(hair, "#5a3d1f", "#c8a468")
    suit = vkit.part(rig, "elegantsuit")
    vkit.dye_parts(suit, [(lambda d: d["mn"].z < 0.5, {"base": "#efece3", "keep": 0.45, "lo": 0.5}),
                          (lambda d: True, {"base": "#141d40", "keep": 0.7, "orig_above": 0.10})])
    vkit.flat_hat(bm, rig, hair, rise=0.054, crown=0.082, brim=0.062, band="#b3122e", name="boater")
    # cash box: wooden, brass corners, carried by its handle in the left hand
    import sheetlib
    sheetlib.POSE[name](rig)
    grip = (poses.head_of(rig, "finger3-2.L") + poses.head_of(rig, "finger3-1.L")) / 2 + poses.palm_normal(rig, "L") * 0.018
    wood = vkit.wood_mat(name + ".wood"); br = brass(name + ".brass")
    bw, bd, bh = 0.30, 0.17, 0.15            # along Y, across X, tall
    cz = -0.035 - bh / 2
    parts = [vkit.prim("cube", "box", (0, 0, cz), (bd / 2, bw / 2, bh / 2), mat=wood, bevel=0.004, smooth=False)]
    for sx_ in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                parts.append(vkit.prim("cube", "cn", (sx_ * (bd / 2 - 0.012), sy * (bw / 2 - 0.012), cz + sz * (bh / 2 - 0.012)), (0.0145, 0.0145, 0.0145), mat=br, bevel=0.002, smooth=False))
    parts.append(vkit.prim("cube", "lid", (0, 0, cz + bh / 2 - 0.035), (bd / 2 + 0.0015, bw / 2 + 0.0015, 0.002), mat=br, smooth=False))
    parts.append(vkit.prim("cube", "lock", (-bd / 2 - 0.002, 0, cz + bh / 2 - 0.045), (0.003, 0.02, 0.024), mat=br, smooth=False))
    parts.append(vkit.prim("torus", "handle", (0, 0, cz + bh / 2 + 0.006), (0.045, 0.045, 0.045), rot=(0, math.radians(90), math.radians(90)), mat=br, R=1.0, r=0.13, seg=24, rseg=8))
    box = vkit.join(parts, name + ".cashbox")
    bone_parent(box, rig, "wrist.L", Matrix.Translation(grip))
    return finish(rig, name)


# ================================================================ shared: dhoti men
def dhoti_man(name, spec, dhoti, hem_z, border, hair_tone=None):
    bm, rig = vkit.make_human(spec)
    H = vkit.height(bm)
    mat = vkit.border_mat(name + ".dhoti", dhoti[0], dhoti[1], "plain", band=border[0], line=border[1], motif=border[2], pitch=0.028)
    zt = H * 0.598
    vkit.crease_shade(mat, 0.30)
    w = vkit.wrap(bm, rig, name + ".dhoti", zt, hem_z, mat, edge=-128.0, border=0.05, edge_border=0.032, pleat=(-90.0, 24.0, 7, 0.024),
                  folds=(11, 0.012), taper=0.22)
    return bm, rig, H, zt


def shoulder_cloth(bm, rig, surf, name, side, mat, zt, width=0.085, front=0.10, back=0.30, thick=0.006, inset=0.028):
    B = rig.data.bones
    sfx = ".L" if side > 0 else ".R"
    xs = abs(B["upperarm01" + sfx].head_local.x)
    hi = vkit.head_info(bm, rig, -0.09)          # neck width near the jaw line
    x_out = xs - inset; x_in = x_out - width
    shz = B["shoulder01" + sfx].head_local.z
    vkit.crease_shade(mat, 0.35)
    ob = vkit.shoulder_strip(bm, rig, surf, name, side, x_in, x_out, zt + front, shz - back, mat, ncol=13, offset=0.006, thick=thick,
                             folds=3, fold_h=0.0075, ripple=0.0022)
    return ob


# ================================================================ 3. Gatekeeper
def gatekeeper():
    name = "Gatekeeper"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.73, "weight": 0.52, "muscle": 0.5, "height": 0.48, "hair": "short01",
                                      "haircol": "#ffffff", "browcol": "#3a3632", "brows": "eyebrow001", "skin": "middleage_asian_male",
                                      "tint": (0.66, 0.47, 0.34), "race": IND, "face_seed": 63},
                               ("#f6f3ea", "#ebe6d8"), 0.085, ("#b3122e", "#d9a92e", "#d9a92e"))
    vkit.hair_tone(vkit.part(rig, "short01"), "#4a4743", "#b4b0a8")
    B = rig.data.bones
    surf = vkit.Surf(bm)
    neck = B["neck01"].head_local
    rx, ry, c = torso_c(bm, zt)
    # sacred thread: left shoulder to right hip, a full loop round the back
    top = surf.enter(V((0.088, neck.y + 0.01, 2.2)), V((0, 0, -1)), 2.2)[0]
    P1 = V((top.x, c.y, top.z)); P2 = V((-rx * 0.97, c.y, zt + 0.035))
    ax = (P1 - P2).normalized(); pn = V((0, 1, 0)).cross(ax).normalized()
    Cc = (P1 + P2) / 2
    rows, dirs, closed = vkit.band_loop(surf, Cc, pn, V((0, -1, 0)), width=(0.0, 0.0001), nu=160, nw=2, offset=0.0035, relax=3)
    pts = [r[0] for r in rows]
    th = vkit.tube_mesh(name + ".thread", pts, dirs, 0.0024, nseg=8, closed=True)
    th.data.materials.append(vkit.cloth_mat(name + ".thread", "#f4f1e8", "#d8d2c2", "stripes", scale=900, rough=0.9, sheen=0.1))
    vkit.copy_weights(th, bm, rig)
    surf.add(th)
    # one string of brown beads at the base of the neck
    hi = vkit.head_info(bm, rig, -0.10)
    lp = vkit.neck_loop(surf, V((neck.x, neck.y + 0.02, neck.z - 0.035)), n=96, lift=0.0045)
    bd = vkit.beads(name + ".beads", lp, 0.0048, vkit.plain_mat(name + ".beads", "#5b3418", rough=0.35, bump=0.3, bump_scale=900))
    vkit.copy_weights(bd, bm, rig, k=3)
    # saffron-yellow checked cotton cloth folded over the left shoulder
    chk = vkit.check_mat(name + ".cloth", "#e9a21c", "#b8431a", "#7a2410", pitch=0.021)
    shoulder_cloth(bm, rig, surf, name + ".cloth", +1, chk, zt, width=0.082, front=0.10, back=0.36, inset=0.034, thick=0.008)
    return finish(rig, name)


# ================================================================ 7. Man with the brass water pot
def potman():
    name = "PotMan"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.615, "weight": 0.42, "muscle": 0.62, "height": 0.415, "hair": "short02",
                                      "haircol": "#120d0a", "brows": "eyebrow004", "skin": "young_asian_male",
                                      "tint": (0.60, 0.42, 0.30), "race": {"african": 0.42, "asian": 0.18, "caucasian": 0.40}, "face_seed": 77},
                               ("#eadfbe", "#dccf9f"), 0.23, ("#2a6a3a", "#d9a92e", "#f3ead0"))
    surf = vkit.Surf(bm)
    red = vkit.check_mat(name + ".cloth", "#b81f24", "#f1e3c0", "#f1e3c0", pitch=0.034, lw=0.10)
    shoulder_cloth(bm, rig, surf, name + ".cloth", -1, red, zt, width=0.075, front=0.16, back=0.26, thick=0.007)
    vkit.mustache2(bm, rig, "#1a1512", width=0.033, full=0.9, tip_up=0.0, droop=0.006)
    import sheetlib
    sheetlib.POSE[name](rig)
    pL = (poses.head_of(rig, "finger3-1.L") + poses.head_of(rig, "wrist.L")) / 2 + poses.palm_normal(rig, "L") * 0.012
    pR = (poses.head_of(rig, "finger3-1.R") + poses.head_of(rig, "wrist.R")) / 2 + poses.palm_normal(rig, "R") * 0.012
    R = (pL - pR).length / 2 - 0.002
    pot = brass_pot(name + ".pot", brass(name + ".brass"), R)
    hold_between(rig, pot, R, up=0.03)
    return finish(rig, name)


def brass_pot(name, mat, R=0.085):
    prof = [(0.02, 0.0), (0.55, 0.0), (0.82, 0.10), (1.0, 0.42), (0.97, 0.66), (0.72, 0.98), (0.50, 1.14), (0.47, 1.26), (0.56, 1.42), (0.70, 1.50), (0.72, 1.53),
            (0.60, 1.50), (0.44, 1.30), (0.42, 1.2), (0.02, 1.15)]
    ob = vkit.lathe(name, [(r * R, z * R - 0.75 * R) for r, z in prof], nseg=48)
    ob.data.materials.append(mat)
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
    return ob


def hold_between(rig, ob, radius, up=0.0, fwd=0.0):
    """Put a round prop between the two palms (rig already in its carrying pose) and parent it to the right hand."""
    pL = (poses.head_of(rig, "finger3-1.L") + poses.head_of(rig, "wrist.L")) / 2 + poses.palm_normal(rig, "L") * 0.012
    pR = (poses.head_of(rig, "finger3-1.R") + poses.head_of(rig, "wrist.R")) / 2 + poses.palm_normal(rig, "R") * 0.012
    mid = (pL + pR) / 2
    print("NOTE hold", ob.name, "palm gap %.3f prop diameter %.3f" % ((pL - pR).length, 2 * radius))
    bone_parent(ob, rig, "wrist.R", Matrix.Translation(mid + V((0, -fwd, up))))
    return (pL - pR).length


# ================================================================ sari-style women (wrap + blouse + one shoulder drape, no veil)
def sari_woman(name, spec, col, border, blouse, hairkey):
    spec = dict(spec); spec["mhclothes"] = ["female_sportsuit01"]
    bm, rig = vkit.make_human(spec)
    B = rig.data.bones
    H = vkit.height(bm)
    suit = vkit.part(rig, "sportsuit")
    isl = vkit.islands(suit)
    legz = max(d["mx"].z for d in isl if d["mn"].z < 0.4)
    vkit.dye_parts(suit, [(lambda d: d["mn"].z < 0.4, {"delete": True}), (lambda d: True, dict(blouse, keep=blouse.get("keep", 0.5)))])
    zt = max(H * 0.615, legz + 0.03)
    mat = vkit.border_mat(name + ".sari", col[0], col[1], col[2], scale=col[3], band=border[0], line=border[1], motif=border[2], pitch=0.03,
                          lines=((0.05, 0.16), (0.84, 0.95)))
    vkit.crease_shade(mat, 0.30)
    sari = vkit.wrap(bm, rig, name + ".sari", zt, 0.05, mat, edge=None, border=0.075, pleat=(-90.0, 30.0, 9, 0.030), folds=(13, 0.013), taper=0.05, gap=0.016)
    surf = vkit.Surf(bm, extra=[suit, sari])            # the drape and the fall lie over the skirt, not inside it
    rx, ry, c = torso_c(bm, zt)
    # the drape: from the right hip across the chest to the left shoulder...
    top = surf.enter(V((0.105, c.y, 2.2)), V((0, 0, -1)), 2.2)[0]
    P1 = V((top.x, c.y, top.z)); P2 = V((-rx * 0.9, c.y, zt + 0.01))
    ax = (P1 - P2).normalized(); pn = V((0, 1, 0)).cross(ax).normalized()        # pn points down and to her left
    Cc = (P1 + P2) / 2
    arc = (12.0, -183.0)
    def wfn(u):
        ang = arc[0] + (arc[1] - arc[0]) * u
        k = max(0.0, min(1.0, (-ang - 98.0) / 42.0)); k = k * k * (3 - 2 * k)      # gathers toward the shoulder, on the arm side of the neck
        k0 = max(0.0, min(1.0, (ang + 40.0) / 52.0))                               # and a little at the hip
        lo = -0.105 * (1.0 - 0.25 * k0) * (1.0 - k) + 0.004 * k
        hi = 0.115 * (1.0 - 0.25 * k0) * (1.0 - k) + 0.072 * k
        return (lo, hi)
    nu, nw = 110, 23
    rows, dirs, closed = vkit.band_loop(surf, Cc, pn, V((-1, 0, -0.6)), nu=nu, nw=nw, offset=0.007, arc=arc, relax=7, wfn=wfn, pad=0.05)
    for i, r in enumerate(rows):                                                    # soft pleats running along the drape
        for j in range(nw):
            r[j] = r[j] + dirs[i] * (0.0065 * math.sin(j * 1.25 + 0.6 + i * 0.02) + 0.0065)
    for r in rows:                                                                  # tucked in under the waist of the wrap
        for j in range(nw):
            if r[j].z < zt + 0.004:
                q = r[j]; d = V((q.x - c.x, q.y - c.y, 0.0))
                d = d.normalized() if d.length > 1e-6 else V((0, -1, 0))
                r[j] = V((q.x, q.y, min(q.z, zt - 0.04))) - d * 0.05
    dr = vkit.grid_mesh(name + ".drape", rows, outward=lambda i, j: dirs[i])
    L = [0.0]
    for i in range(1, len(rows)):
        L.append(L[-1] + (rows[i][nw // 2] - rows[i - 1][nw // 2]).length)
    for nm, fn in (("hem", lambda i, j: 1.0 if j >= nw - 5 else 0.0), ("hemv", lambda i, j: (nw - 1 - j) / 4.0), ("hemu", lambda i, j: L[i]),
                   ("crease", lambda i, j: max(0.0, -math.sin(j * 1.25 + 0.6 + i * 0.02)))):
        at = dr.data.attributes.new(nm, "FLOAT", "POINT")
        for i in range(len(rows)):
            for j in range(nw):
                at.data[i * nw + j].value = fn(i, j)
    dr.data.materials.append(mat)
    vkit.copy_weights(dr, bm, rig)
    so = dr.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.003; so.offset = 1.0
    sd = dr.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    surf.add(dr)
    # ...and its end falling down the back from the left shoulder
    xs = abs(B["upperarm01.L"].head_local.x)
    shz = B["shoulder01.L"].head_local.z
    def xfn(jf, part_, z):
        if part_ != "back":
            return 0.0
        t = max(0.0, min(1.0, (shz - 0.12 - z) / 0.35))
        return (jf - 0.75) * 0.11 * t
    fall = vkit.shoulder_strip(bm, rig, surf, name + ".fall", +1, xs - 0.105, xs - 0.02, None, zt - 0.10, mat, ncol=17, offset=0.011,
                               thick=0.003, xfn=xfn, arc_from=38.0, folds=4, fold_h=0.007, ripple=0.003)
    vkit.strip_border(fall, side_w=0.03, end_w=0.075)
    return bm, rig, H, zt, surf


# ================================================================ 6. Flower seller
def flowerseller():
    name = "FlowerSeller"
    bm, rig, H, zt, surf = sari_woman(name, {"name": name, "sex": "female", "age": 0.585, "weight": 0.5, "height": 0.49, "cup": 0.6, "hair": "long01",
                                             "haircol": "#ffffff", "brows": "eyebrow008", "skin": "young_asian_female", "tint": (0.70, 0.50, 0.365),
                                             "race": IND, "face_seed": 86},
                                      ("#6d1029", "#8a1c38", "dots", 60.0), ("#d7a62c", "#f4eedd", "#f4eedd"), {"base": "#d79a1e", "accent": "#7c1630", "pattern": "dots", "scale": 90.0},
                                      "braid01")
    # 1900: long dark hair with a centre parting (MakeHuman long01), drawn back over the ears to a low bun at the nape
    hair = vkit.part(rig, "long01")
    vkit.hair_tone(hair, "#0d0a08", "#3b2f28")
    hi = vkit.head_info(bm, rig, 0.0)
    zk = hi["eye_z"] - 0.088
    hb = surf.enter(V((hi["cx"], 1.0, zk)), V((0, -1, 0)))[0]
    knot = V((hi["cx"], hb.y + 0.016, zk))
    vkit.tie_back(hair, bm, rig, knot, hi["eye_z"] + 0.012, hi["eye_z"] - 0.105)
    vkit.hair_parting(hair, hi["cx"], hi["front"], hi["cy"] + 0.02, hi["eye_z"] + 0.045)
    vkit.hair_bun(bm, rig, name + ".bun", (knot.x, knot.y + 0.014, knot.z), (0.047, 0.037, 0.043))
    import sheetlib
    sheetlib.POSE[name](rig)
    pL = (poses.head_of(rig, "finger3-1.L") + poses.head_of(rig, "wrist.L")) / 2
    pR = (poses.head_of(rig, "finger3-1.R") + poses.head_of(rig, "wrist.R")) / 2
    R = (pL - pR).length / 2 - 0.004
    bk = flower_basket(name + ".basket", R)
    hold_between(rig, bk, R, up=-0.005, fwd=0.085)
    return finish(rig, name)


def flower_basket(name, R):
    import random
    rnd = random.Random(7)
    prof = [(0.05, 0.0), (0.72, 0.0), (0.93, 0.028), (1.0, 0.07), (1.02, 0.075), (0.98, 0.066), (0.90, 0.03), (0.70, 0.012), (0.05, 0.012)]
    bk = vkit.lathe(name + "_b", [(r * R, z - 0.035) for r, z in prof], nseg=56)
    bk.data.materials.append(vkit.straw_mat(name + ".cane", "#c79a55", "#7d5524", 0.0, 0.0, pitch=0.012))
    m1 = vkit.plain_mat(name + ".mar1", "#f08a0c", rough=0.7, bump=0.9, bump_scale=420); m2 = vkit.plain_mat(name + ".mar2", "#f6b21a", rough=0.7, bump=0.9, bump_scale=420)
    objs = [bk]
    for k in range(70):
        a = rnd.uniform(0, 2 * math.pi); rr = R * 0.86 * math.sqrt(rnd.uniform(0, 1))
        z = -0.012 + 0.05 * (1 - (rr / (R * 0.9)) ** 2) + rnd.uniform(-0.006, 0.006)
        sz = rnd.uniform(0.019, 0.026)
        objs.append(vkit.prim("sphere", "m%d" % k, (rr * math.cos(a), rr * math.sin(a), z), (sz, sz, sz * 0.72), rot=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0),
                              mat=m1 if rnd.random() < 0.65 else m2, seg=10, rings=6))
    return vkit.join(objs, name)


# ================================================================ 8. Older woman
def oldwoman():
    name = "OldWoman"
    bm, rig, H, zt, surf = sari_woman(name, {"name": name, "sex": "female", "age": 0.81, "weight": 0.66, "height": 0.42, "cup": 0.55, "hair": "ponytail01",
                                             "haircol": "#ffffff", "browcol": "#57524c", "brows": "eyebrow011", "skin": "old_asian_female", "tint": (0.69, 0.50, 0.38),
                                             "race": {"african": 0.25, "asian": 0.30, "caucasian": 0.45}, "face_seed": 95, "face_amount": 1.2},
                                      ("#1d6a39", "#2f8a50", "dots", 75.0), ("#e3b21c", "#8a1a1a", "#8a1a1a"), {"base": "#f1ead8", "keep": 0.4},
                                      "ponytail01")
    hair = vkit.part(rig, "ponytail01")
    vkit.hair_tone(hair, "#6f6b64", "#cfcbc3")
    hi = vkit.head_info(bm, rig, 0.0)
    # the tail of the MakeHuman ponytail is hidden (everything that stands off the skull); a bun sits where it started
    kd, ws = vkit._wdata(bm, rig)
    vkit.clip_hair(hair, lambda p: kd.find(p)[2] > 0.03)
    zc = hi["eye_z"] + 0.012
    hmn, hmx = vkit.head_frame(bm)
    bun = vkit.prim("sphere", name + ".bun", (hi["cx"], hmx.y + 0.018, zc), (0.041, 0.034, 0.040), mat=None, seg=28, rings=16)
    m = bpy.data.materials.new(name + ".bun"); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b_ = N["Principled BSDF"]; b_.inputs["Roughness"].default_value = 0.6
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (500.0, 40.0, 40.0)
    mp.inputs["Rotation"].default_value = (0.0, 0.5, 0.9)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 3.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = vkit.srgb("#77736c"); cm.inputs[7].default_value = vkit.srgb("#d2cec6")
    L.new(nz.outputs["Fac"], cm.inputs["Factor"]); L.new(cm.outputs[2], b_.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b_.inputs["Normal"])
    bun.data.materials.append(m)
    vkit.add_weights(bun, rig, lambda p: {"head": 1.0})
    return finish(rig, name)


# ================================================================ 4. Visitor woman (today)
def visitorw():
    name = "VisitorW"
    bm, rig = vkit.make_human({"name": name, "sex": "female", "age": 0.54, "weight": 0.42, "height": 0.61, "cup": 0.45, "hair": "long01",
                               "haircol": "#ffffff", "brows": "eyebrow002", "mhclothes": ["female_casualsuit01"], "skin": "young_asian_female",
                               "tint": (0.88, 0.70, 0.57), "race": EAS, "face_seed": 104})
    B = rig.data.bones
    hair = vkit.part(rig, "long01")
    vkit.hair_tone(hair, "#0b0908", "#3a302a")
    suit = vkit.part(rig, "casualsuit")
    vkit.dye_parts(suit, [(lambda d: d["mn"].z < 0.5, {"base": "#d8cfba", "keep": 0.4}),
                          (lambda d: True, {"base": "#12847f", "accent": "#e9f3ef", "pattern": "hstripes", "scale": 30.0, "keep": 0.0})])
    surf = vkit.Surf(bm, extra=[suit])
    vkit.flat_hat(bm, rig, hair, rise=0.052, crown=0.10, brim=0.10, droop=0.010, round_top=0.04, wave=0.005, band="#f6f4ee", name="sunhat",
                  straw=("#e8cf8c", "#bf9f58"), taper=0.98, tilt=0.012, band_h=0.026, fit=0.006)
    tan = vkit.plain_mat(name + ".sole", "#8a5a34", rough=0.6); strap = vkit.plain_mat(name + ".sandalstrap", "#5b3319", rough=0.5)
    for sd in (1, -1):
        vkit.sandal(bm, rig, sd, tan, strap)
    # camera on a neck strap
    neck = B["neck01"].head_local
    zc = neck.z - 0.245
    hf = surf.enter(V((0, -1, zc)), V((0, 1, 0)))[0]
    blk = vkit.plain_mat(name + ".cam", "#1b1b1d", rough=0.45, bump=0.2, bump_scale=900); sil = vkit.metal_mat(name + ".camsil", "#b9bcc2", 0.35)
    glass = vkit.plain_mat(name + ".lens", "#05070d", rough=0.05, spec=1.0)
    cy = hf.y - 0.030
    cam = vkit.join([vkit.prim("cube", "c1", (0, cy, zc), (0.062, 0.024, 0.040), mat=blk, bevel=0.005, smooth=False),
                     vkit.prim("cube", "c2", (0, cy, zc + 0.044), (0.022, 0.018, 0.010), mat=sil, bevel=0.002, smooth=False),
                     vkit.prim("cyl", "c3", (0, cy - 0.040, zc - 0.002), (0.030, 0.030, 0.024), rot=(math.radians(90), 0, 0), mat=blk, seg=28),
                     vkit.prim("cyl", "c4", (0, cy - 0.066, zc - 0.002), (0.027, 0.027, 0.003), rot=(math.radians(90), 0, 0), mat=sil, seg=28),
                     vkit.prim("cyl", "c5", (0, cy - 0.0695, zc - 0.002), (0.022, 0.022, 0.001), rot=(math.radians(90), 0, 0), mat=glass, seg=28),
                     vkit.prim("cyl", "c6", (0.042, cy, zc + 0.043), (0.007, 0.007, 0.005), mat=sil, seg=16)], name + ".camera")
    rigid(cam, bm, rig, (0, hf.y + 0.02, zc))
    # strap: up each side of the chest, over the shoulders close to the neck, round the back of the neck
    pts, nrm = [], []
    zt = zc + 0.036
    def front(xa, xb, n=22):
        out = []
        ztop = None
        for k in range(n + 1):
            t = k / n
            x = xa + (xb - xa) * t
            # climb until the surface turns into the top of the shoulder
            z = zt + (neck.z + 0.02 - zt) * t
            h = surf.enter(V((x, -1, z)), V((0, 1, 0)))
            out.append(V((x, h[0].y if h else out[-1].y, z)))
        ys = vkit._relax([p.y for p in out], 10, closed=False, mode=min)
        return [V((p.x, y - 0.004, p.z)) for p, y in zip(out, ys)]
    left = front(0.045, 0.062)
    arc = []
    r = 0.066
    for k in range(1, 16):
        a = math.pi * k / 16
        x, y = r * math.cos(a), neck.y + 0.012 + r * math.sin(a) * 0.9
        h = surf.enter(V((x, y, neck.z + 0.05)), V((0, 0, -1)), 1.0)
        arc.append(h[0] + V((0, 0, 0.004)))
    right = front(-0.045, -0.062)[::-1]
    pts = left + arc + right
    nrm = [V((0, -1, 0.15))] * len(left) + [V((0, 0, 1))] * len(arc) + [V((0, -1, 0.15))] * len(right)
    # blend the hand-over from chest to shoulder
    st = vkit.ribbon(name + ".camstrap", pts, nrm, 0.017)
    st.data.materials.append(vkit.plain_mat(name + ".camstrapm", "#23201e", rough=0.7, bump=0.3, bump_scale=1500))
    vkit.copy_weights(st, bm, rig)
    so = st.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.002; so.offset = 1.0
    return finish(rig, name)


# ================================================================ 5. Visitor man (today)
def visitorm():
    name = "VisitorM"
    bm, rig = vkit.make_human({"name": name, "sex": "male", "age": 0.58, "weight": 0.5, "muscle": 0.6, "height": 0.42, "hair": "afro01",
                               "haircol": "#120d0a", "brows": "eyebrow005", "mhclothes": ["male_casualsuit03", "shoes05"], "skin": "young_african_male",
                               "tint": (1.0, 1.0, 1.0), "race": AFR, "face_seed": 115})
    B = rig.data.bones
    suit = vkit.part(rig, "casualsuit")
    vkit.dye_parts(suit, [(lambda d: d["mn"].z < 0.5, {"base": "#7c8088", "keep": 0.4}),
                          (lambda d: True, {"base": "#e8731a", "keep": 0.75, "lo": 0.45, "hi": 1.25})])
    surf = vkit.Surf(bm, extra=[suit])
    sfx = ".L"
    xs = abs(B["upperarm01.L"].head_local.x); shz = B["shoulder01.L"].head_local.z
    zc = shz - 0.27
    hb = surf.enter(V((0, 1, zc)), V((0, -1, 0)))[0]
    back = max(surf.enter(V((x, 1, z)), V((0, -1, 0)))[0].y for x in (-0.09, 0, 0.09) for z in (zc - 0.15, zc, zc + 0.15))
    green = vkit.cloth_mat(name + ".pack", "#27433a", "#1c3029", "plain", rough=0.8, sheen=0.1); dark = vkit.cloth_mat(name + ".pack2", "#16241f", "#16241f", "plain", rough=0.8, sheen=0.1)
    pk = vkit.join([vkit.prim("cube", "p1", (0, back + 0.05, zc), (0.135, 0.062, 0.19), mat=green, bevel=0.045),
                    vkit.prim("cube", "p2", (0, back + 0.112, zc - 0.06), (0.10, 0.02, 0.095), mat=dark, bevel=0.015),
                    vkit.prim("cube", "p3", (0, back + 0.05, zc + 0.195), (0.03, 0.012, 0.012), mat=dark, bevel=0.004)], name + ".backpack")
    rigid(pk, bm, rig, (0, back - 0.02, zc))
    for sd in (1, -1):
        def xfn(jf, part_, z):
            return 0.022 * max(0.0, (shz - 0.16 - z) / 0.12) ** 2 if part_ == "front" else 0.0
        vkit.shoulder_strip(bm, rig, surf, name + ".packstrap" + ("L" if sd > 0 else "R"), sd, xs - 0.075, xs - 0.03, shz - 0.30, zc + 0.16, dark, ncol=4,
                            offset=0.005, thick=0.006, hang=False, xfn=xfn)
    return finish(rig, name)


# ================================================================ 9. Boy
def boy():
    name = "Boy"
    bm, rig = vkit.make_human({"name": name, "sex": "male", "age": 0.19, "weight": 0.42, "muscle": 0.4, "height": 0.5, "hair": "short02",
                               "haircol": "#120d0a", "brows": "eyebrow009", "skin": "young_asian_male",
                               "tint": (0.68, 0.48, 0.35), "race": IND, "face_seed": 128})
    H = vkit.height(bm)
    B = rig.data.bones
    k = H / 1.75
    zt = H * 0.60
    # short white dhoti (knee length, blue woven border)
    mat = vkit.border_mat(name + ".dhoti", "#f4f1e6", "#e9e4d4", "plain", band="#2456b0", line="#d9a92e", motif="#f4f1e6", pitch=0.022)
    vkit.crease_shade(mat, 0.30)
    knee = B["lowerleg01.L"].head_local.z
    vkit.wrap(bm, rig, name + ".dhoti", zt, knee - 0.015, mat, edge=-128.0, border=0.03, edge_border=0.022, pleat=(-90.0, 22.0, 5, 0.012), taper=0.1,
              nrings=24, gap=0.012, top_gap=0.005, folds=(9, 0.007))
    # 1900: a short, loose, collarless cotton shirt worn over the dhoti - built on the body, hem level at the hip, elbow sleeves
    blue = vkit.cloth_mat(name + ".shirt", "#2b59a6", "#2b59a6", "plain", rough=0.9, sheen=0.1)
    navy = vkit.cloth_mat(name + ".shirt_trim", "#1d3f7c", "#1d3f7c", "plain", rough=0.9, sheen=0.1)
    tw = vkit.bone_weight(bm, TORSO_BONES); aw = vkit.bone_weight(bm, vkit.ARM_BONES); lw = vkit.bone_weight(bm, ["lowerarm*"] + HAND_BONES)
    slv = arm_cut(rig, "upperarm01", "lowerarm01", 0.90)
    zh = B["upperleg01.L"].head_local.z + 0.03 * k
    neck = B["neck01"].head_local
    Pn = V((neck.x, neck.y, neck.z - 0.006)); nn = V((0, -0.34, 1.0)).normalized()
    def at_neck(p):
        return (p.x - neck.x) ** 2 + (p.y - neck.y) ** 2 < (0.12 * k) ** 2 and neck.z - 0.06 < p.z < neck.z + 0.05
    def sel(i, p):
        if aw[i] >= 0.5:
            P, ax = slv[1 if p.x > 0 else -1]
            return lw[i] < 0.6 and (p - P).dot(ax) <= 0.025
        if at_neck(p) and (p - Pn).dot(nn) <= 0.02:
            return True
        return p.z >= zh - 0.03 and (tw[i] + aw[i] >= 0.4 or p.z < zt)    # below the waist: all of the trunk, no notch at the back
    def snap(i, p):
        if aw[i] >= 0.5:
            P, ax = slv[1 if p.x > 0 else -1]
            d = (p - P).dot(ax)
            return p - ax * d if d > 0 else None
        if at_neck(p) and (p - Pn).dot(nn) > 0:
            return p - nn * (p - Pn).dot(nn)
        return V((p.x, p.y, zh)) if p.z < zh else None
    def off(i, p):
        if aw[i] >= 0.5:
            return 0.020
        t = max(0.0, min(1.0, (zt + 0.08 - p.z) / (zt + 0.08 - zh)))
        return 0.016 + 0.028 * t                    # flares out toward the hem, clear of the dhoti's pleats
    shirt = vkit.shell(bm, rig, name + ".shirt", sel, blue, offset=off, smooth=18, thick=0.003, snap=snap,
                       hang=lambda i, p: aw[i] < 0.3 and p.z < neck.z - 0.06 * k,
                       flat_front=(zh, neck.z - 0.05 * k, 1.0), extend=(zh, 0.11 * k, 0.018))
    surf = vkit.Surf(bm, extra=[shirt])
    vkit.edge_piping(bm, rig, shirt, name + ".shirt_neck", lambda p: at_neck(p) or ((p.x - neck.x) ** 2 + (p.y - neck.y) ** 2 < (0.15 * k) ** 2 and p.z > neck.z - 0.08), 0.0045, navy)
    pk = vkit.front_panel(surf, name + ".shirt_placket", lambda z: (-0.011, 0.011), neck.z - 0.11 * k, neck.z - 0.018 * k, nz=14, nx=4, offset=0.003, relax=3)
    pk.data.materials.append(navy)
    vkit.copy_weights(pk, bm, rig)
    so = pk.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.002; so.offset = 1.0
    surf.add(pk)
    shell_ = vkit.plain_mat(name + ".button", "#efe9dc", rough=0.4)
    bobjs = []
    for j, dz in enumerate((0.04, 0.085)):
        z = neck.z - dz * k
        h = surf.enter(V((0.0, -1, z)), V((0, 1, 0)))
        bobjs.append(vkit.prim("sphere", "sb%d" % j, (0.0, h[0].y - 0.002, z), (0.0055, 0.003, 0.0055), mat=shell_, seg=12, rings=6))
    bt = vkit.join(bobjs, name + ".shirt_buttons")
    vkit.copy_weights(bt, bm, rig, k=2)
    return finish(rig, name)


BUILDERS = {"Officer": officer, "Clerk": clerk, "Gatekeeper": gatekeeper, "VisitorW": visitorw, "VisitorM": visitorm,
            "FlowerSeller": flowerseller, "PotMan": potman, "OldWoman": oldwoman, "Boy": boy}

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv and not argv[0].startswith("--") else os.path.join(HERE, "out", "chars.blend")
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else list(BUILDERS)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for nm in only:
        BUILDERS[nm]()
        print("BUILT", nm)
    for nm, rig in BUILT:
        poses.reset(rig)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("DONE", OUT, [n for n, _ in BUILT])
