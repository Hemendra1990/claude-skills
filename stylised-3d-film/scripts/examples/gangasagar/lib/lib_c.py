# lib_c.py - helpers for group C shots 20-27 (bridge, survey, dream train, back to Gopal).
# Own helpers only; shared files (shotlib, env, wkit, props, cast) are not edited.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import bmesh

IDLE = ["40_10", "18_08", "19_08", "77_02", "141_20"]
LONG = ("40_10", "18_08", "19_08", "13_28", "79_69")


# ---------------------------------------------------------------- ground
def shore(name="Shore", y_edge=30.0, site_z=1.0, beach=26.0, length=1600.0, depth=420.0, pad=(60.0, 70.0), res=(200, 120),
          col="#c2a374", seed=3):
    """Mainland shore: land toward -Y, water toward +Y. A flat levelled work pad (|x| < pad[0], y_edge-beach-pad[1] < y <
    y_edge-beach) at site_z, gentle fbm elsewhere, beach sloping into the water from y_edge-beach to y_edge."""
    def h(x, y):
        d = y_edge - y
        if d < 0:
            return -1.2 + 0.03 * d
        if d < beach:
            t = d / beach
            return -0.35 + t * (site_z + 0.35) + 0.05 * E.fbm(x, y, 0.08, 2, seed) * t
        far = max(0.0, abs(x) - pad[0]) + max(0.0, (y_edge - beach - pad[1]) - y)
        k = min(1.0, far / 30.0)
        return site_z + k * (0.5 * E.fbm(x, y, 0.02, 3, seed) + 0.25 * k)
    m = E.sand_mat(name + ".sand", col, wet="#8f7a5c", wet_z=0.25)
    return E.terrain(name, (length, depth), res, h, m, (0, y_edge - depth / 2 + 40, 0))


# ---------------------------------------------------------------- cast helpers
def place_posed(rig, x, y, yaw, z):
    """Hand-posed character: feet (lowest posed vertex) on z."""
    rig.location = (x, y, 0.0); rig.rotation_euler = (0, 0, math.radians(yaw))
    poses.ground(rig)
    rig.location.z += z
    return rig


def extras(lst, f0, f1, seed=1, surf=None):
    """lst: [(cast name, (x, y), yaw, clip or None), ...] idle/talk mocap with random offsets; feet on the raycast
    surface (or surf(x, y))."""
    rnd = random.Random(seed); out = []
    for i, (nm, (x, y), yaw, clip) in enumerate(lst):
        r = cast(nm, as_name="X%d_%s" % (i, nm))
        z = surf(x, y) if surf else ground_z(x, y)
        place(r, x, y, yaw=yaw, z=z)
        c = clip or rnd.choice(IDLE)
        act(r, c, f0, nframes=f1 - f0 + 1, src=rnd.randint(200, 1200) if c in LONG else None)
        out.append(r)
    return out


def body_meshes(rig):
    return [c for c in rig.children if c.type == "MESH" and not c.hide_render]


