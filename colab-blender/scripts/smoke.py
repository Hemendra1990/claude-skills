# Benchmark + health check, runs inside Blender:  blender -b --python smoke.py -- cycles|eevee [OUT_DIR]
# Same scene on the VM and on the Mac so timings compare: subdivided monkey, ground, sun, sky, 1920x1080.
import bpy, sys, os, time, json

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
engine = argv[0] if argv else "cycles"
out = argv[1] if len(argv) > 1 else "/content/smoke"
os.makedirs(out, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 1))
m = bpy.context.object
m.modifiers.new("s", "SUBSURF").render_levels = 3
bpy.ops.object.shade_smooth()
mat = bpy.data.materials.new("m")
mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.9, 0.3, 0.1, 1)
m.data.materials.append(mat)
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.object.light_add(type="SUN", location=(3, -3, 6))
bpy.context.object.data.energy = 4
bpy.ops.object.camera_add(location=(0, -6, 2.2), rotation=(1.35, 0, 0))
sc.camera = bpy.context.object
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.7, 1.0, 1)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100

res = {"engine": engine, "blender": bpy.app.version_string}
if engine == "cycles":
    sc.render.engine = "CYCLES"
    try:
        from cb_gpu import enable_gpu
        dev = enable_gpu()
    except ImportError:          # on the Mac: Metal
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        dev = "METAL"
    sc.cycles.device = "GPU" if dev != "NONE" else "CPU"
    sc.cycles.samples = 128
    res["device"] = dev
else:
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 32
sc.render.filepath = os.path.join(out, f"{engine}.png")
t = time.time()
bpy.ops.render.render(write_still=True)
res["render_s"] = round(time.time() - t, 2)          # first frame: includes kernel/shader compile
m.rotation_euler.z += 0.3
t = time.time()
bpy.ops.render.render(write_still=True)
res["warm_s"] = round(time.time() - t, 2)            # second frame: what every later frame of a shot costs
t = time.time()
bpy.ops.export_scene.gltf(filepath=os.path.join(out, "smoke.glb"), export_format="GLB")
res["glb_s"] = round(time.time() - t, 2)
res["png_kb"] = os.path.getsize(sc.render.filepath) // 1024
print("SMOKE " + json.dumps(res), flush=True)
