# Shot 15 (25.3-26.5 s) "In 2024,": wide on the tidal flats under a high sun - several launches stranded on wet,
# shining mud bars, keels resting in the mud, listing 3-6 deg, decks crowded with waiting pilgrims, a few people
# trudging across the mud between them. Slow lateral drift. Sky kept clear top-middle for the '2024' label.
import sys; sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from lib_b import *

o = args()
f0, f1 = new_shot(15, elev=68, rot=160)
SC, SEED, TOP, FLOOR = 0.006, 15, 0.7, -1.6
WZ = -0.85
SPOTS = [(0.0, 18.0, 28), (-30.0, 46.0, 104), (24.0, 60.0, -24), (-6.0, 92.0, 66), (38.0, 118.0, 158), (-48.0, 128.0, 20)]


def bed(x, y):
    """Broad bars cut by winding channels; every stranded ferry sits on a bar top."""
    n = E.fbm(x, y, SC, 4, SEED)
    t = max(0.0, min(1.0, (n + 0.42) / 0.3)); t = t * t * (3 - 2 * t)
    for (sx, sy, _) in SPOTS:
        d = math.dist((x, y), (sx, sy))
        if d < 22:
            t = max(t, 1.0 - max(0.0, (d - 14) / 8.0))
    pud = max(0.0, E.fbm(x, y, 0.045, 3, SEED + 5) - 0.18) * 3.2          # shallow tide pools on the bars
    return FLOOR + (0.35 - FLOOR) * t + 0.16 * E.fbm(x, y, 0.03, 3, SEED + 2) - pud


wat = E.water(size=(20000, 20000), z=WZ)
flats = E.terrain("Flats", (900, 900), (230, 230), bed, E.mud_mat("Flats.mud", dry="#9a8466", wet="#5f4c38", wet_level=0.32), (0, 200, 0))
mt = flats.data.materials[0].node_tree                                  # warm brown, wet sheen (not a sky mirror)
for n in mt.nodes:
    if n.bl_idname == "ShaderNodeMapRange" and abs(n.inputs["To Min"].default_value - 0.12) < 1e-4:
        n.inputs["To Min"].default_value = 0.2
E.far_island(y=3600); E.clouds(base_dir=0.0, seed=15, arc=(-80, -25))
E.clouds(base_dir=0.0, seed=16, arc=(25, 80), n=8)

rr = random.Random(SEED)


def crest(xr, yr, tries=5000):
    """A spot on a bar top that is flat enough for a 26 m hull."""
    best = None
    for _ in range(tries):
        x, y = rr.uniform(*xr), rr.uniform(*yr)
        h = bed(x, y)
        if h < 0.15:
            continue
        sl = max(abs(bed(x + dx, y + dy) - h) for dx, dy in ((6, 0), (-6, 0), (0, 12), (0, -12)))
        if sl < 0.35 and (best is None or sl < best[2]):
            best = (x, y, sl)
            if sl < 0.12:
                break
    return best


ferries = []
for i, (x, y, yaw) in enumerate(SPOTS):
    roll = rr.choice((-1, 1)) * rr.uniform(3.0, 6.0); pitch = rr.uniform(-1.8, 1.8)
    a = math.radians(yaw)                       # keel line rests in the mud, 0.12 m sunk in
    g = max(bed(x - math.sin(a) * s_, y + math.cos(a) * s_) for s_ in (-10, -5, 0, 5, 10))
    r, parts = prop("boats", ("P_Launch", "P_Launch_v1", "P_Launch_v2")[i % 3], (x, y, g + 1.2 - 0.12), yaw=yaw, tilt=(pitch, roll))
    fl = parts[[k for k in parts if "flag" in k][0]]
    key(fl, f0, rot=(0, 0, -10)); key(fl, f1, rot=(0, 0, 12))
    ferries.append((r, x, y, yaw))
print("FERRIES", [(round(x), round(y)) for _, x, y, _ in ferries])
bpy.context.view_layer.update()

# crowds: ten animated source rigs kept out of sight (deep under the opaque water), shown on the decks as collection
# instances (cheap, and they carry the rigs' animation)
rnd = random.Random(15)
src_names = ["CrowdW1", "CrowdM1", "Sadhu1", "CrowdW3", "CrowdY1", "CrowdW2", "CrowdW4", "CrowdM2", "Girl", "Sadhu2"]
spots = [(x, y, 0.85) for x in (-1.9, -0.6, 0.7, 2.0) for y in (-6.5, -3.0, 0.5, 4.0)] + [(x, y, 3.2) for x in (-1.8, 0.0, 1.8) for y in (-6.0, -2.0, 2.5)]
srcs = []
for i, nm in enumerate(src_names):
    r = cast(nm, as_name="S%d" % i)
    place(r, 40.0 * i, -3000.0, yaw=0, z=-60.0)
    idle(r, f0, f1 - f0 + 1, rnd)
    coll = r.users_collection[0]; coll.instance_offset = (40.0 * i, -3000.0, -60.0)
    srcs.append(coll)
for k, (root, x, y, yaw) in enumerate(ferries):
    for j, (sx, sy, sz) in enumerate(spots):
        if rnd.random() < 0.25:
            continue
        e = bpy.data.objects.new("Pil%d_%d" % (k, j), None); e.instance_type = "COLLECTION"; e.instance_collection = rnd.choice(srcs)
        bpy.context.scene.collection.objects.link(e)
        e.parent = root; e.matrix_parent_inverse.identity()
        e.location = (sx + rnd.uniform(-0.3, 0.3), sy + rnd.uniform(-0.4, 0.4), sz)
        e.rotation_euler = (0, 0, rnd.uniform(0, 2 * math.pi))
# three pilgrims trudging over the mud between the boats (feet on the mud)
for i, nm in enumerate(("CrowdM1", "CrowdW1", "Sadhu2")):
    r = cast(nm, as_name="M%d" % i)
    x0, y0 = ferries[0][1] + 6 + i * 1.6, ferries[0][2] - 14 - i * 1.2
    act(r, "02_01", f0, nframes=f1 - f0 + 1, src=60 + 20 * i)
    walk_path(r, [(x0, y0), (x0 + 1.2, y0 - 1.6)], f0, f1, z_fn=lambda X, Y: bed(X, Y) - 0.04)

# camera: high wide, slow lateral drift
camera([(f0, (-62.0, -52.0, 26.0), (-2.0, 62.0, -2.0)), (f1, (-44.0, -58.0, 26.0), (6.0, 62.0, -2.0))], lens=28)
render(o)
