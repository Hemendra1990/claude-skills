"""Render one world.
blender -b --factory-startup -P episodes/<slug>/render.py -- WORLD OUTDIR [--pct 50] [--samples 32] [--step 1] [--times 8.1,9.3] [--skip-existing]
Writes OUTDIR/WORLD/f00000.png (named by GLOBAL frame). A world module lives in episodes/<slug>/worlds/<WORLD>.py:

    RENDER = dict(bloom=0.5, threshold=1.25, exposure=0.0)
    class World:
        def __init__(self): ...build the set...
        def frame(self, t):  ...place everything and call self.shoot(...) / camera(...) for world time t (seconds)...
"""
import bpy, os, sys, time, argparse, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, HERE + '/worlds', HERE + '/../../lib'):
    sys.path.insert(0, p)
from core import reset, setup_render, render
import timeline

ap = argparse.ArgumentParser()
ap.add_argument('world'); ap.add_argument('out')
ap.add_argument('--pct', type=int, default=50); ap.add_argument('--samples', type=int, default=32)
ap.add_argument('--step', type=int, default=1); ap.add_argument('--times', default='')
ap.add_argument('--skip-existing', action='store_true')
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])

mod = importlib.import_module(A.world)
t0 = time.time()
reset()
setup_render(1080, 1920, samples=A.samples, **getattr(mod, 'RENDER', {}))
bpy.context.scene.render.resolution_percentage = A.pct
bpy.context.scene.render.use_persistent_data = True
w = mod.World()
print(f'BUILD {A.world} {time.time() - t0:.1f}s', flush=True)

if A.times:
    todo = []
    for s in A.times.split(','):
        g = int(round(float(s) * timeline.FPS))
        local = [lt for gf, lt in timeline.frames_for(A.world) if gf == g]
        todo.append((g, local[0] if local else g / timeline.FPS))
else:
    todo = timeline.frames_for(A.world)[::A.step]

os.makedirs(f'{A.out}/{A.world}', exist_ok=True)
for n, (g, lt) in enumerate(todo):
    p = f'{A.out}/{A.world}/f{g:05d}.png'
    if A.skip_existing and os.path.exists(p):
        continue
    t1 = time.time()
    w.frame(lt)
    render(p)
    print(f'FRAME {A.world} {n + 1}/{len(todo)} g={g} t={lt:.2f} {time.time() - t1:.1f}s', flush=True)
print(f'DONE {A.world} {len(todo)} frames {time.time() - t0:.0f}s', flush=True)
