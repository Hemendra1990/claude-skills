"""Self-test for world_kit.py (the Lingaraj world kit). Self-contained: it writes its own tiny texture and sky.

    blender -b --factory-startup --python kit_selftest.py
    blender -b --factory-startup --python kit_selftest.py -- --no-render

One line per check; exit code 0 means every check passed. Temporary files are removed.
"""
import math
import os
import shutil
import sys
import tempfile
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bmesh
from mathutils import Vector

import zd_compat as zc
import world_kit as wk

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RENDER = "--no-render" not in ARGS
OUT = tempfile.mkdtemp(prefix="wk_selftest_")
RESULTS = []


def check(name, fn):
    try:
        msg = fn()
        RESULTS.append((True, name, msg or ""))
    except Exception as e:                                   # noqa: BLE001 - report every failure and go on
        RESULTS.append((False, name, "%s: %s" % (type(e).__name__, e)))
        traceback.print_exc()


def fake_assets():
    """tex/kit_test_{diff,rough}.jpg and hdri/kit_sky.hdr, made in Blender."""
    os.makedirs(os.path.join(OUT, "tex"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "hdri"), exist_ok=True)
    for kind, fmt, ext, sub in (("diff", "JPEG", "jpg", "tex"), ("rough", "JPEG", "jpg", "tex")):
        im = bpy.data.images.new("kit_%s" % kind, 64, 64)
        px = []
        for y in range(64):
            for x in range(64):
                v = 0.3 + 0.5 * (((x // 8) + (y // 8)) % 2)
                px += [v, v * 0.8, v * 0.6, 1.0]
        im.pixels = px
        im.filepath_raw = os.path.join(OUT, sub, "kit_test_%s.%s" % (kind, ext))
        im.file_format = fmt
        im.save()
    sky = bpy.data.images.new("kit_sky", 64, 32, float_buffer=True)
    sky.pixels = [c for y in range(32) for x in range(64) for c in (0.4 + y / 64, 0.6 + y / 80, 0.95, 1.0)]
    sky.filepath_raw = os.path.join(OUT, "hdri", "kit_sky.hdr")
    sky.file_format = "HDR"
    sky.save()
    return os.path.join(OUT, "hdri", "kit_sky.hdr")


def evaluated_coords(ob, frame):
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    co = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    return co


def main():
    sc = zc.new_file()
    sc.frame_start, sc.frame_end = 1, 60
    hdr = fake_assets()
    wk.set_assets(OUT)
    st = {}

    def t_photo():
        m = wk.photo("Kit Test Stone", "kit_test", 2.0, tint="#FFE0C0", grad=(0, 10, "#806040", "#FFFFFF"), sat=1.2)
        n = sum(1 for nd in m.node_tree.nodes if nd.bl_idname == "ShaderNodeTexImage")
        assert n == 4, "expected 4 image samples (diff + rough, side + top), got %d" % n
        st["stone"] = m
        return "4 image samples, tint + gradient + hue/sat"
    check("photo material", t_photo)

    def t_ground():
        gm = wk.flat_material("Kit Test Ground", "#8E7252", 0.95)
        parts = wk.ground(gm)
        assert len(parts) == 5
        assert all(not p.visible_shadow for p in parts)
        bpy.context.view_layer.update()
        top = max((parts[0].matrix_world @ Vector(c)).z for c in parts[0].bound_box)
        far_top = max((parts[1].matrix_world @ Vector(c)).z for c in parts[1].bound_box)
        assert abs(top) < 1e-4 and abs(far_top + 0.3) < 1e-4, (top, far_top)
        st["ground"] = parts
        return "5 parts, no shadows, top at z=0, far parts at -0.3"
    check("ground box + far rectangles", t_ground)

    def t_world():
        w = wk.hdri_world(sc, hdr, strength=1.0, light=0.55, rot_z_deg=30)
        assert sc.world is w and any(n.bl_idname == "ShaderNodeMapRange" for n in w.node_tree.nodes)
        ng = wk.haze(sc, (0.47, 0.51, 0.48))
        assert sc.compositing_node_group is ng
        ng2 = wk.haze(sc, (0.47, 0.51, 0.48), mist_erode=5)
        er = [n for n in ng2.nodes if n.bl_idname == "CompositorNodeDilateErode"]
        assert er and er[0].inputs["Size"].default_value == -5, "mist_erode node missing"
        return "sky + haze group (+ mist_erode 5 px min filter)"
    check("hdri world + haze", t_world)

    def t_bunting():
        ob = wk.bunting(None, (0, 0, 4), (6, 0, 4), seed=3)
        a = evaluated_coords(ob, 1)
        moved = max(max((p - q).length for p, q in zip(a, evaluated_coords(ob, b))) for b in (4, 7, 13, 19, 25, 31))
        assert moved > 0.06, "bunting tips move only %.3f m (a shimmer, not wind)" % moved
        return "tips swing up to %.3f m within 30 frames" % moved
    check("bunting waves", t_bunting)

    def t_flag():
        bm = bmesh.new()
        L, Hh, nx, ny = 3.0, 0.8, 12, 3
        vs = [[bm.verts.new((L * i / nx, 0.0, Hh * j / ny)) for j in range(ny + 1)] for i in range(nx + 1)]
        for i in range(nx):
            for j in range(ny):
                bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
        me = bpy.data.meshes.new("kit flag")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(wk.flat_material("Kit Test Red", "#E8231A"))
        ob = bpy.data.objects.new("Kit Test Flag", me)
        zc.link_object(ob)
        ob.location = (0, 5, 10)
        wk.wave_flag(ob, L, index=0)
        a, b = evaluated_coords(ob, 1), evaluated_coords(ob, 15)
        tip = max(range(len(a)), key=lambda k: (a[k] - Vector((0, 5, a[k].z))).length)
        pole = [k for k in range(len(a)) if (a[k] - Vector((0, 5, a[k].z))).length < 1e-3]
        dz_tip = abs(a[tip].z - b[tip].z)
        sc.frame_set(15)
        rz = ob.rotation_euler.z
        assert dz_tip > 0.05, "tip moved only %.3f m in z (in-plane ripple)" % dz_tip
        assert abs(rz) > 0.01, "sway driver gave %.3f rad" % rz
        assert pole, "no vertex at the pole"
        return "tip ripple %.2f m, sway %.2f rad at frame 15" % (dz_tip, rz)
    check("flag wave (in-plane + sway)", t_flag)

    def t_recolour():
        col = bpy.data.collections.new("Kit Extras")
        sc.collection.children.link(col)
        m = wk.flat_material("Test sari", "#C02040")
        b = wk.box("Kit Extra", (0.5, 0.3, 1.7), (3, 3, 0), m, col)
        n = wk.recolour(col, 0.3)
        new = b.material_slots[0].material
        assert n == 1 and new is not m and "hue30" in new.name, (n, new.name)
        assert any(nd.bl_idname == "ShaderNodeHueSaturation" for nd in new.node_tree.nodes)
        assert m.users >= 0 and not any(nd.bl_idname == "ShaderNodeHueSaturation" for nd in m.node_tree.nodes)
        return "copy %s, original untouched" % new.name
    check("recolour extras", t_recolour)

    def t_camera():
        calm = [(1, (0, -20, 3), (0, 0, 2)), (30, (10, -18, 3), (0, 0, 2)), (60, (20, -10, 3), (0, 0, 2))]
        cam, tgt = wk.camera_path(calm)
        rep = wk.camera_report(cam, 1, 60)
        assert rep == {"sky": [], "whip": []}, rep
        st["cam"] = cam
        bad = [(1, (0, 0, 3), (0, 10, 3)), (10, (0, 0, 3), (0, 2, 30)), (20, (0, 0, 3), (0, 10, 3)),
               (24, (0, 0, 3), (0, -10, 3)), (60, (0, 0, 3), (0, -10, 3))]
        cam2, _ = wk.camera_path(bad, name="Bad Cam")
        rep2 = wk.camera_report(cam2, 1, 60)
        assert rep2["sky"] and rep2["whip"], rep2
        sc.camera = cam
        return "calm path clean; bad path sky %s whip %s" % (rep2["sky"], rep2["whip"])
    check("camera path + report (sky swing, whip)", t_camera)

    def t_clear():
        cam = st["cam"]
        shrine = wk.box("Kit Small Shrine", (1.0, 1.0, 4.0), (10, -18, 1), None)
        hid, blk = wk.clear_camera_path(cam, 1, 60, [shrine], hide=lambda r: r.name.startswith("Kit Small"))
        assert hid == ["Kit Small Shrine"] and shrine.hide_render, (hid, blk)
        wall = wk.box("Kit Wall", (2.0, 1.0, 6.0), (20, -10, 0), None)
        hid2, blk2 = wk.clear_camera_path(cam, 1, 60, [wall])
        assert not hid2 and blk2 and blk2[0][0] == "Kit Wall", (hid2, blk2)
        return "hid %s, blocker %s" % (hid, blk2[0])
    check("clear camera path", t_clear)

    def t_hide():
        cam = st["cam"]
        actor = wk.box("Kit Actor", (0.5, 0.5, 1.8), (0, -200, 0), None)   # behind the camera until frame 20
        actor.keyframe_insert("location", frame=1)
        actor.keyframe_insert("location", frame=20)
        actor.location = (0, 0, 0)
        actor.keyframe_insert("location", frame=21)
        for fc in zc.fcurves(actor):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
        skipped = wk.hide_offscreen(sc, cam, [{"root": actor, "objs": [actor]}], 1, 60, pad=2)
        sc.frame_set(5)
        h5 = actor.hide_render
        sc.frame_set(40)
        h40 = actor.hide_render
        assert h5 and not h40, (h5, h40)
        return "%d frames skipped; hidden at 5, shown at 40" % skipped
    check("hide off-screen actors", t_hide)

    def t_clip():
        cam = st["cam"]
        sc.camera = cam
        for f in (1, 10):                                     # the first 10 frames 150 m up
            cam.location = (0, -20, 150)
            cam.keyframe_insert("location", frame=f)
        vals = wk.aerial_clip(sc, 10)
        sc.frame_set(5)
        c5 = cam.data.clip_start
        sc.frame_set(11)
        c11 = cam.data.clip_start
        assert c5 > 1.0 and abs(c11 - 0.05) < 1e-6, (c5, c11)
        return "clip %.2f m at frame 5 (nearest %.0f m), 0.05 m from frame 11" % (c5, vals[4][1])
    check("aerial near clip", t_clip)

    def t_render():
        wk.render_2k(sc, os.path.join(OUT, "frames", "####"))
        assert sc.render.resolution_x == 1440 and not sc.render.use_motion_blur and sc.render.use_placeholder
        if not RENDER:
            return "settings only (--no-render)"
        floor = wk.box("Kit Stone Block", (4, 4, 3), (0, 0, 0), st["stone"])
        sun = bpy.data.objects.new("Kit Sun", bpy.data.lights.new("Kit Sun", "SUN"))
        zc.link_object(sun)
        sun.rotation_euler = (math.radians(50), 0, math.radians(30))
        sc.render.resolution_percentage = 10
        sc.eevee.taa_render_samples = 4
        sc.frame_set(30)
        sc.render.filepath = os.path.join(OUT, "still.png")
        bpy.ops.render.render(write_still=True)
        assert os.path.getsize(os.path.join(OUT, "still.png")) > 1000
        return "rendered a 144x256 still with photo, sky, haze, ground"
    check("render settings + still", t_render)

    def t_pack():
        dst = os.path.join(OUT, "packed.blend")
        packed, left = wk.pack_for_colab(dst)
        assert os.path.isfile(dst) and packed >= 2 and not left, (packed, left)
        return "%d images packed, %.1f MB" % (packed, os.path.getsize(dst) / 1e6)
    check("pack for Colab", t_pack)

    def t_foliage():
        # tree = bark cylinder (mat "Bark") + 60 loose leaf quads (mat "Leaf", image alpha + a group with Translucency)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.3, radius2=0.2, depth=4.0)
        nb = len(bm.faces)
        for j in range(60):
            a = j * 2.4; r = 1.0 + (j % 7) * 0.2
            c = Vector((r * math.cos(a), r * math.sin(a), 2.0 + (j % 5) * 0.3))
            vs = [bm.verts.new(c + Vector(d) * 0.1) for d in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))]
            f = bm.faces.new(vs); f.material_index = 1
        me = bpy.data.meshes.new("selftest_tree"); bm.to_mesh(me); bm.free()
        tree = bpy.data.objects.new("selftest_tree", me); bpy.context.scene.collection.objects.link(tree)
        bark = wk.flat_material("Bark test", "#6B4E37")
        leaf = bpy.data.materials.new("Leaf test"); leaf.use_nodes = True
        nt = leaf.node_tree; p = nt.nodes["Principled BSDF"]
        img = nt.nodes.new("ShaderNodeTexImage"); img.image = bpy.data.images.new("selftest_leaf", 8, 8, alpha=True)
        nt.links.new(img.outputs["Color"], p.inputs["Base Color"]); nt.links.new(img.outputs["Alpha"], p.inputs["Alpha"])
        grp = bpy.data.node_groups.new("selftest_canopy", "ShaderNodeTree")
        grp.interface.new_socket("Translucency", in_out="INPUT", socket_type="NodeSocketColor")
        gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = grp
        nt.links.new(img.outputs["Color"], gn.inputs["Translucency"])
        me.materials.append(bark); me.materials.append(leaf)
        lod = wk.leaf_lod(tree, bark_ratio=0.2, keep=0.34, grow=1.7, seed=3)
        leaf_f = [f for f in lod.polygons if f.material_index == 1]
        bark_f = [f for f in lod.polygons if f.material_index == 0]
        assert 8 <= len(leaf_f) <= 35, "kept %d of 60 leaf cards" % len(leaf_f)
        areas = sorted(round(f.area, 4) for f in leaf_f)
        assert abs(areas[0] - 0.04 * 1.7 ** 2) < 1e-3 and areas[0] == areas[-1], "leaf cards not whole/grown: %s" % areas[:3]
        assert 0 < len(bark_f) < nb, "bark %d -> %d faces" % (nb, len(bark_f))
        assert len(me.polygons) == nb + 60, "source mesh changed"
        assert wk.leaf_tint(leaf) is True and wk.leaf_tint(leaf) is False, "leaf_tint not once-only"
        n = wk.crisp_foliage(leaf)
        assert n == 2, "crisp_foliage changed %d inputs (want alpha + translucency)" % n
        assert p.inputs["Alpha"].links[0].from_node.operation == "GREATER_THAN"
        assert not gn.inputs["Translucency"].is_linked
        assert wk.crisp_foliage(leaf) == 0, "crisp_foliage not idempotent"
        bpy.data.objects.remove(tree, do_unlink=True)
        return "leaves %d/60 whole x1.7, bark %d->%d faces" % (len(leaf_f), nb, len(bark_f))
    check("foliage LOD + tint + crisp alpha", t_foliage)


try:
    main()
finally:
    ok = sum(1 for r in RESULTS if r[0])
    for good, name, msg in RESULTS:
        print("%s  %-40s %s" % ("PASS" if good else "FAIL", name, msg))
    print("world_kit selftest: %d/%d passed" % (ok, len(RESULTS)))
    shutil.rmtree(OUT, ignore_errors=True)
    sys.exit(0 if RESULTS and ok == len(RESULTS) else 1)
