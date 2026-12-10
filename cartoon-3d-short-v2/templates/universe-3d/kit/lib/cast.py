"""Whyalaya cast. Design law: glazed/glass shell + glowing core + one floating part + bead eyes.
Every class builds under its own root empty and exposes pose(...) for animation. Characters face -Y."""
import math, random
from mathutils import Vector
from core import *


# ================================================================ Kyu, the living question
class Kyu:
    PTS = [(-0.80, 1.58), (-0.66, 2.12), (-0.08, 2.46), (0.58, 2.30), (0.90, 1.78), (0.70, 1.26), (0.26, 0.93), (0.05, 0.58), (0.02, 0.18)]
    PROF = [(0, 0.17), (0.12, 0.34), (0.30, 0.50), (0.46, 0.47), (0.64, 0.31), (0.82, 0.20), (1.0, 0.085)]
    N = 90

    def __init__(self, name='kyu', loc=(0, 0, 0), scale=1.0):
        self.root = empty(name, loc)
        self.root.scale = (scale,) * 3
        self.base_scale = scale
        self.shell = glass(name + '_shell', [(0.0, '#7A2CF5'), (0.34, '#4B55F0'), (0.62, '#12B8D8'), (1.0, '#3CF2CF')],
                           0.1, 2.7, opacity=0.66, edge=0.99, es=0.34, bump=0.06, bscale=3.0)
        lid = pbr(name + '_lid', '#12A9B4', 0.12, coat=1.0, emit='#12A9B4', es=0.32)
        v, f, _ = tube_verts(self._path(0, 0, 0), lambda s: lerp_profile(self.PROF, s), 44)
        self.body = mesh_obj(name + '_body', v, f, self.shell, self.root)
        fix_normals(self.body)
        self.face = empty(name + '_face', (0, 0, 0), self.root)
        self.eyeL = Eye(name + '_eL', 0.285, '#27F5E0', lid, self.face, (-0.17, -0.45, 2.30), tilt=-0.12, yaw=-0.10)
        self.eyeR = Eye(name + '_eR', 0.215, '#FFB627', lid, self.face, (0.41, -0.45, 2.17), tilt=0.28, yaw=0.16)
        # mouth: a lit slit
        self.mouth = torus(name + '_mouth', 0.12, 0.027, glow('kyu_mouth', '#FFE08A', 5.0), self.face, loc=(0.09, -0.57, 2.075),
                           rot=(math.pi / 2, 0, 0), arc=math.pi * 0.92, a0=math.pi * 1.04, sides=8)
        # ember: spiral turning in the belly of the curve
        self.ember = empty(name + '_ember', (0.66, 0.02, 1.62), self.root)
        sp = [(math.cos(t) * (0.035 + t * 0.021), math.sin(t * 2) * 0.02, math.sin(t) * (0.035 + t * 0.021)) for t in [i * 0.42 for i in range(30)]]
        tube(name + '_spiral', sp, [(0, 0.055), (1, 0.012)], glow('kyu_ember', '#FFB000', 7.0), self.ember, n=110, sides=8)
        sphere(name + '_heart', 0.085, glow('kyu_heart', '#FFE9A0', 11.0), self.ember, seg=20, rings=10)
        self.lamp = point(name + '_lamp', (0.45, -0.1, 1.75), '#FFB840', 14 * scale * scale, self.root, 0.15)
        # motes inside the glass
        rnd = random.Random(7)
        path = self._path(0, 0, 0)
        mote = glow('kyu_mote', '#CFFBFF', 4.0)
        self.motes = []
        for i in range(70):
            s = rnd.random() ** 0.9
            c = path[int(s * (self.N - 1))]
            r = lerp_profile(self.PROF, s) * 0.8
            o = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * r * rnd.random() ** 0.5
            self.motes.append((sphere(f'{name}_m{i}', rnd.uniform(0.006, 0.019), mote, self.root, loc=c + o, seg=8, rings=4), s, o))
        # ribbon fins
        self.fins = []
        self.finmat = glass(name + '_fin', [(0.0, '#FF2E93'), (0.55, '#B53CF5'), (1.0, '#27D9F0')], -1.5, 1.5, opacity=0.55, edge=0.98, es=0.45, axis='X')
        self.finedge = glow(name + '_finedge', '#FF4FB0', 3.0)
        for side in (-1, 1):
            v, f, ev = self._fin(side, 0, 0)
            body = mesh_obj(f'{name}_fin{side}', v, f, self.finmat, self.root)
            edge = tube(f'{name}_finE{side}', ev, [(0, 0.022), (0.8, 0.016), (1, 0.008)], self.finedge, self.root, n=60, sides=8)
            self.fins.append((side, body, edge))
        # Dot: the floating foot, hand and pointer
        self.dot = empty(name + '_dot', (0.02, 0, -0.42), self.root)
        sphere(name + '_dotcore', 0.17, glow('kyu_dotc', '#FFB21A', 3.2), self.dot)
        sphere(name + '_dotshell', 0.275, glass(name + '_dotg', [(0, '#FF8A00'), (1, '#FFE067')], -0.28, 0.28, opacity=0.2, edge=0.95, es=0.35), self.dot)
        for i, (dx, dz, rr) in enumerate([(-0.11, 0.13, 0.04), (0.12, -0.1, 0.018)]):
            sphere(f'{name}_dotc{i}', rr, glow('catch', '#FFFFFF', 5.0), self.dot, loc=(dx, -0.235, dz), seg=12, rings=6)
        self.dotlamp = point(name + '_dl', (0, -0.1, 0), '#FFA51E', 7 * scale * scale, self.dot, 0.2)
        self.pose()

    def _path(self, uncurl, sway, t):
        p = catmull([(x, 0, z) for x, z in self.PTS], self.N)
        straight = [Vector((-0.12 + 0.1 * math.sin(i / self.N * 3), 0, 3.35 - 3.2 * i / (self.N - 1))) for i in range(self.N)]
        out = []
        for i, (a, b) in enumerate(zip(p, straight)):
            s = i / (self.N - 1)
            q = a.lerp(b, uncurl) if uncurl >= 0 else a + (a - Vector((0.1, 0, 1.75))) * (uncurl * 0.35)
            q.x += sway * (s ** 1.6) * math.sin(t * 5 - s * 3) * 0.22
            out.append(q)
        return out

    def _fin(self, side, t, flap):
        n, w = 30, 5
        base = Vector((0.12, 0.05, 0.86))
        verts, edge = [], []
        for i in range(n):
            s = i / (n - 1)
            reach = 1.28 if side < 0 else 1.12
            c = base + Vector((side * reach * s,
                               0.18 * math.sin(s * 4.2 - t * 6 + side),
                               (0.34 if side < 0 else 0.18) * math.sin(s * 3.3 + side * 0.7 - t * 4) + flap * s * s - 0.25 * s))
            half = 0.17 * math.sin(math.pi * (s * 0.86 + 0.1)) * (1 - s * 0.35)
            for k in range(w):
                u = k / (w - 1) * 2 - 1
                verts.append(c + Vector((0, 0.04 * u * u, u * half + 0.05 * u * math.sin(s * 9 - t * 8))))
            edge.append(c + Vector((0, 0, half + 0.05 * math.sin(s * 9 - t * 8))))
        faces = []
        for i in range(n - 1):
            for k in range(w - 1):
                a = i * w + k
                faces.append((a, a + w, a + w + 1, a + 1))
        return verts, faces, [tuple(e) for e in edge[::3]] + [tuple(edge[-1])]

    def pose(self, t=0.0, uncurl=0.0, sway=0.0, flap=(0.0, 0.0), open_=(1.0, 1.0), look=(0.0, 0.0), squint=0.0, slant=0.0,
             wide=1.0, mouth=0.35, dot=(0.0, 0.0, 0.0), lean=0.0, squash=1.0, ember=1.0):
        path = self._path(uncurl, sway, t)
        v, _, _ = tube_verts(path, lambda s: lerp_profile(self.PROF, s), 44)
        set_verts(self.body, v)
        head = path[int(0.34 * (self.N - 1))] - self._path(0, 0, 0)[int(0.34 * (self.N - 1))]
        self.face.location = head
        self.eyeL.set(open_[0], look, squint, slant, wide)
        self.eyeR.set(open_[1], look, squint, -slant, wide)
        self.mouth.scale = (max(mouth, 0.001), max(mouth * (1 + 0.6 * (mouth > 0.8)), 0.001), max(mouth, 0.001))
        self.ember.rotation_euler = (0, -t * 3.0, 0)
        self.lamp.data.energy = 14 * ember * self.base_scale ** 2
        base = self._path(0, 0, 0)
        for o, s, off in self.motes:
            o.location = path[int(s * (self.N - 1))] + off + Vector((0, 0, 0.02 * math.sin(t * 4 + s * 40)))
        for (side, body, edge), fl in zip(self.fins, flap):
            fv, _, ev = self._fin(side, t, fl)
            shift = path[int(0.7 * (self.N - 1))] - base[int(0.7 * (self.N - 1))]
            set_verts(body, [p + shift for p in fv])
            ep = catmull([Vector(e) + shift for e in ev], 60)
            vv, _, _ = tube_verts(ep, lambda s: lerp_profile([(0, 0.022), (0.8, 0.016), (1, 0.008)], s), 8)
            set_verts(edge, vv)
        self.dot.location = Vector((0.02, 0, -0.42)) + Vector(dot)
        self.dot.rotation_euler = (0, 0, t * 2)
        s = self.base_scale
        k = max(squash, 0.2)
        self.root.scale = (s / math.sqrt(k), s / math.sqrt(k), s * k)
        self.root.rotation_euler.y = lean


