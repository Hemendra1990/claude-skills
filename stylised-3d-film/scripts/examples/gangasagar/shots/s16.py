# Shot 16 (26.5-28.4 s) "they froze for five hours.": on the stranded launch's lower deck. Meera sits on a bench
# fanning herself with a palm-leaf hand fan; Raju lies asleep with his head on her lap, her hand on his shoulder; other
# pilgrims sit and wait at time-lapse speed while the sun sinks from overhead to low afternoon and the light and the
# rail shadows sweep across the deck. Camera locked mid shot (a faint creep in).
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(16, elev=70, rot=180)
N = f1 - f0 + 1
DECK = 0.85
E.water(size=(20000, 20000), z=-0.9)


def bed(x, y):
    return 0.05 + 0.25 * E.fbm(x, y, 0.02, 3, 16) - max(0.0, E.fbm(x, y, 0.05, 2, 17) - 0.2) * 3.0


E.terrain("Flats", (500, 500), (150, 150), bed, E.mud_mat("Flats.mud", dry="#9a8466", wet="#5f4c38", wet_level=0.2), (0, 0, 0))
E.far_island(y=4200); E.clouds(base_dir=-90.0, seed=16)
lau, lp = prop("boats", "P_Launch", (0, 0, 1.08), tilt=(0.6, -1.5))          # resting on the mud, slight list to port
inst("boats", "P_Launch_v2", (-34, 22, 1.0), yaw=70, tilt=(1.2, 4.0))       # another stranded launch beyond the port rail
bpy.context.view_layer.update()


def to_boat(p):
    return lau.matrix_world.inverted() @ p


# ---------------------------------------------------------------- Meera, seated (CMU 13_04 seated stretch)
me = cast("Meera")
MX, MY = -2.05, 0.0
on_boat(me, lau, MX, MY, DECK, yaw=90)                                     # back to the port rail, facing in
act(me, "13_04", f0, nframes=N, src=2790, step=4)
sc = bpy.context.scene
sc.frame_set(f0); bpy.context.view_layer.update()
mw = me.matrix_world
P = {b: to_boat(mw @ me.pose.bones[b].head) for b in ("upperleg01.L", "upperleg01.R", "lowerleg01.L", "lowerleg01.R", "root")}
SEAT = min(P["upperleg01.L"].z, P["upperleg01.R"].z) - 0.11
hipx = (P["upperleg01.L"].x + P["upperleg01.R"].x) / 2
print("SEAT", round(SEAT, 3), "hipx", round(hipx, 3), {k: tuple(round(c, 2) for c in v) for k, v in P.items()})
# bench (wooden, legs to the deck) under her and long enough for Raju
wood = W.mat("Bench", "#8a5a34", rough=0.7, vary=0.15, vary_scale=4.0)
BX = hipx + 0.06
parts = [W.box("bench.top", (BX, 0.45, SEAT - 0.03), (0.62, 2.7, 0.06), wood, bevel=0.01)]
for yy in (-1.25, 1.25):                                                     # legs at the bench ends, clear of her saree
    for xx in (-0.24, 0.24):
        parts.append(W.box("bench.leg", (BX + xx, 0.45 + yy, (DECK + SEAT - 0.06) / 2), (0.06, 0.06, SEAT - 0.06 - DECK), wood))
bench = W.join(parts, "Bench")
bench.parent = lau; bench.matrix_parent_inverse.identity()

# thigh top where Raju's head rests (her left thigh is toward +Y)
kneeL, hipL = P["lowerleg01.L"], P["upperleg01.L"]
T = hipL.lerp(kneeL, 0.45) + Vector((0, 0, 0.085))

# ---------------------------------------------------------------- Raju asleep, head on her lap (hand-keyed)
ra = cast("Raju")
ra.parent = lau; ra.matrix_parent_inverse.identity()


def raju_pose(rig, breath=0.0):
    poses.reset(rig)
    poses.leg(rig, "L", (0.0, -0.85, -0.55), (0.0, 0.55, -0.85), foot=(0.0, -0.6, -0.8))     # knees drawn up, curled
    poses.leg(rig, "R", (0.04, -0.75, -0.65), (0.02, 0.45, -0.9), foot=(0.0, -0.6, -0.8))
    poses.spine(rig, fwd=14.0 + breath, side=10.0)
    poses.arm(rig, "R", (0.10, -0.75, -0.25), (-0.35, -0.85, 0.35), palm=(-1, 0, 0))        # hands tucked by his chest
    poses.arm(rig, "L", (0.25, -0.55, -0.6), (-0.15, -0.9, 0.05), palm=(0, 0, -1))
    poses.curl(rig, "L", 30.0, thumb=10.0); poses.curl(rig, "R", 30.0, thumb=10.0)
    poses.head(rig, nod=8.0, tilt=16.0)


