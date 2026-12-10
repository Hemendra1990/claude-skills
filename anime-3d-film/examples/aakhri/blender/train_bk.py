# train_bk.py - the film's train from the producer's supplied models (CC-BY 4.0, credit in the description):
#   "EMD GP7 Western Pacific 713" by Jesper Landin (https://skfb.ly/otRSN)
#   "Train - Mark 3 Carriage Std Open Rail Blue" by timblewee (https://skfb.ly/o7x6F)
# Builds out/train_bk.blend with one collection "TRAIN": root empty "TRAIN" (move it along X to run the train; its origin
# is the rail top under the loco's front), custom props doors / interior / head like train.py, root["length"].
#   Blender -b --factory-startup --python train_bk.py
import bpy, os, sys, math
from mathutils import Vector as V, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
GLB = os.path.join(FILM, "assets", "train_glb")
N_COACH = 3; GAP = 0.65


def imp(path, cname):
    """import a GLB into its own collection (kept as the instancing source)"""
    src = bpy.data.collections.new(cname); bpy.context.scene.collection.children.link(src)
    lc = bpy.context.view_layer.layer_collection.children[cname]; bpy.context.view_layer.active_layer_collection = lc
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return src, [o for o in bpy.data.objects if o not in before]


def fit(src, objs, length, ratio=None):
    """pivot the import: scale to `length`, model -Y end -> -X, front end at x=0, centred on y=0, wheels at z=0.
    Heavy meshes get a live Decimate (shared glTF meshes cannot be applied). Returns (length, top, meshes)."""
    ms = [o for o in objs if o.type == "MESH"]
    piv = bpy.data.objects.new(src.name + "_pivot", None); src.objects.link(piv)
    for r in [o for o in objs if o.parent is None]: r.parent = piv
    def bounds():
        bpy.context.view_layer.update(); pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]
        return V((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts))), V((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts)))
    mn, mx = bounds(); s = length / (mx.y - mn.y)
    piv.scale = (s, s, s); piv.rotation_euler = (0, 0, -math.pi / 2)
    mn, mx = bounds(); piv.location = (-mn.x, -(mn.y + mx.y) / 2, -mn.z)
    mn, mx = bounds()
    if ratio:
        for o in ms:
            if len(o.data.polygons) > 3000:
                d = o.modifiers.new("dec", "DECIMATE"); d.ratio = ratio
    return mx.x - mn.x, mx.z - mn.z, mx.y - mn.y, ms


def emissive(m, strength, color, ctl, prop):
    """turn a material's surface into a lamp driven by root[prop]"""
    if not m or not m.use_nodes: return
    b = m.node_tree.nodes.get("Principled BSDF")
    if not b: return
    b.inputs["Emission Color"].default_value = color
    fc = b.inputs["Emission Strength"].driver_add("default_value").driver; fc.type = "SCRIPTED"
    v = fc.variables.new(); v.name = "p"; v.targets[0].id = ctl; v.targets[0].data_path = '["%s"]' % prop
    fc.expression = "%f*p" % strength


def drive(owner, path, ctl, prop, expr):
    d = owner.driver_add(path).driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "p"; v.targets[0].id = ctl; v.targets[0].data_path = '["%s"]' % prop
    d.expression = expr


DOORS = [(0.55, 1.40, 1.41), (21.62, 22.45, 21.61)]     # coach-local x0, x1, hinge x (platform side, -Y), from the ortho side render
DOOR_Z = (1.14, 3.06)                                   # above rail: floor .. door top


