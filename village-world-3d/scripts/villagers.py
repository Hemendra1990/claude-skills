"""Who is in the village and what they are doing. Each actor is a Person with a place and an action."""
import math

from mathutils import Quaternion

import kit
import people as P
from kit import C, MB


class Actor:
    def __init__(self, person, pose, where, moving):
        self.person, self.pose, self.where, self.moving = person, pose, where, moving


def tool_pot(b):
    with b.at((0, 0, 0), (math.pi / 2, 0, 0)):
        b.lathe([(0, 0), (0.1, 0.0), (0.17, 0.09), (0.19, 0.16), (0.12, 0.27), (0.07, 0.3), (0.1, 0.34), (0, 0.34)], C("#D9A23A"), "clean", n=18)


def tool_basket(b):
    with b.at((0, 0, 0), (math.pi / 2, 0, 0)):
        b.lathe([(0, 0), (0.17, 0.0), (0.3, 0.16), (0.3, 0.2), (0.26, 0.2), (0, 0.14)], C("#B98A4A"), n=16)
    for k in range(9):
        a = k * 0.7
        b.blob((0.13 * math.cos(a), 0.13 * math.sin(a), 0.2), 0.08, C(("#E04A3A", "#7DB544", "#F2A52A")[k % 3]), nu=8, nv=6)


def tool_stick(b):
    b.tube([(0, 0, 0.08), (0.02, 0, -0.5), (0, 0, -1.05)], [0.02, 0.02, 0.017], C("#7A4E2D"), n=6)
    b.tube([(0, 0, 0.08), (0.1, 0, 0.12)], 0.02, C("#7A4E2D"), n=6)


def tool_hoe(b):
    b.tube([(0, 0, 0.1), (0, 0, -1.3)], 0.022, C("#8A6238"), n=6)
    b.box((0.09, 0, -1.32), (0.26, 0.14, 0.03), C("#6C7178"), "clean", smooth=False)


def tool_broom(b):
    b.tube([(0, 0, 0.08), (0, 0, -0.62)], 0.022, C("#C0A25E"), n=6)
    for k in range(13):
        a = (k - 6) * 0.06
        b.cyl((0, a * 0.12, -0.6), (0.02, a, -1.0), 0.01, C("#B79B4F"), n=3)


def tool_kettle(b):
    with b.at((0, 0, -0.07), (math.pi / 2, 0, 0)):
        b.lathe([(0, 0), (0.12, 0.0), (0.14, 0.11), (0.06, 0.2), (0, 0.21)], C("#B7BCC4"), "clean", n=14)
    b.cyl((0.14, 0, -0.02), (0.28, 0, 0.1), 0.02, C("#B7BCC4"), "clean", n=5)


def tool_glass(b):
    with b.at((0, 0, -0.04), (math.pi / 2, 0, 0)):
        b.lathe([(0, 0), (0.035, 0.0), (0.045, 0.1), (0, 0.1)], C("#F3E2C2"), "clean", n=10)


def tool_sack(b):
    b.blob((0, 0, 0), (0.34, 0.2, 0.2), C("#D9C08A"), e=0.7, nu=14, nv=9)


def tool_cart(b):
    wood, h = C("#9C6B3D"), 0.72
    b.box((1.12, 0, h), (1.2, 0.84, 0.06), wood)
    for sy in (-1, 1):
        b.box((1.12, sy * 0.42, h + 0.12), (1.2, 0.04, 0.2), wood)
        with b.at((1.0, sy * 0.46, 0.32)):
            b.torus((0, 0, 0), 0.3, 0.03, C("#37343C"), nu=20, nv=5)
            for k in range(6):
                b.cyl((0, 0, 0), (0.3 * math.cos(k * 1.05), 0, 0.3 * math.sin(k * 1.05)), 0.012, C("#6A4726"), n=3)
        b.cyl((0.52, sy * 0.36, h), (0.3, sy * 0.3, h + 0.28), 0.02, wood, n=5)
    for k in range(26):
        a, r = k * 2.4, 0.09 * math.sqrt(k)
        b.blob((1.12 + r * math.cos(a) * 1.4, r * math.sin(a) * 0.86, h + 0.2 + 0.05 * (k % 3)), 0.1, C(("#E04A3A", "#F2A52A", "#7DB544", "#E8D44A")[k % 4]), nu=8, nv=6)


