# Shot 6 (8.0-9.0 s) "or take a train there.": a three-car EMU local rolls up the line that ends at the river and halts
# at the buffer stop on the water's edge (nose dips, settles). Camera: low in the shallows beyond the buffer stop, the
# train fills the frame; small eased tilt that follows it in. Pilgrims on the sand either side of the track.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import lib_a as A

o = args()
f0, f1 = new_shot(6, elev=36, rot=230)
G = 0.6; END = 60.0                                   # track runs -60..+60 along Y, buffer stop at its +Y end


def h(x, y):
    base = G + 0.04 * E.fbm(x, y, 0.08, 2, 6) * min(1.0, abs(x) / 4.0)
    if y < 61.0:
        return base
    return base - (y - 61.0) / 6.0


A.terrain_nu("Ground", A.graded(-600, 600, 0, 0.5, 25), A.graded(-500, 220, 62, 0.4, 25), h, A.sand("TrackSand", "#c9ae86", "#93785a", 0.08))
wat = A.lap_water(f0, f1)
E.far_island(y=4800, width=12000, trees=1400)
E.clouds(base_dir=180.0, center=(0, -800))
E.clouds(n=8, seed=9, base_dir=0.0, dist=(1500, 3000))
A.inst("vehicles", "P_Track", (0, 0, G))
STOP_Y = END - 0.8
A.inst("vehicles", "P_BufferStop", (0, STOP_Y, G), yaw=180)
tr, tp = A.prop("vehicles", "P_Train", (0, 0, G + 0.647))
NOSE = 10.94
Y_END = STOP_Y - 0.785 - NOSE - 0.22                  # halts 0.22 m short of the buffers
V0, FS = 7.0, f0 + 22
DIST = V0 * (FS - f0) / FPS / 2


def s_at(f):
    t = min(f, FS) - f0; T = FS - f0
    return V0 / FPS * (t - t * t / (2 * T))


for f in range(f0 - 2, f1 + 1):
    tr.location = (0, Y_END - DIST + s_at(f), G + 0.647); tr.keyframe_insert("location", frame=f)
A.linear(tr)
for f, d in ((f0, 0), (FS - 2, 0), (FS + 1, -0.35), (FS + 4, 0.12), (f1, 0)):
    tr.rotation_euler.x = math.radians(d); tr.keyframe_insert("rotation_euler", index=0, frame=f)
for k, w in tp.items():
    if k.startswith("wheelset"):
        a0 = w.rotation_euler.x
        for f in range(f0 - 2, f1 + 1, 1):
            w.rotation_euler.x = a0 - s_at(f) / 0.46; w.keyframe_insert("rotation_euler", index=0, frame=f)
        A.linear(w)
# pilgrims on the sand either side of the track end, some looking at the train, some heading to the water
gz = h
spec = [("CrowdW1", -3.4, 60.5, 120), ("CrowdM1", -4.6, 58.2, 200), ("Sadhu1", 3.8, 59.6, 210), ("CrowdW3", 5.2, 62.6, 170, "02_06"),
        ("Girl", 3.0, 61.8, 230, "79_69"), ("CrowdW2", -2.6, 64.6, 160, "02_06"), ("CrowdM1", 3.4, 65.2, 200, "02_06"), ("CrowdY1", 6.6, 56.5, 240), ("CrowdW4", -7.2, 55.0, 100)]
A.crowd(spec, f0, f1, seed=6, ground=gz)
A.walker("CrowdM2", [(-3.0, 53.0), (-3.2, 58.5)], f0, f1, seed=7, z_fn=h, as_name="WkM2")
A.walker("Sadhu2", [(4.2, 52.0), (4.6, 57.2)], f0, f1, seed=8, z_fn=h, as_name="WkS2")
side = A.scatter((-120, 120, 40, 66), 500, 6, h, avoid=lambda x, y: abs(x) < 12)
A.standins("ShoreCrowd", side, seed=6)
for k, (x, y) in enumerate([(-9, 48), (9.5, 44), (-12, 36), (12, 30), (-15, 22)]):
    A.inst("mela", "P_Palm" if k % 2 else "P_Casuarina", (x, y, h(x, y) - 0.05), yaw=k * 70)
for k, (x, y) in enumerate([(-6.5, 50), (7.0, 49)]):
    A.prop("mela", "P_FlagPole", (x, y, h(x, y)), yaw=200 + 20 * k)
# camera: low in the shallows beyond the buffer stop, looking back up the line; follows the train in and settles
A.camera([(f0, (2.3, 69.6, 0.45), (-0.2, 44.0, 3.0)),
          (FS, (2.05, 69.25, 0.43), (-0.1, 55.0, 2.3)),
          (f1, (2.0, 69.15, 0.43), (-0.1, 56.2, 2.25))], lens=34, shake=0.006)
A.render(o, look_haze=0.3)
