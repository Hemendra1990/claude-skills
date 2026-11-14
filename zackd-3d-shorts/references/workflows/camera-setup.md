# Camera

## Lens and format

| | Tutorial 1 | Tutorial 2 |
|---|---|---|
| Focal length | 25 mm, kept after trying 50, 24, 19, 23 (obs 15:43 to 16:06) | 50 mm in every shot where the tab was opened (obs) |
| Clip | 0.1 to 100 m | 0.1 to 1000 m |
| Depth of field | off until the end, then on: Focus on Object = an Empty, F-Stop 1.6 after trying 2.8, 0.7, 0.8 (obs 1:57:46 to 1:58:18) | off |
| Passepartout | 1.000, so everything outside the frame is black (obs 14:21) | not changed |

**The lens is never keyed in either tutorial.** Every "zoom" is a dolly: the camera object moves (obs, all
segments).

A 9:16 frame is narrow. Tested: a 25 mm lens sees 4.05 m across at 5 m. Use `cc.frame_width_at(cam, distance)`
when placing subjects.

## Posing and keying the camera

**Tutorial 1 (obs 13:40 to 14:03, 23:09 to 26:18).** Numpad 0. In the N panel > View, tick Camera to View. Fly
the viewport to the framing. Key with K > Location, Rotation & Scale, or turn on Auto Keying and just move.
Untick Camera to View when finished, or the next orbit moves the camera.

**Tutorial 2 (obs).** Select the camera, G then Z twice to slide along its own axis, R to re-aim, I to key.
Part 5 uses Lock Camera to View instead.

**Retiming.** Keys are dragged in the Timeline until the move feels right; tutorial 1 moves one key from 68 to
78 to 83 and later to 79.

**Python (tested).**

```python
cam = cc.add_camera(lens=25.0)
cc.dolly_keys(cam, [(1, (0.6, -6.4, 4.2)), (40, (-0.4, -4.6, 1.5)), (62, (-0.4, -4.6, 1.5)),
                    (96, (1.3, -3.3, 1.25))], look_at=(0.0, 0.3, 0.75))
cc.focus_on(cam, focus_empty, fstop=1.6)
```

Repeating a location on two frames makes a hold, as tutorial 1 does between frames 102 and 139.

## Key layouts that were readable

**Tutorial 1, one take, 13 keys, 25 mm (obs; the framings are descriptions, the transforms were never shown).**

| Frame | Framing |
|---|---|
| 1 | straight down, close on the animal's back |
| 25 | straight down, wider |
| 54 | low, along the ground |
| 79 | low three-quarter close-up of the head |
| 102 to 139 | tighter on the head, held |
| 156 | wide, both characters |
| 180 | pushed in on the struggle |
| 196, about 209 | toward the head and hands |
| 234 | drift to the side |
| about 255, about 287 | re-keyed off screen |

That is a new framing every 1 to 2 s, with one 1.5 s hold.

**Tutorial 2 (obs).** Frames only for shots 1, 5 and 6; full transforms for shots 2, 3, 4 and 7 are in
`video-analysis/tutorial-2.md` section 5.8.

| Shot | Key frames | Pattern |
|---|---|---|
| 1 | 1, 20, 40, 130, 165 | wide, nudge, close and hold, wide |
| 2 | 1, about 31, about 63, about 100 | two-stage push |
| 3 | 1, 50, 100, 150 | push, rise, slow drift |
| 4 | 50, about 120, 200 | push to the leg, drift |
| 5 | 1 = 15, 25 = 35, 45 with Bounce | two kicked push-ins |
| 6 | 20, 50, 86, 110, 148 | man, money, man |
| 7 | 1, 20, 40, 60, 100 = 130, 160 | push, hold, tilt up, pull back, swing to the other man |

A drift key at the very end stops the camera from freezing dead (obs P3 15:21, P4 36:14).

## Track To (tutorial 2 part 7, 17:49 to 25:26)

**Purpose.** Keep a small moving thing centred while the camera pushes in, then let go of it.

**Steps (obs 19:08).** Object Constraints > Track To. Target = the object. Track Axis -Z, Up Y. Key Influence
1.000 at f30 and 0.000 at f40 (obs 23:35, 23:42); the camera then tilts up to the face.

**Why (obs P7 18:20).** Two hand-placed keys drifted off the target between them.

**Python (tested).** `cc.track_to(cam, target, influence_keys=[(30, 1.0), (40, 0.0)])`.

## Shake

**Tutorial 2 uses the Camera Shakify extension (obs P1 26:13 to 28:14).** Camera data tab > Camera Shakify > + >
choose a preset > lower Influence while playing back. It plays back recorded camera motion through constraints
and adds an excluded collection `CameraShakify.v2`.

| Shot | Preset | Influence | Scale | Speed |
|---|---|---|---|---|
| 1 bike | Bike On Gravel (2D) | 0.02 (tried 1.00, 0.50, 0.01, 0.05) | 0.10 | 1.00 |
| 6 money | Investigation | 0.05 | 1.00 | 1.00 |
| 7 office | Investigation | 0.06 (tried 0.05, 0.08) | 1.00 | unk |

Defaults are far too strong (said P1 27:00). Tutorial 1 uses no shake.

**On this Mac the extension is not installed.** Two choices:
- Install it: Preferences > Get Extensions, search "Camera Shakify" (the listing is seen at P1 26:22). Then use
  the table above as is. `cc.shakify_available()` reports whether it is enabled.
- Use `cc.add_shake(cam, strength, scale)`. **This is my substitute**: Noise modifiers on the camera's location
  and rotation curves. The Shakify numbers do not carry over. Tested: strength 0.02 at scale 10 gives a wobble
  of under a millimetre a frame, a gentle handheld. Tune by eye.

**Common mistake (obs P6 4:24).** In a reused file the Shakify constraints stop the camera being re-placed.
Delete the two constraints, then the keys.

## Common mistakes

- Keying the camera while another object is in Pose Mode fails with "Nothing selected to key"
  (obs T1 23:09). Go to Object Mode and select the camera.
- Leaving Camera to View on, then orbiting.
- Moves that are too fast; both artists spread keys apart after watching playback.
- Judging timing from slow playback. Tutorial 1's viewport ran at 6 to 13 fps, so its timing was set too slow
  (obs). Switch to Solid shading for timing passes, or render a low-resolution preview.
- Depth of field at f/1.6 with a wide lens is mild; do not expect strong background blur at 25 mm (tested).
