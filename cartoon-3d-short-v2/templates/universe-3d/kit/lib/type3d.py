"""Whyalaya universe: kinetic 3D words. Solid extruded letters with their own material per meaning and behaviour.

Word        one line of text built letter by letter; stands facing -Y in the world (or under any parent).
Captions    words anchored to the camera, authored in 1080x1920 pixel coordinates, kept inside the phone-safe box.
Behaviour is a pure function of time: word.at(t, t_in, t_out, enter=..., leave=..., idle=...)."""
import bpy, math, random
from mathutils import Vector
from core import *
from anim import *

SAFE = (80, 940, 260, 1450)  # x0, x1, y0, y1 in 1080x1920 pixels (Shorts title area and side buttons kept clear)


def style(name):
    """(face, side, outline) materials."""
    navy = pbr('t_navy', '#0A0830', 0.5)

    def face(n, col, es=0.75, rough=0.28, metal=0.0):
        return pbr('tf_' + n, col, rough, metal, emit=col, es=es, coat=0.7)

    def side(n, col, es=0.3):
        return pbr('ts_' + n, col, 0.3, coat=0.5, emit=col, es=es)

    S = {
        'white': (lambda: face('white', '#FFFFFF', 0.75), lambda: side('blue', '#1747D8', 0.35)),
        'cyan': (lambda: face('cyan', '#5CF4FF', 1.05, 0.15), lambda: side('blue', '#1747D8', 0.35)),
        'ice': (lambda: glass('tf_ice', [(0, '#35B8FF'), (0.6, '#BDF4FF'), (1, '#FFFFFF')], -0.4, 0.4, opacity=0.9, edge=1.0, es=0.85, axis='Y', bump=0.3, bscale=0.05), lambda: side('deep', '#0B5BD0', 0.4)),
        'gold': (lambda: face('gold', '#FFC21A', 0.85), lambda: side('rust', '#C2410C', 0.25)),
        'hot': (lambda: face('hot', '#FF6A14', 0.9), lambda: side('crimson', '#8E0F3C', 0.3)),
        'magenta': (lambda: face('magenta', '#FF3D9E', 0.85), lambda: side('plum', '#5B1478', 0.3)),
        'lime': (lambda: face('lime', '#C6FF3D', 0.8), lambda: side('forest', '#0F6B3C', 0.3)),
        'violet': (lambda: face('violet', '#B79BFF', 0.8), lambda: side('indigo', '#33148C', 0.3)),
        'wood': (lambda: noisy('tf_wood', '#9A4A14', '#FFB45A', 0.045, 0.5, 0.5, stretch=(0.35, 3.0, 3.0), es=0.45), lambda: side('bark', '#4A1E08', 0.15)),
        'straw': (lambda: noisy('tf_straw', '#D99A12', '#FFEE8A', 0.09, 0.7, 0.8, stretch=(3.0, 0.4, 1.0), es=0.6), lambda: side('ochre', '#8A5A06', 0.2)),
        'hay': (lambda: noisy('tf_hay', '#7FA318', '#E8FF7A', 0.09, 0.7, 0.8, stretch=(3.0, 0.4, 1.0), es=0.55), lambda: side('olive', '#47600A', 0.2)),
        'brass': (lambda: pbr('tf_brass', '#FFC03A', 0.22, 1.0, emit='#B06A00', es=0.55), lambda: side('bronze', '#6A3A06', 0.2)),
        'stone': (lambda: noisy('tf_stone', '#E8806E', '#FFE0C8', 0.05, 0.75, 0.6, es=0.4), lambda: side('terra', '#8A3A34', 0.2)),
        'warm': (lambda: face('warm', '#FFE3A6', 0.7), lambda: side('amber', '#7A4A10', 0.2)),
    }
    f, s = S[name]
    return f(), s(), navy


