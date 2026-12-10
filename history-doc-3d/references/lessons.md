# Lessons

Append after every film: what the owner said, what broke, what now catches it.

## Kanchi Vijay 3D (2026-12-08): 11:42, Odia, 131 shots, 43 dialogue lines
Owner: "everything else look good", later "I loved the way you made it. so please make it better next time".
One correction: ଅଜା, not ଆଜା (audio).

| Shipped or late defect | Now caught by |
|---|---|
| ଆଜା spoken; only the fixed lines were ever transcribed | `watch` list in story.json; voice.py transcribes every take |
| Speaker's head out of frame or mouth behind captions (0:00, S008, S013, S023, S039, S042, S085) | `check.mjs` |
| Standing girl had no legs under her skirt | rig fixed; look at the whole character sheet at full size |
| Judge ran after the owner approved | judge the 480p draft first |
| Narration said stone inscription; the evidence was a copper plate (old script reused) | fact check reused lines too, and "see" lines |
| Staging gave a rider a different horse colour from the cast notes | "what things look like" section of FACTS.md |
| One character's name spelled two ways | name list in FACTS.md; search all text before the kit |
| Voice only 11.4 LU over music | mix.py fails outside 12-16 |
| Preview chapter buttons reported working but dead | click what you tell the owner about |
| Progress counts told to the owner were wrong | quote the tool's "shots not staged" number |

## Second-agent trial of this skill (2026-12-08)
| Defect that got past the first tools | Now caught or fixed by |
|---|---|
| `super` given as an object printed `[object Object]` | linter checks field types |
| Speaker half behind a curtain passed (only the face centre was tested) | check tests five points of the face |
| Film ended mid-note; the delivered Kanchi film does too | mix.py fades with the picture; qa.py fails a cut-off ending |
| Elephant rider floated ahead of the howdah when seen from the front | rider position fixed |
| `pointUp`, `raiseOne` drew the hand across the face | poses redrawn |
| Crown clipped on the character sheet | sheet has headroom |
| Seated girl looked sunk inside her stool (also in the Kanchi film) | stool sits behind her card |

## Bisar Mridanga (2026-12-08): 10:42, Odia, 118 shots, owner asleep for the whole run
Owner asked: narrator voice Jo4sNJcZ2xDxgfXsxY76; characters speaking in different tones; references at the end; a judge
for camera angles, bodies sunk into objects and faces; a living environment; an editor going through every frame;
three.js only. Owner not available, so Gates A and B were skipped and the choices were reported at the end.

| Defect found before delivery | What catches or fixes it now |
|---|---|
| Riders sat on the horses' necks (the horse model's origin is its neck) | `seat()` offset in `sets/common.js` |
| Back of a shaved head with a topknot read as a face with a long nose, also in the last shot | redrawn in `cast/draw.js`; look at every back view |
| Tilak and necklace drawn on back views; wrong kneeling legs; eye whites bloomed at night | fixed in `cast/draw.js` |
| A `hides` entry excused a real defect: the disguise change happened behind a haystack | `hides` is for a moment only; the staging judge reads what the shot has to show |
| A wooden seat seen end-on read as a floating black cylinder; a blindfold swung up like a plank | look at held and seat props from the lens, never point a cylinder at it |
| A signboard on a set carried a readable, wrong king's name | no readable text on set props unless fact-checked |
| Night shots unreadable on a phone | shadow lift on night presets in `engine.js` |
| Map label outside the frame when the camera move started | check labels in the first frame of the move |
| Frame 0 black (opening fade) | `timeline.py` has no opening dip: frame 0 is the hook |
| Army tents looked like a circus | dull canvas colours in `world/kit.js` |
| 3D drum read as a basket | `mridanga3d` in `shots/props_extra.js` |

- Order that worked: `check.mjs`, then `judge.mjs`, then contact sheets by eye, then two editor agents on frames, then a
  staging judge, then `video-judge`. Machine checks passed shots that were plainly wrong on screen: the eye passes matter.
- Staging 118 shots was split over agents by act with one brief; shared files (`draw.js`, `common.js`) were edited only
  by the main session.
- An official magazine site had an expired certificate; the public PDFs were read with certificate checking off, and the
  owner was told.
- Script gate failed on the first draft; budget for one rewrite round.
- 480p render of 10:42: about 2 min with 2 jobs.

## Technical
- `march_theme` starts about 17 dB quieter than its body; on a short stretch mix.py then reports the music far too low.
- ElevenLabs eleven_v4 Odia: the "excited" tag and some seeds say the wrong first vowel. Transcription uses Scribe v2
  with `language_code="ori"` ("ory" is rejected). Odia ଅ sounds near "o", so a transcript may read ଓଜା for a correct ଅଜା.
