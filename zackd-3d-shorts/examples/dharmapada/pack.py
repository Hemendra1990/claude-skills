import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
n = 0
for im in bpy.data.images:
    if im.source == "FILE" and not im.packed_file and im.filepath:
        try:
            im.pack(); n += 1
        except Exception as e:
            print("PACK FAIL", im.name, im.filepath, e)
print("PACKED", n, "of", len(bpy.data.images))
bpy.ops.wm.save_as_mainfile(filepath=out, compress=False)
print("SAVED", out)
