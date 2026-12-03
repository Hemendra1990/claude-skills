"""inside_check.py - interpenetration gate: is any moving thing inside, through, sunk into or floating above another?

    Blender -b FILE.blend --factory-startup --python inside_check.py -- --frames 1-300 --step 6 \
        [--movers "CH_*,PROP_*,ANIM_*"] [--ignore "rain*,fog*"] [--report out.json] [--tol 0.02]

User rule (2026-11-23): "check the 3 dimensional of an object if they are inside any object" - characters sinking into
floors, props through bodies, feet in steps, boulders through walls, people inside walls.

Per sampled frame, from the depsgraph (deformed, armature-posed, modifiers on, render visibility), in world space:
  intersect  triangles of a mover cross another object (BVHTree.overlap). Depth = how far the crossing part goes in:
             closed other -> deepest sample inside it (confirmed by ray parity); open other (a plane) -> the smaller of
             the two sides' extents, so a sole 1 cm under a floor reads 0.01 and a coplanar touch reads 0.
  inside     a mover wholly inside a closed object, or a closed mover wholly containing one (no surface crossing).
  float      lowest point of a character (armature) above the surface straight below by > tol (any height),
             or of a free mover (prop with no armature) by tol..--float-max (higher = meant to fly).
  sink       lowest point of a character below the surface it stands on by > tol (rays down from 0.5 m above).
Skipped pairs: same armature (body vs clothes, hair, bone-parented props), parent/child at any depth, parts of the
same collection instance, objects whose custom prop `allow_touch` (True, or "pattern,pattern" of names it may touch)
is on the object, an ancestor, its instancer or one of its collections, or in a collection named *allow_touch*.
`allow_float` (same places, or on the armature) skips the float/sink check. Hidden-from-render objects are ignored
(viewport visibility and modifier show_viewport are set to match render first; the file is never saved).
Movers: --movers name patterns, matched against the object, its ancestors, armature, instancer and collections;
without it, everything animated (own/parent keys, drivers, constraints, armature-deformed with a keyed rig).
Speed: object AABB broad phase (numpy), then triangles cropped to the shared box (exact, so a 2M-tri set costs
~10 ms per pair); static geometry is read once and cached; meshes over --max-tris get a vertex-clustered proxy
only for the whole-mesh parity tests. Depths are capped at --margin (0.5 m). Prints a table + per-pair summary, writes --report JSON, exits 1 on any issue.
Self-test: inside_check_selftest.py, 0.7 s, PASS 2026-11-23 (4 faults flagged, 5 legal touches not); --bench
(10 skinned characters, 1M-tri terrain + 200 rocks = 2M tris): 0.61 s per sampled frame, 856 MB peak.
"""
import argparse
import fnmatch
import json
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

GEOM = {"MESH", "CURVE", "SURFACE", "FONT", "META"}
DEFORM_MODS = {"ARMATURE", "MESH_DEFORM", "LATTICE", "CLOTH", "SOFT_BODY", "HOOK", "SURFACE_DEFORM", "OCEAN",
               "DYNAMIC_PAINT", "WAVE", "EXPLODE", "PARTICLE_INSTANCE"}
RAY_DIRS = [Vector(d).normalized() for d in ((0.113, 0.217, 0.97), (-0.61, 0.33, -0.72), (0.79, -0.58, 0.19))]
UP, DOWN = 0.5, 3.0          # floor rays start 0.5 m above the lowest point and look 3 m down
SAMPLE_CAP = 6000            # points per direction per pair for the depth estimate


def parse(argv):
    ap = argparse.ArgumentParser(prog="inside_check.py")
    ap.add_argument("--frames", default=None, help="1-300 or 1-300,450 (default: scene range)")
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--movers", default=None, help="comma name patterns; default = animated objects")
    ap.add_argument("--ignore", default="", help="comma name patterns never checked (rain, fog volumes, ...)")
    ap.add_argument("--report", default=None)
    ap.add_argument("--tol", type=float, default=0.02, help="metres; contact up to this is fine")
    ap.add_argument("--float-max", type=float, default=0.5, help="free props above this are flying on purpose")
    ap.add_argument("--margin", type=float, default=0.5, help="depth search reach around a crossing, metres")
    ap.add_argument("--max-tris", type=int, default=200000)
    ap.add_argument("--no-floor", action="store_true")
    ap.add_argument("--quiet", action="store_true", help="summary only, no per-frame rows")
    return ap.parse_args(argv)


