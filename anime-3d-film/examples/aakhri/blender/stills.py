# stills.py - render chosen frames of a film blend at a given size: Blender -b X.blend --python stills.py -- OUTDIR PCT f1 f2 ...
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; out, pct, frames = a[0], int(a[1]), [int(x) for s in a[2:] for x in s.split()]
sc = bpy.context.scene; sc.render.resolution_percentage = pct; os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); sc.render.filepath = os.path.join(out, "f%05d.png" % f); bpy.ops.render.render(write_still=True); print("STILL", f)
