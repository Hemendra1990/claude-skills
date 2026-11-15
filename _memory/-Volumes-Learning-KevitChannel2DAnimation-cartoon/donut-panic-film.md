---
name: donut-panic-film
description: "DONUT PANIC! silent three.js comedy (BLOOP robot guard vs PIP chick), user-specified prompt + \"minimum 4 minutes\"; built 2026-11-14 at cartoon/donut-panic, 4:39, 22 scenes"
metadata:
  node_type: memory
  type: project
  originSessionId: 50b4f3ac-04c8-4f1a-8d46-d30e2e56190d
  modified: 2026-11-14T17:39:41.132Z
---

User pasted a full spec (silent 3D slapstick in pure three.js, no Blender/React/GSAP, files index.html/main.js/run.py/README.md, Play/Pause/Restart/Record) and added "Keep the video length to be minimum 4 minutes". Built 2026-11-14 in `cartoon/donut-panic/` (not committed): 22 scenes, 278.8 s, every frame a pure function of film time.

User confirmed 2026-11-14: "silent" means no speech between characters, but cartoon sound effects and music stay (procedural Web Audio score + SFX, Sound toggle). Also expanded the 75 s spine with extra gags (freeze-tag mid-air, laser limbo, walking box, fountain bonk, donut rider, ramp launch, donut-shaped iris ending).

Gotchas found while building: the donut halves are ~2 m each, so held in laps they hide both characters (stood them up as arches instead); PIP's gait lean pushes his head through a 0.75 m box; side cameras see laser beams end-on; dark robot legs read as a floating body. Frame-accurate MP4 export = headless Chrome stepping DONUT.frame(n) + OfflineAudioContext WAV, run under `~/shorts-night/lock.sh render`. Related: [[cartoon-3d-film-skill]], [[blender-host-question]] (not asked: spec forbade Blender).
