---
name: blender-blenderkit-pipeline
description: "How to drive the user's open Blender 5.2 + BlenderKit from Claude (MCP socket 9876, scripted downloads, Rigify posing) — proven on the \"Gully Cricket\" village film (2026-11-03)"
metadata:
  node_type: memory
  type: project
  originSessionId: 953d33e3-69c6-46f3-b0df-2b550a8a7b4d
  modified: 2026-11-02T21:54:24.953Z
---

Film "Gully Cricket" (60 s, 1080p, Indian village boys playing cricket) lives in
`cartoon/projects/village_play/` (village.blend, src/shots.py, tools/{bl,live,rig,anim,bk_find,bk_thumbs,bk_fetch}.py,
audio/gully_audio.py). Started 2026-11-02 at the user's request to use Blender + BlenderKit free assets.

- Blender has the ahujasid "MCP for Blender" addon listening on 127.0.0.1:9876 even when no Blender MCP tools are
  loaded; `tools/bl.py --step file.py` sends JSON `execute_code` (runs on Blender's main thread, with undo push).
- BlenderKit (logged in, ext `bl_ext.user_default.blenderkit`): search via public API with curl (python.org Python has
  no SSL certs; the addon's `client_lib.blocking_request` has a 1 s timeout and fails). Download inside Blender with
  `search.parse_result(raw)` + `download.start_download(ad, model_location=..., resolution="resolution_1K", ...)`;
  it links into the *active* collection, so set a sane active collection first. Textures land in `<blend dir>/assets/`.
- BlenderKit "Boy" (e1f50543) and "Pepé" (16d99373) are Rigify rigs facing -Y; pose with aim/2-bone reach in FK.
  Their eyes need Eevee raytracing (method SCREEN is ~free) or the cornea shows yellow ground.
- Eevee on the M5: final 1344 frames 1080p, 32 samples, RT SCREEN took 138 min (~6.2 s/frame); quick previews
  30 % / 4 samples ≈ 1.1 s/frame. After render: tools/split_shots.py then tools/assemble.py (~1 min total).

**Why:** reusable for the next Blender film; saves the hour of discovery.
**How to apply:** copy village_play/tools + src/shots.py pattern; see [[kevit-channel-films]] for channel rules.

GLB route for three.js shorts (2026-11-12, langur short builds 18-23): retention-story-short `templates/blender_kit/` holds
bk_find.py (search), bk_thumbs.py (thumbnail sheet), getraw.sh (asset records), fetch.py (downloads one asset at a time into its own
collection in the open Blender) and export.py (thin leaf cards, decimate, plain Principled materials with the leaf mask in alpha, GLB).
Run inside Blender with `python3 bl.py -c "ONLY=[...]\nexec(open('.../export.py').read())"`. Loader: `templates/crisp_world/bk.ts`.
Traps: excluding a parent layer collection also excludes its children for good (walk them to re-include); subdivision modifiers make
exports 100k+ triangles (decimate 0.04-0.3); glass materials export as transmission (replace with a dark glossy material in three.js);
`rm -rf $VAR/...` is blocked by the harness, write panels to new folder names instead. See [[langur-men-short]].

2026-11-14 incident: `blender -b --factory-startup -c extension install-file -r user_default -e mpfb.zip` (local MPFB install) SAVED the
factory preferences over userpref.blend: MCP add-on and BlenderKit disabled, BlenderKit login gone (no backup exists). Repaired by
enabling blender_mcp + bl_ext.user_default.blenderkit + bl_ext.user_default.mpfb and save_userpref() from the open GUI; the user must
log in to BlenderKit again. Never combine --factory-startup with `extension install-file -e`; install without --factory-startup, or
back up config/userpref.blend first.
