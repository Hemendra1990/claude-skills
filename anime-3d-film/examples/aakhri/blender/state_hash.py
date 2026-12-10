# state_hash.py - fingerprint what each frame shows, to reuse rendered frames across rebuilds.
#   Blender -b BUILD.blend --python state_hash.py -- OUT.json [step]
# Per sampled frame: camera matrix + lens; every non-hidden actor's rig + pose-bone matrices + face keys; train, dog,
# lantern, lamp energies; plus the set of rendered objects that move (visibility). Rounded so float noise does not count.
import bpy, sys, os, json, hashlib
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; step = int(a[1]) if len(a) > 1 else 10
sc = bpy.context.scene
rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
movers = [o for o in bpy.data.objects if o.animation_data or (o.parent and o.parent.animation_data)]
lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
keys = [o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys and o.data.shape_keys.animation_data]
R = lambda m: ",".join("%.3f" % v for row in m for v in row)
res = {}
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f); h = hashlib.md5()
    cam = sc.camera; h.update((R(cam.matrix_world) + "%.2f" % cam.data.lens).encode())
    for r in rigs:
        if r.hide_render: continue
        h.update(r.name.encode()); h.update(R(r.matrix_world).encode())
        for pb in r.pose.bones:
            if pb.name.startswith(("oris", "levator", "orbicularis", "temporalis", "oculi", "risorius")): continue
            h.update(R(pb.matrix).encode())
    for o in keys:
        if o.hide_render: continue
        h.update(("%s:" % o.name + ",".join("%.2f" % k.value for k in o.data.shape_keys.key_blocks)).encode())
    for o in movers:
        if o.hide_render or o.matrix_world.translation.x > 150: continue      # parked train / hidden: not in the picture
        h.update(o.name.encode()); h.update(R(o.matrix_world).encode())
    for o in lights:
        if o.matrix_world.translation.x > 150: continue
        h.update(("%s%.1f" % (o.name, o.data.energy)).encode())
    res[f] = h.hexdigest()[:12]
json.dump(res, open(out, "w")); print("STATE HASH", len(res), "frames ->", out)
