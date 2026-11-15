---
name: cute-3d-modeling
description: >-
  Model cute, cozy, stylized 3D props, furniture, characters, plushies, and
  cutaway isometric rooms in Blender 5.2 (live via Blender MCP or headless via
  bpy/bmesh), with clean quad topology, plump rounded bevels, pillowy SubD
  cushions, pastel procedural materials, Cycles lighting/baking, and
  Three.js-ready Draco .glb exports. Use whenever the user asks to model 3D
  objects, props, desk setups, miniature rooms, cozy dioramas, cute characters,
  stylized low/mid-poly assets in Blender, or web-ready 3D portfolio assets.
---

# Cute 3D Modeling (Blender 5.2)

Build stylized, tactile, cozy 3D models and cutaway rooms in Blender 5.2 using the workflow taught by Andrew Woan (*Create a Cute Room Portfolio*): start from clean quad geometry, push proportions chunky and soft, place props directly onto real support surfaces, and verify silhouettes across multiple angles before final rendering or `.glb` export.

## 1. Execution Mode & Toolkit

Detect whether the session drives live Blender or runs headless:

- **Live Blender MCP**: Call `get_addon_status` and `get_scene_info` first, then run small incremental steps with `execute_blender_code` and inspect every milestone visually with `look` (`mode="angles"` / `mode="camera"`).
- **Headless Blender 5.2**: Run `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python <script.py>` and visually inspect the 4-angle diagnostic sheet (`render_diagnostic_angles`) plus beauty render via `read_file`.

Import the bundled helpers (`scripts/cute_kit.py`) instead of hand-coding boilerplate modifiers, `bmesh` round-cubes, or Blender 5.2 shaders:

```python
import sys
sys.path.insert(0, "/Volumes/Learning/GeminiBlenderAsset/.agents/skills/cute-3d-modeling/scripts")
import cute_kit as ck
```

When invoked from a workspace copy or another root, resolve `Path(__file__).resolve().parent` or the active `.agents/skills/cute-3d-modeling/scripts` directory.

---

## 2. The 5 Laws of Cute Stylized Modeling

1. **Plump proportions over realism**: Exaggerate thickness `2x–3x` relative to real objects so silhouettes read warmly at diorama scale. Make monitor chins, wall caps, shelf brackets, mug walls, and desk slabs visibly chunky, and squash cute characters/plushies slightly wider than tall (`SX/SY > SZ`). Add small random yaw/tilt variation (`±3°–8°`) when scattering duplicates (pencils, flowers, books, slippers).
2. **Scale-first, quad-first topology**: Always bake object scale (`ck.apply_scale(obj)`) before beveling, solidifying, insetting, or UV unwrapping; unapplied scale skews bevel widths and UVs. Prefer quads (`BEVEL` with `miter_outer="MITER_ARC"`) over UV-sphere triangle fans and naked N-gons, and size segment counts to camera distance: `8–10` sides for tiny cords/pins, `12–16` for cups/cylinders, `24` for foreground handles/rings.
3. **Spawn-from-surface contact & intentional origins**: Derive every prop's placement from its parent's evaluated world bounding box (`ck.place_on(child, support, x, y, rel_xy=True, sink=0.0005)`) so nothing floats or penetrates. Put origins at **bottom-center** (`ck.set_origin_bottom`) for scale pop-in animations (`0 -> 1`) or at **exact pivot/hinge points** (`ck.set_origin_point`) for spinning fans, chair swivels, clock hands, and piano keys.
4. **Modifier order discipline**: Keep `SOLIDIFY` (`use_even_offset=True`) **above** `SUBSURF` so rims swell organically; keep `WEIGHTED_NORMAL` (`keep_sharp=True`) **below** `BEVEL` (`harden_normals=True`) to eliminate flat-face shading artifacts on beveled boxes.
5. **Hidden-face pruning & non-destructive backups**: Delete unseen bottom/back faces *before* `ARRAY` modifiers multiply them, and keep pre-boolean or pre-join modifier originals archived in a hidden `Modifiers_Backup` collection (`hide_viewport=True`, `hide_render=True`).

---

## 3. The 5 Modeling Families

Map each asset to one of these five construction families before writing geometry:

| Family | Best For | Core Recipe | `cute_kit.py` Entry Point |
|---|---|---|---|
| **1. Plump Bevel Hard-Surface** | Walls, trim caps, floor planks, desk, riser, monitor, keyboard, shelves, drawers, frames, outlet | Clean quad box/extrude + baked scale + `BEVEL(MITER_ARC, clamp_overlap, harden_normals)` + `WEIGHTED_NORMAL` | `make_box` + `add_plump_bevel`, `make_l_room_shell`, `make_floor_planks` |
| **2. Cushion / Ceramic / Plush** | Chair seat & back, Mr. Whiskers, Boba plushie, pots, bowls, mugs, flower petals, slippers, egg rug, fish, book cover | Low-poly cage + bracing edge loops + optional `SOLIDIFY(use_even_offset)` **before** `SUBSURF(2–3)` + smooth shading | `add_cushion_subd`, `make_vessel_from_profile` |
| **3. Round-Cube & Quad-Circle** | Speakers, rounded electronics, pegboards, circular recesses on flat panels | All-quad sphere (`make_round_cube`) avoids pole pinching; `cut_quad_circle_hole` projects a quad patch into a circular loop + guard ring | `make_round_cube`, `cut_quad_circle_hole` |
| **4. Capped Curve Tubes** | Power cords, hanging vine ropes, mug/basket handles, stems, headphones headband, character whiskers | 3D `NURBS`/`POLY` curve with `bevel_depth > 0`, `use_fill_caps=True` (plus `ARRAY` + `CURVE` for leaves along vines) | `make_cord` |
| **5. Cleaned 3D Text & SVGs** | Wall titles, nameplates, clickable social badges | Extruded beveled `FONT` or imported SVG curve converted to mesh + `remove_doubles(dist=0.0001)` to eliminate thousands of overlapping vertices | `make_3d_text` |

