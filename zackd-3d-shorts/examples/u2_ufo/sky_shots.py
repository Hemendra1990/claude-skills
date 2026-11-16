"""Sky shots K1-K9 + END on the shared timeline. blender -b out/sky.blend --python sky_shots.py -- [--stills]
Sun toward +X (sky sun_rotation 90 deg); both planes fly +X into the sunset. Camera keys follow the plane roots."""
import bpy, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import timing as T
import shotkit as K
import zd_compat as zc

sc = bpy.context.scene
R = {k: (a, b) for k, a, b in T.ranges("sky")}
ob = bpy.data.objects
cam = K.shot_cam(sc, lens=24.0, clip=(0.3, 300000.0))
cam.data.dof.use_dof = False
CN, U2, G = ob["CONNIE Root"], ob["U2 Root"], ob["Glint"]
SUN = ob["Dusk Sun"]
SKY = sc.world.node_tree.nodes["Sky"]
AIR = 1400.0
V_CN, V_U2 = 4.6, 6.4          # metres per frame (~140 and ~190 m/s)
FIRST, LAST = 1, T.LAST

# glare: only the hot glint streaks (sun disc + specular sheen stay soft)
ng = sc.compositing_node_group
if ng:
    for n in ng.nodes:
        if n.bl_idname == "CompositorNodeGlare":
            for i in n.inputs:
                if i.name == "Threshold" and i.default_value > 5:
                    i.default_value = 90.0
                if i.name == "Strength" and i.default_value > 0.5:
                    i.default_value = 0.8

# flight gear up, props spin
for o in ob:
    if "Gear" in o.name and (o.name.startswith("U2") or o.name.startswith("CONNIE")):
        o.hide_render = True; o.hide_viewport = True
for i in range(1, 5):
    p = ob.get("Connie Prop %d" % i)
    if p:
        d = p.driver_add("rotation_euler", 0).driver
        d.type = "SCRIPTED"; d.expression = "frame * 1.31 + %d" % i


def pos(root, v, z, fr, x0=0.0, y=0.0, pitch=0.0):
    """straight-line flight: x = x0 + v*frame, climbing with pitch (rad)"""
    return Vector((x0 + v * fr * math.cos(pitch), y, z + v * fr * math.sin(pitch)))


def fly(root, shots, v, z, y=0.0, pitch=0.0, x0=0.0):
    for (a, b) in shots:
        for fr in (a, b + 1):
            root.location = pos(root, v, z, fr, x0, y, pitch)
            root.rotation_euler = (0.0, -pitch, 0.0)
            root.keyframe_insert("location", frame=fr); root.keyframe_insert("rotation_euler", frame=fr)


def key_sun(fr, el, energy, alt, cabin=None, glint=None):
    SKY.sun_rotation = math.radians(90.0)
    SKY.sun_elevation = math.radians(el)
    SKY.altitude = alt
    for prop in ("sun_elevation", "sun_rotation", "altitude"):
        SKY.keyframe_insert(prop, frame=fr)
    e = math.radians(el)
    d = Vector((math.cos(e), 0.0, math.sin(e)))
    SUN.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    SUN.keyframe_insert("rotation_euler", frame=fr)
    SUN.data.energy = energy; SUN.data.keyframe_insert("energy", frame=fr)
    if cabin is not None:
        CN["cabin_glow"] = cabin; CN.keyframe_insert('["cabin_glow"]', frame=fr)
    if glint is not None:
        m = G.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        m.default_value = glint; m.keyframe_insert("default_value", frame=fr)


def follow(root_fn, a, b, offs, ats, lenses, step=4, rolls=None):
    """camera = root(fr) + lerp(offsets), look at root(fr) + lerp(ats); keyed every `step` frames with linear curves"""
    keys = []
    n = max(1, b - a)
    frs = list(range(a, b + 1, step))
    if frs[-1] != b:
        frs.append(b)
    for fr in frs:
        t = K.ease((fr - a) / n)
        lerp = lambda A: A[0].lerp(A[1], t) if len(A) == 2 else A[0]
        P = root_fn(fr)
        lens = lenses[0] + (lenses[-1] - lenses[0]) * t
        roll = 0.0 if not rolls else rolls[0] + (rolls[-1] - rolls[0]) * t
        keys.append((fr, P + lerp(offs), P + lerp(ats), lens, None, roll))
    K.cam_keys(cam, keys)