def _width(s, size):
    cu = bpy.data.curves.new('_m', 'FONT')
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.body = s + '|'; cu.size = size
    ob = bpy.data.objects.new('_m', cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    w = max(v[0] for v in ob.bound_box)
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    return w


class Word:
    _n = 0

    def __init__(self, body, size=1.0, st='white', loc=(0, 0, 0), parent=None, maxw=None, outline=0.055, depth=0.09, shadow=True):
        Word._n += 1
        nm = f'w{Word._n}'
        face, side, navy = style(st)
        self.size = size
        self.root = empty(nm, loc, parent)
        self.inner = empty(nm + 'i', (0, 0, 0), self.root)
        base = _width('', size)
        total = _width(body, size) - base
        self.width = total
        if maxw and total > maxw:
            k = maxw / total
            self.inner.scale = (k, k, k)
            self.width = maxw
        self.letters = []
        for i, c in enumerate(body):
            if c == ' ':
                continue
            a = _width(body[:i], size) - base if i else 0.0
            b = _width(body[:i + 1], size) - base
            x = (a + b) / 2 - total / 2
            piv = empty(f'{nm}p{i}', (x, 0, 0), self.inner)
            text(f'{nm}t{i}', c, size, face, side, piv, depth=depth, outline=navy if outline else None, outline_w=outline)
            self.letters.append((piv, x, random.Random(Word._n * 131 + i)))
        self.rnd = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1), r.random()) for _, _, r in self.letters]
        self.objs = [o for o in self.root.children_recursive if o.type == 'FONT']
        if not shadow:
            for o in self.objs:
                o.visible_shadow = False
        self.show(False)

    def show(self, v):
        for o in self.objs:
            o.hide_render = not v
            o.hide_viewport = not v

    def at(self, t, t_in, t_out=1e9, enter='pop', leave='cut', idle=0.0, stagger=0.028, dur=0.30, ldur=0.30):
        """enter: pop slam rise drop stretch spin type zoom   leave: cut pop shatter melt fall blow rise   idle: wobble amount"""
        vis = t_in <= t < t_out + (0 if leave == 'cut' else ldur + stagger * len(self.letters))
        self.show(vis)
        if not vis:
            return False
        S = self.size
        for k, ((p, x, _), (r1, r2, r3, r4)) in enumerate(zip(self.letters, self.rnd)):
            u = seg(t, t_in + k * stagger, t_in + k * stagger + dur)
            lx, ly, lz = x, 0.0, 0.0
            sx = sy = sz = 1.0
            rx = ry = rz = 0.0
            if enter == 'pop':
                sx = sy = sz = max(back_out(u, 2.6), 0.001)
            elif enter == 'slam':
                lz = (1 - ease_in(seg(u, 0, .55), 2)) * S * 1.6
                hit = impact(t, t_in + k * stagger + dur * .55, 11, 30) if u >= .55 else 0
                sz = 1 - 0.42 * hit; sx = 1 + 0.30 * hit
                if u <= 0:
                    sx = sy = sz = 0.001
            elif enter == 'rise':
                lz = -(1 - back_out(u, 1.6)) * S * 0.9
                sx = sy = sz = max(min(1.0, u * 3), 0.001)
            elif enter == 'drop':
                lz = (1 - elastic_out(u)) * S * 1.1
                sx = sy = sz = max(min(1.0, u * 4), 0.001)
            elif enter == 'stretch':
                v = elastic_out(u)
                sx = max(0.15 + 0.85 * v, 0.001); sz = max(1 + (1 - v) * 1.1, 0.001)
                lx = x * (0.35 + 0.65 * v)
                if u <= 0:
                    sx = sy = sz = 0.001
            elif enter == 'spin':
                rz = (1 - ease_out(u)) * math.pi * 1.5
                sx = sy = sz = max(ease_out(u), 0.001)
            elif enter == 'zoom':
                s = 1 + (1 - ease_out(u)) * 2.2
                sx = sy = sz = s if u > 0 else 0.001
                lz = (1 - ease_out(u)) * r1 * S * 1.2; lx = x * s
            else:  # type
                sx = sy = sz = 1.0 if u > 0 else 0.001
            if idle:
                lz += idle * S * 0.05 * math.sin(t * 4.2 + k * 0.8)
                ry += idle * 0.05 * math.sin(t * 3.1 + k)
            v = seg(t, t_out + k * stagger * 0.5, t_out + k * stagger * 0.5 + ldur)
            if v > 0:
                if leave == 'pop':
                    q = max(1 - ease_in(v, 2) * 1.0, 0.001); sx *= q; sy *= q; sz *= q
                elif leave == 'shatter':
                    d = ease_out(v, 2)
                    lx += (x * 0.9 + r1 * S * 1.4) * d; ly += r2 * S * 1.6 * d; lz += r3 * S * 1.5 * d - S * 2.2 * v * v
                    rx += r2 * 4 * v; ry += r1 * 5 * v; rz += r3 * 3 * v
                    q = max(1 - v ** 3, 0.001); sx *= q; sy *= q; sz *= q
                elif leave == 'melt':
                    d = smooth(v)
                    sz *= 1 - 0.86 * d * (0.7 + 0.6 * r4); sx *= 1 + 0.55 * d
                    lz -= S * 0.42 * d * (0.7 + 0.6 * r4)
                    ry += r1 * 0.25 * d
                    if v >= 1:
                        q = max(1 - seg(t, t_out + ldur + .1, t_out + ldur + .3), 0.001); sx *= q; sy *= q; sz *= q
                elif leave == 'fall':
                    lz -= S * 6 * v * v; ry += r1 * 2.5 * v
                elif leave == 'blow':
                    lx += S * 9 * ease_in(v, 2) * (1 + r4); lz += r3 * S * 1.2 * v; ry += 3 * v
                elif leave == 'rise':
                    lz += S * 5 * ease_in(v, 2)
                    q = max(1 - v, 0.001); sx *= q; sy *= q; sz *= q
            p.location = (lx, ly, lz); p.scale = (sx, sy, sz); p.rotation_euler = (rx, ry, rz)
        return True


class Captions:
    """Camera-anchored words authored in pixels of a 1080x1920 frame: px = centre x, py = centre y (down)."""

    def __init__(self, depth=3.0):
        self.depth = depth
        self.items = []
        self.anchor = empty('cap_anchor', (0, 0, -depth))

    def attach(self, cam):
        self.cam = cam
        self.anchor.parent = cam
        k = 36.0 / cam.data.lens * self.depth / 1920.0
        self.anchor.location = (0, 0, -self.depth)
        self.anchor.scale = (k, k, k)

    def add(self, body, px, py, size, st='white', t_in=0.0, t_out=1e9, enter='pop', leave='cut', tilt=0.0, idle=0.4, outline=0.055, **kw):
        """size = letter size in pixels (cap height is about 0.65 of it). Auto-shrinks to stay inside the safe box."""
        maxw = 2 * min(px - SAFE[0], SAFE[1] - px)
        holder = empty(f'cap{len(self.items)}', (px - 540, 960 - py, 0), self.anchor)
        holder.rotation_euler = (-math.pi / 2, 0, 0)
        tl = empty(f'capt{len(self.items)}', (0, 0, 0), holder)
        tl.rotation_euler = (0, tilt, 0)
        w = Word(body, size, st, parent=tl, maxw=maxw, shadow=False, outline=outline)
        self.items.append((w, dict(t_in=t_in, t_out=t_out, enter=enter, leave=leave, idle=idle, **kw), holder))
        return w

    def update(self, t):
        self.attach(self.cam)
        for w, kw, _ in self.items:
            w.at(t, **kw)