# ================================================================ Barfi, a living ice cube (the cargo)
class Barfi:
    def __init__(self, name, loc=(0, 0, 0), scale=1.0, kind='gawk', seed=1, lamp=True):
        rnd = random.Random(seed)
        self.root = empty(name, loc)
        self.root.scale = (scale,) * 3
        self.kind = kind
        tint = {'gawk': ('#0F6CFF', '#2FC8FF', '#CFFAFF'), 'shiver': ('#4A2BE0', '#7C7BFF', '#E3DEFF'), 'drama': ('#008FA8', '#1FE0C0', '#D9FFF4')}[kind]
        self.mat = glass('ice_shell_' + kind, [(0, tint[0]), (0.5, tint[1]), (1, tint[2])], -0.55, 0.55,
                         opacity=0.30, edge=0.97, es=0.33, rough=0.1, bump=0.45, bscale=3.6)
        lid = pbr('ice_lid', '#8FE6FF', 0.1, coat=1.0, emit='#6BD8FF', es=0.4)
        self.size = (0.55, 0.50, 0.52)
        v, f = superellipsoid(self.size, 0.38)
        v = [p * (1 + 0.035 * noise.noise(p * 2.3 + Vector((seed, 0, 0)))) for p in v]
        self.base = v
        self.body = mesh_obj(name + '_b', v, f, self.mat, self.root, loc=(0, 0, 0.52))
        self.core = sphere(name + '_core', 0.13, glow('barfi_core', '#FF9A2E', 5.0), self.root, loc=(0.06, 0.08, 0.34), scale=(1, 1, 1.2))
        self.bubbles = [sphere(f'{name}_u{i}', rnd.uniform(0.012, 0.035), glow('bubble', '#E8FDFF', 1.8), self.root,
                               loc=(rnd.uniform(-.38, .38), rnd.uniform(-.2, .32), rnd.uniform(.12, .92)), seg=10, rings=6) for i in range(22)]
        ir = {'gawk': '#FF2E93', 'shiver': '#7A2CF5', 'drama': '#FF7A1A'}[kind]
        r = {'gawk': 0.27, 'shiver': 0.19, 'drama': 0.23}[kind]
        self.face = empty(name + '_face', (0, 0, 0), self.root)
        self.eye = Eye(name + '_eye', r, ir, lid, self.face, ({'gawk': 0.0, 'shiver': -0.1, 'drama': 0.06}[kind], -0.49, 0.64))
        self.mouth = torus(name + '_mouth', 0.085, 0.017, glow('barfi_mouth', '#FFFFFF', 3.0), self.face, loc=(0.02, -0.535, 0.30),
                           rot=(math.pi / 2, 0, 0), arc=math.pi, a0=math.pi, sides=8)
        self.feet = [sphere(f'{name}_f{s}', 0.13, self.mat, self.root, loc=(s * 0.27, -0.05, 0.02), scale=(1.1, 1.25, 0.62)) for s in (-1, 1)]
        self.crumb = rbox(name + '_crumb', (0.1, 0.1, 0.1), 0.02, glow('crumb', '#8FEAFF', 1.5), self.root, loc=(0.45, 0, 1.28))
        self.top = empty(name + '_top', (0, 0, 1.03), self.root)
        ice = glass('ice_tuft_' + kind, [(0, tint[1]), (1, '#FFFFFF')], 0.0, 0.34, opacity=0.6, edge=1.0, es=0.55)
        if kind == 'gawk':      # one curled frost antenna with a bead
            tube(name + '_ant', [(0, 0, -0.04), (-0.04, 0, 0.22), (0.07, 0, 0.38), (0.22, 0, 0.34)], [(0, 0.055), (1, 0.022)], ice, self.top, n=30, sides=10)
            sphere(name + '_antb', 0.062, glow('ant_bead', '#FF2E93', 4.0), self.top, loc=(0.24, 0, 0.32), seg=16, rings=8)
        elif kind == 'shiver':  # crystal mohawk
            for i, (x, h, tx) in enumerate([(-0.24, 0.24, -0.5), (-0.02, 0.40, -0.06), (0.22, 0.28, 0.45)]):
                tube(f'{name}_sp{i}', [(x, 0, -0.06), (x + tx * h * 0.5, 0, h * 0.5), (x + tx * h, 0, h)], [(0, 0.1), (1, 0.004)], ice, self.top, n=10, sides=6)
        else:                   # a wisp of packing straw, a souvenir of the hold
            st = pbr('straw_bit', '#FFC83D', 0.5, emit='#FFB000', es=0.35)
            rr = random.Random(seed)
            for i in range(14):
                a = rr.uniform(-1.2, 1.2); L = rr.uniform(0.22, 0.44)
                tube(f'{name}_st{i}', [(rr.uniform(-.08, .08), rr.uniform(-.08, .08), -0.03), (math.sin(a) * L * 0.5, rr.uniform(-.1, .1), L * 0.6), (math.sin(a) * L, rr.uniform(-.15, .15), math.cos(a) * L * 0.75)], [(0, 0.016), (1, 0.006)], st, self.top, n=10, sides=5)
        self.lamp = point(name + '_l', (0, -0.2, 0.45), '#55D9FF', 8 * scale * scale, self.root, 0.25) if lamp else None
        self.pose()

    def pose(self, t=0.0, squash=1.0, melt=0.0, open_=1.0, look=(0.0, 0.0), mouth=0.8, wide=1.0, shake=0.0, squint=0.0):
        sx = 1 / math.sqrt(max(squash, 0.2))
        out = []
        H = self.size[2]
        for p in self.base:
            h = (p.z + H) / (2 * H)
            spread = 1 + melt * (1.15 * (1 - h) ** 2 + 0.15)
            z = (p.z + H) * (1 - 0.82 * melt) * squash - H
            out.append(Vector((p.x * sx * spread, p.y * sx * spread, z)))
        set_verts(self.body, out)
        drop = (1 - (1 - 0.82 * melt) * squash)
        self.face.location = (0, -melt * 0.28, -0.62 * drop)
        self.core.location.z = 0.34 * (1 - drop * 0.9) + 0.02
        for fo in self.feet:
            fo.hide_render = melt > 0.5
        self.eye.set(open_, look, squint, 0.0, wide)
        self.mouth.scale = (max(mouth, .001),) * 3
        self.top.location = (0, -melt * 0.1, 1.03 - drop * 1.02)
        self.crumb.location = (0.62 * math.cos(t * 2.2), 0.62 * math.sin(t * 2.2), 1.28 * (1 - drop * 0.7) + 0.05 * math.sin(t * 5))
        self.crumb.rotation_euler = (t * 2, t * 1.4, t)
        self.body.location.x = shake * 0.025 * math.sin(t * 80)


