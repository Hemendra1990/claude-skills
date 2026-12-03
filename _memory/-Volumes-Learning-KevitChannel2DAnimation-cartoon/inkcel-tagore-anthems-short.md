---
name: inkcel-tagore-anthems-short
description: "First inkcel-3d-short video (2026-11-28 overnight): 'One Poet, Two Anthems' - Tagore wrote India's + Bangladesh's anthems; ink-cel rigged cast in a cel three.js world; ~/inkcel-southasia-short"
metadata:
  type: project
---

Overnight batch 2026-11-28/29 (user asleep, gates pre-approved, Mac only). Brief: South Asia <-> India connection, test the NEW
skill inkcel-3d-short. Picked Tagore: wrote Jana Gana Mana + Amar Shonar Bangla; twist = the Bangladesh song was written (c.1905)
to STOP Bengal's partition. Sri Lanka line said precisely: "a student from Tagore's school ... Some people say Tagore wrote that
one too, but Sri Lanka credits Samarakoon" (Samarakoon was at Santiniketan ~6 months, taught by Nandalal Bose, not Tagore).
1905 vs 1906 disputed -> year never said. Tagore kept out of the 1950/1971 scenes (died 1941); postman (Gagan Harkara stand-in) carries them.

Folder ~/inkcel-southasia-short (final One_Poet_Two_Anthems_2K.mp4, SCRIPT/YOUTUBE/MORNING.md, research/, qa/).
Code elephants-bees src/videos/inkcel1 (draw_cast.py, draw_props.py, inkrig.ts, world.ts, story.ts, InkCel.tsx), entry
src/inkcel1-entry.tsx, stills scripts/inkcel1-stills.mjs, chunked render ~/inkcel-southasia-short/render_2k.sh + finish_all.sh.
Voice ca2b8a4d 0.76 (60.1 s, 3.4 w/s); 9 line pauses shortened in the mix only (warp.json + toOld() in story.ts) for the scorer.

DONE 2026-11-28 night: One_Poet_Two_Anthems_2K.mp4 59.3 s, 22/24 (bed + pitch), motion PASS 5.07, visual gate PASS round 4 (R1-R2 FAIL). Awaiting user verdict.
Lessons (also in the skill's Worked example section): first draft 15/24 + motion FAIL 70 %/2.37 - cut-out poses read static,
17 key-pair cuts counted as hard cuts, cream world too bright (0.72) and unsaturated (0.39). Fixes: continuous acting,
lens arcs, sky-whips + 0.5 s glides, light 0.9 + twist dip, +0.2 saturation, finish_cel --autocapy (skin-tone test keeps captions off faces/hands, band 0.64-0.76 preferred), arcs 0.2*d + slow pan (parallax helps motion_check but hurts camera-move %), grain 0.009/crf 20.
Related: [[railball-short]], [[shorts-score-floor-22]], [[facts-primary-sources]], [[character-approval-gate]].
v2 2026-11-29 (owner: "boring, no camera movement, same character > 5 s"): rebuilt as 70 scenes = 1 per caption chunk (mean 0.78 s), v2/make_scenes.py -> shots.json + scenes.json; One_Poet_Two_Anthems_v2_2K.mp4 22/24, motion 8.30, awaiting verdict.
Lesson: dolly/orbit moves with parallax score only ~24 % "% frames in real camera move" (RANSAC similarity fit); pan + zoom (lens moves 20 % of dolly, FOV keeps framing, sideways pan 0.25*d) -> 35.5 %. Big pans push lead faces to edges: keep 0.12*d on lead scenes.
Calendar-page flips (in-world numbers), place swaps every ~5 s, energy-matched whooshes added to the locked mix (audio/add_whooshes_v2.py) without re-running the mix.
