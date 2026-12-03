"""Bake crowd meshes from the four Odia dhoti-kurta men, in the format of ../crowd/crowd_bake_dev.py so they mix in:
    Blender -b out/kurta_chars.blend --python crowd_bake_kurta.py -- ../out/crowd_kurta.blend
4 men x 3 colour sets x 6 poses -> one light static mesh each, K0_<base:02d>_<pose> (~9000 triangles) plus a far copy
K1_<base:02d>_<pose> (20 % of K0's faces), collection CROWD_SRC_KURTA, feet at z 0, facing -Y.
Bases: 0-2 KurtaElder, 3-5 KurtaMid, 6-8 KurtaYoung, 9-11 KurtaPilgrim (base = man*3 + colour set).
Poses: 0 relaxed, 1 looking up with hands at the chest, 2 pointing up, 3 head turned up, 4 kneel, 5 stride (kposes.py: the
devotee poses with the arms a few degrees further out, so hands clear the kurta).
Colour sets: 0 as designed; 1-2 the kurta in another everyday cotton colour (white, cream, light green, pale pink, light
blue, ochre), the dhoti cream or as designed, the gamchha / stole hue-shifted. Recoloured materials keep their keys
(<Name>.kurta..., <Name>.dhoti..., <Name>.cloth...).
"""
import bpy, bmesh, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import poses, kposes

OUT = sys.argv[sys.argv.index("--") + 1]
MEN = ["KurtaElder", "KurtaMid", "KurtaYoung", "KurtaPilgrim"]
# skipped like the devotee bake (alpha cards that decimate badly, mouth insides); the moustache shell is KEPT (its strands
# are not mesh and do not bake)
SKIP = ("teeth", "tongue", "eyelash", "eyebrow", "beard")
TARGET_TRIS = 9000                 # K0 triangles (faces after decimation are triangles)
# per man: [set1, set2] = (kurta colour, dhoti multiply or None, cloth hue shift)
SETS = {"KurtaElder":   [("#e8dcc0", None, 0.06), ("#bcd3b0", "#f5eedc", 0.36)],      # cream / light green
        "KurtaMid":     [("#e8c4c6", None, 0.0), ("#f1eee6", "#fbf7ee", 0.0)],         # pale pink / white
        "KurtaYoung":   [("#c99a4a", "#f5eedc", 0.0), ("#b5d1b4", None, 0.0)],         # ochre / light green
        "KurtaPilgrim": [("#ece2c8", "#f5eedc", 0.06), ("#b4cbe0", None, 0.36)]}       # cream / light blue


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def kurta_copy(m, hexcol):
    nm = m.name + ".k" + hexcol.lstrip("#")
    if nm in bpy.data.materials:
        return bpy.data.materials[nm]
    c = m.copy(); c.name = nm
    n = c.node_tree.nodes.get("BASECOL")
    if n is None:
        print("NO BASECOL in", m.name); return c
    n.inputs[6].default_value = lin(hexcol); n.inputs[7].default_value = lin(hexcol)
    return c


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


def recolour(m, spec):
    if spec is None or m is None:
        return m
    kcol, dmul, hue = spec
    if ".kurta" in m.name:
        return kurta_copy(m, kcol)
    if ".dhoti" in m.name:
        return tint_material(m, mul_hex=dmul) if dmul else m
    if ".cloth" in m.name:
        return tint_material(m, hue=hue) if hue else m
    return m


def decimate_to(ob, ratio):
    d = ob.modifiers.new("dec", "DECIMATE"); d.ratio = min(1.0, ratio)
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    ob.modifiers.clear()
    old = ob.data; ob.data = m2; m2.name = ob.name; bpy.data.meshes.remove(old)


def ntris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def weight_of(name, o):
    """Share of the triangle budget per part: the face and hands keep the most detail, flat cloth the least (one uniform
    decimation of the merged mesh spent the budget on the 64-ring dhoti and smeared the faces, round 1)."""
    n = o.name
    if n == name:
        return 3.0
    if any(k in n for k in (".mala", "_mala", ".tulsi")):
        return 0.45
    if "_buttons" in n or ".sole" in n or ".sandal" in n:
        return 1.0
    if ".dhoti" in n:              # only the part below the kurta is baked; keep enough rings for a clean woven border
        return 1.6
    if ".cloth" in n:              # gamchha / stole: small, patterned, needs its folds
        return 2.5
    if ".kurta" in n:
        return 2.2
    return 2.0                     # hair, eyes, moustache shell, scalp layer, tilak


def part_meshes(name, dg):
    out = []
    ku = bpy.data.objects.get(name + ".kurta")
    z_cut = (min((ku.matrix_world @ v.co).z for v in ku.data.vertices) + 0.21) if ku else None
    for o in [c for c in bpy.data.collections["CH_" + name].objects if c.type == "MESH"]:
        if any(k in o.name.lower() for k in SKIP) or o.hide_render:
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        if z_cut is not None and o.name.endswith(".dhoti") and len(me.vertices) == len(o.data.vertices):
            # the dhoti under the kurta (above the slit tops, in the rest pose) is never seen: drop it, so it cannot come
            # through the decimated kurta and its triangles go to the face instead
            rz = [(o.matrix_world @ v.co).z for v in o.data.vertices]
            b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[f for f in b.faces if all(rz[v.index] > z_cut for v in f.verts)], context="FACES")
            b.to_mesh(me); b.free()
        me.transform(o.matrix_world)
        out.append((o, me))
    return out


