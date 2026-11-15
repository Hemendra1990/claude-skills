---
name: pink-cell-short
description: "Short \"The Pink Prison Cell Experiment\" (2026-11-09) - Bo Schembechler papers over Iowa's pink visitors' locker room; Navy 1979 pink cell, 2015 Swiss null study; at cast gate"
metadata:
  node_type: memory
  type: project
  originSessionId: 494753cf-b0f2-4c97-a73d-4bd1228b1386
  modified: 2026-11-09T11:10:08.289Z
---

User prompt 2026-11-09: "/retention-story-short The Pink Prison Cell Experiment". A viral 8.7M short with that exact title exists plus a pile of
same-title clones this week (not watched). Angle chosen to avoid them: spine = Michigan's Bo Schembechler covering Iowa's pink visitors' locker
room walls with white butcher paper (Fry's account, SI 2015); escalation = 1979 Seattle Navy pink cells (Schauss, "15 minutes" claim), jails,
1 in 5 Swiss police stations; worst = 2015 Swiss study (59 prisoners, no difference), Santa Clara incidents peaked, grip tests null;
turn = Fry needed the coach to believe; payoff "That paper hid the pink from every single Michigan player. It never hid it from Bo."
Mocker = a cartoon wolverine (unreal device, Michigan nickname). No logos/letters anywhere; "Iowa wanted it that way" because the 2005
Wine column credits AD Kurdelmeier with the paint.

Folder ~/pink-cell-short (SCRIPT.md facts + trends + not-used list, voice.txt 248 words lint clean bar deliberate "Wait." statement,
characters/ sheets 1, 2, 2b, 3_in_scene). Code elephants-bees src/videos/pink: rig.ts (viking rig + noNose), cast.ts (modern costume
builder: jacket/polo/jersey/labcoat/navy/chambray/sweater/blazer/cheer/fur; caps, aviators, black frames; props paper/tape/roll/card/
clipboard/gauge...), world.ts (KIN x0 locker, NAVY x46 cells, SWS x92 Swiss cells, papers[] toggles), PinkWorld (shots), PinkSheet;
scripts/pink-sheets.mjs, pink-world.mjs. magick has no fonts: label sheets with PIL + /System/Library/Fonts/Supplemental/Arial Bold.ttf.
Gotchas: GEST spreads after expr override it (put expr after ...GEST); interior rooms: point light near the ceiling blows out, keep it
~2.3 m; portrait frames show big empty ceiling/floor, so stage close and dress ceiling/floor in the build.
Related: [[retention-story-short-skill]], [[character-approval-gate]], [[shorts-crowded-background]], [[viking-greenland-short]].

Cast approved 2026-11-09 ("Yes, build it"). Voice: speed 0.875 gave 68.5 s (3.6 w/s), so re-made at speed 0.95 (66.3 s) then
ffmpeg atempo 1.025 with words.json/lines.json divided by 1.025 -> 64.7 s; all lines within 1.1 st. Comp PinkShort (story.ts word-keyed,
gen_timeline.py in ~/pink-cell-short), audio ~/pink-cell-short/audio/pink_audio.py (music ~12.7 LU under voice).
Scorer lessons: a camera threading jail bars, a walker crossing the lens, and fast pose swaps in close-ups each count as hard cuts
(find them with qa/cuts.py: diff spikes on 270x480 at 15 fps); fixed with a swinging barred door the camera walks through, walkers
kept behind the leads, mix() between close-up poses. Saturation +0.22 read 0.33 on pastel pink; +0.62 went hot magenta, +0.5 is right.
Preview 0.4 scale renders in ~3 min and scores within a point of the 2K.
DONE 2026-11-09: ~/pink-cell-short/Why_Michigan_Covered_Iowas_Locker_Room_in_Paper_2K.mp4 (+_phone), 65.0 s, -14 LUFS, 21/24 (misses: pitch,
voice over bed by BGM rule, saturation 0.427 vs floor 0.431; the render before scored 22/24 at 0.431). 2K render ~15 min at concurrency 3.
Turn device that worked: a cartoon thought bubble with a pink brick wall inside, normal blend, depthTest off (a pink glow vanished on pink walls).
Art gap vs reference: our interiors are clean but plain (big flat floors/ceilings); reference has sculpted, warm, deep exteriors.
