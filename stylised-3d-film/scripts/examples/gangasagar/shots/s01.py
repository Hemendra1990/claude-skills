# Shot 1 (0.0-2.4 s) "This tiny island pulled in": frame 0 = Raju's face, wide-eyed and smiling in the morning wind on the
# mainland beach; slow push to his eyes, then the camera swings over his shoulder to Sagar island across the water: the
# temple and the Mela's tents on the far shore in morning gold. Pilgrims bathe at the water's edge, flags stream.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import lib_a as A

o = args()
f0, f1 = new_shot(1, elev=22, rot=12, sun_energy=3.4, sun_col=(1.0, 0.76, 0.50), horizon="#f2d3a8", mid="#b4c8dc", zenith="#5d86c2")
h = A.shore_h(edge=0.0)
A.terrain_nu("Shore", A.graded(-700, 700, 0, 0.4, 25), A.graded(-600, 80, -2, 0.4, 25), h, A.sand())
# ---- Raju and Meera at the water's edge, facing the island
RY = -2.2
ra = A.cast("Raju")
A.place(ra, 0.0, RY, yaw=180, z=h(0.0, RY))
A.act(ra, "77_02", f0, nframes=f1 - f0 + 1, src=400)
RT.offset_bone(ra, "head", (-44, 0, 0), f0, f1, ramp=0)      # the clip looks at the ground: lift his gaze to the island
A.smile(ra, 0.75, f=f0, open_=0.12)
for b in [c for c in ra.children if c.type == "MESH" and c.data.shape_keys]:
    ks = b.data.shape_keys.key_blocks
    for k in ("x_eyebrows-left-inner-up", "x_eyebrows-right-inner-up"):
        if k in ks:
            ks[k].value = 0.6; ks[k].keyframe_insert("value", frame=f0)
A.blink(ra, [44])
A.ground_fix(ra, f0, f1)
A.park(ra)
me = A.cast("Meera")
A.place(me, -0.75, RY - 0.35, yaw=185, z=h(-0.75, RY - 0.35))
A.act(me, "141_20", f0, nframes=f1 - f0 + 1, src=600)
A.smile(me, 0.4)
A.ground_fix(me, f0, f1)
A.park(me)

# ---- pilgrims around: bathers in the shallows, people on the sand behind
spec = [("CrowdW1", 2.6, 1.2, 175, "02_06"), ("CrowdM1", -3.4, 2.0, 190, "02_06"), ("Sadhu1", 5.5, 0.4, 160, "02_06"),
        ("CrowdW3", -6.5, -0.6, 200, None), ("CrowdW2", 1.8, -6.5, 20, None), ("CrowdM2", -2.6, -8.0, -10, None),
        ("Girl", 3.4, -4.6, 160, "79_69"), ("CrowdW4", -4.2, -5.2, 30, None), ("Sadhu2", 0.6, -11.5, 0, None),
        ("CrowdY1", -1.2, -14.0, 170, None), ("CrowdW1", 4.8, -10.5, -30, None)]
rigs = A.crowd(spec, f0, f1, seed=1, ground=h)
for r in rigs[8:]:
    A.lighten(r)
# walkers along the beach behind them
A.walker("CrowdW2", [(-12, -9), (8, -10)], f0, f1, seed=2, z_fn=h, as_name="WalkW2")
A.walker("CrowdM1", [(10, -12.5), (-8, -12.0)], f0, f1, seed=3, z_fn=h, as_name="WalkM1")
wat = A.lap_water(f0, f1)
# ---- Sagar island across the water (brought to ~650 m so the camp reads in the over-shoulder)
FY = 650.0
far = W.box("FarBeach", (0, FY + 300, 0.55), (5000, 620, 1.3), A.sand("FarSand", "#d6bf93", "#a88f6a", 0.3))
for i in range(-6, 7):
    for j in range(0, 3):
        if (i, j) in ((0, 0), (-1, 0)):
            continue
        A.inst("mela", "P_MelaBlock_s%d" % (1 + (i + j) % 2), (i * 120.0 - 20, FY + 95 + j * 120, 1.2), yaw=180)
