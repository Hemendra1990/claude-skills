"""Bake crowd meshes from the approved-cast sculptors: each of 5 men x 3 colour sets x 6 poses -> one light static mesh.
    blender -b out/chars.blend --python crowd_bake.py -- out/crowd_src.blend
Meshes are named CR_<base:02d>_<pose> (base = man*3 + colour set) in collection CROWD_SRC, feet at z 0, facing -Y.
Poses (devotees): 0 relaxed, 1 looking up, hands at chest, 2 pointing up, 3 head turned up, 4 kneeling, 5 stride.
"""
import bpy, bmesh, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import poses
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index("--") + 1]
MEN = ["Gatekeeper", "FlowerSeller", "OldWoman", "PotMan", "Boy", "VisitorM", "VisitorW"]
SKIP = ("teeth", "tongue", "eyelash", "eyebrow", "beard", "mustache")
TARGET_FACES = 9000
# colour sets: (dhoti multiply, cloth hue shift, cloth value) - set 0 keeps the cast's own colours
SETS = [None, ("#F2D9A6", 0.33, 1.0), ("#E9B7C8", -0.22, 0.95)]


def P_hammer(rig, up):
    poses.relaxed(rig, out=9.0, bend=12.0, legs=0.62)
    poses.spine(rig, fwd=20.0)
    poses.head(rig, nod=18.0)
    if up:
        poses.arm(rig, "R", (0.30, -0.45, 0.65), (0.05, -0.15, 0.98), palm=(-1, 0, 0))
    else:
        poses.arm(rig, "R", (0.18, -0.75, -0.40), (-0.10, -0.98, -0.20), palm=(-1, 0, 0))
    poses.arm(rig, "L", (0.10, -0.60, -0.78), (-0.20, -0.96, -0.15), palm=(-1, 0, 0))
    poses.curl(rig, "L", 70, thumb=30); poses.curl(rig, "R", 75, thumb=30)


def P_look(rig):
    poses.relaxed(rig, out=7.0, bend=12.0, legs=0.5)
    poses.spine(rig, fwd=-6.0)
    poses.head(rig, nod=-32.0)
    for s in ("L", "R"):
        poses.arm(rig, s, (0.12, -0.30, -0.94), (-0.55, -0.70, 0.45), palm=(0, 1, 0))   # hands drawn up to the chest
        poses.curl(rig, s, 45, thumb=20)


def P_point(rig):
    poses.relaxed(rig, out=8.0, bend=10.0, legs=0.55)
    poses.head(rig, nod=-28.0)
    poses.arm(rig, "R", (0.20, -0.45, 0.87), (0.15, -0.40, 0.90), palm=(-1, 0, 0))
    poses.curl(rig, "R", 60, fingers=(3, 4, 5), thumb=20)


def P_carry(rig):
    poses.relaxed(rig, out=8.0, bend=10.0, legs=0.6)
    for s in ("L", "R"):
        poses.arm(rig, s, (0.62, -0.08, 0.78), (-0.70, -0.05, 0.71), palm=(0, 0, 1))
    poses.head(rig, nod=4.0)


def P_kneel(rig):
    poses.relaxed(rig, out=6.0, bend=20.0, legs=0.5)
    poses.spine(rig, fwd=28.0)
    poses.head(rig, nod=25.0)
    for s in ("L", "R"):
        poses.leg(rig, s, (0.12, -0.55, -0.83), (0.0, 0.97, -0.25), (0.0, 0.6, -0.8))
        poses.arm(rig, s, (0.05, -0.55, -0.83), (0.0, -0.9, -0.4), palm=(0, 0, -1))   # palms toward the ground in front


def P_relaxed(rig):
    poses.relaxed(rig, out=8.0, bend=10.0, legs=0.55)
    poses.head(rig, nod=-6.0)


def P_turn(rig):
    poses.relaxed(rig, out=9.0, bend=10.0, legs=0.6, asym=0.3)
    poses.head(rig, nod=-22.0, yaw=28.0)
    poses.spine(rig, yaw=10.0)


def P_stride(rig):
    poses.relaxed(rig, out=10.0, bend=12.0, legs=0.5)
    poses.leg(rig, "L", (0.05, -0.35, -0.94), (0.0, 0.10, -0.99))
    poses.leg(rig, "R", (0.05, 0.30, -0.95), (0.0, 0.45, -0.89))
    poses.arm(rig, "L", (0.12, 0.25, -0.96), (0.05, -0.2, -0.98), palm=(1, 0, 0))
    poses.arm(rig, "R", (0.12, -0.28, -0.95), (0.05, -0.45, -0.89), palm=(-1, 0, 0))


