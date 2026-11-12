"""Trees and plants. Each kind is a trunk (inked) and a crown of many small leaves (no ink), which sway."""
import math

from mathutils import Vector

from kit import C, MB, mixc
from kit import sun_dir  # noqa: F401  (kept for shade tweaks)


def lumpy(b, c, r, col0, col1, rng, nu=14, nv=9, amp=0.12):
    """A rough ball: the shadowed mass under the leaves."""
    rx, ry, rz = r
    verts, faces, cols = [], [], []
    a0, a1, a2 = rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6)
    for j in range(nv + 1):
        lat = -math.pi / 2 + math.pi * j / nv
        for i in range(nu):
            lon = 2 * math.pi * i / nu
            k = 1 + amp * math.sin(3 * lon + a0) * math.cos(2 * lat + a1) + amp * 0.6 * math.sin(5 * lon + a2 + 3 * lat)
            z = math.sin(lat)
            verts.append((c[0] + rx * k * math.cos(lat) * math.cos(lon), c[1] + ry * k * math.cos(lat) * math.sin(lon), c[2] + rz * k * z))
            cols.append(mixc(col0, col1, (z + 1) / 2))
    for j in range(nv):
        for i in range(nu):
            a, d = j * nu + i, j * nu + (i + 1) % nu
            faces.append((a, d, d + nu, a + nu))
    b.add(verts, faces, cols, "toon", True)


def leaves(b, c, r, n, size, palette, rng, tall=1.0):
    """Lens-shaped leaves laid across the outer surface of a clump, tilted so the silhouette is ragged."""
    for _ in range(n):
        lon = rng.uniform(0, 2 * math.pi)
        z = rng.uniform(-0.45, 1.0)
        k = math.sqrt(max(0.0, 1 - z * z))
        nrm = Vector((k * math.cos(lon), k * math.sin(lon), z))
        p = Vector(c) + Vector((nrm.x * r[0], nrm.y * r[1], nrm.z * r[2])) * rng.uniform(0.9, 1.08)
        tilt = Vector((rng.uniform(-0.75, 0.75), rng.uniform(-0.75, 0.75), rng.uniform(-0.5, 0.9)))
        n2 = (nrm + tilt).normalized()
        u = n2.orthogonal().normalized()
        spin = rng.uniform(0, 6.28)
        v = n2.cross(u)
        u, v = u * math.cos(spin) + v * math.sin(spin), -u * math.sin(spin) + v * math.cos(spin)
        s = size * rng.uniform(0.7, 1.25)
        h = (z + 0.45) / 1.45
        shade = palette[min(len(palette) - 1, int(h * (len(palette) - 0.01) + rng.uniform(-0.6, 0.6)))] if palette else (1, 1, 1)
        q = [p + u * s, p + v * s * 0.52, p - u * s, p - v * s * 0.52]
        # keep the winding facing outward so the sun lights the leaf's upper face
        w = (q[1] - q[0]).cross(q[2] - q[0])
        if w.dot(n2) < 0:
            q = [q[0], q[3], q[2], q[1]]
        col = shade
        b.raw([x[:] for x in q], [(0, 1, 2, 3)], [col] * 4, "toon")


def limb(t, a, c, r0, r1, bark, rng, bow=0.5):
    """A bowed branch from a to c."""
    a, c = Vector(a), Vector(c)
    m = (a + c) / 2 + Vector((rng.uniform(-bow, bow), rng.uniform(-bow, bow), rng.uniform(0, bow)))
    t.tube([a[:], m[:], c[:]], [r0, (r0 + r1) / 2, r1], bark, n=7)


