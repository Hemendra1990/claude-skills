# Shot 26 (49.7-51.9 s) "But for now, it's only a survey.": back to reality on the survey beach - one red-and-white
# ranging rod alone at the water's edge, the dream rail bridge on the river behind it fades away, and Gopal's wooden
# country boat drifts into frame, Gopal at the steering oar. The light is turning golden.
# Camera: low behind the rod, slow eased pull back (reveals the empty river and the boat arriving).
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_c import *

o = args()
f0, f1 = new_shot(26, elev=13, rot=245, sun_col=(1.0, 0.86, 0.68), horizon="#efd6ae", mid="#b9c6d6", zenith="#5b86c6")
E.water(size=(20000, 20000), z=0.0)
SZ = SURVEY["SZ"]
survey_shore()
E.far_island(y=4800); E.clouds(base_dir=0.0, center=(0, 600))
sun = bpy.data.objects["GS_Sun"]
for f, col, en in ((f0, (1.0, 0.88, 0.72), 3.0), (f1, (1.0, 0.76, 0.52), 2.8)):
    sun.data.color = col; sun.data.energy = en
    sun.data.keyframe_insert("color", frame=f); sun.data.keyframe_insert("energy", frame=f)

# ---- the dream bridge, fading out of the real river
objs = rail_bridge(n=106, lod_from=12)
mats = coll_materials([bpy.data.collections[n] for n in ("P_Span_rail", "P_Pier_s2", "P_Pier_s2_lod") if n in bpy.data.collections])
fade_materials(mats, [(f0, 0.85), (f0 + 8, 0.8), (f0 + 40, 0.0)])

# ---- the one ranging rod left on the beach
RX, RY = 55.6, 8.2
rod = inst("bridge", "P_RangingRod", (RX, RY, ground_z(RX, RY)), yaw=15)

# ---- Gopal's country boat drifting in from the left, Gopal at the steering oar
BY = 38.0
bx0, bx1 = 39.0, 46.5
bt, bp = prop("boats", "P_CountryBoat", (bx0, BY, 0), yaw=-90)
rock(bt, f0, f1, lambda f: (bx0 + (bx1 - bx0) * (f - f0) / (f1 - f0), BY, 0.0), -90, amp=(1.4, 1.0), heave=0.04, step=4, seed=26)
oar = bp["oar"]
R0 = oar.matrix_basis.to_3x3().inverted()
r0 = tuple(math.degrees(v) for v in oar.rotation_euler)
for f in range(f0 - 8, f1 + 9, 8):
    key(oar, f, rot=(r0[0], r0[1], r0[2] + 6.0 * math.sin((f - f0) * 0.11)))
PIV = Vector(bt["oar_pivot"]); HL = Vector(bt["oar_handle"]); SXY = bt["stand_xy"]; STZ = bt["stand_z"]

go = cast("Gopal")
poses.relaxed(go, legs=0.6)
go.location = (0, 0, 0); go.rotation_euler = (0, 0, 0)
poses.ground(go)
FOOT = go.location.z                                      # rig origin height above the soles
go.parent = bt
go.location = (SXY[0], SXY[1], STZ + FOOT); go.rotation_euler = (0, 0, math.radians(180 + 25))   # faces the bow, turned to the oar


def gopal_pose(rig, f, i):
    bpy.context.scene.frame_set(f)
    poses.relaxed(rig, legs=0.6)
    poses.spine(rig, fwd=5.0, yaw=6.0 * math.sin(i * 0.5))
    poses.head(rig, nod=2.0, yaw=-15.0 + 5.0 * math.sin(i * 0.7))
    inv = rig.matrix_world.inverted()
    R = oar.matrix_basis.to_3x3() @ R0                    # oar sweep about its rowlock pivot
    hand_r = bt.matrix_world @ (PIV + R @ (HL - PIV))
    hand_l = bt.matrix_world @ (PIV + R @ ((HL - PIV) * 0.80))
    poses.reach(rig, "R", inv @ hand_r, hint=(1.0, 0.3, -0.6))
    poses.reach(rig, "L", inv @ hand_l, hint=(1.0, 0.3, -0.6))
    poses.curl(rig, "R", 70.0, thumb=35.0); poses.curl(rig, "L", 70.0, thumb=35.0)


for i, f in enumerate(range(f0 - 4, f1 + 5, 4)):
    gopal_pose(go, f, i)
    key_all(go, f)
smile(go, 0.25)
blink(go, [f0 + 30])

# ---- camera: low behind the rod, slow pull back and up
camera([(f0, (56.6, 3.2, 1.55), (46.0, 60.0, 2.6)), (f1, (57.6, -3.0, 2.5), (44.0, 60.0, 2.8))], lens=[(f0, 30.0), (f1, 30.0)])
render_c(o, look_haze=0.28)
