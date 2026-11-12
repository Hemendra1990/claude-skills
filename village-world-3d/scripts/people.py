"""Village people: Ramu Kaka and the channel's cast as jointed 3D toon figures.

Every figure is rigid parts on joints: root (ground) > hips > torso > head, with two-segment arms and legs
solved from hand and foot targets. A `pose` dict drives one frame, so a figure can walk, sit, ride or work.
Local frame: +X forward, +Y to the figure's left, +Z up.
"""
import math
import random

from mathutils import Quaternion, Vector

from kit import C, MB, empty, mixc

INK = 0.0105
DOWN = Vector((0, 0, -1))
HAIR_BLACK, WHITE_HAIR = "#1E1A1C", "#F4F2EC"
SOLE, STRAP = "#7A4E2D", "#5A3820"
TAU = 2 * math.pi


def spec(name, **kw):
    base = dict(name=name, h=1.62, build=1.0, head=0.165, skin="#C68458", cheek="#D07A62", hair=("side", HAIR_BLACK),
                moustache=None, brow=("thin", HAIR_BLACK), eye=1.0, nose=1.0, glasses=False, beard=None, bindi=False,
                top="shirt", top_col="#4E86B8", sleeve="short", bottom="trousers", bottom_col="#6A5A3F", border=None,
                gamchha=None, feet="chappal", female=False, child=False, belly=0.0, sari_trim=None, earring=False)
    base.update(kw)
    return base


# Palettes come from each character's locked character.json or sprite sheet.
CAST = {
    "ramu": spec("ramu", h=1.58, build=1.14, head=0.178, skin="#D08B5B", cheek="#D9775E", hair=("turban", "#F08A24"),
                 moustache=("handlebar", WHITE_HAIR), brow=("bushy", WHITE_HAIR), eye=1.22, nose=1.7, top="kurta", top_col="#F2EAD8",
                 sleeve="long", bottom="dhoti", bottom_col="#FBF8F1", border="#8E2B2B", gamchha=("#C8372D", "#F4EDE0"), belly=0.02),
    "dada": spec("dada", h=1.55, build=0.98, head=0.17, skin="#C98F64", hair=("grey", "#C9C8C4"), moustache=("neat", "#D9D8D2"),
                 beard=("goatee", "#D9D8D2"), brow=("bushy", "#D9D8D2"), glasses=True, nose=1.25, top="kurta", top_col="#F4E8CF", sleeve="long",
                 bottom="dhoti", bottom_col="#F7EEDA", border="#B98A3A", gamchha=("#E0AE3C", "#F0CC66")),
    "ramesh": spec("ramesh", h=1.74, build=0.9, head=0.158, skin="#D49A6A", cheek="#DB8A70", hair=("side", "#1F1A1D"), top="shirt", top_col="#2F55C4",
                   sleeve="long", bottom="trousers", bottom_col="#7E8187", gamchha=("#F6F2E8", "#E0DACB")),
    "birju": spec("birju", h=1.68, build=1.1, head=0.168, skin="#8A5636", cheek="#A85E48", hair=("curly", "#17120F"), moustache=("thick", "#17120F"),
                  brow=("thick", "#17120F"), top="shirt", top_col="#A73A42", bottom="trousers", bottom_col="#D2C39B", nose=1.3),
    "kamla": spec("kamla", h=1.56, build=0.92, head=0.158, skin="#D9A071", cheek="#D97F6A", hair=("bun", "#1E1719"), brow=("thin", "#1E1719"), female=True,
                  bindi=True, earring=True, top="blouse", top_col="#2AA69A", bottom="sari", bottom_col="#EC4D86", sari_trim="#22A79A", eye=1.0),
    "radha": spec("radha", h=1.54, build=0.95, head=0.16, skin="#CC9165", cheek="#DE7A6A", hair=("plait", "#211A1D"), brow=("thin", "#211A1D"), female=True,
                  bindi=True, earring=True, top="blouse", top_col="#F2B51D", bottom="sari", bottom_col="#3E9A4A", sari_trim="#F2B51D", eye=1.1),
    "dadi": spec("dadi", h=1.46, build=0.95, head=0.16, skin="#AD744C", hair=("hood", "#22A0A0"), brow=("thin", "#D9D6CF"), female=True, bindi=True,
                 top="blouse", top_col="#1E8C8C", bottom="sari", bottom_col="#22A0A0", sari_trim="#F2D06B", eye=0.95),
    "kali": spec("kali", h=1.52, build=0.98, head=0.158, skin="#A8683F", cheek="#B9614A", hair=("hood", "#7B3FA6"), brow=("thin", "#1E1719"), female=True, bindi=True,
                 top="blouse", top_col="#6A3491", bottom="sari", bottom_col="#7B3FA6", sari_trim="#E7B73A"),
    "munni": spec("munni", h=1.12, build=0.72, head=0.172, skin="#D6A077", cheek="#E0705F", hair=("braids", "#3A2730"), brow=("thin", "#231B20"), eye=1.45, nose=0.6,
                  bindi=True, female=True, child=True, top="frock", top_col="#FB7A1E", bottom="frock", bottom_col="#FB7A1E", feet="red"),
    "chhotu": spec("chhotu", h=1.14, build=0.72, head=0.168, skin="#C58A5C", cheek="#D96B5A", hair=("curly", "#2A1E18"), brow=("thin", "#1E1A1C"), eye=1.42, nose=0.6, child=True,
                   top="polo", top_col="#2DB6D2", bottom="shorts", bottom_col="#F2C32A", feet="flip"),
    "golu": spec("golu", h=1.06, build=0.78, head=0.178, skin="#B98358", cheek="#D96B5A", hair=("shaved", "#8C603F"), brow=("thin", "#3A2A20"), eye=1.5, nose=0.55, child=True,
                 bindi=True, top="tee", top_col="#A7DC3B", bottom="shorts", bottom_col="#256A4A", feet="flip", belly=0.02),
    "gudiya": spec("gudiya", h=0.98, build=0.68, head=0.166, skin="#C78A5E", hair=("braids", "#231B20"), brow=("thin", "#231B20"), eye=1.45, nose=0.55, bindi=True, female=True,
                   child=True, top="frock", top_col="#F478A8", bottom="frock", bottom_col="#FFD23F", feet="red"),
    "tinku": spec("tinku", h=1.18, build=0.7, head=0.165, skin="#B87548", cheek="#C76B57", hair=("side", "#1E1A1C"), eye=1.35, nose=0.6, child=True, top="shirt", top_col="#F7C625",
                  bottom="shorts", bottom_col="#B59A62"),
    "shyam": spec("shyam", h=1.66, skin="#C68458", hair=("cap", "#FAF9F2"), top="shirt", top_col="#3E9A4A", bottom="lungi", bottom_col="#3F6FB4", border="#F4EDE0"),
    "hari": spec("hari", h=1.6, build=1.1, head=0.172, skin="#D08B5B", hair=("turban", "#B84B29"), moustache=("handlebar", WHITE_HAIR), brow=("bushy", WHITE_HAIR), eye=1.15, nose=1.5,
                 top="kurta", top_col="#EDE3CC", sleeve="long", bottom="dhoti", bottom_col="#FBF8F1", border="#3F6FB4", gamchha=("#2F7FB4", "#F4EDE0")),
    "elder": spec("elder", h=1.58, build=1.08, head=0.172, skin="#C2865A", hair=("turban", "#EAE4D3"), moustache=("handlebar", "#D9D6CC"), brow=("bushy", "#D9D6CC"), eye=1.1, nose=1.45,
                  top="kurta", top_col="#DCCFA9", sleeve="long", bottom="dhoti", bottom_col="#F5EFE0", border="#6B4A2F"),
    "farmer": spec("farmer", h=1.64, skin="#A5693F", hair=("wrap", "#F2EBDD"), moustache=("thick", "#1E191B"), brow=("thick", "#1E191B"), top="vest", top_col="#F1EDE2", bottom="lungi", bottom_col="#3C8D7D", border="#E6B53A"),
    "farmer2": spec("farmer2", h=1.68, build=1.04, skin="#98613A", hair=("wrap", "#D6442E"), moustache=("neat", "#1E191B"), top="shirt", top_col="#4E86B8", bottom="dhoti", bottom_col="#EFE6D0", border="#7A5A2E"),
    "milkman": spec("milkman", h=1.65, skin="#B5784C", hair=("curly", "#1E191B"), moustache=("neat", "#1E191B"), top="shirt", top_col="#E8BF3C", bottom="lungi", bottom_col="#8C4FA8", border="#F4EDE0"),
    "shopkeeper": spec("shopkeeper", h=1.6, build=1.26, head=0.17, skin="#C58B5E", hair=("grey", "#2A2426"), moustache=("neat", "#1E191B"), glasses=True, top="kurta", top_col="#EFE3C5",
                       sleeve="long", bottom="dhoti", bottom_col="#FBF7EC", border="#B5532E", belly=0.06),
    "vendor": spec("vendor", h=1.66, skin="#A5693F", hair=("side", "#1E191B"), moustache=("thick", "#1E191B"), top="shirt", top_col="#2F9C95", bottom="lungi", bottom_col="#C85A3C", border="#F2D06B", gamchha=("#F4EDE0", "#E2A23A")),
    "meera": spec("meera", h=1.55, build=0.92, skin="#BC8256", hair=("plait", "#231B20"), female=True, bindi=True, earring=True, top="blouse", top_col="#E8457A", bottom="sari", bottom_col="#F4A91F", sari_trim="#D32F4F", eye=1.05),
    "sunita": spec("sunita", h=1.58, build=0.94, skin="#CF9A6B", hair=("hood", "#D93A3A"), female=True, bindi=True, top="blouse", top_col="#2F55C4", bottom="sari", bottom_col="#D93A3A", sari_trim="#F2D06B"),
}


