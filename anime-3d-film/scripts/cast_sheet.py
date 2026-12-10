# cast_sheet.py - the producer's cast gate for an anime cast: full-body lineup + one expression strip per character.
#   Blender -b SET.blend --python cast_sheet.py -- CHARS.blend OUTDIR [--spot X,Y] [--turn 180] [--lineup]
#   Blender -b --factory-startup --python cast_sheet.py -- CHARS.blend OUTDIR --studio      (no set: grey floor + soft light)
# Lineup in the set shows scale and light against the real place (Aakhri: on the night platform, --spot 4,-1.1 --turn 180,
# camera on the track side because the station wall is behind -Y). Writes OUTDIR/cast_lineup.png and
# OUTDIR/face_<Name>_<expr>.png (neutral, aa, oo, sad, scared) -> tile with compose_sheet.py.
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import poses
from mathutils import Vector as V
a = sys.argv[sys.argv.index("--") + 1:]
CHARS, OUT = os.path.expanduser(a[0]), os.path.expanduser(a[1]); os.makedirs(OUT, exist_ok=True)
opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
X0, Y0 = (float(v) for v in opt("--spot", "0,0").split(",")); TURN = math.radians(float(opt("--turn", "0")))
sc = bpy.context.scene
if "--studio" in a:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(X0, Y0, 0))
    m = bpy.data.materials.new("floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.35, 0.35, 0.37, 1)
    bpy.context.object.data.materials.append(m)
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
with bpy.data.libraries.load(CHARS, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c.startswith("CH_")]
for c in dst.collections: sc.collection.children.link(c)
rigs = {c.name[3:]: [o for o in c.all_objects if o.type == "ARMATURE"][0] for c in dst.collections}
order = list(rigs)
fwd = V((math.sin(TURN), -math.cos(TURN), 0))           # where the characters face (rigs face -Y at turn 0)
side = V((-fwd.y, fwd.x, 0))
for i, n in enumerate(order):
    r = rigs[n]; r.rotation_mode = "XYZ"; poses.reset(r); poses.relaxed(r, out=7.0, bend=12.0, legs=0.45)
    poses.ground(r); p = V((X0, Y0, 0)) + side * ((i - (len(order) - 1) / 2) * 0.95)
    r.location.x, r.location.y = p.x, p.y; r.rotation_euler.z = TURN
for o in list(sc.objects):          # the film's per-shot lights, if the set has them saved
    if o.type == "LIGHT" and o.name.startswith(("Key", "Rim")): o.hide_render = True
def aimed(name, loc, at, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = color; ld.size = size
    ob = bpy.data.objects.new(name, ld); ob.location = loc; sc.collection.objects.link(ob)
    ob.rotation_euler = (V(at) - V(loc)).to_track_quat("-Z", "Y").to_euler(); return ob
c0 = V((X0, Y0, 0))
aimed("sheet_key", c0 + fwd * 2.6 - side * 1.6 + V((0, 0, 2.9)), c0 + V((0, 0, 1.1)), 700, (1.0, 0.86, 0.68), 2.5)
aimed("sheet_rim", c0 - fwd * 1.2 + side * 1.8 + V((0, 0, 2.8)), c0 + V((0, 0, 1.3)), 350, (0.6, 0.75, 1.0), 2.0)
cam = bpy.data.objects.new("sheet_cam", bpy.data.cameras.new("sheet_cam")); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_percentage = 100
def shoot(path, loc, look, lens, w=1920, h=1080):
    sc.render.resolution_x = w; sc.render.resolution_y = h
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (V(look) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
sc.frame_set(1)
spread = max(3.5, 0.95 * len(order) + 0.9)
shoot(OUT + "/cast_lineup.png", c0 + fwd * spread + V((0, 0, 1.2)), c0 + V((0, 0, 0.92)), 32)
if "--lineup" in a: raise SystemExit
EXPR = [("neutral", {}), ("aa", {"x_mouth-open": 1.0}), ("oo", {"x_mouth-pursing": 1.0}),
        ("sad", {"x_eyebrows-left-inner-up": 1.0, "x_eyebrows-right-inner-up": 1.0, "x_mouth-depression": 0.8}),
        ("scared", {"x_eye-left-opened-up": 1.0, "x_eye-right-opened-up": 1.0, "x_eyebrows-left-up": 1.0, "x_eyebrows-right-up": 1.0, "x_mouth-open": 0.45})]
for n in order:
    r = rigs[n]; face = next(o for o in r.children if o.type == "MESH" and o.data.shape_keys and "x_mouth-open" in o.data.shape_keys.key_blocks)
    eye = r.matrix_world @ r.pose.bones["head"].head + V((0, 0, 0.07))
    for tag, ks in EXPR:
        for k in face.data.shape_keys.key_blocks: k.value = 0.0
        for k, v in ks.items(): face.data.shape_keys.key_blocks[k].value = v
        shoot(OUT + "/face_%s_%s.png" % (n, tag), eye + fwd * 0.95 - side * 0.25 + V((0, 0, 0.02)), eye - V((0, 0, 0.01)), 85, 640, 640)
    for k in face.data.shape_keys.key_blocks: k.value = 0.0
print("SHEET DONE", OUT)
