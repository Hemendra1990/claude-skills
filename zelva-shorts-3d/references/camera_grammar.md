# Camera grammar (from five beat logs, observed)

Check a plan with `python3 scripts/zelva_beats.py beats.json` before building anything. Full logs: `shotlogs/`.

## The one idea
The camera is the editor. A new composition arrives about every 1.6 s, but only one in six arrives by a visible cut.
The rest are reached by the camera travelling: push to a face, pull back to show what the face is looking at, swing
along an arm or a rifle to the next person, fly through a window. Each location is one long choreographed take of
9-14 s holding 6-10 compositions.

This suits a built 3D set better than it suits cutting: one set, one camera curve, actors hitting marks on words.

## Numbers
| | Range in the five | Gate in `zelva_beats.py` |
|---|---|---|
| Beats per 10 s | 5.5-6.7 | 5.0-7.2 |
| Mean beat | 1.5-1.8 s | longest single beat <= 6 s |
| Beats reached by move | 60-71 % | >= 55 % |
| Visible hard cuts per 10 s | 0.8-1.3 | <= 1.4 |
| Hidden cuts per film | 6-13 | >= 3 |
| Static beats | 0-19 % | <= 20 % |
| Longest take | 9.7-14.3 s | 8-15.5 s |
| Face-led sizes (ECU, CU, MCU) | 30-38 % of beats | 22-50 % |
| Wide sizes | 23-33 % | 18-40 % |

## Arrival moves, most used first
1. **Push-in**, often fast (6-10 frames), ending one or two sizes tighter. 11-23 per film.
2. **Pull-back reveal:** start on a face or object, pull out to the wide that shows the next action. 4-21.
3. **Orbit or arc** round a character, 20-60 degrees. 4-11.
4. **Whip pan** to the next subject; a third of them hide a cut. 3-8.
5. **Ride an object:** pan or tilt along a rifle barrel, an arm, a rope, from a clock to the man under it, from medals up to the face.
6. **Follow** a walking, running or falling body.
7. **Through an opening:** door window, carriage window, hatch, out and back in.
8. **Foreground wipe:** a body, sleeve, pillar or sail crosses the lens.

## Where cuts hide
Push into something that fills the frame (a lit door pane, fire, foam, a splash, a white hatch), a whip blur, a
foreground wipe, a muzzle flash, a dark frame, an eye-to-eye match (push into one face, pull out of another: used for
every age jump), or holding the lead still while the world behind him is swapped.

Visible cuts are kept for: a new speaker, a jump in time, going under water, and one fast montage per film
(day/night/day on a locked framing, 4-7 cuts inside 2 s) to show months passing.

## Staging rules
- **Frame 0** is a person, in 4 of 5 the lead's face in his worst moment, already in motion. Two or three compositions
  and 4-5 caption cards inside the first 3 s.
- **Literal and early.** Each noun or verb is on screen as it is said, typically 0-6 frames before the word
  (up to about 20). Abstract phrases ("millions could die", a year) are covered by a face.
- **Alternate scale hard:** an insert of a hand, blade, lever or medal about every 12 s; ECU to aerial inside one move.
- **Dialogue:** the speaker alone, face to lens, MCU or CU (or a low full-body shot for a shout), reached by a cut or whip
  that lands 0-8 frames before the first word. Mouth opens on word groups. The camera leaves on or before the last word.
  No two-shot conversations, no reaction shots. Long lines leave the face mid-sentence for inserts.
- **Action templates repeat:** the gunfights in one film all run wide over the gun, flash, snap push to the victim, snap pull-back.
- **A weapon or a hand at the lens** four times in one film; foreshortening toward the lens is a house move.
- **Ending:** a push or pull that settles on the hero image and holds 1.2-3.8 s. No fade, no card in the references.

## Building it in a 3D set
- Lay each location out as **stations** along one curve: every station is a composed frame with its own subject, and
  the curve between two stations is the arrival move. `world_kit.camera_path` + `camera_report` from `zackd-3d-shorts`.
- Key the camera to **word times**, landing each station 2-6 frames before its word.
- Ease in and out hard: travel in 6-12 frames, then drift (never stop) for the rest of the beat. A beat with no drift
  is the "static" the gate counts.
- Hidden cut between two sets: end take A by pushing into an emissive or dark object until it fills the frame; start
  take B on a matching flat field. Render both; join on the fill frame.
- Extras need marks too: the references move a crowd on the hook word ("everyone else runs").
