# gs_cast.py - Gangasagar stylised cast (MPFB people + fitted Indian costume from the Lingaraj kit, pushed toward an
# animated-film look: bigger head and eyes, smooth soft skin, clean cloth). One collection CH_<Name> per character.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --python gs_cast.py -- out/cast.blend [--only Meera,Raju]
import bpy, sys, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kit"))
import vkit, poses, chars
from chars import V, IND, TORSO_BONES, HAND_BONES, arm_cut, torso_c, shoulder_cloth, sari_woman, dhoti_man, finish

EYES = vkit.MPFB_USER + "/eyes/materials/%s_eye.png"


def big_eyes(w=1.0):
    return [("eyes", "l-eye-scale-incr", w), ("eyes", "r-eye-scale-incr", w)]


# ---------------------------------------------------------------- stylise layer
def _img_mean(img):
    c = img.copy(); c.scale(16, 16)
    px = list(c.pixels); bpy.data.images.remove(c)
    n = len(px) // 4
    return tuple(sum(px[i * 4 + k] for i in range(n)) / n for k in range(3))


def flatten_skin(bm, flat=0.6):
    """Animated-film skin: the photo texture is pulled most of the way to its own mean colour (lips, brows and
    cheek warmth stay faintly), pores and mottle off, a little more subsurface."""
    done = set()
    for slot in bm.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        trees = [m.node_tree] + [n.node_tree for n in m.node_tree.nodes if n.type == "GROUP" and n.node_tree]
        for n in m.node_tree.nodes:
            if n.type == "GROUP":
                for k, v in (("Pore strength", 0.0), ("SSS strength", 0.35), ("Roughness", 0.58), ("Clearcoat", 0.0)):
                    if k in n.inputs:
                        n.inputs[k].default_value = v
        for nt in trees:
            if nt.name in done:
                continue
            done.add(nt.name)
            for n in list(nt.nodes):
                if n.type == "TEX_IMAGE" and n.image and "diffuse" in n.image.name.lower() and not n.get("gs_flat"):
                    n["gs_flat"] = 1
                    mean = _img_mean(n.image)
                    outs = [l for l in nt.links if l.from_node == n and l.from_socket.name == "Color"]
                    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["Factor"].default_value = flat
                    mx.inputs[7].default_value = mean + (1.0,)
                    nt.links.new(n.outputs["Color"], mx.inputs[6])
                    for l in outs:
                        to = l.to_socket; nt.links.remove(l); nt.links.new(mx.outputs[2], to)
            for p in nt.nodes:            # the mottle multiply from skin_natural: neutral
                if p.type == "TEX_NOISE":
                    p.inputs["Scale"].default_value = 1.0


