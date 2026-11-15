---
name: meshy-monuments
description: "User rule 2026-11-15: famous monuments must look like themselves - procedural Konark rejected; build hero monuments with Meshy multi-image-to-3D from a 4-view reference"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e83069e2-993c-443e-8b8a-c8fc17ac5ffe
  modified: 2026-11-15T04:48:05.495Z
---

On the Dharmapada short the user saw my procedural Konark (Lingaraj-style rekha tower + pidha hall) and said: "this doesn't look like Konark
sun temple. generate the suntemple from Meshy", attaching a 2x2 front/south/north/west reference sheet.

**Why:** a recognisable landmark is the hook of these "Why" shorts; a generic Kalinga temple reads as the wrong place.
**How to apply:** for a named monument, crop a 4-view reference into square views (drop labels, pad on the backdrop colour) and run
meshy_multi_image_to_3d (meshy-7.1 + meshy-7, 4K, enable_pbr; Ultra geometry +5). Confirm credits first (Konark cost 35). The 3.6M-face
result imports fine in Eevee; probe ground/top/deck heights with numpy before scaling. Match the reference even where history differs
(Konark's lost main tower left out). Related: [[dharmapada-short]], [[meshy-quadruped-pipeline]], [[shorts-opening-place-first]].
