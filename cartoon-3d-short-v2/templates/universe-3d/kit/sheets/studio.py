"""Character sheet renders. blender -b --factory-startup -P studio.py -- OUTDIR what[,what] [--pct 50]"""
import bpy, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../lib')
from core import *
from cast import *
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; WHAT = argv[1].split(',')
PCT = int(argv[argv.index('--pct') + 1]) if '--pct' in argv else 100
os.makedirs(OUT, exist_ok=True)

def stage(w, h, floor_z=0.0, tint=('#08041C', '#2A0F6B', '#6B1FA8', '#0E4A8A')):
    reset()
    setup_render(w, h, samples=64, bloom=0.5, threshold=1.3)
    bpy.context.scene.render.resolution_percentage = PCT
    sky([(0.0, tint[0]), (0.28, tint[1]), (0.5, tint[2]), (0.75, tint[3]), (1.0, tint[0])], 0.75)
    fl = pbr('floor', '#140A38', 0.48, spec=0.25)
    mesh_obj('floor', [(-40, -20, floor_z), (40, -20, floor_z), (40, 30, floor_z), (-40, 30, floor_z)], [(0, 1, 2, 3)], fl, smooth=False)

def lights(c, d=1.0):
    cx, cy, cz = c
    area('key', (cx - 4 * d, cy - 5 * d, cz + 3.5 * d), c, '#FFE2B8', 260 * d * d, 2.5 * d)
    area('rimC', (cx + 3.5 * d, cy + 2.5 * d, cz + 1.5 * d), c, '#27E8FF', 420 * d * d, 1.2 * d)
    area('rimM', (cx - 3.5 * d, cy + 2.8 * d, cz + 0.4 * d), c, '#FF2E93', 320 * d * d, 1.2 * d)
    area('fill', (cx + 4 * d, cy - 4 * d, cz - 0.5 * d), c, '#7A6BFF', 70 * d * d, 4 * d)

def bokeh(n=70, seed=3, c=(0, 6, 2)):
    rnd = random.Random(seed)
    cols = ['#27E8FF', '#FF2E93', '#FFC233', '#9BE32D', '#7A5CFF']
    for i in range(n):
        sphere(f'bk{i}', rnd.uniform(0.015, 0.06), glow('bk' + cols[i % 5], cols[i % 5], 3.0),
               loc=(c[0] + rnd.uniform(-7, 7), c[1] + rnd.uniform(-2, 5), c[2] + rnd.uniform(-3, 6)), seg=10, rings=6)

import random

def shot(name, build, w=1080, h=1350, cam=(0, -11, 1.5), tgt=(0, 0, 1.4), lens=70, d=1.0, floor=0.0, fstop=0.5):
    t = time.time()
    stage(w, h, floor)
    build()
    lights(tgt, d)
    bokeh(c=(tgt[0], 7, tgt[2]))
    camera(cam, tgt, lens, dof=(Vector(tgt) - Vector(cam)).length - 0.3, fstop=fstop)
    render(f'{OUT}/{name}.png')
    print(f'RENDER {name} {time.time() - t:.1f}s', flush=True)

def kyu(rz=0.0, **kw):
    def b():
        k = Kyu(loc=(0, 0, 0.85)); k.root.rotation_euler.z = rz; k.pose(**kw)
    return b

