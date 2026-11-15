# Cozy Materials, Cycles Baking & Three.js `.glb` Export

Distilled from Andrew Woan's lighting, shading, baking, and Three.js chapters (`3:16:24`–`8:40:05`) and verified against Blender 5.2 LTS and `sooahkimsfolio/src/main.js`.

---

## 1. Cozy Pastel Color Palette & Roughness Ranges

Keep colors desaturated pastel rather than neon, and rely on soft diffuse roughness (`0.72–0.88`) so light bounces gently across walls and props:

| Surface Role | Suggested Hex (Day) | Roughness | Notes |
|---|---|---|---|
| Backdrop / Sky Void | `#D9CAD1` | — | Soft dusty mauve-rose canvas |
| Plaster Walls (L-Room) | `#F3E2EC` / `#EAD8E6` | `0.85` | Warm blush-lavender matte |
| Honey Oak Wood (Desk, Caps, Planks, Pegboard) | `#DFA67B` -> `#C3845A` | `0.70–0.78` | Procedural `Noise` / `Wave` wood grain |
| Hero Lavender Plastic (Monitor, Keyboard Base, PC, Piano, Chair) | `#D6B4EB` / `#CDA5E8` | `0.62–0.75` | Soft satin pastel |
| Sky Blue Accents (Mug, Headphones, Lamp, Slippers) | `#85BEDB` | `0.65–0.78` | Cool contrast against peach wood |
| Sage / Mint Foliage (Plants, Leaves) | `#99C982` / `#7FB36A` | `0.78` | Subtle vertical gradient lighter on tips |
| Dusty Rose / Terracotta (Basket, Books, Boba Blush) | `#D88D8D` / `#E3A9A4` | `0.80` | Warm cozy accent |
| Warm Cream / Pages / Keys / Plushie | `#F7EFEA` | `0.75–0.84` | Never pure `#FFFFFF` (avoids highlight clipping) |
| Charcoal / Dark Eyes / Black Keys | `#3A313C` | `0.55–0.70` | Deep plum-charcoal looks softer than `#000000` |
| Brushed Metal (Legs, Plugs, Lamp Collar) | `#D8D6DF` | `0.38` | `Metallic = 0.7–0.85` |
| Clear Glass (PC Window, Fish Tank) | `#FBFBFB` | `0.02–0.04` | `Transmission Weight = 0.92`, `IOR = 1.45` (never baked) |

---

## 2. Procedural Shader Nodes (Blender 5.2)

- **Always use `Object` texture coordinates**, never `Generated`. `Generated` coordinates normalize across an object's local bounding box—so joining two meshes (`Ctrl+J`) or resizing one shelf immediately warps procedural wood grain or gradients. `Object` coordinates keep pattern scale consistent.
- **Blender 5.2 node creation**: `bpy.data.materials.new(name)` initializes `mat.node_tree` automatically; check `if mat.node_tree is None: mat.use_nodes = True`. Always look up Principled BSDF via `next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")`.
- **Pastel Gradient Recipe**: `TexCoord (Object)` -> `Mapping` -> `SeparateXYZ (Z or X)` -> `ValToRGB (ColorRamp)` -> `BSDF.inputs["Base Color"]`.
- **Cozy Wood Grain Recipe**: `TexCoord (Object)` -> `Mapping (Scale=(1.5, 8.0, 2.0))` -> `Noise Texture (Scale=6.0, Detail=4.0, Distortion=1.4)` -> `ColorRamp (warm peach -> toasted oak)` -> `BSDF.inputs["Base Color"]` (optionally feed a subtle `ColorRamp` into `Roughness` from `0.68` to `0.82`).

---

## 3. Lighting Setup (Day & Night Rigs)

