# Scene automation: the script library

Ten modules in `scripts/`, written for Blender 5.2.2 with a 4.x path where the API differs. All public functions
below were run by `selftest.py` (54 checks) and by `demo_scene.py`.

Functions raise `zd_compat.ZDError` with a message that says what to fix. They take objects or names, never
hard-coded object names.

```python
import os, sys
sys.path.insert(0, os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts"))
import zd_compat as zc, scene_setup, animation_helpers as ah, create_camera as cc
import lighting_setup as ls, material_setup as ms, graphics as gx, simulation as sim
import compositing as comp, render_setup as rs
```

## What can and cannot be automated

| Tutorial operation | Automated? |
|---|---|
| Format, engine, sampling, output, colour management | yes, as read |
| Lights and world by recipe | yes for power, colour, size; you supply positions |
| Camera lens, keys, Track To, depth of field | yes; you supply the framings |
| Camera Shakify | no (not installed); a labelled substitute |
| Arrow and X graphics, their motion and visibility | yes |
| Vertex mask, layered effect material, empty wipe | yes; the mask by a position rule, the effect surface by stand-in shaders |
| Cloth towel, collider, bake | yes, as read |
| Smoke domain | yes for the domain as read; the emitter's settings were never shown |
| Water, plaster wall, blind, fog box | yes |
| Glare and Lens Distortion | yes |
| Preflight, stills, animation, mp4 | yes |
| Character poses and acting | **no**: no pose is recoverable; helpers key whatever you give them |
| Sourcing assets from BlenderKit, Sketchfab, Mixamo, Human Generator | **no**: done by hand in their own panels |
| Hand vertex painting | by hand, when a position rule will not do |
| The Boolean cut | by hand; three lines, see `workflows/materials-and-shaders.md` |

## zd_compat

| Function | Does |
|---|---|
| `new_file(empty=True)` | factory file, returns the scene |
| `hex_rgba("#E7280F", alpha=1)` | picker hex to linear RGBA |
| `set_engine(scene, "EEVEE" or "CYCLES")` | sets the engine by whichever id this version accepts |
| `fcurves(id_block)`, `find_fcurves(id_block, path, index)` | F-curves on 4.x and 5.x |
| `new_empty(name, location, size, display, collection)` | an Empty |
| `get_collection(name)`, `link_object(obj, collection)` | collection handling |
| `require_object(name_or_obj, kind)`, `set_active(obj)`, `ensure_object_mode()` | guards |
| `ZDError`, `log(msg)` | errors and `[zd]` log lines |

## scene_setup

| Function | Does |
|---|---|
| `setup_shot(preset, frames, out_dir, prefix, fps, start)` | one call for format, engine, sampling, range and PNG output |
| `apply_render_preset(scene, preset)` | the preset alone; `PRESETS` holds `T1_EEVEE` and `T2_CYCLES` |
| `set_png_output(scene, out_dir, prefix, compression)` | PNG RGBA 8-bit sequence |
| `shot_folder(project_root, n)` | `<root>/render sequence/scene N` |

## animation_helpers

| Function | Does |
|---|---|
| `key_transform(obj, frame, location, rotation, scale)` | set and key |
| `hold(obj, from_frame, to_frame, paths)` | a pair of identical keys |
| `shift_keys(id_block, offset, after_frame)` | slide keys in time |
| `delete_keys(id_block, data_path_contains, frame_min, frame_max)` | clear keys by bone name and window |
| `set_handles(id_block, handle, interpolation, data_path)` | Vector handles, Bounce, and so on |
| `visibility_keys(obj, visible_ranges, include_children)` | show only inside frame ranges, children too |
| `parent_keep_transform(child, parent)`, `unparent_keep_transform(child)` | Ctrl+P and Alt+P keeping transforms |
| `child_of_bone(prop, armature, bone_name, influence)` | Child Of with the inverse set |
| `key_constraint_influence(obj, constraint_name, keys)` | key any constraint's influence |
| `spin_wheel(wheel, f0, f1, degrees, axis)` | two-key spin, Vector handles |
| `wheel_degrees(distance_m, radius_m)` | the true rolling angle |
| `key_shape(obj, key_name, keys)` | shape key values over time |
| `key_pose_bone(armature, bone, frame, location, rotation_euler)` | one bone key |
| `key_frames_of(id_block)` | sorted frames that carry keys |

## create_camera

| Function | Does |
|---|---|
| `add_camera(name, lens, location, look_at, make_active, clip, passepartout)` | camera, made the scene camera |
| `aim(cam, target)` | point at a location or object |
| `key_camera(cam, frame, location, look_at, rotation)` | one key |
| `dolly_keys(cam, [(frame, location), ...], look_at)` | a push or pull by moving the camera |
| `track_to(cam, target, influence_keys)` | Track To, optionally released |
| `focus_on(cam, target, fstop, distance)` | depth of field |
| `shakify_available()` | is the Camera Shakify extension enabled |
| `add_shake(cam, strength, scale, rotation_strength, seed)` | **substitute** handheld shake |
| `frame_width_at(cam, distance)` | metres across the frame at a distance |

## lighting_setup

