"""Cast sheets of this episode's creatures, for the owner's approval before animation.
blender -b --factory-startup -P episodes/<slug>/cast_sheet.py -- OUTDIR [--pct 100]
Add every creature of the episode to SHEET. Writes OUTDIR/<name>.png (1080x1920 hero view of each) and
OUTDIR/silhouette.png (all of them side by side in flat black: each must be recognisable).
Frame 0 for the same approval comes from the hero world through stills.sh, not from here."""
import bpy, sys, os, math, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../lib')
from mathutils import Vector
from core import *
from cast import *


def kyu():
    k = Kyu(loc=(0, 0, 0.85)); k.pose(t=0.6, flap=(0.15, 0.05), mouth=0.6)


# name -> builder that creates and poses ONE creature at the origin, standing on z = 0, facing -Y
SHEET = {'kyu': kyu}

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--pct', type=int, default=100)
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
os.makedirs(A.out, exist_ok=True)


def build(fn):
    """Run a builder; return its new top-level objects and the bounding box of its visible meshes."""
    before = set(bpy.data.objects)
    fn()
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' and not o.hide_render for c in o.bound_box]
    assert pts, 'builder made nothing visible'
    lo = Vector((min(p[k] for p in pts) for k in range(3))); hi = Vector((max(p[k] for p in pts) for k in range(3)))
    return [o for o in new if o.parent is None], lo, hi


for name, fn in SHEET.items():
    reset(); setup_render(1080, 1920, samples=48, bloom=0.5, threshold=1.3)
    bpy.context.scene.render.resolution_percentage = A.pct
    sky([(0.0, '#08041C'), (0.28, '#2A0F6B'), (0.5, '#6B1FA8'), (0.75, '#0E4A8A'), (1.0, '#08041C')], 0.75)
    _, lo, hi = build(fn)
    mid, ext = (lo + hi) / 2, hi - lo
    lens = 85
    tall = max(ext.z, ext.x * 1920 / 1080) * 1.35
    dist = tall / 2 * lens / 18.0 + ext.y / 2
    mesh_obj('floor', [(-40, -20, 0), (40, -20, 0), (40, 30, 0), (-40, 30, 0)], [(0, 1, 2, 3)], pbr('floor', '#140A38', 0.48, spec=0.25), smooth=False)
    d = max(tall / 5.0, 0.7)
    area('key', (mid.x - 4 * d, mid.y - 5 * d, mid.z + 3.5 * d), mid, '#FFE2B8', 260 * d * d, 2.5 * d)
    area('rimC', (mid.x + 3.5 * d, mid.y + 2.5 * d, mid.z + 1.5 * d), mid, '#27E8FF', 420 * d * d, 1.2 * d)
    area('rimM', (mid.x - 3.5 * d, mid.y + 2.8 * d, mid.z + 0.4 * d), mid, '#FF2E93', 320 * d * d, 1.2 * d)
    area('fill', (mid.x + 4 * d, mid.y - 4 * d, mid.z - 0.5 * d), mid, '#7A6BFF', 70 * d * d, 4 * d)
    camera((mid.x, mid.y - dist, mid.z + tall * 0.06), mid, lens)
    render(f'{A.out}/{name}.png'); print('RENDER', name, flush=True)

reset(); setup_render(1920, 1080, samples=16, bloom=0.0, threshold=50)
bpy.context.scene.render.resolution_percentage = A.pct
sky([(0.0, '#FFFFFF'), (1.0, '#FFFFFF')], 1.15)
x, top = 0.0, 0.0
for fn in SHEET.values():
    roots, lo, hi = build(fn)
    for o in roots:
        o.location.x += x - lo.x
    x += (hi.x - lo.x) * 1.15; top = max(top, hi.z)
black = glow('sil', '#000000', 1.0)
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        ob.data.materials.clear(); ob.data.materials.append(black)
    elif ob.type == 'LIGHT':
        ob.hide_render = True
c = camera((x / 2, -30, top / 2), (x / 2, 0, top / 2), 50)
c.data.type = 'ORTHO'; c.data.sensor_fit = 'HORIZONTAL'; c.data.ortho_scale = max(x, top * 1920 / 1080) * 1.12
render(f'{A.out}/silhouette.png'); print('RENDER silhouette', flush=True)
print('DONE cast sheets', A.out)
