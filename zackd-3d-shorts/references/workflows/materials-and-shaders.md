# Materials and shader effects

## 1. The spreading surface effect (frostbite, then blackened skin)

The signature effect of tutorial 2. It is built three times (parts 1, 2 and 4) and its structure was read node by
node. Two independent masks decide where and when a second surface replaces the first.

### WHERE: a vertex-painted mask (obs P1 40:36 to 42:22, P2 1:00:14, P4 27:19)

**Steps.**
1. Select the body mesh. `/` for local view. Mode menu > Vertex Paint.
2. Brush "Paint Hard", blend Mix, Radius 50 px, Strength 1.000. Paint the whole mesh blue (#0000FF).
3. Paint the area the effect may touch red (#FF0000): one lower leg in part 1; both feet and shins in parts 2
   and 4.
4. Soften the border with the Blur brush (50 px, 1.000).
5. In the material: Color Attribute node > Separate Color (RGB) > Red.

**Why blue first (said P1 41:27).** Red must be exactly zero everywhere else, or the effect leaks.

The attribute is named `Attribute` in parts 2 and 4 (obs); the name field is empty in part 1. Its domain and
type were never shown.

**Python (tested).** `ms.paint_vertex_mask(obj, lambda co: co.x > 0 and co.z < 0.5)` writes the same red-on-blue
attribute from a rule on vertex position. That is mine, for regions a rule can describe; paint by hand
otherwise. The mesh needs vertices where the border should fall.

### WHEN: an Empty-driven wipe (obs P1 48:37 to 56:27, P4 31:29 to 34:24)

**Node chain.**

```
Texture Coordinate (Object = the empty) .Object
  -> Mapping (Point, all defaults)
  -> Gradient Texture (Linear) .Color
  -> [ Mix (Color, Mix, Factor 0.500, Clamp Factor on)  with  Noise Texture .Color in B ]     part 1 frost only
  -> Color Ramp (RGB, interpolation Ease, black stop then white stop)
  -> Mix Shader .Fac
```

Noise Texture as read (obs P1 51:57): 3D, fBM, Normalize on, Scale 5, Detail 2, Roughness 0.5, Lacunarity 2,
Distortion 0, Vector not connected.

| Use | Black stop | White stop | Noise | Grade |
|---|---|---|---|---|
| Part 1 frost | 0.458 | 0.815 | yes | obs 54:44 to 54:48, rechecked by the lead |
| Part 1 black | 0.611 | 0.716 | bypassed | obs 1:00:34 |
| Part 4 frost | 0.098 | 0.538 | no | obs 33:36 |

**Steps.** Add the Gradient and Color Ramp; Ctrl+T on the Gradient (Node Wrangler, said) adds Texture Coordinate
and Mapping; move the link from Generated to Object. Shift+A > Empty > Plain Axes, pick it in the node's Object
field. **Rotate the empty 90 degrees** until moving it moves the edge the way you want (typed in Back view in
part 1, Front view in part 4). Set the ramp to Ease and pull the stops together. Key the empty low, then high.

**Nothing inside the material is keyed.** Only the empty moves (obs). The key shows in the ordinary Timeline,
which is the point of the method.

| Shot | Empty | Keys |
|---|---|---|
| 1 | `frost bite` | f40 low, f70 raised 1.36 m on Z (last read) |
| 1 | `black leg` | f70, f100 (the f100 key later lowered about 0.59 m) |
| 4 | `Empty` | f50 = f90 low, f110 raised 0.7082 m |

So the frost takes 20 to 30 frames to climb, about a second.

**How it works (tested).** The gradient reads the surface point's position in the empty's own space and runs
along the empty's local X: 0 at the empty, 1 one metre along. With the two stops, the effect is on wherever that
distance is past the white stop. Moving the empty along its X sweeps the edge across the mesh. With the Noise
mixed in at 0.5 the edge sits near 0.8 m and is ragged.

### The layered material (obs P1 3.4 graph at 1:02:36)

```
Mix Shader A   Fac <- vertex Red            1: skin   2: frost surface          (where)
Mix Shader B   Fac <- frost wipe ramp       1: skin   2: Mix Shader A           (when)
Mix Shader C   Fac <- black wipe ramp       1: Mix B  2: black surface          (second effect)
Material Output.Surface <- Mix Shader C
```

Part 2 uses only A (legs dark for the whole shot). Part 4 uses A and B.

**The frost and black surfaces** are one BlenderKit material, "Overcast Cloudy Sky", copied in as a node group
and used through its Emission output. Its inputs were read (Global Scale 5.3, 4.4 or 4.6; per-axis scales;
Emission Strength 0.700; four colours, dragged dark for the black version) but **the group was never opened**,
so its inside is unknown.

**Python (tested).**

```python
ms.paint_vertex_mask(body, is_affected)
empty = zc.new_empty("frost bite", (x, y, 0.4))
empty.rotation_euler = (0, math.radians(90), 0)          # local X now points down: raising it raises the edge
ms.layered_effect_material(body, [
    dict(driver=empty, lo=0.458, hi=0.815, shader="frost", masked=True),
    dict(driver=empty2, lo=0.611, hi=0.716, shader="black", masked=True, noise=False),
])
ah.key_transform(empty, 40, location=(x, y, 0.4)); ah.key_transform(empty, 70, location=(x, y, 1.45))
ah.parent_keep_transform(empty, body)
```

`"frost"` and `"black"` are **my stand-in shaders** (a pale icy Principled with a faint glow; a dark dry one).
Pass any function that builds a shader and returns its output socket to use something else.

**Expected result.** Frame by frame: clean skin, then a pale band entering at the foot with a soft ragged edge,
climbing, and stopping where the red paint ends. See `demo/still_060.jpg` and `still_084.jpg`.

### Common mistakes

| Mistake | Seen | Fix |
|---|---|---|
| Moving the empty does nothing | obs P4 33:10; and in my own first demo, where every point read the same gradient value | rotate the empty so its local X lies along the direction of travel |
| Grey haze across the mesh | obs P1 53:35, with a Linear ramp | Constant, then Ease, with the stops pulled together |
| The black layer covers the whole body | obs P1 58:55: that layer has no vertex mask | the artist lowers its empty; masking the layer too is the cleaner fix (`masked=True`) |
| Effect starts before its cue | tested: at the first key the foot already read above the black stop | start the empty lower, and check a still before the cue |
| Mask slides off when the character moves | obs P6 21:33 | parent the empty to the character |
| Preview stale after keying | obs P1 56:39 | unplug and replug a link |
| A duplicated empty wipes sideways and carries copied keys | obs P1 58:47 | re-rotate it and shift its keys |
| White specks | obs P1 1:01:40: one group colour near white | darken it |
| Opened Texture Paint instead of Vertex Paint | obs P1 41:12 | check the mode menu |

A viewport-hidden empty still drives the material (obs P1 1:04:33), so hide it freely.

## 2. Fixing downloaded characters: cut the Roughness link

**Purpose.** Remove white speckles and plastic shine on Mixamo characters.

**Steps (obs P1 29:51, P5 3:02, P7 11:45).** Select each character mesh, open the Shader Editor, drag the link
off the Principled BSDF's Roughness input. The socket then shows its stored value: 0.553 on the Mixamo clothing
and body materials. The doctor's are raised to 0.700 and 0.600 (obs P2 20:14). The link came from the
character's gloss image.

Tutorial 1 does the equivalent on its animal: Roughness 0 raised to 1.000 (obs 13:31), and replaces a broken
teeth texture with a plain material, #E7DFCD at Roughness 0.583, later darkened (obs 4:34, 1:58:48).

**Python (tested).** `ms.unlink_roughness(material, 0.553)`.

## 3. Arrow materials (tutorial 1, 2:05:38)

| Material | Base colour | Roughness | Emission | Used on |
|---|---|---|---|---|
| glowing | #E7280F | 0.500 | #FF6718 at strength 2.700 | "do this" arrows, every X |
| dark | #9F371D | 0.229 | none | "never" arrows |

All obs; the base colour was rechecked by the lead at 2:05:58.

Emission 2.7 is above the compositor Glare threshold of 1.0, so only the arrows bloom (inf from the two values).
In the tutorial's own viewport (2:25:50) and in the tested demo they read as pale salmon with a soft glow, not
saturated red: that is what these values give under AgX at this light level.

**Python (tested).** `ms.arrow_materials()` returns both.

## 4. The cut (tutorial 2 part 2, 52:42 to 1:12:43)

**Purpose.** A slot in a limb that follows a blade.

**Final set-up (obs).** Boolean modifier on the body mesh, placed after Armature. Operation Difference, Operand
Type Object, Solver Exact. The operand is a duplicate of the saw's guide bar, so it already follows the saw;
thickened in Edit Mode, scaled 1.125 on Z, Display As Bounds, hidden in the viewport. Cut faces take the
material in slot 1 of the body, a dark red (#9B0007, Metallic 0.674, Roughness 0.500).

**What is and is not there (obs, said 1:21:05).** Nothing about the cut is keyed; the arm key that lowers the
saw carries the cutter through. The leg never separates. There is no blood, particle or fluid.

**Order it was reached in.** A box cutter parented to the bar came first and cut poorly (said 56:44); it was
deleted and replaced by the bar copy.

**Common mistakes (obs).** Bounds display still shows a white slab in rendered preview. The slot was too wide,
then incomplete from the camera until the cutter was enlarged. Alt+H un-hid the cutter. At save the cutter's
render icon is still on, and no render of that shot is shown, so whether the slab appears in final frames is
untested: turn its render icon off.

**Version note (tested).** Blender 5.2's Boolean has solvers `FLOAT`, `EXACT`, `MANIFOLD` and a `material_mode`
of `INDEX` or `TRANSFER`. The slot-1 behaviour was not re-tested here.

## 5. Water (tutorial 2 part 4, 21:16 to 25:22, 35:19)

Principled: Base Color #FCFCFC, Roughness 0.000, IOR 1.500, Alpha 0.636, Transmission 1.000 lowered to 0.727.
Displace modifier with a Clouds texture (Size 0.25, Depth 2, Soft) at Strength -0.300; Subdivision 1 / 1; Shade
Smooth. No bump and no animated mapping: the ripples are static (obs).

Lowering Transmission, not raising Alpha, is what hid the foot under the surface (obs 34:58 to 35:19). An Ocean
modifier and a downloaded water material were both tried and dropped. Displace at 1.000 gave spikes.

Python (tested): `ms.water_surface(disc)`.

## 6. Fog (tutorial 2 part 1, 1:03:11 to 1:05:50)

A cube scaled round the whole set with BlenderKit "Ground Fog": Noise (Scale 3.7, Detail 15) mixed 0.720 with a
Linear Gradient into a Color Ramp (Ease, 0.178 / 0.862) feeding the Principled Volume's **Emission Strength**.
Density read as 0.000 at low legibility. So that fog glows rather than scatters (obs, with that one soft value).

Python (tested): `ms.fog_box(size, location, density, emission_strength)` builds a plain scattering fog with an
optional glow. **It is not that BlenderKit material.**

## 7. Smoke volume

Principled Volume, Color #FFFFFF, Density 20.000 on the smoke domain (obs P4 16:20 to 16:35). See
`simulation.md`.

## 8. Other small material edits seen

- Flat wall colours typed as hex; floor "Light Floor Tiling" from BlenderKit with Mapping Scale 0.500 for bigger
  tiles (obs P5 3:33).
- A gown made from a T-shirt: hem pulled down with proportional editing, colour through a Color Ramp from black
  to #495EFF (obs P2 1:16:46).
- A printed cheque: an image into Base Color on a small plane (obs P7 37:06).
- World: Background strength lowered to 0.600; or the Environment Texture unlinked so the HDRI stops lighting an
  interior (obs).

## Version differences (tested in 5.2.2)

- Principled inputs are named `Transmission Weight` and `Emission Color`. The scripts accept the older names too.
- The Mix node has several hidden sockets called A and B; pick the enabled ones after setting the data type.
- Colours typed as hex are sRGB; socket values are linear. `zc.hex_rgba("#E7280F")` converts.
