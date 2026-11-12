"""Mesh builder and toon materials for the village world. Runs inside Blender 5.2.

Every colour is a vertex colour on the `Col` attribute, so the whole world shares a handful of
materials. World units are metres, X right, Y away, Z up. Vehicles face local +X with +Y on their left.
"""
import contextlib
import math

import bmesh
import bpy
from mathutils import Matrix, Vector, geometry

SUN_ELEVATION = 27.0
SUN_AZIMUTH = 142.0  # degrees from +X, counter-clockwise: where the sun sits
HAZE_NEAR, HAZE_FAR, HAZE_MAX = 70.0, 950.0, 0.72
HAZE_COLOR = (0.93, 0.74, 0.58)
INK = (0.035, 0.022, 0.018)


def srgb(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def C(h):
    """Hex colour to linear RGB."""
    h = h.lstrip("#")
    return tuple(srgb(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


def mixc(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def sun_dir():
    """Unit vector pointing from the ground towards the sun."""
    el, az = math.radians(SUN_ELEVATION), math.radians(SUN_AZIMUTH)
    return Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))


# ------------------------------------------------------------------------------- materials
MATS = {}


def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree


def _mix(nt, fac, a, b, blend="MIX"):
    """fac and b may be numbers/tuples or sockets. ShaderNodeMix colour sockets are 6, 7, output 2."""
    mx = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    if isinstance(fac, (int, float)):
        mx.inputs[0].default_value = fac
    else:
        nt.links.new(fac, mx.inputs[0])
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple):
            mx.inputs[i].default_value = (*v, 1.0)
        else:
            nt.links.new(v, mx.inputs[i])
    return mx.outputs[2]


def _ramp(nt, fac, stops, interp="LINEAR"):
    r = _n(nt, "ShaderNodeValToRGB")
    cr = r.color_ramp
    cr.interpolation = interp
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = (*stops[0][1], 1)
    for p, c in stops[1:]:
        e = cr.elements.new(p)
        e.color = (*c, 1)
    nt.links.new(fac, r.inputs[0])
    return r.outputs[0]


def _col(nt):
    return _n(nt, "ShaderNodeAttribute", attribute_name="Col").outputs[0]


def _bands(nt):
    """Sun-lit banding: returns a colour multiplier socket. Sun strength pi makes the value equal cos."""
    d = _n(nt, "ShaderNodeBsdfDiffuse")
    d.inputs[0].default_value = (1, 1, 1, 1)
    s = _n(nt, "ShaderNodeShaderToRGB")
    nt.links.new(d.outputs[0], s.inputs[0])
    shade, mid, lit = (0.44, 0.47, 0.74), (0.80, 0.78, 0.86), (1.0, 0.97, 0.90)
    return _ramp(nt, s.outputs[0], [(0.03, shade), (0.07, mid), (0.30, mid), (0.34, lit)])


def _finish(nt, col, haze=True):
    if haze:
        cam = _n(nt, "ShaderNodeCameraData")
        r = _n(nt, "ShaderNodeMapRange", clamp=True)
        r.inputs[1].default_value, r.inputs[2].default_value = HAZE_NEAR, HAZE_FAR
        r.inputs[3].default_value, r.inputs[4].default_value = 0.0, HAZE_MAX
        nt.links.new(cam.outputs[1], r.inputs[0])
        col = _mix(nt, r.outputs[0], col, HAZE_COLOR)
    e = _n(nt, "ShaderNodeEmission")
    nt.links.new(col, e.inputs[0])
    nt.links.new(e.outputs[0], _n(nt, "ShaderNodeOutputMaterial").inputs[0])


def _world_noise(nt, scale, detail=3.0):
    g = _n(nt, "ShaderNodeNewGeometry")
    t = _n(nt, "ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = scale
    t.inputs["Detail"].default_value = detail
    nt.links.new(g.outputs[0], t.inputs["Vector"])
    return t.outputs[0]


def init_materials():
    """Create the shared materials once per Blender session."""
    MATS.clear()
    # painterly: mottled surfaces for the world
    m, nt = _new("toon")
    mottle = _ramp(nt, _world_noise(nt, 1.6), [(0.32, (0.90, 0.90, 0.90)), (0.68, (1.0, 1.0, 1.0))])
    col = _mix(nt, 1.0, _col(nt), mottle, "MULTIPLY")
    _finish(nt, _mix(nt, 1.0, col, _bands(nt), "MULTIPLY"))
    MATS["toon"] = m

    # clean: paint and metal with a hard sun highlight
    m, nt = _new("clean")
    col = _mix(nt, 1.0, _col(nt), _bands(nt), "MULTIPLY")
    g = _n(nt, "ShaderNodeBsdfGlossy")
    g.inputs[1].default_value = 0.22
    s = _n(nt, "ShaderNodeShaderToRGB")
    nt.links.new(g.outputs[0], s.inputs[0])
    spec = _ramp(nt, s.outputs[0], [(0.55, (0, 0, 0)), (0.62, (0.85, 0.85, 0.85))])
    _finish(nt, _mix(nt, 1.0, col, spec, "ADD"))
    MATS["clean"] = m

    # glow: unlit vertex colour (lamps, far hills)
    m, nt = _new("glow")
    _finish(nt, _col(nt), haze=False)
    MATS["glow"] = m

    # flat: unlit but hazed, for grasses whose triangles have no useful normals
    m, nt = _new("flat")
    _finish(nt, _col(nt))
    MATS["flat"] = m

    # field: unlit crop colour with gusts of wind rolling across it
    m, nt = _new("field")
    g = _n(nt, "ShaderNodeNewGeometry")
    mp = _n(nt, "ShaderNodeMapping")
    nt.links.new(g.outputs[0], mp.inputs[0])
    mp.inputs[3].default_value = (0.05, 0.11, 0.0)
    fc = mp.inputs[1].driver_add("default_value", 0)
    fc.driver.expression = "frame*0.20"
    t = _n(nt, "ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = 1.0
    t.inputs["Detail"].default_value = 2.0
    nt.links.new(mp.outputs[0], t.inputs["Vector"])
    gust = _ramp(nt, t.outputs[0], [(0.38, (0.86, 0.86, 0.84)), (0.66, (1.0, 1.0, 1.0))])
    _finish(nt, _mix(nt, 1.0, _col(nt), gust, "MULTIPLY"))
    MATS["field"] = m

    # ink: inverted-hull outline
    m, nt = _new("ink")
    m.use_backface_culling = True
    m.use_backface_culling_shadow = True  # otherwise the shell shadows the surface it wraps
    rgb = _n(nt, "ShaderNodeRGB")
    rgb.outputs[0].default_value = (*INK, 1)
    _finish(nt, rgb.outputs[0])
    MATS["ink"] = m

    # water: sky colour with drifting highlights
    m, nt = _new("water")
    g = _n(nt, "ShaderNodeNewGeometry")
    mp = _n(nt, "ShaderNodeMapping")
    nt.links.new(g.outputs[0], mp.inputs[0])
    mp.inputs[3].default_value = (0.9, 2.4, 0.0)
    fc = mp.inputs[1].driver_add("default_value", 1)
    fc.driver.expression = "frame*0.02"
    t = _n(nt, "ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = 1.0
    t.inputs["Detail"].default_value = 1.0
    nt.links.new(mp.outputs[0], t.inputs["Vector"])
    a, b, c = C("#3fa3c4"), C("#7fd0dc"), C("#fff4d6")
    _finish(nt, _ramp(nt, t.outputs[0], [(0.36, a), (0.52, b), (0.60, b), (0.625, c), (0.65, b)]))
    MATS["water"] = m

    # sky dome gradient
    m, nt = _new("sky")
    g = _n(nt, "ShaderNodeNewGeometry")
    sep = _n(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(g.outputs[0], sep.inputs[0])
    # Height on the dome, in metres: the gradient reaches full blue a little above the horizon
    r = _n(nt, "ShaderNodeMapRange", clamp=True)
    r.inputs[1].default_value, r.inputs[2].default_value = 0.0, 1050.0
    nt.links.new(sep.outputs[2], r.inputs[0])
    sky = _ramp(nt, r.outputs[0], [(0.0, C("#ffdca8")), (0.13, C("#ffe9c4")), (0.34, C("#a6def0")),
                                   (0.68, C("#55b6ea")), (1.0, C("#2d8fdc"))], "EASE")
    _finish(nt, sky, haze=False)
    MATS["sky"] = m
    return MATS


# ------------------------------------------------------------------------------- scene helpers
def collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def empty(name, parent=None, loc=(0, 0, 0), coll="rigs"):
    o = bpy.data.objects.new(name, None)
    collection(coll).objects.link(o)
    o.empty_display_size = 0.2
    o.location = loc
    o.parent = parent
    return o


def outline(o, t):
    mats = o.data.materials
    mats.append(MATS["ink"])
    m = o.modifiers.new("ink", "SOLIDIFY")
    m.thickness, m.offset = t, 1.0
    m.use_flip_normals = True
    m.use_rim = False
    m.material_offset = len(mats) - 1


def ring_frame(axis):
    a = Vector(axis).normalized()
    u = a.orthogonal().normalized()
    return a, u, a.cross(u).normalized()


# ------------------------------------------------------------------------------- mesh builder
class MB:
    """Collects primitives into one mesh. Set `X` (or use `at`) to place primitives in a local frame."""

    def __init__(self):
        self.V, self.C, self.F, self.M, self.S, self.names = [], [], [], [], [], []
        self.X = Matrix.Identity(4)

    @contextlib.contextmanager
    def at(self, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
        keep = self.X
        from mathutils import Euler
        self.X = keep @ Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(scale, 4)
        yield self
        self.X = keep

    def _slot(self, name):
        if name not in self.names:
            self.names.append(name)
        return self.names.index(name)

    def add(self, verts, faces, col, m="toon", smooth=False):
        i0 = len(self.V)
        X = self.X
        self.V.extend((X @ Vector(v))[:] for v in verts)
        if isinstance(col[0], (int, float)):
            self.C.extend([col] * len(verts))
        else:
            self.C.extend(col)
        slot = self._slot(m)
        for f in faces:
            self.F.append([i0 + k for k in f])
            self.M.append(slot)
            self.S.append(smooth)

    def raw(self, verts, faces, cols, m="flat"):
        """Fast path for scattered foliage: world-space verts, per-vertex colours."""
        i0 = len(self.V)
        self.V.extend(verts)
        self.C.extend(cols)
        slot = self._slot(m)
        for f in faces:
            self.F.append([i0 + k for k in f])
            self.M.append(slot)
            self.S.append(False)

    def box(self, c, s, col, m="toon", top=1.0, smooth=False):
        x, y, z = c
        a, b, h = s[0] / 2, s[1] / 2, s[2] / 2
        t = top
        v = [(x - a, y - b, z - h), (x + a, y - b, z - h), (x + a, y + b, z - h), (x - a, y + b, z - h),
             (x - a * t, y - b * t, z + h), (x + a * t, y - b * t, z + h), (x + a * t, y + b * t, z + h), (x - a * t, y + b * t, z + h)]
        self.add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], col, m, smooth)

    def blob(self, c, r, col, m="toon", e=1.0, nu=16, nv=10, grad=None):
        """Superquadric: e=1 is an ellipsoid, e=0.35 a soft rounded box. grad=(bottom, top) colours."""
        rx, ry, rz = (r, r, r) if isinstance(r, (int, float)) else r
        pw = lambda v, p: math.copysign(abs(v) ** p, v)
        verts, faces, cols = [], [], []
        for j in range(nv + 1):
            lat = -math.pi / 2 + math.pi * j / nv
            for i in range(nu):
                lon = 2 * math.pi * i / nu
                k = pw(math.cos(lat), e)
                z = pw(math.sin(lat), e)
                verts.append((c[0] + rx * k * pw(math.cos(lon), e), c[1] + ry * k * pw(math.sin(lon), e), c[2] + rz * z))
                if grad:
                    cols.append(mixc(grad[0], grad[1], (z + 1) / 2))
        for j in range(nv):
            for i in range(nu):
                a, b = j * nu + i, j * nu + (i + 1) % nu
                faces.append((a, b, b + nu, a + nu))
        self.add(verts, faces, cols if grad else col, m, True)

    def cyl(self, a, b, r, col, m="toon", n=10, r2=None, smooth=True):
        a, b = Vector(a), Vector(b)
        ax, u, w = ring_frame(b - a)
        r2 = r if r2 is None else r2
        verts = []
        for p, rad in ((a, r), (b, r2)):
            for i in range(n):
                t = 2 * math.pi * i / n
                verts.append((p + (u * math.cos(t) + w * math.sin(t)) * rad)[:])
        faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        faces += [tuple(range(n)), tuple(range(n, 2 * n))]
        self.add(verts, faces, col, m, smooth)

    def tube(self, pts, r, col, m="toon", n=7, cols=None):
        """Swept polyline. r may be a list. cols gives one colour per ring, for plaid and stripes."""
        pts = [Vector(p) for p in pts]
        rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
        first = (pts[1] - pts[0]).normalized()
        u = first.orthogonal().normalized()
        verts, vc = [], []
        for k, p in enumerate(pts):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            u = (u - d * u.dot(d)).normalized()
            w = d.cross(u)
            for i in range(n):
                t = 2 * math.pi * i / n
                verts.append((p + (u * math.cos(t) + w * math.sin(t)) * rs[k])[:])
                if cols:
                    vc.append(cols[k])
        faces = []
        for k in range(len(pts) - 1):
            for i in range(n):
                a, b = k * n + i, k * n + (i + 1) % n
                faces.append((a, b, b + n, a + n))
        faces += [tuple(range(n)), tuple(range((len(pts) - 1) * n, len(pts) * n))]
        self.add(verts, faces, vc if cols else col, m, True)

    def lathe(self, prof, col, m="toon", n=24, smooth=True):
        """Revolve (radius, axial) points around local Y. Closed at both ends if radius is 0 there."""
        verts = []
        for r, y in prof:
            for i in range(n):
                t = 2 * math.pi * i / n
                verts.append((r * math.cos(t), y, r * math.sin(t)))
        faces = []
        for k in range(len(prof) - 1):
            for i in range(n):
                a, b = k * n + i, k * n + (i + 1) % n
                faces.append((a, b, b + n, a + n))
        faces += [tuple(range(n)), tuple(range((len(prof) - 1) * n, len(prof) * n))]
        self.add(verts, faces, col, m, smooth)

    def torus(self, c, R, r, col, m="toon", nu=32, nv=8):
        """Ring in the local XZ plane, around Y."""
        verts = []
        for i in range(nu):
            a = 2 * math.pi * i / nu
            ca, sa = math.cos(a), math.sin(a)
            for j in range(nv):
                b = 2 * math.pi * j / nv
                rr = R + r * math.cos(b)
                verts.append((c[0] + rr * ca, c[1] + r * math.sin(b), c[2] + rr * sa))
        faces = []
        for i in range(nu):
            i2 = (i + 1) % nu
            for j in range(nv):
                j2 = (j + 1) % nv
                faces.append((i * nv + j, i2 * nv + j, i2 * nv + j2, i * nv + j2))
        self.add(verts, faces, col, m, True)

    def arc_band(self, c, R, w, a0, a1, t, col, m="toon", n=14):
        """Mudguard: band over a wheel. c=(x, y, z), angles in radians from +X towards +Z."""
        verts = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            ca, sa = math.cos(a), math.sin(a)
            for rr, y in ((R, -w / 2), (R, w / 2), (R + t, w / 2), (R + t, -w / 2)):
                verts.append((c[0] + rr * ca, c[1] + y, c[2] + rr * sa))
        faces = []
        for k in range(n):
            for i in range(4):
                a, b = k * 4 + i, k * 4 + (i + 1) % 4
                faces.append((a, b, b + 4, a + 4))
        faces += [(0, 1, 2, 3), (n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3)]
        self.add(verts, faces, col, m, True)

    def extrude(self, prof, w, col, m="toon", b=0.025, tumble=None, y=0.0):
        """Extrude a side-view (x, z) outline across Y, with bevelled edges.
        tumble=(z_start, z_end, k) pulls the sides inward with height, as on a car cabin."""
        if signed_area(prof) < 0:
            prof = prof[::-1]
        inner = inset(prof, b)
        def squeeze(yy, z):
            if not tumble:
                return yy
            t = max(0.0, min(1.0, (z - tumble[0]) / (tumble[1] - tumble[0])))
            return yy * (1 - tumble[2] * t)
        n = len(prof)
        rings = [(inner, w / 2), (prof, w / 2 - b), (prof, -w / 2 + b), (inner, -w / 2)]
        verts = [(p[0], y + squeeze(yy, p[1]), p[1]) for ring, yy in rings for p in ring]
        faces = []
        for r in range(3):
            for i in range(n):
                a, c = r * n + i, r * n + (i + 1) % n
                faces.append((a, c, c + n, a + n))
        tris = geometry.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in inner]])
        for t in tris:
            faces.append(tuple(t))
            faces.append(tuple(k + 3 * n for k in t[::-1]))
        self.add(verts, faces, col, m, False)

    def build(self, name, parent=None, ink=0.0, recalc=True, coll="world"):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.V, [], self.F)
        me.polygons.foreach_set("material_index", self.M)
        me.polygons.foreach_set("use_smooth", self.S)
        attr = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        flat = [0.0] * (len(self.C) * 4)
        for i, c in enumerate(self.C):
            flat[i * 4], flat[i * 4 + 1], flat[i * 4 + 2], flat[i * 4 + 3] = c[0], c[1], c[2], 1.0
        attr.data.foreach_set("color", flat)
        me.update()
        if recalc:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        for n in self.names:
            me.materials.append(MATS[n])
        o = bpy.data.objects.new(name, me)
        collection(coll).objects.link(o)
        o.parent = parent
        if ink:
            outline(o, ink)
        return o