class Cast:
    def __init__(self, world):
        self.w, self.road, self.out, self.n = world, world.road, [], 0

    def person(self, key, talk=False, seated=False):
        self.n += 1
        return P.Person(key, f"v{self.n}_{key}", talk=talk, seated=seated)

    def _carry(self, p, carry, pose):
        """Put the carried object on the figure, and return pose wrapped to steer any held tool."""
        r = p.s["head"]
        top = r * (1.0 if p.s["hair"][0] != "hood" else 1.28)
        if carry == "pot":
            p.add_tool("pot", tool_pot, p.head, (0, 0, top + 0.04))
        elif carry == "head":
            p.add_tool("basket", tool_basket, p.head, (0, 0, top + 0.03))
        elif carry == "sack":
            p.add_tool("sack", tool_sack, p.torso, (0.0, p.sw * 0.78, p.torso_len + 0.2))
        elif carry == "cart":
            p.add_tool("cart", tool_cart, p.root)
        elif carry == "stick":
            p.add_tool("lathi", tool_stick, animated=True)
            def steered(t):
                q = pose(t)
                q["tool"] = (q["hr"], Quaternion((0, 1, 0), -q["lean"]))
                return q
            return steered
        return pose

    def walker(self, key, s0, side, d, v, carry=None, ph=0.0, way=1):
        p = self.person(key)
        road, h = self.road, self.w.h
        period = (0.74 if p.s["child"] else 1.05) * (1.15 if carry == "stick" else 1.0)
        def where(t):
            s = s0 + way * v * t
            c, tg, nr, _ = road.at(s)
            xy = c + nr * side * d
            yaw = math.atan2(tg[1], tg[0]) + (0.0 if way > 0 else math.pi)
            return float(xy[0]), float(xy[1]), yaw
        pose = self._carry(p, carry, lambda t: P.walk(p, t, v, period, ph, carry))
        self.out.append(Actor(p, pose, where, True))

    def still(self, key, x, y, yaw, fn, tool=None, talk=False, seated=False):
        p = self.person(key, talk, seated)
        if tool:
            p.add_tool("tool", tool, animated=True)
        self.out.append(Actor(p, lambda t: fn(p, t), lambda t: (x, y, yaw), False))
        return p

    def round(self, key, x, y, r, w, ph):
        p = self.person(key)
        def where(t):
            a = w * t + ph
            return x + r * math.cos(a), y + r * math.sin(a), a + math.pi / 2
        self.out.append(Actor(p, lambda t: P.run(p, t, abs(w) * r, ph=ph), where, True))

    def road_spot(self, s, side, d):
        c, tg, nr, _ = self.road.at(s)
        xy = c + nr * side * d
        back = -nr * side
        return float(xy[0]), float(xy[1]), math.atan2(back[1], back[0])

    def clear_spot(self, s, side, d, r=1.0):
        x, y, yaw = self.road_spot(s, side, d)
        return (x, y, yaw) if self.w.clear(x, y, r) and not self.w.in_field(x, y) else None


def charpai(world, x, y, yaw):
    b = MB()
    wood = C("#7A4E2D")
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.cyl((sx * 0.92, sy * 0.46, 0), (sx * 0.92, sy * 0.46, 0.5), 0.05, wood, n=6, smooth=False)
    for sy in (-1, 1):
        b.cyl((-0.98, sy * 0.46, 0.47), (0.98, sy * 0.46, 0.47), 0.04, wood, n=6)
    for sx in (-1, 1):
        b.cyl((sx * 0.92, -0.5, 0.47), (sx * 0.92, 0.5, 0.47), 0.04, wood, n=6)
    b.box((0, 0, 0.47), (1.84, 0.92, 0.025), C("#E0CB98"), smooth=False)
    for k in range(10):
        b.box((-0.84 + k * 0.187, 0, 0.485), (0.04, 0.92, 0.006), C("#C9AE76"), smooth=False)
    o = b.build(f"charpai{len(world.occ)}", ink=0.016)
    o.location = (x, y, world.h(x, y))
    o.rotation_euler = (0, 0, yaw)


