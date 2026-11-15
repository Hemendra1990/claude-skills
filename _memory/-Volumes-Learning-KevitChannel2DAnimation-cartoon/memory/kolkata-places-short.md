---
name: kolkata-places-short
description: "Sequel to the Howrah short: why crowded Kolkata keeps the Maidan unbuilt (Fort William's clear view, fort never attacked); UK + US audience; DONE 2K 21/24 on 2026-11-10, unpublished"
metadata:
  type: project
---

User prompt 2026-11-10: "create another Video with famous places in Kolkata, Make look and feel better and eye catching", then
"target Audiences in England and USA, so prepare accordingly". Asked because the Howrah short was doing well ([[howrah-bridge-short]]).
Topic picked after a YouTube scan (Maidan / Fort William angle had 1 Short with 78 views; Victoria Memorial "painted black" and the
rotating angel are cloned, 700K+ tops): one of the most crowded cities keeps a thousand-acre field unbuilt because the army controls it;
tour of Victoria Memorial, Eden Gardens, cathedral, race course, Shaheed Minar, WW2 Red Road runway; turn = the old fort fell in four
days in 1756, the new one (eight sides, about 600 guns, two million pounds) cleared a village and a tiger jungle for a clear view;
payoff "Six hundred cannons that never fought an army. Their only victory is a lawn." Pigeon critic returns in his raincoat.
UK/US choices: Central Park and Hyde Park comparisons, feet and acres, British East India Company and Queen Victoria up front, English shop signs.

Folder ~/kolkata-places-short: SCRIPT.md (trends, clone check, fact table with sources, not-used list), voice.txt (260 words),
characters/ (1_full_cast, 1b_extras, 2_poses, 3_in_scene). Code elephants-bees src/videos/maidan: cast.ts (Howrah kit + tricorne, beret,
flying helmet, wig, long beard; props stop sign, brick, tower, bat, telescope, plan, camera, paddle; generic `beast` builder for goat,
tiger, horse; Victoria only as a bronze statue), MaidanSheet.tsx, mworld.ts (field, river, merged city blocks with bay textures, Victoria
Memorial, octagon fort with instanced cannons + hero cannon and nest, Eden Gardens, Minar, cathedral, race course, kites, jungle with
setClear, old fort, boat, 1944 planes; eras modern/old/war), MaidanWorld.tsx (test shots, `at(cam, look, depth, lat)` placement helper).
Own entry src/maidan-entry.tsx; scripts/maidan-sheets.mjs, scripts/maidan-world.mjs.
Cast approved 2026-11-10 ("yes, build it"). DONE the same day: ~/kolkata-places-short/Why_Indias_Most_Crowded_City_Guards_an_Empty_Field_2K.mp4
(1440x2560, 64.9 s, 441 MB), _phone.mp4 (25 MB), _share.mp4 (22 MB); shots.md, YOUTUBE.md, qa/. Score 21/24: misses are saturation 0.57
(kept vivid for "eye catching"), voice over bed (audible-music rule), narrator pitch. 2 hard cuts. Also in the folder: gen_timeline.py,
audio/kolkata_audio.py ("Maidan March", D major 108 bpm, about 165 cues). Code adds mextras.ts (park outlines, rejected buildings, Howrah
Bridge card, price tag + coins, cobweb, side numbers, `makeCrowd` instanced billboard crowd for people, goats, soldiers), mstory.ts,
MaidanShort.tsx (HTML label pill for counters). A 2K render took about 2 minutes.

Lessons:
- Voice a little long or starting late: `atempo=1.012` plus `atrim=start=0.07` on voice.wav and the same maths on words.json / lines.json
  fixed duration (65.8 -> 64.9 s) and first-word (0.14 -> 0.07 s) without a new take. Re-run gen_timeline and the audio after.
- Hook sound hits: sustained horns and bells did not register (0-1 transients in the first 3 s). Short percussive hits (smack, clap,
  thunk) at -1.5 to -2 LU, with the loudest hits later in the film pulled to -5, gave 4.
- People near a moving camera slide under the caption (a tourist's face sat under "marble"). In a move toward a landmark, keep visitors
  on side paths outside the centre third, and check three frames across the move.
- When the look target swings past the camera the view whips and scores as a cut. Stage it so the subject comes toward the camera
  (pigeon flying from the bridge to the cannon, bridge behind the cannon) instead of turning the camera round.
- A look target that switches to a moving object must blend in (ramp), or it pops.
- Bright green world grade: gamma 1.5, saturation -0.15, contrast 0.43, brightness 0.035 gave brightness 0.64 and value range 0.74.
- Line density sits on the edge (0.066 against 0.067) when no big character is in frame; ink widths 4.9 near / 2.7 far passed.
- A top-down "map" of a 192 x 300 m field fills the portrait frame from 320 m at fov 60; outlines and labels laid flat on it read well.
- Trees on the line of a crane-up or a tilt-up fill the frame with a trunk; leave a gap in the row there.

Facts not to use: goats "arrested" for eating police files (single source, Open magazine), Victoria Memorial painted black in WW2,
"star fort", trams crossing the Maidan today, exact acreage (sources say 988 to 1,400).

Related: [[retention-story-short-skill]], [[character-approval-gate]], [[shorts-show-every-line]], [[shorts-crowded-background]].