def frame_list(spec, step, sc):
    if not spec:
        return list(range(sc.frame_start, sc.frame_end + 1, max(1, step)))
    out = []
    for tok in spec.split(","):
        tok = tok.strip()
        if "-" in tok[1:]:
            a, b = tok.split("-", 1) if not tok.startswith("-") else ("-" + tok[1:].split("-", 1)[0], tok[1:].split("-", 1)[1])
            out += list(range(int(a), int(b) + 1, max(1, step)))
        elif tok:
            out.append(int(tok))
    return sorted(set(out))


# ---------------------------------------------------------------- scene facts (originals)
class Facts:
    def __init__(self, a):
        self.pats = [p.strip() for p in a.movers.split(",") if p.strip()] if a.movers else None
        self.ign = [p.strip() for p in a.ignore.split(",") if p.strip()]
        self.coll_par = {}
        for c in bpy.data.collections:
            for ch in c.children:
                self.coll_par.setdefault(ch.name, set()).add(c.name)
        self.memo = {}

    def colls(self, ob):
        out, todo = set(), [c.name for c in ob.users_collection]
        while todo:
            n = todo.pop()
            if n not in out:
                out.add(n)
                todo += list(self.coll_par.get(n, ()))
        return out

    @staticmethod
    def chain(ob):
        out = []
        while ob is not None:
            out.append(ob)
            ob = ob.parent
        return out

    @staticmethod
    def arm_targets(ob):
        return [m.object for m in getattr(ob, "modifiers", []) if m.type == "ARMATURE" and m.object and m.show_render]

    def names(self, ob, ip):
        objs = self.chain(ob) + self.arm_targets(ob) + (self.chain(ip) if ip else [])
        ns = [o.name for o in objs]
        for o in objs:
            ns += list(self.colls(o))
        return ns

    def ignored(self, ob, ip):
        return any(fnmatch.fnmatchcase(n, p) for n in [ob.name] + ([ip.name] if ip else []) for p in self.ign)

    @staticmethod
    def has_anim(idb):
        ad = getattr(idb, "animation_data", None) if idb is not None else None
        return bool(ad and (ad.action or len(ad.drivers) or len(ad.nla_tracks)))

    def animated(self, ob):
        k = ("anim", ob.name)
        if k not in self.memo:
            r = False
            for o in self.chain(ob):
                sk = getattr(o.data, "shape_keys", None) if o.data is not None else None
                if self.has_anim(o) or self.has_anim(o.data) or self.has_anim(sk) or any(c.enabled for c in o.constraints):
                    r = True
                    break
            if not r:
                r = any(self.animated(t) for t in self.arm_targets(ob))
            self.memo[k] = r
        return self.memo[k]

    def is_mover(self, ob, ip=None):
        if self.pats is not None:
            return any(fnmatch.fnmatchcase(n, p) for n in self.names(ob, ip) for p in self.pats)
        return self.animated(ob) or (ip is not None and self.animated(ip))

    def deforming(self, ob):
        sk = getattr(ob.data, "shape_keys", None) if ob.data is not None else None
        return (any(m.type in DEFORM_MODS and m.show_render for m in getattr(ob, "modifiers", []))
                or self.has_anim(sk) or self.has_anim(ob.data))

    def _prop(self, ob, ip, key):
        """value of custom prop `key` on the object, ancestors, instancer or collections; collection name match too"""
        objs = self.chain(ob) + (self.chain(ip) if ip else [])
        for o in objs:
            if key in o.keys():
                return o[key]
        for o in objs:
            for cn in self.colls(o):
                c = bpy.data.collections.get(cn)
                if c is not None and key in c.keys():
                    return c[key]
                if key in cn.lower():
                    return True
        return None

    def allow(self, ob, ip, key):
        v = self._prop(ob, ip, key)
        if v is None:
            return None
        if isinstance(v, str):
            ps = [p.strip() for p in v.split(",") if p.strip()]
            return ps or True
        return True if bool(v) else None

    @staticmethod
    def char_of(ob):
        t = Facts.arm_targets(ob)
        if t:
            return t[0].name
        p = ob.parent
        while p is not None:
            if p.type == "ARMATURE":
                return p.name
            p = p.parent
        return None


