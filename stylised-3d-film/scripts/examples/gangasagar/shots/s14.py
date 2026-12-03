# Shot 14 (23.6-25.1 s) "the ferries just stop.": the launch, slowing over the shallows, runs its bow onto the mud and
# jolts to a stop (bow rides up, rocks back); pilgrims lurch forward and stumble (CMU 22_12). Camera A rides alongside,
# elevated, and stops hard with the boat (impact shake). Cut (same shot) to camera B: Gopal close on the foredeck, he
# looks at the mud, turns and throws up his hands (CMU 18_10 angry gestures).
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(14, elev=55, rot=150)
HIT = f0 + 11                       # bow touches the mud
CUT = f0 + 21                       # cut to Gopal
E.water(size=(20000, 20000), z=0.0)
lau, lp = prop("boats", "P_Launch", (0, -6, 0))


def bed(x, y):
    """Low tide: the channel is barely deeper than the keel; mud bars break the surface on both sides and ahead."""
    side = max(0.0, min(1.0, (abs(x) - 3.8) / 1.8))
    ahead = max(0.0, min(1.0, (y - 22.0) / 30.0))
    t = max(side, ahead); t = t * t * (3 - 2 * t)
    return -1.25 + 1.9 * t + 0.25 * E.fbm(x, y, 0.03, 3, 14)


E.terrain("Flats", (400, 400), (160, 160), bed, E.mud_mat("Flats.mud", wet_level=0.5), (0, 60, 0))
E.far_island(y=4200); E.clouds(base_dir=0.0, seed=14)
for p, yw in (((-34, 40, 0.1), 30), ((40, 70, 0.1), -50)):
    inst("boats", "P_Launch_v1" if p[0] < 0 else "P_Launch_v2", p, yaw=yw, tilt=(1.5, -3.0))

# boat motion: decelerating glide -> bow rides up the mud -> rocks back and settles
K = [(f0, (0, -6.0, 0.0), (0.0, 0.2, 0)), (f0 + 6, (0, -2.2, 0.0), (0.0, -0.2, 0)), (HIT, (0, -0.2, 0.0), (0.0, 0.0, 0)),
     (HIT + 3, (0, 0.45, 0.07), (2.4, 0.6, 0)), (HIT + 8, (0, 0.6, 0.04), (0.6, -0.5, 0)), (HIT + 14, (0, 0.6, 0.05), (1.4, 0.3, 0)),
     (HIT + 22, (0, 0.6, 0.05), (1.0, -0.1, 0)), (f1, (0, 0.6, 0.05), (1.1, 0.0, 0))]
for f, loc, rot in K:
    key(lau, f, loc=loc, rot=rot)
spin(lp["prop"], f0, HIT, axis=1, rev_per_s=3.0)
foam_v("BowWave", lau, (0.0, 12.6), half_angle=17.0, length=20.0, w0=0.5, w1=3.2)
# mud boils up around the bow at the impact, and the prop wash stirs brown water at the stern
for k, (pos, nrm) in enumerate((((1.4, 11.8, 0.0), (0.7, 0.4, 1.0)), ((-1.4, 11.8, 0.0), (-0.7, 0.4, 1.0)), ((0.0, -12.5, -0.1), (0, -0.6, 1.0)))):
    em = plane_emitter("MudEm%d" % k, pos, size=(1.2, 1.6), normal=nrm, parent=lau)
    particles(em, HIT - 1, HIT + 14, rate=2600, size=0.07, speed=(2.2, 1.2), life=20, name="Mud%d" % k,
              color=(0.45, 0.36, 0.24), rough=0.8, emit=0.0, drop_name="_drop_mud", seed=k)
    sp = plane_emitter("SprEm%d" % k, pos, size=(1.0, 1.2), normal=nrm, parent=lau)
    spray(sp, HIT - 1, HIT + 8, rate=4000, size=0.035, speed=(3.0, 1.5), life=14, name="Spr%d" % k)

rnd = random.Random(14)
DECK, UP = 0.85, 3.2
N = f1 - f0 + 1


def passenger(nm, tag, x, y, z, yaw, lurch=True):
    r = cast(nm, as_name=tag)
    on_boat(r, lau, x, y, z, yaw=yaw)
    if lurch:
        a = act(r, rnd.choice(["77_02", "141_20", "40_10"]), f0, nframes=HIT - f0, src=rnd.randint(150, 600))
        act(r, "22_12", HIT, nframes=f1 - HIT + 1, src=rnd.randint(6, 12), append=True)     # stumble + recover
        # inertia: the body slides a little toward the bow at the jolt
        key(r, HIT, loc=(x, y, z)); key(r, HIT + 5, loc=(x, y + rnd.uniform(0.18, 0.32), z)); key(r, f1, loc=(x, y + 0.3, z))
    else:
        idle(r, f0, N, rnd)
    return r


