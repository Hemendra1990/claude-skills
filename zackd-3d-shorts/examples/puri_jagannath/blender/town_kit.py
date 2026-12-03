"""Puri around the temple: plastered town houses, Bada Danda (the wide road east of the Lion Gate), coconut palms,
the beach and the Bay of Bengal to the south, sailing ships offshore.

Layout (MINE, kept to the real arrangement): compound x -40..40, y -36..36 (from the Meshy model); Bada Danda runs east
from the Lion Gate (x +40), 46 m wide; ring street round the wall; houses out to ~520 m; beach y -880..-960; sea south.
"""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Matrix
import world_kit as wk

BK = os.path.expanduser("~/puri-jagannath-short/bk/blend")
COMP = (-41.0, 41.0, -37.0, 37.0)            # compound bbox (x0, x1, y0, y1)
DANDA_HW = 23.0                               # half width of Bada Danda
DANDA_X1 = 900.0
SHORE_Y = -940.0
BEACH_Y0 = -860.0

HOUSE_COLS = [(0.97, 0.95, 0.90), (1.0, 0.82, 0.45), (0.95, 0.66, 0.62), (0.58, 0.78, 0.92), (0.98, 0.78, 0.48),
              (0.72, 0.90, 0.66), (0.99, 0.97, 0.94), (0.92, 0.58, 0.40), (0.70, 0.74, 0.95), (1.0, 0.72, 0.50),
              (0.96, 0.92, 0.80), (0.86, 0.60, 0.78), (0.62, 0.86, 0.82)]


def _box(bm, x0, x1, y0, y1, z0, z1, mi):
    g = bmesh.ops.create_cube(bm, size=1.0)
    for v in g["verts"]:
        v.co.x = x0 + (v.co.x + 0.5) * (x1 - x0)
        v.co.y = y0 + (v.co.y + 0.5) * (y1 - y0)
        v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
    for f in {f for v in g["verts"] for f in v.link_faces}:
        f.material_index = mi


