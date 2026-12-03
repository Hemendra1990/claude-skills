# lib_b.py - helpers for shots 10-19 (group B). Built on shotlib; does not change shared files.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *

IDLE = ["40_10", "18_08", "19_08", "77_02", "141_20"]
LONG = {"40_10": 6215, "18_08": 2087, "19_08": 2087, "77_02": 938, "141_20": 764, "13_28": 4122, "13_04": 4760, "18_10": 1806,
        "22_12": 305, "02_01": 344, "79_69": 818, "13_27": 4170}


# ---------------------------------------------------------------- people
def on_boat(rig, boat, x, y, z, yaw=0.0):
    """Parent a character to a (moving) boat root; x, y, z, yaw in the boat's own frame."""
    rig.parent = boat; rig.matrix_parent_inverse.identity()
    rig.location = (x, y, z); rig.rotation_euler = (0, 0, math.radians(yaw))
    return rig


def idle(rig, f0, n, rnd, clips=IDLE, step=4, src=None, clip=None):
    """Bake a random idle/talk/wait clip (random offset into long clips) over n frames from f0."""
    clip = clip or rnd.choice(clips)
    hi = LONG.get(clip, 300)
    if src is None and hi > 400:
        src = rnd.randint(200, max(201, hi - step * n - 10))
    act(rig, clip, f0, nframes=n, src=src, step=step)
    return clip


def overlay(jobs, f0, f1, every=1):
    """Hand-key layer on top of baked mocap: for each frame, evaluate the clip, let fn(rig, f) move bones in character
    space (poses.*), and key the listed bones. jobs: [(rig, fn, bones), ...]. Listed bones the clip does not animate
    (spine04, neck02, upperarm02, lowerarm02 ...) are reset to rest before fn each frame, so relative turns never pile up."""
    sc = bpy.context.scene
    still = []
    for rig, fn, bones in jobs:
        have = set()
        if rig.animation_data and rig.animation_data.action:
            for fc in RT._fcurves(rig.animation_data.action):
                if fc.data_path.endswith(".rotation_quaternion") and 'pose.bones["' in fc.data_path:
                    have.add(fc.data_path.split('"')[1])
        still.append([b for b in bones if b not in have])
    for f in range(f0, f1 + 1, every):
        sc.frame_set(f)
        for (rig, fn, bones), st in zip(jobs, still):
            for b in st:
                pb = rig.pose.bones[b]; pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0)
            fn(rig, f)
            keep_head_scale(rig)
            for b in bones:
                pb = rig.pose.bones[b]
                pb.rotation_mode = "QUATERNION"
                pb.keyframe_insert("rotation_quaternion", frame=f)


ARM_L = ["clavicle.L", "upperarm01.L", "upperarm02.L", "lowerarm01.L", "lowerarm02.L", "wrist.L"]
ARM_R = [b.replace(".L", ".R") for b in ARM_L]
SPINE = ["spine05", "spine04", "spine03", "spine02", "spine01"]
NECK = ["neck01", "neck02", "neck03", "head"]


def wave_fn(side="R", phase=0.0, speed=0.55, amp=0.45, start=None, ramp=6):
    """Arm raised, forearm swinging side to side, palm forward (a greeting/farewell wave)."""
    def fn(rig, f):
        w = 1.0 if start is None else max(0.0, min(1.0, (f - start) / ramp))
        if w <= 0:
            return
        s = math.sin(f * speed + phase)
        up = Vector((0.55, -0.25, 0.80)).lerp(Vector((0.18, -0.05, -1.0)), 1 - w)
        lo = Vector((0.25 + amp * s, -0.25, 1.0)).lerp(Vector((0.12, -0.2, -1.0)), 1 - w)
        poses.arm(rig, side, tuple(up), tuple(lo), palm=(0.0, -1.0, 0.1))
    return fn


def set_hand(rig, side, amount=0.0, thumb=0.0):
    """Static finger pose (fingers are not keyed by mocap): reset to the flat rest, then curl once."""
    s_ = poses.S(side)
    for pb in rig.pose.bones:
        if pb.name.startswith("finger") and pb.name.endswith(s_):
            pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0)
    if amount or thumb:
        poses.curl(rig, side, amount, thumb=thumb)


