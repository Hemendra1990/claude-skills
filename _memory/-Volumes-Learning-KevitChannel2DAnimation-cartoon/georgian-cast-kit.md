---
name: georgian-cast-kit
description: Free realistic 18th-century cast for history docs - MPFB suits re-dyed into Georgian dress (~/harrison-long/cast/georgian.py); gotchas
metadata:
  type: project
---

Built 2026-11-25 after the user's Harrison review: "There is no human character at all ... when the scene says the board,
there is no persons, it's only the chairs". Meshy had 1 credit and no free site (Sketchfab, BlenderKit) has period characters;
user picked "Free MPFB, keep improving" over buying Meshy credits.

Kit: ~/harrison-long/cast/georgian.py (uses ~/piplantri-short/blender/vkit.py). G.man({"name", "kind": gentleman|clergy|sailor,
age, weight, face_seed, coat, waistcoat, wigcol, rolls}) -> (body, rig, parts). Gentleman = MPFB male_elegantsuit01 re-dyed by
suit_dye (dark cloth -> coat colour, shirt/collar -> waistcoat, below the knee -> white stockings, folds kept from the texture
luminance) + coat skirts, cuffs, brass buttons, linen stock + jabot over the modern tie, shrinkwrapped stockings, garters,
powdered short02 hair + side rolls + short queue with black bow, black matte shoes with buckles. Clergy: all black + bands.
Sailor: casualsuit03 striped shirt + canvas slops + kerchief. Board scene test: cast/board_test.py (cast/out/board_test_*.jpg).

Gotchas: vkit.hug clears shape keys, so garments fit the NEUTRAL body and an aged/heavy body pokes through -> georgian.hug2 uses
body_co. shotkit.start's read_factory_settings (and --factory-startup) switch the MPFB extension off -> board_test patches
K.start to read_homefile(use_empty=True). Seated pose on the MPFB default rig: upperleg01 X -80, lowerleg01 X +85; hands in lap:
upperarm01 (0, -40, -30)/(0, 40, 30), lowerarm01 Y -70/+70. A rig faces -Y; to face direction d use rot_z = atan2(d.x, -d.y).
Sheen above ~0.15 makes wool look milky; ponytail01 hangs like a horse tail (use short02 + a short queue). Local CMU mocap
is only ~11 clips in ~/rig-test/mocap (remotion-tmp/cmu is gone).
**APPROVED 2026-11-25 08:40:** user on the 4 s moving Board test (cast/out/board_preview.mp4): "4 second video looks good". Use this cast for the Harrison rebuild and as the default for 18th-century docs.
Related: [[harrison-long]], [[character-approval-gate]], [[piplantri-short]], [[sketchfab-rigged-people]].
- 2026-11-25: `people.periwig(p, tone="brown"|"grey"|"powder"|hex)` = full-bottomed periwig (31 helical tube ringlets) for 1690-1720 men;
  call right after make(), before seat()/stand(). Ball-curl wigs read as cauliflower/mop, straight MPFB long01 reads as women.
  Give every visible man a distinct face/coat/wig tone (identical "twins" happened once).
