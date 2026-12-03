---
name: four-shorts-2026-11-17
description: "2026-11-17 Day 2 batch of 4 shorts from the Why bank (lakepalace, msl, sniff, doorway): Ramu Kaka ToonStudio-look cast in 3D world, Colab L4, voice 0.875, cast gate ON"
metadata:
  node_type: memory
  type: project
  originSessionId: 3256f10d-ece4-40c5-8fe0-61f244345e3a
  modified: 2026-11-17T07:48:16.601Z
---

User 2026-11-17 ~12:10 IST: "/cartoon-3d-short Take Day 2 Videos. Please use a better looking character like Ramu Kaka characters.
Environment is 3D though and use blender 3D models ... make it awesome", pointing at their YouTube Studio ("we are doing good").
Answers: Blender host Colab L4; voice default 0.875; cast = NEW story-built characters per short in the Ramu Kaka ToonStudio 2D look
(not the locked Ramu series cast as leads).

Brief ~/shorts-day-2026-11-17/BRIEF.md (adapted from [[four-shorts-2026-11-15]]; adds the ToonStudio-look cast section).
Workbook backup ~/shorts-day-2026-11-17/Katoon_4000_Why_Questions.backup_2026-11-17.xlsx. Rows to update when done:
sheet 1 No. 27 (Lake Palace floating), sheet 2 No. 26 (station MSL boards), sheet 3 No. 29 (dogs sniff), sheet 4 No. 26 (doorway effect).
Day 3 was "today" by calendar, but the user chose Day 2 because it was never made (16 Nov went to Lepakshi/UFO/Puri, off-plan).

Constraints seen: Meshy balance 1 credit (Kailasa used it today), Colab 805 CU and no VMs at start, 267 GB free,
other sessions working on ~/kailasa-short and ~/puri-jagannath-short.

**Why:** first time the shorts use the Ramu ToonStudio look (sheets: cartoon/docs/films/ramu_monkey_doctor/cast/) inside the lit 3D world;
earlier the bold vector cast was the house style ([[character-approval-gate]]).
**How to apply:** if resumed, read the brief, check each builder's ~/<slug>-short folder, relay cast gates, update the four workbook rows
when videos are final. Related: [[why-question-bank]], [[shorts-characters-and-voice]], [[ramu-jungle-film]].

User decision ~12:45: after seeing Studio numbers (science-led yawn 7.6K vs Train X 38.9K), keep sniff and doorway but anchor each to a
named Indian place + odd true incident, place in the title. Builders told; Studio snapshot in the batch NOTES.md and [[katoon-channel-stats]].

Gate 2026-11-17 ~14:40: user approved all four casts ("characters look good"), asked for a colourful 3D environment and colourful dresses on every character. Titles/banker/Meshy/dogs left unanswered: builders use their recommended titles, rebuilt WAG-7-style bankers, Blender palace (no Meshy top-up), 2D vector dogs, implied side-on leg lift. Builders resumed to build + render 2K.

Visual gate ~17:30-18:10: all four 2Ks hit 20-22/24 + motion PASS but ALL FAILED the independent A-M reviewer (forked builders cannot
spawn it; the coordinator must). Common faults: RGB-tear whip smear (WhipSharpEffect on HDR buffer, Sniff fixed by removing it), box
stand-ins (bus, lab room, camera, aerial houses), cards through props/vehicles, dark frames <0.58, key words without literal pictures.
Exact-seek frame packs: scratchpad gate/beat_frames_exact.py (-ss after -i). Fix lists sent to all four builders; second render round.

MSL DONE ~21:05: v10 2K 22/24, motion + blink pass, 56.07 s, passed independent visual gate after 3 rounds (round 3 left only
duplicate extras -> per-shot screen-space unique-look rule). Share copy sent to user. Workbook sheet 2 No. 26 set Published 17-Nov-2026
(following the 15-Nov convention; user has not confirmed upload) + copied to elephants-bees stories/_topic-bank (not committed).

SNIFF DONE ~22:30: v24 2K 22/24, motion + blink pass, 52.1 s, passed independent gate (3 rounds + 2 spliced spot fixes:
floating pouch, awning whip). Splice tool ~/sniff-short/qa/splice.py re-renders only changed frames. Share copy sent.
Workbook sheet 3 No. 29 Published 17-Nov-2026 + copied (not committed). Howrah Bridge aerial stands for "Kolkata scientists";
trials were in Nadia/Bardhaman, label says WEST BENGAL.

DOORWAY DONE ~22:40: spliced 2K 22/24, motion pass (5.02, thin margin), 51.9 s, passed independent gate (3 rounds + 2 spliced spot
fixes: floating lab box, 1-frame stale-cast pop fixed with flushSync from @react-three/fiber). Colour fixed 72% -> 43% red/pink with
turquoise walls. Share sent. Workbook sheet 4 No. 26 Published 17-Nov-2026 + copied (not committed).

LAKE PALACE DONE ~22:55: spliced 2K 22/24, motion pass, 55.8 s, -15 LUFS, passed independent gate (3 rounds + caption fix:
per-frame head-box caption check incl. end card, one caption position per shot). splice_stream.py (streams, no 10 GB RAM) in
~/lakepalace-short/tools/. Workbook sheet 1 No. 27 Published 17-Nov-2026. ALL FOUR DAY-2 SHORTS DONE + SENT; all four rows
Published 17-Nov-2026 (convention from 15-Nov; user has not confirmed uploads); topic-bank copy refreshed, not committed.
Batch lesson: run the independent A-M reviewer on the first full draft; every 22/24 2K still failed it once or twice.

Workbook copy committed + pushed 2026-11-17 ~23:00: elephants-bees calf-short a59de06 (only the xlsx staged).