# ================================================================ Ghanti, the bell-bodied townsfolk
GHANTI_LOOKS = {
    # body, accent, band colours, headgear, head colour, extra
    'boston_a': ('#1F4FD0', '#3E8BFF', '#FFB627', 'wool', '#FF4F5E', 'scarf'),
    'boston_b': ('#5B2BD6', '#9A6BFF', '#6FF3E0', 'wool', '#9BE32D', 'scarf'),
    'boston_c': ('#0F7C8C', '#22C3C9', '#FF7A1A', 'wool', '#FFC233', 'scarf'),
    'cal_a': ('#FF7A1A', '#FFB51E', '#C4126B', 'turban', '#E5207A', 'sash'),
    'cal_b': ('#C4126B', '#FF4FA0', '#FFD23C', 'turban', '#12B886', 'sash'),
    'cal_c': ('#0B9E5C', '#4FD67A', '#FF2E93', 'bun', '#2A1650', 'sash'),
    'brit': ('#B23A32', '#E8624A', '#FFF0D6', 'topper', '#FFF0D6', 'parasol'),
}


class Ghanti:
    def __init__(self, name, look='boston_a', loc=(0, 0, 0), scale=1.0, lamp=False, rot=0.0):
        body, accent, band, hat, hc, extra = GHANTI_LOOKS[look]
        self.root = empty(name, loc)
        self.root.scale = (scale,) * 3
        self.root.rotation_euler.z = rot
        self.bodyroot = empty(name + '_br', (0, 0, 0), self.root)
        mat = enamel('ghanti_' + look, body, accent, bands=((0.16, 0.24, band), (0.30, 0.335, band), (0.98, 1.0, band)))
        prof = [(0.0, 0.04), (0.70, 0.05), (0.78, 0.12), (0.72, 0.22), (0.60, 0.42), (0.54, 0.68), (0.545, 0.94), (0.50, 1.18), (0.38, 1.38), (0.20, 1.50), (0.0, 1.54)]
        prof2 = [(max(r, 0.001), z) for r, z in prof]
        lathe(name + '_bell', [(max(p.x, 0.001), p.y) for p in catmull([(r, z, 0) for r, z in prof2], 60)], mat, self.bodyroot)
        brass = pbr('brass', '#FFB52E', 0.22, 1.0)
        torus(name + '_rim', 0.755, 0.05, brass, self.bodyroot, loc=(0, 0, 0.12))
        # core window
        torus(name + '_port', 0.165, 0.035, brass, self.bodyroot, loc=(0, -0.575, 0.56), rot=(math.pi / 2, 0, 0))
        sphere(name + '_pane', 0.16, glow('ghanti_pane', '#3A0F36', 1.0), self.bodyroot, loc=(0, -0.53, 0.56), scale=(1, 0.28, 1))
        fl = lathe(name + '_flame', [(0.001, -0.1), (0.07, -0.06), (0.075, 0.0), (0.045, 0.06), (0.001, 0.13)], glow('ghanti_flame', '#FFA21E', 6.0), self.bodyroot, loc=(0, -0.585, 0.55), sides=24)
        fl.scale = (1, 0.45, 1)
        self.flame = fl
        lid = pbr('lid_' + look, accent, 0.15, coat=1.0, emit=accent, es=0.12)
        self.eyes = [Eye(f'{name}_e{s}', 0.145, band, lid, self.bodyroot, (s * 0.19, -0.50, 1.07), yaw=s * 0.3) for s in (-1, 1)]
        self.mouth = torus(name + '_mouth', 0.07, 0.015, glow('gh_mouth', '#FFD98A', 3.0), self.bodyroot, loc=(0, -0.575, 0.86),
                           rot=(math.pi / 2, 0, 0), arc=math.pi, a0=math.pi, sides=8)
        # floating head bead + headgear
        self.head = empty(name + '_head', (0, 0, 1.93), self.root)
        sphere(name + '_bead', 0.21, glass('bead_' + look, [(0, accent), (1, band)], -0.2, 0.2, opacity=0.5, es=0.4), self.head)
        sphere(name + '_beadc', 0.08, glow('bead_core', '#FFD27A', 5.0), self.head)
        hm = pbr('hat_' + look, hc, 0.55, sheen=0.5, emit=hc, es=0.08)
        if hat == 'wool':
            dome(name + '_cap', 0.25, 1.5, hm, self.head, loc=(0, 0, 0.07), scale=(1, 1, 1.15))
            torus(name + '_capb', 0.245, 0.055, pbr('wool_trim', '#FFF3E0', 0.8, sheen=1.0), self.head, loc=(0, 0, 0.09))
            sphere(name + '_pom', 0.085, pbr('wool_trim', '#FFF3E0', 0.8), self.head, loc=(0, 0, 0.41))
        elif hat == 'turban':
            for i, (R, r, z, tx) in enumerate([(0.17, 0.085, 0.15, 0.16), (0.145, 0.08, 0.23, -0.2), (0.10, 0.075, 0.30, 0.12)]):
                torus(f'{name}_tb{i}', R, r, hm, self.head, loc=(0, 0, z), rot=(tx, tx * 0.6, 0))
            sphere(name + '_jewel', 0.045, glow('jewel', '#6FF3E0', 4.0), self.head, loc=(0, -0.24, 0.24))
        elif hat == 'bun':
            sphere(name + '_hair', 0.23, hm, self.head, loc=(0, 0.04, 0.08), scale=(1.05, 1.0, 0.8))
            sphere(name + '_bun', 0.13, hm, self.head, loc=(0.0, 0.17, 0.2))
            for i in range(9):
                a = -1.5 + i * 0.375
                sphere(f'{name}_fl{i}', 0.036, glow('marigold', '#FFB000', 1.6), self.head, loc=(math.sin(a) * 0.2, -math.cos(a) * 0.1 + 0.03, 0.23 + 0.03 * math.cos(a * 2)))
        else:
            dm = pbr('topper_dark', '#2A1650', 0.3, coat=0.6)
            lathe(name + '_top', [(0.001, 0.46), (0.15, 0.46), (0.135, 0.17), (0.25, 0.165), (0.25, 0.13), (0.001, 0.13)], dm, self.head)
            torus(name + '_topb', 0.142, 0.02, glow('topper_band', '#FF7A5C', 1.2), self.head, loc=(0, 0, 0.215))
        # floating mitten beads (hands)
        self.hands = []
        for s in (-1, 1):
            h = empty(f'{name}_h{s}', (s * 0.92, -0.18, 0.68), self.root)
            sphere(f'{name}_hm{s}', 0.14, mat if False else pbr('mitt_' + look, band, 0.35, coat=0.7, emit=band, es=0.15), h, scale=(1, 0.85, 1.15))
            sphere(f'{name}_ht{s}', 0.062, pbr('mitt_' + look, band, 0.35), h, loc=(-s * 0.12, -0.03, 0.05), scale=(1, 1, 1.35))
            torus(f'{name}_hc{s}', 0.10, 0.038, pbr('cuff_' + look, hc, 0.6, sheen=0.6, emit=hc, es=0.1), h, loc=(0, 0, -0.15))
            self.hands.append(h)
        if extra == 'scarf':
            sm = noisy('scarf_' + look, band, '#FFF3E0', 14, 0.85, 0.8)
            torus(name + '_scarf', 0.50, 0.085, sm, self.bodyroot, loc=(0, 0, 0.80), rot=(0.08, 0, 0))
            tube(name + '_tail', [(0.27, -0.46, 0.79), (0.36, -0.68, 0.62), (0.45, -0.74, 0.38), (0.55, -0.76, 0.22)], [(0, 0.08), (0.8, 0.085), (1, 0.05)], sm, self.bodyroot, n=30, sides=12)
        elif extra == 'sash':
            sm = pbr('sash_' + look, hc, 0.4, sheen=0.8, emit=hc, es=0.18)
            torus(name + '_sash', 0.545, 0.05, sm, self.bodyroot, loc=(0, 0, 0.80), rot=(0.1, 0.48, 0), scale=(1.07, 1.05, 1))
            for i in range(7):
                a = -1.2 + i * 0.4
                sphere(f'{name}_d{i}', 0.028, glow('sequin', '#FFF1B0', 2.5), self.bodyroot, loc=(math.sin(a) * 0.74, -math.cos(a) * 0.74, 0.26))
        elif extra == 'parasol':
            h = self.hands[1]
            h.location = (0.86, -0.15, 0.95)
            tube(name + '_stick', [(0, 0, -0.1), (0, 0, 0.55), (-0.04, 0, 1.28)], [(0, 0.018), (1, 0.018)], brass, h, n=20, sides=8)
            for i in range(10):
                a0 = i / 10 * math.tau
                c = pbr('para_a', '#FFF0D6', 0.5, emit='#FFF0D6', es=0.1) if i % 2 else pbr('para_b', '#E8624A', 0.5, emit='#E8624A', es=0.12)
                v = [(-0.04, 0, 1.42)]
                for k in range(6):
                    a = a0 + k / 5 * math.tau / 10
                    v.append((-0.04 + math.cos(a) * 0.62, math.sin(a) * 0.62, 1.13 - 0.03 * math.sin(k / 5 * math.pi)))
                mesh_obj(f'{name}_pa{i}', v, [(0, k, k + 1) for k in range(1, 6)], c, h, smooth=False)
        if lamp:
            point(name + '_l', (0, -0.85, 0.55), '#FFA83A', 6 * scale * scale, self.root, 0.15)

    def pose(self, t=0.0, ring=0.0, open_=1.0, look=(0.0, 0.0), mouth=0.6, head=(0, 0, 0), hands=((0, 0, 0), (0, 0, 0)), wide=1.0):
        self.bodyroot.rotation_euler.y = ring * 0.12 * math.sin(t * 26)
        self.head.location = Vector((0, 0, 1.93)) + Vector(head) + Vector((0, 0, 0.035 * math.sin(t * 3.1)))
        for e in self.eyes:
            e.set(open_, look, 0.0, 0.0, wide)
        self.mouth.scale = (max(mouth, .001),) * 3
        for h, s, d in zip(self.hands, (-1, 1), hands):
            h.location = Vector((s * 0.92, -0.18, 0.68)) + Vector(d) + Vector((0, 0, 0.03 * math.sin(t * 4 + s)))


