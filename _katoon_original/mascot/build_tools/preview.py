"""Render Mor pose stills: blender -b --factory-startup --python preview.py -- out SHOTS.json OUTDIR"""
import bpy, sys, os, json, math
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; OUT, SHOTS, DST = A[0], A[1], A[2]; os.makedirs(DST, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "mor.blend"))
sc = bpy.context.scene; rig = bpy.data.objects["mor_rig"]
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 900, 900
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.68, 0.88, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
sun = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 3.4; sun.data.color = (1.0, 0.95, 0.88); sun.rotation_euler = (math.radians(48), 0, math.radians(-35)); sun.data.angle = math.radians(3)
bpy.ops.mesh.primitive_plane_add(size=30); g = bpy.context.object
m = bpy.data.materials.new("ground"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.42, 0.38, 0.30, 1); g.data.materials.append(m)
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam); sc.camera = cam
for sh in json.load(open(SHOTS)):
    act = bpy.data.actions.get(sh.get("clip") or "")
    rig.animation_data_create(); rig.animation_data.action = act
    if act is not None and hasattr(rig.animation_data, "action_slot") and getattr(act, "slots", None) and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]
    sc.frame_set(sh.get("frame", 0))
    if act is None:
        for p in rig.pose.bones: p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0); p.scale = (1, 1, 1)
    cam.data.lens = sh.get("lens", 50)
    cam.location = Vector(sh["cam"]); cam.rotation_euler = (Vector(sh["at"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(DST, sh["name"] + ".png"); bpy.ops.render.render(write_still=True)
print("DONE")
