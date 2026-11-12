"""The village: looped road, fields, pond, houses, trees, hills, clouds and birds. Deterministic."""
import math
import random

import bpy
import numpy as np
from mathutils import Vector

import flora
import kit
from kit import C, MB, mixc

CTRL = [(-170, -60), (-120, -95), (-50, -80), (20, -100), (90, -85), (160, -100), (205, -50), (190, 20), (130, 55), (60, 40), (0, 70), (-60, 50), (-130, 75), (-195, 30)]
SCALE = 0.72
ROAD_HALF = 3.2
GX, GY, STEP = 470.0, 340.0, 2.5
HOUSE_R = 6.2


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Road:
    def __init__(self):
        c = np.array(CTRL, float) * SCALE
        n, dense = len(c), []
        for i in range(n):
            p0, p1, p2, p3 = c[i - 1], c[i], c[(i + 1) % n], c[(i + 2) % n]
            for t in np.linspace(0, 1, 120, endpoint=False):
                dense.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        d = np.array(dense)
        seg = np.linalg.norm(np.roll(d, -1, 0) - d, axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        self.L = float(cum[-1])
        self.ds = 0.25
        self.M = int(self.L / self.ds)
        q = np.linspace(0, self.L, self.M, endpoint=False)
        loop = np.vstack([d, d[0]])
        self.P = np.column_stack([np.interp(q, cum, loop[:, 0]), np.interp(q, cum, loop[:, 1])])
        for _ in range(6):  # soften the Catmull-Rom curvature
            self.P = (np.roll(self.P, 8, 0) + 2 * self.P + np.roll(self.P, -8, 0)) / 4
        t = np.roll(self.P, -2, 0) - np.roll(self.P, 2, 0)
        self.T = t / np.linalg.norm(t, axis=1, keepdims=True)
        self.N = np.column_stack([-self.T[:, 1], self.T[:, 0]])
        dang = np.arctan2(np.roll(self.T, -8, 0)[:, 1], np.roll(self.T, -8, 0)[:, 0]) - np.arctan2(np.roll(self.T, 8, 0)[:, 1], np.roll(self.T, 8, 0)[:, 0])
        dang = (dang + np.pi) % (2 * np.pi) - np.pi
        self.K = dang / (16 * self.ds)
        self.coarse = self.P[::4]

    def at(self, s):
        i = int((s % self.L) / self.ds) % self.M
        return self.P[i], self.T[i], self.N[i], float(self.K[i])

    def dist(self, x, y):
        return float(np.min(np.hypot(self.coarse[:, 0] - x, self.coarse[:, 1] - y)))


class World:
    def __init__(self):
        self.road = Road()
        self.rng = random.Random(21)
        self.occ = []       # (x, y, r) circles kept clear
        self.fields = []
        self.poles = []
        self.stalls = []
        self.banyan = None
        L = self.road.L
        self.zones = {"mustard": (0.03 * L, 0.20 * L), "village": (0.23 * L, 0.42 * L), "palms": (0.44 * L, 0.53 * L),
                      "pond": (0.56 * L, 0.64 * L), "hamlet": (0.72 * L, 0.80 * L)}
        self.s_pond = 0.60 * L
        P, T, N, _ = self.road.at(self.s_pond)
        self.side_pond = self.sun_side(self.s_pond)
        self.pond = P + self.side_pond * 34.0
        self.pond_r = (25.0, 17.0)

    def sun_side(self, s):
        """Unit vector across the road, pointing to whichever side the sun is on."""
        _, _, N, _ = self.road.at(s)
        sd = kit.sun_dir()
        return N if N[0] * sd.x + N[1] * sd.y > 0 else -N

    def clear(self, x, y, r):
        return all((x - a) ** 2 + (y - b) ** 2 > (r + c) ** 2 for a, b, c in self.occ)

    def in_zone(self, s, z):
        a, b = self.zones[z]
        return a <= s % self.road.L <= b

    # --- terrain
    def pond_mask(self, X, Y):
        px, py = self.pond
        ang = np.arctan2(Y - py, X - px)
        wob = 1 + 0.10 * np.sin(3 * ang + 1) + 0.06 * np.sin(5 * ang)
        return np.hypot((X - px) / self.pond_r[0], (Y - py) / self.pond_r[1]) / wob

    def build_ground(self):
        xs = np.arange(-GX, GX + STEP, STEP)
        ys = np.arange(-GY, GY + STEP, STEP)
        X, Y = np.meshgrid(xs, ys)
        Dmin = np.full(X.shape, 1e9)
        co = self.road.coarse
        for j in range(0, X.shape[0]):
            d = np.hypot(X[j, :, None] - co[:, 0][None], Y[j, :, None] - co[:, 1][None]).min(axis=1)
            Dmin[j] = d
        self.xs, self.ys, self.Droad = xs, ys, Dmin
        roll = 0.9 * np.sin(X * 0.021 + 1.3) * np.sin(Y * 0.027 + 0.4) + 0.5 * np.sin(X * 0.06 + Y * 0.041) * np.sin(Y * 0.07 - 0.8)
        h = roll * smooth(10, 40, Dmin)
        r = np.hypot(X / GX, Y / GY)
        h += 26 * smooth(0.72, 1.05, r) * (0.6 + 0.4 * np.sin(X * 0.03) * np.cos(Y * 0.024))
        m = self.pond_mask(X, Y)
        h -= 1.5 * smooth(1.05, 0.72, m)
        self.H = h
        n1 = np.sin(X * 0.11 + 2 * np.sin(Y * 0.07)) * 0.5 + np.sin(Y * 0.14 + 2 * np.sin(X * 0.05)) * 0.5
        n2 = np.sin(X * 0.37 + Y * 0.23) * np.sin(Y * 0.41 - X * 0.12)
        cols = np.zeros(X.shape + (3,))
        g1, g2, g3, dirt, mud = map(np.array, (C("#8fc04c"), C("#6fa843"), C("#a6cc58"), C("#d0a56e"), C("#7a6a48")))
        t = (n1[..., None] * 0.5 + 0.5)
        cols = g2 * (1 - t) + g1 * t
        cols = cols * (1 - np.clip(n2[..., None], 0, 1) * 0.5) + g3 * np.clip(n2[..., None], 0, 1) * 0.5
        d = smooth(8.0, 4.8, Dmin + n2 * 1.5)[..., None]
        cols = cols * (1 - d) + dirt * d
        bank = smooth(1.18, 0.98, m)[..., None]
        cols = cols * (1 - bank) + mud * bank
        hill = smooth(0.74, 1.0, r)[..., None]
        cols = cols * (1 - hill) + np.array(C("#5e9256")) * hill
        ny, nx = X.shape
        me = MB()
        me.V = np.column_stack([X.ravel(), Y.ravel(), h.ravel()]).tolist()
        me.C = cols.reshape(-1, 3).tolist()
        idx = np.arange(nx * ny).reshape(ny, nx)
        F = np.column_stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()])
        me.F = F.tolist()
        me.M = [0] * len(me.F)
        me.S = [True] * len(me.F)
        me.names = ["toon"]
        me.build("ground", recalc=False)

    def h(self, x, y):
        i = (x + GX) / STEP
        j = (y + GY) / STEP
        i0, j0 = int(max(0, min(len(self.xs) - 2, i))), int(max(0, min(len(self.ys) - 2, j)))
        a, b = i - i0, j - j0
        H = self.H
        return float(H[j0, i0] * (1 - a) * (1 - b) + H[j0, i0 + 1] * a * (1 - b) + H[j0 + 1, i0] * (1 - a) * b + H[j0 + 1, i0 + 1] * a * b)

    # --- road surface, painted dashes, dirt shoulders
    def build_road(self):
        road = self.road
        idx = list(range(0, road.M, 4)) + [0]
        b = MB()
        n = len(idx)
        def ribbon(hw_fn, z, colfn, m="toon"):
            V, Cc = [], []
            for k, i in enumerate(idx):
                p, nn = road.P[i], road.N[i]
                w0, w1 = hw_fn(k, i)
                V.append((p[0] - nn[0] * w0, p[1] - nn[1] * w0, z))
                V.append((p[0] + nn[0] * w1, p[1] + nn[1] * w1, z))
                c = colfn(k, i)
                Cc += [c, c]
            F = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n - 1)]
            b.raw(V, F, Cc, m)
        wob = lambda i, a, f: a * math.sin(i * f) + a * 0.6 * math.sin(i * f * 2.7 + 1.1)
        dirt = C("#c79b63")
        ribbon(lambda k, i: (ROAD_HALF + 2.0 + wob(i, 0.5, 0.013), ROAD_HALF + 2.0 + wob(i, 0.5, 0.017)), 0.03, lambda k, i: dirt)
        tar0, tar1 = C("#8f8a80"), C("#a29c90")
        ribbon(lambda k, i: (ROAD_HALF, ROAD_HALF), 0.06, lambda k, i: mixc(tar0, tar1, 0.5 + 0.5 * math.sin(i * 0.05) * math.sin(i * 0.013)))
        ribbon(lambda k, i: (ROAD_HALF - 0.1, -ROAD_HALF + 0.22), 0.07, lambda k, i: C("#f1e9d4"))
        ribbon(lambda k, i: (-ROAD_HALF + 0.22, ROAD_HALF - 0.1), 0.07, lambda k, i: C("#f1e9d4"))
        # centre dashes every 7 metres
        dash, V, F, Cc = C("#f4eddc"), [], [], []
        s = 0.0
        while s < road.L - 5:
            i0, i1 = int(s / road.ds), int((s + 3.0) / road.ds)
            k = len(V)
            for i in (i0, i1):
                p, nn = road.P[i % road.M], road.N[i % road.M]
                V += [(p[0] - nn[0] * 0.08, p[1] - nn[1] * 0.08, 0.075), (p[0] + nn[0] * 0.08, p[1] + nn[1] * 0.08, 0.075)]
                Cc += [dash, dash]
            F.append((k, k + 2, k + 3, k + 1))
            s += 7.0
        b.raw(V, F, Cc, "toon")
        o = b.build("road", recalc=False)
        return o

    # --- houses
    def house_mesh(self, kind, w, d, h, wall, band, roof):
        b = MB()
        wood, dark = C("#6e4526"), C("#3b2616")
        b.box((0, 0, 0.14), (w + 0.5, d + 0.5, 0.28), C("#b09a7c"))
        b.box((0, 0, 0.28 + h / 2), (w, d, h), wall)
        b.box((0, 0, 0.28 + 0.45), (w + 0.04, d + 0.04, 0.9), band)
        fz = -d / 2 - 0.02
        doorw = 1.05
        b.box((0, fz, 0.28 + 1.05), (doorw + 0.22, 0.08, 2.2), wood)
        b.box((0, fz - 0.02, 0.28 + 1.0), (doorw, 0.09, 2.0), C("#2f8a8d"))
        b.box((0, fz - 0.05, 0.28 + 1.0), (0.05, 0.05, 2.0), dark)
        for s in (-1, 1):
            cx = s * (w / 2 - 1.1) if w > 5 else s * 1.5
            b.box((cx, fz, 0.28 + 1.55), (1.05, 0.08, 1.05), wood)
            b.box((cx, fz - 0.03, 0.28 + 1.55), (0.85, 0.08, 0.85), C("#26353f"))
            for i in range(4):
                b.box((cx - 0.3 + i * 0.2, fz - 0.07, 0.28 + 1.55), (0.04, 0.03, 0.85), C("#e7d9b8"))
        # hand-painted border along the band
        for i in range(int(w / 0.5)):
            x = -w / 2 + 0.25 + i * 0.5
            if abs(x) > doorw / 2 + 0.2:
                b.blob((x, fz - 0.015, 0.28 + 0.92), (0.1, 0.012, 0.1), C("#fff4dc"), nu=4, nv=2, e=1.4)
        rng = self.rng
        z0 = 0.28 + h
        if kind == "tile":
            rise, ov = 1.45, 0.65
            strips = 11
            for s in (-1, 1):
                for k in range(strips):
                    y0 = s * (d / 2 + ov) * (1 - k / strips)
                    y1 = s * (d / 2 + ov) * (1 - (k + 1.25) / strips)
                    z_a, z_b = z0 - 0.28 + (rise + 0.28) * k / strips, z0 - 0.28 + (rise + 0.28) * min(strips, k + 1.25) / strips
                    c = mixc(roof, C("#a84e2a"), rng.random() * 0.55)
                    x = w / 2 + 0.55
                    th = 0.07
                    v = [(-x, y0, z_a), (x, y0, z_a), (x, y1, z_b), (-x, y1, z_b), (-x, y0, z_a + th), (x, y0, z_a + th), (x, y1, z_b + th), (-x, y1, z_b + th)]
                    b.add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c)
            with b.at((0, 0, z0 - 0.02), (0, 0, math.pi / 2)):
                b.extrude([(-d / 2, 0), (d / 2, 0), (0, rise)], w, wall, b=0.01)
            b.cyl((-w / 2 - 0.55, 0, z0 + rise + 0.08), (w / 2 + 0.55, 0, z0 + rise + 0.08), 0.1, C("#8f3f22"), n=8)
        elif kind == "thatch":
            rise, ov = 1.8, 0.8
            with b.at((0, 0, z0 - 0.3), (0, 0, math.pi / 2)):
                b.extrude([(-d / 2 - ov, 0), (d / 2 + ov, 0), (d / 2 + ov - 0.1, 0.18), (0.1, rise + 0.3), (-0.1, rise + 0.3), (-d / 2 - ov + 0.1, 0.18)], w + 1.1, roof, b=0.06)
            for i in range(26):
                x = -w / 2 - 0.5 + i * (w + 1.0) / 25
                for s in (-1, 1):
                    b.cyl((x, s * (d / 2 + ov - 0.04), z0 - 0.26), (x + 0.02, s * 0.1, z0 + rise - 0.05), 0.012, mixc(roof, C("#9b8346"), 0.7), n=3)
        else:  # flat-roofed plastered house with a parapet, stair block and water tank
            b.box((0, 0, z0 + 0.08), (w + 0.4, d + 0.4, 0.16), mixc(wall, C("#ffffff"), 0.35))
            for s in (-1, 1):
                b.box((0, s * (d / 2 + 0.1), z0 + 0.5), (w + 0.4, 0.2, 0.7), band)
                b.box((s * (w / 2 + 0.1), 0, z0 + 0.5), (0.2, d + 0.4, 0.7), band)
            b.box((w / 4, d / 5, z0 + 1.1), (2.2, 2.2, 2.1), wall)
            with b.at((-w / 4, d / 5, z0 + 0.16), (math.pi / 2, 0, 0)):
                b.lathe([(0, 0), (0.55, 0), (0.6, 0.15), (0.6, 1.05), (0.42, 1.2), (0, 1.22)], C("#22242a"), n=16)
        # verandah with a lean-to on carved posts
        if kind != "flat":
            vd = 2.0
            pz = 0.28 + h * 0.86
            b.box((0, -d / 2 - vd / 2, 0.12), (w + 0.3, vd + 0.1, 0.24), C("#c0a27c"))
            for i in range(4):
                x = -w / 2 + 0.25 + i * (w - 0.5) / 3
                b.cyl((x, -d / 2 - vd + 0.12, 0.24), (x, -d / 2 - vd + 0.12, pz), 0.075, wood, n=8, smooth=False)
            rv = [(-w / 2 - 0.3, -d / 2 - vd - 0.3, pz), (w / 2 + 0.3, -d / 2 - vd - 0.3, pz), (w / 2 + 0.3, -d / 2 - 0.0, pz + 0.75), (-w / 2 - 0.3, -d / 2 - 0.0, pz + 0.75)]
            t = 0.1
            b.add(rv + [(x, y, z + t) for x, y, z in rv], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mixc(roof, C("#d07d4a"), 0.35))
        return b

    def spot(self, s, side, d):
        P, T, N, _ = self.road.at(s)
        p = P + N * side * d
        to_road = -N * side
        yaw = math.atan2(to_road[0], -to_road[1])
        return p, yaw

    def place(self, src, name, x, y, yaw, scale=1.0, ink=0.0):
        o = bpy.data.objects.new(name, src.data)
        kit.collection("world").objects.link(o)
        o.location = (x, y, self.h(x, y))
        o.rotation_euler = (0, 0, yaw)
        o.scale = (scale, scale, scale)
        if ink:
            m = o.modifiers.new("ink", "SOLIDIFY")
            m.thickness, m.offset, m.use_flip_normals, m.use_rim = ink / scale, 1.0, True, False
            m.material_offset = len(src.data.materials) - 1
        return o

    def template(self, b, name, ink=0.03):
        o = b.build(name, ink=ink, coll="templates")
        o.modifiers.clear()
        o.hide_render = True
        o.hide_viewport = True
        return o

    def build_houses(self):
        rng = self.rng
        walls = ["#f4e3bd", "#f3c9a3", "#9fd4d8", "#f7d774", "#e9b5c0", "#cfe3b4"]
        band = ["#b5532e", "#a44a2b", "#3f7f93", "#b5532e", "#8f4a7a", "#5d8f4a"]
        roofs = ["#c8643a", "#bd5a34", "#d4b36a", "#c8643a", "#d8bb72", "#bb6038"]
        kinds = ["tile", "tile", "thatch", "flat", "thatch", "flat", "tile"]
        T = []
        for i, k in enumerate(kinds):
            w, d, h = rng.uniform(6.4, 8.4), rng.uniform(4.8, 5.8), rng.uniform(2.7, 3.1)
            T.append(self.template(self.house_mesh(k, w, d, h, C(walls[i % 6]), C(band[i % 6]), C(roofs[i % 6])), f"tpl_house{i}"))
        n = 0
        for zone, row_d, gap in (("village", 13.5, 11.5), ("village", 25.5, 14.5), ("village", 38.0, 19.0), ("hamlet", 14.5, 14.0), ("hamlet", 27.0, 20.0)):
            a, b = self.zones[zone]
            for side in (1, -1):
                s = a + rng.uniform(0, gap / 2)
                while s < b:
                    d = row_d + rng.uniform(-1.2, 2.2)
                    p, yaw = self.spot(s, side, d)
                    if self.clear(p[0], p[1], HOUSE_R):
                        self.place(T[n % len(T)], f"house{n}", p[0], p[1], yaw + rng.uniform(-0.09, 0.09), 1.0, ink=0.035)
                        self.occ.append((p[0], p[1], HOUSE_R))
                        n += 1
                    s += gap * rng.uniform(0.92, 1.18)
        return n

    # --- trees
    def reserve_banyan(self):
        """Claim a clearing beside the village street for the great banyan and its platform."""
        a, b = self.zones["village"]
        self.banyan = None
        for frac in (0.5, 0.42, 0.58, 0.34, 0.66):
            for side in (1, -1):
                p, yaw = self.spot(a + (b - a) * frac, side, 18.5)
                if self.clear(p[0], p[1], 13.0):
                    self.banyan = (float(p[0]), float(p[1]), yaw)
                    self.occ.append((float(p[0]), float(p[1]), 12.0))
                    return

    def place_tree(self, pair, name, x, y, yaw, scale, ink):
        trunk, crown = pair
        self.place(trunk, f"{name}_t", x, y, yaw, scale, ink)
        c = self.place(crown, f"{name}_c", x, y, yaw, scale, 0.0)
        return c

    def sway(self, o, seed, amp):
        o.driver_add("rotation_euler", 0).driver.expression = f"{amp:.4f}*sin(frame*0.055+{seed:.2f})"
        o.driver_add("rotation_euler", 1).driver.expression = f"{amp * 0.7:.4f}*sin(frame*0.04+{seed * 1.7:.2f})"

    def build_trees(self):
        rng = self.rng
        T = {}
        for k, n in flora.PASSES.items():
            pairs = []
            for i in range(n):
                t, c = flora.KINDS[k](rng)
                tmesh = self.template(t, f"tpl_{k}{i}_t", ink=0.05)
                cmesh = c.build(f"tpl_{k}{i}_c", coll="templates", recalc=False)
                cmesh.hide_render = cmesh.hide_viewport = True
                pairs.append((tmesh, cmesh))
            T[k] = pairs
        L, road, count = self.road.L, self.road, 0
        size = {"banana": 1.25, "papaya": 1.3, "bush": 1.15}
        def put(k, x, y, r, ink, scale=None):
            nonlocal count
            if not self.clear(x, y, r) or self.in_field(x, y):
                return False
            sc = (scale or rng.uniform(0.85, 1.2)) * size.get(k, 1.0)
            c = self.place_tree(rng.choice(T[k]), f"{k}{count}", x, y, rng.uniform(0, 6.283), sc, ink)
            if road.dist(x, y) < 120:  # far trees hold still; nobody can see them sway
                self.sway(c, rng.uniform(0, 6.283), 0.008 if k != "palm" else 0.016)
            self.occ.append((x, y, r))
            count += 1
            return True
        if self.banyan:
            x, y, yaw = self.banyan
            self.occ = [o for o in self.occ if (o[0] - x) ** 2 + (o[1] - y) ** 2 > 1]
            self.place_tree(T["banyan"][0], "banyan0", x, y, yaw, 1.0, 0.05)
            self.chabutra(x, y)
            self.occ.append((x, y, 12.0))
        # the roadside belt, thinned in the mustard so the road reads across open colour
        s = 0.0
        while s < L:
            for side in (1, -1):
                mustard = self.in_zone(s, "mustard")
                if rng.random() > (0.14 if mustard else 0.62):
                    continue
                p, _ = self.spot(s + rng.uniform(-3, 3), side, rng.uniform(9.0, 13.0))
                palmy = self.in_zone(s, "palms") or self.in_zone(s, "pond")
                k = rng.choice(["palm", "palm", "palm", "banana", "mango", "bamboo"] if palmy else ["mango", "neem", "peepal", "palm", "banana", "gulmohar", "amaltas", "bush", "neem"])
                put(k, p[0], p[1], 2.2 if k in ("banana", "bush", "papaya") else 3.6, 0.05)
            s += 8.5
        # gardens and groves filling the settled parts
        for zone, tries in (("village", 230), ("hamlet", 90), ("palms", 90), ("pond", 60)):
            a, b = self.zones[zone]
            for _ in range(tries):
                p, _y = self.spot(rng.uniform(a, b), rng.choice((1, -1)), rng.uniform(11.0, 64.0))
                k = rng.choice(["palm", "palm", "banana", "mango", "bamboo"] if zone in ("palms", "pond") else ["mango", "neem", "banana", "papaya", "palm", "bush", "gulmohar", "amaltas", "peepal", "mango"])
                put(k, p[0], p[1], 2.8, 0.05)
        # a tree at some field corners, standing on the ridges
        for cx, cy, _a, hw, hd in self.fields:
            if rng.random() < 0.3:
                sx, sy = rng.choice((1, -1)), rng.choice((1, -1))
                put(rng.choice(["mango", "neem", "palm", "peepal"]), cx + sx * (hw + 1.0), cy + sy * (hd + 1.0), 2.0, 0.0 if road.dist(cx, cy) > 75 else 0.05)
        # the far belt: copses that close the view
        for _ in range(420):
            x, y = rng.uniform(-400, 400), rng.uniform(-290, 290)
            d = road.dist(x, y)
            if d < 16:
                continue
            k = rng.choice(["mango", "neem", "palm", "neem", "mango", "peepal"])
            put(k, x, y, 3.2, 0.0 if d > 75 else 0.05)
        # bushes and banana beside houses
        for x, y, r in list(self.occ):
            if r == HOUSE_R:
                for _ in range(3):
                    a = rng.uniform(0, 6.283)
                    put(rng.choice(["banana", "bush", "bush", "papaya"]), x + 9.5 * math.cos(a), y + 9.5 * math.sin(a), 1.6, 0.04)
        return T, count

    def chabutra(self, x, y):
        """The raised stone ring round the banyan, where the old men sit."""
        b = MB()
        stone, top = C("#C7B79C"), C("#E0D4BA")
        with b.at((0, 0, 0), (math.pi / 2, 0, 0)):
            b.lathe([(2.0, 0.0), (3.2, 0.0), (3.2, 0.5), (3.32, 0.5), (3.32, 0.56), (2.0, 0.56)], stone, n=40, smooth=False)
        with b.at((0, 0, 0.56), (math.pi / 2, 0, 0)):
            b.lathe([(2.05, 0.0), (3.28, 0.0), (3.28, 0.012), (2.05, 0.012)], top, n=40, smooth=False)
        for i in range(30):
            a = i / 30 * 6.283
            b.box((3.24 * math.cos(a), 3.24 * math.sin(a), 0.26), (0.03, 0.03, 0.42), C("#B0A080"), smooth=False)
        o = b.build("chabutra", ink=0.03)
        o.location = (x, y, self.h(x, y))

    # --- fields
    def in_field(self, x, y):
        for cx, cy, a, hw, hd in self.fields:
            dx, dy = x - cx, y - cy
            u = dx * math.cos(a) + dy * math.sin(a)
            v = -dx * math.sin(a) + dy * math.cos(a)
            if abs(u) < hw and abs(v) < hd:
                return True
        return False

    def build_fields(self):
        rng, road = self.rng, self.road
        CW, CH = 36.0, 27.0
        n = 0
        plants = MB()
        for iy in range(-9, 10):
            for ix in range(-11, 12):
                cx, cy = (ix + 0.5 * (iy % 2)) * (CW + 2.0), iy * (CH + 2.0)
                a = 0.0
                hw, hd = CW / 2 - 0.3, CH / 2 - 0.3
                corners = [(cx + sx * hw, cy + sy * hd) for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
                if min(road.dist(px, py) for px, py in corners + [(cx, cy), (cx + hw, cy), (cx - hw, cy), (cx, cy + hd), (cx, cy - hd)]) < 12.5:
                    continue
                if not self.clear(cx, cy, 21.0) or abs(cx) > 410 or abs(cy) > 280:
                    continue
                pm = np.hypot((cx - self.pond[0]) / (self.pond_r[0] + 21), (cy - self.pond[1]) / (self.pond_r[1] + 17))
                if pm < 1.0:
                    continue
                self.fields.append((cx, cy, a, hw, hd))
                d = road.dist(cx, cy)
                nearest = int(np.argmin(np.hypot(road.coarse[:, 0] - cx, road.coarse[:, 1] - cy))) * 4 * road.ds
                in_m = self.in_zone(nearest, "mustard")
                r = rng.random()
                kind = "mustard" if in_m and r < 0.86 else ("paddy" if r < 0.36 else "mustard" if r < 0.68 else "wheat" if r < 0.88 else "fallow")
                self.field(plants, cx, cy, hw, hd, kind, d)
                n += 1
        if plants.V:
            plants.build("crops", recalc=False)
        return n

    def field(self, plants, cx, cy, hw, hd, kind, d):
        rng = self.rng
        base = {"mustard": C("#d9b02a"), "paddy": C("#7cbf3f"), "wheat": C("#cfa94a"), "fallow": C("#9c6f47")}[kind]
        alt = {"mustard": C("#f2cf3a"), "paddy": C("#9ad552"), "wheat": C("#e3c465"), "fallow": C("#7f5937")}[kind]
        b = MB()
        nu, nv = 18, 14
        V, CC, F = [], [], []
        for j in range(nv + 1):
            for i in range(nu + 1):
                x, y = cx - hw + 2 * hw * i / nu, cy - hd + 2 * hd * j / nv
                V.append((x, y, self.h(x, y) + 0.1))
                CC.append(alt if (j % 2 == 0) else base)
        for j in range(nv):
            for i in range(nu):
                a = j * (nu + 1) + i
                F.append((a, a + 1, a + nu + 2, a + nu + 1))
        b.raw(V, F, CC, "field")
        # earth ridge around the field
        rc = C("#8a6a42")
        for (x0, y0, x1, y1) in ((-hw, -hd, hw, -hd), (hw, -hd, hw, hd), (hw, hd, -hw, hd), (-hw, hd, -hw, -hd)):
            pa = (cx + x0, cy + y0, self.h(cx + x0, cy + y0) + 0.15)
            pb = (cx + x1, cy + y1, self.h(cx + x1, cy + y1) + 0.15)
            b.cyl(pa, pb, 0.34, rc, n=5, smooth=False)
        b.build(f"field_{len(self.fields)}", recalc=False)
        if d > 95 or kind == "fallow":
            return
        spacing = 0.82 if d < 48 else 1.25
        # row-planted crops, as simple triangles and tufts
        yv, row = -hd + 0.4, 0
        while yv < hd - 0.3:
            xv = -hw + 0.4 + (row % 2) * spacing / 2
            while xv < hw - 0.3:
                x, y = cx + xv + rng.uniform(-0.14, 0.14), cy + yv + rng.uniform(-0.14, 0.14)
                z = self.h(x, y) + 0.05
                if kind == "mustard":
                    self.mustard(plants, x, y, z)
                elif kind == "paddy":
                    self.tuft(plants, x, y, z, 0.62, C("#4f9c35"), C("#b2e063"), 3)
                else:
                    self.tuft(plants, x, y, z, 0.95, C("#b38c35"), C("#f2d982"), 3)
                xv += spacing
            yv += spacing * (1.0 if kind == "mustard" else 1.2)
            row += 1

    def mustard(self, p, x, y, z):
        rng = self.rng
        h = rng.uniform(0.85, 1.25)
        r = rng.uniform(0.28, 0.42)
        stem = C("#6da63a")
        i = len(p.V)
        a = rng.uniform(0, 3.14)
        ca, sa = math.cos(a) * 0.24, math.sin(a) * 0.24
        top = rng.choice(((1.0, 0.72, 0.03), (1.0, 0.62, 0.01), (1.0, 0.81, 0.10)))
        bot = mixc(top, C("#b98a1b"), 0.5)
        tz = z + h
        c = [stem, stem, mixc(stem, top, 0.3)]
        verts = [(x - ca, y - sa, z), (x + ca, y + sa, z), (x, y, tz - r * 0.3)]
        F = [(0, 1, 2)]
        V2 = [(x + r, y, tz), (x, y + r, tz), (x - r, y, tz), (x, y - r, tz), (x, y, tz + r * 0.9), (x, y, tz - r * 0.75)]
        C2 = [mixc(bot, top, 0.7)] * 4 + [top, bot]
        F2 = [(3 + k, 3 + ((k + 1) % 4), 7) for k in range(4)] + [(3 + ((k + 1) % 4), 3 + k, 8) for k in range(4)]
        p.raw(verts + V2, F + F2, c + C2, "field")

    def tuft(self, p, x, y, z, h, c0, c1, blades):
        rng = self.rng
        V, F, CC = [], [], []
        for k in range(blades):
            a = rng.uniform(0, 6.283)
            w = 0.075
            ca, sa = math.cos(a), math.sin(a)
            n = len(V)
            hh = h * rng.uniform(0.75, 1.15)
            lean = rng.uniform(0.1, 0.32)
            V += [(x - sa * w, y + ca * w, z), (x + sa * w, y - ca * w, z), (x + ca * lean, y + sa * lean, z + hh)]
            CC += [c0, c0, c1]
            F.append((n, n + 1, n + 2))
        p.raw(V, F, CC, "field")

    def build_grass(self):
        """Roadside tufts and wild flowers, skipped near the camera's lanes."""
        rng, road = self.rng, self.road
        g = MB()
        for _ in range(26000):
            s = rng.uniform(0, road.L)
            P, T, N, _k = road.at(s)
            side = rng.choice((1, -1))
            d = rng.uniform(5.8, 17.0)
            p = P + N * side * d
            x, y = float(p[0]), float(p[1])
            if self.in_field(x, y):
                continue
            z = self.h(x, y)
            if rng.random() < 0.12:
                self.tuft(g, x, y, z, 0.5, C("#6ea840"), C("#cde27a"), 2)
                c = C(rng.choice(["#ffffff", "#ffd23f", "#ff7fa8", "#c58cf2"]))
                r = 0.09
                n = 0
                V = [(x + r, y, z + 0.55), (x, y + r, z + 0.55), (x - r, y, z + 0.55), (x, y - r, z + 0.55), (x, y, z + 0.62)]
                g.raw(V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [c] * 5, "flat")
            else:
                self.tuft(g, x, y, z, rng.uniform(0.32, 0.62), C("#5f9b3c"), C("#b6d85f"), 4)
        g.build("grass", recalc=False)

    # --- water
    def build_pond(self):
        px, py = self.pond
        b = MB()
        n = 96
        V = [(px, py, -0.4)]
        for i in range(n):
            a = 2 * math.pi * i / n
            wob = 1 + 0.10 * math.sin(3 * a + 1) + 0.06 * math.sin(5 * a)
            V.append((px + self.pond_r[0] * wob * math.cos(a) * 0.98, py + self.pond_r[1] * wob * math.sin(a) * 0.98, -0.4))
        b.add(V, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], (1, 1, 1), "water")
        b.build("pond", recalc=False)
        l, rng = MB(), self.rng
        pad, pad2, petal, heart = C("#3f9a58"), C("#5dbb66"), C("#ff9fc4"), C("#ffe27a")
        for _ in range(70):
            a, r = rng.uniform(0, 6.283), rng.uniform(0.2, 0.9)
            x, y = px + self.pond_r[0] * r * math.cos(a), py + self.pond_r[1] * r * math.sin(a)
            R = rng.uniform(0.45, 0.85)
            l.blob((x, y, -0.36), (R, R, 0.02), rng.choice((pad, pad2)), nu=14, nv=4)
            if rng.random() < 0.42:
                for k in range(7):
                    t = k / 7 * 6.283
                    l.blob((x + 0.17 * math.cos(t), y + 0.17 * math.sin(t), -0.18), (0.18, 0.09, 0.15), petal, nu=8, nv=5)
                l.blob((x, y, -0.13), 0.09, heart, "glow", nu=8, nv=5)
        for _ in range(70):  # reeds on the bank
            a = rng.uniform(0, 6.283)
            wob = 1 + 0.10 * math.sin(3 * a + 1) + 0.06 * math.sin(5 * a)
            k = rng.uniform(1.0, 1.1) * wob
            x, y = px + self.pond_r[0] * k * math.cos(a), py + self.pond_r[1] * k * math.sin(a)
            near_cam = math.hypot(x - (px + self.side_pond[0] * 21), y - (py + self.side_pond[1] * 21)) < 11
            near_wash = math.hypot(x - (px - self.side_pond[0] * 17), y - (py - self.side_pond[1] * 17)) < 9
            if near_cam or near_wash:
                continue  # keep the camera position and the washing spot open
            self.tuft(l, x, y, self.h(x, y) - 0.1, rng.uniform(1.2, 1.9), C("#4e8c3a"), C("#b6d65c"), 5)
        l.build("lotus", recalc=False)
        self.occ.append((float(px), float(py), max(self.pond_r) + 3))

    # --- village details
    def build_props(self):
        rng, road = self.rng, self.road
        # electric poles and sagging wires along one side
        b, w = MB(), MB()
        grey, side, prev, count = C("#8c8a84"), 1, None, 0
        s = 0.0
        while s < road.L - 5:
            p, _ = self.spot(s, side, 5.9)
            x, y = float(p[0]), float(p[1])
            z0 = self.h(x, y)
            _, T, N, _k = road.at(s)
            ok = self.clear(x, y, 1.0)
            if ok:
                self.poles.append((x, y))
                b.cyl((x, y, z0), (x, y, z0 + 7.0), 0.1, grey, n=6, r2=0.07, smooth=False)
                ax = Vector((float(N[0]), float(N[1]), 0.0))
                a = Vector((x, y, z0 + 6.7))
                b.box(a[:], (0.14, 0.14, 0.1), grey)
                b.cyl((a - ax * 0.8)[:], (a + ax * 0.8)[:], 0.05, C("#5c5a55"), n=5, smooth=False)
                cur = a
                if prev is not None and (cur - prev).length < 60:
                    for off in (-0.65, 0.65, 0.0):
                        pa = prev + prev_ax * off + Vector((0, 0, 0.1 if off == 0 else 0.06))
                        pb = cur + ax * off + Vector((0, 0, 0.1 if off == 0 else 0.06))
                        pts = [(pa + (pb - pa) * (k / 8) - Vector((0, 0, 1.1 * 4 * (k / 8) * (1 - k / 8))))[:] for k in range(9)]
                        w.tube(pts, 0.016, C("#23211f"), "glow", n=3)
                prev, prev_ax = cur, ax
                count += 1
            else:
                prev = None
            s += 34.0
        b.build("poles", ink=0.015)
        w.build("wires", recalc=False).visible_shadow = False
        # bunting strung across the village street
        B = MB()
        a0, a1 = self.zones["village"]
        s = a0 + 8
        flags = ["#e2413c", "#f5b72a", "#21a1a0", "#ee6fa0", "#ffffff", "#3f7bd9", "#7bbf3a"]
        while s < a1 - 4:
            P, T, N, _k = road.at(s)
            pa = np.array([P[0] - N[0] * 6.1, P[1] - N[1] * 6.1])
            pb = np.array([P[0] + N[0] * 6.1, P[1] + N[1] * 6.1])
            for q in (pa, pb):
                B.cyl((float(q[0]), float(q[1]), 0), (float(q[0]), float(q[1]), 6.3), 0.05, C("#9a7b52"), n=6, smooth=False)
            for row, h0 in enumerate((6.0, 5.2)):
                pts = []
                for k in range(19):
                    t = k / 18
                    q = pa + (pb - pa) * t
                    z = h0 - 1.1 * 4 * t * (1 - t)
                    pts.append((float(q[0]), float(q[1]), z))
                for k in range(1, 18, 1):
                    q0, q1 = np.array(pts[k][:2]), np.array(pts[k + 1][:2])
                    z = pts[k][2]
                    c = C(flags[(k + row * 3) % 7])
                    mid = (q0 + q1) / 2
                    v = [(float(q0[0]), float(q0[1]), z), (float(q1[0]), float(q1[1]), z), (float(mid[0]) + float(T[0]) * 0.05, float(mid[1]) + float(T[1]) * 0.05, z - 0.46)]
                    B.raw(v, [(0, 1, 2)], [c, c, mixc(c, (1, 1, 1), 0.12)], "flat")
            s += 15.0
        B.build("bunting", recalc=False).visible_shadow = False
        # a shrine with a saffron flag, tea stall, well, hay stacks, cart, cows
        self.shrine()
        self.stall()
        self.well()
        self.hay_and_cart()
        self.cows()

    def free_spot(self, zone, side, d, r, tries=60):
        a, b = self.zones[zone]
        for _ in range(tries):
            s = self.rng.uniform(a, b)
            p, yaw = self.spot(s, side, d)
            if self.clear(p[0], p[1], r):
                return float(p[0]), float(p[1]), yaw, s
        return None

    def shrine(self):
        b = MB()
        white, saffron = C("#fff5e4"), C("#ff8a1f")
        b.box((0, 0, 0.3), (4.2, 4.2, 0.6), C("#d7c5a4"))
        b.box((0, 0, 0.6 + 1.25), (2.8, 2.8, 2.5), white)
        b.box((0, -1.42, 0.6 + 0.95), (1.1, 0.06, 1.9), C("#7a2a1d"))
        for k in range(5):
            r = 1.5 - k * 0.27
            b.box((0, 0, 3.15 + k * 0.72), (2 * r, 2 * r, 0.76), saffron if k % 2 == 0 else white, top=0.82)
        b.blob((0, 0, 6.8), 0.26, C("#ffd25a"), "glow", nu=12, nv=8)
        b.cyl((0, 0, 6.9), (0, 0, 9.3), 0.04, C("#6b4a31"), n=6)
        b.add([(0, 0, 9.3), (1.5, 0.0, 8.9), (0, 0, 8.4)], [(0, 1, 2)], saffron, "flat")
        o = b.build("tpl_shrine", ink=0.03, coll="templates")
        o.hide_render = True
        o.hide_viewport = True
        o.modifiers.clear()
        spot = self.free_spot("village", 1, 15.0, 5.0)
        if spot:
            self.place(o, "shrine", spot[0], spot[1], spot[2], 1.0, 0.03)
            self.occ.append((spot[0], spot[1], 5.0))

    def stall(self):
        b = MB()
        blue, wood = C("#2c6fb5"), C("#845b35")
        b.box((0, 0, 0.55), (3.4, 1.3, 1.1), wood)
        b.box((0, -0.68, 0.55), (3.3, 0.04, 0.8), C("#f7d774"))
        b.box((0, 0, 1.13), (3.5, 1.4, 0.07), C("#e7d7b5"))
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.cyl((sx * 1.8, sy * 1.0, 0), (sx * 1.8, sy * 1.0, 2.9), 0.06, wood, n=6, smooth=False)
        b.add([(-2.2, -2.1, 2.45), (2.2, -2.1, 2.45), (2.2, 1.2, 3.1), (-2.2, 1.2, 3.1)], [(0, 1, 2, 3)], blue, "toon", False)
        for i in range(9):
            x = -2.2 + i * 0.5
            b.add([(x, -2.1, 2.45), (x + 0.45, -2.1, 2.45), (x + 0.45, -2.1, 2.05), (x, -2.1, 2.05)], [(0, 1, 2, 3)], C("#ffffff") if i % 2 else blue, "toon", False)
        with b.at((-0.6, 0, 1.17), (math.pi / 2, 0, 0)):
            b.lathe([(0, 0), (0.17, 0), (0.2, 0.17), (0.11, 0.33), (0, 0.34)], C("#b7bcc4"), "clean", n=14)
        for i in range(5):
            with b.at((0.15 + i * 0.27, 0.08, 1.17), (math.pi / 2, 0, 0)):
                b.lathe([(0, 0), (0.1, 0), (0.1, 0.36), (0.07, 0.4), (0, 0.4)], C(["#e2413c", "#f5b72a", "#21a1a0", "#ee6fa0", "#7bbf3a"][i]), "clean", n=10)
        b.box((0, -2.0, 0.42), (2.8, 0.42, 0.06), wood)
        for sx in (-1.1, 1.1):
            b.box((sx, -2.0, 0.2), (0.08, 0.36, 0.4), wood)
        o = b.build("tpl_stall", ink=0.02, coll="templates")
        o.hide_render = True
        o.hide_viewport = True
        o.modifiers.clear()
        for side in (-1, 1):
            spot = self.free_spot("village", side, 9.2, 3.6)
            if spot:
                self.place(o, f"stall{side}", spot[0], spot[1], spot[2], 1.0, 0.02)
                self.stalls.append((spot[0], spot[1], spot[2]))
                self.occ.append((spot[0], spot[1], 3.6))

    def well(self):
        b = MB()
        with b.at((0, 0, 0), (math.pi / 2, 0, 0)):
            b.lathe([(1.1, 0.0), (1.25, 0.0), (1.25, 0.95), (1.1, 0.95), (0.95, 0.5), (0, 0.5)], C("#c7b79c"), n=24, smooth=False)
        for s in (-1, 1):
            b.cyl((s * 1.3, 0, 0), (s * 1.3, 0, 2.6), 0.08, C("#6e4a2d"), n=6, smooth=False)
        b.cyl((-1.3, 0, 2.5), (1.3, 0, 2.5), 0.07, C("#6e4a2d"), n=6)
        b.cyl((0, 0, 2.5), (0, 0, 1.25), 0.012, C("#d6c49f"), n=4)
        with b.at((0, 0, 1.0), (math.pi / 2, 0, 0)):
            b.lathe([(0, 0), (0.14, 0), (0.2, 0.28), (0, 0.28)], C("#b7bcc4"), "clean", n=12)
        o = b.build("tpl_well", ink=0.02, coll="templates")
        o.hide_render = True
        o.hide_viewport = True
        o.modifiers.clear()
        spot = self.free_spot("hamlet", 1, 10.0, 3.0) or self.free_spot("village", 1, 10.0, 3.0)
        if spot:
            self.place(o, "well", spot[0], spot[1], 0.0, 1.0, 0.02)
            self.occ.append((spot[0], spot[1], 3.0))

    def hay_and_cart(self):
        rng = self.rng
        b = MB()
        with b.at((0, 0, 0), (math.pi / 2, 0, 0)):
            b.lathe([(0, 0), (1.5, 0), (1.72, 0.7), (1.45, 1.8), (0.65, 3.05), (0.14, 3.5), (0, 3.55)], C("#e0bf63"), n=20)
        for i in range(30):
            a = i / 30 * 6.283
            b.tube([(1.75 * math.cos(a), 1.75 * math.sin(a), 0.7), (0.66 * math.cos(a), 0.66 * math.sin(a), 3.08)], 0.02, C("#c49f45"), n=3)
        b.cyl((0, 0, 3.4), (0, 0, 4.2), 0.05, C("#6e4a2d"), n=5)
        hay = b.build("tpl_hay", ink=0.03, coll="templates")
        hay.hide_render, hay.hide_viewport = True, True
        hay.modifiers.clear()
        n = 0
        for _ in range(26):
            s = rng.uniform(0, self.road.L)
            side = rng.choice((1, -1))
            p, _y = self.spot(s, side, rng.uniform(10.5, 13))
            if self.clear(p[0], p[1], 3.2) and not self.in_field(p[0], p[1]):
                self.place(hay, f"hay{n}", p[0], p[1], rng.uniform(0, 6.28), rng.uniform(0.8, 1.15), 0.03)
                self.occ.append((p[0], p[1], 3.2))
                n += 1
        c = MB()
        wood = C("#9c6b3d")
        for sy in (-1, 1):
            with c.at((0, sy * 0.72, 0.72)):
                c.torus((0, 0, 0), 0.68, 0.05, C("#6a4726"), nu=24, nv=6)
                for i in range(10):
                    a = i * 0.628
                    c.cyl((0, 0, 0), (0.66 * math.cos(a), 0, 0.66 * math.sin(a)), 0.02, wood, n=4)
        c.box((0, 0, 1.0), (3.0, 1.1, 0.07), wood)
        for sy in (-1, 1):
            c.box((0, sy * 0.55, 1.25), (3.0, 0.05, 0.45), wood)
        c.tube([(1.5, 0, 1.0), (3.0, 0, 0.8), (3.9, 0, 0.72)], 0.07, wood, n=6)
        c.blob((-0.2, 0, 1.45), (1.2, 0.5, 0.42), C("#e0bf63"), e=0.7)
        cart = c.build("tpl_cart", ink=0.02, coll="templates")
        cart.hide_render, cart.hide_viewport = True, True
        cart.modifiers.clear()
        for side in (1, -1):
            spot = self.free_spot("village", side, 9.5, 4.0) or self.free_spot("hamlet", side, 9.5, 4.0)
            if spot:
                self.place(cart, f"cart{side}", spot[0], spot[1], spot[2] + 1.1, 1.0, 0.02)
                self.occ.append((spot[0], spot[1], 4.0))

    def cows(self):
        rng, tints = self.rng, ["#f3ead9", "#cfa77a", "#f3ead9", "#8d6a4c"]
        for i, t in enumerate(tints):
            col = C(t)
            b = MB()
            b.blob((0, 0, 0.98), (0.82, 0.32, 0.36), col, e=0.8)
            b.blob((0.32, 0, 1.36), (0.24, 0.18, 0.2), mixc(col, (0.85, 0.7, 0.55), 0.3))  # zebu hump
            b.blob((1.02, 0, 1.22), (0.28, 0.17, 0.18), col, e=0.85)
            b.blob((1.26, 0, 1.14), (0.1, 0.13, 0.1), C("#d8a79a"), nu=8, nv=6)
            for s in (-1, 1):
                b.tube([(0.94, s * 0.11, 1.36), (0.9, s * 0.2, 1.53), (0.96, s * 0.16, 1.66)], [0.035, 0.025, 0.006], C("#d4c4a2"), n=5)
                b.blob((0.84, s * 0.22, 1.32), (0.05, 0.13, 0.06), col, nu=8, nv=5)
                b.blob((1.14, s * 0.15, 1.27), 0.03, C("#17120f"), "glow", nu=6, nv=4)
                for x in (-0.55, 0.55):
                    b.cyl((x, s * 0.2, 0.84), (x, s * 0.22, 0.04), 0.075, col, n=7, r2=0.048)
                    b.blob((x, s * 0.22, 0.04), (0.07, 0.06, 0.04), C("#3a2a22"), nu=6, nv=4)
            b.tube([(-0.8, 0, 1.12), (-0.98, 0, 0.75), (-0.98, 0, 0.42)], [0.03, 0.02, 0.05], C("#5a4634"), n=5)
            o = b.build(f"tpl_cow{i}", ink=0.02, coll="templates")
            o.hide_render, o.hide_viewport = True, True
            o.modifiers.clear()
            for k in range(5):
                s = rng.uniform(0, self.road.L)
                p, _y = self.spot(s, rng.choice((1, -1)), rng.uniform(8.0, 11.5))
                if self.clear(p[0], p[1], 2.0) and not self.in_field(p[0], p[1]):
                    self.place(o, f"cow{i}_{k}", p[0], p[1], rng.uniform(0, 6.28), 1.0, 0.02)
                    self.occ.append((p[0], p[1], 2.0))

    # --- sky
    def build_sky(self):
        d = MB()
        d.blob((0, 0, -30), 2600, (1, 1, 1), "sky", nu=64, nv=32)
        s = d.build("sky", recalc=False)
        s.visible_shadow = False
        rng = self.rng
        # layered hills: flat, painted, further ones paler
        for j, (rad, hgt, col0) in enumerate(((760, 70, "#7fa98c"), (1010, 135, "#96b3b1"), (1320, 200, "#b6c6c6"))):
            b = MB()
            V, CC, F = [], [], []
            n = 240
            phase = rng.uniform(0, 6.283)
            c0, c1 = C(col0), mixc(C(col0), kit.HAZE_COLOR, 0.65)
            for i in range(n + 1):
                a = 2 * math.pi * i / n
                h = hgt * (0.55 + 0.27 * math.sin(a * 5 + phase) + 0.13 * math.sin(a * 13 + phase * 2) + 0.05 * math.sin(a * 37 + phase * 3))
                x, y = rad * math.cos(a), rad * math.sin(a)
                V += [(x, y, -20), (x, y, h)]
                CC += [c1, c0]
            F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
            b.raw(V, F, CC, "glow")
            o = b.build(f"hills{j}", recalc=False)
            o.visible_shadow = False
        # clouds: warm-bottomed puffs drifting slowly
        c = MB()
        top, under = C("#fffdf6"), C("#f6c6b4")
        for _ in range(46):
            a = rng.uniform(0, 6.283)
            r = rng.uniform(600, 1700)
            cx, cy, cz = r * math.cos(a), r * math.sin(a), rng.uniform(190, 430) * (0.5 + r / 1700)
            w = rng.uniform(90, 200) * (r / 1000)
            for k in range(rng.randint(7, 12)):
                x = cx + rng.uniform(-w, w) * math.cos(a + 1.57)
                y = cy + rng.uniform(-w, w) * math.sin(a + 1.57)
                R = rng.uniform(0.2, 0.42) * w
                c.blob((x, y, cz + rng.uniform(0, R * 0.5)), (R, R, R * 0.55), top, "glow", nu=12, nv=8, grad=(under, top))
        cl = c.build("clouds", recalc=False)
        cl.visible_shadow = False
        cd = cl.driver_add("rotation_euler", 2)
        cd.driver.expression = "frame*0.00005"
        # a flock of birds crossing the sky, wings on sine drivers
        for i in range(16):
            b = MB()
            ink = C("#2b2622")
            b.blob((0, 0, 0), (0.28, 0.06, 0.06), ink, "glow", nu=6, nv=4)
            bd = b.build(f"bird{i}", coll="birds", recalc=False)
            for s in (1, -1):
                w = MB()
                w.add([(0.12, 0, 0), (-0.14, 0, 0), (-0.05, s * 0.6, 0)], [(0, 1, 2)], ink, "glow")
                wo = w.build(f"bird{i}_w{s}", bd, coll="birds", recalc=False)
                dv = wo.driver_add("rotation_euler", 0)
                dv.driver.expression = f"{0.6 * s}*sin(frame*0.6+{i * 0.7})"
            x0 = -260 + 5.0 * ((i * 7) % 16)
            y0 = 60.0 + 4.0 * (i % 5) + 3.0 * ((i * 3) % 7)
            z0 = 42 + 1.6 * ((i * 5) % 9)
            dx = bd.driver_add("location", 0)
            dx.driver.expression = f"{x0}+frame*0.5"
            bd.location[1], bd.location[2] = y0, z0

    def build(self, log=print):
        self.build_ground()
        log("ground")
        self.build_road()
        log("road")
        self.build_pond()
        log("pond")
        self.reserve_banyan()
        n = self.build_houses()
        log(f"houses {n}")
        n = self.build_fields()
        log(f"fields {n}")
        self.build_trees()
        log("trees")
        self.build_grass()
        log("grass")
        self.build_props()
        log("props")
        self.build_sky()
        log("sky")