# ------------------------------------------------------------------------------- geometry helpers
def loft(b, rings, col, m="toon", n=14, colfn=None, smooth=True):
    """Stack of horizontal ellipses (z, rx, ry, cx, cy). colfn(ring, i) colours individual vertices."""
    verts, cols = [], []
    for r, ring in enumerate(rings):
        z, rx, ry = ring[:3]
        cx, cy = (ring[3] if len(ring) > 3 else 0.0), (ring[4] if len(ring) > 4 else 0.0)
        for i in range(n):
            a = TAU * i / n
            verts.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
            if colfn:
                cols.append(colfn(r, i))
    k = len(rings)
    faces = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(k - 1) for i in range(n)]
    faces += [tuple(range(n)), tuple(range((k - 1) * n, k * n))]
    b.add(verts, faces, cols if colfn else col, m, smooth)


def limb_seg(b, length, r0, r1, col, end=None):
    """A limb piece hanging along -Z from its joint, with a ball at the joint."""
    b.blob((0, 0, 0), r0 * 1.02, col, nu=10, nv=7)
    rings = [(0, r0, r0), (-length * 0.5, (r0 + r1) / 2, (r0 + r1) / 2), (-length, r1, r1)]
    if end:
        loft(b, rings, col, n=10)
        b.blob((0, 0, -length), r1 * 0.98, end, nu=10, nv=7)
    else:
        loft(b, rings, col, n=10)


def plaid(c0, c1):
    def f(k):
        return c0 if k % 2 == 0 else c1
    return f


def add_gamchha(b, r_neck_z, sw, cols, tail=0.3, front=0.13):
    """Rolled checked scarf round the neck with two tails down the chest."""
    a, c = C(cols[0]), C(cols[1])
    n = 48
    ring = [(0.02 + front * 0.78 * math.cos(TAU * i / n), 0.14 * math.sin(TAU * i / n), r_neck_z) for i in range(n + 1)]
    # many short rings, so colour bands stay sharp instead of blending
    b.tube(ring, 0.04, None, n=7, cols=[c if i % 8 < 2 else a for i in range(n + 1)])
    for s in (-1, 1):
        k = 30
        pts = [(front + 0.022 * (j / k) ** 0.5, s * 0.085, r_neck_z - 0.01 - tail * j / k) for j in range(k + 1)]
        b.tube(pts, [0.042] * (k + 1), None, n=6, cols=[c if j % 8 < 2 else a for j in range(k + 1)])
        for f in range(4):
            y = s * 0.085 + (f - 1.5) * 0.02
            b.cyl((front + 0.024, y, r_neck_z - tail - 0.01), (front + 0.03, y + 0.002, r_neck_z - tail - 0.06), 0.005, c, n=3)


