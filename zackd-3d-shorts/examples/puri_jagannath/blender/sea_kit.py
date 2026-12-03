"""Puri's sea: the Bay of Bengal ~0.9 km south of the temple, with the rolling breakers Puri beach is known for.

- One water shader (Bay of Bengal blue-green offshore, sandy green in the surf zone, sky reflections, whitecaps,
  breaker crest lines + whitewater rolling to the shore, swash foam) used by:
  * S Sea Near: an FFT ocean (JONSWAP swell + wind chop) + GN "Surf" that lifts breaker crests and runs the swash up
    the beach, for close / low shots;
  * S Sea Far: a flat plane to the horizon with the same shader (bump waves), for aerials; cut out where the near
    ocean lies so the two never fight.
- Beach: golden sand on a gentle slope (1:40) with a wet, glossy band where the swash reaches.
- Odia fishing boats (BlenderKit 'Vanji') drawn up on the sand.
Shore line: y = SHORE_Y at water level SEA_Z. Waves travel north (toward +y). MINE: all wave numbers, tuned by eye.
"""
import math, os, random
import bpy, bmesh
from mathutils import Vector
import world_kit as wk

BK = os.path.expanduser("~/puri-jagannath-short/bk/blend")
SEA_Z = -1.5
SHORE_Y = -920.0            # where the still water meets the sand
BEACH_TOP = -860.0          # sand starts (z 0) here; slope 1:40 down to the water
SLOPE = 1.5 / (SHORE_Y - BEACH_TOP) * -1.0   # dz/dy  (z = (y - BEACH_TOP) * SLOPE ... negative y -> lower)
WAVE_L = 42.0               # breaker spacing (m)
WAVE_V = 0.19               # breaker speed (m / frame) ~ 5.7 m/s
SURF_W = 210.0              # width of the surf zone offshore of the shore line
NEAR = dict(x0=-900.0, x1=500.0, y0=-2300.0, y1=SHORE_Y + 30.0)     # FFT ocean footprint


def beach_z(y):
    return (y - BEACH_TOP) * (1.5 / (BEACH_TOP - SHORE_Y)) if y < BEACH_TOP else 0.0


# ------------------------------------------------------------------ shared surf function (shader side)
def _surf_nodes(nt, P_out, frame_out):
    """Return (crest, whitewater, swash, d) sockets from world position + frame, matching the GN geometry."""
    N, L = nt.nodes, nt.links
    def m(op, a, b=None, c=None, clamp=False):
        if op == "SMOOTHSTEP":
            r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.clamp = True
            r.inputs["From Min"].default_value = a; r.inputs["From Max"].default_value = b
            if isinstance(c, (int, float)): r.inputs["Value"].default_value = c
            else: L.new(c, r.inputs["Value"])
            return r.outputs["Result"]
        n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(P_out, sep.inputs[0])
    x, y = sep.outputs["X"], sep.outputs["Y"]
    d = m("SUBTRACT", y, SHORE_Y)                                   # < 0 offshore
    wob = N.new("ShaderNodeTexNoise"); wob.inputs["Scale"].default_value = 0.012; wob.inputs["Detail"].default_value = 2
    L.new(P_out, wob.inputs["Vector"])
    dw = m("ADD", d, m("MULTIPLY", m("SUBTRACT", wob.outputs["Fac"], 0.5), 18.0))   # wavy crests along the shore
    ph = m("FRACT", m("DIVIDE", m("SUBTRACT", dw, m("MULTIPLY", frame_out, WAVE_V)), WAVE_L))   # 0..1, crest at 1
    zone = m("MULTIPLY", m("SMOOTHSTEP", -SURF_W, -SURF_W + 60.0, d), m("SUBTRACT", 1.0, m("SMOOTHSTEP", -6.0, 4.0, d)))
    crest = m("MULTIPLY", m("SMOOTHSTEP", 0.905, 0.975, ph), zone)          # the lip
    broke = m("SMOOTHSTEP", -125.0, -85.0, d)                                 # waves have broken shoreward of here
    face = m("MULTIPLY", m("SMOOTHSTEP", 0.93, 1.0, ph), broke)               # tumbling white on the face once broken
    trail = m("MULTIPLY", m("MULTIPLY", m("SMOOTHSTEP", 0.45, 0.9, ph), 0.45), broke)   # foam left behind the bore
    white = m("MULTIPLY", m("MAXIMUM", face, trail), zone)
    swash = m("SUBTRACT", 1.0, m("SMOOTHSTEP", -22.0, 6.0, d))
    swash = m("MULTIPLY", m("SMOOTHSTEP", -40.0, -14.0, d), swash)
    return crest, white, swash, d