def hair_mat(name, dark, light, rough=0.45):
    """Stylised sculpted hair: long soft strand bands (stretched noise) with a bump, no cards."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b_ = N["Principled BSDF"]; b_.inputs["Roughness"].default_value = rough
    b_.inputs["Specular IOR Level"].default_value = 0.45
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (420.0, 22.0, 90.0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.0; nz.inputs["Detail"].default_value = 4.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = vkit.srgb(dark); cm.inputs[7].default_value = vkit.srgb(light)
    L.new(nz.outputs["Fac"], cm.inputs["Factor"]); L.new(cm.outputs[2], b_.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b_.inputs["Normal"])
    return m


def hair_cap(bm, rig, name, mat, front=0.05, side=-0.005, back=-0.085, lift=0.007, crown=0.022):
    """Solid sculpted hair from the scalp: head skin above a hairline (height over the eyes by direction: front, sides
    over the ears, back of the neck), pushed out more toward the crown for volume."""
    hi = vkit.head_info(bm, rig, 0.0)
    ez, cx, cy = hi["eye_z"], hi["cx"], hi["cy"]
    hw = vkit.bone_weight(bm, ["head"])
    def line(p):
        a = math.atan2(p.x - cx, -(p.y - cy))                    # 0 = face, +-pi = back of the head
        t = abs(a) / math.pi
        if t < 0.22:
            return ez + front
        if t < 0.40:
            return ez + front + (side - front) * (t - 0.22) / 0.18
        if t < 0.55:
            return ez + side
        return ez + side + (back - side) * min(1.0, (t - 0.55) / 0.30)
    def sel(i, p):
        return hw[i] >= 0.5 and p.z >= line(p)
    def off(i, p):
        return lift + crown * max(0.0, min(1.0, (p.z - ez - 0.03) / 0.09))
    def snap(i, p):
        return V((p.x, p.y, line(p))) if p.z - line(p) < 0.005 else None
    cap = vkit.shell(bm, rig, name, sel, mat, offset=off, smooth=3, thick=0.004, hide=False, snap=snap)
    # clean hairline: boundary ring laid on the hairline curve and relaxed along itself; rim thins to nothing at the edge
    import bmesh
    b = bmesh.new(); b.from_mesh(cap.data)
    bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=60)
    b.verts.ensure_lookup_table()
    edge = {v for e in b.edges if e.is_boundary for v in e.verts}
    for _ in range(6):
        new = {}
        for v in edge:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[v] = (v.co * 2 + nb[0].co + nb[1].co) / 4
        for v, c in new.items():
            v.co = c
    for v in edge:
        v.co.z = 0.5 * v.co.z + 0.5 * line(v.co)
    ring1 = {e.other_vert(v) for v in edge for e in v.link_edges} - edge
    ei = {x.index for x in edge}; ri = {x.index for x in ring1}
    b.to_mesh(cap.data); b.free()
    vg = cap.vertex_groups.new(name="rim")
    for v in cap.data.vertices:
        vg.add([v.index], 0.0 if v.index in ei else (0.5 if v.index in ri else 1.0), "REPLACE")
    so = cap.modifiers.get("thick")
    if so:
        so.vertex_group = "rim"; so.thickness_vertex_group = 0.0
    return cap


def spectacles(bm, rig, name, mat, r=0.0185, wire=0.0013):
    """Round wire spectacles on the face (rigid to the head bone): two rims in front of the eyes, a bridge, two arms to the ears."""
    B = rig.data.bones
    eL, eR = B["eye.L"].head_local, B["eye.R"].head_local
    ez = (eL.z + eR.z) / 2
    hp = vkit.world_verts(bm, ["head"], 0.5)
    front = min(p.y for p in hp if abs(p.z - ez) < 0.01 and abs(p.x - eL.x) < 0.01)
    yl = front - 0.012
    parts = []
    for e in (eL, eR):
        parts.append(vkit.prim("torus", "rim", (e.x, yl, ez), rot=(math.pi / 2, 0, 0), R=r, r=wire, seg=32, rseg=6, mat=mat))
    parts.append(vkit.prim("cyl", "bridge", (0, yl - 0.002, ez + 0.004), (0.0011, 0.0011, abs(eL.x) - r), rot=(0, math.pi / 2, 0), mat=mat))
    side = [p for p in hp if abs(p.z - ez) < 0.008 and p.y < eL.y + 0.012]
    for sd, e in ((1, eL), (-1, eR)):
        xs = max(p.x * sd for p in side)
        x0 = e.x + sd * r; ya = yl; yb = eL.y + 0.075
        xm = (xs + 0.004) * sd
        for (a, b) in (((x0, ya, ez), (xm, ya + 0.012, ez + 0.002)), ((xm, ya + 0.012, ez + 0.002), (xm, yb, ez - 0.002))):
            a, b = V(a), V(b); d = b - a
            q = V((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
            parts.append(vkit.prim("cyl", "arm", (a + b) / 2, (wire, wire, d.length / 2), rot=q, mat=mat, seg=8))
    g = vkit.join(parts, name)
    vkit.add_weights(g, rig, lambda p: {"head": 1.0})
    return g


def stylise(rig, head=1.14, flat=0.6):
    rig["gs_scale"] = {"head": head}
    poses.reset(rig)
    for c in rig.children:
        if c.type == "MESH" and c.name == rig.name.replace(".rig", ""):
            flatten_skin(c, flat)
    rig["gs_stylised"] = 1
    return rig


# ---------------------------------------------------------------- 1. Meera - grandmother, white saree with a red border
def meera():
    name = "Meera"
    bm, rig, H, zt, surf = sari_woman(name, {"name": name, "sex": "female", "age": 0.76, "weight": 0.62, "height": 0.40, "cup": 0.55, "hair": "ponytail01",
                                             "haircol": "#ffffff", "browcol": "#6a645c", "brows": "eyebrow011", "skin": "middleage_asian_female",
                                             "tint": (0.56, 0.39, 0.28), "race": IND, "face_seed": 211, "face_amount": 0.6,
                                             "targets": big_eyes(1.6) + [("head", "head-round", 0.5), ("head", "head-age-incr", 0.7), ("neck", "neck-double-incr", 0.4), ("cheek", "l-cheek-volume-incr", 0.5),
                                                                         ("cheek", "r-cheek-volume-incr", 0.5)]},
                                      ("#f5f2ea", "#ece7db", "plain", 40.0), ("#b3122e", "#d9a92e", "#b3122e"), {"base": "#a8182c", "keep": 0.4},
                                      "ponytail01")
    bpy.data.objects.remove(vkit.part(rig, "ponytail01"), do_unlink=True)          # cards -> sculpted grey hair + bun
    hm = hair_mat(name + ".hair", "#8c877f", "#e2ded6")
    hair_cap(bm, rig, name + ".hair", hm, front=0.052, side=0.0, back=-0.07, lift=0.006, crown=0.016)
    hi = vkit.head_info(bm, rig, 0.0)
    hmn, hmx = vkit.head_frame(bm)
    bun = vkit.prim("sphere", name + ".bun", (hi["cx"], hmx.y + 0.012, hi["eye_z"] + 0.005), (0.046, 0.038, 0.044), mat=hm, seg=28, rings=16)
    vkit.add_weights(bun, rig, lambda p: {"head": 1.0})
    spectacles(bm, rig, name + ".specs", vkit.metal_mat(name + ".wire", "#b08a3a", 0.3))
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "brown")
    gold = vkit.metal_mat(name + ".gold", "#d4a43a", 0.3)
    vkit.bangles(bm, rig, gold, "L", n=2)
    vkit.bangles(bm, rig, gold, "R", n=2)
    return stylise(finish(rig, name), head=1.25, flat=0.45)


# ---------------------------------------------------------------- 2. Raju - 8, saffron kurta, white pyjama
def raju():
    name = "Raju"
    bm, rig = vkit.make_human({"name": name, "sex": "male", "age": 0.13, "weight": 0.45, "muscle": 0.4, "height": 0.5, "hair": "short02",
                               "haircol": "#120d0a", "brows": "eyebrow009", "skin": "young_asian_male",
                               "tint": (0.58, 0.41, 0.30), "race": IND, "face_seed": 301, "face_amount": 0.5,
                               "targets": big_eyes(1.8) + [("head", "head-round", 0.3)]})
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "brown")
    bpy.data.objects.remove(vkit.part(rig, "short02"), do_unlink=True)
    hair_cap(bm, rig, name + ".hair", hair_mat(name + ".hair", "#0d0a09", "#2e241e"), front=0.042, side=-0.005, back=-0.075, lift=0.007, crown=0.017)
    H = vkit.height(bm)
    B = rig.data.bones
    k = H / 1.75
    zt = H * 0.60
    # white pyjama-dhoti, knee length
    mat = vkit.border_mat(name + ".dhoti", "#f4f1e6", "#e9e4d4", "plain", band="#f4f1e6", line="#e6dfcd", motif="#f4f1e6", pitch=0.022)
    vkit.crease_shade(mat, 0.30)
    knee = B["lowerleg01.L"].head_local.z
    vkit.wrap(bm, rig, name + ".dhoti", zt, knee - 0.03, mat, edge=-128.0, border=0.0, edge_border=0.0, pleat=(-90.0, 22.0, 5, 0.012), taper=0.1,
              nrings=24, gap=0.012, top_gap=0.005, folds=(9, 0.007))
    # saffron cotton kurta: elbow sleeves, hem at mid-thigh
    saf = vkit.cloth_mat(name + ".kurta", "#e8862c", "#e07d24", "plain", rough=0.9, sheen=0.1)
    trim = vkit.cloth_mat(name + ".kurta_trim", "#b8561a", "#b8561a", "plain", rough=0.9, sheen=0.1)
    vkit.crease_shade(saf, 0.28)
    tw = vkit.bone_weight(bm, TORSO_BONES); aw = vkit.bone_weight(bm, vkit.ARM_BONES); lw = vkit.bone_weight(bm, ["lowerarm*"] + HAND_BONES)
    slv = arm_cut(rig, "upperarm01", "lowerarm01", 0.95)
    zh = B["upperleg01.L"].head_local.z + 0.075 * k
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
        return p.z >= zh - 0.03 and (tw[i] + aw[i] >= 0.4 or p.z < zt)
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
            return 0.022
        t = max(0.0, min(1.0, (zt + 0.08 - p.z) / (zt + 0.08 - zh)))
        return 0.016 + 0.03 * t
    kurta = vkit.shell(bm, rig, name + ".kurta", sel, saf, offset=off, smooth=18, thick=0.003, snap=snap,
                       hang=lambda i, p: aw[i] < 0.3 and p.z < neck.z - 0.06 * k,
                       flat_front=(zh, neck.z - 0.05 * k, 1.0), extend=(zh, 0.22 * k, 0.035))
    surf = vkit.Surf(bm, extra=[kurta])
    vkit.edge_piping(bm, rig, kurta, name + ".kurta_neck", lambda p: at_neck(p) or ((p.x - neck.x) ** 2 + (p.y - neck.y) ** 2 < (0.15 * k) ** 2 and p.z > neck.z - 0.08), 0.0045, trim)
    pk = vkit.front_panel(surf, name + ".kurta_placket", lambda z: (-0.012, 0.012), neck.z - 0.13 * k, neck.z - 0.018 * k, nz=14, nx=4, offset=0.003, relax=3)
    pk.data.materials.append(trim)
    vkit.copy_weights(pk, bm, rig)
    so = pk.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.002; so.offset = 1.0
    return stylise(finish(rig, name), head=1.3)


# ---------------------------------------------------------------- 3. Gopal - ferryman, faded blue vest, checked gamcha
def gopal():
    name = "Gopal"
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": 0.66, "weight": 0.45, "muscle": 0.68, "height": 0.47, "hair": "short04",
                                      "haircol": "#120d0a", "browcol": "#2a2522", "brows": "eyebrow004", "skin": "middleage_asian_male",
                                      "tint": (0.50, 0.34, 0.24), "race": IND, "face_seed": 417, "face_amount": 0.7,
                                      "targets": big_eyes(1.5) + [("head", "head-square", 0.3)]},
                               ("#ece5d2", "#ddd4bc"), 0.32, ("#7a6a50", "#9c8a6a", "#ece5d2"))
    bpy.data.objects.remove(vkit.part(rig, "short04"), do_unlink=True)
    hair_cap(bm, rig, name + ".hair", hair_mat(name + ".hair", "#141110", "#4a443e"), front=0.055, side=-0.01, back=-0.075, lift=0.005, crown=0.012)
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "brown")
    B = rig.data.bones
    k = H / 1.75
    # faded blue cotton ganji (half-sleeve vest), hem over the dhoti at the hip
    blue = vkit.cloth_mat(name + ".vest", "#5f86a8", "#567c9c", "plain", rough=0.92, sheen=0.08)
    vkit.crease_shade(blue, 0.3)
    vest = top(bm, rig, name + ".vest", blue, trim=vkit.cloth_mat(name + ".vtrim", "#4d7092", "#4d7092", "plain", rough=0.9),
               sleeve=("upperarm01", "lowerarm01", 0.40), hem_up=0.09, length=0.07, flare=0.02, loose=0.022, placket=False, H=H)
    surf = vkit.Surf(bm, extra=[vest])
    chk = vkit.check_mat(name + ".gamcha", "#c8352a", "#f1e3c0", "#f1e3c0", pitch=0.03, lw=0.12)
    shoulder_cloth(bm, rig, surf, name + ".gamcha", +1, chk, zt, width=0.085, front=0.14, back=0.30, inset=0.03, thick=0.008)
    vkit.mustache2(bm, rig, "#1c1714", width=0.035, full=1.0, tip_up=0.002, droop=0.005)
    return stylise(finish(rig, name), head=1.25)



# ================================================================ shared costume helpers
def swap_hair(bm, rig, key, name, dark, light, bun=False, **line):
    if key:
        o = vkit.part(rig, key)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    hm = hair_mat(name + ".hair", dark, light)
    cap = hair_cap(bm, rig, name + ".hair", hm, **line)
    if bun:
        hi = vkit.head_info(bm, rig, 0.0); hmn, hmx = vkit.head_frame(bm)
        b = vkit.prim("sphere", name + ".bun", (hi["cx"], hmx.y + 0.012, hi["eye_z"] + 0.005), (0.044, 0.036, 0.042), mat=hm, seg=28, rings=16)
        vkit.add_weights(b, rig, lambda p: {"head": 1.0})
    return cap


def top(bm, rig, name, mat, trim=None, sleeve=("upperarm01", "lowerarm01", 0.95), hem_up=0.075, length=0.22, flare=0.035,
        loose=0.03, placket=True, H=None, base=0.014):
    """Kurta / shirt / ganji from the body surface (Raju's kurta, generalised)."""
    B = rig.data.bones
    H = H or vkit.height(bm); k = H / 1.75; zt = H * 0.60
    tw = vkit.bone_weight(bm, TORSO_BONES); aw = vkit.bone_weight(bm, vkit.ARM_BONES); lw = vkit.bone_weight(bm, ["lowerarm*"] + HAND_BONES)
    hw = vkit.bone_weight(bm, HAND_BONES)
    slv = arm_cut(rig, *sleeve)
    long_sl = sleeve[0] == "lowerarm01"
    zh = B["upperleg01.L"].head_local.z + hem_up * k
    neck = B["neck01"].head_local
    Pn = V((neck.x, neck.y, neck.z - 0.006)); nn = V((0, -0.34, 1.0)).normalized()
    def at_neck(p):
        return (p.x - neck.x) ** 2 + (p.y - neck.y) ** 2 < (0.12 * k) ** 2 and neck.z - 0.06 < p.z < neck.z + 0.05
    def sel(i, p):
        if aw[i] >= 0.5:
            P, ax = slv[1 if p.x > 0 else -1]
            return (hw[i] < 0.6 if long_sl else lw[i] < 0.6) and (p - P).dot(ax) <= 0.025
        if at_neck(p) and (p - Pn).dot(nn) <= 0.02:
            return True
        return p.z >= zh - 0.03 and (tw[i] + aw[i] >= 0.4 or p.z < zt)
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
            return 0.018
        t = max(0.0, min(1.0, (zt + 0.08 - p.z) / (zt + 0.08 - zh)))
        return base + loose * t
    kw = dict(extend=(zh, length * k, flare)) if length > 0 else {}
    sh = vkit.shell(bm, rig, name, sel, mat, offset=off, smooth=18, thick=0.003, snap=snap,
                    hang=lambda i, p: aw[i] < 0.3 and p.z < neck.z - 0.06 * k, flat_front=(zh, neck.z - 0.05 * k, 1.0), **kw)
    if trim:
        surf = vkit.Surf(bm, extra=[sh])
        vkit.edge_piping(bm, rig, sh, name + "_neck", lambda p: at_neck(p) or ((p.x - neck.x) ** 2 + (p.y - neck.y) ** 2 < (0.15 * k) ** 2 and p.z > neck.z - 0.08), 0.0045, trim)
        if placket:
            pk = vkit.front_panel(surf, name + "_placket", lambda z: (-0.012, 0.012), neck.z - 0.13 * k, neck.z - 0.018 * k, nz=14, nx=4, offset=0.003, relax=3)
            pk.data.materials.append(trim)
            vkit.copy_weights(pk, bm, rig)
            so = pk.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.002; so.offset = 1.0
    return sh


def jacket(bm, rig, name, mat, puff=0.03, z_lo=0.10, neck_drop=0.05):
    """Sleeveless padded vest (life jacket / hi-vis): torso only, armholes open, V at the neck."""
    B = rig.data.bones
    tw = vkit.bone_weight(bm, TORSO_BONES); aw = vkit.bone_weight(bm, vkit.ARM_BONES)
    zb = B["upperleg01.L"].head_local.z + z_lo
    shz = B["shoulder01.L"].head_local.z
    neck = B["neck01"].head_local
    Pn = V((neck.x, neck.y - 0.02, neck.z - neck_drop)); nn = V((0, -0.6, 1.0)).normalized()
    def sel(i, p):
        if aw[i] >= 0.45 or (aw[i] >= 0.1 and p.z < shz - 0.04):
            return False
        if (p - Pn).dot(nn) > 0 and p.z > shz - 0.12:
            return False
        return p.z >= zb and tw[i] + aw[i] >= 0.3
    def snap(i, p):
        return V((p.x, p.y, zb)) if p.z < zb + 0.006 else None
    return vkit.shell(bm, rig, name, sel, mat, offset=lambda i, p: puff, smooth=6, thick=0.012, snap=snap, hide=False)


def trousers(bm, rig, col, shoe="#3a2a1e"):
    """Keep only the trouser legs of MakeHuman's casualsuit05 (re-dyed); the body above them is shown again."""
    suit = vkit.part(rig, "casualsuit")
    vkit.dye_parts(suit, [(lambda d: d["mn"].z < 0.5, {"base": col, "keep": 0.35}), (lambda d: True, {"delete": True})])
    co = vkit.body_co(bm)
    ttop = max((suit.matrix_world @ v.co).z for v in suit.data.vertices)
    g = bm.vertex_groups.get("Delete.male_casualsuit05")
    if g:
        g.remove([v.index for v in bm.data.vertices if co[v.index].z > ttop - 0.015])
    sh = vkit.part(rig, "shoes")
    if sh:
        vkit.dye_parts(sh, [(lambda d: True, {"base": shoe, "keep": 0.85, "rough": 0.45, "sheen": 0.0})])
    return ttop


def cap(bm, rig, name, mat, visor_mat=None, hard=False):
    """Baseball-style cap (or a hard hat with a full brim) over the hair."""
    shell_ = hair_cap(bm, rig, name, mat, front=0.052, side=0.045, back=0.0, lift=0.02 if hard else 0.012, crown=0.03 if hard else 0.008)
    hi = vkit.head_info(bm, rig, 0.05)
    if hard:
        brim = vkit.prim("torus", name + "_brim", (hi["cx"], hi["cy"], hi["z"] - 0.004), (hi["a"] + 0.022, hi["b"] + 0.028, 0.05), R=1.0, r=0.28, seg=48, rseg=10, mat=mat)
    else:
        brim = vkit.prim("cyl", name + "_visor", (hi["cx"], hi["front"] - 0.03, hi["z"]), (0.075, 0.06, 0.0035), rot=(math.radians(-12), 0, 0), mat=visor_mat or mat, seg=40)
    vkit.add_weights(brim, rig, lambda p: {"head": 1.0})
    return shell_


# ================================================================ 4. Coast Guard officer
def officer():
    name = "Officer"
    bm, rig = vkit.make_human({"name": name, "sex": "male", "age": 0.56, "weight": 0.5, "muscle": 0.75, "height": 0.5, "hair": "short02",
                               "haircol": "#120d0a", "brows": "eyebrow005", "mhclothes": ["male_casualsuit05", "shoes03"], "skin": "young_asian_male",
                               "tint": (0.55, 0.39, 0.28), "race": IND, "face_seed": 509, "face_amount": 0.6,
                               "targets": big_eyes(1.5) + [("head", "head-square", 0.4)]})
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "brown")
    swap_hair(bm, rig, "short02", name, "#0d0a09", "#2e241e", front=0.05, side=-0.01, back=-0.075, lift=0.004, crown=0.008)
    trousers(bm, rig, "#1f2f4d", "#141414")
    navy = vkit.cloth_mat(name + ".shirt", "#24375a", "#203252", "plain", rough=0.85, sheen=0.08); vkit.crease_shade(navy, 0.3)
    top(bm, rig, name + ".shirt", navy, trim=vkit.cloth_mat(name + ".trim", "#1a2742", "#1a2742", "plain", rough=0.85), sleeve=("upperarm01", "lowerarm01", 0.85),
        hem_up=0.03, length=0.0, loose=0.006)
    orange = vkit.cloth_mat(name + ".lifejacket", "#e2631f", "#d65a1a", "plain", rough=0.6, sheen=0.05); vkit.crease_shade(orange, 0.35)
    top(bm, rig, name + ".lifejacket", orange, trim=vkit.cloth_mat(name + ".ljtrim", "#c4501a", "#c4501a", "plain", rough=0.6),
        sleeve=("upperarm01", "lowerarm01", 0.02), hem_up=0.10, length=0.0, loose=0.01, base=0.042, placket=True)
    cap(bm, rig, name + ".cap", vkit.cloth_mat(name + ".capc", "#1f2f4d", "#1f2f4d", "plain", rough=0.8))
    return stylise(finish(rig, name), head=1.22)


