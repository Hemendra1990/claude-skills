# Shot 19 (32.8-34.3 s) "to pull pilgrims out.": the hovercraft has nosed up to the stranded launch's side with its
# bow ramp lowered. The Officer, on the ramp, reaches up to the open boarding gate, takes Raju under the arms, lifts him
# up off the deck edge and swings him down onto the ramp; Raju holds the Officer's arms, lands and grins. Meera comes to
# the gate behind him. Mid shot from the side that follows Raju down.
# Contact: the Officer's hands are solved (two-bone reach) every frame onto Raju's ribcage sides, and Raju's hands onto
# the Officer's forearms, so the hold stays locked for the whole lift.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(19, elev=46, rot=120)
N = f1 - f0 + 1
sc = bpy.context.scene
hov, hp = prop("vehicles", "P_Hover", (0, 0, 0.0))
lau, lp = prop("boats", "P_Launch", (0, 14.4, 2.05), yaw=90, tilt=(0.4, -2.5))   # port side (gate) faces the hovercraft
print("GATE", gate(lp, "port", y=0.0, w=1.15))
E.water(size=(20000, 20000), z=-0.6)


def bed(x, y):
    under = math.exp(-((x / 22.0) ** 2 + ((y - 14.4) / 6.0) ** 2))        # the bar the launch sits on
    return 0.0 + 0.82 * under + 0.1 * E.fbm(x, y, 0.06, 3, 19)


E.terrain("Flats", (300, 300), (200, 200), bed, E.mud_mat("Flats.mud", dry="#9b8466", wet="#5e4b37", wet_level=0.1), (0, 20, 0))
E.far_island(y=4200); E.clouds(base_dir=-80.0, seed=19)
inst("boats", "P_Launch_v2", (-40.0, 40.0, 1.0), yaw=20, tilt=(1.0, 4.0))
# hovercraft idling on its cushion: props turning slowly, a gentle bob, ramp down
for f in range(f0, f1 + 1, 6):
    key(hov, f, loc=(0, 0, 0.03 * math.sin(f * 0.5)), rot=(0.25 * math.sin(f * 0.3), 0.2 * math.sin(f * 0.37), 0))
for k in ("prop_L", "prop_R"):
    spin(hp[k], f0, f1, axis=1, rev_per_s=1.2)
spin(hp["radar"], f0, f1, axis=2, rev_per_s=0.6)
ramp = hp["ramp"]
ramp.rotation_euler.x = math.radians(-95.0)
mist = plane_emitter("CushionMist", (0, 0, 0.1), size=(11.0, 21.0), normal=(0, 0, 1), parent=hov)
particles(mist, f0 - 10, f1, rate=600, size=0.25, speed=(0.6, 0.6), life=24, name="Cushion", gravity=-0.02,
          color=(0.8, 0.74, 0.62), rough=1.0, emit=0.1, drop_name="_drop_dust", alpha=0.15, seed=3)
bpy.context.view_layer.update()

# surfaces
M = lau.matrix_world
n = (M.to_3x3() @ Vector((0, 0, 1))).normalized(); p0 = M @ Vector((0, 0, 0.85))


def deck_z(x, y):
    return p0.z - (n.x * (x - p0.x) + n.y * (y - p0.y)) / n.z


dg = bpy.context.evaluated_depsgraph_get()
ok, hit, *_ = sc.ray_cast(dg, Vector((0.6, 10.3, 3.0)), Vector((0, 0, -1)))
RAMP_Z = hit.z if ok else 2.0
gate_w = M @ Vector((-3.05, 0.0, 0.85))                                       # inner edge of the deck at the gate
print("RAMP_Z", round(RAMP_Z, 3), "GATE_W", tuple(round(c, 2) for c in gate_w), "DECK", round(deck_z(0, 11.6), 3))

# ---------------------------------------------------------------- Raju: keyed path off the deck edge, down onto the ramp
ra = cast("Raju")
RY0 = gate_w.y + 0.04
S = Vector((0.0, RY0, deck_z(0.0, RY0)))
PEAK = Vector((0.0, 11.12, S.z + 0.12))                                         # up over the deck edge, held against his chest
LAND = Vector((0.0, 10.78, RAMP_Z))
T_GRAB, T_LIFT, T_PEAK, T_LAND = f0 + 7, f0 + 9, f0 + 15, f0 + 28


