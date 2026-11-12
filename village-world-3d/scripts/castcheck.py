"""Render the whole cast standing in a line, so likeness can be checked before they enter the film."""
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
from mathutils import Vector

import kit
import people

OUT = pathlib.Path(os.environ.get("VILLAGE_PROJECT", pathlib.Path(__file__).parent.parent)).resolve() / "out" / "stills"
OUT.mkdir(parents=True, exist_ok=True)
scene = kit.setup_scene(2200, 900, samples=16)
g = kit.MB()
g.add([(-60, -40, 0), (60, -40, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], kit.C("#d9c7a0"))
g.build("ground", recalc=False)
dome = kit.MB()
dome.blob((0, 0, 0), 300, kit.C("#ffffff"), "sky", nu=32, nv=16)
dome.build("sky", recalc=False).visible_shadow = False
names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(people.CAST)
gap = 0.78
for i, n in enumerate(names):
    p = people.Person(n, f"{n}", talk=i % 3 == 0)
    p.root.location = (i * gap - (len(names) - 1) * gap / 2, 0, 0)
    p.root.rotation_euler = (0, 0, -1.28)
    p.apply(people.idle(p, i * 1.3, i))
cam = kit.make_camera(44)
w = max(len(names), 3.2) * gap
kit.aim(cam, (0.2, -w * 1.22, 1.45), (0.0, 0, 0.92))
bpy.context.view_layer.update()
scene.render.filepath = str(OUT / "cast.png")
bpy.ops.render.render(write_still=True)
print("DONE")
