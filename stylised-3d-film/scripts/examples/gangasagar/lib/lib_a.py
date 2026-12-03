# lib_a.py - helpers for group A (storyboard shots 1-8): mainland shore terrain, lapping water, cast crowds with
# idle mocap, collection-instanced crowd copies, low-poly distant pilgrim stand-ins, dust puffs, moving ferries.
import bpy, bmesh, math, random
from shotlib import *

IDLE = ["40_10", "18_08", "19_08", "77_02", "141_20"]
LONG = ("40_10", "18_08", "19_08", "13_28", "141_20", "79_69")
CROWD_NAMES = ["CrowdW1", "CrowdW2", "CrowdW3", "CrowdW4", "CrowdM1", "CrowdM2", "Sadhu1", "Sadhu2", "CrowdY1", "Girl"]


# ---------------------------------------------------------------- terrain
def graded(lo, hi, c, fine, coarse, grow=1.12):
    """Axis samples from lo to hi: spacing `fine` around c, growing by `grow` per step up to `coarse`."""
    out = [c]
    for sgn, lim in ((1, hi), (-1, lo)):
        p, s = c, fine
        while (p - lim) * sgn < 0:
            p += sgn * s; s = min(coarse, s * grow)
            out.append(max(lo, min(hi, p)))
    return sorted(set(round(v, 4) for v in out))


def terrain_nu(name, xs, ys, h, mat):
    nx, ny = len(xs), len(ys)
    verts = [(x, y, h(x, y)) for y in ys for x in xs]
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    o = W.from_pydata(name, verts, faces, mat)
    return o


def shore_h(edge=0.0, slope=1 / 22.0, top=1.6, noise=0.05, seed=3):
    """Mainland beach: water toward +Y, the waterline at y = edge, sand rising gently inland to `top`, then flat."""
    def h(x, y):
        d = edge - y
        base = d * slope if d < top / slope else top + (d - top / slope) * 0.004
        if d < 0:
            base = d * slope * 1.6
        return base + noise * E.fbm(x, y, 0.05, 2, seed)
    return h


def sand(name="ShoreSand", col="#cdb085", wet="#94795a", wet_z=0.08):
    return E.sand_mat(name, col, wet, wet_z)


def lap_water(f0, f1, z=0.0, amp=0.025, period=34, size=(20000, 20000), mat=None):
    """River water whose level breathes a few cm, so the line on a gentle beach laps in and out."""
    w = E.water(size=size, z=z, mat=mat)
    for f in range(f0 - 4, f1 + 6, 4):
        w.location.z = amp * math.sin(2 * math.pi * f / period)         # box mesh already sits at z
        w.keyframe_insert("location", index=2, frame=f)
    return w


# ---------------------------------------------------------------- cast crowd
def silty_water(name="SiltyWater"):
    """Muddier, less saturated river for views looking down on the water (the default reads navy from above)."""
    return E.water_mat(name, deep="#66796f", shallow="#978f6c", rough=0.2, ripple=0.3)


def crowd(spec, f0, f1, seed=1, ground=None):
    """spec: [(name, x, y, yaw[, clip[, z]])]. Each a cast copy with an idle clip at a random offset."""
    rnd = random.Random(seed)
    rigs = []
    for i, s in enumerate(spec):
        nm, x, y, yaw = s[:4]
        clip = s[4] if len(s) > 4 and s[4] else rnd.choice(IDLE)
        z = s[5] if len(s) > 5 else (ground(x, y) if ground else None)
        r = cast(nm, as_name="A%d_%s" % (i, nm))
        place(r, x, y, yaw=yaw, z=z)
        src = None
        if clip in LONG:
            lo, hi, first = RT.clip_info(clip)
            a0 = (first or lo) + 30; a1 = hi - (f1 - f0 + 1) * 4 - 8
            src = rnd.randint(a0, a1) if a1 > a0 else a0
        try:
            act(r, clip, f0, nframes=f1 - f0 + 1, src=src)
        except Exception as e:
            print("ACT FAIL", nm, clip, e); act(r, "77_02", f0, nframes=f1 - f0 + 1)
        ground_fix(r, f0, f1, samples=4)
        park(r)
        rigs.append(r)
    return rigs


