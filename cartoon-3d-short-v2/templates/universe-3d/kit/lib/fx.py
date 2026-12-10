"""Whyalaya universe: effects. All stateless: .at(t) places everything for that instant."""
import bpy, math, random
from mathutils import Vector
from core import *
from anim import *


def _hide(ob, v):
    ob.hide_render = v
    ob.hide_viewport = v


def instance(proto, name, parent=None):
    """Linked duplicate (shares mesh data): cheap for hundreds of bits."""
    o = bpy.data.objects.new(name, proto.data)
    return link(o, parent)


def proto_sphere(name, r, mat, seg=8, rings=4):
    o = sphere(name, r, mat, seg=seg, rings=rings)
    _hide(o, True)
    return o


def proto_box(name, size, bevel, mat):
    o = rbox(name, size, bevel, mat, seg=2)
    _hide(o, True)
    return o


class Drift:
    """Endless snow / motes / petals / sparks inside a box, moving with velocity vel and wrapping. keepout(p) -> True skips."""

    def __init__(self, name, proto, n, lo, hi, vel=(0, 0, -0.6), sway=0.12, seed=1, size=(0.6, 1.4), spin=1.0, keepout=None):
        r = random.Random(seed)
        self.lo, self.hi, self.vel, self.sway, self.spin = Vector(lo), Vector(hi), Vector(vel), sway, spin
        self.keepout = keepout
        self.bits = []
        for i in range(n):
            o = instance(proto, f'{name}{i}')
            p = Vector((r.uniform(lo[0], hi[0]), r.uniform(lo[1], hi[1]), r.uniform(lo[2], hi[2])))
            s = r.uniform(*size)
            o.scale = (s, s, s)
            self.bits.append((o, p, r.uniform(0.7, 1.35), r.uniform(0, 6.28)))
        self.at(0.0)

    def at(self, t, visible=True):
        ext = self.hi - self.lo
        for o, p, sp, ph in self.bits:
            q = p + self.vel * t * sp
            q = Vector((self.lo[k] + (q[k] - self.lo[k]) % ext[k] if ext[k] > 0 else q[k] for k in range(3)))
            q.x += math.sin(t * 1.7 * sp + ph) * self.sway - math.sin(ph) * self.sway
            hide = not visible or (self.keepout is not None and self.keepout(q))
            _hide(o, hide)
            o.location = q
            if self.spin:
                o.rotation_euler = (ph + t * self.spin * sp, ph * 2 + t * self.spin, ph)


class Burst:
    """Bits thrown from origin at t0 with gravity: shards, chips, coins, straw, splashes."""

    def __init__(self, name, proto, n, origin, t0, speed=(2.0, 6.0), up=2.0, gravity=9.0, life=1.0, seed=2, size=(0.6, 1.3), spread=(1.0, 1.0, 1.0), stagger=0.0):
        r = random.Random(seed)
        self.o, self.t0, self.g, self.life, self.stagger = Vector(origin), t0, gravity, life, stagger
        self.bits = []
        for i in range(n):
            ob = instance(proto, f'{name}{i}')
            d = Vector((r.uniform(-1, 1) * spread[0], r.uniform(-1, 1) * spread[1], r.uniform(-1, 1) * spread[2]))
            d = d.normalized() * r.uniform(*speed)
            d.z += up
            s = r.uniform(*size)
            self.bits.append((ob, d, s, r.uniform(0, 6.28), r.uniform(2, 9), r.random()))
        self.at(0.0)

    def at(self, t, origin=None):
        o0 = Vector(origin) if origin is not None else self.o
        for ob, v, s, ph, sp, dly in self.bits:
            a = t - self.t0 - dly * self.stagger
            live = 0 <= a < self.life
            _hide(ob, not live)
            if not live:
                continue
            drag = (1 - math.exp(-2.2 * a)) / 2.2
            ob.location = o0 + v * drag * 1.4 + Vector((0, 0, -0.5 * self.g * a * a))
            q = s * max(1 - (a / self.life) ** 3, 0.001)
            ob.scale = (q, q, q)
            ob.rotation_euler = (ph + sp * a, ph * 2 + sp * a * 0.7, ph)