# ------------------------------------------------------------------------------- heads
def head_mesh(b, eyes, mouth, s, talk=False, thin=None):
    """Build a cartoon head around the origin, facing +X. eyes and mouth may be other builders."""
    r = s["head"]
    skin, cheek = C(s["skin"]), C(s["cheek"])
    dark = mixc(skin, (0.2, 0.08, 0.05), 0.35)
    jaw = 0.1 if s["child"] else 0.0
    b.blob((0, 0, 0), (r * 0.98, r * 0.96, r * 1.05), skin, nu=20, nv=14, e=0.92)
    b.blob((r * 0.12, 0, -r * 0.42), (r * 0.8, r * (0.86 + jaw), r * 0.62), skin, nu=16, nv=10)
    for side in (-1, 1):
        b.blob((r * 0.68, side * r * 0.56, -r * 0.2), (r * 0.2, r * 0.3, r * 0.16), mixc(skin, cheek, 0.75), nu=10, nv=6)  # blush
        b.blob((-r * 0.08, side * r * 0.96, -r * 0.02), (r * 0.17, r * 0.1, r * 0.25), mixc(skin, dark, 0.3), nu=10, nv=7)
        if s["earring"]:
            b.blob((-r * 0.08, side * r * 1.02, -r * 0.34), r * 0.08, C("#F2B51D"), "clean", nu=8, nv=6)
    nz = s["nose"]
    b.blob((r * 0.97, 0, -r * 0.1), (r * 0.26 * nz ** 0.5, r * 0.21 * nz ** 0.6, r * 0.25 * nz ** 0.55), mixc(skin, cheek, 0.22), nu=12, nv=8)
    if s["bindi"]:
        b.blob((r * 0.96, 0, r * 0.43), (r * 0.03, r * 0.075, r * 0.075), C("#C8102E"), nu=10, nv=6)
    e = 0.3 * s["eye"] * r
    y0 = r * (0.3 + 0.045 * s["eye"])
    x0 = r * 0.72
    for side in (-1, 1):
        eyes.blob((x0, side * y0, 0), (e * 0.74, e * 0.98, e * 1.1), C("#FFFFFF"), nu=16, nv=10)
        eyes.blob((x0 + e * 0.62, side * (y0 - e * 0.06), -e * 0.05), (e * 0.2, e * 0.45, e * 0.5), C("#1A1110"), "glow", nu=12, nv=8)
        eyes.blob((x0 + e * 0.8, side * (y0 - e * 0.06) + e * 0.12, e * 0.18), (e * 0.05, e * 0.13, e * 0.15), C("#FFFFFF"), "glow", nu=8, nv=5)
    brow_kind, brow_col = s["brow"]
    bc, ez = C(brow_col), r * 0.22
    for side in (-1, 1):
        y = side * y0
        top = ez + e * 1.0
        pts = [(x0 + e * 0.5, y - side * e * 0.9, top - e * 0.02), (x0 + e * 0.62, y, top + e * 0.3), (x0 + e * 0.3, y + side * e * 1.15, top - e * 0.02)]
        if brow_kind == "bushy":
            b.tube(pts, [r * 0.05, r * 0.1, r * 0.06], bc, n=7)
            for k in range(3):
                b.blob((x0 + e * 0.5, y + side * (k - 1.0) * e * 0.5, top + e * 0.16), r * 0.06, bc, nu=7, nv=5)
        else:
            b.tube(pts, r * (0.05 if brow_kind == "thin" else 0.075), bc, n=6)
    if s["glasses"]:  # thin wire frames, no ink shell, or the rims fill in solid
        frame, g = C("#2A2026"), thin or b
        for side in (-1, 1):
            with g.at((x0 + e * 0.78, side * y0, ez), (0, 0, math.pi / 2)):
                g.torus((0, 0, 0), e * 1.12, r * 0.016, frame, "glow", nu=24, nv=5)
        g.cyl((x0 + e * 0.78, -y0 + e * 1.08, ez), (x0 + e * 0.78, y0 - e * 1.08, ez), r * 0.016, frame, "glow", n=5)
    mz = -r * 0.42
    mouth_x = r * 0.94
    # mouth is local to its own object so it can open while talking
    if talk:
        mouth.blob((0, 0, 0), (r * 0.06, r * 0.24, r * 0.17), C("#5E1A1A"), "glow", nu=12, nv=8)
        mouth.blob((r * 0.03, 0, r * 0.1), (r * 0.03, r * 0.19, r * 0.05), C("#FFFDF5"), "glow", nu=10, nv=5)
        mouth.blob((r * 0.04, 0, -r * 0.08), (r * 0.03, r * 0.13, r * 0.07), C("#D8605A"), "glow", nu=10, nv=5)
    else:
        pts = [(0, -r * 0.3, r * 0.08), (r * 0.02, -r * 0.15, -r * 0.02), (r * 0.04, 0, -r * 0.05), (r * 0.02, r * 0.15, -r * 0.02), (0, r * 0.3, r * 0.08)]
        mouth.tube(pts, r * 0.035, C("#5E1A1A"), "glow", n=5)
    if s["moustache"]:
        kind, col = s["moustache"]
        mc = C(col)
        z = -r * 0.3
        for side in (-1, 1):
            if kind == "handlebar":
                pts = [(r * 1.02, side * r * 0.04, z), (r * 1.02, side * r * 0.36, z - r * 0.05), (r * 0.9, side * r * 0.72, z - r * 0.02), (r * 0.72, side * r * 1.02, z + r * 0.24), (r * 0.66, side * r * 1.1, z + r * 0.42)]
                b.tube(pts, [r * 0.1, r * 0.17, r * 0.14, r * 0.07, r * 0.015], mc, n=8)
                for k in range(2):
                    b.blob((r * (1.03 - k * 0.07), side * r * (0.18 + k * 0.22), z - r * 0.03), (r * 0.11, r * 0.16, r * 0.1), mc, nu=9, nv=6)
            elif kind == "thick":
                pts = [(r * 1.03, side * r * 0.03, z), (r * 1.0, side * r * 0.32, z - r * 0.06), (r * 0.88, side * r * 0.56, z - r * 0.2)]
                b.tube(pts, [r * 0.11, r * 0.16, r * 0.04], mc, n=7)
            else:
                pts = [(r * 1.03, side * r * 0.03, z), (r * 0.99, side * r * 0.3, z - r * 0.05), (r * 0.9, side * r * 0.42, z - r * 0.04)]
                b.tube(pts, [r * 0.07, r * 0.08, r * 0.02], mc, n=6)
    if s["beard"]:
        b.blob((r * 0.72, 0, -r * 0.94), (r * 0.26, r * 0.28, r * 0.28), C(s["beard"][1]), nu=10, nv=8)
    hair(b, r, s)


