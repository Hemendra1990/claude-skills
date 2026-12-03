---
name: cast-prop-grip-check
description: "User rule 2026-11-25 (Trident cast) - check every hand/prop/strap contact with real Blender close renders from front, side, top and bottom before showing a cast; per-lead sheets with turnaround, expressions, action poses"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 7b4186b3-c48b-4459-97b7-da35166422f6
  modified: 2026-11-25T18:19:59.141Z
---

On the Trident cast (2026-11-25) the user rejected the props and grips:
- the boy held the icing pen in loose, open fingers, and his other hand was inside the kurta;
- the mother's phone lay across her open palm and "looks like a pen";
- the commander's life-jacket belt hid his binoculars;
- "cake holding is not perfect".

They said: "you need to work on the Mother character and its rigging and holding items". The method they asked for: "take actual blender render clips. You open the blend file in the blender, zoom in to each character to the required places take top, front side, bottom views and then start fixing if required."

They also sent a sample sheet layout: a hero close-up with the prop, a 5-view turnaround (front, 3/4, side, 3/4 back, back), an expressions row, and action poses of story moments holding the props.

**Why:** the sheets passed my head and neck zoom checks but failed on hands, props and straps. A front view alone hides fingers through boards and props lying on palms.

**How to apply:** before any cast gate, for every prop held or worn:
- Render 900 px close-ups of each hand/prop contact and each strap/belt crossing from front, side, top, bottom and 3/4.
- Fix, re-render the same views, and keep before/after grids in `cast/checks/grip_*`.
- Run `inside_check.py` on the posed cast.
- Props must read as their real object at true size: a phone is a rounded slab with a screen, not a stick.
- Grips are closed: fingers wrap the prop and touch it, nothing passes through.
- Make one sheet per lead in the sample layout (closed-mouth expressions only).
- Write these rules into every cast brief.

Result: round 2 (phone slab in a closed one-hand grip, cake palms under the board, binoculars above the belt, sheets in the sample layout) was approved: "cast looks good" (2026-11-26).
Related: [[character-approval-gate]], [[trident-short]], [[sketchfab-rigged-people]].

**Rejected again 2026-11-26 (England batch, Blood + Pepys casts):** "Hand gesture is not correct ... Paper holding is incorrect. hand
rigging is totally incorrect ... render each image and then check top, side, front view of the characters when they are rigged to hold.
Armature is becoming very weird. weight is not correct." Seen: pikes/musket/oar floating beside open hands, parchment floating in front of
fingers, crown on bent-back fingers, forearm through the bodice, floating cuffs/garter rosettes/shoe ribbons/detached red heels/seal.
Cause: builder agents claimed 5-view checks but skipped solvers on extras, posed sheets after placing props, left trims unweighted.
**New rule:** solve every grip AFTER the final pose of each render; weight or bone-parent every trim; per character a review sheet
(front/side/top full body + hand close-ups front/side/top/bottom) and the COORDINATOR looks at every one before the user sees a sheet.
Never trust an agent's "grips checked" claim.

2026-11-26 round-3 coordinator review (England batch): the builder's grip numbers (fingertip inside/gap mm) were green on hands
that were flat palms laid on poles (Penn spade, Firefighter2 hook) and on an open handshake hand round a pistol. Contact distance
proves touch, not a wrap. **How to apply:** also measure how far each finger pad wraps round the shaft axis (fist >= ~200 deg,
thumb opposite) and judge the SIDE close-up by eye; also look for wrist candy-wrap (extreme wrist bend), review cameras inside
heads, and story-pose mismatches in sheet3 (e.g. a prop held in a scene before it was stolen).
2026-11-26 user approved the grip level of bloodheist review_Warder1.jpg (partizan fist) + review_Soldier1.jpg (musket fist) as the bar ("thats good now").
