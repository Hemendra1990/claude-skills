"""Night storm kit for the Dharmapada short (R&D in rnd/sea_test.py): one control empty with keyed `flash` (lightning)
and `dawn` (0 storm night .. 1 clear sunrise), a world that blends a procedural storm deck + moon into a sunrise HDRI,
moon/flash/dawn sun lamps, branching lightning bolts, camera-following rain, and a compositor finish (fog glow, haze,
slight lens distortion). All MINE unless marked."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

CTL = "Storm Ctl"


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)


def ctl():
    o = bpy.data.objects.get(CTL)
    if o is None:
        o = bpy.data.objects.new(CTL, None)
        bpy.context.scene.collection.objects.link(o)
        o["flash"] = 0.0
        o["dawn"] = 0.0
        o["rain"] = 1.0
        o["calm"] = 0.0
    return o


def fcurves(id_):
    a = id_.animation_data.action
    if hasattr(a, "layers") and a.layers:
        return a.layers[0].strips[0].channelbags[0].fcurves
    return a.fcurves


def key_strikes(strikes, last_frame):
    """strikes: [(frame, peak 0..1)]. Envelope: 1-frame rise, flicker, ~10-frame decay (cyclone short: hard white
    flashes read as cuts to the scorer)."""
    o = ctl()
    pts = {1: 0.0, last_frame: 0.0}
    for f, pk in strikes:
        for df, v in ((-1, 0.0), (0, pk), (1, pk * 0.35), (2, pk * 0.9), (3, pk * 0.5), (5, pk * 0.25), (8, pk * 0.08), (11, 0.0)):
            pts[f + df] = max(pts.get(f + df, 0.0), v)
    for f in sorted(pts):
        o["flash"] = pts[f]
        o.keyframe_insert('["flash"]', frame=f)
    for fc in fcurves(o):
        if fc.data_path == '["flash"]':
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def key_prop(name, keys, interp="BEZIER"):
    o = ctl()
    for f, v in keys:
        o[name] = v
        o.keyframe_insert('["%s"]' % name, frame=f)
    for fc in fcurves(o):
        if fc.data_path == '["%s"]' % name:
            for k in fc.keyframe_points:
                k.interpolation = interp


def drive(owner, path, expr, idx=None, props=("flash",)):
    fc = owner.driver_add(path, idx) if idx is not None else owner.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    for p in props:
        v = d.variables.new()
        v.name = {"flash": "f", "dawn": "d", "rain": "r", "calm": "c", "gold": "g", "build": "b"}[p]
        v.targets[0].id = ctl()
        v.targets[0].data_path = '["%s"]' % p
    d.expression = expr
    return d


# ------------------------------------------------------------------ world
MOON_DIR = Vector((0.55, -0.62, 0.34)).normalized()      # MINE: moon low over the sea to the south-east


def world(sc, dawn_hdri, strike_dir=Vector((0.8, 0.45, 0.35))):
    w = bpy.data.worlds.new("Storm Dawn Sky")
    w.use_nodes = True
    sc.world = w
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    bg = N["Background"]
    tco = N.new("ShaderNodeTexCoord")

    def mix(a, b, fac=None, blend="MIX", f=1.0):
        m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = blend
        if fac is None:
            m.inputs[0].default_value = f
        else:
            L.new(fac, m.inputs[0])
        for s, v in ((6, a), (7, b)):
            if isinstance(v, tuple):
                m.inputs[s].default_value = v
            else:
                L.new(v, m.inputs[s])
        return m.outputs[2]

    def spot(direction, k, lo=0.0, hi=1.0):
        g = N.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"
        mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = tuple(-direction * k)
        mp.inputs["Scale"].default_value = (k, k, k)
        L.new(tco.outputs["Generated"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], g.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = lo, hi
        L.new(g.outputs["Fac"], r.inputs["Value"])
        return r.outputs["Result"]

    # storm deck: 4D noise drifting, stretched flat toward the horizon
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 3.2)
    L.new(tco.outputs["Generated"], mp.inputs["Vector"])
    cl = N.new("ShaderNodeTexNoise"); cl.noise_dimensions = "4D"
    cl.inputs["Scale"].default_value = 2.2; cl.inputs["Detail"].default_value = 12
    cl.inputs["Roughness"].default_value = 0.62; cl.inputs["Distortion"].default_value = 0.6
    L.new(mp.outputs["Vector"], cl.inputs["Vector"])
    cl.inputs["W"].driver_add("default_value").driver.expression = "frame/30*0.05"
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.38; cr.color_ramp.elements[0].color = lin("#04070C")
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = lin("#2B3A52")
    L.new(cl.outputs["Fac"], cr.inputs["Fac"])
    halo = spot(MOON_DIR, 2.2, 0.0, 1.0)
    hp = N.new("ShaderNodeMath"); hp.operation = "POWER"; hp.inputs[1].default_value = 3.0; L.new(halo, hp.inputs[0])
    sky = mix(cr.outputs["Color"], mix(hp.outputs[0], (0.5, 0.62, 0.95, 1), blend="MULTIPLY"), blend="ADD")
    disc = spot(MOON_DIR, 38, 0.0, 0.08)
    veil = N.new("ShaderNodeMapRange"); veil.inputs["From Min"].default_value, veil.inputs["From Max"].default_value = 0.62, 0.42
    L.new(cl.outputs["Fac"], veil.inputs["Value"])
    dv = N.new("ShaderNodeMath"); dv.operation = "MULTIPLY"; L.new(disc, dv.inputs[0]); L.new(veil.outputs["Result"], dv.inputs[1])
    dv2 = N.new("ShaderNodeMath"); dv2.operation = "MULTIPLY"; dv2.inputs[1].default_value = 5.0; L.new(dv.outputs[0], dv2.inputs[0])
    sky = mix(sky, (0.9, 0.95, 1.0, 1), fac=dv2.outputs[0], blend="ADD")
    # lightning: whole deck lifts a little, and a lot round the strike direction (clouds lit from inside)
    near = spot(strike_dir.normalized(), 1.6, 0.0, 1.0)
    nf = N.new("ShaderNodeMath"); nf.operation = "MULTIPLY_ADD"; nf.inputs[1].default_value = 2.2; nf.inputs[2].default_value = 0.35
    L.new(near, nf.inputs[0])
    lit = mix(cl.outputs["Fac"], (0.75, 0.82, 1.0, 1), blend="MULTIPLY")
    litk = N.new("ShaderNodeMath"); litk.operation = "MULTIPLY"; L.new(nf.outputs[0], litk.inputs[0])
    drive(litk.inputs[1], "default_value", "f*1.6")
    sky = mix(sky, lit, fac=litk.outputs[0], blend="ADD")
    # dawn HDRI
    env = N.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(dawn_hdri, check_existing=True)
    emp = N.new("ShaderNodeMapping"); emp.inputs["Rotation"].default_value = (0, 0, math.radians(-90))   # its sun to the east (+X)
    L.new(tco.outputs["Generated"], emp.inputs["Vector"]); L.new(emp.outputs["Vector"], env.inputs["Vector"])
    dmix = N.new("ShaderNodeMix"); dmix.data_type = "RGBA"
    L.new(sky, dmix.inputs[6]); L.new(env.outputs["Color"], dmix.inputs[7])
    drive(dmix.inputs[0], "default_value", "d", props=("dawn",))
    L.new(dmix.outputs[2], bg.inputs["Color"])
    drive(bg.inputs["Strength"], "default_value", "1.0+d*0.2", props=("dawn",))
    w.sun_threshold = 1e4
    return w


def lights(sc):
    out = {}
    for name, rot_dir, col, expr, props, ang in (
            ("Moon", -MOON_DIR, (0.55, 0.66, 1.0), "3.2*(1-d)", ("dawn",), 1.0),
            ("Flash Sun", -Vector((0.8, 0.45, 0.6)).normalized(), (0.78, 0.85, 1.0), "f*2.2*(1-d)", ("flash", "dawn"), 8.0),
            ("Dawn Sun", -Vector((1.0, -0.05, 0.12)).normalized(), (1.0, 0.62, 0.36), "d*5.5", ("dawn",), 1.5)):
        ld = bpy.data.lights.new(name, "SUN")
        ld.color = col
        ld.angle = math.radians(ang)
        ob = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(ob)
        ob.rotation_euler = rot_dir.to_track_quat("-Z", "Y").to_euler()
        drive(ld, "energy", expr, props=props)
        out[name] = ob
    return out


# ------------------------------------------------------------------ lightning bolts
def _bolt_pts(a, b, depth, rough, rnd):
    if depth == 0:
        return [a, b]
    m = (a + b) / 2
    d = (b - a).length
    m = m + Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 0.25))) * d * rough * 0.6
    return _bolt_pts(a, m, depth - 1, rough, rnd)[:-1] + _bolt_pts(m, b, depth - 1, rough, rnd)


def bolt(name, top, bottom, strikes, last_frame, seed=3, branches=4, width=2.0, light=True):
    """A branching bolt (midpoint displacement), emission keyed to `flash`, visible only within 6 frames of its
    strikes. Optional point light at its foot so the sea under it lights up."""
    rnd = random.Random(seed)
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = width; cu.bevel_resolution = 1
    main = _bolt_pts(Vector(top), Vector(bottom), 7, 0.16, rnd)

    def add(pts, w):
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            t = i / (len(pts) - 1)
            sp.points[i].co = (p.x, p.y, p.z, 1); sp.points[i].radius = w * (1.0 - 0.6 * t)
    add(main, 1.0)
    span = (Vector(top) - Vector(bottom)).length
    for _ in range(branches):
        i = rnd.randint(len(main) // 6, len(main) * 2 // 3)
        s = main[i]
        e = s + Vector((rnd.uniform(-0.15, 0.15) * span, rnd.uniform(-0.15, 0.15) * span, -rnd.uniform(0.1, 0.25) * span))
        add(_bolt_pts(s, e, 5, 0.22, rnd), 0.45)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new(name + " Glow"); m.use_nodes = True
    mn = m.node_tree.nodes; mn.remove(mn["Principled BSDF"])
    em = mn.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.8, 0.88, 1.0, 1)
    m.node_tree.links.new(em.outputs[0], mn["Material Output"].inputs[0])
    drive(em.inputs["Strength"], "default_value", "f*f*260")
    cu.materials.append(m)
    ob.visible_shadow = False
    for f in range(1, last_frame + 1):
        on = any(0 <= f - s < 6 for s, _ in strikes)
        ob.hide_render = not on
        ob.keyframe_insert("hide_render", frame=f)
    for fc in fcurves(ob):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
    if light:
        ld = bpy.data.lights.new(name + " Light", "POINT")
        ld.color = (0.75, 0.85, 1.0); ld.shadow_soft_size = 20
        lo = bpy.data.objects.new(name + " Light", ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = Vector(bottom) + Vector((0, 0, 120))
        drive(ld, "energy", "f*4e6")
    return ob


# ------------------------------------------------------------------ rain round the camera
def rain(cam, density=0.09, box=(44, 44, 26), clear=3.0):
    me = bpy.data.meshes.new("rain_src")
    ob = bpy.data.objects.new("Rain", me)
    bpy.context.scene.collection.objects.link(ob)
    gn = bpy.data.node_groups.new("Rain GN", "GeometryNodeTree")
    gn.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gn.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g, gl = gn.nodes, gn.links
    gout = g.new("NodeGroupOutput")
    cube = g.new("GeometryNodeMeshCube"); cube.inputs["Size"].default_value = box
    m2v = g.new("GeometryNodeMeshToVolume"); gl.new(cube.outputs["Mesh"], m2v.inputs["Mesh"])
    dist = g.new("GeometryNodeDistributePointsInVolume"); dist.inputs["Density"].default_value = density
    gl.new(m2v.outputs["Volume"], dist.inputs["Volume"])
    pos = g.new("GeometryNodeInputPosition")
    sep = g.new("ShaderNodeSeparateXYZ"); gl.new(pos.outputs[0], sep.inputs[0])
    tm = g.new("GeometryNodeInputSceneTime")
    fall = g.new("ShaderNodeMath"); fall.operation = "MULTIPLY"; fall.inputs[1].default_value = -0.9
    gl.new(tm.outputs["Frame"], fall.inputs[0])
    addz = g.new("ShaderNodeMath"); addz.operation = "ADD"
    gl.new(sep.outputs["Z"], addz.inputs[0]); gl.new(fall.outputs[0], addz.inputs[1])
    wrap = g.new("ShaderNodeMath"); wrap.operation = "WRAP"; wrap.inputs[1].default_value = box[2] / 2; wrap.inputs[2].default_value = -box[2] / 2
    gl.new(addz.outputs[0], wrap.inputs[0])
    comb = g.new("ShaderNodeCombineXYZ")
    gl.new(sep.outputs["X"], comb.inputs["X"]); gl.new(sep.outputs["Y"], comb.inputs["Y"]); gl.new(wrap.outputs[0], comb.inputs["Z"])
    setp = g.new("GeometryNodeSetPosition")
    gl.new(dist.outputs["Points"], setp.inputs["Geometry"]); gl.new(comb.outputs[0], setp.inputs["Position"])
    streak = g.new("GeometryNodeMeshCylinder"); streak.inputs["Vertices"].default_value = 3
    streak.inputs["Radius"].default_value = 0.006; streak.inputs["Depth"].default_value = 0.9
    # clear zone round the lens: a streak 0.5 m from the camera fills the frame as a white bar
    pos2 = g.new("GeometryNodeInputPosition"); ln = g.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    gl.new(pos2.outputs[0], ln.inputs[0])
    near = g.new("ShaderNodeMath"); near.operation = "LESS_THAN"; near.inputs[1].default_value = clear
    gl.new(ln.outputs["Value"], near.inputs[0])
    dele = g.new("GeometryNodeDeleteGeometry"); dele.domain = "POINT"
    gl.new(setp.outputs[0], dele.inputs["Geometry"]); gl.new(near.outputs[0], dele.inputs["Selection"])
    inst = g.new("GeometryNodeInstanceOnPoints")
    gl.new(dele.outputs[0], inst.inputs["Points"]); gl.new(streak.outputs["Mesh"], inst.inputs["Instance"])
    rot = g.new("ShaderNodeCombineXYZ"); rot.inputs["X"].default_value = math.radians(14)
    gl.new(rot.outputs[0], inst.inputs["Rotation"])
    rm = bpy.data.materials.new("Rain Streak"); rm.use_nodes = True
    rn = rm.node_tree.nodes; rn.remove(rn["Principled BSDF"])
    tr = rn.new("ShaderNodeBsdfTransparent"); emr = rn.new("ShaderNodeEmission")
    emr.inputs["Color"].default_value = (0.7, 0.8, 1.0, 1)
    drive(emr.inputs["Strength"], "default_value", "(0.10+f*2.2)*r", props=("flash", "rain"))
    mx = rn.new("ShaderNodeMixShader")
    drive(mx.inputs[0], "default_value", "0.22*r", props=("rain",))
    rm.node_tree.links.new(tr.outputs[0], mx.inputs[1]); rm.node_tree.links.new(emr.outputs[0], mx.inputs[2])
    rm.node_tree.links.new(mx.outputs[0], rn["Material Output"].inputs[0])
    try:
        rm.surface_render_method = "BLENDED"
    except AttributeError:
        pass
    smat = g.new("GeometryNodeSetMaterial"); smat.inputs["Material"].default_value = rm
    gl.new(inst.outputs[0], smat.inputs["Geometry"])          # left as instances: realizing ~24k streaks cost ~3.5 s a frame
    gl.new(smat.outputs[0], gout.inputs[0])
    mod = ob.modifiers.new("Rain", "NODES"); mod.node_group = gn
    ob.visible_shadow = False
    c = ob.constraints.new("COPY_LOCATION"); c.target = cam
    return ob


# ------------------------------------------------------------------ compositor
def finish(sc, horizon=(0.05, 0.07, 0.11), haze_start=40.0, haze_depth=1600.0, haze=0.9):
    """Fog glow (lightning, torches) -> distance haze from the mist pass -> slight lens distortion."""
    w = sc.world
    w.mist_settings.start, w.mist_settings.depth, w.mist_settings.falloff = haze_start, haze_depth, "QUADRATIC"
    for vl in sc.view_layers:
        vl.use_pass_mist = True
    ng = bpy.data.node_groups.new("Storm Finish", "CompositorNodeTree")
    sc.compositing_node_group = ng
    N, L = ng.nodes, ng.links
    rl = N.new("CompositorNodeRLayers")
    out = N.new("NodeGroupOutput")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    gl = N.new("CompositorNodeGlare")
    for k, v in (("Type", "Fog Glow"), ("Quality", "Medium"), ("Threshold", 1.1), ("Size", 0.6)):
        try:
            gl.inputs[k].default_value = v
        except (KeyError, TypeError):
            pass
    L.new(rl.outputs["Image"], gl.inputs["Image"])
    is_geo = N.new("ShaderNodeMath"); is_geo.operation = "LESS_THAN"; is_geo.inputs[1].default_value = 0.9995
    amt = N.new("ShaderNodeMath"); amt.operation = "MULTIPLY"; amt.inputs[1].default_value = haze; amt.use_clamp = True
    fac = N.new("ShaderNodeMath"); fac.operation = "MULTIPLY"
    L.new(rl.outputs["Mist"], is_geo.inputs[0]); L.new(rl.outputs["Mist"], amt.inputs[0])
    L.new(amt.outputs[0], fac.inputs[0]); L.new(is_geo.outputs[0], fac.inputs[1])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(fac.outputs[0], mix.inputs[0]); L.new(gl.outputs["Image"], mix.inputs[6])
    mix.inputs[7].default_value = (horizon[0], horizon[1], horizon[2], 1.0)
    lens = N.new("CompositorNodeLensdist")
    for k, v in (("Distortion", 0.012), ("Dispersion", 0.01), ("Fit", True), ("Jitter", False)):
        try:
            lens.inputs[k].default_value = v
        except (KeyError, TypeError):
            pass
    L.new(mix.outputs[2], lens.inputs["Image"])
    L.new(lens.outputs["Image"], out.inputs[0])
    return ng, mix


def eevee(sc, samples=24):
    sc.render.engine = "BLENDER_EEVEE"
    e = sc.eevee
    e.taa_render_samples = samples
    e.use_raytracing = True
    e.ray_tracing_method = "SCREEN"
    e.use_shadows = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
