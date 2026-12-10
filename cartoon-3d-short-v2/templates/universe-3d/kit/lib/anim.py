"""Whyalaya universe: stateless animation helpers. Everything is a pure function of time, so any frame renders alone."""
import math, random
from mathutils import Vector


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def seg(t, a, b):
    """0 before a, 1 after b, linear between."""
    return clamp((t - a) / max(b - a, 1e-6))


def smooth(x):
    return x * x * (3 - 2 * x)


def ease_out(x, p=3):
    return 1 - (1 - x) ** p


def ease_in(x, p=3):
    return x ** p


def inout(x):
    return x * x * x * (x * (x * 6 - 15) + 10)


def back_out(x, s=2.0):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def elastic_out(x):
    if x <= 0 or x >= 1:
        return clamp(x)
    return 2 ** (-9 * x) * math.sin((x * 9 - 0.75) * math.tau / 3) + 1


def lerp(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def pulse(t, t0, dur):
    """Single smooth bump 0 -> 1 -> 0 starting at t0."""
    x = (t - t0) / dur
    return math.sin(math.pi * x) ** 2 if 0 < x < 1 else 0.0


def impact(t, t0, decay=7.0, freq=24.0):
    """Damped wobble after a hit at t0 (0 before). Starts at +1."""
    d = t - t0
    return math.exp(-decay * d) * math.cos(freq * d) if d >= 0 else 0.0


def keys(t, k, ease=smooth):
    """Piecewise keyframes [(t, value)] with the given ease on every segment. Values: float or tuple."""
    if t <= k[0][0]:
        return k[0][1]
    for (t0, v0), (t1, v1) in zip(k, k[1:]):
        if t <= t1:
            return lerp(v0, v1, ease(seg(t, t0, t1)))
    return k[-1][1]


class Spline:
    """Cubic Hermite through [(t, vector)] with Catmull-Rom tangents (non-uniform time). Flat at both ends."""

    def __init__(self, k):
        self.t = [a for a, _ in k]
        self.v = [Vector(b) if not isinstance(b, (int, float)) else Vector((b, 0, 0)) for _, b in k]
        n = len(k)
        self.m = []
        for i in range(n):
            if i == 0 or i == n - 1:
                self.m.append(Vector((0, 0, 0)))
            else:
                m = (self.v[i + 1] - self.v[i - 1]) / (self.t[i + 1] - self.t[i - 1])
                if (self.v[i + 1] - self.v[i]).length < 1e-6 or (self.v[i] - self.v[i - 1]).length < 1e-6:
                    m = Vector((0, 0, 0))  # a hold stays a hold
                self.m.append(m)

    def __call__(self, t):
        if t <= self.t[0]:
            return self.v[0].copy()
        if t >= self.t[-1]:
            return self.v[-1].copy()
        i = next(i for i in range(len(self.t) - 1) if t <= self.t[i + 1])
        h = self.t[i + 1] - self.t[i]
        u = (t - self.t[i]) / h
        u2, u3 = u * u, u * u * u
        return (self.v[i] * (2 * u3 - 3 * u2 + 1) + self.m[i] * ((u3 - 2 * u2 + u) * h) +
                self.v[i + 1] * (-2 * u3 + 3 * u2) + self.m[i + 1] * ((u3 - u2) * h))


class CamPath:
    """Camera keys [(t, loc, target, lens)]. shakes: [(t0, amplitude)] impact jolts. drift: tiny handheld float."""

    def __init__(self, k, shakes=(), drift=0.012, roll=None):
        self.loc = Spline([(a, b) for a, b, _, _ in k])
        self.tgt = Spline([(a, c) for a, _, c, _ in k])
        self.lens = Spline([(a, d) for a, _, _, d in k])
        self.shakes = list(shakes)
        self.drift = drift
        self.roll = Spline(roll) if roll else None
        self.arcs = []  # [(t0, t1, amplitude, period)] sideways swings round the target: live parallax in quiet beats
        self.rocks = []  # [(t0, t1, radians, period)] the lens rolls with the swell (ship scenes)

    def __call__(self, t):
        loc, tgt = self.loc(t), self.tgt(t)
        for t0, t1, amp, per in self.arcs:
            if t0 < t < t1:
                w = smooth(seg(t, t0, t0 + 0.3)) * (1 - smooth(seg(t, t1 - 0.3, t1)))
                loc = loc + Vector((amp * w * math.sin(math.tau * (t - t0) / per), 0, 0))
        d = Vector((math.sin(t * 1.9) * self.drift, 0, math.sin(t * 2.7) * self.drift * 0.8))
        for t0, amp in self.shakes:
            j = impact(t, t0, 9.0, 40.0) * amp
            d += Vector((j * 0.6, 0, j))
        roll = self.roll(t).x if self.roll else 0.0
        for t0, t1, amp, per in self.rocks:
            if t0 < t < t1:
                w = smooth(seg(t, t0, t0 + 0.35)) * (1 - smooth(seg(t, t1 - 0.35, t1)))
                roll += amp * w * math.sin(math.tau * (t - t0) / per)
        return dict(loc=loc + d, target=tgt + d * 0.4, lens=self.lens(t).x, roll=roll)


def lag(fn, t, delay=0.17):
    """World-space offset a floating part should have so it trails its owner: owner(t - delay) - owner(t)."""
    return Vector(fn(t - delay)) - Vector(fn(t))


def blink(t, times, dur=0.16, base=1.0):
    """Eye openness with blinks at the listed times."""
    o = base
    for b in times:
        o *= 1 - pulse(t, b, dur)
    return o


def hash01(i, salt=0):
    return random.Random(i * 7919 + salt).random()
