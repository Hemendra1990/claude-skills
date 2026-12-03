# Shot 25 (47.6-49.6 s) "could take minutes, not hours.": the dream train - Raju on tiptoe at an open window of the
# cab coach, hands on the bar, beaming as the bridge rushes past; then a whip pan forward to the island arriving.
# Staging trick: the train stays still at the origin and the world (bridge, river, boats, island) slides past -Y.
# Camera: outside alongside the window, riding with the train (handheld rattle), then an eased whip to the island.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_c import *

o = args()
f0, f1 = new_shot(25, elev=9, rot=100, sun_energy=3.2, sun_col=(1.0, 0.8, 0.58), horizon="#f2cf9e", mid="#c9b7c4", zenith="#5c7fb8")
RZ = 20.228
SPEED = 34.0                                            # m/s (dream speed)
D = SPEED * (f1 - f0) / FPS

# ---- the world that slides past
WM = bpy.data.objects.new("WorldMove", None); bpy.context.scene.collection.objects.link(WM)
movers = []
movers.append(E.water(size=(30000, 30000), z=0.0, mat=E.water_mat("WaterDawn", deep="#4b6077", shallow="#9a8a8c", rough=0.05)))
ISL = 400.0                                             # island water edge ahead of the coach at f0
YB = ISL - 64 * 45.0                                    # bridge piers from far behind up to the island
for k in range(66):
    y = YB + k * 45.0
    movers.append(inst("bridge", "P_Pier_s2" if abs(y) < 500 else "P_Pier_s2_lod", (0, y, 0)))
    movers.append(inst("bridge", "P_Span_rail", (0, y + 22.5, 0)))
isl = E.bank("Island", length=3000, depth=700, loc=(0, ISL, 0), face=-1, beach=45, height=2.6)
movers.append(isl)
for i in range(-3, 4):
    for j in range(0, 4):
        if i == 0:
            continue                                     # leave the rail corridor clear
        movers.append(inst("mela", "P_MelaBlock_s%d" % (1 + (i + j) % 2), (i * 120.0 + (20 if i > 0 else -20), ISL + 130 + j * 120.0, 2.3)))
movers.append(inst("mela", "P_Temple", (95, ISL + 110, 2.2), yaw=200))
for k, (x, y) in enumerate(((40, ISL + 70), (-45, ISL + 80), (75, ISL + 62), (-90, ISL + 75), (130, ISL + 90), (-150, ISL + 70))):
    movers.append(inst("mela", "P_Palm", (x, y, 2.2), yaw=k * 70))
for k, x in enumerate((-30, 28, 55, -65, 110)):
    movers.append(inst("mela", "P_FlagPole", (x, ISL + 50 + 6 * k, 2.0)))
movers = [m for m in movers if m is not None]
for x, y, yaw in ((-60, 150, -70), (70, 60, 30), (-40, -200, 20), (90, -120, -50)):
    b, _ = prop("boats", "P_CountryBoat", (x, y, 0), yaw=yaw); movers.append(b)
for i, (x, y, yaw, v) in enumerate(((-90, 260, -80, ""), (110, -40, 95, "_v1"))):
    lr, _ = prop("boats", "P_Launch" + v, (x, y, 0), yaw=yaw); movers.append(lr)
    wake(lr, length=60, width=6.0, y0=-13.0, name="Wake%d" % i)
for c in E.clouds(base_dir=0.0):
    movers.append(c)
movers.append(E.far_island(y=4800))
for m in movers:
    if m.parent is None:
        m.parent = WM
key(WM, f0, loc=(0, 0, 0)); key(WM, f1, loc=(0, -D, 0)); linear(WM)

# ---- the train, standing still; wheels turn, coaches rattle
tr, tp = prop("vehicles", "P_Train", (0, 0, RZ))
for n, ob in tp.items():
    if n.startswith("wheelset"):
        key(ob, f0, rot=(0, 0, 0)); key(ob, f1, rot=(-math.degrees(D / 0.465), 0, 0)); linear(ob)
    if n.startswith("coach"):
        for f in range(f0 - 4, f1 + 5, 3):
            key(ob, f, loc=(0, 0, 0.006 * math.sin(f * 2.1 + int(n[-1]))), rot=(0.12 * math.sin(f * 1.3), 0.25 * math.sin(f * 0.37 + int(n[-1])), 0))
