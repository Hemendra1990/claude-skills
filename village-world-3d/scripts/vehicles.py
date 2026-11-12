"""Six vehicles and their riders. Local frame: +X forward, +Y left, +Z up, origin on the road.
India drives on the left, so four-wheelers are right-hand drive (driver at negative Y)."""
import math

from kit import C, MB, empty
import people as P


TYRE, RIM, CHROME, DARK = C("#26242a"), C("#c9ced6"), C("#e6ebf0"), C("#37343c")
LENS, TAIL, GLASS, GLASS2 = C("#fff3b0"), C("#e23b2e"), C("#8fc7dd"), C("#5e9fc0")
INK_V = 0.009


class Vehicle:
    def __init__(self, name, wheelbase, lean=False, bounce=0.012, speed=8.0, length=4.0):
        self.name, self.wheelbase, self.lean, self.bounce, self.speed, self.length = name, wheelbase, lean, bounce, speed, length
        self.root = empty(f"{name}_root")
        self.body = empty(f"{name}_body", self.root)
        self.wheels, self.steer, self.crank, self.legs, self.puff_at = [], [], None, [], None
        self.rider, self.rider_pose, self.extras = None, None, []


# ------------------------------------------------------------------------------- wheels
def spoke_wheel(v, name, parent, x, R, nsp=28, tr=0.021, rim=RIM, z=None):
    o = empty(f"{v.name}_{name}", parent, (x, 0, R if z is None else z))
    b = MB()
    b.torus((0, 0, 0), R - tr, tr, TYRE, nu=40)
    b.lathe([(0, -0.03), (0.032, -0.03), (0.032, 0.03), (0, 0.03)], DARK, n=12)
    b.build(f"{name}_tyre", o, ink=INK_V)
    s = MB()
    s.torus((0, 0, 0), R - tr * 2.2, 0.008, rim, "clean", nu=40, nv=5)
    for i in range(nsp):
        a = 2 * math.pi * i / nsp
        side = 0.024 if i % 2 else -0.024
        s.cyl((0.03 * math.cos(a + 0.5), side, 0.03 * math.sin(a + 0.5)),
              ((R - tr * 2.2) * math.cos(a), 0, (R - tr * 2.2) * math.sin(a)), 0.0028, CHROME, "clean", n=3)
    # one orange reflector, so a fast wheel still shows its true turn
    s.box(((R - tr * 2.2) * 0.62, 0.028, 0), (0.05, 0.012, 0.026), C("#ff7a1a"), "glow")
    s.build(f"{name}_spokes", o)
    v.wheels.append((o, R, nsp))
    return o


def car_wheel(v, name, parent, x, y, R, w, hub=RIM, side=None):
    o = empty(f"{v.name}_{name}", parent, (x, y, R))
    b = MB()
    h = w / 2
    r0 = R * 0.62
    b.lathe([(r0, -h * 0.9), (R * 0.95, -h), (R, -h * 0.7), (R, h * 0.7), (R * 0.95, h), (r0, h * 0.9)], TYRE, n=28)
    side = side or (1 if y > 0 else -1)
    with b.at((0, side * h * 0.92, 0)):
        b.lathe([(r0, -0.03), (r0 * 0.95, 0.0), (r0 * 0.35, 0.012), (0.0, 0.016)] if side > 0
                else [(0.0, -0.016), (r0 * 0.35, -0.012), (r0 * 0.95, 0.0), (r0, 0.03)], hub, "clean", n=24)
        for i in range(5):  # slots make the spin readable
            a = 2 * math.pi * i / 5
            b.blob((r0 * 0.62 * math.cos(a), side * 0.012, r0 * 0.62 * math.sin(a)), (0.03, 0.006, 0.03), DARK, nu=8, nv=5)
    b.build(f"{name}_mesh", o, ink=INK_V)
    v.wheels.append((o, R, 5))
    return o


def arches(arcs, floor, R):
    """Bottom edge of a car body with wheel-arch cut-outs, running rear to front."""
    pts = []
    for cx, r in arcs:
        alpha = math.asin(max(-1.0, min(1.0, (floor - R) / r)))
        for k in range(13):
            a = math.pi - alpha + (2 * alpha - math.pi) * k / 12
            pts.append((cx + r * math.cos(a), R + r * math.sin(a)))
    return pts


