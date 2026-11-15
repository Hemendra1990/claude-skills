# render_range.py - Colab side: JPEG q95 frames (small to pull) into /Users/hemendra/lingaraj-short/colab_push/frames/####.jpg
import bpy, os, sys
sys.path.insert(0, "/content/_cb")
sc = bpy.context.scene
s = sc.render.image_settings
s.media_type = "IMAGE"; s.file_format = "JPEG"; s.quality = 95; s.color_mode = "RGB"
sc.render.filepath = "/Users/hemendra/lingaraj-short/colab_push/frames/####"
sc.render.use_overwrite = False; sc.render.use_placeholder = True
os.makedirs("/Users/hemendra/lingaraj-short/colab_push/frames", exist_ok=True)
print("RANGE", sc.frame_start, sc.frame_end, sc.render.engine, sc.render.resolution_x, sc.render.resolution_y)