def house_mesh(name, w, d, floors, seed, mats):
    """A Puri town house: plastered body, parapet, cornice band per floor, shuttered windows on all sides, a door,
    a balcony on upper floors, sometimes a stair room on the roof. Origin at the front-centre on the ground; front faces -Y."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    H = floors * 3.2
    _box(bm, -w / 2, w / 2, 0, d, 0, H, 0)                                   # body
    for f in bm.faces:
        if f.normal.z > 0.9 and f.calc_center_median().z > H - 0.01:
            f.material_index = 4                                               # roof slab
    t = 0.22
    _box(bm, -w / 2 - 0.08, w / 2 + 0.08, -0.08, t, H - 0.3, H + 0.95, 0)     # parapet walls (bottoms sunk below the roof)
    _box(bm, -w / 2 - 0.08, w / 2 + 0.08, d - t, d + 0.08, H - 0.3, H + 0.95, 0)
    _box(bm, -w / 2 - 0.08, -w / 2 + t, t, d - t, H - 0.3, H + 0.95, 0)
    _box(bm, w / 2 - t, w / 2 + 0.08, t, d - t, H - 0.3, H + 0.95, 0)
    for f in range(floors):
        z = f * 3.2
        cz0, cz1 = z + 2.80, z + 2.98                                          # cornice band: a ring outside the walls,
        _box(bm, -w / 2 - 0.12, w / 2 + 0.12, -0.12, 0.0, cz0, cz1, 2)         # never touching the roof plane (v1 had a
        _box(bm, -w / 2 - 0.12, w / 2 + 0.12, d, d + 0.12, cz0, cz1, 2)        # full slab whose top z-fought the roof:
        _box(bm, -w / 2 - 0.12, -w / 2, 0.0, d, cz0, cz1, 2)                   # the user's "light blinking on the buildings")
        _box(bm, w / 2, w / 2 + 0.12, 0.0, d, cz0, cz1, 2)
        n = max(1, int(w / 2.6))
        for i in range(n):
            x = -w / 2 + (i + 0.5) * w / n
            if f == 0 and i == n // 2:
                _box(bm, x - 0.6, x + 0.6, -0.06, 0.05, 0, 2.3, 1)                  # door
                continue
            _box(bm, x - 0.45, x + 0.45, -0.06, 0.05, z + 1.0, z + 2.3, 1)          # front window
            _box(bm, x - 0.45, x + 0.45, d - 0.05, d + 0.06, z + 1.0, z + 2.3, 1)   # back window
        m = max(1, int(d / 3.0))
        for i in range(m):
            y = (i + 0.5) * d / m
            for sx in (-1, 1):
                _box(bm, sx * w / 2 - 0.06, sx * w / 2 + 0.06, y - 0.4, y + 0.4, z + 1.0, z + 2.2, 1)
        if f >= 1 and rnd.random() < 0.6:
            _box(bm, -w / 2 + 0.6, w / 2 - 0.6, -1.1, 0, z - 0.15, z + 0.05, 2)     # balcony slab
            _box(bm, -w / 2 + 0.6, w / 2 - 0.6, -1.1, -1.0, z + 0.05, z + 1.0, 0)   # balcony wall
    if rnd.random() < 0.45:
        sw = min(3.2, w * 0.35)
        _box(bm, w / 2 - sw - 0.5, w / 2 - 0.5, d * 0.5, d - 0.5, H - 0.25, H + 2.6, 0)   # stair room (base sunk into the slab)
    if rnd.random() < 0.4:
        _box(bm, -w / 2 + 0.8, -w / 2 + 2.0, d - 2.0, d - 0.8, H - 0.1, H + 1.15, 3)  # black water tank, standing on the roof
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def house_materials():
    wall = wk.photo("H Plaster", "white_rough_plaster", 2.5, "#FFFFFF", bump=0.6)
    nt = wall.node_tree
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    calm = nt.nodes.new("ShaderNodeMix"); calm.data_type = "RGBA"; calm.inputs[0].default_value = 0.6   # blotchy photo -> 40 %
    calm.inputs[7].default_value = (0.80, 0.78, 0.74, 1)
    nt.links.new(src, calm.inputs[6]); src = calm.outputs[2]
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    nt.links.new(src, mx.inputs[6]); nt.links.new(oi.outputs["Color"], mx.inputs[7])
    # dirt toward the ground
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 2.2
    mr.inputs["To Min"].default_value = 0.72; mr.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.blend_type = "MULTIPLY"; mx2.inputs[0].default_value = 1.0
    cmb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(mr.outputs["Result"], cmb.inputs[i])
    nt.links.new(mx.outputs[2], mx2.inputs[6]); nt.links.new(cmb.outputs[0], mx2.inputs[7])
    nt.links.new(mx2.outputs[2], p.inputs["Base Color"])
    shut = wk.flat_material("H Shutter", "#2E4A40", roughness=0.6)
    band = wk.photo("H Band", "white_rough_plaster", 2.0, "#E9E1D3", bump=0.4)
    tank = wk.flat_material("H Tank", "#1A1A1C", roughness=0.4)
    roof = wk.photo("H Roof", "damaged_plaster", 3.0, "#8E877C", bump=0.5)
    return [wall, shut, band, tank, roof]


def place_ok(x, y):
    x0, x1, y0, y1 = COMP
    if x0 - 14 < x < x1 + 14 and y0 - 14 < y < y1 + 14:
        return False                                  # compound + ring street
    if x > x1 - 2 and abs(y) < DANDA_HW + 1.5 and x < DANDA_X1:
        return False                                  # Bada Danda
    if y < BEACH_Y0 + 25:
        return False                                  # marine drive + beach
    if -66 < x < 12 and -84 < y < -36:
        return False                                  # open square south of the temple (onlookers, street camera)
    return x * x + y * y < 620 ** 2 or (x > 0 and abs(y) < 160 and x < DANDA_X1)


def _leaf_lod(o, bark_ratio, keep, grow, seed):
    """LOD that keeps leaves as whole cards: bark decimated, leaf clusters thinned (whole loose parts kept at random)
    and each kept cluster grown about its centre so the canopy stays full. Plain decimation shredded the leaf cards and
    left pale bare twigs (user 2026-11-17: "trees are looking white")."""
    import bmesh
    leaf_ix = [i for i, m in enumerate(o.data.materials) if m and "leaf" in m.name.lower()]
    rnd = random.Random(seed)
    # bark: delete leaf faces, decimate
    tb = o.copy(); tb.data = o.data.copy(); bpy.context.scene.collection.objects.link(tb)
    bm = bmesh.new(); bm.from_mesh(tb.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in leaf_ix], context="FACES")
    bm.to_mesh(tb.data); bm.free()
    mod = tb.modifiers.new("dec", "DECIMATE"); mod.ratio = bark_ratio
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tb.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tb, do_unlink=True)
    # leaves: whole clusters
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in leaf_ix], context="FACES")
    bm.faces.ensure_lookup_table()
    seen, drop = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        comp, stack = [], [f]; seen.add(f.index)
        while stack:
            g = stack.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        if rnd.random() > keep:
            drop.extend(comp)
            continue
        vs = {v for g in comp for v in g.verts}
        c = sum((v.co for v in vs), Vector()) / len(vs)
        for v in vs:
            v.co = c + (v.co - c) * grow
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.from_mesh(me)                                   # append the decimated bark
    bm.to_mesh(me); bm.free()
    return me


def leaf_tint(mat):
    """deeper, greener leaves (the kit's leaf texture reads pale yellow-grey from the air)"""
    nt = mat.node_tree
    p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if p is None or not p.inputs["Base Color"].links or mat.get("tinted"):
        return
    src = p.inputs["Base Color"].links[0].from_socket
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.2; hs.inputs["Value"].default_value = 0.72
    hs.inputs["Hue"].default_value = 0.53                                     # yellow-green -> green
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 0.75
    mx.inputs[7].default_value = (0.34, 0.58, 0.24, 1)
    nt.links.new(src, hs.inputs["Color"]); nt.links.new(hs.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    mat["tinted"] = 1


TREE_LOD = {  # name: {lod: (bark ratio, leaf clusters kept, grow)}
    "SRC_tree_broadleaf": {"near": (0.10, 0.34, 1.7), "far": (0.04, 0.16, 2.3)},
    "SRC_tree_multistem": {"near": (0.08, 0.07, 2.4), "far": (0.03, 0.035, 3.2)},
}


def tree_protos(col):
    """Broadleaf + multi-stem trees from the Piplantri env kit (BlenderKit originals), LOD with whole leaf cards."""
    blend = os.path.expanduser("~/piplantri-short/blender/env/env.blend")
    want = ["SRC_tree_broadleaf", "SRC_tree_multistem"]
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in want if n in src.objects]
    kit_dir = os.path.dirname(blend)
    for img in bpy.data.images:
        if img.filepath.startswith("//"):
            pth = os.path.join(kit_dir, img.filepath[2:])
            if os.path.isfile(pth):
                img.filepath = pth
    out = []
    for o in dst.objects:
        if o is None:
            continue
        col.objects.link(o)
        for m in o.data.materials:
            if m and "leaf" in m.name.lower() and m.use_nodes:
                leaf_tint(m)
        for k, (tag, (br, keep, grow)) in enumerate(TREE_LOD[o.name].items()):
            me = _leaf_lod(o, br, keep, grow, 77 + k)
            me.name = o.name + " " + tag
            me["lod"] = tag
            print("TREE LOD", me.name, len(me.polygons), "faces")
            out.append(me)
        o.location = (0, 0, -900); o.hide_render = True; o.hide_viewport = True
    return out


def town(col, seed=1198, density=0.9, trees=None):
    rnd = random.Random(seed)
    mats = house_materials()
    protos = []
    for i, (w, d, fl) in enumerate([(10, 10, 1), (11, 10, 2), (9.5, 11, 2), (11.5, 11, 3), (10.5, 9.5, 1), (9, 10.5, 2), (11, 11, 4), (10, 11.5, 3), (11.5, 10, 2), (9.5, 9.5, 3)]):
        protos.append(house_mesh("H House %d" % i, w, d, fl, seed + i, mats))
    n = 0
    # rows facing the Bada Danda first (both sides), then a jittered grid elsewhere
    for side in (1, -1):
        x = COMP[1] + 16.0
        while x < DANDA_X1 - 10:
            me = rnd.choice(protos)
            w = me.vertices and (max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices))
            ob = bpy.data.objects.new("H Danda House", me); col.objects.link(ob)
            ob.location = (x + w / 2, side * (DANDA_HW + 0.5), 0)
            ob.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
            ob.color = (*rnd.choice(HOUSE_COLS), 1)
            x += w + rnd.uniform(0.0, 0.8)
            n += 1
    cell = 12.0
    gx = -640.0
    while gx < DANDA_X1:
        gy = -640.0
        while gy < 640.0:
            x, y = gx + rnd.uniform(-2.5, 2.5), gy + rnd.uniform(-2.5, 2.5)
            lane = (int((gx + 640) / cell) % 6 == 5) or (int((gy + 640) / cell) % 7 == 6)
            ok = place_ok(x, y) and not (x > COMP[1] and abs(y) < DANDA_HW + 14)
            if ok and trees and (lane and rnd.random() < 0.35 or rnd.random() < 0.16):
                t = bpy.data.objects.new("TREE", rnd.choice([m for m in trees if m.get("lod") == "near"])); col.objects.link(t)
                sc_ = rnd.uniform(1.5, 2.4); t.location = (x, y, 0); t.scale = (sc_, sc_, sc_); t.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
            elif ok and not lane and rnd.random() < density:
                me = rnd.choice(protos)
                ob = bpy.data.objects.new("H House", me); col.objects.link(ob)
                ob.location = (x, y, 0)
                ob.rotation_euler = (0, 0, rnd.choice((0, math.pi / 2, math.pi, -math.pi / 2)) + rnd.uniform(-0.05, 0.05))
                ob.color = (*rnd.choice(HOUSE_COLS), 1)
                n += 1
            gy += cell
        gx += cell
    print("TOWN houses", n)
    return n


