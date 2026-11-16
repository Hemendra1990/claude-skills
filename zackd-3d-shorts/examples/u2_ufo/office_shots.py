"""Office shots O1-O6 on the shared timeline. blender -b out/office.blend --python office_shots.py -- [--stills]
Saves out/office_shot.blend with scene['render_ranges'] = this set's frames."""
import bpy, math, os, random, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import timing as T
import shotkit as K

sc = bpy.context.scene
R = {k: (a, b) for k, a, b in T.ranges("office")}
cam = K.shot_cam(sc, lens=40.0, clip=(0.02, 60.0))
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.8
ob = bpy.data.objects
FIRST, LAST = 1, T.LAST

# ---------------- O1: drawer already part open, slides the last 18 cm as the camera pushes over the folders
a, b = R["O1"]
dr = ob["Blue Book Drawer"]
y0 = dr.location.y
dr.location.y = y0 - 0.30; dr.keyframe_insert("location", frame=FIRST)
dr.location.y = y0 - 0.30; dr.keyframe_insert("location", frame=a)
dr.location.y = y0 - 0.48; dr.keyframe_insert("location", frame=a + 22)
D = Vector((-1.95, 1.006 - 0.48, 1.146))
K.cam_keys(cam, [(a, (-1.55, -0.05, 1.52), D + Vector((0.0, 0.05, -0.02)), 38, 0.75),
                 (b, (-1.82, 0.22, 1.40), D + Vector((0.0, 0.18, -0.05)), 38, 0.45)])

# ---------------- O2: secret folder with the U-2 photo, slow push + drift, stamp mark not there yet
a, b = R["O2"]
F = Vector((-0.575, 0.15, 0.77))
K.cam_keys(cam, [(a, (-0.36, -0.20, 1.20), F, 50, 0.52, -4),
                 (b, (-0.50, -0.06, 1.05), F + Vector((0.0, 0.01, 0.0)), 50, 0.33, 3)])
mk = ob["Secret Mark"]

# ---------------- O3: letters rain onto the pile; camera cranes down past the phone toward the pile + map
a, b = R["O3"]
rnd = random.Random(4)
falls = sorted([o for o in ob if o.name.startswith("Letter Fall")], key=lambda o: o.name)
pile = ob["Letters Pile"].matrix_world.translation
for i, o in enumerate(falls):
    t0 = a + 2 + i * 4
    p_end = o.location.copy(); p_end.z = 0.80 + 0.018 * (i % 5) + 0.005 * i
    p_start = o.location.copy(); p_start.z = 1.65 + rnd.uniform(0, 0.25)
    r_end = (0.0, 0.0, o.rotation_euler.z + rnd.uniform(-0.4, 0.4))
    r_start = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), o.rotation_euler.z)
    o.location = p_start; o.rotation_euler = r_start
    o.keyframe_insert("location", frame=FIRST); o.keyframe_insert("rotation_euler", frame=FIRST)
    o.keyframe_insert("location", frame=t0); o.keyframe_insert("rotation_euler", frame=t0)
    o.location = p_end; o.rotation_euler = r_end
    o.keyframe_insert("location", frame=t0 + 9); o.keyframe_insert("rotation_euler", frame=t0 + 9)
    K.key_vis(o, [(a, LAST)])
K.cam_keys(cam, [(a, (0.30, -0.55, 1.62), pile + Vector((0.0, 0.1, 0.05)), 32, 1.0),
                 (b, (0.42, -0.22, 1.16), pile + Vector((-0.05, 0.1, 0.0)), 40, 0.55)])

# ---------------- O4: dolly across the flight log to the sighting report; the phone rings
a, b = R["O4"]
LG = ob["Flight Log"].matrix_world.translation
SR = ob["Sighting Report"].matrix_world.translation
K.cam_keys(cam, [(a, (-0.32, -0.14, 0.98), LG + Vector((0.0, 0.0, 0.0)), 45, 0.42, 6),
                 (b, (0.12, -0.18, 1.00), SR + Vector((0.0, 0.05, 0.0)), 45, 0.38, -4)])
hs = ob["Phone Handset"]
base = hs.location.copy()
hs.keyframe_insert("location", frame=FIRST)
fr = a + int((b - a) * 0.35)
while fr < b:
    for k in range(6):
        hs.location = base + Vector((0, 0, 0.004 if k % 2 == 0 else 0.0)); hs.keyframe_insert("location", frame=fr + k)
    hs.location = base; hs.keyframe_insert("location", frame=fr + 6)
    fr += 30