For exact dimensions, modifier stacks, and step-by-step construction of 40+ specific props (desk setup, gaming PC + aquarium fish, Mr. Whiskers, Boba plushie, piano, pegboard, woven basket, pizza, blinds, etc.), read [`references/prop-recipes.md`](references/prop-recipes.md).

---

## 4. Build & Visual Verification Loop

Follow these four stages in order; do not skip the visual inspection gates:

1. **Stage & Room Blockout**
   - Create collections: `Room`, `Hero_Furniture`, `Desk_Props`, `Decor`, `Lights_Camera`, and hidden `Modifiers_Backup`.
   - Build the cutaway L-room opening toward the camera (`(+X, -Y)` by default with `make_l_room_shell`), plus staggered `make_floor_planks` and top/bottom trim caps.
   - **Gate**: Confirm via 4-angle view that no wall blocks the camera and floor/walls meet cleanly.
2. **Tiered Prop Modeling (Hero -> Secondary -> Story Clutter)**
   - Model hero furniture first (desk, chair, monitor, PC/piano), then secondary storage/wall pieces (shelves, pegboard, window, blinds), then micro-story props (mug, Mr. Whiskers, Boba, pencils, flowers, cords, sticky notes, 3D text).
   - **Gate**: Place every child via `place_on`; inspect silhouettes from `three_quarter`, `front_cutaway`, `right_side`, and `top_down` to verify zero floating objects and clean visual density (cluster cozy pockets, keep walkways legible).
3. **Pastel Materials & Cozy Lighting**
   - Use matte pastel roughness (`0.72–0.88`) on plaster, wood, plastic, and fabric; keep glass (`IOR ~1.45`, `Transmission Weight`) and screen emissives cleanly separated.
   - Always drive procedural noise/gradient textures from **`Object` coordinates** (`coord.outputs["Object"]`), never `Generated`, so joining objects later never shifts pattern scale.
   - Light with a warm key `AREA` light (window side), a soft lavender/sky fill `AREA` light, and a gentle top bounce; configure Cycles (`METAL` GPU on Apple Silicon) with `AgX` or `Filmic`.
   - For multi-material baking, day/night texture sets, and Three.js `.glb` suffix conventions, read [`references/materials-baking-glb.md`](references/materials-baking-glb.md).
4. **Automated Audit, Beauty Render & Visual Critique**
   - Run the strict mesh audit:
     ```sh
     /Applications/Blender.app/Contents/MacOS/Blender -b <scene.blend> \
       --python /Volumes/Learning/GeminiBlenderAsset/.agents/skills/cute-3d-modeling/scripts/audit_mesh.py -- --strict
     ```
   - Inspect both the 4-angle diagnostic sheet and the final beauty render with `read_file` (or `look` in MCP). Confirm zero shading artifacts, zero floating props, zero dark unlit corners, and readable cute silhouettes. Fix and re-render before delivering.

---

## 5. Blender 5.2 API Guardrails

- **Material node tree**: `bpy.data.materials.new()` initializes `mat.node_tree` automatically in Blender 5.2; check `if mat.node_tree is None: mat.use_nodes = True` instead of unconditionally assigning `use_nodes` (which emits a deprecation warning).
- **Node lookup by type**: Locate nodes via `next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")`, never localized string names.
- **Bevel overlap clamp**: Use `bev.use_clamp_overlap = True` (`clamp_overlap` does not exist in Blender 5.2).
- **Cycles engine enum**: `scene.render.engine` RNA enum introspection under-reports `['BLENDER_EEVEE']`; assign `scene.render.engine = "CYCLES"` inside `try/except TypeError`.
- **Headless smooth shading**: Set `mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))` and sharp edges via `bmesh` face angles (`set_smooth_shading`) rather than calling viewport-dependent `bpy.ops.object.shade_auto_smooth()`.

---

## Bundled Resources

- **Scripts**: `scripts/cute_kit.py` (reusable Blender 5.2 modeling, modifier, contact-placement, pastel shader, lighting, Cycles baking, diagnostic render, and Draco `.glb` export helpers) and `scripts/audit_mesh.py` (strict mesh, modifier, contact, and scene audit CLI).
- **References**: [`references/prop-recipes.md`](references/prop-recipes.md) (dimensions and construction recipes for 40+ cute room props) and [`references/materials-baking-glb.md`](references/materials-baking-glb.md) (pastel shader presets, Cycles baking, day/night sets, and Three.js `.glb` export conventions).
- **Examples**: [`examples/build_cute_room_demo.py`](examples/build_cute_room_demo.py) (complete verified Blender 5.2 cute room build script), [`examples/cute_room_beauty.png`](examples/cute_room_beauty.png) (Cycles beauty render), and [`examples/cute_room_demo.glb`](examples/cute_room_demo.glb) (Draco-compressed Three.js-ready `.glb` export).
