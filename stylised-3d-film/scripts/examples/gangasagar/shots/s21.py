# Shot 21 (36.9-39.4 s) "almost five kilometres long.": time-lapse of the road bridge - pile caps break the surface,
# columns climb inside their scaffolds, finished piers stand, one after another marching 4.75 km to the island;
# a crane barge works beside the leading piers, launches cross under the line.
# Camera: aerial drifting forward along the line of piers (follows the wave of construction), eased.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_c import *

o = args()
f0, f1 = new_shot(21, elev=36, rot=235)
E.water(size=(30000, 30000), z=0.0)
shore("Mainland", y_edge=-20.0, site_z=1.6, beach=30.0, length=3000, depth=500, pad=(0.0, 0.0), res=(160, 60))
E.far_island(y=4800); E.clouds(base_dir=0.0, center=(0, 1200))

N_P = 106
Y0 = 40.0


def start(k):
    """Construction wave: the first few piers one by one (6 frames apart), then racing away to the island."""
    if k < 8:
        return f0 - 14 + 6 * k
    return f0 + 28 + int(round(44 * ((k - 8) / (N_P - 9)) ** 0.5))


def vis(ob, f_on, f_off=None):
    """hide_render keys: hidden before f_on, visible f_on..f_off-1, hidden from f_off."""
    for f, h in ((f0 - 30, True), (f_on, False)) + (((f_off, True),) if f_off else ()):
        ob.hide_render = h; ob.keyframe_insert("hide_render", frame=f)
        ob.hide_viewport = h; ob.keyframe_insert("hide_viewport", frame=f)
    for fc in RT._fcurves(ob.animation_data.action):
        if fc.data_path in ("hide_render", "hide_viewport"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


for k in range(N_P):
    y = Y0 + k * 45.0
    a = start(k)
    s0 = inst("bridge", "P_Pier_s0", (0, y, -3.0))
    s1 = inst("bridge", "P_Pier_s1", (0, y, 0.0))
    s2 = inst("bridge", "P_Pier_s2_lod" if k >= 12 else "P_Pier_s2", (0, y, 0.0))
    # pile cap breaks the surface
    key(s0, a, loc=(0, y, -3.0)); key(s0, a + 6, loc=(0, y, 0.0))
    vis(s0, a, a + 7)
    # columns climb inside the scaffold
    key(s1, a + 7, scale=(1, 1, 0.45)); key(s1, a + 14, scale=(1, 1, 1.0))
    vis(s1, a + 7, a + 15)
    vis(s2, a + 15)
# deck girders lowered onto the first finished piers (crane lift)
for k in range(10):
    y = Y0 + k * 45.0 + 22.5
    a = start(k + 1) + 18
    sp = inst("bridge", "P_Span_road", (0, y, 4.0))
    key(sp, a, loc=(0, y, 4.0)); key(sp, a + 8, loc=(0, y, 0.0))
    vis(sp, a)

# crane barge working beside the leading piers
barge = W.box("Barge", (0, 0, 0.3), (12, 24, 2.0), W.mat("Barge", "#4f5a5e", 0.7), bevel=0.15)
barge.location = (17, 300, 0)
bc, bcp = prop("bridge", "P_Crane", (17, 296, 1.3), yaw=-80)
key(bcp["upper"], f0, rot=(0, 0, -20)); key(bcp["upper"], f1, rot=(0, 0, 35))
for ob, base in ((barge, (17, 300, 0)), (bc, (17, 296, 1.3))):
    for f in range(f0 - 6, f1 + 7, 6):
        key(ob, f, loc=(base[0], base[1], base[2] + 0.06 * math.sin(f * 0.2)), rot=(0.4 * math.sin(f * 0.15), 0.3 * math.sin(f * 0.11), 0 if ob is barge else -80))
# launches crossing under the line, with wakes
for i, (x0, y0, x1, yaw, v) in enumerate(((-120, 150, -80, -90, ""), (120, 330, 80, 90, "_v1"), (-110, 560, -70, -90, "_v2"))):
    lr, _ = prop("boats", "P_Launch" + v, (x0, y0, 0), yaw=yaw)
    for f in range(f0 - 6, f1 + 7, 6):
        t = (f - f0) / (f1 - f0)
        key(lr, f, loc=(x0 + (x1 - x0) * t, y0, 0.04 * math.sin(f * 0.3 + i)), rot=(0.6 * math.sin(f * 0.2 + i), 0.4 * math.sin(f * 0.17), yaw))
    linear(lr)
    wake(lr, length=70, width=6.0, y0=-13.0, name="Wake%d" % i)
    em = emitter("Bow%d" % i, (0, 0, 0), (2.0, 1.0), rot=(math.radians(-60), 0, 0))
    em.parent = lr; em.location = (0, 12.5, 0.2)
    spray(em, f0 - 10, f1, rate=900, size=0.10, speed=(3.0, 1.5), life=16, name="Spray%d" % i)
for x, y, yaw in ((40, 140, 30), (-50, 420, -60), (30, 650, 80)):
    bt, bp = prop("boats", "P_CountryBoat", (x, y, 0), yaw=yaw)
    rock(bt, f0, f1, (x, y, 0), yaw, amp=(2.0, 1.2), heave=0.05, seed=x)

# camera: aerial drifting forward along the line, eased; slight rise as the line runs out to the horizon
camera([(f0, (-17, -45, 30), (8, 300, 0)), (f1, (-15, 165, 38), (5, 1300, 0))], lens=24)
render_c(o)
