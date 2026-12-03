# Shot 17 (28.4-30.7 s) "Some boats got stuck on sandbars,": a launch stranded on a sandbar, listing toward us; pilgrims
# crowd the low (starboard) rail and peer down at the mud, Meera and Raju among them (Raju peers between the rails).
# Camera starts low over the wet mud and creeps in toward the hull and the faces at the rail.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(17, elev=48, rot=120)
N = f1 - f0 + 1
DECK, UP = 0.85, 3.2
RAIL_LO = 1.95                                  # top rail of the lower deck (boat frame)
E.water(size=(20000, 20000), z=-0.8)


def bed(x, y):
    bar = math.exp(-((x / 26.0) ** 2 + (y / 40.0) ** 2))
    pud = max(0.0, E.fbm(x, y, 0.06, 3, 18) - 0.2) * 2.0
    return -1.2 + 1.6 * min(1.0, bar * 1.6) + 0.12 * E.fbm(x, y, 0.08, 3, 17) - pud * (1 - min(1.0, bar * 2.5))


flats = E.terrain("Bar", (260, 260), (220, 220), bed, E.mud_mat("Bar.mud", dry="#9b8466", wet="#5e4b37", wet_level=0.25), (0, 0, 0))
E.far_island(y=4200); E.clouds(base_dir=-60.0, seed=17)
ROLL, PITCH = 7.0, -1.2
g = bed(2.6, 0.0)
lau, lp = prop("boats", "P_Launch", (0, 0, g + 1.26 - 0.15), tilt=(PITCH, ROLL))
for k in ("flag",):
    key(lp[k], f0, rot=(0, 0, -12)); key(lp[k], (f0 + f1) // 2, rot=(0, 0, 10)); key(lp[k], f1, rot=(0, 0, -8))
inst("boats", "P_CountryBoat", (11.0, 17.0, bed(11, 17) + 0.32), yaw=200, tilt=(2.0, -9.0))     # a country boat also left on the mud
inst("boats", "P_Launch_v1", (-46.0, 70.0, bed(-46, 70) + 1.05), yaw=60, tilt=(1.0, -4.0))

rnd = random.Random(17)
# foreground: shells/pebbles on the mud along the camera's path
pebm = W.mat("Shell", "#cfc3a8", rough=0.6, vary=0.3, vary_scale=10.0)
bits = []
for i in range(160):
    x, y = rnd.uniform(5.0, 17.0), rnd.uniform(-11.0, 4.0)
    sz = rnd.uniform(0.02, 0.06)
    bits.append(W.sphere("sh", (x, y, bed(x, y) + sz * 0.2), (sz, sz * 0.8, sz * 0.35), pebm, seg=6, rings=4))
W.join(bits, "Shells")
jobs = []
# lower deck, at the starboard rail, leaning over to look down at the mud
low = [("CrowdW1", 4.8), ("CrowdM1", 3.7), ("CrowdW3", 2.6), ("Meera", 1.4), ("Raju", 0.55), ("Sadhu1", -0.5), ("CrowdW2", -1.6),
       ("CrowdY1", -2.7), ("CrowdW4", -3.8), ("CrowdM2", -5.0), ("Girl", -6.0)]
for i, (nm, y) in enumerate(low):
    r = cast(nm, as_name="L%d" % i)
    x = 2.78 if nm != "Raju" else 2.9
    on_boat(r, lau, x, y + rnd.uniform(-0.1, 0.1), DECK, yaw=90 + rnd.uniform(-12, 12))
    src = rnd.randint(200, 600)
    act(r, "77_02" if i % 2 else "141_20", f0, nframes=N, src=src)
    if nm == "Raju":                                   # too short for the rail: peers between the rails, hands on the middle rail
        jobs.append((r, lean_fn(fwd=8.0, nod=22.0, f_in=f0 + 4), SPINE[1:] + NECK))
        jobs.append((r, rail_hands_fn(0.62, reach_y=-0.30, spread=0.17), ARM_L + ARM_R))
        smile(r, 0.15, open_=0.2)
    else:
        lean = rnd.uniform(18, 30)
        jobs.append((r, lean_fn(fwd=lean, nod=rnd.uniform(18, 30), yaw=rnd.uniform(-10, 10), f_in=f0 + rnd.randint(-10, 25)), SPINE[1:] + NECK))
        jobs.append((r, rail_hands_fn(RAIL_LO - DECK - 0.02, reach_y=-0.36, spread=0.2), ARM_L + ARM_R))
    if nm == "Meera":
        smile(r, 0.0); blink(r, [f0 + 20, f0 + 52])
# upper deck heads over the rail too
for i, (nm, y) in enumerate((("Sadhu2", 3.0), ("CrowdW2", 1.6), ("CrowdM1", 0.0), ("CrowdW1", -1.6), ("Gopal", -3.2), ("CrowdW3", -4.8))):
    r = cast(nm, as_name="U%d" % i)
    on_boat(r, lau, 2.72, y, UP, yaw=90 + rnd.uniform(-15, 15))
    act(r, rnd.choice(["77_02", "141_20", "40_10"]), f0, nframes=N, src=rnd.randint(200, 600))
    jobs.append((r, lean_fn(fwd=rnd.uniform(12, 24), nod=rnd.uniform(15, 28), f_in=f0 + rnd.randint(0, 30)), SPINE[1:] + NECK))
for r, fn, bones in jobs:
    if bones is ARM_L:
        set_hand(r, "L", 40.0, thumb=20.0); set_hand(r, "R", 40.0, thumb=20.0)
overlay(jobs, f0, f1)

# camera: low over the mud, creeping in toward the listing hull and the faces at the rail
camera([(f0, (15.5, -7.5, 1.0), (2.0, 0.2, 2.6)), (f1, (10.2, -4.4, 1.5), (2.2, 0.4, 2.9))], lens=24)
render(o)