# ================================================================ Tudor, the Ice King (stylised stand-in)
class Tudor:
    def __init__(self, name='tudor', loc=(0, 0, 0), scale=1.0, crown=True):
        self.root = empty(name, loc)
        self.root.scale = (scale,) * 3
        pillar = glass('tudor_glass', [(0, '#4A6BFF'), (0.6, '#9FD8FF'), (1, '#F2FDFF')], 0.2, 3.1, opacity=0.5, edge=0.98, es=0.25, rough=0.16, bump=0.2, bscale=5)
        lathe(name + '_pillar', [(0.001, 0.2), (0.27, 0.22), (0.32, 1.4), (0.36, 2.0), (0.40, 2.55), (0.36, 2.92), (0.22, 3.08), (0.001, 3.12)], pillar, self.root)
        sphere(name + '_core', 0.13, glow('tudor_core', '#FFC233', 6.0), self.root, loc=(0, 0.02, 1.62), scale=(1, 1, 1.7))
        point(name + '_lamp', (0, -0.55, 1.62), '#FFC040', 10 * scale * scale, self.root, 0.2)
        velvet = noisy('velvet', '#12267E', '#2B52DC', 26, 0.62, 0.25, es=0.1)
        gold = pbr('gold', '#FFBE2E', 0.2, 1.0, emit='#7A4E00', es=0.2)
        coat = [(0.95, 0.12), (0.86, 0.18), (0.62, 0.62), (0.47, 1.15), (0.44, 1.60), (0.50, 1.95), (0.46, 2.12)]
        lathe(name + '_coat', coat, velvet, self.root, sides=72, gap=(0.0, 0.42), thick=0.045)
        for sgn in (-1, 1):
            a = sgn * 0.43
            tube(f'{name}_trim{sgn}', [(math.sin(a) * r * 1.02, -math.cos(a) * r * 1.02, z) for r, z in coat], [(0, 0.032), (1, 0.032)], gold, self.root, n=50, sides=10)
            tube(f'{name}_lapel{sgn}', [(sgn * 0.21, -0.43, 2.13), (sgn * 0.34, -0.49, 1.93), (sgn * 0.17, -0.44, 1.62)], [(0, 0.03), (0.5, 0.075), (1, 0.015)], velvet, self.root, n=24, sides=10)
        torus(name + '_hem', 0.945, 0.035, gold, self.root, loc=(0, 0, 0.13), arc=math.tau - 0.86, a0=-math.pi / 2 + 0.43)
        for i, z in enumerate((0.75, 1.02, 1.29)):
            for sgn in (-1, 1):
                r = 0.58 - i * 0.055
                a = sgn * 0.62
                sphere(f'{name}_btn{i}{sgn}', 0.047, gold, self.root, loc=(math.sin(a) * r, -math.cos(a) * r, z))
        collar = pbr('collar', '#FFF6E8', 0.4, emit='#FFF6E8', es=0.15)
        torus(name + '_cravat', 0.36, 0.062, collar, self.root, loc=(0, 0, 2.12))
        for sgn in (-1, 1):
            lathe(f'{name}_shoulder{sgn}', [(0.001, 0.13), (0.14, 0.09), (0.18, 0.0), (0.001, -0.02)], gold, self.root, loc=(sgn * 0.55, 0, 1.98), sides=24)
        lid = pbr('tudor_lid', '#BFE4FF', 0.12, coat=1.0, emit='#9FD4FF', es=0.3)
        self.eyes = [Eye(f'{name}_e{s}', 0.158, '#2F7BFF', lid, self.root, (s * 0.172, -0.36, 2.63), yaw=s * 0.33) for s in (-1, 1)]
        brow = pbr('brow', '#23358F', 0.35, coat=0.5)
        self.brows = [tube(f'{name}_brow{s}', [(s * 0.05, -0.45, 2.845), (s * 0.18, -0.465, 2.885), (s * 0.33, -0.37, 2.835)], [(0, 0.028), (0.5, 0.036), (1, 0.008)], brow, self.root, n=20, sides=8) for s in (-1, 1)]
        ice = glass('moustache', [(0, '#FFFFFF'), (1, '#BEEBFF')], 2.0, 2.45, opacity=0.8, edge=1.0, es=0.6, rough=0.1)
        for s in (-1, 1):
            tube(f'{name}_mo{s}', [(s * 0.01, -0.45, 2.405), (s * 0.17, -0.485, 2.34), (s * 0.35, -0.45, 2.33), (s * 0.46, -0.39, 2.43), (s * 0.40, -0.40, 2.50)], [(0, 0.085), (0.35, 0.07), (1, 0.012)], ice, self.root, n=40, sides=14)
        sphere(name + '_nose', 0.065, pillar, self.root, loc=(0, -0.45, 2.49), scale=(1, 1, 1.25))
        self.mouth = torus(name + '_mouth', 0.08, 0.017, glow('tudor_mouth', '#FFD36B', 3.5), self.root, loc=(0, -0.40, 2.285), rot=(math.pi / 2, 0, 0), arc=math.pi * 0.9, a0=math.pi * 1.05, sides=8)
        # floating top hat
        self.hat = empty(name + '_hat', (0, 0, 3.42), self.root)
        hm = noisy('hat_velvet', '#0C1450', '#1C2E8E', 30, 0.45, 0.15, coat=0.4, es=0.08)
        lathe(name + '_crownhat', [(0.001, 0.74), (0.33, 0.74), (0.345, 0.70), (0.275, 0.09), (0.50, 0.07), (0.52, 0.03), (0.50, 0.0), (0.001, 0.0)], hm, self.hat)
        torus(name + '_hatband', 0.292, 0.034, gold, self.hat, loc=(0, 0, 0.19))
        sphere(name + '_hatgem', 0.062, glow('hatgem', '#35F0FF', 5.0), self.hat, loc=(0, -0.33, 0.19))
        self.cubes = []
        if crown:
            cmat = glass('crown_ice', [(0, '#46D4FF'), (1, '#EFFFFF')], -0.1, 0.1, opacity=0.45, edge=0.98, es=0.7, rough=0.08)
            torus(name + '_crband', 0.30, 0.035, gold, self.hat, loc=(0, 0, 0.765))
            for i in range(7):
                a = i / 7 * math.tau
                h = (0.30 if i == 0 else 0.22)
                c = rbox(f'{name}_cr{i}', (0.13, 0.13, 0.13), 0.026, cmat, self.hat, loc=(math.sin(a) * 0.30, -math.cos(a) * 0.30, 0.87), rot=(0.2, 0.3, a))
                self.cubes.append(c)
                tube(f'{name}_pt{i}', [(math.sin(a) * 0.30, -math.cos(a) * 0.30, 0.92), (math.sin(a) * 0.36, -math.cos(a) * 0.36, 0.92 + h)], [(0, 0.055), (1, 0.004)], cmat, self.hat, n=8, sides=6)
            point(name + '_crl', (0, -0.3, 1.0), '#6FE0FF', 6 * scale * scale, self.hat, 0.2)
        self.pose()

    def pose(self, t=0.0, open_=0.82, look=(0.0, 0.0), brow=(0.0, 0.0), hat=0.0, tilt=0.06):
        for e, s in zip(self.eyes, (-1, 1)):
            e.set(open_, look)
        for b, v in zip(self.brows, brow):
            b.location.z = v
        self.hat.location = (0, 0, 3.42 + hat + 0.03 * math.sin(t * 2.4))
        self.hat.rotation_euler = (0, tilt, 0)


