"""Self-test for the zackd-3d-shorts script library.

Run it first on any new Blender version, before trusting the library on a real shot:

    blender -b --factory-startup --python selftest.py
    blender -b --factory-startup --python selftest.py -- --no-render      skip the render and video checks

It builds throwaway scenes, exercises every public function, renders a few small frames, and prints one line per
check. Exit code 0 means every check passed. Nothing is written outside a temporary folder, which is removed.

Several checks are regressions for defects found while building the skill:
  - parent_keep_transform once read a stale matrix and threw away a rotation set a line earlier
  - smoke(bake=True) on an unsaved file once left a stray domain behind
  - an X mark on a turned arrow once stood edge-on to the camera
"""
import math
import os
import shutil
import sys
import tempfile
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector

import zd_compat as zc
import scene_setup
import animation_helpers as ah
import create_camera as cc
import lighting_setup as ls
import material_setup as ms
import graphics as gx
import simulation as sim
import compositing as comp
import render_setup as rs

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RENDER = "--no-render" not in ARGS
OUT = tempfile.mkdtemp(prefix="zd_selftest_")
results = []


def check(label, fn, expect=None):
    """Run fn. Pass when it returns without raising and, if expect is given, expect(value) is true."""
    try:
        value = fn()
        ok = True if expect is None else bool(expect(value))
        results.append((ok, label))
        print("%s %-52s %s" % ("PASS" if ok else "FAIL", label, str(value)[:110]))
    except Exception as e:
        results.append((False, label))
        print("FAIL %-52s %s: %s" % (label, type(e).__name__, str(e)[:160]))
        traceback.print_exc(limit=2)


def raises_zd(fn):
    try:
        fn()
    except zc.ZDError:
        return True
    return False


def near(a, b, tol=1e-3):
    return abs(a - b) <= tol


print("zackd-3d-shorts selftest on Blender %s" % bpy.app.version_string)
sc = zc.new_file()

# ---------------------------------------------------------------- compat and scene
check("hex colour converts sRGB to linear", lambda: zc.hex_rgba("#E7280F"),
      lambda v: near(v[0], 0.7991) and near(v[1], 0.0212) and near(v[2], 0.0048))
check("bad hex is refused", lambda: raises_zd(lambda: zc.hex_rgba("#12")), bool)
check("preset T1_EEVEE applies", lambda: scene_setup.setup_shot("T1_EEVEE", 289, out_dir=os.path.join(OUT, "t1")),
      lambda s: s.render.fps == 24 and s.frame_end == 289 and s.eevee.taa_render_samples == 100
      and near(s.render.motion_blur_shutter, 0.2) and not s.render.use_border
      and (s.render.resolution_x, s.render.resolution_y) == (1080, 1920))
check("preset T2_CYCLES applies", lambda: scene_setup.setup_shot("T2_CYCLES", 180, out_dir=scene_setup.shot_folder(OUT, 1)),
      lambda s: s.render.engine == "CYCLES" and s.render.fps == 30 and s.cycles.samples == 256
      and near(s.cycles.adaptive_threshold, 0.1) and s.cycles.use_denoising
      and s.render.image_settings.file_format == "PNG" and s.render.filepath.rstrip("/\\").endswith("scene 1"))
check("unknown preset is refused", lambda: raises_zd(lambda: scene_setup.setup_shot("NOPE")), bool)

# ---------------------------------------------------------------- animation helpers
mover = zc.new_empty("mover")
ah.key_transform(mover, 1, location=(0, 0, 0))
ah.key_transform(mover, 180, location=(0, 108.1, 0))
check("fcurves are reachable on this version", lambda: len(zc.fcurves(mover)), lambda n: n == 3)
check("Vector handles give even speed", lambda: (ah.set_handles(mover, "VECTOR"), sc.frame_set(90), mover.location.y)[2],
      lambda y: near(y, 53.75, 0.05))
bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.1)
wheel = bpy.context.object
check("wheel spins the angle asked for", lambda: (ah.spin_wheel(wheel, 1, 180, 2071), sc.frame_set(180),
                                                 math.degrees(wheel.rotation_euler.x))[2], lambda d: near(d, 2071, 0.5))
check("true rolling angle arithmetic", lambda: ah.wheel_degrees(108.1, 0.3), lambda d: near(d, 20645.6, 0.5))
check("shift_keys moves a clip", lambda: (ah.shift_keys(mover, 100), ah.key_frames_of(mover))[1], lambda f: f == [101, 280])
check("delete_keys clears a window", lambda: (ah.delete_keys(mover, frame_min=250), ah.key_frames_of(mover))[1], lambda f: f == [101])
bpy.ops.mesh.primitive_plane_add()
vis_parent = bpy.context.object
bpy.ops.mesh.primitive_cube_add(size=0.2)
vis_child = bpy.context.object
ah.parent_keep_transform(vis_child, vis_parent)


def _vis_until():
    ah.visibility_keys(vis_parent, [(None, 57)])
    out = []
    for f in (57, 58):
        sc.frame_set(f)
        out.append((vis_parent.hide_render, vis_child.hide_render, vis_parent.hide_viewport))
    return out


check("visibility: shown to 57, hidden from 58, child too", _vis_until,
      lambda v: v == [(False, False, False), (True, True, True)])


def _vis_window():
    bpy.ops.mesh.primitive_plane_add()
    o = bpy.context.object
    ah.visibility_keys(o, [(208, 237)])
    out = []
    for f in (207, 208, 237, 238):
        sc.frame_set(f)
        out.append(o.hide_render)
    return out


check("visibility: shown only 208 to 237", _vis_window, lambda v: v == [True, False, False, True])


def _stale_matrix_regression():
    parent = zc.new_empty("p", (1, 2, 0))
    child = zc.new_empty("c", (0, 0, 0.4))
    child.rotation_euler = (0, math.radians(90), 0)          # set, with no update before parenting
    ah.parent_keep_transform(child, parent)
    bpy.context.view_layer.update()
    return child.matrix_world.to_3x3() @ Vector((1, 0, 0))


check("parenting keeps a rotation set just before (regression)", _stale_matrix_regression,
      lambda x: near(x.z, -1.0, 1e-3) and near(x.x, 0.0, 1e-3))


def _child_of():
    arm = bpy.data.armatures.new("A")
    ao = bpy.data.objects.new("Armature", arm)
    zc.link_object(ao)
    zc.set_active(ao)
    bpy.ops.object.mode_set(mode="EDIT")
    b = arm.edit_bones.new("mixamorig:LeftHand")
    b.head, b.tail = (1, 0, 1), (1.2, 0, 1)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.mesh.primitive_cube_add(size=0.2, location=(1.3, 0.1, 1.0))
    prop = bpy.context.object
    bpy.context.view_layer.update()
    before = prop.matrix_world.translation.copy()
    ah.child_of_bone(prop, ao, "mixamorig:LeftHand")
    bpy.context.view_layer.update()
    after = prop.matrix_world.translation.copy()
    ao.pose.bones["mixamorig:LeftHand"].location = (0, 0.5, 0)
    bpy.context.view_layer.update()
    moved = prop.matrix_world.translation.copy()
    return (before - after).length, (moved - after).length


check("Child Of: prop stays put, then follows the bone", _child_of, lambda v: v[0] < 1e-4 and v[1] > 0.1)
check("Child Of with a wrong bone name is refused", lambda: raises_zd(lambda: ah.child_of_bone(mover, "Armature", "NoSuchBone")), bool)


def _shape():
    bpy.ops.mesh.primitive_cube_add()
    c = bpy.context.object
    ah.key_shape(c, "eyebrows", [(15, 0.0), (40, 1.0)])
    sc.frame_set(40)
    return c.data.shape_keys.key_blocks["eyebrows"].value, ah.key_frames_of(c.data.shape_keys)


