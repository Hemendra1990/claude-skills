"""The whole Dharmapada short as one Blender timeline (30 fps, frames 1-1580), built on out/set.blend.

    B=/Applications/Blender.app/Contents/MacOS/Blender
    $B -b out/set.blend --python short.py -- --stills 30,100,190 --pct 30 --out out/stills   # look at story frames
    $B -b out/set.blend --python short.py -- --save out/short.blend                         # file for the final render

Shots (voice_vs/words.json, 1999-pace narration 52.5 s) are in ../shots.md. Camera cuts happen on lightning, on time
jumps (night -> golden hour -> dusk -> night -> dawn) and nowhere else. MINE unless marked.
"""
import bpy, bmesh, json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
from mathutils import Vector, Matrix, Euler, Quaternion
import storm, crowd, poses, sheetlib

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d

FPS, F_END = 30, 1580
CHARS_BLEND = os.path.join(HERE, "out", "chars.blend")
HDRI_GOLD = os.path.join(HERE, "ph", "hdri", "belfast_sunset_puresky_4k.hdr")
HDRI_DAWN = os.path.join(HERE, "ph", "hdri", "qwantani_sunrise_puresky_4k.hdr")
CX = -12.8                        # dome / crown axis x
CUT = 28.36                       # crown seat z (konark_set MESHY cut)
DECK = 5.6
TOPDECK = CUT - 0.06              # work ring round the crown
sc = bpy.context.scene

# ---------------------------------------------------------------- shot table (frames at 30 fps)
S = dict(
    s1=(1, 117), s2=(117, 209), s3=(209, 270), s4=(270, 434), s5=(434, 614), s6=(614, 734), s7=(734, 836),
    s8=(836, 952), s9=(952, 1049), s10=(1049, 1148), s11=(1148, 1334), s12=(1334, 1478), s13=(1478, 1580))
NIGHT = [S["s1"], S["s2"], S["s3"], S["s7"], S["s8"], S["s9"], S["s10"], S["s11"]]
GOLD = [S["s4"], S["s5"], S["s6"]]
DAWN = [S["s12"], S["s13"]]


def fcurves(id_):
    a = id_.animation_data.action
    if hasattr(a, "layers") and a.layers:
        return a.layers[0].strips[0].channelbags[0].fcurves
    return a.fcurves


def set_interp(id_, path_prefix, interp):
    if not id_.animation_data or not id_.animation_data.action:
        return
    for fc in fcurves(id_):
        if fc.data_path.startswith(path_prefix):
            for k in fc.keyframe_points:
                k.interpolation = interp


def vis(ob, ranges):
    """Render-visible only inside the frame ranges (constant keys)."""
    on = lambda f: any(a <= f < b for a, b in ranges)
    last = None
    for f in range(1, F_END + 2):
        v = on(f)
        if v != last:
            ob.hide_render = not v
            ob.keyframe_insert("hide_render", frame=f)
            last = v
    set_interp(ob, "hide_render", "CONSTANT")


def vis_col(col, ranges):
    for o in list(col.all_objects):      # snapshot: changing hide_render invalidates the live iterator after 2 objects
        vis(o, ranges)


# ---------------------------------------------------------------- 1. world, storm and light keys
def lighting():
    storm.eevee(sc, int(opt("--samples", "24")))
    storm.ctl()
    o = storm.ctl()
    o["gold"] = 0.0
    # strikes: (frame, peak, bolt top, bolt foot) placed where each shot's camera can see them
    STRIKES = [
        (3, 1.0, (-170, 140, 430), (-130, 110, -1)),       # s1 hook hit at frame 0-3, behind the temple
        (96, 0.85, (-210, -160, 460), (-160, -120, -1)),   # s1 crown seats
        (226, 0.8, None, None),                            # s3 face lit
        (262, 1.0, None, None),                            # s3 -> s4 transition flash
        (762, 0.9, (330, -120, 520), (270, -90, -1)),      # s7 over the sea
        (812, 0.6, None, None),
        (890, 0.7, (300, -260, 480), (250, -230, -1)),     # s8 behind the boy, over the surf
        (990, 0.65, None, None),                           # s9
        (1117, 1.0, (-200, 180, 470), (-160, 140, -1)),    # s10 crown set
        (1205, 0.6, None, None), (1290, 0.75, (260, 200, 470), (220, 170, -1)),   # s11
    ]
    storm.key_strikes([(f, p) for f, p, _, _ in STRIKES], F_END)
    for i, (f, p, top, foot) in enumerate(STRIKES):
        if top:
            storm.bolt("Bolt %02d" % i, top, foot, [(f, p)], F_END, seed=3 + i, branches=3 + i % 3)
    # dawn (sunrise HDRI), gold (golden-hour HDRI), rain
    storm.key_prop("dawn", [(1, 0.0), (1334, 0.0), (1376, 1.0), (F_END, 1.0)])
    storm.key_prop("gold", [(1, 0.0), (269, 0.0), (270, 1.0), (700, 1.0), (733, 0.0), (F_END, 0.0)], interp="LINEAR")
    storm.key_prop("rain", [(1, 1.0), (269, 1.0), (270, 0.0), (712, 0.0), (734, 1.0), (1334, 1.0), (1360, 0.0), (F_END, 0.0)], interp="LINEAR")
    w = storm.world(sc, HDRI_DAWN)
    add_gold_sky(w)
    L = storm.lights(sc)
    # gold sun (S4-S6): low, warm, from the south-west so the east front takes side light
    ld = bpy.data.lights.new("Gold Sun", "SUN"); ld.color = (1.0, 0.70, 0.42); ld.angle = math.radians(1.2)
    gs = bpy.data.objects.new("Gold Sun", ld); sc.collection.objects.link(gs)
    gs.rotation_euler = (-Vector((-0.55, -0.70, 0.30)).normalized()).to_track_quat("-Z", "Y").to_euler()
    storm.drive(ld, "energy", "g*4.6", props=("gold",))
    # time-lapse (S5 "twelve years"): the gold sun sweeps round twice, f500-565
    rz0 = gs.rotation_euler.z
    for f, dz in ((500, 0.0), (565, math.radians(720))):
        gs.rotation_euler.z = rz0 + dz
        gs.keyframe_insert("rotation_euler", index=2, frame=f)
    # moon/flash lights must also fade in gold
    for nm, expr, props in (("Moon", "3.2*(1-d)*(1-g)", ("dawn", "gold")), ("Flash Sun", "f*2.2*(1-d)*(1-g)", ("flash", "dawn", "gold"))):
        lt = L[nm].data
        lt.animation_data.drivers.remove(lt.animation_data.drivers[0])
        storm.drive(lt, "energy", expr, props=props)
    storm.finish(sc)
    return w