# ================================================================ Garmi, Heat
class Garmi:
    def __init__(self, name='garmi', loc=(0, 0, 0), scale=1.0, light=True):
        self.root = empty(name, loc)
        self.root.scale = (scale,) * 3
        ring = noisy('garmi_ring', '#E81200', '#FF9500', 2.6, 0.2, 0.5, coat=1.0, es=0.75)
        torus(name + '_ring', 1.0, 0.27, ring, self.root, rot=(math.pi / 2, 0, 0), seg=128, sides=24)
        torus(name + '_inner', 0.725, 0.04, glow('garmi_in', '#FF1F8F', 4.5), self.root, rot=(math.pi / 2, 0, 0))
        pm = glass('garmi_petal', [(0, '#E81200'), (0.5, '#FF6A00'), (1, '#FFD21A')], 1.1, 2.1, opacity=0.88, edge=1.0, es=0.6, axis='Z')
        self.petals = []
        for i in range(7):
            pv = empty(f'{name}_pr{i}', (0, 0, 0), self.root)
            pv.rotation_euler.y = i / 7 * math.tau
            L = 0.95 if i % 2 == 0 else 0.72
            tube(f'{name}_p{i}', [(-0.04, 0.03, 1.08), (0.02, 0, 1.17 + L * 0.36), (0.18, 0, 1.17 + L * 0.68), (0.46, 0, 1.17 + L * 0.9)],
                 [(0, 0.31), (0.35, 0.23), (1, 0.004)], pm, pv, n=40, sides=18)
            tube(f'{name}_q{i}', [(0.22, 0.05, 1.05), (0.38, 0.03, 1.17 + L * 0.2), (0.56, 0.03, 1.17 + L * 0.34)], [(0, 0.15), (1, 0.003)], pm, pv, n=18, sides=12)
            self.petals.append(pv)
        lid = pbr('garmi_lid', '#8A0F3A', 0.25, coat=1.0, emit='#8A0F3A', es=0.35)
        self.eyes = []
        for i, (ang, r) in enumerate([(0.0, 0.30), (2.25, 0.235), (-2.25, 0.215)]):
            p = (math.sin(ang) * 1.0, -0.27, math.cos(ang) * 1.0)
            self.eyes.append(Eye(f'{name}_e{i}', r, '#FF1F8F', lid, self.root, p, tilt=ang * 0.12))
        self.bead = empty(name + '_bead', (1.8, -0.4, -0.9), self.root)
        sphere(name + '_lava', 0.2, noisy('lava', '#B00020', '#FFB000', 7, 0.2, 0.9, es=1.4), self.bead)
        if light:
            point(name + '_l', (0, -0.9, 0), '#FF7A1A', 120 * scale * scale, self.root, 0.9)
        self.pose()

    def pose(self, t=0.0, open_=(0.55, 0.45, 0.5), look=(0.0, 0.0), flare=0.0):
        for e, o in zip(self.eyes, open_):
            e.set(o, look, 0.25, 0.0)
        for i, p in enumerate(self.petals):
            p.rotation_euler.y = i / 7 * math.tau + t * 0.35 + 0.05 * math.sin(t * 6 + i * 2)
            p.scale.z = 1 + flare * 0.25 + 0.03 * math.sin(t * 9 + i)
        self.bead.location = (1.95 * math.cos(t * 1.7 - 0.5), -0.45, 1.95 * math.sin(t * 1.7 - 0.5))