- Use **Cycles** (`scene.render.engine = "CYCLES"` inside `try/except TypeError`) with Apple Silicon `METAL` GPU when available, adaptive sampling, and `AgX` or `Filmic` color management (`exposure ~ 0.15`).
- **Day Rig**:
  - `Sky Texture` or soft pastel `Background` (`#D9CAD1`, strength `~0.65`)
  - Large warm `AREA` key light (`#FFF0DC`, `size=3.4 m`) from the window/cutaway `(+X, -Y, +Z)` side for gentle penumbras
  - Cool-lavender `AREA` fill (`#E6DCFF`, `size=4.5 m`) from front-left so shadow sides stay pastel rather than muddy gray
  - Soft overhead bounce `AREA` light (`#FFEAF2`)
- **Night Rig** (for day/night theme swap):
  - Cool indigo-violet world background (`#221D3A`, strength `0.25`)
  - Warm tungsten `POINT`/`AREA` practicals inside the desk lamp (`#FFB978`), string lights (`#FFD69E`), monitor screen bounce (`#CDA8FF`), and cool moonlight rim through the window (`#6F86D6`).

---

## 4. Pre-Bake Checklist & Cycles Texture-Set Baking

Because real-time WebGL raytracing is too heavy on mobile/browser, bake static indirect lighting + shadows + diffuse shaders directly into **Texture Sets** (`First`, `Second`, `Third`, `Fourth`):

1. **Make Single User**: Duplicate linked instances (`Alt+D`) must become independent (`Object -> Relations -> Make Single User -> Object & Data`) before packing into shared bake atlases.
2. **Face Orientation Check**: Inspect normals (`Backface Culling` / `recalc_normals`). Close hollow undersides or back walls if visible from orbit bounds so Three.js `FrontSide` culling never turns furniture see-through.
3. **Second UV Map (`Baking`)**: Add a dedicated UV map named `"Baking"` on each mesh (keeping any procedural/image UVs intact on `UVMap`), apply scale, and pack cleanly with **zero overlapping islands** and **`0.01` margin** (at `4096x4096` use `16–32 px` margin; at `2048x2048` use `16 px`; avoid `0.003`, which causes mipmap bleeding).
4. **Bake Target Format**: Create `4096x4096` images with **32-bit Float** checked and **Alpha** unchecked; save initial bakes as **Radiance `.hdr`** to preserve highlight range, then convert/compress to `.webp` (`flipY = false` in Three.js) for web delivery.
5. **Cycles Bake Settings**: `Bake Type = Combined` (Diffuse + Glossy + Transmission off as needed, Direct + Indirect ON), `Margin = 16–32 px`. Exclude `Glass`, `Water`, `Bubble`, and animated `Screen` meshes—assign real-time Three.js materials to those at runtime.

---

## 5. Three.js `.glb` Export & Naming Conventions

Export with `ck.export_glb(path, draco=True)` (`export_format='GLB'`, `export_yup=True`, `export_apply=True`, Draco compression level `6`).

When exporting for interactive Three.js portfolios (matching `sooahkimsfolio/src/main.js`), encode runtime behavior directly in Blender object names:

| Substring in Object Name | Three.js Runtime Behavior |
|---|---|
| `First`, `Second`, `Third`, `Fourth` | Binds the corresponding Day/Night baked texture set shader |
| `_Hover` | Registers hover scale/lift tween + records initial transform |
| `_Raycaster` | Click/hover interactive target; pair with a **static invisible hitbox** (`Box3`) so GSAP hover scaling never causes raycast enter/leave twitching |
| `Glass` | Replaced with `THREE.MeshPhysicalMaterial` (`transmission: 1`, `ior: 1.45–3.0`, `depthWrite: false`) |
| `Water` / `Bubble` | Replaced with translucent water `MeshBasicMaterial` / white spheres |
| `Screen` | Replaced with `THREE.VideoTexture` (`flipY = false`, `SRGBColorSpace`) |
| `Fan` (`Fan_2`/`Fan_4` vs others) | Spun per-frame around local X or Y axis |
| `Chair_Top`, `Hour_Hand`, `Minute_Hand` | Rotated smoothly around their Blender origin pivot |
| `C1_Key`..`B2_Key` | Piano keys rotated around back-hinge origin + matched to `.ogg`/`.mp3` audio |
| `Coffee` | World position anchor for rising procedural smoke shader |
