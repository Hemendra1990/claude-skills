# Shot 8 (11.8-14.5 s) "Almost five kilometres of tide,": high aerial straight down on the Muriganga. Launches are small
# white shapes crossing with long foam wakes, country boats smaller still, shoals of sand just breaking the surface,
# cloud shadows sliding over the water. Camera: slow top-down drift along the river.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import lib_a as A

o = args()
f0, f1 = new_shot(8, elev=48, rot=210)
A.lap_water(f0, f1, amp=0.0, mat=A.silty_water())
BARS = [(-120, 90, 70, 22), (-10, -240, 95, 30), (210, 120, 60, 18), (-230, -120, 80, 25)]     # x, y, length, width (m)


def shoal(x, y):
    z = -3.0
    for bx, by, L, wd in BARS:
        u = ((x - bx) * 0.8 + (y - by) * 0.6) / L; v = (-(x - bx) * 0.6 + (y - by) * 0.8) / wd
        z = max(z, -3.0 + 3.35 * math.exp(-(u * u + v * v) * 1.6) + 0.15 * E.fbm(x, y, 0.03, 2, 8))
    return z


A.terrain_nu("Shoals", A.graded(-500, 500, 0, 3.0, 6.0), A.graded(-500, 500, 0, 3.0, 6.0), shoal, E.mud_mat("ShoalMud", wet_level=0.15))
E.clouds(n=6, seed=81, dist=(150, 900), height=(600, 760), arc=(-180, 180), scale=1.2)
# ferries crossing (river runs along X; crossings along Y), 4.5-6 m/s
rr = random.Random(8)
for k, (x, y, d, v) in enumerate([(-95, -170, 1, 5.5), (-20, 60, -1, 5.0), (70, -60, 1, 6.0), (130, 190, -1, 5.0),
                                  (-140, 210, -1, 4.5), (35, -260, 1, 5.5), (175, -150, 1, 5.0)]):
    L = v * (f1 - f0) / FPS
    A.ferry(k % 3, (x, y), (x + rr.uniform(-3, 3), y + d * L), f0, f1, seed=k, wake_len=95, aerial=True)
for k, (x, y, yw) in enumerate([(-60, -40, 20), (95, 110, -70), (-125, 40, 100), (10, 230, 160), (150, 30, 45)]):
    r, p = A.prop("boats", "P_CountryBoat", (x, y, 0), yaw=yw)
    for f in range(f0, f1 + 1, 8):
        t = (f - f0) / FPS
        key(r, f, loc=(x - 1.3 * t * math.sin(math.radians(yw)), y + 1.3 * t * math.cos(math.radians(yw)), 0.02 * math.sin(f * 0.3 + k)),
            rot=(1.5 * math.sin(f * 0.2 + k), 2.0 * math.sin(f * 0.15 + k), yw))
    A.aerial_wake(r, length=26, width=1.6, y0=-4.6, name="BoatWake%d" % k)
# camera: straight down from 430 m, drifting slowly along the river (tiny lead on the target keeps Track-To stable)
A.camera([(f0, (-45, 0, 430), (-45, 2, 0)), (f1, (40, 10, 410), (40, 12, 0))], lens=24)
A.render(o, look_haze=0.12)
