# gs_look.py - turnaround + face close-ups of every character in a cast .blend (development look check).
#   Blender -b out/cast.blend --python gs_look.py -- OUTDIR [Name,Name]
import bpy, sys, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kit"))
import studio, poses
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, "out", "look"); os.makedirs(OUT, exist_ok=True)
rigs = {c.name[3:]: [o for o in c.objects if o.type == "ARMATURE"][0] for c in bpy.data.collections if c.name.startswith("CH_")}
names = argv[1].split(",") if len(argv) > 1 else list(rigs)
cam = studio.setup(bg="#dfe6ea", samples=48, sun=2.6, amb=0.9)
sc = bpy.context.scene
try:
    sc.view_settings.look = "AgX - Base Contrast"
except Exception:
    pass
for nm in names:
    for o, c in ((o, c) for c in bpy.data.collections if c.name.startswith("CH_") for o in [c]):
        c.hide_render = c.name[3:] != nm
    rig = rigs[nm]
    poses.relaxed(rig, out=9.0, legs=0.5)
    poses.head(rig, nod=-3.0)
    body = bpy.data.objects.get(nm)
    ks = body.data.shape_keys.key_blocks if body and body.data.shape_keys else {}
    for k in ks:
        if k.name.startswith("x_"):
            k.value = 0.0
    if "x_mouth-corner-puller" in ks:
        ks["x_mouth-corner-puller"].value = 0.35
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    poses.ground(rig)
    bpy.context.view_layer.update()
    top = max((o.matrix_world @ Vector(b)).z for o in rig.children if o.type == "MESH" and not o.hide_render for b in o.bound_box)
    hz = (rig.matrix_world @ rig.pose.bones["head"].head).z
    hy = (rig.matrix_world @ rig.pose.bones["head"].head).y
    for tag, ang in (("f", 0), ("q", 35), ("s", 90), ("b", 180)):
        a = math.radians(ang); d = 7.0
        studio.shoot(cam, os.path.join(OUT, "%s_%s.png" % (nm, tag)), (0, 0, top * 0.52),
                     (math.sin(a) * d, -math.cos(a) * d, top * 0.55), 7.0 * 36.0 / (top * 1.12), 600, 1000)
    for tag, ang in (("hf", 0), ("hq", 30)):
        a = math.radians(ang); d = 1.25
        studio.shoot(cam, os.path.join(OUT, "%s_%s.png" % (nm, tag)), (0, hy, hz + 0.08),
                     (math.sin(a) * d, hy - math.cos(a) * d, hz + 0.10), 85.0, 700, 800)
    print("LOOKDONE", nm, "top %.3f" % top)