def trunk(t, h, r0, r1, bark, rng):
    """A tapering trunk with buttress roots at its foot."""
    lean = rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25)
    pts = [(lean[0] * (i / 4) ** 2, lean[1] * (i / 4) ** 2, h * i / 4) for i in range(5)]
    t.tube(pts, [r0, r0 * 0.82, (r0 + r1) / 2, r1 * 1.1, r1], bark, n=10)
    dark = mixc(bark, (0.08, 0.05, 0.03), 0.3)
    for i in range(5):
        a = i * 1.26 + rng.uniform(-0.2, 0.2)
        t.tube([(r0 * 0.6 * math.cos(a), r0 * 0.6 * math.sin(a), r0 * 1.2), (r0 * 1.8 * math.cos(a), r0 * 1.8 * math.sin(a), 0.0)], [r0 * 0.34, r0 * 0.12], dark, n=5)
    for i in range(6):  # streaks of bark
        a = i * 1.05
        z0 = h * rng.uniform(0.08, 0.5)
        t.tube([(r0 * 0.95 * math.cos(a), r0 * 0.95 * math.sin(a), z0), (r0 * 0.75 * math.cos(a + 0.2), r0 * 0.75 * math.sin(a + 0.2), z0 + h * 0.3)], r0 * 0.06, dark, "glow", n=3)
    return Vector(pts[-1])


def clumps(top, spread, height, n, r_small, r_big, rng, flat=0.7):
    out = []
    for i in range(n):
        lon = rng.uniform(0, 6.283)
        rr = spread * math.sqrt(rng.random())
        c = (top.x + rr * math.cos(lon), top.y + rr * math.sin(lon), top.z + height * (1 - (rr / spread) ** 2) * rng.uniform(0.5, 1.0))
        r = rng.uniform(r_small, r_big)
        out.append((c, (r, r, r * flat)))
    return out


