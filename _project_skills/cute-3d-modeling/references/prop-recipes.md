# Cute Room Prop Recipes (44-Asset Reference)

Distilled from all 44 modeling chapters of Andrew Woan's *Create a Cute Room Portfolio* (`0:04:03`–`3:16:24`). Every recipe pairs the manual Blender technique with its clean `bpy`/`bmesh`/`cute_kit.py` pattern.

## Table of Contents
1. [Room Shell, Window, Blinds, Floor Planks & Caps](#1-room-shell-window-blinds-floor-planks--caps)
2. [Desk Workstation, Monitor, Keyboard, Speaker, Headphones & PC Tower](#2-desk-workstation-monitor-keyboard-speaker-headphones--pc-tower)
3. [Chair, Drawer, Book, Pegboard, Shelves, Boxes, Frames, Mini Table, Piano & Mic](#3-chair-drawer-book-pegboard-shelves-boxes-frames-mini-table-piano--mic)
4. [Plants, Pots, Flowers, Woven Basket & Hanging Vines](#4-plants-pots-flowers-woven-basket--hanging-vines)
5. [Cute Characters (`Mr. Whiskers`, `Boba` Plushie) & Cozy Clutter](#5-cute-characters-mr-whiskers-boba-plushie--cozy-clutter)
6. [Clock, Outlets, Cords, String Lights, Sticky Notes, 3D Text & SVG Badges](#6-clock-outlets-cords-string-lights-sticky-notes-3d-text--svg-badges)

---

## 1. Room Shell, Window, Blinds, Floor Planks & Caps

- **Cutaway L-Room (`0:05:41`, `0:58:51`)**: Start from an open 3-face corner (floor + back wall + side wall) opening toward `(+X, -Y)`. Make sure face normals point inward so `SOLIDIFY(offset=-1.0, use_even_offset=True)` thickens outward without shrinking interior dimensions. Follow with `add_plump_bevel(width=0.025, segments=4)`.
- **Window Cutout & Blinds (`2:21:15`)**:
  1. Archive a copy of the un-booleaned shell into hidden `Modifiers_Backup`, apply `SOLIDIFY` on the active shell, cut the opening with a `BOOLEAN(DIFFERENCE)` box cutter, then bevel (`MITER_ARC`).
  2. Window frame: duplicate inner perimeter or build chunky 4-bar frame + cross divider + sill + tiny latch (`make_box` + `add_plump_bevel`).
  3. Blinds: top pelmet box + 6–10 horizontal thin slatted cubes (`ARRAY` along `-Z`) + 2 thin vertical string cords (`make_cord` / 8-sided cylinder) + cylindrical pull knob at the bottom.
- **Staggered Floor Planks (`3:10:13`)**: Subdivide floor footprint into rows, alternate full-width columns vs half-offset columns (`cols=3`), inset/delete `0.008–0.012 m` seam gaps, extrude thickness (`0.032 m`), apply scale, then `add_plump_bevel(width=0.006, segments=3)` with `harden_normals=True`.
- **Room Caps (`3:12:50`)**: Thick L-shaped top crown molding overhanging the upper wall rim slightly, plus matching bottom plinth molding; apply an inverted/cove bevel (`profile < 0.5`, e.g., `0.25–0.35`, 5 segments) on the outer upper edge for a cozy wooden cornice.

---

## 2. Desk Workstation, Monitor, Keyboard, Speaker, Headphones & PC Tower

- **Standing Desk (`0:11:43`)**: Thick rounded tabletop slab (`thickness ~0.07–0.09 m` for chunky look) + underside bevel; two pairs of T-column telescoping legs (`make_box` outer sleeve + slightly thinner inner column + wide rounded foot bar) placed symmetrically with `Mirror` or explicit offsets, snapped cleanly to `Z=0` floor/planks.
- **Monitor Riser (`0:18:29`)**: Elevated tabletop shelf (`~0.55 x 0.24 x 0.028 m`) + two angled/inset legs (`MIRROR` with `use_clip=True`), **delete hidden middle face before mirroring**, `add_plump_bevel(width=0.010, miter_outer='MITER_ARC')`.
- **Computer Monitor (`0:21:47`)**:
  - Stand: L-arm extruded from a tilted base plate (`inset` + `extrude`), thinned cleanly.
  - Display body: chunky bezel box, inset front screen face slightly asymmetrically so the **bottom chin is taller than top/side bezels** (classic cute iMac/pastel monitor silhouette), then extrude screen inward `-0.012 m`.
- **Table Pad (`0:25:13`)**: Very thin wide slab (`0.80 x 0.36 x 0.008 m`) with plump 3-segment bevel (`width=0.004 m`), seated flush on the desk top (`sink=0.0005`).
- **Cute Keyboard (`0:25:58`)**:
  - Single keycap: cube tapered slightly narrower on top (`0.82x` top face scale), plump rounded bevel (`segments=3`, `width=0.003`).
  - Layout: `ARRAY` rows & columns for standard 65%/75% keys, scale/widen spacebar, `Shift`, `Enter`, `Backspace` clusters, then seat inside a raised chunky keyboard tray (`inset` + `extrude` down) with rounded outer corners (`width=0.014`).
- **Round-Cube Speaker (`0:44:44`)**:
  - Never use a UV sphere (triangle pole pinching breaks bevels and smooth shading). Use `ck.make_round_cube(cuts=4, roundness=0.88)` and flatten bottom (`SZ=0` on bottom third).
  - On the front `2x2` or `3x3` quad patch, run `ck.cut_quad_circle_hole(..., guard_inset=0.008, extrude_depth=-0.025)` to form a smooth circular speaker cone + optional tiny central dome (`make_round_cube`).
- **Headphones & Stand (`0:47:19`)**:
  - Stand: beveled rectangular base (`inset` + shallow recess) + 12-sided cylinder stem + wide rounded rest cradle on top.
  - Headphones: two oval SubD ear-cups (`cube` or `round_cube` scaled on local Z, inset outer cushion ring) connected by a curved headband strip (curved `make_cord` or SubD arc shaped via proportional editing) resting directly over the stand's cradle.
- **Gaming PC Tower & Aquarium Fish (`0:59:46`, `5:00:26`)**:
  - Case: chamfered rectangular chassis (`SOLIDIFY` / cut front-corner bevel) with a side cutout for a `Glass` panel.
  - Internals: GPU bar (beveled slab + 3 tiny cylindrical fans with 6 tilted fan blades parented to fan hubs whose origins sit at exact spin centers), top/front case fans (`Fan_1`..`Fan_4`), curved liquid-cooler tubes (`make_cord`).
  - **Mini Aquarium / Fish (`5:00:26`)**: Cube + `Subsurf(2)` applied, select tail/fin faces, `inset` + `extrude` outward/back, scale fins thin, add second `Subsurf(2)` -> cute chubby fish inside a translucent `Water` block + tiny `Bubble` icospheres.

---

## 3. Chair, Drawer, Book, Pegboard, Shelves, Boxes, Frames, Mini Table, Piano & Mic

- **Chair (`1:21:08`)**:
  - Seat cushion: `plane` -> `SOLIDIFY` **above** `SUBSURF(2)` + horizontal bracing loops (`SX/SY`) + `shade_smooth` for a puffy biscuit cushion.
  - Backrest: plump `Subsurf(2)` rounded rectangle + curved spine bar connecting seat to back.
  - Swivel base: central 12-sided cylinder column -> 5 radial leg struts (or `ARRAY` via empty rotated `72°`) -> 5 tiny wheel casters (`10`-sided cylinders) touching `Z=0`. Place `Chair_Top` origin at the swivel post so Three.js can rock/spin it cleanly.
- **Drawer Cabinet (`1:31:17`)**: Outer box shell (`inset` front face -> `extrude` inward) + single drawer face with recessed top finger-pull slot -> `ARRAY` vertically (`count=3`, Z-offset) -> `add_plump_bevel` + `WEIGHTED_NORMAL`. (Check Face Orientation so the open recess has no inverted red normals!)
- **Stylized Book (`1:34:10`)**:
  - Page block: beveled/chamfered cream block (`make_box` + light bevel).
  - Cover: separate U-wrap shell (`plane` extruded around spine/top/bottom, spine loop pulled outward slightly), `SOLIDIFY(use_even_offset=True)` **above** `SUBSURF(2)`, plus tight bracing edge loops along spine corners. Stack 2–3 with varying pastel colors and `±5°` yaw twists.
- **Pegboard (`1:46:10`)**:
  - Tile: subdivide a square face (`3x3` or `4x4` grid), run `cut_quad_circle_hole(..., delete_inner=True)` on the center patch, add `SOLIDIFY`, delete outer hidden edge faces, then `ARRAY` in X and Z (`count=4x4` or `3x4`) with `use_merge_vertices=True`!
  - Pegs: 10–12 sided horizontal pins inserted into selected holes to support floating mini-shelves and hanging pots.
- **Floating Shelves (`2:33:04`) & Photo Frames (`1:52:40`)**:
  - Shelves: chunky beveled plank + 2 mirrored underside diagonal/vertical bracket pegs snapped against the wall.
  - Photo frames: miniature monitor-style beveled frame (`inset` inner face -> `extrude` back slightly for photo print recess) + folded rear kickstand leg when standing on shelves/desks.
- **Storage Boxes (`1:58:31`)**: Chunky beveled box body + slightly oversized overlapping beveled lid + small front label card (`make_box`), stacked 2–3 high under the desk with slight yaw jitter.
- **Mini Table (`2:41:48`)**: Rounded `Subsurf(2)` squircle tabletop with bracing loops + 4 chunky stubby SubD legs mirrored on X and Y.
- **Piano & 24 Keys (`2:13:34`, `2:37:21`)**:
  - Keyboard body: beveled wide chassis with front keybed recess (`inset` + `extrude` down) + crossed X-stand legs (`MIRROR` + angled cylinders/boxes) + side pitch/mod knobs.
  - Keys: 14 white keys + 10 black keys (`C1_Key`..`B2_Key`), each with origin set at the **back hinge edge** so pressing a key rotates downward cleanly around local X.
- **Microphone (`2:27:11`)**: Pill-shaped SubD capsule (`cube` + `Subsurf(2)` + 2 guard loops) + U-yoke holder (`cut` or curved strip) + small circular weighted desk stand (`12`-sided cylinder).

---

## 4. Plants, Pots, Flowers, Woven Basket & Hanging Vines

- **Flower Pot / Bowl (`0:34:12`)**: Open hollow box or 12-sided cup + `SOLIDIFY(use_even_offset=True)` + `SUBSURF(2)` + guard loop near rim + soil mound inside (`Subsurf` squashed dome).
- **Flowers & Buds (`0:34:12`, `1:59:31`)**:
  - Center disk + 5–6 plump SubD petals (`plane` extruded + pinched base + proportional-edit curl) arranged radially, rotated slightly irregularly.
  - Stems: thin curved `make_cord` tubes (`radius=0.008`) tucked into the soil dome.
- **Flower Basket (`1:36:58`)**: Tapered SubD bowl with upper rim lip (`guard` loop) + half-torus (`24` major segments, bottom half deleted, `RX 90`) seated into the rim + cozy cluster of 5–7 stylized blooms/tulips.
- **Hanging Plant (`1:59:31`, `2:49:51`)**:
  - Pot suspended by 3–4 thin `make_cord` ropes meeting at a wall peg/ceiling hook.
  - Trailing vines: 3D `NURBS`/`BEZIER` drape curves (`make_cord`) + a single modeled leaf (`Subsurf(1)` with slight center crease) multiplied along each vine using `ARRAY` (`fit_type='FIT_CURVE'`) + `CURVE` modifier! Vary leaf scale slightly along the vine for organic fullness.

---

## 5. Cute Characters (`Mr. Whiskers`, `Boba` Plushie) & Cozy Clutter

- **Mr. Whiskers (`1:14:33`)**:
  - Body: cube + `SUBSURF(3)`, squashed wider than tall (`scale=(1.2, 1.0, 0.95)` before baking) with a subtle lower-cheek loop cut so it sits like a chubby bean/loaf.
  - Eyes: tiny dark glossy `Subsurf(2)` ovals mirrored on X (`MIRROR` modifier), slightly sunken into the front face.
  - Ears: flattened rounded cones/triangles mirrored on X, slightly tilted outward.
  - Whiskers: `make_cord` (`3` short curves per side, mirrored on X, `radius=0.005`) protruding cleanly from each cheek.
  - Make **Baby Mr. Whiskers** by duplicating, scaling to `~0.6x`, and squashing slightly rounder.
- **Boba Plushie (`2:34:37`)**:
  - Cup: open-top `make_vessel_from_profile` or `Subsurf(2)` tapered cylinder/box with lower-taper loop cuts.
  - Lid: separate overlapping plump rim dome (`Subsurf(2)`) + wide diagonal chunky straw (`12`-sided beveled cylinder or `make_cord`) poking out off-center.
  - Face & pearls: tiny mirrored `Subsurf` oval eyes + curved smile tube (`make_cord`) + dark spheres/ovals embedded near the base (or textured pearls).
- **Coffee Mug (`1:19:50`)**: `16`-sided cylinder (inset top + extrude down + `add_plump_bevel`) + half-torus handle (`24` segs, inner vertices trimmed, `Ctrl+J` joined or parented cleanly) + dark coffee disk inside near rim.
- **Egg Rug (`2:30:55`)**: Organic wavy-edged `plane` (`6–8` perimeter vertices extruded irregularly) + extruded thickness + `SUBSURF(2)` in creamy white, topped with a squashed golden-yellow yolk mound off-center.
- **Slippers (`1:54:50`)**: Elongated SubD sole (`SOLIDIFY` + `SUBSURF(2)`) + arched open-back vamp strap over the toe box (`Subsurf(2)`), duplicated and offset at `~12°` casual angle on the floor.
- **Lamp (`2:31:46`)**: Lathe/extruded SubD teardrop base + open truncated-cone `12`-sided lampshade (`SOLIDIFY(use_even_offset=True)`).
- **Pizza Slice & Toppings (`2:42:48`)**: Triangular SubD wedge + thicker tubular crust rim along back edge + flattened disc pepperonis + hollow ring onions + thin curved basil leaf (`SOLIDIFY` before `SUBSURF`).
- **Soda Can (`2:47:12`)**: Bulky mid-section `16`-sided cylinder (proportional-edited barrel curve) + **double inset** on top (`inset` outer rim -> `inset` inner recess -> `extrude` down) + tiny beveled pull-tab on top.
- **Bowl of Eggs (`2:58:18`)**: `make_vessel_from_profile` wooden/ceramic bowl + 3 slightly rotated SubD oval eggs nested inside.

---

## 6. Clock, Outlets, Cords, String Lights, Sticky Notes, 3D Text & SVG Badges

- **Wall Clock (`2:40:24`)**: `16`-sided flat cylinder rotated `RY 90` against wall, front face inset + extruded inward to form chunky outer bezel, thin beveled `Hour_Hand` and `Minute_Hand` with origins set strictly at the center pin (`12`-sided cylinder cap).
- **Wall Outlet & Plugged Cords (`2:58:47`, `3:11:58`)**: Thin wall plate (`bevel`) + recessed dual sockets (`inset` + `extrude` inward) + chunky cylindrical plug body (`12`-sided) from which `make_cord` cables drape down smoothly along the wall and floor.
- **Hanging String Lights (`3:05:15`)**: Catenary `make_cord` draped between two wall points + 6–8 miniature `Subsurf(2)` teardrop bulbs with tiny dark socket collars suspended along the curve.
- **Sticky Notes (`2:34:24`)**: Tiny thin planes extruded `0.002 m`, lightly tilted (`±4°–12°`) and peeled slightly off the wall by tilting one bottom corner forward.
- **3D Text (`3:00:34`)**: Use `make_3d_text(to_mesh=True)` which converts `FONT` -> `MESH` and runs `bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)` — stripping `~7,000+` overlapping glyph vertices cleanly before beveling/baking.
- **SVG Social Logos (`2:37:42`)**: Import clean SVG (`File -> Import -> Scalable Vector Graphics`), set curve `extrude` + `bevel_depth`, convert to mesh + `remove_doubles`, and mount on chunky beveled wooden/pastel backing plaques.