# ================================================================ 5. Survey engineer
def engineer():
    name = "Engineer"
    bm, rig = vkit.make_human({"name": name, "sex": "male", "age": 0.6, "weight": 0.55, "muscle": 0.5, "height": 0.5, "hair": "short02",
                               "haircol": "#120d0a", "brows": "eyebrow002", "mhclothes": ["male_casualsuit05", "shoes03"], "skin": "middleage_asian_male",
                               "tint": (0.60, 0.43, 0.31), "race": IND, "face_seed": 611, "face_amount": 0.6,
                               "targets": big_eyes(1.5) + [("head", "head-oval", 0.4)]})
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "brown")
    swap_hair(bm, rig, "short02", name, "#0d0a09", "#2e241e", front=0.05, side=-0.01, back=-0.075, lift=0.004, crown=0.01)
    trousers(bm, rig, "#7d6e52", "#4a2e1a")
    shirt = vkit.cloth_mat(name + ".shirt", "#a9c3da", "#9fb9d0", "plain", rough=0.85, sheen=0.08); vkit.crease_shade(shirt, 0.3)
    top(bm, rig, name + ".shirt", shirt, trim=vkit.cloth_mat(name + ".trim", "#8fa9c2", "#8fa9c2", "plain", rough=0.85), sleeve=("lowerarm01", "wrist", 0.55),
        hem_up=0.03, length=0.0, loose=0.008)
    hv = vkit.cloth_mat(name + ".hivis", "#d2d23a", "#c6c630", "plain", rough=0.7, sheen=0.05); vkit.crease_shade(hv, 0.3)
    top(bm, rig, name + ".hivis", hv, trim=vkit.cloth_mat(name + ".hvtrim", "#b9b9b4", "#b9b9b4", "plain", rough=0.5),
        sleeve=("upperarm01", "lowerarm01", 0.02), hem_up=0.10, length=0.0, loose=0.01, base=0.032, placket=False)
    cap(bm, rig, name + ".hardhat", vkit.plain_mat(name + ".hh", "#f2f0ea", rough=0.35), hard=True)
    vkit.mustache2(bm, rig, "#1c1714", width=0.032, full=0.8, tip_up=0.0, droop=0.004)
    return stylise(finish(rig, name), head=1.22)


