# Blender cinematography for documentaries (doc-cinematographer and doc-environment-artist read this)

The camera tells the story. Each shot answers one question the narration has just raised, then raises the next one.
`doc_craft.md` covers the documentary grammar (acts, archive, maps); this file covers the 3D camera.

## Shot list fields (`shots/SHOTLIST.md`, one row per shot)
`id | beat id | duration | story job | size | lens mm | camera height | move + motivation | subject | light mood | sound cue`
Story jobs: ESTABLISH (where/when), REVEAL (hide, then show), SCALE (compare to a person or known object), EXPLAIN (mechanism,
usually exploded), FOLLOW (journey, action), REACT (consequence, aftermath), BRIDGE (time or place jump), PAYOFF (the image the
cold open promised).

## Lenses and sizes (36 mm sensor)
- 14-24 mm: establishing interiors, the scale of a dockyard or a ship's deck. Keep verticals straight (camera level, shift if needed).
- 35-50 mm: people-scale medium shots, faceless hands at work, objects on a desk.
- 85-135 mm: compression for drama (a ship against a storm, a tower over a crowd), pulls the background close.
- 100 mm macro (focus distance 0.1-0.4 m, f/2.8-5.6): mechanisms, gears, escapements, text on a plan. DOF on, aperture blades 7.
- Never the default 50 mm for every shot. Vary by story job: at least 3 lens families per act.

## Moves (each needs a motivation in the shot list)
- **Push-in** (dolly, 2-8 % of the distance over the shot): emphasis, "look closer". Not on every shot; at most 1 in 3.
- **Pull-back reveal**: start on a detail, end on the context (the watch in a hand, then the ship, then the storm).
- **Lateral track with foreground**: parallax sells depth; put a foreground element (rigging, railing, column) within 1 m of the lens.
- **Crane / pedestal**: rise over a wall to reveal a place; descend from sky to street to enter a scene.
- **Orbit (30-60 deg)**: only for a hero object or an exploded assembly, slow, eased.
- **Locked-off**: let the action move (waves, a pendulum, a crowd). Silence + locked-off = weight.
- **Follow**: the camera moves with a moving subject (a ship, a cart, a moving part), never ahead of it without reason.
- Rigs: dolly = Follow Path on a Bezier; crane = camera parented to a rotating/raising empty; subtle handheld = Noise modifier on
  rotation, strength 0.15-0.4 deg, scale 40-80 frames, only for "eyewitness" moments. Rack focus = keyframe `dof.focus_distance`.
- Ease every move (Bezier, auto-clamped); never linear starts/stops except continuous tracking.

## Continuity
- 180-degree rule within a scene. Screen direction for journeys: outbound left-to-right, return right-to-left; keep it across maps and 3D.
- Match cuts between eras: same framing, then-and-now (the 1761 deck, then the museum case today).
- Light motivates mood per act: cold blue fog for disaster, warm low sun for craft and workshop, hard noon for trials and judgement,
  candle/lamp for night writing. Set it in the shot list; do not let every shot default to the same HDRI.
- Scale cue in every ESTABLISH shot: a person, a door, a known object.

## Exploded views (owner rule: whenever the narration describes how a thing works or what it is made of)
Script: `scripts/blender/exploded_view.py` (`explode`, `hold_and_reassemble`, `label`, `focus`, `fit_camera`, `turntable`).
1. Show the object whole and working first (2-4 s): the audience must know what it is before it comes apart.
2. Explode along ONE readable direction (`mode="axis"` for stacked things like watches and engines; `mode="radial"` for
   assemblies with a hub). Stagger 2-4 frames per part, outer parts first, eased, 1-1.5 s total.
3. Hold while the narrator names parts. Labels appear one at a time on cue (`label(..., frame_in=beat_frame)`), beside the part on
   the camera's right, max 3 on screen. Labels use the film's font and colour.
4. Ghost everything except the part being explained (`focus`, alpha 0.1-0.2), then animate that part doing its job
   (rotate the gear, rock the escapement, swing the balance).
5. Reassemble, or cut to the working object in its real setting (in the ship, in the hand, in the tower).
6. Camera: `fit_camera` frames the exploded state, aim the tracking empty at the exploded centre, slow 20-40 deg orbit while exploded.
   Studio look for exploded shots: dark seamless backdrop, a soft key, a rim light; or keep the real environment blurred behind.
7. Accuracy: the parts, counts and arrangement come from plans, museum photos and FACTS.md. If unsure, simplify and say "simplified" in a super.

## Previz before final render (Gate 4)
- Block every shot with greybox or proxy assets, EEVEE at 960x540, 12 fps playblast, the real camera and lens.
- Cut the previz to the guide voice (`doc_timeline.py`), review as an animatic. Change cameras now; it is free here and costly later.
- Final lighting and assets only after the owner approves the previz animatic.

## Render
- 1920x1080, 24 fps, EEVEE for most shots (fast on the Colab L4), Cycles only for glass, water caustics or brass close-ups.
- PNG sequence per shot (`blender/renders/<shot>/####.png`), motion blur on for moving parts, film grain added in the edit grade.
- Use `colab-blender` for heavy shots; give each builder its own render folder (Trincomalee lesson: one agent wiped every group's folders).
