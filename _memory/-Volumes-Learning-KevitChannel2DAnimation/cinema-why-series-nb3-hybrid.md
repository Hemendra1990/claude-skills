---
name: cinema-why-series-nb3-hybrid
description: New cinema behind-the-scenes Why series; owner-approved NB3 + Flow hybrid pipeline; first short Pather Panchali (started 2026-12-10)
metadata:
  node_type: memory
  type: project
  originSessionId: 92b2f824-2b35-4b1a-bd14-8331e8558210
  modified: 2026-12-10T10:20:21.402Z
---

2026-12-10: owner moved the Why series to cinema behind the scenes (on-set stories, censorship fights, accidents, money trouble). Style reference: Ricks Clips + Zelva ([[reference-channels-ricks-zelva]]).

Owner picks (2026-12-10): first story Pather Panchali (kash field eaten by cattle, Ray back "exactly two years later", his own words); pipeline HYBRID; cast look sheet A (`Projects/cinema-why-flow/cast/crew_v4.jpg`). Project: `Projects/pather-panchali-why/` (FACTS.md). Next stories ranked in `Projects/cinema-why-research/CANDIDATES.md` (Sholay ending 8.0, Coolie 7.5, Mughal-e-Azam 7.0).

Hybrid = our three.js 3D world + camera for every shot; cast designed in Nano Banana 3 in Google Flow (0 credits); 4-8 hero acting beats as NB3 start frame -> Flow Omni 1.2 Flash clip (720p 3 credits/s) -> chroma key -> video card. Tested: Omni keeps the flat 2D design and acts smoothly. Lesson: generate start frames on flat green, not cream (cream keyed out the white kurta). Details `Projects/cinema-why-flow/nb3test/FINDINGS.md`.

**Why:** owner asked to use Google Flow "only if absolutely necessary" but then allowed Flow characters and asked to try NB3 video; hybrid keeps our 3D world (see [[real-3d-world-stylised-cast-only]]).
**How to apply:** Flow upload needs the JS file-input hook (patch HTMLInputElement.click, then file_upload on the hidden input). Batch zips have unicode names: extract with Python zipfile.


2026-12-10 owner rejected pose-grid cutouts as the animation (see [[no-image-cutouts]]); grids are reference sheets only. Character motion must be a real moving clip or rig.

2026-12-10 status: Pather Panchali final rendered (Videos/Shorts/2026-12-10/pather-panchali-why/final, 1080x1920 30 fps 59.3 s, ~594 Flow credits). Owner notes on the draft: opener must be one continuous move (done with Omni start+end frames: cows close-up -> pull back past camera -> crew), camera too slow (see [[swift-camera-transitions]]), and "the video doesn't feel like a 3D environment": flat painted frames + 2D zooms read flat. Next short: write real camera moves (dolly/crane/orbit, foreground passing the lens) into every Flow prompt with start+end frames, and give painted plates depth parallax.
