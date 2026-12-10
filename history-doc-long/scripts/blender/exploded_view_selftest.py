"""Self-test: builds a toy pocket-watch assembly, explodes it on Z, labels and ghosts one part, reassembles,
renders 6 frames with EEVEE at 640x360 and writes a contact sheet.
Run: /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python exploded_view_selftest.py -- OUTDIR
"""
import os, sys, math
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path += [HERE, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts")]
import exploded_view as ev
import zd_compat as zc

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/ev_test"
os.makedirs(out, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene


def mat(name, rgb, metal=0.0, rough=0.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m


brass, steel, white, dark = mat("brass", (0.8, 0.55, 0.2), 1, 0.3), mat("steel", (0.7, 0.72, 0.75), 1, 0.25), \
    mat("dial", (0.92, 0.9, 0.85)), mat("dark", (0.05, 0.05, 0.06))
parts = []


def cyl(name, r, h, z, m):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(0, 0, z), vertices=64)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); parts.append(o); return o


cyl("BackCase", 0.25, 0.03, 0.0, brass)
cyl("Plate", 0.23, 0.01, 0.025, brass)
g1 = cyl("Gear_Centre", 0.09, 0.008, 0.04, brass)
g2 = cyl("Gear_Third", 0.06, 0.008, 0.05, brass)
g2.location.x = 0.1
bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.008, location=(-0.09, 0.04, 0.06))
bal = bpy.context.object; bal.name = "Balance"; bal.data.materials.append(steel); parts.append(bal)
cyl("Dial", 0.235, 0.006, 0.075, white)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.07, 0.085))
h = bpy.context.object; h.name = "Hands"; h.scale = (0.01, 0.14, 0.003); h.data.materials.append(dark); parts.append(h)
bpy.ops.mesh.primitive_torus_add(major_radius=0.245, minor_radius=0.015, location=(0, 0, 0.09))
bz = bpy.context.object; bz.name = "Bezel"; bz.data.materials.append(brass); parts.append(bz)

bpy.ops.object.camera_add(location=(0.95, -0.95, 0.75))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 50
t = cam.constraints.new("TRACK_TO"); bpy.ops.object.empty_add(location=(0, 0, 0.12)); tgt = bpy.context.object
t.target = tgt; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
bpy.ops.object.light_add(type="AREA", location=(1, -0.5, 1.5)); bpy.context.object.data.energy = 300
bpy.ops.object.light_add(type="AREA", location=(-1, 1, 0.8)); bpy.context.object.data.energy = 120
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.025, 0.035, 1)

plan = ev.explode(parts, start=10, duration=24, stagger=2, mode="axis", axis=(0, 0, 1), gap=0.06)
home_loc, _ = ev.fit_camera(cam, parts, plan["end"], margin=1.1)
cam.keyframe_insert("location", frame=plan["end"])
ev.label(bal, "Balance wheel", cam, frame_in=plan["end"] + 2, frame_out=plan["end"] + 40, side_dist=0.45)
ev.focus(parts, keep=[bal], frame=plan["end"] + 2, ghost_alpha=0.15, duration=8, frame_out=plan["end"] + 40)
end = ev.hold_and_reassemble(plan, hold=56, duration=20)
sc.frame_start, sc.frame_end = 1, end + 5

zc.set_engine(sc, "EEVEE")
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.render.image_settings.file_format = "PNG"
frames = [1, plan["end"] - 10, plan["end"], plan["end"] + 20, plan["end"] + 50, end + 2]
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, "f%04d.png" % f)
    bpy.ops.render.render(write_still=True)
print("EV_SELFTEST frames", frames, "end", end)
z_home = plan["home"]["Bezel"].z; sc.frame_set(plan["end"])
print("EV_SELFTEST bezel z home %.3f exploded %.3f" % (z_home, bz.location.z))
