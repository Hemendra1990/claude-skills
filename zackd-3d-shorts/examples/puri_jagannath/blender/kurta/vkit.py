# vkit.py - realistic Rajasthani villagers from MPFB (MakeHuman for Blender, CC0 assets) + procedural Indian clothes.
# Runs inside Blender 5.2 with the MPFB extension (bl_ext.user_default.mpfb). Built for the Piplantri short (2026-11-14).
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.assetservice import AssetService

from bl_ext.user_default.mpfb.services.locationservice import LocationService
MPFB_USER = LocationService.get_user_data()
HDRI = "/content/hdri/sky.hdr" if os.path.exists("/content/hdri/sky.hdr") else "/Volumes/Learning/remotion-tmp/mpfb_dl/sky.hdr"


def A(rel, sub):
    p = AssetService.find_asset_absolute_path(rel, asset_subdir=sub)
    if not p:
        raise RuntimeError("missing asset " + sub + "/" + rel)
    return p


# ---------------------------------------------------------------- materials
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def cloth_mat(name, base, accent=None, pattern="plain", scale=40.0, rough=0.8, sheen=0.15, border=None):
    """Fabric: plain / dots (bandhani tie-dye) / stripes / mirror (embroidered dots that glint). UVs are generated, so patterns use object coords."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.22       # cloth: no bright rim where a surface turns edge-on
    try:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Sheen Roughness"].default_value = 0.5
    except KeyError:
        pass
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    col = N.new("ShaderNodeMix"); col.data_type = "RGBA"
    col.inputs[6].default_value = srgb(base)
    col.inputs[7].default_value = srgb(accent or base)
    if pattern == "dots":
        v = N.new("ShaderNodeTexVoronoi"); v.feature = "F1"
        L.new(mp.outputs["Vector"], v.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.12; r.inputs["From Max"].default_value = 0.2
        r.inputs["To Min"].default_value = 1.0; r.inputs["To Max"].default_value = 0.0
        L.new(v.outputs["Distance"], r.inputs["Value"]); L.new(r.outputs["Result"], col.inputs["Factor"])
    elif pattern == "stripes":
        w = N.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.inputs["Scale"].default_value = 1.0
        w.inputs["Distortion"].default_value = 0.0
        L.new(mp.outputs["Vector"], w.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.45; r.inputs["From Max"].default_value = 0.55
        L.new(w.outputs["Fac"], r.inputs["Value"]); L.new(r.outputs["Result"], col.inputs["Factor"])
    elif pattern == "hstripes":      # thin horizontal lines of the accent colour (a striped T-shirt); scale = lines per metre
        sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"
        ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = scale
        L.new(sp.outputs["Z"], ml.inputs[0]); L.new(ml.outputs[0], fr.inputs[0])
        lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.3
        L.new(fr.outputs[0], lt.inputs[0]); L.new(lt.outputs[0], col.inputs["Factor"])
    elif pattern == "mirror":
        v = N.new("ShaderNodeTexVoronoi"); v.feature = "F1"; v.inputs["Randomness"].default_value = 0.0
        L.new(mp.outputs["Vector"], v.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.16; r.inputs["From Max"].default_value = 0.2
        r.inputs["To Min"].default_value = 1.0; r.inputs["To Max"].default_value = 0.0
        L.new(v.outputs["Distance"], r.inputs["Value"]); L.new(r.outputs["Result"], col.inputs["Factor"])
        L.new(r.outputs["Result"], bsdf.inputs["Metallic"])
    else:
        col.inputs["Factor"].default_value = 0.0
    # woven grain: fine noise into bump
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900.0; nz.inputs["Detail"].default_value = 2
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08
    L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    if border:   # a coloured hem band by object Z (garment local z, set per object via attribute "hem")
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "hem"
        mx2 = N.new("ShaderNodeMix"); mx2.data_type = "RGBA"
        mx2.inputs[7].default_value = srgb(border)
        L.new(col.outputs[2], mx2.inputs[6]); L.new(at.outputs["Fac"], mx2.inputs["Factor"])
        L.new(mx2.outputs[2], bsdf.inputs["Base Color"])
    else:
        L.new(col.outputs[2], bsdf.inputs["Base Color"])
    return m


def metal_mat(name, hexcol="#d8a93a", rough=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(hexcol); b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = rough
    return m


# ---------------------------------------------------------------- human
def tint_skin(obj, mult, value=1.0):
    """Insert a multiply after every diffuse image feeding the skin, to move MakeHuman skins to Rajasthani browns."""
    for slot in obj.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        trees = [m.node_tree] + [n.node_tree for n in m.node_tree.nodes if n.type == "GROUP" and n.node_tree]
        for nt in trees:
            for n in list(nt.nodes):
                if n.type == "TEX_IMAGE" and n.image and "diffuse" in n.image.name.lower() and not n.get("tinted"):
                    n["tinted"] = 1
                    outs = [l for l in nt.links if l.from_node == n and l.from_socket.name == "Color"]
                    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
                    mx.inputs["Factor"].default_value = 1.0
                    mx.inputs[7].default_value = (mult[0] * value, mult[1] * value, mult[2] * value, 1)
                    nt.links.new(n.outputs["Color"], mx.inputs[6])
                    for l in outs:
                        to = l.to_socket; nt.links.remove(l); nt.links.new(mx.outputs[2], to)


def set_image(obj, path):
    img = bpy.data.images.load(path, check_existing=True)
    for slot in obj.material_slots:
        m = slot.material
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and "normal" not in n.image.name.lower() and "ao" not in n.image.name.lower():
                    n.image = img


def recolor_hair(obj, hexcol, keep=0.35):
    for slot in obj.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type == "TEX_IMAGE" and n.image and "diffuse" in n.image.name.lower():
                outs = [l for l in nt.links if l.from_node == n and l.from_socket.name == "Color"]
                mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
                mx.inputs["Factor"].default_value = 1.0 - keep
                mx.inputs[7].default_value = srgb(hexcol)
                nt.links.new(n.outputs["Color"], mx.inputs[6])
                for l in outs:
                    to = l.to_socket; nt.links.remove(l); nt.links.new(mx.outputs[2], to)


def child(bm, kind):
    pool = list(bm.children) + (list(bm.parent.children) if bm.parent else [])
    for c in pool:
        if kind.lower() in c.name.lower():
            return c
    return None


def make_human(spec):
    sex = spec.get("sex", "female")
    macro = {"gender": 0.0 if sex == "female" else 1.0, "age": spec.get("age", 0.5), "muscle": spec.get("muscle", 0.5),
             "weight": spec.get("weight", 0.5), "height": spec.get("height", 0.5), "proportions": 0.5,
             "cupsize": spec.get("cup", 0.5), "firmness": 0.5,
             "race": spec.get("race", {"african": 0.3, "asian": 0.3, "caucasian": 0.4})}
    bm = HumanService.create_human(macro_detail_dict=macro)
    bm.name = spec["name"]
    if spec.get("face_seed") is not None:
        vary_face(bm, spec["face_seed"], spec.get("face_amount", 1.0))
    if spec.get("targets"):
        from bl_ext.user_default.mpfb.services.targetservice import TargetService as _TS
        for cat, nm, wt in spec["targets"]:
            tp = os.path.join(_tdir(), cat, nm + ".target.gz")
            if os.path.exists(tp):
                _TS.load_target(bm, tp, weight=wt)
            else:
                print("NO TARGET", tp)
    HumanService.set_character_skin(A(spec.get("skin", "young_asian_female") + "/" + spec.get("skin", "young_asian_female") + ".mhmat", "skins"), bm, skin_type="ENHANCED_SSS")
    HumanService.add_builtin_rig(bm, "default")     # rig FIRST: assets added later get armature weights (clothes added
    # before the rig stayed in the A-pose when the arms were posed, 2026-11-14)
    parts = [("eyes", "high-poly/high-poly.mhclo"), ("eyebrows", spec.get("brows", "eyebrow001") + "/" + spec.get("brows", "eyebrow001") + ".mhclo"),
             ("eyelashes", "eyelashes02/eyelashes02.mhclo"), ("teeth", "teeth_base/teeth_base.mhclo"), ("tongue", "tongue01/tongue01.mhclo")]
    if spec.get("hair"):
        parts.append(("hair", spec["hair"] + "/" + spec["hair"] + ".mhclo"))
    for part, f in parts:
        HumanService.add_mhclo_asset(A(f, part), bm, asset_type=part, subdiv_levels=1, material_type="MAKESKIN")
    eyes = child(bm, "high-poly")
    if eyes:
        set_image(eyes, MPFB_USER + "/eyes/materials/brown_eye.png")
    for c in spec.get("mhclothes", []):
        HumanService.add_mhclo_asset(A(c + "/" + c + ".mhclo", "clothes"), bm, asset_type="Clothes", subdiv_levels=1, material_type="MAKESKIN")
    tint_skin(bm, spec.get("tint", (0.78, 0.6, 0.47)), spec.get("tintv", 1.0))
    skin_fix(bm)
    if spec.get("expressions", True):
        add_expressions(bm)
    hair = child(bm, spec["hair"]) if spec.get("hair") else None
    if hair:
        recolor_hair(hair, spec.get("haircol", "#120d0a"))
        if spec.get("haircol_set"):
            set_image(hair, spec["haircol_set"])
    for nm in ("eyebrow", "eyelash"):
        c = child(bm, nm)
        if c:
            recolor_hair(c, spec.get("browcol", "#0e0a08"), keep=0.2)
    rig = bm.parent
    rig.name = spec["name"] + ".rig"
    return bm, rig



_CO_CACHE = {}


def body_co(bm):
    """World coordinates per vertex WITH the MPFB macro shape keys (the basis mesh is a neutral ~1.7 m human, so measuring
    v.co put veils 13 cm above a 1.55 m woman, 2026-11-14) and without armature/mask modifiers (same vertex indices)."""
    key = bm.name
    if key in _CO_CACHE:
        return _CO_CACHE[key]
    saved = [(m, m.show_viewport) for m in bm.modifiers]
    for m, _ in saved:
        m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = bm.evaluated_get(dg); me = ev.to_mesh()
    co = [bm.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    for m, sv in saved:
        m.show_viewport = sv
    bpy.context.view_layer.update()
    assert len(co) == len(bm.data.vertices), "body_co vertex count changed"
    _CO_CACHE[key] = co
    return co


def height(bm):
    return max(p.z for p in body_co(bm))

# ---------------------------------------------------------------- body sampling helpers
def world_verts(bm, group_names, thresh=0.5, body_only=True):
    """World positions (rest) of body verts whose summed weight in group_names >= thresh."""
    idx = {bm.vertex_groups[g].index for g in group_names if g in bm.vertex_groups}
    bodyi = bm.vertex_groups["body"].index if "body" in bm.vertex_groups else None
    out = []
    co = body_co(bm)
    for v in bm.data.vertices:
        w = 0.0; isbody = bodyi is None
        for g in v.groups:
            if g.group in idx:
                w += g.weight
            if g.group == bodyi and g.weight > 0.5:
                isbody = True
        if w >= thresh and (isbody or not body_only):
            out.append(co[v.index])
    return out


def bbox(pts):
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def ring_radius(bm, z, dz=0.012, cx=0.0, cy=None, arm_cut=0.24):
    """Elliptic radii (rx, ry) and centre of the body cross-section at height z (arms excluded by |x| < arm_cut)."""
    bodyi = bm.vertex_groups["body"].index
    pts = []
    co = body_co(bm)
    for v in bm.data.vertices:
        p = co[v.index]
        if abs(p.z - z) < dz and abs(p.x - cx) < arm_cut:
            if any(g.group == bodyi and g.weight > 0.5 for g in v.groups):
                pts.append(p)
    if not pts:
        return 0.15, 0.1, Vector((cx, 0, z))
    mn, mx = bbox(pts)
    c = (mn + mx) / 2
    return (mx.x - mn.x) / 2, (mx.y - mn.y) / 2, c


def add_weights(obj, rig, fn):
    """fn(world_pos) -> {bone: weight}; then armature modifier + parent to rig."""
    for v in obj.data.vertices:
        p = obj.matrix_world @ v.co
        for b, w in fn(p).items():
            if w <= 0:
                continue
            vg = obj.vertex_groups.get(b) or obj.vertex_groups.new(name=b)
            vg.add([v.index], w, "REPLACE")
    mod = obj.modifiers.new("Armature", "ARMATURE"); mod.object = rig
    mw = obj.matrix_world.copy(); obj.parent = rig; obj.matrix_world = mw


def mesh_obj(name, verts, faces, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def tube(name, rings, nseg=48, close_top=False):
    """rings: list of (cx, cy, z, rx, ry, wobble_fn(theta)->scale)."""
    verts, faces = [], []
    for (cx, cy, z, rx, ry, wf) in rings:
        for i in range(nseg):
            t = 2 * math.pi * i / nseg
            s = wf(t) if wf else 1.0
            verts.append((cx + rx * s * math.cos(t), cy + ry * s * math.sin(t), z))
    for r in range(len(rings) - 1):
        for i in range(nseg):
            a = r * nseg + i; b = r * nseg + (i + 1) % nseg
            faces.append((a, b, b + nseg, a + nseg))
    return mesh_obj(name, verts, faces)


def finish_cloth(ob, mat, thick=0.004, subdiv=1):
    ob.data.materials.append(mat)
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0
    if subdiv:
        sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = subdiv; sd.render_levels = subdiv
    # garment must render after armature: armature first in stack
    arm = ob.modifiers.get("Armature")
    if arm:
        bpy.context.view_layer.objects.active = ob
        with bpy.context.temp_override(object=ob):
            bpy.ops.object.modifier_move_to_index(modifier="Armature", index=0)


def hem_attr(ob, z0, z1, band=0.06):
    """float attribute 'hem' = 1 inside the band above the lower hem z0, else 0 (for a coloured border)."""
    at = ob.data.attributes.new("hem", "FLOAT", "POINT")
    for i, v in enumerate(ob.data.vertices):
        z = (ob.matrix_world @ v.co).z
        at.data[i].value = 1.0 if z < z0 + band else 0.0


# ---------------------------------------------------------------- garments
def skirt(bm, rig, name, z_top, z_hem, flare, mat, pleats=44, depth=0.035, nrings=14, border_band=0.07):
    cx = (rig.matrix_world @ rig.data.bones["root"].head_local).x
    rx0, ry0, c0 = ring_radius(bm, z_top, cx=cx)
    rings = []
    for k in range(nrings):
        t = k / (nrings - 1)
        z = z_top + (z_hem - z_top) * t
        rx, ry, c = ring_radius(bm, z, cx=cx) if t < 0.35 else (None, None, None)
        base_rx = max(rx0 + 0.012, (rx or 0) + 0.015) if t < 0.35 else rx0
        base_ry = max(ry0 + 0.012, (ry or 0) + 0.015) if t < 0.35 else ry0
        R = 1.0 + flare * t ** 1.3
        amp = depth * t ** 0.8
        rings.append((c0.x, c0.y, z, base_rx * R, base_ry * R * 1.05, (lambda a, amp=amp, k=k: 1.0 + amp * (0.7 * math.sin(pleats * a) + 0.3 * math.sin(pleats * 0.5 * a + 1.3 + 0.2 * k)))))
    ob = tube(name, rings, nseg=96)
    if border_band:
        hem_attr(ob, z_hem, z_top, border_band)
    hip = c0.z
    def wf(p):
        t = max(0.0, min(1.0, (z_top - p.z) / max(0.01, z_top - z_hem)))
        side = max(-1, min(1, (p.x - cx) / 0.12))
        legL = 0.8 * t * max(0, 0.5 + 0.5 * side); legR = 0.8 * t * max(0, 0.5 - 0.5 * side)
        return {"root": 1.0 - legL - legR, "upperleg01.L": legL, "upperleg01.R": legR}
    add_weights(ob, rig, wf)
    finish_cloth(ob, mat)
    return ob


def hug(bm, rig, name, groups, offset, mat, thresh=0.5, zmin=-9, zmax=9, xmax=9, subdiv=1, thick=0.003, smooth=6):
    """Garment that follows the body: copy body faces in the groups, push out along normals, keep weights."""
    ob = bm.copy(); ob.data = bm.data.copy(); ob.name = name
    bpy.context.scene.collection.objects.link(ob)
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    ob.shape_key_clear() if ob.data.shape_keys else None
    idx = {ob.vertex_groups[g].index for g in groups if g in ob.vertex_groups}
    bodyi = ob.vertex_groups["body"].index
    b = bmesh.new(); b.from_mesh(ob.data)
    dl = b.verts.layers.deform.active
    kill = []
    for v in b.verts:
        d = v[dl]
        w = sum(d.get(i, 0.0) for i in idx)
        p = ob.matrix_world @ v.co
        if w < thresh or d.get(bodyi, 0.0) < 0.5 or not (zmin <= p.z <= zmax) or abs(p.x) > xmax:
            kill.append(v)
    bmesh.ops.delete(b, geom=kill, context="VERTS")
    # drop helper-only loose bits
    for _ in range(smooth):
        bmesh.ops.smooth_vert(b, verts=b.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    b.normal_update()
    for v in b.verts:
        v.co += v.normal * offset
    b.to_mesh(ob.data); b.free()
    ob.data.materials.clear(); ob.data.materials.append(mat)
    ob.modifiers.new("Armature", "ARMATURE").object = rig
    ob.parent = rig
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0
    if subdiv:
        sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = subdiv; sd.render_levels = subdiv
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def head_frame(bm):
    pts = world_verts(bm, ["head"], 0.6)
    mn, mx = bbox(pts)
    return mn, mx


def pagri(bm, rig, mat, tail_mat=None, height=0.11, bands=6, puff=1.12):
    """Rajasthani turban: stacked tilted bands round the skull + a crown + a tail down the back."""
    mn, mx = head_frame(bm)
    c = (mn + mx) / 2
    rx, ry = (mx.x - mn.x) / 2, (mx.y - mn.y) / 2
    top = mx.z
    zb = top - 0.075   # the brow line where the turban sits
    objs = []
    for k in range(bands):
        t = k / max(1, bands - 1)
        z = zb + height * t * 0.85
        s = puff * (1.0 + 0.08 * math.sin(t * math.pi)) * (1.0 - 0.25 * t ** 3)
        tilt = (0.035 if k % 2 == 0 else -0.035)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.16, major_segments=64, minor_segments=12,
                                         location=(c.x, c.y + 0.004, z), rotation=(tilt * 2.2, tilt, 0))
        o = bpy.context.object
        o.scale = (rx * s * 1.03, ry * s * 1.06, 0.12 * 1.0)
        o.name = bm.name + ".pagri%d" % k
        objs.append(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=(c.x, c.y, zb + height * 0.55))
    crown = bpy.context.object; crown.scale = (rx * puff * 0.98, ry * puff * 1.0, height * 0.75); crown.name = bm.name + ".pagri_crown"
    objs.append(crown)
    # tail (the loose end) down the back of the neck
    bpy.ops.mesh.primitive_cube_add(location=(c.x + 0.02, mx.y + 0.03, zb - 0.12))
    tail = bpy.context.object; tail.scale = (0.055, 0.008, 0.16); tail.rotation_euler = (0.18, 0, 0.12); tail.name = bm.name + ".pagri_tail"
    objs.append(tail)
    with bpy.context.temp_override(selected_editable_objects=objs, active_object=objs[0]):
        pass
    for o in objs:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    t = bpy.context.object; t.name = bm.name + ".pagri"
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    t.data.materials.clear(); t.data.materials.append(mat)
    for p in t.data.polygons:
        p.use_smooth = True
    add_weights(t, rig, lambda p: {"head": 1.0})
    sd = t.modifiers.new("sub", "SUBSURF"); sd.levels = 1
    bpy.ops.object.select_all(action="DESELECT")
    return t


def bangles(bm, rig, mat, side="L", n=6):
    pts = world_verts(bm, ["wrist." + side, "lowerarm02." + side], 0.6)
    if not pts:
        return None
    mn, mx = bbox(pts)
    # lower forearm: a ring stack along the arm axis; arms are in A-pose so build around the wrist bone
    pb = rig.data.bones["lowerarm02." + side]
    head = rig.matrix_world @ pb.head_local; tail = rig.matrix_world @ pb.tail_local
    axis = (tail - head).normalized()
    objs = []
    for k in range(n):
        pos = tail - axis * (0.012 * k + 0.01)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.0035, major_segments=32, minor_segments=8, location=pos)
        o = bpy.context.object
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = axis.to_track_quat("Z", "Y")
        objs.append(o)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object; o.name = bm.name + ".bangles" + side
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(mat)
    add_weights(o, rig, lambda p: {"lowerarm02." + side: 1.0})
    bpy.ops.object.select_all(action="DESELECT")
    return o


def odhni_sim(bm, rig, mat, frames=70, width=1.05, length=1.6):
    """Veil: a cloth sheet laid from the hairline backwards, pinned on the crown front, dropped over head and shoulders
    (arms already posed down), then bound to the body with Surface Deform so it follows animation."""
    mn, mx = head_frame(bm)
    c = (mn + mx) / 2
    front = mn.y + 0.035          # face is toward -Y
    z0 = mx.z + 0.012
    nx, ny = 50, 70
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            verts.append((c.x - width / 2 + width * i / nx, front + length * j / ny, z0))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    # conform: drop every vertex inside the head footprint onto the head/hair (evaluated, posed) + 1 cm
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    trees = []
    for o in [bm] + [ch for ch in list(bm.children) + list(bm.parent.children) if ch.type == "MESH" and any(k in ch.name.lower() for k in ("braid", "long", "ponytail", "bob", "short", "afro"))]:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        trees.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
        ev.to_mesh_clear()
    vv = []
    for (x, y, z) in verts:
        best = None
        for t in trees:
            hit = t.ray_cast(Vector((x, y, z + 0.3)), Vector((0, 0, -1)), 0.45)
            if hit[0] is not None and (best is None or hit[0].z > best):
                best = hit[0].z
        vv.append((x, y, best + 0.012 if best is not None and best > mn.z + 0.08 else z))
    print("ODHNI conform hits", sum(1 for a, b in zip(vv, verts) if a[2] != b[2]), "of", len(vv), "head", tuple(round(q, 3) for q in mn), tuple(round(q, 3) for q in mx))
    verts = vv
    sh = mesh_obj(bm.name + ".odhni", verts, faces)
    pin = sh.vertex_groups.new(name="pin")
    ids = [k for k, v in enumerate(verts) if v[1] < front + 0.13 and abs(v[0] - c.x) < 0.085 and v[2] < z0 - 0.0001 + 0.5]
    pin.add(ids, 1.0, "REPLACE")
    cl = sh.modifiers.new("cloth", "CLOTH")
    cs = cl.settings
    cs.quality = 12; cs.mass = 0.1; cs.tension_stiffness = 6; cs.compression_stiffness = 2; cs.bending_stiffness = 0.05
    cs.air_damping = 2.0; cs.vertex_group_mass = "pin"
    cl.collision_settings.use_self_collision = False
    cl.collision_settings.distance_min = 0.005
    cl.point_cache.frame_start = 1; cl.point_cache.frame_end = frames
    if not bm.modifiers.get("Collision"):
        bm.modifiers.new("Collision", "COLLISION")
    bm.collision.thickness_outer = 0.006
    for o in list(bm.children) + list(bm.parent.children):
        if o.type == "MESH" and any(k in o.name.lower() for k in ("braid", "long", "ponytail", "bob", "suit")):
            if not o.modifiers.get("Collision"):
                o.modifiers.new("Collision", "COLLISION")
    sc = bpy.context.scene
    for f in range(1, frames + 1):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(sh.evaluated_get(dg))
    sh.modifiers.clear(); sh.data = me
    sc.frame_set(1)
    sd = sh.modifiers.new("bind", "SURFACE_DEFORM"); sd.target = bm
    sc.frame_set(frames)
    bpy.context.view_layer.objects.active = sh
    with bpy.context.temp_override(object=sh, active_object=sh):
        bpy.ops.object.surfacedeform_bind(modifier="bind")
    so = sh.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.002; so.offset = 1.0
    sub = sh.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    sh.data.materials.append(mat)
    for p in sh.data.polygons:
        p.use_smooth = True
    sc.frame_set(1)
    return sh


# ---------------------------------------------------------------- posing
def pose(rig, rots):
    """rots: {bone: (x, y, z) degrees, XYZ euler in the bone's local space}."""
    rig.data.pose_position = "POSE"
    for b, r in rots.items():
        pb = rig.pose.bones.get(b)
        if pb:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = tuple(math.radians(a) for a in r)


ARMS_DOWN = {"upperarm01.L": (0, 0, 0), "upperarm01.R": (0, 0, 0)}


# ---------------------------------------------------------------- v2: re-dye MPFB clothes, parametric pagri
def redye(obj, base, accent=None, pattern="plain", scale=40.0, rough=0.85, keep=0.9, zsplit=None, base2=None, accent2=None, pattern2=None):
    """Replace a MakeHuman garment's colours with ours but keep its folds: our fabric x luminance of the original diffuse.
    zsplit: world z below which a second fabric (base2/accent2/pattern2) is used (shirt above, trousers below)."""
    orig = None
    for slot in obj.material_slots:
        if slot.material and slot.material.use_nodes:
            for n in slot.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and "normal" not in n.image.name.lower() and "_ao" not in n.image.name.lower():
                    orig = n.image
    m = cloth_mat(obj.name + ".dye", base, accent, pattern, scale, rough)
    nt = m.node_tree; N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    col_src = bsdf.inputs["Base Color"].links[0].from_socket
    if zsplit is not None and base2:
        m2col = N.new("ShaderNodeMix"); m2col.data_type = "RGBA"
        m2col.inputs[6].default_value = srgb(base2); m2col.inputs[7].default_value = srgb(accent2 or base2)
        m2col.inputs["Factor"].default_value = 0.0
        sel = N.new("ShaderNodeMix"); sel.data_type = "RGBA"
        sep = N.new("ShaderNodeSeparateXYZ"); tc = N.new("ShaderNodeTexCoord")
        # object space z of the garment = world z because garments sit at the rig origin with identity transform
        L.new(tc.outputs["Object"], sep.inputs[0])
        cmp = N.new("ShaderNodeMath"); cmp.operation = "LESS_THAN"; cmp.inputs[1].default_value = zsplit
        L.new(sep.outputs["Z"], cmp.inputs[0])
        L.new(cmp.outputs[0], sel.inputs["Factor"]); L.new(col_src, sel.inputs[6]); L.new(m2col.outputs[2], sel.inputs[7])
        col_src = sel.outputs[2]
    if orig:
        tx = N.new("ShaderNodeTexImage"); tx.image = orig
        uv = N.new("ShaderNodeUVMap"); L.new(uv.outputs[0], tx.inputs[0])
        bw = N.new("ShaderNodeRGBToBW"); L.new(tx.outputs["Color"], bw.inputs[0])
        # normalise: folds dark, flat areas ~1
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.55
        mr.inputs["To Min"].default_value = 1.0 - keep; mr.inputs["To Max"].default_value = 1.05
        mr.clamp = False
        L.new(bw.outputs[0], mr.inputs["Value"])
        mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
        L.new(col_src, mul.inputs[6])
        cm = N.new("ShaderNodeCombineColor"); L.new(mr.outputs[0], cm.inputs[0]); L.new(mr.outputs[0], cm.inputs[1]); L.new(mr.outputs[0], cm.inputs[2])
        L.new(cm.outputs[0], mul.inputs[7])
        L.new(mul.outputs[2], bsdf.inputs["Base Color"])
    else:
        L.new(col_src, bsdf.inputs["Base Color"])
    obj.data.materials.clear(); obj.data.materials.append(m)
    return m


def pagri2(bm, rig, mat, height=0.13, puff=1.18, wraps=7, tail=True):
    """Rajasthani safa: one cloth dome wrapped diagonally round the skull, sitting on the forehead above the brows."""
    eyeL = rig.matrix_world @ rig.data.bones["eye.L"].head_local
    eyeR = rig.matrix_world @ rig.data.bones["eye.R"].head_local
    mn, mx = head_frame(bm)
    c = (mn + mx) / 2
    rx, ry = (mx.x - mn.x) / 2, (mx.y - mn.y) / 2
    zf = (eyeL.z + eyeR.z) / 2 + 0.045      # front edge: just above the brows
    zb = zf - 0.03                           # back edge lower, over the occiput
    nu, nv = 96, 40
    verts, faces = [], []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu):
            u = 2 * math.pi * i / nu
            back = 0.5 - 0.5 * math.sin(u)        # face is -Y: sin(u) = -1 at the front... y = ry*sin(u)
            zbase = zf + (zb - zf) * (0.5 + 0.5 * math.sin(u))
            # profile: vertical wall then a domed top, a little fuller at the back
            wall = min(1.0, v / 0.62)
            dome = max(0.0, (v - 0.62) / 0.38)
            r = puff * (1.0 + 0.06 * math.sin(math.pi * wall)) * math.cos(dome * math.pi / 2) ** 0.7
            z = zbase + height * (0.78 * wall + 0.42 * math.sin(dome * math.pi / 2))
            ridge = 0.022 * abs(math.sin(wraps * (u / 2 + 1.9 * v))) ** 0.6 * (1 - dome)
            rr = r + ridge * (1 if r > 0.05 else 0)
            verts.append((c.x + rx * rr * math.cos(u), c.y + ry * rr * 1.04 * math.sin(u) + 0.008, z))
    for j in range(nv):
        for i in range(nu):
            a = j * nu + i; b = j * nu + (i + 1) % nu
            faces.append((a, b, b + nu, a + nu))
    top = len(verts); verts.append((c.x, c.y + 0.008, zf + height * 1.2))
    for i in range(nu):
        faces.append((nv * nu + i, nv * nu + (i + 1) % nu, top))
    if tail:
        # the loose end hanging down the back: a strip
        t0 = len(verts)
        for k in range(8):
            z = zb - 0.02 - 0.05 * k
            yy = c.y + ry * puff + 0.012 + 0.004 * k
            verts += [(c.x + 0.02 - 0.035, yy, z), (c.x + 0.02 + 0.035 + 0.004 * k, yy, z)]
        for k in range(7):
            a = t0 + 2 * k
            faces.append((a, a + 1, a + 3, a + 2))
    ob = mesh_obj(bm.name + ".pagri", verts, faces)
    ob.data.materials.append(mat)
    add_weights(ob, rig, lambda p: {"head": 1.0})
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.004
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
    return ob


