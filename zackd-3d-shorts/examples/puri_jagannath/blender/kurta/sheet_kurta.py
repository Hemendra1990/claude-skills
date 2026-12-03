# sheet_kurta.py - the cast sheet line-up of the four kurta men, plus per man: head close-ups (front, 3/4), a mid-body shot
# (chest to knees), and side / back / 3/4-back full-body views for the construction check.
#   Blender -b out/kurta_chars.blend --python sheet_kurta.py [-- row|checks]        (then: python3 compose_kurta.py)
import bpy, sys, math, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import studio, poses, sheetlib

OUT = os.path.join(HERE, "out", "sheet"); os.makedirs(OUT, exist_ok=True)
NAMES = ["KurtaElder", "KurtaMid", "KurtaYoung", "KurtaPilgrim"]
GAP = 1.05
only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
cam = studio.setup(samples=64)
meta = {"rows": []}
n = len(NAMES)
for i, nm in enumerate(NAMES):
    rig = sheetlib.rig_of(nm)
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    sheetlib.POSE.get(nm, sheetlib.default_pose)(rig)
    miss = sheetlib.face(nm, **sheetlib.FACE.get(nm, {}))
    if miss:
        print("MISSING UNITS", nm, miss)
    off = i - (n - 1) / 2
    rig.location = (off * GAP, 0, 0)
    rig.rotation_euler = (0, 0, math.radians(-4.0 * (1 if off < 0 else -1 if off > 0 else 0)))
    poses.ground(rig)
if "checks" not in only:
    W, Hh = 2400, 1300
    aim = 0.95
    studio.shoot(cam, os.path.join(OUT, "row0.png"), (0, 0, aim), (0, -13.0, aim + 0.15), 36.0 * 13.0 / 4.0, W, Hh)
    info = []
    for nm in NAMES:
        rig = sheetlib.rig_of(nm)
        hd = rig.matrix_world @ poses.head_of(rig, "head")
        fx, fy = sheetlib.px(cam, (rig.location.x, 0, 0))
        hx, hy = sheetlib.px(cam, (hd.x, hd.y, hd.z + 0.03))
        info.append({"name": nm, "label": sheetlib.LABEL[nm], "x": fx, "feet_y": fy, "head_x": hx, "head_y": hy})
    meta["rows"].append({"file": "row0.png", "chars": info})
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
if "row" not in only:
    allc = [c for c in bpy.data.collections if c.name.startswith("CH_")]
    for nm in NAMES:
        for c in allc:
            c.hide_render = c.name[3:] != nm
        rig = sheetlib.rig_of(nm)
        x0 = rig.location.x
        hd = rig.matrix_world @ poses.head_of(rig, "head")
        for tag, dx in (("front", 0.0), ("q", 1.25)):
            studio.shoot(cam, os.path.join(OUT, "head_%s_%s.png" % (nm, tag)), (hd.x, hd.y, hd.z + 0.03), (hd.x + dx, hd.y - 2.3, hd.z + 0.02), 150, 900, 900)
        zc = hd.z * 0.58
        studio.shoot(cam, os.path.join(OUT, "mid_%s.png" % nm), (hd.x, 0.0, zc), (hd.x + 1.2, -3.0, zc + 0.15), 36.0 * 3.25 / 1.15, 900, 900)
        for tag, ang in (("side", 90.0), ("back", 180.0), ("qback", 145.0), ("front", 0.0)):
            a = math.radians(ang); d = 6.0
            loc = (x0 + d * math.sin(a), -d * math.cos(a), 1.0)
            studio.shoot(cam, os.path.join(OUT, "body_%s_%s.png" % (nm, tag)), (x0, 0, 0.88), loc, 36.0 * 6.0 / 2.05, 600, 1100)
print("SHEET DONE")