A.inst("mela", "P_Temple", (-48, FY + 70, 1.2), yaw=180)
for k in range(12):
    A.inst("mela", "P_FlagPole", (-120 + k * 22, FY + 22, 1.2), yaw=180)
E.far_island("FarTrees", y=FY + 420, width=4200, trees=500)
far_crowd = A.scatter((-260, 200, FY + 8, FY + 40), 700, 11, lambda x, y: 1.2)
A.standins("FarPilgrims", far_crowd, seed=1)
E.clouds(base_dir=0.0, center=(0, 300), height=(500, 900))
E.clouds(n=8, seed=9, base_dir=180.0, dist=(1500, 3000))

# set dressing on the mainland: flags, stalls, palms, a far crowd
for k, (x, y) in enumerate([(-3.0, -16), (2.5, -19), (7.0, -15), (-8.0, -18), (12, -22), (-14, -24)]):
    A.prop("mela", "P_FlagPole", (x, y, h(x, y)), yaw=150 + 17 * k)
for k, (x, y) in enumerate([(-6, -28), (-2.2, -29), (1.6, -28.5), (5.4, -29)]):
    A.inst("mela", "P_Stall", (x, y, h(x, y)), yaw=0 if k % 2 else 4)
for k, (x, y) in enumerate([(-11, -34), (9, -37), (-20, -40), (17, -42), (-4, -46), (28, -36), (-30, -33)]):
    A.inst("mela", "P_Palm" if k % 2 else "P_Casuarina", (x, y, h(x, y) - 0.05), yaw=k * 50)
back = A.scatter((-60, 60, -60, -22), 450, 5, lambda x, y: h(x, y), avoid=lambda x, y: abs(x) < 9 and y > -30)
A.standins("BackPilgrims", back, seed=2)
shore_far = A.scatter((-220, 220, -26, -1), 500, 6, lambda x, y: h(x, y), avoid=lambda x, y: abs(x) < 40)
A.standins("ShorePilgrims", shore_far, seed=3)

A.unpark()
# ---- camera: on his face, push to the eyes, then round over his right shoulder to the island
bpy.context.scene.frame_set(f0)
A.unpark()
bpy.context.scene.frame_set(f0)
eye = ra.matrix_world @ ((ra.pose.bones["eye.L"].head + ra.pose.bones["eye.R"].head) * 0.5)
print("EYE", eye)
ex, ey, ez = eye
cam = A.camera([(f0, (ex + 0.0, ey + 0.70, ez + 0.03), (ex, ey, ez - 0.02)),
                (f0 + 24, (ex + 0.0, ey + 0.52, ez + 0.02), (ex, ey, ez)),
                (f0 + 46, (ex + 0.62, ey - 0.25, ez + 0.10), (ex, ey + 0.05, ez - 0.02)),
                (f0 + 58, (ex + 0.26, ey - 1.1, ez + 0.22), (ex - 0.05, ey + 3.0, ez - 0.05)),
                (f1, (ex + 0.14, ey - 1.55, ez + 0.32), (ex - 0.8, ey + 48, ez + 0.25))],
               lens=[(f0, 38), (f0 + 30, 40), (f1, 45)])
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0
cam.data.dof.focus_distance = 0.66
cam.data.dof.keyframe_insert("focus_distance", frame=f0)
cam.data.dof.focus_distance = 0.52; cam.data.dof.keyframe_insert("focus_distance", frame=f0 + 24)
cam.data.dof.focus_distance = 0.64; cam.data.dof.keyframe_insert("focus_distance", frame=f0 + 46)
cam.data.dof.focus_distance = 30.0; cam.data.dof.keyframe_insert("focus_distance", frame=f1 - 6)
A.render(o, look_haze=0.25)