def head_top(rig):
    """(top point, half width x, half depth y) of the head in rig space at the current frame/pose."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    inv = rig.matrix_world.inverted()
    pts = []
    for o in body_meshes(rig):
        ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = inv @ o.matrix_world
        pts += [mw @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    top = max(p.z for p in pts)
    cap = [p for p in pts if p.z > top - 0.10]
    cx = sum(p.x for p in cap) / len(cap); cy = sum(p.y for p in cap) / len(cap)
    band = [p for p in pts if top - 0.16 < p.z < top - 0.06]
    hx = max(abs(p.x - cx) for p in band); hy = max(abs(p.y - cy) for p in band)
    return Vector((cx, cy, top)), hx, hy


def hard_hat(rig, col="#f2b81b", f=None):
    """Builder's hard hat (dome + brim + ridge) sitting on the head, parented to the head bone."""
    if f is not None:
        bpy.context.scene.frame_set(f)
    top, hx, hy = head_top(rig)
    m = W.mat("HardHat_" + col, col, rough=0.35, spec=0.6, vary=0.03)
    rx, ry = hx + 0.022, hy + 0.03
    b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=28, v_segments=14, radius=1.0)
    bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < -0.05], context="VERTS")
    bmesh.ops.scale(b, vec=(rx, ry, 0.15), verts=b.verts)
    dome = W._obj("HatDome", b, m)
    brim = W.cyl("HatBrim", (0, 0, 0.0), 1.0, 0.012, m, seg=28)
    brim.scale = (rx + 0.03, ry + 0.035, 1.0); brim.location = (0, -0.015, 0.0)
    ridge = W.box("HatRidge", (0, 0, 0.0), (0.03, ry * 2.0, 0.05), m, bevel=0.01)
    ridge.scale = (1, 1, 1); ridge.location = (0, 0, 0.12)
    for o in (brim, ridge):
        bpy.context.view_layer.update()
    hat = W.join([dome, brim, ridge], "HardHat_%s" % rig.name)
    base = top - Vector((0, 0, 0.085))
    hat.matrix_world = rig.matrix_world @ Matrix.Translation(base)
    mw = hat.matrix_world.copy()
    hat.parent = rig; hat.parent_type = "BONE"; hat.parent_bone = "head"
    hat.matrix_world = mw
    return hat


def clap(rig, f0, f1, period=9, seed=0, hold=None):
    """Hand-keyed applause: hands meet in front of the chest every `period` frames, small spine/head bob."""
    rnd = random.Random(seed)
    poses.relaxed(rig)
    sh = (poses.head_of(rig, "upperarm01.L") + poses.head_of(rig, "upperarm01.R")) * 0.5
    c = sh + Vector((0.0, -0.36, -0.22))
    f = f0; i = 0
    ph = rnd.randint(0, period - 1)
    f = f0 - ph
    while f <= f1 + period:
        for frac, gap in ((0.0, 0.17), (0.5, 0.045)):
            ff = int(f + frac * period)
            poses.relaxed(rig)
            poses.spine(rig, fwd=2.0 + (1.5 if frac else 0.0), yaw=rnd.uniform(-4, 4))
            poses.head(rig, nod=rnd.uniform(-4, 3), yaw=rnd.uniform(-8, 8))
            for side, sx in (("L", 1), ("R", -1)):
                poses.reach(rig, side, c + Vector((sx * gap, 0, 0.02 * sx * (1 if frac else -1))), hint=(1.0, 0.3, -0.6))
                poses.palm_to(rig, side, (-sx, -0.25, 0.1))
                poses.curl(rig, side, 6.0, thumb=4.0)
            key_all(rig, ff)
        f += period; i += 1


def key_all(rig, f):
    """Key every bone's rotation at f, keeping quaternion signs continuous with the previous key (no flips through 0)."""
    keep_head_scale(rig)
    prev = rig.get("_qprev", {})
    new = {}
    for pb in rig.pose.bones:
        q = pb.rotation_quaternion.copy()
        p = prev.get(pb.name)
        if p is not None and q.dot(Quaternion(p)) < 0:
            q.negate(); pb.rotation_quaternion = q
        new[pb.name] = list(q)
        pb.keyframe_insert("rotation_quaternion", frame=f)
    rig["_qprev"] = new


def key_pose(rig, f, fn, *a, **kw):
    out = fn(rig, *a, **kw)
    key_all(rig, f)
    return out


def face_keys(rig, f, **units):
    """Key raw face shape keys (names as in the MPFB face rig, e.g. mouth_corner_puller -> x_mouth-corner-puller)."""
    for b in body_meshes(rig):
        if not b.data.shape_keys:
            continue
        ks = b.data.shape_keys.key_blocks
        for k, v in units.items():
            nm = "x_" + k.replace("_", "-")
            for cand in (nm, k):
                if cand in ks:
                    ks[cand].value = v; ks[cand].keyframe_insert("value", frame=f)
                    break