class Ring:
    """Shockwave ring that grows and thins. Faces -Y by default (rot=(pi/2,0,0)); rot=(0,0,0) lies flat."""

    def __init__(self, name, loc, t0, color='#FFC233', r0=0.2, r1=3.0, dur=0.55, thick=0.05, rot=(math.pi / 2, 0, 0), strength=3.0, parent=None):
        self.t0, self.dur, self.r0, self.r1, self.thick = t0, dur, r0, r1, thick
        self.o = torus(name, 1.0, 0.02, glow('ring_' + color, color, strength), parent, loc=loc, rot=rot, seg=96, sides=6)
        self.at(0.0)

    def at(self, t):
        u = seg(t, self.t0, self.t0 + self.dur)
        live = self.t0 <= t < self.t0 + self.dur
        _hide(self.o, not live)
        if live:
            R = lerp(self.r0, self.r1, ease_out(u, 3))
            self.o.scale = (R, R, max((1 - u) * self.thick / 0.02, 0.05))


class Puffs:
    """Soft rising puffs (steam, mist, dust, smoke rings). Emits n puffs spread over [t0, t1]."""

    def __init__(self, name, origin, t0, t1, n=14, color='#EAF8FF', opacity=0.28, rise=1.2, grow=3.0, r=0.16, life=1.1, jitter=0.5, seed=3):
        rr = random.Random(seed)
        m = glass('puff_' + color + str(opacity), [(0, color), (1, color)], -1, 1, opacity=opacity * 0.5, edge=opacity * 0.15, es=0.55, rough=0.9)
        proto = proto_sphere(name + 'proto', r, m, 16, 8)
        self.o = Vector(origin)
        self.life, self.rise, self.grow = life, rise, grow
        self.bits = []
        for i in range(n):
            ob = instance(proto, f'{name}{i}')
            born = t0 + (t1 - t0) * i / max(n - 1, 1)
            self.bits.append((ob, born, Vector((rr.uniform(-1, 1) * jitter, rr.uniform(-1, 1) * jitter * 0.5, rr.uniform(0, 0.2))), rr.uniform(0.8, 1.25)))
        self.at(0.0)

    def at(self, t):
        for ob, born, off, k in self.bits:
            a = (t - born) / self.life
            live = 0 <= a < 1
            _hide(ob, not live)
            if live:
                s = (0.35 + self.grow * ease_out(a, 2)) * k * max(1 - a ** 4, 0.001)
                ob.scale = (s, s, s * 0.8)
                ob.location = self.o + off * (1 + a) + Vector((0, 0, self.rise * a * k))


class Twinkle:
    """Four-point sparkles that pop at fixed places."""

    def __init__(self, name, points, color='#CFFBFF', r=0.09, period=0.9, seed=4):
        rr = random.Random(seed)
        m = glow('tw_' + color, color, 6.0)
        self.bits = []
        for i, p in enumerate(points):
            root = empty(f'{name}{i}', p)
            for k, s in enumerate(((1.0, 0.12, 0.12), (0.12, 0.12, 1.0))):
                sphere(f'{name}{i}_{k}', r, m, root, scale=s, seg=10, rings=6)
            self.bits.append((root, rr.uniform(0, period), rr.uniform(0.8, 1.3)))
        self.period = period
        self.at(0.0)

    def at(self, t, visible=True):
        for root, ph, k in self.bits:
            u = ((t * k + ph) % self.period) / self.period
            s = max(math.sin(math.pi * min(u * 2.2, 1.0)) ** 2 if u < 0.46 else 0.001, 0.001)
            root.scale = (s, s, s)
            root.rotation_euler.y = u * 1.5
            for c in root.children:
                _hide(c, not visible)


def hide_tree(ob, v):
    """Hide or show an object and everything under it."""
    for o in [ob, *ob.children_recursive]:
        _hide(o, v)
