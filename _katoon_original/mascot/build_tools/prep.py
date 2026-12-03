"""Mor step 1: import the Sketchfab body (D, CC BY 4.0 s8819296), join + weld the Tripo chunks, decimate, real size, face -Y.
blender -b --factory-startup --python prep.py -- dl/<uid>/model.glb build/"""
import bpy, os, sys, json, math
import numpy as np
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index("--") + 1:]
IN, OUT = A[0], A[1]
os.makedirs(OUT, exist_ok=True)
HEIGHT, FACES = 0.95, 160000
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=IN)
meshes = [o for o in sc.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.ops.object.join()
body = bpy.context.object; body.name = "mor_body"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(sc.objects):
    if o is not body:
        bpy.data.objects.remove(o, do_unlink=True)
nf0 = len(body.data.polygons)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=0.00005); bpy.ops.object.mode_set(mode="OBJECT")
dec = body.modifiers.new("DEC", "DECIMATE"); dec.ratio = min(1.0, FACES / max(1, len(body.data.polygons)))
bpy.ops.object.modifier_apply(modifier=dec.name)
V = np.array([v.co for v in body.data.vertices]); lo, hi = V.min(0), V.max(0)
S = HEIGHT / (hi[2] - lo[2])
body.data.transform(Matrix.Scale(S, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
body.data.update()
V = np.array([v.co for v in body.data.vertices])
# facing: the highest vertices are the crest; the head is at the end of the long axis away from the train mass
top = V[V[:, 2] > V[:, 2].max() - 0.04]
cy = float(np.median(V[:, 1]))
head_y = float(top[:, 1].mean())
flip = head_y > cy               # head on +Y -> rotate 180 so the bird faces -Y
if flip:
    body.data.transform(Matrix.Rotation(math.pi, 4, "Z")); body.data.update(); V = np.array([v.co for v in body.data.vertices])
for m in body.data.materials:
    if m and m.use_nodes:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b:
            b.inputs["Metallic"].default_value = 0.0; b.inputs["Roughness"].default_value = 0.6
imgs = [(i.name, list(i.size)) for i in bpy.data.images]
info = dict(faces_in=nf0, faces=len(body.data.polygons), verts=len(body.data.vertices), scale=float(S), flipped=bool(flip),
            bbox=[[round(float(x), 3) for x in V.min(0)], [round(float(x), 3) for x in V.max(0)]], images=imgs)
json.dump(info, open(os.path.join(OUT, "prep.json"), "w"), indent=1)
print("PREP", json.dumps(info))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "prep.blend"))

# ortho views for landmark reading: side (+X looking -X), front (-Y looking +Y), top
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
sun = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 2.5; sun.rotation_euler = (0.6, 0.2, 0.8)
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"
lo, hi = V.min(0), V.max(0)
EXT = 1.0 * max(hi - lo) * 1.1
cam.data.ortho_scale = EXT
sc.render.resolution_x = sc.render.resolution_y = 1100
c = (lo + hi) / 2
views = {"side": ((5, c[1], c[2]), (math.radians(90), 0, math.radians(90))),
         "front": ((c[0], -5, c[2]), (math.radians(90), 0, 0)),
         "top": ((c[0], c[1], 5), (0, 0, 0))}
meta = {}
for nm, (loc, rot) in views.items():
    cam.location = loc; cam.rotation_euler = rot
    sc.render.filepath = os.path.join(OUT, f"ortho_{nm}.png"); bpy.ops.render.render(write_still=True)
    meta[nm] = dict(loc=[float(x) for x in loc], ext=float(EXT), res=1100)
json.dump(dict(views=meta, centre=[float(x) for x in c]), open(os.path.join(OUT, "ortho.json"), "w"), indent=1)
print("DONE")
