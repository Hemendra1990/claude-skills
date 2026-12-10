# cast_sheet.py - producer's cast gate for the anime cast: full-body lineup on the night platform + expression strips.
#   Blender -b blender/out/platform.blend --python anime/cast_sheet.py
import bpy, os, sys, math
HOME = os.path.expanduser("~/aakhri-train-film"); BL = os.path.join(HOME, "blender"); OUT = os.path.join(HOME, "anime", "out")
sys.path.insert(0, BL)
import poses
from mathutils import Vector as V
sc = bpy.context.scene
with bpy.data.libraries.load(os.path.join(BL, "out", "chars_anime.blend"), link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c.startswith("CH_")]
for c in dst.collections: sc.collection.children.link(c)
rigs = {c.name[3:]: [o for o in c.all_objects if o.type == "ARMATURE"][0] for c in dst.collections}
order = ["Ramesh", "Meera", "Arjun", "Mohan"]
X0, Y0 = 4.0, -1.1
for i, n in enumerate(order):
    r = rigs[n]; r.rotation_mode = "XYZ"; poses.reset(r); poses.relaxed(r, out=7.0, bend=12.0, legs=0.45)
    if n == "Meera": poses.head(r, tilt=4.0)
    poses.ground(r); r.location.x = X0 - (i - 1.5) * 0.95; r.location.y = Y0; r.rotation_euler.z = math.pi
for o in list(sc.objects):          # hide the film's per-shot lights if any are saved in the set
    if o.type == "LIGHT" and o.name.startswith(("Key", "Rim")): o.hide_render = True
def light(name, kind, loc, rot, energy, color, size=1.0):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    ob = bpy.data.objects.new(name, ld); ob.location = loc; ob.rotation_euler = rot; sc.collection.objects.link(ob); return ob
def aimed(name, loc, at, energy, color, size):
    ob = light(name, "AREA", loc, (0, 0, 0), energy, color, size)
    ob.rotation_euler = (V(at) - V(loc)).to_track_quat("-Z", "Y").to_euler(); return ob
aimed("sheet_key", (X0 - 1.6, Y0 + 2.6, 2.9), (X0, Y0, 1.1), 700, (1.0, 0.86, 0.68), 2.5)
aimed("sheet_rim", (X0 + 1.8, Y0 - 1.2, 2.8), (X0, Y0, 1.3), 350, (0.6, 0.75, 1.0), 2.0)
cam = bpy.data.objects.new("sheet_cam", bpy.data.cameras.new("sheet_cam")); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_percentage = 100
def shoot(path, loc, look, lens, w=1920, h=1080):
    sc.render.resolution_x = w; sc.render.resolution_y = h
    cam.location = loc; cam.data.lens = lens
    d = V(look) - V(loc); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
sc.frame_set(1)
shoot(OUT + "/cast_lineup.png", (X0, Y0 + 3.5, 1.2), (X0, Y0, 0.92), 32)
if "--lineup" in sys.argv: raise SystemExit
EXPR = [("neutral", {}), ("aa", {"x_mouth-open": 1.0}), ("oo", {"x_mouth-pursing": 1.0}),
        ("sad", {"x_eyebrows-left-inner-up": 1.0, "x_eyebrows-right-inner-up": 1.0, "x_mouth-depression": 0.8}),
        ("scared", {"x_eye-left-opened-up": 1.0, "x_eye-right-opened-up": 1.0, "x_eyebrows-left-up": 1.0, "x_eyebrows-right-up": 1.0, "x_mouth-open": 0.45})]
for n in order:
    r = rigs[n]; face = next(o for o in r.children if o.type == "MESH" and o.data.shape_keys and "x_mouth-open" in o.data.shape_keys.key_blocks)
    hp = r.matrix_world @ r.pose.bones["head"].head; eye = hp + V((0, 0, 0.07))
    for tag, ks in EXPR:
        for k in face.data.shape_keys.key_blocks: k.value = 0.0
        for k, v in ks.items(): face.data.shape_keys.key_blocks[k].value = v
        shoot(OUT + "/face_%s_%s.png" % (n, tag), (eye.x - 0.25, eye.y + 0.95, eye.z + 0.02), (eye.x, eye.y, eye.z - 0.01), 85, 640, 640)
    for k in face.data.shape_keys.key_blocks: k.value = 0.0
print("SHEET DONE")
