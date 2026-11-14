# Animation

Both tutorials animate by hand, pose to pose, in the Timeline. Neither opens the Graph Editor or the Dope Sheet's
curve tools; neither uses drivers. Tutorial 1 keys IK controls on a Rigify rig with Auto Keying. Tutorial 2
rotates FK bones on stock Mixamo rigs and presses I.

**No pose is recoverable from either video.** Bone rotations never appear in a panel. What is recorded is the
method, the controls used, and the frames the keys sit on.

## 1. Free the rig first

**Purpose.** Stop an imported clip overwriting hand poses. A Mixamo clip has a key on every frame for every bone.

**Steps (obs T2 P1 12:24, P2 24:26, P3 1:21, P7 12:40).** Pose Mode. Select the bones you will pose (A for
all). Hover the Timeline, A, X > Delete Keyframes.

**Variations seen.** Delete only the arm chains and keep the idle breathing on the spine (P2). Delete everything
after a frame to freeze a pose (P2 48:42). Slide the whole clip later to make room for hand-keyed poses first:
+99 frames in P7 16:36. Keep the clip and start the shot later (P5 starts at f20).

**Pitfall (obs P3 1:33).** The Timeline shows only selected bones, so a delete with one bone selected clears
only that bone.

**Tutorial 1's rig (obs 34:36 to 36:22).** The Human Generator stock rig is FK and was abandoned; its
"Generate Rigify Rig" gives IK controls. Generating it discards any pose already made.

**Python (tested).**

```python
ah.delete_keys(armature, "LeftArm")                 # paths containing a bone name
ah.delete_keys(armature, frame_min=96)              # everything after a frame
ah.shift_keys(armature, 99)                         # move a clip later
```

## 2. Block pose to pose

**Tutorial 1 (obs 36:37 to 49:27).**
1. Key every bone once in a neutral stance and drag that column to frame -6, leaving frame 1 free.
2. Turn Auto Keying on.
3. At each stop move two to four controls with G, sometimes R: `torso`, `chest`, `head`, `hand_ik.L/R`,
   `foot_ik.L/R`.
4. Travel by moving `torso`; `root` is used once, to slide the whole figure in.
5. Where a limb must stay put, press I on it unchanged, so it has a key on that frame too.

Stops fall every 6 to 12 frames: 1, 11, 18, 24, 29, 35, 42 for the first step (obs). A planted foot gets a key
at every stop, with a hold bar between identical keys (obs 43:33 to 45:18).

**Tutorial 2 (obs P2 27:58 to 44:32).** Go to a frame, rotate bones with R in an orthographic view (R twice for
trackball, X X or Y Y for a local axis), press I. Key the start pose before the later one, or the bone drifts
from frame 1 (obs P2 36:55).

**Key layouts read (obs).**

| Action | Frames |
|---|---|
| T2 doctor pulls a cord twice | right arm 1, 12, 19, 37, 50, 55, 65 |
| T2 doctor reaches and grips | 65, 80, 95; saw descends 95 to 150 |
| T2 doctor holds, nods, turns | all bones 1 = 60, turned at 90; neck 20, 40 |
| T2 officer lifts a cheque | holds 1 to 60; arm 60 to 80; forearm 77, 90, 93, 96; neck 80, 95, 118, 138, 156 |
| T1 jump onto the animal | hold to 129, slide at 134, crouch at 139, landing at 149; no key in the air |
| T1 struggle | torso about 139, 149, 158, 164, 171, 175, 183; hands re-seated every 5 to 10 frames |
| T1 release | hands off 243, 253; lean back 264; standing 272; step off 280 |

**Python (tested).** `ah.key_pose_bone(armature, "hand_ik.L", frame, location=...)`,
`ah.hold(obj, from_frame, to_frame)`.

## 3. Retime in the Timeline

All obs. Select key columns and: **G** to slide, **S** to stretch about the playhead, **Shift+D** to copy a
column (a hold or a return to an earlier pose), **X** to delete. Both artists retime repeatedly after playback.

