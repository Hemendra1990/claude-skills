# The stickman rig (rig.tsx)

Drawn facing right in local units (height 1, feet at 0,0) and mirrored for `dir: -1`. Limbs: [upper absolute angle, lower bend];
0 = hanging down, +90 = toward the facing side, 180 = up. Proportions: thigh/shin 0.25, torso 0.255, arms 0.165/0.16, head radius
`headR` (0.13 default; 0.15 big-head).

## Looks (plan.json `cast`)
`style` "tube" (white body with black outline, the Flow-stickman look) or "line" (classic single stroke); `shirt` (torso + arms),
`pants`, `body`, `line`, `head` colours; `hat`: cap, tophat, bowler, turban, hardhat, crown (+ `hatColor`); `hair`: tuft, spiky, bun,
long, bald (+ `hairColor`); `glasses`, `tie` (colour), `dress` (colour, a skirt triangle), `beard`, `mustache`; `scale` = height per
unit below the horizon (1.1 adult, 0.75 child). Give every recurring character a distinct shirt colour + one accessory, and keep
it for the whole film. Render the cast with the `PoseSheet` composition (edit its LOOKS list) for the gate.

## Poses (`pose` in a key)
stand idle talk talk2 point pointUp pointBack wave think shrug cheer scared shock facepalm handsHips crossArms sad sit sitTalk kneel
crouch lie fall push carry phone read dance; locomotion: walk run sneak (moving keys; stride from distance, no skating).
Poses blend over 0.3 s from the previous key. Idle motion (breathing, gesture loops) is built into each pose.
Add a pose: one line in `POSES` returning `S({...})`; `stick_plan.py check` reads the names from rig.tsx.

## Expressions (`expr`)
neutral happy sad angry scared (sweat drop) surprised think smug. Eyes blink every 2.5-4.5 s (seeded per actor), `look` -1..1 moves
the pupils. Mouth: `talk: true` flaps it; a character voice uses `voice: "<SPEAKER>"` on the track and `mouth.json` from
`cartoon-3d-long/scripts/lipsync.py` (copied into props by resolve).

## Placing actors
- Keys give FEET position at rest: `x` 0..1 of frame width, `y` 0..1 of height. Read them off `layers/<bg>/grid.jpg`.
- Height = `scale` x (y - horizon) of frame height unless `h` is set. Set `horizon` per background (eye level; street 0.6, room 0.5).
- Movement: two keys with different x/y and a locomotion pose between them. Off-frame entrances: x -0.15 or 1.12.
- Depth: resolve samples depth just above the feet, picks the band, z, and an occluder; the actor sits between layers.
- Night / coloured light: `actorTint: [r, g, b]` on the background (night [0.62, 0.74, 0.92], golden [1, 0.94, 0.84], lamp-lit
  [1, 0.92, 0.8]). Never `hue-rotate` (it recolours costumes).
- A soft contact shadow is drawn under the feet automatically.
