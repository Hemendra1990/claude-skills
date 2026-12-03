# Build paths

The references are AI-generated film (STUDY.md). The user's standing rules point the other way: build our own 3D with
real depth, Google Flow only when truly needed and at most 300 credits a film, no "AI content" look (2026-11-23); no
money for assets (2026-11-25). So the default path here is our own 3D, and the generated path is written down only so
the choice is informed. Ask the path every video.

## A. Own 3D in Blender (default, free)
Toon-shaded, inked 3D sets and cast, one camera curve per location, EEVEE.

| Piece | Tool | State on 2026-11-27 |
|---|---|---|
| Flat fills, hard two-tone light, ink, sun patches | `scripts/zelva_look.py` | run: stills in `references/lookdev/`, 7 s per 540x960 frame on this Mac |
| Sets, ground, haze, camera curve, hide off-screen, Colab pack | `zackd-3d-shorts/scripts/world_kit.py` | proven on eight shorts; untested under toon materials |
| Cast body, clothes, rig, pose library | MPFB via `zackd-3d-shorts/examples/lingaraj/blender/vkit.py`, `poses.py` | proven realistic; under `toonify` it reads as an inked cartoon, not yet as a caricature |
| Caricature proportions | pose-bone scale: head 1.3, `spine02` (1.22, 1, 1.25), upper legs 0.84 long, wrists 1.25; then `poses.ground(rig)` | run once on one man |
| Mouths on spoken lines | jaw + MPFB expression keys, or a three-shape mouth; envelope from the line's audio (`cartoon-3d-film/scripts/lipsync.py`) | not run in this look |
| Captions, grade, end card, encode | `zackd-3d-shorts/scripts/tools/finish_short.py` with `examples/finish.zelva.json` | caption keys exist; `font_caption_index` added 2026-11-27 |

What this path gives exactly: story, pace, beat rate, camera grammar, palette, light, captions, mix, and a stable cast
(the references' cast drifts between clips; ours cannot).
What it will not give: the hand-drawn redraw of a caricature face from every angle, or crowds where each child is a
different drawing. Expect "inked 3D animation", not "moving illustration". Say so before the cast gate.

Cast options to put in front of the user at the gate (the open question of this path):
1. **Caricature MPFB** (free, posable, mocap-ready): scaled bones, square-jaw and big-nose targets, simple dark eyes,
   thick brow meshes, `vkit.mustache`, blush and stubble as textures, flat pink skin.
2. **Meshy from our own design sheet** (credits; say the cost and wait for a yes): front/side/back drawing of each lead,
   multi-image-to-3D, `meshy_rig`, then `toonify` with flat colours. Baked face: needs a mouth card for speech.
3. **Primitive-built graphic cast** (free, slowest to build): barrel torsos and box heads from simple meshes with
   features as separate inked parts. Closest to the flat look, weakest acting.
Show one lead in two of these, same pose, same light, and let the user pick. Do not default to any of the looks the
user rejected on 2026-11-23 (Ramu, VRoid, old vector casts).

## B. Generated film (how the references are made)
Style-locked keyframes from an image model, image-to-video clips of 5-15 s with the camera move written into the
prompt, joined on hidden cuts, automatic captions.
- Tools the maker lists: Midjourney, Seedream, Nano Banana, ChatGPT (images); Seedance, Kling, Minimax, ComfyUI (video).
- What we have: Google Flow through Chrome. Measured on the user's account on 2026-11-19: Nano Banana images 0
  credits, video 3 credits per second at 720p. A 90 s film is 270 credits with zero retries; the Flow short we made
  needed regenerations for fused hands, costume drift and garbled lettering, and Flow flagged browser automation after
  11 clips. That breaks the 300-credit rule on any realistic run.
- It also brings the defects the logs list (drifting props, cloned faces, wrong counts) and the "AI content" look the
  user asked to avoid, and it is the method YouTube's inauthentic-content rule is aimed at when it is templated.
Use only if the user chooses it for that video and lifts the credit cap in words. Then: one anchor keyframe, every
other keyframe as an edit of it, one clip per take with the move in the prompt, facts and counts checked on every clip.

## C. Own 3D with generated stills as paint (hybrid)
Path A for everything that moves; Flow stills (0 credits on the user's plan) only as painted backdrops beyond the
action or as texture reference. No generated video. Costs nothing, keeps the cast ours. The stills still count as
generated imagery: tell the user where they are used.

## D. Blender blocking restyled by a video model (not tested, do not promise)
Grey-box the take in Blender (cast marks, camera curve), then restyle with an open video model on a Colab GPU. The
maker lists ComfyUI and Blender together, so they may work this way: **speculation**. Nothing here has been run.
