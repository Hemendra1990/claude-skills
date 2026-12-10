# anime_cast.py - build an anime cast from VRoid VRM avatars that drops into the MPFB-named pose + lip-sync code
# (scripts/poses.py, the film engine in examples/aakhri/blender/film.py). Proven on the Aakhri film, 2026-11-21.
#   Blender -b --python anime_cast.py -- cast.json [--only Name1,Name2]
# cast.json:
#   {"vrm_dir": "~/my-film/anime/vrm", "out": "~/my-film/blender/out/chars_anime.blend",
#    "cast": {"Meera": {"src": "AvatarSample_A", "hair": "black", "skin": [0.86, 0.68, 0.56], "tops": "yellow", "bottoms": "navy"},
#             "Arjun": {"src": "AvatarSample_C", "hair": "black", "skin": [0.80, 0.61, 0.48], "scarf": [0.62, 0.035, 0.03]},
#             "Ramesh": {"src": "HairSample_Male", "hair": "grey", "skin": [0.75, 0.56, 0.44], "tops": "navy", "cap": true, "glasses": true}},
#    "cloth": {"teal": [0.48, 0.70, 0.60]}}          optional extra costume colours: [hue 0-1, min saturation, value scale]
# Per character: src (VRM file name without .vrm), hair black|grey|brown|keep, skin [r,g,b] display colour or "keep",
#   iris brown|keep, tops / bottoms = a cloth colour name, scarf true|[r,g,b], cap true (peaked cap; cap_color / band_color
#   [r,g,b], default railway navy + gold), glasses true.
# --only rebuilds just those characters inside an existing `out` file (the others are kept).
# What it does (each character in its own collection CH_<Name>, rig "<Name>.rig" at the origin facing -Y):
#   * VRoid J_Bip bones renamed to the MPFB names the pose code uses (vertex groups follow); MPFB-only bones the code
#     touches are added as tiny non-deforming dummy bones (bone["dummy"] = 1, poses.real() skips them).
#   * VRoid Fcl_ expressions copied into the MPFB face-unit shape keys (x_mouth-open = A, x_mouth-pursing = U, ...),
#     brow/eye expressions split into left/right halves by vertex x.
#   * MToon base + shade textures recoloured on per-character copies (numpy HSV), so two characters from one VRM differ.
#   * props as toon-shaded meshes with an inverted-hull ink line, skinned rigidly to one bone.
import bpy, os, sys, math, colorsys
import numpy as np
from mathutils import Vector as V, Matrix
import json
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CFG = json.load(open(os.path.expanduser(argv[0])))
VRM = os.path.expanduser(CFG["vrm_dir"]); OUT = os.path.expanduser(CFG["out"])
ONLY = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
sc = bpy.context.scene

BONES = {"J_Bip_C_Spine": "spine04", "J_Bip_C_Chest": "spine03", "J_Bip_C_UpperChest": "spine02", "J_Bip_C_Neck": "neck02",
         "J_Bip_C_Head": "head"}
for s in ("L", "R"):
    BONES.update({"J_Bip_%s_Shoulder" % s: "clavicle.%s" % s, "J_Bip_%s_UpperArm" % s: "upperarm01.%s" % s,
                  "J_Bip_%s_LowerArm" % s: "lowerarm01.%s" % s, "J_Bip_%s_Hand" % s: "wrist.%s" % s,
                  "J_Bip_%s_UpperLeg" % s: "upperleg01.%s" % s, "J_Bip_%s_LowerLeg" % s: "lowerleg01.%s" % s,
                  "J_Bip_%s_Foot" % s: "foot.%s" % s, "J_Bip_%s_ToeBase" % s: "toe1-1.%s" % s})
    for k, f in (("Thumb", 1), ("Index", 2), ("Middle", 3), ("Ring", 4), ("Little", 5)):
        for j in (1, 2, 3):
            BONES["J_Bip_%s_%s%d" % (s, k, j)] = "finger%d-%d.%s" % (f, j, s)