def populate(world):
    c = Cast(world)
    road, zones = world.road, world.zones
    L = road.L
    va, vb = zones["village"]
    vm = (va + vb) / 2
    # --- on the village street
    for key, s0, side, d, v, carry, way in (("meera", va + 16, 1, 4.5, 0.95, "pot", 1), ("sunita", va + 30, -1, 4.6, 0.92, "pot", 1), ("radha", va + 44, 1, 4.3, 0.9, "pot", -1),
                                            ("shyam", vb - 6, -1, 4.4, 1.15, None, -1), ("dada", vb - 20, 1, 4.7, 0.62, "stick", -1), ("vendor", va + 8, -1, 4.2, 0.85, "cart", 1),
                                            ("milkman", vb - 12, -1, 4.8, 1.1, "head", -1), ("farmer2", va + 40, 1, 4.6, 1.05, "sack", 1), ("ramesh", vb - 30, 1, 4.2, 1.12, None, -1)):
        c.walker(key, s0, side, d, v, carry, ph=len(c.out) * 0.37, way=way)
    # people lining the street to see the convoy
    crowd = [("golu", 1, 7.2, "jump"), ("munni", -1, 7.0, "jump"), ("tinku", 1, 7.5, "both"), ("gudiya", -1, 7.4, "jump"), ("chhotu", -1, 7.1, "both"), ("kali", 1, 7.6, "wave"), ("shyam", -1, 7.3, "wave"),
             ("farmer", 1, 7.8, "hips"), ("dadi", -1, 8.0, "wave"), ("hari", 1, 7.4, "wave"), ("sunita", -1, 7.8, "talk"), ("meera", 1, 8.2, "talk"), ("milkman", -1, 7.6, "hips")]
    for i, (key, side, d, act) in enumerate(crowd):
        for k in range(10):
            s = vm - 26 + i * 5.4 + k * 0.9
            spot = c.clear_spot(s, side, d)
            if spot:
                x, y, yaw = spot
                fn = {"jump": lambda p, t, ph=i: P.wave(p, t, ph * 1.3, True, True), "both": lambda p, t, ph=i: P.wave(p, t, ph * 1.3, True), "wave": lambda p, t, ph=i: P.wave(p, t, ph * 1.3),
                      "hips": lambda p, t, ph=i: P.hips_on_hands(p, t, ph * 1.3), "talk": lambda p, t, ph=i: P.talk(p, t, ph * 1.3)}[act]
                c.still(key, x, y, yaw, fn, talk=act == "talk")
                world.occ.append((x, y, 0.8))
                break
    # the banyan platform where the old men sit
    if world.banyan:
        bx, by, _yaw = world.banyan
        s = int(np.hypot_idx(road, bx, by))
        c0, tg, nr, _ = road.at(s * road.ds)
        to_road = math.atan2(c0[1] - by, c0[0] - bx)
        for a, key, chat in ((-0.8, "elder", True), (-0.26, "hari", True), (0.28, "dada", True), (0.84, "shopkeeper", False)):
            ang = to_road + a
            rr = 3.45
            x, y = bx + rr * math.cos(ang), by + rr * math.sin(ang)
            c.still(key, x, y, ang, lambda p, t, ph=a: P.sit(p, t, 0.56, ph * 2, chat=True), talk=chat, seated=True)
    # tea stalls
    for x, y, yaw in world.stalls:
        def local(lx, ly):
            return x + lx * math.cos(yaw) - ly * math.sin(yaw), y + lx * math.sin(yaw) + ly * math.cos(yaw)
        face = yaw - math.pi / 2
        ox, oy = local(0, 0.85)
        def kettle_pose(p, t):
            q = P.pour(p, t, 0.0)
            q["tool"] = (q["hr"], Quaternion((0, 1, 0), q["hr"][2] * 0.5))
            return q
        c.still("shopkeeper", ox, oy, face, kettle_pose, tool=tool_kettle)
        for lx, key in ((-0.85, "farmer"), (0.75, "birju")):
            bx2, by2 = local(lx, -2.0)
            def cup(p, t, ph=lx):
                q = P.sit(p, t, 0.45, ph, drink=True)
                q["tool"] = (q["hr"], Quaternion((1, 0, 0), 0.0))
                return q
            c.still(key, bx2, by2, face, cup, tool=tool_glass, seated=True)
    # charpais in front of houses
    placed = 0
    for tries in range(40):
        s = world.rng.uniform(va + 8, vb - 8)
        side = world.rng.choice((1, -1))
        spot = c.clear_spot(s, side, 9.6, 1.8)
        if not spot or placed >= 3:
            continue
        x, y, yaw = spot
        tg = road.at(s)[1]
        charpai(world, x, y, math.atan2(tg[1], tg[0]))
        world.occ.append((x, y, 1.8))
        for off, key, ph in ((-0.55, ("dadi", "elder", "kali")[placed], 1.2), (0.55, ("sunita", "hari", "meera")[placed], 2.2)):
            c.still(key, x + tg[0] * off, y + tg[1] * off, yaw, lambda p, t, ph=ph: P.sit(p, t, 0.48, ph, chat=True), talk=True, seated=True)
        placed += 1
    # sweeping and children chasing each other in the yards
    for k, (key, tool, fn) in enumerate((("kali", tool_broom, _sweep), ("dadi", tool_broom, _sweep))):
        for tries in range(30):
            spot = c.clear_spot(world.rng.uniform(va + 4, vb - 4), world.rng.choice((1, -1)), 10.5 + 2 * k, 1.2)
            if spot:
                c.still(key, spot[0], spot[1], spot[2] + 1.0, fn, tool=tool)
                break
    for key, ph in (("chhotu", 0.0), ("golu", 2.1), ("munni", 4.2)):
        spot = None
        for tries in range(30):
            spot = c.clear_spot(vm + world.rng.uniform(-30, 30), world.rng.choice((1, -1)), world.rng.uniform(16, 22), 4.0)
            if spot:
                break
        if spot:
            c.round(key, spot[0], spot[1], 3.0, 0.75 if ph < 3 else -0.75, ph)
    # hamlet life
    ha, hb = zones["hamlet"]
    hm = (ha + hb) / 2
    for key, off, side, d, v, carry, way in (("radha", -14, 1, 4.4, 0.9, "pot", 1), ("farmer", 12, -1, 4.6, 1.05, "sack", -1), ("dada", -6, -1, 4.8, 0.6, "stick", 1), ("kali", 16, 1, 4.6, 0.9, "head", -1)):
        c.walker(key, hm + off, side, d, v, carry, ph=len(c.out) * 0.37, way=way)
    for key, off in (("golu", -8), ("gudiya", 6), ("tinku", 18)):
        spot = c.clear_spot(hm + off, 1 if off % 2 else -1, 9.0, 0.9)
        if spot:
            c.still(key, spot[0], spot[1], spot[2], lambda p, t, ph=off: P.wave(p, t, ph, True, True))
    # farm work in the mustard, on the side the sun-side camera looks across
    ma, mb = zones["mustard"]
    for i, (key, fn, tool) in enumerate((("farmer", _hoe, tool_hoe), ("meera", _harvest, None), ("farmer2", _hoe, tool_hoe), ("sunita", _harvest, None), ("kali", _harvest, None))):
        placed2 = False
        for tries in range(160):
            s = ma + (mb - ma) * (0.2 + 0.14 * i) + world.rng.uniform(-14, 14)
            sun = world.sun_side(s)
            p0, tg, nr, _k = road.at(s)
            d = world.rng.uniform(24.0, 46.0)
            xy = p0 - sun * d
            x, y = float(xy[0]), float(xy[1])
            if world.in_field(x, y):
                c.still(key, x, y, math.atan2(sun[1], sun[0]) + world.rng.uniform(-0.5, 0.5), fn, tool=tool)
                placed2 = True
                break
        if not placed2:
            print("no field spot for", key)
    # washing at the pond's road-side bank, facing the water
    px, py = world.pond
    sd = world.side_pond
    for i, key in enumerate(("sunita", "meera", "kali")):
        dx = (i - 1) * 3.2
        x = float(px - sd[0] * (world.pond_r[1] * 1.0) - sd[1] * dx)
        y = float(py - sd[1] * (world.pond_r[1] * 1.0) + sd[0] * dx)
        c.still(key, x, y, math.atan2(sd[1], sd[0]), lambda p, t, ph=i: P.squat_wash(p, t, ph * 1.7))
    # a few passers-by on the open road
    c.walker("elder", 0.86 * L + 14, 1, 4.6, 1.0, None, ph=0.2, way=-1)
    c.walker("shyam", 0.48 * L, -1, 4.4, 1.1, None, ph=0.6, way=1)
    c.walker("milkman", 0.46 * L, 1, 4.6, 1.05, "head", ph=0.1, way=-1)
    return c.out


def _hoe(p, t):
    q = P.hoe(p, t, 0.3)
    return q


def _harvest(p, t):
    return P.harvest(p, t, 0.6)


def _sweep(p, t):
    return P.sweep(p, t, 0.4)


class np:
    """Nearest road sample to a point."""
    @staticmethod
    def hypot_idx(road, x, y):
        import numpy
        return int(numpy.argmin(numpy.hypot(road.P[:, 0] - x, road.P[:, 1] - y)))
