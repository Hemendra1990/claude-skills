# Directing a dialogue film with the engine

Worked example: `templates/busfilm/` ("Gaon ki bus ka anokha safar", 12 scenes, 100 takes, 6:40). Read `scenes.ts` beside this file.

## The three layers
1. **`script.txt`** (the directing script). Dialogue from the parser, untouched, interleaved with timed actions:
   `@ 2.4 rv_out: the puppy tumbles out`. Write it with a small builder like `templates/make_script.py` ("L" = next line of the
   scene, "L|text" = split a long line into two takes) so the Hindi is never retyped. Actions are where the film breathes: 1-3.5 s
   each, about 40 % of the running time. Give each one a short id; cameras, sounds and music key on these ids.
2. **`film.ts`** (the engine, reusable as it is). Per frame it finds the current timeline item and asks the scene for
   `bus(c)`, `cast(c)`, `light(c)` and a camera. Then it adds, for every person on stage: idle breathing and blinks, the
   mouth curve of whoever is speaking, a small talking gesture, eyes toward the speaker (or the speaker's `partner`), and a
   back-of-head drawing when the camera is behind the body.
3. **`scenes.ts`** (yours). One `defineScene({ n, light, bus, cast, cams, az, partner, extra })` per scene.

## Ctx: what a scene function gets
`c.it` current item, `c.k` 0..1 progress inside it, `c.t` seconds since the scene began, `c.on("id", ...)`, `c.before("id")`,
`c.after("id")`, `c.p("id", a, b)` eased progress through an item (0 before, 1 after), `c.q` the linear version, `c.speaker`.
Everything is a pure function of the frame, so any frame renders alone and chunks can be re-rendered in any order.

## Blocking (`cast`)
Return `{ id: Entry }`. `Entry = { who, pos, space?: "bus" | "world", seated?, pose?, expr?, dir?, lookAt?, look?, k?, tint? }`.
- A vehicle scene starts from `riders(c, { expr, set })`: everybody in their usual seat, driver at the wheel, conductor in the
  aisle; `set` moves, changes or removes (null) anyone for this frame. Getting off is a `walkTo(c, from, to, k, seed)` entry in
  world space; the same id simply switches space.
- `dir`: "front" / "rear" along the bus, "cam" (always faces the camera; the default outdoors), or a world direction `[dx, dz]`.
  The engine draws the back of the head when the camera is more than about 107 degrees round from `dir`. Use it on purpose: people
  walking away, a crowd watching the bus leave, the heads of the listeners in front of a speaker.
- Only the person who is speaking should turn round in a vehicle. When a whole bus turns to look back, a wide shot from the
  front shows a wall of hair (seen in the first reveal staging).
- Expressions: "grumpy" and "smug" draw half-closed lids and read as sleepy on screen; use "shout", "surprised", "worried",
  "happy", "thrilled", "laugh". `moodOf(c, base)` turns everybody's face to "laugh" during any action whose id contains
  `laugh`, "shocked" during `gasp` / `bump`.
- A child standing in the aisle is hidden by the seat backs. Stand them on their seat (`pos y = floor + seatH`, `seated: false`).

## Cameras (`cams`)
`cams[itemId]` is a function `(c, blocking, bus) => Cam`, or a list `[[0.5, fnA], [1, fnB]]` that cuts inside the item.
Lines without an entry get the automatic speaker shot `cover(speakerId)`, alternating medium and close; lines longer than 3.5 s cut
to the `partner`'s reaction at 60 %.
- `cover(id, "ms" | "cu", az, el)`: aimed at the head. Bus space: az 0 = from the front of the bus, PI = from the back (for someone
  who has turned round or stands facing the passengers). World: az -PI/2 = camera on the road side. Put per-scene defaults in `az`.
- Before trusting an automatic shot, draw the sight line on the seat plan: anyone seated between the camera and the speaker
  fills the frame as a giant head. The seating plan in `SEAT` exists to keep those lines clear (front two rows on the heroes' side
  empty; one person per double seat on the line to the second pair; the row in front of a speaker empty or on the far window).
- To shoot a standing speaker over seated people, raise the camera: `cover("nandu", "cu", 0.02, 0.42)`.
- Helpers: `fix(cam, amt)` slow push, `glide(a, b)`, `shake(cam, amp)`, `W(pos, look, fov)` world, `B(...)` bus space,
  `DRIVER(dist)` through the windscreen, `WINDOW(id)` from outside the bus, `POV` out of the window.
- Bus-space exterior cameras travel with the bus (tracking shots for free). World cameras let it drive through frame.
- Keep props and parked vehicles off the spots where end-of-scene cameras stand (a rickshaw hood filled half of six shots).
- People walking toward a camera end as a face filling the frame. Shoot getting on and off from the side, across their path.
- A standing or walking actor must not pass through a camera's position during the item (a conductor walked through the lens
  for four frames). Check the first and last frame of any shot in which someone moves.
- A small animal on the floor needs its own low, close camera (about 1.5 m away, lens at its head height, fov 36-40); in a
  shot framed for people the puppy was a dozen pixels tall at its big entrance.
- Anything lying across the road (a fallen branch with foliage) hides people behind it: shoot work scenes from the open side.
- When someone moves to a new standing spot between scenes, re-check every sight line there; moving one passenger to clear one
  shot hid the conductor in another scene.

## The journey
`journey(c, start, v, { itemId: [s0, s1] })` gives the bus's distance for the frame: keyed items run from s0 to s1, the rest
continue at v m/s. A cut may jump the bus forward (keyed start far from the previous end); nobody notices between an interior
and an exterior. Keep animals and stops off ramps and bridges; the deck height is only applied to the bus.

## Mystery objects
Show the hidden thing as a silhouette with eyes (`pupS`: the same puppet in near-black colours) instead of an empty dark shot;
an empty shadow under a seat read as nothing at all.

## Review loop
`scripts/busfilm-review.sh 4,8` renders one to three frames per timeline item of those scenes at a third of full size and tiles
them with frame numbers. Look for: a giant head at a frame edge, a speaker hidden behind a seat or a prop, a face under the
caption, an empty background, everyone showing the back of the head. Fix in `scenes.ts`, re-run the scene. It works on a
provisional timeline (`make a dummy timeline from script.txt at 4.2 words/s`), so staging can start while the voices record.
