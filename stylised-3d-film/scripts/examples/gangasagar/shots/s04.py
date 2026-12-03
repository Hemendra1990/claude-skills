# Shot 4 (6.2-7.1 s) "drive,": a yellow-black Ambassador taxi races down the coast road, which runs straight into the
# river; it brakes hard (wheels lock, dust off the tyres, nose dips -3 deg) and stops just short of the water.
# Camera: low beside the car on the left verge, tracking with it, stops with it. Pilgrims at the water's edge ahead.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import lib_a as A

o = args()
f0, f1 = new_shot(4, elev=34, rot=235)
LAND = 0.5; RAMP_Y = -6.0; RS = 0.14            # road level until RAMP_Y, then a slipway down into the river


def road_z(y):
    return LAND + 0.06 if y < RAMP_Y else LAND + 0.06 - (y - RAMP_Y) * RS


def h(x, y):
    d = abs(x)
    land = LAND + 0.05 * E.fbm(x, y, 0.07, 2, 2) if y < RAMP_Y - 2 else LAND - (y - (RAMP_Y - 2)) * 0.11
    if d < 3.7:
        return road_z(y) - 0.02
    if d < 6.0:                                  # verge falls gently off the road edge
        t = (d - 3.7) / 2.3
        return (road_z(y) - 0.02) * (1 - t) + land * t
    return land


A.terrain_nu("Ground", A.graded(-600, 600, 0, 0.5, 25), A.graded(-700, 160, -10, 0.5, 25), h, A.sand("RoadSand", "#cbb085", "#95795a", 0.07))
ys = [y * 1.0 for y in range(-400, 9)]
verts = []
for y in ys:
    verts += [(-3.5, y, road_z(y)), (3.5, y, road_z(y))]
road = W.from_pydata("Road", verts, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(ys) - 1)],
                     W.mat("asphalt", "#5a5650", 0.82, vary=0.14, vary_scale=0.4))
so = road.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.4; so.offset = -1
dash = W.mat("roadline", "#e8dcb0", 0.7, vary=0.0)
for y in range(-390, -8, 7):
    W.box("dash", (0, y + 1.5, road_z(y) + 0.005), (0.14, 3.0, 0.012), dash)
stone = W.mat("kmstone", "#e9e4d8", 0.7, vary=0.05); stonecap = W.mat("kmcap", "#c8412e", 0.6, vary=0.0)
for y in range(-260, -9, 9):                    # roadside guard stones on both verges whip past
    for x in (-5.3, 4.4):
        W.box("gs", (x, y, h(x, y) + 0.25), (0.22, 0.22, 0.5), stone, bevel=0.03)
        W.box("gc", (x, y, h(x, y) + 0.53), (0.23, 0.23, 0.07), stonecap, bevel=0.02)
A.lap_water(f0, f1)
E.far_island(y=4800, width=12000, trees=1400)
E.clouds(base_dir=0.0, center=(0, 1500))
# pilgrims waiting at the water's edge beside the slipway, and along the verges
gz = h
spec = [("CrowdW1", -5.4, -3.2, 160), ("CrowdM1", -6.6, -1.6, 200), ("Sadhu1", 5.6, -3.6, 200), ("CrowdW3", 6.8, -1.2, 170, "02_06"),
        ("Girl", 4.6, -5.4, 210, "79_69"), ("CrowdW2", -7.6, -5.0, 120), ("CrowdM2", 8.4, -6.0, 230), ("CrowdW4", -4.8, 0.8, 180, "02_06"),
        ("CrowdY1", 9.6, -2.2, 190), ("Sadhu2", -9.2, -3.0, 140)]
rigs = A.crowd(spec, f0, f1, seed=4, ground=gz)
# roadside dressing: palms/casuarinas, stalls and flags on both sides
rr = random.Random(4)
for k in range(30):
    y = -240 + k * 8 + rr.uniform(-2, 2); x = rr.choice((-1, 1)) * rr.uniform(12, 22)
    A.inst("mela", rr.choice(("P_Palm", "P_Casuarina", "P_Palm")), (x, y, h(x, y) - 0.05), yaw=rr.uniform(0, 360))