def signed_area(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2


def inset(p, d):
    """Move each vertex of a counter-clockwise outline inward by about d."""
    out, n = [], len(p)
    for i in range(n):
        ax, az = p[i - 1]
        bx, bz = p[i]
        cx, cz = p[(i + 1) % n]
        e1 = Vector((bx - ax, bz - az)).normalized()
        e2 = Vector((cx - bx, cz - bz)).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        m = n1 + n2
        m = m.normalized() if m.length > 1e-6 else n1
        k = min(2.0, 1.0 / max(0.3, m.dot(n1)))
        out.append((bx + m.x * d * k, bz + m.y * d * k))
    return out


# ------------------------------------------------------------------------------- scene set-up
def setup_scene(w=1920, h=1080, fps=24, samples=16):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y, s.render.fps = w, h, fps
    s.eevee.taa_render_samples = samples
    s.eevee.use_raytracing = False
    s.eevee.use_shadows = True
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.render.film_transparent = False
    wd = bpy.data.worlds.new("World")
    s.world = wd
    wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    init_materials()
    sd = bpy.data.lights.new("sun", "SUN")
    sd.energy = math.pi
    sd.color = (1, 1, 1)
    sd.angle = math.radians(1.2)
    so = bpy.data.objects.new("sun", sd)
    collection("light").objects.link(so)
    so.rotation_euler = sun_dir().to_track_quat("Z", "Y").to_euler()
    return s


def make_camera(lens=35):
    d = bpy.data.cameras.new("cam")
    d.lens = lens
    d.clip_start, d.clip_end = 0.1, 4000
    o = bpy.data.objects.new("cam", d)
    collection("light").objects.link(o)
    bpy.context.scene.camera = o
    return o


def aim(cam, loc, target):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
