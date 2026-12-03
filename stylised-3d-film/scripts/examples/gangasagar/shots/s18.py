# Shot 18 (30.7-32.8 s) "and the Coast Guard raced in on hovercraft": the Coast Guard hovercraft bursts down a water
# channel and up onto the mud flats between the stranded launches, throwing a huge curtain of spray (and mud once it
# is on the flats); the camera, low on the flats, whip-pans with it as it banks past and roars by the lens.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(18, elev=52, rot=230)
N = f1 - f0 + 1
WZ = -0.35
hov, hp = prop("vehicles", "P_Hover", (24, 38, 0))
E.water(size=(20000, 20000), z=WZ)
# path (world x, y): down the channel, up onto the flats, banking past the camera
P = [(40.0, 90.0), (34.0, 62.0), (22.0, 30.0), (15.5, 6.0), (8.0, -14.0), (2.0, -34.0)]


def catmull(pts, t):
    n = len(pts) - 3
    i = min(int(t * n), n - 1); u = t * n - i
    p0, p1, p2, p3 = [Vector(pts[i + k]) for k in range(4)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


_S = [catmull(P, i / 600.0) for i in range(601)]
_L = [0.0]
for a_, b_ in zip(_S, _S[1:]):
    _L.append(_L[-1] + (b_ - a_).length)


def hpos(f):
    """Constant speed along the curve (arc-length parameterised)."""
    s_ = _L[-1] * max(0.0, min(1.0, (f - f0) / (f1 - f0)))
    i = max(0, min(599, next((k for k in range(600) if _L[k + 1] >= s_), 599)))
    u = (s_ - _L[i]) / max(1e-6, _L[i + 1] - _L[i])
    return _S[i].lerp(_S[i + 1], u)


def bed(x, y):
    """A water channel (along the hovercraft's approach) running out onto wet mud flats near the camera."""
    d = abs(x - (12.0 + (y - 10.0) * 0.42)) if y > 6 else 99.0
    ch = max(0.0, 1.0 - d / 16.0) * min(1.0, (y - 6.0) / 10.0) if y > 6 else 0.0
    return 0.12 + 0.12 * E.fbm(x, y, 0.05, 3, 18) - 1.3 * ch - max(0.0, E.fbm(x, y, 0.04, 2, 19) - 0.25) * 1.5


E.terrain("Flats", (400, 400), (230, 230), bed, E.mud_mat("Flats.mud", dry="#9b8466", wet="#5e4b37", wet_level=0.02), (0, 80, 0))
E.far_island(y=4000); E.clouds(base_dir=30.0, seed=18)
for p, yw, tl in (((-36.0, 52.0), 70, (1.0, 5.0)), ((52.0, 96.0), -30, (-1.5, -4.0)), ((-12.0, 120.0), 15, (0.8, 3.5))):
    inst("boats", "P_Launch_v1" if p[0] < 0 else "P_Launch_v2", (p[0], p[1], bed(*p) + 1.05), yaw=yw, tilt=tl)

# hovercraft motion: rides its cushion over water or mud, noses up a touch, banks into the curve
ON_MUD = None
prev = hpos(f0)
for f in range(f0, f1 + 1, 2):
    p = hpos(f); nx = hpos(min(f1, f + 2)); pv = hpos(max(f0, f - 2))
    d = (nx - pv); yaw = math.degrees(math.atan2(-d.x, d.y))
    turn = (nx - p).to_3d().cross((p - pv).to_3d()).z if f not in (f0, f1) else 0.0
    surf = max(WZ, bed(p.x, p.y))
    if ON_MUD is None and bed(p.x, p.y) > WZ + 0.02:
        ON_MUD = f
    key(hov, f, loc=(p.x, p.y, surf - 0.05 + 0.04 * math.sin(f * 0.9)), rot=(2.5 + 0.8 * math.sin(f * 0.7), max(-9, min(9, -turn * 3.0)), yaw), ease=False)
linear(hov)
ON_MUD = ON_MUD or (f0 + f1) // 2
print("ON_MUD", ON_MUD)
for k in ("prop_L", "prop_R"):
    spin(hp[k], f0, f1, axis=1, rev_per_s=4.3)
spin(hp["radar"], f0, f1, axis=2, rev_per_s=0.8)
for k in ("rudder_L", "rudder_R"):
    key(hp[k], f0, rot=(0, 0, 0)); key(hp[k], (f0 + f1) // 2, rot=(0, 0, -18)); key(hp[k], f1, rot=(0, 0, 6))

# HUGE spray: a curtain off both sides of the skirt, a rooster tail behind, a bow wash, a mist plume; mud once on the flats
EM = [("SideL", (-5.6, -1.5, 0.25), (0.4, 17.0), (-0.8, -0.35, 1.0), 52000, 0.03),
      ("SideR", (5.6, -1.5, 0.25), (0.4, 17.0), (0.8, -0.35, 1.0), 52000, 0.03),
      ("Rear", (0.0, -11.3, 0.3), (9.5, 0.4), (0.0, -1.0, 1.1), 60000, 0.034),
      ("Bow", (0.0, 11.1, 0.15), (7.0, 0.4), (0.0, 1.0, 0.7), 16000, 0.024)]
for nm, loc, size, nrm, rate, sz in EM:
    em = plane_emitter("Em" + nm, loc, size=size, normal=nrm, parent=hov)
    particles(em, f0 - 18, f1, rate=rate, size=sz, speed=(11.0, 4.5), life=30, name="Spray" + nm, gravity=1.0,
              color=(0.95, 0.97, 1.0), rough=0.5, emit=0.12, drop_name="_drop_spray", seed=len(nm))
    if nm != "Bow":
        em2 = plane_emitter("Mud" + nm, loc, size=size, normal=nrm, parent=hov)
        particles(em2, ON_MUD, f1, rate=rate // 4, size=sz * 1.2, speed=(5.0, 2.5), life=20, name="MudSpray" + nm, gravity=1.0,
                  color=(0.42, 0.33, 0.22), rough=0.9, emit=0.0, drop_name="_drop_mud", seed=len(nm) + 3)
mist = plane_emitter("EmMist", (0.0, -10.5, 1.0), size=(10.0, 3.0), normal=(0.0, -0.8, 0.6), parent=hov)
particles(mist, f0 - 18, f1, rate=2200, size=0.6, speed=(5.0, 2.5), life=30, name="Mist", gravity=0.1,
          color=(0.95, 0.96, 0.98), rough=1.0, emit=0.45, drop_name="_drop_mist", alpha=0.2, seed=7)
for k, sx_ in enumerate((-1, 1)):                                    # side mist curtains
    ms = plane_emitter("EmMistS%d" % k, (5.4 * sx_, -2.0, 0.6), size=(1.0, 16.0), normal=(0.9 * sx_, -0.3, 0.8), parent=hov)
    particles(ms, f0 - 18, f1, rate=1500, size=0.5, speed=(5.0, 2.5), life=26, name="MistS%d" % k, gravity=0.1,
              color=(0.95, 0.96, 0.98), rough=1.0, emit=0.45, drop_name="_drop_mist", alpha=0.2, seed=11 + k)
foam = foam_v("HovWake", hov, (0.0, -9.0), half_angle=12.0, length=50.0, w0=8.0, w1=14.0, z=WZ + 0.03, wash=(-10.0, 55.0, 9.0, 14.0))
foam.constraints[0].use_z = False; foam.location.z = WZ + 0.03

# crew visible in the open: the Officer at the bow rail, braced
off = cast("Officer")
off.parent = hov; off.matrix_parent_inverse.identity()
off.location = (1.2, 8.4, 2.0); off.rotation_euler = (0, 0, math.radians(180))
act(off, "77_02", f0, nframes=N, src=400)
overlay([(off, lean_fn(fwd=8.0, nod=-4.0), SPINE[1:] + NECK)], f0, f1)

# camera: low on the flats; whip-pan following the hovercraft as it banks past, shake as it roars by
CAM = Vector((0.0, 2.0, 1.45))
keys = []
for f in range(f0, f1 + 1, 3):
    p = hpos(min(f1, f + 2))                                    # lead it a little
    keys.append((f, tuple(CAM), (p.x, p.y, 2.2)))
cam = camera(keys, lens=22)
for ob in (cam, bpy.data.objects["Cam.target"]):
    linear(ob)
for fc in RT._fcurves(cam.animation_data.action):
    if fc.data_path == "location":
        m = fc.modifiers.new("NOISE"); m.scale = 3.0; m.strength = 0.09; m.phase = fc.array_index * 4.0
        m.use_restricted_range = True; m.frame_start = f0 + 26; m.frame_end = f1; m.blend_in = 8; m.blend_out = 4
bake_fx(f0 - 20, f1)
render(o)
