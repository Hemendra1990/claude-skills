"""Final 2K render of main-world frames into ../frames/####.jpg (resumable: no overwrite, placeholders).
    blender -b out/main_fast.blend --python render_main.py -- 1-560 [1467-1563 ...] [--samples 10]"""
import bpy, os, sys
argv = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene
samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 10
sc.eevee.taa_render_samples = samples
sc.render.resolution_percentage = 100
sc.render.filepath = os.path.expanduser("~/puri-jagannath-short/frames/####")
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95
sc.render.use_overwrite = False; sc.render.use_placeholder = True
sc.render.use_persistent_data = True
sc.frame_step = 1
for r in [a for a in argv if "-" in a and a[0].isdigit()]:
    a, b = map(int, r.split("-"))
    sc.frame_start, sc.frame_end = a, b
    print("RANGE", a, b, flush=True)
    bpy.ops.render.render(animation=True)
print("RENDER DONE", flush=True)
