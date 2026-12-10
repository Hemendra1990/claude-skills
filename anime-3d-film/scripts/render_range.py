# render_range.py - resumable frame-range render: Blender -b X.blend --python render_range.py -- OUTDIR PCT SAMPLES F0 F1 [--skip A-B,...] [--only A-B]
import bpy, os, sys
a = sys.argv[sys.argv.index("--") + 1:]
out, pct, smp, f0, f1 = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4])
def rng(flag):
    if flag not in a: return []
    return [tuple(int(v) for v in r.split("-")) for r in a[a.index(flag) + 1].split(",")]
skip, only = rng("--skip"), rng("--only")
sc = bpy.context.scene; sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = smp
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95
os.makedirs(out, exist_ok=True); n = 0
for f in range(f0, f1 + 1):
    if any(x <= f <= y for x, y in skip): continue
    if only and not any(x <= f <= y for x, y in only): continue
    p = os.path.join(out, "%05d.jpg" % f)
    if os.path.exists(p) and os.path.getsize(p) > 20000: continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); n += 1
    if n % 50 == 0: print("RENDERED", f, flush=True)
print("RANGE DONE", n)