def hair(b, r, s):
    kind, col = s["hair"]
    hc = C(col)
    light = mixc(hc, (1, 1, 1), 0.22)
    if kind == "turban":
        shade = mixc(hc, (0.3, 0.1, 0.02), 0.28)
        loft(b, [(r * 0.56, r * 1.0, r * 1.0, -r * 0.05), (r * 0.8, r * 1.15, r * 1.12, -r * 0.06), (r * 1.16, r * 1.2, r * 1.16, -r * 0.07), (r * 1.54, r * 0.98, r * 0.98, -r * 0.09),
                 (r * 1.74, r * 0.46, r * 0.48, -r * 0.11)], hc, n=20)
        for k in range(4):  # wraps of cloth
            z = r * (0.76 + k * 0.26)
            pts = [((r * (1.2 - k * 0.1)) * math.cos(a / 16 * TAU) - r * 0.06, (r * (1.16 - k * 0.1)) * math.sin(a / 16 * TAU), z + r * 0.12 * math.sin(a / 16 * TAU + k)) for a in range(17)]
            b.tube(pts, r * 0.045, shade if k % 2 else light, n=5)
        pts = [(-r * 0.9, r * 0.5, r * 0.7), (-r * 1.25, r * 0.72, r * 0.3), (-r * 1.28, r * 0.76, -r * 0.3), (-r * 1.12, r * 0.74, -r * 0.84)]
        b.tube(pts, [r * 0.3, r * 0.3, r * 0.26, r * 0.1], shade, n=7)
        tuft = C(s["brow"][1])
        for side in (-1, 1):
            b.blob((-r * 0.2, side * r * 0.9, r * 0.3), (r * 0.16, r * 0.08, r * 0.2), tuft, nu=9, nv=6)
    elif kind == "wrap":  # a farmer's cloth tied round the head
        loft(b, [(r * 0.34, r * 1.0, r * 1.0), (r * 0.56, r * 1.08, r * 1.06), (r * 0.82, r * 1.04, r * 1.02), (r * 0.98, r * 0.62, r * 0.62)], hc, n=18)
        b.blob((-r * 1.0, r * 0.2, r * 0.5), (r * 0.26, r * 0.18, r * 0.2), hc, nu=8, nv=6)
        b.tube([(-r * 1.05, r * 0.2, r * 0.45), (-r * 1.3, r * 0.28, r * 0.05), (-r * 1.32, r * 0.3, -r * 0.35)], [r * 0.14, r * 0.13, r * 0.05], hc, n=6)
        b.blob((-r * 0.2, 0, r * 0.3), (r * 0.72, r * 0.94, r * 0.6), C(HAIR_BLACK), nu=10, nv=7)
    elif kind == "cap":  # Gandhi cap
        loft(b, [(r * 0.4, r * 1.02, r * 0.84, 0), (r * 0.74, r * 1.0, r * 0.76, -r * 0.02), (r * 1.02, r * 0.86, r * 0.1, -r * 0.05)], hc, n=18)
        b.blob((-r * 0.34, 0, r * 0.2), (r * 0.7, r * 0.95, r * 0.8), C(HAIR_BLACK), nu=12, nv=8)
        b.tube([(r * 0.86, 0, r * 0.98), (-r * 0.86, 0, r * 0.98)], r * 0.05, mixc(hc, (0.5, 0.5, 0.45), 0.3), n=5)
    elif kind == "side":
        b.blob((-r * 0.2, 0, r * 0.42), (r * 0.98, r * 1.04, r * 0.76), hc, nu=16, nv=10)
        b.blob((-r * 0.5, 0, -r * 0.05), (r * 0.6, r * 0.98, r * 0.86), hc, nu=14, nv=9)
        b.blob((r * 0.45, r * 0.5, r * 0.78), (r * 0.52, r * 0.56, r * 0.26), hc, nu=12, nv=8)
        b.blob((r * 0.62, -r * 0.18, r * 0.62), (r * 0.34, r * 0.5, r * 0.2), hc, nu=10, nv=7)
    elif kind == "curly":
        b.blob((-r * 0.2, 0, r * 0.4), (r * 0.98, r * 1.04, r * 0.8), hc, nu=14, nv=9)
        b.blob((-r * 0.48, 0, -r * 0.05), (r * 0.62, r * 0.98, r * 0.86), hc, nu=14, nv=9)
        for k in range(30):
            a = k * 2.4
            e = 0.25 + 0.75 * ((k * 0.618) % 1)
            x = r * 1.0 * math.cos(a) * math.cos(e) * 0.95 - r * 0.15
            y = r * 1.08 * math.sin(a) * math.cos(e)
            z = r * 0.3 + r * 0.82 * math.sin(e)
            if x > r * 0.72 and z < r * 0.6:
                continue
            b.blob((x, y, z), r * 0.2, hc, nu=8, nv=6)
    elif kind == "grey":
        b.blob((-r * 0.4, 0, r * 0.14), (r * 0.72, r * 1.04, r * 0.86), hc, nu=14, nv=9)
        b.blob((r * 0.1, 0, r * 0.84), (r * 0.72, r * 0.8, r * 0.3), mixc(C(s["skin"]), hc, 0.25), nu=14, nv=8)
    elif kind == "shaved":
        b.blob((-r * 0.1, 0, r * 0.3), (r * 0.96, r * 0.98, r * 0.86), hc, nu=16, nv=10)
    elif kind in ("bun", "plait", "braids"):
        b.blob((-r * 0.18, 0, r * 0.42), (r * 0.96, r * 1.04, r * 0.76), hc, nu=16, nv=10)
        b.blob((-r * 0.5, 0, -r * 0.04), (r * 0.58, r * 0.98, r * 0.9), hc, nu=14, nv=9)
        for side in (-1, 1):
            b.blob((r * 0.56, side * r * 0.42, r * 0.72), (r * 0.42, r * 0.5, r * 0.22), hc, nu=12, nv=8)
        b.tube([(r * 0.92, 0, r * 0.76), (r * 0.5, 0, r * 0.98)], r * 0.016, C("#D6202A") if s["bindi"] and not s["child"] else mixc(hc, (0.8, 0.7, 0.6), 0.4), "glow", n=4)
        if kind == "bun":
            b.blob((-r * 1.02, 0, -r * 0.08), r * 0.42, hc, nu=12, nv=8)
            b.blob((-r * 1.16, r * 0.2, r * 0.18), r * 0.12, C("#F58AA3"), "glow", nu=8, nv=5)
        elif kind == "plait":
            pts = [(-r * 0.8, r * 0.4, -r * 0.3), (-r * 1.0, r * 0.74, -r * 0.8), (-r * 0.84, r * 0.84, -r * 1.6), (-r * 0.76, r * 0.84, -r * 2.5)]
            b.tube(pts, [r * 0.22, r * 0.2, r * 0.17, r * 0.08], hc, n=7)
            for k in range(6):
                b.blob((-r * (0.9 - k * 0.02), r * 0.82, -r * (0.7 + k * 0.28)), r * 0.09, C("#FFFDF5"), "glow", nu=7, nv=5)
        else:
            for side in (-1, 1):
                pts = [(-r * 0.2, side * r * 0.92, -r * 0.1), (-r * 0.14, side * r * 1.2, -r * 0.6), (r * 0.02, side * r * 1.22, -r * 1.2), (r * 0.08, side * r * 1.16, -r * 1.8)]
                b.tube(pts, [r * 0.22, r * 0.2, r * 0.17, r * 0.07], hc, n=7)
                bow = C("#D6202A")
                b.blob((r * 0.1, side * (r * 1.14 + r * 0.14), -r * 1.72), (r * 0.08, r * 0.2, r * 0.1), bow, nu=8, nv=5)
                b.blob((r * 0.1, side * (r * 1.14 - r * 0.14), -r * 1.72), (r * 0.08, r * 0.2, r * 0.1), bow, nu=8, nv=5)
    elif kind == "hood":  # sari end drawn over the head
        trim = C(s["sari_trim"] or "#F2D06B")
        loft(b, [(-r * 1.0, r * 1.0, r * 1.14, -r * 0.42), (-r * 0.4, r * 1.04, r * 1.2, -r * 0.34), (r * 0.3, r * 1.0, r * 1.22, -r * 0.26), (r * 0.86, r * 0.76, r * 1.0, -r * 0.2), (r * 1.3, r * 0.2, r * 0.26, -r * 0.2)], hc, n=18)
        arc = [(r * (0.55 - 0.8 * (1 - math.sin(a / 14 * math.pi))), r * 1.22 * math.cos(a / 14 * math.pi), r * (-0.6 + 1.82 * math.sin(a / 14 * math.pi))) for a in range(15)]
        b.tube(arc, r * 0.075, trim, n=6)


