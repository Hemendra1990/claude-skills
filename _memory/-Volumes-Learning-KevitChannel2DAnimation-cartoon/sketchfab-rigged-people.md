---
name: sketchfab-rigged-people
description: 2026-11-23 Sketchfab rigged humans + CMU mocap retarget in Blender works (Renderpeople Eric/Carla/Claudia, mikealger male PASS); 15 s street test ~/rig-test; user OK with realistic people if rigged well
metadata:
  type: project
---

On 2026-11-23 the user said they can go with realistic people. They had rejected them before only because those rigs were improper and looked weird.

The pipeline lives in ~/rig-test:
- tools/rt.py: the retargeter (rig families rp / mx / cc, finger grip).
- tools/scene.py: the 15 s street test.
- CREDITS.md: licences, plus the pass/fail list for each model.

**Gotchas found:**
- After glTF import, the bone Y axes and tails do NOT follow the limbs. Swing must use joint-to-joint head directions, and a fist centre must come from finger heads only (tails threw props off by about 0.5 m).
- Renderpeople models are in cm (173 units tall). Normalise the import root to 1.75 m.
- The mocap Hand rotation bends wrists backwards. Leave hands following the forearms and add procedural finger grip.
- Character Creator rigs (Alina) and cloth-sheet costumes (dhoti man) break.
- Walk loops: find_cycle on CMU 02_01 (P 133 frames), then move the holder at the clip speed. Use a phase offset so two walkers don't step in sync.
- Hand props: use a Child Of constraint with the inverse taken from the EVALUATED pose.

Related: [[anime-vrm-cast]], [[new-cast-style-search]], [[free-models-many-sources]], [[piplantri-short]].
