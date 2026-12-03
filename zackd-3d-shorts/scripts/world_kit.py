"""World kit: the parts of the Lingaraj short (2026-11-14/15) that any outdoor Blender short can reuse.

Every function here was taken from the Lingaraj build scripts (~/lingaraj-short/blender: look.py, temple.py,
short.py, clip_fix.py), where it rendered the delivered 22/24 short, then made generic and re-run by
`kit_selftest.py`. The amounts are MINE (tuned on that short), not values from the tutorials.

    import os, sys
    sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
    import world_kit as wk

Look:    wk.set_assets(DIR); wk.photo(...); wk.hdri_world(...); wk.ground(...); wk.haze(...); wk.render_2k(...)
Dress:   wk.stripe_material(...); wk.bunting(...); wk.wave_flag(...); wk.recolour(...)
Camera:  wk.camera_path(KEYS); wk.camera_report(...); wk.clear_camera_path(...); wk.aerial_clip(...)
Speed:   wk.hide_offscreen(...); wk.pack_for_colab(...)
Foliage: wk.leaf_lod(...); wk.leaf_tint(...); wk.crisp_foliage(...)   (Puri, 2026-11-17)
"""
import math
import os
import random

import bpy
import bmesh
from mathutils import Vector

import zd_compat as zc

ASSETS = None          # folder with tex/NAME_diff.jpg, NAME_rough.jpg (and hdri/), e.g. from tools/ph_fetch.py
_IMG = {}


def set_assets(folder):
    """Where photo() finds its Poly Haven textures (tex/<name>_<diff|rough|nor>.jpg)."""
    global ASSETS
    ASSETS = os.path.abspath(os.path.expanduser(folder))
    return ASSETS


def ph_img(tex, kind):
    if ASSETS is None:
        raise zc.ZDError("call world_kit.set_assets(folder) first")
    p = os.path.join(ASSETS, "tex", "%s_%s.jpg" % (tex, kind))
    if not os.path.isfile(p):
        raise zc.ZDError("missing texture %s (fetch it with tools/ph_fetch.py)" % p)
    if p not in _IMG:
        im = bpy.data.images.load(p, check_existing=True)
        if kind != "diff":
            im.colorspace_settings.name = "Non-Color"
        _IMG[p] = im
    return _IMG[p]