# ------------------------------------------------------------------------------- the jointed figure
class Person:
    def __init__(self, key, name=None, parent=None, talk=False, coll="people", seated=False):
        s = CAST[key]
        self.s, self.cast_key, self.name, self.talk, self.seated = s, key, name or key, talk, seated
        self.atool = None
        n = self.name
        k = s["h"] / 1.62
        if s["child"]:
            self.L1, self.L2, self.torso_len = 0.21 * k / 0.7, 0.21 * k / 0.7, 0.3 * k / 0.7
            self.La, self.Lb = 0.185 * k / 0.7, 0.175 * k / 0.7
        else:
            self.L1, self.L2, self.torso_len = 0.36 * k, 0.35 * k, 0.49 * k
            self.La, self.Lb = 0.28 * k, 0.26 * k
        self.ankle = 0.07 if not s["child"] else 0.055
        self.hip_z = self.L1 + self.L2 + self.ankle - 0.02
        self.sw = (0.19 if not s["child"] else 0.135) * s["build"]
        self.hw = (0.095 if not s["child"] else 0.07) * s["build"]
        self.root = empty(f"{n}_root", parent, coll=coll)
        self.hips = empty(f"{n}_hips", self.root, (0, 0, self.hip_z), coll=coll)
        self.torso = empty(f"{n}_torso", self.hips, coll=coll)
        self.neck_z = self.torso_len + 0.09 + s["head"] * 0.8
        self.head = empty(f"{n}_head", self.torso, (0.02, 0, self.neck_z), coll=coll)
        self.head.rotation_mode = self.torso.rotation_mode = "QUATERNION"
        self.tools = []
        self.objs = {}
        self._build()
        self.pose = {}

    def _bone(self, n, parent, build, ink=INK):
        o = empty(f"{self.name}_{n}", parent, coll="people")
        o.rotation_mode = "QUATERNION"
        b = MB()
        build(b)
        b.build(f"{self.name}_{n}_m", o, ink=ink, coll="people")
        self.objs[n] = o
        return o

    def _build(self):
        s = self.s
        skin = C(s["skin"])
        tc, bc = C(s["top_col"]), C(s["bottom_col"])
        b = s["build"]
        tl = self.torso_len
        child = s["child"]
        # --- head, eyes and mouth; the eyes and mouth are separate so they can blink and speak
        r = s["head"]
        head, eyes, mouth = MB(), MB(), MB()
        thin = MB()
        head_mesh(head, eyes, mouth, s, self.talk, thin)
        head.build(f"{self.name}_head_m", self.head, ink=INK, coll="people")
        if thin.V:
            thin.build(f"{self.name}_specs", self.head, coll="people")
        ez = r * 0.22
        e0 = empty(f"{self.name}_eyes", self.head, (0, 0, ez), coll="people")
        eyes.build(f"{self.name}_eyes_m", e0, ink=INK * 0.7, coll="people")
        m0 = empty(f"{self.name}_mouth", self.head, (r * 0.94, 0, -r * 0.46), coll="people")
        mouth.build(f"{self.name}_mouth_m", m0, coll="people")
        ph = (hash_str(self.name) % 628) / 100.0
        e0.driver_add("scale", 2).driver.expression = f"max(0.07, 1-40*max(0,sin(frame*0.058+{ph:.2f})-0.965))"
        if self.talk:
            m0.driver_add("scale", 2).driver.expression = f"0.35+0.65*abs(sin(frame*0.5+{ph:.2f}))"
        # --- torso
        tb = MB()
        bel = s["belly"]
        c0 = 0.13 * b
        w0 = 0.17 * b
        rings = [(-0.02, c0 * 1.05 + bel, w0, bel), (tl * 0.32, c0 * 1.1 + bel, w0 * 1.08, bel), (tl * 0.66, c0 * 1.12, w0 * 1.22, 0.0),
                 (tl * 0.93, c0 * 0.98, self.sw * 1.08, -0.01), (tl * 1.05, c0 * 0.62, self.sw * 0.76, -0.01), (tl * 1.1, 0.08, 0.1, 0.0)]
        if not child and s["female"]:
            rings[2] = (tl * 0.66, c0 * 1.3, w0 * 1.1, 0.03)
        loft(tb, rings, tc, n=16)
        tb.cyl((0.0, 0, tl * 0.96), (0.015, 0, tl + 0.13), 0.052 * (0.86 if child else 1.0), skin, n=9)
        if s["top"] in ("kurta",):  # placket and buttons
            tb.box((c0 * 1.1 + bel * 0.5, 0, tl * 0.74), (0.012, 0.05, tl * 0.5), mixc(tc, (0.5, 0.42, 0.3), 0.3))
            for k in range(3):
                tb.blob((c0 * 1.14 + bel * 0.4, 0, tl * (0.92 - k * 0.14)), 0.012, C("#A8865A"), nu=6, nv=4)
        if s["top"] == "shirt" or s["top"] == "polo":
            for side in (-1, 1):  # collar points
                tb.add([(0.05, side * 0.02, tl + 0.03), (0.16 * b, side * 0.13, tl * 0.97), (0.06, side * 0.14, tl + 0.06)], [(0, 1, 2)], mixc(tc, (1, 1, 1), 0.2), "toon", False)
            tb.box((c0 * 1.15, 0, tl * 0.5), (0.005, 0.02, tl * 0.92), mixc(tc, (0.2, 0.2, 0.2), 0.25))
        if s["top"] == "vest":
            for side in (-1, 1):
                tb.blob((c0 * 0.5, side * 0.14, tl * 1.06), (0.1, 0.05, 0.08), skin, nu=8, nv=5)
        if s["top"] == "frock":
            rnd = random.Random(self.name)
            for k in range(26):
                a, z = rnd.uniform(-1.9, 1.9), tl * rnd.uniform(0.05, 0.9)
                tb.blob((c0 * 1.16 * math.cos(a), w0 * 1.15 * math.sin(a), z), 0.012, C("#FFFFFF"), "flat", nu=6, nv=4)
        if s["gamchha"]:
            add_gamchha(tb, tl + 0.075, self.sw, s["gamchha"], tail=0.32 if not child else 0.2, front=c0 + 0.015)
        if s["bottom"] == "sari":  # the pallu: cloth across the chest and over one shoulder
            pal, trim = bc, C(s["sari_trim"])
            front = c0 * 1.26
            sash = [(front * 0.98, -w0 * 0.96, -0.03), (front * 1.06, -w0 * 0.2, tl * 0.32), (front * 1.04, w0 * 0.5, tl * 0.72), (0.05, self.sw * 0.86, tl * 1.04), (-c0 * 0.96, self.sw * 0.74, tl * 0.84), (-c0 * 1.1, self.sw * 0.7, tl * 0.32), (-c0 * 1.18, self.sw * 0.66, -0.08)]
            tb.tube(sash, [0.05, 0.095, 0.1, 0.09, 0.09, 0.1, 0.1], pal, n=7)
            tb.tube([(front * 1.09, -w0 * 0.9, -0.01), (front * 1.14, -w0 * 0.1, tl * 0.32 + 0.04), (front * 1.11, w0 * 0.66, tl * 0.72 + 0.03)], 0.016, trim, n=5)
        tb.build(f"{self.name}_torso_m", self.torso, ink=INK, coll="people")
        # --- hips: everything that hangs from the waist
        hb = MB()
        wz = 0.03
        bt = s["bottom"]
        lap = self.seated
        if lap and (bt in ("sari", "lungi") or s["top"] == "kurta"):
            cloth = tc if s["top"] == "kurta" else bc
            loft(hb, [(wz, c0 * 1.1 + s["belly"], w0 * 1.08, s["belly"] * 0.5), (-0.1, c0 * 1.36, w0 * 1.3), (-0.16, c0 * 1.3, w0 * 1.24)], cloth, n=18)
        elif bt in ("sari", "lungi", "frock") or s["top"] == "kurta":
            if bt == "sari":
                drop = self.hip_z + 0.02
                trim = C(s["sari_trim"])
                dark = mixc(bc, (0.15, 0.05, 0.1), 0.25)
                n = 24
                def fn(ring, i):
                    if ring >= 4:
                        return trim
                    return dark if (i % 2 == 1 and -5 <= (i - 0 if i < 12 else i - 24) <= 5) else bc
                loft(hb, [(wz, c0 * 1.1, w0 * 1.1), (-0.14, c0 * 1.44, w0 * 1.28), (-drop * 0.5, c0 * 1.5, w0 * 1.32), (-drop * 0.86, c0 * 1.72, w0 * 1.5), (-drop * 0.862, c0 * 1.72, w0 * 1.5), (-drop * 0.97, c0 * 1.86, w0 * 1.6)], bc, n=n, colfn=fn)
            elif bt == "lungi":
                drop = self.hip_z - 0.04
                hem = C(s["border"]) if s["border"] else bc
                loft(hb, [(wz, c0 * 1.05 + s["belly"], w0 * 1.05), (-0.16, c0 * 1.34, w0 * 1.26), (-drop * 0.88, c0 * 1.5, w0 * 1.4), (-drop * 0.882, c0 * 1.5, w0 * 1.4), (-drop, c0 * 1.5, w0 * 1.4)], bc, n=18,
                     colfn=lambda ring, i: hem if ring >= 3 else (mixc(bc, (0.95, 0.95, 0.9), 0.25) if (i % 3 == 0) else bc))
            elif bt == "frock":
                sk = bc
                loft(hb, [(wz + 0.04, c0 * 1.05, w0 * 1.1), (-0.03, c0 * 1.5, w0 * 1.46), (-0.2 * s["h"] / 1.12, c0 * 2.24, w0 * 2.1), (-0.255 * s["h"] / 1.12, c0 * 2.4, w0 * 2.24)], sk, n=22)
                rnd = random.Random(self.name + "skirt")
                for k in range(40):
                    a = rnd.uniform(0, TAU)
                    t = rnd.uniform(0.1, 0.92)
                    zz = -0.2 * s["h"] / 1.12 * t - 0.01
                    rx = c0 * (1.2 + 1.08 * t) * 1.02
                    ry = w0 * (1.16 + 0.98 * t) * 1.02
                    hb.blob((rx * math.cos(a), ry * math.sin(a), zz), 0.014, C("#FFFFFF"), "flat", nu=6, nv=4)
            else:  # kurta tails over dhoti or trousers
                drop = self.L1 * 1.06 + 0.1
                loft(hb, [(wz, c0 * 1.1 + s["belly"], w0 * 1.08, s["belly"] * 0.5), (-0.12, c0 * 1.34 + s["belly"] * 0.5, w0 * 1.26), (-drop * 0.7, c0 * 1.55, w0 * 1.42), (-drop, c0 * 1.7, w0 * 1.54)], tc, n=18)
        if bt == "dhoti" and not lap:
            pleat = C(s["bottom_col"])
            shade = mixc(pleat, (0.7, 0.62, 0.5), 0.45)
            drop = self.L1 + self.L2 * 0.56
            hem = C(s["border"]) if s["border"] else pleat
            loft(hb, [(-0.08, c0 * 0.3, 0.05, c0 * 1.12), (-drop * 0.7, c0 * 0.26, 0.055, c0 * 1.3), (-drop * 0.98, c0 * 0.24, 0.05, c0 * 1.3), (-drop, c0 * 0.24, 0.05, c0 * 1.3)], shade, n=10,
                 colfn=lambda ring, i: hem if ring >= 2 else shade)
        if bt == "shorts" or bt == "trousers":
            loft(hb, [(-0.02, c0 * 0.98, w0 * 1.0), (-0.1, c0 * 1.14, w0 * 1.16), (-0.17, c0 * 1.1, w0 * 1.12)], bc, n=16)
            if s["top"] in ("shirt", "polo", "tee"):  # untucked tail, kept clear of the trousers
                loft(hb, [(wz + 0.06, c0 * 1.14 + s["belly"], w0 * 1.18, s["belly"] * 0.5), (-0.05, c0 * 1.36 + s["belly"], w0 * 1.38), (-0.13, c0 * 1.42, w0 * 1.42)], tc, n=16)
        if hb.V:
            hb.build(f"{self.name}_hips_m", self.hips, ink=INK, coll="people")
        # --- legs
        L1, L2 = self.L1, self.L2
        for side, tag in ((1, "l"), (-1, "r")):
            tr = (0.094 if not child else 0.07) * b
            if bt == "dhoti":
                self._bone(f"thigh{tag}", self.hips, lambda m: limb_seg(m, L1, tr * 1.45, tr * 1.3, bc))
                hem = C(s["border"]) if s["border"] else bc
                def shin(m):
                    n = 12
                    drop = L2 * 0.72
                    loft(m, [(0.02, tr * 1.3, tr * 1.3), (-drop * 0.5, tr * 1.28, tr * 1.28), (-drop * 0.9, tr * 1.1, tr * 1.1), (-drop * 0.902, tr * 1.1, tr * 1.1), (-drop, tr * 1.0, tr * 1.0)], bc, n=n,
                         colfn=lambda ring, i: hem if ring >= 3 else bc)
                    m.tube([(0, 0, -drop * 0.7), (0, 0, -L2)], [tr * 0.68, tr * 0.56], skin, n=8)
                self._bone(f"shin{tag}", self.hips, shin)
            elif bt == "trousers":
                self._bone(f"thigh{tag}", self.hips, lambda m: limb_seg(m, L1, tr * 1.02, tr * 0.8, bc))
                self._bone(f"shin{tag}", self.hips, lambda m: limb_seg(m, L2, tr * 0.8, tr * 0.68, bc))
            elif bt == "shorts":
                def thigh(m):
                    limb_seg(m, L1, tr * 0.9, tr * 0.7, skin)
                    loft(m, [(0.03, tr * 1.3, tr * 1.3), (-L1 * 0.62, tr * 1.3, tr * 1.3)], bc, n=12)
                self._bone(f"thigh{tag}", self.hips, thigh)
                self._bone(f"shin{tag}", self.hips, lambda m: limb_seg(m, L2, tr * 0.68, tr * 0.5, skin))
            elif bt == "frock":
                self._bone(f"thigh{tag}", self.hips, lambda m: limb_seg(m, L1, tr * 0.78, tr * 0.66, skin))
                self._bone(f"shin{tag}", self.hips, lambda m: limb_seg(m, L2, tr * 0.68, tr * 0.5, skin))
            elif lap:  # sitting: the cloth wraps each leg
                self._bone(f"thigh{tag}", self.hips, lambda m: limb_seg(m, L1, tr * 1.3, tr * 1.12, bc))
                def wrapped(m):
                    limb_seg(m, L2 * 0.82, tr * 1.1, tr * 0.86, bc)
                    m.tube([(0, 0, -L2 * 0.7), (0, 0, -L2)], tr * 0.5, skin, n=8)
                self._bone(f"shin{tag}", self.hips, wrapped)
            else:  # under a sari or lungi: thin, so a bent knee stays inside the cloth
                self._bone(f"thigh{tag}", self.hips, lambda m: limb_seg(m, L1, tr * 0.42, tr * 0.36, bc))
                def covered(m):
                    limb_seg(m, L2 * 0.72, tr * 0.42, tr * 0.42, bc)
                    m.tube([(0, 0, -L2 * 0.6), (0, 0, -L2)], tr * 0.42, skin, n=8)
                self._bone(f"shin{tag}", self.hips, covered)
            sc = C({"chappal": SOLE, "flip": "#2E9EC4", "red": "#E23B3B"}.get(s["feet"], SOLE))
            def foot(m):
                ln = 0.15 if not child else 0.105
                m.blob((ln * 0.34, 0, -self.ankle * 0.45), (ln * 0.92, ln * 0.42, 0.04), skin, nu=12, nv=7)
                m.box((ln * 0.38, 0, -self.ankle + 0.008), (ln * 2.2, ln * 0.82, 0.016), sc, smooth=False)
                m.tube([(ln * 0.6, -ln * 0.4, -self.ankle * 0.6), (ln * 0.76, 0, -self.ankle * 0.3), (ln * 0.6, ln * 0.4, -self.ankle * 0.6)], 0.012, C(STRAP), n=5)
            self._bone(f"foot{tag}", self.hips, foot, ink=INK * 0.85)
        # --- arms
        La, Lb = self.La, self.Lb
        ar = (0.055 if not child else 0.043) * b
        sleeve = s["sleeve"]
        for side, tag in ((1, "l"), (-1, "r")):
            short = s["top"] in ("shirt", "polo", "tee", "frock", "blouse", "vest") and sleeve == "short"
            vest = s["top"] == "vest"
            def upper(m):
                if vest:
                    limb_seg(m, La, ar * 1.1, ar * 0.84, skin)
                    return
                if short:
                    limb_seg(m, La, ar * 0.9, ar * 0.84, skin)
                    m.blob((0, 0, 0), ar * 1.34, tc, nu=10, nv=7)
                    loft(m, [(0.02, ar * 1.32, ar * 1.32), (-La * 0.56, ar * 1.26, ar * 1.26)], tc, n=10)
                else:
                    limb_seg(m, La, ar * 1.24, ar * 1.02, tc)
            def lower(m):
                col = skin if short or vest else tc
                limb_seg(m, Lb, ar * 0.86, ar * 0.64, col)
                if not short and not vest:
                    loft(m, [(-Lb * 0.92, ar * 0.96, ar * 0.96), (-Lb, ar * 0.9, ar * 0.9)], mixc(tc, (0.6, 0.55, 0.45), 0.2), n=10)
                h = ar * 1.08
                m.blob((0.0, 0, -Lb - h * 0.75), (h * 0.72, h * 0.62, h * 1.08), skin, nu=10, nv=7)
                m.blob((h * 0.64, 0, -Lb - h * 0.3), (h * 0.36, h * 0.32, h * 0.64), skin, nu=8, nv=5)
            self._bone(f"upper{tag}", self.torso, upper)
            self._bone(f"fore{tag}", self.torso, lower)

    def add_tool(self, n, build, parent=None, loc=(0, 0, 0), animated=False):
        """A prop that stays on a body part, or follows the pose's `tool` when animated."""
        o = empty(f"{self.name}_{n}", parent or self.torso, loc, coll="people")
        o.rotation_mode = "QUATERNION"
        b = MB()
        build(b)
        b.build(f"{self.name}_{n}_m", o, ink=INK * 0.85, coll="people")
        self.tools.append(o)
        if animated:
            self.atool = o
        return o

    # --- applying a pose
    def _aim(self, obj, v):
        obj.rotation_quaternion = DOWN.rotation_difference(v.normalized())

    def _two(self, up, low, a, target, L1, L2, pole):
        a, t = Vector(a), Vector(target)
        d = t - a
        dist = max(1e-4, min(d.length, L1 + L2 - 1e-3))
        d = d.normalized()
        x = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist)
        h = math.sqrt(max(L1 * L1 - x * x, 0.0))
        p = Vector(pole)
        p = (p - d * p.dot(d))
        p = p.normalized() if p.length > 1e-5 else d.orthogonal().normalized()
        mid = a + d * x + p * h
        up.location = a
        self._aim(up, mid - a)
        low.location = mid
        self._aim(low, (a + d * dist) - mid)

    def apply(self, p):
        o = self.objs
        hz = p.get("hip_z", self.hip_z)
        self.hips.location = (p.get("hip_x", 0.0), 0.0, hz + p.get("hip_dz", 0.0))
        hip = Vector(self.hips.location)
        q = Quaternion((0, 1, 0), p.get("lean", 0.0)) @ Quaternion((1, 0, 0), p.get("roll", 0.0)) @ Quaternion((0, 0, 1), p.get("twist", 0.0))
        self.torso.rotation_quaternion = q
        self.head.rotation_quaternion = Quaternion((0, 0, 1), p.get("look", 0.0)) @ Quaternion((0, 1, 0), p.get("nod", 0.0))
        sz = self.torso_len * 0.94
        for side, tag, hand in ((1, "l", p["hl"]), (-1, "r", p["hr"])):
            sh = (0.0, side * self.sw, sz)
            self._two(o[f"upper{tag}"], o[f"fore{tag}"], sh, hand, self.La, self.Lb, p.get("elbow", (-0.45, side * 0.5, -1.0)))
        for side, tag, foot in ((1, "l", p["fl"]), (-1, "r", p["fr"])):
            hp = (0.0, side * self.hw, -0.02)
            ank = Vector((foot[0], foot[1], foot[2])) - hip
            self._two(o[f"thigh{tag}"], o[f"shin{tag}"], hp, ank, self.L1, self.L2, p.get("knee", (1.0, side * 0.12, 0.25)))
            o[f"foot{tag}"].location = ank
            o[f"foot{tag}"].rotation_quaternion = Quaternion((0, 1, 0), foot[3] if len(foot) > 3 else 0.0)
        if "tool" in p and self.atool:
            self.atool.location, self.atool.rotation_quaternion = p["tool"]

    def bones(self):
        """(object, datapath) for every animated channel of the figure."""
        out = [(self.hips, "location"), (self.torso, "rotation_quaternion"), (self.head, "rotation_quaternion")]
        for tag in "lr":
            for part in ("upper", "fore", "thigh", "shin", "foot"):
                out.append((self.objs[f"{part}{tag}"], "location"))
                out.append((self.objs[f"{part}{tag}"], "rotation_quaternion"))
        return out

    def key(self, frame):
        for obj, path in self.bones():
            obj.keyframe_insert(path, frame=frame)
        if self.atool:
            self.atool.keyframe_insert("location", frame=frame)
            self.atool.keyframe_insert("rotation_quaternion", frame=frame)

    def remove(self):
        import bpy
        for o in [self.root] + list(self.root.children_recursive):
            bpy.data.objects.remove(o)