def float_on(o, boat, z=0.03):
    """Unparent a wake/foam sheet from a pitching hull: follow the boat's x/y only, stay flat on the water."""
    o.parent = None
    c = o.constraints.new("COPY_LOCATION"); c.target = boat; c.use_z = False
    o.location = (0, 0, z)
    return o


def fix_drops():
    """shotlib.spray builds its droplet with the -500 m offset baked into the mesh, so every instanced droplet rendered
    tens of metres under the water. Move the geometry back onto the object origin."""
    for ob in bpy.data.objects:
        if ob.name.startswith("_drop") and ob.type == "MESH":
            me = ob.data
            c = sum((v.co for v in me.vertices), Vector()) / max(1, len(me.vertices))
            if c.length > 1.0:
                for v in me.vertices:
                    v.co -= c
                ob.location = c


def bake_fx(lo, hi):
    """Particle caches default to frames 1-250: set every system's cache to the shot range and bake it."""
    fix_drops()
    for ob in bpy.data.objects:
        for m in ob.modifiers:
            if m.type == "PARTICLE_SYSTEM":
                pc = m.particle_system.point_cache
                pc.frame_start = lo; pc.frame_end = hi
    bpy.context.scene.frame_set(lo)
    try:
        bpy.ops.ptcache.bake_all(bake=True)
        print("FX baked", lo, hi)
    except Exception as e:
        print("FX BAKE FAILED", e)


def lean_fn(fwd=25.0, nod=20.0, yaw=0.0, f_in=None, ramp=10):
    """Lean over a rail and look down (spine + head), ramped in from f_in."""
    def fn(rig, f):
        w = 1.0 if f_in is None else max(0.0, min(1.0, (f - f_in) / ramp))
        poses.spine(rig, fwd=fwd * w, yaw=yaw * w)
        poses.head(rig, nod=nod * w)
    return fn


def rail_hands_fn(z_rail_local, reach_y=-0.42, spread=0.24, side_out=0.0):
    """Both hands resting on a rail in front (character space target: y forward = -Y)."""
    def fn(rig, f):
        for side, sx_ in (("L", 1), ("R", -1)):
            tgt = Vector((sx_ * spread + side_out, reach_y, z_rail_local))
            poses.reach(rig, side, tgt, hint=(1.0, 0.3, -0.4))
            poses.palm_to(rig, side, (0, 0, -1))
    return fn


# ---------------------------------------------------------------- props / effects
def hand_fan(rig, bone="wrist.R", name="HandFan", off=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), size=1.0):
    """Bengali palm-leaf hand fan (taal pakha): flat round leaf on a short handle; grip at the object origin, handle
    along local +Y. Parented to `bone` (bone-parent sits at the bone TAIL; off/rot fine-tune in bone space)."""
    leaf = W.mat(name + ".leaf", "#c9a35a", rough=0.8, vary=0.12, vary_scale=6.0)
    rim = W.mat(name + ".rim", "#8a3a22", rough=0.6)
    r = 0.15 * size
    parts = [W.cyl(name + ".l", (0, 0.10 * size + r, 0), r, 0.008, leaf, rot=(0, 0, 0), seg=28),
             W.cyl(name + ".r", (0, 0.10 * size + r, 0), r * 1.04, 0.006, rim, rot=(0, 0, 0), seg=28),
             W.cyl(name + ".h", (0, 0.06 * size, 0), 0.011, 0.20 * size, rim, rot=(math.pi / 2, 0, 0), seg=10)]
    o = W.join(parts, name)
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bone
    o.location = off; o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o


def plane_emitter(name, loc, size=(1, 1), normal=(0, 0, 1), parent=None):
    """One-sided emitter quad: particles leave along `normal`. With a parent, loc and normal are in the PARENT's frame."""
    hx, hy = size[0] / 2, size[1] / 2
    o = W.from_pydata(name, [(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0)], [(0, 1, 2, 3)], None)
    q = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
    if parent:
        o.parent = parent; o.matrix_parent_inverse.identity()
    o.rotation_euler = q.to_euler(); o.location = loc
    return o


