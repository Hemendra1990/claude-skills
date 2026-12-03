# zelva_look.py - the "inked flat-colour" look for Blender 5.2 EEVEE: two-tone toon shading (warm lit side, blue-violet
# shadow side), black ink lines, hatch ticks, orange sun + periwinkle fill, portrait render settings.
# Measured from five reference shorts (see references/STUDY.md). Import inside Blender:
#   sys.path.insert(0, os.path.expanduser("~/.claude/skills/zelva-shorts-3d/scripts")); import zelva_look as zl
import bpy, math
from mathutils import Vector

# Palette measured from the references (k-means over every 12th frame, caption band removed).
PAL = {
    "ink": "#121219", "shadow_deep": "#334979", "shadow_mid": "#5C709C", "shadow_light": "#8B98B9",
    "skin": "#E28787", "skin_shadow": "#9E555D", "sun_floor": "#E6BD9A", "sun": "#FFB46B", "sky_peach": "#E6A693",
    "fire": "#E77D4B", "fire_core": "#F4BD3E", "night": "#2D2B36", "caption": "#F2C417",
}
LIGHTS = {
    # name: sun colour, sun strength, sun elevation deg, ambient colour, ambient strength, sky seen by camera (top, horizon)
    "golden": ("#FFB46B", 4.0, 14.0, "#5C709C", 0.35, ("#8B98B9", "#F2B49A")),
    "day": ("#FFE9C8", 4.0, 38.0, "#8B98B9", 0.75, ("#7FA2DC", "#D7E2F2")),
    "dusk": ("#FF9A6B", 3.0, 6.0, "#3D496E", 0.45, ("#3D496E", "#E6A693")),
    "night_fire": ("#6F86C8", 0.8, 40.0, "#2D2B36", 0.30, ("#101317", "#2D2B36")),   # add fire_light() as the real key
}


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