def hash_str(t):
    v = 7
    for ch in t:
        v = (v * 31 + ord(ch)) % 100003
    return v


# ------------------------------------------------------------------------------- actions
def stand_feet(p, spread=1.15):
    return [(0.0, p.hw * spread, p.ankle, 0.0), (0.0, -p.hw * spread, p.ankle, 0.0)]


def rest_hands(p, t, ph=0.0):
    out = p.sw + 0.05
    z = p.torso_len * 0.94 - (p.La + p.Lb) * 0.95
    d = 0.012 * math.sin(t * 1.6 + ph)
    return (0.04 + d, out, z), (0.04 - d, -out, z)


def foot_cycle(u, stance):
    """Ankle offset through one stride, u in 0..1: 60% planted, 40% swinging."""
    if u < 0.6:
        v = u / 0.6
        return (0.5 - v) * stance, 0.0, 0.34 * max(0.0, (v - 0.72) / 0.28)
    v = (u - 0.6) / 0.4
    e = v * v * (3 - 2 * v)
    return (-0.5 + e) * stance, 0.11 * math.sin(math.pi * v), 0.42 * (1 - v) - 0.2 * math.sin(math.pi * v)


def walk(p, t, v=1.15, period=1.05, ph=0.0, carry=None):
    """No foot-slide: the planted foot travels backwards at exactly the ground speed."""
    u = (t / period + ph) % 1
    stance = v * period * 0.6
    fx = [foot_cycle((u + 0.5) % 1, stance), foot_cycle(u, stance)]
    a = p.ankle
    feet = [(fx[0][0], p.hw, a + fx[0][1], fx[0][2]), (fx[1][0], -p.hw, a + fx[1][1], fx[1][2])]
    bob = 0.018 * math.cos(u * TAU * 2)
    down = 0.03
    sz = p.torso_len * 0.94
    drop = (p.La + p.Lb) * 0.95
    sw = 0.2 * math.sin(u * TAU)
    hl = (0.05 + sw, p.sw + 0.05, sz - drop + abs(sw) * 0.2)
    hr = (0.05 - sw, -p.sw - 0.05, sz - drop + abs(sw) * 0.2)
    pose = dict(hip_dz=bob - down, lean=0.055, twist=0.06 * math.sin(u * TAU), roll=0.02 * math.cos(u * TAU), fl=feet[0], fr=feet[1], hl=hl, hr=hr, nod=0.03 * math.sin(u * TAU * 2), look=0.14 * math.sin(t * 0.7 + ph * 6))
    if carry == "pot":  # right hand steadies a pot on the head; the head stays level
        pose["hr"] = (0.04, -0.16, p.neck_z + p.s["head"] * 1.0)
        pose["nod"] = 0.0
        pose["lean"] = 0.02
    elif carry == "head":  # a basket on the head, both hands up
        pose["hl"] = (0.03, 0.16, p.neck_z + p.s["head"] * 1.0)
        pose["hr"] = (0.03, -0.16, p.neck_z + p.s["head"] * 1.0)
        pose["nod"], pose["lean"] = 0.0, 0.02
    elif carry == "stick":
        sw2 = 0.14 * math.sin(u * TAU)
        pose["hr"] = (0.2 + sw2, -p.sw - 0.08, sz - drop + 0.22)
        pose["lean"] = 0.18
        pose["nod"] = -0.1
    elif carry == "sack":
        pose["hl"] = (0.0, p.sw * 1.0, p.torso_len + 0.26)
        pose["hr"] = (0.05, -p.sw - 0.05, sz - drop + 0.3)
        pose["lean"] = 0.2
    elif carry == "cart":
        pose["hl"] = (0.48, p.sw * 0.9, sz - drop * 0.62)
        pose["hr"] = (0.48, -p.sw * 0.9, sz - drop * 0.62)
        pose["lean"] = 0.2
    return pose