**Interpolation is changed only twice in ten hours of video.**
- **V > Vector** on the bike and wheels, for constant speed; the default eased in and out (said T2 P1 17:23).
- **T > Bounce** on pop-ins and camera kicks (T2 P6 10:44 to 17:07).

Everything else keeps Blender's default.

**Python (tested).** `ah.set_handles(obj, "VECTOR")`, `ah.set_handles(obj, interpolation="BOUNCE")`. Tested: with
Vector handles an object keyed 0 to 108.1 m over 180 frames is at 53.75 m on frame 90.

## 4. Contact without constraints

Tutorial 1's hands are never attached to the animal. `hand_ik.L` and `hand_ik.R` are re-posed every 5 to 10
frames to stay on it (obs 1:11:02 to 1:13:27), and corrected again on frames 148 to 253 once the towel is baked
(obs 1:49:12). It is quick, and the artist says it is rough.

Tutorial 2 fixes a hand sinking through a desk with four in-between keys (obs P7 29:11 to 30:08).

## 5. Move a whole character with a parent empty

**Purpose.** Move a posed character without re-posing it.

**Steps (obs T2 P2 45:14, P6 17:42).** Shift+A > Empty at the feet. Select the rig, then the empty. Ctrl+P >
Object. Key the empty. In part 1 the bike's own Empty carries the rider, the camera and two lights.

**Pitfalls (obs).** Feet slide while the empty moves; the slide is kept to 30 frames and hidden under a fast
camera move (said P2 50:43). Children follow rotation too, which swung the camera when the bike was turned
(P6 2:52): unparent the camera first.

**Python (tested).** `ah.parent_keep_transform(child, empty)`. It updates the view layer first; without that, a
rotation set a line earlier is silently lost. That bug hid the frost effect in the first demo.

## 6. Shipped clips in the NLA (tutorial 1)

**Purpose.** Use an asset's ready-made actions for big moves and hand-key the rest.

**Steps (obs 16:55 to 18:26, 26:46 to 29:41).** Open the NLA editor. Tick the track's checkbox, unlock it, drag
the strip to its cue frame. Split Strips (Y) at the playhead and delete what is not wanted. Extrapolation Hold
keeps the last pose.

| Strip | Frames | Use |
|---|---|---|
| head-up idle clip | 69 to 120, Hold | head rises and roars |
| reaction clip | 263.0 to 293.3 | recoil at the release |
| hand-keyed tail | 2 to 77, Hold | sway |

**Why short clips (said 27:31, 1:05:29).** Two butted strips jumped, and a clip's last frame would not blend
into hand keys.

**Pitfalls (obs).** A key at frame 116 held the jaw open on every earlier frame until a "shut" key was added at
110 (32:13 to 32:41). Keys in the active action override lower NLA strips for that bone on every frame, which is
the likely reason early tail motion went missing and had to be re-keyed (1:31:27; the cause is the
consolidator's inference).

## 7. Vehicles (tutorial 2 parts 1 and 6)

**Travel (obs P1 15:45 to 18:28).** Key the vehicle's Empty at the first and last frame (f1 and f180, 108.1 m on
Y), then V > Vector.

**Wheels (obs P1 19:50 to 23:18).** Alt+P > Clear and Keep Transformation on the rim. Object > Set Origin >
Origin to Geometry on the tyre. Ctrl+P the rim to the tyre. On the last frame R, X, X (local X) and type the
angle; key; Vector. Read: 2070.95 and 2037.51 degrees over 180 frames.

**Those angles are by eye (inf, tested arithmetic).** A wheel of 0.3 m radius needs about 20,646 degrees to roll
108.1 m; the tutorial's value is roughly a tenth of that. The radius was never shown, so the factor is an
estimate, but the spin is not tied to the distance. `ah.wheel_degrees(distance, radius)` gives the true figure.

**Pop-in and wheelie (obs P6).** Scale and height keys with Bounce (bike f1, 2, 10, 30; rider f24, 25, 36, 55);
a master empty keyed f55, 62, 80 for the ride-off, with rotation for the front wheel lifting.

