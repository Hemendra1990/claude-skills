# Shot 5 (7.1-8.0 s) "walk,": close and low on Raju's bare feet walking down the wet sand into the shallows; the water
# laps over his toes; the feet stop. The camera dollies with the feet, then tilts up to Raju looking across the river.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import lib_a as A

o = args()
f0, f1 = new_shot(5, elev=34, rot=200)
h = A.shore_h(edge=0.0)
gz = h
FH = f0 + 19                                          # feet stop
ra = A.cast("Raju")
A.place(ra, 0.0, -0.15, yaw=180, z=h(0.0, -0.15))
A.blend_clips(ra, f0, f1, "02_01", 236, "77_02", 420, FH - 7, FH + 1)     # walk, then settle into standing
for f in range(f0, f1 + 1):                          # walk forward, easing to a stop at FH
    t = min(1.0, (f - f0) / (FH - f0)); u = t * (2 - t) if t > 0.6 else t * 0.8 / 0.6 * (2 - 0.6) / 1.4 * 1.0
    y = -0.15 + 0.9 * (1 - (1 - t) ** 1.6)
    ra.location = (0.0, y, h(0.0, y)); ra.keyframe_insert("location", frame=f)
RT.offset_bone(ra, "head", (-40, 0, 0), FH - 2, f1, ramp=6)         # the standing clip looks down: lift his gaze across the river
A.smile(ra, 0.6, open_=0.12)
A.ground_fix(ra, f0, f1, per_frame=True, step=1)
A.park(ra)
# a few pilgrims nearby in the shallows and on the sand (seen in the tilt-up)
spec = [("CrowdW1", -2.4, 1.4, 170, "02_06"), ("CrowdM1", 2.8, 2.2, 200, "02_06"), ("Meera", -0.9, -1.2, 175, "141_20"),
        ("CrowdW3", -4.6, -1.8, 160), ("Sadhu1", 4.4, -1.0, 190), ("Girl", -6.0, 0.4, 150, "79_69")]
A.crowd(spec, f0, f1, seed=5, ground=gz)
h = A.mainland(f0, f1, boats=True)
wat = bpy.data.objects["Water"]
wat.data.materials[0] = A.shallow_water()
# camera: low beside the feet, dollying with them; after they stop, tilt up to his face looking across
foot = lambda f: -0.15 + 0.9 * (1 - (1 - min(1.0, (f - f0) / (FH - f0))) ** 1.6)
A.camera([(f0, (0.62, foot(f0) - 0.15, 0.17), (0.0, foot(f0) + 0.05, 0.06)),
          (f0 + 9, (0.62, foot(f0 + 9) - 0.1, 0.17), (0.0, foot(f0 + 9) + 0.08, 0.07)),
          (FH, (0.64, foot(FH) - 0.05, 0.18), (0.0, foot(FH) + 0.08, 0.08)),
          (f1, (1.2, 0.05, 0.28), (0.0, 1.05, 0.9))], lens=[(f0, 30), (FH, 30), (f1, 24)])
A.render(o, look_haze=0.25)
