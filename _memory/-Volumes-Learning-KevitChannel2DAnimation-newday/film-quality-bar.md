---
name: film-quality-bar
description: "What the user rejects in a finished 3D film (first cut of Kevit 1987, 2026-11-11) and the \"Katoon\" quality spec they supplied; check every item on stills AND motion before calling a film done"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 588129c9-641a-463c-b9c1-f8c11071b630
  modified: 2026-11-13T04:00:30.629Z
---

On 2026-11-11 the user rejected the first full cut of `kevit_1987` ("the current film is dead. Robots like feel there is no life") with this list, and pasted a quality spec titled "Blender 3D Animation Quality Improvement – Katoon" (channel name: Katoon). Their words, condensed:

- eyes do not blink; no eye contact between characters while talking
- characters look like wooden puppets; no movement, environment looks dead
- lip-sync mouth drawn "way below the actual mouth" (an overlay mouth under the painted smile read as a second mouth; they called one close-up "from any horror scenes")
- picture quality very bad; wants better resolution
- Kevit's voice does not sound childish
- trees shown "like a green circle"; things look like "geometry shapes", should look like "actual real world objects" (a box-and-blob pakhala bowl: "this is not Pakhala")
- props not connected to people (vendor and cycle, boy and tyre: hands must touch what they use)
- camera movement "not there at all"
- wants "old background music" and better BGM and SFX

The spec asks for: natural hands/faces, facial rig (brows, lids, blink, eye direction, jaw), less plastic materials (subtle SSS, proper eye material), three-point lighting with large soft lights, no orange cast, cinematic framing (CU 65-85 mm, medium 50-65, wide 28-35), moderate depth of field, grounded characters, animation principles, eye contact, AgX Medium High Contrast, 1920x1080 24 fps, and "inspect first, change incrementally, render test frames, compare before and after". Goal stated: stylised, not photoreal.

Second round, 2026-11-12, on the aerial/lane test clip (their words, condensed): child's "legs are inside the Ground" stepping off a verandah; cart driver "seems to be flying" (a chair-sit clip with no seat under him); "the village looks artificial as houses are placed in a line"; "Add trees in the fields"; "In 80s every village had a Pond"; "the houses are not made of Cement they are muddy". Also: use the Meshy models already in `~/Downloads`, and render 24 fps.

So for an old Indian village: mud walls, thatch or country-tile roofs, houses scattered along winding footpaths (never a grid), a pond with a ghat near the houses, trees on the field bunds. Check every seated or stepping figure against what is under it, from the shot's own camera.

**Why:** I had verified by frame counts, loudness and contact sheets, and judged staging "fine" on thumbnails; none of that measures life, contact or appeal. (My reading: they judge like a viewer, on faces and motion first.)

**How to apply:** Before any long render, show the user test stills and a short test clip of the worst-case shots (close-up dialogue, a prop interaction, a wide exterior) and get a yes. Never build visible environment from primitive boxes and blobs; use real models and PBR textures (Poly Haven CC0, existing Meshy props). Send the user the 1080p file or a high-bitrate copy, not a 540p proxy (the 30 MiB upload limit forced a 540p copy; say so plainly). Related: [[lip-sync-required]], [[no-extreme-closeups-meshy]], [[meshy-for-characters]].

Third round, 2026-11-12: the user sent a still of the dahibara man ("person and the cycle is not connected"), the same contact fault as the first cut. Cause: the IK pinned his wrist on the grip, so the 20 cm finger-less Meshy hand hung past it, and the cycle moved on its own linear keys. Fix in `kevit_1987`: `cine.aim_rig` lays the hand palm-down over the bar (wrist behind and above the grip), and the cycle is keyed every frame from his track. Before showing any shot where a hand uses a prop, render the contact from a close test camera (`film.py --lookat x,y,z,tx,ty,tz,lens`) as well as from the film camera.

2026-11-13 sweep of every hold before the full render: two more holds were out of reach. Mausi's pump target sat 0.43 m below her shoulder, and Mishra's scooter holds were crossed (right hand to the grip on his left, left hand to a saddle 0.6 m away), so his arm vanished behind the headset. The adult Meshy arms reach only 0.37-0.38 m from shoulder to wrist. Before adding any hold, check the reach: `--ikdebug` prints target, wrist and shoulder, and any wrist more than 2 cm off target is a hand in mid-air. Measure the prop's geometry (handle or grip) rather than guessing.