def broadleaf(kind, rng):
    t, c = MB(), MB()
    P = {"mango": ("#6a4a2e", "#2f7d3b", "#3f8f3d", ["#2f7d3b", "#3f933f", "#5eab3f", "#83c24b"], 0.42),
         "neem": ("#6e5236", "#4f9a3c", "#6cae42", ["#4f9a3c", "#6cae42", "#92c84f", "#c0de63"], 0.3),
         "peepal": ("#8b7355", "#4d9c43", "#67b04a", ["#4d9c43", "#67b04a", "#8fc556", "#b9dd6a"], 0.46),
         "gulmohar": ("#5c4630", "#5a9c3f", "#e0552a", ["#e0492a", "#f0632f", "#f78b37", "#ffb04a"], 0.36),
         "amaltas": ("#6b4e33", "#6ba344", "#efc32f", ["#e8b81f", "#f5cc2f", "#ffdf4a", "#fff07a"], 0.32)}[kind]
    bark, dark, mid, pal, leaf = C(P[0]), C(P[1]), C(P[2]), [C(x) for x in P[3]], P[4]
    H = {"mango": rng.uniform(3.4, 4.6), "neem": rng.uniform(4.6, 6.0), "peepal": rng.uniform(5.2, 6.6), "gulmohar": rng.uniform(4.2, 5.4), "amaltas": rng.uniform(3.8, 4.8)}[kind]
    r0 = {"mango": 0.5, "neem": 0.34, "peepal": 0.48, "gulmohar": 0.38, "amaltas": 0.3}[kind]
    top = trunk(t, H, r0, r0 * 0.52, bark, rng)
    spread, height, n, rs, rb, flat = {"mango": (4.4, 4.6, 22, 1.4, 2.2, 0.82), "neem": (3.6, 5.2, 30, 0.9, 1.5, 0.8), "peepal": (4.4, 6.6, 24, 1.3, 2.1, 0.95),
                                       "gulmohar": (6.0, 2.2, 26, 1.2, 1.9, 0.5), "amaltas": (3.4, 3.8, 22, 0.9, 1.5, 0.8)}[kind]
    cls = clumps(top, spread, height, n, rs, rb, rng, flat)
    for i, (cc, r) in enumerate(cls):
        if i % 2 == 0 or kind in ("neem", "gulmohar"):
            limb(t, top[:], cc, r0 * 0.5, 0.05, bark, rng)
        lumpy(c, cc, (r[0] * 0.86, r[1] * 0.86, r[2] * 0.86), mixc(dark, (0.04, 0.12, 0.08), 0.35), dark if kind != "gulmohar" else mixc(mid, dark, 0.55), rng)
        count = int(95 * r[0] * r[0] / (leaf * leaf * 3.4))
        leaves(c, cc, r, count, leaf, pal, rng)
        if kind == "gulmohar":  # green feather showing through the blossom
            leaves(c, cc, r, count // 4, leaf, [C("#62a742"), C("#88bd4a")], rng)
    if kind == "mango":  # fruit hanging under the crown
        for _ in range(26):
            cc, r = rng.choice(cls)
            a = rng.uniform(0, 6.283)
            x, y, z = cc[0] + r[0] * 0.8 * math.cos(a), cc[1] + r[1] * 0.8 * math.sin(a), cc[2] - r[2] * rng.uniform(0.5, 0.95)
            c.cyl((x, y, z + 0.22), (x, y, z + 0.08), 0.012, C("#6b5a2a"), n=3)
            c.blob((x, y, z), (0.09, 0.08, 0.12), C(rng.choice(["#f5b93a", "#e8a32f", "#b9c64a"])), "clean", nu=8, nv=6)
    if kind == "amaltas":  # hanging chains of yellow flowers
        for _ in range(60):
            cc, r = rng.choice(cls)
            a = rng.uniform(0, 6.283)
            x, y = cc[0] + r[0] * rng.uniform(0.3, 1.0) * math.cos(a), cc[1] + r[1] * rng.uniform(0.3, 1.0) * math.sin(a)
            z = cc[2] - r[2] * 0.6
            ln = rng.uniform(0.7, 1.3)
            c.cyl((x, y, z), (x, y, z - ln), 0.012, C("#a8b84a"), n=3)
            for k in range(7):
                c.blob((x + rng.uniform(-0.05, 0.05), y + rng.uniform(-0.05, 0.05), z - ln * k / 7), 0.06, C(rng.choice(["#ffe14a", "#ffd21f", "#fff08a"])), "flat", nu=5, nv=3)
    return t, c


def banyan(rng):
    t, c = MB(), MB()
    bark, root = C("#6e4f35"), C("#8a6a4a")
    top = trunk(t, 3.6, 1.35, 0.7, bark, rng)
    for i in range(9):
        a = i / 9 * 6.283 + rng.uniform(-0.2, 0.2)
        ln = rng.uniform(5.5, 9.0)
        end = (ln * math.cos(a), ln * math.sin(a), rng.uniform(6.6, 7.8))
        limb(t, (0.6 * math.cos(a), 0.6 * math.sin(a), 3.2), end, 0.42, 0.14, bark, rng, bow=0.8)
    for _ in range(26):  # aerial roots
        a, r = rng.uniform(0, 6.283), rng.uniform(4.0, 9.5)
        x, y = r * math.cos(a), r * math.sin(a)
        low = 0.0 if rng.random() < 0.4 else rng.uniform(1.5, 4.5)
        t.tube([(x, y, 7.2), (x + 0.1, y, (7.2 + low) / 2), (x, y + 0.1, low)], [0.1, 0.07, 0.03], root, n=5)
    dark, pal = C("#2d7339"), [C(x) for x in ("#2f7d3b", "#3f933f", "#5eab3f", "#83c24b", "#b2d65e")]
    for cc, r in clumps(Vector((0, 0, 8.0)), 10.0, 3.6, 40, 1.8, 3.0, rng, 0.62):
        lumpy(c, cc, (r[0] * 0.86, r[1] * 0.86, r[2] * 0.86), mixc(dark, (0.04, 0.12, 0.08), 0.4), dark, rng)
        leaves(c, cc, r, int(95 * r[0] * r[0] / 0.6), 0.46, pal, rng)
    return t, c


def palm(rng):
    t, c = MB(), MB()
    lean, ang, H = rng.uniform(0.8, 3.0), rng.uniform(0, 6.283), rng.uniform(9.0, 13.5)
    n = 16
    pts = [(lean * (i / n) ** 1.8 * math.cos(ang), lean * (i / n) ** 1.8 * math.sin(ang), H * i / n) for i in range(n + 1)]
    ring0, ring1 = C("#8b6c4c"), C("#6f543a")
    rr = [0.42 - 0.2 * (i / n) ** 0.5 + (0.1 * (1 - i / 3) if i < 3 else 0) for i in range(n + 1)]
    t.tube(pts, rr, None, n=10, cols=[ring0 if i % 2 else ring1 for i in range(n + 1)])
    top = Vector(pts[-1])
    t.blob((top.x, top.y, top.z + 0.1), (0.42, 0.42, 0.5), C("#9aa84a"))
    for _ in range(9):  # coconuts in the crown
        a = rng.uniform(0, 6.283)
        c.blob((top.x + 0.46 * math.cos(a), top.y + 0.46 * math.sin(a), top.z - 0.34 + rng.uniform(-0.1, 0.16)), 0.19, C(rng.choice(["#86993d", "#a3a84a", "#6f8236"])), "clean", nu=10, nv=7)
    for i in range(20):
        a = i * 0.4 + rng.uniform(-0.12, 0.12)
        ln = rng.uniform(4.2, 5.8)
        up = rng.uniform(-0.1, 0.95)
        ca, sa = math.cos(a), math.sin(a)
        k = 24
        spine = []
        for j in range(k + 1):
            s = j / k
            spine.append(top + Vector((ca * ln * s, sa * ln * s, up * ln * s - 0.82 * ln * s * s + 0.2)))
        c.tube([p[:] for p in spine[::4]], 0.032, C("#b4b65a"), n=4)
        side = Vector((-sa, ca, 0))
        for j in range(2, k + 1):
            s = j / k
            lf = 1.45 * math.sin(math.pi * min(1.0, s * 1.02)) ** 0.55 + 0.1
            for sgn in (-1, 1):
                p = spine[j]
                g = mixc(C("#3c8f3e"), C("#8fcb4a"), rng.random() * 0.55 + s * 0.45)
                end = p + side * sgn * lf + Vector((ca * 0.2, sa * 0.2, -0.65 * lf))
                b = p + Vector((ca * 0.22, sa * 0.22, 0))
                c.raw([p[:], b[:], end[:]], [(0, 1, 2)], [g, g, mixc(g, C("#d7e478"), 0.35)], "flat")
    return t, c


def banana(rng):
    t, c = MB(), MB()
    h = rng.uniform(1.9, 2.6)
    t.tube([(0, 0, 0), (0, 0, h * 0.5), (0, 0, h)], [0.21, 0.16, 0.1], C("#8fae55"), n=9)
    for i in range(10):
        a = i * 0.82 + rng.uniform(-0.15, 0.15)
        ca, sa = math.cos(a), math.sin(a)
        ln, up = rng.uniform(2.4, 3.3), rng.uniform(0.5, 1.15)
        V, F, CC = [], [], []
        n = 12
        for k in range(n + 1):
            s = k / n
            rr = ln * s
            z = h + up * ln * s - 1.2 * ln * s * s
            half = 0.62 * math.sin(math.pi * s) ** 0.5 + 0.02
            torn = 0.82 if (k % 3 == 1 and rng.random() < 0.5) else 1.0
            p = (ca * rr, sa * rr, z)
            V += [(p[0] - sa * half * torn, p[1] + ca * half * torn, p[2] - 0.08 * half), p, (p[0] + sa * half * torn, p[1] - ca * half * torn, p[2] - 0.08 * half)]
            g = mixc(C("#5ea03a"), C("#b8d958"), s * 0.7 + rng.random() * 0.2)
            CC += [g, mixc(g, C("#e6efa5"), 0.42), mixc(g, C("#3f8a35"), 0.25)]
        for k in range(n):
            for j in range(2):
                F.append((k * 3 + j, k * 3 + j + 1, (k + 1) * 3 + j + 1, (k + 1) * 3 + j))
        c.add(V, F, CC, "toon", True)
    if rng.random() < 0.6:  # a bunch and its purple flower
        c.tube([(0, 0, h), (0.55, 0, h - 0.1), (0.72, 0, h - 0.55)], 0.03, C("#7f9a44"), n=5)
        for k in range(16):
            a = k * 1.1
            c.blob((0.7 + 0.13 * math.cos(a), 0.13 * math.sin(a), h - 0.2 - k * 0.04), (0.06, 0.06, 0.11), C("#b8cf4c"), nu=7, nv=5)
        c.blob((0.74, 0, h - 0.92), (0.12, 0.12, 0.22), C("#7a2f55"), "clean", nu=10, nv=7)
    return t, c


def papaya(rng):
    t, c = MB(), MB()
    h = rng.uniform(3.2, 4.4)
    t.tube([(0, 0, 0), (0.1, 0, h * 0.5), (0.0, 0.05, h)], [0.15, 0.12, 0.08], C("#a59b73"), n=8)
    for i in range(12):
        a = i * 0.9
        ca, sa = math.cos(a), math.sin(a)
        ln = rng.uniform(1.0, 1.5)
        tip = (ca * ln, sa * ln, h + 0.5 - 0.3 * ln)
        c.cyl((0, 0.05, h), tip, 0.022, C("#b9c26a"), n=4)
        p = Vector(tip)
        V = [p[:]]
        CC = [C("#7ab844")]
        for k in range(14):
            t2 = k / 14 * 6.283
            rr = 0.48 + 0.2 * (1 if k % 2 == 0 else -0.45)
            V.append((p.x + rr * math.cos(t2), p.y + rr * math.sin(t2), p.z - 0.06 + 0.1 * math.sin(t2 * 3)))
            CC.append(mixc(C("#4e9a3c"), C("#9fd253"), rng.random()))
        c.add(V, [(0, k + 1, (k + 1) % 14 + 1) for k in range(14)], CC, "toon", True)
    for _ in range(8):
        a = rng.uniform(0, 6.283)
        c.blob((0.2 * math.cos(a), 0.05 + 0.2 * math.sin(a), h - rng.uniform(0.1, 0.8)), (0.1, 0.1, 0.18), C(rng.choice(["#bcc94a", "#e3a83a", "#8fb040"])), "clean", nu=8, nv=6)
    return t, c


def bamboo(rng):
    t, c = MB(), MB()
    for i in range(22):
        a = rng.uniform(0, 6.283)
        r = rng.uniform(0.1, 0.9)
        x, y = r * math.cos(a), r * math.sin(a)
        H = rng.uniform(7.0, 11.0)
        out = rng.uniform(0.6, 2.4)
        pts = [(x + out * math.cos(a) * (k / 8) ** 2.2, y + out * math.sin(a) * (k / 8) ** 2.2, H * k / 8) for k in range(9)]
        cols = [C("#7ea83f") if k % 2 else C("#5f8c35") for k in range(9)]
        t.tube(pts, [0.07 - 0.005 * k for k in range(9)], None, n=6, cols=cols)
        pal = [C(x2) for x2 in ("#4f9a3c", "#6cae42", "#a6d055")]
        for k in range(3, 9):
            leaves(c, pts[k], (0.8, 0.8, 0.5), 16, 0.3, pal, rng)
    return t, c


def bush(rng):
    t, c = MB(), MB()
    t.tube([(0, 0, 0), (0, 0, 0.5)], [0.1, 0.05], C("#6b4a31"), n=5)
    pal = [C(x) for x in ("#3f8f3d", "#5eab3f", "#8cc24c")]
    petals = rng.choice((["#ff9a1f", "#ffb62e", "#f5642d"], ["#ec3f67", "#f76d8f", "#ffb1c2"], ["#fff0a8", "#ffffff", "#ffd24a"]))
    for cc, r in clumps(Vector((0, 0, 0.55)), 0.95, 0.75, 8, 0.45, 0.72, rng, 0.82):
        lumpy(c, cc, (r[0] * 0.86, r[1] * 0.86, r[2] * 0.86), C("#2f7d3b"), C("#3f8f3d"), rng)
        leaves(c, cc, r, 60, 0.16, pal, rng)
        for _ in range(9):
            a, z = rng.uniform(0, 6.283), rng.uniform(0.1, 1.0)
            k = math.sqrt(1 - z * z)
            p = (cc[0] + r[0] * k * math.cos(a) * 1.04, cc[1] + r[1] * k * math.sin(a) * 1.04, cc[2] + r[2] * z * 1.04)
            c.blob(p, 0.065, C(rng.choice(petals)), "flat", nu=7, nv=5)
    return t, c


KINDS = {"mango": lambda r: broadleaf("mango", r), "neem": lambda r: broadleaf("neem", r), "peepal": lambda r: broadleaf("peepal", r), "gulmohar": lambda r: broadleaf("gulmohar", r),
         "amaltas": lambda r: broadleaf("amaltas", r), "palm": palm, "banana": banana, "papaya": papaya, "bamboo": bamboo, "bush": bush, "banyan": banyan}
PASSES = {"mango": 3, "neem": 3, "peepal": 2, "gulmohar": 2, "amaltas": 2, "palm": 4, "banana": 3, "papaya": 2, "bamboo": 2, "bush": 3, "banyan": 1}
