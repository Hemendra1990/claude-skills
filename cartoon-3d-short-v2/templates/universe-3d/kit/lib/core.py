"""Whyalaya universe: shared geometry, materials, eyes and render setup (Blender 5.2, EEVEE)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Quaternion, noise

TAU = math.tau


def srgb(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()


def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    return link(e, parent)


def mesh_obj(name, verts, faces, mat=None, parent=None, smooth=True, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if mat:
        me.materials.append(mat)
    return link(ob, parent)


def set_verts(ob, verts):
    me = ob.data
    flat = [c for v in verts for c in v]
    me.vertices.foreach_set('co', flat)
    me.update()


# ---------------------------------------------------------------- geometry
def catmull(pts, n):
    """Even-ish samples along a Catmull-Rom spline through pts."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    segs = len(P) - 3
    out = []
    for i in range(n):
        u = i / (n - 1) * segs
        k = min(int(u), segs - 1)
        t = u - k
        a, b, c, d = P[k:k + 4]
        out.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t * t * t))
    return out


def lerp_profile(prof, s):
    for (s0, r0), (s1, r1) in zip(prof, prof[1:]):
        if s <= s1:
            t = (s - s0) / max(s1 - s0, 1e-6)
            t = t * t * (3 - 2 * t)
            return r0 + (r1 - r0) * t
    return prof[-1][1]


def tube_verts(path, radius, sides=40, caps=7, up=(0, 1, 0), squash=1.0):
    """Rounded tube. radius: callable(s in 0..1). Returns (verts, faces, param) with param = s per vertex."""
    n = len(path)
    tangents = [(path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized() for i in range(n)]
    frames = []
    up = Vector(up)
    prev = None
    for t in tangents:
        if prev is None:
            a = up - t * up.dot(t)
            if a.length < 1e-4:
                a = Vector((1, 0, 0)) - t * t.x
        else:
            a = prev - t * prev.dot(t)
        a.normalize()
        prev = a
        frames.append((a, t.cross(a).normalized()))
    rings = []  # (centre, a, b, r, s)
    for k in range(caps, 0, -1):
        ph = k / (caps + 1) * math.pi / 2
        r = radius(0)
        rings.append((path[0] - tangents[0] * r * math.sin(ph), *frames[0], r * math.cos(ph), 0.0))
    for i in range(n):
        s = i / (n - 1)
        rings.append((path[i], *frames[i], radius(s), s))
    for k in range(1, caps + 1):
        ph = k / (caps + 1) * math.pi / 2
        r = radius(1)
        rings.append((path[-1] + tangents[-1] * r * math.sin(ph), *frames[-1], r * math.cos(ph), 1.0))
    verts, param = [], []
    for c, a, b, r, s in rings:
        for j in range(sides):
            th = j / sides * TAU
            verts.append(c + a * (math.cos(th) * r * squash) + b * (math.sin(th) * r))
            param.append(s)
    faces = []
    m = len(rings)
    for i in range(m - 1):
        for j in range(sides):
            k = (j + 1) % sides
            faces.append((i * sides + j, i * sides + k, (i + 1) * sides + k, (i + 1) * sides + j))
    r0 = radius(0)
    tip0 = path[0] - tangents[0] * r0
    tip1 = path[-1] + tangents[-1] * radius(1)
    i0 = len(verts); verts.append(tip0); param.append(0.0)
    i1 = len(verts); verts.append(tip1); param.append(1.0)
    for j in range(sides):
        k = (j + 1) % sides
        faces.append((i0, k, j))
        faces.append((i1, (m - 1) * sides + j, (m - 1) * sides + k))
    return verts, faces, param


def tube(name, pts, prof, mat=None, parent=None, n=80, sides=32):
    path = catmull(pts, n)
    v, f, p = tube_verts(path, lambda s: lerp_profile(prof, s), sides)
    ob = mesh_obj(name, v, f, mat, parent)
    fix_normals(ob)
    return ob


def fix_normals(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()


def lathe(name, prof, mat=None, parent=None, sides=64, loc=(0, 0, 0), gap=None, thick=0.0):
    """prof: list of (radius, z). gap: (centre_angle, half_width) leaves an opening; angle 0 = front (-Y)."""
    angs = []
    if gap:
        c, w = gap
        a0, a1 = c + w, c + TAU - w
        angs = [a0 + (a1 - a0) * j / sides for j in range(sides + 1)]
    else:
        angs = [j / sides * TAU for j in range(sides)]
    m = len(angs)
    verts = [(math.sin(a) * r, -math.cos(a) * r, z) for r, z in prof for a in angs]
    faces = []
    for i in range(len(prof) - 1):
        for j in range(m - 1 if gap else m):
            k = (j + 1) % m
            faces.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j))
    ob = mesh_obj(name, verts, faces, mat, parent, loc=loc)
    fix_normals(ob)
    if thick:
        md = ob.modifiers.new('solid', 'SOLIDIFY'); md.thickness = thick; md.offset = 0
    return ob


