---
name: finger-grip-method
description: "How to make MPFB/realistic-3D fingers hold props so the user accepts them (England batch, 4 rejection/fix rounds, 2026-11-26); code in ~/england-shorts/kits"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9173b3e9-996c-4350-b9a9-64cd51e587b5
  modified: 2026-11-26T13:54:20.004Z
---

User 2026-11-26 rejected the Blood/Pepys casts ("Hand gesture is not correct... Paper holding is incorrect... weight is not correct")
and asked me to keep the method so it never repeats. It took 4 rounds to pass. The method that worked:

**Order (the root cause of the rejection was the wrong order):**
1. Pose the body and arm FIRST, final pose for that image.
2. Solve the hand ON the prop after that pose (never place the prop first and bend the arm round it; never re-pose after attaching).
3. Attach the prop with Child Of to the hand bone, inverse taken from the EVALUATED pose (`stuart.place` / `attach`).
4. Re-solve every grip whenever the pose changes (sheets, shots, action poses), not once per character.

**Grip types (kit: `~/england-shorts/kits/lib/grips.py`, `stuart.py`):**
- Pole/shaft/staff/oar/spade/hook/musket: `hold_upright` + `grips.wrap` / `fist`: all four fingers curl EVERY joint round the shaft,
  thumb over the opposite side. Two hands on one shaft: each hand seats its own palm on the shaft.
- Bucket/lantern/basket bail: `hold_bail` (hook grip, bar in the finger crease).
- Paper/parchment: `pinch_sheet` / `pinch_point`: thumb pad on the front face, index + middle pads behind, ring + little curled.
  An open hand with the sheet in front of the fingers was rejected.
- Heavy load (cheese drum, cask, keg, bundle): `hold_flat` / `cup_side`: palms under, fingertips curled up round the bottom edge.
- Pistol: closed fist round the butt, thumb over; verify from SIDE.

**Checks that must pass (numbers alone lie):**
- Contact distance (fingertip inside <= 2 mm, gap <= 2 mm) only proves touching. Flat palms on a pole and an open
  "handshake" hand round a pistol passed it. Also require the WRAP angle per finger round the shaft axis
  (fist: index..ring >= 200 deg, bail >= 150 deg; caption in `kits/sheets/review_compose.py`).
- Per holding character a review sheet `cast/checks/review_<Name>.jpg`: full body FRONT/SIDE/TOP + each working hand
  FRONT/SIDE/TOP/BOTTOM at 900 px (`kits/sheets/review.py`). Close-up cameras must sit OUTSIDE the body (clip_start).
- The coordinator (me) opens EVERY review sheet at full size and judges the SIDE close-up by eye. Never trust a builder's "grips checked".
- Also look for: wrist candy-wrap (wrist bend > ~60 deg: rotate the forearm instead), wrist ruffles crushed through the hand
  (make them a clean ring that moves with the wrist), lace/cuffs poking through the prop, fingers poking through cloth.
- Trims (cuffs, rosettes, shoe bows, heels, seals, ribbons): weight them to the body or Child Of the right bone; a trim tied to
  one bone floats when the limb bends.

**Staging that avoids hard grips:** prefer poses that are easy to make look right (load on both palms, staff in one fist, bucket by
the bail). Cloth draped over a held prop (Blood's crown under the gown) never read; show the prop openly. A two-person contact
(faint caught in arms) is very hard: re-stage seated with one palm-on-shoulder contact.

**Bar the user approved:** bloodheist `review_Warder1.jpg` (partizan fist) and `review_Soldier1.jpg` (musket fist).
Next idea, not built yet: store the approved hand shapes in Blender's Pose Library once and reuse them instead of solving
from scratch. Paid helper Quick Finger Collision ($7.99, Blender 4.0-5.1) was offered; the user has not approved spending on it.

Related: [[cast-prop-grip-check]], [[england-history-batch]], [[character-approval-gate]].
Antigravity copy (user asked 2026-11-26): playbook `references/hand-grips.md` (synced to ~/.gemini/config/skills), a rule in
~/.gemini/GEMINI.md, and a paste-ready prompt ~/england-shorts/ANTIGRAVITY_hand_grips_prompt.txt.