# ------------------------------------------------------------------ toon node group
def toon_group():
    """One shared group. Inputs: Base, Shadow Tint, Shadow Mix, Shadow Mul, Warm, Warm Mix, Threshold, Ticks, Tick Scale.
    Output: Color (already lit; plug into Emission). EEVEE only (Shader to RGB)."""
    ng = bpy.data.node_groups.get("ZelvaToon")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("ZelvaToon", "ShaderNodeTree")
    I = ng.interface
    def sock(name, kind, default, io="INPUT"):
        s = I.new_socket(name=name, in_out=io, socket_type=kind)
        if default is not None:
            s.default_value = default
        return s
    sock("Base", "NodeSocketColor", (0.5, 0.5, 0.5, 1))
    sock("Shadow Tint", "NodeSocketColor", srgb(PAL["shadow_deep"]))
    sock("Shadow Mix", "NodeSocketFloat", 0.38)
    sock("Shadow Mul", "NodeSocketFloat", 0.62)
    sock("Warm", "NodeSocketColor", srgb(PAL["sun"]))
    sock("Warm Mix", "NodeSocketFloat", 0.12)
    sock("Threshold", "NodeSocketFloat", 0.12)
    sock("Ticks", "NodeSocketFloat", 0.0)
    sock("Tick Scale", "NodeSocketFloat", 55.0)
    sock("Warm Soft", "NodeSocketFloat", 0.0)   # 1 = soft-light warmth (keeps dark costume colours from turning mauve)
    sock("Color", "NodeSocketColor", None, "OUTPUT")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    dif = N.new("ShaderNodeBsdfDiffuse"); dif.inputs["Color"].default_value = (1, 1, 1, 1)
    s2 = N.new("ShaderNodeShaderToRGB"); bw = N.new("ShaderNodeRGBToBW")
    L.new(dif.outputs[0], s2.inputs[0]); L.new(s2.outputs["Color"], bw.inputs[0])
    gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"          # hard light/shadow split
    L.new(bw.outputs[0], gt.inputs[0]); L.new(gi.outputs["Threshold"], gt.inputs[1])
    # shadow colour = mix(base * mul, tint, shadow mix)
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    val = N.new("ShaderNodeCombineColor")
    for k in range(3):
        L.new(gi.outputs["Shadow Mul"], val.inputs[k])
    L.new(gi.outputs["Base"], mul.inputs[6]); L.new(val.outputs[0], mul.inputs[7])
    sh = N.new("ShaderNodeMix"); sh.data_type = "RGBA"
    L.new(gi.outputs["Shadow Mix"], sh.inputs[0]); L.new(mul.outputs[2], sh.inputs[6]); L.new(gi.outputs["Shadow Tint"], sh.inputs[7])
    # lit colour = mix(base, warm, warm mix): small on characters, large on floors and walls the sun hits
    lit = N.new("ShaderNodeMix"); lit.data_type = "RGBA"
    L.new(gi.outputs["Warm Mix"], lit.inputs[0]); L.new(gi.outputs["Base"], lit.inputs[6]); L.new(gi.outputs["Warm"], lit.inputs[7])
    # the mix above is in linear light, which drags dark colours toward the warm hue; soft light keeps their hue
    soft = N.new("ShaderNodeMix"); soft.data_type = "RGBA"; soft.blend_type = "SOFT_LIGHT"
    L.new(gi.outputs["Warm Mix"], soft.inputs[0]); L.new(gi.outputs["Base"], soft.inputs[6]); L.new(gi.outputs["Warm"], soft.inputs[7])
    pick = N.new("ShaderNodeMix"); pick.data_type = "RGBA"
    L.new(gi.outputs["Warm Soft"], pick.inputs[0]); L.new(lit.outputs[2], pick.inputs[6]); L.new(soft.outputs[2], pick.inputs[7])
    two = N.new("ShaderNodeMix"); two.data_type = "RGBA"
    L.new(gt.outputs[0], two.inputs[0]); L.new(sh.outputs[2], two.inputs[6]); L.new(pick.outputs[2], two.inputs[7])
    # hatch ticks: short dark streaks in object space, sparse
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); sc = N.new("ShaderNodeCombineXYZ")
    L.new(gi.outputs["Tick Scale"], sc.inputs[0]); L.new(gi.outputs["Tick Scale"], sc.inputs[1])
    q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 0.16
    L.new(gi.outputs["Tick Scale"], q.inputs[0]); L.new(q.outputs[0], sc.inputs[2])
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(sc.outputs[0], mp.inputs["Scale"])
    mp.inputs["Rotation"].default_value = (0.35, 0.2, 0.0)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 0.0
    L.new(mp.outputs[0], nz.inputs["Vector"])
    tk = N.new("ShaderNodeMath"); tk.operation = "GREATER_THAN"; tk.inputs[1].default_value = 0.69
    L.new(nz.outputs["Fac"], tk.inputs[0])
    tf = N.new("ShaderNodeMath"); tf.operation = "MULTIPLY"; L.new(tk.outputs[0], tf.inputs[0]); L.new(gi.outputs["Ticks"], tf.inputs[1])
    dark = N.new("ShaderNodeMix"); dark.data_type = "RGBA"; dark.blend_type = "MULTIPLY"; dark.inputs[7].default_value = (0.42, 0.40, 0.50, 1)
    L.new(tf.outputs[0], dark.inputs[0]); L.new(two.outputs[2], dark.inputs[6])
    L.new(dark.outputs[2], go.inputs["Color"])
    return ng