# ------------------------------------------------------------------------------- cycle
def make_cycle():
    v = Vehicle("cycle", 1.12, lean=True, bounce=0.006, speed=5.0, length=1.8)
    R = 0.34
    fr = C("#23252c")
    gold = C("#d7b057")
    spoke_wheel(v, "w_rear", v.root, -0.56, R, 32, 0.019)
    head = empty("cycle_steer", v.root, (0.35, 0, 0.92))
    v.steer.append((head, 0.9))
    b = MB()
    bb, seat, ht, hb, rear = (-0.12, 0, 0.29), (-0.27, 0, 0.84), (0.31, 0, 0.92), (0.37, 0, 0.74), (-0.56, 0, 0.34)
    for a, c, r in ((hb, bb, 0.019), (ht, seat, 0.016), (bb, seat, 0.018)):
        b.cyl(a, c, r, fr, "clean", n=8)
    for s in (-1, 1):
        ra = (-0.56, s * 0.05, 0.34)
        b.cyl((bb[0], s * 0.03, bb[2]), ra, 0.01, fr, "clean", n=6)
        b.cyl((seat[0], s * 0.02, seat[2]), ra, 0.01, fr, "clean", n=6)
    b.cyl(ht, hb, 0.024, gold, "clean", n=8)
    b.cyl(seat, (-0.29, 0, 0.9), 0.014, CHROME, "clean", n=8)
    b.blob((-0.3, 0, 0.92), (0.16, 0.085, 0.04), C("#5a3419"), e=0.7)
    # chain guard and carrier with two milk cans
    b.extrude([(-0.56, 0.27), (-0.14, 0.22), (-0.02, 0.29), (-0.14, 0.37), (-0.56, 0.37)], 0.02, fr, "clean", b=0.004, y=-0.07)
    b.box((-0.66, 0, 0.75), (0.56, 0.2, 0.02), C("#3a3c44"), "clean")
    for s in (-1, 1):
        b.cyl((-0.42, s * 0.09, 0.75), (-0.56, s * 0.055, 0.34), 0.006, fr, "clean", n=5)
        b.cyl((-0.86, s * 0.09, 0.75), (-0.56, s * 0.055, 0.34), 0.006, fr, "clean", n=5)
        with b.at((-0.66, s * 0.23, 0.0)):
            alum = C("#c5ccd4")
            pts = [(0, 0.40), (0.12, 0.40), (0.135, 0.46), (0.135, 0.72), (0.08, 0.82), (0.055, 0.86), (0.075, 0.87), (0.075, 0.92), (0, 0.93)]
            with b.at((0, 0, 0), (math.pi / 2, 0, 0)):
                b.lathe([(r, z) for r, z in pts], alum, "clean", n=18)
    b.arc_band((-0.56, 0, 0.34), R + 0.02, 0.06, 0.15, 2.5, 0.006, fr, "clean", n=16)
    b.build("cycle_frame", v.root, ink=INK_V)
    # steer group: fork, bars, lamp, front wheel (coordinates relative to the head)
    f = MB()
    ax = (0.56 - 0.35, 0.34 - 0.92)
    for s in (-1, 1):
        f.tube([(0.03, s * 0.045, -0.2), (0.1, s * 0.05, -0.44), (ax[0], s * 0.05, ax[1])], 0.011, fr, "clean", n=6)
    f.cyl((0.0, 0, 0), (-0.04, 0, 0.17), 0.014, CHROME, "clean", n=8)
    bar = [(-0.2, 0.28, 0.2), (-0.16, 0.27, 0.2), (-0.02, 0.17, 0.2), (-0.04, 0, 0.17), (-0.02, -0.17, 0.2), (-0.16, -0.27, 0.2), (-0.2, -0.28, 0.2)]
    f.tube(bar, 0.011, CHROME, "clean", n=6)
    for s in (-1, 1):
        f.cyl((-0.13, s * 0.27, 0.2), (-0.23, s * 0.285, 0.2), 0.017, C("#4f2d18"), n=8)
    f.blob((0.08, 0.0, 0.1), (0.05, 0.055, 0.055), CHROME, "clean", nu=12, nv=8)
    f.blob((0.125, 0.0, 0.1), (0.01, 0.04, 0.04), LENS, "glow", nu=12, nv=6)
    f.arc_band((ax[0], 0, ax[1]), R + 0.02, 0.06, 0.45, 2.3, 0.006, fr, "clean", n=14)
    f.build("cycle_fork", head, ink=INK_V)
    spoke_wheel(v, "w_front", head, ax[0], R, 32, 0.019, z=ax[1])
    # crank spins with pedalling
    crank = empty("cycle_crank", v.root, bb)
    c = MB()
    c.lathe([(0, -0.012), (0.085, -0.012), (0.085, 0.012), (0, 0.012)], C("#8d939c"), "clean", n=20)
    v.crank_r = 0.17
    for s, ang in ((1, 0.0), (-1, math.pi)):
        p = (0.17 * math.sin(ang), s * 0.075, 0.17 * math.cos(ang))
        c.cyl((0, s * 0.05, 0), p, 0.011, C("#8d939c"), "clean", n=6)
        c.box((p[0], s * 0.13, p[2]), (0.1, 0.1, 0.022), C("#3a3c44"))
    c.build("cycle_crank_m", crank, ink=INK_V)
    v.crank = crank
    v.rider = P.Person("ramu", "cycle_rider", parent=v.root, seated=True)
    hands = ((0.17, 0.27, 1.12), (0.17, -0.27, 1.12))
    def pose(t, phi):
        feet = []
        for s, a in ((1, phi), (-1, phi + math.pi)):
            feet.append((bb[0] + 0.17 * math.sin(a), s * 0.13, bb[2] + 0.17 * math.cos(a)))
        return P.ride_pose(v.rider, (-0.3, 0.98), 0.32, hands, feet, t=t)
    v.rider_pose = pose
    v.bb = bb
    return v


