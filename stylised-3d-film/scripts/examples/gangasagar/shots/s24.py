# Shot 24 (44.6-47.6 s) "If they're built, the holiest crossing in Bengal": the dream - at sunrise a local train glides
# across the finished rail bridge, ferries and country boats crossing far below in the pink-gold light.
# Camera: aerial alongside the train, keeping pace a little slower so the train draws ahead (follows the action).
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_c import *

o = args()
f0, f1 = new_shot(24, elev=7, rot=95, sun_energy=3.2, sun_col=(1.0, 0.78, 0.55), horizon="#f2cf9e", mid="#c9b7c4", zenith="#5c7fb8")
E.water(size=(30000, 30000), z=0.0, mat=E.water_mat("WaterDawn", deep="#4b6077", shallow="#9a8a8c", rough=0.05))
rail_bridge(n=106, lod_from=9)
E.far_island(y=4800); E.clouds(n=26, base_dir=-80.0, arc=(-70, 70), dist=(1600, 4200), height=(260, 650))

RZ = 20.228
Y0, Y1 = 95.0, 155.0                                           # ~20 m/s (72 km/h)
tr, tp = prop("vehicles", "P_Train", (0, Y0, RZ))
for f in (f0, f1):
    key(tr, f, loc=(0, Y0 + (Y1 - Y0) * (f - f0) / (f1 - f0), RZ))
linear(tr)
# wheels roll, bogies sway a touch
spin = (Y1 - Y0) / 0.465                                       # radians over the shot
for n, ob in tp.items():
    if n.startswith("wheelset"):
        key(ob, f0, rot=(0, 0, 0)); key(ob, f1, rot=(-math.degrees(spin), 0, 0)); linear(ob)
# pantograph raised to the contact wire (5.60 m above rail)
pg = tp["pantograph"]
bpy.context.view_layer.update()
top = max((tr.matrix_world.inverted() @ (pg.matrix_world @ Vector(c))).z for c in pg.bound_box)
base = pg.location.z
pg.scale.z = (5.58 - base) / max(0.01, top - base)
print("PANTO top", top, "scale", pg.scale.z)
# body sway along the bridge
for f in range(f0, f1 + 1, 10):
    for n, ob in tp.items():
        if n.startswith("coach"):
            key(ob, f, rot=(0, 0.35 * math.sin(f * 0.21 + int(n[-1])), 0))

# ferries and boats far below, wakes behind
for i, (x0, y0, dx, yaw, v) in enumerate(((30, 70, 8, -90, ""), (60, 150, -8, 90, "_v1"), (-70, 200, 8, -90, "_v2"))):
    lr, _ = prop("boats", "P_Launch" + v, (x0, y0, 0), yaw=yaw)
    for f in range(f0 - 6, f1 + 7, 6):
        t = (f - f0) / (f1 - f0)
        key(lr, f, loc=(x0 + dx * t * 3, y0, 0.04 * math.sin(f * 0.3 + i)), rot=(0.6 * math.sin(f * 0.2 + i), 0.4 * math.sin(f * 0.17), yaw))
    linear(lr); wake(lr, length=60, width=6.0, y0=-13.0, name="Wake%d" % i)
for x, y, yaw in ((22, 115, 20), (-35, 150, -50), (42, 40, 70), (18, 175, 10), (-25, 90, 60)):
    b, _ = prop("boats", "P_CountryBoat", (x, y, 0), yaw=yaw)
    rock(b, f0, f1, (x, y, 0), yaw, seed=int(x))

# camera: alongside on the sun side, 6 m above the deck, pacing the train at ~80 % of its speed
CY0, CY1 = 72.0, 120.0
cam = camera([(f0, (44, CY0, 32.0), (0, Y0 + 2, 24.0)), (f1, (43, CY1, 33.0), (0, Y1 + 4, 24.0))], lens=28)
linear(cam); linear(bpy.data.objects["Cam.target"])
render_c(o, look_haze=0.25)
