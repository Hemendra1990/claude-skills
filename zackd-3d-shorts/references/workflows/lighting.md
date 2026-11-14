# Lighting

**Method in both tutorials (obs).** Keep a camera pane in Rendered shading. Add one light, drag it in an
orthographic view while watching that pane, type its power, repeat. No three-point formula is named. Positions
were set by eye and almost never shown as numbers, so every recipe below gives power, colour and size as read,
and leaves placement to you.

## Recipe A: flat and bright (tutorial 1, 12:33 to 16:11)

**Purpose.** The even, soft-shadowed look of a studio cyclorama.

| Item | Value | Grade |
|---|---|---|
| Default lamp | deleted | obs 12:42 |
| HDRI | tried at strength 0.300, then unlinked | obs 14:41 to 14:47 |
| Sun | Strength 9.070, Angle 10.3 degrees (tried 20 and 4.03), Shadow on, white | obs 15:28 to 15:36, rechecked |
| World | new World, Background Strength 11.300 (reached by trial: 6.6, 14.2, 16, 38.6, 30.6) | obs 16:11 |
| World colour | not readable; the swatch looks like Blender's default grey | unk |
| Sun rotation | never shown | unk |

The sun's Angle sets shadow softness: a smaller angle gives a sharper shadow that reads on the floor (said 15:17).

**Python (tested).** `ls.recipe_flat_bright(sun_rotation_deg=(48, 0, 28))`.

**Expected look.** Bright pastel set, soft blue-tinted shadows. Checked against the tutorial's own render
(2:29:20): the floor there is a light blue with pale lines, and dark subjects stay well exposed.

**What follows from these levels (tested, mine).** A sun this strong with a world this bright washes out
mid-bright colours under AgX. In the demo an orange of #D9824A rendered pale peach; #B5561F held. Choose darker,
more saturated base colours than look right in the picker, and judge them in a render.

## Recipe B: outdoor, warm (tutorial 2 part 1, 28:38 to 33:16, 1:06:02)

| Light | Type | Power | Colour | Size | Parent |
|---|---|---|---|---|---|
| `Sun` | Sun | 0.600 | #FFBA45 | 0.526 degrees (default) | none |
| `Area` | Area, square | 20 W, lowered to 10 W once fog was added | white | 1 m | the bike's Empty |
| `Point.001` | Point | 20 W | white | radius 0.58 m | the bike's Empty |
| World | BlenderKit HDRI | Background 1.0 lowered to 0.600 | | | |

The two small lights are parented to the vehicle, so the rider stays lit as it travels (obs). All obs.

**Python (tested).** `ls.recipe_outdoor_warm(hdri_path, fill_parent=bike_empty)`.

## Recipe C: interior (tutorial 2 parts 2 and 3)

Blocking pass (obs P2 5:58): Point 100 W with radius 1.63 m over the bed, Sun 0.500 white. The HDRI lit the room
badly, so its link to the Background colour was removed (obs P2 5:43 to 5:46).

Final pass (obs P2 1:11:03 to 1:12:43, positions from P3 22:40):

| Light | Type | Power | Colour | Size | Position |
|---|---|---|---|---|---|
| `Area` | Area, square | 50 W | white | 1 m, object scale 2.570 | overhead; X 0.50, Y 0.05, Z above 2.2 |
| `Area.001` | Area, square | 50 W | #FFBB0A | same | camera side; 2.7307, 0.050334, 2.8861, rotated 63.608 degrees on Y |
| `Point.001` | Point | not read | not read | not read | at the cut: 0.90385, -0.27978, 1.4793 |

**Python (tested).** `ls.recipe_interior(key_at, warm_at, subject)`.

## Other shots (tutorial 2, all obs unless marked)

| Shot | Lights |
|---|---|
| 4 basin | Area 50 W, scale 2.176, rotated 55.239 degrees on X at (-0.18, -1.83, 1.79); Sun 1.000 #FFDC95; HDRI at 1.000 |
| 6 money | Sun 1.500 #FFFDC7; Area 100 W; Point 100 W with radius 2.17 m low between table legs; Area 50 W in front of the face |
| 7 office | Sun 5.000 #FFF0B5 behind the slatted window; two Areas 50 W above the desk, one each side, tilted about 42 degrees; an office HDRI |

## Rules of thumb that the tutorials demonstrate (obs)

- A warm key and a white or cool fill. Every warm light is a yellow-orange between #FFBA45 and #FFFDC7.
- Area lights are left at 1 m and enlarged by scaling the object, which softens them.
- A hard shadow under furniture is cured with a large-radius point light placed low (P5 14:43).
- A light for one detail (the cut) is small and placed right at it.

## Common mistakes (obs)

- **Previewing with Scene World off.** The viewport then uses a built-in HDRI that never renders. Turn Scene
  World on in the shading popover before judging light (P5 1:23, P7 41:22).
- **HDRI as the only interior light.** Flat and wrong-coloured; disconnect it or add real lights (P2 5:43).
- **A plain cube round the set blocks the world light** until a volume material is on it (P1 1:03:11).
- **Glow leaking through gaps between ground tiles**; the tiles were nudged down (P1 1:06:13).

## Troubleshooting

| Symptom | Check |
|---|---|
| Subject washed out | base colours too bright for the light level (recipe A); lower them, not the lights |
| Render darker than the viewport | Scene World was off in the viewport |
| Subject goes dark as it moves | parent the fill lights to its mover |
| Speckled white dots on a character | a gloss map driving Roughness; see `materials-and-shaders.md` |
