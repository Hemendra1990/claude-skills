# Shot 22 (39.5-42.4 s) "And this week, Railways approved a survey for a train line": on the mainland shore the survey
# engineer bends to his total station and sights across the river; red-and-white ranging rods planted down the beach
# to the water's edge, his assistant at the folding table under the survey umbrella, a launch crossing far out.
# Camera: over his right shoulder, eased push in toward the eyepiece (reveals what he is looking at -> shot 23).
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_c import *

o = args()
f0, f1 = new_shot(22, elev=34, rot=215)
E.water(size=(20000, 20000), z=0.0)
SZ = SURVEY["SZ"]
survey_shore()
E.far_island(y=4800); E.clouds(base_dir=0.0, center=(0, 600))

TX, TY = SURVEY["TX"], SURVEY["TY"]                    # theodolite station (shots 22, 23, 26 share this geography)
AIM = Vector(SURVEY["AIM"])                              # it sights along the planned rail alignment
yaw_t = survey_yaw()
th, tp = prop("bridge", "P_Theodolite", (TX, TY, SZ), yaw=yaw_t)
EYEP = Vector(th["eyepiece"])
# small pan/tilt adjustments while he sights
for f, pan, tilt in ((f0, -0.6, 0.0), (f0 + 30, 0.4, 0.3), (f0 + 55, 0.1, 0.1), (f1, 0.0, 0.0)):
    key(tp["head"], f, rot=(0, 0, pan)); key(tp["scope"], f, rot=(tilt, 0, 0))

bpy.context.view_layer.update()
eye_w = th.matrix_world @ (EYEP + Vector((0, -0.05, 0.01)))     # where his right eye must be
knob_r = th.matrix_world @ Vector((0.13, -0.02, 1.47))          # focus/tangent knob on the right standard
clamp_l = th.matrix_world @ Vector((-0.12, -0.04, 1.36))        # left hand steadies the alidade

# ---- the engineer: bend until his right eye is at the eyepiece, hands on the instrument
ENG = cast("Engineer")
ENG.location = (TX, TY - 0.6, SZ); ENG.rotation_euler = (0, 0, math.radians(180 + yaw_t))


def sight_pose(rig, fwd, nod, knob_twist=0.0, breathe=0.0):
    poses.relaxed(rig, legs=0.62)
    poses.spine(rig, fwd=fwd + breathe, yaw=-4.0)
    poses.head(rig, nod=nod, yaw=-6.0, tilt=-4.0)


def eye_world(rig):
    bpy.context.view_layer.update()
    return rig.matrix_world @ rig.pose.bones["eye.R"].head


def solve(rig):
    """Bend (bisection) so the eye drops to eyepiece height, then slide the rig so the eye sits on the eyepiece."""
    lo, hi = 0.0, 45.0
    for _ in range(14):
        mid = (lo + hi) / 2
        sight_pose(rig, mid, 10.0 + mid * 0.2)
        place_posed(rig, rig.location.x, rig.location.y, math.degrees(rig.rotation_euler.z), SZ)
        if eye_world(rig).z > eye_w.z:
            lo = mid
        else:
            hi = mid
    fwd = (lo + hi) / 2
    sight_pose(rig, fwd, 10.0 + fwd * 0.2)
    place_posed(rig, rig.location.x, rig.location.y, math.degrees(rig.rotation_euler.z), SZ)
    d = eye_w - eye_world(rig)
    rig.location.x += d.x; rig.location.y += d.y
    return fwd


FWD = solve(ENG)
print("ENGINEER bend", FWD, "eye err", (eye_world(ENG) - eye_w).length)


def hands(rig, twist):
    inv = rig.matrix_world.inverted()
    poses.reach(rig, "R", inv @ knob_r, hint=(1.0, 0.4, -0.6))
    poses.reach(rig, "L", inv @ clamp_l, hint=(1.0, 0.4, -0.6))
    poses.curl(rig, "R", 40.0 + twist, thumb=20.0); poses.curl(rig, "L", 30.0, thumb=15.0)
    poses.twist(rig, "wrist.R", twist)


for i, f in enumerate(range(f0 - 4, f1 + 9, 8)):
    br = 0.8 * math.sin(i * 1.3)
    sight_pose(ENG, FWD, 10.0 + FWD * 0.2 + 0.6 * math.sin(i * 0.9), breathe=br)
    hands(ENG, 14.0 * math.sin(i * 1.7))
    key_all(ENG, f)
blink(ENG, [f0 + 20, f0 + 66])
for f in (f0, f1):
    ENG.keyframe_insert("location", frame=f)

# ---- ranging rods down the sight line to the water's edge, and a pair offset across
rods = []
for t in (0.012, 0.031, 0.052):
    p = Vector((TX, TY, 0)) + (Vector((AIM.x, AIM.y, 0)) - Vector((TX, TY, 0))) * t
    rods.append(inst("bridge", "P_RangingRod", (p.x, p.y, ground_z(p.x, p.y)), yaw=20))
for (x, y) in ((TX - 14.0, TY + 9.0), (TX + 11.0, TY + 22.0)):
    rods.append(inst("bridge", "P_RangingRod", (x, y, ground_z(x, y))))
# survey kit (table, clipboard, umbrella, prism pole) and the assistant
kit = inst("bridge", "P_SurveyKit", (TX + 2.2, TY + 5.2, SZ), yaw=150)
asst = extras([("CrowdY1", (TX + 2.9, TY + 6.0), face_dir(-2.9, -6.0), "141_20")], f0, f1, seed=22, surf=lambda x, y: SZ)[0]
hard_hat(asst, "#f2b81b", f=f0); recolor(asst, "shirt", "#4f7f8a")
# fishermen mending a net at a beached country boat down the shore
bt = inst("boats", "P_CountryBoat", (TX + 10.0, 15.0, 0.1), yaw=70, tilt=(0, 4))
extras([("CrowdM2", (TX + 12.0, 11.5), 120, "40_10"), ("CrowdM1", (TX + 8.4, 12.2), 240, "18_08")], f0, f1, seed=23)

# a launch crossing far out, and two country boats
lr, _ = prop("boats", "P_Launch_v1", (-200, 650, 0), yaw=-90)
for f in range(f0 - 6, f1 + 7, 6):
    t = (f - f0) / (f1 - f0)
    key(lr, f, loc=(-200 + 25 * t, 650, 0.04 * math.sin(f * 0.3)), rot=(0.6 * math.sin(f * 0.2), 0.4 * math.sin(f * 0.17), -90))
linear(lr); wake(lr, length=60, width=6.0, y0=-13.0)
for x, y, yaw in ((90, 180, 40), (-60, 300, -70)):
    b, _ = prop("boats", "P_CountryBoat", (x, y, 0), yaw=yaw)
    rock(b, f0, f1, (x, y, 0), yaw, seed=int(x))

# ---- camera: over the right shoulder, eased push in to beside his ear, looking down the scope
side = Matrix.Rotation(math.radians(yaw_t), 3, "Z")
def T(v):
    return Vector((TX, TY, SZ)) + side @ Vector(v)
camera([(f0, T((0.62, -2.35, 1.92)), T((-0.08, 0.2, 1.42))),
        (f1, T((0.40, -1.15, 1.95)), T((-0.06, 1.2, 1.48)))], lens=[(f0, 28.0), (f1, 33.0)])
render_c(o)
