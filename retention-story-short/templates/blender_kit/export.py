# Export the BlenderKit assets as light GLB files for three.js (runs inside the open Blender through bl.py).
# Each asset: duplicate its meshes, apply modifiers, join, thin leaf cards / decimate, rebuild every material as one plain
# Principled (colour texture with the leaf alpha in its A channel, optional normal map) so the glTF exporter carries it.
import bpy, bmesh, numpy as np, random, math, os, mathutils
K = '/Volumes/Learning/KevitChannel2DAnimation/elephants-bees/blender/langur/'
OUT = K + 'glb/'
ONLY = globals().get('ONLY')

def upstream_image(sock, want_alpha=False):
    """first image texture feeding this socket (breadth first), with the output socket it leaves by"""
    seen, q = set(), [sock]
    while q:
        s = q.pop(0)
        for l in s.links:
            n = l.from_node
            if n.type == 'TEX_IMAGE' and n.image: return n.image, l.from_socket.name
            if n.name in seen: continue
            seen.add(n.name)
            for i in n.inputs:
                if i.is_linked: q.append(i)
    return None, None

def img_px(im, size=None):
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    if size and (w, h) != size:
        ys = (np.arange(size[1]) * h / size[1]).astype(int); xs = (np.arange(size[0]) * w / size[0]).astype(int); a = a[ys][:, xs]
    return a

