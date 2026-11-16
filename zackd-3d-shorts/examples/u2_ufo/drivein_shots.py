"""Drive-in shot DI on the shared timeline. blender -b out/drivein.blend --python drivein_shots.py -- [--stills]"""
import bpy, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import timing as T
import shotkit as K

sc = bpy.context.scene
R = {k: (a, b) for k, a, b in T.ranges("drivein")}
cam = K.shot_cam(sc, lens=26.0, clip=(0.1, 20000.0))
a, b = R["DI"]
SCR = Vector((0.0, 60.0, 9.5))
# crane: high behind the lot beside the marquee, pushing forward and down over the rows toward the glowing saucer
K.cam_keys(cam, [(a, (-24.0, -30.0, 19.0), SCR + Vector((-4.0, 0, 6.0)), 24),
                 (b, (-14.0, 6.0, 6.5), SCR + Vector((-2.0, 0, 3.0)), 26)])
sc.frame_start, sc.frame_end = 1, T.LAST
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 2560, 100
sc.eevee.taa_render_samples = 24
sc["render_ranges"] = "%d-%d" % (a, b)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "out/drivein_shot.blend"))
print("DRIVEIN SHOTS", sc["render_ranges"])
if "--stills" in sys.argv:
    d = os.path.join(HERE, "out/drivein_shots_check"); os.makedirs(d, exist_ok=True)
    sc.render.resolution_percentage = 40
    sc.render.image_settings.file_format = "JPEG"
    for fr in (a + 2, (a + b) // 2, b - 1):
        sc.frame_set(fr)
        sc.render.filepath = "%s/DI_%04d.jpg" % (d, fr)
        bpy.ops.render.render(write_still=True)
    print("DRIVEIN STILLS DONE")
