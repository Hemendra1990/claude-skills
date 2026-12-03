# MetaHuman cast in Unreal Engine 5.8 (proven 2026-11-30)

Real-human characters with a clean professional rig, driven by our own pose code (`~/whitehouse-short/ue/py/posekit.py` +
`poses.py`). Proof: `~/mh-test/out/sheet_v2.jpg`, `sheet_zoom.jpg` - Bruce sits, writes, grips, marches, reaches, cheers,
points, hands-on-hips with no tearing at shoulders, elbows, hands or sleeves. 2K render about 0.5 s per frame.

Working project: `~/mh-test/MHTest.uproject` (plugins: MetaHumanCharacter, MetaHumanSDK, HairStrands, RigLogic, ControlRig,
MovieRenderPipeline, PythonScriptPlugin). Scripts in `~/mh-test/py/`.

## Ask the user first (Step 0b in SKILL.md)
Cast style, then per lead: preset look, hair/beard, costume, actions. Show the pose sheet, wait for "approve cast".

## One-time setup (already done on this Mac)
- Launcher > Unreal Engine > Library > 5.8 > Options > tick **MetaHuman Creator Core Data** (6 GB): 29 presets
  (Ada, Bruce, Dominic, Jorge, Lorenzo, Omari, Grace...), 38 hairs, beards, moustaches, eyebrows. Only ONE outfit
  (`WI_DefaultGarment`, T-shirt + shorts) - period costumes must come from Fab or custom fitting.
- User signed in to Epic once; the login is cached in the macOS keychain and used by headless scripts.

## Per character
1. **Create** (headless commandlet): `unreal.load_asset("/MetaHumanCharacter/Optional/Presets/<Name>")` then
   `AssetTools.duplicate_asset(name, "/Game/Test", obj)` (the asset registry does not list Optional content in a
   commandlet - load by path). Wardrobe: `ch.internal_collection.try_add_item_from_wardrobe_item(slot_name, item)` +
   `default_instance.try_add_slot_selection(...)`. Script: `build1.py`.
2. **Cloud steps** (textures, rig) - ALWAYS headless (`-nullrhi` commandlet): `tex.py` calls
   `request_texture_sources(params.blocking=True)`; auto-rig via `request_auto_rigging` (JOINTS_ONLY for body tests,
   full rig for face animation). NEVER click these in the GUI editor on this Mac: the request deadlocks the editor's
   render thread (sampled: game thread waits on the render fence, render thread waits on FScene::Update tasks).
3. **Build/assembly** needs a live GUI editor: the Texture Graph bakes groom and eye textures over several frames, and
   a commandlet fails with "Couldn't find baked texture". Never ask the user to paste: launch `UnrealEditor.app/Contents/MacOS/UnrealEditor MHTest.uproject -ExecutePythonScript=~/mh-test/py/build_many.py` (builds, saves each, quits). Old manual route:
   `exec(open("/Users/hemendra/mh-test/py/build_gui.py").read())` (edit the character path in the script first).
4. **Rig map**: `mh_pose.py` maps our names to MetaHuman bones (Spine=spine_02, Chest=spine_04, Neck=neck_01,
   Shoulder=clavicle, Shin=calf, Toe=ball, fingers lower-case). Parents derived offline from the ref pose
   (`rigdump.py` -> `rig_<Name>_raw.json`). MetaHuman axes match ours: +Y forward, +X character-left, Z up.
   Key only the main bones; RigLogic drives the 300 twist/bulge helper bones - that is why it bends cleanly.
5. **Render**: `mh_sheet.py` - BP actor placed as a POSSESSABLE, AnimSequence on its `Body` component (face, outfit and
   grooms follow). Hold each pose >= 12 frames: one-frame poses ghost under temporal samples / motion blur.

## Open items
- Period costumes (Fab outfits or custom garments), long coats while sitting.
- Full face rig + lip sync (cloud full rig, then drive face curves).
- Props in hand (chair/desk/brush) on the MetaHuman hand bones - reuse `shotkit.follow` with the MH bone map.