def append_objects(blend, names=None):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if names is None or n in names]
    return [o for o in dst.objects if o is not None]


def palm_protos(col):
    """BlenderKit palms (free): Bent Coconut Palm (11 m, one mesh), Palm Tree Medium Dense (12 m, trunk + leaves)."""
    out = []
    for f, keep in (("29ae795b_Bent_Coconut_Palm_Tree.blend", None), ("a0afd1bf_Palm_Tree_Medium_Dense.blend", None)):
        obs = append_objects(os.path.join(BK, f), keep)
        meshes = [o for o in obs if o.type == "MESH"]
        for o in obs:
            if o.type != "MESH":
                continue
            col.objects.link(o)
        # join parts into one proto mesh
        if len(meshes) > 1:
            with bpy.context.temp_override(active_object=meshes[0], selected_editable_objects=meshes, object=meshes[0]):
                bpy.ops.object.join()
        p = meshes[0]
        p.parent = None
        bpy.context.view_layer.update()
        mw = p.matrix_world.copy(); p.data.transform(mw); p.matrix_world = Matrix.Identity(4)
        zmin = min(v.co.z for v in p.data.vertices)
        cx = sum(v.co.x for v in p.data.vertices) / len(p.data.vertices)
        cy = sum(v.co.y for v in p.data.vertices) / len(p.data.vertices)
        p.data.transform(Matrix.Translation((-cx * 0.0, -cy * 0.0, -zmin)))
        p.location = (0, 0, -900); p.hide_render = True; p.hide_viewport = True
        p.name = "PALM proto %d" % len(out)
        out.append(p)
    for o in list(bpy.data.objects):
        if o.type == "EMPTY" and o.name.startswith(("Bent Coconut", "Palm Tree Medium")):
            bpy.data.objects.remove(o)
    return out


