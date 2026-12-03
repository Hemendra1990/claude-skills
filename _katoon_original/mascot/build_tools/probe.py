"""Blender: import one GLB, report its parts, render 4 views on a neutral studio.
blender -b --factory-startup --python probe.py -- model.glb OUTDIR"""
import bpy, sys, os, json, math
from mathutils import Vector

glb, out = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs = list(bpy.context.scene.objects)
meshes = [o for o in objs if o.type == "MESH"]
info = dict(objects=[], armatures=[o.name for o in objs if o.type == "ARMATURE"],
            actions=[a.name for a in bpy.data.actions], materials=[m.name for m in bpy.data.materials])
for o in meshes:
    info["objects"].append(dict(name=o.name, verts=len(o.data.vertices), faces=len(o.data.polygons),
                                mats=[s.material.name if s.material else None for s in o.material_slots],
                                shape_keys=len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0,
                                skinned=any(m.type == "ARMATURE" for m in o.modifiers)))
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in meshes:
    pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
info["bbox_size"] = [round(v, 3) for v in (hi - lo)]
info["bbox_min"] = [round(v, 3) for v in lo]
json.dump(info, open(os.path.join(out, "info.json"), "w"), indent=1)
print("INFO", json.dumps(info)[:1500])

# normalise: fit the largest dimension into 2 m, stand on z 0, centre in x/y
root = bpy.data.objects.new("ROOT", None); bpy.context.scene.collection.objects.link(root)
for o in objs:
    if o.parent is None:
        o.parent = root
size = max(hi - lo); s = 2.0 / size
root.scale = (s, s, s)
c = (lo + hi) / 2
root.location = (-c.x * s, -c.y * s, -lo.z * s)
bpy.context.view_layer.update()

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = sc.render.resolution_y = 720
sc.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.44, 0.47, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
sun = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 3.2; sun.rotation_euler = (math.radians(50), 0, math.radians(35))
bpy.ops.mesh.primitive_plane_add(size=20); fl = bpy.context.object
m = bpy.data.materials.new("floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.5, 0.5, 0.52, 1); fl.data.materials.append(m)
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50
H = (hi.z - lo.z) * s
tgt = Vector((0, 0, H * 0.5))
for name, az in (("a_front34", 35), ("b_side", 90), ("c_back34", 215), ("d_front", 0)):
    r = 5.2
    cam.location = Vector((r * math.sin(math.radians(az)), -r * math.cos(math.radians(az)), H * 0.55 + 0.6))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
print("DONE", out)