def coach_with_doors(k, cms_world, x, coll, ctl):
    """a real (non-instanced) copy of the Mark 3 with its two platform-side doors cut out of the body into hinged leaves
    that swing open outward with root["doors"] (0 shut .. 1 open, ~82 degrees)."""
    import bmesh
    leaves = {i: [] for i in range(len(DOORS))}
    for o, mw in cms_world:
        me = o.data.copy(); me.transform(mw)
        ob = bpy.data.objects.new("coach%d_%s" % (k, o.name), me); coll.objects.link(ob); ob.parent = ctl; ob.location = (x, 0, 0)
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for di, (x0, x1, hx) in enumerate(DOORS):
            sel = [f for f in bm.faces if x0 <= f.calc_center_median().x <= x1 and DOOR_Z[0] <= f.calc_center_median().z <= DOOR_Z[1]
                   and f.calc_center_median().y < -1.18]
            if not sel: continue
            sub = bmesh.new(); vmap = {}
            for f in sel:
                vs = []
                for v in f.verts:
                    if v not in vmap: vmap[v] = sub.verts.new(v.co)
                    vs.append(vmap[v])
                try:
                    nf = sub.faces.new(vs); nf.material_index = f.material_index; nf.smooth = f.smooth
                except ValueError:
                    pass
            # copy UVs
            uvl = bm.loops.layers.uv.active; suv = sub.loops.layers.uv.new() if uvl else None
            if uvl:
                for f, nf in zip(sel, sub.faces):
                    for l0, l1 in zip(f.loops, nf.loops): l1[suv].uv = l0[uvl].uv
            lm = bpy.data.meshes.new("coach%d_door%d_%s" % (k, di, o.name)); sub.to_mesh(lm); sub.free()
            for mt in me.materials: lm.materials.append(mt)
            leaves[di].append(lm)
            bmesh.ops.delete(bm, geom=sel, context="FACES")
        bm.to_mesh(me); bm.free()
    for di, (x0, x1, hx) in enumerate(DOORS):
        if not leaves[di]: continue
        hinge = bpy.data.objects.new("coach%d_door_%s" % (k, "ab"[di]), None); coll.objects.link(hinge)
        hinge.parent = ctl; hinge.location = (x + hx, -1.42, 0.0); hinge.rotation_mode = "XYZ"
        sign = 1 if hx > (x0 + x1) / 2 else -1           # swing outward (toward -Y, the platform), like a slam door
        d = hinge.driver_add("rotation_euler", 2).driver; d.type = "SCRIPTED"
        v = d.variables.new(); v.name = "p"; v.targets[0].id = ctl; v.targets[0].data_path = '["doors"]'
        d.expression = "%f*p" % (sign * math.radians(82))
        for lm in leaves[di]:
            lo = bpy.data.objects.new(lm.name, lm); coll.objects.link(lo); lo.parent = hinge
            lo.location = (-hx, 1.42, 0.0)
        dl = bpy.data.lights.new("coach%d_doorL_%s" % (k, "ab"[di]), "AREA"); dl.size = 0.8; dl.color = (1.0, 0.8, 0.55); dl.use_shadow = False
        lo = bpy.data.objects.new(dl.name, dl); lo.parent = ctl; lo.location = (x + (x0 + x1) / 2, -0.9, 2.3); lo.rotation_euler = (math.pi / 2, 0, 0)
        coll.objects.link(lo); drive(dl, "energy", ctl, "doors", "90*p")


def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    coll = bpy.data.collections.new("TRAIN"); bpy.context.scene.collection.children.link(coll)
    ctl = bpy.data.objects.new("TRAIN", None); coll.objects.link(ctl)
    ctl["doors"] = 0.0; ctl["interior"] = 1.0; ctl["head"] = 1.0
    src_l, objs = imp(os.path.join(os.path.dirname(GLB), "incoming", "wag-12.glb"), "SRC_WAG12")     # Indian Railways WAG-12 (CC BY 4.0, lakshya11x)
    llen, ltop, lwid, lms = fit(src_l, objs, 34.0)
    src_c, objs = imp(os.path.join(GLB, "train_-_mark_3_carriage_std_open_rail_blue.glb"), "SRC_MK3")
    clen, ctop, cwid, cms = fit(src_c, objs, 23.0)
    for src in (src_l, src_c):                         # sources hidden; the train is made of instances
        bpy.context.view_layer.layer_collection.children[src.name].exclude = True
    def inst(name, src, x):
        e = bpy.data.objects.new(name, None); e.instance_type = "COLLECTION"; e.instance_collection = src
        e.parent = ctl; e.location = (x, 0, 0); coll.objects.link(e); return e
    inst("loco", src_l, 0.0)
    x = llen + GAP
    cms_world = [(o, o.matrix_world.copy()) for o in cms]
    for k in range(N_COACH):
        coach_with_doors(k, cms_world, x, coll, ctl)
        il = bpy.data.lights.new("coach%d_inside" % k, "AREA"); il.shape = "RECTANGLE"; il.size = clen - 2.0; il.size_y = 1.4
        il.color = (1.0, 0.86, 0.66); il.use_shadow = False
        lo = bpy.data.objects.new("coach%d_inside" % k, il); lo.parent = ctl; lo.location = (x + clen / 2, 0, ctop - 0.75); coll.objects.link(lo)
        drive(il, "energy", ctl, "interior", "260*p")
        x += clen + GAP
    ctl["length"] = x - GAP; ctl["coach0_x"] = llen + GAP; ctl["coach_len"] = clen; ctl["coach_pitch"] = clen + GAP
    ctl["loco_len"] = llen; ctl["width_loco"] = lwid; ctl["width_coach"] = cwid; ctl["top_coach"] = ctop; ctl["top_loco"] = ltop
    for m in bpy.data.materials:
        if "ceiling" in m.name.lower() and "light" in m.name.lower():
            emissive(m, 6.0, (1.0, 0.9, 0.72, 1.0), ctl, "interior")
    sd = bpy.data.lights.new("loco_head", "SPOT"); sd.energy = 6000; sd.spot_size = math.radians(26); sd.spot_blend = 0.35; sd.color = (1.0, 0.96, 0.86)
    sl = bpy.data.objects.new("loco_head", sd); sl.parent = ctl; sl.location = (-0.15, 0, ltop - 0.9); sl.rotation_euler = (0, -math.pi / 2, 0); coll.objects.link(sl)
    drive(sd, "energy", ctl, "head", "6000*p")
    print("TRAIN_BK length %.2f loco %.2f x %.2f wide, top %.2f | coach %.2f x %.2f wide, top %.2f | coach0_x %.2f"
          % (ctl["length"], llen, lwid, ltop, clen, cwid, ctop, ctl["coach0_x"]))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "out", "train_bk.blend"))
    return ctl


if __name__ == "__main__":
    build()
