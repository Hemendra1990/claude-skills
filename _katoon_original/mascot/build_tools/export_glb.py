"""Re-export mor.blend -> mor.glb with per-clip channels only for the bones each clip moves."""
import bpy, sys, os
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "mor.blend"))
rig = bpy.data.objects["mor_rig"]
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects:
    if o.type in ("MESH", "ARMATURE"): o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "mor.glb"), use_selection=True, export_format="GLB", export_apply=False, export_animations=True,
                          export_animation_mode="ACTIONS", export_def_bones=False, export_image_format="AUTO", export_force_sampling=True,
                          export_frame_range=False, export_skins=True, export_reset_pose_bones=True,
                          export_optimize_animation_size=True, export_optimize_animation_keep_anim_armature=False)
print("EXPORTED")
