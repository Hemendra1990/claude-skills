# Hands holding props: the method that passed the user's review (read before posing ANY character with a prop)

Built 2026-11-26 on the England-history casts (Blood heist, Pepys). The user rejected the first casts with: "Hand gesture is not
correct. Paper holding is incorrect. Hand rigging is totally incorrect ... render each image and then check top, side, front view
of the characters when they are rigged to hold. Armature is becoming very weird. Weight is not correct." It took four fix
rounds to pass. Everything below is a real failure we made, so do not skip a step.

## What the user rejected (do not repeat)
- Pikes, muskets, oars, hooks floating BESIDE an open hand; parchment floating in front of the fingers; a crown balanced on
  bent-back fingers; the seal floating in the air.
- A flat palm laid on a pole with straight fingers ("fist" in name only). An open handshake hand next to a pistol.
- Forearm passing through the bodice; wrist frills crushed through the hand and bursting out; lace poking up through the prop.
- Cuffs, garter rosettes, shoe ribbons, heels, sashes floating off the body (trims tied to one bone, or not weighted).
- Wrist twisted to a thin stalk ("candy-wrapper") from an extreme wrist bend.
- Cloth draped over a held prop (a crown under a gown) that reads as a stiff blue box and hides the prop.
- A two-person contact (a woman fainting into another's arms) that read as two people standing stiffly.

## The order of work (the root cause was doing this in the wrong order)
1. Pose the body and the ARM first, in the final pose for that image or shot.
2. Then solve the HAND on the prop: place the palm on the prop, then curl each finger joint by joint (1, 2, 3) until that phalanx
   touches the prop surface, then lay the thumb on the opposite side.
3. Then attach the prop to the hand bone with Child Of, with the inverse matrix taken from the EVALUATED pose (after a
   view-layer update), never from the rest pose.
4. Every time the pose changes (a new sheet, a turnaround, an action pose, every shot), solve the grip again. A grip solved once
   and then re-posed is the most common failure.
5. Never place the prop first and bend the arm round it.

## Grip types (pick one per prop)
| Prop | Grip | How it must look from the SIDE |
|---|---|---|
| Pole, staff, pike, oar, spade, fire hook, musket barrel | Fist: all four fingers curl round the shaft at every joint, the thumb over the opposite side onto the index finger. Two hands on one shaft: each hand seats its OWN palm on the shaft | Fingertips disappear behind the shaft; no straight finger |
| Bucket, lantern, basket handle (bail) | Hook grip: the bar sits in the finger crease, fingers curled over it | Bar inside the curl, not between straight fingers |
| Paper, letter, pardon, playing card | Edge pinch: thumb pad on the FRONT face, index + middle pads behind, ring + little curled | Thumb visible on the front; the sheet edge in the web |
| Heavy load: cheese drum, cask, keg, bundle, crown | Palms under it, fingertips curled up round the bottom edge (or palm on the side for a big round object) | Load rests on the palms, no gap, no fingers inside it |
| Pistol, tool handle | Closed fist round the butt, index along or on the trigger guard, thumb wrapped over | Closed fist from the side, not an open hand |
| Hands free | Natural rest: slight curl, hands at the sides or clasped; never spread like a starfish | |

## Checks (numbers alone lie, always look)
1. Contact numbers per hand: fingertip skin inside the prop <= 2 mm, gap <= 2 mm, and no triangle crossings with garments.
   BUT distance only proves touching: flat palms and open hands passed it. So also measure the WRAP angle of each finger round
   the shaft axis (from the palm contact to the finger pad): a fist needs index, middle and ring >= 200 deg; a bail >= 150 deg.
2. A review sheet per character who holds anything: full body FRONT / SIDE / TOP, and each working hand FRONT / SIDE / TOP /
   BOTTOM at 900 px, with the numbers in the caption (red when failing). Close-up cameras must sit OUTSIDE the body (set
   clip_start; a camera inside the head or sleeve makes the sheet unreadable).
3. A different reviewer from the builder (or you, honestly, in a second pass) opens EVERY review sheet at full size and judges
   the SIDE close-up by eye. "Grips checked" from the builder is not evidence.
4. Also look for: wrist bend over ~60 deg (rotate the forearm instead), wrist ruffles (make them a clean ring that moves with
   the wrist, shrink them), lace or cuffs through the prop, fingers poking through cloth, trims floating.
5. Run the interpenetration check (`~/.claude/skills/zackd-3d-shorts/scripts/tools/inside_check.py`) on the posed cast.
6. Trims (cuffs, rosettes, ribbons, heels, buttons, seals): weight them to the body like the garment, or Child Of the right
   bone. A trim tied to a single bone floats as soon as the limb bends.

## Staging that avoids hard grips
- Prefer grips that are easy to make right: a load on both palms, a staff in one fist, a bucket by its bail.
- Show a held prop openly; never hide it under draped cloth.
- A hard two-body contact (catching someone, hugging) becomes one simple contact: e.g. a faint is staged SEATED on a bench, the
  helper's palm on her shoulder.
- In wide shots, extras' hands are 30-60 px tall: keep the rule (nothing floats, nothing passes through) and save the 4-view
  close-up review for leads and anyone the camera gets close to.

## Code that already does this (Blender, MPFB rig; READ-ONLY, copy what you need)
- `~/england-shorts/kits/lib/grips.py`: `wrap` (curl joint by joint to a signed-distance prop), `fist`, `orient_hand`,
  `palm_skin`, `check` (inside/gap/crossings per hand), `cyl_dist` / `box_dist` / `obox_dist` (prop distance functions).
- `~/england-shorts/kits/stuart.py`: `fist_on_axis` (fist round a straight handle, seats the palm, thumb round), `hold_upright`
  (pole), `hold_bail` (bucket/lantern), `hold_flat` + `cup_side` (loads, big round objects), `pinch_sheet` / `pinch_point`
  (paper), `place` / `attach` (Child Of with the evaluated inverse).
- `~/england-shorts/kits/sheets/review.py` + `review_compose.py`: the per-character review sheet with the wrap-angle caption.
- Approved examples (the user said "that's good"): `~/bloodheist-short/cast/checks/review_Warder1.jpg` (partizan fist) and
  `review_Soldier1.jpg` (musket fist). Match this level.
- Other rigs (VRoid/VRM, Rigify, three.js): the same order and checks apply; only bone names change.