pg = tp["pantograph"]
bpy.context.view_layer.update()
top = max((tr.matrix_world.inverted() @ (pg.matrix_world @ Vector(c))).z for c in pg.bound_box)
pg.scale.z = (5.58 - pg.location.z) / max(0.01, top - pg.location.z)
# Raju's window (+X side, y 2.06..3.0 on the cab coach): upper bars removed, the bar at z 2.13 stays for his hands
YW = 2.53
print("CUT", cut_gap(tp["coach_0"], (1.76, 2.02, 2.19), (1.86, 3.04, 2.8)))

# ---- Raju on tiptoe at the window, hands on the bar, beaming
ra = cast("Raju")
FL = RZ + 1.22


def raju_pose(rig, t, nod=0.0, yaw=0.0):
    poses.relaxed(rig, legs=0.5)
    poses.tiptoe(rig, 30.0)
    poses.spine(rig, fwd=7.0 + 1.5 * math.sin(t * 0.9), yaw=yaw * 0.3)
    poses.head(rig, nod=-6.0 + nod, yaw=yaw, tilt=3.0 * math.sin(t * 0.7))
    inv = rig.matrix_world.inverted()
    for side, dy in (("L", 0.19), ("R", -0.19)):
        poses.reach(rig, side, inv @ Vector((1.79, YW + dy, RZ + 2.13)), hint=(1.0, 0.0, -0.6))
        poses.curl(rig, side, 70.0, thumb=35.0)


ra.location = (1.47, YW, FL); ra.rotation_euler = (0, 0, math.radians(90))
raju_pose(ra, 0)
poses.ground(ra)
ra.location.z += FL
bpy.context.view_layer.update()
print("RAJU eye", (ra.matrix_world @ ra.pose.bones["eye.R"].head).z - RZ, "loc", tuple(ra.location))
# acting beats: peering ahead along the train -> turns out to the river, laughing -> glances back as it rushes past
BEATS = [(f0 - 3, 22.0, -2.0), (f0 + 8, 18.0, -4.0), (f0 + 20, 0.0, -9.0), (f0 + 30, -4.0, -13.0), (f0 + 40, -16.0, -6.0),
         (f0 + 50, -8.0, -8.0), (f1 + 4, 6.0, -6.0)]
for i, (f, hy, nd) in enumerate(BEATS):
    raju_pose(ra, i, nod=nd + 6.0, yaw=hy)
    key_all(ra, f)
smile(ra, 0.8, f0, open_=0.2); smile(ra, 1.0, f0 + 20, open_=0.45); smile(ra, 1.0, f0 + 30, open_=0.6); smile(ra, 1.0, f0 + 44, open_=0.35)
face_keys(ra, f0, eyebrows_left_up=0.6, eyebrows_right_up=0.6, eye_left_opened_up=0.4, eye_right_opened_up=0.4)
blink(ra, [f0 + 26])

# ---- camera: outside the window riding with the train, then whip forward to the island
cam = camera([(f0, (3.55, YW + 0.9, RZ + 2.50), (1.6, YW - 0.05, RZ + 2.28)),
              (f1 - 16, (3.6, YW + 0.75, RZ + 2.52), (1.6, YW, RZ + 2.30)),
              (f1 - 4, (3.0, YW - 1.0, RZ + 2.6), (8.0, YW + 200.0, RZ + 1.0)),
              (f1, (3.0, YW - 1.05, RZ + 2.6), (9.0, YW + 220.0, RZ + 0.0))], lens=[(f0, 32.0), (f1 - 16, 34.0), (f1, 24.0)], shake=0.008, seed=25)
render_c(o, look_haze=0.25, mblur=True, shutter=0.6)