def water_plane(z=0.0, size=4000.0, name="WaterPlane"):
    """Single-face river surface (no thickness): edge-on and invisible when the camera sits exactly on it."""
    h = size / 2
    o = W.from_pydata(name, [(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [(0, 1, 2, 3)], E.water_mat(name + ".mat"))
    o.location.z = z
    return o


def murk_box(loc, size, color=(0.36, 0.40, 0.22), density=0.22, aniso=0.3, name="Murk"):
    """Murky river water volume (green-brown silt) for under-water views."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    v = N.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = color + (1,); v.inputs["Density"].default_value = density
    v.inputs["Anisotropy"].default_value = aniso
    v.inputs["Absorption Color"].default_value = (0.25, 0.22, 0.10, 1)
    L.new(v.outputs[0], N["Material Output"].inputs["Volume"])
    return W.box(name, loc, size, m)


def sun_dir_rot(elev, rot):
    a = math.radians(rot); el = math.radians(elev)
    d = Vector((math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el)))
    return (-d).to_track_quat("-Z", "Y").to_euler()


def sun_keys(keys):
    """keys: [(frame, elev, rot, energy, (r,g,b)), ...] - time-lapse sun arc."""
    sun = bpy.data.objects["GS_Sun"]
    prev = None
    for f, el, ro, en, col in keys:
        e = sun_dir_rot(el, ro)
        if prev is not None:                 # keep euler continuous
            e.make_compatible(prev)
        prev = e
        sun.rotation_euler = e; sun.keyframe_insert("rotation_euler", frame=f)
        sun.data.energy = en; sun.data.keyframe_insert("energy", frame=f)
        sun.data.color = col; sun.data.keyframe_insert("color", frame=f)
    return sun


def boat_rock(root, f0, f1, base_loc, yaw, amp_z=0.04, roll=0.6, pitch=0.4, every=6, seed=0, tilt=(0.0, 0.0), z_fn=None):
    """Gentle wave rocking keyed on a boat root (static position)."""
    for f in range(f0, f1 + 1, every):
        z = base_loc[2] if z_fn is None else z_fn(f)
        key(root, f, loc=(base_loc[0], base_loc[1], z + amp_z * math.sin(f * 0.33 + seed)),
            rot=(tilt[0] + pitch * math.sin(f * 0.19 + seed * 1.7), tilt[1] + roll * math.sin(f * 0.23 + seed), yaw))


def spin(ob, f0, f1, axis=1, rev_per_s=4.0):
    """Linear spin on a local axis (rotation_euler index), e.g. propellers."""
    r0 = list(ob.rotation_euler)
    ob.rotation_euler[axis] = r0[axis]; ob.keyframe_insert("rotation_euler", index=axis, frame=f0)
    ob.rotation_euler[axis] = r0[axis] + 2 * math.pi * rev_per_s * (f1 - f0) / FPS; ob.keyframe_insert("rotation_euler", index=axis, frame=f1)
    linear(ob)


def gate(lp, side="port", y=0.0, w=1.0):
    """Open a boarding gate in the launch's lower rail (port = -X side)."""
    x0, x1 = (-3.6, -2.6) if side == "port" else (2.6, 3.6)
    return cut_gap(lp["structure"], (x0, y - w / 2, 1.15), (x1, y + w / 2, 2.05))


def far_ferries(seed, n=5, area=((-400, 400), (300, 1400)), z=0.0, variants=(0, 1, 2), moving=None):
    """Distant launches as cheap instances (dressing)."""
    rr = random.Random(seed); out = []
    names = {0: "P_Launch", 1: "P_Launch_v1", 2: "P_Launch_v2"}
    for i in range(n):
        v = rr.choice(variants)
        out.append(inst("boats", names[v], (rr.uniform(*area[0]), rr.uniform(*area[1]), z), yaw=rr.uniform(0, 360)))
    return out


# ---------------------------------------------------------------- foam (UV-driven, reliable in EEVEE)
def _foam_mat(name, scale=2.2, density=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.93, 0.95, 0.96, 1); b.inputs["Roughness"].default_value = 0.55
    b.inputs["Emission Color"].default_value = (0.9, 0.93, 0.95, 1); b.inputs["Emission Strength"].default_value = 0.08
    uv = N.new("ShaderNodeUVMap"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sep.inputs[0])
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.65
    nz.noise_dimensions = "4D"
    d = nz.inputs["W"].driver_add("default_value"); d.driver.expression = "frame * 0.05"
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    # across: 1 at the centre line of the strip, 0 at its edges;  along: 1 at the source, 0 at the far end
    ax = N.new("ShaderNodeMath"); ax.operation = "SUBTRACT"; ax.inputs[1].default_value = 0.5; L.new(sep.outputs[0], ax.inputs[0])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(ax.outputs[0], ab.inputs[0])
    acr = N.new("ShaderNodeMapRange"); acr.inputs["From Min"].default_value = 0.5; acr.inputs["From Max"].default_value = 0.1
    L.new(ab.outputs[0], acr.inputs["Value"])
    alg = N.new("ShaderNodeMapRange"); alg.inputs["From Min"].default_value = 1.0; alg.inputs["From Max"].default_value = 0.0
    L.new(sep.outputs[1], alg.inputs["Value"])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(acr.outputs[0], m1.inputs[0]); L.new(alg.outputs[0], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; L.new(m1.outputs[0], m2.inputs[0]); L.new(nz.outputs["Fac"], m2.inputs[1])
    th = N.new("ShaderNodeMapRange"); th.inputs["From Min"].default_value = 0.24 / density; th.inputs["From Max"].default_value = 0.36 / density
    L.new(m2.outputs[0], th.inputs["Value"])
    L.new(th.outputs[0], b.inputs["Alpha"])
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    return m


def _strip(verts, faces, uvs, p0, d, length, w0, w1, nseg=24):
    """Append a strip from p0 along unit direction d (2D), widths w0 -> w1, UV u across, v along (0 at the source)."""
    perp = Vector((-d[1], d[0]))
    base = len(verts)
    for i in range(nseg + 1):
        t = i / nseg; c = Vector(p0) + Vector(d) * length * t; w = w0 + (w1 - w0) * t
        for k, u in ((0, 0.0), (1, 1.0)):
            q = c + perp * w * (u - 0.5)
            verts.append((q.x, q.y, 0.0)); uvs.append((u, t))
    for i in range(nseg):
        a = base + i * 2
        faces.append((a, a + 1, a + 3, a + 2))


def foam_v(name, boat, apex, half_angle=19.0, length=30.0, w0=0.6, w1=4.0, z=0.03, wash=None, density=1.0):
    """Kelvin-style V of foam from `apex` (boat frame, e.g. the stem), arms spreading backward (-Y); optional central
    prop-wash band wash=(start_y, length, w0, w1). Follows the boat in x/y, lies flat on the water."""
    verts, faces, uvs = [], [], []
    a = math.radians(half_angle)
    for sxx in (1, -1):
        _strip(verts, faces, uvs, apex, (math.sin(a) * sxx, -math.cos(a)), length, w0, w1)
    if wash:
        _strip(verts, faces, uvs, (apex[0], wash[0]), (0.0, -1.0), wash[1], wash[2], wash[3])
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    me.materials.append(_foam_mat("FoamV", density=density))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    float_on(o, boat, z)
    return o


def particles(emitter_obj, f0, f1, rate=2500, size=0.12, speed=(6.0, 3.0), life=22, name="Puff", gravity=1.0,
              color=(0.95, 0.97, 1.0), rough=0.6, emit=0.15, drop_name=None, alpha=1.0, seed=0):
    """Like shotlib.spray but with its own droplet colour (mud puffs, dust, brown spray); droplet mesh centred."""
    ps_mod = emitter_obj.modifiers.new(name, "PARTICLE_SYSTEM")
    ps = ps_mod.particle_system; st = ps.settings; ps.seed = seed
    st.count = int(rate * (f1 - f0) / FPS); st.frame_start = f0; st.frame_end = f1; st.lifetime = life; st.lifetime_random = 0.5
    st.normal_factor = speed[0]; st.factor_random = speed[1]; st.effector_weights.gravity = gravity
    st.particle_size = size; st.size_random = 0.6
    dn = drop_name or ("_drop_" + name)
    drop = bpy.data.objects.get(dn)
    if drop is None:
        m = bpy.data.materials.new(dn); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = tuple(color) + (1,); b.inputs["Roughness"].default_value = rough
        b.inputs["Emission Color"].default_value = tuple(color) + (1,); b.inputs["Emission Strength"].default_value = emit
        if alpha < 1.0:
            b.inputs["Alpha"].default_value = alpha
            try:
                m.surface_render_method = "DITHERED"
            except Exception:
                pass
        drop = W.sphere(dn, (0, 0, 0), (1, 1, 1), m, seg=8, rings=5)
        drop.location = (0, 0, -500)
    drop.hide_render = False
    st.render_type = "OBJECT"; st.instance_object = drop; st.use_rotations = False
    emitter_obj.show_instancer_for_render = False
    return ps