def walker(nm, pts, f0, f1, seed=0, z_fn=None, as_name=None, clip="02_01"):
    """Walk along pts for the whole shot (chains the 2.9 s walk if the shot is longer)."""
    r = cast(nm, as_name=as_name)
    n = f1 - f0 + 1
    rnd = random.Random(seed)
    lo, hi, first = RT.clip_info(clip)
    s0 = (first or lo) + 30 + rnd.randint(0, 60)
    got = 0
    while got < n:
        a, k = act(r, clip, f0 + got, nframes=n - got, src=s0, append=got > 0)
        got += max(1, k); s0 = (first or lo) + 30
    walk_path(r, pts, f0, f1, z_fn=z_fn)
    ground_fix(r, f0, f1, samples=5)
    park(r)
    return r


_PARKED = []


def lowest(rig):
    """Lowest point of the character's evaluated meshes, relative to the rig origin."""
    dg = bpy.context.evaluated_depsgraph_get(); m = 9.0
    for b in [c for c in rig.children if c.type == "MESH"]:
        ev = b.evaluated_get(dg); me = ev.to_mesh()
        if len(me.vertices):
            mw = b.matrix_world
            m = min(m, min((mw @ v.co).z for v in me.vertices))
        ev.to_mesh_clear()
    return m - rig.matrix_world.translation.z


def ground_fix(rig, f0, f1, per_frame=False, step=2, samples=7):
    """The CMU retarget leaves feet ~5-12 cm above the rig origin (measured 2026-12-01 on Raju, Meera, crowd: standing
    +0.09..0.12, walking contact +0.05..0.08). Push the character down so the lowest vertex sits on its origin
    surface: one offset (minimum over sampled frames) or, per_frame, a keyed delta every `step` frames."""
    sc = bpy.context.scene
    for c in rig.users_collection:
        c.hide_viewport = False
    rig.delta_location = (0, 0, 0)
    if per_frame:
        for f in list(range(f0, f1 + 1, step)) + [f1]:
            sc.frame_set(f); d = lowest(rig)
            rig.delta_location = (0, 0, -d); rig.keyframe_insert("delta_location", index=2, frame=f)
    else:
        lows = []
        for k in range(samples):
            sc.frame_set(int(f0 + (f1 - f0) * k / max(1, samples - 1))); lows.append(lowest(rig))
        rig.delta_location = (0, 0, -min(lows))
    sc.frame_set(f0)


def park(rig):
    """Hide a baked rig from the viewport depsgraph so later bakes (one frame_set per source frame) stay fast.
    Call unpark() before rendering or instancing."""
    for c in rig.users_collection:
        c.hide_viewport = True; _PARKED.append(c)


def unpark():
    for c in _PARKED:
        c.hide_viewport = False
    _PARKED.clear()


def lighten(rig, level=0):
    """Drop subdivision on a distant cast copy (render cost)."""
    for c in rig.children:
        for m in c.modifiers:
            if m.type == "SUBSURF":
                m.levels = level; m.render_levels = level


def instance_rig(rig, places, z_fn=None):
    unpark()
    """Collection-instance an animated cast copy at more places: [(x, y, yaw_deg)]. Instances replay the same motion,
    so keep them far apart and turned differently."""
    coll = rig.users_collection[0]
    base = rig.location.copy()
    coll.instance_offset = base
    out = []
    for i, (x, y, yaw) in enumerate(places):
        e = bpy.data.objects.new(rig.name + "_inst%d" % i, None); e.instance_type = "COLLECTION"; e.instance_collection = coll
        bpy.context.scene.collection.objects.link(e)
        z = z_fn(x, y) if z_fn else base.z
        e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(yaw))
        out.append(e)
    return out


# ---------------------------------------------------------------- distant pilgrim stand-ins
PAL = {"green": "#3f8a4c", "magenta": "#b8457e", "yellow": "#d8b24c", "blue": "#3d6fbe", "red": "#b33a32", "saffron": "#de8a3c",
       "white": "#e9e6dc", "teal": "#4c9f96", "pink": "#dc84a8", "skin": "#8c5b3e", "hair": "#221d1a", "grey": "#b9b5ac",
       "jeans": "#4d607c", "orange": "#e07a2e"}
