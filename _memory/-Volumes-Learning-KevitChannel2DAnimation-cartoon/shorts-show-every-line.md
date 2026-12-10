---
name: shorts-show-every-line
description: (2026-11-29 HARD RULE: new scene per 1-3 word caption chunk, same character <= 2 s; Tagore + Wagah called boring) (2026-11-13: now every key WORD gets its own scene) "User rule 2026-11-09 - every spoken line of a short gets its own literal, moving picture (numbers as crowds, time as day/night, places as travel), with cinematic angles"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 5d6deb06-c4c2-4d93-ba17-5865ebe7675a
  modified: 2026-11-09T16:57:42.125Z
---

Each narrated line must be shown on screen literally and with motion, not just staged near the action. The user's notes on the hedge short v1:
"when the dialogue says 14 thousand, you must show a cinematic drone view of the people", "every day and night: change the visual scene to
show day and night light rotating", "show the giant hedge: dramatic low-angle reveal shot", "London to Constantinople: cinematic travel
sequence", "hunting for salt: show salt", "make each scene moving ... this will make the viewers hooked". Then: "please make the Giant Thorn Hedge"
(the hero object must look like its name: real thorns, not green blobs).

**Why:** the user judges the hook by whether the picture illustrates each phrase; a correct-but-generic shot under a vivid line loses viewers.
**How to apply:** when writing shots.md, give every line (especially the first 12 s) a literal picture: counts -> big crowds (billboard
instancing), times -> time-lapse light, distances/places -> travel sets, objects -> close-ups, hero objects built to match their name and
shot with a dramatic angle. Accept a few extra hidden cuts for it. Related: [[great-hedge-short]], [[shorts-crowded-background]], [[retention-story-short-skill]].


2026-11-13 (cooker short v2): "for each word we will be showing scenes so build accordingly": every key word (nouns, numbers, actions, places) gets its own literal picture change, not just every line.

2026-11-29 (overnight batch review): "Only Ramappa temple video looks good. Other 2 are boring and there is no camera movement at all. same
character remain in the screen for more than 5 seconds. Make sure for each word there should be a new scene."
- Ramappa passed: 80 word-beats in 50 s, a NEW subject every 1-2 words (brick, lake, tower, pillars, scales, sawdust, kiln), camera travelling.
- Tagore (28 shots / 60 s, poet in front of same building 3-8 s) and Wagah (same two guards 0-5 s and 20-28 s, flags vs sky 5 s) failed,
  although both passed motion_check (5.07 / 5.36) and score 22/24. **motion_check and pixel-similarity metrics do NOT catch this**
  (tested: Ramappa scored worse on them). Only a plan check + a person/vision look at a 2 fps contact sheet catches it.
**How to apply:** plan one scene per caption chunk with its own literal SHOWS + camera move; same lead <= 2 s in a row; >= 35 % scenes
without the lead; check with `~/.claude/skills/inkcel-3d-short/scripts/lint_shots.py` (v2) and a 2 fps contact sheet before delivery.
My new inkcel skill had "picture changes ~every 2.3 s" which contradicted this rule: always check new skills against these memories.

2026-12-05 (basmati short, all-Blender, 4 set-builder agents): first final had 12 wide scenes, one framing per sentence, slow
cameras. User: "there no movement of camera and most importantly word by word scenes and movement ... money show money, up show up,
punjab show punjab, when India larger aerial view and show india. continuous movement of the camera. each new words new scenes...
Otherwise we will be missing hook ... mostly ricksclips style." My mistake: the builder brief asked for one finished still per
scene, so the rule never reached the builders. Asking for wide landscapes ("clearly visible") does not relax this rule.
**How to apply (Blender with builder agents):** write the word-timing sheet (word -> 30 fps frame per scene) BEFORE briefing, and
make the builders' deliverable a shot per 1-3 words with a visibly moving camera and the literal subject close (30-60 % of
frame), plus insert clips for words their set cannot show (money, India aerial, state name boards). Joins Ricks-style: camera
travel inside a set, blurred whip-pan between sets, never a bare hard cut. What worked in 35 min on the day:
`Projects/basmati-war/RESHOOT.md`, `WORDS_BY_SCENE.md`, `tools/edl.json` + `tools/assemble.py` (whips, cut detection). Motion
went 1.29 -> 7.58. Related: [[basmati-short]].
Same day, 17:40, after the per-word cut with whip-pans (motion 7.68 PASS): "Better but you are forcefully showing roads and mountains,
without actual meaning ... Rice show rice, fight show fight, court show judge inside court, Madhya Pradesh show people lifestyle,
same for Punjab, export rice show people loading onto the ship, wide and close angles... otherwise just moving camera left and right
or top bottom doesn't make sense." **A moving camera on scenery is not a picture of the word.** Plan the shot list as word -> the
THING (object, person doing the verb, place with its people), and order the missing things as insert clips at planning time
(rice macro, porters loading the ship, courtroom interior with judge, village life per state, the fight close). A state name =
its people's life, not its map or its hills, unless the line is about borders.
