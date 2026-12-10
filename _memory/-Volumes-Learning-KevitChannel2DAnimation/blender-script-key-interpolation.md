---
name: blender-script-key-interpolation
description: Blender 5.2 scripted keyframes - stepped keys and camera cuts silently go wrong; how to set and verify them
metadata:
  node_type: memory
  type: reference
  originSessionId: 01f11387-40f5-4e19-9a46-3790f26bb268
  modified: 2026-12-06T18:18:46.417Z
---

Observed 2026-12-06 in Blender 5.2 while scripting the akbar-frogs short through the BlenderMCP socket:

- `keyframe_insert` from a script does NOT use `preferences.edit.keyframe_new_interpolation_type`. Keys meant to be stepped (hide/show by scale, pose swaps, light cuts) come out Bezier and cross-fade. Set `kp.interpolation = "CONSTANT"` on the keyframe points afterwards.
- A newly inserted key copies the interpolation of the key before it. After one held (CONSTANT) camera cut, every later camera key was held too, so camera moves froze and jumped key to key.
- Layered actions: reach the curves with `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, animation_data.action_slot).fcurves` (`action.fcurves` is not there).

**How to apply:** after scripted keying, set interpolation explicitly on every key (Bezier or CONSTANT). Check stills taken ON key frames prove nothing about motion: also render frames between keys, or print the interpolation of all keys. Helpers: `Projects/akbar-frogs/src/cast2d/puppet_rig.py` (`curves_of`, `step_keys`) and `stage_kit.py` (`Stage.camera`).
