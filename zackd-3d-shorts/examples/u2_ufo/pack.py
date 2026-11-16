# pack.py -- OUT.blend : pack every single-file image (sequences stay external: push their folder), save compressed.
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
n, left = 0, []
for im in bpy.data.images:
    if im.source == "FILE" and not im.packed_file and im.filepath:
        try:
            im.pack(); n += 1
        except Exception as e:
            left.append(im.filepath)
    elif im.source == "SEQUENCE":
        left.append(bpy.path.abspath(im.filepath))
print("PACKED", n, "external:", left)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("SAVED", out)
