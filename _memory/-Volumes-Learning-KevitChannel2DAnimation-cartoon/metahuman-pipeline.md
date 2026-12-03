---
name: metahuman-pipeline
description: MetaHuman in UE 5.8 driven by our posekit - PROVEN 2026-11-30 (Bruce pose sheet clean); cloud login deadlock workaround, build needs GUI
metadata:
  type: project
---

User wants real-human characters ([[realistic-scan-cast-rejected]] was about torn rigs). MetaHuman passed the hard-pose sheet 2026-11-30: ~/mh-test (MHTest.uproject), Bruce preset, out/sheet_v2.jpg + sheet_zoom.jpg - shoulders/elbows/hands/sleeves deform cleanly, hair follows. 2K render ~0.5 s/frame.

Recipe (all in ~/mh-test/py):
1. Optional content: Launcher > UE 5.8 Options > "MetaHuman Creator Core Data" (6 GB; presets, 38 hairs, beards; only ONE outfit WI_DefaultGarment - period costumes are the open problem).
2. Create: load_asset preset (registry does not list /MetaHumanCharacter/Optional in commandlet; load directly) + AssetTools.duplicate_asset; wardrobe via internal_collection.try_add_item_from_wardrobe_item.
3. Cloud (textures, auto-rig): run HEADLESS (-nullrhi commandlet) - tex.py request_texture_sources blocking=True. In the GUI editor the cloud request DEADLOCKS the render thread on this Mac (sampled: game thread waits render fence, render waits FScene::Update tasks); not a missing login window. Login uses persistent auth from the macOS keychain (user bapisth), works headless once the user has signed in.
4. Build/assembly needs a live editor (Texture Graph bakes groom + eye textures over frames; commandlet fails "Couldn't find baked texture"). NO user pastes (user 2026-11-30: "I can't always copy and paste"): launch the GUI binary directly with -ExecutePythonScript=~/mh-test/py/build_many.py (tick callback builds each, saves each right after its build, then quit_editor). Never run commandlets on the project while it builds (an early save + editor exit lost the meshes once).
5. Pose: mh_pose.py maps our bone names to MH (spine_02/04, clavicle, calf, ball...), parents derived offline from ref pose (rig_Bruce_raw.json). MH axes = ours (+Y fwd, +X char-left). Only main bones keyed; RigLogic drives twist/bulge helpers.
6. Render: mh_sheet.py - BP_Bruce possessable, AnimSequence on the Body component (possessable component track works in -game MRQ). HOLD each pose >= 12 frames or temporal samples ghost.
Related: [[whitehouse-unreal-short]], [[unreal-mcp]].