V = Vector
cn_at = lambda fr: V((V_CN * fr, 0.0, AIR))
u2_hi = lambda fr: V((V_U2 * fr, -300.0, AIR + 2600.0))

# Constellation flies in every airliner shot; the U-2 high above, ahead
fly(CN, [R[k] for k in ("K1", "K2", "K3", "K5", "K7")], V_CN, AIR)
fly(U2, [R[k] for k in ("K1", "K2", "K4", "K6", "K7")], V_U2, AIR + 2600.0, y=-300.0, x0=3200.0)

# glint: rides 5 km ahead of the airliner, 2.6 km up (the U-2 seen from below)
def glint_at(fr):
    return cn_at(fr) + V((5200.0, -300.0, 2600.0))
for k in ("K1", "K2", "K7"):
    a, b = R[k]
    for fr in (a, b + 1):
        G.location = glint_at(fr); G.keyframe_insert("location", frame=fr)
G.hide_render = False

# ---- K1 hook: airliner at dusk, fire in the sky above; hold ~2 s, then push up toward the glint
a, b = R["K1"]
key_sun(a, -0.6, 0.0, 6000.0, cabin=1.0, glint=420.0)
hold = a + 60
follow(cn_at, a, hold, [V((-58.0, 20.0, -5.0)), V((-55.0, 19.0, -4.5))], [V((60.0, -6.0, 14.0)), V((62.0, -6.0, 15.0))], [24, 24])
follow(cn_at, hold + 4, b, [V((-55.0, 19.0, -4.5)), V((-40.0, 14.0, 4.0))], [V((62.0, -6.0, 15.0)), V((5200.0, -300.0, 2600.0))], [24, 30])

# ---- K2: over the nose, windscreen frame below, props at the sides, glint ahead
a, b = R["K2"]
key_sun(a, -0.8, 0.0, 6000.0, cabin=1.0, glint=480.0)
follow(cn_at, a, b, [V((2.6, 3.1, 2.4)), V((3.6, 2.9, 2.5))], [V((400.0, -10.0, 85.0)), V((900.0, -60.0, 330.0))], [22, 24])

# ---- K3: airliner at 20,000 ft, golden side light, tracking alongside
a, b = R["K3"]
key_sun(a, 3.0, 5.5, 6000.0, cabin=0.35)
follow(cn_at, a, b, [V((20.0, 47.0, 4.5)), V((-3.0, 43.0, 1.5))], [V((3.0, 0.0, -1.5)), V((0.0, 0.0, -1.5))], [30, 30])

# ---- K4: U-2 above 60,000 ft: darker sky (altitude 18 km), seen from below-side
a, b = R["K4"]
key_sun(a, 3.0, 6.0, 18000.0)
u2_at = lambda fr: V((3200.0 + V_U2 * fr, -300.0, AIR + 2600.0))
follow(u2_at, a, b, [V((-18.0, 34.0, -9.0)), V((-6.0, 30.0, -7.0))], [V((2.0, 0.0, 1.0))], [30, 32])

# ---- K5: the sun sets on the airliner (lamp off, sky dims), cabin windows come up
a, b = R["K5"]
key_sun(a, 1.6, 5.5, 6000.0, cabin=0.3)
key_sun(b, -1.4, 0.0, 6000.0, cabin=1.0)
follow(cn_at, a, b, [V((-46.0, 24.0, 4.5)), V((-38.0, 19.0, 3.0))], [V((30.0, -2.0, 1.0))], [30, 30])

# ---- K6: U-2 at 18 km still in full sun, silver wings blazing; slow orbit from the front quarter
a, b = R["K6"]
key_sun(a, 2.2, 7.0, 18000.0)
follow(u2_at, a, b, [V((-30.0, 12.0, 5.5)), V((-19.0, 15.0, 3.2))], [V((10.0, 0.0, 0.0))], [28, 28], rolls=[-3, 2])

# ---- K7: from the airliner's cockpit roof, looking up: the fiery object; push in
a, b = R["K7"]
key_sun(a, -1.2, 0.0, 6000.0, cabin=1.0, glint=520.0)
follow(cn_at, a, b, [V((11.8, 2.5, 1.0)), V((12.3, 2.25, 1.1))], [V((400.0, -20.0, 140.0)), V((5200.0, -300.0, 2600.0))], [24, 40])