# ================================================================ crowd
def sari_extra(name, age, col, border, blouse, seed, tint, hair=("#0d0a09", "#3a2e26"), weight=0.55, height=0.45, specs=False):
    bm, rig, H, zt, surf = sari_woman(name, {"name": name, "sex": "female", "age": age, "weight": weight, "height": height, "cup": 0.55, "hair": "ponytail01",
                                             "haircol": "#ffffff", "browcol": "#1a1412", "brows": "eyebrow008", "skin": "young_asian_female",
                                             "tint": tint, "race": IND, "face_seed": seed, "face_amount": 0.7, "targets": big_eyes(1.5)},
                                      col, border, blouse, "ponytail01")
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "brown")
    swap_hair(bm, rig, "ponytail01", name, hair[0], hair[1], bun=True, front=0.05, side=0.0, back=-0.07, lift=0.006, crown=0.014)
    gold = vkit.metal_mat(name + ".gold", "#d4a43a", 0.3)
    vkit.bangles(bm, rig, gold, "L", n=3); vkit.bangles(bm, rig, gold, "R", n=3)
    if specs:
        spectacles(bm, rig, name + ".specs", vkit.metal_mat(name + ".wire", "#3a3430", 0.4))
    return stylise(finish(rig, name), head=1.22, flat=0.55)


