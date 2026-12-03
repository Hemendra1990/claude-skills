# Shot 11 (17.6-19.2 s) "But twice a day, the sea pulls": time-lapse on the jetty. Locked high wide (a barely-there
# creep in): the water line drops from +1.6 to -1.9 down the stained piles, the moored launch and country boats sink
# with it and settle on the mud, the sun arcs across (pile shadows swing), clouds race, people zip along the deck.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(11, elev=30, rot=110)
HI, LO = 1.6, -1.9
wat = E.water(size=(20000, 20000), z=0.0)
lau, lp = prop("boats", "P_Launch", (0, 24.35, HI), yaw=90)
cbs = [prop("boats", "P_CountryBoat", p, yaw=y)[0] for p, y in (((-9.5, 22.5, HI), 80), ((14.5, 7.5, HI), 150), ((-8.0, 5.0, HI), 15))]
jet, jp = prop("boats", "P_Jetty", (0, 0, 0))
E.far_island(y=4200)
clouds = E.clouds(base_dir=-30.0, n=18, seed=11)


def bed(x, y):
    """River bed: shore slope from the abutment, a dredged berth pocket at the jetty head, mud bars further out."""
    d = y + 21.4
    s = 1.2 - 3.5 * min(1.0, max(0.0, d) / 30.0)                     # +1.2 at the abutment down to -2.3
    bars = -2.3 + 2.4 * max(0.0, min(1.0, (E.fbm(x, y, 0.012, 4, 3) + 0.15) / 0.5))
    pocket = math.exp(-((x / 18.0) ** 2 + ((y - 18.0) / 16.0) ** 2))
    z = min(s, bars) if d > 30 else s
    z = z * (1 - pocket) + (-2.35) * pocket
    shelf = max(0.0, min(1.0, (x - 6.0) / 10.0))                      # mud shelf on the near (+X) side: dries out mid-shot
    shelf = shelf * shelf * (3 - 2 * shelf)
    z = z * (1 - shelf) + (-0.75 + 0.5 * E.fbm(x, y, 0.05, 3, 9)) * shelf
    return z + 0.08 * E.fbm(x, y, 0.3, 2, 5)


mud = E.terrain("Bed", (420, 420), (170, 170), bed, E.mud_mat("Bed.mud", wet_level=1.0), loc=(0, 120, 0))
E.bank("Shore", length=900, depth=200, loc=(0, -21.0, 0), face=+1, height=3.2)
key(wat, f0, loc=(0, 0, HI)); key(wat, f1, loc=(0, 0, LO))
for fc in RT._fcurves(wat.animation_data.action):                   # constant rate fall: time-lapse, not eased
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"


def water_z(f):
    return HI + (LO - HI) * (f - f0) / (f1 - f0)


def settle(root, x, y, yaw, keel, f_lo, f_hi, seed):
    """Boat floats on the falling water until its keel meets the bed, then sits on the mud with a small list."""
    g = bed(x, y)
    for f in range(f_lo, f_hi + 1, 3):
        wz = water_z(min(max(f, f0), f1))
        z = max(wz, g + keel - 0.05)
        aground = wz < g + keel - 0.05
        lst = min(1.0, max(0.0, (g + keel - 0.05 - wz) / 0.6)) if aground else 0.0
        key(root, f, loc=(x, y, z + (0 if aground else 0.03 * math.sin(f * 0.9 + seed))),
            rot=(0.6 * math.sin(f * 0.5 + seed) * (1 - lst), (3.5 if seed % 2 else -3.0) * lst + 0.8 * math.sin(f * 0.7 + seed) * (1 - lst), yaw))


settle(lau, 0, 24.35, 90, 1.25, f0, f1, 1)
for i, (c, (p, y)) in enumerate(zip(cbs, (((-9.5, 22.5), 80), ((14.5, 7.5), 150), ((-8.0, 5.0), 15)))):
    settle(c, p[0], p[1], y, 0.42, f0, f1, i + 2)

# time-lapse sun: morning (low, east) -> midday -> afternoon; shadows of the piles swing across the water and mud
sun_keys([(f0, 22, 95, 2.4, (1.0, 0.82, 0.62)), ((f0 + f1) // 2, 62, 175, 3.2, (1.0, 0.93, 0.82)), (f1, 30, 255, 2.6, (1.0, 0.84, 0.66))])
for c in clouds:                                                      # clouds race across
    key(c, f0, loc=tuple(c.location)); key(c, f1, loc=(c.location.x + 700, c.location.y - 150, c.location.z), ease=False)

# people zip along the deck (time-lapse speed): walk clip at 3x, moved fast along the deck
rnd = random.Random(11)
JET = 3.5
names = ["CrowdW1", "CrowdM1", "Sadhu1", "CrowdW3", "CrowdY1", "CrowdW2", "CrowdM2"]
for i, nm in enumerate(names):
    r = cast(nm, as_name="J%d" % i)
    x = rnd.uniform(-1.3, 1.3)
    out = i % 2 == 0
    ya, yb = (-19.0, 17.5) if out else (17.0, -19.0)
    off = rnd.uniform(0.0, 0.6)
    ya2 = ya + (yb - ya) * off
    n = f1 - f0 + 1
    a0 = f0
    while a0 <= f1:
        _, k = act(r, "02_01", a0, nframes=min(28, f1 - a0 + 1), src=rnd.randint(40, 200), step=12, append=a0 > f0)
        a0 += k
    yb2 = ya2 + (yb - ya) * 0.18
    walk_path(r, [(x, ya2), (x + rnd.uniform(-0.3, 0.3), yb2)], f0, f1, z_fn=lambda X, Y: JET)
# a few waiting at the jetty head rail, idling at time-lapse speed
for i, (nm, p, yw) in enumerate((("CrowdW4", (2.6, 18.6), 60), ("Sadhu2", (-2.8, 17.4), -70), ("Girl", (2.0, 15.2), 120))):
    r = cast(nm, as_name="H%d" % i)
    place(r, p[0], p[1], yaw=yw, z=JET)
    idle(r, f0, f1 - f0 + 1, rnd, step=10)

# camera: high, side-on to the jetty head so the piles and the water line read; locked with a tiny creep in
camera([(f0, (24.0, 0.5, 8.2), (0.0, 16.5, 0.2)), (f1, (23.3, 1.2, 8.0), (0.0, 16.5, 0.0))], lens=28)
render(o)