# ---- K8: U-2 climbs away into the sunset, silhouette and flare
a, b = R["K8"]
key_sun(a, 1.2, 6.5, 15000.0)
pitch = math.radians(10.0)
x8 = 9000.0
for fr in (a, b + 1):
    U2.location = V((x8 + V_U2 * (fr - a) * math.cos(pitch), -300.0, AIR + 2600.0 + V_U2 * (fr - a) * math.sin(pitch)))
    U2.rotation_euler = (0.0, -pitch, 0.0)
    U2.keyframe_insert("location", frame=fr); U2.keyframe_insert("rotation_euler", frame=fr)
u2_climb = lambda fr: V((x8 + V_U2 * (fr - a) * math.cos(pitch), -300.0, AIR + 2600.0 + V_U2 * (fr - a) * math.sin(pitch)))
follow(u2_climb, a, b, [V((-34.0, -14.0, -9.0)), V((-62.0, -10.0, -14.0))], [V((60.0, 0.0, 12.0)), V((200.0, 0.0, 40.0))], [32, 40])

# ---- K9 + END: from far below, the glint; crash zoom until it resolves into the U-2, then hold under the end card
a, b = R["K9"]
e0, e1 = R["END"]
key_sun(a, 1.0, 7.0, 15000.0, glint=380.0)
x9 = 20000.0
u2_end = lambda fr: V((x9 + V_U2 * (fr - a), -300.0, AIR + 2600.0))
for fr in (a, e1 + 1):
    U2.location = u2_end(fr); U2.rotation_euler = (0.0, 0.0, 0.0)
    U2.keyframe_insert("location", frame=fr); U2.keyframe_insert("rotation_euler", frame=fr)
for fr in (a, e1 + 1):
    G.location = u2_end(fr) + V((0.0, 0.0, 0.0)); G.keyframe_insert("location", frame=fr)
# glint fades as the zoom resolves the plane
m = G.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
m.default_value = 380.0; m.keyframe_insert("default_value", frame=b - 14)
m.default_value = 0.0; m.keyframe_insert("default_value", frame=b + 2)
G.scale = (1, 1, 1); G.keyframe_insert("scale", frame=b - 14)
G.scale = (0.01, 0.01, 0.01); G.keyframe_insert("scale", frame=b + 3)
cam_off = V((-760.0, 380.0, -260.0))
follow(u2_end, a, b, [cam_off], [V((0.0, 0.0, 0.0))], [30, 520])
follow(u2_end, b + 1, e1, [cam_off, cam_off + V((10.0, 0.0, 6.0))], [V((0.0, 0.0, 0.0)), V((2.0, 0.0, 0.0))], [520, 540])

# glint hidden outside its shots; each plane only in its own shots
win = [R["K1"], R["K2"], R["K7"], (R["K9"][0], R["END"][1])]
K.key_vis(G, win)
u2_win = [R["K4"], R["K6"], R["K8"], (R["K9"][0], R["END"][1])]
cn_win = [R["K1"], R["K2"], R["K3"], R["K5"], R["K7"]]
for root, w in ((U2, u2_win), (CN, cn_win)):
    for o in [root] + list(root.children_recursive):
        if "Gear" in o.name or o.type not in ("MESH", "CURVE"):
            continue
        K.key_vis(o, w)
for fc in zc.fcurves(U2) + zc.fcurves(CN) + zc.fcurves(G):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
for fc in zc.fcurves(cam):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
for blk in (SKY, ):
    pass
# step the sky/sun keys at the cuts (no blend across shots)
for idb in (sc.world, SUN, SUN.data, CN):
    for fc in zc.fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

sc.frame_start, sc.frame_end = 1, LAST
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 2560, 100
sc.eevee.taa_render_samples = 24
sc["render_ranges"] = ",".join("%d-%d" % (a, b) for k, (a, b) in sorted(R.items(), key=lambda kv: kv[1][0]))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "out/sky_shot.blend"))
print("SKY SHOTS", sc["render_ranges"])
if "--stills" in sys.argv:
    d = os.path.join(HERE, "out/sky_shots_check"); os.makedirs(d, exist_ok=True)
    sc.render.resolution_percentage = 40
    sc.render.image_settings.file_format = "JPEG"
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    for k, (a, b) in sorted(R.items(), key=lambda kv: kv[1][0]):
        if only and k not in only:
            continue
        for fr in (a + 1, (a + b) // 2, b - 1):
            sc.frame_set(fr)
            sc.render.filepath = "%s/%s_%04d.jpg" % (d, k, fr)
            bpy.ops.render.render(write_still=True)
    print("SKY STILLS DONE")
