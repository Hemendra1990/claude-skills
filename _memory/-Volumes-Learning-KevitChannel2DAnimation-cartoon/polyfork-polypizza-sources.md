---
name: polyfork-polypizza-sources
description: POLYFORK_API_KEY + POLY_PIZZA_API_KEY in cartoon/.env (2026-11-25); both are low-poly stylised libraries; user will not pay for assets
metadata:
  node_type: memory
  type: reference
  originSessionId: 7b4186b3-c48b-4459-97b7-da35166422f6
  modified: 2026-11-25T17:02:31.767Z
---

On 2026-11-25 the user added two keys to `/Volumes/Learning/KevitChannel2DAnimation/cartoon/.env` and asked for "better models".
- `POLYFORK_API_KEY`: polyfork.dev. Docs at /llms.txt and /prompt.txt. Send it as `Authorization: Bearer`.
  - Our plan is **free**: all low-poly GLBs (flat-shaded, 1-5K tris) at `/dl/{id}.glb`, plus 100 remix bakes an hour and 300 a week.
  - HD editions are Pro only ($149 a year). Only their `-hd-preview.glb` files are public.
  - Licence: CC BY 4.0 or the Polyfork licence.
  - Search: `GET /api/assets?q=&class=`.
- `POLY_PIZZA_API_KEY`: api.poly.pizza `/v1.1/search/{q}`, header `x-auth-token`. Low-poly, CC0 or CC-BY 3.0 (Quaternius, Kenney, Google Poly).
- Helper: `~/trident-short/tools/pf.py` (`me`, `search`, `pp`, `dl`). Python needs `SSL_CERT_FILE`=certifi from `~/.cache/retention-short-venv`.

For naval assets (Trident short) neither library had a missile boat, destroyer or frigate better than the free Sketchfab ones. Their boats look like toys. Useful finds: Polyfork `fuel-farm-tank-ed67f0` and harbour lamp posts.

**User: "no i dont have money"**, said when offered a $50 Sketchfab Osa, Meshy credits and Polyfork Pro.
**How to apply:**
- Use free sources only: Sketchfab CC/Free Standard (sf_get.py), Poly Haven, Polyfork free, Poly Pizza, BlenderKit free. Upgrade free models ourselves.
- Do not offer paid assets or top-ups again unless the user raises it.
- Polyfork and Poly Pizza suit stylised set dressing, not realistic hero objects.

Related: [[free-models-many-sources]], [[trend-study-2026-11-25]].