def crowd_w1():
    return sari_extra("CrowdW1", 0.55, ("#2f7a48", "#3a8a55", "plain", 40.0), ("#d9a92e", "#b3122e", "#d9a92e"), {"base": "#d9a92e", "keep": 0.4}, 701, (0.56, 0.39, 0.28))


def crowd_w2():
    return sari_extra("CrowdW2", 0.45, ("#b33a6e", "#a8325f", "dots", 70.0), ("#d9a92e", "#f4eedd", "#d9a92e"), {"base": "#2f7a48", "keep": 0.4}, 712, (0.62, 0.44, 0.32))


def crowd_w3():
    return sari_extra("CrowdW3", 0.7, ("#dcae34", "#cf9f28", "plain", 40.0), ("#b3122e", "#7a1020", "#b3122e"), {"base": "#b3122e", "keep": 0.4}, 723,
                      (0.52, 0.36, 0.26), hair=("#77726b", "#c9c5bd"), weight=0.7, specs=True)


def crowd_w4():
    return sari_extra("CrowdW4", 0.5, ("#2f5fa8", "#2a5598", "plain", 40.0), ("#e07a24", "#f4eedd", "#e07a24"), {"base": "#e07a24", "keep": 0.4}, 734, (0.58, 0.41, 0.30))


