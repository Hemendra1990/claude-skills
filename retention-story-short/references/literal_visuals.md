# Show every line (user rule 2026-11-09)

The user's verdict on the hedge short v1: correct but generic shots under vivid lines. Their notes: "when the dialogue says 14 thousand,
you must show a cinematic drone view of the people", "every day and night: show day and night light rotating", "the giant hedge: dramatic
low-angle reveal", "London to Constantinople: cinematic travel sequence", "hunting for salt: show salt", "make each scene moving". After
the rebuild: "Looks good now."

## The rule
Every spoken line, above all in the first 12 s, gets its own literal picture that moves. Write the picture next to each line in `shots.md`
before building. If a line names it, the viewer sees it:

| The line says | Show it | Recipe below |
|---|---|---|
| a number of people or things ("14,000 men") | a drone pass over that crowd, rising to the horizon | Billboard crowd |
| time passing ("every day and every night") | a time-lapse: sun sets, stars and moon, dawn | Time-lapse light |
| a size or the hero object ("one giant hedge") | a low-angle reveal from behind people looking up; build the object to look like its name | Hero object, Low-angle reveal |
| a distance or places ("as long as London to Constantinople") | a travel sequence: place A, fast flight, place B | Travel sets |
| a substance or prop ("hunting for salt") | a close-up of the thing itself, moving (pouring, spilling) | Pour |

Accept a few extra hidden cuts for these (the hedge went from 4 to 6 hard cuts and lost one scorer point, 20 to 19; the user preferred it).
Lines are short: "London ... to ... Constantinople" was 1.5 s, so each place gets 0.5-1 s and the flight about 0.4 s.

## Recipes (working code: `elephants-bees/src/videos/hedge/`, world.ts + story.ts + HedgeShort.tsx)

**Billboard crowd (thousands of people, cheap).** Draw the rigged character in 2-3 posed variants once into a canvas atlas
(`person(g, who, pose)` per cell, scale 0.34 of the 1100 x 1350 person box), one `InstancedMesh` of planes per variant with the UVs shifted
to its cell, `alphaTest` 0.5, NOINK layer, `frustumCulled = false`. Each frame set every instance's matrix to its position with yaw
`atan2(cam.x - x, cam.z - z)` (about 1,000 instances updates in well under a frame). Tint with the light's card colour. Skip spots where
live rigged actors stand. `world.crowd`.

**Time-lapse light.** Extra presets with the sun moving across the sky (`tlDusk` az 2.9 el 0.1, `tlNight` storm 0.85 with stars, `dawn`
low from the other side), keyed 10-18 frames apart on the words "day", "night", the next word. Add sun and moon discs: unlit spheres
(colour above 1 so they bloom) placed at camera + light direction x 1000 each frame, sun when storm < 0.45, moon when storm > 0.55. Point the
drone so the horizon and the sun's path are in frame (look nearly level, not down at roofs).

**Hero object built to its name (the "giant thorn hedge").** Instanced green lumps read as broccoli, not thorns. What worked: a continuous
wall from a rounded profile swept along the line, vertices displaced by layered sines for an organic surface, leafy canvas texture;
over it, hundreds of woody arches (`CatmullRomCurve3` -> `TubeGeometry`, merged with `mergeGeometries`) overlapping on both faces, ribs
over the top, a thorn tunnel at the gate, big pale spikes as one `InstancedMesh` of cones pointing out from each arch, heart-shaped leaf
planes (alpha canvas texture) instanced along the arches. Dense within 70 m of the action, sparse beyond. `wallSeg()`, the thorns block.

**Low-angle reveal.** Camera 0.4-0.5 m high and 2-3 m from the base, look up about 30 degrees, fov 60-62, a slow roll. Put two kids'
heads in the lower third, on the camera's line of sight (the portrait frame is only about 19 degrees wide each side); keep adults out of
the foreground or they cover the object.

**Travel sets.** Build the far places as their own small world far from the main one (z = 3000): landmarks from primitives (clock tower
with clock-face canvas texture, river, arched bridge; a great dome with half domes and minarets, the strait with sails), the hero object
running through all of it. Hide the set unless the camera is near it. Move the sky dome to the camera each frame, or the far set renders
against black. Cut hidden in the sky: tilt up until the frame is all sky, cut, start the next place looking up and tilt down.

**Pour.** A 3D sack on the ground (not the 2D prop on a card), 300 instanced tiny boxes with emissive white material on looping
parabolas from a hole, and a cone heap that grows; flicker the emissive for sparkle. Camera close and low (1.0-1.3 m, 2.5 m away).

## Checks that caught faults on this short
- Faces at the bottom edge: extras within 2-3 m of a moving camera become half-faces at the frame edge. Check the bottom of every frame.
- A quad card standing within about 2 m of a wall gets its head buried in the wall's lumps or spikes.
- On a camera looking +z, design-left on a card is world +x and appears screen-left; work out where the head lands before framing.
- Instanced lumps with random rotation on all three axes stand squashed shapes on end (tall green slabs): rotate around y only.
- Big rounded crowns and cactus pads on a hedge read as mushrooms and balloons: remove what does not say "thorns".
