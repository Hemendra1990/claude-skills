"""8 s motion preview of Mor from NLA strips: blender -b --factory-startup --python motion.py -- out FRAMESDIR"""
import bpy, sys, os, math
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; OUT, DST = A[0], A[1]; os.makedirs(DST, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "mor.blend"))
sc = bpy.context.scene; rig = bpy.data.objects["mor_rig"]; ACT = bpy.data.actions
rig.animation_data_create(); rig.animation_data.action = None
def strip(track, act, start, repeat=1.0, end=None):
    s = track.strips.new(act + f"_{start}", start, ACT[act])
    if hasattr(s, "action_slot") and len(ACT[act].slots): s.action_slot = ACT[act].slots[0]
    s.repeat = repeat
    if end is not None: s.frame_end = end
    return s
T = lambda n: rig.animation_data.nla_tracks.new()
body = T("body"); strip(body, "idle", 0); strip(body, "idle", 120)
fan = T("fan"); strip(fan, "fan_open", 50); strip(fan, "fan_shimmer", 90, 2.0); h = strip(fan, "fan_hold", 150, 1.0, 170); strip(fan, "fan_close", 170)
talk = T("talk"); strip(talk, "talk", 100, 3.0)
bl = T("blink"); strip(bl, "blink", 30); strip(bl, "blink", 150); strip(bl, "blink", 215)
cr = T("crest"); strip(cr, "crest_spread", 40)
sc.frame_start, sc.frame_end = 0, 239
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 720, 720
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.68, 0.88, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
sun = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 3.4; sun.data.color = (1.0, 0.95, 0.88); sun.rotation_euler = (math.radians(48), 0, math.radians(-35))
bpy.ops.mesh.primitive_plane_add(size=30); g = bpy.context.object
m = bpy.data.materials.new("ground"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.42, 0.38, 0.30, 1); g.data.materials.append(m)
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 45
for f in range(0, 240):
    a = math.radians(30 - 40 * f / 239); r = 3.9
    cam.location = Vector((r * math.sin(a) + 0.0, -r * math.cos(a), 1.05)); cam.keyframe_insert("location", frame=f)
    cam.rotation_euler = (Vector((0, -0.15, 0.62)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.keyframe_insert("rotation_euler", frame=f)
sc.render.image_settings.file_format = "JPEG"; sc.render.filepath = os.path.join(DST, "f_")
bpy.ops.render.render(animation=True)
print("DONE")
