# Shot 20 (34.3-36.9 s) "So this January, work was launched on a road bridge,": ground-breaking on the mainland bank.
# The garlanded foundation stone under its shamiana, guests and hard-hatted workers clapping/talking round it, the crawler
# crane slewing and luffing behind on the bank, the first pile caps already in the river.
# Camera: eye level, eased dolly in under the canopy, past the stone's right side and out toward the river.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_c import *

o = args()
f0, f1 = new_shot(20, elev=42, rot=205)
E.water(size=(20000, 20000), z=0.0)
SZ = 1.0
shore(y_edge=52.0, site_z=SZ, beach=24.0)
E.far_island(y=4800); E.clouds(base_dir=0.0)

# ---- the ceremony: stone faces the guests (-Y); the river lies behind it (+Y)
fs, fsp = prop("bridge", "P_FoundationStone", (0, 0, SZ), yaw=180)

# ---- crawler crane on the bank behind, slewing toward the river and luffing up a little
cr, cp = prop("bridge", "P_Crane", (9.0, 25.0, SZ), yaw=-15)
key(cp["upper"], f0, rot=(0, 0, -38)); key(cp["upper"], f1, rot=(0, 0, 6))
b0 = tuple(math.degrees(a) for a in cp["boom"].rotation_euler)
key(cp["boom"], f0, rot=b0); key(cp["boom"], f1, rot=(b0[0] + 6, b0[1], b0[2]))
hz = cp["hook"].location.z
key(cp["hook"], f0, loc=(cp["hook"].location.x, cp["hook"].location.y, hz - 2.0)); key(cp["hook"], f1, loc=(cp["hook"].location.x, cp["hook"].location.y, hz + 1.5))
# rebar cage hanging from the hook (swings gently)
cage_m = W.mat("Rebar", "#6b4a36", 0.5, metal=0.6)
cage = W.join([W.box("cg%d" % i, (math.cos(i * 0.785) * 0.8, math.sin(i * 0.785) * 0.8, -3.4), (0.06, 0.06, 5.0), cage_m) for i in range(8)]
              + [W.cyl("cr%d" % k, (0, 0, -1.4 - k * 1.2), 0.82, 0.06, cage_m, seg=16) for k in range(4)], "RebarCage")
cage.parent = cp["hook"]; cage.location = (0, 0, -0.4)
for f in range(f0 - 10, f1 + 11, 10):
    key(cage, f, rot=(3.0 * math.sin(f * 0.11), 2.0 * math.cos(f * 0.09), 8.0 * math.sin(f * 0.05)))

# ---- the bridge has begun: pile caps and a half-built pier in the river, a piling barge
for k, st in ((1, "P_Pier_s1"), (2, "P_Pier_s0"), (3, "P_Pier_s0")):
    inst("bridge", st, (0, 40 + k * 45.0, 0.0))
barge_m = W.mat("Barge", "#4f5a5e", 0.7)
barge = W.box("Barge", (-16, 104, 0.3), (12, 26, 2.0), barge_m, bevel=0.15)
bc = inst("bridge", "P_Crane", (-16, 100, 1.3), yaw=70)
for ob in (barge, bc):
    pass
for x, y, yaw, v in ((-70, 160, 70, "_v1"), (60, 320, -110, "")):
    inst("boats", "P_Launch" + v, (x, y, 0), yaw=yaw)

# ---- site dressing: bunting fence, rebar bundles, cement bags, cones, pipes
rnd = random.Random(20)
pole_m = W.mat("FencePole", "#d9d4c8", 0.6)
flag_cols = ["#e8892a", "#f2f0e6", "#3f8a4a", "#d8452f", "#f2c21b"]
fence = [(-9, -10), (-9, 6), (-7, 14)]
fence_r = [(9, -12), (9.5, 3), (11, 14)]
objs = []
for line in (fence, fence_r):
    for (xa, ya), (xb, yb) in zip(line, line[1:]):
        for (x, y) in ((xa, ya),):
            objs.append(W.cyl("fp", (x, y, SZ + 1.6), 0.05, 3.2, pole_m, seg=10))
        L = math.dist((xa, ya), (xb, yb)); n = int(L / 0.55)
        for i in range(n):
            t = (i + 0.5) / n; x = xa + (xb - xa) * t; y = ya + (yb - ya) * t
            sag = 0.45 * math.sin(math.pi * t)
            fm = W.mat("Bunting%d" % (i % 5), flag_cols[i % 5], 0.7, vary=0.0)
            tri = W.from_pydata("bt", [(-0.17, 0, 0), (0.17, 0, 0), (0, 0, -0.32)], [(0, 1, 2)], fm)
            tri.location = (x, y, SZ + 3.05 - sag); tri.rotation_euler = (0, 0, math.atan2(yb - ya, xb - xa))
            objs.append(tri)
    objs.append(W.cyl("fp", (line[-1][0], line[-1][1], SZ + 1.6), 0.05, 3.2, pole_m, seg=10))
bunting = W.join(objs, "Bunting")
for f in range(f0, f1 + 1, 6):
    pass
