---
name: tripo-motion-pipeline
description: "Tripo MCP cast + motion facts (2026-12-04 dabbawala) - HD v3.5 A-pose prompts, mixamo rig spec, motion ignores arm detail, concurrency rejections leave stuck 'admitting' tasks"
metadata:
  node_type: memory
  type: reference
  originSessionId: 7e02c29c-b950-4267-a883-465386161894
  modified: 2026-12-04T16:50:04.133Z
---

Measured 2026-12-04 on the dabbawala short (user is subscribed to Tripo; MCP connected):
- Cast: `tripo_text_to_model` HD v3.5, face_limit 80k, 2K PBR, delight, prompt "full-body ... relaxed A-pose, palms facing thighs,
  fingers separated" + negative prompt (T-pose, fused hands, chibi) -> clean stylised-realistic people in ~95 s. Skin comes out glossy
  (raise roughness). Models face +/-X in the GLB, ~1 m tall: scale to real height. Sarees are one mesh (deform badly in squats).
- `tripo_rig_model` topology biped, spec mixamo -> 65 `mixamorig:` bones incl. all fingers, ~20 s.
- `tripo_text_to_motion` ~4 s; `tripo_retarget_model` (user_generated motion_id) ~4 s -> skeleton-only clip GLB with the same 65 bone
  names: assign its action to the rigged character (~/dabbawala-short/motion/tools/tripo_check.py does merge + foot metrics + 4-view renders).
- Quality: walks are natural, planted-foot slide 1.5-3.2 cm, knees fine. It IGNORES arm/hand specifics ("hands above head steadying a tray"
  -> arms at sides, 0 % frames) and pace words ("briskly" -> 0.6 m/s). Use it for body/legs, key arms + fingers on top (finger-grip-method).
- **Concurrency trap:** submitting past the plan's slot limit returns concurrency_limit_reached with action recover_task, and the
  recovered record sits in "admitting" indefinitely (elder model 01a241ad-c276, reporter motion r1). Never resubmit the same key; keep
  <= 3 active tasks and poll before submitting more.
Related: [[dabbawala-short]], [[finger-grip-method]], [[rig-quality-complaint]], [[hymotion-licence-l4]].
- 12-04 batch: 'walk two steps then set down' -> no steps (idle + bend); 'push' -> arms overhead; seated, hand-over, jog, casual/hurried walks good. Slide 3-7 cm on walks with turns (needs foot lock). Retarget ~4 s, motion ~5 s; 3 tasks in flight was fine. Python urllib fails SSL on this Mac: download signed URLs with curl.
