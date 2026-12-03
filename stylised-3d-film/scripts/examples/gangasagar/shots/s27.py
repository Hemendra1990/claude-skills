# Shot 27 (51.9-56.2 s) "Would you still take the boat?": golden hour on the river. Gopal, standing on the stern deck
# of his country boat, turns to us, smiles and holds out his hand; behind him the island and the Mela glow.
# Camera: eased push in to his face, then crane up and back over him to the island; the last ~1.5 s hold still
# for the end card.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_c import *

o = args()
f0, f1 = new_shot(27, elev=9, rot=198, sun_energy=3.2, sun_col=(1.0, 0.72, 0.45), horizon="#f3c48e", mid="#d6b9a8", zenith="#5f83c0")
E.water(size=(20000, 20000), z=0.0)
E.clouds(n=20, base_dir=0.0, arc=(-60, 60), dist=(1800, 4500), height=(300, 700))

# ---- the island and the Mela across the water
ISL = 520.0
E.bank("Island", length=4000, depth=800, loc=(0, ISL, 0), face=-1, beach=55, height=2.6)
for i in range(-5, 6):
    for j in range(0, 4):
        inst("mela", "P_MelaBlock_s%d" % (1 + (i + j) % 2), (i * 120.0, ISL + 150 + j * 120.0, 2.3))
inst("mela", "P_Temple", (25, ISL + 60, 2.3), yaw=185)
rr = random.Random(27)
for k in range(26):
    inst("mela", "P_Palm" if k % 3 else "P_Casuarina", (rr.uniform(-650, 650), ISL + rr.uniform(70, 110), 2.0), yaw=rr.uniform(0, 360))
for k in range(14):
    inst("mela", "P_FlagPole", (rr.uniform(-300, 300), ISL + rr.uniform(60, 90), 2.0))
E.far_island(y=3200)
# a launch and boats crossing in the distance
for i, (x, y, yaw, v) in enumerate(((-160, 420, -95, "_v1"), (210, 600, 80, ""))):
    lr, _ = prop("boats", "P_Launch" + v, (x, y, 0), yaw=yaw)
    for f in range(f0 - 6, f1 + 7, 6):
        t = (f - f0) / (f1 - f0)
        key(lr, f, loc=(x + (-14 if yaw > 0 else 14) * t * 4, y, 0.04 * math.sin(f * 0.3 + i)), rot=(0.5 * math.sin(f * 0.2 + i), 0.4 * math.sin(f * 0.17), yaw))
    linear(lr); wake(lr, length=60, width=6.0, y0=-13.0, name="Wake%d" % i)
for x, y, yaw in ((-45, 90, 30), (60, 160, -60), (-110, 250, 80)):
    b, _ = prop("boats", "P_CountryBoat", (x, y, 0), yaw=yaw)
    rock(b, f0, f1, (x, y, 0), yaw, seed=int(x))

# ---- Gopal's boat, broadside to us, rocking and drifting a little
bt, bp = prop("boats", "P_CountryBoat", (0, 0, 0), yaw=90)
rock(bt, f0, f1, lambda f: (0.4 * (f - f0) / (f1 - f0), 0.0, 0.0), 90, amp=(1.3, 0.9), heave=0.035, step=5, seed=27)
SXY = bt["stand_xy"]; STZ = bt["stand_z"]
go = cast("Gopal")
poses.relaxed(go, legs=0.6)
go.location = (0, 0, 0); go.rotation_euler = (0, 0, 0)
poses.ground(go)
FOOT = go.location.z
go.parent = bt
go.location = (SXY[0], SXY[1], STZ + FOOT); go.rotation_euler = (0, 0, math.radians(-90))    # faces us (-Y world)


oar = next(v for k, v in bp.items() if k.startswith("oar"))
HL = Vector(bt["oar_handle"])


def left_on_oar(rig):
    inv = rig.matrix_world.inverted()
    poses.reach(rig, "L", inv @ (bt.matrix_world @ (HL + Vector((0.0, 0.08, -0.06)))), hint=(1.0, 0.2, -0.7))
    poses.curl(rig, "L", 72.0, thumb=35.0)


def turn_pose(rig, f, head_yaw, nod=0.0):
    bpy.context.scene.frame_set(f)
    poses.relaxed(rig, legs=0.6)
    poses.spine(rig, fwd=2.0, yaw=head_yaw * 0.3)
    poses.head(rig, nod=nod, yaw=head_yaw)


def offer_pose(rig, f, reach=1.0, breathe=0.0, nod=0.0):
    """Right hand held out to us, palm up, at chest height (offering to help us aboard); the oar rests behind him."""
    bpy.context.scene.frame_set(f)
    poses.relaxed(rig, legs=0.6)
    poses.spine(rig, fwd=6.0 + breathe)
    poses.head(rig, nod=-3.0 + nod, tilt=4.0)
    sh = poses.head_of(rig, "upperarm01.R")
    poses.reach(rig, "R", sh + Vector((0.04, -0.30 - 0.30 * reach, -0.42 + 0.12 * reach)), hint=(1.0, 0.2, -0.8))
    poses.palm_to(rig, "R", (0.0, -0.2, 1.0))
    poses.curl(rig, "R", 8.0, thumb=0.0)


key_pose(go, f0 - 2, turn_pose, f0 - 2, 28.0, 2.0)
key_pose(go, f0 + 6, turn_pose, f0 + 6, 12.0, 0.0)
key_pose(go, f0 + 14, turn_pose, f0 + 14, 0.0, -2.0)
key_pose(go, f0 + 22, offer_pose, f0 + 22, 0.6)
key_pose(go, f0 + 30, offer_pose, f0 + 30, 1.0)
for i, f in enumerate(range(f0 + 42, f1 + 13, 12)):
    up = -11.0 * min(1.0, max(0.0, (f - (f0 + 58)) / 26.0))     # his eyes follow us as the camera cranes up
    key_pose(go, f, offer_pose, f, 1.0 - 0.06 * math.sin(i * 1.1), 0.8 * math.sin(i * 1.3), 1.2 * math.sin(i * 0.9) + up)
smile(go, 0.3, f0); smile(go, 0.7, f0 + 12, open_=0.1); smile(go, 1.0, f0 + 28, open_=0.22); smile(go, 1.0, f1, open_=0.2)
blink(go, [f0 + 10, f0 + 62, f0 + 104])
bpy.context.scene.frame_set(f0 + 52)
EYE = go.matrix_world @ go.pose.bones["eye.R"].head
print("GOPAL eye", EYE)

# ---- camera: push in to his face, crane up and back over him to the island, hold
ex, ey, ez = EYE
cam = camera([(f0, (ex + 0.1, ey - 6.0, ez - 0.15), (ex, ey, ez - 0.55)),
              (f0 + 52, (ex - 0.03, ey - 1.95, ez + 0.02), (ex - 0.02, ey, ez - 0.16)),
              (f0 + 58, (ex - 0.03, ey - 1.90, ez + 0.03), (ex - 0.02, ey, ez - 0.15)),
              (f0 + 84, (ex + 0.4, ey - 4.6, ez + 1.35), (2.0, ISL, -50.0)),
              (f1, (ex + 0.4, ey - 4.6, ez + 1.35), (2.0, ISL, -50.0))],
             lens=[(f0, 32.0), (f0 + 58, 32.0), (f0 + 84, 28.0), (f1, 28.0)])
render_c(o, look_haze=0.22, haze_col=(0.93, 0.83, 0.70))