# ------------------------------------------------------------------------------- motorbike
def make_bike():
    v = Vehicle("bike", 1.36, lean=True, bounce=0.01, speed=11.0, length=2.2)
    R = 0.32
    blue, gold = C("#1f5fc0"), C("#f0c65a")
    spoke_wheel(v, "w_rear", v.root, -0.68, R, 36, 0.05)
    head = empty("bike_steer", v.root, (0.42, 0, 0.98))
    v.steer.append((head, 0.9))
    body = v.body
    b = MB()
    fr = C("#23252c")
    b.tube([(0.42, 0, 0.92), (0.2, 0, 0.72), (0.04, 0, 0.28), (-0.2, 0, 0.26), (-0.42, 0, 0.62), (-0.68, 0, 0.32)], 0.024, fr, "clean", n=8)
    b.tube([(0.42, 0, 0.92), (-0.32, 0, 0.72), (-0.68, 0, 0.32)], 0.02, fr, "clean", n=8)
    # engine: crank case plus finned cylinder
    with b.at((-0.05, 0, 0.36)):
        b.lathe([(0, -0.1), (0.16, -0.1), (0.17, -0.07), (0.17, 0.07), (0.16, 0.1), (0, 0.1)], C("#a7adb6"), "clean", n=24)
    for i in range(7):
        z = 0.48 + i * 0.04
        with b.at((0.06 + i * 0.012, 0, z), (0, 0.3, 0)):
            b.blob((0, 0, 0), (0.1 - i * 0.003, 0.085, 0.012), C("#8d939c") if i % 2 else C("#c3c9d1"), "clean", nu=12, nv=4)
    # tank with a gold pinstripe, seat, side box
    b.blob((0.16, 0, 0.9), (0.31, 0.15, 0.125), blue, "clean", e=0.85, nu=24, nv=14)
    b.tube([(0.42, 0.135, 0.92), (0.2, 0.152, 0.93), (-0.08, 0.135, 0.9)], 0.008, gold, "clean", n=5)
    b.tube([(0.42, -0.135, 0.92), (0.2, -0.152, 0.93), (-0.08, -0.135, 0.9)], 0.008, gold, "clean", n=5)
    b.blob((-0.42, 0, 0.83), (0.4, 0.14, 0.06), C("#2a1d17"), e=0.55, nu=20, nv=10)
    b.blob((-0.3, 0, 0.62), (0.15, 0.11, 0.11), blue, "clean", e=0.5, nu=12, nv=8)
    b.arc_band((-0.68, 0, 0.32), R + 0.03, 0.14, 0.2, 2.65, 0.008, blue, "clean", n=18)
    # exhaust with a muffler
    b.tube([(0.12, -0.05, 0.58), (0.22, -0.15, 0.44), (0.06, -0.17, 0.25), (-0.4, -0.17, 0.3)], 0.022, CHROME, "clean", n=8)
    b.tube([(-0.38, -0.17, 0.3), (-0.7, -0.17, 0.33), (-0.98, -0.17, 0.36)], [0.03, 0.05, 0.042], CHROME, "clean", n=12)
    b.box((-1.0, 0, 0.74), (0.08, 0.14, 0.05), TAIL, "glow")
    for s in (-1, 1):
        b.cyl((-0.02, s * 0.06, 0.36), (-0.05, s * 0.28, 0.34), 0.012, fr, "clean", n=6)
        b.box((-0.05, s * 0.3, 0.34), (0.13, 0.08, 0.025), DARK)
        b.tube([(-0.52, s * 0.12, 0.76), (-0.68, s * 0.12, 0.34)], 0.022, C("#c4a23e"), "clean", n=8)
    b.build("bike_body_m", body, ink=INK_V)
    f = MB()
    ax = (0.68 - 0.42, 0.32 - 0.98)
    for s in (-1, 1):
        f.cyl((0.0, s * 0.085, 0.04), (ax[0], s * 0.085, ax[1]), 0.021, CHROME, "clean", n=8)
    f.blob((0.1, 0, 0.02), (0.11, 0.11, 0.11), CHROME, "clean", nu=18, nv=12)
    f.blob((0.21, 0, 0.02), (0.012, 0.085, 0.085), LENS, "glow", nu=16, nv=8)
    f.tube([(-0.2, 0.37, 0.16), (-0.06, 0.26, 0.11), (0, 0.08, 0.09), (0, -0.08, 0.09), (-0.06, -0.26, 0.11), (-0.2, -0.37, 0.16)], 0.012, CHROME, "clean", n=6)
    for s in (-1, 1):
        f.cyl((-0.12, s * 0.32, 0.135), (-0.22, s * 0.385, 0.165), 0.02, C("#17181d"), n=8)
        f.cyl((0.0, s * 0.2, 0.1), (-0.02, s * 0.24, 0.34), 0.006, CHROME, "clean", n=5)
        f.blob((-0.02, s * 0.25, 0.37), (0.02, 0.05, 0.035), CHROME, "clean", nu=10, nv=6)
    f.arc_band((ax[0], 0, ax[1]), R + 0.03, 0.12, 0.5, 2.3, 0.008, blue, "clean", n=14)
    f.build("bike_fork", head, ink=INK_V)
    spoke_wheel(v, "w_front", head, ax[0], R, 36, 0.05, z=ax[1])
    seat_rider(v, body, "ramesh", "bike_rider", (-0.36, 0.92), 0.3, ((0.26, 0.335, 1.13), (0.26, -0.335, 1.13)), ((-0.1, 0.28, 0.34), (-0.1, -0.28, 0.34)))
    return v