| Function | Does |
|---|---|
| `sun`, `area`, `point` | single lights with hex colour |
| `flat_world(strength, color)`, `hdri_world(path, strength, rotation_z_deg)` | worlds |
| `recipe_flat_bright`, `recipe_outdoor_warm`, `recipe_interior` | the tutorials' set-ups |
| `remove_default_lights()` | delete every light |

## material_setup

| Function | Does |
|---|---|
| `principled(name, base_hex, roughness, metallic, emission_hex, emission_strength, alpha, transmission)` | a material |
| `assign(obj, material, slot)` | into a slot |
| `unlink_roughness(material, value)` | cut the gloss-map link |
| `arrow_materials()` | glowing and dark reds |
| `paint_vertex_mask(obj, is_affected, attribute)` | red where the rule is true, blue elsewhere |
| `wipe_mask(node_tree, driver_empty, lo, hi, use_noise)` | the empty-driven gradient mask |
| `layered_effect_material(obj, layers, attribute, slot)` | stack travelling effects on the existing surface |
| `water_surface(obj)`, `rough_wall(obj)`, `window_blind(obj)` | as read |
| `volume_material(name, color_hex, density, emission_strength)`, `fog_box(size, location, density, emission_strength)` | volumes |

## graphics

| Function | Does |
|---|---|
| `make_arrow(name, length, shaft_width, head_length, head_width, thickness, scale, location, rotation_z_deg, glow)` | extruded arrow |
| `add_x_mark(arrow, offset, extrude, scale, upright, face_heading_deg)` | X parented to an arrow, facing the camera side |
| `slide(obj, frame_in, frame_arrive, start, end, frame_leave, frame_gone, exit_to)` | entry, hold, exit |
| `bob(obj, frames, amplitude, axis)` | small up-down keys |
| `show_only(obj, visible_ranges)` | visibility, children included |

## simulation

| Function | Does |
|---|---|
| `cloth_towel(name, location, size, cuts, sim_start, sim_end, ...)` | plane with the tutorial's cloth values |
| `add_collider(obj, friction, ...)` | Collision on a mesh |
| `bake_all(scene)`, `free_bakes(scene)` | bake or clear every cloth cache |
| `finish_cloth(obj)` | smooth shading and Subdivision after Cloth |
| `smoke(flow_obj, domain_size, resolution, dissolve_time, frame_start, frame_end, density, bake)` | gas domain as read |

## compositing

`glow_and_lens(scene, threshold, glare_size, quality, distortion, dispersion, fit, legacy_size)` and
`clear(scene)`.

## render_setup

`preflight(scene, expect_fps, expect_res)`, `report(problems)`, `render_still(frame, filepath, scene, percentage)`,
`render_animation(scene, force, percentage, step)`, `sequence_to_mp4_vse(folder, out, fps, quality)`,
`sequence_to_mp4(folder, out, fps, crf)`. See `rendering-automation.md`.

## A whole shot in code

`scripts/demo_scene.py` is the worked example: 96 frames, about 290 lines, original primitives only. Its order
is the order to follow:

```python
scene = zc.new_file()
scene_setup.setup_shot("T1_EEVEE", 96, out_dir=seq_dir)             # 1 format, engine, output
cyclorama(); ls.recipe_flat_bright(sun_rotation_deg=(48, 0, 28))     # 2 set and light
fig = block_figure(location=FIGURE_AT); target = ball(BALL_AT)       # 3 cast
ah.key_transform(fig, 1, rotation=...); ah.hold(fig, 24, 60, ...)    # 4 action, hand-keyed
ms.paint_vertex_mask(fig, lambda co: co.x > 0 and co.z < 0.5)        # 5 effect: where
frost = zc.new_empty("frost bite", ...); frost.rotation_euler = (0, math.radians(90), 0)
ms.layered_effect_material(fig, [dict(driver=frost, lo=0.458, hi=0.815, shader="frost", masked=True)])
ah.key_transform(frost, 40, ...); ah.key_transform(frost, 70, ...)   #   effect: when
ah.parent_keep_transform(frost, fig)
sim.add_collider(target, friction=80.0)                              # 6 simulation, after the action
towel = sim.cloth_towel(...); sim.finish_cloth(towel); sim.bake_all(scene)
ah.visibility_keys(towel, [(19, None)])
a = gx.make_arrow(...); gx.add_x_mark(a); gx.slide(a, ...); gx.show_only(a, [(None, 57)])   # 7 graphics
cam = cc.add_camera(lens=25.0); cc.dolly_keys(cam, [...], look_at=look); cc.focus_on(cam, focus, 1.6)   # 8 camera
comp.glow_and_lens(scene)                                            # 9 finish
bpy.ops.wm.save_as_mainfile(filepath=blend)                          # 10 save (keeps the cloth bake)
rs.report(rs.preflight(scene, expect_fps=24))                        # 11 check
rs.render_still(60, ...)                                             # 12 look, then render
```

Measured on this Mac: building the scene, baking the towel and rendering three full-size stills took 17 s.

## Conventions

- Rotations are radians in function arguments, except parameters named `*_deg`.
- Colours are hex strings as shown in Blender's picker.
- A camera looking along +Y sees world +X on the right. `add_x_mark` and the demo assume the camera is on the
  -Y side.
- Call `bpy.context.view_layer.update()` before reading `matrix_world` or `dimensions` after a transform change.