# ---------------- O5: the stamp slams down on the folder: SECRET appears on impact (handle exits frame top)
a, b = R["O5"]
st = ob["Rubber Stamp"]
s0 = st.location.copy()
press = Vector((-0.575, 0.124, 0.77)) + (s0 - st.matrix_world.translation)
st.keyframe_insert("location", frame=FIRST)
st.location = press + Vector((0, 0, 0.70)); st.keyframe_insert("location", frame=a)
hit = a + 14
st.location = press + Vector((0, 0, 0.70)); st.keyframe_insert("location", frame=hit - 5)
st.location = press; st.keyframe_insert("location", frame=hit)
st.location = press; st.keyframe_insert("location", frame=hit + 5)
st.location = press + Vector((0, 0, 0.75)); st.keyframe_insert("location", frame=hit + 10)
st.location = s0; st.keyframe_insert("location", frame=b + 1)
mk["mark_alpha"] = 0.0; mk.keyframe_insert('["mark_alpha"]', frame=FIRST)
mk["mark_alpha"] = 0.0; mk.keyframe_insert('["mark_alpha"]', frame=hit - 1)
mk["mark_alpha"] = 1.0; mk.keyframe_insert('["mark_alpha"]', frame=hit)
K.cam_keys(cam, [(a, (-0.50, -0.12, 1.02), Vector((-0.575, 0.124, 0.77)), 38, 0.30, 2),
                 (hit, (-0.52, -0.06, 0.98), Vector((-0.575, 0.124, 0.77)), 38, 0.25, 0),
                 (b, (-0.58, -0.02, 1.00), Vector((-0.575, 0.13, 0.77)), 40, 0.24, -2)])

# ---------------- O6: the radio: what the public heard (dial glows, valves warm)
a, b = R["O6"]
rd = ob["Radio"]
RP = rd.matrix_world.translation
dial = bpy.data.lights.new("Radio Dial Glow", "POINT"); dial.energy = 6.0; dial.color = (1.0, 0.62, 0.25); dial.shadow_soft_size = 0.05
dl = bpy.data.objects.new("Radio Dial Glow", dial); sc.collection.objects.link(dl)
dl.location = RP + Vector((0.0, -0.22, 0.05))
dial.energy = 0.0; dial.keyframe_insert("energy", frame=a)
dial.energy = 9.0; dial.keyframe_insert("energy", frame=a + 10)
K.cam_keys(cam, [(a, RP + Vector((0.35, -0.85, 0.12)), RP + Vector((0, 0, 0.02)), 50, 0.9, 3),
                 (b, RP + Vector((0.12, -0.55, 0.06)), RP + Vector((0, 0, 0.02)), 50, 0.58, -2)])

# tame the lamp's reflection on the glossy folder/desk (milky highlight in O2)
lamp = ob["Lamp Light"].data
try:
    lamp.specular_factor = 0.3
except AttributeError:
    pass

# fan always turning
fb = ob["Ceiling Fan"]
fb.rotation_euler.z = 0.0; fb.keyframe_insert("rotation_euler", index=2, frame=FIRST)
fb.rotation_euler.z = math.radians(110 * (LAST - FIRST) / 30.0); fb.keyframe_insert("rotation_euler", index=2, frame=LAST)
import zd_compat as zc
for fc in zc.fcurves(fb):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

sc.frame_start, sc.frame_end = 1, LAST
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 2560, 100
sc.eevee.taa_render_samples = 24
sc["render_ranges"] = ",".join("%d-%d" % (a, b) for k, (a, b) in sorted(R.items(), key=lambda kv: kv[1][0]))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "out/office_shot.blend"))
print("OFFICE SHOTS", sc["render_ranges"])
if "--stills" in sys.argv:
    d = os.path.join(HERE, "out/office_shots_check"); os.makedirs(d, exist_ok=True)
    sc.render.resolution_percentage = 40
    sc.render.image_settings.file_format = "JPEG"
    for k, (a, b) in sorted(R.items(), key=lambda kv: kv[1][0]):
        for fr in (a + 2, (a + b) // 2, b - 1):
            sc.frame_set(fr)
            sc.render.filepath = "%s/%s_%04d.jpg" % (d, k, fr)
            bpy.ops.render.render(write_still=True)
    print("OFFICE STILLS DONE")