# ------------------------------------------------------------------------------- scooty
def make_scooty():
    v = Vehicle("scooty", 1.26, lean=True, bounce=0.008, speed=8.0, length=1.9)
    R = 0.225
    paint, trim = C("#ff8fa3"), C("#fff1e6")
    def small_wheel(name, parent, x, z=None):
        o = empty(f"scooty_{name}", parent, (x, 0, R if z is None else z))
        b = MB()
        b.lathe([(0.12, -0.05), (0.21, -0.055), (R, -0.03), (R, 0.03), (0.21, 0.055), (0.12, 0.05)], TYRE, n=24)
        b.lathe([(0, -0.052), (0.125, -0.052), (0.13, 0.0), (0.125, 0.052), (0, 0.052)], RIM, "clean", n=20)
        for i in range(5):
            a = 2 * math.pi * i / 5
            for s in (-1, 1):
                b.blob((0.075 * math.cos(a), s * 0.052, 0.075 * math.sin(a)), (0.022, 0.006, 0.022), DARK, nu=6, nv=4)
        b.build(f"{name}_m", o, ink=INK_V)
        v.wheels.append((o, R, 5))
        return o
    small_wheel("w_rear", v.root, -0.63)
    head = empty("scooty_steer", v.root, (0.46, 0, 0.92))
    v.steer.append((head, 0.9))
    b = MB()
    # rear body: a smooth pod, floorboard, and leg shield rising to the handlebars
    prof = [(-0.98, 0.56), (-0.9, 0.42), (-0.62, 0.34), (-0.34, 0.25), (-0.1, 0.2), (0.0, 0.3), (-0.1, 0.5), (-0.3, 0.7), (-0.82, 0.75), (-0.98, 0.68)]
    b.extrude(prof, 0.34, paint, "clean", b=0.05)
    b.box((0.17, 0, 0.245), (0.62, 0.32, 0.07), trim, "clean")
    b.extrude([(0.34, 0.21), (0.54, 0.27), (0.56, 0.9), (0.5, 1.0), (0.44, 0.96), (0.42, 0.42), (0.26, 0.3)], 0.36, paint, "clean", b=0.06)
    b.extrude([(0.44, 0.34), (0.49, 0.34), (0.5, 0.9), (0.46, 0.92)], 0.26, trim, "clean", b=0.01, y=0.0)
    b.arc_band((-0.63, 0, 0.225), R + 0.05, 0.13, 0.45, 2.6, 0.01, paint, "clean", n=14)
    b.blob((-0.48, 0, 0.8), (0.44, 0.16, 0.075), C("#6a3a22"), e=0.55, nu=20, nv=10)
    b.tube([(-0.82, 0.14, 0.83), (-1.0, 0.13, 0.84), (-1.0, -0.13, 0.84), (-0.82, -0.14, 0.83)], 0.012, CHROME, "clean", n=6)
    b.blob((-0.99, 0, 0.6), (0.03, 0.12, 0.05), TAIL, "glow", nu=12, nv=6)
    b.build("scooty_body", v.body, ink=INK_V)
    f = MB()
    ax = (0.63 - 0.46, 0.225 - 0.92)
    for s in (-1, 1):
        f.cyl((0.0, s * 0.07, -0.25), (ax[0], s * 0.07, ax[1]), 0.015, CHROME, "clean", n=6)
    f.arc_band((ax[0], 0, ax[1]), R + 0.04, 0.12, 0.6, 2.7, 0.01, paint, "clean", n=12)
    f.blob((0.0, 0, 0.1), (0.13, 0.17, 0.08), paint, "clean", e=0.6, nu=18, nv=10)
    f.blob((0.12, 0, 0.1), (0.022, 0.08, 0.06), LENS, "glow", nu=14, nv=8)
    for s in (-1, 1):
        f.cyl((-0.03, s * 0.15, 0.12), (-0.08, s * 0.33, 0.14), 0.017, C("#17181d"), n=8)
        f.cyl((0.0, s * 0.14, 0.15), (0.03, s * 0.21, 0.36), 0.006, CHROME, "clean", n=5)
        f.blob((0.03, s * 0.22, 0.39), (0.018, 0.055, 0.04), CHROME, "clean", nu=10, nv=6)
    f.build("scooty_fork", head, ink=INK_V)
    small_wheel("w_front", head, ax[0], z=ax[1])
    seat_rider(v, v.body, "kamla", "scooty_rider", (-0.3, 0.86), 0.08, ((0.26, 0.28, 1.04), (0.26, -0.28, 1.04)), ((0.14, 0.13, 0.28), (0.14, -0.13, 0.28)))
    return v