def run(p, t, v=2.6, period=0.5, ph=0.0):
    u = (t / period + ph) % 1
    stance = v * period * 0.42
    def fc(w):
        if w < 0.42:
            k = w / 0.42
            return (0.5 - k) * stance, 0.0, 0.0
        k = (w - 0.42) / 0.58
        return (-0.5 + k) * stance, 0.2 * math.sin(math.pi * k), 0.3 * (1 - k)
    a, b = fc((u + 0.5) % 1), fc(u)
    sz = p.torso_len * 0.94
    sw = 0.24 * math.sin(u * TAU)
    k = p.La + p.Lb
    return dict(hip_dz=0.06 * abs(math.sin(u * TAU * 1.0)) - 0.03, lean=0.26, twist=0.14 * math.sin(u * TAU), fl=(a[0], p.hw, p.ankle + a[1], a[2]), fr=(b[0], -p.hw, p.ankle + b[1], b[2]),
                hl=(0.16 + sw, p.sw + 0.04, sz - k * 0.62 + abs(sw) * 0.3), hr=(0.16 - sw, -p.sw - 0.04, sz - k * 0.62 + abs(sw) * 0.3), nod=-0.08, look=0.0)


def idle(p, t, ph=0.0):
    f = stand_feet(p)
    hl, hr = rest_hands(p, t, ph)
    return dict(hip_dz=0.006 * math.sin(t * 1.5 + ph) - 0.01, roll=0.012 * math.sin(t * 0.8 + ph), lean=0.03, fl=f[0], fr=f[1], hl=hl, hr=hr, look=0.28 * math.sin(t * 0.42 + ph), nod=0.04 * math.sin(t * 0.9 + ph))


