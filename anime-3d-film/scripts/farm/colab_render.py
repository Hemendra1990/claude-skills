# colab_render.py - render a frame range as JPEG q95 (0.9 MB a 2K frame against 5.1 MB PNG; the pull runs ~2 MB/s).
# Runs inside Blender on the Colab VM (or the Mac). Blender stops reading its own options at "--", so put -s/-e/-a first:
#   blender -b short_packed.blend --python colab_render.py -s 1 -e 420 -a -- /Users/hemendra/my-short/colab_push/frames
# Resumable: existing frames are skipped and placeholders mark frames in progress, so several jobs on one range,
# or a job repeated by a retried `cb.py bg`, do no harm. Lingaraj (2026-11-15): three jobs of ~420 frames on one L4,
# 1.6-1.8 s a frame each at 1440x2560, EEVEE 32 samples.
import os
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.environ.get("KIT_OUT")
if not out:
    raise SystemExit("give the output folder after --")
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
s = sc.render.image_settings
try:
    s.media_type = "IMAGE"                # Blender 5.x
except (AttributeError, TypeError):
    pass
s.file_format = "JPEG"
s.quality = 95
s.color_mode = "RGB"
sc.render.filepath = os.path.join(out, "#####")
sc.render.use_overwrite = False
sc.render.use_placeholder = True
print("KIT RENDER", sc.frame_start, sc.frame_end, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, "->", out)