CACHE = {}
def simple_mat(m, spec):
    key = (m.name, spec.get('tint'))
    if key in CACHE: return CACHE[key]
    nm = 'X_' + m.name.replace(' ', '_').replace('.', '_')
    new = bpy.data.materials.new(nm); new.use_nodes = True; nt = new.node_tree; bs = nt.nodes['Principled BSDF']
    col_im = alpha_im = nor_im = None; alpha_sock = None; base = (0.8, 0.8, 0.8, 1); rough = 0.8; metal = 0.0
    if m.use_nodes:
        ps = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
        p = ps[0] if ps else None
        if p:
            col_im, _ = upstream_image(p.inputs['Base Color'])
            if not col_im: base = tuple(p.inputs['Base Color'].default_value)
            if p.inputs['Alpha'].is_linked: alpha_im, alpha_sock = upstream_image(p.inputs['Alpha'])
            if p.inputs['Normal'].is_linked: nor_im, _ = upstream_image(p.inputs['Normal'])
            if not p.inputs['Roughness'].is_linked: rough = p.inputs['Roughness'].default_value
            if not p.inputs['Metallic'].is_linked: metal = p.inputs['Metallic'].default_value
        # leaf cards mixed with a transparent shader: the mask image feeds a Mix Shader factor
        if not alpha_im:
            for n in m.node_tree.nodes:
                if n.type == 'MIX_SHADER' and n.inputs[0].is_linked and any(x.type == 'BSDF_TRANSPARENT' for x in m.node_tree.nodes):
                    im, sk = upstream_image(n.inputs[0])
                    if im and any(k in im.name.lower() for k in ('alpha', 'mask', 'opac', '_op')): alpha_im, alpha_sock = im, sk; break
            for n in m.node_tree.nodes:   # image with its own alpha channel driving a transparent shader
                if n.type == 'BSDF_TRANSPARENT' and not alpha_im:
                    im, sk = upstream_image(n.inputs['Color'])
                    if im and sk == 'Alpha': alpha_im, alpha_sock = im, 'Alpha'
        if not col_im and not p:   # shader groups: take the image whose name looks like a colour map
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and any(k in n.image.name.lower() for k in ('_bc', 'col', 'diff', 'albedo', 'base')): col_im = n.image; break
    over = spec.get('mat', {}).get(m.name, {})
    base = over.get('base', base); rough = over.get('rough', rough); metal = over.get('metal', metal)
    cap = over.get('cap', spec.get('cap', 1024))
    if col_im or alpha_im:
        src = col_im or alpha_im; w, h = src.size; sc = min(1, cap / max(w, h)); size = (max(4, int(w * sc)), max(4, int(h * sc)))
        px = img_px(col_im, size) if col_im else np.ones((size[1], size[0], 4), dtype=np.float32) * np.array(base, dtype=np.float32)
        has_a = False
        if alpha_im:
            ap = img_px(alpha_im, size); a = ap[..., 3] if alpha_sock == 'Alpha' else ap[..., :3].mean(axis=2)
            px = px.copy(); px[..., 3] = a; has_a = True
            # bleed leaf colour into the transparent texels so mip levels do not pick up black or white fringes
            mask = a > 0.5
            if mask.any(): mean = px[..., :3][mask].mean(axis=0); px[..., :3][~mask] = mean
        elif col_im and alpha_sock is None and over.get('alpha'): has_a = True
        else: px = px.copy(); px[..., 3] = 1
        im = bpy.data.images.new(nm + '_c', size[0], size[1], alpha=True); im.pixels.foreach_set(px.astype(np.float32).ravel()); im.file_format = 'PNG' if has_a else 'JPEG'
        os.makedirs(K + 'tex', exist_ok=True); im.filepath_raw = K + 'tex/' + nm + ('.png' if has_a else '.jpg'); im.save()
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
        if has_a: nt.links.new(t.outputs['Alpha'], bs.inputs['Alpha']); new['leaf'] = 1
    else: bs.inputs['Base Color'].default_value = base
    if nor_im and not over.get('nonormal') and not spec.get('nonormal'):
        w, h = nor_im.size; sc = min(1, cap / max(w, h))
        if sc < 1:
            size = (int(w * sc), int(h * sc)); c = bpy.data.images.new(nm + '_n', size[0], size[1]); c.pixels.foreach_set(img_px(nor_im, size).ravel()); c.colorspace_settings.name = 'Non-Color'; c.file_format = 'JPEG'; c.filepath_raw = K + 'tex/' + nm + '_n.jpg'; c.save(); nor_im = c
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = nor_im; t.image.colorspace_settings.name = 'Non-Color'; nm_ = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs['Color'], nm_.inputs['Color']); nt.links.new(nm_.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    CACHE[key] = new; return new

def thin_islands(o, keep, grow, seed=7):
    """leaf cards: keep a fraction of the loose parts and grow the kept ones about their own centre"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); rnd = random.Random(seed)
    seen = set(); kill = []
    for v in bm.verts:
        if v.index in seen: continue
        isl, st = [], [v]; seen.add(v.index)
        while st:
            x = st.pop(); isl.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        if rnd.random() > keep: kill += isl
        else:
            c = sum((x.co for x in isl), mathutils.Vector()) / len(isl)
            for x in isl: x.co = c + (x.co - c) * grow
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

def export(name, spec):
    src = [bpy.data.objects[n] for n in spec['objs']]
    tmp = bpy.data.collections.get('TMP') or bpy.data.collections.new('TMP')
    if tmp.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get(); made = []
    for o in src:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        d = bpy.data.objects.new('t_' + o.name, me); d.matrix_world = o.matrix_world.copy(); tmp.objects.link(d); made.append(d)
        for i, s in enumerate(o.material_slots):
            if s.material and i < len(d.material_slots): d.material_slots[i].material = simple_mat(s.material, spec)
    for d, o in zip(made, src):
        t = spec.get('thin', {}).get(o.name)
        if t: thin_islands(d, t[0], t[1])
        dc = spec.get('dec', {}).get(o.name, spec.get('dec', {}).get('*'))
        if dc and dc < 1:
            md = d.modifiers.new('d', 'DECIMATE'); md.ratio = dc; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(d.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); d.modifiers.clear(); old = d.data; d.data = me; bpy.data.meshes.remove(old)
    bpy.ops.object.select_all(action='DESELECT')
    for d in made: d.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    if len(made) > 1: bpy.ops.object.join()
    j = made[0]; j.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if spec.get('cut'):   # drop everything above a fraction of the height (a stump's ragged top)
        bm = bmesh.new(); bm.from_mesh(j.data); zs = [v.co.z for v in bm.verts]; zc = min(zs) + spec['cut'] * (max(zs) - min(zs))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > zc], context='VERTS'); bm.to_mesh(j.data); bm.free(); j.data.update()
    # origin: ground centre (of the anchor object when given: a trunk, not the whole crown)
    pts = np.array([v.co[:] for v in j.data.vertices]); lo, hi = pts.min(axis=0), pts.max(axis=0)
    if spec.get('anchor'):
        a = bpy.data.objects[spec['anchor']]; ap = np.array([(a.matrix_world @ v.co)[:] for v in a.data.vertices]); low = ap[ap[:, 2] < ap[:, 2].min() + 0.25 * (ap[:, 2].max() - ap[:, 2].min()) * 0.2 + 0.05]; cx, cy = low[:, 0].mean(), low[:, 1].mean()
    else: cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    off = mathutils.Vector((cx, cy, lo[2] if spec.get('ground', True) else 0)); sc = spec.get('scale', 1.0)
    for v in j.data.vertices: v.co = (v.co - off) * sc
    j.data.update()
    for p in j.data.polygons: p.use_smooth = spec.get('smooth', True)
    bpy.ops.export_scene.gltf(filepath=OUT + name + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='AUTO', export_materials='EXPORT', export_animations=False, export_cameras=False, export_lights=False)
    print(f"{name}: tris {tris(j)} size {[round(float(x) * sc, 2) for x in (hi - lo)]} mats {[s.material.name for s in j.material_slots if s.material]} {os.path.getsize(OUT + name + '.glb') // 1024} KB")
    bpy.data.objects.remove(j, do_unlink=True)

def col_objs(cn, skip=()):
    return [o.name for o in bpy.data.collections[cn].all_objects if o.type == 'MESH' and max(o.dimensions) > 0.004 and not any(s in o.name for s in ('ollider',) + tuple(skip))]

YA, YAL = 'Yellow flowered-light green leaved tree', 'leaves mesh.011'
YB, YBL = 'Yellow flowered-light green leaved tree.001', 'leaves mesh.001'
BL, BLL = 'Blue flowered-dark purple leaved tree.001', 'leaves mesh.019'
SPECS = {
    # avenue trees: near (half the leaf cards, grown) and far (a tenth, grown more)
    'tree_a': dict(objs=[YA, YAL], anchor=YA, thin={YAL: (0.42, 1.45)}, dec={YA: 0.45}, cap=1024),
    'tree_a_far': dict(objs=[YA, YAL], anchor=YA, thin={YAL: (0.16, 2.2)}, dec={YA: 0.06}, cap=512, nonormal=True),
    'tree_b': dict(objs=[YB, YBL], anchor=YB, thin={YBL: (0.5, 1.4)}, dec={YB: 0.6}, cap=1024),
    'tree_b_far': dict(objs=[YB, YBL], anchor=YB, thin={YBL: (0.18, 2.1)}, dec={YB: 0.08}, cap=512, nonormal=True),
    'tree_c': dict(objs=[BL, BLL], anchor=BL, thin={BLL: (0.48, 1.4)}, dec={BL: 0.5}, cap=1024),
    'tree_s': dict(objs=['SM_Trunk01', 'SM_Trunk01_Leaves02'], anchor='SM_Trunk01', mat={'M_Leaves01': dict(base=(1, 1, 1, 1))}),
    'maple': dict(objs=['tree'], dec={'*': 0.42}, cap=512),
    'shrub_a': dict(objs=['tree.002'], thin={'tree.002': (0.3, 1.6)}, cap=512, nonormal=True),
    'shrub_b': dict(objs=['tree.001'], thin={'tree.001': (0.3, 1.6)}, cap=512, nonormal=True),
    'grass_patch': dict(objs=['Wild Grass Patch 2'], dec={'*': 0.5}, cap=512, nonormal=True),
    'flower_patch': dict(objs=['Wild White Flower Patch'], dec={'*': 0.6}, cap=256, nonormal=True),
    'banyan_base': dict(objs=['3DModel_Custom'], dec={'*': 0.5}, cut=0.5, cap=1024),
    'palm': dict(objs=['tree.003'], cap=512),
    'fountain': dict(objs=col_objs('A_112f7af5'), dec={'*': 0.08}), 'lamp_post': dict(objs=col_objs('A_5e747606'), dec={'*': 0.3}), 'street_lamp': dict(objs=col_objs('A_58ed8a12')),
    'column_sq': dict(objs=col_objs('A_bf505ca1')), 'column_rd': dict(objs=col_objs('A_e973cb90')), 'balusters': dict(objs=col_objs('A_b25587ca'), dec={'*': 0.05}),
    'archway': dict(objs=col_objs('A_d537b25d')), 'lion': dict(objs=col_objs('A_dc81458e'), dec={'*': 0.4}), 'urn': dict(objs=col_objs('A_7454dd1f'), dec={'*': 0.14}),
    'ceiling_fan': dict(objs=col_objs('A_49742b52'), ground=False), 'bookshelf': dict(objs=col_objs('A_4dfd721d'), dec={'*': 0.06}, smooth=False), 'file_cabinet': dict(objs=col_objs('A_577b2d52'), smooth=False, nonormal=True),
    'paper_stack': dict(objs=col_objs('A_33572ba6')), 'telephone': dict(objs=col_objs('A_a37f8afa'), dec={'*': 0.3}), 'wood_chair': dict(objs=col_objs('A_f2f69551')), 'scooter': dict(objs=col_objs('A_79f39744')),
    'car_toon': dict(objs=col_objs('A_d93bc35f'), dec={'*': 0.12}, nonormal=True, cap=512), 'car_sedan': dict(objs=col_objs('A_63eca016'), nonormal=True, cap=512, smooth=False),
    'bus': dict(objs=[n for n in col_objs('A_a30c8001') if max(bpy.data.objects[n].dimensions) < 16], dec={'*': 0.04}, nonormal=True, cap=512), 'jeep': dict(objs=col_objs('A_8a2cbd0e'), cap=1024),
    'flag_stand': dict(objs=col_objs('A_7b7962d8'), dec={'*': 0.3}), 'buildings': dict(objs=col_objs('A_793f6c36'), smooth=False),
}
for n, sp in SPECS.items():
    if ONLY and n not in ONLY: continue
    try: export(n, sp)
    except Exception as e:
        import traceback; print('FAIL', n, traceback.format_exc()[-600:])