LOOKS = [("green", "yellow", "hair"), ("magenta", "green", "hair"), ("yellow", "red", "grey"), ("blue", "orange", "hair"),
         ("white", "white", "hair"), ("saffron", "skin", "grey"), ("white", "skin", "grey"), ("jeans", "teal", "hair"),
         ("red", "red", "hair"), ("saffron", "saffron", "saffron"), ("pink", "pink", "hair"), ("white", "red", "grey")]


def _frustum(bm, M, c, r0, r1, z0, z1, seg=8, mi=0, sx=1.0):
    v0 = [bm.verts.new(M @ Vector((c[0] + r0 * math.cos(2 * math.pi * k / seg), c[1] + r0 * sx * math.sin(2 * math.pi * k / seg), z0))) for k in range(seg)]
    v1 = [bm.verts.new(M @ Vector((c[0] + r1 * math.cos(2 * math.pi * k / seg), c[1] + r1 * sx * math.sin(2 * math.pi * k / seg), z1))) for k in range(seg)]
    fs = [bm.faces.new((v0[k], v0[(k + 1) % seg], v1[(k + 1) % seg], v1[k])) for k in range(seg)]
    fs.append(bm.faces.new(list(reversed(v0)))); fs.append(bm.faces.new(v1))
    for f in fs:
        f.material_index = mi


def _ball(bm, M, c, r, mi, sz=1.0, seg=8, rings=5):
    """UV sphere made vertex by vertex (bmesh operators are O(mesh) per call, far too slow for thousands of figures)."""
    top = bm.verts.new(M @ Vector((c[0], c[1], c[2] + r * sz))); bot = bm.verts.new(M @ Vector((c[0], c[1], c[2] - r * sz)))
    rows = []
    for j in range(1, rings):
        th = math.pi * j / rings
        rows.append([bm.verts.new(M @ Vector((c[0] + r * math.sin(th) * math.cos(2 * math.pi * k / seg),
                                               c[1] + r * math.sin(th) * math.sin(2 * math.pi * k / seg), c[2] + r * sz * math.cos(th))))
                     for k in range(seg)])
    fs = [bm.faces.new((top, rows[0][(k + 1) % seg], rows[0][k])) for k in range(seg)]
    for a_, b_ in zip(rows, rows[1:]):
        fs += [bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k])) for k in range(seg)]
    fs += [bm.faces.new((bot, rows[-1][k], rows[-1][(k + 1) % seg])) for k in range(seg)]
    for f in fs:
        f.material_index = mi
        f.smooth = True


def _figure(bm, x, y, z, yaw, H, look, mids, arm_swing=0.0):
    low, top, hair = look
    s = H / 1.6
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    _frustum(bm, M, (0, 0), 0.19 * s, 0.15 * s, 0, 0.86 * s, mi=mids[low], sx=0.75)
    _frustum(bm, M, (0, 0), 0.15 * s, 0.19 * s, 0.86 * s, 1.30 * s, mi=mids[top], sx=0.7)
    _ball(bm, M, (0, 0, 1.33 * s), 0.17 * s, mids[top], sz=0.35)
    _ball(bm, M, (0, 0, 1.46 * s), 0.105 * s, mids["skin"])
    _ball(bm, M, (0, 0.02 * s, 1.50 * s), 0.11 * s, mids[hair], sz=0.8)
    for sd in (-1, 1):
        _frustum(bm, M, (sd * 0.215 * s, arm_swing * sd * 0.05), 0.05 * s, 0.04 * s, 0.80 * s, 1.30 * s, seg=6,
                 mi=mids["skin" if top in ("skin",) else top])