# ---------------------------------------------------------------- node helpers
def _m(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _xyz(nt, x, y):
    c = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(x, c.inputs[0])
    nt.links.new(y, c.inputs[1])
    return c.outputs[0]


def _mix(nt, fac, a, b, blend="MIX"):
    """Blender 4/5 Mix node in RGBA mode (the old MixRGB is gone in 5.x)."""
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    n.blend_type = blend
    ins = [k for k in n.inputs if k.enabled]
    for sock, v in zip(ins, (fac, a, b)):
        if isinstance(v, (int, float, tuple)):
            sock.default_value = v
        else:
            nt.links.new(v, sock)
    return [o for o in n.outputs if o.enabled][0]


def flat_material(name, hex_col, roughness=0.75, backface=False):
    """A plain colour, shared by name."""
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = zc.hex_rgba(hex_col)
        p.inputs["Roughness"].default_value = roughness
        m.use_backface_culling = backface
    return m


def box(name, size, location, mat=None, collection=None):
    """A box standing on `location` (its base at location z)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z = v.co.z * size[2] + size[2] / 2.0
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    zc.link_object(ob, collection)
    if mat is not None:
        me.materials.append(mat)
    ob.location = location
    return ob


# ---------------------------------------------------------------- look
def photo(name, tex, size, tint="#FFFFFF", grad=None, bump=0.5, rough_add=0.0, sat=1.0, val=1.0, hue=0.5):
    """World-projected photo material (fixes v1's "untextured, flat" score misses).

    size: metres one image covers. tint: multiplied in. grad: (z0, z1, low_hex, high_hex) multiplied in by height.
    Projection is from world position, so copies scaled 6-10x on one axis do not stretch (Box projection uses object
    space and streaks): upright faces use u = position along the face's horizontal direction, v = height; level
    faces use x, y; the two samples are blended by how level the face is."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    P = nt.nodes.new("ShaderNodeSeparateXYZ")
    N = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], P.inputs[0])
    nt.links.new(geo.outputs["Normal"], N.inputs[0])
    px, py, pz = P.outputs[0], P.outputs[1], P.outputs[2]
    nx, ny, nz = N.outputs[0], N.outputs[1], N.outputs[2]
    L = _m(nt, "SQRT", _m(nt, "ADD", _m(nt, "MULTIPLY", nx, nx), _m(nt, "ADD", _m(nt, "MULTIPLY", ny, ny), 1e-6)))
    u = _m(nt, "DIVIDE", _m(nt, "SUBTRACT", _m(nt, "MULTIPLY", nx, py), _m(nt, "MULTIPLY", ny, px)), L)
    k = 1.0 / size
    side = _xyz(nt, _m(nt, "MULTIPLY", u, k), _m(nt, "MULTIPLY", pz, k))
    top = _xyz(nt, _m(nt, "MULTIPLY", px, k), _m(nt, "MULTIPLY", py, k))
    w = nt.nodes.new("ShaderNodeMapRange")
    w.clamp = True
    w.inputs["From Min"].default_value, w.inputs["From Max"].default_value = 0.55, 0.75
    nt.links.new(_m(nt, "ABSOLUTE", nz), w.inputs["Value"])
    wt = w.outputs["Result"]

    def sample(kind):
        img = ph_img(tex, kind)
        outs = []
        for vec in (side, top):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = img
            nt.links.new(vec, t.inputs["Vector"])
            outs.append(t.outputs["Color"])
        return _mix(nt, wt, outs[0], outs[1])

    raw = sample("diff")
    col = raw
    if (hue, sat, val) != (0.5, 1.0, 1.0):
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = hue, sat, val
        nt.links.new(col, hs.inputs["Color"])
        col = hs.outputs["Color"]
    if tint and tint.upper() != "#FFFFFF":
        col = _mix(nt, 1.0, col, tuple(zc.hex_rgba(tint)), "MULTIPLY")
    if grad:
        z0, z1, lo, hi = grad
        rng = nt.nodes.new("ShaderNodeMapRange")
        rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = z0, z1
        nt.links.new(pz, rng.inputs["Value"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = zc.hex_rgba(lo)
        ramp.color_ramp.elements[1].color = zc.hex_rgba(hi)
        nt.links.new(rng.outputs["Result"], ramp.inputs["Fac"])
        col = _mix(nt, 1.0, col, ramp.outputs["Color"], "MULTIPLY")
    nt.links.new(col, p.inputs["Base Color"])
    try:
        r = sample("rough")
        nt.links.new(_m(nt, "ADD", r, rough_add, clamp=True), p.inputs["Roughness"])
    except zc.ZDError:
        p.inputs["Roughness"].default_value = min(1.0, 0.85 + rough_add)
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = bump
    b.inputs["Distance"].default_value = 0.03
    nt.links.new(raw, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Specular IOR Level"].default_value = 0.35
    return m


def hdri_world(scene, hdri_path, strength=1.0, light=0.55, rot_z_deg=0.0, sat=1.15):
    """Real cloud sky. Seen by the camera at `strength`, lights the scene at `light` (a sun lamp does the direct light,
    so the sky's own sun is not extracted). Turn rot_z so the sky's sun sits near the lamp's bearing.
    Lingaraj used Poly Haven `sunflowers_puresky` 8k: dense cumulus all round the horizon. A sky with flat blue gaps
    (`kloofendal_48d_partly_cloudy_puresky`) kept the house scorer's "ART flat areas" high."""
    if not os.path.isfile(hdri_path):
        raise zc.ZDError("missing sky %s" % hdri_path)
    w = bpy.data.worlds.new("Kit Cloud Sky")
    w.use_nodes = True
    scene.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_z_deg))
    nt.links.new(coord.outputs["Generated"], mp.inputs["Vector"])
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(hdri_path, check_existing=True)
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = sat
    nt.links.new(env.outputs["Color"], hs.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    s = nt.nodes.new("ShaderNodeMapRange")          # To Min = strength when lighting, To Max = when seen (key these for dim beats)
    s.inputs["To Min"].default_value, s.inputs["To Max"].default_value = light, strength
    nt.links.new(lp.outputs["Is Camera Ray"], s.inputs["Value"])
    nt.links.new(hs.outputs["Color"], bg.inputs["Color"])
    nt.links.new(s.outputs["Result"], bg.inputs["Strength"])
    w.sun_threshold = 1.0e4                          # keep the lamp as the only sun
    return w


def ground(material, collection=None, half=2000.0, far=100000.0, drop=0.3, thick=0.2):
    """A 4 km ground box plus four far rectangles out to 100 km, `drop` lower, none casting shadows.

    Why (Lingaraj v3, the user's "screen blinks"): one 200 km plane made EEVEE's sun shadow and depth test flicker
    on alternate frames, and a 128-sided disc did the same on Metal (sliver triangles; the lane on it lost its depth
    test). The far parts put the ground's edge below the true horizon, so aerials show no hard band."""
    H, F = half, far
    parts = (("Kit Ground", (2 * H, 2 * H), (0.0, 0.0), 0.0),
             ("Kit Ground Far N", (2 * F, F - H), (0.0, (F + H) / 2), -drop),
             ("Kit Ground Far S", (2 * F, F - H), (0.0, -(F + H) / 2), -drop),
             ("Kit Ground Far E", (F - H, 2 * H), ((F + H) / 2, 0.0), -drop),
             ("Kit Ground Far W", (F - H, 2 * H), (-(F + H) / 2, 0.0), -drop))
    out = []
    for name, (sx, sy), (cx, cy), z in parts:
        g = box(name, (sx, sy, thick), (cx, cy, z - thick), material, collection)
        g.visible_shadow = False
        out.append(g)
    return out


def haze(scene, horizon_rgb, start=30.0, depth=2000.0, strength=1.35, mist_erode=0):
    """Distance haze from the mist pass, mixed toward `horizon_rgb` (sample it from the sky's own horizon row in a
    render: a mismatched colour drew a band at the horizon). The sky itself (mist exactly 1) is left untouched.
    Blender 5.x compositor: a node group on scene.compositing_node_group with shader-style Mix and Math nodes.
    Returns the group; its Mix node's colour input can be keyed for dim beats."""
    w = scene.world
    w.mist_settings.start, w.mist_settings.depth, w.mist_settings.falloff = start, depth, "QUADRATIC"
    for vl in scene.view_layers:
        vl.use_pass_mist = True
    ng = bpy.data.node_groups.new("Kit Haze", "CompositorNodeTree")
    scene.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")
    out = ng.nodes.new("NodeGroupOutput")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    # Known issue (kit test 2026-11-15): anti-aliased edge pixels against the sky have mist just under 1 and take
    # near-full haze, a light 1 px rim along roof lines. A 1 px Dilate/Erode of the mist did not remove it. Keep
    # `horizon_rgb` equal to the sky's own horizon colour (as Lingaraj did) so the rim matches the sky behind it.
    # With trees or palms against the sky use mist_erode=5 (below): at 1 px it was too small, at 5 px it worked.
    is_geo = ng.nodes.new("ShaderNodeMath"); is_geo.operation = "LESS_THAN"; is_geo.inputs[1].default_value = 0.9995
    amt = ng.nodes.new("ShaderNodeMath"); amt.operation = "MULTIPLY"; amt.inputs[1].default_value = strength; amt.use_clamp = True
    fac = ng.nodes.new("ShaderNodeMath"); fac.operation = "MULTIPLY"
    ng.links.new(rl.outputs["Mist"], is_geo.inputs[0]); ng.links.new(rl.outputs["Mist"], amt.inputs[0])
    if mist_erode:
        # Puri 2026-11-17 ("trees are looking white"): alpha-hashed foliage averages leaf depth with the far sky, so
        # every frond took near-full haze and drew a white outline. Haze amount from the NEAREST mist within
        # `mist_erode` px (Dilate/Erode, negative size = min) fixed it at 5 px; sky detection keeps the raw mist.
        er = ng.nodes.new("CompositorNodeDilateErode"); er.inputs["Size"].default_value = -abs(int(mist_erode))
        ng.links.new(rl.outputs["Mist"], er.inputs[0]); ng.links.new(er.outputs[0], amt.inputs[0])
    ng.links.new(amt.outputs[0], fac.inputs[0]); ng.links.new(is_geo.outputs[0], fac.inputs[1])
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mi = [k for k in mix.inputs if k.enabled]
    ng.links.new(fac.outputs[0], mi[0]); ng.links.new(rl.outputs["Image"], mi[1])
    mi[2].default_value = (horizon_rgb[0], horizon_rgb[1], horizon_rgb[2], 1.0)
    res = [o for o in mix.outputs if o.enabled][0]
    ng.links.new(res, out.inputs[0])
    viewer = ng.nodes.new("CompositorNodeViewer"); ng.links.new(res, viewer.inputs[0])
    return ng


def render_2k(scene, out_pattern, samples=32, width=1440, height=2560, fps=30):
    """The settings the Lingaraj final used: 2K vertical, EEVEE 32 samples (64 looked the same at twice the time),
    motion blur OFF (with a moving camera in front of a detailed HDRI it turned trees white and drew light outlines),
    resumable (no overwrite, placeholders)."""
    zc.set_engine(scene, "EEVEE")
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, height, 100
    r.fps = fps
    r.use_motion_blur = False
    try:
        scene.eevee.taa_render_samples = samples
    except AttributeError:
        pass
    r.use_overwrite = False
    r.use_placeholder = True
    r.filepath = out_pattern
    return scene


# ---------------------------------------------------------------- dressing
def stripe_material(name, a_hex, b_hex, width=0.25):
    """Awning cloth: two-colour stripes along local X."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    band = _m(nt, "LESS_THAN", _m(nt, "FRACT", _m(nt, "DIVIDE", sep.outputs[0], 2 * width)), 0.5)
    col = _mix(nt, band, tuple(zc.hex_rgba(a_hex)), tuple(zc.hex_rgba(b_hex)))
    nt.links.new(col, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.85
    return m


FLAG_COLOURS = ("#E8231A", "#FF9F1C", "#FFD60A", "#1E9E4A", "#1F6FD1", "#E83E8C", "#FFFFFF")


def bunting(collection, p0, p1, sag=0.6, spacing=0.42, size=0.28, seed=0, wave=True, colours=FLAG_COLOURS,
            swing=0.10, period=48):
    """A sagging string of triangular paper flags between two points: one mesh, a colour per face, a Wave modifier
    swings the tips back and forth with no keys (`swing` metres at the tip, one cycle every `period` frames).
    The Lingaraj version (height 0.06, width 0.35, speed 0.06, no weights) moved only about 1 cm: a shimmer, not
    wind. Weighting the tips and a slower, wider wave gives about 10 cm (kit_selftest measures it)."""
    rnd = random.Random(seed)
    mats = [flat_material("Kit Flag %s" % hx, hx, 0.7) for hx in colours]
    bm = bmesh.new()
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    length = math.dist(p0, p1)
    n = max(2, int(length / spacing))
    dx, dy = (x1 - x0) / length, (y1 - y0) / length
    for i in range(n):
        t0, t1 = (i + 0.1) / n, (i + 0.9) / n
        pts = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4 * t * (1 - t)) for t in (t0, t1)]
        tm = (t0 + t1) / 2
        zt = z0 + (z1 - z0) * tm - sag * 4 * tm * (1 - tm) - size
        j = rnd.uniform(-0.03, 0.03)
        tip = (x0 + (x1 - x0) * tm + j * dy, y0 + (y1 - y0) * tm - j * dx, zt)
        f = bm.faces.new([bm.verts.new(pts[0]), bm.verts.new(pts[1]), bm.verts.new(tip)])
        f.material_index = i % len(mats)
    me = bpy.data.meshes.new("Kit bunting")
    bm.to_mesh(me)
    bm.free()
    weights = [1.0 if k % 3 == 2 else 0.0 for k in range(len(me.vertices))]    # tips swing, the string stays
    for mm in mats:
        me.materials.append(mm)
    ob = bpy.data.objects.new("Kit Bunting", me)
    zc.link_object(ob, collection)
    if wave:
        vg = ob.vertex_groups.new(name="tips")
        for k, wt in enumerate(weights):
            vg.add([k], wt, "REPLACE")
        sub = ob.modifiers.new("fine", "SUBSURF")    # the wave needs vertices inside each flag
        sub.subdivision_type = "SIMPLE"
        sub.levels = sub.render_levels = 2
        wv = ob.modifiers.new("wind", "WAVE")
        wv.use_normal = True
        wv.use_x, wv.use_y = True, False
        width = 1.0
        wv.height, wv.width, wv.narrowness = swing, width, 1.5   # below ~1.5 the pulse never reaches its height (minfac)
        wv.speed = 2.0 * width / period              # a cyclic wave repeats every 2 x width
        wv.start_position_x = rnd.uniform(-5, 5)
        wv.time_offset = rnd.uniform(-200, 0)
        wv.lifetime = wv.damping_time = 0.0
        wv.vertex_group = "tips"
    return ob


def wave_flag(flag, length, index=0, height=0.4, width=1.4, speed=0.15, sway=(0.28, 0.08)):
    """Make a pennant visibly wave (user, Lingaraj v3: "can we make the flag wave").

    `flag`: a mesh whose local +X runs from the pole (x = 0) to the tip (x = length), origin at the pole.
    In-plane ripple (use_normal False): a wave along the normal is invisible when the flag is seen face-on, and a few
    cm of height read as still. Weight 0 at the pole rising to 1 at the tip, Simple Subsurf for vertices, plus a
    driver swinging the whole flag round the pole. Check it with a FIXED camera over 30 frames: a moving camera hides it."""
    vg = flag.vertex_groups.new(name="flutter")
    for v in flag.data.vertices:
        vg.add([v.index], min(1.0, max(0.0, v.co.x / length) ** 1.3), "REPLACE")
    sub = flag.modifiers.new("fine", "SUBSURF")
    sub.subdivision_type = "SIMPLE"
    sub.levels = sub.render_levels = 2
    wv = flag.modifiers.new("flutter", "WAVE")
    wv.use_x, wv.use_y = True, False
    wv.use_normal = False
    wv.height, wv.width, wv.narrowness, wv.speed = height, width, 1.0, speed
    wv.start_position_x = 0.0
    wv.time_offset = -400.0 - 37.0 * index
    wv.lifetime = wv.damping_time = 0.0
    wv.vertex_group = "flutter"
    for m in flag.data.materials:
        if m is not None:
            m.use_backface_culling = False
    fc = flag.driver_add("rotation_euler", 2)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = "sin(frame*0.19+%d)*%g+sin(frame*0.53+%d)*%g" % (index, sway[0], 2 * index, sway[1])
    return flag


CLOTH_KEYS = ("sari", "dye0", "cloth", "dhoti", "shirt")


def recolour(collection, hue, keys=CLOTH_KEYS, sat=1.1):
    """Give a copied set of extras its own clothes colours: single-user copies of every material whose name contains
    one of `keys`, with a Hue/Saturation node in front of Base Color. `hue` 0-1 is a shift (0 = unchanged).
    Lingaraj v3 ("add more people"): cast sets 3-5 recoloured with hues 0.3, 0.55, 0.8 read as ~18 different people.
    Returns the number of materials made."""
    done = {}
    for o in collection.all_objects:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            m = slot.material
            if m is None or not any(k in m.name.lower() for k in keys):
                continue
            if m.name not in done:
                c = m.copy()
                c.name = m.name.split(".0")[0] + ".hue%d" % int(hue * 100)
                nt = c.node_tree
                bsdf = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
                if bsdf:
                    sock = bsdf[0].inputs["Base Color"]
                    hs = nt.nodes.new("ShaderNodeHueSaturation")
                    hs.inputs["Hue"].default_value = (0.5 + hue) % 1.0
                    hs.inputs["Saturation"].default_value = sat
                    if sock.is_linked:
                        nt.links.new(sock.links[0].from_socket, hs.inputs["Color"])
                    else:
                        hs.inputs["Color"].default_value = sock.default_value
                    nt.links.new(hs.outputs["Color"], sock)
                done[m.name] = c
            slot.material = done[m.name]
    return len(done)


# ---------------------------------------------------------------- camera
def camera_path(keys, lens=28.0, clip=(0.05, 4000.0), name="Shot Cam"):
    """One continuous camera for the whole short: keys = [(frame, (x, y, z) location, (x, y, z) look-at), ...].
    A Track To empty carries the look-at; both curves are Bezier with auto-clamped handles. Returns (cam, target).
    Never swing more than about 90 degrees between two keys, and route a turn along the horizon or the ground, not
    through the zenith: Bezier look-at curves between a high and a low target behind the camera pass through the
    sky (Lingaraj v1: half-second sky-only swings). camera_report() finds those."""
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.clip_start, data.clip_end = clip
    data.passepartout_alpha = 1.0
    cam = bpy.data.objects.new(name, data)
    zc.link_object(cam)
    bpy.context.scene.camera = cam
    tgt = zc.new_empty(name + " Target", (0, 0, 0), size=0.5)
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f, loc, at in keys:
        cam.location = loc
        cam.keyframe_insert("location", frame=f)
        tgt.location = at
        tgt.keyframe_insert("location", frame=f)
    for ob in (cam, tgt):
        for fc in zc.fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()
    return cam, tgt


def _loc_curves(ob):
    fcs = {fc.array_index: fc for fc in zc.fcurves(ob) if fc.data_path == "location"} if ob.animation_data else {}
    base = ob.location.copy()
    return lambda f: Vector([fcs[i].evaluate(f) if i in fcs else base[i] for i in range(3)])


def _track_target(cam):
    for c in cam.constraints:
        if c.type == "TRACK_TO" and c.target is not None:
            return c.target
    raise zc.ZDError("camera %s has no Track To target (build it with camera_path)" % cam.name)


def camera_report(cam, first, last, sky_deg=20.0, whip_deg=6.0, min_run=3):
    """Find the two camera faults that cost Lingaraj a version, from the keyed curves (no frame changes, ~1 s):
    sky   look direction more than `sky_deg` above the horizon (frames that may show nothing but sky);
    whip  view turning faster than `whip_deg` a frame (reads as a cut to the scorer, a smear to viewers, and was
          the only brightness-flip residue after the v3 blink fix).
    Returns {"sky": [(f0, f1, max_deg)], "whip": [(f0, f1, max_deg_per_frame)]}, runs of at least `min_run` frames."""
    cpos, tpos = _loc_curves(cam), _loc_curves(_track_target(cam))
    dirs = []
    for f in range(first, last + 1):
        d = tpos(f) - cpos(f)
        dirs.append(d.normalized() if d.length > 1e-6 else Vector((0, 1, 0)))
    pitch = [math.degrees(math.asin(max(-1.0, min(1.0, d.z)))) for d in dirs]
    turn = [0.0] + [math.degrees(dirs[i - 1].angle(dirs[i], 0.0)) for i in range(1, len(dirs))]

    def runs(vals, thr):
        out, s = [], None
        for i, v in enumerate(vals + [-1e9]):
            if v > thr and s is None:
                s = i
            elif v <= thr and s is not None:
                if i - s >= min_run:
                    out.append((first + s, first + i - 1, round(max(vals[s:i]), 1)))
                s = None
        return out
    return {"sky": runs(pitch, sky_deg), "whip": runs(turn, whip_deg)}


def clear_camera_path(cam, first, last, objects, margin=0.9, max_size=120.0, hide=None):
    """Sample the camera path every frame against object bounding boxes (plus `margin`). Objects larger than
    `max_size` on x or y (ground, courts, roads) are skipped. `hide(obj)` -> True hides that object's whole parent
    tree (small set pieces the camera may fly through); everything else is returned as blockers to re-key around."""
    bpy.context.view_layer.update()                  # new objects have a stale matrix_world until then
    cpos = _loc_curves(cam)
    pts = [cpos(f) for f in range(first, last + 1)]
    hidden, blockers = set(), []
    for o in objects:
        if o.type != "MESH" or o.hide_render:
            continue
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector([min(c[i] for c in cs) - margin for i in range(3)])
        hi = Vector([max(c[i] for c in cs) + margin for i in range(3)])
        if hi.x - lo.x > max_size or hi.y - lo.y > max_size:
            continue
        for i, p in enumerate(pts):
            if all(lo[k] <= p[k] <= hi[k] for k in range(3)):
                root = o
                while root.parent is not None:
                    root = root.parent
                if hide is not None and hide(root):
                    hidden.add(root)
                else:
                    blockers.append((o.name, first + i))
                break
    for r in hidden:
        for o in [r] + list(r.children_recursive):
            o.hide_render = o.hide_viewport = True
    return sorted(h.name for h in hidden), blockers


def aerial_clip(scene, last, share=0.25, cap=10.0, base=0.05, first=None):
    """Key the near clip per frame to `share` of the distance to the nearest mesh bounding box (max `cap`), from
    `first` (default scene start) to `last`, then back to `base`; constant interpolation.

    Why (Lingaraj v3, frames 26-28): with near clip 0.05 m, paving, lawn and a lane 3-6 cm above the ground lost the
    depth test from 150-200 m up and popped in one by one as the camera dived. Depth precision scales with the near
    clip. Only for frames where the camera is high; uses frame_set (slow with many rigs, fine for ~50 frames).
    Returns [(frame, nearest_m, clip_m)]."""
    cam = scene.camera
    cd = cam.data
    meshes = [o for o in scene.objects if o.type == "MESH"]
    first = scene.frame_start if first is None else first

    def dist(o, p):
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return Vector([max(min(c[i] for c in cs) - p[i], 0.0, p[i] - max(c[i] for c in cs)) for i in range(3)]).length
    vals = []
    for f in range(first, last + 1):
        scene.frame_set(f)
        p = cam.matrix_world.translation.copy()
        near = min(dist(o, p) for o in meshes)
        v = max(base, min(cap, share * near))
        cd.clip_start = v
        cd.keyframe_insert("clip_start", frame=f)
        vals.append((f, round(near, 2), round(v, 3)))
    cd.clip_start = base
    cd.keyframe_insert("clip_start", frame=last + 1)
    for fc in zc.fcurves(cd):
        if fc.data_path == "clip_start":
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    scene.frame_set(scene.frame_start)
    return vals


# ---------------------------------------------------------------- speed
def hide_offscreen(scene, cam, actors, first, last, margin_deg=16.0, pad=10, far=400.0, height=0.9):
    """Render-hide each actor while it is well outside the camera's view, so its rig and cloth are not evaluated.
    Lingaraj: scene sync of 13 MPFB characters was 4-8 s of every frame; this skipped half the character-frames.

    actors: [{"root": obj whose (keyed) location is the actor's position, "objs": [every object to hide],
              "ranges": [(lo, hi), ...] story frames it may be seen (None = open end), default always}]
    Uses the keyed location curves directly (no frame changes): the camera must have a Track To target
    (camera_path). Any old hide_render/hide_viewport keys on those objects are replaced by the combined state, so
    run this LAST, after every other visibility pass and before adding props parented to the actors (a later pass
    that re-keyed a character's children wiped the keys of an X mark parented to it). Returns frames skipped."""
    cpos, tpos = _loc_curves(cam), _loc_curves(_track_target(cam))
    r = scene.render
    half_w = math.atan((cam.data.sensor_width * r.resolution_x / r.resolution_y / 2.0) / cam.data.lens)
    half_h = math.atan((cam.data.sensor_width / 2.0) / cam.data.lens)
    m = math.radians(margin_deg)
    saved = 0
    for a in actors:
        apos = _loc_curves(a["root"])
        rng = a.get("ranges") or [(None, None)]
        inview = []
        for f in range(first, last + 1):
            c, t = cpos(f), tpos(f)
            v = apos(f) + Vector((0, 0, height)) - c
            if v.length < 4.0:
                inview.append(True)
                continue
            d = (t - c).normalized()
            right = d.cross(Vector((0, 0, 1)))
            right = right.normalized() if right.length > 1e-6 else Vector((1, 0, 0))
            up = right.cross(d)
            x, y, z = v.dot(right), v.dot(up), v.dot(d)
            ok = z > 0 and abs(math.atan2(x, z)) < half_w + m and abs(math.atan2(y, z)) < half_h + m
            inview.append(ok and v.length < far)
        n = last - first + 1
        vis = [False] * n
        for i, ok in enumerate(inview):
            if ok:
                for g in range(max(0, i - pad), min(n - 1, i + pad) + 1):
                    vis[g] = True
        vis = [vis[i] and any((lo is None or first + i >= lo) and (hi is None or first + i <= hi) for lo, hi in rng)
               for i in range(n)]
        objs = a["objs"]
        for o in objs:
            if o.animation_data and o.animation_data.action:
                for fc in [fc for fc in zc.fcurves(o) if fc.data_path in ("hide_render", "hide_viewport")]:
                    while fc.keyframe_points:
                        fc.keyframe_points.remove(fc.keyframe_points[0])
        prev = None
        for i in range(n):
            if vis[i] != prev:
                for o in objs:
                    o.hide_render = o.hide_viewport = not vis[i]
                    o.keyframe_insert("hide_render", frame=first + i)
                    o.keyframe_insert("hide_viewport", frame=first + i)
                prev = vis[i]
        for o in objs:
            for fc in zc.fcurves(o):
                if fc.data_path in ("hide_render", "hide_viewport"):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
        saved += vis.count(False)
    return saved


def pack_for_colab(dst):
    """Pack every image into the open file and save an uncompressed copy at `dst` (Lingaraj: 145 images, 872 MB),
    so MPFB, texture and tree folders need not be pushed. Returns (packed, unpacked_paths)."""
    bpy.ops.file.pack_all()
    packed = sum(1 for im in bpy.data.images if im.packed_file)
    left = [im.filepath for im in bpy.data.images if im.source == "FILE" and not im.packed_file and im.filepath]
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=False, copy=True)
    return packed, left


# ---- foliage (Puri short, 2026-11-17: user "trees are looking white") ------------------------------------------

def leaf_lod(obj, bark_ratio=0.10, keep=0.34, grow=1.7, seed=0, match="leaf"):
    """Lighter tree mesh that keeps leaves as WHOLE cards; returns a new mesh (obj is unchanged).

    Bark faces (material name without `match`) are decimated to `bark_ratio`. Leaf faces are split into loose
    clusters; each cluster is kept with probability `keep` and scaled by `grow` about its own centre, so the canopy
    stays full with fewer cards. A plain Decimate on the whole tree shreds the alpha leaf cards and leaves pale bare
    twigs that read as white trees from the air. Puri values: broadleaf near (0.10, 0.34, 1.7), far (0.04, 0.16, 2.3);
    multi-stem near (0.08, 0.07, 2.4), far (0.03, 0.035, 3.2)."""
    leaf_ix = [i for i, m in enumerate(obj.data.materials) if m and match in m.name.lower()]
    rnd = random.Random(seed)
    tb = obj.copy(); tb.data = obj.data.copy(); bpy.context.scene.collection.objects.link(tb)
    bm = bmesh.new(); bm.from_mesh(tb.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in leaf_ix], context="FACES")
    bm.to_mesh(tb.data); bm.free()
    mod = tb.modifiers.new("leaf_lod_dec", "DECIMATE"); mod.ratio = bark_ratio
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tb.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    tmp = tb.data
    bpy.data.objects.remove(tb, do_unlink=True); bpy.data.meshes.remove(tmp)
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in leaf_ix], context="FACES")
    bm.faces.ensure_lookup_table()
    seen, drop = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        comp, stack = [], [f]; seen.add(f.index)
        while stack:
            g = stack.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        if rnd.random() > keep:
            drop.extend(comp)
            continue
        vs = {v for g in comp for v in g.verts}
        c = sum((v.co for v in vs), Vector()) / len(vs)
        for v in vs:
            v.co = c + (v.co - c) * grow
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.from_mesh(me)                                   # appends the decimated bark
    bm.to_mesh(me); bm.free()
    return me


