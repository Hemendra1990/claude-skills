# look test: mainland shore, Meera + Raju at the water's edge looking at the island (storyboard shot 3/7 feel)
import bpy, sys, math, os
sys.path.insert(0, "/Users/hemendra/gangasagar-short/world"); sys.path.insert(0, "/Users/hemendra/gangasagar-short/cast/kit")
import wkit as W, env as E, poses
from mathutils import Vector
W.clear()
E.sky(elev=34, rot=200)
wat = E.water(size=(12000, 12000), z=0.0)
bk = E.bank(length=900, depth=200, loc=(0, 0, 0), face=+1)
isl = E.far_island(y=4200)
E.clouds(base_dir=0.0)
rigs = E.link_cast(["Meera", "Raju"])
dg = bpy.context.evaluated_depsgraph_get()
def ground_z(x, y):
    ok, loc, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, 50)), Vector((0, 0, -1)))
    return loc.z if ok else 0.0
for nm, (x, y, yaw) in {"Meera": (0.0, -12.0, 180.0), "Raju": (0.9, -11.6, 175.0)}.items():
    rig = rigs[nm]; poses.relaxed(rig, out=9.0, legs=0.5)
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, math.radians(yaw))
    z0 = poses.ground(rig)
    rig.location = (x, y, rig.location.z + max(ground_z(x, y), wat["tide_z"] - 0.02))
if "Raju" in rigs:
    poses.arm(rigs["Raju"], "R", (0.4, -0.6, 0.5), (0.2, -0.9, 0.4), palm=(0, 0, -1))   # points at the island
E.render_setup(res=(540, 960), samples=32)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
cam.data.lens = 28; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24; cam.data.clip_end = 20000
cam.location = (-1.6, -17.0, 1.45)
cam.rotation_euler = (Vector((0.6, -9.0, 1.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.render.filepath = "/Users/hemendra/gangasagar-short/world/out/look_shore.png"
bpy.ops.render.render(write_still=True)
# aerial over the river
cam.location = (300, -400, 260); cam.rotation_euler = (Vector((0, 1600, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.render.filepath = "/Users/hemendra/gangasagar-short/world/out/look_aerial.png"
bpy.ops.render.render(write_still=True)
print("LOOKOK")