def dhoti_extra(name, age, tint, seed, dhoti, hem, border, hair=("#0d0a09", "#2e241e"), muscle=0.55, weight=0.5):
    bm, rig, H, zt = dhoti_man(name, {"name": name, "sex": "male", "age": age, "weight": weight, "muscle": muscle, "height": 0.47, "hair": "short02",
                                      "haircol": "#120d0a", "browcol": "#2a2522", "brows": "eyebrow004", "skin": "middleage_asian_male",
                                      "tint": tint, "race": IND, "face_seed": seed, "face_amount": 0.7, "targets": big_eyes(1.5)},
                               dhoti, hem, border)
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "brown")
    swap_hair(bm, rig, "short02", name, hair[0], hair[1], front=0.055, side=-0.01, back=-0.075, lift=0.005, crown=0.012)
    return bm, rig, H, zt


def crowd_m1():      # white kurta-dhoti
    name = "CrowdM1"
    bm, rig, H, zt = dhoti_extra(name, 0.6, (0.56, 0.40, 0.29), 801, ("#f4f1e6", "#e9e4d4"), 0.05, ("#f4f1e6", "#e0d8c4", "#f4f1e6"))
    wk = vkit.cloth_mat(name + ".kurta", "#f2eee4", "#e8e2d4", "plain", rough=0.9, sheen=0.1); vkit.crease_shade(wk, 0.3)
    top(bm, rig, name + ".kurta", wk, trim=vkit.cloth_mat(name + ".trim", "#e2dccb", "#e2dccb", "plain", rough=0.9), sleeve=("lowerarm01", "wrist", 0.85),
        hem_up=0.075, length=0.26, flare=0.03, H=H)
    vkit.mustache2(bm, rig, "#1c1714", width=0.033, full=0.9, tip_up=0.0, droop=0.004)
    return stylise(finish(rig, name), head=1.22)