def _s(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def raju_at(f):
    if f <= T_LIFT:
        return S.copy()
    if f <= T_PEAK:
        return S.lerp(PEAK, _s((f - T_LIFT) / (T_PEAK - T_LIFT)))
    return PEAK.lerp(LAND, _s((f - T_PEAK) / (T_LAND - T_PEAK)))


ra.rotation_euler = (0, 0, 0)                                                  # facing -Y: toward the Officer
for f in range(f0, f1 + 1):
    ra.location = raju_at(f); ra.keyframe_insert("location", frame=f)
key(ra, T_LAND + 3, rot=(0, 0, 0)); key(ra, f1, rot=(0, 0, 55))          # lands, turns to us grinning


def raju_pose(rig, f):
    poses.relaxed(rig, out=10.0, legs=0.45)
    lifted = T_LIFT < f < T_LAND
    if lifted:                                                                  # knees tuck while he is in the air
        k = math.sin(math.pi * (f - T_LIFT) / (T_LAND - T_LIFT))
        for side, ph in (("L", 0.0), ("R", 0.3)):
            poses.leg(rig, side, (0.03, -0.35 * k, -1.0), (0.02, 0.5 * k, -1.0), foot=(0.0, -0.9, -0.45))
    if T_GRAB - 3 < f < T_LAND + 8:
        poses.curl(rig, "L", 45.0, thumb=30.0); poses.curl(rig, "R", 45.0, thumb=30.0)
    if f >= T_LAND + 2:
        poses.head(rig, nod=-10.0, yaw=-8.0)                                     # looks up at the Officer, grinning
        poses.spine(rig, fwd=-4.0)


for f in range(f0, f1 + 1, 2):
    hold_pose(ra, raju_pose, f, f)
smile(ra, 0.35, f=f0); smile(ra, 0.35, f=T_LAND); smile(ra, 1.0, open_=0.35, f=T_LAND + 6); smile(ra, 1.0, open_=0.35, f=f1)
blink(ra, [f0 + 4, f1 - 5])

# ---------------------------------------------------------------- Officer on the ramp: reaches up, lifts, sets him down
off = cast("Officer")
OY0, OY1 = 10.80, 10.18                                                          # steps back while lowering Raju
off.rotation_euler = (0, 0, math.radians(180))                                 # facing +Y, the gate
T_B0, T_B1 = T_PEAK - 1, T_LAND


def off_y(f):
    return OY0 + (OY1 - OY0) * _s((f - T_B0) / (T_B1 - T_B0))


for f in range(f0, f1 + 1):
    off.location = (0.0, off_y(f), RAMP_Z); off.keyframe_insert("location", frame=f)
# feet in the world: planted, then a left step and a right step back (arc), so nothing slides
FOOT = {}


def foot_world(side, f):
    sxw = -0.11 if side == "L" else 0.11                                        # facing +Y: his left is world -X
    a0, a1 = (T_B0, T_B0 + 8) if side == "L" else (T_B0 + 6, T_B1)
    u = _s((f - a0) / (a1 - a0))
    y = OY0 + (OY1 - OY0) * u + 0.02
    return Vector((sxw, y, RAMP_Z)), 0.12 * math.sin(math.pi * u)


def leg_ik(rig, side, ankle, hint=(0.0, -1.0, 0.0)):
    s_ = poses.S(side)
    H = poses.head_of(rig, "upperleg01" + s_); K = poses.head_of(rig, "lowerleg01" + s_); A = poses.head_of(rig, "foot" + s_)
    L1 = (K - H).length; L2 = (A - K).length
    v = Vector(ankle) - H; d = min(v.length, (L1 + L2) * 0.999); u = v.normalized()
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h = math.sqrt(max(0.0, L1 * L1 - a * a))
    hv = Vector(hint); hv = (hv - u * hv.dot(u)).normalized()
    knee = H + u * a + hv * h
    poses.aim(rig, "upperleg01" + s_, knee - H)
    poses.aim(rig, "lowerleg01" + s_, (H + u * d) - poses.head_of(rig, "lowerleg01" + s_))
    poses.aim(rig, "foot" + s_, (0.0, -0.89, -0.46))


def chest_sides(f):
    """World points on Raju's ribcage sides (his right, his left) at frame f (after frame_set)."""
    c = ra.matrix_world @ ra.pose.bones["spine03"].head
    lat = (ra.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    fwd = (ra.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    return c - lat * 0.125 + fwd * 0.02, c + lat * 0.125 + fwd * 0.02


poses.reset(off); off.location = (0, OY0, RAMP_Z); bpy.context.view_layer.update()
ANK = poses.head_of(off, "foot.L").z
root_rest = off.data.bones["root"].matrix_local.to_3x3()


def officer_pose(rig, f):
    grab = _s((f - f0) / (T_GRAB - f0)); rel = _s((f - (T_LAND + 3)) / 7.0)
    w = grab * (1 - rel)
    crouch = 0.18 * _s((f - T_PEAK) / (T_LAND - T_PEAK)) * (1 - 0.8 * rel)
    lean = -5.0 * _s((f - T_LIFT) / 4.0) * (1 - _s((f - T_PEAK) / 6.0)) + 14.0 * _s((f - T_PEAK) / (T_LAND - T_PEAK)) * (1 - 0.6 * rel) + 6.0 * grab * (1 - _s((f - T_LIFT) / 3.0))
    poses.relaxed(rig, out=10.0, legs=0.5)
    rig.pose.bones["root"].location = root_rest.inverted() @ Vector((0.0, 0.012 * math.sin(f * 0.4), -crouch))
    inv = rig.matrix_world.inverted()
    for side in ("L", "R"):
        p, lift = foot_world(side, f)
        leg_ik(rig, side, inv @ (p + Vector((0, 0, ANK + lift))))
    poses.spine(rig, fwd=lean)
    rR, rL = chest_sides(f)
    rest = {"L": Vector((0.30, -0.12, 0.82)), "R": Vector((-0.30, -0.12, 0.82))}
    for side, tgt in (("L", rR), ("R", rL)):                                    # facing each other: his left -> Raju's right
        t = rest[side].lerp(inv @ tgt, w)
        poses.reach(rig, side, t, hint=(1.0, 0.3, -0.6))
        poses.palm_to(rig, side, (-1.0, 0.0, 0.15))
        poses.curl(rig, side, 30.0 * w + 10.0, thumb=20.0 * w)
    poses.head(rig, nod=-14.0 * w + 10.0 * _s((f - T_PEAK) / 8.0))


for f in range(f0, f1 + 1):
    sc.frame_set(f)
    hold_pose(off, officer_pose, f, f)
smile(off, 0.45)


# Raju's hands hold the Officer's forearms while he is lifted (raised a little before the grab)
def raju_hands(rig, f):
    w = max(0.0, min(1.0, (f - (f0 + 2)) / 5.0)) * (1 - max(0.0, min(1.0, (f - (T_LAND + 4)) / 5.0)))
    if w <= 0:
        return
    inv = rig.matrix_world.inverted()
    for side, ob_side in (("L", "R"), ("R", "L")):                             # Raju's left hand -> Officer's right forearm
        el = off.matrix_world @ off.pose.bones["lowerarm01." + ob_side].head
        wr = off.matrix_world @ off.pose.bones["wrist." + ob_side].head
        tgt = inv @ el.lerp(wr, 0.55)
        cur = poses.tail_of(rig, "lowerarm01" + poses.S(side))
        poses.reach(rig, side, cur.lerp(tgt, w), hint=(1.0, 0.0, -0.5))
        poses.palm_to(rig, side, (0.0, -1.0, -0.2))


overlay([(ra, raju_hands, ARM_L + ARM_R)], f0, f1)

# ---------------------------------------------------------------- Meera comes to the gate; pilgrims watch from the deck
me = cast("Meera")
act(me, "02_01", f0, nframes=T_LAND - f0 + 4, src=60)
walk_path(me, [(-0.9, 13.6), (-0.4, 12.55), (-0.15, 12.05)], f0, T_LAND + 3, z_fn=deck_z)
act(me, "77_02", T_LAND + 4, nframes=f1 - T_LAND - 3, src=200, append=True)
key(me, T_LAND + 4, rot=(0, 0, 0)); key(me, f1, rot=(0, 0, 4))


def meera_reach(rig, f):
    w = max(0.0, min(1.0, (f - (T_LAND + 6)) / 8.0))
    poses.arm(rig, "R", tuple(Vector((0.15, -0.05, -1.0)).lerp(Vector((0.25, -0.75, -0.35)), w)),
              tuple(Vector((0.1, -0.2, -1.0)).lerp(Vector((0.15, -1.0, -0.05)), w)), palm=(0.3, 0.0, -1.0))
    poses.spine(rig, fwd=10.0 * w)
    poses.head(rig, nod=18.0 * w)


overlay([(me, meera_reach, ARM_R + SPINE[1:] + NECK)], T_LAND, f1)
smile(me, 0.5)
rnd = random.Random(19)
for i, (nm, lx, ly) in enumerate((("CrowdW1", -2.2, 1.6), ("CrowdM1", -2.3, -1.4), ("Sadhu1", -1.6, 2.6), ("CrowdW3", -1.4, -2.4), ("Girl", -2.4, 0.9),
                                  ("CrowdY1", -0.6, 1.8), ("CrowdW2", -0.8, -1.0))):
    r = cast(nm, as_name="P%d" % i)
    w_ = M @ Vector((lx, ly, 0.85))
    place(r, w_.x, w_.y, yaw=rnd.uniform(-25, 25), z=deck_z(w_.x, w_.y))
    idle(r, f0, N, rnd)
    overlay([(r, lean_fn(fwd=rnd.uniform(6, 14), nod=rnd.uniform(14, 24)), SPINE[1:] + NECK)], f0, f1, every=3)

# camera: mid shot from the side, following Raju down from the deck edge onto the ramp
camera([(f0, (5.4, 9.9, 3.55), (0.0, 11.1, 3.35)), (T_PEAK, (5.4, 9.8, 3.5), (0.0, 11.0, 3.3)),
        (T_LAND, (5.2, 9.5, 3.15), (0.0, 10.75, 3.0)), (f1, (5.15, 9.4, 3.1), (0.0, 10.8, 3.0))], lens=26)
bake_fx(f0 - 12, f1)
render(o)
