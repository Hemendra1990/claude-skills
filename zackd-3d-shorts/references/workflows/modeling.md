# Modelling: the little that the tutorials build by hand

Neither tutorial models a character or a detailed prop. Everything below is a few edit-mode operations on a
primitive. Anything more complex is a library asset.

## Cyclorama (tutorial 1, 9:14 to 10:32)

**Purpose.** A floor that curves into a back wall, so the set has no corner and no horizon.

**Steps (obs).**
1. Shift+A > Mesh > Plane. Scale it up (S).
2. Edit Mode: select the back edge, E then Z to extrude it up (about 17 m read at 9:34).
3. Object Mode: Ctrl+A > Apply the transform, so the bevel is even (said 9:47).
4. Edit Mode: select the corner edge, Ctrl+B to bevel. Width 5.73 m, Segments 7, Shape 0.500 (obs 10:08).
5. Ctrl+R for loop cuts across it (7, obs 10:28).
6. Drag a grid material on. Tutorial 1 uses BlenderKit "Blueprint Grid" and changes its group Scale from 16 to
   -0.900 (obs 12:21). Floor Roughness 0.826 (obs 15:10).

**Second version (23:59 to 24:47, obs).** A cylinder (32 vertices, radius 1 m, depth 2 m), Shade Auto Smooth,
scaled up, top face deleted, transform applied, bottom rim bevelled (width 3.87 m, 5 segments). The same
material, switched to Object coordinates. This bowl replaces the plane, which is only hidden.

**Python (tested).** `demo_scene.cyclorama()` sweeps the same profile directly and writes UVs in metres. Its grid
material is a stand-in: the BlenderKit group's inside was never shown.

**Common mistake (obs 2:25:36).** The first plane was hidden in the viewport only. It still rendered and covered
an arrow. Turn off the camera icon as well, or delete it.

## Room corner (tutorial 2, parts 2, 3, 5, 7)

**Steps (obs).** A plane for the floor (scale about 5 to 10). Duplicate it, rotate 90 degrees on X, move it back
for a wall; or select a floor edge and extrude up. Extrude a second wall along X or Y when the camera swings.
No ceiling. Wall colours are flat Principled: #86BEE7, #53A0E2, #8DA6E7, #AEA7E7, #4967C4 (obs).

**Window (obs P3 3:28).** Select a wall face, Inset (0.2259 m read), delete the inner face. Frame it with four
scaled cubes. Put an HDRI or a tree asset behind it.

**Common mistake (obs P7 39:27).** A camera move revealed a side with no wall. Build walls after the camera is
keyed, and check the whole move.

## Plaster wall (tutorial 2 part 5, 5:16 to 6:30)

Subdivide the wall 30 cuts. Add a Displace modifier with a new Clouds texture (Size 0.09, Depth 2), Strength
0.010. Add Subdivision Surface (viewport 1, render 2) and move it above Displace. Shade Smooth. Strength 1.000
wrecked the wall (obs).

Python (tested): `ms.rough_wall(wall)`.

## Slatted blind (tutorial 2 part 7, 35:08 to 36:50)

Inset a wall face, extrude it in, Separate > Selection, move it into the room, Ctrl+R 7 cuts, add a Wireframe
modifier (Thickness 0.02 m, Replace Original, Even), clear its material slot. The sun goes behind this wall so
light falls through the slats (obs).

Python (tested): `ms.window_blind(plane)` adds the modifier; make the cuts first.

## Basin (tutorial 2 part 4, 4:02 to 5:53)

Circle, extrude up (E Z), fill the bottom (F), 7 loop cuts, scale four alternate loops in (0.8411 read mid-drag)
for ribs. Subdivision Surface 2 / 2, Shade Smooth, bevel the rim 0.0339 m, Solidify -0.04 m with Offset -1.0 and
Rim Fill (obs). Vertex count and height were not readable.

## Arrow slab (tutorial 1, 1:59:46 to 2:01:31)

**Steps (obs).** Plane (2 m). Loop cuts (2, 1, 1) to mark the shaft and the head line. Two knife cuts (K) for
the point. Select the arrow's faces, Select > Invert, delete the rest. Extrude down 0.045638 m. Scale the object
to 0.292 (never applied). Set Origin > Origin to Center of Mass. Duplicate with Shift+D for each further arrow.

**X mark (obs 2:06:54 to 2:09:12).** Shift+A > Text, type X, Geometry > Extrude 0.03 m, scale 0.540, rotate 90
degrees on X to stand it up, Ctrl+P > Object to its arrow.

**Python (tested).** `gx.make_arrow()` builds the slab from an outline; the outline's proportions were not
readable in the video, so they are parameters. `gx.add_x_mark(arrow)` adds the X and cancels the arrow's heading
so the X faces the camera side.

**Common mistakes (obs).** Auto Keying was on while modelling and wrote keys on the new mesh (2:01:11). Each
Shift+D copy inherits the original's keys, which have to be deleted (2:15:29). A spare text object was left
loose in the scene (2:12:06).

## Towel plane (tutorial 1, 1:34:32 to 1:36:50)

Place the 3D cursor on the target with Surface Project snapping. Plane (2 m), scale to a towel shape, move it
above the head. Loop cuts (3, 1, 4), then Subdivide three times (obs). The final vertex count was not readable.
See `simulation.md` for the cloth.

## Linked duplicates (tutorial 2 part 5, 8:16 to 8:36)

Select the asset's Empty and its children, Alt+D instead of Shift+D, then move. Copies share one mesh, so three
piles of money cost one (said 8:17).

## Water disc and smoke emitter

A circle, Face > Grid Fill, subdivided, lowered into the bowl (water, obs P4 21:16). A duplicate of the basin's
bottom face, separated and shrunk inside it (smoke emitter, obs P4 14:22). Materials and physics are in
`materials-and-shaders.md` and `simulation.md`.