def water_material():
    m = bpy.data.materials.get("S Bay of Bengal")
    if m:
        return m
    m = bpy.data.materials.new("S Bay of Bengal")
    m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Specular IOR Level"].default_value = 0.65
    geo = N.new("ShaderNodeNewGeometry")
    fr = N.new("ShaderNodeValue"); fr.label = "frame"
    fr.outputs[0].driver_add("default_value").driver.expression = "frame"
    crest, white, swash, d = _surf_nodes(nt, geo.outputs["Position"], fr.outputs[0])
    def mth(op, a, bb=None, clamp=False):
        n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, bb)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    # body colour: deep blue-green offshore -> green-sandy turbid surf zone; brighter on wave faces seen side-on
    near = N.new("ShaderNodeMapRange"); near.inputs["From Min"].default_value = -260.0; near.inputs["From Max"].default_value = -20.0
    L.new(d, near.inputs["Value"])
    deep = N.new("ShaderNodeMix"); deep.data_type = "RGBA"
    L.new(near.outputs["Result"], deep.inputs[0])
    deep.inputs[6].default_value = (0.005, 0.026, 0.046, 1)          # Bay of Bengal offshore: deep blue-green
    deep.inputs[7].default_value = (0.040, 0.070, 0.055, 1)          # surf zone: sand-stirred green-grey
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.6
    face = N.new("ShaderNodeMix"); face.data_type = "RGBA"
    L.new(lw.outputs["Facing"], face.inputs[0]); L.new(deep.outputs[2], face.inputs[6])
    face.inputs[7].default_value = (0.022, 0.085, 0.080, 1)
    # whitecaps from the FFT foam layers (near ocean only; 0 elsewhere)
    fa = N.new("ShaderNodeAttribute"); fa.attribute_type = "GEOMETRY"; fa.attribute_name = "foam"
    fb = N.new("ShaderNodeAttribute"); fb.attribute_type = "GEOMETRY"; fb.attribute_name = "foam2"
    cap = mth("MAXIMUM", fa.outputs["Fac"], fb.outputs["Fac"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 14
    nz.inputs["Roughness"].default_value = 0.7
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    fine = N.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 2.4; fine.inputs["Detail"].default_value = 10
    L.new(geo.outputs["Position"], fine.inputs["Vector"])
    capm = mth("MULTIPLY", mth("SUBTRACT", cap, 0.45), 2.2, clamp=True)
    # surf foam: crests solid, whitewater broken by noise, swash lace
    warp = N.new("ShaderNodeTexNoise"); warp.inputs["Scale"].default_value = 0.5; warp.inputs["Detail"].default_value = 4
    L.new(geo.outputs["Position"], warp.inputs["Vector"])
    wv = N.new("ShaderNodeVectorMath"); wv.operation = "MULTIPLY_ADD"
    L.new(warp.outputs["Color"], wv.inputs[0]); wv.inputs[1].default_value = (3.0, 3.0, 3.0); L.new(geo.outputs["Position"], wv.inputs[2])
    streak = N.new("ShaderNodeTexVoronoi"); streak.feature = "DISTANCE_TO_EDGE"; streak.inputs["Scale"].default_value = 1.3
    L.new(wv.outputs[0], streak.inputs["Vector"])
    lacey = mth("MULTIPLY", mth("SUBTRACT", 1.0, mth("MULTIPLY", streak.outputs["Distance"], 9.0), clamp=True),
                mth("MULTIPLY", mth("SUBTRACT", nz.outputs["Fac"], 0.35), 3.0, clamp=True))
    ww = mth("MULTIPLY", white, mth("MAXIMUM", mth("MULTIPLY", mth("SUBTRACT", nz.outputs["Fac"], 0.32), 3.2, clamp=True), lacey))
    lace = mth("MULTIPLY", swash, mth("MULTIPLY", mth("SUBTRACT", fine.outputs["Fac"], 0.42), 4.0, clamp=True))
    foam = mth("MAXIMUM", mth("MAXIMUM", crest, ww), mth("MAXIMUM", lace, capm))
    foam = mth("MINIMUM", foam, 1.0)
    fm = N.new("ShaderNodeMix"); fm.data_type = "RGBA"
    L.new(foam, fm.inputs[0]); L.new(face.outputs[2], fm.inputs[6]); fm.inputs[7].default_value = (0.86, 0.88, 0.86, 1)
    L.new(fm.outputs[2], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.03; rr.inputs["To Max"].default_value = 0.85
    L.new(foam, rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    # small-scale ripples (bump), weaker under foam
    rip = N.new("ShaderNodeTexNoise"); rip.inputs["Scale"].default_value = 1.6; rip.inputs["Detail"].default_value = 9
    rip.noise_dimensions = "4D"
    rip.inputs["W"].default_value = 0.0
    rip.inputs["W"].driver_add("default_value").driver.expression = "frame*0.02"
    L.new(geo.outputs["Position"], rip.inputs["Vector"])
    big = N.new("ShaderNodeTexWave"); big.wave_type = "BANDS"; big.bands_direction = "Y"
    big.inputs["Scale"].default_value = 0.035; big.inputs["Distortion"].default_value = 6.0; big.inputs["Detail"].default_value = 3
    big.inputs["Phase Offset"].driver_add("default_value").driver.expression = "-frame*0.03"
    L.new(geo.outputs["Position"], big.inputs["Vector"])
    h = mth("ADD", rip.outputs["Fac"], mth("MULTIPLY", big.outputs["Fac"], 0.8))
    bump = N.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.4
    L.new(mth("SUBTRACT", 0.35, mth("MULTIPLY", foam, 0.3)), bump.inputs["Strength"])
    L.new(h, bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def far_material():
    """The water shader with a cut-out where the near FFT ocean lies (dithered alpha)."""
    base = water_material()
    m = base.copy(); m.name = "S Bay of Bengal Far"
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    nt = m.node_tree; N, L = nt.nodes, nt.links
    b = [n for n in N if n.type == "BSDF_PRINCIPLED"][0]
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    def inside(sock, lo, hi):
        a = N.new("ShaderNodeMath"); a.operation = "GREATER_THAN"; L.new(sock, a.inputs[0]); a.inputs[1].default_value = lo
        c = N.new("ShaderNodeMath"); c.operation = "LESS_THAN"; L.new(sock, c.inputs[0]); c.inputs[1].default_value = hi
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(a.outputs[0], mm.inputs[0]); L.new(c.outputs[0], mm.inputs[1])
        return mm.outputs[0]
    ix = inside(sep.outputs["X"], NEAR["x0"] + 25, NEAR["x1"] - 25)
    iy = inside(sep.outputs["Y"], NEAR["y0"] + 25, NEAR["y1"] + 100)
    both = N.new("ShaderNodeMath"); both.operation = "MULTIPLY"; L.new(ix, both.inputs[0]); L.new(iy, both.inputs[1])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L.new(both.outputs[0], inv.inputs[1])
    near_on = N.new("ShaderNodeValue"); near_on.label = "near_on"; near_on.name = "near_on"; near_on.outputs[0].default_value = 1.0
    hole = N.new("ShaderNodeMath"); hole.operation = "MULTIPLY"; L.new(both.outputs[0], hole.inputs[0]); L.new(near_on.outputs[0], hole.inputs[1])
    alpha = N.new("ShaderNodeMath"); alpha.operation = "SUBTRACT"; alpha.inputs[0].default_value = 1.0; L.new(hole.outputs[0], alpha.inputs[1])
    L.new(alpha.outputs[0], b.inputs["Alpha"])
    return m


def surf_gn():
    """After the Ocean modifier: breaker crests (steep shoreward face) lifted inside the surf zone, swash run-up at the
    shore, and the water dives under the sand landward of the swash."""
    g = bpy.data.node_groups.new("Surf GN", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = g.nodes, g.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    def m(op, a, b=None, c=None):
        if op == "SMOOTHSTEP":
            r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.clamp = True
            r.inputs["From Min"].default_value = a; r.inputs["From Max"].default_value = b
            if isinstance(c, (int, float)): r.inputs["Value"].default_value = c
            else: L.new(c, r.inputs["Value"])
            return r.outputs["Result"]
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    pos = N.new("GeometryNodeInputPosition")
    sinfo = N.new("GeometryNodeSelfObject")
    oi = N.new("GeometryNodeObjectInfo"); oi.transform_space = "ORIGINAL"; L.new(sinfo.outputs[0], oi.inputs["Object"])
    wpos = N.new("ShaderNodeVectorMath"); wpos.operation = "ADD"; L.new(pos.outputs[0], wpos.inputs[0]); L.new(oi.outputs["Location"], wpos.inputs[1])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(wpos.outputs[0], sep.inputs[0])
    t = N.new("GeometryNodeInputSceneTime")
    d = m("SUBTRACT", sep.outputs["Y"], SHORE_Y)
    wob = N.new("ShaderNodeTexNoise"); wob.inputs["Scale"].default_value = 0.012; wob.inputs["Detail"].default_value = 2
    L.new(wpos.outputs[0], wob.inputs["Vector"])
    dw = m("ADD", d, m("MULTIPLY", m("SUBTRACT", wob.outputs["Fac"], 0.5), 18.0))
    ph = m("FRACT", m("DIVIDE", m("SUBTRACT", dw, m("MULTIPLY", t.outputs["Frame"], WAVE_V)), WAVE_L))
    # steep-fronted crest: slow rise across the back, sharp drop after the crest (ph -> 1 then wraps to 0)
    shape = m("MULTIPLY", m("POWER", ph, 4.0), m("SUBTRACT", 1.0, m("SMOOTHSTEP", 0.955, 1.0, ph)))
    amp = m("MULTIPLY", m("SMOOTHSTEP", -SURF_W, -105.0, d), 1.0)         # grows toward the break point
    amp = m("MULTIPLY", amp, m("SUBTRACT", 1.0, m("MULTIPLY", m("SMOOTHSTEP", -80.0, -6.0, d), 0.65)))    # broken bores lower
    dz = m("MULTIPLY", m("MULTIPLY", shape, amp), 2.3)
    # damp the FFT swell inside the surf zone and dive under the sand landward of the swash
    damp = m("ADD", 0.25, m("MULTIPLY", 0.75, m("SUBTRACT", 1.0, m("SMOOTHSTEP", -220.0, -60.0, d))))
    zf = m("MULTIPLY", sep.outputs["Z"], 1.0)
    z_rel = m("SUBTRACT", zf, SEA_Z)
    dive = m("MULTIPLY", m("SMOOTHSTEP", 8.0, 30.0, d), -6.0)
    newz = m("ADD", m("ADD", m("ADD", SEA_Z, m("MULTIPLY", z_rel, damp)), dz), dive)
    lz = m("SUBTRACT", newz, oi.outputs["Location"])        # back to local (object z offset)
    sepl = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sepl.inputs[0])
    sepo = N.new("ShaderNodeSeparateXYZ"); L.new(oi.outputs["Location"], sepo.inputs[0])
    lz = m("SUBTRACT", newz, sepo.outputs["Z"])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(sepl.outputs["X"], comb.inputs["X"]); L.new(sepl.outputs["Y"], comb.inputs["Y"]); L.new(lz, comb.inputs["Z"])
    sp = N.new("GeometryNodeSetPosition"); L.new(gi.outputs[0], sp.inputs["Geometry"]); L.new(comb.outputs[0], sp.inputs["Position"])
    L.new(sp.outputs[0], go.inputs[0])
    return g


def near_ocean(col):
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0))
    s = bpy.context.object; s.name = "S Sea Near"
    for cc in list(s.users_collection):
        cc.objects.unlink(s)
    col.objects.link(s)
    om = s.modifiers.new("Ocean", "OCEAN")
    om.geometry_mode = "GENERATE"; om.spectrum = "JONSWAP"; om.resolution = 12; om.viewport_resolution = 5
    W = 100.0
    om.spatial_size = int(W); om.repeat_x = int((NEAR["x1"] - NEAR["x0"]) / W); om.repeat_y = int((NEAR["y1"] - NEAR["y0"]) / W)
    om.wave_scale = 1.9; om.wave_scale_min = 0.02; om.choppiness = 1.25; om.wind_velocity = 16
    om.wave_alignment = 0.55; om.wave_direction = math.radians(90)          # swell rolls north onto the beach
    om.depth = 40; om.use_normals = True; om.use_foam = True; om.foam_coverage = 0.42; om.foam_layer_name = "foam"
    om.random_seed = 11
    om.driver_add("time").driver.expression = "frame/30"
    ch = s.modifiers.new("Chop", "OCEAN"); ch.geometry_mode = "DISPLACE"; ch.spectrum = "PHILLIPS"
    ch.resolution = 10; ch.viewport_resolution = 4; ch.spatial_size = 18; ch.wave_scale = 0.22; ch.choppiness = 1.2
    ch.wind_velocity = 9; ch.wave_alignment = 0.15; ch.wave_direction = math.radians(70); ch.use_normals = True
    ch.use_foam = True; ch.foam_coverage = 0.22; ch.foam_layer_name = "foam2"; ch.random_seed = 23
    ch.driver_add("time").driver.expression = "frame/30*1.25"
    # generate mode builds tiles from the object origin toward +x/+y
    s.location = (NEAR["x0"] + W / 2, NEAR["y0"] + W / 2, SEA_Z)
    md = s.modifiers.new("Surf", "NODES"); md.node_group = surf_gn()
    s.data.materials.append(water_material())
    s.data.polygons.foreach_set("use_smooth", [True] * len(s.data.polygons))
    s.visible_shadow = False
    return s


def far_sea(col):
    bm = bmesh.new()
    y_top = SHORE_Y + 30.0
    v = [bm.verts.new((-70000, -70000, SEA_Z - 0.02)), bm.verts.new((70000, -70000, SEA_Z - 0.02)),
         bm.verts.new((70000, y_top, SEA_Z - 0.02)), bm.verts.new((-70000, y_top, SEA_Z - 0.02))]
    bm.faces.new(v)
    # subdivide the shore strip so the surf foam has vertices nearby (shader only, but keeps the plane well-conditioned)
    me = bpy.data.meshes.new("S Sea Far"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("S Sea Far", me); col.objects.link(ob)
    me.materials.append(far_material())
    ob.visible_shadow = False
    return ob


def beach(col):
    """Golden sand on a 1:40 slope; wet glossy sand where the swash reaches; dry, rippled sand above."""
    sand = wk.photo("S Beach Sand", "coast_sand_01", 4.0, "#F2DDB4", bump=0.5)
    nt = sand.node_tree; N, L = nt.nodes, nt.links
    p = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    wet = N.new("ShaderNodeMapRange"); wet.inputs["From Min"].default_value = SHORE_Y + 26.0; wet.inputs["From Max"].default_value = SHORE_Y + 8.0
    L.new(sep.outputs["Y"], wet.inputs["Value"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08; L.new(geo.outputs["Position"], nz.inputs["Vector"])
    wetn = N.new("ShaderNodeMath"); wetn.operation = "MULTIPLY"; wetn.use_clamp = True
    L.new(wet.outputs["Result"], wetn.inputs[0]); wetn.inputs[1].default_value = 1.0
    src = p.inputs["Base Color"].links[0].from_socket
    dk = N.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"
    L.new(wetn.outputs[0], dk.inputs[0]); L.new(src, dk.inputs[6]); dk.inputs[7].default_value = (0.42, 0.38, 0.33, 1)
    L.new(dk.outputs[2], p.inputs["Base Color"])
    rsrc = p.inputs["Roughness"].links[0].from_socket if p.inputs["Roughness"].is_linked else None
    rmix = N.new("ShaderNodeMix"); rmix.data_type = "FLOAT"
    L.new(wetn.outputs[0], rmix.inputs[0])
    if rsrc:
        L.new(rsrc, rmix.inputs[2])
    else:
        rmix.inputs[2].default_value = 0.85
    rmix.inputs[3].default_value = 0.12
    L.new(rmix.outputs[0], p.inputs["Roughness"])
    bm = bmesh.new()
    ys = [BEACH_TOP + 4, BEACH_TOP, SHORE_Y + 30, SHORE_Y, SHORE_Y - 40, SHORE_Y - 160]
    zs = [0.0, 0.0] + [beach_z(y) for y in ys[2:]]
    zs[-1] = -6.0
    xs = [-6000.0, 6000.0]
    rows = [[bm.verts.new((x, y, z)) for x in xs] for y, z in zip(ys, zs)]
    for k in range(len(rows) - 1):
        bm.faces.new((rows[k][0], rows[k + 1][0], rows[k + 1][1], rows[k][1]))
    me = bpy.data.meshes.new("S Beach"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("S Beach", me); col.objects.link(ob); me.materials.append(sand)
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 2
    return ob


def fishing_boats(col, n=46, seed=8):
    """Odia fishing boats (BlenderKit 'Vanji', free) drawn up on the sand above the swash, bows to the sea, in loose rows."""
    p = os.path.join(BK, "515d8813_Vanji.blend")
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        dst.objects = list(src.objects)
    meshes = [o for o in dst.objects if o is not None and o.type == "MESH"]
    if not meshes:
        return []
    proto = meshes[0]
    col.objects.link(proto)
    bpy.context.view_layer.update()
    dims = proto.dimensions.copy()
    L = max(dims.x, dims.y)
    s = 8.5 / L                                     # ~8.5 m plank boats
    proto.hide_render = True; proto.hide_viewport = True; proto.location = (0, 0, -500)
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x = rnd.uniform(-900, 700)
        y = rnd.uniform(SHORE_Y + 32, SHORE_Y + 52)
        o = bpy.data.objects.new("BOAT", proto.data); col.objects.link(o)
        o.scale = (s, s, s)
        o.location = (x, y, beach_z(y) + 0.05)
        long_axis_x = dims.x >= dims.y
        o.rotation_euler = (0, 0, (math.pi / 2 if long_axis_x else 0.0) + rnd.uniform(-0.25, 0.25))
        out.append(o)
    return out
