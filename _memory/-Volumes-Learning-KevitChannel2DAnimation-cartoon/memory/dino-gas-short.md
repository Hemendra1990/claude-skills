---
name: dino-gas-short
description: "Short \"Why Nobody Stood Behind This Dinosaur\" (Gus the Apatosaurus, 2012 sauropod methane study), DONE 2K 21/24 on 2026-11-10, unpublished; new dinosaur puppets, Jurassic valley, five set pieces"
metadata:
  type: project
---

User prompt 2026-11-10: "/cartoon-3d-short Video on Dinosaurs funny, Introduce new characters and make it look eye catching with lots of
animals, camera movements, saturated colors, 3D effects, and many more". Cast approved the same day ("yes, build it").
Topic chosen after a YouTube scan: Oviraptor "egg thief" was being cloned that week, Deinocheirus and Iguanodon thumb are covered; the
2012 sauropod methane study (Wilkinson, Nisbet, Ruxton, Current Biology) had almost no shorts.
Story = invented everyman with a true mechanism: Gus the Apatosaurus is sent downwind for his gas; the valley gets cold; "You see, in real
life" gut microbes make methane, about 500 million tons a year from all sauropods, more than every cow, swamp and gas leak today; the
neighbours come back and stand in a row behind Gus. Payoff: "did not just enjoy the warm weather. They made it."
Not used: which end the gas left by, "10 degrees", "farted to extinction" (press misreport). Description says the characters and the
local-heater picture are invented.

Folder ~/dino-gas-short: SCRIPT.md, shots.md, YOUTUBE.md, voice.txt (258 words), voice_vs/ (62.3 s, ca2b8a4d seed 512 speed 0.95),
gen_timeline.py, audio/dino_audio.py (F-major oom-pah, 239 cues), characters/ sheets, qa/, finals Why_Nobody_Stood_Behind_This_Dinosaur
_2K.mp4 (363 MB), _phone.mp4, _share.mp4. Score 21/24: misses are saturation 0.69 (asked for by the user), voice over bed, narrator pitch.
Code elephants-bees src/videos/dino: creatures.ts (CPose puppets: gusSide, gusRear, pip, stella, al, terry, momo; `taper()` limbs; `hue`
extras, `tint` mixes), people.ts (+ sci1-3), dactors.ts, dworld.ts (valley, setPuffs/setLeaves/setBark/setHeat/setFrost, lights day/
golden/dusk/cold/cosy/dawn/gut/space), dextras.ts (gut brewing tank, Earth in a quilt hood, chalkboard lab, 420-giant herd with sky
counter, seesaw, snack tree, thermometer, snow, count label), dstory.ts, DinoShort.tsx. A 2K render took about 4 minutes.

Lessons:
- Another session can be mid-build in the same Remotion project and break the shared bundle (a missing captions.json in another
  short's folder). Bundle from a one-composition entry file (src/dino-entry.tsx, scripts/dino-stills.mjs) instead of touching its files.
- A giant side-view card cannot be seen from behind: Gus has a separate rear-view puppet (yaw -90 deg); neighbours are head-on puppets.
- "A row behind X" seen from straight behind hides everyone behind the first one. Shoot it three-quarter from a raised camera, single
  file, small ones nearest the lens, biggest nearest the hero.
- A portrait frame is about 0.3 x depth wide on each side: a 20 m seesaw or a 6.4 m chalkboard forces a far camera and tiny actors.
  Halve the prop (plank scale 0.5, stack the items) rather than pull back.
- Anything that crosses a card's plane hides part of it (a tree 1.6 m behind Gus cut through his neck). Keep 3D props clear of the plane.
- Gas clouds drift toward where they are aimed for about 3 s; aim them away from the next camera position or they fill the next shot.
- A patch script that asserts midway writes nothing: check that it printed its last line before rendering (one render was wasted).
- Grade: with a bright sky, brightness and contrast alone cannot hit the band. A gamma effect (pow 1.35) before saturation 0.08 and
  contrast 0.33 gave brightness 0.63 and value range 0.73; the 0.4-scale preview under-reads surface detail (22.8 against 28.3 at 2K).
- Real camera move went from 23 % to 36 % by turning every hold into a 2-4 m truck or orbit between its two keys.
- Recolour by mixing toward a tint goes muddy (red + green = brown); use pure `hue` palettes or only an expression change.
- Lid tilt signs: sad = outer end down (s * -12), fierce = inner end down (s * 14).

Related: [[retention-story-short-skill]], [[character-approval-gate]], [[shorts-crowded-background]], [[shorts-show-every-line]], [[howrah-bridge-short]].