def palms(col, protos, seed=7, count=1100):
    rnd = random.Random(seed)
    n = 0
    tries = 0
    while n < count and tries < count * 20:
        tries += 1
        if rnd.random() < 0.35:                       # beach belt
            x, y = rnd.uniform(-1600, 1600), rnd.uniform(BEACH_Y0 + 2, BEACH_Y0 + 60)
        else:
            a = rnd.uniform(0, 6.283); r = 60 + 2300 * rnd.random() ** 1.6
            x, y = r * math.cos(a), r * math.sin(a)
            if y < BEACH_Y0 + 30:
                continue                              # never on the sand's seaward side or in the sea
            if not place_ok(x, y) and not (y < BEACH_Y0 + 25 and y > BEACH_Y0 - 5):
                if not (abs(x) > 60 or abs(y) > 50):
                    continue
            if x > COMP[1] and abs(y) < DANDA_HW + 2 and x < DANDA_X1:
                continue
            if COMP[0] - 14 < x < COMP[1] + 14 and COMP[2] - 14 < y < COMP[3] + 14:
                continue
        p = rnd.choice(protos)
        o = bpy.data.objects.new("PALM", p.data); col.objects.link(o)
        s = rnd.uniform(0.85, 1.35)
        o.location = (x, y, 0); o.scale = (s, s, s); o.rotation_euler = (0, 0, rnd.uniform(0, 6.283))
        n += 1
    print("PALMS", n)
    return n