# ------------------------------------------------------------------------------- car
def make_car():
    v = Vehicle("car", 2.2, bounce=0.008, speed=9.0, length=3.6)
    R = 0.285
    red, darkred = C("#e0332b"), C("#b4241f")
    for name, x, y in (("w_rl", -1.1, 0.68), ("w_rr", -1.1, -0.68)):
        car_wheel(v, name, v.root, x, y, R, 0.17)
    for name, x, y in (("fl", 1.1, 0.68), ("fr", 1.1, -0.68)):
        h = empty(f"car_steer_{name}", v.root, (x, y, 0))
        v.steer.append((h, 1.0))
        car_wheel(v, f"w_{name}", h, 0, 0, R, 0.17, side=1 if name == "fl" else -1)
    b = MB()
    bottom = [(-1.78, 0.3)] + arches([(-1.1, 0.35), (1.1, 0.35)], 0.26, R) + [(1.8, 0.3)]
    top = [(1.86, 0.5), (1.82, 0.66), (1.55, 0.78), (0.98, 0.88), (0.45, 0.93), (-0.7, 0.93), (-1.62, 0.92), (-1.82, 0.78), (-1.86, 0.5)]
    b.extrude(bottom + top, 1.52, red, "clean", b=0.05)
    cab = [(1.0, 0.86), (0.36, 1.38), (0.18, 1.43), (-1.15, 1.43), (-1.42, 1.36), (-1.72, 0.9)]
    b.extrude(cab, 1.4, red, "clean", b=0.04, tumble=(0.88, 1.43, 0.16))
    # windows sit just proud of the tumbled cabin sides
    tb = (0.88, 1.43, 0.16)
    for pts in ([(0.86, 0.97), (0.36, 1.33), (0.2, 1.36), (-0.3, 1.36), (-0.3, 0.97)],
                [(-0.42, 0.97), (-0.42, 1.36), (-1.1, 1.36), (-1.36, 1.3), (-1.56, 0.97)]):
        b.extrude(pts, 1.416, GLASS, "clean", b=0.006, tumble=tb)
    h0, h1 = (0.96, 0.92), (0.42, 1.36)
    for sign, x0, x1 in ((1, h0, h1),):
        hw0, hw1 = 0.58, 0.5
        b.add([(x0[0] + 0.015, -hw0, x0[1] + 0.015), (x0[0] + 0.015, hw0, x0[1] + 0.015), (x1[0] + 0.015, hw1, x1[1] + 0.015), (x1[0] + 0.015, -hw1, x1[1] + 0.015)],
              [(0, 1, 2, 3)], GLASS2, "clean")
    b.add([(-1.72, -0.5, 0.97), (-1.72, 0.5, 0.97), (-1.46, 0.44, 1.33), (-1.46, -0.44, 1.33)], [(0, 3, 2, 1)], GLASS2, "clean")
    # driver silhouette seen through the screen and side window (right-hand drive)
    ghost = C("#4a7890")
    with b.at((0.72, -0.3, 1.13), (0, 0.69, 0)):  # flat on the sloped screen
        b.blob((0, 0, 0.1), (0.012, 0.095, 0.115), ghost, "glow", nu=12, nv=8)
        b.blob((0, 0, -0.14), (0.012, 0.21, 0.13), ghost, "glow", nu=12, nv=8)
    # bumpers, lamps, grille, door seams, handles, mirrors
    b.blob((1.88, 0, 0.42), (0.07, 0.76, 0.075), DARK, e=0.5, nu=18, nv=8)
    b.blob((-1.88, 0, 0.42), (0.07, 0.76, 0.075), DARK, e=0.5, nu=18, nv=8)
    b.box((1.875, 0, 0.62), (0.03, 0.62, 0.09), DARK)
    for i in range(3):
        b.box((1.89, 0, 0.59 + i * 0.03), (0.01, 0.58, 0.012), CHROME, "clean")
    for s in (-1, 1):
        b.blob((1.84, s * 0.58, 0.63), (0.04, 0.13, 0.08), LENS, "glow", e=0.6, nu=14, nv=8)
        b.blob((-1.85, s * 0.6, 0.68), (0.03, 0.12, 0.11), TAIL, "glow", e=0.6, nu=14, nv=8)
        b.box((-0.32, s * 0.765, 0.6), (0.02, 0.006, 0.54), darkred)
        b.box((-0.48, s * 0.772, 0.76), (0.14, 0.018, 0.03), CHROME, "clean")
        b.blob((0.66, s * 0.76, 1.02), (0.05, 0.08, 0.05), darkred, "clean", nu=10, nv=6)
    b.build("car_body_m", v.body, ink=INK_V * 1.4)
    return v


