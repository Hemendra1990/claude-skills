---
name: hawa-mahal-short
description: "Short \"Why a King Built a Palace With 953 Windows and No Front Door\" (2026-11-13): Hawa Mahal, queens watch the bazaar unseen, peacock critic; palace/town/vehicles built in Blender on Colab; rev 2 (BlenderKit elephant, place-first opening) 22/24; rev 3 (Meshy elephant, queens inside window, palki bearers, new peacock) 2026-11-13"
metadata:
  node_type: memory
  type: project
  originSessionId: 22a0422e-c3f4-4345-8d8a-515dc8f7e203
  modified: 2026-11-13T14:22:23.294Z
---

User prompt 2026-11-13: "/cartoon-3d-short ... Why series create a monumental architectures and describe in the video. use colab". Mid-build:
"show hawa mahal in 3D. And must add an aeriel view with twons places, vehicles, people, to hook the viewers". Cast: "approved" (no pace given -> default).

- Folder ~/hawa-mahal-short: SCRIPT.md (trend evidence, facts + sources, not-used list), voice.txt (15 lines incl. narrated end-card tag), voice_vs/
  (make_voice output, tempo 1.045, 14 pauses compacted to 60 ms), gen_timeline.py, audio/hawa_audio.py (Gir template), shots.md, YOUTUBE.md,
  blender/ (hawa_build.py, jaipur_town.py, vehicles.py -> out/*.glb), characters/ (gate sheets), research/ (Commons photos), draft/.
- Code elephants-bees src/videos/hawa (girvote kit + jewels(), peacock critic v2, festival elephant, hedge camel, mukut prop), story.ts, world.ts,
  HawaShort.tsx, HawaWorld.tsx (test views), HawaSheet.tsx; entry src/hawa-entry.tsx; scripts/hawa-stills.mjs; public/hawa (GLBs, real.jpg).
- DONE 2026-11-13: ~/hawa-mahal-short/Why_a_King_Built_a_Palace_With_953_Windows_and_No_Front_Door_2K.mp4 (56.2 s) + _phone + _share (19.7 MB) + subtitles_en.srt;
  22/24 (bed, pitch), motion PASS 28 % / 5.06, QA clean. Stories mirror done (elephants-bees/stories/hawa-mahal-short, not committed). Not published.

Lessons:
- Blender -> three: (x, y, z) -> (x, z, -y). Colours picked from a photo are sRGB: convert to linear for Principled (first model looked pastel).
- A clipping plane on the GLB's materials rebuilt the palace storey by storey; the ink pass still draws the clipped storeys as blue outlines,
  which read as the architect's blueprint (kept on purpose).
- The bay is only 0.82 m deep and the GLB wall face at z 0 is solid and double-sided: an "inside the window" camera must stay in the bay.
- Grade from the Gir forest (gamma 1.32, sat -0.3) is too dark/grey for pink stone: gamma 1.15, sat -0.04, brightness 0.05 -> V 0.58, S 0.448.
- Voice gaps: line joins left 130-180 ms pauses; compacting pauses > 90 ms to 60 ms (remap words.json) fixed the scorer's gap count.
- Make_voice digits: Whisper writes 953/1799 as digits; norm_words now spells numbers (fixed in the skill scripts too, plus dead ASR/dsp paths).
- Motion gate needs ~10 % of the frame moving >3 px/frame (180x320): billboard bob does nothing; what worked: a still camera the procession
  sweeps past (not riding along), pigeons orbiting close to the window, camera drift inside the jali (parallax), a squash-bounce on each
  storey pop, a real swaying cloth curtain for purdah, time-lapse clouds, energetic actor arms. Draft went 4.26 -> 5.00 mean, 46 % -> 25 %.
- Near-camera walkers must be off on tilted-up cameras (half faces at the bottom edge). Waving arms: bend the forearm outward (el < 0) or the
  hand crosses the face (caught in the first-2-seconds check).

Revision 2 (same day), user: "the elephant doesn't look good. use blender asset for that" + "show the place and bring the Queens focus":
- BlenderKit elephant be14d5a1 dressed + Rigify walk/idle in blender/bk/elephant_build.py -> public/hawa/elephant.glb; three.js makeElephant()
  (SkeletonUtils.clone + AnimationMixer.setTime). Opening = Jaipur aerial then dive to the window ([[shorts-opening-place-first]]).
  v1 files kept in ~/hawa-mahal-short/prev_v1/. Rev 2 2K: 22/24, motion 5.10 / 26 %, QA clean (pops = planned cuts).
- Ink pass override material had no skinning chunks: rigged GLBs were inked in bind pose (ghost straight-leg outlines). Fixed in hawa ink.ts and
  all 5 skill ink.ts templates. Alpha-blended decals on a GLB must go on NOINK (their quad outline floats).
- Walk clip ground speed = stride / stance time x scale (0.9 m / 0.84 s x 1.3 = 1.393 m/s): drive the mixer clock by distance travelled, never f/30 x k.
- BlenderKit hide reads near-black under the grade: multiply its colour ~1.9; also gives the motion gate texture to track.
- Motion gate: a camera riding along with the subject scores low; swing round it (3/4 front -> side) or hold still while it passes.
- Captions at 68 %: near walkers' faces land on that line when the camera is ~3 m up -> capClear() pushes them back; capTop() lifts the caption
  for one tilt-up. Caption-over-face bugs survived the v1 QA: check every caption word frame where a face is in the lower third.

Revision 3 (2026-11-13 night), user on rev 2: "Poor Elephant render. also his legs are not prefect ... ask meshy to genreate the model elephant",
"Queen is outside of the Window", palanquin "should be carried by 4 people", "please use better peacock", "use colab GPu".
- Elephant: Meshy design image (nano-banana-2) -> image-to-3D meshy-7.1 + meshy-7, remesh 50k (36 credits, 60 left). Caparison + forehead plate are
  baked into the Meshy mesh (no cloth poke-through). Rigged + walked on the Colab L4 by blender/meshy/ele_rig.py (see [[meshy-quadruped-pipeline]]).
  Real size 2.7 m (ELE_SCALE 1.0), STEP 1.391 m/s, seat 0.28 m back / 2.78 up, mahout neck 0.66 m in front / 2.63 up.
- Queens: were 0.18 m IN FRONT of the window plane; now 0.2-0.42 m behind it, feet 6.8, behind a new 0.65 m jharokha parapet (world.parapet, off with the jali).
- Palki: 4 live-rigged bearers (kahar1-4) at the pole ends; our big-headed cast has its shoulder at ~1.05 m = the palki pole height (no lift).
- Peacock: new peafowl.ts (S-neck, crest spoons, eye-spot train, barred wings, legs); camera keys re-aimed on its head; it fans its train on
  "nobody lives here?" (motion gate needed it: holding on the critic cost second 20 its old whip-pan flow).
- Remotion renders locally in ~37 s half / few min 2K on the M5, so Remotion on Colab was not worth setting up; Colab did the Blender rig.

Related: [[colab-blender-workspace]], [[blender-host-question]], [[character-approval-gate]], [[shorts-format-why-india]], [[konark-short]], [[taj-short]].
