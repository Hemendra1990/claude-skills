"""Self-test for inside_check.py: builds a small scene with four planted faults and five legal touches, runs the gate
in the same Blender process and checks it flags exactly the faults.

    Blender -b --factory-startup --python inside_check_selftest.py [-- --save /path/test.blend]
    Blender -b --factory-startup --python inside_check_selftest.py -- --bench [--save /path/bench.blend]

Faults: CH_walker (armature-skinned cylinder; only the root BONE is keyed, so only the evaluated pose moves it)
walks through SET_wall; PROP_sunk 10 cm into SET_floor; PROP_float 15 cm above it; PROP_ball wholly inside SET_crate.
Legal: PROP_clean resting exactly on SET_plinth; CH_walker_shirt (same rig, inside the body); PROP_cup bone-parented
to the rig and through the body; SET_bush (allow_touch) and SET_ghost (hide_render) in the walker's path.
--bench builds the timing scene instead: 10 skinned characters walking on a 1M-tri terrain + 200 detailed rocks
(~2M tris) and prints seconds per sampled frame.
"""
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inside_check  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = argv[argv.index("--save") + 1] if "--save" in argv else None
BENCH = "--bench" in argv


def clean():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


def mesh_obj(name, verts, faces, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    bpy.context.scene.collection.objects.link(ob)
    return ob


def box(name, size, loc):
    sx, sy, sz = (s / 2 for s in size)
    v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mesh_obj(name, v, f, loc)


def plane(name, size, z=0.0, n=1, amp=0.0):
    xs = np.linspace(-size / 2, size / 2, n + 1)
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    Z = z + amp * (np.sin(X * 0.7) * np.cos(Y * 0.5))
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    i = np.arange((n + 1) * (n + 1)).reshape(n + 1, n + 1)
    f = np.stack([i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(len(f) * 4)
    me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, len(f) * 4, 4, dtype=np.int32))
    me.update(calc_edges=True)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def cylinder(name, r, z0, z1, seg=32, rings=12, loc=(0, 0, 0)):
    v, f = [], []
    for k in range(rings + 1):
        z = z0 + (z1 - z0) * k / rings
        v += [(r * math.cos(2 * math.pi * s / seg), r * math.sin(2 * math.pi * s / seg), z) for s in range(seg)]
    for k in range(rings):
        for s in range(seg):
            a, b = k * seg + s, k * seg + (s + 1) % seg
            f.append((a, b, b + seg, a + seg))
    f.append(tuple(reversed(range(seg))))
    f.append(tuple(rings * seg + s for s in range(seg)))
    return mesh_obj(name, v, f, loc)


def sphere(name, r, loc, sub=2):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    bpy.context.scene.collection.objects.link(ob)
    return ob


def rig(name, at=(0, 0, 0)):
    arm = bpy.data.armatures.new(name + "_data")
    ob = bpy.data.objects.new(name, arm)
    ob.location = at
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    root = arm.edit_bones.new("root")
    root.head, root.tail = (0, 0, 0), (0, 0, 0.9)
    sp = arm.edit_bones.new("spine")
    sp.head, sp.tail, sp.parent = (0, 0, 0.9), (0, 0, 1.8), root
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def skin(mesh, rg):
    mesh.parent = rg
    for b in ("root", "spine"):
        mesh.vertex_groups.new(name=b)
    for vtx in mesh.data.vertices:
        w = min(1.0, max(0.0, (vtx.co.z - 0.7) / 0.4))
        mesh.vertex_groups["root"].add([vtx.index], 1 - w, "REPLACE")
        mesh.vertex_groups["spine"].add([vtx.index], w, "REPLACE")
    m = mesh.modifiers.new("Armature", "ARMATURE")
    m.object = rg


def walk(rg, f0, f1, x0, x1, y=0.0):
    pb = rg.pose.bones["root"]
    for f, x in ((f0, x0), (f1, x1)):
        pb.location = (x, 0, -y)  # bone points up: local X = world X, local Z = world -Y
        pb.keyframe_insert("location", frame=f)
    sp = rg.pose.bones["spine"]
    sp.rotation_mode = "XYZ"
    for f, a in ((f0, 0.0), ((f0 + f1) // 2, 0.15), (f1, 0.0)):
        sp.rotation_euler = (a, 0, 0)
        sp.keyframe_insert("rotation_euler", frame=f)
    act = rg.animation_data.action          # linear keys: Bezier eases, x(28) would be -0.45 instead of -0.3
    fcs = getattr(act, "fcurves", None)
    if fcs is None:                         # Blender 4.4+ layered actions
        fcs = [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def build_test():
    clean()
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, 61
    plane("SET_floor", 20.0)
    box("SET_wall", (0.2, 4, 3), (0, 0, 1.5))
    r = rig("CH_walker")
    body = cylinder("CH_walker_body", 0.3, 0.0, 1.8)
    skin(body, r)
    shirt = cylinder("CH_walker_shirt", 0.25, 0.8, 1.6)
    skin(shirt, r)
    walk(r, 1, 61, -3.0, 3.0)
    cup = box("PROP_cup", (0.12, 0.12, 0.9), (0, 0, 0))
    cup.parent, cup.parent_type, cup.parent_bone = r, "BONE", "spine"
    cup.location = (0.3, 0.0, 0.0)      # bone space, sticks through the body side
    bush = sphere("SET_bush", 0.5, (-1.5, 0, 0.5))
    bush["allow_touch"] = True
    ghost = box("SET_ghost", (0.6, 0.6, 1.0), (1.5, 0, 0.5))
    ghost.hide_render = True
    box("PROP_sunk", (0.5, 0.5, 0.5), (4, 4, 0.25 - 0.10))
    box("PROP_float", (0.5, 0.5, 0.5), (4, -4, 0.25 + 0.15))
    box("SET_crate", (1.2, 1.2, 1.2), (-4, 4, 0.6))
    sphere("PROP_ball", 0.3, (-4, 4, 0.6))
    box("SET_plinth", (1.0, 1.0, 1.0), (-4, -4, 0.5))
    box("PROP_clean", (0.5, 0.5, 0.5), (-4, -4, 1.25))


def build_bench():
    clean()
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, 120
    plane("SET_terrain", 60.0, n=707, amp=0.0)          # 707^2 quads = 1.0M tris
    rng = np.random.default_rng(3)
    for k in range(200):                                   # 200 x 5120 tris = 1.0M tris
        x, y = rng.uniform(-28, 28, 2)
        sphere(f"SET_rock_{k:03d}", float(rng.uniform(0.3, 0.9)), (x, y, 0.2), sub=4)
    for c in range(10):
        r = rig(f"CH_kid{c}")
        body = cylinder(f"CH_kid{c}_body", 0.3, 0.0, 1.6, seg=96, rings=96)   # ~18k tris
        skin(body, r)
        y = -20 + 4.4 * c
        walk(r, 1, 120, -20.0, 20.0, y=y)


if BENCH:
    build_bench()
    if SAVE:
        bpy.ops.wm.save_as_mainfile(filepath=SAVE)
    rep = inside_check.run(["--frames", "1-120", "--step", "12", "--movers", "CH_*", "--quiet"])
    print(f"BENCH: {rep['seconds_per_frame']} s per sampled frame")
    sys.exit(0)

build_test()
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
rep = inside_check.run(["--frames", "1-61", "--step", "3", "--movers", "CH_*,PROP_*"])
got = {(s["mover"], s["other"], s["kind"]) for s in rep["summary"]}
want = [("CH_walker_body", "SET_wall", "intersect"), ("PROP_sunk", "SET_floor", "intersect"),
        ("PROP_float", "SET_floor", "float"), ("PROP_ball", "SET_crate", "inside")]
bad = [g for g in got if any(n in g[0] + g[1] for n in ("PROP_clean", "SET_plinth", "SET_bush", "SET_ghost"))
       or {g[0], g[1]} <= {"CH_walker_body", "CH_walker_shirt", "PROP_cup", "CH_walker"}]
ok = True
for w in want:
    hit = w in got
    ok &= hit
    print(f"  {'ok  ' if hit else 'MISS'} flagged {w}")
d = {(s["mover"], s["kind"]): s["max_depth"] for s in rep["summary"]}
for key, lo, hi in ((("PROP_sunk", "intersect"), 0.09, 0.11), (("PROP_float", "float"), 0.14, 0.16)):
    v = d.get(key, -1)
    good = lo <= v <= hi
    ok &= good
    print(f"  {'ok  ' if good else 'BAD '} depth {key[0]} {v} (expect {lo}-{hi})")
walls = [s for s in rep["summary"] if s["other"] == "SET_wall"]
fr = sorted({f for s in walls for f in s["frames"]})
good = fr == [28, 31, 34]
ok &= good
print(f"  {'ok  ' if good else 'BAD '} wall frames {fr} (expect [28, 31, 34]: pose-only walk, x -0.3..0.3)")
for b in bad:
    print(f"  FALSE flag {b}")
ok &= not bad
print(f"  {'ok  ' if not bad else 'BAD '} clean pair / same rig / bone child / allow_touch / hidden not flagged")
print("SELFTEST:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