# ------------------------------------------------------------------------------- jeep
def make_jeep():
    v = Vehicle("jeep", 2.03, bounce=0.03, speed=9.5, length=3.5)
    R = 0.37
    olive, dark = C("#4f7a3a"), C("#355727")
    for name, x, y in (("w_rl", -1.01, 0.68), ("w_rr", -1.01, -0.68)):
        car_wheel(v, name, v.root, x, y, R, 0.22, hub=C("#e8e0c4"))
    for name, x, y in (("fl", 1.02, 0.68), ("fr", 1.02, -0.68)):
        h = empty(f"jeep_steer_{name}", v.root, (x, y, 0))
        v.steer.append((h, 1.0))
        car_wheel(v, f"w_{name}", h, 0, 0, R, 0.22, hub=C("#e8e0c4"), side=1 if name == "fl" else -1)
    b = MB()
    # chassis, tub (floor and four walls, so people sit inside), bonnet, flat wings
    b.box((0, 0, 0.5), (3.3, 1.0, 0.16), DARK)
    b.box((-0.65, 0, 0.63), (1.85, 1.38, 0.08), olive, "clean")
    for s in (-1, 1):
        b.box((-0.65, s * 0.67, 0.86), (1.85, 0.05, 0.46), olive, "clean")
    b.box((-1.56, 0, 0.86), (0.05, 1.38, 0.46), olive, "clean")
    b.box((0.3, 0, 0.86), (0.05, 1.38, 0.46), olive, "clean")
    b.extrude([(0.33, 0.62), (1.62, 0.62), (1.62, 1.0), (1.5, 1.05), (0.33, 1.12)], 1.04, olive, "clean", b=0.03)
    b.box((1.64, 0, 0.82), (0.06, 0.82, 0.42), dark, "clean")
    for i in range(7):
        b.box((1.68, -0.3 + i * 0.1, 0.84), (0.02, 0.05, 0.3), C("#1b2317"))
    for s in (-1, 1):
        # wing over each front wheel, with a step behind it
        b.extrude([(1.6, 0.86), (1.48, 0.97), (0.5, 0.97), (0.34, 0.86), (0.34, 0.78), (0.52, 0.86), (1.5, 0.87)], 0.33, dark, "clean", b=0.015, y=s * 0.68)
        b.extrude([(-1.56, 0.86), (-1.48, 0.97), (-0.62, 0.97), (-0.5, 0.86)], 0.26, dark, "clean", b=0.015, y=s * 0.71)
        b.box((-0.1, s * 0.76, 0.52), (0.72, 0.15, 0.03), DARK)
        with b.at((1.66, s * 0.52, 0.95), (0, 0, math.pi / 2)):
            b.lathe([(0, -0.02), (0.1, -0.02), (0.105, 0.05), (0, 0.055)], CHROME, "clean", n=18)
        b.blob((1.705, s * 0.52, 0.95), (0.012, 0.085, 0.085), LENS, "glow", nu=14, nv=8)
    b.blob((1.74, 0, 0.5), (0.06, 0.84, 0.07), C("#c4bc98"), "clean", e=0.5, nu=18, nv=8)
    # folding windscreen and roll bar, both left open-air
    frame = C("#3a3a30")
    b.tube([(0.5, -0.66, 1.12), (0.42, -0.66, 1.62), (0.42, 0.66, 1.62), (0.5, 0.66, 1.12), (0.5, -0.66, 1.12)], 0.024, frame, "clean", n=8)
    b.add([(0.5, -0.63, 1.14), (0.5, 0.63, 1.14), (0.425, 0.63, 1.6), (0.425, -0.63, 1.6)], [(0, 1, 2, 3)], GLASS, "clean")
    b.tube([(-1.5, -0.64, 1.08), (-1.5, -0.64, 1.72), (-1.5, 0.64, 1.72), (-1.5, 0.64, 1.08)], 0.03, C("#b9b9ad"), "clean", n=8)
    # seats and steering wheel on the right-hand side
    for s in (-1, 1):
        b.blob((-0.28, s * 0.34, 0.88), (0.24, 0.22, 0.09), C("#7b5a3a"), e=0.55, nu=14, nv=8)
        b.blob((-0.5, s * 0.34, 1.16), (0.07, 0.22, 0.28), C("#7b5a3a"), e=0.55, nu=14, nv=8)
    with b.at((0.22, -0.34, 1.15), (0, 0.5, 0)):
        b.torus((0, 0, 0), 0.17, 0.016, C("#17181d"), nu=20, nv=6)
    # spare wheel on the tailgate
    with b.at((-1.71, 0, 0.95), (0, 0, math.pi / 2)):
        b.lathe([(0.2, -0.1), (0.35, -0.11), (R, -0.06), (R, 0.06), (0.35, 0.11), (0.2, 0.1)], TYRE, n=26)
        b.lathe([(0, 0.1), (0.205, 0.1), (0.205, -0.1), (0, -0.1)], C("#e8e0c4"), "clean", n=20)
    b.build("jeep_body_m", v.body, ink=INK_V * 1.4)
    seat_rider(v, v.body, "birju", "jeep_driver", (-0.26, 0.98), 0.1, ((0.2, -0.2, 1.22), (0.22, -0.48, 1.12)), ((0.38, -0.24, 0.68), (0.38, -0.44, 0.68)), y=-0.34)
    seat_rider(v, v.body, "dada", "jeep_passenger", (-0.26, 0.98), 0.08, ((0.06, 0.5, 1.02), (0.06, 0.18, 1.02)), ((0.38, 0.44, 0.68), (0.38, 0.24, 0.68)), y=0.34)
    return v