raju_pose(ra)
headc = poses.head_of(ra, "head") + Vector((0.0, -0.03, 0.08))
H = headc + Vector((-0.115, 0.0, 0.0))                                      # side of his head on her thigh (his right side down)
hipc = poses.head_of(ra, "root") + Vector((-0.14, 0.0, 0.0))                # his right hip on the bench
# base orientation: his up -> boat -Y (head toward Meera), his front -> +X (camera), his left -> up
R0 = Matrix(((0, -1, 0), (0, 0, -1), (1, 0, 0)))                            # columns: X->(0,0,1), Y->(-1,0,0), Z->(0,-1,0)
v = R0 @ (H - hipc)
l = math.hypot(v.y, v.z)
want_dz = T.z - SEAT
phi0 = math.atan2(v.z, v.y)
phi1 = math.atan2(want_dz, -math.sqrt(max(1e-6, l * l - want_dz * want_dz)))
Rx = Matrix.Rotation(phi1 - phi0, 3, "X")
R = Rx @ R0
ra.rotation_mode = "XYZ"; ra.rotation_euler = R.to_euler("XYZ")
ra.location = T - R @ H
for f in range(f0, f1 + 1, 8):                                              # slow breathing
    hold_pose(ra, raju_pose, f, breath=1.2 * math.sin((f - f0) * 0.35))
for k in ("x_eye-left-closure", "x_eye-right-closure"):                     # eyes drift shut, then stay shut
    for b in [c for c in ra.children if c.type == "MESH" and c.data.shape_keys and k in c.data.shape_keys.key_blocks]:
        kb = b.data.shape_keys.key_blocks[k]
        for f, val in ((f0, 0.55), (f0 + 10, 0.75), (f0 + 13, 0.5), (f0 + 24, 1.0), (f1, 1.0)):
            kb.value = val; kb.keyframe_insert("value", frame=f)
smile(ra, 0.15)

# ---------------------------------------------------------------- Meera's arms: fan (right), hand on Raju (left)
sc.frame_set(f0); bpy.context.view_layer.update()
shoulder_w = ra.matrix_world @ (poses.head_of(ra, "upperarm01.L") + Vector((0.0, 0.0, 0.02)))


def meera_arms(rig, f):
    s = math.sin((f - f0) * 0.62)
    poses.arm(rig, "R", (0.70, -0.20, -0.45), (0.30 + 0.22 * s, -0.40, 0.85), palm=(-1.0, -0.1, 0.0))   # fan beside her face
    poses.aim(rig, "wrist.R", tuple(Vector((0.25 + 0.45 * s, -0.25, 1.0))))
    tgt = rig.matrix_world.inverted() @ shoulder_w
    poses.reach(rig, "L", tgt, hint=(1.0, 0.2, -0.5))
    poses.palm_to(rig, "L", (0, 0, -1))
    poses.head(rig, nod=6.0, yaw=8.0 * math.sin((f - f0) * 0.1))


set_hand(me, "R", 45.0, thumb=30.0); set_hand(me, "L", 12.0, thumb=4.0)
overlay([(me, meera_arms, ARM_L + ARM_R + NECK)], f0, f1)
fan = hand_fan(me, "wrist.R", off=(0.0, -0.06, 0.02), rot=(0, 0, 90))
smile(me, 0.25)
blink(me, [f0 + 9, f0 + 33, f0 + 51])

# ---------------------------------------------------------------- others waiting, time-lapse fidget (3x)
rnd = random.Random(16)
for i, (nm, x, y, yaw, clip, src) in enumerate((("CrowdW2", -2.05, -2.6, 90, "13_04", 3990), ("Sadhu1", -2.0, -4.2, 90, "13_04", 4200),
                                                ("CrowdM1", 1.9, 3.2, -100, "141_20", None), ("CrowdW3", 2.1, 4.4, -80, "40_10", None),
                                                ("CrowdY1", 0.6, -6.5, 160, "77_02", None), ("Girl", -0.4, -6.0, 200, "141_20", None))):
    r = cast(nm, as_name="W%d" % i)
    on_boat(r, lau, x, y, DECK, yaw=yaw)
    if clip == "13_04":
        act(r, clip, f0, nframes=N, src=src, step=12)
        sc.frame_set(f0); bpy.context.view_layer.update()
        hz = min(to_boat(r.matrix_world @ r.pose.bones[b].head).z for b in ("upperleg01.L", "upperleg01.R")) - 0.11
        hx = sum(to_boat(r.matrix_world @ r.pose.bones[b].head).x for b in ("upperleg01.L", "upperleg01.R")) / 2
        b2 = W.box("bench2", (hx + 0.06, y, hz - 0.03), (0.55, 1.1, 0.06), wood, bevel=0.01)
        legs = [W.box("bl", (hx + 0.06 + dx, y + dy, (DECK + hz - 0.06) / 2), (0.06, 0.06, hz - 0.06 - DECK), wood) for dx in (-0.2, 0.2) for dy in (-0.45, 0.45)]
        bb = W.join([b2] + legs, "Bench%d" % i); bb.parent = lau; bb.matrix_parent_inverse.identity()
    else:
        idle(r, f0, N, rnd, clip=clip, src=src, step=12)

# ---------------------------------------------------------------- hours pass: sun swings from overhead to low afternoon
sun_keys([(f0, 58, 175, 3.0, (1.0, 0.95, 0.86)), ((f0 + f1) // 2, 42, 130, 3.0, (1.0, 0.88, 0.72)), (f1, 16, 95, 2.6, (1.0, 0.70, 0.45))])
cam = camera([(f0, (1.35, -0.25, DECK + 0.8), (MX + 0.1, 0.3, DECK + 0.78)), (f1, (1.22, -0.2, DECK + 0.8), (MX + 0.1, 0.3, DECK + 0.78))], lens=23)
for ob in (cam, bpy.data.objects["Cam.target"]):
    ob.parent = lau; ob.matrix_parent_inverse.identity()
render(o)