def wave(p, t, ph=0.0, both=False, jump=False):
    q = idle(p, t, ph)
    a = math.sin(t * 7.5 + ph)
    z = p.torso_len + (p.La + p.Lb) * 0.86
    q["hr"] = (0.08, -p.sw - 0.14 - 0.1 * a, z)
    if both:
        q["hl"] = (0.08, p.sw + 0.14 + 0.1 * a, z)
    q["look"] = 0.15 * math.sin(t * 0.8 + ph)
    q["nod"] = -0.12
    if jump:
        h = abs(math.sin(t * 5.5 + ph))
        q["hip_dz"] = 0.18 * h
        lift = 0.18 * h
        q["fl"] = (q["fl"][0], q["fl"][1], q["fl"][2] + lift, -0.2)
        q["fr"] = (q["fr"][0], q["fr"][1], q["fr"][2] + lift, -0.2)
    return q


def talk(p, t, ph=0.0):
    q = idle(p, t, ph)
    g = math.sin(t * 3.6 + ph)
    q["hr"] = (0.24 + 0.06 * g, -p.sw - 0.04, p.torso_len * 0.5 + 0.08 * g)
    q["look"] = 0.3 * math.sin(t * 0.55 + ph)
    q["nod"] = 0.1 * math.sin(t * 2.2 + ph)
    return q


def hips_on_hands(p, t, ph=0.0):
    q = idle(p, t, ph)
    z = p.torso_len * 0.16
    q["hl"], q["hr"] = (0.02, p.sw + 0.03, z), (0.02, -p.sw - 0.03, z)
    q["elbow"] = (-1.0, 0.0, 0.1)
    return q


def sit(p, t, seat, ph=0.0, drink=False, chat=False):
    """Seated on something `seat` metres high."""
    hz = seat + 0.08
    x = p.L1 * 0.92
    fz = p.ankle
    y = p.hw * 1.3
    hl = (0.26, p.sw * 0.8, p.torso_len * 0.06 + 0.02)
    hr = (0.26, -p.sw * 0.8, p.torso_len * 0.06 + 0.02)
    q = dict(hip_z=hz, lean=0.08, fl=(x, y, fz, 0.0), fr=(x, -y, fz, 0.0), hl=hl, hr=hr, look=0.3 * math.sin(t * 0.5 + ph), nod=0.05 * math.sin(t * 1.0 + ph), knee=(1.0, 0.0, 1.0))
    if drink:
        v = 0.5 + 0.5 * math.sin(t * 0.9 + ph)
        v = v ** 3
        z0, z1 = p.torso_len * 0.46, p.neck_z - 0.06
        q["hr"] = (0.24 - 0.05 * v, -0.1 - 0.04 * (1 - v), z0 + (z1 - z0) * v)
        q["nod"] = -0.08 - 0.3 * v
    if chat:
        q["hl"] = (0.3 + 0.05 * math.sin(t * 3 + ph), p.sw * 0.7, p.torso_len * 0.4)
        q["nod"] = 0.1 * math.sin(t * 2.0 + ph)
    return q


def squat_wash(p, t, ph=0.0):
    """Beating clothes at the water's edge: squatting, torso rocking forward."""
    v = 0.5 + 0.5 * math.sin(t * 3.2 + ph)
    x = 0.32
    z = p.torso_len * (0.16 + 0.34 * v)
    return dict(hip_z=p.L1 * 0.46 + p.ankle, lean=0.5 + 0.2 * v, fl=(0.22, p.hw * 1.5, p.ankle, 0.0), fr=(0.22, -p.hw * 1.5, p.ankle, 0.0), hl=(x + 0.16, 0.11, z), hr=(x + 0.16, -0.11, z), nod=-0.3, look=0.0, knee=(1.0, 0.0, 1.2))


def harvest(p, t, ph=0.0):
    """Bent double, reaching down into the crop."""
    f = stand_feet(p, 1.8)
    v = math.sin(t * 2.4 + ph)
    z = -0.08 + 0.1 * v
    return dict(hip_dz=-0.05, lean=1.08 + 0.1 * v, fl=f[0], fr=f[1], hl=(0.46 + 0.05 * v, 0.14, z), hr=(0.42 - 0.05 * v, -0.16, z), nod=-0.55, look=0.1 * v)


def hoe(p, t, ph=0.0):
    """Lifting and dropping a hoe on a two-second beat."""
    f = stand_feet(p, 1.7)
    u = ((t * 0.55 + ph) % 1)
    e = 0.5 - 0.5 * math.cos(u * TAU)
    lean = 0.55 - 0.42 * e
    sz = p.torso_len * 0.94
    hx = 0.42 - 0.05 * e
    z_up = sz + 0.05
    z_down = sz - 0.55
    z = z_down + (z_up - z_down) * e
    pitch = -(0.7 + 1.7 * e) - lean  # world-space shaft angle, corrected for the torso's lean
    tool = ((hx, -0.02, z), Quaternion((0, 1, 0), pitch))
    return dict(hip_dz=-0.04, lean=lean, fl=f[0], fr=f[1], hl=(hx, 0.1, z), hr=(hx + 0.2, -0.12, z - 0.1), nod=-0.2 * (1 - e), look=0.0, tool=tool)


def sweep(p, t, ph=0.0):
    f = stand_feet(p, 1.5)
    v = math.sin(t * 3.0 + ph)
    sz = p.torso_len * 0.94
    z = sz - 0.62
    return dict(hip_dz=-0.05, lean=0.72, fl=f[0], fr=f[1], hl=(0.36 + 0.14 * v, 0.1, z), hr=(0.5 + 0.14 * v, -0.1, z - 0.06), nod=-0.3, look=0.2 * v,
                tool=((0.5 + 0.14 * v, -0.02, z), Quaternion((0, 1, 0), -(0.36 + 0.24 * v) - 0.72)))


def pour(p, t, ph=0.0):
    """Tea-seller: raises the kettle high and tips it over a glass."""
    q = idle(p, t, ph)
    v = 0.5 + 0.5 * math.sin(t * 1.8 + ph)
    q["hr"] = (0.34, -0.18, p.torso_len * 0.72 + 0.32 * v)
    q["hl"] = (0.34, 0.14, p.torso_len * 0.38)
    q["nod"] = 0.32
    q["look"] = 0.0
    return q




def ride_pose(p, hip, lean, hands, feet, y=0.0, t=0.0, ph=0.0):
    """Seat a figure: hip (x, z), hands and feet given in the vehicle's own frame."""
    def to_torso(h):
        dx, dz = h[0] - hip[0], h[2] - hip[1]
        ca, sa = math.cos(lean), math.sin(lean)
        return (dx * ca - dz * sa, h[1] - y, dx * sa + dz * ca)
    a = p.ankle
    return dict(hip_z=hip[1], hip_x=hip[0], lean=lean, hl=to_torso(hands[0]), hr=to_torso(hands[1]),
                fl=(feet[0][0], feet[0][1] - y, feet[0][2] + a), fr=(feet[1][0], feet[1][1] - y, feet[1][2] + a),
                look=0.16 * math.sin(t * 0.7 + ph), nod=-lean * 0.85 + 0.03 * math.sin(t * 1.3 + ph), knee=(1.0, 0.0, 0.5))