# MPFB bones the code reads that VRoid has no counterpart for: (name, parent after renaming)
DUMMY = [("spine01", "spine02"), ("spine05", "spine04"), ("neck01", "neck02"), ("neck03", "neck02")] + \
        [(n % s, p % s) for s in ("L", "R") for n, p in (("upperarm02.%s", "upperarm01.%s"), ("lowerarm02.%s", "lowerarm01.%s"),
                                                         ("shoulder01.%s", "clavicle.%s"))]
# VRoid expression (suffix after Fcl_) -> MPFB face units; side: None both, "L" character's left (+X) half, "R" right half
FACE = [("MTH_A", "x_mouth-open", None), ("MTH_U", "x_mouth-pursing", None), ("MTH_I", "x_mouth-corner-puller", None),
        ("MTH_Sorrow", "x_mouth-depression", None),
        ("EYE_Close_L", "x_eye-left-closure", None), ("EYE_Close_R", "x_eye-right-closure", None),
        ("EYE_Surprised", "x_eye-left-opened-up", "L"), ("EYE_Surprised", "x_eye-right-opened-up", "R"),
        ("EYE_Angry", "x_eye-left-slit", "L"), ("EYE_Angry", "x_eye-right-slit", "R"),
        ("BRW_Sorrow", "x_eyebrows-left-inner-up", "L"), ("BRW_Sorrow", "x_eyebrows-right-inner-up", "R"),
        ("BRW_Angry", "x_eyebrows-left-down", "L"), ("BRW_Angry", "x_eyebrows-right-down", "R"),
        ("BRW_Surprised", "x_eyebrows-left-up", "L"), ("BRW_Surprised", "x_eyebrows-right-up", "R")]

CAST = {n: s for n, s in CFG["cast"].items() if ONLY is None or n in ONLY}


# ------------------------------------------------------------------ colour work on texture pixels (display values)
def rgb_to_hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a[..., :3].max(-1); mn = a[..., :3].min(-1); d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    rc = np.where(m, (mx - r) / np.where(m, d, 1), 0); gc = np.where(m, (mx - g) / np.where(m, d, 1), 0); bc = np.where(m, (mx - b) / np.where(m, d, 1), 0)
    h = np.where(r == mx, bc - gc, np.where(g == mx, 2.0 + rc - bc, 4.0 + gc - rc)); h = (h / 6.0) % 1.0
    s = np.where(mx > 1e-6, d / np.where(mx > 1e-6, mx, 1), 0)
    return h, s, mx


def hsv_to_rgb(h, s, v):
    i = np.floor(h * 6.0).astype(int) % 6; f = h * 6.0 - np.floor(h * 6.0)
    p = v * (1 - s); q = v * (1 - s * f); t = v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v]); g = np.choose(i, [t, v, v, q, p, p]); b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], -1)


def recolor(img, fn):
    w, h = img.size
    if w * h == 0: return
    a = np.empty(w * h * 4, dtype=np.float32); img.pixels.foreach_get(a); a = a.reshape(-1, 4)
    a[:, :3] = np.clip(fn(a[:, :3].copy()), 0, 1)
    img.pixels.foreach_set(a.ravel()); img.update(); img.pack()


def op_hair(kind):
    def f(c):
        h, s, v = rgb_to_hsv(c)
        if kind == "grey":
            return hsv_to_rgb(np.full_like(h, 0.6), s * 0.06, 0.50 + 0.42 * v)
        if kind == "brown":
            return hsv_to_rgb(np.full_like(h, 0.07), np.clip(s * 0.5 + 0.35, 0, 0.6), 0.06 + 0.30 * v)
        return hsv_to_rgb(np.full_like(h, 0.63), np.minimum(s, 0.35) * 0.45, 0.035 + 0.24 * v)
    return f


def op_skin(target):
    def f(c):
        ref = np.array([0.98, 0.88, 0.82]); t = np.array(target)
        return c * (t / ref)
    return f


def op_iris(c):
    h, s, v = rgb_to_hsv(c)
    return hsv_to_rgb(np.full_like(h, 0.07), np.clip(s * 0.9 + 0.2, 0, 0.75), v * 0.55)