def crowd_m2():      # elder, bare chest, shawl, sacred thread look kept simple
    name = "CrowdM2"
    bm, rig, H, zt = dhoti_extra(name, 0.8, (0.50, 0.35, 0.25), 812, ("#efe9d8", "#e2dbc6"), 0.10, ("#b3122e", "#d9a92e", "#d9a92e"),
                                 hair=("#77726b", "#d0ccc4"), muscle=0.4, weight=0.4)
    surf = vkit.Surf(bm)
    shawl = vkit.check_mat(name + ".shawl", "#6f8a4a", "#e9dcb0", "#e9dcb0", pitch=0.04, lw=0.08)
    shoulder_cloth(bm, rig, surf, name + ".shawl", -1, shawl, zt, width=0.10, front=0.16, back=0.32, thick=0.008)
    spectacles(bm, rig, name + ".specs", vkit.metal_mat(name + ".wire", "#3a3430", 0.4))
    return stylise(finish(rig, name), head=1.22)


def crowd_s1():      # sadhu, saffron dhoti and shawl, beads
    name = "Sadhu1"
    bm, rig, H, zt = dhoti_extra(name, 0.72, (0.50, 0.34, 0.24), 821, ("#e0782a", "#d46e22"), 0.05, ("#c45a1a", "#e0a02a", "#c45a1a"),
                                 hair=("#5f5a54", "#a8a39b"), muscle=0.45, weight=0.42)
    surf = vkit.Surf(bm)
    saf = vkit.cloth_mat(name + ".shawl", "#e08a30", "#d47e26", "plain", rough=0.9, sheen=0.1)
    shoulder_cloth(bm, rig, surf, name + ".shawl", +1, saf, zt, width=0.11, front=0.2, back=0.36, thick=0.008)
    B = rig.data.bones; neck = B["neck01"].head_local
    lp = vkit.neck_loop(surf, V((neck.x, neck.y + 0.02, neck.z - 0.035)), n=96, lift=0.0045)
    vkit.copy_weights(vkit.beads(name + ".beads", lp, 0.006, vkit.plain_mat(name + ".beads", "#5b3418", rough=0.35)), bm, rig, k=3)
    vkit.mustache2(bm, rig, "#8a857d", width=0.038, full=1.2, tip_up=0.0, droop=0.008, bushy=True)
    return stylise(finish(rig, name), head=1.22)


def crowd_s2():      # sadhu in a saffron turban and kurta
    name = "Sadhu2"
    bm, rig, H, zt = dhoti_extra(name, 0.62, (0.54, 0.38, 0.27), 832, ("#e8862c", "#dc7c24"), 0.05, ("#b8561a", "#e0a02a", "#b8561a"))
    saf = vkit.cloth_mat(name + ".kurta", "#e8862c", "#dc7c24", "plain", rough=0.9, sheen=0.1); vkit.crease_shade(saf, 0.3)
    top(bm, rig, name + ".kurta", saf, trim=vkit.cloth_mat(name + ".trim", "#b8561a", "#b8561a", "plain", rough=0.9), sleeve=("lowerarm01", "wrist", 0.85),
        hem_up=0.075, length=0.26, flare=0.03, H=H)
    vkit.pagri2(bm, rig, vkit.cloth_mat(name + ".pagri", "#d8641c", "#c85a18", "plain", rough=0.85), height=0.12, puff=1.15, tail=False)
    return stylise(finish(rig, name), head=1.22)


