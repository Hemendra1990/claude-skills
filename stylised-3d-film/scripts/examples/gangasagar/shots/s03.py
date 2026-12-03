# Shot 3 (5.0-6.2 s) "And not one of them could": mainland shore. Meera and Raju stand at the water's edge seen from
# behind, Raju points across at the far line of the island, Meera watches; pilgrims all round them (bathing in the
# shallows, standing, walking), ferries crossing far out. Camera: slow eased push in from behind.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import lib_a as A

o = args()
f0, f1 = new_shot(3, elev=34, rot=200)
h = A.shore_h(edge=0.0)
gz = h
# the family at the edge of the wet sand, facing the river (+Y)
ra = A.cast("Raju"); A.place(ra, 0.35, -1.1, yaw=184, z=h(0.35, -1.1))
A.act(ra, "13_27", f0, nframes=f1 - f0 + 1)
me = A.cast("Meera"); A.place(me, -0.45, -1.3, yaw=176, z=h(-0.45, -1.3))
A.act(me, "141_20", f0, nframes=f1 - f0 + 1, src=700)
A.ground_fix(ra, f0, f1); A.ground_fix(me, f0, f1)
A.park(ra); A.park(me)
A.family_crowd(h, f0, f1, seed=3)
h = A.mainland(f0, f1)
A.camera([(f0, (0.1, -7.6, 1.75), (0.0, 10.0, 1.05)), (f1, (0.05, -5.4, 1.62), (0.0, 10.0, 1.05))], lens=28)
A.render(o, look_haze=0.3)
