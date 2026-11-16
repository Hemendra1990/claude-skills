"""Desert shots D1, D3, D4, D5 on the shared timeline. blender -b out/desert.blend --python desert_shots.py -- [--stills]
Appends the U-2 (collection U2 from out/planes.blend): parked in Hangar 2 for D3, rolling down the runway in D4."""
import bpy, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import timing as T
import shotkit as K
import zd_compat as zc

sc = bpy.context.scene
R = {k: (a, b) for k, a, b in T.ranges("desert")}
ob = bpy.data.objects
V = Vector
cam = K.shot_cam(sc, lens=26.0, clip=(0.3, 60000.0))
FIRST, LAST = 1, T.LAST

# ---- the U-2
with bpy.data.libraries.load(os.path.join(HERE, "out/planes.blend"), link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c in ("U2", "U2 Gear")]
for c in dst.collections:
    if c and c.name == "U2":
        sc.collection.children.link(c)
U2 = ob["U2 Root"]
GZ = -U2.get("ground_z", -1.23)          # root height above the ground with gear down
for fc in zc.fcurves(U2):
    pass

def key_u2(fr, loc, rot=(0, 0, 0)):
    U2.location = loc; U2.rotation_euler = rot
    U2.keyframe_insert("location", frame=fr); U2.keyframe_insert("rotation_euler", frame=fr)

# D3: parked in Hangar 2 (centre (0,0)), nose out toward the doors (-X)
a3, b3 = R["D3"]
key_u2(FIRST, V((-9.0, 0.0, 0.2 + GZ)), (0, 0, math.pi))
key_u2(b3, V((-9.0, 0.0, 0.2 + GZ)), (0, 0, math.pi))
# D4: take-off roll north (+Y) on the runway (x -260), lifting off at the end
a4, b4 = R["D4"]
n4 = b4 - a4
y0 = -120.0
for i in range(0, n4 + 2, 3):
    fr = a4 + i
    t = i / max(1, n4)
    y = y0 + 34.0 * (i / 30.0) + 6.0 * (i / 30.0) ** 2
    lift = max(0.0, (t - 0.72) / 0.28)
    z = 0.2 + GZ + 6.0 * lift * lift
    pitch = math.radians(7.0) * min(1.0, lift * 1.6)
    key_u2(fr, V((-260.0, y, z)), (pitch, 0.0, math.pi / 2))
for fc in zc.fcurves(U2):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
    # hold the parked pose until D4 starts (constant step at the jump)
for fc in zc.fcurves(U2):
    for kp in fc.keyframe_points:
        if kp.co[0] <= b3 + 0.5:
            kp.interpolation = "CONSTANT"
u2_parts = [U2] + list(U2.children_recursive)
for o in u2_parts:
    if o.type in ("MESH", "CURVE"):
        K.key_vis(o, [R["D3"], R["D4"]])

# ---- hangar 2 doors: already ajar at the cut, slide fully open
a, b = R["D3"]
for name, s in (("Hangar 2 Door L", -1), ("Hangar 2 Door R", 1)):
    d = ob[name]
    y_closed = d.location.y
    d.keyframe_insert("location", frame=FIRST)
    d.location.y = y_closed + s * 3.0; d.keyframe_insert("location", frame=a)
    d.location.y = y_closed + s * 15.5; d.keyframe_insert("location", frame=a + 40)

# ---- jeep drives in toward the hangars during D1, dust plume behind
jp = ob["Jeep"]
a, b = R["D1"]
jp.location = V((-70.0, -520.0, 0.35)); jp.rotation_euler = (0, 0, math.pi / 2)
jp.keyframe_insert("location", frame=FIRST); jp.keyframe_insert("rotation_euler", frame=FIRST)
jp.keyframe_insert("location", frame=a)
jp.location = V((-72.0, -400.0, 0.35)); jp.keyframe_insert("location", frame=b + 1)
for fc in zc.fcurves(jp):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

# ---- cameras
# D1: drone from the east over Joshua trees, gliding west toward the base with the lakebed + sunset beyond (backlit)
a, b = R["D1"]
K.cam_keys(cam, [(a, (950.0, -480.0, 230.0), (-1800.0, 250.0, 0.0), 24),
                 (a + (b - a) // 2, (600.0, -320.0, 140.0), (-900.0, 120.0, 0.0), 24),
                 (b, (250.0, -170.0, 62.0), (-40.0, 10.0, 6.0), 26)])
# D3: low on the apron, push toward the open hangar and the U-2's nose
a, b = R["D3"]
K.cam_keys(cam, [(a, (-33.0, -7.0, 0.9), (-12.0, 0.0, 2.4), 24),
                 (b, (-26.5, -4.5, 0.8), (-12.0, 0.0, 2.2), 24)])
# D4: runway edge, follow pan as the U-2 rolls past left->right, backlit by the sunset
a, b = R["D4"]
camp = V((-226.0, -40.0, 1.0))
keys = []
for i in range(0, b - a + 1, 3):
    fr = a + i
    sc.frame_set(fr)
    keys.append((fr, camp + V((0.0, 0.25 * i, 0.0)), U2.matrix_world.translation + V((0.0, 4.0, 1.0)), 32))
keys.append((b, camp + V((0.0, 0.25 * (b - a), 0.0)), keys[-1][2], 32))
K.cam_keys(cam, keys)
# D5: pull back and rise over the base, lights coming up as the sun sinks
a, b = R["D5"]
K.cam_keys(cam, [(a, (140.0, -70.0, 38.0), (-30.0, 10.0, 4.0), 26),
                 (b, (470.0, -250.0, 175.0), (-120.0, 40.0, 0.0), 26)])
for fc in zc.fcurves(cam):
    for kp in fc.keyframe_points:
        kp.interpolation = "BEZIER"

# D5 dusk: sun dims, base lights read stronger
sun = ob["Sunset Sun"]
a, b = R["D5"]
sun.data.keyframe_insert("energy", frame=a)
sun.data.energy = 2.2; sun.data.keyframe_insert("energy", frame=b)

sc.frame_start, sc.frame_end = 1, LAST
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 2560, 100
sc.eevee.taa_render_samples = 24
sc["render_ranges"] = ",".join("%d-%d" % (a, b) for k, (a, b) in sorted(R.items(), key=lambda kv: kv[1][0]))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "out/desert_shot.blend"))
print("DESERT SHOTS", sc["render_ranges"])
if "--stills" in sys.argv:
    d = os.path.join(HERE, "out/desert_shots_check"); os.makedirs(d, exist_ok=True)
    sc.render.resolution_percentage = 40
    sc.render.image_settings.file_format = "JPEG"
    for k, (a, b) in sorted(R.items(), key=lambda kv: kv[1][0]):
        for fr in (a + 1, (a + b) // 2, b - 1):
            sc.frame_set(fr)
            sc.render.filepath = "%s/%s_%04d.jpg" % (d, k, fr)
            bpy.ops.render.render(write_still=True)
    print("DESERT STILLS DONE")
