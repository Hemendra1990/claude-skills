# Shot 7 (9.0-11.8 s) "Because between them and the island lies this river.": from behind Meera and Raju at the water's
# edge the camera cranes up and back; the crowd on the beach drops below, and the river opens out - wide brown-blue
# water, ferries crawling across, the island only a thin line on the horizon.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import lib_a as A

o = args()
f0, f1 = new_shot(7, elev=34, rot=200)
h = A.shore_h(edge=0.0)
bpy.context.scene.frame_set(f0)
ra = A.cast("Raju"); A.place(ra, 0.35, -1.1, yaw=182, z=h(0.35, -1.1))
A.act(ra, "77_02", f0, nframes=f1 - f0 + 1, src=500)
me = A.cast("Meera"); A.place(me, -0.45, -1.3, yaw=178, z=h(-0.45, -1.3))
A.act(me, "141_20", f0, nframes=f1 - f0 + 1)
A.ground_fix(ra, f0, f1); A.ground_fix(me, f0, f1)
A.park(ra); A.park(me)
A.family_crowd(h, f0, f1, seed=7)
h = A.mainland(f0, f1)
A.camera([(f0, (-0.05, -4.3, 1.45), (0.0, 40.0, 1.0)),
          (f0 + 40, (0.1, -8.0, 6.5), (0.0, 14.0, 0.0)),
          (f1, (0.3, -15.0, 16.5), (0.0, 26.0, 0.0))], lens=[(f0, 26), (f0 + 30, 24), (f1, 20)])
A.render(o, look_haze=0.3)