KC = dict(cam=(0, -11.5, 2.35), tgt=(0, 0, 2.1), lens=95)
EXPR = {
    'curious': dict(t=0.4, look=(0.5, 0.2), open_=(1.0, 0.72), slant=0.12, mouth=0.4, lean=0.14, flap=(0.15, -0.1)),
    'amazed': dict(t=1.1, uncurl=0.28, wide=1.16, open_=(1.0, 1.0), mouth=1.15, dot=(0, 0, -0.18), flap=(0.45, 0.4)),
    'afraid': dict(t=2.0, uncurl=-0.3, open_=(0.95, 0.95), look=(-0.7, -0.2), slant=-0.3, mouth=0.7, lean=-0.18, flap=(-0.5, -0.4)),
    'smug': dict(t=0.2, open_=(0.64, 0.58), look=(0.3, 0.1), squint=0.36, slant=0.22, mouth=0.85, lean=-0.08),
}
for what in WHAT:
    if what == 'kyu_hero':
        shot('kyu_hero', kyu(rz=0.12, t=0.6, look=(0.05, 0.0), flap=(0.15, 0.05), mouth=0.55), **KC)
    elif what == 'kyu_turn':
        for n, rz in (('front', 0.0), ('three', -0.62), ('side', -1.45), ('back', math.pi)):
            shot('kyu_' + n, kyu(rz=rz, t=0.3), w=720, h=1100, cam=(0, -12, 2.3), tgt=(0, 0, 2.05), lens=88)
    elif what == 'kyu_expr':
        for n, e in EXPR.items():
            shot('expr_' + n, kyu(**e), w=720, h=900, cam=(0, -10, 2.9), tgt=(0.02, 0, 2.55), lens=100)
    elif what == 'barfi':
        def b():
            a = Barfi('b1', (-1.55, 0.1, 0), 1.0, 'shiver', 3); a.pose(t=0.7, squash=0.96, open_=0.85, look=(0.7, 0.0), mouth=0.45, squint=0.1)
            c = Barfi('b2', (0.0, -0.25, 0), 1.28, 'gawk', 1); c.pose(t=1.6, squash=1.04, look=(0, 0.15), mouth=1.1, wide=1.05)
            m = Barfi('b3', (1.78, 0.1, 0), 1.0, 'drama', 8); m.pose(t=2.4, melt=0.74, open_=0.92, look=(-0.3, 0.3), mouth=0.8)
        shot('cast_barfi', b, w=1350, h=1000, cam=(0, -9.5, 2.0), tgt=(0.05, 0, 0.75), lens=85, d=0.8)
    elif what == 'ghanti':
        def b():
            a = Ghanti('g1', 'boston_a', (-2.15, 0.1, 0.02), 1.0, True, rot=0.2); a.pose(t=0.5, look=(0.3, 0))
            c = Ghanti('g2', 'cal_a', (0.0, -0.3, 0.02), 1.05, True); c.pose(t=1.4, mouth=1.0, wide=1.08, hands=((-0.05, -0.1, 0.35), (0.05, -0.1, 0.1)))
            e = Ghanti('g3', 'brit', (2.15, 0.1, 0.02), 1.0, True, rot=-0.2); e.pose(t=2.2, open_=0.7, look=(-0.4, 0.1), mouth=0.45)
            f = Ghanti('g4', 'boston_b', (-1.15, 1.9, 0.02), 0.82, True, rot=0.1); f.pose(t=3.1)
            g = Ghanti('g5', 'cal_c', (1.25, 1.9, 0.02), 0.84, True, rot=-0.1); g.pose(t=4.0, mouth=0.9)
        shot('cast_ghanti', b, w=1500, h=1000, cam=(0, -11.5, 2.5), tgt=(0, 0.2, 1.15), lens=80, d=1.0)
    elif what == 'tudor':
        def b():
            k = Tudor(loc=(0, 0, 0)); k.root.rotation_euler.z = 0.16; k.pose(t=0.8, brow=(0.0, 0.07), look=(0.1, 0.0))
        shot('cast_tudor', b, w=900, h=1350, cam=(0, -13.5, 1.9), tgt=(0, 0, 2.28), lens=85, d=1.1)
    elif what == 'garmi':
        def b():
            g = Garmi(loc=(0, 0, 2.5)); g.pose(t=0.5, open_=(0.78, 0.55, 0.68), look=(0.1, -0.2))
        shot('cast_garmi', b, w=1200, h=1200, cam=(0, -13, 2.6), tgt=(0, 0, 2.5), lens=80, d=1.1, floor=-0.4)
    elif what == 'lineup':
        def b():
            t = Tudor(loc=(-2.9, 0.6, 0), scale=0.98); t.pose(t=0.2)
            k = Kyu(loc=(0.0, -0.2, 0.72), scale=0.92); k.pose(t=0.6, flap=(0.15, 0.0), mouth=0.8)
            g = Ghanti('g2', 'cal_a', (2.35, 0.4, 0.02), 0.92, True, rot=-0.22); g.pose(t=1.0)
            g2 = Ghanti('g1', 'boston_a', (-1.55, 1.5, 0.02), 0.88, True, rot=0.2); g2.pose(t=2.0)
            Barfi('b1', (1.05, -1.5, 0), 0.62, 'gawk', 1).pose(t=1.0, mouth=1.0, look=(-0.5, 0.6))
            Barfi('b2', (-1.15, -1.35, 0), 0.52, 'shiver', 3).pose(t=0.2, look=(0.6, 0.5), open_=0.8)
            Barfi('b3', (2.45, -1.25, 0), 0.50, 'drama', 8).pose(t=2.0, melt=0.8)
            gm = Garmi(loc=(2.75, 4.2, 4.55), scale=0.7, light=False); gm.pose(t=0.3)
        shot('cast_lineup', b, w=1920, h=1280, cam=(0, -15.5, 3.2), tgt=(0, 0.3, 2.05), lens=84, d=1.35, fstop=0.8)

if 'silhouette' in WHAT:
    reset(); setup_render(1920, 760, samples=24, bloom=0.0, threshold=50)
    sky([(0.0, '#FFFFFF'), (1.0, '#FFFFFF')], 1.15)
    Kyu(loc=(-4.6, 0, 0.85), scale=0.95).pose(t=0.6, flap=(0.15, 0.05))
    Barfi('b1', (-2.35, 0, 0.0), 1.05, 'gawk', 1, lamp=False)
    Barfi('b2', (-0.85, 0, 0.0), 0.95, 'shiver', 3, lamp=False)
    Ghanti('g', 'boston_a', (1.05, 0, 0.0), 0.9, False).pose(t=0.3)
    Tudor(loc=(3.15, 0, 0), scale=0.78)
    Garmi(loc=(5.65, 0, 1.75), scale=0.68, light=False)
    black = glow('sil', '#000000', 1.0)
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            ob.data.materials.clear(); ob.data.materials.append(black)
        elif ob.type == 'LIGHT':
            ob.hide_render = True
    c = camera((0.35, -20, 1.75), (0.35, 0, 1.75), 50)
    c.data.type = 'ORTHO'; c.data.sensor_fit = 'HORIZONTAL'; c.data.ortho_scale = 14.4
    render(f'{OUT}/silhouette.png'); print('RENDER silhouette', flush=True)
