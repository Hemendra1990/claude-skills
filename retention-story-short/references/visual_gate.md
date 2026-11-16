# Visual gate (user rule 2026-11-16)

The user's words after the Irula review: "Please after fixing this, update the skill to check gate these visuals."

Between 2026-11-15 and 2026-11-16, five shorts scored 22/24 and passed the motion gate and blink_scan. The user still sent every one of
them back for faults that no metric can see: a broken plane, a man "hanging" in a doorway ("clearly specifies AI slop"), people sunk
into a stage, a snake inside a table, a train passing through people, sticker explainers, dark scenes. This gate exists to catch those
faults before the user does. It is **mandatory** before any short or film is sent to the user, after the 2K and before the share copy.

## How to run it

1. **Automated checks in the engine (every frame, before rendering the 2K).** Templates are in `templates/checks/`.
   - **Floor check by drawn pixels:** the lowest opaque pixel of every character card must sit on the surface under it, within 2 cm,
     on every frame. Measure the alpha bounding box per pose; a nominal foot point is not enough. The Irula crouch poses passed a
     foot-point check while the legs were drawn below the ground. Raised surfaces (stages, plinths, steps, decks, stools) count;
     read their real top heights from the model (`mandap_floor.json`-style measurement), never from a guess.
   - **Intersection check:** every 3D actor (animals, vehicles, props that move) against every static prop and every other actor,
     every frame, using bounding boxes plus a mesh raycast where the boxes overlap. Counts must be 0. The cobra sat inside a table.
   - **Card-plane check:** no character card may be crossed by a moving 3D object within its silhouette. The train passed through
     people.
2. **Frame pack:** `python3 scripts/beat_frames.py FINAL_phone.mp4 VOICE_DIR OUT_DIR`. It writes one full-size frame per spoken line
   (two for lines over 3.5 s), the opening at 0/0.5/1/1.5/2 s, the last frame, `sheet.jpg` and `CHECKLIST.md`.
3. **Independent review.** The builder's own review is anchored on its intent, so it is not enough on its own.
   - Give the frames, CHECKLIST.md and this file to a fresh reviewer agent, without your opinion of them. Ask it to answer A-M for
     every frame at full size and to list defects with time codes.
   - Fix every defect, re-render, and re-run the steps above.
   - The coordinator also looks at the full-size frames before sending anything to the user.
4. Write the verdict and the fix list into the short's `qa/visual_gate.md`.

## Checklist (answer for every frame)

**A. Nothing broken or stand-in.**
- Vehicles, aircraft, boats, trees and buildings must be modelled assets: BlenderKit, Poly Haven, Quaternius, Meshy, or a properly
  modelled Blender asset. Never boxes, never cylinders floating beside a body.
- Rejected 2026-11-15/16: the box train, a plane with detached engines, grey bird boxes that read as debris, a slab "airboat",
  Spanish-moss cards floating beside tree crowns, and blue-tinted blob trees.
- Every part of a model is attached to the model, and nothing floats in the air without a reason.

**B. Grounded.**
- Feet, paws, wheels and hulls touch their surface: water at the waterline, wheels on the road, paws on the ground.
- No one is sunk into a stage, the ground, steps or a deck. This applies to crouch, kneel and sit poses too.
- No one hangs in mid-air: a person in a doorway must stand on a visible floor or step ("the person is hanging, clearly specifies AI slop").

**C. No interpenetration.** No animal inside a prop, no train or vehicle through a person, no camera inside a wall or pillar, no prop
through a body.

**D. Faces and edges.**
- No lead face cut by any frame edge while the camera holds.
- No back of a head shown as a blank egg: it needs hair, ears and the back of the hat or turban.
- No caption over a face.

**E. One face does not carry a long line.** No single face is held longer than about 1-1.5 s through a long line. Cover the line with
other characters, angles and cutaways.

**F. Explain with scenes, not stickers.**
- No bubble diagrams, charts or badge cards carrying the explanation: "it feels like a sticker, you must use scenes".
- Show the mechanism in the 3D world: a cutaway, a real prop, a staged comparison.
- Small date or place captions are fine.

**G. The picture matches the words.**
- A named place is shown as that place. "Landed from Tamil Nadu" became a map of India with Tamil Nadu raised, plus the plane journey.
- Time of day matches the line: night is night, sunrise is dawn.
- Crowd numbers get a drone shot over the whole crowd: "for showing large people show the drone shots".
- A length or size gets a framing that shows it: "for showing 16feet, please use camera above head".
- Event and place shorts open on the place, from the air.

**H. Light.** Scenes are bright and readable on a phone, with mean brightness about 0.6 or more ("the scenes look dark"). Faces are
lit; night mood comes from the sky and lamps.

**I. World quality.**
- The environment is truly 3D, with depth and dressing.
- Camera angles vary: drone, low, high, over the shoulder, dolly, crane and POV.
- Wide and medium shots are crowded with varied extras, and no face repeats within a frame.

**J. Fire, water and effects look real.** Fire is animated real flame. Water has movement, and boats leave a wake.

**K. No ghosting or heavy blur.** No long cross-dissolves with two visible layers. Whips are short and light.

**M. Props read as what they are, and nothing reads wrong.**
- Snake bags must not look like eggs, and a trailer must be hitched to its vehicle.
- Tree bases sit on the ground: raycast them in the floor check, because palm trunks floated in the Irula round 2.
- No unintended meaning. A missile aimed at a passenger airliner read as shooting it down. Never stage weapons toward civilians,
  real people or vehicles carrying people.
- Decals and text are not mirrored.

**L. Sound check (listen, or at least ASR plus levels).**
- Every moving vehicle or machine on screen has real recorded sound, mixed loud: voice-vs-bed median about 7 LU, with every word
  still clear.
- Credit Pixabay sounds in YOUTUBE.md.

## First run of the gate (Irula round 2, 2026-11-16)

The builder's automated checks all read 0, and its own eye check passed. The independent reviewer still found these must-fix
defects, and the coordinator confirmed them at full size:
- a missile aimed at the airliner;
- snake bags that read as eggs;
- no snake on "catching snakes";
- a face cut by the edge;
- five frames darker than 0.55;
- a python lying across the carriers' faces;
- floating palm trunks.

The reviewer also raised some false positives, so the coordinator verifies each defect before it goes to the builder. Keep both
steps: the reviewer finds the defects, and the coordinator verifies them.

Brightness per frame (mean HSV V, 0-1) is quick to measure with OpenCV on the frame pack. Story frames should read 0.58 or more.

## What the numbers do not catch

score_short.py, motion_check.py and blink_scan.py measure pacing, motion, colour and flicker. Every fault in A-K passed all three.
Treat 22/24 as the entry ticket, and this gate as the delivery condition.
