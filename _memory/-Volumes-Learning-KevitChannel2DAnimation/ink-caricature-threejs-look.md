---
name: ink-caricature-threejs-look
description: "Owner approved rigged Blender caricatures rendered in three.js with an ink-hatch doodle shader (Blank Portrait short, 2026-12-07)"
metadata:
  node_type: memory
  type: project
  originSessionId: 4c74197e-035e-4cad-b5ec-54ba3ab500ef
  modified: 2026-12-07T10:41:49.286Z
---

2026-12-07: the owner gave a reference sheet of 64 black-and-white doodle caricatures and asked for "Caricature characters all rigged use blender" with the threejs-skills (cloudai-x) used end to end. The look the owner approved at the cast gate: procedural Blender caricatures (big head, tiny body, one exaggerated feature each), armature + shape keys, exported GLB, rendered in three.js r186 with Lambert + onBeforeCompile ink hatching, Sobel ink lines from a normal/depth pre-pass, paper grain; B&W with a colour flood at the story turn.

**Why:** first short in this style; the code-built cast passed where earlier code-built chibis were rejected ([[shorts-ask-type-want-characters]]), probably because the doodle reference itself is simple shapes plus ink.

Owner notes on the first preview (2026-12-07): (1) 12 fps line "boil" was straining to watch: keep ink lines and hatching static (`pipe.render(0)`), hatch in rest-pose coords so it never swims; (2) mostly-B&W felt too grey: soft washed colour from frame 0, bright colour floods at the twist (`COLOR.uBaseColor = 1`); (3) "objects not placed with characters": props must sit in hands. Fixed with two-bone arm IK (`reachTo` in film.js) onto page edges, pen grips, crate props; and limbs rebuilt as segmented tubes (`limb_tube` in cast_kit.py) because stretched-sphere limbs could not bend at knees or elbows.

Owner note on the second preview: "characters overlapping with objects". Eyeballing frames missed most of them; a scripted scan of skinned vertices against set/prop boxes and other characters, plus an IK grip-miss check, found every case (`web/collide.mjs`). Size set pieces to the cast: a big-head kid's chin is at crate height, so the crate had to be knee-high.

Final render (owner "Yes, render final", same day): the pre-upload judge failed it twice on things my scans could not see: a speaker in profile whose mouth hid behind his nose and moustache (fixed with an over-the-shoulder from behind the listener), the last frame trucking off the hero mid-blink (land on frame 0's composition and hold, blinks off), and the hero's own drawn portrait hanging on the set walls although the story says his portrait is blank. Check set dressing against the story's rules, not only for collisions. Reusable here: captions placed per shot from projected face and hero-prop boxes (`web/caplayout.mjs` + `audio/captions.py`), and an original score written as MIDI and rendered with fluidsynth + GeneralUser GS (`audio/mix.py`), so no music licence is needed.

**How to apply:** for another doodle or caricature short, reuse `Projects/blank-portrait/blender/cast_kit.py`, `web/src/ink.js` and run `web/collide.mjs` before every preview (see that project's STATE.md). Still show a concept render of the actual cast before building sets.