def add_gold_sky(w):
    """Second HDRI (golden hour) blended over the storm/dawn result by `gold`; clouds race during the time-lapse."""
    nt = w.node_tree
    N, Lk = nt.nodes, nt.links
    bg = N["Background"]
    prev = bg.inputs["Color"].links[0].from_socket
    tco = [n for n in N if n.type == "TEX_COORD"][0]
    env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(HDRI_GOLD, check_existing=True)
    mp = N.new("ShaderNodeMapping")
    Lk.new(tco.outputs["Generated"], mp.inputs["Vector"]); Lk.new(mp.outputs["Vector"], env.inputs["Vector"])
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(200))
    mp.inputs["Rotation"].keyframe_insert("default_value", index=2, frame=500)
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(200 + 160))
    mp.inputs["Rotation"].keyframe_insert("default_value", index=2, frame=565)
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.25
    Lk.new(env.outputs["Color"], hs.inputs["Color"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
    Lk.new(prev, mx.inputs[6]); Lk.new(hs.outputs["Color"], mx.inputs[7])
    storm.drive(mx.inputs[0], "default_value", "g", props=("gold",))
    Lk.new(mx.outputs[2], bg.inputs["Color"])
    ad = nt.animation_data
    if ad:
        for dd in list(ad.drivers):
            if dd.data_path == 'nodes["Background"].inputs[1].default_value':
                ad.drivers.remove(dd)
    storm.drive(bg.inputs["Strength"], "default_value", "1.0+d*0.2+g*0.25", props=("dawn", "gold"))


# ---------------------------------------------------------------- 2. sea: storm surge at night, calm on golden days
def sea_keys():
    s = bpy.data.objects["K Sea"]; far = bpy.data.objects["K Far Sea"]
    md = s.modifiers["Shore"]
    sock = [it for it in md.node_group.interface.items_tree if getattr(it, "name", "") == "Shore X"][0].identifier
    for f, z, sx in ((1, 0.6, 46.0), (269, 0.6, 46.0), (270, -1.6, 92.0), (733, -1.6, 92.0), (734, 0.6, 46.0),
                     (1334, 0.6, 46.0), (1380, -0.6, 62.0), (F_END, -0.6, 62.0)):
        s.location.z = z; s.keyframe_insert("location", index=2, frame=f)
        far.location.z = z - 0.6; far.keyframe_insert("location", index=2, frame=f)
        getattr(md.properties.inputs, sock).value = sx
        s.keyframe_insert('modifiers["Shore"].properties.inputs.%s.value' % sock, frame=f)   # Blender 5.x GN input path
    for ob in (s, far):
        set_interp(ob, "location", "LINEAR")
    set_interp(s, "modifiers", "LINEAR")
    for f in (269, 733):                      # the jumps sit on cuts
        pass


# ---------------------------------------------------------------- 3. temple rising from the sand (S4), crown, top deck, rope
def temple_build_mask():
    """Meshy material: everything above `build` (m) is cut away, with a thin golden glow at the cut line (S4)."""
    o = storm.ctl(); o["build"] = 40.0
    t = bpy.data.objects["K Temple Meshy"]
    for mat in t.data.materials:
        nt = mat.node_tree
        N, L = nt.nodes, nt.links
        out = [n for n in N if n.type == "OUTPUT_MATERIAL"][0]
        surf = out.inputs["Surface"].links[0].from_socket
        geo = N.new("ShaderNodeNewGeometry")
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
        dz = N.new("ShaderNodeMath"); dz.operation = "SUBTRACT"; L.new(sep.outputs["Z"], dz.inputs[0])
        drv = dz.inputs[1].driver_add("default_value").driver
        v = drv.variables.new(); v.name = "b"; v.targets[0].id = o; v.targets[0].data_path = '["build"]'; drv.expression = "b"
        keep = N.new("ShaderNodeMath"); keep.operation = "LESS_THAN"; keep.inputs[1].default_value = 0.0
        L.new(dz.outputs[0], keep.inputs[0])
        band = N.new("ShaderNodeMapRange"); band.inputs["From Min"].default_value, band.inputs["From Max"].default_value = -0.9, 0.0
        L.new(dz.outputs[0], band.inputs["Value"])
        glow = N.new("ShaderNodeEmission"); glow.inputs["Color"].default_value = (1.0, 0.62, 0.22, 1)
        gk = N.new("ShaderNodeMath"); gk.operation = "MULTIPLY"; L.new(band.outputs["Result"], gk.inputs[0])
        d2 = gk.inputs[1].driver_add("default_value").driver
        v2 = d2.variables.new(); v2.name = "b"; v2.targets[0].id = o; v2.targets[0].data_path = '["build"]'
        d2.expression = "30.0 if b < 31 else 0.0"
        L.new(gk.outputs[0], glow.inputs["Strength"])
        add = N.new("ShaderNodeAddShader"); L.new(surf, add.inputs[0]); L.new(glow.outputs[0], add.inputs[1])
        tr = N.new("ShaderNodeBsdfTransparent")
        mx = N.new("ShaderNodeMixShader"); L.new(keep.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(add.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs["Surface"])
        try:
            mat.surface_render_method = "DITHERED"
        except AttributeError:
            pass
    # rises during "giant stone chariot" (10.8-11.9 s) and finishes by "Sun God" (12.4 s)
    storm.key_prop("build", [(1, 40.0), (269, 40.0), (270, -0.5), (318, -0.5), (372, 32.0), (F_END, 40.0)], interp="LINEAR")


def top_deck():
    """Plank ring round the crown seat on bamboo posts (the boy's work platform) and the hoist rope."""
    m_wood = bpy.data.materials.get("K Wood")
    m_bam = bpy.data.materials.get("K Bamboo")
    col = bpy.data.collections["SCAFFOLD"]
    seg, r0, r1, th = 28, 2.9, 4.6, 0.08
    bm = bmesh.new()
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c = Vector((CX + (r0 + r1) / 2 * math.cos(a), (r0 + r1) / 2 * math.sin(a), TOPDECK - th / 2))
        M = Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Diagonal(((r1 - r0), 2 * math.pi * (r0 + r1) / 2 / seg * 0.88, th, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    me = bpy.data.meshes.new("K Top Deck"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("K Top Deck", me); col.objects.link(ob)
    me.materials.append(m_wood)
    for i in range(10):                       # posts down to the dome tiers
        a = 2 * math.pi * i / 10
        p = Vector((CX + 4.3 * math.cos(a), 4.3 * math.sin(a), TOPDECK))
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.07, depth=5.0, location=p - Vector((0, 0, 2.5)))
        pc = bpy.context.object
        for cc in list(pc.users_collection):
            cc.objects.unlink(pc)
        col.objects.link(pc); pc.data.materials.append(m_bam)
    # rope from the hoist beam to the crown root (hooked so it follows the crown)
    crown_root = bpy.data.objects["K Crown"]
    cu = bpy.data.curves.new("K Hoist Rope", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.035
    sp = cu.splines.new("POLY"); sp.points.add(1)
    hz = CUT + 7.5
    sp.points[0].co = (CX - 0.6, 0, hz - 0.2, 1); sp.points[1].co = (CX, 0, CUT + 2.2, 1)
    rope = bpy.data.objects.new("K Hoist Rope", cu); col.objects.link(rope)
    cu.materials.append(bpy.data.materials.get("K Rope"))
    hk = rope.modifiers.new("hook", "HOOK"); hk.object = crown_root
    hk.vertex_indices_set([1])
    hk.center = (CX, 0, CUT)
    hk.matrix_inverse = Matrix.Translation((-CX, 0, -CUT))
    return ob


def crown_keys():
    """Crown root: absent while the temple is built (S4-S6), hangs and swings but will not sit (S7-S9), lowered and set by
    the boy (S10, and the S1 flash-forward)."""
    cr = bpy.data.objects["K Crown"]
    rest = Vector((CX, 0.0, CUT))
    hang = rest + Vector((0.4, -0.3, 3.2))

    def k(f, loc, rot=(0, 0, 0)):
        cr.location = loc; cr.rotation_euler = rot
        cr.keyframe_insert("location", frame=f); cr.keyframe_insert("rotation_euler", frame=f)
    # S1: being lowered into place by the boy, seats at 96
    k(1, rest + Vector((0.2, -0.1, 1.6)), (0.06, -0.05, 0)); k(60, rest + Vector((0.1, 0, 0.9)), (-0.04, 0.03, 0))
    k(92, rest + Vector((0, 0, 0.08)), (0.01, 0, 0)); k(96, rest); k(268, rest)
    # S7-S9: hanging, swinging, tilting off the seat
    k(734, hang, (0.10, -0.06, 0)); k(752, hang + Vector((-0.5, 0.2, -2.6)), (-0.14, 0.08, 0.1))
    k(770, hang + Vector((0.6, -0.3, -2.9)), (0.22, -0.12, 0.05)); k(786, hang + Vector((0.7, -0.4, -2.2)), (0.18, -0.15, 0.0))
    k(810, hang + Vector((-0.3, 0.2, -0.4)), (-0.08, 0.05, -0.04)); k(836, hang, (0.05, -0.03, 0))
    k(1049, hang + Vector((0.2, 0.0, 0.0)), (0.07, -0.04, 0))
    # S10: steadied and set
    k(1085, hang + Vector((0.1, 0, -1.6)), (0.03, -0.02, 0)); k(1110, rest + Vector((0, 0, 0.12)), (0.005, 0, 0)); k(1116, rest)
    vis(cr, [(1, 270), (734, F_END + 1)])
    for c in cr.children:
        vis(c, [(1, 270), (734, F_END + 1)])


# ---------------------------------------------------------------- 4. cast
def load_cast():
    names = ["Dharmapada", "Bisu", "King", "Elder", "Guard1", "Guard2"]
    with bpy.data.libraries.load(CHARS_BLEND, link=False) as (src, dst):
        dst.collections = ["CH_" + n for n in names if "CH_" + n in src.collections]
    for c in dst.collections:
        sc.collection.children.link(c)
    return {n: bpy.data.objects[n + ".rig"] for n in names if n + ".rig" in bpy.data.objects}


def key_pose(rig, f, fn, loc=None, yaw=None, expr=None, ground=False):
    """Apply a pose function at frame f and key every pose bone (rotation) plus the root bone's location.
    ground: drop the rig so the posed body's lowest point rests on loc z (kneeling; the crowd bake does the same)."""
    poses.reset(rig)
    fn(rig)
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=f)
    rig.pose.bones[0].keyframe_insert("location", frame=f)
    if loc is not None and ground:
        rig.location = (0, 0, 0)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        e = bpy.data.objects[rig.name[:-4]].evaluated_get(dg)
        zmin = min((e.matrix_world @ v.co).z for v in e.data.vertices)
        loc = (loc[0], loc[1], loc[2] - zmin)
    if loc is not None:
        rig.location = loc; rig.keyframe_insert("location", frame=f)
    if yaw is not None:
        rig.rotation_euler = (0, 0, yaw); rig.keyframe_insert("rotation_euler", frame=f)
    if expr is not None:
        body = bpy.data.objects[rig.name[:-4]]
        ks = body.data.shape_keys.key_blocks
        for kname in [k.name for k in ks if k.name.startswith("x_")]:
            ks[kname].value = expr.get(kname[2:].replace("-", "_"), 0.0)
            ks[kname].keyframe_insert("value", frame=f)


def surf_z(x, y, top=60.0):
    """Height of the first surface below (x, y) (stairs, deck, beach)."""
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, n, i, ob, M = sc.ray_cast(dg, Vector((x, y, top)), Vector((0, 0, -1)))
    return loc.z if hit else 0.0


def facing(frm, to):
    return math.atan2(to[1] - frm[1], to[0] - frm[0]) + math.pi / 2


FEAR = dict(eyebrows_left_inner_up=0.9, eyebrows_right_inner_up=0.9, eye_left_opened_up=0.6, eye_right_opened_up=0.6, mouth_open=0.25)
SORROW = dict(eyebrows_left_inner_up=0.8, eyebrows_right_inner_up=0.8, mouth_depression=0.5, eye_left_closure=0.35, eye_right_closure=0.35)
RESOLVE = dict(eyebrows_left_down=0.3, eyebrows_right_down=0.3, mouth_compression=0.4)
JOY = dict(mouth_corner_puller=0.8, eye_left_slit=0.4, eye_right_slit=0.4, eyebrows_left_up=0.4, eyebrows_right_up=0.4)


def P(fn_list):
    def f(rig):
        for g in fn_list:
            g(rig)
    return f


def look_up(rig, nod=-30.0, yaw=0.0):
    poses.head(rig, nod=nod, yaw=yaw)


def arms_reach_up(rig, h=0.6):
    for s in ("L", "R"):
        poses.arm(rig, s, (0.35, -0.55, h), (0.15, -0.8, 0.55), palm=(0, -1, 0.3))
        poses.curl(rig, s, 25, thumb=10)


def offer_fruit(rig):
    poses.relaxed(rig, out=8.0, bend=10.0, legs=0.45)
    sheetlib.hang_grip(rig, "L")
    poses.arm(rig, "R", (0.10, -0.55, -0.82), (0.0, -0.98, 0.15), palm=(0, 0, 1))
    poses.curl(rig, "R", 35, thumb=15)


def cast_keys(R):
    boy, bisu, king, elder, g1, g2 = (R.get(n) for n in ("Dharmapada", "Bisu", "King", "Elder", "Guard1", "Guard2"))
    T = lambda f: f
    top_spot = (CX + 2.3, -2.3, TOPDECK)                    # on the work ring, south-east of the crown, face to an east camera
    yaw_top = facing(top_spot, (CX, 0))
    # ---- Dharmapada
    key_pose(boy, 1, P([poses.relaxed, lambda r: arms_reach_up(r, 0.55), lambda r: look_up(r, -18)]), top_spot, yaw_top, RESOLVE)
    key_pose(boy, 60, P([poses.relaxed, lambda r: arms_reach_up(r, 0.35), lambda r: look_up(r, -10)]), top_spot, yaw_top)
    key_pose(boy, 92, P([poses.relaxed, lambda r: arms_reach_up(r, 0.05), lambda r: look_up(r, -4)]), top_spot, yaw_top)
    yaw_se = facing(top_spot, (CX + 40, -40))
    key_pose(boy, 104, P([sheetlib.dharmapada, lambda r: poses.head(r, nod=14.0)]), top_spot, yaw_se, RESOLVE)
    key_pose(boy, 116, P([sheetlib.dharmapada, lambda r: poses.head(r, nod=18.0, yaw=8.0)]), top_spot, yaw_se, RESOLVE)
    # S8: walks along the beach path through the camp, the surf behind him (in-place walk clip + path)
    path = [(42.0, -78.0, 0.0), (38.5, -60.0, 0.0), (36.0, -44.0, 0.0)]
    try:
        import retarget
        retarget.retarget(boy, "82_09", start=200, end=200 + 4 * 112, step=4, inplace=True, frame0=838, name="boy_walk", append=True)
        retarget.relax_hands(boy, 18)
    except Exception as e:
        print("WALK CLIP FAILED", e)
    walk_path(boy, path, 838, 948)
    key_pose(boy, 951, P([offer_fruit, lambda r: look_up(r, -8)]), (36.0, -43.0, 0.0), facing((36, -43), (37.5, -39.5)))
    key_pose(boy, 1040, P([offer_fruit, lambda r: look_up(r, -12)]), (36.0, -43.0, 0.0), facing((36, -43), (37.5, -39.5)), RESOLVE)
    key_pose(boy, 1048, P([offer_fruit, lambda r: look_up(r, -12)]), (36.0, -43.0, 0.0), facing((36, -43), (37.5, -39.5)))
    # S10: climbs the top ladder (north face) then steadies the crown from the ring
    lad0 = Vector((CX - 2.16, 7.6, 24.6)); lad1 = Vector((CX - 2.16, 5.0, TOPDECK))
    try:
        import retarget
        retarget.retarget(boy, "13_33", start=300, end=780, step=12, inplace=True, frame0=1050, name="boy_climb", append=True,
                          ground_lock=False)
    except Exception as e:
        print("CLIMB CLIP FAILED", e)
    for f, t in ((1050, 0.0), (1089, 1.0)):
        boy.location = lad0.lerp(lad1, t); boy.rotation_euler = (0, 0, 0.0)   # faces -Y: toward the dome
        boy.keyframe_insert("location", frame=f); boy.keyframe_insert("rotation_euler", frame=f)
    ring_n = (CX, 3.75, TOPDECK)
    key_pose(boy, 1092, P([poses.relaxed, lambda r: arms_reach_up(r, 0.5), lambda r: look_up(r, -16)]), ring_n, facing(ring_n, (CX, 0)), RESOLVE)
    key_pose(boy, 1112, P([poses.relaxed, lambda r: arms_reach_up(r, 0.1), lambda r: look_up(r, -6)]), ring_n, facing(ring_n, (CX, 0)))
    key_pose(boy, 1140, P([sheetlib.dharmapada, lambda r: look_up(r, 4)]), ring_n, facing(ring_n, (CX + 30, 20)), dict(mouth_corner_puller=0.35))
    vis_col(bpy.data.collections["CH_Dharmapada"], [(1, 209), (836, 1148)])     # S2 opens on him before rising to the crowd
    # ---- Bisu
    key_pose(bisu, 209, P([crowd_look, lambda r: look_up(r, -26)]), (43.0, -14.1, 0.0), facing((43.0, -14.1), (CX, 0)), FEAR)
    key_pose(bisu, 560, P([sheetlib.bisu, lambda r: poses.head(r, nod=6.0, yaw=10.0)]), (22.0, -13.0, surf_z(22.0, -13.0, 12.0)), facing((22, -13), (14, -6)))
    key_pose(bisu, 612, P([point_up_fn, lambda r: look_up(r, -20)]), (22.0, -13.0, surf_z(22.0, -13.0, 12.0)), facing((22, -13), (14, -6)))
    key_pose(bisu, 952, P([crowd_look, lambda r: look_up(r, -22)]), (37.5, -39.0, 0.0), facing((37.5, -39), (CX, 0)), FEAR)
    key_pose(bisu, 985, P([sheetlib.bisu, lambda r: poses.head(r, nod=8.0)]), (37.5, -39.5, 0.0), facing((37.5, -39.5), (36, -43)), SORROW)
    key_pose(bisu, 1046, P([sheetlib.bisu, lambda r: poses.head(r, nod=8.0)]), (37.5, -39.5, 0.0), facing((37.5, -39.5), (36, -43)), SORROW)
    key_pose(bisu, 1148, P([lambda r: crowd_cheer(r), lambda r: look_up(r, -24)]), (36.5, -14.0, 0.0), facing((36.5, -14), (CX, 0)), JOY)
    key_pose(bisu, 1170, P([crowd_look, lambda r: look_up(r, -10)]), (36.5, -14.0, 0.0), facing((36.5, -14), (CX, 0)), FEAR)
    key_pose(bisu, 1300, P([crowd_look, lambda r: poses.head(r, nod=12.0)]), (36.5, -14.0, 0.0), facing((36.5, -14), (CX, 0)), SORROW)
    key_pose(bisu, 1334, P([kneel_hold]), (31.5, -2.0, 0.0), facing((31.5, -2), (CX, 0)), SORROW, ground=True)
    key_pose(bisu, 1476, P([kneel_hold, lambda r: poses.head(r, nod=-6.0)]), (31.5, -2.0, 0.0), facing((31.5, -2), (CX, 0)), SORROW, ground=True)
    # the barakoli fruit his son carried, now in Bishu's open right palm (a copy of the boy's prop)
    fr = bpy.data.objects.get("Dharmapada.fruit")
    if fr:
        f2 = bpy.data.objects.new("Bisu.fruit", fr.data)
        bpy.data.collections["CH_Bisu"].objects.link(f2)
        f2.parent = bisu; f2.parent_type = "BONE"; f2.parent_bone = "wrist.R"
        poses.reset(bisu); kneel_hold(bisu); bpy.context.view_layer.update()
        pb = bisu.pose.bones["wrist.R"]
        palm = bisu.matrix_world @ pb.matrix @ Vector((0.0, 0.07, 0.0))
        f2.matrix_world = Matrix.Translation(palm + Vector((0, 0, 0.03)))
        vis(f2, [S["s12"]])
    vis_col(bpy.data.collections["CH_Bisu"], [S["s3"], (540, 614), S["s9"], S["s11"], S["s12"]])
    # ---- Elder
    key_pose(elder, 209, P([crowd_look, lambda r: look_up(r, -16)]), (41.0, -12.6, 0.0), facing((41, -12.6), (CX, 0)), FEAR)
    key_pose(elder, 268, P([crowd_look, lambda r: look_up(r, -20)]), (41.0, -12.6, 0.0), facing((41, -12.6), (CX, 0)), FEAR)
    key_pose(elder, 1148, P([crowd_cheer, lambda r: look_up(r, -20)]), (38.2, -15.6, 0.0), facing((38.2, -15.6), (CX, 0)), JOY)
    key_pose(elder, 1172, P([whisper]), (38.2, -15.6, 0.0), facing((38.2, -15.6), (36.5, -14)), FEAR)
    vis_col(bpy.data.collections["CH_Elder"], [S["s3"], S["s11"]])
    # ---- King and guards: golden dune (S4), top of the stairs at dusk (S6)
    kd = (66.0, -30.0, -(66 - 40) * 0.045)
    key_pose(king, 270, P([sheetlib.king]), kd, facing(kd, (0, 0)))
    key_pose(king, 330, P([sheetlib.king, king_point]), kd, facing(kd, (0, 0)))
    ks_ = (12.5, 0.0, surf_z(12.5, 0.0, 12.0))
    key_pose(king, 614, P([sheetlib.king]), ks_, facing(ks_, (60, 0)))
    key_pose(king, 690, P([sheetlib.king, king_point_down]), ks_, facing(ks_, (60, 0)))
    vis_col(bpy.data.collections["CH_King"], [S["s4"], S["s6"]])
    for g, dy in ((g1, -1.6), (g2, 1.6)):
        gd = (kd[0] + 1.8, kd[1] + dy, kd[2] - 0.08)
        key_pose(g, 270, P([sheetlib.guard]), gd, facing(gd, (0, 0)))
        gs = (ks_[0] + 2.4, dy * 2.2, surf_z(ks_[0] + 2.4, dy * 2.2, 12.0))
        key_pose(g, 614, P([sheetlib.guard]), gs, facing(gs, (60, dy * 10)))
        key_pose(g, 700, P([sheetlib.guard, spear_level]), gs, facing(gs, (60, dy * 10)))
        vis_col(bpy.data.collections["CH_" + g.name[:-4]], [S["s4"], S["s6"]])


def crowd_look(rig):
    import crowd_bake_poses as cb
    cb.P_look(rig)


def crowd_cheer(rig):
    import crowd_bake_poses as cb
    cb.P_carry(rig)


def point_up_fn(rig):
    import crowd_bake_poses as cb
    cb.P_point(rig)


def kneel_hold(rig):
    import crowd_bake_poses as cb
    cb.P_kneel(rig)
    poses.arm(rig, "R", (0.10, -0.60, -0.70), (-0.25, -0.95, 0.15), palm=(0, 0, 1))   # the fruit in his open right palm
    poses.curl(rig, "R", 30, thumb=12)
    poses.head(rig, nod=10.0)


def whisper(rig):
    import crowd_bake_poses as cb
    cb.P_look(rig)
    poses.arm(rig, "R", (0.10, -0.35, -0.90), (-0.45, -0.55, 0.70), palm=(1, 0, 0))   # hand to his mouth
    poses.head(rig, nod=6.0, yaw=-25.0, tilt=-8.0)


def king_point(rig):
    poses.arm(rig, "R", (0.30, -0.80, 0.30), (0.25, -0.95, 0.20), palm=(0, 0, -1))
    poses.curl(rig, "R", 50, fingers=(3, 4, 5), thumb=25)


def king_point_down(rig):
    poses.arm(rig, "R", (0.25, -0.85, -0.05), (0.15, -0.98, -0.15), palm=(0, 0, -1))
    poses.curl(rig, "R", 50, fingers=(3, 4, 5), thumb=25)
    poses.head(rig, nod=8.0)


def spear_level(rig):
    poses.arm(rig, "R", (0.25, -0.55, -0.55), (0.0, -0.98, 0.05), palm=(-1, 0, 0))
    poses.curl(rig, "R", 62, thumb=34)


def walk_path(rig, pts, f0, f1):
    total = sum((Vector(pts[i + 1]) - Vector(pts[i])).length for i in range(len(pts) - 1))
    for f in range(f0, f1 + 1, 3):
        t = (f - f0) / max(1, f1 - f0) * total
        acc = 0.0
        for i in range(len(pts) - 1):
            a, b = Vector(pts[i]), Vector(pts[i + 1]); L = (b - a).length
            if acc + L >= t or i == len(pts) - 2:
                p = a.lerp(b, min(1, (t - acc) / max(L, 1e-6)))
                d = (b - a).normalized()
                rig.location = p
                rig.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
                rig.keyframe_insert("location", frame=f); rig.keyframe_insert("rotation_euler", frame=f)
                break
            acc += L


# ---------------------------------------------------------------- 5. crowds
def crowds():
    crowd.load_src()
    col = bpy.data.collections.new("CROWDS"); sc.collection.children.link(col)
    clear = [(41.0, -12.6), (43.0, -14.1), (36.5, -14.0), (38.2, -15.6), (31.5, -2.0), (38.9, -11.6), (39.3, -11.9), (34.4, -13.6), (34.9, -14.2), (35.6, -14.0),
             (42.0, -18.0), (40.5, -17.5), (33.8, -3.6), (35.5, -5.0)]
    gp = [p for p in crowd.gather_points(1290) if all((p["co"][0] - x) ** 2 + (p["co"][1] - y) ** 2 > 1.6 ** 2 for x, y in clear)][:1200]
    gather = crowd.make("Crowd Gather", gp, col)
    cheer = crowd.make("Crowd Cheer", [dict(p, pfix=4) for p in gp], col)
    mourn = crowd.make("Crowd Mourn", [dict(p, pfix=5) for p in gp], col)
    work = crowd.make("Crowd Work", crowd.work_points(1200), col)
    kneel = crowd.make("Crowd Kneel", [p for p in crowd.kneel_points(1300, king=(12.5, 0.0), x0=27.5) if not (28.0 < p["co"][0] < 36.5 and -4.6 < p["co"][1] < 0.8)][:1200], col)
    vis(gather, [S["s1"], S["s2"], S["s3"], S["s7"], (836, 1148), (1166, 1334)])
    vis(cheer, [(1148, 1166)])
    vis(mourn, [S["s12"], S["s13"]])
    vis(work, [S["s5"]])
    vis(kneel, [S["s6"]])
    ring = []
    for i, a in enumerate((-2.4, -1.7, -0.9, 0.4, 1.2, 2.0)):
        r = 3.75
        x, y = CX + r * math.cos(a), r * math.sin(a)
        ring.append(dict(co=(x, y, TOPDECK), base=(i * 4) % 15, anim=0, pfix=4 if i % 2 == 0 else 3, phase=0.0,
                         rotz=math.atan2(-y, CX - x) + math.pi / 2, scl=1.0))
    top = crowd.make("Crowd Top", ring, col)
    vis(top, [S["s7"], (836, 1049)])
    # hand-held torches in the night crowd: every 12th man carries a flame
    import konark_set as ks
    tcol = bpy.data.collections.new("CROWD TORCHES"); sc.collection.children.link(tcol)
    rnd = random.Random(12)
    close = [(41.0, -12.6), (39.1, -11.9), (36.5, -14.0), (38.2, -15.6), (31.5, -2.0), (33.8, -3.6), (37.5, -39.0)]
    m_wood = bpy.data.materials.get("K Wood")
    tcount = [0]
    for p in gp[::12]:
        x, y, z = p["co"]
        if any((x - cx) ** 2 + (y - cy) ** 2 < 7.0 ** 2 for cx, cy in close):
            continue
        ks.pole("K Staff Torch", (x + 0.3, y, z), (x + 0.3, y, z + 2.25), 0.035, m_wood, tcol)   # a staff torch resting on the ground
        f, lo = ks.fire(tcol, x + 0.3, y, z + 2.25, 0.32, "K Hand Torch")
        tcount[0] += 1
        if tcount[0] % 3:
            bpy.data.objects.remove(lo)
    vis_col(tcol, [S["s1"], S["s2"], S["s3"], S["s7"], (836, 1334)])


def camp_path():
    """Huts, fires and drying nets along the beach path the boy walks in S8 (MINE)."""
    import konark_set as ks
    c = bpy.data.collections["CAMP"]
    doomed = [o.name for o in c.objects if o.name.startswith("K Hut") and o.parent is None
              and 27.0 < o.location.x < 46.0 and -88.0 < o.location.y < -40.0]          # clear set huts off the S8 lane
    for nm in doomed:
        o = bpy.data.objects[nm]
        for ch in [x.name for x in o.children]:
            bpy.data.objects.remove(bpy.data.objects[ch])
        bpy.data.objects.remove(o)
    print("CAMP huts cleared off the S8 lane:", len(doomed))
    for x, y, r in ((26.5, -76.0, 0.4), (25.0, -56.0, 2.0)):
        ks.hut(c, x, y, r, 0.95)
    for x, y in ((44.0, -71.0), (43.5, -56.0)):
        ks.fire(c, x, y, 0.0, 1.1, "K Path Fire")


def follow_light():
    lo = bpy.data.objects.get("Key S8")
    if not lo:
        return
    for f, (x, y) in ((836, (39.5, -79.0)), (900, (36.0, -60.5)), (952, (33.6, -45.5))):
        lo.location = (x, y, 2.6); lo.keyframe_insert("location", frame=f)


def set_vis():
    vis_col(bpy.data.collections["SCAFFOLD"], [(1, 270), (434, F_END + 1)])
    cap = bpy.data.objects.get("K Neck Cap")
    if cap:
        vis(cap, [(1, 270), (372, F_END + 1)])
    for o in bpy.data.objects:
        if o.name.startswith(("K Fire Bowl", "K Bowl Fire")):
            vis(o, [(1, 270), (434, F_END + 1)])


# ---------------------------------------------------------------- 6. camera
CAM = {   # shot: [(frame, location, look-at, lens)]
    "s1": [(1, (118, -46, 34), (-8, 2, 18), 24), (55, (112, -44, 33), (-8, 2, 19), 24),
           (82, (8, -10, 31.6), (CX + 2.3, -2.3, 29.4), 28), (100, (CX + 8.8, -8.4, 30.6), (CX + 1.8, -1.8, 29.9), 32),
           (116, (CX + 6.6, -6.4, 30.2), (CX + 2.0, -2.0, 29.75), 36)],
    "s2": [(117, (CX + 6.7, -6.5, 30.25), (CX + 2.0, -2.0, 29.75), 36), (150, (14, -22, 30), (40, -12, 2), 22),
           (185, (44, -22, 9), (40, -8, 1.5), 24), (208, (45, -18.5, 4.2), (40.5, -12.5, 1.9), 28)],
    "s3": [(209, (39.1, -11.9, 1.62), (41.0, -12.6, 1.6), 40), (269, (39.5, -12.1, 1.63), (41.0, -12.6, 1.62), 50)],
    "s4": [(270, (63.6, -27.4, 1.55), (66.0, -30.0, 0.55), 32), (300, (63.0, -26.2, 1.9), (66.0, -30.0, 0.6), 30), (330, (70, -24, 2.6), (20, -2, 5), 26),
           (380, (95, -40, 18), (0, 0, 12), 24), (433, (150, -95, 64), (0, 0, 8), 24)],
    "s5": [(434, (70, 40, 34), (0, 0, 6), 24), (505, (34, 30, 20), (-10, 0, 8), 24), (565, (30, -30, 14), (10, -10, 6), 26),
           (613, (25.5, -16.5, 7.4), (22.0, -13.0, 7.0), 34)],
    "s6": [(614, (19.5, -2.6, 3.6), (12.5, 0, 6.1), 34), (668, (17.6, -2.2, 4.4), (12.5, 0, 6.2), 36),
           (705, (12.4, 2.6, 8.0), (45, -2, 0.5), 24), (733, (13.6, 2.4, 7.6), (50, -4, 0.0), 24)],
    "s7": [(734, (CX + 9, -7, 31.5), (CX, 0, 30.5), 24), (790, (CX + 3, -9.5, 30.5), (CX, 0, 30.2), 24),
           (835, (CX - 6, -8.5, 31), (CX, 0, 30.2), 24)],
    "s8": [(836, (35.5, -81.5, 1.35), (42.0, -77.0, 1.0), 30), (900, (33.0, -62.0, 1.3), (38.6, -58.5, 1.0), 30),
           (951, (31.8, -47.5, 1.3), (36.2, -43.0, 1.0), 32)],
    "s9": [(952, (44.3, -44.6, 1.5), (36.75, -41.25, 1.15), 30), (1000, (43.9, -44.4, 1.5), (36.75, -41.25, 1.15), 31),
           (1048, (43.4, -44.2, 1.5), (36.75, -41.25, 1.15), 33)],
    "s10": [(1049, (CX - 6.0, 13.0, 25.5), (CX - 2.2, 6.5, 26.5), 26), (1082, (CX - 5.0, 10.5, 29.5), (CX - 1.5, 4.5, 28.8), 26),
            (1117, (CX + 3.8, 7.6, 30.4), (CX + 0.4, 2.4, 29.6), 28), (1147, (CX + 5.5, 9.5, 31.5), (CX, 1.5, 29.4), 26)],
    "s11": [(1148, (34.4, -13.6, 1.7), (37.4, -14.9, 1.9), 30), (1200, (34.9, -14.2, 1.65), (37.4, -14.9, 1.7), 36),
            (1250, (60, -40, 40), (10, 0, 2), 22), (1333, (48, -28, 22), (14, 0, 6), 24)],
    "s12": [(1334, (31.3, -5.4, 1.05), (31.4, -2.0, 0.85), 34), (1400, (32.6, -6.6, 2.6), (30.5, -1.0, 1.6), 30),
            (1477, (52, -18, 16), (10, 0, 6), 24)],
    "s13": [(1478, (50, 22, 4), (12, 0, 9), 26), (1530, (18, 24, 20), (CX, 0, 26), 26), (1580, (-4, 11, 32.5), (CX, 0, 29.8), 30)],
}


def camera():
    cd = bpy.data.cameras.new("Shot Cam"); cam = bpy.data.objects.new("Shot Cam", cd); sc.collection.objects.link(cam)
    tgt = bpy.data.objects.new("Shot Look", None); sc.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    cd.clip_start, cd.clip_end = 0.1, 30000
    cd.sensor_width = 36
    for shot, keys in CAM.items():
        for f, loc, look, lens in keys:
            cam.location = loc; tgt.location = look; cd.lens = lens
            cam.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f); cd.keyframe_insert("lens", frame=f)
    # cuts: hold the last key of a shot until the frame before the next shot starts
    starts = sorted(S[s][0] for s in S)
    for ob in (cam, tgt, cd):
        for fc in fcurves(ob):
            for k in fc.keyframe_points:
                k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
                if int(k.co.x) + 1 in starts:
                    k.interpolation = "CONSTANT"
    sc.camera = cam
    return cam


# ---------------------------------------------------------------- 7. face lights on close shots (torch-motivated warm key)
def face_lights():
    for name, loc, rng, energy in (("Key S3", (43.0, -13.0, 3.2), [S["s3"]], 120), ("Key S9", (41.0, -42.6, 2.8), [S["s9"]], 160),
                                   ("Key S11", (35.5, -13.8, 2.8), [(1148, 1250)], 110), ("Key S8", (34.5, -60, 2.8), [S["s8"]], 160),
                                   ("Key Top", (CX + 5.5, -5.0, 31.4), [S["s1"], S["s2"]], 120), ("Key Top N", (CX + 4.5, 6.5, 31), [S["s10"]], 140),
                                   ("Key Ladder", (CX + 1.0, 11.0, 27.0), [(1049, 1095)], 90)):
        ld = bpy.data.lights.new(name, "POINT"); ld.color = (1.0, 0.55, 0.22); ld.shadow_soft_size = 0.6
        lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
        for f in range(1, F_END + 2):
            pass
        ld.energy = energy
        vis(lo, rng)


def render_settings():
    r = sc.render
    r.resolution_x, r.resolution_y = 1440, 2560
    r.resolution_percentage = int(opt("--pct", "100"))
    r.fps = FPS
    sc.frame_start, sc.frame_end = 1, F_END
    r.use_motion_blur = False
    r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95
    r.use_overwrite = False; r.use_placeholder = True
    r.filepath = os.path.join(HERE, "render", "frames", "f_")


def soften_fire():
    m = bpy.data.materials.get("K Fire")
    if not m:
        return
    for n in m.node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs["Strength"].default_value = 3.2
        if n.type == "VALTORGB":
            n.color_ramp.elements[0].color = (1.0, 0.50, 0.12, 1)
            n.color_ramp.elements[1].color = (0.85, 0.12, 0.01, 1)


def perf():
    """Render cost (Colab profile 2026-11-15): ~125 shadow-casting torch lights overflowed EEVEE's shadow pool. Only the
    deck fire bowls, path fires, key lights and suns cast shadows; every other flame light is shadowless."""
    sc.eevee.shadow_pool_size = "2048"
    n = 0
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type != "SUN":
            keep = o.name.startswith("Key ")          # shadows come from the suns + one or two key lights per shot
            o.data.use_shadow = keep
            n += not keep
    print("PERF shadowless lights:", n)
    # sea: lighter FFT grids (the chop layer is fine detail; the shader ripples carry the rest)
    sea = bpy.data.objects["K Sea"]
    sea.modifiers["Ocean"].resolution = 13
    sea.modifiers["Chop"].resolution = 11
    # temple: 3.6 M faces -> ~40 % (the 4K base colour + normal map carry the carving)
    t = bpy.data.objects["K Temple Meshy"]
    if len(t.data.polygons) > 2_000_000:
        d = t.modifiers.new("dec", "DECIMATE"); d.ratio = 0.4
        dg = bpy.context.evaluated_depsgraph_get()
        m2 = bpy.data.meshes.new_from_object(t.evaluated_get(dg), depsgraph=dg)
        t.modifiers.clear(); old = t.data; t.data = m2; bpy.data.meshes.remove(old)
        print("PERF temple faces", len(m2.polygons))
    sc.eevee.taa_render_samples = int(opt("--samples", "16"))


CUTS = os.path.join(os.path.dirname(HERE), "voice_vs", "compact_cuts.json")


def retime_map():
    """Voice gaps were compacted after the picture was keyed (scorer: no voice gap > 150 ms). Every key after a cut
    moves earlier by the silence removed before it. Returns f -> f'."""
    cuts = json.load(open(CUTS)) if os.path.exists(CUTS) else []
    def m(f):
        t = (f - 1) / FPS
        s = 0.0
        for a, r in cuts:
            if t >= a + r:
                s += r
            elif t > a:
                s += t - a
        return f - round(s * FPS)
    return m


def retime():
    m = retime_map()
    n = 0
    for act in bpy.data.actions:
        bags = []
        if hasattr(act, "layers") and act.layers:
            for ly in act.layers:
                for stp in ly.strips:
                    bags += list(stp.channelbags)
            fcs = [fc for b in bags for fc in b.fcurves]
        else:
            fcs = list(act.fcurves)
        for fc in fcs:
            for k in fc.keyframe_points:
                f0 = k.co.x
                f1 = m(int(round(f0)))
                d = f1 - round(f0)
                if d:
                    k.co.x += d; k.handle_left.x += d; k.handle_right.x += d; n += 1
            fc.update()
    sc.frame_end = m(F_END)
    print("RETIME keys moved", n, "frame_end", sc.frame_end)


def build():
    for o in [o for o in bpy.data.objects if o.name.startswith("Preview") or o.name == "PCam"]:
        bpy.data.objects.remove(o)
    lighting()
    soften_fire()
    sea_keys()
    temple_build_mask()
    top_deck()
    crown_keys()
    R = load_cast()
    cast_keys(R)
    cam = camera()
    crowds()
    camp_path()
    set_vis()
    face_lights()
    follow_light()
    storm.rain(cam)
    perf()
    retime()
    render_settings()


if __name__ == "__main__":
    build()
    if opt("--save"):
        bpy.ops.wm.save_as_mainfile(filepath=opt("--save"))
    if opt("--stills"):
        out = opt("--out", os.path.join(HERE, "out", "stills"))
        os.makedirs(out, exist_ok=True)
        sc.render.use_overwrite = True; sc.render.use_placeholder = False
        for f in [int(x) for x in opt("--stills").split(",")]:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(out, "s_%04d.jpg" % f)
            bpy.ops.render.render(write_still=True)
    print("SHORT BUILD DONE")
