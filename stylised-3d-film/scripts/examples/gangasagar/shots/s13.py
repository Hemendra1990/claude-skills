# Shot 13 (20.8-23.6 s) "At low tide, the river gets so shallow": half-under / half-over the waterline, tracking the
# launch. Top half: the hull and the packed lower deck against the sky. Bottom half: murky green-brown river water, the
# red underbody and keel, and a rippled mud bottom that climbs to meet the keel; silt drifts past, the keel starts to
# stir up mud at the end. The camera lens sits exactly on the water plane, so the surface is edge-on (a thin meniscus).
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(13, elev=50, rot=120)
wp = water_plane(0.0, 6000.0)
wp.visible_shadow = False                                      # let the sun into the water
E.far_island(y=4200); E.clouds(base_dir=20.0, seed=13)
lau, lp = prop("boats", "P_Launch", (0, 0, 0))
Y0, Y1 = 0.0, 15.0


def ferry_y(f):
    t = (f - f0) / (f1 - f0)
    return Y0 + (Y1 - Y0) * (t * (1.25 - 0.25 * t))            # slowing a little as it gets shallow


for f in range(f0, f1 + 1, 3):
    key(lau, f, loc=(0, ferry_y(f), 0.02 * math.sin(f * 0.4)), rot=(0.3 * math.sin(f * 0.21), 0.5 * math.sin(f * 0.17), 0))
spin(lp["prop"], f0, f1, axis=1, rev_per_s=3.0)


def bed(x, y):
    t = max(0.0, min(1.0, (y + 12.0) / 52.0)); t = t * t * (3 - 2 * t)
    return -4.2 + 2.75 * t + 0.10 * E.fbm(x, y, 0.4, 3, 2) + 0.25 * E.fbm(x, y, 0.06, 2, 4)


mud = E.terrain("Bottom", (60, 120), (150, 300), bed, E.mud_mat("Bottom.mud", dry="#6d5a40", wet="#4f4130", wet_level=-10.0), (0, 30, 0))
murk = murk_box((0, 25, -3.0), (70, 120, 6.0), color=(0.38, 0.40, 0.22), density=0.055)
# silt specks drifting in the water column (static field; the camera and boat move through it)
rs = random.Random(13); specks = []
silt = W.mat("Silt", "#a89a72", rough=0.9)
for i in range(420):
    specks.append(W.sphere("silt", (rs.uniform(1.0, 12.0), rs.uniform(-8, 40), rs.uniform(-3.5, -0.05)), (rs.uniform(0.006, 0.02),) * 3, silt, seg=6, rings=4))
W.join(specks, "SiltField")
stones = []                                                       # pebbles and shells on the bottom for scale
stm = W.mat("Pebble", "#7b6f5c", rough=0.9, vary=0.3, vary_scale=8.0)
for i in range(140):
    x, y = rs.uniform(-8.0, 9.0), rs.uniform(-6, 45)
    sz = rs.uniform(0.05, 0.18)
    stones.append(W.sphere("pb", (x, y, bed(x, y) + sz * 0.25), (sz, sz * rs.uniform(0.6, 1.0), sz * 0.45), stm, seg=8, rings=5))
W.join(stones, "Pebbles")
# bow wave foam (reads as a broken white line along the hull at the surface)
foam_v("BowWave", lau, (0.0, 12.6), half_angle=17.0, length=30.0, w0=0.5, w1=4.0, z=0.015)
# keel starts to drag the mud near the end: brown puffs from under the keel
for k, yy in enumerate((6.0, -2.0)):
    em = plane_emitter("KeelEm%d" % k, (0.0, yy, -1.25), size=(0.6, 6.0), normal=(0, -0.3, -1), parent=lau)
    particles(em, f1 - 26, f1, rate=900, size=0.10, speed=(0.6, 0.5), life=40, name="MudPuff%d" % k, gravity=-0.05,
              color=(0.42, 0.34, 0.22), rough=1.0, emit=0.0, drop_name="_drop_mud", alpha=0.55, seed=k)

# deck: pilgrims along the starboard rail looking out, Meera and Raju among them
rnd = random.Random(13)
DECK = 0.85
row = [("CrowdW2", 4.4), ("CrowdM1", 3.2), ("Raju", 2.1), ("Meera", 1.3), ("Sadhu1", 0.0), ("CrowdW3", -1.2), ("CrowdY1", -2.4),
       ("CrowdW1", -3.6), ("CrowdM2", -4.8), ("CrowdW4", -6.0)]
for i, (nm, y) in enumerate(row):
    r = cast(nm, as_name="D%d" % i)
    on_boat(r, lau, 2.45 + rnd.uniform(-0.05, 0.05), y, DECK, yaw=90 + rnd.uniform(-30, 30))
    if nm == "Raju":
        idle(r, f0, f1 - f0 + 1, rnd, clip="77_02", src=200)
        overlay([(r, lean_fn(fwd=12, nod=28, f_in=f0 + 20), SPINE + NECK)], f0, f1)    # peers down at the water
        smile(r, 0.3)
    elif nm == "Meera":
        idle(r, f0, f1 - f0 + 1, rnd, clip="141_20", src=150)
    else:
        idle(r, f0, f1 - f0 + 1, rnd)
# upper deck heads
for i, (nm, y) in enumerate((("Girl", 2.6), ("CrowdW1", 0.4), ("Sadhu2", -1.8), ("CrowdM1", -4.0))):
    r = cast(nm, as_name="U%d" % i)
    on_boat(r, lau, 2.4, y, 3.2, yaw=90 + rnd.uniform(-30, 30))
    idle(r, f0, f1 - f0 + 1, rnd)

# camera: lens on the water plane (z = 0 exactly), beside the hull, tracking it forward and looking along it to the bow
CZ = 0.0
camera([(f0, (6.2, -3.0, CZ), (0.0, 8.0, CZ)), ((f0 + f1) // 2, (6.0, 5.0, CZ), (0.0, 15.5, CZ)), (f1, (5.8, 11.0, CZ), (0.0, 22.5, CZ))], lens=17)
cam = bpy.context.scene.camera
# meniscus: a thin bright line where the surface crosses the lens, a hair in front of the camera
men = W.box("Meniscus", (0, 0, 0), (2.0, 0.0007, 0.0005), W.mat("Meniscus", "#dfe9e6", rough=0.3))
men.parent = cam; men.location = (0, 0, -0.12)
men.visible_shadow = False
bake_fx(f1 - 28, f1)
render(o)
