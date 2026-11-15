# sheet3.py - cast sheet 3: the cast placed in this video's world, three story moments.
#   Blender -b out/set.blend --python sheet3.py          (writes cast/sheet3_inworld.jpg)
# The set is a first pass (no trees yet, plain ground); the point of this sheet is how the people read in the place.
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import poses, sheetlib
import zd_compat as zc, create_camera as cc, render_setup as rs
from mathutils import Vector

OUT = os.path.join(HERE, "out", "sheet3"); os.makedirs(OUT, exist_ok=True)
CAST = os.path.join(os.path.dirname(HERE), "cast")
scene = bpy.context.scene
NAMES = ["Officer", "Clerk", "Gatekeeper", "VisitorW", "VisitorM", "FlowerSeller", "PotMan", "OldWoman", "Boy"]

# ---- bring the cast into the set
with bpy.data.libraries.load(os.path.join(HERE, "out", "chars.blend"), link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c.startswith("CH_")]
for c in dst.collections:
    scene.collection.children.link(c)
bpy.context.view_layer.update()

look_from = Vector(scene["lg_look_from"])            # on the deck, at the rail that looks over the wall
gate_x = scene["lg_north_gate_x"]
tower_x = scene["lg_tower_x"]
north = look_from.y - 0.9                             # outer face of the north wall
deck_z = look_from.z
FAR = Vector((0.0, 600.0, 0.0))


def place(name, pose_fn, xy, z=0.0, face_deg=0.0, face_units=None):
    """Pose a character, stand it on its feet at xy, turned face_deg about Z (0 = facing south, toward the temple)."""
    rig = sheetlib.rig_of(name)
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    poses.reset(rig)
    units = pose_fn(rig)
    bpy.context.view_layer.update()
    poses.ground(rig)
    bpy.context.view_layer.update()
    lift = rig.location.z
    rig.location = (xy[0], xy[1], z + lift)
    rig.rotation_euler = (0, 0, math.radians(face_deg))
    units = dict(sheetlib.EXPR.get(name, {}) if hasattr(sheetlib, "EXPR") else {}, **(units or {}), **(face_units or {}))
    sheetlib.face(name, **units)
    return rig


def park_all():
    for i, n in enumerate(NAMES):
        r = sheetlib.rig_of(n)
        r.location = FAR + Vector((i * 3.0, 0, 0)); r.rotation_euler = (0, 0, 0)


cam = cc.add_camera("Sheet3 Cam", lens=35.0, clip=(0.1, 3000.0))
shots = []


def shoot(tag, loc, look, lens):
    cam.data.lens = lens
    cam.location = loc
    cc.aim(cam, look)
    path = rs.render_still(1, os.path.join(OUT, tag + ".png"), scene, percentage=100)
    shots.append(path)
    zc.log("sheet3 frame: %s" % path)


# Facing: 0 = south (toward the temple), 90 = east, 180 = north, -90 = west.
wall_top = 3.8 + 0.35

# ---- A. the hook, seen from the temple side: the Officer on tiptoe peering over the wall at us, the Clerk beside him
park_all()
px, py = look_from.x, look_from.y
place("Officer", sheetlib.o_tiptoe, (px - 0.35, py + 0.05), deck_z, 0.0)
place("Clerk", sheetlib.clerk, (px + 0.95, py + 0.45), deck_z, -14.0)
shoot("A_peek", (px + 0.9, north - 5.6, wall_top + 1.05), (px + 0.15, py, deck_z + 1.35), 50.0)

# ---- B. the closed north gate, side on: the Gatekeeper before the doors (left), the Officer offering, the Clerk with
#         the cash box, devotees in the lane behind them
park_all()
gy = north + 1.15                                   # outer face of the wall at the gate
place("Gatekeeper", sheetlib.gatekeeper, (gate_x - 0.2, gy + 1.0), 0.0, 140.0)
place("Officer", sheetlib.o_offer, (gate_x + 0.1, gy + 3.2), 0.0, 38.0)
place("Clerk", sheetlib.clerk, (gate_x - 1.3, gy + 3.4), 0.0, 50.0)
# devotees stand in the gaps between the leads as seen from the camera (bearings worked out from its position), so
# none of them hides behind a lead; the Boy is left out of this frame
place("OldWoman", sheetlib.oldwoman, (gate_x - 1.9, gy + 0.86), 0.0, 85.0)
place("FlowerSeller", sheetlib.flowerseller, (gate_x - 2.6, gy + 1.07), 0.0, 75.0)
place("PotMan", sheetlib.potman, (gate_x - 4.6, gy + 0.5), 0.0, 80.0)
shoot("B_gate", (gate_x + 4.4, gy + 4.9, 1.45), (gate_x - 0.7, gy + 2.0, 1.25), 26.0)

# ---- C. today: the woman turns to the camera, the man looks at the temple, the tower beyond them
park_all()
place("VisitorW", sheetlib.visitorw, (px - 1.5, py + 0.55), deck_z, 128.0)
place("VisitorM", sheetlib.visitorm, (px - 2.6, py + 0.25), deck_z, -40.0)
shoot("C_today", (px + 0.9, py + 2.75, deck_z + 1.5), (px - 4.2, py - 2.6, deck_z + 2.6), 30.0)

# ---- compose: run `python3 compose_sheet3.py` with the system Python afterwards (Blender's Python has no Pillow)
print("SHEET3 frames", shots)
