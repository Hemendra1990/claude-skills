# Gangasagar world - shared brief for prop builders

Film: 56 s vertical (9:16) stylised 3D animated short, "Why India's holiest island has no bridge" (Sagar Island, West Bengal,
Muriganga river, Gangasagar Mela). Story beats and shot list: `~/gangasagar-short/STORYBOARD.md`. The cast (approved) is MPFB
stylised humans ~1.15-1.75 m tall: `~/gangasagar-short/cast/out/CAST_SHEET_v1.jpg` - props must match that look and scale.

## Look
- Stylised animated-film (Pixar-like) world: clean readable shapes, generous rounded bevels (wkit `bevel=`), slightly chunky
  proportions, soft colour variation (wkit `mat(... vary=)`), no photo textures, no lettering, no logos or insignia.
- Colourful but MODERATE saturation (the user rejected an oversaturated draft). Natural warm daylight.
- Must read at a glance as the real Indian thing (a Bengal river ferry, a Kolkata-style taxi, a suburban EMU train ...),
  never as a toy or a grey box. Add the details that sell it: railings, windows, tyres as fenders, life rings, rivets, ropes.
- Moderate geometry: each prop under ~150k triangles after modifiers (ferries appear 6-10 at a time).

## Conventions (mandatory)
- Blender 5.2: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python your_script.py`
- Import the kit: `sys.path.insert(0, "/Users/hemendra/gangasagar-short/world"); import wkit as W` (materials, box/cyl/sphere/
  lathe/from_pydata with bevels, join, group, preview, save). Read `world/wkit.py` first. bmesh / bpy.data only, avoid bpy.ops
  except render/save.
- Metres, Z up, each prop's FRONT points +Y, origin at its centre on the ground / waterline (z = 0).
- Each prop = one function in your module returning a root EMPTY (use `W.group(name, objs)` -> collection `P_<name>`).
- Moving parts are SEPARATE objects parented to the root, with their origin at the pivot and a clear name
  (e.g. `Taxi.wheel_FL`, `Hover.fan_L`, `Crane.boom`), so the animator can key them.
- Report attach points as custom properties on the root (e.g. `root["deck_z"] = 1.31`, `root["door_y"] = ...`).
- Procedural only: no downloads, no network.
- One Blender process at a time per builder (16 GB Mac shared with other builders). Previews: `W.preview(...)` 1600x900 EEVEE.

## Deliverables (per builder)
- `world/props/<module>.py` with a `build_all()` that builds every prop of yours side by side and saves
  `world/props/<module>.blend` (one collection per prop).
- Previews in `world/out/<module>_<prop>_*.png`: a 3/4 view and one close detail view per prop; LOOK at every preview at full
  size and fix what reads wrong before finishing (scale vs a 1.7 m person: drop a 1.7 m capsule next to each prop in previews).
- Append a section to `world/PROPS.md`: each prop, dimensions, attach points, moving-part names, known limits.
Touch nothing outside your own files.
