# Shot 10 (16.3-17.6 s) "across the Muriganga.": the packed launch pulls away from the jetty; pilgrims wave from both
# decks, Meera and Raju at the lower rail, Gopal on the upper deck. Camera low on the water racing beside the hull,
# looking forward along it toward the bow spray; the launch out-runs the camera so we slide from bow to stern + wake.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(10, elev=40, rot=130)
E.water(size=(20000, 20000), z=0.0)
lau, lp = prop("boats", "P_Launch", (0, 0, 0))                          # load the hero copy first (clean part names)
E.far_island(y=4200); E.clouds(base_dir=10.0)
jet = inst("boats", "P_Jetty", (14, -40, 0), yaw=0)                       # the jetty they left, behind/right
far_ferries(10, n=4, area=((-600, 600), (500, 1800)))
for i, (x, y, yw) in enumerate(((-38, 60, 30), (26, 120, -60), (-70, 210, 80))):
    inst("boats", "P_CountryBoat", (x, y, 0.0), yaw=yw)

DECK, UP = 0.85, 3.2
Y0, Y1 = 0.0, 10.5
# accelerate away: eased start, bow lifts a touch, gentle roll
for f in range(f0, f1 + 1, 3):
    t = (f - f0) / (f1 - f0)
    y = Y0 + (Y1 - Y0) * (t * t * (1.2 - 0.2 * t))
    key(lau, f, loc=(0, y, 0.03 * math.sin(f * 0.5)), rot=(0.6 * min(1, t * 2) + 0.2 * math.sin(f * 0.4), 0.5 * math.sin(f * 0.27), 0))
spin(lp["prop"], f0, f1, axis=1, rev_per_s=6.0)
key(lp["flag"], f0, rot=(0, 0, -8)); key(lp["flag"], (f0 + f1) // 2, rot=(0, 0, 10)); key(lp["flag"], f1, rot=(0, 0, -6))
# bow spray both sides + foam wake behind
for sx_ in (1, -1):
    em = plane_emitter("BowEm%d" % sx_, (1.25 * sx_, 11.6, 0.05), size=(0.5, 2.4), normal=(sx_ * 0.9, 0.45, 0.55), parent=lau)
    spray(em, f0 - 20, f1, rate=40000, size=0.032, speed=(7.0, 3.0), life=18, name="BowSpray%d" % sx_)
    em2 = plane_emitter("SideEm%d" % sx_, (3.15 * sx_, 6.0, 0.02), size=(0.3, 5.0), normal=(sx_ * 0.8, -0.2, 0.6), parent=lau)
    spray(em2, f0 - 20, f1, rate=6000, size=0.03, speed=(2.5, 1.2), life=14, name="SideSpray%d" % sx_)
foam_v("BowWave", lau, (0.0, 12.6), half_angle=17.0, length=34.0, w0=0.5, w1=4.5)
foam_v("SternWake", lau, (0.0, -10.5), half_angle=14.0, length=60.0, w0=3.0, w1=9.0, wash=(-12.0, 70.0, 4.5, 10.0), z=0.025)

rnd = random.Random(10)
jobs = []
# lower deck, starboard rail (+X faces the camera)
low = [("CrowdW1", 4.6), ("CrowdM1", 3.5), ("CrowdW3", 2.4), ("Meera", 1.1), ("Raju", 0.25), ("CrowdW2", -0.9), ("Sadhu1", -2.0),
       ("CrowdY1", -3.1), ("CrowdW4", -4.3), ("CrowdM2", -5.5)]
top = [("Girl", 3.4), ("CrowdW2", 2.2), ("Sadhu2", 0.9), ("Gopal", -0.4), ("CrowdW1", -1.7), ("CrowdM1", -3.0), ("CrowdW3", -4.4)]
rigs = {}
for deck, row, z in (("L", low, DECK), ("U", top, UP)):
    for i, (nm, y) in enumerate(row):
        r = cast(nm, as_name="%s%d" % (deck, i))
        x = 2.38 + rnd.uniform(-0.06, 0.06) if nm != "Raju" else 2.5
        on_boat(r, lau, x, y, z, yaw=90 + rnd.uniform(-25, 25))
        n = f1 - f0 + 1
        if nm == "Raju":
            act(r, "79_69", f0, nframes=n, src=330)                       # very happy, bouncing
            jobs.append((r, wave_fn("R", phase=0.0, speed=0.75, amp=0.5), ARM_R))
            jobs.append((r, wave_fn("L", phase=1.4, speed=0.75, amp=0.45), ARM_L))
            smile(r, 0.9, open_=0.35)
        elif nm == "Meera":
            idle(r, f0, n, rnd, clip="77_02", src=300)
            jobs.append((r, wave_fn("R", phase=0.6, speed=0.45, amp=0.3), ARM_R))
            smile(r, 0.55)
        elif nm == "Gopal":
            idle(r, f0, n, rnd, clip="18_08", src=900)
            jobs.append((r, wave_fn("L", phase=2.0, speed=0.5, amp=0.35), ARM_L))
            smile(r, 0.5)
        else:
            idle(r, f0, n, rnd)
            if rnd.random() < 0.7:
                side = rnd.choice("LR")
                jobs.append((r, wave_fn(side, phase=rnd.uniform(0, 6), speed=rnd.uniform(0.45, 0.7), amp=rnd.uniform(0.3, 0.5),
                                        start=f0 + rnd.randint(-6, 12)), ARM_L if side == "L" else ARM_R))
            smile(r, rnd.uniform(0.3, 0.6))
        rigs[r.name] = r
for r, fn, bones in jobs:
    set_hand(r, "L" if bones is ARM_L else "R", 6.0)
overlay(jobs, f0, f1)
blink(rigs["L3.rig"] if "L3.rig" in rigs else list(rigs.values())[3], [f0 + 14])

# camera: low on the water off the starboard side, racing alongside; the launch out-runs it (bow -> stern)
camera([(f0, (10.8, 0.5, 0.95), (0.0, 8.0, 2.3)), (f1, (10.5, 3.8, 1.05), (0.0, 7.0, 2.4))], lens=19, shake=0.03, seed=10)
bake_fx(f0 - 22, f1)
render(o)
