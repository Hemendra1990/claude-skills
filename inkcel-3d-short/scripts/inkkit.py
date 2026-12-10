"""inkkit.py - hand-inked cartoon-cel drawing kit (Python -> SVG -> rsvg-convert -> PNG).

Every line is a FILLED variable-width polygon built by `stroke()` (Catmull-Rom smoothing, pressure swell,
tapered pointed ends, slight wobble). Never use SVG `stroke=`. Every part reseeds its own RNG (`seed=` is a
string such as "ravi.head.neutral"), so a part redraws identically on every frame and only what you change moves.

Units: design pixels of the part canvas. Render parts at 2x (`render(svg, png, scale=2)`).
Ink weight target: 3-5 px at 1080 wide on screen -> pass w in design px and let the rig scale decide.

Quick use:
    from inkkit import *
    d = Doc(600, 800)
    d.add(blob([(300,120),(420,200),(400,380),(300,430),(190,370),(180,200)], SKIN, seed="a.head"))
    d.add(eye(260, 260, 22, seed="a.eyeL"))
    d.save("head.png", scale=2)
"""
from __future__ import annotations
import math, random, subprocess, hashlib, os, tempfile

# ---------- locked ink + default palette (override PAL per video, keep 4-5 colours) ----------
INK = "#170b08"        # warm sepia-black, never navy, never #000
FINE = "#4d140a"       # finest strokes, dark red, drawn at FINE_OP opacity
FINE_OP = 0.72
LILAC = "#ddd0ee"      # eye whites + shock discs
PAL = dict(blue="#3d5fb8", skin="#ee7a5e", skin_dk="#c4553f", skin_lt="#ffa98a",
           pale="#f4e8cf", gold="#e0a526", red="#b8322a", green="#4f8a4a")


def R(seed) -> random.Random:
    """Seeded RNG per body part. seed may be str or int."""
    if isinstance(seed, str):
        seed = int(hashlib.md5(seed.encode()).hexdigest()[:8], 16)
    return random.Random(seed)


# ---------- geometry ----------
def catmull(pts, n=10, closed=False):
    """Catmull-Rom through pts, n samples per segment."""
    if len(pts) < 3:
        if len(pts) == 2:
            (x0, y0), (x1, y1) = pts
            return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
        return list(pts)
    P = list(pts)
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(P[-2])
    return out


def _noise1(rng, n, octaves=2):
    """Smooth 1-D noise, values ~[-1,1], length n."""
    out = [0.0] * n
    for o in range(octaves):
        k = 3 * (2 ** o)
        knots = [rng.uniform(-1, 1) for _ in range(k + 2)]
        amp = 0.5 ** o
        for i in range(n):
            u = i / max(1, n - 1) * k
            a = int(u); f = u - a; f = f * f * (3 - 2 * f)
            out[i] += amp * (knots[a] * (1 - f) + knots[a + 1] * f)
    return out


def _fmt(pts):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


