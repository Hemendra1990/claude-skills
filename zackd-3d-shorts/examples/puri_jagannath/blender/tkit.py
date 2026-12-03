"""Temple geometry helpers, copied from the Lingaraj build (examples/lingaraj/blender/temple.py) so this short does not
depend on that file's hard-coded paths. Kalinga parts: ratha plan, rekha spire, pidha hall, amalaka, lathe."""
import math, os, sys
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import bpy, bmesh
from mathutils import Vector
import zd_compat as zc
import material_setup as ms

def obj_from_bm(name, bm, mat=None, smooth=False, collection=None):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    zc.link_object(ob, collection)
    if mat:
        ms.assign(ob, mat)
    return ob


def box(name, size, location, mat, collection=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
        v.co.z += size[2] / 2.0
    ob = obj_from_bm(name, bm, mat, collection=collection)
    ob.location = location
    return ob


def loft(bm, rings):
    """rings: list of lists of Vector, all the same length. Adds the side faces, and caps the top ring."""
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vr, vr[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(vr[-1])
    return vr


def ratha_outline(half, steps):
    """Square plan with stepped projections on each face (the 'ratha' plan of Kalinga temples).
    steps: [(inset from the corner along the face, how far it projects outward), ...] from the corner inward."""
    pts = []
    for face in range(4):
        ang = face * math.pi / 2.0
        ca, sa = math.cos(ang), math.sin(ang)
        prof = [(-half, 0.0)]
        x = -half
        depth = 0.0
        for inset, out in steps:
            x += inset
            prof.append((x, depth))
            depth = out
            prof.append((x, depth))
        mirror = [(-px, d) for px, d in reversed(prof)]
        for px, d in prof + mirror:
            lx, ly = px, half + d
            pts.append(Vector((lx * ca - ly * sa, lx * sa + ly * ca, 0.0)))
    out = []
    for p in pts:                                   # drop repeated points at the face joins
        if not out or (p - out[-1]).length > 1e-6:
            out.append(p)
    if (out[0] - out[-1]).length < 1e-6:
        out.pop()
    return out


def ring_at(outline, scale, z):
    return [Vector((p.x * scale, p.y * scale, z)) for p in outline]


def ribbed_disc(name, radius, height, ribs, mat, collection=None, squash=0.78):
    """Amalaka: a flattened disc with vertical ribs round its rim."""
    bm = bmesh.new()
    seg = ribs * 4
    rings = []
    for k in range(9):
        t = k / 8.0
        z = height * t
        bulge = math.sin(math.pi * t) ** 0.6
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            r = radius * (squash + (1 - squash) * bulge) * (1.0 + 0.07 * math.cos(ribs * a))
            ring.append(Vector((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    vr = loft(bm, rings)
    bm.faces.new(list(reversed(vr[0])))
    return obj_from_bm(name, bm, mat, smooth=True, collection=collection)


def lathe(name, profile, mat, seg=24, collection=None):
    """Turned shape from (radius, z) pairs: pots, caps, domes."""
    bm = bmesh.new()
    rings = [[Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)]
             for r, z in profile]
    vr = loft(bm, rings)
    bm.faces.new(list(reversed(vr[0])))
    return obj_from_bm(name, bm, mat, smooth=True, collection=collection)


def rekha_tower(name, base, height, mat, collection=None, crown=True, detail=True):
    """Curved Kalinga spire: straight wall, then a spire curving inward, a neck, a ribbed disc, a cap and a pot.
    'height' is measured to the top of the pot."""
    half = base / 2.0 * 0.9
    outline = ratha_outline(half, [(half * 0.30, half * 0.05), (half * 0.30, half * 0.11)])
    wall_top = height * 0.30
    spire_top = height * 0.80
    bm = bmesh.new()
    rings = [ring_at(outline, 1.06, 0.0), ring_at(outline, 1.06, height * 0.03), ring_at(outline, 1.0, height * 0.035)]
    course = max(0.42, height / 100.0)
    z = height * 0.035
    while z < spire_top - course:
        if z < wall_top:
            s = 1.0
        else:
            t = (z - wall_top) / (spire_top - wall_top)
            s = 1.0 - 0.56 * (t ** 2.1)
        lip = course * 0.82
        rings += [ring_at(outline, s, z), ring_at(outline, s, z + lip),
                  ring_at(outline, s * 0.982, z + lip), ring_at(outline, s * 0.982, z + course)]
        z += course
    rings.append(ring_at(outline, 0.44, spire_top))
    loft(bm, rings)
    tower = obj_from_bm(name, bm, mat, collection=collection)
    parts = [tower]
    if crown:
        neck_r = half * 0.40
        parts.append(_at(lathe(name + " neck", [(neck_r, 0.0), (neck_r, height * 0.035)], mat, 20, collection), tower, spire_top))
        disc_h = height * 0.07
        parts.append(_at(ribbed_disc(name + " amalaka", half * 0.80, disc_h, 16 if detail else 10, mat, collection), tower,
                         spire_top + height * 0.03))
        cap_z = spire_top + height * 0.03 + disc_h
        parts.append(_at(lathe(name + " cap", [(half * 0.62, 0.0), (half * 0.55, height * 0.012), (half * 0.30, height * 0.03),
                                               (half * 0.12, height * 0.036)], mat, 24, collection), tower, cap_z))
        pot_z = cap_z + height * 0.034
        pot_h = height - pot_z
        parts.append(_at(lathe(name + " pot", [(half * 0.10, 0.0), (half * 0.26, pot_h * 0.25), (half * 0.30, pot_h * 0.5),
                                               (half * 0.20, pot_h * 0.78), (half * 0.07, pot_h * 0.88), (half * 0.11, pot_h * 0.95),
                                               (half * 0.02, pot_h)], mat, 20, collection), tower, pot_z))
    return tower, parts


def _at(ob, parent, z):
    ob.parent = parent
    ob.location = (0.0, 0.0, z)
    return ob


def pidha_hall(name, lx, ly, height, tiers, mat, collection=None, wall_frac=0.34, crown=True):
    """Hall with a stepped pyramid roof. tiers: slab counts from the bottom tier up, e.g. (9, 7)."""
    wall_h = height * wall_frac
    body = box(name, (lx, ly, wall_h), (0, 0, 0), mat, collection)
    roof_h = height * (0.46 if crown else 0.6)
    total = sum(tiers) + (len(tiers) - 1) * 1.6
    unit = roof_h / total
    z = wall_h
    s = 1.04
    for ti, n in enumerate(tiers):
        for k in range(n):
            slab = box("%s slab %d.%d" % (name, ti, k), (lx * s, ly * s, unit * 0.78), (0, 0, z), mat, collection)
            slab.parent = body
            z += unit
            s -= 0.82 / (sum(tiers) + 2)
        if ti < len(tiers) - 1:
            rec = box("%s recess %d" % (name, ti), (lx * s * 0.86, ly * s * 0.86, unit * 1.6), (0, 0, z), mat, collection)
            rec.parent = body
            z += unit * 1.6
    if crown:
        r = min(lx, ly) * s * 0.42
        left = height - z
        _at(lathe(name + " bell", [(r * 1.15, 0.0), (r * 1.2, left * 0.12), (r * 0.9, left * 0.3), (r * 0.6, left * 0.36)],
                  mat, 24, collection), body, z)
        _at(ribbed_disc(name + " disc", r * 0.95, left * 0.22, 12, mat, collection), body, z + left * 0.36)
        _at(lathe(name + " pot", [(r * 0.2, 0.0), (r * 0.5, left * 0.1), (r * 0.45, left * 0.22), (r * 0.12, left * 0.34),
                                  (r * 0.03, left * 0.42)], mat, 18, collection), body, z + left * 0.58)
    return body


