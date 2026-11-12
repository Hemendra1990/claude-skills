---
name: mountain-man-short
description: "Short \"Why This Man Fought a Mountain for 22 Years\" (Dashrath Manjhi, Gehlaur): first shaded-cast short, DONE 2K 53.6 s 20/24 on 2026-11-12; blind panels 48.2 then 50.6 vs reference 57.6 / 56.3 of 80, not passed; long Hindi dialogue film of the same story requested next"
metadata:
  node_type: memory
  type: project
  originSessionId: c65de5d0-80d5-49ac-a68c-7e6be38f65c1
  modified: 2026-11-12T05:12:52.951Z
---

User prompt 2026-11-12: "/cartoon-3d-short find a new topic and build with shaded cast", with a screenshot naming the topic
(Dashrath Manjhi, "The Man Who Broke a Mountain for Love"). Cast gate answered with a plain "yes".

DONE: ~/mountain-man-short/Why_This_Man_Fought_a_Mountain_for_22_Years_2K.mp4 (1440x2560, 53.6 s, -14.0 LUFS, 825 MB)
+ _phone (1080p) + _share (720p, 18 MB). Score 20/24 (misses: end-card tail, % voiced, voice over bed by the audible-music rule,
narrator pitch). Frame QA clean.
- Angle (the story is heavily cloned on YouTube): the reason is withheld, the village's mockery is the debt, the ending is the
  government needing over 25 more years to add the tar. Hook: "A man sold his goats, bought a hammer, and picked a fight with a mountain."
- Story folder: SCRIPT.md (trend and clone check, facts with sources, not-used list, result), voice.txt (line 2 says "Gehlore" for the
  voice; captions map it to Gehlaur), gen_timeline.py, voice_vs/ (51.3 s, ca2b8a4d seed 512 speed 0.875; line 5 had to be re-rolled to
  seed 512 because the script's last retry said "You're one"), audio/mountain_audio.py ("The Hammer" march in D, hammer blow per picture
  blow), shots.md, YOUTUBE.md, qa/ (scores, blind1, blind2 with RESULT.md), v1/, v2/ (earlier builds).
- Code: elephants-bees src/videos/mountain (entry src/mountain-entry.tsx; scripts/mountain-stills.mjs, mountain-sheets.mjs):
  gehlaur.ts (ridge height field with setCut 0..1, huts, market town, tar, memorial, desk, signpost, lamp, routes, pennants),
  gkit.ts (BlenderKit GLBs in public/mountain/kit), gextras.ts (crowds), gstory.ts (word-keyed), MountainShort.tsx.
- End card: real road photo by Sumita Roy Dutta, Wikimedia Commons, CC BY-SA 4.0 (public/mountain/ref/road.jpg) + two real headlines.

Blind panels, eight reviewers each, ours / reference of 80: build 1 48.2 / 57.6; build 2 50.6 / 56.3. Not passed, reported as returned.
The delivered file is build 2 plus changes not re-judged (no star specks, closer market shot, fewer repeated slabs, pennants).
The shaded cast did not close the gap (the flat-cast langur short got 53.1): the set decides the score. Reviewers' faults and the rules that
follow are in retention-story-short templates/shaded_cast/README.md.

Next request from the user, sent mid-build 2026-11-12: "After the short generation is complete, please generate the long version of it
with cinematic videography film in hindi audio. Use/create All the Assets in blender. This Hindi Video should be of type Narrative
Storytelling with Character Dialogue."

Related: [[langur-men-short]], [[blind-panel-honest-review]], [[blender-blenderkit-pipeline]], [[cartoon-3d-film-skill]], [[voice-picks-by-ear]], [[hindi-narrator-voice]], [[character-approval-gate]].
