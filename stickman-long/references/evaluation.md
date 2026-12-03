# Evaluation (2026-11-20): can the "one image -> live 3D scene" post make 8-minute stickman videos?

## What the sources actually show
- **X post** (@ai_for_success, 19 Nov 2026): Gemini 4 Neon was given one static image and asked to animate it in Three.js. It downloaded
  Depth-Anything-V2-**Large**, ran it on a Mac, sliced the image into layers and masks, and built an interactive 60 fps scene (rain,
  puddles, curtains, neon, synthesized audio).
- **Shinya Ramen showcase** (ashutoshai.com): one 1376x768 anime JPEG -> DA-V2-Large on Apple MPS -> OpenCV guided filter, GrabCut
  cut-outs, inpainted backdrop -> 5 depth cards + 7 effect masks -> 11 hand-written GLSL shaders (vertex rig for breathing/blink,
  puddle sim, cloth, steam, rain), Web Audio. It is ONE interactive scene, no video, no characters that move through space.
- **Depth Anything V2**: monocular depth, image-based (videos are per frame). Small 24.8M (Apache-2.0), Base 97.5M, Large 335.3M,
  Giant 1.3B (CC-BY-NC-4.0). Video Depth Anything: Small Apache-2.0, Base/Large CC-BY-NC-4.0.

## Verdict
Yes, with three changes, and the proof is rendered (~/stickman-long-test/final/stickman-long-test_1080p.mp4, 19.8 s):
1. **Small, not Large.** Large/Base/Giant are non-commercial; a monetised YouTube channel needs Apache-2.0 Small. On flat cartoon
   Flow art Small gave clean silhouettes (stickman, tiger, furniture separated) in 0.1-0.5 s per image on MPS.
2. **Automate the generic part, drop the bespoke part.** 120+ shots cannot each get 11 custom shaders. Kept: depth -> layers ->
   inpaint -> parallax camera (automatic per image), particles (rain/snow/dust/leaves/embers/sparkle/bubbles). Dropped: per-scene
   masks and physics.
3. **Depth does not animate characters.** A stickman painted into a Flow image can only slide with its layer. So backgrounds are
   empty sets and the stickmen are our SVG rig, placed in the depth band under their feet, with occluder mattes for nearer things.
   Stickmen also solve AI character consistency: the same rig looks identical in every shot.

## Rejected alternatives
- **Flow video (Omni/Veo) for every shot**: 8 min = 480 s x 3 credits/s = ~1,440 credits per film, plus Flow's anti-automation flag
  appeared after 11 clips on 2026-11-19, and characters drift between clips. Keep it for 3-6 hero moments (`bg.video` path tested).
- **Three.js displaced mesh per image**: smoother floors but rubber-sheet stretching at depth jumps and a heavier render; layered
  cards in CSS render at real time and match the pop-up-book look of the reference.
- **Stickmen drawn by Flow + Ken Burns zoom**: what most faceless stickman channels do; it reads as a slideshow (the user's
  "no static feel" rule).

## Measured on the proof (M5 Mac, 2026-11-20)
- Flow Nano Banana 2.1 image: ~20 s, 0 credits; 2K upscale download ~8 s. A Flow **edit** removed a drawn stickman, turned day to
  moonlit night, kept tiger and framing: clean plates and time-of-day variants of one set are cheap.
- Depth + 4 layers per 2752x1536 image: 0.1-1.7 s depth, ~3 s total with inpainting and PNG writing.
- Render 1080p30: 595 frames in 14-20 s (bundle included) = about real time. 8 min => ~8-12 min.
- Voice: VoiceStudio narrator 70 words -> 19.6 s, 3.62 words/s, all lines word-matched.
- Mix: -14.0 LUFS integrated, bed 12.0 LU under the voice after ducking.

## Limits (state them to the user)
- 2.5D, not 3D: big camera moves show the inpainted fill at layer edges. Keep lateral moves to the presets (0.15 frame-widths).
- Thin features (wires, poles) can fall in the wrong layer; slight softness can remain at some depth edges.
- Stickmen are side-view-ish 2D; no turning around, no hand props yet (phone/book poses are mimed).
- The bottleneck for 8 minutes is authoring ~130 shots of actor keys and ~50 Flow images, not rendering.
- YouTube monetisation: the "inauthentic content" policy (renamed from repetitious, 15 Jul 2025; reportedly tightened again in
  2026 for repetitive AI videos) demonetises template-like mass-produced videos. Original scripts, varied staging and real
  storytelling per video are the defence; do not churn near-identical episodes.
