# motion_test.py - hard-pose motion test for motion layer v2 (retarget2 + foot_lock + bigger hands).
#   Blender -b --factory-startup --python anim3d/tests/motion_test.py -- OUTDIR [cmu]
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, "/Users/hemendra/gangasagar-short/anim3d")
from shotlib import *
import retarget2 as R2
sys.path.insert(0, "/Users/hemendra/gangasagar-short/cast/kit")
import studio

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/Users/hemendra/gangasagar-short/anim3d/tests/out"; os.makedirs(OUT, exist_ok=True)
HAND = 1.15
# (character, clip, sample fraction of the clip, label)
TESTS = [("Gopal", "mx_walking", 0.35, "walk"), ("Gopal", "mx_reaching_out", 0.55, "hold out hand"),
         ("Gopal", "mx_sitting_idle", 0.4, "sit"), ("Gopal", "mx_pointing_forward", 0.5, "point"),
         ("Raju", "mx_walking", 0.6, "walk"), ("Raju", "mx_waving", 0.45, "wave"),
         ("Raju", "mx_sitting_idle", 0.5, "sit"), ("Officer", "mx_lifting", 0.5, "lift")]
W.clear()
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
cam = studio.setup(bg="#e4d6bd", samples=48, sun=3.0, amb=0.8)
sc = bpy.context.scene
try:
    sc.view_settings.look = "AgX - Base Contrast"
except Exception:
    pass
done = []
for i, (ch, clip, frac, label) in enumerate(TESTS):
    rig = cast(ch, as_name="%s_%d" % (ch, i))
    for c in bpy.data.collections:
        if c.name.startswith("CH_"):
            c.hide_render = True
    rig.users_collection[0].hide_render = False
    lo, hi = R2.frame_range(clip)
    act_, n = R2.retarget(rig, clip, inplace=True, frame0=1)
    gs = dict(rig.get("gs_scale", {})); gs.update({"wrist.L": HAND, "wrist.R": HAND}); rig["gs_scale"] = gs
    keep_head_scale(rig)
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    ground_fix(rig, 1, n)
    R2.foot_lock(rig, 1, n)
    f = max(1, int(n * frac)); sc.frame_set(f)
    hz = (rig.matrix_world @ rig.pose.bones["head"].head).z
    top = hz + 0.25
    for tag, ang in (("front", 0), ("side", 90), ("q", 35)):
        a = math.radians(ang); d = 6.5
        studio.shoot(cam, os.path.join(OUT, "%02d_%s_%s.png" % (i, ch, tag)), (0, 0, top * 0.5),
                     (math.sin(a) * d, -math.cos(a) * d, top * 0.55), 6.5 * 36.0 / (top * 1.15), 520, 900)
    root = rig.matrix_world @ rig.pose.bones["root"].head
    for s in ("L", "R"):
        pb = rig.pose.bones["finger3-1.%s" % s]
        c = rig.matrix_world @ ((rig.pose.bones["wrist.%s" % s].head + pb.tail) * 0.5)
        out = Vector((c.x - root.x, c.y - root.y, 0.0)); out = out.normalized() if out.length > 1e-3 else Vector((0, -1, 0))
        out = (out + Vector((0, -0.8, 0))).normalized()                    # outside the body, a little from the front
        camp = c + out * 0.62 + Vector((0, 0, 0.10))
        studio.shoot(cam, os.path.join(OUT, "%02d_%s_hand%s.png" % (i, ch, s)), tuple(c), tuple(camp), 70.0, 420, 420)
    k = (rig.matrix_world @ rig.pose.bones["lowerleg01.L"].head + rig.matrix_world @ rig.pose.bones["lowerleg01.R"].head) * 0.5
    studio.shoot(cam, os.path.join(OUT, "%02d_%s_knees.png" % (i, ch)), tuple(k), (k.x + 1.3, k.y - 1.3, k.z + 0.1), 45.0, 420, 420)
    done.append((i, ch, clip, label, f))
    rig.users_collection[0].hide_render = True
    print("TESTED", i, ch, clip, f)
import json
json.dump(done, open(os.path.join(OUT, "tests.json"), "w"))
print("MOTIONTEST DONE")