def crowd_y1():      # young man in shirt and trousers
    name = "CrowdY1"
    bm, rig = vkit.make_human({"name": name, "sex": "male", "age": 0.48, "weight": 0.45, "muscle": 0.55, "height": 0.55, "hair": "short02",
                               "haircol": "#120d0a", "brows": "eyebrow005", "mhclothes": ["male_casualsuit05", "shoes05"], "skin": "young_asian_male",
                               "tint": (0.60, 0.43, 0.31), "race": IND, "face_seed": 841, "face_amount": 0.6, "targets": big_eyes(1.5)})
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "brown")
    swap_hair(bm, rig, "short02", name, "#0d0a09", "#2e241e", front=0.045, side=-0.005, back=-0.075, lift=0.007, crown=0.02)
    trousers(bm, rig, "#59606b", "#2a2a2a")
    sh = vkit.cloth_mat(name + ".shirt", "#3f8f8a", "#38837e", "plain", rough=0.85, sheen=0.08); vkit.crease_shade(sh, 0.3)
    top(bm, rig, name + ".shirt", sh, trim=vkit.cloth_mat(name + ".trim", "#2f706c", "#2f706c", "plain", rough=0.85), sleeve=("upperarm01", "lowerarm01", 0.6),
        hem_up=0.04, length=0.06, flare=0.02, loose=0.02)
    return stylise(finish(rig, name), head=1.22)


def crowd_g1():      # girl, pink kameez and white salwar
    name = "Girl"
    bm, rig = vkit.make_human({"name": name, "sex": "female", "age": 0.15, "weight": 0.45, "muscle": 0.4, "height": 0.5, "hair": "ponytail01",
                               "haircol": "#120d0a", "brows": "eyebrow008", "skin": "young_asian_female", "cup": 0.0,
                               "tint": (0.60, 0.43, 0.31), "race": IND, "face_seed": 851, "face_amount": 0.5,
                               "targets": big_eyes(1.8) + [("head", "head-round", 0.3)]})
    vkit.set_image(vkit.child(bm, "high-poly"), EYES % "brown")
    swap_hair(bm, rig, "ponytail01", name, "#0d0a09", "#2e241e", bun=True, front=0.045, side=-0.02, back=-0.09, lift=0.008, crown=0.018)
    H = vkit.height(bm); B = rig.data.bones
    wm = vkit.border_mat(name + ".salwar", "#f4f1e6", "#e9e4d4", "plain", band="#f4f1e6", line="#e6dfcd", motif="#f4f1e6", pitch=0.022)
    vkit.wrap(bm, rig, name + ".salwar", H * 0.6, 0.06, wm, edge=-128.0, border=0.0, edge_border=0.0, pleat=(-90.0, 22.0, 5, 0.012), taper=0.05,
              nrings=24, gap=0.012, top_gap=0.005, folds=(9, 0.007))
    pk = vkit.cloth_mat(name + ".kameez", "#d9578a", "#cc4c7e", "dots", scale=80.0, rough=0.9, sheen=0.1); vkit.crease_shade(pk, 0.3)
    top(bm, rig, name + ".kameez", pk, trim=vkit.cloth_mat(name + ".trim", "#e8b23a", "#e8b23a", "plain", rough=0.6), sleeve=("upperarm01", "lowerarm01", 0.95),
        hem_up=0.12, length=0.30, flare=0.025, placket=False, H=H)
    return stylise(finish(rig, name), head=1.3)

BUILDERS = {"Meera": meera, "Raju": raju, "Gopal": gopal, "Officer": officer, "Engineer": engineer,
            "CrowdW1": crowd_w1, "CrowdW2": crowd_w2, "CrowdW3": crowd_w3, "CrowdW4": crowd_w4, "CrowdM1": crowd_m1, "CrowdM2": crowd_m2,
            "Sadhu1": crowd_s1, "Sadhu2": crowd_s2, "CrowdY1": crowd_y1, "Girl": crowd_g1}

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    OUT = argv[0] if argv and not argv[0].startswith("--") else os.path.join(HERE, "out", "cast.blend")
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else list(BUILDERS)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    import traceback
    for nm in only:
        try:
            BUILDERS[nm]()
            print("BUILT", nm)
        except Exception:
            print("FAILED", nm); traceback.print_exc()
            for o in list(bpy.data.objects):          # drop the half-built character
                if o.name.startswith(nm) and not any(o.name == r.name or o.parent == r for _, r in chars.BUILT):
                    bpy.data.objects.remove(o, do_unlink=True)
    for nm, rig in chars.BUILT:
        poses.reset(rig)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("DONE", OUT, [n for n, _ in chars.BUILT])