check("shape key keyed 0 to 1", _shape, lambda v: near(v[0], 1.0) and v[1] == [15, 40])

# ---------------------------------------------------------------- camera
cam = cc.add_camera(lens=25, location=(0, -6, 5), look_at=(0, 0, 0.5))
check("camera lens, active camera, dolly keys",
      lambda: (cc.dolly_keys(cam, [(1, (0, -6, 5)), (25, (0, -8, 7)), (54, (2, -7, 0.6))], look_at=(0, 0, 0.5)),
               cam.data.lens, sc.camera is cam, ah.key_frames_of(cam))[1:],
      lambda v: near(v[0], 25) and v[1] and v[2] == [1, 25, 54])
check("frame width at 5 m with a 25 mm lens", lambda: cc.frame_width_at(cam, 5.0), lambda w: near(w, 4.05, 0.02))
check("depth of field on an Empty at f/1.6", lambda: cc.focus_on(cam, zc.new_empty("focus"), 1.6),
      lambda d: d.use_dof and near(d.aperture_fstop, 1.6) and d.focus_object.name == "focus")
check("Track To with keyed influence", lambda: (cc.track_to(cam, mover, [(30, 1.0), (40, 0.0)]),
                                               len(zc.find_fcurves(cam, 'constraints["Track To"].influence')))[1], lambda n: n == 1)


def _shake():
    n = cc.add_shake(cam, 0.02, 10)
    xs = []
    for f in (10, 11, 12):
        sc.frame_set(f)
        xs.append(round(cam.location.x, 5))
    return n, len(set(xs))


check("shake substitute wobbles the camera", _shake, lambda v: v[0] == 6 and v[1] > 1)

# ---------------------------------------------------------------- lights
check("recipe: flat bright", lambda: ls.recipe_flat_bright(),
      lambda d: near(d["sun"].data.energy, 9.07) and near(math.degrees(d["sun"].data.angle), 10.3, 0.01)
      and near(d["world"].node_tree.nodes["Background"].inputs["Strength"].default_value, 11.3))
check("recipe: interior", lambda: ls.recipe_interior(),
      lambda d: near(d["key"].data.energy, 50) and near(d["warm"].data.color[1], 0.497, 0.01))
check("recipe: outdoor warm, fills parented", lambda: ls.recipe_outdoor_warm(fill_parent=mover),
      lambda d: near(d["sun"].data.energy, 0.6) and near(d["point"].data.shadow_soft_size, 0.58) and d["area"].parent is mover)
check("missing HDRI is refused", lambda: raises_zd(lambda: ls.hdri_world("/no/such/file.exr")), bool)

# ---------------------------------------------------------------- materials
bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=1.0, vertices=32, location=(4, 0, 0.5))
leg = bpy.context.object
zc.set_active(leg)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.subdivide(number_cuts=8)
bpy.ops.object.mode_set(mode="OBJECT")
skin = ms.principled("Skin", "#C68E6E", roughness=0.6)
ms.assign(leg, skin)
check("vertex mask painted red on blue", lambda: ms.paint_vertex_mask(leg, lambda co: co.z < -0.1),
      lambda a: a.name == "Attribute" and a.domain == "CORNER" and 0 < sum(1 for d in a.data if d.color[0] > 0.5) < len(a.data))
e1 = zc.new_empty("frost", (4, 0, 0.0))
e1.rotation_euler = (0, math.radians(90), 0)
e2 = zc.new_empty("black", (4, 0, -0.6))


def _layered():
    m = ms.layered_effect_material(leg, [dict(driver=e1, lo=0.458, hi=0.815, shader="frost", masked=True),
                                         dict(driver=e2, lo=0.611, hi=0.716, shader="black", masked=True, noise=False)])
    nt = m.node_tree
    mixes = [n for n in nt.nodes if n.bl_idname == "ShaderNodeMixShader"]
    unlinked = [s for n in mixes for s in n.inputs if not s.links]
    ramps = sorted((round(n.color_ramp.elements[0].position, 3), round(n.color_ramp.elements[1].position, 3))
                   for n in nt.nodes if n.bl_idname == "ShaderNodeValToRGB" and n.color_ramp.interpolation == "EASE")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    return len(mixes), len(unlinked), ramps, bool(out.inputs["Surface"].links)