- A new take changes length. If the picture is already approved, fit it to the old duration with `atempo` (up to 1.09).
- Camera fill light and `pbr(..., {boost})` fix dark interiors; bloom above 0.2 makes lamps glare.
- Petals close to the lens become giant polygons: keep particle boxes away from the camera.
- Map: the 1:50m coastline misses the Chilika sand spit (patched in map.js). Labels go on layer 1 or the sea mirrors them.
- Dev server: hot reload stays off (it broke screenshots). A new file in `shots/` or `public/` may need a restart of `npm run dev`;
  render.mjs, check.mjs and shoot.mjs start their own server, so they never see stale files.
- zsh does not split a string of arguments; ffmpeg here has no drawtext.
- Timing measured on this Mac for the 11:42 film: staging 131 shots about 20 min; check.mjs 21 s; 480p draft 2.5 min
  (2 jobs); 1080p about 9 min (1 job); after a fix to one act file, 4 of 17 chunks and 50 s at 480p.

## Simulia hooch film (2026-12-09, Odia, recent news, 7:27, 160 shots)
Owner at Gate B, verbatim: "Overall the movie is slow and feels boring"; "work on the sound design, add village sounds like birds, cows. based on the location and timing add the bgm and sfx"; plus nine picture notes. Final: "looks good render final".

| What went wrong | Rule now |
|---|---|
| First cut: 8:17, 93% voice, average shot 4.7 s, ambience near -38 LUFS, 3 sfx: felt like a slideshow | at Gate B-1 the cut must already average under 3 s outside cards; run `tools/pace.py` early; gaps from `story.json` `pace` |
| Voice at natural ElevenLabs pace was slow for the owner | stretch with ffmpeg atempo after transcription (narration 1.12, dialogue 1.06), keep raw files, re-transcribe a sample; do not re-record |
| Long single shots of a staged scene | `splitShots` in `shots/lib.js`: action runs once on scene time, each cut changes only the lens; give the scene that many shots in `story.json` and keep cue offsets in `tools/sound/cues.py` in step |
| Maps-and-files stretch was symbols only | cut to the family at the ward bench every few seconds; two reused poses were visible, make four |
| `hand3d` mannequin hands read as giant grey broken hands in close-ups (twice) | never use `hand3d`; inked cartoon hands (`cartoonHand`) sized to the head |
| Props on the veranda (bicycle, hens) sank into the floor | stand objects on the surface height (veranda top y 0.45); look at a still of every prop that sits on a plinth |
| Sickle floated above the crop | tool tips must reach the stalk line in the stroke's low frame; look at that frame |
| Vomiting scene: face hidden | show the face (front 3/4) and the cause, never only the back or a puddle |
| Half-built wall behind the yard | check every wide that shows the set boundary, not just the shot being fixed |
| New truck looked poor | a vehicle that moves must be built for its angle (rear 3/4 driving away), with tail lights and a load |
| Owner's timestamps were of the old cut and two pointed at a different shot | resolve each note to a shot id from the old `timeline.json` first, then fix; tell the owner which shot it was |
| Helper agents optimised the checker (counts hit 0 while the picture was wrong) | brief "fix the picture, not the count"; look at one still when a count reaches 0 |
| Sound judged only by level | audition at least the stings, the beds at three places and the foley once by ear before Gate B; level checks pass wrong sounds |
| ElevenLabs sound-effect credits: about 5,300 for 117 clips (11 per second) | budget it up front, reuse `simulia_*` library clips for village, ward, office and forest scenes first |
| Live news film | put "re-check toll and arrests on upload day" at the top of YOUTUBE.md and say it at Gate B |
| `originality_check.py` fails the kit without the words "sources", "credit" and "ai" | write a Sources line and an AI disclosure line in YOUTUBE.md |
| `charref.html?v=one&id=` takes the look key (`hm_bapa`), not the cast key (`bapa`) | an unknown id hangs the shoot: wrap in `timeout 120` |
| Timing: 160-shot 480p about 70 s; 1080p 11 chunks, 167 s on this Mac; originality check 8 s | |

Reusable files from this film are in `assets/simulia-hooch-pieces/` (see its README).

## Laxmi-Jagannath untold film (2026-12-09, Odia, lesser-known Puranic stories, 11:58, 184 shots)
Brief from the owner: research unknown stories of Lakshmi and Jagannath in the Puranas, "have a sound designer, and a guard agent to check that no character is sunk inside any object". Gate A: "yes go ahead". Gate B: "render the final. I am in a hurry" (four small wording questions left open; the film shipped as drafted).