def standins(name, figs, seed=0):
    """figs: [(x, y, z, yaw)] -> ONE mesh of low-poly pilgrims in the crowd-variant colours (for > 50 m from camera)."""
    rnd = random.Random(seed)
    keys = list(PAL)
    mids = {k: i for i, k in enumerate(keys)}
    bm = bmesh.new()
    for (x, y, z, yaw) in figs:
        H = rnd.choice((1.5, 1.55, 1.6, 1.65, 1.7, 1.15, 1.6))
        _figure(bm, x, y, z, yaw, H, rnd.choice(LOOKS), mids, arm_swing=rnd.uniform(-1, 1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for k in keys:
        me.materials.append(W.mat("SI_" + k, PAL[k], rough=0.75, vary=0.0))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def scatter(area, n, seed, z_fn, avoid=None, yaw=None):
    """n figure spots in area (x0, x1, y0, y1) -> [(x, y, z, yaw)]."""
    rnd = random.Random(seed)
    out = []
    x0, x1, y0, y1 = area
    tries = 0
    while len(out) < n and tries < n * 20:
        tries += 1
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if avoid and avoid(x, y):
            continue
        yw = yaw(x, y) if callable(yaw) else (yaw if yaw is not None else rnd.uniform(0, 360))
        out.append((x, y, z_fn(x, y), yw))
    return out


# ---------------------------------------------------------------- effects
def dust_mat():
    m = bpy.data.materials.get("Dust")
    if m:
        return m
    m = bpy.data.materials.new("Dust"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = W.srgb("#c8b08a"); b.inputs["Roughness"].default_value = 1.0
    b.inputs["Alpha"].default_value = 0.6
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def dust(emitter_obj, f0, f1, rate=900, size=0.22, speed=(1.2, 1.0), life=26, name="Dust"):
    """Soft tan dust puffs (tyres skidding on a sandy road)."""
    ps = emitter_obj.modifiers.new(name, "PARTICLE_SYSTEM").particle_system; st = ps.settings
    st.count = max(1, int(rate * (f1 - f0) / FPS)); st.frame_start = f0; st.frame_end = f1; st.lifetime = life; st.lifetime_random = 0.5
    st.normal_factor = speed[0]; st.factor_random = speed[1]; st.effector_weights.gravity = 0.0
    st.damping = 0.08; st.particle_size = size; st.size_random = 0.7
    puff = bpy.data.objects.get("_puff") or W.sphere("_puff", (0, 0, -500), (1, 1, 0.8), dust_mat(), seg=12, rings=8)
    st.render_type = "OBJECT"; st.instance_object = puff; st.use_rotations = True; st.rotation_factor_random = 1.0
    emitter_obj.show_instancer_for_render = False
    return ps


# ---------------------------------------------------------------- boats
def ferry(variant, p0, p1, f0, f1, yaw=None, wake_len=60.0, z=0.0, seed=0, aerial=False):
    """A launch steaming from p0 to p1 over the shot, with rocking, wake, spinning prop."""
    nm = {0: "P_Launch", 1: "P_Launch_v1", 2: "P_Launch_v2"}[variant]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    yw = yaw if yaw is not None else math.degrees(math.atan2(-dx, dy))       # front = +Y
    root, parts = prop("boats", nm, (p0[0], p0[1], z), yaw=yw)
    rr = random.Random(seed)
    ph = rr.uniform(0, 6)
    for f in range(f0, f1 + 1, 6):
        t = (f - f0) / max(1, f1 - f0)
        key(root, f, loc=(p0[0] + dx * t, p0[1] + dy * t, z + 0.05 * math.sin(f * 0.3 + ph)),
            rot=(0.8 * math.sin(f * 0.22 + ph), 1.2 * math.sin(f * 0.17 + ph), yw))
    linear(root)
    for k, o in parts.items():
        if k.endswith("prop"):
            o.rotation_euler = (0, 0, 0); o.keyframe_insert("rotation_euler", frame=f0)
            o.rotation_euler = (0, math.radians(360 * 6 * (f1 - f0) / FPS), 0); o.keyframe_insert("rotation_euler", frame=f1); linear(o)
    if aerial:
        aerial_wake(root, length=wake_len, width=6.0, y0=-12.0, name="AWake_%s_%d" % (nm, seed))
    else:
        wake(root, length=wake_len, width=6.0, y0=-12.0, name="Wake_%s_%d" % (nm, seed))
    return root, parts


# ---------------------------------------------------------------- the mainland ghat (shots 3, 5, 7)
def mainland(f0, f1, far_y=4800.0, fine=0.4, boats=True, dress=True):
    unpark()
    """Mainland beach at the Kachuberia side: waterline y = 0 (river toward +Y), sand rising inland, stalls, flags, palms,
    a far low-poly crowd, the island a thin line at far_y, ferries crossing far out. Returns the height function."""
    h = shore_h(edge=0.0)
    terrain_nu("Shore", graded(-900, 900, 0, fine, 30), graded(-700, 120, -2, fine, 30), h, sand())
    lap_water(f0, f1, mat=silty_water())
    E.far_island(y=far_y, width=12000, trees=1400)
    E.clouds(base_dir=0.0, center=(0, 1500))
    E.clouds(n=8, seed=9, base_dir=180.0, dist=(1500, 3000))
    if dress:
        for k, (x, y) in enumerate([(-4.0, -15), (3.5, -18), (8.0, -14), (-9.0, -17), (13, -21), (-15, -23), (19, -16), (-22, -19)]):
            prop("mela", "P_FlagPole", (x, y, h(x, y)), yaw=150 + 17 * k)
        for k, (x, y) in enumerate([(-7, -27), (-3.2, -28), (0.6, -27.5), (4.4, -28), (8.2, -27.6), (-11, -27.8)]):
            inst("mela", "P_Stall", (x, y, h(x, y)), yaw=0 if k % 2 else 4)
        for k, (x, y) in enumerate([(-12, -34), (10, -37), (-21, -40), (18, -42), (-5, -46), (29, -36), (-31, -33), (40, -44), (-44, -41)]):
            inst("mela", "P_Palm" if k % 2 else "P_Casuarina", (x, y, h(x, y) - 0.05), yaw=k * 50)
        for k, (x, y) in enumerate([(-36, -24), (34, -26), (-60, -30), (58, -28)]):
            inst("mela", "P_Tent_shamiana", (x, y, h(x, y)), yaw=k * 11)
        back = scatter((-90, 90, -70, -20), 900, 5, h, avoid=lambda x, y: abs(x) < 16 and y > -32)
        standins("BackPilgrims", back, seed=2)
        side = scatter((-320, 320, -24, 3), 1800, 6, h, avoid=lambda x, y: abs(x) < 34)
        standins("ShorePilgrims", side, seed=3)
    if boats:
        ferry(0, (-260, 520), (-170, 640), f0, f1, seed=1, wake_len=70)
        ferry(1, (210, 900), (120, 820), f0, f1, seed=2, wake_len=70)
        ferry(2, (-40, 1500), (40, 1580), f0, f1, seed=3, wake_len=80)
        for k, (x, y, yw) in enumerate([(-60, 140, 30), (75, 210, -50), (25, 380, 80)]):
            r, p = prop("boats", "P_CountryBoat", (x, y, 0), yaw=yw)
            for f in range(f0, f1 + 1, 8):
                key(r, f, loc=(x + 0.04 * (f - f0) * math.sin(math.radians(-yw)), y + 0.04 * (f - f0) * math.cos(math.radians(yw)),
                               0.03 * math.sin(f * 0.25 + k)), rot=(1.5 * math.sin(f * 0.2 + k), 2.0 * math.sin(f * 0.15 + k), yw))
    return h


def freeze_after(rig, fH):
    """Hold the baked pose of frame fH for every later frame (the character stops)."""
    act_ = rig.animation_data.action
    for fc in RT._fcurves(act_):
        v = fc.evaluate(fH)
        for k in fc.keyframe_points:
            if k.co.x > fH:
                k.co.y = v; k.handle_left.y = v; k.handle_right.y = v
        fc.update()


def foam_strip(water_obj, y0, y1, x0=-400, x1=400, name="Foam", scale=3.0, speed=0.02):
    """Lacy white foam on the water surface in the shallow band y0..y1 (thins out toward y1); rides with the water."""
    o = W.from_pydata(name, [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], None)
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.92, 0.93, 0.9, 1); b.inputs["Roughness"].default_value = 0.55
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 5.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    d = nz.inputs["W"].driver_add("default_value"); d.driver.expression = "frame * %f" % speed
    fade = N.new("ShaderNodeMapRange"); fade.inputs["From Min"].default_value = y0; fade.inputs["From Max"].default_value = y1
    fade.inputs["To Min"].default_value = 0.56; fade.inputs["To Max"].default_value = 0.74
    L.new(sep.outputs[1], fade.inputs["Value"])
    gt = N.new("ShaderNodeMath"); gt.operation = "LESS_THAN"; L.new(fade.outputs[0], gt.inputs[1]); L.new(nz.outputs["Fac"], gt.inputs[0])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L.new(gt.outputs[0], inv.inputs[1])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(inv.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    o.data.materials.append(m)
    o.parent = water_obj; o.location = (0, 0, water_obj.get("tide_z", 0.0) + 0.002)   # box mesh top = tide_z
    return o


def render(opts, look_haze=0.3):
    import shotlib as _SL
    unpark()
    _SL.render(opts, look_haze=look_haze)


def family_crowd(h, f0, f1, seed=7, n_scale=1.0):
    """Pilgrims round Meera and Raju at the water's edge (shots 3, 7): 12 baked cast copies + collection instances,
    keeping a clear space round the family at (0, -1.2)."""
    rnd = random.Random(seed)
    bathers = crowd([("CrowdW1", 2.4, 1.0, 170, "02_06"), ("CrowdM1", -3.0, 1.8, 195, "02_06"), ("Sadhu1", 5.2, 2.6, 160, "02_06"),
                     ("CrowdW3", -5.6, 0.4, 185, "02_06")], f0, f1, seed=seed + 1, ground=h)
    idlers = crowd([("CrowdW2", 3.0, -1.4, 200), ("CrowdM2", -2.4, -2.6, 170), ("Girl", 1.9, -2.6, 150, "79_69"),
                    ("CrowdW4", -4.4, -3.4, 210), ("Sadhu2", 6.4, -3.8, 190), ("CrowdY1", -7.5, -2.0, 160)], f0, f1, seed=seed + 2, ground=h)
    walkers = [walker("CrowdW3", [(-6, -6.5), (2, -6.2)], f0, f1, seed=5, z_fn=h, as_name="Wk1"),
               walker("CrowdM2", [(7, -8.5), (-1, -8.2)], f0, f1, seed=6, z_fn=h, as_name="Wk2")]
    for r in bathers + idlers + walkers:
        lighten(r)
    taken = [(r.location.x, r.location.y) for r in bathers + idlers + walkers] + [(0, -1.2)]

    def spots(n, area):
        out = []
        for _ in range(4000):
            if len(out) >= n:
                break
            x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
            if abs(x) < 1.6 and y > -4.5:
                continue
            if all((x - a) ** 2 + (y - b) ** 2 > 1.9 for a, b in taken):
                out.append((x, y)); taken.append((x, y))
        return out
    k = lambda n: max(1, int(n * n_scale))
    for r in bathers:
        instance_rig(r, [(x, y, rnd.uniform(140, 220)) for x, y in spots(k(8), (-16, 16, 0.3, 6))], z_fn=h)
    for r in idlers:
        instance_rig(r, [(x, y, rnd.uniform(0, 360)) for x, y in spots(k(11), (-18, 18, -20, 0))], z_fn=h)
    for r in walkers:
        instance_rig(r, [(x, y, 0) for x, y in spots(k(6), (-14, 14, -22, -3))], z_fn=h)
    return bathers + idlers + walkers


def blend_clips(rig, f0, f1, clip_a, src_a, clip_b, src_b, fa, fb):
    """Bake clip_a then clip_b over f0..f1 and cross-fade a -> b between frames fa and fb (e.g. walk -> stand still)."""
    act(rig, clip_a, f0, nframes=f1 - f0 + 1, src=src_a)
    A_ = {(fc.data_path, fc.array_index): fc for fc in RT._fcurves(rig.animation_data.action)}
    keepA = rig.animation_data.action
    keepA.use_fake_user = True
    act(rig, clip_b, f0, nframes=f1 - f0 + 1, src=src_b)
    for fc in RT._fcurves(rig.animation_data.action):
        fa_c = A_.get((fc.data_path, fc.array_index))
        if fa_c is None:
            continue
        for k in fc.keyframe_points:
            f = k.co.x
            w = 0.0 if f <= fa else 1.0 if f >= fb else (f - fa) / (fb - fa)
            w = w * w * (3 - 2 * w)
            v = fa_c.evaluate(f) * (1 - w) + k.co.y * w
            k.co.y = v; k.handle_left.y = v; k.handle_right.y = v
        fc.update()
    keep_head_scale(rig)


def shallow_water(name="ShallowWater", alpha=0.62):
    """Silty water you can see a few cm into (feet and wet sand show through, tinted), for close shots at the edge."""
    m = E.water_mat(name, deep="#5f7670", shallow="#8f8a6a", rough=0.08, ripple=0.4, speed=0.06)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = alpha; mr.inputs["To Max"].default_value = 1.0
    L.new(lw.outputs["Facing"], mr.inputs["Value"]); L.new(mr.outputs[0], b.inputs["Alpha"])
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    return m


def aerial_wake(parent, length=90.0, width=7.0, y0=-12.0, name="AWake", z=0.04):
    """Soft V wake that still reads from hundreds of metres up (the shotlib wake's fine noise vanishes from the air):
    two white arms plus a churned centre line behind the stern, fading with distance."""
    verts = [(-width * 0.5, y0, z), (width * 0.5, y0, z), (width * 3.2, y0 - length, z), (-width * 3.2, y0 - length, z)]
    o = W.from_pydata(name, verts, [(0, 1, 2, 3)], None)
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.93, 0.95, 0.95, 1); b.inputs["Roughness"].default_value = 0.6
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    ax = N.new("ShaderNodeMath"); ax.operation = "SUBTRACT"; ax.inputs[1].default_value = 0.5; L.new(sep.outputs[0], ax.inputs[0])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(ax.outputs[0], ab.inputs[0])
    arm = N.new("ShaderNodeMapRange"); arm.inputs["From Min"].default_value = 0.30; arm.inputs["From Max"].default_value = 0.47
    L.new(ab.outputs[0], arm.inputs["Value"])
    arm2 = N.new("ShaderNodeMath"); arm2.operation = "SUBTRACT"; arm2.inputs[0].default_value = 1.0
    cen = N.new("ShaderNodeMapRange"); cen.inputs["From Min"].default_value = 0.10; cen.inputs["From Max"].default_value = 0.0
    cen.inputs["To Max"].default_value = 0.8; L.new(ab.outputs[0], cen.inputs["Value"])
    # arms: peak near |x-.5| = .44, i.e. arm * (1 - arm) shape
    pk = N.new("ShaderNodeMath"); pk.operation = "MULTIPLY"; L.new(arm.outputs[0], pk.inputs[0]); L.new(arm.outputs[0], arm2.inputs[1])
    L.new(arm2.outputs[0], pk.inputs[1])
    pk4 = N.new("ShaderNodeMath"); pk4.operation = "MULTIPLY"; pk4.inputs[1].default_value = 3.6; L.new(pk.outputs[0], pk4.inputs[0])
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L.new(pk4.outputs[0], mx.inputs[0]); L.new(cen.outputs[0], mx.inputs[1])
    fd = N.new("ShaderNodeMath"); fd.operation = "POWER"; fd.inputs[1].default_value = 1.6; L.new(sep.outputs[1], fd.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    a1 = N.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; L.new(mx.outputs[0], a1.inputs[0]); L.new(fd.outputs[0], a1.inputs[1])
    a2 = N.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; L.new(a1.outputs[0], a2.inputs[0]); L.new(nz.outputs["Fac"], a2.inputs[1])
    a3 = N.new("ShaderNodeMath"); a3.operation = "MULTIPLY"; a3.inputs[1].default_value = 1.7; a3.use_clamp = True
    L.new(a2.outputs[0], a3.inputs[0]); L.new(a3.outputs[0], b.inputs["Alpha"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    o.data.materials.append(m)
    o.parent = parent
    return o