CLOTH = {"yellow": (0.125, 0.86, 1.0), "brown": (0.07, 0.48, 0.55), "navy": (0.62, 0.60, 0.26), "maroon": (0.98, 0.65, 0.45),
         "green": (0.33, 0.55, 0.55), "red": (0.0, 0.80, 0.75), "white": (0.10, 0.04, 1.05)}
CLOTH.update({k: tuple(v) for k, v in CFG.get("cloth", {}).items()})
def op_cloth(name, keep_dark=True):
    hue, sat, vs = CLOTH[name]
    def f(c):
        h, s, v = rgb_to_hsv(c)
        light = v > 0.28 if keep_dark else np.ones_like(v, dtype=bool)
        nh = np.where(light, hue, h); ns = np.where(light, np.maximum(s, sat * (0.75 + 0.25 * v)), s)
        nv = np.where(light, np.clip(v * vs, 0, 1), v)
        return hsv_to_rgb(nh, ns, nv)
    return f


# ------------------------------------------------------------------ a small toon material for the added props
def toon(name, color, shade=0.45):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (shade, shade, shade, 1)
    ramp.color_ramp.elements[1].position = 0.06; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    mul.inputs[7].default_value = (*color, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(d.outputs[0], s2r.inputs[0]); nt.links.new(s2r.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], mul.inputs[6]); nt.links.new(mul.outputs[2], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    d.inputs[0].default_value = (1, 1, 1, 1)
    return m


def mesh_obj(name, verts, faces, coll, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); coll.objects.link(ob); return ob


def skin_to(ob, rig, bone):
    """rigid follow of one bone through the armature modifier (keeps the MPFB 'meshes are rig children' layout)"""
    ob.parent = rig; vg = ob.vertex_groups.new(name=bone); vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    md = ob.modifiers.new("arm", "ARMATURE"); md.object = rig


def outline(ob, width=0.0025):
    """inverted-hull ink line like the VRoid meshes"""
    ink = bpy.data.materials.get("anime_ink") or toon("anime_ink", (0.02, 0.02, 0.03))
    ink.use_backface_culling = True
    ob.data.materials.append(ink); md = ob.modifiers.new("ink", "SOLIDIFY"); md.thickness = width; md.offset = 1.0
    md.use_flip_normals = True; md.material_offset = len(ob.data.materials) - 1; md.use_rim = False


def ring(cx, cy, cz, rx, ry, rminor, n=32, m=10, tilt=0.0):
    vs, fs = [], []
    for i in range(n):
        a = 2 * math.pi * i / n; ca, sa = math.cos(a), math.sin(a)
        for j in range(m):
            b = 2 * math.pi * j / m
            r = 1.0 + rminor * math.cos(b) / max(rx, ry)
            vs.append((cx + rx * ca * r, cy + ry * sa * r, cz + rminor * math.sin(b) + tilt * sa))
    for i in range(n):
        for j in range(m):
            a0 = i * m + j; a1 = i * m + (j + 1) % m; b0 = ((i + 1) % n) * m + j; b1 = ((i + 1) % n) * m + (j + 1) % m
            fs.append((a0, b0, b1, a1))
    return vs, fs


def ring_xz(cx, cy, cz, rx, rz, rminor, n=28, m=6):
    """a thin ring standing in the XZ plane (a glasses rim facing -Y)"""
    vs, fs = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(m):
            b = 2 * math.pi * j / m
            vs.append((cx + (rx + rminor * math.cos(b)) * math.cos(a), cy + rminor * math.sin(b), cz + (rz + rminor * math.cos(b)) * math.sin(a)))
    for i in range(n):
        for j in range(m):
            a0 = i * m + j; a1 = i * m + (j + 1) % m; b0 = ((i + 1) % n) * m + j; b1 = ((i + 1) % n) * m + (j + 1) % m
            fs.append((a0, b0, b1, a1))
    return vs, fs


def slab(x0, x1, y, z0, z1, t, bulge=0.0, n=8):
    """a thin strip hanging from z1 down to z0 at depth y (scarf tail), bulging toward -Y in the middle"""
    vs, fs = [], []
    for i in range(n + 1):
        z = z1 + (z0 - z1) * i / n; by = -bulge * math.sin(math.pi * i / n)
        for (x, dy) in ((x0, 0), (x1, 0), (x1, t), (x0, t)):
            vs.append((x, y + by + dy, z))
    for i in range(n):
        for k in range(4):
            a = i * 4 + k; b = i * 4 + (k + 1) % 4
            fs.append((a, b, b + 4, a + 4))
    fs.append((0, 3, 2, 1)); fs.append((n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3))
    return vs, fs


def front_y(objs, x, z, dx=0.012, dz=0.012):
    best = None
    for o in objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if abs(p.x - x) < dx and abs(p.z - z) < dz:
                best = p.y if best is None else min(best, p.y)
    return best


def radius_at(objs, z, cx, cy, dz=0.015):
    r = 0.0; rx = 0.0; ry = 0.0
    for o in objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if abs(p.z - z) < dz:
                rx = max(rx, abs(p.x - cx)); ry = max(ry, abs(p.y - cy))
    return rx, ry


# ------------------------------------------------------------------ build one character
def build(name, spec):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.vrm(filepath=os.path.join(VRM, spec["src"] + ".vrm"))
    new = [o for o in bpy.data.objects if o not in before]
    rig = [o for o in new if o.type == "ARMATURE"][0]; ms = [o for o in new if o.type == "MESH"]
    coll = bpy.data.collections.new("CH_" + name); bpy.context.scene.collection.children.link(coll)
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o)
    rig.name = name + ".rig"; rig.data.name = name + ".rig"
    for o in ms:
        o.name = "%s.%s" % (name, o.name.split(".")[0])
    # bones -> MPFB names (vertex groups follow), then the dummies
    for b in list(rig.data.bones):
        if b.name in BONES: b.name = BONES[b.name]
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    for n, p in DUMMY:
        if n in eb: continue
        par = eb[p]; d = eb.new(n); d.head = par.head.copy(); d.tail = par.head + (par.tail - par.head).normalized() * 0.03
        d.roll = par.roll; d.parent = par; d.use_deform = False; d.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    for n, p in DUMMY: rig.data.bones[n]["dummy"] = 1
    # face units
    face = max(ms, key=lambda o: len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0)
    kb = face.data.shape_keys.key_blocks; basis = kb[0]
    nv = len(face.data.vertices)
    B = np.empty(nv * 3, dtype=np.float32); basis.data.foreach_get("co", B); B = B.reshape(-1, 3)
    for suf, unit, side in FACE:
        src = next((k for k in kb if k.name.endswith("Fcl_" + suf)), None)
        if src is None: print("FACE missing", name, suf); continue
        Sx = np.empty(nv * 3, dtype=np.float32); src.data.foreach_get("co", Sx); Sx = Sx.reshape(-1, 3)
        dlt = Sx - B
        if side == "L": dlt[B[:, 0] < 0] = 0
        if side == "R": dlt[B[:, 0] > 0] = 0
        k = face.shape_key_add(name=unit, from_mix=False); k.data.foreach_set("co", (B + dlt).ravel()); k.value = 0.0
    for k in kb: k.value = 0.0
    # restyle: own copies of every material + image, then recolour
    seen = {}
    for o in ms:
        for i, m in enumerate(o.data.materials):
            if m is None: continue
            if m.name not in seen:
                mc = m.copy(); mc.name = "%s_%s" % (name, m.name); seen[m.name] = mc
                for nd in mc.node_tree.nodes:
                    if nd.type == "TEX_IMAGE" and nd.image and (nd.name.startswith("Mtoon1BaseColorTexture") or nd.name.startswith("Mtoon1ShadeMultiplyTexture")):
                        nd.image = nd.image.copy(); nd.image.name = "%s_%s" % (name, nd.image.name)
                        mn = m.name
                        if "HAIR" in mn or "FaceBrow" in mn:
                            if spec.get("hair", "keep") != "keep": recolor(nd.image, op_hair(spec["hair"]))
                        elif "SKIN" in mn:
                            if spec.get("skin", "keep") != "keep": recolor(nd.image, op_skin(spec["skin"]))
                        elif "EyeIris" in mn:
                            if spec.get("iris", "brown") != "keep": recolor(nd.image, op_iris)
                        elif "Tops" in mn and spec.get("tops"): recolor(nd.image, op_cloth(spec["tops"]))
                        elif "Bottoms" in mn and spec.get("bottoms"): recolor(nd.image, op_cloth(spec["bottoms"]))
            o.data.materials[i] = seen[m.name]
    bpy.context.view_layer.update()
    B_ = rig.data.bones
    hd = rig.matrix_world @ B_["head"].head_local; nk = rig.matrix_world @ B_["neck02"].head_local
    body = [o for o in ms if o.name.endswith(".Body")]
    hair = [o for o in ms if ".Hair" in o.name]
    if spec.get("scarf"):           # scarf: slim wrap on the collar + two tails down the chest (Aakhri: Arjun's red scarf, a story clue)
        zc_ = nk.z + 0.035; rx, ry = radius_at(body, zc_, nk.x, nk.y)
        col = tuple(spec["scarf"]) if isinstance(spec["scarf"], (list, tuple)) else (0.62, 0.035, 0.03)
        red = toon("anime_scarf_%s" % name, col, 0.5)
        vs, fs = ring(nk.x, nk.y, zc_ - 0.012, rx + 0.008, ry + 0.008, 0.016)     # slim wrap on the collar, rides the chest
        w = mesh_obj(name + ".scarf_neck", vs, fs, coll, red); skin_to(w, rig, "spine02"); outline(w)
        for sx_, lab in ((0.035, "L"), (-0.035, "R")):
            ztop = zc_ - 0.01; zbot = ztop - (0.30 if lab == "L" else 0.24)
            fy = front_y(body, nk.x + sx_, ztop - 0.10, 0.02, 0.05) or (nk.y - 0.1)
            vs, fs = slab(nk.x + sx_ - 0.03, nk.x + sx_ + 0.03, fy - 0.012, zbot, ztop, 0.012, bulge=0.012)
            t = mesh_obj(name + ".scarf_tail" + lab, vs, fs, coll, red); skin_to(t, rig, "spine02"); outline(t)
    if spec.get("cap"):             # Indian Railways peaked cap: low crown on the forehead, flat top, short peak in front
        ey_ = [rig.matrix_world @ B_["J_Adj_%s_FaceEye" % s_].head_local for s_ in ("L", "R") if "J_Adj_%s_FaceEye" % s_ in B_]
        ez = sum(p.z for p in ey_) / len(ey_) if ey_ else hd.z + 0.08
        zb = ez + 0.045; rx, ry = radius_at(hair, zb, hd.x, hd.y, 0.012); r = max(rx, ry) * 0.96 + 0.006
        cy = hd.y + 0.012
        navy = toon("anime_cap_%s" % name, tuple(spec.get("cap_color", (0.035, 0.045, 0.11))), 0.5)       # default: railway navy
        gold = toon("anime_band_%s" % name, tuple(spec.get("band_color", (0.85, 0.62, 0.12))), 0.55)
        n = 36; vs, fs = [], []
        skull = max((o.matrix_world @ v.co).z for o in ms if o.name.endswith((".Face", ".Body")) for v in o.data.vertices)
        tz = max(zb + 0.083, skull + 0.016)                # the crown clears the skull (skin showed through the top)
        rows = ((zb, r), (zb + 0.66 * (tz - zb), r * 1.06), (tz - 0.011, r * 1.11), (tz - 0.003, r * 0.96))
        for z, rr in rows:
            for k in range(n):
                a_ = 2 * math.pi * k / n; vs.append((hd.x + rr * math.cos(a_), cy + rr * math.sin(a_) * 1.04, z))
        for i in range(len(rows) - 1):
            for k in range(n):
                fs.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        vs.append((hd.x, cy, tz)); c_ = len(vs) - 1; t0 = (len(rows) - 1) * n      # flat top: one centre vertex, a fan
        for k in range(n): fs.append((t0 + k, t0 + (k + 1) % n, c_))
        cap = mesh_obj(name + ".cap", vs, fs, coll, navy); skin_to(cap, rig, "head"); outline(cap)
        vs, fs = ring(hd.x, cy, zb + 0.018, r * 1.03, r * 1.07, 0.010, n=36, m=6)
        band = mesh_obj(name + ".cap_band", vs, fs, coll, gold); skin_to(band, rig, "head")
        vs = []; fs = []; n2 = 14
        for k in range(n2 + 1):         # peak: front third of a ring (-Y), tipped down
            a_ = math.pi * 1.22 + math.pi * 0.56 * k / n2
            for rr, dz in ((r * 0.98, 0.0), (r * 1.45, -0.022)):
                vs.append((hd.x + rr * math.cos(a_), cy + rr * math.sin(a_) * 1.04, zb + 0.004 + dz))
        for k in range(n2): fs.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
        brim = mesh_obj(name + ".cap_brim", vs, fs, coll, navy)
        sm = brim.modifiers.new("t", "SOLIDIFY"); sm.thickness = 0.005; skin_to(brim, rig, "head")
        for o in hair:                  # hair inside the cap is hidden (anime spikes would poke through the crown)
            vg = o.vertex_groups.new(name="out_of_cap"); keep = []
            for v in o.data.vertices:
                p = o.matrix_world @ v.co
                if not (p.z > zb + 0.012 and ((p.x - hd.x) ** 2 + (p.y - cy) ** 2) ** 0.5 < r * 1.25): keep.append(v.index)
            vg.add(keep, 1.0, "REPLACE"); mk = o.modifiers.new("cap_mask", "MASK"); mk.vertex_group = "out_of_cap"
            o.modifiers.move(len(o.modifiers) - 1, 0)
    ey = {}
    if spec.get("glasses"):
        ey = {s: rig.matrix_world @ B_["J_Adj_%s_FaceEye" % s].head_local for s in ("L", "R") if "J_Adj_%s_FaceEye" % s in B_}
        faces = [o for o in ms if o.name.endswith(".Face")]
    if spec.get("glasses") and ey:
        frame = toon("anime_glasses", (0.12, 0.08, 0.05), 0.5)
        for s, p in ey.items():
            fy = front_y(faces, p.x, p.z, 0.015, 0.012) or (p.y - 0.06)
            vs, fs = ring_xz(p.x, fy - 0.010, p.z, 0.021, 0.019, 0.0022)
            g = mesh_obj(name + ".glasses_" + s, vs, fs, coll, frame); skin_to(g, rig, "head")
        if len(ey) == 2:
            a, b = ey["L"], ey["R"]; fy = (front_y(faces, 0.0, a.z, 0.01, 0.015) or a.y - 0.06) - 0.012
            vs, fs = slab(-0.012, 0.012, fy, a.z + 0.004, a.z + 0.008, 0.003, n=1)
            br = mesh_obj(name + ".glasses_bridge", [(v[0], v[1], v[2]) for v in vs], fs, coll, frame); skin_to(br, rig, "head")
    zs = [(o.matrix_world @ v.co).z for o in ms for v in o.data.vertices]
    print("ANIME %-7s from %-16s height %.3f bones %d face units %d" % (name, spec["src"], max(zs) - min(zs), len(rig.data.bones),
          sum(1 for k in face.data.shape_keys.key_blocks if k.name.startswith("x_"))))
    return coll, rig


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if ONLY and os.path.exists(OUT):        # --only: rebuild just these characters inside the existing cast file
        bpy.ops.wm.open_mainfile(filepath=OUT)
        for n in ONLY:
            c = bpy.data.collections.get("CH_" + n)
            if c is None: continue
            for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(c)
        for _ in range(3):                  # drop the old copies of their materials and images, so new names stay clean
            for coll_ in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):
                for d in list(coll_):
                    if d.users == 0: coll_.remove(d)
    else:
        for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
        for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    for i, (n, spec) in enumerate(CAST.items()):
        coll, rig = build(n, spec)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("ANIME SAVED", OUT)


main()
