# sheet2.py - the Officer in eight poses and expressions, one tile each (plus a face inset per tile).
#   Blender -b out/chars.blend --python sheet2.py [-- 3 6]      (then: python3 compose.py sheet2)
import bpy, sys, math, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import studio, poses, sheetlib
from mathutils import Vector

OUT = os.path.join(HERE, "out", "sheet2"); os.makedirs(OUT, exist_ok=True)
only = [int(a) for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else None
for c in bpy.data.collections:
    if c.name.startswith("CH_") and c.name != "CH_Officer":
        c.hide_render = True
rig = sheetlib.rig_of("Officer")
cam = studio.setup(samples=64)
# stand-in wall for the tiptoe pose
me = bpy.data.meshes.new("wall"); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [],
                                                 [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); me.update()
wall = bpy.data.objects.new("wall", me); bpy.context.scene.collection.objects.link(wall)
wm = bpy.data.materials.new("wall"); wm.use_nodes = True
wm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = studio.srgb("#aaa59b"); wm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
me.materials.append(wm)
meta = {"tiles": []}
for i, (label, note, fn, turn) in enumerate(sheetlib.OFFICER_POSES):
    f = "pose%d.png" % (i + 1)
    meta["tiles"].append({"file": f, "label": label, "note": note, "face": "face%d.png" % (i + 1)})
    if only and (i + 1) not in only:
        continue
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    units = fn(rig)
    missing = sheetlib.face("Officer", **units)
    if missing:
        print("MISSING UNITS", label, missing)
    poses.ground(rig)
    wall.hide_render = True
    if fn is sheetlib.o_tiptoe:
        wall.hide_render = False
        hand = rig.matrix_world @ ((poses.head_of(rig, "finger3-1.L") + poses.head_of(rig, "wrist.L")) / 2)
        top = hand.z - 0.028
        wall.scale = (0.42, 0.075, top); wall.location = (0.0, hand.y - 0.035, 0.0)
        wall.parent = rig; wall.matrix_parent_inverse = rig.matrix_world.inverted()
    else:
        wall.parent = None
    rig.rotation_euler = (0, 0, math.radians(turn))
    bpy.context.view_layer.update()
    studio.shoot(cam, os.path.join(OUT, f), (0, 0, 0.98), (0, -10.0, 1.15), 36.0 * 10.0 / 2.42, 600, 1040)
    hd = rig.matrix_world @ poses.head_of(rig, "head")
    studio.shoot(cam, os.path.join(OUT, "face%d.png" % (i + 1)), (hd.x, hd.y, hd.z + 0.045), (hd.x + 0.25, hd.y - 2.4, hd.z + 0.0), 150, 520, 520)
    wall.parent = None
if not only:
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
print("SHEET2 DONE")
