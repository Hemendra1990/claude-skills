---
name: meshy-for-characters
description: Use Meshy (MCP) for 3D characters in the village project; Colab Hunyuan characters were rejected for bad hands
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4fa13bec-df67-4f6b-91a9-eeddfc810487
  modified: 2026-11-10T14:58:40.204Z
---

For characters in `village_vehicles`, generate with the Meshy MCP server (meshy-t2.5 + meshy-n1, t-pose, then `meshy_rig` and `meshy_animate`), and load them with `src/meshyrig.py`.

**Why:** On 10 Nov 2026 the user rejected the Colab Hunyuan3D family twice ("hand is deformed, can you use a btter model", "the thing has become worst") and then approved regenerating the family in Meshy. Meshy's result had clean hands, a real skeleton and a natural walk. (My reading: they judge characters by hands and walk first.)

**How to apply:** Characters go to Meshy; state the credit cost and get a yes before each paid batch (about 23 credits per rigged character with walk and wave). Rig and animation files come back only as signed URLs from `meshy_get_task_status`; download with curl. Task ids are in `village_vehicles/assets_3d/meshy/tasks.json`. Related: [[2-5d-character-goal]].

Update 2026-11-11 (film `kevit_1987`): the user approved 8 more characters at 24 credits each (design image nano-banana-2-1 t-pose 4 + image-to-3d meshy-t2.5/meshy-n1 15 + rig 5). They are in `kevit_1987/assets/chars/<name>/walking.glb` (pintu, gudu, babuli, mitu, lipi, dukani, dahibara, mausi), ids in `kevit_1987/assets/tasks.json`. They borrow man2's bought motions through `cine.Library`, so no per-character animation purchase is needed. The saved key in `newday/meshy-key.textClipping` works with `https://api.meshy.ai/openapi/v1/rigging/<id>` to fetch rig URLs without flooding the chat. The user asked for this larger cast themselves ("add 5-10 new character, Kevit's friends 5, shops") after seeing a sparse first cut; my reading: they want lanes and crowds populated.