# lower deck (camera A sees it through the starboard rail), upper deck heads
low = [("Meera", 2.0, -0.6, 175), ("Raju", 2.3, 0.4, 190), ("CrowdW1", 1.0, 2.6, 160), ("CrowdM1", 2.1, 3.6, 200), ("CrowdW3", -0.4, 1.0, 185),
       ("Sadhu1", 2.2, -2.6, 170), ("CrowdW2", 0.8, -3.6, 150), ("CrowdY1", 2.0, -5.0, 200), ("CrowdW4", -0.6, -2.0, 175),
       ("CrowdM2", 1.9, 5.0, 180), ("Girl", 0.4, -5.6, 190)]
for i, (nm, x, y, yw) in enumerate(low):
    r = passenger(nm, "L%d" % i, x, y, DECK, yw)
    if nm in ("Meera", "Raju"):
        smile(r, 0.0, open_=0.4 if nm == "Raju" else 0.25, f=HIT + 2)
for i, (nm, x, y, yw) in enumerate((("Sadhu2", 2.2, 1.6, 180), ("CrowdW2", 2.1, -0.8, 170), ("CrowdM1", 1.0, -3.4, 195), ("CrowdW1", 2.2, -5.2, 160))):
    passenger(nm, "U%d" % i, x, y, UP, yw)

# Gopal on the foredeck watching the bow: after the jolt he turns to the passengers and throws up his hands
go = cast("Gopal")
on_boat(go, lau, 0.15, 7.6, DECK, yaw=180)
act(go, "77_02", f0, nframes=N, src=300)


def throw_up_hands(rig, f):
    """Hands fly up and out, palms up ('what now?'), lean back, head shakes; ramps in after the cut, eases down a bit."""
    a = max(0.0, min(1.0, (f - (CUT + 3)) / 6.0)); a = a * a * (3 - 2 * a)
    d = max(0.0, min(1.0, (f - (CUT + 20)) / 10.0)) * 0.35
    w = a * (1 - d)
    for side in ("L", "R"):
        up = Vector((0.20, -0.05, -1.0)).lerp(Vector((0.78, -0.30, 0.55)), w)
        lo = Vector((0.10, -0.25, -1.0)).lerp(Vector((0.62, -0.42, 0.66)), w)
        poses.arm(rig, side, tuple(up), tuple(lo), palm=tuple(Vector((-1, 0, 0)).lerp(Vector((0.1, -0.35, 1.0)), w)))
    poses.spine(rig, fwd=-7.0 * w)
    poses.head(rig, nod=-16.0 * w, yaw=9.0 * math.sin((f - CUT) * 0.45) * w, tilt=5.0 * w)


set_hand(go, "L", 4.0); set_hand(go, "R", 4.0)
overlay([(go, throw_up_hands, ARM_L + ARM_R + SPINE[1:] + NECK)], CUT, f1)
smile(go, 0.0, open_=0.0, f=CUT)
smile(go, 0.0, open_=0.45, f=CUT + 10)
blink(go, [CUT + 4, f1 - 6])

# camera A: rides alongside, elevated three-quarter; stops dead with the boat and shakes on the impact
camA = camera([(f0, (10.5, -5.5, 4.6), (0.0, -1.0, 2.0)), (HIT, (10.5, 0.0, 4.4), (0.0, 4.2, 2.0)), (HIT + 2, (10.5, 0.4, 4.35), (0.0, 4.6, 2.0)),
               (CUT, (10.4, 0.6, 4.3), (0.0, 4.8, 2.0))], lens=22, name="CamA")
for fc in RT._fcurves(camA.animation_data.action):                         # impact jolt
    if fc.data_path == "location":
        m = fc.modifiers.new("NOISE"); m.scale = 2.5; m.strength = 0.22; m.phase = fc.array_index * 5.0
        m.use_restricted_range = True; m.frame_start = HIT; m.frame_end = HIT + 9; m.blend_in = 1; m.blend_out = 6
# camera B: close on Gopal from the bow, the stranded deck behind him; parented to the boat
camB = camera([(CUT, (1.5, 10.6, 2.45), (0.15, 7.6, 2.25)), (f1, (1.4, 10.3, 2.4), (0.15, 7.6, 2.3))], lens=32, name="CamB")
for ob in (camB, bpy.data.objects["CamB.target"]):
    ob.parent = lau; ob.matrix_parent_inverse.identity()
sc = bpy.context.scene
for f, c in ((f0, camA), (CUT, camB)):
    mk = sc.timeline_markers.new("cam%d" % f, frame=f); mk.camera = c
sc.camera = camA
bake_fx(f0, f1)
render(o)
