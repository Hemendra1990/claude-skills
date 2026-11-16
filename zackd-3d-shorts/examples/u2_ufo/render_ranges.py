# render_ranges.py - render the frame ranges stored on the scene (scene["render_ranges"] = "s-e,s-e,...") as JPEG q95.
# Each set file renders only its own shots of the one shared timeline into the same frames folder.
#   blender -b set_packed.blend --python render_ranges.py -- OUTDIR [--only s-e,s-e] [--pct 100] [--samples N]
# Resumable: existing frames are skipped (placeholders mark frames in progress), so parallel jobs can share ranges.
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]
only = a[a.index("--only") + 1] if "--only" in a else None
pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
samples = int(a[a.index("--samples") + 1]) if "--samples" in a else None
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
s = sc.render.image_settings
try:
    s.media_type = "IMAGE"
except (AttributeError, TypeError):
    pass
s.file_format = "JPEG"
s.quality = 95
s.color_mode = "RGB"
sc.render.resolution_percentage = pct
if samples:
    sc.eevee.taa_render_samples = samples
sc.render.filepath = os.path.join(out, "####")
sc.render.use_overwrite = False
sc.render.use_placeholder = True
spec = only or sc.get("render_ranges", "%d-%d" % (sc.frame_start, sc.frame_end))
for part in spec.split(","):
    s0, s1 = [int(v) for v in part.split("-")]
    sc.frame_start, sc.frame_end = s0, s1
    print("RANGE", s0, s1, "->", out, flush=True)
    bpy.ops.render.render(animation=True)
print("RANGES DONE", spec, flush=True)