def beach_and_sea(col):
    """Sand from the town's edge down to the water, an FFT ocean (JONSWAP swell + wind chop) along an east-west shore,
    and a flat far sea to the horizon. Shore line y = SHORE_Y."""
    sand = wk.photo("S Beach Sand", "coast_sand_01", 5.0, "#EEE2CC", bump=0.5, sat=0.75)
    bm = bmesh.new()
    xs = [-4000, 4000]
    ys = [BEACH_Y0, SHORE_Y + 8, SHORE_Y - 30]
    zs = [0.0, -1.1, -3.2]
    verts = [[bm.verts.new((x, y, z)) for x in xs] for y, z in zip(ys, zs)]
    for k in range(len(ys) - 1):
        bm.faces.new((verts[k][0], verts[k + 1][0], verts[k + 1][1], verts[k][1]))
    me = bpy.data.meshes.new("S Beach"); bm.to_mesh(me); bm.free()
    beach = bpy.data.objects.new("S Beach", me); col.objects.link(beach); me.materials.append(sand)
    sub = beach.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 3
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0))
    s = bpy.context.object; s.name = "S Sea"
    for cc in list(s.users_collection):
        cc.objects.unlink(s)
    col.objects.link(s)
    om = s.modifiers.new("Ocean", "OCEAN")
    om.geometry_mode = "GENERATE"; om.spectrum = "JONSWAP"; om.resolution = 14; om.viewport_resolution = 6
    om.spatial_size = 200; om.repeat_x, om.repeat_y = 14, 6
    om.wave_scale = 1.6; om.wave_scale_min = 0.01; om.choppiness = 1.4; om.wind_velocity = 18
    om.wave_alignment = 0.5; om.wave_direction = math.radians(90)
    om.depth = 60; om.use_normals = True; om.use_foam = True; om.foam_coverage = 0.25; om.foam_layer_name = "foam"
    om.random_seed = 7
    om.driver_add("time").driver.expression = "frame/30*1.0"
    ch = s.modifiers.new("Chop", "OCEAN"); ch.geometry_mode = "DISPLACE"; ch.spectrum = "PHILLIPS"
    ch.resolution = 12; ch.viewport_resolution = 5; ch.spatial_size = 24; ch.wave_scale = 0.35; ch.choppiness = 1.3
    ch.wind_velocity = 10; ch.wave_alignment = 0.2; ch.wave_direction = math.radians(80); ch.use_normals = True
    ch.use_foam = True; ch.foam_coverage = 0.2; ch.foam_layer_name = "foam2"; ch.random_seed = 21
    ch.driver_add("time").driver.expression = "frame/30*1.3"
    W = om.spatial_size
    s.location = (-W * om.repeat_x / 2 + W / 2, SHORE_Y - W * om.repeat_y + W / 2 + 20, -1.4)
    s.data.polygons.foreach_set("use_smooth", [True] * len(s.data.polygons))
    s.data.materials.append(sea_material())
    far = bpy.data.objects.new("S Far Sea", bpy.data.meshes.new("S Far Sea"))
    bm = bmesh.new()
    y0 = SHORE_Y - W * om.repeat_y + 30
    for a, b in (((-60000, y0 - 60000), (60000, y0)), ((-60000, y0), (-W * om.repeat_x / 2 - 10, SHORE_Y)), ((W * om.repeat_x / 2 + 10, y0), (60000, SHORE_Y))):
        v = [bm.verts.new((a[0], a[1], -1.45)), bm.verts.new((b[0], a[1], -1.45)), bm.verts.new((b[0], b[1], -1.45)), bm.verts.new((a[0], b[1], -1.45))]
        bm.faces.new(v)
    bm.to_mesh(far.data); bm.free()
    col.objects.link(far); far.data.materials.append(bpy.data.materials["S Sea"]); far.visible_shadow = False
    return s, beach