steel = W.mat("Steel", "#7a6a5c", 0.45, metal=0.7)
for b, (x, y, yaw) in enumerate(((-6.5, 7.5, 10), (-5.8, 9.0, 14))):
    rods = [W.cyl("rb", (rnd.uniform(-0.35, 0.35), 0, 0.06 + 0.1 * (i // 7)), 0.025, 9.0, steel, rot=(math.pi / 2, 0, 0), seg=8) for i in range(21)]
    rb = W.join(rods, "RebarBundle%d" % b); rb.location = (x, y, SZ); rb.rotation_euler = (0, 0, math.radians(yaw))
bag_m = W.mat("CementBag", "#d8cfbd", 0.9)
for i in range(18):
    W.box("bag", (6.6 + (i % 4) * 0.62, 7.0 + (i // 8) * 0.45, SZ + 0.12 + 0.24 * ((i // 4) % 2)), (0.58, 0.4, 0.22), bag_m, bevel=0.06)
cone_m = W.stripes_mat("Cone", "#f06a1e", "#f2f0e6", width=0.12, axis="Z")
for (x, y) in ((-2.8, -6.0), (1.1, -6.9), (-6.0, 1.0), (7.0, -1.2), (5.2, 4.0)):
    W.cyl("cone", (x, y, SZ + 0.35), 0.18, 0.7, cone_m, r2=0.03, seg=16)
pipe_m = W.mat("Pipe", "#8d9296", 0.5)
for i in range(6):
    W.cyl("pipe", (-7.2 + (i % 3) * 0.75, 2.0, SZ + 0.36 + 0.62 * (i // 3)), 0.36, 6.0, pipe_m, rot=(math.pi / 2, 0, 0), seg=20)

# ---- people
def face_stone(x, y):
    return face_dir(-x, -y)


ENG = cast("Engineer")
place(ENG, -2.0, -3.3, yaw=face_dir(0.7, 1.4), z=SZ)
act(ENG, "18_08", f0, nframes=f1 - f0 + 1, src=620)
# official in a white kurta beside the stone, talking to the engineer
OFF = cast("CrowdM1", as_name="Official")
place(OFF, -1.4, -1.8, yaw=face_dir(-0.6, -1.5), z=SZ)
act(OFF, "19_08", f0, nframes=f1 - f0 + 1, src=480)
# workers in hard hats applauding (hand-keyed claps): behind the stone, one by the right-hand pole, one on the left
workers = []
for i, (nm, (x, y), col, per) in enumerate((("CrowdY1", (-1.1, 3.7), "#f2b81b", 9), ("CrowdY1", (0.9, 4.0), "#f06a1e", 8),
                                           ("CrowdY1", (3.0, -0.7), "#f2f0e6", 10), ("CrowdY1", (-3.6, -0.4), "#f2b81b", 9))):
    r = cast(nm, as_name="Worker%d" % i)
    clap(r, f0, f1, period=per, seed=i)
    bpy.context.scene.frame_set(f0)
    place_posed(r, x, y, face_stone(x, y) + rnd.uniform(-10, 10), SZ)
    hard_hat(r, col, f=f0)
    recolor(r, "shirt", ("#b5653a", "#7d8f5a", "#5f86b8", "#8a3b3b")[i])
    workers.append(r)
# guests in saris applauding
for i, (nm, (x, y)) in enumerate((("CrowdW1", (-3.4, 1.7)), ("CrowdW3", (-4.2, -2.6)), ("CrowdW2", (-2.6, 3.2)))):
    r = cast(nm, as_name="Guest%d" % i)
    clap(r, f0, f1, period=10 + i, seed=10 + i)
    bpy.context.scene.frame_set(f0)
    place_posed(r, x, y, face_stone(x, y), SZ)
# more crew toward the river and on the bank by the crane, talking / waiting
crew = extras([("CrowdY1", (2.6, 6.8), 200, "19_08"), ("CrowdY1", (-2.2, 7.6), 160, "77_02"), ("CrowdM1", (6.5, 12.5), 230, None),
               ("CrowdY1", (5.2, 20.0), 250, "40_10"), ("CrowdY1", (0.8, 17.5), 20, "18_08"), ("CrowdY1", (-0.6, 18.6), 160, "141_20"),
               ("Engineer", (-3.4, 16.0), 200, "19_08")], f0, f1, seed=21, surf=lambda x, y: SZ)
HATS = ("#f2b81b", "#f06a1e", None, "#f2b81b", "#f2f0e6", "#f06a1e", None)
SHIRTS = ("#c9a227", "#6b6f9a", None, "#9a5a3a", "#4f7f8a", "#b04a3a", None)
for i, r in enumerate(crew):
    if HATS[i]:
        hard_hat(r, HATS[i], f=f0)
        recolor(r, "shirt", SHIRTS[i])
for i in range(5):                                          # pipes waiting by the water's edge
    W.cyl("pipe2", (-4.5 + (i % 3) * 0.75, 19.5, SZ + 0.36 + 0.62 * (i // 3)), 0.36, 6.0, pipe_m, rot=(math.pi / 2, 0, math.pi / 2), seg=20)

# ---- camera: eased dolly up the right side of the canopy, past the stone, out toward the river and the work
camera([(f0, (3.0, -11.0, SZ + 1.75), (0.0, 0.0, SZ + 1.5)),
        (f0 + 40, (4.1, -4.4, SZ + 1.8), (-0.4, 8.0, SZ + 2.0)),
        (f1, (4.5, 3.0, SZ + 1.95), (1.5, 120.0, SZ + 7.0))], lens=26)
render_c(o)
