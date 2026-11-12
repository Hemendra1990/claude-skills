---
name: viking-greenland-short
description: Short "The Viking Who Lied About Greenland" (2026-11-09) - Erik names ice Greenland to lure settlers, Leif's Wine Land payoff; first RIGGED cast (2D skeletal rig, live in three.js); DONE 2K 20/24 2026-11-09
metadata:
  type: project
---
User prompt 2026-11-09: "/retention-story-short Historic Vikings funny story with actors actually rigged and best looking scenes".
Story: outlaw Erik the Red finds ice, names everything after himself, calls it Greenland to attract settlers (Landnámabók primary:
"if the land had a good name"), 25 ships sail, 14 arrive; Iceland named by Flóki after his livestock died; payoff Leif names "Wineland".
Unreal device: Erik's deadpan sheep ("Baaad") as the mocker, since inventing a human mocker for real events breaks the real-people rule.

Folder ~/viking-greenland-short (SCRIPT.md facts + trends, voice.txt 239 words lint clean except deliberate statement-form "Wait."),
characters/ sheets + rig_demo_walk.mp4. Code elephants-bees src/videos/viking: rig.ts (skeleton, IK, clips, GEST poses), cast.ts
(costume builder, LOOKS, quad rig, raven, sign board), actors.ts (live canvas-texture actors), world.ts, VikingSheet, VikingWorld.

"Rigged" interpretation: true 2D bone rig in the approved house style, redrawn every frame (not baked PNG cards). Offered 3D Rigify as
the alternative. Gotchas: props held at the side are drawn before arms; a sign board in front of the face breaks the face rule, so
the one-hand plant puts the pole at IK target [310,-220] from the pelvis; vertical 9:16 frames are narrow (half-width ~0.29 x distance),
so stack extras in depth, not sideways; keep each place's ground/hills out of other places' sight lines.
Related: [[retention-story-short-skill]], [[character-approval-gate]], [[shorts-crowded-background]].

Cast approved 2026-11-09 ("Yes, build it"). Voice 63.8 s (ca2b8a4d seed 512 speed 0.875 gap 0.035): "Baaad" read as "Bod" and
"Wineland" as "Weinland", so the script uses "Baaa. Bad." and "Wine Land" (both pass ASR). Comp VikingShort (story.ts word-keyed,
world.ts GL/SEA/IC/FL/VL), audio ~/viking-greenland-short/audio/viking_audio.py. Full 0.4-scale preview renders in ~1 min.
Staging gotchas: ship close-ups must use ship-local camera points (story.ts SC()) INSIDE the hull, above the raised bow gunwale,
looking aft; fleet ship 0 is 14 m, not 16; hulls need a deck plane or the sea shows inside; a terrain raise term (|x - centre| - 40)
buried a whole place 1.8 m deep; whips should land within ~8 frames (cut keys look only partly up).
DONE 2026-11-09: ~/viking-greenland-short/Why_a_Viking_Named_Ice_Greenland_2K.mp4 (+_phone), 61.3 s, -14 LUFS, score 20/24.
Scorer lessons: lightning as a white overlay counted as 10 hard cuts (use 8-frame swells, peak 0.22); "real camera move" needs >= 2 px per
15-fps sample, so add an angle-based drift (~1.6 deg yaw) and make tracking cameras overtake the subject; voice gaps came from breathy
tails, fixed by squeeze threshold -28 dB (check ASR still word-perfect; keep -36 on lines where a soft word gets clipped).
2K render at concurrency 4 crashed Chromium at the 25-ship fleet; render in chunks at concurrency 2 and concat.
