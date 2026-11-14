# Blender Python API: what changed between the tutorials' 4.3 and this Mac's 5.2

The tutorials were recorded in Blender 4.3.1 and 4.3.2. This Mac runs **5.2.2 LTS** (build 2026-09-15). Every
row below was found by running the call in 5.2.2 in background mode; none comes from memory of release notes.
The 4.3 column describes the API the tutorials' version has; no 4.x Blender is installed here, so that column
is **not re-run**.

## Differences that break 4.x scripts

| Area | Blender 4.3 | Blender 5.2.2 (tested) | Handled by |
|---|---|---|---|
| F-curves of an action | `action.fcurves` | `AttributeError`. Actions are layered and slotted: `action.layers[0].strips[0].channelbags[0].fcurves`, or `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, animation_data.action_slot)` | `zc.fcurves(id_block)` |
| Compositor tree | `scene.node_tree` | `AttributeError`. Assign a `CompositorNodeTree` node group to `scene.compositing_node_group` | `comp.glow_and_lens` |
| Compositor output | `CompositorNodeComposite` | that node no longer exists; use `NodeGroupOutput` and `interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")` | same |
| Glare node | properties `glare_type`, `quality`, `threshold`, `size`, `mix` | input sockets `Type`, `Quality` (menus set by display name, e.g. `"Fog Glow"`, `"High"`), `Threshold`, `Size`, `Strength`, and others | same |
| Glare size | integer | float fraction | same; see `workflows/compositing.md` |
| Lens Distortion | properties `use_fit`, `use_jitter`, `use_projector` | sockets `Fit`, `Jitter`, `Distortion`, `Dispersion`, `Type` | same |
| EEVEE engine id | `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` only; the old id raises `TypeError` | `zc.set_engine(scene, "EEVEE")` |
| Cycles feature set | `scene.cycles.feature_set` | `AttributeError` | not set |
| Video output | `image_settings.file_format = "FFMPEG"` | set `image_settings.media_type = "VIDEO"` first, then `file_format`, `ffmpeg.format = "MPEG4"`, `ffmpeg.codec = "H264"` | `rs.sequence_to_mp4_vse` |
| Image output | `file_format = "PNG"` | set `media_type = "IMAGE"` first | `scene_setup.set_png_output` |
| Sequencer | `sequence_editor.sequences` | `sequence_editor.strips`; `strips.new_image(name, filepath, channel, frame_start)` | `rs.sequence_to_mp4_vse` |
| Boolean solver | Fast, Exact | `FLOAT`, `EXACT`, `MANIFOLD`; plus `material_mode` `INDEX` or `TRANSFER` | not wrapped |
| AgX look | shown as "Base Contrast" | identifier `"AgX - Base Contrast"`; `"Base Contrast"` raises | preset |
| Compositor Mix, Math, Map Range | `CompositorNodeMixRGB`, `CompositorNodeMath`, `CompositorNodeMapRange` | those ids are undefined; use `ShaderNodeMix`, `ShaderNodeMath`, `ShaderNodeMapRange` inside the compositor node group | `lingaraj-short/blender/temple.py` `atmosphere()` |
| Mist pass | same | `view_layer.use_pass_mist = True`; `world.mist_settings.start/depth/falloff`; Render Layers gains a `Mist` output; the sky reads exactly 1.0 | same |

## Calls that work as expected in 5.2.2 (tested)