| What went wrong or worked | Rule now |
|---|---|
| Machine sink/float pass flagged 187 shots; about 70% were false alarms (kneeling, seated, crowds, wading) | run the machine passes, then Opus judges **by looking** at first, middle and last frame of every shot, in parts; real defects were about 25 of 187 |
| One judging round is not enough | second round on only the fixed shots; the briefs are in `assets/laxmi-jagannath-pieces/` |
| Guard run only at the end would have found everything at once | run the guard after each act is staged, not only at the end |
| `legs:"kneel"` holds the hips about 0.45 m above the floor: a prop that hides the shins made figures hover (Shandilya, cooks) | use `legs:"sit"` on a floor seat where a prop hides the shins, and look at the still |
| Back-view `topknot` was missing: a man read differently from behind | fixed in template `cast/draw.js` |
| Poem and Purana characters shared looks: S434 had Shandilya's son wiping his head, an action from the poem (FACTS MUST NOT SAY) | give poem figures their own looks and keep Purana figures out of poem actions; the fact check reads every "see" line |
| Frame audit (`frame_audit.py`) caught a near-black night kitchen and a pale Milk Ocean that staging passes had accepted | run it on the 480p draft before the editors; fix by measured saturation and luminance, not by eye alone |
| Sound designer's and reviewer's measurements disagreed (a "+7.1 dB jump" was a 5 dB step) | the reviewer re-measures with one method and the designer applies those fixes; still audition 548-556 s style bed steps by ear |
| Scribe (`language_code ori`) returns Bengali, Hindi or Tamil script for correct Odia | judge a take phonetically; a low score alone is not a re-record |
| Helper agents optimise the checker | brief "fix the picture, not the count"; look at one still when a count reaches 0 |
| `video-judge` proposed a rewrite of the hook answer that adds claims not in FACTS | decline a fix that adds an unsourced claim; list it as an owner decision |
| Thumbnail with a top title: text crossed heads on a low-camera frame | `thumb.json` `"shade": "top"` (added to `thumb.html`); choose a frame with sky or roof above the figures |
| `originality_check.py` takes `--kit` as the YOUTUBE.md **file**, and `--style` as `key=value,key=value` | otherwise it crashes or fails on "credit"; add a credits line even if only CC BY models are used |
| ElevenLabs cost: voices about 3,900 credits, 28 sound clips 3,190 (+242 retakes) | budget both up front |
| Timing on this Mac: 1080p of 718 s, 18 chunks, 279 s; `qa.py` PASS at -14.3 LUFS, true peak -1.4 dBTP; 1.3 GB master | |

Reusable files from this film are in `assets/laxmi-jagannath-pieces/` (see its README).

## Punchkin and the Parrot (`punchkin-parrot`, 2026-12-10, 8:34, Odia, 163 shots)
- A floor and rug sharing a plane z-fight (blink). Keep layered floors ≥ 1 cm apart and add `polygonOffset`.
- When the dialogue says "thousands", show thousands: use `genieHorde` / `Crowd` with the sleep frame (col 8), not 10 actor cards.
- Riders on birds: use the glide frame (`sfEagleU` clip 0.72 s) with the rider seated on the overlapping inner wings via `eagleRide`. Never let a card hover between flapping wings.

## Pathani Samanta (`pathani-samanta`, 2026-12-10, 10:38, Odia): review and rebuild of an Antigravity draft
Owner: "I want to see real looking globe, spaces, planets, etc... real assets in blender/threejs 3D".
| What went wrong | Rule now |
|---|---|
| Globe and planets were canvas drawings with fake glows; owner rejected the video | space shots use photo textures and real lighting. Reusable: `Projects/pathani-samanta/web/src/world/space.js` (Earth day/night/clouds/atmosphere, planets, Sun, star dome), textures in its `web/public/tex/space/` (Solar System Scope CC BY 4.0, credit required) |
| A foreign city named in the script was a red box on a slab | build the landmark: `Projects/pathani-samanta/web/src/sets/london.js` (Tower Bridge, Big Ben, Thames at dusk) |
| `map_odisha` route, pins, labels and palanquin never showed: hills rose to 16 units and the camera aimed at y=1 | map cameras are relative to `set.ll(place).y`; keep state-map relief low; open one still of every map shot and read its labels |
| Map-scale palm model rendered black | map palms are built like the tree crowns |
| Name tags tiny in the sky, huge cards cut by the frame, empty red "?" boxes | one auto-width name card and a screen-space size and position clamp (`fitLabels` in that project's `engine.js`) |
| `check.mjs` passed with 0 errors while all of the above was broken | it checks speakers and mouths, not props, maps or labels: read a sheet of every shot by eye |