for k, y in enumerate([-60, -52, -44, -36, -28, -22]):
    A.inst("mela", "P_Stall", (7.2, y, h(7.2, y)), yaw=90)
for k, y in enumerate([-50, -34, -18, -10]):
    A.prop("mela", "P_FlagPole", (6.0, y, h(6.0, y)), yaw=120 + 10 * k)
    A.prop("mela", "P_FlagPole", (-6.5, y + 4, h(-6.5, y + 4)), yaw=130 + 8 * k)
far = A.scatter((-120, 120, -12, 2), 500, 4, h, avoid=lambda x, y: abs(x) < 14)
A.standins("ShoreCrowd", far, seed=4)
far2 = A.scatter((-160, 160, -120, -14), 260, 5, h, avoid=lambda x, y: abs(x) < 18)
A.standins("BackCrowd", far2, seed=5)

# ---- the taxi: 13 m/s, brakes hard at f0+5, stops at f0+19
tx, parts = A.prop("vehicles", "P_Taxi", (-1.75, 0, 0))
R = 0.332
V0, FB, FS = 13.0, f0 + 5, f0 + 19
YSTOP = -7.75


def s_at(f):                                     # distance covered since f0 (m)
    t = (f - f0) / FPS; tb = (FB - f0) / FPS; ts = (FS - f0) / FPS
    if t <= tb:
        return V0 * t
    if t <= ts:
        u = t - tb; dec = V0 / (ts - tb)
        return V0 * tb + V0 * u - 0.5 * dec * u * u
    return V0 * tb + 0.5 * V0 * (ts - tb)


S_TOT = s_at(f1)
ypos = lambda f: YSTOP - S_TOT + s_at(f)
for f in range(f0 - 2, f1 + 1):
    y = ypos(f)
    tx.location = (-1.75, y, road_z(y + 1.3) * 0 + road_z(y)); tx.keyframe_insert("location", frame=f)
A.linear(tx)
body = parts["body"]; b0 = body.rotation_euler.x
for f, d in ((f0, 0), (FB, 0), (FB + 4, -2.6), (FS - 1, -3.0), (FS + 2, -3.4), (FS + 5, 0.9), (FS + 8, -0.3), (f1 + 2, 0)):
    body.rotation_euler.x = b0 + math.radians(d); body.keyframe_insert("rotation_euler", index=0, frame=f)
for k in ("wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"):
    w = parts[k]; a0 = w.rotation_euler.x
    for f in range(f0 - 2, f1 + 1):
        lock = f >= FB + 2
        s = s_at(min(f, FB + 2)) if lock else s_at(f)
        w.rotation_euler.x = a0 - s / R; w.keyframe_insert("rotation_euler", index=0, frame=f)
    A.linear(w)
# dust off the skidding tyres (world-space particles; emitters ride with the car)
for x, y in ((-0.72, -1.17), (0.72, -1.17), (-0.72, 1.30), (0.72, 1.30)):
    em = A.emitter("dustE", (0, 0, 0), size=(0.35, 0.5))
    em.parent = tx; em.location = (x, y - 0.25, 0.05)
    A.dust(em, FB + 1, FS + 3, rate=1600, size=0.34, speed=(1.0, 1.4), life=34)
# ---- camera: low on the left verge just behind the rear wheel, tracking, then settles as the car stops
keys = []
for f in list(range(f0, f1, 3)) + [f1]:
    y = ypos(f)
    settle = max(0.0, min(1.0, (f - FS + 6) / 10.0))
    keys.append((f, (-4.9 + 0.5 * settle, y - 10.5 + 2.5 * settle, road_z(y) + 0.8 + 0.1 * settle), (-1.5, y + 4.0, road_z(y) + 0.95)))
A.camera(keys, lens=24, shake=0.012)
bpy.context.scene.frame_set(FS)
for ob in bpy.data.objects:
    if ob.name.startswith("dustE"):
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        ps = ev.particle_systems[0].particles
        print("DUST", ob.name, len(ps), [tuple(round(c, 1) for c in p.location) for p in list(ps)[:3]])
        break
A.render(o, look_haze=0.3)
