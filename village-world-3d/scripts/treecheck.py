"""Render one of each tree kind."""
import os, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
import kit, flora
scene = kit.setup_scene(2200, 900, samples=16)
g = kit.MB()
g.add([(-120, -80, 0), (120, -80, 0), (120, 80, 0), (-120, 80, 0)], [(0, 1, 2, 3)], kit.C("#8fc04c"))
g.build("ground", recalc=False)
d = kit.MB(); d.blob((0, 0, 0), 400, kit.C("#ffffff"), "sky", nu=32, nv=16); d.build("sky", recalc=False).visible_shadow = False
rng = random.Random(4)
names = ["mango", "neem", "peepal", "gulmohar", "amaltas", "palm", "banana", "papaya", "bamboo", "bush", "banyan"]
x = -48
for n in names:
    t, c = flora.KINDS[n](rng)
    to, co = t.build(n + "_t", ink=0.04), c.build(n + "_c", recalc=False)
    w = {"banyan": 22, "gulmohar": 13, "banana": 8, "papaya": 6, "bush": 4, "bamboo": 7}.get(n, 11)
    x += w / 2
    to.location = co.location = (x, 0, 0)
    x += w / 2
cam = kit.make_camera(38)
kit.aim(cam, (4, -82, 9), (4, 0, 7))
OUT = pathlib.Path(os.environ.get("VILLAGE_PROJECT", pathlib.Path(__file__).parent.parent)).resolve() / "out" / "stills"
OUT.mkdir(parents=True, exist_ok=True)
scene.render.filepath = str(OUT / "trees.png")
bpy.ops.render.render(write_still=True)
print("DONE")