# ------------------------------------------------------------------------------- Trekker
def make_trekker():
    v = Vehicle("trekker", 2.6, bounce=0.022, speed=7.5, length=4.7)
    R = 0.37
    cream, band = C("#f5ecd3"), C("#f07a1f")
    band2 = C("#1f8a9c")
    for name, x, y in (("w_rl", -1.3, 0.72), ("w_rr", -1.3, -0.72)):
        car_wheel(v, name, v.root, x, y, R, 0.21, hub=C("#d5d7da"))
    for name, x, y in (("fl", 1.3, 0.72), ("fr", 1.3, -0.72)):
        h = empty(f"trekker_steer_{name}", v.root, (x, y, 0))
        v.steer.append((h, 1.0))
        car_wheel(v, f"w_{name}", h, 0, 0, R, 0.21, hub=C("#d5d7da"), side=1 if name == "fl" else -1)
    b = MB()
    bottom = [(-2.3, 0.42)] + arches([(-1.3, 0.47), (1.3, 0.47)], 0.36, R) + [(2.22, 0.42)]
    top = [(2.3, 0.6), (2.28, 1.03), (2.12, 1.12), (1.35, 1.2), (-2.25, 1.2), (-2.32, 1.1)]
    b.extrude(bottom + top, 1.72, cream, "clean", b=0.05)
    cab = [(1.32, 1.18), (0.88, 1.96), (0.72, 2.03), (-2.18, 2.03), (-2.28, 1.95), (-2.3, 1.18)]
    tb = (1.18, 2.03, 0.09)
    b.extrude(cab, 1.68, cream, "clean", b=0.04, tumble=tb)
    # livery bands that follow the body side
    b.extrude([(-2.28, 0.82), (2.26, 0.82), (2.26, 0.98), (-2.28, 0.98)], 1.736, band, "clean", b=0.006)
    b.extrude([(-2.28, 0.74), (2.27, 0.74), (2.27, 0.79), (-2.28, 0.79)], 1.736, band2, "clean", b=0.006)
    # side windows: one for each row, with passengers looking out
    windows = [(0.98, 0.62, True), (0.46, 0.0, False), (-0.2, -0.66, False), (-0.86, -1.32, False), (-1.52, -2.1, False)]
    for w in windows:
        x1, x0, driver = w
        pts = [(x0, 1.3), (x1, 1.3), (x1 - 0.2 if driver else x1, 1.88), (x0, 1.88)] if not driver else [(x0, 1.3), (x1, 1.3), (x0 + 0.04, 1.88), (x0, 1.88)]
        b.extrude(pts, 1.696, C("#2f4b5c"), "clean", b=0.005, tumble=tb)
    for side in (-1, 1):
        for k, x in enumerate((0.3, -0.33, -1.0, -1.8)):
            who = ("farmer", "sunita", "tinku", "elder", "shyam", "meera", "golu", "kali")[k + (0 if side > 0 else 4)]
            with b.at((x, side * 0.83, 1.6), (0, 0, side * math.pi / 2), scale=0.78):
                P.head_mesh(b, b, b, P.CAST[who])
    b.add([(1.3, -0.72, 1.24), (1.3, 0.72, 1.24), (0.92, 0.66, 1.9), (0.92, -0.66, 1.9)], [(0, 1, 2, 3)], GLASS2, "clean")
    ghost = C("#4a7890")
    with b.at((1.135, -0.36, 1.5), (0, 0.52, 0)):
        b.blob((0, 0, 0.1), (0.012, 0.1, 0.12), ghost, "glow", nu=12, nv=8)
        b.blob((0, 0, -0.16), (0.012, 0.22, 0.13), ghost, "glow", nu=12, nv=8)
    b.add([(-2.335, -0.6, 1.3), (-2.335, 0.6, 1.3), (-2.3, 0.56, 1.88), (-2.3, -0.56, 1.88)], [(0, 3, 2, 1)], GLASS2, "clean")
    # bull bar, lamps, grille, bumper, rear spare, ladder
    bull = C("#2e3036")
    b.blob((2.36, 0, 0.62), (0.08, 0.86, 0.08), bull, e=0.5, nu=18, nv=8)
    b.box((2.31, 0, 0.92), (0.03, 0.9, 0.2), C("#1a1c22"))
    for i in range(4):
        b.box((2.335, 0, 0.84 + i * 0.05), (0.012, 0.86, 0.016), CHROME, "clean")
    for s in (-1, 1):
        b.cyl((2.34, s * 0.5, 0.6), (2.5, s * 0.5, 0.72), 0.022, bull, "clean", n=8)
        b.cyl((2.5, s * 0.5, 0.72), (2.42, s * 0.5, 1.12), 0.022, bull, "clean", n=8)
        with b.at((2.3, s * 0.68, 0.94), (0, 0, math.pi / 2)):
            b.lathe([(0, -0.02), (0.09, -0.02), (0.095, 0.05), (0, 0.055)], CHROME, "clean", n=18)
        b.blob((2.345, s * 0.68, 0.94), (0.012, 0.078, 0.078), LENS, "glow", nu=14, nv=8)
        b.blob((-2.36, s * 0.72, 0.92), (0.02, 0.07, 0.16), TAIL, "glow", e=0.6, nu=10, nv=8)
        b.blob((1.06, s * 0.9, 1.3), (0.04, 0.08, 0.06), bull, "clean", nu=10, nv=6)
    b.blob((-2.4, 0, 0.5), (0.06, 0.84, 0.07), bull, e=0.5, nu=18, nv=8)
    with b.at((-2.46, 0, 1.0), (0, 0, math.pi / 2)):
        b.lathe([(0.2, -0.1), (0.34, -0.11), (R, -0.06), (R, 0.06), (0.34, 0.11), (0.2, 0.1)], TYRE, n=26)
        b.lathe([(0, 0.1), (0.205, 0.1), (0.205, -0.1), (0, -0.1)], C("#d5d7da"), "clean", n=20)
    for s in (-1, 1):
        b.cyl((-2.36, s * 0.22, 1.2), (-2.36, s * 0.22, 2.14), 0.012, bull, "clean", n=6)
    for i in range(7):
        z = 1.3 + i * 0.13
        b.cyl((-2.36, -0.22, z), (-2.36, 0.22, z), 0.009, bull, "clean", n=5)
    # roof carrier heaped with village luggage
    rail = C("#4b4d55")
    for s in (-1, 1):
        for x in (-1.9, -0.9, 0.3):
            b.cyl((x, s * 0.76, 2.03), (x, s * 0.76, 2.17), 0.014, rail, "clean", n=6)
        b.cyl((-2.1, s * 0.76, 2.17), (0.55, s * 0.76, 2.17), 0.014, rail, "clean", n=6)
    for x in (-2.1, -1.5, -0.9, -0.3, 0.3, 0.55):
        b.cyl((x, -0.76, 2.17), (x, 0.76, 2.17), 0.012, rail, "clean", n=6)
    sack, sack2, tin = C("#d9c08a"), C("#b89c6a"), C("#3f8fb0")
    b.blob((-1.6, 0.34, 2.33), (0.38, 0.28, 0.2), sack, e=0.7)
    b.blob((-1.5, -0.32, 2.33), (0.42, 0.3, 0.21), sack2, e=0.7)
    b.blob((-0.82, 0.3, 2.3), (0.3, 0.26, 0.17), C("#c4603c"), e=0.5)
    b.box((-0.82, -0.32, 2.34), (0.56, 0.42, 0.34), tin, "clean")
    b.box((-0.82, -0.32, 2.34), (0.58, 0.05, 0.36), C("#e0b84c"), "clean")
    b.blob((-0.1, 0.0, 2.33), (0.34, 0.56, 0.17), sack, e=0.7)
    for i in range(3):
        b.tube([(-1.95 + i * 0.75, -0.76, 2.18), (-1.95 + i * 0.75, -0.3, 2.56), (-1.95 + i * 0.75, 0.3, 2.56), (-1.95 + i * 0.75, 0.76, 2.18)], 0.01, C("#6a4a2a"), n=5)
    b.build("trekker_body_m", v.body, ink=INK_V * 1.5)
    return v


def seat_rider(v, parent, key, name, hip, lean, hands, feet, y=0.0):
    """Sit a cast member on a vehicle in a held riding pose; their head still looks about and blinks."""
    p = P.Person(key, name, parent=parent, seated=True)
    p.root.location = (0, y, 0)
    v.extras.append((p, hip, lean, hands, feet, y))
    return p


def make_all():
    return {"cycle": make_cycle(), "bike": make_bike(), "scooty": make_scooty(), "car": make_car(), "jeep": make_jeep(), "trekker": make_trekker()}
