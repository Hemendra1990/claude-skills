---
name: hymotion-licence-l4
description: "HY-Motion 1.0 (Tencent) 2026-12-04 - L4 refused 3x, scripts ready in ~/hymotion but never run; licence excludes EU/UK/S.Korea incl. displaying outputs + AUP requires AI marking; fingers static"
metadata:
  node_type: memory
  type: reference
  originSessionId: 7e02c29c-b950-4267-a883-465386161894
  modified: 2026-12-04T15:32:36.743Z
---

2026-12-04 (dabbawala short): background agent prepared ~/hymotion (install_hymotion.sh --up, run_gen.sh, retarget_to_mixamo.py with
--foot-lock, retarget_all.sh, README). Colab L4 assign failed 3x "Service Unavailable" -> nothing installed, no clip generated.
Agent read License.txt (official repo Tencent-Hunyuan/HY-Motion-1.0, commit c71ea6c): Territory worldwide EXCEPT EU, UK, South Korea;
s5(c) also bars DISPLAYING Output outside Territory (YouTube viewers there = open legal question); commercial OK, >1M MAU needs
Tencent licence; AUP item 12: public content must be marked machine-generated. My own fetch of License.txt URLs 404'd; a GitHub
issue (#49) corroborates the EU/UK/SK exclusion. Code fills both hands with one fixed pose (fingers never move); standard model
may OOM on L4 24 GB (README says 26 GB), Lite fits. Retarget tested on real mocap: foot-lock cut heel slide 8-10 cm -> 2.5-3 cm.
Related: [[dabbawala-short]], [[colab-g4-first]], [[rig-quality-complaint]].

Kimodo follow-up 2026-12-04: NVIDIA Kimodo-SOMA-RP-v1.2 (Open Model License, commercial) installed+tested on L4 (~/kimodo, README); retarget works (slide 0.2-2.6 cm), fingers static (fixed pose). BLOCKED: text encoder needs gated meta-llama/Meta-Llama-3-8B-Instruct - user requested access (approval pending); then `CB_SESSION=kimodo ~/kimodo/set_hf_token.sh` + install_kimodo.sh (~14 min). VM shut down; user said 'go ahead with tripo now'.
