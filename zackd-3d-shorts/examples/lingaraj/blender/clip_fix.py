"""v3 fix: near clip for the opening aerial.

The court paving (top 0.06 m), the lawn (0.09 m) and the lane (0.05 m) sit a few cm over the ground. With the default
near clip of 0.05 m the depth buffer cannot separate them from 150-200 m away, so in the aerial they lost the depth test
and then popped in one by one as the camera dived (frames 26-28). Depth precision scales with the near clip, so key the
near clip per frame to a quarter of the distance to the nearest geometry (bounding boxes, a lower bound) while the
camera is high, then back to the default.

Use inside Blender: import clip_fix; clip_fix.aerial_clip(scene, last=48)
"""
import os, sys
import bpy
import mathutils
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import zd_compat as zc


def _bbox_dist(o, p):
    mw = o.matrix_world
    cs = [mw @ mathutils.Vector(c) for c in o.bound_box]
    d = mathutils.Vector([max(min(c[i] for c in cs) - p[i], 0.0, p[i] - max(c[i] for c in cs)) for i in range(3)])
    return d.length


def aerial_clip(scene, last=48, share=0.25, cap=10.0, base=0.05):
    cam = scene.camera
    cd = cam.data
    meshes = [o for o in scene.objects if o.type == "MESH"]
    vals = []
    for f in range(scene.frame_start, last + 1):
        scene.frame_set(f)
        p = cam.matrix_world.translation.copy()
        near = min(_bbox_dist(o, p) for o in meshes)
        v = max(base, min(cap, share * near))
        cd.clip_start = v
        cd.keyframe_insert("clip_start", frame=f)
        vals.append((f, round(near, 2), round(v, 3)))
    cd.clip_start = base
    cd.keyframe_insert("clip_start", frame=last + 1)
    for fc in zc.fcurves(cd):
        if fc.data_path == "clip_start":
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    scene.frame_set(scene.frame_start)
    return vals


if __name__ == "__main__":
    import sys
    sc = bpy.context.scene
    vals = aerial_clip(sc)
    for r in vals:
        print("CLIP", *r)
    if "--save" in sys.argv:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_mainfile()
        print("SAVED", bpy.data.filepath)