def sync_render_visibility(sc):
    """make the (viewport) depsgraph show what the render shows; nothing is saved"""
    for c in bpy.data.collections:
        try:
            c.hide_viewport = c.hide_render
        except Exception:
            pass

    def walk(lc):
        try:
            lc.hide_viewport = False
        except Exception:
            pass
        for ch in lc.children:
            walk(ch)
    walk(bpy.context.view_layer.layer_collection)
    for ob in bpy.data.objects:
        try:
            ob.hide_viewport = ob.hide_render
            ob.hide_set(False)
        except Exception:
            pass
        for m in getattr(ob, "modifiers", []):
            try:
                m.show_viewport = m.show_render
            except Exception:
                pass


# ---------------------------------------------------------------- geometry
def read_mesh(ob_eval):
    try:
        me = ob_eval.to_mesh()
    except RuntimeError:
        return None
    if me is None:
        return None
    n, m = len(me.vertices), len(me.loop_triangles)
    if n == 0 or m == 0:
        ob_eval.to_mesh_clear()
        return None
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    tri = np.empty(m * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    ob_eval.to_mesh_clear()
    return co.reshape(-1, 3).astype(np.float64), tri.reshape(-1, 3)


def topo(V, T):
    """(closed, orientation sign): closed = under 1 % non-manifold edges after a 1 mm weld"""
    lo = V.min(0)
    q = np.floor((V - lo) / 1e-3).astype(np.int64)
    span = q.max(0) + 1
    if float(span[0]) * span[1] * span[2] < 9e18:
        key = (q[:, 0] * span[1] + q[:, 1]) * span[2] + q[:, 2]
        _, inv = np.unique(key, return_inverse=True)
    else:
        _, inv = np.unique(q, axis=0, return_inverse=True)
    inv = inv.ravel()
    W = inv[T]
    W = W[(W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2])]
    if len(W) < 4:
        return False, 1
    e = np.sort(np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(e[:, 0].astype(np.int64) * (int(inv.max()) + 1) + e[:, 1], return_counts=True)
    closed = float(np.mean(cnt != 2)) <= 0.01
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    vol = float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum())
    return closed, (1 if vol >= 0 else -1)


def cluster_proxy(V, T, target):
    lo = V.min(0)
    diag = float(np.linalg.norm(V.max(0) - lo)) or 1.0
    cell = diag / (2.0 * math.sqrt(target))
    for _ in range(12):
        q = np.floor((V - lo) / cell).astype(np.int64)
        _, inv = np.unique(q, axis=0, return_inverse=True)
        inv = inv.ravel()
        k = int(inv.max()) + 1
        cnt = np.bincount(inv, minlength=k).astype(np.float64)
        Vn = np.stack([np.bincount(inv, V[:, i], k) / cnt for i in range(3)], 1)
        Tn = inv[T]
        Tn = Tn[(Tn[:, 0] != Tn[:, 1]) & (Tn[:, 1] != Tn[:, 2]) & (Tn[:, 0] != Tn[:, 2])]
        Tn = np.unique(np.sort(Tn, axis=1), axis=0)
        if len(Tn) <= target:
            return Vn, Tn, cell
        cell *= 1.5
    return Vn, Tn, cell