check("layered effect graph is fully wired", _layered,
      lambda v: v[0] == 4 and v[1] == 0 and v[2] == [(0.458, 0.815), (0.611, 0.716)] and v[3])


def _gradient_varies():
    bpy.context.view_layer.update()
    inv = e1.matrix_world.inverted()
    return (inv @ Vector((4, 0, -0.5))).x, (inv @ Vector((4, 0, 0.9))).x


check("wipe gradient differs along the limb", _gradient_varies, lambda v: v[0] > v[1] + 1.0)
check("layering without a mask attribute is refused",
      lambda: (bpy.ops.mesh.primitive_cube_add(location=(6, 0, 0)), ms.assign(bpy.context.object, ms.principled("x")),
               raises_zd(lambda: ms.layered_effect_material(bpy.context.object, [dict(driver=e1, masked=True)])))[2], bool)
check("Roughness link cut and value set", lambda: (ms.unlink_roughness(skin, 0.553),
                                                   [n.inputs["Roughness"].default_value for n in skin.node_tree.nodes
                                                    if n.type == "BSDF_PRINCIPLED"]),
      lambda v: v[0] >= 1 and all(near(x, 0.553) for x in v[1]))
check("arrow materials", lambda: ms.arrow_materials(),
      lambda v: near(v[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value, 2.7)
      and near(v[1].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value, 0.229))


def _water():
    bpy.ops.mesh.primitive_circle_add(radius=1, fill_type="NGON", location=(8, 0, 0))
    d = bpy.context.object
    m = ms.water_surface(d)
    p = m.node_tree.nodes["Principled BSDF"]
    return p.inputs["Alpha"].default_value, [x.type for x in d.modifiers], d.modifiers["Displace"].strength


check("water material and modifiers", _water, lambda v: near(v[0], 0.636) and v[1] == ["SUBSURF", "DISPLACE"] and near(v[2], -0.3))
check("rough wall: Subdivision above Displace",
      lambda: (bpy.ops.mesh.primitive_plane_add(size=4, location=(12, 0, 0)), ms.rough_wall(bpy.context.object))[1],
      lambda o: [m.type for m in o.modifiers] == ["SUBSURF", "DISPLACE"] and o.modifiers[0].render_levels == 2)
check("fog box volume", lambda: ms.fog_box(density=0.02),
      lambda b: near(b.data.materials[0].node_tree.nodes["Principled Volume"].inputs["Density"].default_value, 0.02))
check("wireframe blind", lambda: (bpy.ops.mesh.primitive_plane_add(location=(16, 0, 0)), ms.window_blind(bpy.context.object))[1],
      lambda m: near(m.thickness, 0.02))

# ---------------------------------------------------------------- graphics
arrow = gx.make_arrow("Arrow A", location=(0, -1.5, 0.02), rotation_z_deg=90)
check("arrow mesh, thickness, scale, material",
      # thickness is measured on the mesh itself: object dimensions are stale until the next view-layer update
      lambda: (len(arrow.data.vertices), max(v.co.z for v in arrow.data.vertices) - min(v.co.z for v in arrow.data.vertices),
               arrow.scale.x, arrow.data.materials[0].name),
      lambda v: v[0] == 14 and near(v[1], 0.045638, 1e-5) and near(v[2], 0.292) and v[3] == "ZD Arrow Glow")
xmark = gx.add_x_mark(arrow)


def _x_faces_camera():
    bpy.context.view_layer.update()
    return xmark.matrix_world.to_3x3() @ Vector((0, 0, 1))        # the text's face normal


check("X mark faces -Y on a turned arrow (regression)", _x_faces_camera,
      lambda n: near(n.normalized().y, -1.0, 1e-3))
check("arrow slides and its X follows visibility",
      lambda: (gx.slide(arrow, 0, 44, (0, -2.5, 0.02), (0, -1.5, 0.02), 49, 56, (0, -6, 0.02)), gx.show_only(arrow, [(None, 57)]),
               ah.key_frames_of(arrow), ah.key_frames_of(xmark))[2:],
      lambda v: v[0] == [0, 44, 49, 56, 57, 58] and v[1] == [57, 58])
check("dark arrow uses the dark material", lambda: gx.make_arrow("Arrow N", glow=False).data.materials[0].name,
      lambda n: n == "ZD Arrow Dark")
check("impossible arrow proportions are refused", lambda: raises_zd(lambda: gx.make_arrow("bad", length=1, head_length=2)), bool)

# ---------------------------------------------------------------- simulation


def _cloth(order):
    s = zc.new_file()
    scene_setup.setup_shot("T1_EEVEE", 45)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(0, 0, 0.5))
    col = sim.add_collider(bpy.context.object)
    towel = sim.cloth_towel(location=(0, 0, 1.2), size=(1.2, 0.8), cuts=14, sim_start=5, sim_end=45)
    if order == "finish_first":
        sim.finish_cloth(towel)
        sim.bake_all(s)
    else:
        sim.bake_all(s)
        sim.finish_cloth(towel)
    m = towel.modifiers["Cloth"]
    s.frame_set(45)
    ev = towel.evaluated_get(bpy.context.evaluated_depsgraph_get())
    zs = [(ev.matrix_world @ v.co).z for v in ev.data.vertices]
    return dict(friction=col.cloth_friction, quality=m.collision_settings.collision_quality,
                dist=m.collision_settings.distance_min, baked=m.point_cache.is_baked, outdated=m.point_cache.is_outdated,
                z_min=min(zs), z_max=max(zs), stack=[x.type for x in towel.modifiers],
                cache_msgs=[lvl for lvl, msg in rs.preflight(s) if "cache" in msg])


