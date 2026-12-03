# Shot 12 (19.2-20.8 s) "the water away.": aerial, slow descent. The river drains back; wet shining sandbars break the
# surface around anchored launches and country boats, which sink with the water and settle on the mud with a list.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(12, elev=30, rot=18)                 # sun ahead of the camera: glints on the wet mud
HI, LO = 0.85, -0.7
TOP, FLOOR, SC, SEED = 0.75, -1.6, 0.004, 12
wat = E.water(size=(20000, 20000), z=0.0)
key(wat, f0, loc=(0, 0, HI)); key(wat, f1, loc=(0, 0, LO), ease=False)


def bed(x, y):
    """Bars with no flat tops (they surface bit by bit) and smaller humps on them."""
    n = E.fbm(x, y, SC, 4, SEED)
    t = max(0.0, min(1.0, (n + 0.35) / 0.6))
    return FLOOR + (TOP - FLOOR) * t + 0.35 * E.fbm(x, y, 0.025, 3, SEED + 1)


bars = E.terrain("Bars", (1100, 1100), (240, 240), bed, E.mud_mat("Bars.mud", wet_level=1.2), (0, 250, 0))
mt = bars.data.materials[0].node_tree
mt.nodes["wetz"].outputs[0].default_value = 1.2                       # everything freshly wet = shining
for n in mt.nodes:                                                    # brown wet mud with a soft sheen, not a sky mirror
    if n.bl_idname == "ShaderNodeMix" and n.data_type == "RGBA":
        n.inputs[6].default_value = W.srgb("#6f5a42")
    if n.bl_idname == "ShaderNodeMapRange" and abs(n.inputs["To Min"].default_value - 0.12) < 1e-4:
        n.inputs["To Min"].default_value = 0.16
mt.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.55
E.far_island(y=3800); E.clouds(base_dir=0.0, seed=12)


def water_z(f):
    f = min(max(f, f0), f1)
    return HI + (LO - HI) * (f - f0) / (f1 - f0)


def settle(root, x, y, yaw, keel, seed):
    g = bed(x, y)
    for f in range(f0, f1 + 1, 3):
        wz = water_z(f); rest = g + keel - 0.06
        z = max(wz, rest); lst = min(1.0, max(0.0, (rest - wz) / 0.4))
        key(root, f, loc=(x, y, z + 0.025 * math.sin(f * 0.6 + seed) * (1 - lst)),
            rot=(0.5 * math.sin(f * 0.4 + seed) * (1 - lst) + 1.5 * lst * (1 if seed % 3 else -1),
                 (4.0 if seed % 2 else -3.5) * lst + 0.7 * math.sin(f * 0.5 + seed) * (1 - lst), yaw))


rr = random.Random(SEED)
placed = []


def spot(lo, hi, xr, yr, gap):
    for _ in range(6000):
        x, y = rr.uniform(*xr), rr.uniform(*yr)
        if abs(x) > 0.24 * (y + 140):                                 # keep inside the camera's view
            continue
        if lo <= bed(x, y) <= hi and all(math.dist((x, y), p) > gap for p in placed):
            placed.append((x, y)); return x, y
    return None


names = ["P_Launch", "P_Launch_v1", "P_Launch_v2"]
for i in range(6):                                            # launches: settle onto the bars as the water goes
    p = spot(-1.6, -0.9, (-90, 90), (-40, 230), 34)
    if p:
        r, parts = prop("boats", names[i % 3], (p[0], p[1], HI), yaw=rr.uniform(0, 360))
        settle(r, p[0], p[1], math.degrees(r.rotation_euler.z), 1.25, i)
for i in range(12):                                           # country boats on the shallows
    p = spot(-0.6, 0.2, (-90, 90), (-70, 230), 16)
    if p:
        r, parts = prop("boats", "P_CountryBoat", (p[0], p[1], HI), yaw=rr.uniform(0, 360))
        settle(r, p[0], p[1], math.degrees(r.rotation_euler.z), 0.42, i + 7)
print("BOATS", len(placed))

# aerial: slow descent and drift forward over the flats
camera([(f0, (0.0, -150.0, 86.0), (0.0, 80.0, 0.0)), (f1, (5.0, -118.0, 60.0), (4.0, 88.0, 0.0))], lens=24)
render(o)