def sea_material():
    wm = bpy.data.materials.new("S Sea")
    wm.use_nodes = True
    nt = wm.node_tree; N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["IOR"].default_value = 1.333
    geo = N.new("ShaderNodeNewGeometry")
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.010, 0.055, 0.075, 1)
    ramp.color_ramp.elements[1].color = (0.08, 0.26, 0.30, 1)
    L.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    fa0 = N.new("ShaderNodeAttribute"); fa0.attribute_type = "GEOMETRY"; fa0.attribute_name = "foam"
    fb = N.new("ShaderNodeAttribute"); fb.attribute_type = "GEOMETRY"; fb.attribute_name = "foam2"
    fa = N.new("ShaderNodeMath"); fa.operation = "MAXIMUM"; L.new(fa0.outputs["Fac"], fa.inputs[0]); L.new(fb.outputs["Fac"], fa.inputs[1])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.4; nz.inputs["Detail"].default_value = 10
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    fm = N.new("ShaderNodeMath"); fm.operation = "MULTIPLY"; L.new(fa.outputs[0], fm.inputs[0]); L.new(nz.outputs["Fac"], fm.inputs[1])
    # surf band near the shore line
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    sh = N.new("ShaderNodeMapRange"); sh.inputs["From Min"].default_value = SHORE_Y - 40; sh.inputs["From Max"].default_value = SHORE_Y + 4
    L.new(sep.outputs["Y"], sh.inputs["Value"])
    sn = N.new("ShaderNodeTexNoise"); sn.inputs["Scale"].default_value = 0.9; sn.inputs["Detail"].default_value = 8
    L.new(geo.outputs["Position"], sn.inputs["Vector"])
    s2 = N.new("ShaderNodeMath"); s2.operation = "MULTIPLY"; L.new(sh.outputs["Result"], s2.inputs[0]); L.new(sn.outputs["Fac"], s2.inputs[1])
    fs = N.new("ShaderNodeMath"); fs.operation = "MAXIMUM"; L.new(fm.outputs[0], fs.inputs[0]); L.new(s2.outputs[0], fs.inputs[1])
    fr = N.new("ShaderNodeMapRange"); fr.inputs["From Min"].default_value = 0.32; fr.inputs["From Max"].default_value = 0.55
    L.new(fs.outputs[0], fr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(fr.outputs["Result"], mx.inputs[0])
    L.new(ramp.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (0.85, 0.89, 0.90, 1)
    L.new(mx.outputs[2], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.04; rr.inputs["To Max"].default_value = 0.75
    L.new(fr.outputs["Result"], rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    wn = N.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 2.5; wn.inputs["Detail"].default_value = 8
    L.new(geo.outputs["Position"], wn.inputs["Vector"]); L.new(wn.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return wm


def ships(col):
    """Free BlenderKit Dutch ships (17th-century merchantmen) under sail off Puri, heading east up the coast."""
    out = []
    spots = [("ddca3eb4_Dutch_Ship_Large_01.blend", (-420, -1240, -1.5), 0.0), ("674dfc81_Dutch_Ship_Large_02.blend", (260, -1700, -1.5), 0.08),
             ("d2363ade_Dutch_Ship_Medium.blend", (-640, -2050, -1.5), -0.05)]
    for f, loc, yaw in spots:
        obs = append_objects(os.path.join(BK, f))
        root = [o for o in obs if o.type == "EMPTY"]
        for o in obs:
            col.objects.link(o)
        r = root[0] if root else obs[0]
        r.location = loc
        r.rotation_euler = (0, 0, math.radians(-90) + yaw)      # bows toward +X (east)
        r.name = "SHIP " + f.split("_", 1)[1][:-6]
        for o in obs:
            if o.type == "MESH" and "sail" in o.name.lower():
                for i, m in enumerate(o.data.materials):
                    if m is None:
                        continue
                    c = m.copy(); c.name = m.name + " canvas"
                    pr = [n for n in c.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]
                    if pr:
                        bc = pr[0].inputs["Base Color"]
                        mx = c.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "SCREEN"
                        mx.inputs[0].default_value = 0.85; mx.inputs[7].default_value = (0.78, 0.72, 0.60, 1)
                        if bc.is_linked:
                            c.node_tree.links.new(bc.links[0].from_socket, mx.inputs[6])
                        else:
                            mx.inputs[6].default_value = bc.default_value
                        c.node_tree.links.new(mx.outputs[2], bc)
                        if "Transmission Weight" in pr[0].inputs:
                            pr[0].inputs["Transmission Weight"].default_value = 0.0
                        pr[0].inputs["Subsurface Weight"].default_value = 0.0 if "Subsurface Weight" in pr[0].inputs else 0.0
                    o.data.materials[i] = c
        out.append(r)
    return out


def land(mat, col):
    """Land from the beach edge north (the kit's 4 km box would cover the sea): a 6 x 4.6 km box plus far rectangles."""
    out = []
    for name, (x0, x1, y0, y1), z in (("G Land", (-3000, 3000, BEACH_Y0, 3600), 0.0),
                                       ("G Land Far N", (-90000, 90000, 3600, 90000), -0.3),
                                       ("G Land Far E", (3000, 90000, BEACH_Y0 + 400, 3600), -0.3),
                                       ("G Land Far W", (-90000, -3000, BEACH_Y0 + 400, 3600), -0.3)):
        g = wk.box(name, (x1 - x0, y1 - y0, 0.2), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.2), mat, col)
        g.visible_shadow = name == "G Land"
        out.append(g)
    return out


def far_trees(col, trees, seed=3, count=2600):
    """Tree belts and groves beyond the town (600 m - 3.5 km), north, east and west of Puri (the sea is south)."""
    rnd = random.Random(seed)
    n = 0
    while n < count:
        a = rnd.uniform(-0.15, math.pi + 0.15)          # northern half-plane plus a bit
        r = 640 + 2900 * rnd.random() ** 1.3
        x, y = r * math.cos(a), r * math.sin(a) + rnd.uniform(-200, 200)
        if y < BEACH_Y0 + 60:
            continue
        if x > COMP[1] and abs(y) < DANDA_HW + 4 and x < DANDA_X1:
            continue
        t = bpy.data.objects.new("FTREE", rnd.choice([m for m in trees if m.get("lod") == "far"])); col.objects.link(t)
        s_ = rnd.uniform(1.8, 3.0); t.location = (x, y, 0); t.scale = (s_, s_, s_); t.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        t.visible_shadow = False
        n += 1
    return n
