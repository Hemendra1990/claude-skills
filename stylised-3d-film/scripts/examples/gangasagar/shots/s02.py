# Shot 2 (2.4-5.0 s) "1.3 crore pilgrims in about a week": the Mela from the air. The drone comes in low off the river
# over bathers in the shallows, glides up the packed beach between flag poles (flags whip past the lens) toward the
# Kapil Muni temple and the endless tent camp behind it. Beach is sand; the crowd is cast copies (instanced) near the
# camera, low-poly pilgrims only far away.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import lib_a as A

o = args()
f0, f1 = new_shot(2, elev=36, rot=150)
TOP = 2.3


def h(x, y):                                     # water toward -Y, waterline y = 0, plateau (camp) at TOP from y = 57.5
    if y < 0:
        return y / 14.0
    if y < TOP * 25:
        return y / 25.0 + 0.04 * E.fbm(x, y, 0.08, 2, 4) * min(1.0, y / 6.0)
    return TOP


A.terrain_nu("Beach", A.graded(-900, 900, 0, 1.0, 30), A.graded(-120, 900, 15, 1.0, 30), h, A.sand("MelaSand", "#d2b88c", "#97805e", 0.08))
wat = A.lap_water(f0, f1, amp=0.02, mat=A.silty_water())
A.foam_strip(wat, -1.2, 2.5, x0=-400, x1=400, scale=2.0)
E.clouds(base_dir=0.0, center=(0, 500))
# ---- near crowd: 18 cast copies (bathers, walkers, standing/talking), each instanced over the near beach
bpy.context.scene.frame_set(f0)
rnd = random.Random(22)
NEAR = (-20, 24, -14, 62)                       # x0, x1, y0, y1 : cast region (stand-ins only outside it)
gz = lambda x, y: h(x, y)
bathers = A.crowd([("CrowdW1", -4, -4.0, 160, "02_06"), ("CrowdM1", 6, -5.5, 200, "02_06"), ("Sadhu1", 12, -3.0, 180, "02_06"),
                   ("CrowdW3", -11, -6.0, 170, "02_06")], f0, f1, seed=3, ground=gz)
idlers = A.crowd([("CrowdW2", 4, 9, 20), ("CrowdM2", -6, 14, -30), ("Sadhu2", 9, 22, 200), ("CrowdW4", -2, 30, 90),
                  ("Girl", 14, 12, 160, "79_69"), ("CrowdY1", -10, 24, 45), ("CrowdW1", 18, 34, -60)], f0, f1, seed=4, ground=gz)
walk_dn = [A.walker(nm, [(x, y), (x + 0.3, y - 4.2)], f0, f1, seed=s, z_fn=gz, as_name="Wd%d" % s)
           for s, (nm, x, y) in enumerate([("CrowdW4", 1.5, 6), ("CrowdM1", -8, 12), ("Sadhu1", 10, 4)])]
walk_x = [A.walker(nm, [(x, y), (x + d * 4.0, y)], f0, f1, seed=10 + s, z_fn=gz, as_name="Wx%d" % s)
          for s, (nm, x, y, d) in enumerate([("CrowdW3", -14, 2, 1), ("CrowdW2", 16, 8, -1), ("CrowdM2", -3, 18, 1), ("Girl", 6, 26, -1)])]
allr = bathers + idlers + walk_dn + walk_x
for r in allr:
    A.lighten(r)
taken = [(r.location.x, r.location.y) for r in allr]


def free(x, y, d=1.5):
    return all((x - a) ** 2 + (y - b) ** 2 > d * d for a, b in taken)


def spots(n, area, flip_ok=True, tries=4000):
    out = []
    for _ in range(tries):
        if len(out) >= n:
            break
        x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        if abs(x - 1.2) < 1.1 and -6 < y < 40:          # keep a thin gap under the flag line
            continue
        if free(x, y):
            out.append((x, y)); taken.append((x, y))
    return out


