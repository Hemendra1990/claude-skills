# sheet1.py - cast sheet: the whole cast standing in two rows (leads, then extras) on a plain light backdrop.
#   Blender -b out/chars.blend --python sheet1.py        (then: python3 compose.py sheet1)
# Renders one row at a time (the other row's collections are hidden) plus one head close-up per character for checking.
import bpy, sys, math, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import studio, poses, sheetlib
from mathutils import Vector

OUT = os.path.join(HERE, "out", "sheet1"); os.makedirs(OUT, exist_ok=True)
ROWS = [["Officer", "Clerk", "Gatekeeper", "VisitorW", "VisitorM"], ["FlowerSeller", "PotMan", "OldWoman", "Boy"]]
GAP = 1.06
cam = studio.setup(samples=64)
meta = {"rows": []}
allc = [c for c in bpy.data.collections if c.name.startswith("CH_")]
only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for r, names in enumerate(ROWS):
    for c in allc:
        c.hide_render = c.name[3:] not in names
    info = []
    for i, nm in enumerate(names):
        rig = sheetlib.rig_of(nm)
        sheetlib.POSE.get(nm, sheetlib.default_pose)(rig)
        sheetlib.face(nm, **sheetlib.FACE.get(nm, {}))
        rig.location = ((i - (len(names) - 1) / 2) * GAP, 0, 0)
        rig.rotation_euler = (0, 0, math.radians((-1 if i < len(names) / 2 - 0.5 else 1 if i > len(names) / 2 - 0.5 else 0) * 4.0))
        poses.ground(rig)
    W, Hh = 2400, 1160
    lens = 36.0 * 16.0 / 5.7
    if "heads" not in only:
        studio.shoot(cam, os.path.join(OUT, "row%d.png" % r), (0, 0, 0.93), (0, -16.0, 1.12), lens, W, Hh)
        for nm in names:
            rig = sheetlib.rig_of(nm)
            top = max((o.matrix_world @ Vector(b)).z for o in rig.children if o.type == "MESH" and not o.hide_render for b in o.bound_box)
            fx, fy = sheetlib.px(cam, (rig.location.x, 0, 0))
            tx, ty = sheetlib.px(cam, (rig.location.x, 0, top))
            info.append({"name": nm, "label": sheetlib.LABEL[nm], "x": fx, "feet_y": fy, "top_y": ty})
        meta["rows"].append({"file": "row%d.png" % r, "chars": info})
    if "rows" not in only:
        for nm in names:
            rig = sheetlib.rig_of(nm)
            hd = rig.matrix_world @ poses.head_of(rig, "head")
            for tag, dx in (("front", 0.0), ("q", 1.1)):
                studio.shoot(cam, os.path.join(OUT, "head_%s_%s.png" % (nm, tag)), (hd.x, hd.y, hd.z + 0.05), (hd.x + dx, hd.y - 2.2, hd.z + 0.02), 110, 900, 900)
if meta["rows"]:
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
print("SHEET1 DONE")