POSES = [P_relaxed, P_look, P_point, P_turn, P_kneel, P_stride]


def tint_material(m, mul_hex=None, hue=0.0, val=1.0):
    nm = m.name + (".mul%s" % mul_hex if mul_hex else ".h%.2f" % hue)
    if nm in bpy.data.materials:
        return bpy.data.materials[nm]
    c = m.copy(); c.name = nm
    nt = c.node_tree
    pr = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
    if not pr:
        return c
    sock = pr[0].inputs["Base Color"]
    if not sock.is_linked:
        return c
    src = sock.links[0].from_socket
    if mul_hex:
        h = mul_hex.lstrip("#")
        rgb = [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*rgb, 1)
        nt.links.new(mx.outputs[2], sock)
    else:
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Hue"].default_value = 0.5 + hue; hs.inputs["Value"].default_value = val
        nt.links.new(src, hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], sock)
    return c


def bake(name, rig, pose_fn, set_spec, out_name, col):
    poses.reset(rig)
    pose_fn(rig)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    mats = []
    for o in [c for c in bpy.data.collections["CH_" + name].objects if c.type == "MESH"]:
        if any(k in o.name.lower() for k in SKIP) or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg)
        me.transform(o.matrix_world)
        off = len(mats)
        for m in me.materials:
            mats.append(m)
        for p in me.polygons:
            p.material_index += off
        tmp = bmesh.new(); tmp.from_mesh(me)
        # append tmp into bm (keeps UVs on the default layer)
        tmp_me = bpy.data.meshes.new("tmp"); tmp.to_mesh(tmp_me); tmp.free()
        bm.from_mesh(tmp_me)
        bpy.data.meshes.remove(tmp_me); bpy.data.meshes.remove(me)
    # lift feet to the ground
    zmin = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zmin
    out = bpy.data.meshes.new(out_name)
    bm.to_mesh(out); bm.free()
    for m in mats:
        if set_spec and m and any(k in m.name for k in (".dhoti", ".cloth", ".sari", ".drape", ".shirt", "casualsuit", "sportsuit")):
            mul, hue, val = set_spec
            m = tint_material(m, mul_hex=mul) if ".dhoti" in m.name else tint_material(m, hue=hue, val=val)
        out.materials.append(m)
    ob = bpy.data.objects.new(out_name, out)
    col.objects.link(ob)
    n0 = len(out.polygons)
    if n0 > TARGET_FACES:
        d = ob.modifiers.new("dec", "DECIMATE"); d.ratio = TARGET_FACES / n0
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        m2 = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
        ob.modifiers.clear()
        old = ob.data; ob.data = m2; m2.name = out_name; bpy.data.meshes.remove(old)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob, n0, len(ob.data.polygons)


def main():
    # crowd copies do not need subdivision: switch every Subsurf off before evaluating
    for o in bpy.data.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.show_render = m.show_viewport = False
    col = bpy.data.collections.new("CROWD_SRC_DEV")
    bpy.context.scene.collection.children.link(col)
    for mi, name in enumerate(MEN):
        rig = bpy.data.objects[name + ".rig"]
        rig.location = (0, 0, 0)
        for si, spec in enumerate(SETS):
            for pi, fn in enumerate(POSES):
                nm = "D0_%02d_%d" % (mi * 3 + si, pi)
                ob, a, b = bake(name, rig, fn, spec, nm, col)
                # far copy (level of detail): 20 % of the faces, used beyond ~22 m from the camera
                lo = bpy.data.objects.new("D1_%02d_%d" % (mi * 3 + si, pi), ob.data.copy())
                col.objects.link(lo)
                d = lo.modifiers.new("dec", "DECIMATE"); d.ratio = 0.2
                dg = bpy.context.evaluated_depsgraph_get()
                m2 = bpy.data.meshes.new_from_object(lo.evaluated_get(dg), depsgraph=dg)
                lo.modifiers.clear(); old = lo.data; lo.data = m2; m2.name = lo.name; bpy.data.meshes.remove(old)
                print("BAKED", nm, a, "->", b, "lo", len(m2.polygons))
    # keep only the crowd collection in the output file
    for c in list(bpy.context.scene.collection.children):
        if c.name != "CROWD_SRC_DEV":
            bpy.context.scene.collection.children.unlink(c)
    bpy.ops.outliner.orphans_purge(do_recursive=True) if bpy.context.area else None
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("CROWD BAKE DONE", OUT)


main()
