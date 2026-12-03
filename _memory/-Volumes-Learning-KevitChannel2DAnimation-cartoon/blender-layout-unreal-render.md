---
name: blender-layout-unreal-render
description: Proven 2026-12-01 - lay out + check shots in Blender (3 s/iteration), export manifest, Unreal only builds + renders (15 s build, 25 s 2K still)
metadata:
  type: project
---
Gangasagar S10 prototype (2026-12-01): `~/gangasagar-short/bl/shot_layout.py -- S10` builds the shot in Blender from the
same FBX assets, snaps actors/props to ground by ray-cast, runs checks (camera under ground / inside mesh, hero head on
screen, caption band 0.72-0.79, face blocked, feet off ground), renders 3 Eevee stills, writes `manifest/S10.json` in UE
coords. Unreal: `SAG_MANIFEST=... SAG_STILL=frame` on `~/mh-test/py/sagar_shots.py` (build_manifest) then
`render.sh /Game/Render/RQ_SagarStill S10`. Blender vs UE frame matched (positions, horizon, feet on sand).

Numbers: Blender layout+checks+3 stills ~3 s; UE manifest build 15 s; 2K still 25 s. Old loop was 5-6 min per change.

**Axis rule (observed):** UE imports Blender FBX/glb with Y negated: loc_ue = (x, -y, z), yaw_ue = -yaw_bl. Ignoring it
buried the Gangasagar island crowd under a sand wall and put the Riverboat cast inside its cabin.

**Why:** user asked for a faster pipeline after the Unreal-only loop took hours ("how long are you going to take ???").
**How to apply:** for every Unreal video, author + check layout in Blender, never hand-type UE coordinates; Unreal is the
renderer. MetaHumans appear only in UE (Blender uses 1.78 m stand-ins). See [[metahuman-pipeline]], [[unreal-mcp]].