def recolor(rig, part, hexcol, amount=0.9):
    """Re-dye one garment of this cast copy (materials are per copy): part = mesh suffix, e.g. 'shirt', 'kurta', 'vest'."""
    for c in rig.children:
        if c.type != "MESH" or not c.name.split(".")[1:2] == [part] and not c.name.endswith("." + part):
            continue
        for s in c.material_slots:
            m = s.material
            if not m or not m.use_nodes:
                continue
            N, L = m.node_tree.nodes, m.node_tree.links
            b = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
            if b is None:
                continue
            inp = b.inputs["Base Color"]
            if inp.links:
                src = inp.links[0].from_socket
                mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "COLOR"
                mx.inputs["Factor"].default_value = amount
                L.new(src, mx.inputs[6]); mx.inputs[7].default_value = W.srgb(hexcol); L.new(mx.outputs[2], inp)
            else:
                inp.default_value = W.srgb(hexcol)


# ---------------------------------------------------------------- materials
def emit_mat(name, col, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL":
            N.remove(n)
    e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = col if len(col) == 4 else W.srgb(col)
    e.inputs["Strength"].default_value = strength
    L.new(e.outputs[0], N["Material Output"].inputs["Surface"])
    return m


def _dither(m, blended=False):
    for k, v in (("surface_render_method", "BLENDED" if blended else "DITHERED"), ("blend_method", "BLEND" if blended else "HASHED")):
        try:
            setattr(m, k, v)
        except Exception:
            pass


def fade_materials(mats, keys, name="fade"):
    """Insert a keyed opacity (1 = solid, 0 = gone) in front of each material's surface output.
    keys: [(frame, opacity), ...]."""
    done = []
    for m in mats:
        if m is None or m in done or not m.use_nodes:
            continue
        done.append(m)
        N, L = m.node_tree.nodes, m.node_tree.links
        out = [n for n in N if n.type == "OUTPUT_MATERIAL"]
        if not out or not out[0].inputs["Surface"].links:
            continue
        out = out[0]; src = out.inputs["Surface"].links[0].from_socket
        tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); val = N.new("ShaderNodeValue"); val.name = name
        L.new(val.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2])
        L.new(mx.outputs[0], out.inputs["Surface"])
        for f, v in keys:
            val.outputs[0].default_value = v; val.outputs[0].keyframe_insert("default_value", frame=f)
        _dither(m)
    return done


def coll_materials(colls):
    ms = []
    for c in colls:
        for o in c.all_objects:
            for s in getattr(o, "material_slots", []):
                if s.material and s.material not in ms:
                    ms.append(s.material)
    return ms