def sphere(name, r, mat=None, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), seg=48, rings=24):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc; ob.scale = scale
    if mat:
        me.materials.append(mat)
    return link(ob, parent)


def dome(name, r, cut, mat=None, parent=None, loc=(0, 0, 0), seg=40, rings=14, scale=(1, 1, 1)):
    """Spherical cap around +Z covering polar angle 0..cut."""
    verts = [(0, 0, r)]
    for i in range(1, rings + 1):
        ph = cut * i / rings
        for j in range(seg):
            th = j / seg * TAU
            verts.append((r * math.sin(ph) * math.cos(th), r * math.sin(ph) * math.sin(th), r * math.cos(ph)))
    faces = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(rings - 1):
        a, b = 1 + i * seg, 1 + (i + 1) * seg
        for j in range(seg):
            k = (j + 1) % seg
            faces.append((a + j, b + j, b + k, a + k))
    ob = mesh_obj(name, verts, faces, mat, parent, loc=loc)
    ob.scale = scale
    return ob


def torus(name, R, r, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=96, sides=16, arc=TAU, a0=0.0, scale=(1, 1, 1)):
    full = abs(arc - TAU) < 1e-6
    n = seg if full else seg + 1
    verts = []
    for i in range(n):
        u = a0 + arc * i / seg
        for j in range(sides):
            v = j / sides * TAU
            verts.append(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v)))
    faces = []
    for i in range(seg):
        i2 = (i + 1) % n
        for j in range(sides):
            k = (j + 1) % sides
            faces.append((i * sides + j, i2 * sides + j, i2 * sides + k, i * sides + k))
    ob = mesh_obj(name, verts, faces, mat, parent, loc=loc)
    ob.rotation_euler = rot; ob.scale = scale
    return ob


def rbox(name, size, bevel, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=4):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=seg, affect='EDGES', profile=0.5)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc; ob.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    link(ob, parent)
    wn = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
    return ob


def superellipsoid(ru, e=0.35, seg=64, rings=40):
    def sp(c, p):
        return math.copysign(abs(c) ** p, c)
    verts, faces = [], []
    for i in range(rings + 1):
        v = -math.pi / 2 + math.pi * i / rings
        for j in range(seg):
            u = -math.pi + TAU * j / seg
            verts.append(Vector((ru[0] * sp(math.cos(v), e) * sp(math.cos(u), e),
                                 ru[1] * sp(math.cos(v), e) * sp(math.sin(u), e),
                                 ru[2] * sp(math.sin(v), e))))
    for i in range(rings):
        for j in range(seg):
            k = (j + 1) % seg
            faces.append((i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j))
    return verts, faces


# ---------------------------------------------------------------- materials
_MATS = {}


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out


def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def pbr(name, color, rough=0.4, metal=0.0, emit=None, es=0.0, coat=0.0, sheen=0.0, spec=0.5):
    if name in _MATS:
        return _MATS[name]
    m, nt, out = _new(name)
    b = _n(nt, 'ShaderNodeBsdfPrincipled')
    I = b.inputs
    I['Base Color'].default_value = srgb(color) if isinstance(color, str) else color
    I['Roughness'].default_value = rough
    I['Metallic'].default_value = metal
    I['Coat Weight'].default_value = coat
    I['Coat Roughness'].default_value = 0.08
    I['Sheen Weight'].default_value = sheen
    I['Specular IOR Level'].default_value = spec
    if emit:
        I['Emission Color'].default_value = srgb(emit)
        I['Emission Strength'].default_value = es
    nt.links.new(b.outputs[0], out.inputs[0])
    _MATS[name] = m
    return m


def glow(name, color, strength=4.0):
    if name in _MATS:
        return _MATS[name]
    m, nt, out = _new(name)
    e = _n(nt, 'ShaderNodeEmission')
    e.inputs[0].default_value = srgb(color)
    e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    _MATS[name] = m
    return m