| Need | Call |
|---|---|
| Keyframes | `obj.keyframe_insert("location", frame=n)`; also `"rotation_euler"`, `"scale"`, `"hide_viewport"`, `"hide_render"`, a constraint's `"influence"`, a shape key's `"value"` |
| Handle type, easing | `k.handle_left_type = k.handle_right_type = "VECTOR"`; `k.interpolation = "BOUNCE"` |
| Visibility keys | default to `CONSTANT` interpolation |
| F-curve noise | `fcurve.modifiers.new("NOISE")` with `scale`, `strength`, `phase`, `depth` |
| Child Of | `con = obj.constraints.new("CHILD_OF")`; `con.target`, `con.subtarget`, `con.inverse_matrix` |
| Track To | `constraints.new("TRACK_TO")`; `track_axis = "TRACK_NEGATIVE_Z"`, `up_axis = "UP_Y"`, `influence` |
| Shape keys | `obj.shape_key_add(name=...)`; `key_block.value` |
| Colour attribute | `mesh.color_attributes.new("Attribute", "BYTE_COLOR", "CORNER")`; `attr.data[loop_index].color` |
| Shader nodes | `ShaderNodeVertexColor` (`layer_name`), `ShaderNodeSeparateColor`, `ShaderNodeMixShader`, `ShaderNodeTexGradient`, `ShaderNodeValToRGB`, `ShaderNodeTexCoord` (`object`), `ShaderNodeMapping`, `ShaderNodeTexNoise`, `ShaderNodeMix`, `ShaderNodeVolumePrincipled` |
| Color Ramp | `color_ramp.interpolation` in `EASE`, `CARDINAL`, `LINEAR`, `B_SPLINE`, `CONSTANT` |
| Principled inputs | `Base Color`, `Roughness`, `Metallic`, `Alpha`, `IOR`, `Transmission Weight`, `Emission Color`, `Emission Strength` |
| Principled Volume inputs | `Color`, `Density`, `Emission Strength`, `Emission Color`, and more |
| Cloth | `mod.settings`: `quality`, `mass`, `air_damping`, `tension_stiffness`, `compression_stiffness`, `shear_stiffness`, `bending_stiffness`, the four `*_damping`; `mod.collision_settings`: `collision_quality`, `distance_min`, `impulse_clamp`, `use_self_collision`, `self_friction`, `self_distance_min`; `mod.point_cache.frame_start`, `frame_end`, `is_baked`, `is_outdated`, `info` |
| Collision | `obj.modifiers.new("Collision", "COLLISION")`; `obj.collision.cloth_friction`, `thickness_outer`, `thickness_inner`, `damping`, `use_culling` |
| Cloth bake in background | `with bpy.context.temp_override(scene=..., active_object=ob, object=ob, point_cache=pc): bpy.ops.ptcache.bake_all(bake=True)` |
| Smoke | `mod.fluid_type = "DOMAIN"`; `domain_settings`: `domain_type = "GAS"`, `resolution_max`, `cache_type`, `use_dissolve_smoke`, `dissolve_speed`, `use_dissolve_smoke_log`, `cache_frame_start`, `cache_frame_end`; flow: `flow_type = "SMOKE"`, `flow_behavior = "INFLOW"` |
| Modifiers | `SUBSURF`, `DISPLACE` (with a `CLOUDS` texture, `noise_scale`), `SOLIDIFY`, `WIREFRAME` (`thickness`), `BOOLEAN` |
| Camera | `data.lens`, `clip_start`, `clip_end`, `passepartout_alpha`, `dof.use_dof`, `dof.aperture_fstop`, `dof.focus_object` |
| Lights | `data.energy`, `color`, `angle` (sun, radians), `size` (area), `shadow_soft_size` (point radius) |
| EEVEE | `eevee.taa_render_samples`, `taa_samples`, `use_raytracing`, `use_shadows`, `motion_blur_steps`; `render.use_motion_blur`, `motion_blur_shutter`; `render.compositor_device = "GPU"` |
| Cycles | `cycles.samples`, `use_adaptive_sampling`, `adaptive_threshold`, `use_denoising`, `denoiser`, `device`; `render.use_persistent_data` |
| Output | `render.use_border`, `resolution_x`, `resolution_y`, `resolution_percentage`, `fps`, `filepath`; `image_settings.color_mode`, `color_depth`, `compression` |
| Text object | `bpy.data.curves.new(name, "FONT")`; `body`, `extrude`, `align_x`, `align_y` |
| FBX import | `bpy.ops.import_scene.fbx` is present |

## Traps met while writing the scripts (tested)

- **`matrix_world` and `dimensions` are stale** until `bpy.context.view_layer.update()`. Reading either straight
  after setting location, rotation or scale gives the old value. This lost a rotation in
  `parent_keep_transform` and hid an effect; the helper now updates first.
- **Keyed visibility flushes back to the original object on a depsgraph update.** Measuring a mesh (bounds, lowest vertex)
  while its `hide_render` is keyed off at the current frame reads nothing. In the Lingaraj short this placed two characters
  a billion metres underground. Take every measurement before adding visibility keys.
- **Hex colours are sRGB, sockets are linear.** `#E7280F` is `(0.7991, 0.0212, 0.0048)` linear, not
  `(0.906, 0.157, 0.059)`. Use `zc.hex_rgba`.
- **The Mix node has hidden sockets with the same names.** After `mix.data_type = "RGBA"`, pick the sockets named
  A and B whose `enabled` is true.
- **A baked cloth cache gets flagged outdated** by any later edit to the cloth object, and by jumping frames. It
  still plays. `is_outdated` on a baked cache is not an error.
- **Render-engine enum items are filled at run time.** Introspecting them before setting the engine can return a
  partial list; try the candidates and catch `TypeError`.
- **`--factory-startup` hides installed add-ons.** With it, only bundled add-ons load. Without it, this Mac also
  has BlenderKit, MPFB and blender_mcp. Use it for reproducible tests, leave it off when a shot needs an add-on.
- **PNG at very low compression has a size that depends only on its dimensions**, so identical file sizes for
  different frames do not mean identical frames. Compare hashes.

## Add-ons on this Mac (tested 2026-11-14)

| Add-on | Present | Tutorials use it for |
|---|---|---|
| BlenderKit | yes | sets, materials, HDRIs |
| MPFB | yes | not used in the tutorials; this Mac's route to realistic humans |
| Rigify | yes (bundled) | tutorial 1's control rig |
| FBX import | yes (bundled) | Mixamo characters |
| Camera Shakify | **no** | every camera shake in tutorial 2 |
| Human Generator | **no** | tutorial 1's man, his rig and his expression slider |
| Sketchfab | **no** | tutorial 1's animal |

## Re-checking after a Blender update

Run `scripts/selftest.py`. It exercises every public function and renders four small frames; 54 checks, about
8 s. If it fails, the failing label names the area, and this table is where to record the new difference.
