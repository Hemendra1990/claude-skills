"""Render Polyfork rigged characters in Blender (headless). Run with:

  /Applications/Blender.app/Contents/MacOS/Blender -b -P polyfork_render.py -- \
     --project DIR --char family-traveller-9af47e:Walk:-0.8 --char traveller-92f20c:Idle:0.8 \
     --angle three_quarter --size 1080x1920 --frames 1-48 --out DIR/frames/shot01

--char ID:CLIP[:X[:YAWDEG]]  repeatable. X = metres along screen-right. CLIP must be in cast.json.
--angle front|three_quarter|side|back   camera side. --still N renders one frame only.
--bg HEX (default 87ceeb)  --floor HEX (default none)  --loop renders frames 1..clip length.
Frames land in --out as 0001.png ... at the scene fps (24).
"""
import argparse, json, math, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("--project", required=True); p.add_argument("--char", action="append", required=True)
p.add_argument("--angle", default="three_quarter"); p.add_argument("--size", default="1080x1920")
p.add_argument("--frames", default=None); p.add_argument("--still", type=int, default=None)
p.add_argument("--out", required=True); p.add_argument("--bg", default="87ceeb"); p.add_argument("--floor", default=None)
p.add_argument("--samples", type=int, default=16)
a = p.parse_args(argv)

man = json.load(open(os.path.join(a.project, "cast", "cast.json")))["characters"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
W, H = map(int, a.size.lower().split("x"))
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.engine = "BLENDER_EEVEE"
try: sc.eevee.taa_render_samples = a.samples
except Exception: pass
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"  # keep palette colours true

def hexrgb(h): h = h.lstrip("#"); return [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
w = bpy.data.worlds.new("w"); w.use_nodes = True; sc.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (*hexrgb(a.bg), 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

hero_h, xs, longest = 1.75, [], 1
for spec in a.char:
    parts = spec.split(":"); cid, clip = parts[0], parts[1]
    x = float(parts[2]) if len(parts) > 2 else 0.0
    yaw = float(parts[3]) if len(parts) > 3 else 0.0
    c = man[cid]
    key = "base" if clip in ("Idle", "Walk", "Run") else clip
    if key not in c["files"]:
        sys.exit(f"{cid}: clip '{clip}' not in cast.json (have {list(c['files'])}). Re-run polyfork_cast.py add --clip")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(a.project, c["files"][key]))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    act = next((x_ for x_ in bpy.data.actions if x_.name == clip or x_.name.lower() == clip.lower()), None)
    if act is None:
        sys.exit(f"action '{clip}' missing after import: {[x_.name for x_ in bpy.data.actions]}")
    arm.animation_data_create(); arm.animation_data.action = act
    longest = max(longest, int(act.frame_range[1] - act.frame_range[0]) + 1)
    root = arm
    while root.parent: root = root.parent
    root.location.x += x; root.rotation_euler[2] += math.radians(yaw)
    hero_h = max(hero_h, c["height_m"]); xs.append(x)

if a.floor:
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.005)); fl = bpy.context.object
    m = bpy.data.materials.new("floor"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*hexrgb(a.floor), 1); fl.data.materials.append(m)
# light
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.0
so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(30))
# camera: Blender is Z-up; glTF import converts +Y-up to +Z-up, characters face -Y
az = {"front": 0, "three_quarter": 35, "side": 90, "back": 180}[a.angle]
fov = math.radians(35)  # vertical
need_w = (max(xs) - min(xs)) + 2.4          # body width + arm swing
d_v = hero_h * 1.3 / (2 * math.tan(fov / 2))
d_h = need_w / (2 * math.tan(math.atan(math.tan(fov / 2) * W / H)))
cam_d = max(d_v, d_h) * 1.05
cx = (max(xs) + min(xs)) / 2
cd = bpy.data.cameras.new("cam"); cd.angle = fov; cd.sensor_fit = "VERTICAL"
co = bpy.data.objects.new("cam", cd); sc.collection.objects.link(co); sc.camera = co
r = math.radians(az)
co.location = (cx + cam_d * math.sin(r), -cam_d * math.cos(r), hero_h * 0.52)
aim = Vector((cx, 0, hero_h * 0.5)); co.rotation_euler = (aim - co.location).to_track_quat("-Z", "Y").to_euler()

os.makedirs(a.out, exist_ok=True)
if a.still is not None:
    sc.frame_set(a.still); sc.render.filepath = os.path.join(a.out, f"still_{a.still:04d}.png")
    bpy.ops.render.render(write_still=True)
else:
    f0, f1 = (map(int, a.frames.split("-")) if a.frames else (1, longest))
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.filepath = os.path.join(a.out, "####.png")
    bpy.ops.render.render(animation=True)
print("DONE", a.out)