def _draped(v):
    return (v["baked"] and near(v["friction"], 80) and v["quality"] == 5 and near(v["dist"], 0.001, 1e-5)
            and v["stack"] == ["CLOTH", "SUBSURF"] and 0.2 < v["z_min"] < 0.6 and 0.8 < v["z_max"] < 0.95)


check("cloth: finish then bake drapes, cache clean", lambda: _cloth("finish_first"),
      lambda v: _draped(v) and not v["outdated"] and v["cache_msgs"] == [])
check("cloth: bake then finish drapes, cache only warned", lambda: _cloth("bake_first"),
      lambda v: _draped(v) and v["cache_msgs"] in ([], ["WARN"]))
check("collider on an armature is refused",
      lambda: raises_zd(lambda: sim.add_collider(bpy.data.objects.new("rig", bpy.data.armatures.new("a")))), bool)


def _smoke():
    bpy.ops.mesh.primitive_circle_add(radius=0.3, fill_type="NGON", location=(3, 0, 0))
    dom = sim.smoke(bpy.context.object)
    d = dom.modifiers["Fluid"].domain_settings
    return (d.domain_type, d.resolution_max, d.cache_type, d.use_dissolve_smoke, d.dissolve_speed, d.use_dissolve_smoke_log,
            dom.data.materials[0].node_tree.nodes["Principled Volume"].inputs["Density"].default_value)


check("smoke domain as read in the tutorial", _smoke, lambda v: v[:6] == ("GAS", 32, "REPLAY", True, 3, True) and near(v[6], 20))


def _smoke_refused_cleanly():
    bpy.ops.mesh.primitive_plane_add(location=(6, 0, 0))
    emitter = bpy.context.object
    n = len(bpy.data.objects)
    refused = raises_zd(lambda: sim.smoke(emitter, bake=True))
    return refused, len(bpy.data.objects) - n, len(emitter.modifiers)


