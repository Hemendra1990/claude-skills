# look-dev proof: one MPFB man in a sunlit room, inked flat-colour look. Blender -b --python lookdev_test.py -- OUT.png
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/examples/lingaraj/blender"))
import zelva_look as zl
out = sys.argv[sys.argv.index("--") + 1]
variant = sys.argv[sys.argv.index("--") + 2] if len(sys.argv) > sys.argv.index("--") + 2 else "a"
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
try:
    bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
except Exception as e:
    print("ADDON", e)
import vkit
sc = bpy.context.scene
zl.render_setup(sc, 1080, 1920, 50, samples=32)

def box(name, loc, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat); return o

floor = zl.toon_material("floor", "#B9B4C4", warm_mix=0.62, warm="#FFC896", shadow_mix=0.55, shadow_mul=0.7)
wall = zl.toon_material("wall", "#7F8FB8", warm_mix=0.55, warm="#FFC896", shadow_mix=0.5, shadow_mul=0.7)
wood = zl.toon_material("wood", "#B37D51", warm_mix=0.35, shadow_mix=0.45, ticks=0.6, tick_scale=30)
green = zl.toon_material("board", "#4E7A52", warm_mix=0.3, shadow_mix=0.5)
box("floor", (0, 0, -0.05), (12, 12, 0.1), floor)
# back wall at y=3 with three windows (x -3..3), sill 1.0, head 2.5
box("w_low", (0, 3, 0.5), (12, 0.2, 1.0), wall); box("w_top", (0, 3, 2.9), (12, 0.2, 0.8), wall)
for x in (-4.6, -1.5, 1.5, 4.6):
    box("w_p%.0f" % x, (x, 3, 1.75), (0.5 if abs(x) < 4 else 2.8, 0.2, 1.5), wall)
for x in (-3.0, 0.0, 3.0):
    box("mullion", (x, 3, 1.75), (0.06, 0.08, 1.5), wood)
box("side", (-4.2, 0, 1.65), (0.2, 12, 3.3), wall); box("ceil", (0, 0, 3.35), (12, 12, 0.1), wall)
box("board", (-4.08, 0.6, 1.6), (0.04, 2.6, 1.2), green)
for i, (x, y) in enumerate([(-2.2, 1.4), (-0.4, 1.7), (1.8, 1.2), (-2.6, -0.2), (2.4, -0.3)]):
    box("desk%d" % i, (x, y, 0.72), (0.9, 0.55, 0.05), wood)
    for dx in (-0.4, 0.4):
        for dy in (-0.22, 0.22):
            box("leg", (x + dx, y + dy, 0.35), (0.04, 0.04, 0.7), wood)

bm, rig = vkit.make_human({"name": "Hero", "sex": "male", "age": 0.78, "weight": 1.0, "muscle": 0.95, "height": 0.62, "hair": "short02",
                           "skin": "middleage_caucasian_male", "mhclothes": ["male_casualsuit02", "shoes02"], "race": {"african": 0.0, "asian": 0.1, "caucasian": 0.9},
                           "haircol": "#3a2a1c", "expressions": False})
import sheetlib, poses
sheetlib.o_walk(rig)
print("BONES", [b.name for b in rig.pose.bones][:70])
def bscale(name, s):
    pb = rig.pose.bones.get(name)
    if pb: pb.scale = s
    else: print("NOBONE", name)
bscale("head", (1.32, 1.32, 1.32)); bscale("spine02", (1.22, 1.0, 1.25)); bscale("upperleg01.L", (0.95, 0.84, 0.95)); bscale("upperleg01.R", (0.95, 0.84, 0.95))
bscale("wrist.L", (1.25, 1.25, 1.25)); bscale("wrist.R", (1.25, 1.25, 1.25))
poses.ground(rig)
rig.location.x += 0.3; rig.location.y += 0.2; rig.rotation_euler = (0, 0, math.radians(18))
for ob in [bm] + [c for c in rig.children if c is not bm] + list(bm.children):
    if ob.type != "MESH":
        continue
    nm = ob.name.lower()
    if ob is bm:
        zl.toonify_object(ob, base=zl.PAL["skin"], ticks=0.0, tick_scale=120, shadow_mix=0.30, shadow_mul=0.72, shadow_tint="#7A3B5E")
    elif "short02" in nm or "hair" in nm:
        zl.toonify_object(ob, base="#4a3526", shadow_mix=0.3)
    elif "eyebrow" in nm or "eyelash" in nm:
        zl.toonify_object(ob, base="#1a1210")
    elif "suit" in nm or "shoes" in nm:
        zl.toonify_object(ob, ticks=0.5 if variant != "noticks" else 0, tick_scale=70)
    print("TOON", ob.name, [s.material.name for s in ob.material_slots if s.material])
sun = zl.light(sc, "golden", azimuth_deg=148); sun.rotation_euler[0] = math.radians(90 - 27)
zl.ink(sc, thickness=2.4, crease_deg=float(os.environ.get("CREASE", "112")))
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 38; cam.location = (1.1, -3.6, 1.45)
CU = variant == "cu"
if CU: cd.lens = 70; cam.location = (0.95, -2.3, 1.9)
tgt = Vector = None
from mathutils import Vector
bpy.context.view_layer.update()
hd = rig.matrix_world @ rig.pose.bones["head"].tail
d = (Vector((hd.x, hd.y, hd.z - 0.12)) if CU else Vector((0.3, 0.2, 1.3))) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cd.dof.use_dof = True; cd.dof.focus_distance = d.length; cd.dof.aperture_fstop = 2.8
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=out.replace(".png", ".blend"))
print("LOOKDEV DONE", out)