def budget(parts, name, target):
    T = [ntris(me) for o, me in parts]; W = [weight_of(name, o) for o, me in parts]
    lo, hi = 0.0, 50.0
    for _ in range(50):
        k = (lo + hi) / 2
        tot = sum(t * min(1.0, k * w) for t, w in zip(T, W))
        lo, hi = (k, hi) if tot < target else (lo, k)
    return [min(1.0, lo * w) for w in W]


def decimate_mesh(me, ratio):
    if ratio >= 0.999:
        return me
    tmp = bpy.data.objects.new("dec_tmp", me); bpy.context.scene.collection.objects.link(tmp)
    d = tmp.modifiers.new("dec", "DECIMATE"); d.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(tmp, do_unlink=True); bpy.data.meshes.remove(me)
    return m2


def bake(name, rig, pose_fn, set_spec, out_name, col):
    poses.reset(rig)
    pose_fn(rig)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    target = TARGET_TRIS
    for attempt in range(3):
        parts = part_meshes(name, dg)
        n_in = sum(ntris(me) for o, me in parts)
        ratios = budget(parts, name, target)
        dec = [(o, decimate_mesh(me, r)) for (o, me), r in zip(parts, ratios)]
        tot = sum(ntris(me) for o, me in dec)
        if tot <= TARGET_TRIS * 1.04 or attempt == 2:
            break
        for o, me in dec:                        # protected border rows kept more than asked: ask the rest for less
            bpy.data.meshes.remove(me)
        target = max(2000, target - (tot - TARGET_TRIS))
    bm = bmesh.new()
    mats = []
    for o, me in dec:
        off = len(mats)
        for m in me.materials:
            mats.append(m)
        for p in me.polygons:
            p.material_index += off
        tmp = bmesh.new(); tmp.from_mesh(me)
        tmp_me = bpy.data.meshes.new("tmp"); tmp.to_mesh(tmp_me); tmp.free()
        bm.from_mesh(tmp_me)
        bpy.data.meshes.remove(tmp_me); bpy.data.meshes.remove(me)
    zmin = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= zmin
    out = bpy.data.meshes.new(out_name)
    bm.to_mesh(out); bm.free()
    for m in mats:
        out.materials.append(recolour(m, set_spec))
    ob = bpy.data.objects.new(out_name, out)
    col.objects.link(ob)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob, n_in, ntris(ob.data)


def main():
    T0 = time.time()
    for o in bpy.data.objects:
        for m in getattr(o, "modifiers", []):
            # crowd copies need no subdivision, and no inner layer on the cloth (seen only up a hem or through a slit)
            if m.type == "SUBSURF" or (m.type == "SOLIDIFY" and any(k in o.name for k in (".kurta", ".dhoti", ".cloth"))):
                m.show_render = m.show_viewport = False
    col = bpy.data.collections.new("CROWD_SRC_KURTA")
    bpy.context.scene.collection.children.link(col)
    stats = []
    for mi, name in enumerate(MEN):
        rig = bpy.data.objects[name + ".rig"]
        rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
        for si, spec in enumerate([None] + SETS[name]):
            for pi, fn in enumerate(kposes.POSES):
                nm = "K0_%02d_%d" % (mi * 3 + si, pi)
                ob, a, b = bake(name, rig, fn, spec, nm, col)
                lo = bpy.data.objects.new("K1_%02d_%d" % (mi * 3 + si, pi), ob.data.copy())
                col.objects.link(lo)
                decimate_to(lo, 0.2)
                for p in lo.data.polygons:
                    p.use_smooth = True
                stats.append((nm, a, b, len(lo.data.polygons)))
                print("BAKED", nm, "tris", a, "->", b, "; far", len(lo.data.polygons), "faces")
        poses.reset(rig)
    # decimation spreads the dhoti's 'hem' attribute (1 in the woven border, 0 above) over long triangles, a pink haze up
    # the cloth: threshold it in the baked dhoti materials, so the border keeps a clean top edge
    for m in [m for m in bpy.data.materials if ".dhoti" in m.name and m.use_nodes and not m.get("hem_sharp")]:
        nt = m.node_tree
        for a in [n for n in nt.nodes if n.type == "ATTRIBUTE" and n.attribute_name == "hem"]:
            old = [l for l in nt.links if l.from_node == a and l.from_socket.identifier == "Fac"]
            outs = [(l.to_node.name, l.to_socket.identifier) for l in old]
            for l in old:
                nt.links.remove(l)
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.clamp = True
            mr.inputs["From Min"].default_value = 0.55; mr.inputs["From Max"].default_value = 0.70
            nt.links.new(a.outputs["Fac"], mr.inputs["Value"])
            for nn, ident in outs:
                sock = next(i for i in nt.nodes[nn].inputs if i.identifier == ident)
                nt.links.new(mr.outputs["Result"], sock)
        m["hem_sharp"] = 1
    # keep only the crowd collection in the output file
    keep = set(col.objects)
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.context.scene.collection.children):
        if c.name != "CROWD_SRC_KURTA":
            bpy.context.scene.collection.children.unlink(c)
    for c in list(bpy.data.collections):
        if c.name != "CROWD_SRC_KURTA":
            bpy.data.collections.remove(c)
    try:
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception as e:
        print("purge skipped", e)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    k0 = [s[2] for s in stats]; k1 = [s[3] for s in stats]
    print("K0 faces min %d max %d mean %d | K1 faces min %d max %d mean %d" % (min(k0), max(k0), sum(k0) / len(k0), min(k1), max(k1), sum(k1) / len(k1)))
    print("CROWD BAKE DONE", OUT, len(col.objects), "objects", "%.1f s" % (time.time() - T0))


main()