def blueprint_mat(name, front_keys, fill_keys=None, col=(0.25, 0.85, 1.0, 1.0), strength=6.0, axis=1, soft=40.0, wire=True):
    """Glowing blueprint lines: visible where world position[axis] < front (keyed in metres), with a bright leading
    edge. fill_keys: (frame, alpha) of a translucent fill (for the solid copy, wire=False)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL":
            N.remove(n)
    out = N["Material Output"]
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    front = N.new("ShaderNodeValue"); front.name = "front"
    for f, v in front_keys:
        front.outputs[0].default_value = v; front.outputs[0].keyframe_insert("default_value", frame=f)
    d = N.new("ShaderNodeMath"); d.operation = "SUBTRACT"; L.new(front.outputs[0], d.inputs[0]); L.new(sep.outputs[axis], d.inputs[1])
    vis = N.new("ShaderNodeMath"); vis.operation = "GREATER_THAN"; vis.inputs[1].default_value = 0.0; L.new(d.outputs[0], vis.inputs[0])
    # leading-edge glow: 1 at the front, fading over `soft` metres behind it
    edge = N.new("ShaderNodeMapRange"); edge.inputs["From Min"].default_value = 0.0; edge.inputs["From Max"].default_value = soft
    edge.inputs["To Min"].default_value = 3.0; edge.inputs["To Max"].default_value = 1.0; L.new(d.outputs[0], edge.inputs["Value"])
    st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = strength; L.new(edge.outputs[0], st.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = col; L.new(st.outputs[0], em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    fac = vis
    if fill_keys is not None:
        a = N.new("ShaderNodeValue"); a.name = "fill"
        for f, v in fill_keys:
            a.outputs[0].default_value = v; a.outputs[0].keyframe_insert("default_value", frame=f)
        mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; L.new(vis.outputs[0], mul.inputs[0]); L.new(a.outputs[0], mul.inputs[1])
        fac = mul
    mx = N.new("ShaderNodeMixShader"); L.new(fac.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    _dither(m)
    return m


# ---------------------------------------------------------------- eyepiece
def eyepiece(cam, lens, aspect=540 / 960, d=0.08, frac=0.485, cross=0.0012):
    """Black mask with a round hole + thin crosshair + stadia ticks, parented in front of the camera (built in the world)."""
    hv = d * 12.0 / lens; hh = hv * aspect                   # half height / half width of the view at distance d
    R = frac * 2 * hh                                        # circle radius (frac of the frame width)
    o = W.box("Eyepiece", (0, 0, 0), (hh * 2.4, hv * 2.4, 0.0001), None)
    m = bpy.data.materials.new("EyepieceMask"); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL":
            N.remove(n)
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    def math(op, a, b=None, v=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        if isinstance(a, float):
            n.inputs[0].default_value = a
        else:
            L.new(a, n.inputs[0])
        if b is not None:
            if isinstance(b, float):
                n.inputs[1].default_value = b
            else:
                L.new(b, n.inputs[1])
        return n.outputs[0]
    x, y = sep.outputs[0], sep.outputs[1]
    r = math("SQRT", math("ADD", math("MULTIPLY", x, x), math("MULTIPLY", y, y)))
    # binary alpha (dithered transparency stays noise-free): outside the circle, a thin ring just inside the edge,
    # the crosshair and the stadia ticks are black; everything else is clear
    outside = math("GREATER_THAN", r, R)
    ring = math("LESS_THAN", math("ABSOLUTE", math("SUBTRACT", r, 0.975 * R)), 0.006 * R)
    inside = math("LESS_THAN", r, R)
    w = cross * R / 0.02 * 0.02
    hx = math("LESS_THAN", math("ABSOLUTE", x), w); hy = math("LESS_THAN", math("ABSOLUTE", y), w)
    line = math("MULTIPLY", math("MAXIMUM", hx, hy), inside)
    st1 = math("MULTIPLY", math("LESS_THAN", math("ABSOLUTE", math("SUBTRACT", math("ABSOLUTE", y), 0.35 * R)), w), math("LESS_THAN", math("ABSOLUTE", x), 0.12 * R))
    a = math("MAXIMUM", math("MAXIMUM", outside, ring), math("MAXIMUM", line, st1))
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(a, mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    _dither(m)
    o.data.materials.append(m)
    o.parent = cam; o.location = (0, 0, -d); o.rotation_euler = (0, 0, 0)
    o.visible_shadow = False
    return o


# ---------------------------------------------------------------- props
def pier_line(n=106, start=0.0, pitch=45.0, x=0.0, stage="P_Pier_s2", lod_from=10):
    out = []
    for k in range(n):
        st = stage + ("_lod" if stage == "P_Pier_s2" and k >= lod_from else "")
        out.append(inst("bridge", st, (x, start + k * pitch, 0.0)))
    return out


def rail_bridge(n=106, x=0.0, lod_from=10, piers=True):
    objs = []
    for k in range(n):
        if piers:
            objs.append(inst("bridge", "P_Pier_s2_lod" if k >= lod_from else "P_Pier_s2", (x, k * 45.0, 0.0)))
        objs.append(inst("bridge", "P_Span_rail", (x, k * 45.0 + 22.5, 0.0)))
    return objs


def rock(ob, f0, f1, base_loc, yaw, amp=(1.2, 0.8), heave=0.05, step=6, seed=0):
    rr = random.Random(seed); p1, p2, p3 = rr.uniform(0, 6), rr.uniform(0, 6), rr.uniform(0, 6)
    for f in range(f0 - step, f1 + step + 1, step):
        loc = base_loc(f) if callable(base_loc) else base_loc
        yw = yaw(f) if callable(yaw) else yaw
        key(ob, f, loc=(loc[0], loc[1], loc[2] + heave * math.sin(f * 0.19 + p1)),
            rot=(amp[0] * math.sin(f * 0.13 + p2), amp[1] * math.sin(f * 0.17 + p3), yw))


def render_c(opts, look_haze=0.3, mblur=False, shutter=0.5, haze_col=None):
    """shotlib.render with optional motion blur (whip pans)."""
    sc = bpy.context.scene
    n = sc["shot"]
    dbg = os.environ.get("GSC_CAM")                      # debug view: "x,y,z,tx,ty,tz,lens" (stills only)
    if dbg:
        v = [float(t) for t in dbg.split(",")]
        c = bpy.data.objects.new("DbgCam", bpy.data.cameras.new("DbgCam")); sc.collection.objects.link(c)
        c.data.lens = v[6]; c.data.sensor_fit = "VERTICAL"; c.data.sensor_height = 24.0; c.data.clip_start = 0.02
        c.location = v[:3]; c.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat("-Z", "Y").to_euler()
        sc.camera = c
    res = (1080, 1920) if opts["mode"] == "final" else (540, 960)
    E.render_setup(res=res, samples=48 if opts["mode"] == "final" else 16, haze=look_haze)
    if haze_col:                                         # warm aerial haze for sunrise / golden-hour shots
        E.haze_compositor(color=haze_col, amount=look_haze)
    sc.render.use_motion_blur = mblur
    if mblur:
        sc.render.motion_blur_shutter = shutter
        try:
            sc.eevee.motion_blur_steps = 2 if opts["mode"] == "draft" else 4
        except Exception:
            pass
    out = os.path.join(ROOT, "frames", opts["mode"])
    os.makedirs(out, exist_ok=True)
    if opts["save"]:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "anim3d", "blend", "s%02d.blend" % n))
    if opts["still"]:
        for f in opts["still"]:
            sc.frame_set(f); sc.render.filepath = os.path.join(ROOT, "anim3d", "stills", "s%02d_%04d.png" % (n, f))
            bpy.ops.render.render(write_still=True)
            print("STILL", n, f)
        return
    sc.render.filepath = out + "/"
    sc.render.image_settings.file_format = "JPEG" if opts["mode"] == "draft" else "PNG"
    if opts["mode"] == "draft":
        sc.render.image_settings.quality = 88
    bpy.ops.render.render(animation=True)
    print("RENDERED", n, sc.frame_start, sc.frame_end)


# ---------------------------------------------------------------- shared survey geography (shots 22, 23, 26)
# mainland shore: water edge y = 20, beach down from site_z 1.2; theodolite station at (TX, TY) sighting AIM along the
# planned rail alignment x = 0 (rail bridge piers at y = k * 45).
SURVEY = {"TX": 60.0, "TY": -13.0, "SZ": 1.2, "AIM": (0.0, 420.0, 10.0), "Y_EDGE": 20.0, "BEACH": 30.0}


def survey_shore():
    s = SURVEY
    return shore(y_edge=s["Y_EDGE"], site_z=s["SZ"], beach=s["BEACH"], pad=(80.0, 70.0))


def survey_yaw():
    s = SURVEY
    return math.degrees(math.atan2(-(s["AIM"][0] - s["TX"]), s["AIM"][1] - s["TY"]))



# ---------------------------------------------------------------- blueprint line drawings (shot 23)
def _seg(verts, faces, a, b, t):
    """Square-section strut from a to b (thickness t) appended to verts/faces."""
    a = Vector(a); b = Vector(b); d = (b - a)
    if d.length < 1e-6:
        return
    d.normalize()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(up).normalized() * (t / 2); v = d.cross(u).normalized() * (t / 2)
    i0 = len(verts)
    for p in (a, b):
        for s1, s2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            verts.append(tuple(p + u * s1 + v * s2))
    for k in range(4):
        k2 = (k + 1) % 4
        faces.append((i0 + k, i0 + k2, i0 + 4 + k2, i0 + 4 + k))


def bp_span_lines(t, m, name):
    """Line drawing of one 45 m deck-type Warren truss rail span, centred on y = 0 (span root convention)."""
    V, F = [], []
    L = 44.9 / 2
    for x in (-2.6, 2.6):                               # truss planes
        for z in (15.3, 19.3):
            _seg(V, F, (x, -L, z), (x, L, z), t)          # chords
        n = 8
        for i in range(n):
            y0 = -L + 2 * L * i / n; y1 = -L + 2 * L * (i + 0.5) / n; y2 = -L + 2 * L * (i + 1) / n
            _seg(V, F, (x, y0, 15.3), (x, y1, 19.3), t); _seg(V, F, (x, y1, 19.3), (x, y2, 15.3), t)
        _seg(V, F, (x, -L, 15.3), (x, -L, 19.3), t); _seg(V, F, (x, L, 15.3), (x, L, 19.3), t)
    for x in (-3.6, 3.6):                               # deck edges + hand rails
        _seg(V, F, (x, -L, 19.55), (x, L, 19.55), t); _seg(V, F, (x, -L, 20.6), (x, L, 20.6), t * 0.7)
        for i in range(5):
            y = -L + 2 * L * i / 4
            _seg(V, F, (x, y, 19.55), (x, y, 20.6), t * 0.7)
    for x in (-0.838, 0.838):                           # rails
        _seg(V, F, (x, -L, 20.23), (x, L, 20.23), t * 0.8)
    for y in (-L, L):                                   # cross frames
        _seg(V, F, (-3.6, y, 19.55), (3.6, y, 19.55), t); _seg(V, F, (-2.6, y, 15.3), (2.6, y, 15.3), t)
    _seg(V, F, (-3.4, -L + 1.0, 19.55), (-3.4, -L + 1.0, 26.4), t)          # OHE mast + cantilever + contact wire
    _seg(V, F, (-3.4, -L + 1.0, 26.0), (0.3, -L + 1.0, 26.0), t * 0.7)
    _seg(V, F, (0, -L, 25.83), (0, L, 25.83), t * 0.6)
    return W.from_pydata(name, V, F, m, smooth=False)


def bp_pier_lines(t, m, name):
    """Line drawing of one twin-column pier (pile cap, columns, hammerhead), centred on y = 0."""
    V, F = [], []
    def box_edges(x0, x1, y0, y1, z0, z1, tt):
        P = [(x, y, z) for z in (z0, z1) for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        for k in range(4):
            _seg(V, F, P[k], P[(k + 1) % 4], tt); _seg(V, F, P[4 + k], P[4 + (k + 1) % 4], tt); _seg(V, F, P[k], P[4 + k], tt)
    box_edges(-5.5, 5.5, -3.2, 3.2, -0.6, 0.6, t)
    for cx in (-3.2, 3.2):
        seg = 10
        for k in range(seg):                              # column: ring at base + top, 4 silhouette lines
            a1 = 2 * math.pi * k / seg; a2 = 2 * math.pi * (k + 1) / seg
            for z in (0.6, 12.6):
                _seg(V, F, (cx + 1.2 * math.cos(a1), 1.2 * math.sin(a1), z), (cx + 1.2 * math.cos(a2), 1.2 * math.sin(a2), z), t * 0.8)
        for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
            _seg(V, F, (cx + 1.2 * math.cos(a), 1.2 * math.sin(a), 0.6), (cx + 1.2 * math.cos(a), 1.2 * math.sin(a), 12.6), t)
    box_edges(-6.0, 6.0, -1.4, 1.4, 12.6, 14.6, t)
    return W.from_pydata(name, V, F, m, smooth=False)