def toon_material(name, base="#8B98B9", warm_mix=0.12, shadow_mix=0.38, shadow_mul=0.62, threshold=0.12, ticks=0.0,
                  tick_scale=55.0, shadow_tint=None, warm=None, warm_soft=0.0):
    """New flat material from a hex colour."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = toon_group(); g.name = "ZelvaToon"
    g.inputs["Base"].default_value = srgb(base)
    _set(g, warm_mix, shadow_mix, shadow_mul, threshold, ticks, tick_scale, shadow_tint, warm, warm_soft)
    nt.links.new(g.outputs[0], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def _set(g, warm_mix, shadow_mix, shadow_mul, threshold, ticks, tick_scale, shadow_tint, warm, warm_soft=0.0):
    g.inputs["Warm Soft"].default_value = warm_soft
    g.inputs["Warm Mix"].default_value = warm_mix; g.inputs["Shadow Mix"].default_value = shadow_mix
    g.inputs["Shadow Mul"].default_value = shadow_mul; g.inputs["Threshold"].default_value = threshold
    g.inputs["Ticks"].default_value = ticks; g.inputs["Tick Scale"].default_value = tick_scale
    if shadow_tint:
        g.inputs["Shadow Tint"].default_value = srgb(shadow_tint)
    if warm:
        g.inputs["Warm"].default_value = srgb(warm)


def toonify(mat, base=None, alpha_clip=0.5, **kw):
    """Convert an existing Principled material in place. Keeps whatever fed Base Color (image or colour) unless `base`
    (hex) is given, and keeps alpha (hair cards, lashes). Returns the group node."""
    if not mat or not mat.use_nodes:
        return None
    nt = mat.node_tree
    if nt.nodes.get("ZelvaToon"):
        return nt.nodes["ZelvaToon"]
    bs = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if not out:
        return None
    g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = toon_group(); g.name = "ZelvaToon"
    alpha_src = None
    if bs:
        bc = bs.inputs["Base Color"]
        if base:
            g.inputs["Base"].default_value = srgb(base)
        elif bc.is_linked:
            nt.links.new(bc.links[0].from_socket, g.inputs["Base"])
        else:
            g.inputs["Base"].default_value = bc.default_value[:]
        al = bs.inputs["Alpha"]
        if al.is_linked:
            alpha_src = al.links[0].from_socket
    elif base:
        g.inputs["Base"].default_value = srgb(base)
    d = dict(warm_mix=0.35, shadow_mix=0.38, shadow_mul=0.62, threshold=0.12, ticks=0.0, tick_scale=55.0, shadow_tint=None, warm=None, warm_soft=1.0)
    d.update(kw); _set(g, **d)
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(g.outputs[0], em.inputs["Color"])
    if alpha_src:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        clip = nt.nodes.new("ShaderNodeMath"); clip.operation = "GREATER_THAN"; clip.inputs[1].default_value = alpha_clip
        nt.links.new(alpha_src, clip.inputs[0]); alpha_src = clip.outputs[0]   # hard edge: soft hair cards let the skin show through
        nt.links.new(alpha_src, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return g


def toonify_object(ob, base=None, **kw):
    for s in ob.material_slots:
        if s.material:
            toonify(s.material, base=base, **kw)


def flat_object(ob, hexcol):
    """Hair, brows, lashes: one flat colour, no ink of their own (their strip meshes draw border lines across the face)."""
    toonify_object(ob, base=hexcol, shadow_mix=0.25)
    no_ink(ob)


# ------------------------------------------------------------------ ink
def ink(scene, thickness=2.6, color=PAL["ink"], crease_deg=140.0, view_layer=None):
    """Black ink via Freestyle: silhouettes, borders, creases, material boundaries. thickness is in px at the render size."""
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"; scene.render.line_thickness = thickness
    vl = view_layer or scene.view_layers[0]; vl.use_freestyle = True
    fs = vl.freestyle_settings; fs.crease_angle = math.radians(crease_deg)
    fs.use_culling = True               # skip edges outside the camera view: big speed-up on large sets
    for old in [l for l in fs.linesets if l.name not in ("ink", "ink_crease", "ink_outer")]:
        fs.linesets.remove(old)       # a file saved by another script may carry its own lineset (black, all objects)
    ls = fs.linesets.get("ink") or fs.linesets.new("ink")
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
    ls.select_material_boundary = True; ls.select_external_contour = True; ls.select_edge_mark = True
    st = ls.linestyle; st.color = srgb(color)[:3]; st.thickness = thickness; st.thickness_position = "CENTER"
    noink = bpy.data.collections.get("ZL_no_ink")
    if noink:                          # objects marked with no_ink() before ink() was called (e.g. in a saved cast file)
        ls.select_by_collection = True; ls.collection = noink; ls.collection_negation = "EXCLUSIVE"
    # creases in their own set, so characters can be left out of it (crease lines on a face read as scribbles)
    lc = fs.linesets.get("ink_crease") or fs.linesets.new("ink_crease")
    for k in ("silhouette", "border", "material_boundary", "external_contour", "edge_mark", "contour", "suggestive_contour", "ridge_valley"):
        try:
            setattr(lc, "select_" + k, False)
        except AttributeError:
            pass
    lc.select_crease = True; lc.linestyle = st
    col = bpy.data.collections.get("ZL_no_crease") or bpy.data.collections.new("ZL_no_crease")
    lc.select_by_collection = True; lc.collection = col; lc.collection_negation = "EXCLUSIVE"
    _outer_lineset(vl, st)
    return ls


def _outer_lineset(vl, style=None):
    """External contour only, for dense or textured models (feathers, foliage) whose inner silhouettes read as scribbles."""
    col = bpy.data.collections.get("ZL_outline_only")
    if not col:
        return None
    fs = vl.freestyle_settings
    lo = fs.linesets.get("ink_outer") or fs.linesets.new("ink_outer")
    for k in ("silhouette", "border", "material_boundary", "crease", "edge_mark", "contour", "suggestive_contour", "ridge_valley"):
        try:
            setattr(lo, "select_" + k, False)
        except AttributeError:
            pass
    lo.select_external_contour = True; lo.select_by_collection = True; lo.collection = col; lo.collection_negation = "INCLUSIVE"
    main = fs.linesets.get("ink")
    if style is None and main:
        style = main.linestyle
    if style:
        lo.linestyle = style
    return lo


def outline_only(obs):
    """Ink only the outer outline of these objects (Mor's feathers): excluded from the main ink, drawn by 'ink_outer'."""
    col = bpy.data.collections.get("ZL_outline_only") or bpy.data.collections.new("ZL_outline_only")
    col.use_fake_user = True
    for ob in obs:
        if ob.name not in col.objects:
            col.objects.link(ob)
        no_ink(ob)
    no_crease(obs)
    for vl in bpy.context.scene.view_layers:
        if vl.freestyle_settings.linesets.get("ink"):
            _outer_lineset(vl)


def no_crease(obs):
    """Characters: outline and material-boundary ink only, no crease lines inside the form."""
    col = bpy.data.collections.get("ZL_no_crease") or bpy.data.collections.new("ZL_no_crease")
    col.use_fake_user = True          # not linked to the scene, so keep it through a save
    for ob in obs:
        if ob.name not in col.objects:
            col.objects.link(ob)


def no_ink(ob):
    """Leave an object out of the ink pass (far background, particles, water)."""
    col = bpy.data.collections.get("ZL_no_ink") or bpy.data.collections.new("ZL_no_ink")
    col.use_fake_user = True
    if ob.name not in col.objects:
        col.objects.link(ob)
    for vl in bpy.context.scene.view_layers:
        ls = vl.freestyle_settings.linesets.get("ink")
        if ls:
            ls.select_by_collection = True; ls.collection = col; ls.collection_negation = "EXCLUSIVE"


# ------------------------------------------------------------------ light + world + render
def light(scene, recipe="golden", azimuth_deg=-60.0):
    """Sun + ambient + a sky the camera sees but the light does not (so shadows stay blue, not peach)."""
    sun_hex, s_str, elev, amb_hex, a_str, (top, hor) = LIGHTS[recipe]
    sd = bpy.data.lights.new("ZL_sun", "SUN"); sd.color = srgb(sun_hex)[:3]; sd.energy = s_str; sd.angle = math.radians(0.6)
    sun = bpy.data.objects.new("ZL_sun", sd); scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(90 - elev), 0, math.radians(azimuth_deg))
    w = bpy.data.worlds.new("ZL_world"); w.use_nodes = True; scene.world = w
    nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    out = N.new("ShaderNodeOutputWorld"); mx = N.new("ShaderNodeMixShader"); lp = N.new("ShaderNodeLightPath")
    amb = N.new("ShaderNodeBackground"); amb.inputs[0].default_value = srgb(amb_hex); amb.inputs[1].default_value = a_str
    sky = N.new("ShaderNodeBackground"); grad = N.new("ShaderNodeValToRGB"); tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -0.05; mr.inputs[2].default_value = 0.55
    L.new(tc.outputs["Generated"], sep.inputs[0]); L.new(sep.outputs["Z"], mr.inputs[0]); L.new(mr.outputs[0], grad.inputs[0])
    grad.color_ramp.elements[0].color = srgb(hor); grad.color_ramp.elements[1].color = srgb(top)
    L.new(grad.outputs[0], sky.inputs[0])
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(amb.outputs[0], mx.inputs[1]); L.new(sky.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    return sun


def fire_light(scene, loc, energy=900.0, color=PAL["fire"], flicker=True, frames=(1, 240)):
    ld = bpy.data.lights.new("ZL_fire", "POINT"); ld.color = srgb(color)[:3]; ld.energy = energy; ld.shadow_soft_size = 0.4
    ob = bpy.data.objects.new("ZL_fire", ld); scene.collection.objects.link(ob); ob.location = loc
    if flicker:
        import random
        r = random.Random(7)
        for f in range(frames[0], frames[1] + 1, 3):
            ld.energy = energy * (0.75 + 0.5 * r.random()); ld.keyframe_insert("energy", frame=f)
    return ob


def render_setup(scene, w=1080, h=1920, pct=100, samples=32, fps=24):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = w; scene.render.resolution_y = h; scene.render.resolution_percentage = pct
    scene.render.fps = fps; scene.eevee.taa_render_samples = samples
    scene.view_settings.view_transform = "Standard"; scene.view_settings.look = "None"   # hex colours come out as chosen
    scene.render.film_transparent = False; scene.render.filter_size = 1.2
    try:
        scene.eevee.use_shadows = True
    except AttributeError:
        pass


def cut_long_faces(scene, max_edge=3.0, skip=()):
    """Cut set-mesh edges longer than max_edge (m) so Freestyle hides ink behind big faces.
    Bhopal short 2026-11-28: a 19 m coach-wall quad let the passengers' outlines draw through the coach side (ghost
    figures, thick at 2K). Culling off did not fix it; this did, and the frame got faster. Call after the set and cast
    are built, before rendering. Characters (anything in `skip`), shared meshes and hidden objects are left alone."""
    import bmesh
    skip = set(skip)
    for name in ("ZL_ink_only", "ZL_outline_only", "DRESS"):
        c = bpy.data.collections.get(name)
        if c:
            skip |= set(c.all_objects)
    n = added = 0
    for ob in scene.objects:
        if ob.type != "MESH" or ob in skip or ob.hide_render or ob.data.users > 1 or not ob.data.polygons:
            continue
        s = max(abs(v) for v in ob.matrix_world.to_scale())
        bm = bmesh.new(); bm.from_mesh(ob.data); f0 = len(bm.faces)
        groups = {}
        for e in bm.edges:
            if e.calc_length() * s > max_edge:
                groups.setdefault(min(12, int(e.calc_length() * s / max_edge)), []).append(e)
        for cuts, es in sorted(groups.items()):
            es = [e for e in es if e.is_valid]
            if cuts > 0 and es:
                bmesh.ops.subdivide_edges(bm, edges=es, cuts=cuts, use_grid_fill=True)
        if groups:
            bm.to_mesh(ob.data); ob.data.update(); n += 1; added += len(bm.faces) - f0
        bm.free()
    return n, added