# ---------- the ink line ----------
def stroke(pts, w=4.0, seed=0, taper=(0.22, 0.28), wobble=0.5, press=None, color=INK, opacity=1.0, n=8,
           closed=False, swell=0.35):
    """Variable-width filled polygon along pts. w = max width. press(t)->0..1 overrides the default pressure.
    Pointed ends: width -> ~0 over the first taper[0] and last taper[1] of the length."""
    rng = R(seed)
    c = catmull(pts, n, closed)
    m = len(c)
    if m < 2:
        return ""
    nz = _noise1(rng, m)
    nzw = _noise1(rng, m, 1)
    # wobble positions along the normal
    L = [0.0]
    for i in range(1, m):
        L.append(L[-1] + math.dist(c[i], c[i - 1]))
    tot = L[-1] or 1
    left, right = [], []
    for i in range(m):
        t = L[i] / tot
        a = c[max(0, i - 1)]; b = c[min(m - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        if press:
            p = press(t)
        elif closed:
            p = 0.65 + swell * 0.5 * (1 + nzw[i])
        else:
            t0, t1 = taper
            up = min(1, t / t0) if t0 > 0 else 1
            dn = min(1, (1 - t) / t1) if t1 > 0 else 1
            p = (math.sin(min(up, dn) * math.pi / 2) ** 0.8) * (1 - swell + swell * (0.5 + 0.5 * nzw[i]))
        hw = max(0.08, w * 0.5 * p)
        ox, oy = c[i][0] + nx * nz[i] * wobble, c[i][1] + ny * nz[i] * wobble
        left.append((ox + nx * hw, oy + ny * hw))
        right.append((ox - nx * hw, oy - ny * hw))
    poly = left + right[::-1]
    op = f' fill-opacity="{opacity}"' if opacity < 1 else ""
    return f'<path d="{_fmt(poly)}" fill="{color}"{op}/>'


def fine(pts, w=2.2, seed=0, **k):
    """Finest detail strokes: dark red, slightly see-through."""
    return stroke(pts, w, seed, color=FINE, opacity=FINE_OP, **k)


def jitter(pts, amt=1.2, seed=0, n=6, closed=True):
    """Smooth a closed outline and jitter its edge so the shape looks hand-cut."""
    rng = R(seed)
    c = catmull(pts, n, closed)
    nz = _noise1(rng, len(c), 3)
    out = []
    cx = sum(p[0] for p in c) / len(c); cy = sum(p[1] for p in c) / len(c)
    for (x, y), v in zip(c, nz):
        dx, dy = x - cx, y - cy; d = math.hypot(dx, dy) or 1
        out.append((x + dx / d * v * amt, y + dy / d * v * amt))
    return out


def fill(pts, color, seed=0, amt=1.0, opacity=1.0):
    op = f' fill-opacity="{opacity}"' if opacity < 1 else ""
    return f'<path d="{_fmt(jitter(pts, amt, seed))}" fill="{color}"{op}/>'


def blob(pts, color, seed=0, w=4.2, amt=1.2, line=True):
    """Flat-filled hand-cut shape + closed swelling ink outline (outline drawn with stroke, closed)."""
    s = str(seed)
    out = fill(pts, color, s + ".f", amt)
    if line:
        out += stroke(jitter(pts, amt, s + ".f") + [jitter(pts, amt, s + ".f")[0]], w, s + ".l", closed=False,
                      taper=(0.03, 0.05), swell=0.45)
    return out


def shade(pts, color, seed=0, amt=0.8):
    """Hard-edged flat shade/light patch (no line). Use skin_dk where something throws shade, skin_lt on fat/bone."""
    return fill(pts, color, seed, amt)


_CLIP = [0]


def clip(body, clip_pts, cid="c"):
    """Clip body svg to a polygon (keeps shade patches inside a shape). Ids are made unique per call."""
    _CLIP[0] += 1; cid = f"{cid}_{_CLIP[0]}"
    return (f'<clipPath id="{cid}"><path d="{_fmt(catmull(clip_pts, 6, True))}"/></clipPath>'
            f'<g clip-path="url(#{cid})">{body}</g>')


# ---------- texture marks (short ticks, dots, dash rows - never long hatching) ----------
def ticks(bbox, n=20, ln=6, ang=60, w=1.8, seed=0, spread=25, color=None, inside=None):
    x0, y0, x1, y1 = bbox; rng = R(seed); out = []
    for i in range(n * 4):
        if len(out) >= n:
            break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if inside and not inside(x, y):
            continue
        a = math.radians(ang + rng.uniform(-spread, spread)); l = ln * rng.uniform(0.6, 1.2)
        p = [(x, y), (x + math.cos(a) * l * 0.5, y + math.sin(a) * l * 0.5), (x + math.cos(a) * l, y + math.sin(a) * l)]
        out.append(fine(p, w, f"{seed}.t{i}", taper=(0.3, 0.6)) if color is None else stroke(p, w, f"{seed}.t{i}", color=color))
    return "".join(out)


def dots(bbox, n=20, r=1.3, seed=0, color=FINE, opacity=FINE_OP, inside=None):
    x0, y0, x1, y1 = bbox; rng = R(seed); out = []
    for i in range(n * 4):
        if len(out) >= n:
            break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if inside and not inside(x, y):
            continue
        rr = r * rng.uniform(0.6, 1.3)
        out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rr:.1f}" ry="{rr*0.8:.1f}" fill="{color}" fill-opacity="{opacity}"/>')
    return "".join(out)


def dashrow(path, gap=9, ln=6, ang=70, w=2.0, seed=0, rows=1, row_gap=8):
    """Rows of small dashes along a path - fur, wool, knit, grass."""
    c = catmull(path, 12); rng = R(seed); out = []
    for r in range(rows):
        acc = rng.uniform(0, gap)
        for i in range(1, len(c)):
            (ax, ay), (bx, by) = c[i - 1], c[i]
            seg = math.dist(c[i - 1], c[i]); d = math.atan2(by - ay, bx - ax)
            while acc < seg:
                f = acc / seg; x, y = ax + (bx - ax) * f, ay + (by - ay) * f
                nx, ny = -math.sin(d), math.cos(d)
                x += nx * r * row_gap; y += ny * r * row_gap
                a = d + math.radians(ang + rng.uniform(-15, 15)); l = ln * rng.uniform(.7, 1.2)
                out.append(fine([(x, y), (x + math.cos(a) * l, y + math.sin(a) * l)], w, f"{seed}.{r}.{i}.{acc:.0f}",
                                taper=(0.2, 0.7)))
                acc += gap * rng.uniform(.8, 1.2)
            acc -= seg
    return "".join(out)


def fur(outline, ln=9, gap=7, seed=0, w=2.2):
    """Barbed fur/beard edge: short outward ticks along an outline."""
    return dashrow(outline, gap, ln, -80, w, seed)


def stubble(bbox, n=60, seed=0, inside=None):
    return ticks(bbox, n, 3.5, 80, 1.4, seed, 30, inside=inside)


def cracks(x, y, ln=60, ang=80, depth=3, seed=0, w=2.4):
    """Branching stone crack."""
    rng = R(seed); out = []

    def go(x, y, ln, ang, d, k):
        pts = [(x, y)]
        for s in range(4):
            ang += rng.uniform(-28, 28)
            x += math.cos(math.radians(ang)) * ln / 4; y += math.sin(math.radians(ang)) * ln / 4
            pts.append((x, y))
        out.append(stroke(pts, w * (0.6 + 0.4 * d / depth), f"{seed}.{k}", taper=(0.05, 0.8)))
        if d > 1:
            go(*pts[2], ln * 0.6, ang + rng.choice([-1, 1]) * rng.uniform(25, 50), d - 1, k * 2 + 1)
            if rng.random() < 0.6:
                go(*pts[-1], ln * 0.5, ang + rng.uniform(-30, 30), d - 1, k * 2 + 2)
    go(x, y, ln, ang, depth, 1)
    return "".join(out)


def masonry(bbox, rows=6, seed=0, w=2.4, broken=0.25):
    """Broken stone courses: horizontal course lines with gaps + staggered joints + a few cracks."""
    x0, y0, x1, y1 = bbox; rng = R(seed); out = []; h = (y1 - y0) / rows
    for r in range(rows + 1):
        y = y0 + r * h; x = x0
        while x < x1:
            seg = rng.uniform(40, 120); xe = min(x1, x + seg)
            if rng.random() > broken:
                out.append(stroke([(x, y + rng.uniform(-1.5, 1.5)), ((x + xe) / 2, y + rng.uniform(-2, 2)), (xe, y)], w,
                                  f"{seed}.c{r}.{x:.0f}", taper=(0.15, 0.15)))
            x = xe + rng.uniform(4, 14)
        if r < rows:
            x = x0 + rng.uniform(10, 60)
            while x < x1:
                out.append(stroke([(x, y + 2), (x + rng.uniform(-2, 2), y + h - 2)], w * .8, f"{seed}.j{r}.{x:.0f}"))
                x += rng.uniform(50, 110)
    for i in range(max(1, rows // 3)):
        out.append(cracks(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(30, 70), rng.uniform(60, 120), 2,
                          f"{seed}.k{i}", w * .8))
    return "".join(out)


def planks(bbox, n=5, seed=0, w=2.6, vertical=False):
    """Wood: plank seams + grain ticks."""
    x0, y0, x1, y1 = bbox; rng = R(seed); out = []
    for i in range(1, n):
        if vertical:
            x = x0 + (x1 - x0) * i / n
            out.append(stroke([(x, y0), (x + rng.uniform(-2, 2), (y0 + y1) / 2), (x, y1)], w, f"{seed}.s{i}", taper=(.05, .05)))
        else:
            y = y0 + (y1 - y0) * i / n
            out.append(stroke([(x0, y), ((x0 + x1) / 2, y + rng.uniform(-2, 2)), (x1, y)], w, f"{seed}.s{i}", taper=(.05, .05)))
    out.append(ticks(bbox, n * 10, 10, 90 if vertical else 0, 1.6, f"{seed}.g", 8))
    return "".join(out)


def scroll(cx, cy, r=14, turns=1.6, seed=0, w=2.4, flip=1):
    """Brocade scroll: an inward spiral with a leaf tail."""
    pts = []
    for i in range(24):
        t = i / 23; a = flip * t * turns * 2 * math.pi; rr = r * (1 - 0.8 * t)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    tail = [(cx + r, cy), (cx + r * 1.6, cy + flip * r * 0.6), (cx + r * 2.4, cy + flip * r * 0.2)]
    return fine(pts, w, f"{seed}.s") + fine(tail, w, f"{seed}.t")


def medallion(cx, cy, r=14, seed=0, petals=8, color=None):
    out = []
    if color:
        out.append(fill([(cx + math.cos(a) * r, cy + math.sin(a) * r) for a in [k * math.pi / 8 for k in range(16)]], color, f"{seed}.f"))
    ring = [(cx + math.cos(a) * r, cy + math.sin(a) * r) for a in [k * math.pi / 8 for k in range(17)]]
    out.append(fine(ring, 2, f"{seed}.r", taper=(.02, .02)))
    for k in range(petals):
        a = k * 2 * math.pi / petals
        out.append(fine([(cx + math.cos(a) * r * .25, cy + math.sin(a) * r * .25), (cx + math.cos(a) * r * .8, cy + math.sin(a) * r * .8)],
                        1.8, f"{seed}.p{k}"))
    return "".join(out)


def plaid(bbox, step=22, c1="#00000022", seed=0):
    x0, y0, x1, y1 = bbox; out = []
    x = x0
    while x < x1:
        out.append(f'<rect x="{x:.0f}" y="{y0}" width="{step*.35:.0f}" height="{y1-y0}" fill="{c1}"/>'); x += step
    y = y0
    while y < y1:
        out.append(f'<rect x="{x0}" y="{y:.0f}" width="{x1-x0}" height="{step*.35:.0f}" fill="{c1}"/>'); y += step
    return "".join(out) + dashrow([(x0, y0 + step * .7), (x1, y0 + step * .7)], 10, 5, 90, 1.5, f"{seed}.pl")


def florals(bbox, n=8, seed=0, color="#ffffff", r=7):
    rng = R(seed); x0, y0, x1, y1 = bbox; out = []
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        for k in range(5):
            a = k * 2 * math.pi / 5 + rng.random()
            out.append(f'<ellipse cx="{x+math.cos(a)*r*.7:.1f}" cy="{y+math.sin(a)*r*.7:.1f}" rx="{r*.45:.1f}" ry="{r*.3:.1f}" '
                       f'fill="{color}" transform="rotate({math.degrees(a):.0f} {x+math.cos(a)*r*.7:.1f} {y+math.sin(a)*r*.7:.1f})"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*.25:.1f}" fill="{INK}"/>')
    return "".join(out)


def glint(x, y, r=10, color="#fffbe8"):
    """Four-point sparkle glint (lamp, coin, blade)."""
    p = [(x, y - r), (x + r * .18, y - r * .18), (x + r, y), (x + r * .18, y + r * .18), (x, y + r), (x - r * .18, y + r * .18),
         (x - r, y), (x - r * .18, y - r * .18)]
    return f'<path d="{_fmt(p)}" fill="{color}"/>'


# ---------- face parts ----------
def eye(cx, cy, r=16, seed=0, mood="neutral", look=(0, 0), lid=0.45, side=1):
    """Small eye: lilac white, hooded upper lid (skin-coloured cover + thick lash line), dark pupil.
    mood: neutral | blink | anger | smug | joy | shock | grief | fear."""
    s = str(seed); out = []
    if mood == "blink" or mood == "joy":
        bend = 1 if mood == "blink" else -1
        return stroke([(cx - r, cy), (cx, cy + bend * r * .35), (cx + r, cy)], r * .38, s + ".bl", taper=(.15, .25))
    if mood == "shock":
        R_ = r * 1.55
        out.append(blob([(cx + math.cos(a) * R_, cy + math.sin(a) * R_ * 1.08) for a in [k * math.pi / 6 for k in range(12)]],
                        LILAC, s + ".d", w=r * .22))
        out.append(f'<circle cx="{cx+look[0]*r*.3:.1f}" cy="{cy+look[1]*r*.3:.1f}" r="{r*.16:.1f}" fill="{INK}"/>')
        return "".join(out)
    rx, ry = r, r * 0.72
    white = [(cx + math.cos(a) * rx, cy + math.sin(a) * ry) for a in [k * math.pi / 7 for k in range(14)]]
    out.append(fill(white, LILAC, s + ".w", 0.6))
    pr = r * (0.34 if mood == "anger" else 0.5)
    px, py = cx + look[0] * r * .35, cy + look[1] * r * .25 + r * .1
    out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pr:.1f}" fill="{INK}"/>')
    out.append(f'<circle cx="{px - pr*.35:.1f}" cy="{py - pr*.35:.1f}" r="{pr*.28:.1f}" fill="#fff8ee"/>')
    # hooded lid: cover the top part of the white with a lid band, thick lash line along its edge
    ld = {"neutral": lid, "anger": 0.55, "smug": 0.62, "grief": 0.5, "fear": 0.2}.get(mood, lid)
    ly = cy - ry + 2 * ry * ld
    tilt = {"anger": 0.35 * side, "grief": -0.35 * side, "smug": 0.12 * side}.get(mood, 0) * r
    lid_pts = [(cx - rx * 1.15, cy - ry * 1.4), (cx + rx * 1.15, cy - ry * 1.4), (cx + rx * 1.12, ly - tilt), (cx, ly - r * .08),
               (cx - rx * 1.12, ly + tilt)]
    out.append(f'<path d="{_fmt(catmull(lid_pts, 5, True))}" fill="{PAL["skin"]}"/>')
    out.append(stroke([(cx - rx * 1.15, ly + tilt + 1), (cx, ly - r * .06), (cx + rx * 1.15, ly - tilt + 1)], r * .42, s + ".lash",
                      taper=(.1, .3)))
    out.append(fine([(cx - rx * .9, cy + ry * .95), (cx + rx * .7, cy + ry * 1.0)], r * .14, s + ".low"))
    return "".join(out)


def bags(cx, cy, r=16, n=2, seed=0):
    """Stacked bags under an eye."""
    return "".join(fine([(cx - r * (1 - .1 * i), cy + r * (1.0 + .45 * i)), (cx, cy + r * (1.25 + .45 * i)),
                         (cx + r * (1 - .1 * i), cy + r * (1.0 + .45 * i))], 1.8, f"{seed}.b{i}") for i in range(n))


def brow(cx, cy, w=36, seed=0, mood="neutral", side=1, color=INK, thick=7):
    """side=+1 for viewer-left eye, -1 for viewer-right. anger: driven down to the nose."""
    dy = {"anger": (10, -6), "shock": (-14, -14), "grief": (-8, 6), "smug": (-4, 2), "joy": (-6, -6), "fear": (-10, 4)}.get(mood, (0, 0))
    inner, outer = (cx + side * w * .5, cy + dy[0]), (cx - side * w * .5, cy + dy[1])
    return stroke([outer, (cx, cy + (dy[0] + dy[1]) / 2 - 4), inner], thick, f"{seed}.br", taper=(.15, .5), swell=.5)


def teeth_row(x0, x1, y, h, n, seed=0, gold=(), gum=None, up=True, gap=()):
    """Teeth drawn one by one along a row; gold=(indices) for gold teeth; gum colour for a grin; gap=(indices) missing."""
    out = []; tw = (x1 - x0) / n; rng = R(seed)
    if gum:
        g = [(x0, y), (x1, y), (x1, y - (h * .45 if up else -h * .45)), (x0, y - (h * .45 if up else -h * .45))]
        out.append(fill(g, gum, f"{seed}.gum", .5))
    for i in range(n):
        tx = x0 + i * tw; hh = h * rng.uniform(.85, 1.0)
        if i in gap:
            continue
        yb = y + (hh if up else -hh)
        pts = [(tx + 1, y), (tx + tw - 1, y), (tx + tw - 1.5, yb - (2 if up else -2)), (tx + tw / 2, yb), (tx + 1.5, yb - (2 if up else -2))]
        out.append(fill(pts, PAL["gold"] if i in gold else "#fbf3dc", f"{seed}.t{i}", .3))
        out.append(fine([(tx + tw - 1, y + (1 if up else -1)), (tx + tw - 1, yb - (2 if up else -2))], 1.5, f"{seed}.tl{i}"))
        if i in gold:
            out.append(glint(tx + tw * .5, y + (hh * .4 if up else -hh * .4), tw * .35))
    return "".join(out)


def mouth(cx, cy, w=60, seed=0, mood="neutral", drop=0.0, gold=(), gap=()):
    """Fully drawn mouths. drop 0..1 = jaw drop (use the same value to move chin/jowls/beard down by drop*w*0.6).
    Open mouths: lip rim, dark interior, tongue, both rows of teeth one by one, gums on a grin."""
    s = str(seed); out = []
    if mood in ("neutral", "smug", "grief") and drop < 0.1:
        k = {"neutral": 0, "smug": -0.22, "grief": 0.25}[mood]
        pts = [(cx - w * .5, cy + k * w * (-.3 if mood == "smug" else 1)), (cx, cy + k * w * .5 * (1 if mood != "smug" else 0)),
               (cx + w * .5, cy + k * w * (.8 if mood == "smug" else 1))]
        if mood == "smug":
            pts = [(cx - w * .45, cy), (cx + w * .05, cy + w * .06), (cx + w * .5, cy - w * .18)]
        out.append(stroke(pts, w * .09, s + ".m", taper=(.25, .3)))
        out.append(fine([(cx - w * .2, cy + w * .22), (cx + w * .15, cy + w * .2)], w * .05, s + ".lip"))
        return "".join(out)
    if mood == "joy":
        top, bot = cy - w * .08, cy + w * (.28 + .3 * drop)
        rim = [(cx - w * .6, cy - w * .12), (cx, top), (cx + w * .6, cy - w * .12), (cx + w * .35, bot), (cx, bot + w * .05),
               (cx - w * .35, bot)]
    else:  # anger / shock / fear / talk: open box mouth
        o = max(drop, .35 if mood == "anger" else .6)
        top, bot = cy - w * .12, cy + w * (.12 + .6 * o)
        sq = .9 if mood == "anger" else .55
        rim = [(cx - w * .5 * sq, top), (cx, top - w * .04), (cx + w * .5 * sq, top), (cx + w * .42 * sq, bot), (cx, bot + w * .06),
               (cx - w * .42 * sq, bot)]
    out.append(fill(rim, "#3a0d0a", s + ".in", .5))
    xs = [p[0] for p in rim]; x0, x1 = min(xs) + w * .08, max(xs) - w * .08
    out.append(clip(teeth_row(x0, x1, top, w * .14, 7, s + ".up", gold, gum="#d9636b" if mood == "joy" else None, gap=gap)
                    + teeth_row(x0 + w * .05, x1 - w * .05, bot, w * .11, 6, s + ".lo", up=False)
                    + f'<ellipse cx="{cx:.1f}" cy="{bot - w*.08:.1f}" rx="{w*.24:.1f}" ry="{w*.1:.1f}" fill="#c9464a"/>', rim, s.replace(".", "_") + "_c"))
    out.append(stroke(rim + [rim[0]], w * .085, s + ".rim", taper=(.04, .04), swell=.5))
    return "".join(out)


def nostrils(cx, cy, w=30, seed=0, flare=False):
    k = 1.4 if flare else 1
    return (stroke([(cx - w * .5 * k, cy), (cx - w * .32, cy + w * .18), (cx - w * .12, cy + w * .05)], w * .15, f"{seed}.nl")
            + stroke([(cx + w * .12, cy + w * .05), (cx + w * .32, cy + w * .18), (cx + w * .5 * k, cy)], w * .15, f"{seed}.nr"))


def moustache(cx, cy, w=90, seed=0, color=INK, pale=False, curl=0.4):
    """Solid moustache with barbed lower edge. pale=True draws a pale one with an ink outline."""
    out = []
    for side in (-1, 1):
        pts = [(cx, cy - w * .05), (cx + side * w * .25, cy - w * .12), (cx + side * w * .5, cy - w * .02),
               (cx + side * w * (.62 + curl * .2), cy - w * curl * .4), (cx + side * w * .45, cy + w * .14), (cx + side * w * .15, cy + w * .12)]
        out.append(blob(pts, color if not pale else PAL["pale"], f"{seed}.{side}", w=w * .04, line=pale))
        out.append(fur([(cx + side * w * .12, cy + w * .12), (cx + side * w * .45, cy + w * .14)], w * .07, w * .06, f"{seed}.fb{side}"))
    return "".join(out)


# ---------- hands ----------
HAND_WRIST = 36  # wrist pivot, hand-local units (times s)


def _digit(T, base, ang, segs, w, curl, s):
    """One padded finger in hand-local units: returns (outline pts, tip centre, tip dir, joint list, half width at tip).
    ang = degrees from 'up' (-y), segs = phalanx lengths base->tip, curl = degrees added at each joint."""
    hw = w / 2
    a = math.radians(ang)
    P = [base]; dirs = []
    for i, L in enumerate(segs):
        d = (math.sin(a), -math.cos(a)); dirs.append(a)
        P.append((P[-1][0] + d[0] * L, P[-1][1] + d[1] * L))
        a += math.radians(curl)
    # width stations: base, mid, joint(pad), mid, joint(pad), ..., tip
    prof = []
    for i in range(len(segs)):
        a0 = dirs[i]
        m = ((P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2)
        if i == 0:
            prof.append((P[0], a0, hw))
        prof.append((m, a0, hw * (.9 if i < len(segs) - 1 else .93)))
        if i < len(segs) - 1:
            prof.append((P[i + 1], (dirs[i] + dirs[i + 1]) / 2, hw * 1.06))   # padded joint
    tipc, ta = P[-1], dirs[-1]
    rt = hw * .9
    prof.append((tipc, ta, rt))
    Lp, Rp = [], []
    for (x, y), aa, h in prof:
        nx, ny = math.cos(aa), math.sin(aa)          # normal to the finger direction
        Lp.append((x - nx * h, y - ny * h)); Rp.append((x + nx * h, y + ny * h))
    cap = []
    for k in range(1, 6):                              # round fingertip
        ph = ta - math.pi + k * math.pi / 6           # from left normal through the tip to the right normal
        cap.append((tipc[0] + math.cos(ph) * rt, tipc[1] + math.sin(ph) * rt))
    outline = Lp + cap + Rp[::-1]
    return [T(q) for q in outline], tipc, ta, P[1:-1], rt, dirs


def hand(cx, cy, s=1.0, seed=0, lit=True, pose="open", ring=None, flip=1, rot=0, nail=None):
    """Cartoon hand ~ (90*s) px, back of the hand to camera. Palm mass + 4 padded fingers (3 phalanges each, bulged
    joints, round tips) + 2-joint thumb; crease ticks at every knuckle, a short dark nail set back INSIDE the round
    fingertip, knuckle bumps, a wrist stub so the hand can rotate under a cuff, optional ring colour.
    lit=False uses the shade tone. pose: open | relax | fist | point | grip.
    Local frame (before flip/rot): fingers point up (-y), the wrist pivot is at (0, 36)*s (HAND_WRIST).
    (2026-11-28 rewrite: old version drew fingers as straight boxy strokes; signature + poses unchanged, + relax.)"""
    col = PAL["skin_lt"] if lit else PAL["skin_dk"]
    ncol = nail or FINE
    sd = str(seed); out = []
    cr, sr = math.cos(rot), math.sin(rot)
    T = lambda p: (cx + flip * (p[0] * cr - p[1] * sr) * s, cy + (p[0] * sr + p[1] * cr) * s)
    iw = 4.0 * s                                         # ink width
    # wrist stub (hidden under the sleeve cuff at rest)
    wrist = [(-14, 18), (14, 18), (15, 50), (-15, 50)]
    out.append(fill([T(q) for q in wrist], col, f"{sd}.wr", .4))
    out.append(stroke([T(q) for q in [(-14, 48), (-14, 20)]], iw, f"{sd}.wrl", taper=(.1, .1)))
    out.append(stroke([T(q) for q in [(14, 20), (15, 48)]], iw, f"{sd}.wrr", taper=(.1, .1)))
    palm = [(-25, -16), (-9, -22), (9, -22), (24, -17), (28, 2), (23, 21), (10, 29), (-10, 29), (-23, 22), (-29, 4)]
    curled = pose in ("fist", "point", "grip")
    open_pose = {"open": ([-15, -5, 5, 15], [5, 5, 5, 6], 1.0), "relax": ([-9, -3, 3, 9], [14, 16, 16, 18], .92)}
    # thumb (drawn first so the palm outline crosses its root like a pad crease)
    if not curled:
        tang, tcurl = (-58, 16) if pose == "open" else (-38, 22)
        th, ttip, tta, tj, trt, _ = _digit(T, (-22, 10), tang, [15, 14], 14.5, tcurl, s)
        out.append(fill(th, col, f"{sd}.thf", .3))
        out.append(stroke(th, iw, f"{sd}.tho", taper=(.05, .05), swell=.3))
        out.append(_nail(T, ttip, tta, trt, ncol, sd + ".thn", s))
        for k, j in enumerate(tj):
            out.append(_crease(T, j, tta, trt, sd + f".thc{k}", s))
    out.append(blob([T(q) for q in palm], col, f"{sd}.palm", w=iw * 1.05, amt=.5))
    # knuckle bumps on the back of the hand
    for i in range(4):
        k = (-16 + i * 11, -14)
        out.append(fine([T((k[0] - 3.5, k[1] + 1)), T((k[0], k[1] - 1.5)), T((k[0] + 3.5, k[1] + 1))], 1.5 * s, f"{sd}.kn{i}"))
    out.append(fine([T((-12, 14)), T((-6, 20)), T((2, 22))], 1.4 * s, f"{sd}.tend", taper=(.3, .4)))
    bases = [(-17, -17), (-6, -20), (5, -20), (16, -16)]
    lens = [[19, 13, 11], [21, 15, 12], [20, 14, 11], [15, 11, 9]]
    wid = [12.5, 13.2, 12.6, 11.2]
    for i in range(4):
        ext = pose in ("open", "relax") or (pose == "point" and i == 0)
        if ext:
            if pose == "point":
                ang, cu, k = -3, 2, 1.12
            else:
                angs, curls, k = open_pose[pose]; ang, cu = angs[i], curls[i]
            pts, tip, ta, joints, rt, _ = _digit(T, bases[i], ang, [L * k for L in lens[i]], wid[i], cu, s)
            out.append(fill(pts, col, f"{sd}.ff{i}", .3))
            out.append(stroke(pts, iw, f"{sd}.fo{i}", taper=(.05, .05), swell=.3))
            out.append(_nail(T, tip, ta, rt, ncol, f"{sd}.n{i}", s))
            for kk, j in enumerate(joints):
                out.append(_crease(T, j, ta, rt, f"{sd}.c{i}.{kk}", s))
            if ring is not None and i == 2:
                p0, p1 = bases[i], joints[0]
                rx, ry = p0[0] + (p1[0] - p0[0]) * .55, p0[1] + (p1[1] - p0[1]) * .55
                out.append(stroke([T((rx - 7, ry)), T((rx + 7, ry))], 4.5 * s, f"{sd}.ring", color=ring, taper=(0, 0)))
                out.append(glint(*T((rx + 3, ry)), 3.5 * s, color=PAL.get("pale", "#f4e8cf")))
        else:
            # curled finger seen from the back: folded middle phalanx as a short padded nub over the palm top
            bx = bases[i][0] + (1 if i < 2 else 0)
            nub_h = 17 if pose != "grip" else 15
            top = -24 if i in (1, 2) else -21
            pts, tip, ta, joints, rt, _ = _digit(T, (bx, top + nub_h), 0, [nub_h * .55, nub_h * .45], wid[i] + .6, 0, s)
            out.append(fill(pts, col, f"{sd}.cf{i}", .3))
            out.append(stroke(pts, iw * .95, f"{sd}.co{i}", taper=(.08, .08), swell=.3))
            out.append(_crease(T, joints[0], 0, rt, f"{sd}.cc{i}", s))
    if curled:
        # thumb wraps across the curled fingers; its nail shows, set back inside the tip
        tang = 62 if pose != "grip" else 30
        th, ttip, tta, tj, trt, _ = _digit(T, (-24, 8), tang, [15, 13], 14.5, 14, s)
        out.append(fill(th, col, f"{sd}.thf", .3))
        out.append(stroke(th, iw, f"{sd}.tho", taper=(.05, .05), swell=.3))
        out.append(_nail(T, ttip, tta, trt, ncol, sd + ".thn", s))
        for k, j in enumerate(tj):
            out.append(_crease(T, j, tta, trt, sd + f".thc{k}", s))
    return "".join(out)


def _nail(T, tip, ta, rt, color, seed, s):
    """Short dark nail centred a little BEHIND the tip centre, so its far edge stops ~half a radius inside the tip."""
    dx, dy = math.sin(ta), -math.cos(ta)
    nx, ny = math.cos(ta), math.sin(ta)
    c = (tip[0] - dx * rt * .2, tip[1] - dy * rt * .2)
    a, b = rt * .5, rt * .52                               # half length along the finger, half width
    pts = []
    for k in range(10):
        ph = k * 2 * math.pi / 10
        u, v = math.cos(ph) * a, math.sin(ph) * b
        if u > 0:
            u *= 0.85                                      # squarer cuticle side, rounder free edge
        pts.append(T((c[0] + dx * u + nx * v, c[1] + dy * u + ny * v)))
    return fill(pts, color, seed, .15, opacity=.88)


def _crease(T, j, ta, rt, seed, s):
    nx, ny = math.cos(ta), math.sin(ta)
    dx, dy = math.sin(ta), -math.cos(ta)
    p = [(j[0] - nx * rt * .55, j[1] - ny * rt * .55), (j[0] + dx * 1.2, j[1] + dy * 1.2), (j[0] + nx * rt * .55, j[1] + ny * rt * .55)]
    return fine([T(q) for q in p], 1.5 * s, seed, taper=(.3, .3))


# ---------- document ----------
class Doc:
    def __init__(self, w, h, bg=None):
        self.w, self.h, self.parts = w, h, []
        if bg:
            self.parts.append(f'<rect width="{w}" height="{h}" fill="{bg}"/>')

    def add(self, *svg):
        self.parts.extend(svg); return self

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                + "".join(self.parts) + "</svg>")

    def save(self, png, scale=2.0):
        os.makedirs(os.path.dirname(os.path.abspath(png)), exist_ok=True)
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
            f.write(self.svg()); p = f.name
        subprocess.run(["rsvg-convert", "-z", str(scale), "-f", "png", "-o", png, p], check=True)
        os.unlink(p)
        return png