for r in bathers:
    A.instance_rig(r, [(x, y, rnd.uniform(120, 240)) for x, y in spots(24, (NEAR[0], NEAR[1], -12, -1.0))], z_fn=gz)
for r in idlers:
    A.instance_rig(r, [(x, y, rnd.uniform(0, 360)) for x, y in spots(40, (NEAR[0], NEAR[1], 0.5, NEAR[3]))], z_fn=gz)
for r in walk_dn + walk_x:
    A.instance_rig(r, [(x, y, 0) for x, y in spots(28, (NEAR[0], NEAR[1], 1.0, NEAR[3] - 6))], z_fn=gz)

# ---- camp: tiled blocks behind an open ground; the temple faces the sea
for i in range(-6, 7):
    for j in range(0, 6):
        A.inst("mela", "P_MelaBlock_s%d" % (1 + (i + j) % 2), (i * 120.0 + 10, 175 + j * 120.0, TOP), yaw=0 if (i + j) % 3 else 180)
A.inst("mela", "P_Temple", (22, 84, TOP), yaw=180)
for k, (x, y) in enumerate([(-30, 70), (-14, 66), (60, 72), (76, 66), (-48, 78), (95, 80), (-70, 70)]):
    A.inst("mela", "P_Tent_shamiana", (x, y, TOP), yaw=k * 13)
for k in range(16):
    A.inst("mela", "P_Stall", (-60 + k * 8.5, 102, TOP), yaw=180)
for k, (x, y) in enumerate([(-42, 92), (44, 96), (-90, 96), (110, 100), (2, 104), (70, 106)]):
    A.inst("mela", "P_Palm", (x, y, TOP), yaw=k * 40)
# ---- flag line on the beach the drone flies along (animated cloth, close to the lens)
for k, y in enumerate([-3.0, 6.0, 15.0, 24.0, 33.0]):
    for sx in (-1, 1):
        x = 1.2 + sx * 2.4
        A.prop("mela", "P_FlagPole", (x, y, h(x, y)), yaw=95 + 9 * k + sx * 4)
for k in range(24):
    x = -110 + k * 10.0
    if abs(x) < 20:
        continue
    A.inst("mela", "P_FlagPole", (x, 8 + (k % 3) * 9, h(x, 8 + (k % 3) * 9)), yaw=90)

# ---- far crowd: low-poly pilgrims outside the cast region, streams moving to and from the water
def outside(x, y):
    return NEAR[0] - 2 < x < NEAR[1] + 2 and y < NEAR[3] + 4


def away_from_temple(x, y):
    return outside(x, y) or (8 < x < 36 and 68 < y < 98) or y > 99


beach = A.scatter((-260, 280, -10, 66), 9000, 7, gz, avoid=away_from_temple)
A.standins("BeachPilgrims", beach, seed=7)
front = A.scatter((-120, 160, 60, 100), 3600, 8, gz, avoid=away_from_temple)
A.standins("TempleCrowd", front, seed=8)
for s, (x0, x1, dy) in enumerate([(-200, -30, -1), (-200, -30, 1), (40, 260, -1), (40, 260, 1)]):
    pts = A.scatter((x0, x1, 2, 55), 700, 30 + s, lambda x, y: 0.0, yaw=0 if dy < 0 else 180)
    stream = A.standins("Stream%d" % s, [(x, y, gz(x, y), yw) for x, y, z, yw in pts], seed=30 + s)
    key(stream, f0, loc=(0, 0, 0)); key(stream, f1, loc=(0, dy * 3.0, dy * 3.0 / 25.0), ease=False)

# ---- camera: low off the water, glide in over the bathers, between the flags, toward the temple
A.camera([(f0, (0.6, -30, 10.5), (6, 30, 0.5)),
          (f0 + 42, (1.1, -8, 9.4), (9, 52, 1.5)),
          (f1, (2.0, 10, 11.5), (14, 100, 3.0))], lens=22, shake=0.03)
A.render(o, look_haze=0.3)