check("smoke bake on an unsaved file leaves nothing behind (regression)", _smoke_refused_cleanly, lambda v: v == (True, 0, 0))

# ---------------------------------------------------------------- compositor, checks, render
sc = bpy.context.scene


def _comp():
    nt = comp.glow_and_lens(sc)
    if hasattr(sc, "compositing_node_group"):
        g, l = nt.nodes["Glare"], nt.nodes["Lens Distortion"]
        return (g.inputs["Type"].default_value, g.inputs["Threshold"].default_value, round(l.inputs["Distortion"].default_value, 3),
                round(l.inputs["Dispersion"].default_value, 3), l.inputs["Fit"].default_value, sc.compositing_node_group is nt)
    g, l = nt.nodes["Glare"], nt.nodes["Lens Distortion"]
    return (g.glare_type, g.threshold, round(l.inputs["Distortion"].default_value, 3), round(l.inputs["Dispersion"].default_value, 3),
            l.use_fit, True)


check("compositor: Glare then Lens Distortion", _comp,
      lambda v: v[0] in ("Fog Glow", "FOG_GLOW") and near(v[1], 1.0) and v[2] == 0.03 and v[3] == 0.03 and v[4] and v[5])

cam2 = cc.add_camera(lens=25, location=(0, -6, 3), look_at=(0, 0, 0.5))
ls.recipe_flat_bright()
bpy.ops.mesh.primitive_plane_add(size=30)
ms.assign(bpy.context.object, ms.principled("floor", "#2F62D6", roughness=0.826))
seq = os.path.join(OUT, "seq")
scene_setup.set_png_output(sc, seq)
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 1))
ghost = bpy.context.object
ghost.name = "Ghost"
ghost.hide_viewport = True
sc.render.use_border = True
check("preflight reports Render Region and a hidden renderable",
      lambda: [msg for lvl, msg in rs.preflight(sc)],
      lambda msgs: any("Render Region" in m for m in msgs) and any("Ghost" in m for m in msgs))
sc.render.use_border = False
ghost.hide_render = True
check("preflight has no errors once fixed", lambda: [lvl for lvl, msg in rs.preflight(sc)], lambda lv: "ERROR" not in lv)

if RENDER:
    check("still renders and leaves the sequence path alone",
          lambda: (rs.render_still(30, os.path.join(OUT, "still.png"), sc, percentage=25), sc.render.filepath),
          lambda v: os.path.getsize(v[0]) > 5000 and v[1].rstrip("/\\").endswith("seq"))
    sc.frame_start, sc.frame_end = 28, 31
    check("animation renders four frames", lambda: (rs.render_animation(sc, force=True, percentage=25),
                                                    len([f for f in os.listdir(seq) if f.endswith(".png")]))[1], lambda n: n == 4)
    check("sequence to mp4 (ffmpeg, or the sequencer when ffmpeg is absent)",
          lambda: os.path.getsize(rs.sequence_to_mp4(seq, os.path.join(OUT, "a.mp4"), 24)), lambda n: n > 1000)
    check("sequence to mp4 through the Video Sequencer",
          lambda: os.path.getsize(rs.sequence_to_mp4_vse(seq, os.path.join(OUT, "b.mp4"), 24)), lambda n: n > 1000)
check("mp4 from an empty folder is refused",
      lambda: (os.makedirs(os.path.join(OUT, "empty"), exist_ok=True),
               raises_zd(lambda: rs.sequence_to_mp4(os.path.join(OUT, "empty"), os.path.join(OUT, "x.mp4"))))[1], bool)

# ---------------------------------------------------------------- summary
shutil.rmtree(OUT, ignore_errors=True)
passed = sum(1 for ok, _ in results if ok)
failed = [label for ok, label in results if not ok]
print("SELFTEST %d passed, %d failed of %d on Blender %s" % (passed, len(failed), len(results), bpy.app.version_string))
for label in failed:
    print("  failed: " + label)
if failed:
    sys.exit(1)