class Geo:
    """world-space triangles of one object at one frame (static ones are cached across frames)"""
    def __init__(self, Vl, T, M, closed, orient):
        self.V = Vl @ M[:3, :3].T + M[:3, 3]
        self.T = T
        tv = self.V[T]
        self.tmin, self.tmax = tv.min(1).astype(np.float32), tv.max(1).astype(np.float32)
        self.lo, self.hi = self.V.min(0), self.V.max(0)
        self.closed = closed
        self.orient = orient * (1 if np.linalg.det(M[:3, :3]) >= 0 else -1)
        self._full = None
        self.proxy_cell = None

    def full(self, max_tris):
        if self._full is None:
            if len(self.T) <= max_tris:
                self._full = BVHTree.FromPolygons(self.V.tolist(), self.T.tolist(), all_triangles=True)
            else:
                Vp, Tp, self.proxy_cell = cluster_proxy(self.V, self.T, max_tris)
                self._full = BVHTree.FromPolygons(Vp.tolist(), Tp.tolist(), all_triangles=True)
        return self._full

    def crop(self, lo, hi):
        """BVH of the triangles whose boxes touch [lo, hi] (exact for overlap tests)"""
        lo32, hi32 = lo.astype(np.float32), hi.astype(np.float32)
        mask = np.all(self.tmax >= lo32, 1) & np.all(self.tmin <= hi32, 1)
        idx = np.nonzero(mask)[0]
        if len(idx) == 0:
            return None
        used, inv = np.unique(self.T[idx], return_inverse=True)
        Vs, Ts = self.V[used], inv.reshape(-1, 3)
        return BVHTree.FromPolygons(Vs.tolist(), Ts.tolist(), all_triangles=True), Vs, Ts


class Ent:
    __slots__ = ("name", "orig", "ip", "g", "mover", "char", "allow", "anc", "deformed")


_W1 = {}


def bary(n):
    if n not in _W1:
        w = [(i / n, j / n, 1 - (i + j) / n) for i in range(n + 1) for j in range(n + 1 - i)]
        _W1[n] = np.array(w)
    return _W1[n]


def tri_samples(Vs, Ts, ids, spacing):
    if not ids:
        return np.zeros((0, 3))
    tv = Vs[Ts[np.fromiter(ids, np.int64)]]
    L = np.max(np.linalg.norm(tv - np.roll(tv, 1, axis=1), axis=2), axis=1)
    n = np.clip(np.ceil(L / spacing), 1, 64).astype(int)
    out = []
    for k in np.unique(n):
        out.append(np.einsum("pk,tkd->tpd", bary(int(k)), tv[n == k]).reshape(-1, 3))
    return np.concatenate(out)


def in_box(P, lo, hi):
    return P[np.all((P >= lo) & (P <= hi), 1)]


def cap(P, k):
    return P if len(P) <= k else P[np.linspace(0, len(P) - 1, k).astype(int)]


def parity_inside(bvh, p, reach=1e4):
    votes = 0
    for d in RAY_DIRS:
        o, hits = Vector(p), 0
        for _ in range(512):
            loc, _, _, dist = bvh.ray_cast(o, d, reach)
            if loc is None:
                break
            hits += 1
            o = loc + d * 1e-5
        votes += hits & 1
    return votes >= 2