def _bvh_of(objs):
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs = [], []
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        off = len(vs)
        vs += [o.matrix_world @ v.co for v in me.vertices]
        fs += [tuple(i + off for i in p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs)


def odhni_shell(bm, rig, mat, gap=0.022, open_face=48, open_chest=118, z_end_frac=0.42, folds=11, extra=()):
    """Veil without a cloth sim: a shell found by casting rays inward at the posed head, hair, shoulders and back, hanging
    straight below the widest point like fabric, open over the face and chest, with soft vertical folds."""
    pool = list(bm.children) + list(bm.parent.children)
    body = [bm] + [o for o in pool if o.type == "MESH" and any(k in o.name.lower() for k in ("long", "braid", "ponytail", "bob", "suit", "hair", "ghagra", "swaddle"))]
    tree = _bvh_of(body + list(extra))
    head = rig.matrix_world @ rig.data.bones["head"].head_local
    mn, mx = head_frame(bm)
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2 + 0.01
    H = mx.z
    chin = mn.z + 0.01
    z_end = H * z_end_frac
    nu, nz = 120, 70
    top = mx.z - 0.04
    rings = []
    prev = None
    for k in range(nz + 1):
        t = k / nz
        z = top - (top - z_end) * (t ** 1.15)
        ring = []
        cut = []
        for i in range(nu + 1):
            u = i / nu
            # angle measured from the front (-Y); keep the face/chest opening out of the strip
            half = open_face if z > chin else open_chest
            a0 = math.radians(half)
            ang = a0 + (2 * math.pi - 2 * a0) * u
            th = -math.pi / 2 + ang
            d = Vector((math.cos(th), math.sin(th), 0))
            o = Vector((cx, cy, z)) + d * 1.2
            hit = tree.ray_cast(o, -d, 1.2)
            r = ((hit[0] - Vector((cx, cy, z))).length + gap) if hit[0] is not None else 0.0
            if prev is not None:
                r = max(r, prev[i] - 0.006)          # fabric hangs: never pulls back in under the widest point
            ring.append(r)
        # top rings: a minimum dome radius so the crown is covered
        if z > mx.z - 0.04:
            ring = [max(r, 0.045) for r in ring]
        prev = ring
        rings.append((z, ring))
    verts, faces = [], []
    for k, (z, ring) in enumerate(rings):
        t = k / nz
        for i, r in enumerate(ring):
            u = i / nu
            half = open_face if z > chin else open_chest
            a0 = math.radians(half)
            th = -math.pi / 2 + a0 + (2 * math.pi - 2 * a0) * u
            fold = 0.014 * t * math.sin(folds * th + 2.0 * t) + 0.006 * t * math.sin(23 * th)
            rr = max(0.0, r + fold)
            verts.append((cx + rr * math.cos(th), cy + rr * math.sin(th), z))
    W = nu + 1
    for k in range(nz):
        for i in range(nu):
            a = k * W + i
            faces.append((a, a + 1, a + 1 + W, a + W))
    # crown cap: a dome from ring 0 up over the hair (rays from above find the hair top)
    z0r, ring0 = rings[0]
    capn = 6
    base = len(verts)
    for c in range(1, capn + 1):
        f = c / (capn + 1)
        for i, r in enumerate(ring0):
            u = i / nu
            a0 = math.radians(open_face)
            th = -math.pi / 2 + a0 + (2 * math.pi - 2 * a0) * u
            rr = r * math.cos(f * math.pi / 2)
            hz = mx.z + gap
            verts.append((cx + rr * math.cos(th), cy + rr * math.sin(th), z0r + (hz - z0r) * math.sin(f * math.pi / 2)))
    for c in range(capn):
        ra = 0 if c == 0 else base + (c - 1) * W
        rb = base + c * W
        for i in range(nu):
            faces.append((ra + i + 1, ra + i, rb + i, rb + i + 1))
    ob = mesh_obj(bm.name + ".odhni", verts, faces)
    ob.data.materials.append(mat)
    neck = (rig.matrix_world @ rig.data.bones["neck01"].head_local).z
    def wf(p):
        if p.z > neck + 0.05:
            return {"head": 1.0}
        if p.z > neck - 0.12:
            s = (p.z - (neck - 0.12)) / 0.17
            return {"head": 0.5 * s, "spine01": 1.0 - 0.5 * s}
        return {"spine01": 0.6, "spine03": 0.4}
    add_weights(ob, rig, wf)
    # no solidify: on the converging crown rings it threw a needle up out of the head (2026-11-14)
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    hem_attr(ob, z_end, top, 0.05)
    return ob


def mustache(bm, rig, hexcol="#141010", curl=True, width=0.034, thick=0.0065):
    eL = rig.matrix_world @ rig.data.bones["eye.L"].head_local; eR = rig.matrix_world @ rig.data.bones["eye.R"].head_local
    cx = (eL.x + eR.x) / 2
    z0 = (eL.z + eR.z) / 2 - 0.062
    tree = _bvh_of([bm])
    hit = tree.ray_cast(Vector((cx, eL.y - 0.4, z0)), Vector((0, 1, 0)), 0.6)
    y0 = (hit[0].y - 0.004) if hit[0] is not None else eL.y - 0.05
    cu = bpy.data.curves.new(bm.name + ".mustache", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    pts = []
    for s in (-1, 1):
        pass
    xs = [-1.0, -0.75, -0.4, 0.0, 0.4, 0.75, 1.0]
    sp.bezier_points.add(len(xs) - 1)
    for bp, f in zip(sp.bezier_points, xs):
        x = cx + f * (width + (0.012 if abs(f) == 1.0 and curl else 0))
        z = z0 - 0.008 * abs(f) ** 1.5 + (0.016 if abs(f) == 1.0 and curl else 0)
        y = y0 + 0.018 * f * f          # wraps round the face
        bp.co = (x, y, z); bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = 1.0 - 0.75 * abs(f) ** 1.5
    cu.bevel_depth = thick; cu.bevel_resolution = 4; cu.resolution_u = 12
    ob = bpy.data.objects.new(bm.name + ".mustache", cu); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    with bpy.context.temp_override(active_object=ob, object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    m = bpy.data.materials.new(ob.name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = srgb(hexcol); b.inputs["Roughness"].default_value = 0.6
    nz = m.node_tree.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3000; nz.inputs["Detail"].default_value = 1
    bp_ = m.node_tree.nodes.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = 0.6
    m.node_tree.links.new(nz.outputs["Fac"], bp_.inputs["Height"]); m.node_tree.links.new(bp_.outputs["Normal"], b.inputs["Normal"])
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = True
    add_weights(ob, rig, lambda p: {"head": 1.0})
    return ob


def baby_bundle(loc, swaddle_mat, race, tint=(0.8, 0.6, 0.47), length=0.42):
    """Newborn: a swaddle with only the face showing (MPFB 1-year-old head, rest masked away)."""
    x, y, z = loc
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, location=(x - 0.03, y, z))
    sw = bpy.context.object; sw.name = "Baby.swaddle"; sw.scale = (length / 2, 0.085, 0.095)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # wrap folds
    for v in sw.data.vertices:
        p = v.co
        f = 1.0 + 0.05 * math.sin(14 * (p.x / length) + 3 * math.atan2(p.z, p.y))
        v.co = Vector((p.x, p.y * f, p.z * f))
    sw.data.materials.append(swaddle_mat)
    bpy.ops.object.shade_smooth()
    b, r = make_human({"name": "Baby", "sex": "female", "age": 0.0, "weight": 0.7, "skin": "young_asian_female", "tint": tint, "race": race,
                       "brows": "eyebrow010"})
    keep = b.vertex_groups.new(name="keep")
    idx = {b.vertex_groups[g].index for g in ("head", "jaw", "neck03", "eye.L", "eye.R") if g in b.vertex_groups}
    ids = [v.index for v in b.data.vertices if sum(g.weight for g in v.groups if g.group in idx) > 0.3]
    keep.add(ids, 1.0, "REPLACE")
    mk = b.modifiers.new("keep", "MASK"); mk.vertex_group = "keep"
    for c in list(b.children) + list(b.parent.children):
        if any(k in c.name for k in ("teeth", "tongue")):
            c.hide_render = True; c.hide_viewport = True
    set_expr(b, blink=1.0)          # a sleeping newborn reads as a baby, open eyes read as a doll
    S = 0.74
    r.scale = (S, S, S); r.rotation_euler = (0, math.radians(90), math.radians(-18))
    bpy.context.view_layer.update()
    hd = r.matrix_world @ r.data.bones["head"].head_local
    target = Vector((x + length / 2 - 0.07, y - 0.035, z + 0.01))
    r.location += target - hd
    bpy.context.view_layer.update()
    return sw, b, r


def avg_dye_value(obj, keep):
    """Mean brightness factor redye() gives a garment (so a plain extension piece can match it)."""
    import numpy as np
    for slot in obj.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and n.image.size[0] > 0:
                px = np.array(n.image.pixels[:]).reshape(-1, 4)
                lum = (0.2126 * px[:, 0] + 0.7152 * px[:, 1] + 0.0722 * px[:, 2])[px[:, 3] > 0.5].mean()
                return (1.0 - keep) + (1.05 - (1.0 - keep)) * min(1.0, lum / 0.55)
    return 1.0


def scale_hex(h, f):
    h = h.lstrip("#"); c = [min(255, int(int(h[i:i + 2], 16) * f)) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(c)


# ---------------------------------------------------------------- v3: realism (skin, faces, smiles)
import random as _random
TARGETS = None


def _tdir():
    from bl_ext.user_default.mpfb.services.locationservice import LocationService
    return os.path.join(LocationService.get_mpfb_data(), "targets")


FACE_TARGETS = [  # (category, name-decr/incr base, max weight)
    ("nose", "nose-scale-horiz", 0.6), ("nose", "nose-hump", 0.5), ("nose", "nose-point-width", 0.6), ("nose", "nose-volume", 0.5),
    ("mouth", "mouth-scale-horiz", 0.5), ("mouth", "mouth-lowerlip-volume", 0.6), ("mouth", "mouth-upperlip-volume", 0.5),
    ("chin", "chin-width", 0.6), ("chin", "chin-prominent", 0.5), ("chin", "chin-height", 0.4),
    ("head", "head-fat", 0.5), ("head", "head-scale-horiz", 0.4), ("forehead", "forehead-scale-vert", 0.4),
    ("eyebrows", "eyebrows-trans", 0.0),
]
HEAD_SHAPES = ["head-oval", "head-round", "head-square", "head-diamond", "head-rectangular", "head-invertedtriangular"]


def vary_face(bm, seed, amount=1.0):
    """Give each villager their own face with MakeHuman's face targets (nose, lips, chin, jaw, head shape, eyes)."""
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    rnd = _random.Random(seed)
    td = _tdir()
    def load(cat, name, w):
        p = os.path.join(td, cat, name + ".target.gz")
        if os.path.exists(p) and abs(w) > 0.02:
            TargetService.load_target(bm, p, weight=w)
    for cat, base, mx in FACE_TARGETS:
        if mx <= 0:
            continue
        w = rnd.uniform(-mx, mx) * amount
        load(cat, base + ("-incr" if w > 0 else "-decr"), abs(w))
    load("head", rnd.choice(HEAD_SHAPES), rnd.uniform(0.2, 0.6) * amount)
    for side in ("l", "r"):
        pass
    es = rnd.uniform(-0.4, 0.5) * amount
    for side in ("l", "r"):
        load("eyes", f"{side}-eye-scale-" + ("incr" if es > 0 else "decr"), abs(es))
    cb = rnd.uniform(0.0, 0.5) * amount
    for side in ("l", "r"):
        load("cheek", f"{side}-cheek-bones-incr", cb)


def add_expressions(bm, race="asian"):
    """Load the FACS-like expression units we animate (smile = corner puller + slit eyes) as zero-weight shape keys."""
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    d = os.path.join(_tdir(), "expression", "units", race)
    keys = {}
    for u in ("mouth-corner-puller", "mouth-elevation", "eye-left-slit", "eye-right-slit", "eyebrows-left-inner-up",
              "eyebrows-right-inner-up", "mouth-depression", "mouth-open", "eye-left-closure", "eye-right-closure"):
        p = os.path.join(d, u + ".target.gz")
        if os.path.exists(p):
            keys[u] = TargetService.load_target(bm, p, weight=0.0, name="x_" + u)
    return keys


def set_expr(bm, smile=0.0, sad=0.0, blink=0.0, frame=None):
    ks = bm.data.shape_keys.key_blocks if bm.data.shape_keys else {}
    vals = {"x_mouth-corner-puller": smile * 0.75, "x_eye-left-slit": smile * 0.35, "x_eye-right-slit": smile * 0.35,
            "x_eyebrows-left-inner-up": sad * 0.7, "x_eyebrows-right-inner-up": sad * 0.7, "x_mouth-depression": sad * 0.5,
            "x_eye-left-closure": blink, "x_eye-right-closure": blink}
    for k, v in vals.items():
        if k in ks:
            ks[k].value = v
            if frame is not None:
                ks[k].keyframe_insert("value", frame=frame)


def skin_fix(bm, pores=0.4, sss=0.4, rough=0.56, spec=0.32):
    """MakeHuman's enhanced skin ships with a clearcoat layer and 0.45 roughness: that gloss is the 'plastic' look.
    Matte it, deepen the pores and the subsurface so light goes into the skin."""
    for slot in bm.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == "GROUP":
                for k, v in (("Clearcoat", 0.0), ("Roughness", rough), ("Pore strength", pores), ("SSS strength", sss),
                             ("SSS radius scale", 0.18), ("colorMixInStrength", 0.08)):
                    if k in n.inputs:
                        n.inputs[k].default_value = v
                if n.node_tree:
                    for p in n.node_tree.nodes:
                        if p.type == "BSDF_PRINCIPLED":
                            p.inputs["Specular IOR Level"].default_value = spec


# ================================================================================================================
# v4 (Lingaraj short, 2026-11-14): per-island dyeing, body-surface sampling, bands / strips / wraps that follow the
# body and are weighted to the rig, hats, props, world-space posing. Everything is built in the REST pose.
# ================================================================================================================
import numpy as _np
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree as _BVH
from mathutils.kdtree import KDTree as _KD


def kids(rig):
    return [c for c in rig.children if c.type == "MESH"]


def part(rig, key):
    for c in rig.children:
        if key.lower() in c.name.lower():
            return c
    return None


def islands(obj):
    """Connected components of a mesh: list of dicts (idx=set of vertex indices, n, bbox mn/mx in world)."""
    b = bmesh.new(); b.from_mesh(obj.data); b.verts.ensure_lookup_table()
    seen = set(); out = []
    mw = obj.matrix_world
    for v in b.verts:
        if v.index in seen:
            continue
        st = [v]; seen.add(v.index); comp = []
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o.index not in seen:
                    seen.add(o.index); st.append(o)
        pts = [mw @ q.co for q in comp]
        mn, mx = bbox(pts)
        out.append({"idx": {q.index for q in comp}, "n": len(comp), "mn": mn, "mx": mx})
    b.free()
    out.sort(key=lambda d: -d["n"])
    return out


def _garment_images(obj):
    dif = nrm = None
    for slot in obj.material_slots:
        if slot.material and slot.material.use_nodes:
            for n in slot.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    nm = n.image.name.lower()
                    if "normal" in nm:
                        nrm = n.image
                    elif "_ao" not in nm:
                        dif = n.image
    return dif, nrm


def _img_lin(img):
    """RGBA pixels as scene-linear floats (Image.pixels hands back raw sRGB-encoded bytes for 8-bit images)."""
    w, h = img.size
    px = _np.empty(w * h * 4, dtype=_np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    if not img.is_float and img.colorspace_settings.name == "sRGB":
        c = px[..., :3]
        px[..., :3] = _np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    return px


def _loop_lum(me, img):
    """Luminance of the diffuse image at every mesh loop (numpy)."""
    w, h = img.size
    if w == 0 or not me.uv_layers:
        return None
    px = _img_lin(img)
    uv = _np.empty(len(me.loops) * 2, dtype=_np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    xi = _np.clip((uv[:, 0] % 1.0 * w).astype(int), 0, w - 1); yi = _np.clip((uv[:, 1] % 1.0 * h).astype(int), 0, h - 1)
    c = px[yi, xi]
    return 0.2126 * c[:, 0] + 0.7152 * c[:, 1] + 0.0722 * c[:, 2]


def dye_parts(obj, specs):
    """Re-dye a MakeHuman garment island by island. specs: list of (selector(island_dict) -> bool, spec) tried in order;
    spec keys: base, accent, pattern, scale, rough, keep (how much of the original fold shading stays), orig_above
    (keep the original texture where its luminance is above this, e.g. the white shirt inside a dark jacket),
    delete=True removes the island. The original normal map is kept, so folds still catch the light."""
    me = obj.data
    dif, nrm = _garment_images(obj)
    isl = islands(obj)
    lum = _loop_lum(me, dif) if dif else None
    lv = _np.empty(len(me.loops), dtype=_np.int32); me.loops.foreach_get("vertex_index", lv)
    me.materials.clear()
    kill = set()
    pol_first = _np.array([p.vertices[0] for p in me.polygons])
    isl_of = _np.full(len(me.vertices), -1, dtype=_np.int32)
    for k, d in enumerate(isl):
        isl_of[list(d["idx"])] = k
    slot_of = {}
    for k, d in enumerate(isl):
        spec = None
        for sel, sp in specs:
            if sel(d):
                spec = sp; break
        if spec is None or spec.get("delete"):
            kill |= d["idx"]; continue
        ref = 0.5
        if lum is not None:
            m_ = isl_of[lv] == k
            if m_.any():
                vals = lum[m_]
                if spec.get("orig_above") is not None:
                    vals = vals[vals < spec["orig_above"]] if (vals < spec["orig_above"]).any() else vals
                ref = max(0.02, float(_np.median(vals)))
        m = _part_mat(obj.name + ".dye%d" % k, spec, dif, nrm, ref)
        me.materials.append(m); slot_of[k] = len(me.materials) - 1
    for p in me.polygons:
        k = int(isl_of[p.vertices[0]])
        p.material_index = slot_of.get(k, 0)
    if kill:
        b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table()
        bmesh.ops.delete(b, geom=[b.verts[i] for i in kill], context="VERTS")
        b.to_mesh(me); b.free()
    return isl


def _part_mat(name, spec, dif, nrm, ref):
    m = cloth_mat(name, spec["base"], spec.get("accent"), spec.get("pattern", "plain"), spec.get("scale", 40.0), spec.get("rough", 0.85),
                  sheen=spec.get("sheen", 0.12))
    nt = m.node_tree; N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    keep = spec.get("keep", 0.8)
    if dif:
        tx = N.new("ShaderNodeTexImage"); tx.image = dif
        uv = N.new("ShaderNodeUVMap"); L.new(uv.outputs[0], tx.inputs[0])
        bw = N.new("ShaderNodeRGBToBW"); L.new(tx.outputs["Color"], bw.inputs[0])
        if keep > 0:
            dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = ref
            L.new(bw.outputs[0], dv.inputs[0])
            mr = N.new("ShaderNodeMapRange"); mr.clamp = True
            mr.inputs["From Min"].default_value = spec.get("lo", 0.35); mr.inputs["From Max"].default_value = spec.get("hi", 1.3)
            mr.inputs["To Min"].default_value = 1.0 - keep * (1.0 - spec.get("lo", 0.35)); mr.inputs["To Max"].default_value = 1.0 + keep * (spec.get("hi", 1.3) - 1.0)
            L.new(dv.outputs[0], mr.inputs["Value"])
            mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
            cm = N.new("ShaderNodeCombineColor")
            for i in range(3):
                L.new(mr.outputs[0], cm.inputs[i])
            L.new(src, mul.inputs[6]); L.new(cm.outputs[0], mul.inputs[7])
            src = mul.outputs[2]
        if spec.get("orig_above") is not None:
            t = spec["orig_above"]
            mk = N.new("ShaderNodeMapRange"); mk.clamp = True
            mk.inputs["From Min"].default_value = t; mk.inputs["From Max"].default_value = t + 0.1
            L.new(bw.outputs[0], mk.inputs["Value"])
            sel = N.new("ShaderNodeMix"); sel.data_type = "RGBA"
            L.new(mk.outputs[0], sel.inputs["Factor"]); L.new(src, sel.inputs[6])
            if spec.get("orig_color"):
                sel.inputs[7].default_value = srgb(spec["orig_color"])
            else:
                L.new(tx.outputs["Color"], sel.inputs[7])
            src = sel.outputs[2]
    L.new(src, bsdf.inputs["Base Color"])
    if nrm:
        tn = N.new("ShaderNodeTexImage"); tn.image = nrm
        try:
            tn.image.colorspace_settings.name = "Non-Color"
        except Exception:
            pass
        uv2 = N.new("ShaderNodeUVMap"); L.new(uv2.outputs[0], tn.inputs[0])
        nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = spec.get("nstrength", 1.0)
        L.new(tn.outputs["Color"], nm.inputs["Color"])
        for n in N:
            if n.type == "BUMP":
                L.new(nm.outputs["Normal"], n.inputs["Normal"])
    return m


# ---------------------------------------------------------------- body surface + weights
_BODYMASK = {}


def body_mask(bm):
    """Per-vertex True for real body vertices (not MakeHuman helper geometry)."""
    if bm.name not in _BODYMASK:
        bi = bm.vertex_groups["body"].index
        _BODYMASK[bm.name] = [any(g.group == bi and g.weight > 0.5 for g in v.groups) for v in bm.data.vertices]
    return _BODYMASK[bm.name]


def bone_weight(bm, names):
    """Per-vertex summed weight on the named bones (prefix match with '*')."""
    idx = set()
    for g in bm.vertex_groups:
        for n in names:
            if g.name == n or (n.endswith("*") and g.name.startswith(n[:-1])):
                idx.add(g.index)
    return [sum(g.weight for g in v.groups if g.group in idx) for v in bm.data.vertices]


ARM_BONES = ["shoulder01.*", "upperarm*", "lowerarm*", "wrist.*", "finger*", "metacarpal*"]


class Surf:
    """Ray queries against the shaped rest-pose body (helpers removed) and any garments already on it."""

    def __init__(self, bm, extra=(), no_arms=False):
        self.bm = bm
        co = body_co(bm); isb = body_mask(bm)
        aw = bone_weight(bm, ARM_BONES) if no_arms else None
        ok = [isb[i] and (aw is None or aw[i] < 0.5) for i in range(len(co))]
        faces = [tuple(p.vertices) for p in bm.data.polygons if all(ok[i] for i in p.vertices)]
        self.body = _BVH.FromPolygons(co, faces)
        self.extra = [_bvh_of([o]) for o in extra]

    def add(self, *objs):
        self.extra += [_bvh_of([o]) for o in objs]

    def exit(self, C, d, rmax=1.2, pad=0.07):
        """Distance from an inside point C along d to the outermost surface (body, or a garment within pad of it)."""
        h = self.body.ray_cast(C, d, rmax)
        if h[0] is None:
            return None
        r = h[3]
        for t in self.extra:
            hh = t.ray_cast(C + d * (r + pad), -d, pad + 0.03)
            if hh[0] is not None:
                r = max(r, r + pad - hh[3])
        return r

    def enter(self, o, d, dist=2.0):
        """First hit coming from outside: (location, distance) or None."""
        best = None
        for t in [self.body] + self.extra:
            hh = t.ray_cast(o, d, dist)
            if hh[0] is not None and (best is None or hh[3] < best[1]):
                best = (hh[0], hh[3])
        return best


_WCACHE = {}


def _wdata(bm, rig):
    if bm.name not in _WCACHE:
        co = body_co(bm); isb = body_mask(bm)
        bones = {g.index: g.name for g in bm.vertex_groups if g.name in rig.data.bones}
        ids = [i for i in range(len(co)) if isb[i]]
        kd = _KD(len(ids))
        for k, i in enumerate(ids):
            kd.insert(co[i], k)
        kd.balance()
        ws = [{bones[g.group]: g.weight for g in bm.data.vertices[i].groups if g.group in bones and g.weight > 0.001} for i in ids]
        _WCACHE[bm.name] = (kd, ws)
    return _WCACHE[bm.name]


def copy_weights(ob, bm, rig, k=4, rigid_at=None, drop=None, zfn=None):
    """Skin an accessory like the body under it: every vertex takes the blended weights of the k nearest body vertices
    (rigid_at: one point for the whole object, so a solid prop moves in one piece). drop: bone-name predicate to leave out.
    zfn(p) -> point used for the lookup instead of p (e.g. clamp a hanging cloth's lookup to the shoulder)."""
    kd, ws = _wdata(bm, rig)
    def lookup(p):
        acc = {}
        for (c, i, dist) in kd.find_n(p, k):
            f = 1.0 / (dist + 0.004)
            for b, w in ws[i].items():
                if drop and drop(b):
                    continue
                acc[b] = acc.get(b, 0.0) + w * f
        s = sum(acc.values()) or 1.0
        return {b: w / s for b, w in acc.items() if w / s > 0.01}
    fixed = lookup(Vector(rigid_at)) if rigid_at is not None else None
    for v in ob.data.vertices:
        p = ob.matrix_world @ v.co
        wd = fixed if fixed is not None else lookup(zfn(p) if zfn else p)
        for b, w in wd.items():
            vg = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
            vg.add([v.index], w, "REPLACE")
    mod = ob.modifiers.new("Armature", "ARMATURE"); mod.object = rig
    mw = ob.matrix_world.copy(); ob.parent = rig; ob.matrix_world = mw
    return ob


def hide_body(bm, pred, name="LK_hide"):
    """Mask body vertices that sit under one of our garments, so skin can never poke through it."""
    co = body_co(bm)
    vg = bm.vertex_groups.get(name) or bm.vertex_groups.new(name=name)
    ids = [v.index for v in bm.data.vertices if pred(co[v.index], v.index)]
    if ids:
        vg.add(ids, 1.0, "REPLACE")
    if not bm.modifiers.get(name):
        md = bm.modifiers.new(name, "MASK"); md.vertex_group = name; md.invert_vertex_group = True
    return len(ids)


# ---------------------------------------------------------------- mesh builders
def grid_mesh(name, rows, closed=False, outward=None):
    """rows[i][j] -> point. Quads between neighbours; closed joins the last row to the first. outward(i, j) -> a vector
    the face normals should agree with (flips the winding if they do not)."""
    ni, nj = len(rows), len(rows[0])
    verts = [tuple(p) for r in rows for p in r]
    faces = []
    for i in range(ni if closed else ni - 1):
        i2 = (i + 1) % ni
        for j in range(nj - 1):
            faces.append((i * nj + j, i * nj + j + 1, i2 * nj + j + 1, i2 * nj + j))
    if outward is not None:
        i, j = ni // 2, max(0, nj // 2 - 1)
        a, b, c = Vector(rows[i][j]), Vector(rows[i][j + 1]), Vector(rows[(i + 1) % ni][j + 1])
        if (b - a).cross(c - a).dot(outward(i, j)) < 0:
            faces = [f[::-1] for f in faces]
    return mesh_obj(name, verts, faces)


def tube_mesh(name, pts, nrm, radius, nseg=8, closed=True, rfn=None):
    """Round cord along pts (nrm: outward direction per point)."""
    n = len(pts)
    rows = []
    for i in range(n):
        a = Vector(pts[(i - 1) % n] if closed or i > 0 else pts[i]); b = Vector(pts[(i + 1) % n] if closed or i < n - 1 else pts[i])
        t = (b - a).normalized() if (b - a).length > 1e-9 else Vector((1, 0, 0))
        nn = Vector(nrm[i]); nn = (nn - t * nn.dot(t)).normalized()
        s = t.cross(nn)
        r = rfn(i / n) if rfn else radius
        rows.append([Vector(pts[i]) + (nn * math.cos(2 * math.pi * k / nseg) + s * math.sin(2 * math.pi * k / nseg)) * r for k in range(nseg + 1)])
    return grid_mesh(name, rows, closed=closed)


def _relax(vals, passes, closed=True, mode=max):
    """Smooth a list but never let it go inside the surface (mode=max keeps the larger radius)."""
    n = len(vals)
    for _ in range(passes):
        out = []
        for i in range(n):
            a = vals[(i - 1) % n] if closed or i > 0 else vals[i]; b = vals[(i + 1) % n] if closed or i < n - 1 else vals[i]
            out.append(mode(vals[i], (a + b + vals[i]) / 3.0))
        vals = out
    return vals


def band_loop(surf, C, n, start, width=(-0.02, 0.02), nu=96, nw=5, offset=0.004, arc=(0.0, 360.0), relax=3, wfn=None, pad=0.07):
    """Band lying on the body where a (tilted) plane cuts it. C: point inside the body, n: plane normal, start: the
    direction of angle 0 (projected into the plane). width: (lo, hi) offsets of the band's edges along n, or wfn(u) -> (lo, hi).
    Returns rows[i][j] of points, and dirs[i] (outward). Rays go from inside outward, so arms never get in the way."""
    C = Vector(C); n = Vector(n).normalized()
    u = Vector(start); u = (u - n * u.dot(n)).normalized(); v = n.cross(u)
    closed = abs(arc[1] - arc[0]) >= 359.9
    cnt = nu if closed else nu + 1
    R = [[0.0] * cnt for _ in range(nw)]; dirs = []; ws = []
    for i in range(cnt):
        th = math.radians(arc[0] + (arc[1] - arc[0]) * i / nu)
        d = u * math.cos(th) + v * math.sin(th); dirs.append(d)
        lo, hi = wfn(i / nu) if wfn else width
        ws.append((lo, hi))
        for j in range(nw):
            t = lo + (hi - lo) * j / (nw - 1)
            r = surf.exit(C + n * t, d, pad=pad)
            R[j][i] = r if r is not None else -1.0
    for j in range(nw):
        # fill misses from neighbours
        for i in range(cnt):
            if R[j][i] < 0:
                k = 1
                while k < cnt and R[j][(i + k) % cnt] < 0 and R[j][(i - k) % cnt] < 0:
                    k += 1
                R[j][i] = max(R[j][(i + k) % cnt], R[j][(i - k) % cnt], 0.05)
        R[j] = _relax(R[j], relax, closed)
    rows = []
    for i in range(cnt):
        lo, hi = ws[i]
        rows.append([C + n * (lo + (hi - lo) * j / (nw - 1)) + dirs[i] * (R[j][i] + offset) for j in range(nw)])
    return rows, dirs, closed


def band(bm, rig, surf, name, C, n, start, mat, thick=0.003, subdiv=1, crown=0.0, **kw):
    rows, dirs, closed = band_loop(surf, C, n, start, **kw)
    if crown:
        nw = len(rows[0])
        for i, r in enumerate(rows):
            for j in range(nw):
                f = 1.0 - (2.0 * j / (nw - 1) - 1.0) ** 2
                r[j] = r[j] + dirs[i] * crown * f
    ob = grid_mesh(name, rows, closed=closed, outward=lambda i, j: dirs[i])
    ob.data.materials.append(mat)
    copy_weights(ob, bm, rig)
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0
    if subdiv:
        sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = subdiv; sd.render_levels = subdiv
    return ob


def front_panel(surf, name, xfn, z0, z1, nz=40, nx=7, offset=0.004, relax=3, side=-1.0):
    """Panel lying on the outermost surface seen from the front (side=-1, rays along +Y) or the back (side=+1).
    xfn(z) -> (x_left, x_right)."""
    rows = []
    for k in range(nz + 1):
        z = z0 + (z1 - z0) * k / nz
        xa, xb = xfn(z)
        row = []
        for j in range(nx):
            x = xa + (xb - xa) * j / (nx - 1)
            h = surf.enter(Vector((x, side * 1.0, z)), Vector((0, -side, 0)), 2.0)
            row.append((x, h[0].y if h else None, z))
        rows.append(row)
    for j in range(nx):
        ys = [rows[k][j][1] for k in range(nz + 1)]
        last = next((y for y in ys if y is not None), 0.0)
        for k in range(nz + 1):
            if ys[k] is None:
                ys[k] = last
            last = ys[k]
        ys = _relax(ys, relax, closed=False, mode=(min if side < 0 else max))
        for k in range(nz + 1):
            rows[k][j] = Vector((rows[k][j][0], ys[k] + side * offset, rows[k][j][2]))
    return grid_mesh(name, rows, outward=lambda i, j: Vector((0, side, 0)))


def add_attr(ob, name, fn):
    at = ob.data.attributes.get(name) or ob.data.attributes.new(name, "FLOAT", "POINT")
    for i, v in enumerate(ob.data.vertices):
        at.data[i].value = fn(ob.matrix_world @ v.co, i)


def plain_mat(name, hexcol, rough=0.6, metallic=0.0, bump=0.0, bump_scale=300.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(hexcol); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metallic
    b.inputs["Specular IOR Level"].default_value = spec
    if bump:
        nz = m.node_tree.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = bump_scale
        tc = m.node_tree.nodes.new("ShaderNodeTexCoord"); m.node_tree.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        bp = m.node_tree.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        m.node_tree.links.new(nz.outputs["Fac"], bp.inputs["Height"]); m.node_tree.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def prim(kind, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), mat=None, smooth=True, **kw):
    """Small primitive without bpy.ops (bmesh), transform applied into the mesh, object left at the origin."""
    b = bmesh.new()
    if kind == "cube":
        bmesh.ops.create_cube(b, size=2.0)
    elif kind == "sphere":
        bmesh.ops.create_uvsphere(b, u_segments=kw.get("seg", 16), v_segments=kw.get("rings", 10), radius=1.0)
    elif kind == "cyl":
        bmesh.ops.create_cone(b, cap_ends=True, segments=kw.get("seg", 24), radius1=1.0, radius2=kw.get("r2", 1.0), depth=2.0)
    elif kind == "torus":
        R, r, nu, nv = kw.get("R", 1.0), kw.get("r", 0.25), kw.get("seg", 24), kw.get("rseg", 8)
        vs = []
        for i in range(nu):
            a = 2 * math.pi * i / nu
            for j in range(nv):
                c = 2 * math.pi * j / nv
                vs.append(b.verts.new(((R + r * math.cos(c)) * math.cos(a), (R + r * math.cos(c)) * math.sin(a), r * math.sin(c))))
        for i in range(nu):
            for j in range(nv):
                b.faces.new((vs[i * nv + j], vs[((i + 1) % nu) * nv + j], vs[((i + 1) % nu) * nv + (j + 1) % nv], vs[i * nv + (j + 1) % nv]))
    if kw.get("bevel"):
        bmesh.ops.bevel(b, geom=list(b.edges), offset=kw["bevel"], segments=2, affect="EDGES")
    from mathutils import Euler as _Euler
    M = Matrix.Translation(Vector(loc)) @ _Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal(Vector((scale[0], scale[1], scale[2], 1.0)))
    bmesh.ops.transform(b, matrix=M, verts=b.verts)
    b.normal_update()
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = smooth
    if mat:
        me.materials.append(mat)
    return ob


def join(objs, name):
    """Join meshes (materials kept per object) without bpy.ops."""
    b = bmesh.new(); mats = []; me_out = bpy.data.meshes.new(name)
    for o in objs:
        tmp = bmesh.new(); tmp.from_mesh(o.data)
        bmesh.ops.transform(tmp, matrix=o.matrix_world, verts=tmp.verts)
        remap = {}
        for i, s in enumerate(o.material_slots):
            if s.material not in mats:
                mats.append(s.material)
            remap[i] = mats.index(s.material)
        for f in tmp.faces:
            f.material_index = remap.get(f.material_index, 0)
        t2 = bpy.data.meshes.new("tmpjoin"); tmp.to_mesh(t2); tmp.free()
        b.from_mesh(t2); bpy.data.meshes.remove(t2)
    b.to_mesh(me_out); b.free()
    for m in mats:
        me_out.materials.append(m)
    ob = bpy.data.objects.new(name, me_out); bpy.context.scene.collection.objects.link(ob)
    sm = [p.use_smooth for o in objs for p in o.data.polygons]
    for p, s in zip(me_out.polygons, sm):
        p.use_smooth = s
    for o in objs:
        me = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)
    return ob


def lathe(name, profile, nseg=64, cx=0.0, cy=0.0, sx=1.0, sy=1.0, zfn=None, rfn=None):
    """Surface of revolution about the vertical axis through (cx, cy). profile: [(r, z)]. sx/sy squash it into an oval;
    rfn(theta, k) scales the radius, zfn(theta, r, z) -> z lets a brim tilt or droop."""
    rows = []
    for k, (r, z) in enumerate(profile):
        row = []
        for i in range(nseg):
            th = 2 * math.pi * i / nseg
            rr = r * (rfn(th, k) if rfn else 1.0)
            zz = zfn(th, rr, z) if zfn else z
            row.append(Vector((cx + sx * rr * math.cos(th), cy + sy * rr * math.sin(th), zz)))
        rows.append(row)
    rows2 = [[rows[k][i] for k in range(len(profile))] for i in range(nseg)]
    return grid_mesh(name, rows2, closed=True, outward=lambda i, j: Vector((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0.3)))


def close_front(obj, idx, overlap=0.012, reach=0.21, ymax=-0.02, lift=0.004):
    """Pull the two front edges of an open MakeHuman jacket together so it reads as a buttoned tunic.
    idx: vertex indices of the jacket island. The opening half-width is measured per height from the island's own
    front-most inner edge; vertices are slid toward the centre line with a falloff that dies out at |x| = reach."""
    me = obj.data
    co = [obj.matrix_world @ me.vertices[i].co for i in idx]
    zs = sorted(p.z for p in co); z0, z1 = zs[0], zs[-1]
    nb = 40
    edge = {+1: [None] * nb, -1: [None] * nb}
    for p in co:
        if p.y > ymax or abs(p.x) > reach * 0.8:
            continue
        k = min(nb - 1, int((p.z - z0) / (z1 - z0) * nb)); s = 1 if p.x > 0 else -1
        if edge[s][k] is None or abs(p.x) < edge[s][k]:
            edge[s][k] = abs(p.x)
    for s in (1, -1):
        last = next((e for e in edge[s] if e is not None), 0.05)
        for k in range(nb):
            if edge[s][k] is None:
                edge[s][k] = last
            last = edge[s][k]
        edge[s] = _relax(edge[s], 3, closed=False, mode=lambda a, b: b)
    inv = obj.matrix_world.inverted()
    for i in idx:
        v = me.vertices[i]; p = obj.matrix_world @ v.co
        if p.y > 0.03:
            continue
        s = 1 if p.x > 0 else -1
        f = (p.z - z0) / (z1 - z0) * nb - 0.5; k = max(0, min(nb - 2, int(f))); t = max(0.0, min(1.0, f - k))
        e = edge[s][k] * (1 - t) + edge[s][k + 1] * t
        shift = e + (overlap if s > 0 else -overlap * 0.2)
        ax = abs(p.x)
        w = 1.0 if ax <= e else max(0.0, 1.0 - (ax - e) / max(1e-4, reach - e)) ** 1.5
        w *= max(0.0, min(1.0, (0.03 - p.y) / 0.06))
        q = Vector((p.x - s * shift * w, p.y - (lift * w if s > 0 else 0.0), p.z))
        v.co = inv @ q
    me.update()
    return edge


# ---------------------------------------------------------------- materials with woven borders / checks / straw
def _math(N, L, op, a, b=None):
    n = N.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L.new(v, n.inputs[i])
    return n.outputs[0]


def _between(N, L, x, lo, hi):
    return _math(N, L, "MULTIPLY", _math(N, L, "GREATER_THAN", x, lo), _math(N, L, "LESS_THAN", x, hi))


def border_mat(name, base, accent=None, pattern="plain", scale=40.0, rough=0.85, band="#b3122e", line="#e2b23a", motif="#e2b23a",
               pitch=0.03, lines=((0.06, 0.2), (0.8, 0.94)), motif_band=(0.36, 0.64)):
    """Fabric with a woven border. The mesh carries three point attributes: hem (1 inside the border), hemv (0..1 across
    the border) and hemu (metres along it). The border is `band` coloured with `line` stripes along its edges and a row of
    `motif` diamonds down its middle."""
    m = cloth_mat(name, base, accent, pattern, scale, rough)
    nt = m.node_tree; N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    def attr(nm):
        a = N.new("ShaderNodeAttribute"); a.attribute_name = nm; return a.outputs["Fac"]
    hem, hv, hu = attr("hem"), attr("hemv"), attr("hemu")
    lm = None
    for lo, hi in lines:
        b = _between(N, L, hv, lo, hi)
        lm = b if lm is None else _math(N, L, "MAXIMUM", lm, b)
    # diamonds: |frac(u/pitch) - 0.5| + |v - 0.5| * k < 0.3
    fu = _math(N, L, "ABSOLUTE", _math(N, L, "SUBTRACT", _math(N, L, "FRACT", _math(N, L, "DIVIDE", hu, pitch)), 0.5))
    vc = (motif_band[0] + motif_band[1]) / 2; vh = (motif_band[1] - motif_band[0]) / 2
    fv = _math(N, L, "DIVIDE", _math(N, L, "ABSOLUTE", _math(N, L, "SUBTRACT", hv, vc)), vh * 2.0)
    dm = _math(N, L, "LESS_THAN", _math(N, L, "ADD", fu, fv), 0.42)
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs[6].default_value = srgb(band); c1.inputs[7].default_value = srgb(motif)
    L.new(dm, c1.inputs["Factor"])
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs[7].default_value = srgb(line)
    L.new(c1.outputs[2], c2.inputs[6])
    if lm is not None:
        L.new(lm, c2.inputs["Factor"])
    else:
        c2.inputs["Factor"].default_value = 0.0
    c3 = N.new("ShaderNodeMix"); c3.data_type = "RGBA"
    L.new(hem, c3.inputs["Factor"]); L.new(src, c3.inputs[6]); L.new(c2.outputs[2], c3.inputs[7])
    L.new(c3.outputs[2], bsdf.inputs["Base Color"])
    return m


def check_mat(name, base, line, line2=None, pitch=0.022, lw=0.16, rough=0.9):
    """Checked cotton (gamchha): thin lines along and across the strip, from the point attributes su / sv (metres)."""
    m = cloth_mat(name, base, base, "plain", 40.0, rough)
    nt = m.node_tree; N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    def attr(nm):
        a = N.new("ShaderNodeAttribute"); a.attribute_name = nm; return a.outputs["Fac"]
    def ln(x, off=0.0):
        return _math(N, L, "LESS_THAN", _math(N, L, "FRACT", _math(N, L, "ADD", _math(N, L, "DIVIDE", x, pitch), off)), lw)
    a = ln(attr("su")); b = ln(attr("sv"))
    both = _math(N, L, "MULTIPLY", a, b)
    anyl = _math(N, L, "MAXIMUM", a, b)
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs[7].default_value = srgb(line)
    L.new(src, c1.inputs[6]); L.new(_math(N, L, "MULTIPLY", anyl, 0.75), c1.inputs["Factor"])
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs[7].default_value = srgb(line2 or line)
    L.new(c1.outputs[2], c2.inputs[6]); L.new(both, c2.inputs["Factor"])
    L.new(c2.outputs[2], bsdf.inputs["Base Color"])
    return m


def straw_mat(name, base="#e4cc8a", dark="#b99a55", cx=0.0, cy=0.0, pitch=0.006):
    """Plaited straw: fine rings round the hat axis (on the brim) and round the crown wall."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.75
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    dx = _math(N, L, "SUBTRACT", sp.outputs["X"], cx); dy = _math(N, L, "SUBTRACT", sp.outputs["Y"], cy)
    rad = _math(N, L, "SQRT", _math(N, L, "ADD", _math(N, L, "MULTIPLY", dx, dx), _math(N, L, "MULTIPLY", dy, dy)))
    s = _math(N, L, "ADD", rad, sp.outputs["Z"])
    w = _math(N, L, "SINE", _math(N, L, "MULTIPLY", s, 2 * math.pi / pitch))
    ang = _math(N, L, "ARCTAN2", dy, dx)
    w2 = _math(N, L, "SINE", _math(N, L, "MULTIPLY", ang, 90.0))
    f = _math(N, L, "ADD", _math(N, L, "MULTIPLY", w, 0.5), 0.5)
    f2 = _math(N, L, "MULTIPLY", f, _math(N, L, "ADD", _math(N, L, "MULTIPLY", w2, 0.15), 0.85))
    c = N.new("ShaderNodeMix"); c.data_type = "RGBA"; c.inputs[6].default_value = srgb(dark); c.inputs[7].default_value = srgb(base)
    L.new(f2, c.inputs["Factor"]); L.new(c.outputs[2], bsdf.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; L.new(f2, bp.inputs["Height"]); L.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def wood_mat(name, base="#7a4a26", dark="#4d2b14"):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.5
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 30.0, 30.0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 6.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    c = N.new("ShaderNodeMix"); c.data_type = "RGBA"; c.inputs[6].default_value = srgb(dark); c.inputs[7].default_value = srgb(base)
    L.new(nz.outputs["Fac"], c.inputs["Factor"]); L.new(c.outputs[2], bsdf.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- wraps (dhoti, sari lower, short dhoti)
def _hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _hull_r(hull, cx, cy, th):
    dx, dy = math.cos(th), math.sin(th); best = 0.0
    n = len(hull)
    for i in range(n):
        ax, ay = hull[i][0] - cx, hull[i][1] - cy; bx, by = hull[(i + 1) % n][0] - cx, hull[(i + 1) % n][1] - cy
        ex, ey = bx - ax, by - ay
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = (ax * ey - ay * ex) / den
        s = (ax * dy - ay * dx) / den
        if t > 0 and -1e-6 <= s <= 1 + 1e-6:
            best = max(best, t)
    return best


def wrap(bm, rig, name, z_top, z_hem, mat, gap=0.014, top_gap=0.004, nseg=288, nrings=38, taper=0.10, pleat=(-90.0, 24.0, 6, 0.022),
         folds=(11, 0.011), edge=None, border=0.05, edge_border=0.03, thick=0.003, hide=True, tuck=0.0, valley=(0.0, 30.0)):
    """Wrapped lower garment (dhoti / sari skirt): a tube that hugs the waist, hangs from the widest point of the hips with
    only a gentle taper, a fan of pleats at `pleat` (centre angle deg, half width deg, count, depth; front is -90), an
    overlapped edge at `edge` (deg), border attributes at the hem and along that edge. Weighted to pelvis and legs.
    tuck: lifts the hem at the back-centre (a dhoti pulled between the legs) - 0 for a plain wrap."""
    co = body_co(bm); isb = body_mask(bm); aw = bone_weight(bm, ARM_BONES)
    pts = [p for i, p in enumerate(co) if isb[i] and aw[i] < 0.3 and z_hem - 0.05 < p.z < z_top + 0.05]
    top = [p for p in pts if abs(p.z - z_top) < 0.02]
    mn, mx = bbox(top); cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    zs = [z_top + (z_hem - z_top) * k / (nrings - 1) for k in range(nrings)]
    step = abs(zs[1] - zs[0]); dz = max(0.012, step * 0.8)
    ths = [2 * math.pi * i / nseg for i in range(nseg)]
    R = []
    for k, z in enumerate(zs):
        sl = [(p.x, p.y) for p in pts if abs(p.z - z) < dz]
        g = top_gap + (gap - top_gap) * min(1.0, k / 4.0)
        if len(sl) >= 3:
            h = _hull(sl)
            rr = [_hull_r(h, cx, cy, th) + g for th in ths]
        else:
            rr = list(R[-1])
        if k > 0:
            rr = [max(rr[i], R[-1][i] - taper * step) for i in range(nseg)]
        R.append(_relax(rr, 2, True))
    pc, ph, pn, pd = pleat
    fn, fd = folds
    rows = []; hemA = []; hemV = []; hemU = []; creA = []
    def angd(a, b):
        return (a - b + 180.0) % 360.0 - 180.0
    for k, z in enumerate(zs):
        t = k / (nrings - 1)
        row = []
        for i, th in enumerate(ths):
            deg = math.degrees(th)
            r = R[k][i]
            # soft vertical folds: irregular, deeper toward the hem, narrow valleys and round ridges
            w = 0.55 * math.sin(fn * th + 1.7 + 0.9 * t) + 0.30 * math.sin(1.73 * fn * th + 0.4 - 0.6 * t) + 0.15 * math.sin(3.1 * fn * th + 2.2)
            w = w if w > 0 else -((-w) ** 0.7)
            tf = 0.25 + 0.75 * t ** 0.8
            cre = max(0.0, -w) * tf
            a = angd(deg, pc)
            fan = 0.0
            if abs(a) < ph and pd > 0:
                # knife pleats: each one ramps out and drops back sharply under the next
                env = (0.4 + 0.6 * t) * (1.0 - (abs(a) / ph) ** 6)
                saw = ((a + ph) / (2.0 * ph) * pn) % 1.0
                fan = pd * env * (0.25 + 0.75 * saw)
                cre = max(cre * (1.0 - env), env * max(0.0, 1.0 - saw / 0.22))
                r += fan
                w *= 1.0 - env
            r += fd * tf * w
            if valley[0]:        # Dharmapada 2026-11-15: cloth falling in between the legs at the back, so the side view is no tube
                bk = math.exp(-(angd(deg, 90.0) / valley[1]) ** 2) * t ** 1.2
                r -= valley[0] * bk
                cre = max(cre, 0.8 * bk)
            hv = 0.0; hm = 0.0; hu = th * r
            if edge is not None:
                e = angd(deg, edge)
                if 0.0 <= e < 120.0:
                    r += 0.006 * (1.0 - e / 120.0)              # the outer layer of the overlap
                ew = math.degrees(edge_border / max(0.05, r))
                if edge_border and 0.0 <= e < ew:
                    hm = 1.0; hv = e / ew; hu = z
            zz = z + (0.006 * w * t ** 3 if k > 2 else 0.0)        # the hem waves a little with the folds
            if tuck and k > nrings * 0.5:
                b = angd(deg, 90.0)
                zz = z + tuck * ((k - nrings * 0.5) / (nrings * 0.5)) ** 2 * max(0.0, 1.0 - (abs(b) / 70.0) ** 2)
            if border and z < z_hem + border and not hm:
                hm = 1.0; hv = (z - z_hem) / border
            row.append(Vector((cx + r * math.cos(th), cy + r * math.sin(th), zz)))
            hemA.append(hm); hemV.append(hv); hemU.append(hu); creA.append(cre)
        rows.append(row)
    # inner lip so there is never a gap between the waist edge and the skin
    lip = [Vector((cx + (R[0][i] - 0.02) * math.cos(th), cy + (R[0][i] - 0.02) * math.sin(th), z_top - 0.012)) for i, th in enumerate(ths)]
    roll = [Vector((cx + (R[0][i] + 0.004) * math.cos(th), cy + (R[0][i] + 0.004) * math.sin(th), z_top + 0.008)) for i, th in enumerate(ths)]
    rows = [lip, roll] + rows
    hemA = [0.0] * (2 * nseg) + hemA; hemV = [0.0] * (2 * nseg) + hemV; hemU = [0.0] * (2 * nseg) + hemU; creA = [0.0] * (2 * nseg) + creA
    cols = [[rows[k][i] for k in range(len(rows))] for i in range(nseg)]
    # grid_mesh stores vertex (i, k) at index i * nk + k
    nk = len(rows)
    ob = grid_mesh(name, cols, closed=True, outward=lambda i, j: Vector((math.cos(ths[i]), math.sin(ths[i]), 0)))
    for nm, arr in (("hem", hemA), ("hemv", hemV), ("hemu", hemU), ("crease", creA)):
        at = ob.data.attributes.new(nm, "FLOAT", "POINT")
        for i in range(nseg):
            for k in range(nk):
                at.data[i * nk + k].value = arr[k * nseg + i]
    ob.data.materials.append(mat)
    zc = rig.data.bones["upperleg01.L"].head_local.z; zk = rig.data.bones["lowerleg01.L"].head_local.z
    kd, ws = _wdata(bm, rig)
    def sm(x):
        x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
    for v in ob.data.vertices:
        p = v.co
        side = sm(0.5 + 0.5 * (p.x - cx) / 0.07)
        leg = sm((zc + 0.02 - p.z) / 0.16)
        low = sm((zk + 0.04 - p.z) / 0.12)
        acc = {}
        if leg < 1.0:
            for (c, i, dist) in kd.find_n(Vector((p.x, p.y, max(p.z, zc))), 4):
                for b, w in ws[i].items():
                    if b.startswith(("upperarm", "lowerarm", "wrist", "finger", "shoulder", "metacarpal")):
                        continue
                    acc[b] = acc.get(b, 0.0) + w / (dist + 0.004)
            s = sum(acc.values()) or 1.0
            acc = {b: w / s * (1.0 - leg * 0.85) for b, w in acc.items()}
        for sfx, share in ((".L", side), (".R", 1.0 - side)):
            acc["upperleg01" + sfx] = acc.get("upperleg01" + sfx, 0.0) + leg * 0.85 * share * (1.0 - low)
            acc["lowerleg01" + sfx] = acc.get("lowerleg01" + sfx, 0.0) + leg * 0.85 * share * low
        s = sum(acc.values()) or 1.0
        for b, w in acc.items():
            if w / s > 0.005:
                vg = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                vg.add([v.index], w / s, "REPLACE")
    ob.modifiers.new("Armature", "ARMATURE").object = rig
    ob.parent = rig
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    if hide:
        hide_body(bm, lambda p, i: isb[i] and aw[i] < 0.3 and z_hem + 0.04 < p.z < z_top - 0.03)
    return ob


# ---------------------------------------------------------------- strips over a shoulder (folded cloth, straps, sari fall)
def shoulder_strip(bm, rig, surf, name, side, x_in, x_out, z_front, z_back, mat, ncol=7, step=0.014, offset=0.006, thick=0.005,
                   hang=True, xfn=None, subdiv=1, narc=14, wlookup=None, arc_from=0.0, folds=0, fold_h=0.005, ripple=0.0):
    """A strip that comes up the chest, goes over the shoulder and down the back. side: +1 the character's left, -1 right.
    x_in / x_out: distance of the inner / outer edge from the centre line. Front and back hang straight below the fullest
    point (cloth does not cling). xfn(j_frac, part, z) -> extra x shift, part in 'front' / 'top' / 'back'.
    Writes point attributes su (metres along) and sv (metres across) for checked materials."""
    sfx = ".L" if side > 0 else ".R"
    ztop = max(rig.data.bones["shoulder01" + sfx].head_local.z, rig.data.bones["clavicle" + sfx].tail_local.z)
    zp = ztop - 0.11
    xm = side * (x_in + x_out) / 2
    hf = surf.enter(Vector((xm, -1.0, zp)), Vector((0, 1, 0))); hb = surf.enter(Vector((xm, 1.0, zp)), Vector((0, -1, 0)))
    yp = (hf[0].y + hb[0].y) / 2 if hf and hb else 0.0
    if z_front is None:          # no front part: the strip starts on the shoulder, arc_from degrees round from the front
        z_front = zp
    nf = max(2, int(round((zp - z_front) / step))); nb = max(2, int(round((zp - z_back) / step)))
    nofront = abs(zp - z_front) < 1e-6
    cols = []
    for j in range(ncol):
        jf = j / (ncol - 1)
        x0 = side * (x_in + (x_out - x_in) * jf)
        def X(part_, z):
            return x0 + (side * xfn(jf, part_, z) if xfn else 0.0)
        front = []
        prev = None
        for k in range(nf + 1):                      # from zp downward
            z = zp - (zp - z_front) * k / nf
            x = X("front", z)
            h = surf.enter(Vector((x, yp - 0.7, z)), Vector((0, 1, 0)), 0.7)
            y = h[0].y if h else (prev if prev is not None else yp - 0.1)
            if hang and prev is not None:
                y = min(y, prev + 0.0015)
            prev = y
            front.append(Vector((x, y - offset, z)))
        back = []
        prev = None
        for k in range(nb + 1):
            z = zp - (zp - z_back) * k / nb
            x = X("back", z)
            h = surf.enter(Vector((x, yp + 0.7, z)), Vector((0, -1, 0)), 0.7)
            y = h[0].y if h else (prev if prev is not None else yp + 0.1)
            if hang and prev is not None:
                y = max(y, prev - 0.0015)
            prev = y
            back.append(Vector((x, y + offset, z)))
        arc = []
        for k in range(1, narc):
            a = math.radians(arc_from) + (math.pi - math.radians(arc_from)) * k / narc
            d = Vector((0, -math.cos(a), math.sin(a)))
            x = X("top", zp)
            t0 = min(0.3, (ztop + 0.045 - zp) / max(d.z, 1e-3))      # never start above the jaw: the ray would land on the face
            h = surf.enter(Vector((x, yp, zp)) + d * t0, -d, t0)
            arc.append((h[0] + d * offset) if h else None)
        for k in range(len(arc)):
            if arc[k] is None:
                arc[k] = next((q for q in arc[k:] if q is not None), front[0])
        cols.append((arc if nofront else front[::-1] + arc) + back)
    nrow = len(cols[0])
    rows = [[cols[j][i] for j in range(ncol)] for i in range(nrow)]
    crs = [[0.0] * ncol for _ in range(nrow)]
    if folds or ripple:
        # folded cotton: lengthwise layers that each rise and then step down under the next, plus a soft ripple along the cloth
        for i in range(nrow):
            a = Vector(rows[max(0, i - 1)][ncol // 2]); b = Vector(rows[min(nrow - 1, i + 1)][ncol // 2])
            tg = (b - a).normalized() if (b - a).length > 1e-9 else Vector((0, 0, 1))
            ax = Vector((1, 0, 0))
            out = tg.cross(ax) if side > 0 else ax.cross(tg)
            if out.length < 1e-6:
                out = Vector((0, 0, 1))
            out.normalize()
            ref = Vector((0, -1, 0)) if (i < nf and not nofront) else (Vector((0, 0.3, 1)) if i < nrow - nb else Vector((0, 1, 0)))
            if out.dot(ref) < 0:
                out = -out
            for j in range(ncol):
                jf = j / (ncol - 1)
                saw = (jf * folds) % 1.0 if folds else 0.0
                h = fold_h * (0.15 + 0.85 * saw) if folds else 0.0
                h += ripple * math.sin(i * 0.55 + j * 0.9) * (0.4 + 0.6 * i / nrow)
                rows[i][j] = Vector(rows[i][j]) + out * h
                crs[i][j] = max(0.0, 1.0 - saw / 0.2) if folds and jf > 0.02 else 0.0
    ob = grid_mesh(name, rows, outward=lambda i, j: Vector((0, -1, 0)) if (i < nf and not nofront) else Vector((0, 0.7, 0.7)))
    su = [0.0] * nrow
    mid = ncol // 2
    for i in range(1, nrow):
        su[i] = su[i - 1] + (rows[i][mid] - rows[i - 1][mid]).length
    a1 = ob.data.attributes.new("su", "FLOAT", "POINT"); a2 = ob.data.attributes.new("sv", "FLOAT", "POINT")
    a3 = ob.data.attributes.new("crease", "FLOAT", "POINT")
    for i in range(nrow):
        for j in range(ncol):
            a3.data[i * ncol + j].value = crs[i][j]
            a1.data[i * ncol + j].value = su[i]
            a2.data[i * ncol + j].value = (rows[i][j] - rows[i][0]).length
    ob.data.materials.append(mat)
    copy_weights(ob, bm, rig, zfn=wlookup)
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0
    if subdiv:
        sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = subdiv; sd.render_levels = subdiv
    return ob


# ---------------------------------------------------------------- head: hats, hair, moustache
def head_info(bm, rig, rise=0.05, hair=None, band=0.012):
    """Where a hat sits: rim height `rise` above the eyes, and the oval of the head (plus hair) at that height."""
    eL = rig.data.bones["eye.L"].head_local; eR = rig.data.bones["eye.R"].head_local
    ez = (eL.z + eR.z) / 2
    zr = ez + rise
    pts = [p for p in world_verts(bm, ["head"], 0.5) if abs(p.z - zr) < band]
    hp = []
    if hair:
        hp = [hair.matrix_world @ v.co for v in hair.data.vertices]
        pts += [p for p in hp if abs(p.z - zr) < band]
    mn, mx = bbox(pts)
    hmn, hmx = head_frame(bm)
    top = max(hmx.z, max((p.z for p in hp), default=0.0))
    return {"eye_z": ez, "z": zr, "cx": (mn.x + mx.x) / 2, "cy": (mn.y + mx.y) / 2, "a": (mx.x - mn.x) / 2, "b": (mx.y - mn.y) / 2,
            "top": top, "skull_top": hmx.z, "front": mn.y, "back": mx.y}


def clip_hair(hair, pred, name="LK_clip"):
    """Hide the hair vertices a hat covers (pred(world_pos) -> True hides)."""
    vg = hair.vertex_groups.get(name) or hair.vertex_groups.new(name=name)
    ids = [v.index for v in hair.data.vertices if pred(hair.matrix_world @ v.co)]
    if ids:
        vg.add(ids, 1.0, "REPLACE")
    if not hair.modifiers.get(name):
        md = hair.modifiers.new(name, "MASK"); md.vertex_group = name; md.invert_vertex_group = True
        with bpy.context.temp_override(object=hair):
            bpy.ops.object.modifier_move_to_index(modifier=name, index=0)
    return len(ids)


def _hat_finish(ob, rig, mats, face_mat=None, thick=0.0, subdiv=1):
    for m in mats:
        ob.data.materials.append(m)
    if face_mat:
        for p in ob.data.polygons:
            p.material_index = face_mat(p)
    add_weights(ob, rig, lambda p: {"head": 1.0})
    if thick:
        so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = thick; so.offset = -1.0
    if subdiv:
        sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = subdiv; sd.render_levels = subdiv
    return ob


def _hat_rows(hi, nseg, ring_fn):
    """ring_fn(theta, R(theta) -> list of (radial_distance, z)); returns rows[i][k]."""
    rows = []
    for i in range(nseg):
        th = 2 * math.pi * i / nseg
        c, s = math.cos(th), math.sin(th)
        R = 1.0 / math.sqrt((c / hi["a"]) ** 2 + (s / hi["b"]) ** 2)
        rows.append([Vector((hi["cx"] + r * c, hi["cy"] + r * s, z)) for (r, z) in ring_fn(th, R)])
    return rows


def pith_helmet(bm, rig, hair=None, rise=0.054, crown=0.135, brim=(0.052, 0.046, 0.088), slope=(19.0, 30.0, 38.0), tilt=0.010,
                shell="#f3f0e4", band=("#b3122e", "#d9a92e"), fit=0.004):
    """Sola topi: tall domed crown, a brim that slopes down (front, side, back widths), a narrow two-colour band round the
    base of the crown and a ventilator button on top. The rim sits `rise` above the eyes, so the brim clears the brows."""
    hi = head_info(bm, rig, rise, hair)
    hi["a"] += fit; hi["b"] += fit
    crown = max(crown, hi["top"] - hi["z"] + 0.03)
    def zrim(th):
        return hi["z"] - tilt * math.sin(th)
    def bw(th):
        s = math.sin(th)
        return brim[1] + (brim[0] - brim[1]) * max(0.0, -s) ** 2 + (brim[2] - brim[1]) * max(0.0, s) ** 2
    def tnf(th):
        s = math.sin(th)
        a = slope[1] + (slope[0] - slope[1]) * max(0.0, -s) ** 2 + (slope[2] - slope[1]) * max(0.0, s) ** 2
        return math.tan(math.radians(a))
    nphi = 12
    def ring(th, R):
        z0 = zrim(th); w = bw(th); tn = tnf(th)
        out = [(R, z0), (R + w * 0.5, z0 - w * 0.5 * tn * 0.8), (R + w, z0 - w * tn), (R + w + 0.002, z0 - w * tn + 0.005),
               (R + w * 0.5, z0 - w * 0.5 * tn * 0.8 + 0.008), (R + 0.006, z0 + 0.010)]
        for k in range(1, nphi + 1):
            ph = math.pi / 2 * k / nphi
            out.append(((R + 0.006) * max(0.03, math.cos(ph)) ** 0.62, z0 + 0.010 + crown * math.sin(ph) ** 0.9))
        return out
    nseg = 72
    rows = _hat_rows(hi, nseg, ring)
    ob = grid_mesh(bm.name + ".helmet", rows, closed=True, outward=lambda i, j: Vector((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0.2)))
    white = cloth_mat(bm.name + ".helmet", shell, shell, "plain", rough=0.9, sheen=0.2)
    _hat_finish(ob, rig, [white], subdiv=1)
    # the band (puggaree): three thin rings hugging the crown base
    def bring(th, R):
        z0 = zrim(th); out = []
        for k, hz in enumerate((0.010, 0.015, 0.029, 0.034)):
            ph = math.asin(min(1.0, (hz / crown) ** (1 / 0.9)))
            out.append(((R + 0.006) * max(0.03, math.cos(ph)) ** 0.62 + 0.0035, z0 + 0.010 + hz))
        return out
    rows = _hat_rows(hi, nseg, bring)
    bd = grid_mesh(bm.name + ".helmet_band", rows, closed=True, outward=lambda i, j: Vector((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0)))
    red = cloth_mat(bm.name + ".band_r", band[0], band[0], "plain", rough=0.7); gold = metal_mat(bm.name + ".band_g", band[1], 0.35)
    _hat_finish(bd, rig, [gold, red], face_mat=lambda p: 1 if (p.index % 3) == 1 else 0, thick=0.002, subdiv=0)
    kn = prim("sphere", bm.name + ".helmet_knob", (hi["cx"], hi["cy"], hi["z"] + 0.010 + crown + 0.004), (0.011, 0.011, 0.008), mat=white, seg=16, rings=8)
    add_weights(kn, rig, lambda p: {"head": 1.0})
    if hair:      # hair stays up to just inside the crown, so nothing bald shows under the brim from a low camera
        clip_hair(hair, lambda p: p.z > hi["z"] + 0.012)
    brow = hi["eye_z"] + 0.022
    lowest = min(zrim(th) - bw(th) * tnf(th) for th in (-math.pi / 2, -math.pi / 2 + 0.5, -math.pi / 2 - 0.5))
    print("HELMET", bm.name, "rim %.3f brim edge %.3f brow %.3f eye %.3f clear %.3f" % (hi["z"], lowest, brow, hi["eye_z"], lowest - brow))
    return [ob, bd, kn], hi


def flat_hat(bm, rig, hair=None, rise=0.058, crown=0.085, brim=0.06, droop=0.0, round_top=0.012, wave=0.0, tilt=0.008,
             straw=("#e4cc8a", "#b99a55"), band="#b3122e", band_h=0.032, name="hat", fit=0.004, taper=0.97):
    """Boater (flat crown, flat stiff brim) or sunhat (round_top large, wide brim with a little droop and wave)."""
    hi = head_info(bm, rig, rise, hair)
    hi["a"] += fit; hi["b"] += fit
    crown = max(crown, hi["top"] - hi["z"] + 0.012)
    def zrim(th):
        return hi["z"] - tilt * math.sin(th)
    nr = 8
    def ring(th, R):
        z0 = zrim(th)
        wv = wave * math.sin(3 * th + 0.7)
        out = [(R, z0), (R + brim * 0.5, z0 - droop * 0.25 + wv * 0.3), (R + brim, z0 - droop + wv), (R + brim + 0.002, z0 - droop + wv + 0.005),
               (R + brim * 0.5, z0 - droop * 0.25 + wv * 0.3 + 0.007), (R + 0.004, z0 + 0.008), (R + 0.004, z0 + 0.008 + (crown - round_top) * 0.5)]
        Rt = (R + 0.004) * taper
        out.append((Rt, z0 + 0.008 + crown - round_top))
        for k in range(1, nr + 1):
            ph = math.pi / 2 * k / nr
            out.append((Rt - round_top * (1 - math.cos(ph)) if k < nr else Rt * 0.02 + 0.0, z0 + 0.008 + crown - round_top + round_top * math.sin(ph)))
        return out
    def ring2(th, R):
        out = ring(th, R)
        # close the flat top: shrink the last rings toward the axis
        Rt = (R + 0.004) * taper
        top_z = out[-1][1]
        fixed = out[:-1]
        for f in (0.75, 0.45, 0.15, 0.01):
            fixed.append(((Rt - round_top) * f, top_z + 0.002 * (1 - f)))
        return fixed
    nseg = 72
    rows = _hat_rows(hi, nseg, ring2)
    ob = grid_mesh(bm.name + "." + name, rows, closed=True, outward=lambda i, j: Vector((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0.2)))
    st = straw_mat(bm.name + "." + name, straw[0], straw[1], hi["cx"], hi["cy"])
    _hat_finish(ob, rig, [st], subdiv=1)
    def bring(th, R):
        z0 = zrim(th)
        return [(R + 0.0075, z0 + 0.010), (R + 0.0075, z0 + 0.010 + band_h)]
    rows = _hat_rows(hi, nseg, bring)
    bd = grid_mesh(bm.name + "." + name + "_band", rows, closed=True, outward=lambda i, j: Vector((math.cos(2 * math.pi * i / nseg), math.sin(2 * math.pi * i / nseg), 0)))
    _hat_finish(bd, rig, [cloth_mat(bm.name + "." + name + "_band", band, band, "plain", rough=0.6)], thick=0.002, subdiv=0)
    if hair:
        clip_hair(hair, lambda p: p.z > hi["z"] + 0.012)
    print("HAT", bm.name, name, "rim %.3f brim edge %.3f brow %.3f" % (hi["z"], hi["z"] - droop - abs(wave), hi["eye_z"] + 0.022))
    return [ob, bd], hi


def face_profile(bm, rig, x=None, n=160, span=0.13):
    """Front profile of the face on the centre line: list of (z, y) going down from the eyes; plus nose tip, the point
    under the nose and the upper lip (found from the turning points of the profile)."""
    eL = rig.data.bones["eye.L"].head_local; eR = rig.data.bones["eye.R"].head_local
    cx = (eL.x + eR.x) / 2 if x is None else x
    ez = (eL.z + eR.z) / 2
    co = body_co(bm); isb = body_mask(bm)
    tree = _BVH.FromPolygons(co, [tuple(p.vertices) for p in bm.data.polygons if all(isb[i] for i in p.vertices)])
    prof = []
    for k in range(n):
        z = ez - span * k / (n - 1)
        h = tree.ray_cast(Vector((cx, eL.y - 0.4, z)), Vector((0, 1, 0)), 0.8)
        prof.append((z, h[0].y if h[0] is not None else 9.0))
    ys = [p[1] for p in prof]
    it = min(range(n), key=lambda i: ys[i])                      # nose tip = most forward point
    i_s = it
    while i_s < n - 2 and ys[i_s + 1] >= ys[i_s]:               # recede to the point under the nose
        i_s += 1
    i_l = i_s
    while i_l < n - 2 and ys[i_l + 1] <= ys[i_l]:               # come forward again to the upper lip
        i_l += 1
    # sturdier: deepest point within 20 mm under the tip, then the most forward point within 22 mm under that
    w1 = [i for i in range(it, n) if prof[it][0] - prof[i][0] <= 0.020]
    i_s = max(w1, key=lambda i: ys[i])
    w2 = [i for i in range(i_s, n) if prof[i_s][0] - prof[i][0] <= 0.022]
    i_l = min(w2, key=lambda i: ys[i])
    i_b = next(i for i in range(it, i_s + 1) if ys[i] >= ys[i_s] - 0.002)     # where the base of the nose meets the lip
    return {"cx": cx, "eye_z": ez, "tree": tree, "nose": prof[it], "under": prof[i_s], "lip": prof[i_l], "base": prof[i_b], "prof": prof}


def mustache2(bm, rig, hexcol="#6f6253", width=0.036, full=1.0, droop=0.004, tip_up=0.006, name="mustache", bushy=False):
    """A full moustache laid on the face between the base of the nose and the upper lip (both measured from the face
    profile, so it can never sit on the lip or up the nose). Two tapered wings with upturned tips."""
    fp = face_profile(bm, rig)
    zu, zl = fp["base"][0] - 0.0005, fp["lip"][0] + 0.0015
    gap = zu - zl
    zc = (zu + zl) / 2
    h0 = min(0.0075, gap * 0.5) * min(1.0, full)     # half height at the centre: fills the space, never more
    cx = fp["cx"]; tree = fp["tree"]
    nx, nr = 33, 10
    rows = []
    for i in range(nx):
        f = -1.0 + 2.0 * i / (nx - 1)
        x = cx + f * width
        zc_i = zc - droop * abs(f) ** 1.3 + tip_up * max(0.0, abs(f) - 0.75) / 0.25
        hh = h0 * (1.0 - 0.62 * abs(f) ** 1.8) * (0.8 if abs(f) < 0.07 else 1.0)
        dd = (0.0048 * (1.0 - 0.6 * abs(f) ** 1.5)) * full
        if bushy:        # a full, heavy moustache: tall across most of its width, deep, with blunt ends and combed ridges
            hh = h0 * (1.0 - 0.48 * abs(f) ** 2.6) * (0.88 if abs(f) < 0.05 else 1.0) * (1.0 + 0.07 * math.sin(i * 2.1))
            dd = 0.0082 * (1.0 - 0.45 * abs(f) ** 2.0) * (1.0 + 0.10 * math.sin(i * 1.7 + 0.5))
        h = tree.ray_cast(Vector((x, fp["nose"][1] - 0.3, zc_i)), Vector((0, 1, 0)), 0.6)
        ys = h[0].y if h[0] is not None else fp["under"][1]
        ring = []
        for k in range(nr):
            a = 2 * math.pi * k / nr
            zz = zc_i + hh * math.sin(a)
            hk = tree.ray_cast(Vector((x, fp["nose"][1] - 0.3, zz)), Vector((0, 1, 0)), 0.6)
            yk = hk[0].y if hk[0] is not None else ys
            ring.append(Vector((x, min(yk, ys + 0.004) - 0.0012 - dd * (0.5 - 0.5 * math.cos(a)) * 1.0 - (dd * 0.35 if math.cos(a) < 0 else 0.0), zz)))
        rows.append(ring)
    ob = grid_mesh(bm.name + "." + name, rows, outward=None)
    # proper closed tube: rebuild as rings joined round
    verts = [tuple(p) for r in rows for p in r]
    faces = []
    for i in range(nx - 1):
        for k in range(nr):
            a = i * nr + k; b = i * nr + (k + 1) % nr
            faces.append((a, b, b + nr, a + nr))
    faces.append(tuple(range(nr))); faces.append(tuple(range((nx - 1) * nr, nx * nr))[::-1])
    me = bpy.data.meshes.new(ob.name); me.from_pydata(verts, [], faces); me.update()
    old = ob.data; ob.data = me; bpy.data.meshes.remove(old)
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new(ob.name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.65
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (900.0, 60.0, 60.0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 3.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = srgb(scale_hex(hexcol, 0.62)); cm.inputs[7].default_value = srgb(scale_hex(hexcol, 1.25))
    L.new(nz.outputs["Fac"], cm.inputs["Factor"]); L.new(cm.outputs[2], b.inputs["Base Color"])
    bp_ = N.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = 0.7
    L.new(nz.outputs["Fac"], bp_.inputs["Height"]); L.new(bp_.outputs["Normal"], b.inputs["Normal"])
    me.materials.append(m)
    add_weights(ob, rig, lambda p: {"head": 1.0})
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    print("MUSTACHE", bm.name, "under nose z %.4f lip z %.4f centre %.4f half height %.4f" % (zu, zl, zc, h0))
    return ob


def hair_tone(obj, dark, light, gamma=1.0):
    """Replace a hair (or brow) texture's colour with a dark-to-light ramp of its own luminance: this is how grey, sandy
    or true black hair is made (multiplying the dark MakeHuman texture can only darken it)."""
    for slot in obj.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type == "TEX_IMAGE" and n.image and "normal" not in n.image.name.lower() and not n.get("toned"):
                n["toned"] = 1
                img = n.image; w, h = img.size
                lo, hi = 0.02, 0.4
                if w:
                    px = _img_lin(img).reshape(-1, 4)
                    lum = (0.2126 * px[:, 0] + 0.7152 * px[:, 1] + 0.0722 * px[:, 2])[px[:, 3] > 0.5]
                    if len(lum):
                        lo, hi = float(_np.percentile(lum, 10)), float(_np.percentile(lum, 90))
                outs = [l for l in nt.links if l.from_node == n and l.from_socket.name == "Color"]
                bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(n.outputs["Color"], bw.inputs[0])
                mr = nt.nodes.new("ShaderNodeMapRange"); mr.clamp = True
                mr.inputs["From Min"].default_value = lo; mr.inputs["From Max"].default_value = max(hi, lo + 0.01)
                nt.links.new(bw.outputs[0], mr.inputs["Value"])
                pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = gamma
                nt.links.new(mr.outputs[0], pw.inputs[0])
                mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
                mx.inputs[6].default_value = srgb(dark); mx.inputs[7].default_value = srgb(light)
                nt.links.new(pw.outputs[0], mx.inputs["Factor"])
                for l in outs:
                    to = l.to_socket; nt.links.remove(l); nt.links.new(mx.outputs[2], to)


EXTRA_UNITS = ("eyebrows-left-up", "eyebrows-right-up", "eyebrows-left-down", "eyebrows-right-down", "eye-left-opened-up",
               "eye-right-opened-up", "mouth-compression", "mouth-depression-retraction", "mouth-pursing", "eyebrows-left-extern-up",
               "eyebrows-right-extern-up")


def add_expressions2(bm, race="caucasian"):
    """The kit loads ten expression units; these extra MakeHuman units add brows up / down, wide eyes and a pressed mouth."""
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    d = os.path.join(_tdir(), "expression", "units", race)
    for u in EXTRA_UNITS:
        p = os.path.join(d, u + ".target.gz")
        if os.path.exists(p) and not (bm.data.shape_keys and ("x_" + u) in bm.data.shape_keys.key_blocks):
            TargetService.load_target(bm, p, weight=0.0, name="x_" + u)


def set_units(bm, **kw):
    """set_units(bm, mouth_open=0.4, eyebrows_left_up=0.8): raw expression unit values (underscores for dashes)."""
    ks = bm.data.shape_keys.key_blocks
    for k in ks:
        if k.name.startswith("x_"):
            k.value = 0.0
    for k, v in kw.items():
        nm = "x_" + k.replace("_", "-")
        if nm in ks:
            ks[nm].value = v
        else:
            print("NO UNIT", nm)


def ribbon(name, pts, nrms, width, closed=False, ncol=3):
    """Flat strap along pts; nrms: outward direction at each point."""
    n = len(pts); rows = []
    for i in range(n):
        a = Vector(pts[(i - 1) % n] if closed or i > 0 else pts[i]); b = Vector(pts[(i + 1) % n] if closed or i < n - 1 else pts[i])
        t = (b - a).normalized() if (b - a).length > 1e-9 else Vector((0, 0, 1))
        nn = Vector(nrms[i]); nn = (nn - t * nn.dot(t)).normalized()
        sd = t.cross(nn)
        rows.append([Vector(pts[i]) + sd * width * (j / (ncol - 1) - 0.5) for j in range(ncol)])
    return grid_mesh(name, rows, closed=closed, outward=lambda i, j: Vector(nrms[i]))


def drop_loop(surf, cx, cy, a, b, n=72, z_from=2.2, front_scale=1.0, lift=0.0):
    """An oval laid on the shoulders and chest from above (necklaces): returns points and outward normals (up)."""
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n
        bb = b * (front_scale if math.sin(th) < 0 else 1.0)
        x, y = cx + a * math.cos(th), cy + bb * math.sin(th)
        h = surf.enter(Vector((x, y, z_from)), Vector((0, 0, -1)), z_from)
        pts.append(h[0] + Vector((0, 0, lift)) if h else None)
    for i in range(n):
        if pts[i] is None:
            pts[i] = next(p for p in pts[i:] + pts[:i] if p is not None).copy()
    return pts


def beads(name, pts, radius, mat, spacing=None, seg=10, rings=6):
    """A string of beads along a closed list of points."""
    spacing = spacing or radius * 2.05
    out = []; acc = 0.0; n = len(pts)
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n])
        L = (b - a).length
        while acc < L:
            out.append(a.lerp(b, acc / L)); acc += spacing
        acc -= L
    objs = [prim("sphere", "bd%d" % k, p, (radius, radius, radius), mat=mat, seg=seg, rings=rings) for k, p in enumerate(out)]
    return join(objs, name)


def strip_border(ob, side_w=0.035, end_w=0.06, side="hi"):
    """Give a shoulder_strip (su / sv attributes) the hem / hemv / hemu attributes of a woven border: along one long edge
    and across its far end (the decorated end of a sari or shoulder cloth)."""
    su = ob.data.attributes["su"].data; sv = ob.data.attributes["sv"].data
    smax = max(d.value for d in su); vmax = max(d.value for d in sv)
    A = {k: (ob.data.attributes.get(k) or ob.data.attributes.new(k, "FLOAT", "POINT")) for k in ("hem", "hemv", "hemu")}
    for i in range(len(su)):
        u, v = su[i].value, sv[i].value
        ev = (vmax - v) if side == "hi" else v
        hm = hv = 0.0; hu = u
        if end_w and u > smax - end_w:
            hm = 1.0; hv = (smax - u) / end_w; hu = v
        elif side_w and ev < side_w:
            hm = 1.0; hv = ev / side_w
        A["hem"].data[i].value = hm; A["hemv"].data[i].value = hv; A["hemu"].data[i].value = hu


def foot_info(bm, side):
    """Sole outline and extents of one bare foot (rest pose)."""
    sfx = ".L" if side > 0 else ".R"
    w = bone_weight(bm, ["foot" + sfx, "toe*" + sfx[1:]])
    co = body_co(bm); isb = body_mask(bm)
    idx = set(g.index for g in bm.vertex_groups if (g.name == "foot" + sfx or (g.name.startswith("toe") and g.name.endswith(sfx))))
    pts = []
    for v in bm.data.vertices:
        if isb[v.index] and sum(g.weight for g in v.groups if g.group in idx) > 0.5:
            pts.append(co[v.index])
    return pts


def sandal(bm, rig, side, sole_mat, strap_mat, sole=0.014):
    pts = foot_info(bm, side)
    mn, mx = bbox(pts)
    low = [(p.x, p.y) for p in pts if p.z < mn.z + 0.035]
    hull = _hull(low)
    cx = sum(p[0] for p in hull) / len(hull); cy = sum(p[1] for p in hull) / len(hull)
    ring = [((p[0] - cx) * 1.05 + cx, (p[1] - cy) * 1.03 + cy) for p in hull]
    z1 = mn.z + 0.001; z0 = z1 - sole
    verts = [(x, y, z0) for x, y in ring] + [(x, y, z1) for x, y in ring]
    n = len(ring)
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    so = mesh_obj(bm.name + ".sole" + ("L" if side > 0 else "R"), verts, faces)
    for p in so.data.polygons:
        p.use_smooth = False
    so.data.materials.append(sole_mat)
    tree = _BVH.FromPolygons(body_co(bm), [tuple(p.vertices) for p in bm.data.polygons if all(body_mask(bm)[i] for i in p.vertices)])
    objs = [so]
    L = mx.y - mn.y
    for k, (fy, w) in enumerate(((0.27, 0.022), (0.52, 0.02))):
        y = mn.y + L * fy
        rows = []
        xs = [mn.x - 0.006 + (mx.x - mn.x + 0.012) * i / 22 for i in range(23)]
        for x in xs:
            row = []
            for j in range(3):
                yy = y + w * (j / 2 - 0.5)
                h = tree.ray_cast(Vector((x, yy, mx.z + 0.2)), Vector((0, 0, -1)), mx.z + 0.3)
                z = (h[0].z + 0.004) if h[0] is not None and h[0].z < mn.z + 0.11 else z1
                row.append(Vector((x, yy, max(z, z1))))
            rows.append(row)
        st = grid_mesh("st%d" % k, rows, outward=lambda i, j: Vector((0, 0, 1)))
        st.data.materials.append(strap_mat)
        objs.append(st)
    ob = join(objs, bm.name + ".sandal" + ("L" if side > 0 else "R"))
    copy_weights(ob, bm, rig, k=3, drop=lambda b: not (b.startswith("foot") or b.startswith("toe")))
    sm = ob.modifiers.new("thick", "SOLIDIFY"); sm.thickness = 0.003; sm.offset = 1.0
    return ob


def hide_under(bm, garments, reach=0.03, name="LK_under"):
    """Hide body vertices that lie under a garment (and whose neighbours all do too), so skin cannot poke through cloth
    that MakeHuman's own delete-group misses on unusual bodies (a woman's top on a child)."""
    tree = _bvh_of(garments)
    co = body_co(bm); isb = body_mask(bm)
    me = bm.data
    cov = [False] * len(co)
    for v in me.vertices:
        if not isb[v.index]:
            continue
        n = (bm.matrix_world.to_3x3() @ v.normal).normalized()
        h = tree.ray_cast(co[v.index] + n * 0.0005, n, reach)
        cov[v.index] = h[0] is not None
    nb = [[] for _ in co]
    for e in me.edges:
        a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    ids = [i for i in range(len(co)) if cov[i] and all(cov[j] or not isb[j] for j in nb[i])]
    vg = bm.vertex_groups.get(name) or bm.vertex_groups.new(name=name)
    if ids:
        vg.add(ids, 1.0, "REPLACE")
    if not bm.modifiers.get(name):
        md = bm.modifiers.new(name, "MASK"); md.vertex_group = name; md.invert_vertex_group = True
    return len(ids)


def neck_loop(surf, T, n=90, elev=(10.0, 38.0, 30.0), reach=0.28, lift=0.004):
    """Closed loop round the base of the neck (a necklace): rays come in toward the point T on the neck axis from outside
    and above, low at the front (under the chin), steeper at the sides and back, so they can never land on the head."""
    T = Vector(T); pts = []
    for i in range(n):
        th = 2 * math.pi * i / n
        s = math.sin(th)
        e = math.radians(elev[1] + (elev[0] - elev[1]) * max(0.0, -s) ** 2 + (elev[2] - elev[1]) * max(0.0, s) ** 2)
        d = Vector((math.cos(th) * math.cos(e), s * math.cos(e), math.sin(e)))
        h = surf.enter(T + d * reach, -d, reach)
        pts.append((h[0] + d * lift) if h else None)
    for i in range(n):
        if pts[i] is None:
            pts[i] = next(p for p in pts[i:] + pts[:i] if p is not None).copy()
    return pts


# ================================================================================================================
# v5 (producer's five fixes, 2026-11-14): tailored garments from the body's own surface, natural skin, tied-back hair
# ================================================================================================================
def shell(bm, rig, name, sel, mat, offset=0.012, smooth=8, thick=0.003, subdiv=1, hide=True, snap=None, hang=None, flat_front=None,
          extend=None):
    """Tailored garment made from the body's own surface: the selected body faces (sel(index, pos) -> True), relaxed so
    that anatomy does not print through, pushed out along the normals by `offset` (number or fn(index, pos)), and skinned
    with the body's own weights - so it follows every pose exactly. snap(index, pos) -> pos tidies edge vertices (a level
    hem, a square cuff). The body under it is masked, so skin can never come through."""
    co = body_co(bm); isb = body_mask(bm); me = bm.data
    n = len(co)
    keep = [isb[i] and bool(sel(i, co[i])) for i in range(n)]
    faces = [tuple(p.vertices) for p in me.polygons if all(keep[v] for v in p.vertices)]
    used = sorted({v for f in faces for v in f}); idx = {v: k for k, v in enumerate(used)}
    b = bmesh.new()
    vs = [b.verts.new(co[v]) for v in used]
    for f in faces:
        try:
            b.faces.new([vs[idx[v]] for v in f])
        except ValueError:
            pass
    b.verts.index_update(); b.verts.ensure_lookup_table()
    snapped = set()
    if snap:          # every vertex past a cutting plane is laid onto it, so hems, cuffs and necklines are clean level edges
        for v in b.verts:
            q = snap(used[v.index], v.co)
            if q is not None:
                v.co = q; snapped.add(used[v.index])
    inner = [v for v in b.verts if not v.is_boundary]
    for _ in range(smooth):
        bmesh.ops.smooth_vert(b, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    b.normal_update()
    cy_all = sum(v.co.y for v in b.verts) / max(1, len(b.verts))
    for v in b.verts:
        o = offset(used[v.index], v.co) if callable(offset) else offset
        d = v.normal
        if hang and abs(v.co.x) < 0.06 and hang(used[v.index], v.co):
            # in the middle of the front and back the cloth moves straight out: offsetting the walls of a hollow along their
            # normals would cross them over each other
            d = (d + Vector((0, 1.6 if v.co.y > cy_all else -1.6, 0))).normalized()
        v.co = v.co + d * o
    if flat_front:
        # loose cotton over a chest: the front is one smooth curve (no anatomy printing through), y = front-most + k x^2
        z0_, z1_, k_ = flat_front
        fr = [v for v in b.verts if z0_ < v.co.z < z1_ and v.normal.y < -0.3 and abs(v.co.x) < 0.16]
        bins = {}
        for v in fr:
            zb_ = int(v.co.z / 0.01)
            bins[zb_] = min(bins.get(zb_, 9.0), v.co.y)
        cxf = sum(v.co.x for v in fr) / max(1, len(fr))
        for v in fr:
            zb_ = int(v.co.z / 0.01)
            ym = min(bins.get(zb_ + d, 9.0) for d in (-1, 0, 1))
            ax_ = abs(v.co.x - cxf)
            w_ = 1.0 if ax_ < 0.085 else max(0.0, 1.0 - (ax_ - 0.085) / 0.05)
            v.co.y = v.co.y + w_ * max(-0.008, ym + k_ * ax_ * ax_ - v.co.y)     # onto the curve (back by at most 8 mm)
    if hang:
        # loose cloth: below the fullest point of the chest (and of the back) it hangs straight instead of following the body
        b.normal_update()
        bw_ = 0.015
        for sgn in (-1.0, 1.0):
            vs_ = [v for v in b.verts if hang(used[v.index], v.co) and (v.normal.y * sgn > 0.2 or
                   (abs(v.co.x) < 0.05 and v.co.y * sgn > 0.03 and abs(v.normal.z) < 0.6))]      # the walls of a hollow too
            vs_.sort(key=lambda v: -v.co.z)
            run = {}                                     # per 1.5 cm column: how far out the cloth already is, higher up
            for v in vs_:
                bi = int(math.floor(v.co.x / bw_))
                out_ = v.co.y * sgn
                cand = max((run[bi + k_] - 0.0015 * abs(k_) for k_ in range(-3, 4) if (bi + k_) in run), default=None)
                if cand is not None and cand - 0.003 > out_:
                    out_ = cand - 0.003
                    v.co.y = out_ * sgn
                run[bi] = max(run.get(bi, -9.0), out_)
        inner = [v for v in b.verts if not v.is_boundary]
        for _ in range(2):
            bmesh.ops.smooth_vert(b, verts=inner, factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    src_of = {}
    if extend:
        # lengthen the garment below its hem: the hem ring is pulled straight down (and a little out) as a hanging skirt
        z_hem, length, flare = extend
        b.verts.index_update()
        hem_e = [e for e in b.edges if e.is_boundary and all(v.co.z < z_hem + 0.06 for v in e.verts)]
        for e in hem_e:                          # the offset pass moved the hem off its plane where the body curves under
            for v in e.verts:
                v.co.z = z_hem
        if hem_e:
            cx_ = sum(v.co.x for e in hem_e for v in e.verts) / (2 * len(hem_e)); cy_ = sum(v.co.y for e in hem_e for v in e.verts) / (2 * len(hem_e))
            # a hem hangs across hollows (the small of the back, between the buttocks): never let the ring dip inward
            hv = list({v for e in hem_e for v in e.verts})
            pol = [(math.atan2(v.co.y - cy_, v.co.x - cx_), math.hypot(v.co.x - cx_, v.co.y - cy_)) for v in hv]
            for v, (a, r) in zip(hv, pol):
                rr = max(r2 for a2, r2 in pol if abs((a2 - a + math.pi) % (2 * math.pi) - math.pi) < math.radians(14))
                rr = 0.5 * rr + 0.5 * max(r, rr - 0.004)
                v.co.x = cx_ + rr * math.cos(a); v.co.y = cy_ + rr * math.sin(a)
            nring = 6
            prev = {v: v for e in hem_e for v in e.verts}
            first = dict(prev)
            for st in range(1, nring + 1):
                t = st / nring
                ret = bmesh.ops.extrude_edge_only(b, edges=hem_e)
                newv = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
                hem_e = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMEdge) and all(v in newv for v in g.verts)]
                for v in newv:
                    o = next(e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in newv)
                    root = first.get(o, o)
                    first[v] = root
                    d = Vector((root.co.x - cx_, root.co.y - cy_, 0.0))
                    d = d.normalized() if d.length > 1e-6 else Vector((0, -1, 0))
                    v.co = Vector((root.co.x, root.co.y, z_hem)) + d * (flare * t) + Vector((0, 0, -length * t))
            b.verts.index_update()
            n_old = len(used)
            for v, root in first.items():
                if v.index >= n_old:
                    src_of[v.index] = root.index
    me2 = bpy.data.meshes.new(name); b.to_mesh(me2); b.free()
    for p in me2.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me2); bpy.context.scene.collection.objects.link(ob)
    me2.materials.append(mat)
    bones = {g.index: g.name for g in bm.vertex_groups if g.name in rig.data.bones}
    for k in range(len(me2.vertices)):
        v = used[k] if k < len(used) else used[src_of.get(k, 0)]
        for g in me.vertices[v].groups:
            if g.group in bones and g.weight > 0.001:
                vg = ob.vertex_groups.get(bones[g.group]) or ob.vertex_groups.new(name=bones[g.group])
                vg.add([k], g.weight, "REPLACE")
    ob.modifiers.new("Armature", "ARMATURE").object = rig
    ob.parent = rig
    if thick:
        so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0
    if subdiv:
        sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = subdiv; sd.render_levels = subdiv
    if hide:
        uset = set(used)
        nb = [[] for _ in range(n)]
        for e in me.edges:
            a, c = e.vertices; nb[a].append(c); nb[c].append(a)
        # only skin that is really under the cloth is masked: nothing beyond a cut edge, and not the last ring before it
        uset -= snapped
        inside = {v for v in uset if all((j in uset) or not isb[j] for j in nb[v])}
        hide_body(bm, lambda p, i: i in inside, name="LK_" + name.split(".")[-1])
    return ob


def crease_shade(mat, amount=0.22, tint=(0.62, 0.60, 0.60)):
    """Darken the valleys of folds and pleats (point attribute 'crease'): under soft even light this is what makes a
    fold read as a fold."""
    nt = mat.node_tree; N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "crease"
    f = _math(N, L, "MULTIPLY", at.outputs["Fac"], amount)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs[7].default_value = (tint[0], tint[1], tint[2], 1.0)
    L.new(f, mx.inputs["Factor"]); L.new(src, mx.inputs[6]); L.new(mx.outputs[2], bsdf.inputs["Base Color"])
    return mat


def skin_natural(bm, rough=0.72, spec=0.2, pores=0.55, pore_scale=1700.0, sss=0.2, sss_scale=0.1, warm=0.12, mottle=0.3):
    """Less wax: rougher and less shiny skin, shallower subsurface glow, pores large enough to see in a close-up, a little
    more blood colour, and a soft uneven mottling so the face is not one flat tone."""
    seen = set()
    for slot in bm.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        nail = "nail" in m.name
        for n in m.node_tree.nodes:
            if n.type != "GROUP":
                continue
            for k, v in (("Clearcoat", 0.0), ("Roughness", 0.45 if nail else rough), ("Pore strength", pores), ("Pore scale", pore_scale),
                         ("SSS strength", sss), ("SSS radius scale", sss_scale), ("colorMixInStrength", warm)):
                if k in n.inputs:
                    n.inputs[k].default_value = v
            nt = n.node_tree
            if not nt or nt.name in seen:
                continue
            seen.add(nt.name)
            for p in nt.nodes:
                if p.type == "BSDF_PRINCIPLED":
                    p.inputs["Specular IOR Level"].default_value = spec
                    if mottle and p.inputs["Base Color"].links and not nt.get("lk_mottle"):
                        nt["lk_mottle"] = 1
                        src = p.inputs["Base Color"].links[0].from_socket
                        tc = nt.nodes.new("ShaderNodeTexCoord")
                        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 16.0; nz.inputs["Detail"].default_value = 2.0
                        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
                        mr = nt.nodes.new("ShaderNodeMapRange"); mr.clamp = True
                        mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.7
                        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
                        cm = nt.nodes.new("ShaderNodeMix"); cm.data_type = "RGBA"
                        cm.inputs[6].default_value = (1.0, 1.0, 1.0, 1.0)
                        cm.inputs[7].default_value = (1.0 - 0.10 * mottle, 1.0 - 0.20 * mottle, 1.0 - 0.22 * mottle, 1.0)
                        nt.links.new(mr.outputs[0], cm.inputs["Factor"])
                        mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
                        nt.links.new(src, mul.inputs[6]); nt.links.new(cm.outputs[2], mul.inputs[7])
                        nt.links.new(mul.outputs[2], p.inputs["Base Color"])


def blend_skin(bm, skin, fac=0.35):
    """Mix a second MakeHuman skin (same UV layout) over the first: an 'old' skin at a third gives a middle-aged face faint
    lines without the full wrinkles."""
    path = None
    d = os.path.join(MPFB_USER, "skins", skin)
    for f in os.listdir(d):
        if "_diffuse" in f and f.endswith(".png"):          # old_*/middleage_* asian skins ship *_diffuse2.png
            path = os.path.join(d, f)
    if not path:
        print("NO SKIN", skin); return
    img = bpy.data.images.load(path, check_existing=True)
    done = set()
    for slot in bm.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        trees = [m.node_tree] + [n.node_tree for n in m.node_tree.nodes if n.type == "GROUP" and n.node_tree]
        for nt in trees:
            if nt.name in done:
                continue
            done.add(nt.name)
            for n in list(nt.nodes):
                if n.type == "TEX_IMAGE" and n.image and "diffuse" in n.image.name.lower() and n.image != img and not n.get("blended"):
                    n["blended"] = 1
                    outs = [l for l in nt.links if l.from_node == n and l.from_socket.name == "Color"]
                    t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = img; t2["blended"] = 1; t2["tinted"] = 1
                    for l in nt.links:
                        if l.to_node == n and l.to_socket.name == "Vector":
                            nt.links.new(l.from_socket, t2.inputs["Vector"])
                    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["Factor"].default_value = fac
                    nt.links.new(n.outputs["Color"], mx.inputs[6]); nt.links.new(t2.outputs["Color"], mx.inputs[7])
                    for l in outs:
                        to = l.to_socket; nt.links.remove(l); nt.links.new(mx.outputs[2], to)


def eye_tone(eyes, grey=0.3, value=0.9):
    """Pull an iris texture toward grey and darken it a little (a pale iris looks glassy under flat light)."""
    for slot in eyes.material_slots:
        nt = slot.material.node_tree
        for n in list(nt.nodes):
            if n.type == "TEX_IMAGE" and n.image and not n.get("eyetone"):
                n["eyetone"] = 1
                outs = [l for l in nt.links if l.from_node == n and l.from_socket.name == "Color"]
                hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.0 - grey; hs.inputs["Value"].default_value = value
                nt.links.new(n.outputs["Color"], hs.inputs["Color"])
                for l in outs:
                    to = l.to_socket; nt.links.remove(l); nt.links.new(hs.outputs["Color"], to)


def tie_back(hair, bm, rig, knot, z_start, z_full, gap=0.006):
    """Draw loose long hair back to a knot at the nape: everything below z_start is pulled toward `knot` (fully by
    z_full) and laid back onto the head and neck, so the hair goes over the ears and behind the neck instead of hanging."""
    co = body_co(bm); isb = body_mask(bm)
    tree = _BVH.FromPolygons(co, [tuple(p.vertices) for p in bm.data.polygons if all(isb[i] for i in p.vertices)])
    inv = hair.matrix_world.inverted(); knot = Vector(knot)
    moved = 0
    for v in hair.data.vertices:
        p = hair.matrix_world @ v.co
        if p.z >= z_start:
            continue
        t = min(1.0, (z_start - p.z) / max(1e-4, z_start - z_full)); t = t * t * (3 - 2 * t)
        q = p.lerp(knot, t)
        if t < 0.98:
            loc, nrm, i_, d_ = tree.find_nearest(q)
            if loc is not None:
                side = (q - loc).dot(nrm)
                if side < gap:
                    q = loc + nrm * gap
        v.co = inv @ q; moved += 1
    hair.data.update()
    return moved


def hair_bun(bm, rig, name, pos, size=(0.045, 0.036, 0.042), dark="#15100d", light="#3b2f27"):
    bun = prim("sphere", name, pos, size, mat=None, seg=28, rings=16)
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b_ = N["Principled BSDF"]; b_.inputs["Roughness"].default_value = 0.5
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (500.0, 40.0, 40.0)
    mp.inputs["Rotation"].default_value = (0.0, 0.5, 0.9)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 3.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = srgb(dark); cm.inputs[7].default_value = srgb(light)
    L.new(nz.outputs["Fac"], cm.inputs["Factor"]); L.new(cm.outputs[2], b_.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b_.inputs["Normal"])
    bun.data.materials.append(m)
    add_weights(bun, rig, lambda p: {"head": 1.0})
    return bun


def patch_pocket(bm, rig, surf, name, x0, x1, z0, z1, mat, flap_mat, button_mat=None, flap=0.036):
    """Flat patch pocket with a flap (and a small button) laid on the garment's front."""
    body = front_panel(surf, name + "_b", lambda z: (x0, x1), z0, z1, nz=10, nx=8, offset=0.0022, relax=2)
    body.data.materials.append(mat)
    fl = front_panel(surf, name + "_f", lambda z: (x0 - 0.003, x1 + 0.003), z1 - flap, z1 + 0.004, nz=5, nx=8, offset=0.0052, relax=2)
    fl.data.materials.append(flap_mat)
    parts = [body, fl]
    if button_mat:
        xm = (x0 + x1) / 2; zb = z1 - flap + 0.011
        h = surf.enter(Vector((xm, -1.0, zb)), Vector((0, 1, 0)))
        if h:
            parts.append(prim("sphere", name + "_bt", (xm, h[0].y - 0.0075, zb), (0.007, 0.0035, 0.007), mat=button_mat, seg=12, rings=6))
    ob = join(parts, name)
    copy_weights(ob, bm, rig)
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.002; so.offset = 1.0
    return ob


def edge_piping(bm, rig, garment, name, pred, radius, mat):
    """A cord along one open edge of a garment (pred(world_pos) picks the edge: a neckline, a cuff): a neat bound edge."""
    me = garment.data
    b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table()
    mw = garment.matrix_world
    edges = [e for e in b.edges if e.is_boundary and all(pred(mw @ v.co) for v in e.verts)]
    if not edges:
        b.free(); print("NO EDGE for piping", name); return None
    nb = {}
    for e in edges:
        a, c = e.verts[0].index, e.verts[1].index
        nb.setdefault(a, []).append(c); nb.setdefault(c, []).append(a)
    start = edges[0].verts[0].index
    loop = [start]; prev = None; cur = start
    while True:
        nxt = [j for j in nb[cur] if j != prev]
        if not nxt or nxt[0] == start or len(loop) > len(nb) + 2:
            break
        prev, cur = cur, nxt[0]; loop.append(cur)
    pts = [mw @ b.verts[i].co for i in loop]
    b.free()
    cen = sum(pts, Vector()) / len(pts)
    nr = [((q - cen).normalized() + Vector((0, 0, 0.6))).normalized() for q in pts]
    ob = tube_mesh(name, pts, nr, radius, nseg=8, closed=True)
    ob.data.materials.append(mat)
    copy_weights(ob, bm, rig, k=3)
    return ob


def hair_parting(hair, cx, y_front, y_back, z_min, width=0.0028, groove=0.0022, scalp="#9a6a4e"):
    """A centre parting: a narrow line of scalp colour along the middle of the hair (point attribute 'part'), with the
    hair pressed in a little along it so it reads as a groove."""
    at = hair.data.attributes.get("part") or hair.data.attributes.new("part", "FLOAT", "POINT")
    inv = hair.matrix_world.inverted()
    for i, v in enumerate(hair.data.vertices):
        p = hair.matrix_world @ v.co
        on = y_front - 0.01 < p.y < y_back and p.z > z_min
        d = abs(p.x - cx)
        f = max(0.0, 1.0 - d / width) if on else 0.0
        at.data[i].value = f
        if on and d < width * 2.2:
            v.co = inv @ (p - Vector((0, 0, groove * (1.0 - d / (width * 2.2)))))
    for slot in hair.material_slots:
        nt = slot.material.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf or not bsdf.inputs["Base Color"].links:
            continue
        src = bsdf.inputs["Base Color"].links[0].from_socket
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "part"
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = srgb(scalp)
        nt.links.new(a.outputs["Fac"], mx.inputs["Factor"]); nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
