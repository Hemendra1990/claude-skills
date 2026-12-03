---
name: yawn-short
description: "\"Why One Yawn Knocked Out an Entire Indian Wedding\" (sheet 4 No. 1): round 3 DONE 2K 22/24 2026-11-15 22:40; whip-pan shots, in-world science, Meshy mandap with a 0.68 m plinth, drones for crowd lines"
metadata:
  node_type: memory
  type: project
  originSessionId: be36eede-2e0c-401a-8709-73a5d8d88a87
  modified: 2026-11-15T16:27:15.124Z
---

Day batch 2026-11-15 ([[four-shorts-2026-11-15]]), topic "Why do we yawn?" from [[why-question-bank]]. The India angle: Bunty Chacha's one yawn
spreads through 200 wedding relatives (a dramatisation; the science is real and cited in YOUTUBE.md).

Status: round 3 DONE 2026-11-15 22:50 (v2 was 21:55); last fix: back-of-head views (strands, ears, nape, pagri tail; rig.ts back view). ~/yawn-short/Why_One_Yawn_Knocked_Out_an_Entire_Indian_Wedding_2K.mp4 (52.6 s), plus _phone and _share. Not published.
- Gates on the 2K: score_short 22/24 (only bed + pitch miss), 0 hard cuts, camera move 44.0 %, brightness 0.622, motion gate 23 % / 5.25, blink 0 / 0, short_qa clean.
- Meshy: 45 credits (mandap + havan kund).

v2 rework from the user's notes:
- Cast and opening:
  - Bunty rebuilt from the user's sheet.
  - Pandit = the girvote priest look plus janeu and tilak.
  - Photographer with a DSLR, stool and viewfinder POV.
  - 102 extras pulled from other shorts' casts, spread so no face repeats in a frame.
  - Opens place-first with a drone dive.
- Look:
  - Shader fire in a Meshy kund.
  - Real dawn from "By sunrise".
  - No face held past ~1.5 s.
- Science in the world:
  - An O2 cylinder rolled up and waved away.
  - An AC on a shamiana pole.
  - A 3D cutaway head.
  - The family -> friends -> strangers wave staged in the venue (no chart).
- Coordinator then rejected the dissolves (ghosting) and asked for light whips and blink 0/0.
- Round 3 (user): fixed actors sunk waist-deep in the Meshy plinth and the kund sunk in the floor; brightened the night (lights, actor
  and crowd cards, grade); made every crowd line a drone shot (the whole wedding, "went around", 200 relatives, "never stood a chance",
  "welcome to the family").

Lessons:
- Many angles vs the scorer's hard-cut limit: 6-frame whip pans + a per-frame brightness match (whip_gains.py, two bands) fixed both. The full recipe is in NOTES.md 22:30 lines.
- Orbit arcs feed the motion gate but kill the camera-move fit; pivot pans + whips passed both. See [[shorts-no-static-feel]].
- Render finals at concurrency 1 (two tabs flicker; cobra lesson).
- Blink sources:
  - petals at the lens;
  - 1 mm coplanar meshes;
  - a set built on the 400 m lawn edge;
  - a fine dot texture under a pan.
- scripts/yawn-frame.mts checks every lead's face against the frame edges and the caption band, and the camera against chairs and pillars, before any render. Kids are drawn small inside their card: their head height is ~0.5 h.
- Meshy models carry their own floors: read the walkable top from the GLB (~/yawn-short/floor_map.py) and check feet on every frame (scripts/yawn-floor.mts).
- Inline "//" comments inserted mid-line swallowed the code after them, three times. One cost an hour: a 26 m moon disc sat at the mandap and whited out every shot inside it.

Related: [[character-approval-gate]], [[shorts-format-why-india]], [[shorts-visual-feedback]], [[meshy-monuments]].
- A back view must never be a smooth hair-coloured egg ("faceless blank head" = slop): draw ears, a nape hairline, hair strands from a crown whorl, and the hat's tail.
- Final (moved from the index 2026-11-24): v3.1 FINAL after 3 user review rounds, user "looks good now"; marked Published 15-Nov-2026 in the question-bank workbook. The "Not published" status above is older.