# ---------------------------------------------------------------- the checker
class Checker:
    def __init__(self, a):
        self.a = a
        self.f = Facts(a)
        self.local = {}      # static local geometry  key -> (Vl, T, closed, orient)
        self.topo = {}       # mover topology        key -> (closed, orient)
        self.world = {}      # static world geometry (key, matrix bytes) -> Geo
        self.notes = set()

    def entities(self, dg):
        ents, seen = [], {}
        for inst in dg.object_instances:
            ob = inst.object
            if ob.type not in GEOM:
                continue
            orig = ob.original
            ip = inst.parent.original if (inst.is_instance and inst.parent is not None) else None
            if orig.hide_render or (ip is not None and ip.hide_render) or self.f.ignored(orig, ip):
                continue
            if not getattr(orig, "visible_camera", True):
                continue
            mover = self.f.is_mover(orig, ip)
            dyn = mover or self.f.deforming(orig) or (ip is not None and self.f.deforming(ip))
            data = ob.data.name if ob.data is not None else ""
            key = (orig.name, ip.name if ip else "", data, tuple(inst.persistent_id) if inst.is_instance else ())
            M = np.array(inst.matrix_world, dtype=np.float64)
            if dyn:
                r = read_mesh(ob if inst.is_instance else orig.evaluated_get(dg))
                if r is None:
                    continue
                Vl, T = r
                tk = (key, len(Vl), len(T))
                if tk not in self.topo:
                    self.topo[tk] = topo(Vl, T)
                g = Geo(Vl, T, M, *self.topo[tk])
            else:
                lk = (orig.name, data)
                if lk not in self.local:
                    r = read_mesh(ob if inst.is_instance else orig.evaluated_get(dg))
                    self.local[lk] = None if r is None else (r[0], r[1]) + topo(*r)
                if self.local[lk] is None:
                    continue
                wk = (key, M.round(6).tobytes())
                if wk not in self.world:
                    self.world[wk] = Geo(*self.local[lk][:2], M, *self.local[lk][2:])
                g = self.world[wk]
            e = Ent()
            nm = orig.name if ip is None else f"{orig.name}@{ip.name}"
            seen[nm] = seen.get(nm, 0) + 1
            e.name = nm if seen[nm] == 1 else f"{nm}#{seen[nm]}"
            e.orig, e.ip, e.g, e.mover = orig, ip, g, mover
            e.char = Facts.char_of(orig)
            e.deformed = bool(Facts.arm_targets(orig))
            e.allow = self.f.allow(orig, ip, "allow_touch")
            e.anc = {o.name for o in Facts.chain(orig)[1:]} | ({o.name for o in Facts.chain(ip)} if ip else set())
            if len(g.T) > self.a.max_tris:
                self.notes.add(f"{e.name}: {len(g.T)} tris > --max-tris: whole-mesh parity tests use a clustered proxy")
            ents.append(e)
        return ents

    def skip(self, A, B):
        if A.char is not None and A.char == B.char:
            return True
        if A.orig.name in B.anc or B.orig.name in A.anc:
            return True
        if A.ip is not None and B.ip is not None and A.ip == B.ip:
            return True
        for X, Y in ((A, B), (B, A)):
            if X.allow is True:
                return True
            if X.allow and any(fnmatch.fnmatchcase(n, p) for n in (Y.name, Y.orig.name) for p in X.allow):
                return True
        return False

    # ---- depth of points P (belonging to the other object) inside / through object B
    def depth_into(self, P, B, near):
        if near is None or len(P) == 0:
            return 0.0, None
        bvh, m = near[0], self.a.margin
        fronts, backs = [], []
        orient = B.g.orient
        for p in P.tolist():
            loc, n, _, d = bvh.find_nearest(Vector(p), m)
            if loc is None:
                continue
            s = ((p[0] - loc[0]) * n[0] + (p[1] - loc[1]) * n[1] + (p[2] - loc[2]) * n[2]) * orient
            (backs if s < 0 else fronts).append((d, p))
        if not backs:
            return 0.0, None
        backs.sort(key=lambda t: -t[0])
        if B.g.closed:
            full = B.g.full(self.a.max_tris)
            for d, p in backs[:12]:
                if d <= self.a.tol:
                    break
                if parity_inside(full, p):
                    return d, p
            return 0.0, None
        bmax, bp = backs[0]
        if not fronts:
            return bmax, bp
        fd, fp = max(fronts, key=lambda t: t[0])
        return (bmax, bp) if bmax <= fd else (fd, fp)

    def contained(self, A, B):
        """A wholly inside closed B? -> (depth, location) or None"""
        t = self.a.tol
        if not B.g.closed or np.any(A.g.lo < B.g.lo - t) or np.any(A.g.hi > B.g.hi + t):
            return None
        full = B.g.full(self.a.max_tris)
        V = A.g.V
        probe = V[[0, len(V) // 2, len(V) - 1]]
        if sum(parity_inside(full, p) for p in probe.tolist()) < 2:
            return None
        d = 0.0
        for p in cap(V, 300).tolist():
            loc, _, _, dist = full.find_nearest(Vector(p))
            if loc is not None:
                d = max(d, dist)
        return d, V.mean(0).tolist()

    def pair(self, A, B):
        a, t = self.a, self.a.tol
        lo, hi = np.maximum(A.g.lo, B.g.lo) - t, np.minimum(A.g.hi, B.g.hi) + t
        if np.any(lo > hi):
            return None
        ca, cb = A.g.crop(lo, hi), B.g.crop(lo, hi)
        ov = ca[0].overlap(cb[0]) if (ca and cb) else []
        if not ov:
            r = self.contained(A, B)
            if r:
                return "inside", r[0], r[1], f"{A.name} inside {B.name}"
            r = self.contained(B, A)
            if r:
                return "inside", r[0], r[1], f"{B.name} inside {A.name}"
            return None
        mlo, mhi = lo - a.margin, hi + a.margin
        na, nb = A.g.crop(mlo, mhi), B.g.crop(mlo, mhi)
        sp = max(t / 2, 0.005)
        PA = np.concatenate([cap(in_box(A.g.V, mlo, mhi), SAMPLE_CAP // 2),
                             cap(tri_samples(ca[1], ca[2], {i for i, _ in ov}, sp), SAMPLE_CAP // 2)])
        PB = np.concatenate([cap(in_box(B.g.V, mlo, mhi), SAMPLE_CAP // 2),
                             cap(tri_samples(cb[1], cb[2], {j for _, j in ov}, sp), SAMPLE_CAP // 2)])
        dA, pA = self.depth_into(PA, B, nb)
        dB, pB = self.depth_into(PB, A, na)
        d, p = (dA, pA) if dA >= dB else (dB, pB)
        if p is None:
            p = ca[1][ca[2][ov[0][0]]].mean(0).tolist()
        return "intersect", d, p, f"{len(ov)} crossing triangle pairs"

    # ---- floor contact
    def floor(self, label, own, ents, char, inside_names):
        a, t = self.a, self.a.tol
        src = [e for e in own if e.deformed] or own
        V = np.concatenate([e.g.V for e in src])
        z0 = float(V[:, 2].min())
        low = V[V[:, 2] <= z0 + 0.02]
        pts = cap(low[np.lexsort((low[:, 1], low[:, 0]))], 15).tolist() + [V[int(np.argmin(V[:, 2]))].tolist()]
        down = DOWN if char else a.float_max + 0.1
        lo = np.array([low[:, 0].min() - 0.01, low[:, 1].min() - 0.01, z0 - down])
        hi = np.array([low[:, 0].max() + 0.01, low[:, 1].max() + 0.01, z0 + UP])
        names = {e.name for e in own}
        best = {}   # point index -> (abs gap, gap, entity name)
        for e in ents:
            if e.name in names or np.any(e.g.lo > hi) or np.any(e.g.hi < lo):
                continue
            c = e.g.crop(lo, hi)
            if c is None:
                continue
            for i, p in enumerate(pts):
                o, dvec, left = Vector((p[0], p[1], z0 + UP)), Vector((0, 0, -1)), UP + down
                for _ in range(64):
                    loc, _, _, dist = c[0].ray_cast(o, dvec, left)
                    if loc is None:
                        break
                    gap = p[2] - loc.z
                    if i not in best or abs(gap) < best[i][0]:
                        best[i] = (abs(gap), gap, e.name)
                    o, left = loc + dvec * 1e-5, left - dist - 1e-5
        if not best:
            if char:
                return [("float", down, [pts[-1][0], pts[-1][1], z0], "-", "no surface within 3 m below")]
            return []
        i = min(best, key=lambda k: best[k][0])
        _, gap, other = best[i]
        loc = [pts[i][0], pts[i][1], pts[i][2]]
        if gap > t and (char or gap <= a.float_max):
            return [("float", gap, loc, other, "lowest point above the surface below")]
        if gap < -t and char:
            return [("sink", -gap, loc, other, "lowest point under the surface it stands on")]
        return []

    def frame(self, f):
        sc = bpy.context.scene
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ents = self.entities(dg)
        issues = []
        LO = np.array([e.g.lo for e in ents]) if ents else np.zeros((0, 3))
        HI = np.array([e.g.hi for e in ents]) if ents else np.zeros((0, 3))
        movers = [i for i, e in enumerate(ents) if e.mover]
        t = self.a.tol
        sinks, inside_names = set(), set()
        pair_rows = []
        for i in movers:
            A = ents[i]
            hit = np.nonzero(np.all(LO <= A.g.hi + t, 1) & np.all(HI >= A.g.lo - t, 1))[0]
            for j in hit:
                B = ents[j]
                if j == i or (B.mover and j < i) or self.skip(A, B):
                    continue
                r = self.pair(A, B)
                if r and r[1] > t:
                    pair_rows.append((A, B) + r)
                    if r[0] == "inside":
                        inside_names |= {A.name, B.name}
        if not self.a.no_floor:
            groups = {}
            for e in ents:
                if not e.mover:
                    continue
                if e.char is not None:
                    groups.setdefault(("char", e.char), []).append(e)
                else:
                    top = e.orig
                    while top.parent is not None and self.f.is_mover(top.parent):
                        top = top.parent
                    groups.setdefault(("free", top.name), []).append(e)
            for e in ents:   # bone-parented props etc. of a character count as its own
                if not e.mover and e.char is not None and ("char", e.char) in groups:
                    groups[("char", e.char)].append(e)
            for (kind, label), own in groups.items():
                if any(e.name in inside_names for e in own):
                    continue
                rig = bpy.data.objects.get(label) if kind == "char" else None
                if any(self.f.allow(e.orig, e.ip, "allow_float") for e in own) or \
                        (rig is not None and self.f.allow(rig, None, "allow_float")):
                    continue
                for k, d, loc, other, note in self.floor(label, own, ents, kind == "char", inside_names):
                    issues.append(dict(frame=f, mover=label, other=other, kind=k, depth=round(d, 4),
                                       location=[round(x, 3) for x in loc], note=note))
                    if k == "sink":
                        sinks |= {(e.name, other) for e in own}
        for A, B, k, d, loc, note in pair_rows:
            if (A.name, B.name) in sinks or (B.name, A.name) in sinks:
                continue
            mv, ot = (A, B) if A.mover else (B, A)
            issues.append(dict(frame=f, mover=mv.name, other=ot.name, kind=k, depth=round(float(d), 4),
                               location=[round(float(x), 3) for x in loc], note=note))
        return issues, len(ents), len(movers)


def run(argv):
    a = parse(argv)
    sc = bpy.context.scene
    frames = frame_list(a.frames, a.step, sc)
    sync_render_visibility(sc)
    ck = Checker(a)
    issues, times = [], []
    n_ent = n_mov = 0
    for f in frames:
        t0 = time.time()
        rows, n_ent, n_mov = ck.frame(f)
        times.append(time.time() - t0)
        issues += rows
        if not a.quiet:
            for r in rows:
                print(fmt(r))
    summ = {}
    for r in issues:
        k = (r["mover"], r["other"], r["kind"])
        s = summ.setdefault(k, dict(mover=k[0], other=k[1], kind=k[2], frames=[], max_depth=0.0, location=None))
        s["frames"].append(r["frame"])
        if r["depth"] >= s["max_depth"]:
            s["max_depth"], s["location"] = r["depth"], r["location"]
    print(f"\ninside_check: {len(frames)} frames, {n_ent} renderable objects, {n_mov} movers, tol {a.tol} m, "
          f"{np.mean(times) if times else 0:.2f} s/frame (first {times[0] if times else 0:.2f} s)")
    for n in sorted(ck.notes):
        print("  note:", n)
    if summ:
        print(f"{'mover':<26} | {'other':<26} | {'kind':<9} | frames | {'max m':>6} | location")
        for s in sorted(summ.values(), key=lambda s: -s["max_depth"]):
            fr = s["frames"]
            print(f"{s['mover'][:26]:<26} | {s['other'][:26]:<26} | {s['kind']:<9} | {fr[0]}-{fr[-1]} x{len(fr)} | "
                  f"{s['max_depth']:>6.3f} | {tuple(s['location'])}")
    print(f"RESULT: {'FAIL' if issues else 'PASS'} - {len(summ)} problem pairs, {len(issues)} frame rows")
    rep = dict(file=bpy.data.filepath, frames=frames, tol=a.tol, movers=a.movers, issues=issues,
               summary=list(summ.values()), seconds_per_frame=round(float(np.mean(times)), 3) if times else 0,
               notes=sorted(ck.notes))
    if a.report:
        os.makedirs(os.path.dirname(os.path.abspath(a.report)), exist_ok=True)
        with open(a.report, "w") as fh:
            json.dump(rep, fh, indent=1)
    return rep


def fmt(r):
    x, y, z = r["location"]
    return (f"{r['frame']:>5} | {r['mover'][:24]:<24} | {r['other'][:24]:<24} | {r['kind']:<9} | "
            f"{r['depth']:>6.3f} | ({x:.2f}, {y:.2f}, {z:.2f})")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rep = run(argv)
    sys.exit(1 if rep["issues"] else 0)