def leaf_tint(mat, sat=1.2, value=0.72, hue=0.53, green=(0.34, 0.58, 0.24), amount=0.75):
    """Deeper, greener leaves: HueSat + multiply toward `green` on the Base Color input (once per material).
    Kit leaf textures read pale yellow-grey from 100 m up; Puri used the defaults."""
    nt = mat.node_tree
    p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if p is None or not p.inputs["Base Color"].links or mat.get("leaf_tinted"):
        return False
    src = p.inputs["Base Color"].links[0].from_socket
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = value; hs.inputs["Hue"].default_value = hue
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = amount
    mx.inputs[7].default_value = (*green, 1)
    nt.links.new(src, hs.inputs["Color"]); nt.links.new(hs.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    mat["leaf_tinted"] = 1
    return True


def _nonzero(sock):
    dv = getattr(sock, "default_value", 0)
    return any(dv[:3]) if hasattr(dv, "__len__") else dv != 0


def crisp_foliage(mat, threshold=0.5, no_translucency=True):
    """Hard-edged alpha (Alpha -> greater than `threshold`) and no translucency on every node of `mat`, groups included
    (BlenderKit palm canopies hide both inside a group). Soft alpha fringes and back-lit translucency made Puri's palm
    fronds glow white against the sky. Returns the number of inputs changed."""
    n_changed = 0
    for n in list(mat.node_tree.nodes):
        for i in n.inputs:
            if i.name == "Alpha" and i.is_linked and not n.get("alpha_clipped"):
                g = mat.node_tree.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = threshold
                mat.node_tree.links.new(i.links[0].from_socket, g.inputs[0]); mat.node_tree.links.new(g.outputs[0], i)
                n["alpha_clipped"] = 1; n_changed += 1
            elif no_translucency and i.name.startswith("Translucency") and (i.is_linked or _nonzero(i)):
                if i.is_linked:
                    mat.node_tree.links.remove(i.links[0])
                try:
                    i.default_value = (0, 0, 0, 1)
                except (TypeError, ValueError):
                    i.default_value = 0.0
                n_changed += 1
    return n_changed