**Python (tested).** `ah.spin_wheel(wheel, 1, 180, 2071)`.

## 8. Hold a prop in a hand: Child Of

**Steps (obs T2 P2 26:38 to 27:00, P7 15:53).** Pose prop and hand on the first frame. Select the prop. Object
Constraints > Child Of. Target = the armature, Bone = the hand bone. Clear Inverse, then Set Inverse.

Influence is never keyed in either use: the prop stays with one character for the whole shot. No hand-over is
shown. Do not target a mesh (said P2 26:40).

**Python (tested).** `ah.child_of_bone(prop, armature, "mixamorig:LeftHand")`. Tested: the prop stays where it
is when attached, then follows the bone. To pass a prop between characters, key two constraints' influences with
`ah.key_constraint_influence` (mine; not shown in the tutorials).

## 9. Faces

**Shape key (tutorial 2 part 3, 9:34 to 13:36, obs).** Data tab > Shape Keys > + (Basis), tick Add Rest Position,
+ again and rename. In Edit Mode with proportional editing (Smooth): raise a brow's edge run about 3 mm on Z
with a 14 mm radius; scale both eyelid loops 1.3013 on Z. Key the Value 0 at about f15 and 1 at f40. Chosen
because the mesh has no face controls and the character wears a mask (said).

**Add-on slider (tutorial 1, 1:55:03 to 1:57:04, obs).** Human Generator > Expression > 1-Click > "angry yell",
then key its Strength: f170 0.000, f189 0.864, f223 0.248, f247 1.000, f264 0.584, f273 0.928.

So an expression is one value keyed up and down against the body action.

**Python (tested).** `ah.key_shape(obj, "eyebrows", [(15, 0.0), (40, 1.0)])`.

## 10. Shape key for mechanical motion (tutorial 2 part 2, 1:13:23)

A chain's shudder: one shape key that scales the loop a few percent about its rear end, keyed 0 at f65 and 1 at
f70, the pair duplicated to 16 keys out to about f149 (obs). The narrator rates it average (said).

## 11. Arrows and visibility timing (tutorial 1)

**Motion (obs 2:01:52 to 2:11:14).** Location keys only. Arrivals take 19 to 44 frames (keys at 0 or 2, then 23,
25, 35 or 44). Exits take 7 to 11 frames (49 to 56, 49 to 60, 51 to 58).

**Visibility (obs 1:53:01, 2:13:37 to 2:19:12).** Object properties > Visibility > Show In. On the last frame
the object should be seen, hover Viewports and Renders and press I with both ticked. Step one frame, untick
both, key again.

| Object | Visible |
|---|---|
| towel | from 90 (off at 89) |
| four arrows and three X marks | to 57 (off at 58) |
| last arrow | 208 to 237 |

**Pitfalls (obs).** A collection's visibility could not be keyed this way. Hiding a parent arrow did not hide
its X child; each X was keyed separately. A duplicate inherits the hide keys. One arrow is hidden at 58 while
its exit runs to 60, so it vanishes mid-slide.

**Motion blur and visibility (tested, mine).** With motion blur centred on the frame, an object hidden from
frame 58 still shows faintly on 58, because the blur samples just before the frame still see it. Hide a frame
after the object is out of shot.

**Python (tested).**

```python
a = gx.make_arrow("Arrow", glow=True); gx.add_x_mark(a)
gx.slide(a, 0, 24, start, end, 49, 56, exit_to)
gx.show_only(a, [(None, 57)])            # keys the X children too
gx.show_only(down, [(208, 237)])
```

## Common mistakes across both

- Auto Keying left on while modelling or placing things writes stray keys (obs T1 1:35:14, 2:01:11).
- Proportional editing left on distorts the next transform (obs T2 P1 22:06).
- Judging timing from a slow rendered viewport. Tutorial 1 played at 6 to 13 fps and kept making things too
  slow. Use Solid shading for timing.
- Extending the frame range mid-way (250, 403, 289 in tutorial 1) leaves keys past the end; `preflight` reports
  them.