def _ramp(nt, stops):
    r = _n(nt, 'ShaderNodeValToRGB')
    el = r.color_ramp.elements
    while len(el) > 1:
        el.remove(el[-1])
    el[0].position, el[0].color = stops[0][0], srgb(stops[0][1])
    for p, c in stops[1:]:
        e = el.new(p); e.color = srgb(c)
    return r


def glass(name, stops, z0, z1, opacity=0.42, edge=0.97, es=0.22, rough=0.06, axis='Z', bump=0.0, bscale=6.0):
    """Blown-glass shell: see-through when facing the lens, solid and bright on the rim. Gradient along object axis."""
    if name in _MATS:
        return _MATS[name]
    m, nt, out = _new(name)
    tc = _n(nt, 'ShaderNodeTexCoord')
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    mr = _n(nt, 'ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = z0
    mr.inputs['From Max'].default_value = z1
    nt.links.new(sep.outputs[axis], mr.inputs['Value'])
    rp = _ramp(nt, stops)
    nt.links.new(mr.outputs[0], rp.inputs[0])
    b = _n(nt, 'ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = 1.0
    b.inputs['Coat Roughness'].default_value = 0.03
    nt.links.new(rp.outputs[0], b.inputs['Base Color'])
    nt.links.new(rp.outputs[0], b.inputs['Emission Color'])
    lw = _n(nt, 'ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.5
    er = _n(nt, 'ShaderNodeMapRange')
    er.inputs['From Min'].default_value = 0.25
    er.inputs['From Max'].default_value = 0.95
    er.inputs['To Min'].default_value = es * 0.45
    er.inputs['To Max'].default_value = es * 3.2
    nt.links.new(lw.outputs['Facing'], er.inputs['Value'])
    nt.links.new(er.outputs[0], b.inputs['Emission Strength'])
    if bump:
        nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bscale
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        bp = _n(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.1
        nt.links.new(nz.outputs[0], bp.inputs['Height'])
        nt.links.new(bp.outputs[0], b.inputs['Normal'])
    op = _n(nt, 'ShaderNodeMapRange')
    op.inputs['From Min'].default_value = 0.1
    op.inputs['From Max'].default_value = 0.85
    op.inputs['To Min'].default_value = opacity
    op.inputs['To Max'].default_value = edge
    nt.links.new(lw.outputs['Facing'], op.inputs['Value'])
    tr = _n(nt, 'ShaderNodeBsdfTransparent')
    mx = _n(nt, 'ShaderNodeMixShader')
    nt.links.new(op.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.surface_render_method = 'DITHERED'
    _MATS[name] = m
    return m


def enamel(name, base, accent, crack='#2a1650', bands=(), rough=0.18, scale=5.0):
    """Glazed ceramic with crazing lines and painted bands. bands: [(z0, z1, color)] in object space."""
    if name in _MATS:
        return _MATS[name]
    m, nt, out = _new(name)
    tc = _n(nt, 'ShaderNodeTexCoord')
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    rp = _ramp(nt, [(0.35, base), (0.68, accent)])
    nt.links.new(nz.outputs[0], rp.inputs[0])
    col = rp.outputs[0]

    def mix(fac, a, b_rgb):
        mx = _n(nt, 'ShaderNodeMix', data_type='RGBA')
        nt.links.new(fac, mx.inputs[0])
        nt.links.new(a, mx.inputs[6])
        mx.inputs[7].default_value = b_rgb
        return mx.outputs[2]

    def step(sock, lo, hi):
        a = _n(nt, 'ShaderNodeMath', operation='GREATER_THAN'); a.inputs[1].default_value = lo
        b = _n(nt, 'ShaderNodeMath', operation='LESS_THAN'); b.inputs[1].default_value = hi
        c = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
        nt.links.new(sock, a.inputs[0]); nt.links.new(sock, b.inputs[0])
        nt.links.new(a.outputs[0], c.inputs[0]); nt.links.new(b.outputs[0], c.inputs[1])
        return c.outputs[0]

    for z0, z1, c in bands:
        col = mix(step(sep.outputs['Z'], z0, z1), col, srgb(c))
    vo = _n(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    cr = _n(nt, 'ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.004; cr.inputs['From Max'].default_value = 0.022
    cr.inputs['To Min'].default_value = 0.55; cr.inputs['To Max'].default_value = 0.0
    nt.links.new(vo.outputs['Distance'], cr.inputs['Value'])
    col = mix(cr.outputs[0], col, srgb(crack))
    b = _n(nt, 'ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = 0.8
    nt.links.new(col, b.inputs['Base Color'])
    nt.links.new(col, b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.06
    bp = _n(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.05
    nt.links.new(vo.outputs['Distance'], bp.inputs['Height'])
    nt.links.new(bp.outputs[0], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
    _MATS[name] = m
    return m


def noisy(name, c0, c1, scale=4.0, rough=0.6, bump=0.4, stretch=(1, 1, 1), coat=0.0, metal=0.0, es=0.0):
    """Two-tone procedural surface (wood with stretch, snow, straw, stone, velvet)."""
    if name in _MATS:
        return _MATS[name]
    m, nt, out = _new(name)
    tc = _n(nt, 'ShaderNodeTexCoord')
    mp = _n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 4
    nt.links.new(mp.outputs[0], nz.inputs['Vector'])
    rp = _ramp(nt, [(0.32, c0), (0.7, c1)])
    nt.links.new(nz.outputs[0], rp.inputs[0])
    b = _n(nt, 'ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Metallic'].default_value = metal
    nt.links.new(rp.outputs[0], b.inputs['Base Color'])
    if es:
        nt.links.new(rp.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = es
    bp = _n(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.08
    nt.links.new(nz.outputs[0], bp.inputs['Height'])
    nt.links.new(bp.outputs[0], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0])
    _MATS[name] = m
    return m


# ---------------------------------------------------------------- eyes
class Eye:
    """Bead eye: porcelain rim, glossy dark dome, iris ring, two catchlights, shell-coloured lids. Faces -Y."""

    def __init__(self, name, r, iris, lidmat, parent, loc, tilt=0.0, yaw=0.0):
        self.r = r
        self.root = empty(name, loc, parent)
        self.root.rotation_euler = (0, tilt, yaw)
        white = pbr('eye_white', '#FFF6E8', 0.15, coat=1.0, emit='#FFF6E8', es=0.25)
        dark = pbr('eye_dark', '#0B0620', 0.03, coat=1.0, spec=0.8)
        sphere(name + 'w', r, white, self.root, scale=(1, 0.55, 1))
        self.gaze = empty(name + 'g', (0, 0, 0), self.root)
        sphere(name + 'd', r * 0.68, dark, self.gaze, loc=(0, -r * 0.34, 0), scale=(1, 0.52, 1))
        torus(name + 'i', r * 0.47, r * 0.075, glow('iris_' + iris, iris, 2.2), self.gaze,
              loc=(0, -r * 0.66, 0), rot=(math.pi / 2, 0, 0), seg=48, sides=8)
        cl = glow('catch', '#FFFFFF', 5.0)
        rbox(name + 'c1', (r * 0.2, r * 0.04, r * 0.2), r * 0.05, cl, self.gaze, loc=(-r * 0.24, -r * 0.73, r * 0.24), rot=(0, 0.35, 0))
        sphere(name + 'c2', r * 0.055, cl, self.gaze, loc=(r * 0.22, -r * 0.72, -r * 0.2), seg=12, rings=6)
        self.top = empty(name + 't', (0, 0, 0), self.root)
        self.bot = empty(name + 'b', (0, 0, 0), self.root)
        up = dome(name + 'lu', r * 1.075, 1.42, lidmat, self.top, scale=(1, 0.64, 1))
        lo = dome(name + 'ld', r * 1.07, 1.2, lidmat, self.bot, scale=(1, 0.64, 1))
        lo.rotation_euler = (math.pi, 0, 0)
        self.set()

    def set(self, open_=1.0, look=(0.0, 0.0), squint=0.0, slant=0.0, wide=1.0):
        # upper lid pole starts pointing up/back and rotates forward (about X) to close
        up = -0.95 + (1 - open_) * 2.55
        self.top.rotation_euler = (up, slant, 0)
        self.bot.rotation_euler = (0.96 - squint * 1.65, -slant * 0.4, 0)
        self.gaze.rotation_euler = (look[1] * 0.45, 0, look[0] * 0.5)
        self.root.scale = (wide, wide, wide)


# ---------------------------------------------------------------- lights, world, render
def area(name, loc, target, color, power, size, parent=None, shadow=True):
    l = bpy.data.lights.new(name, 'AREA')
    l.color = srgb(color)[:3]; l.energy = power; l.size = size
    l.use_shadow = shadow
    ob = bpy.data.objects.new(name, l)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return link(ob, parent)


def point(name, loc, color, power, parent=None, radius=0.2, shadow=False):
    l = bpy.data.lights.new(name, 'POINT')
    l.color = srgb(color)[:3]; l.energy = power; l.shadow_soft_size = radius
    l.use_shadow = shadow
    ob = bpy.data.objects.new(name, l)
    ob.location = loc
    return link(ob, parent)


def sun(name, direction, color, power, angle=0.05):
    l = bpy.data.lights.new(name, 'SUN')
    l.color = srgb(color)[:3]; l.energy = power; l.angle = angle
    ob = bpy.data.objects.new(name, l)
    ob.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    return link(ob)


def sky(stops, strength=1.0, stars=0.0):
    w = bpy.data.worlds.new('sky')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    tc = _n(nt, 'ShaderNodeTexCoord')
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    mr = _n(nt, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.25; mr.inputs['From Max'].default_value = 0.8
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nz = _n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 5
    nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
    ad = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); ad.inputs[1].default_value = 0.5; ad.inputs[2].default_value = -0.25
    nt.links.new(nz.outputs[0], ad.inputs[0])
    su = _n(nt, 'ShaderNodeMath', operation='ADD')
    nt.links.new(mr.outputs[0], su.inputs[0]); nt.links.new(ad.outputs[0], su.inputs[1])
    rp = _ramp(nt, stops)
    nt.links.new(su.outputs[0], rp.inputs[0])
    bg = _n(nt, 'ShaderNodeBackground')
    bg.inputs[1].default_value = strength
    nt.links.new(rp.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])


def camera(loc, target, lens=45.0, dof=None, fstop=1.8, roll=0.0):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        c = bpy.data.cameras.new('cam')
        cam = link(bpy.data.objects.new('cam', c))
        sc.camera = cam
    cam.location = loc
    q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_euler = q.to_euler()
    cam.data.lens = lens
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.sensor_height = 36.0
    cam.data.dof.use_dof = dof is not None
    if dof is not None:
        cam.data.dof.focus_distance = dof
        cam.data.dof.aperture_fstop = fstop
    return cam


def setup_render(w=1080, h=1920, samples=48, bloom=0.55, threshold=1.15, exposure=0.0, look='Medium High Contrast'):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = samples
    sc.eevee.use_raytracing = True
    sc.eevee.ray_tracing_method = 'SCREEN'
    sc.eevee.use_shadows = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    vs = sc.view_settings
    vs.view_transform = 'Khronos PBR Neutral'
    vs.exposure = exposure
    # compositor: bloom
    g = bpy.data.node_groups.new('comp', 'CompositorNodeTree')
    g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = g.nodes.new('CompositorNodeRLayers')
    gl = g.nodes.new('CompositorNodeGlare')
    gl.inputs['Type'].default_value = 'Bloom'
    gl.inputs['Quality'].default_value = 'High'
    gl.inputs['Threshold'].default_value = threshold
    gl.inputs['Strength'].default_value = bloom
    gl.inputs['Size'].default_value = 0.55
    gl.inputs['Saturation'].default_value = 1.0
    out = g.nodes.new('NodeGroupOutput')
    g.links.new(rl.outputs['Image'], gl.inputs['Image'])
    g.links.new(gl.outputs['Image'], out.inputs[0])
    sc.compositing_node_group = g


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- text
FONT = '/Users/hemendra/.claude/skills/_katoon_original/fonts/Baloo2-ExtraBold.ttf'


def text(name, body, size, face_mat, side_mat=None, parent=None, loc=(0, 0, 0), depth=0.09, bevel=0.012, rot=(math.pi / 2, 0, 0), align='CENTER', outline=None, outline_w=0.03):
    """Extruded bevelled word standing upright, facing -Y. outline: material for a fat backing shell."""
    f = bpy.data.fonts.load(FONT, check_existing=True)
    root = empty(name, loc, parent)
    def make(nm, mat, off, ext, bev, y):
        cu = bpy.data.curves.new(nm, 'FONT')
        cu.body = body; cu.font = f; cu.size = size
        cu.align_x = align; cu.align_y = 'CENTER'
        cu.extrude = ext; cu.bevel_depth = bev; cu.bevel_resolution = 3; cu.offset = off
        cu.materials.append(mat)
        ob = bpy.data.objects.new(nm, cu)
        ob.rotation_euler = rot; ob.location = (0, y, 0)
        return link(ob, root)
    make(name + 'f', face_mat, 0.0, depth * size, bevel * size, 0)
    if outline:
        make(name + 'o', outline, outline_w * size, depth * size * 0.8, bevel * size, depth * size * 0.55)
    if side_mat:
        make(name + 's', side_mat, 0.008 * size, depth * size * 0.9, bevel * size, depth * size * 1.0)
    return root
