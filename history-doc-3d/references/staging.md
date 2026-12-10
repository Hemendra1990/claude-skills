# Staging shots

All paths are inside `Projects/<slug>/web/`. A story file `src/shots/<act>.js` exports one entry per shot id:

```js
import { P, F, cam, talk, keys, lookTo } from "./lib.js";
export default {
  S012_1: {
    set: "puri_court",                     // name in SETS (src/film.js)
    build(c) {                             // called once, when the shot is first needed
      const king = c.actor("gajapati", { res: 1.1 });
      return {
        cam: cam([-2, 2.2, 3], [0, 1.4, -4], [-1, 2, 2], [0, 1.5, -4], 34),   // from pos, target -> to pos, target, fov
        run(u, lt, t) {                    // u 0..1 in shot, lt seconds in shot, t film time. Must be a pure function of time.
          king.at(0, 0, -4);
          king.set({ pose: P.point, face: talk(c, t, F.angry), flip: 1, t });
        },
      };
    },
  },
};
```

Optional on a shot: `light`, `preset` (day, dawn, dusk, night, interior, map), `fillI`, `shadowSize`, `tint`, `focus`.
Nothing may depend on the previous frame (no accumulators, no `Math.random` in `run`): chunks render in parallel.

## Context `c`
`c.actor(look, {res, shadow, scale})`, `c.crowd(kind, members, {height})` (kinds: town, puri, kanchi, bahmani, or a look),
`c.add(obj)`, `c.root`, `c.set` (the set object), `c.camera`, `c.dur`, `c.at(fraction)`, `c.item` (`t0`, `t1` of the whole
scene, for motion running across its shots), `c.lip(id, t)`.

## Helpers (`shots/lib.js`)
- Acting: `talk(c, t, face)` (lip sync, required on the speaker), `keys(lt, [[time, pose, face]])`, `stroll(c, actor, A, B, lt, t0, t1)`,
  `lookTo(c, actor, point)` (returns the flip), `sitAt(actor, x, seatY, z)`.
- Camera: `cam(...)`, `cam3(a, b, c, mid)`. One continuous move per shot.
- People at scale: see "Crowds and mounts" below.
- Air: `dustAt`, `petalsAt`. Props: `ringProp`, `swordProp`, `palmBook`. Paths over terrain: `path(set, [[x,z]])`.
- `shots/common.js`: `veranda({time, run})` for the present-day frame pair, `deckPetals`, `sweeper`, `handLamp`.
- `shots/props.js`: Gopal idol, throne, bell, trumpet, hill fort, copper plates.

## Crowds and mounts
```js
const army = block(c, "puri", { x: 0, z: -6, cols: 14, rows: 8, dx: 0.9, dz: 1.0,   // dx, dz = spacing
  mode: "walk",            // stand | cheer | walk | back (facing away)
  height: c.set.height,    // here: terrain function (x, z) => y. In c.crowd(), `height` is the person's height instead
  hs: 1.7 });              // person height in metres
// in run(): move or change them; return any of {x, y, z, mode, flip, s}
army.update(t, (m) => ({ z: m.z + lt * 1.2 }));

const el = elephant(c, { rider: "gajapati", h: 3.8 });
el.place(x, y, z, dx, dz, t, true);          // heading [dx, dz]; last argument: walking (boolean)
el.ride(pose, face, t, flip);                // the rider stands in the howdah; flip optional
const hm = horseman(c, "gajapati", "white"); // coat: white | black | bay
hm.place(x, y, z, dx, dz, t, "gallop");      // idle | walk | trot | gallop
hm.ride(pose, face, t, flip);
```
A crowd that `run` never updates still plays its walk or cheer frames, but stays where it stands.

## Sets
| set | what | anchors |
|---|---|---|
| `puri_danda` | grand road, three raths with deities, dense crowd, temple | `anchors` = RATH (n, t, d, deck 3.31); `hole(ax, az, bx, bz, r, t)` clears the crowd between camera and subject; `roll(d)` |
| `veranda_today` | Puri home veranda | bench [-1.2, 0.5, -1.45], floor 0.5 |
| `temple_gate` | Jaya-Vijaya gate and inscription slab | door [0, 0.75, -4.4], slab [-5.9, 2.35, -4.8] |
| `puri_court`, `kanchi_court` | royal halls | seat a king with `sitAt(a, 0, 1.2, -4.8)` (the `throne` anchor [0, 0.7, -5.1] is its base) |
| `ganesha_shrine` | shrine at dusk | idol [0, 1.7, -2.6] |
| `theatre_cuttack` | 1880s stage with audience | see `anchors` |
| `scribe_veranda`, `historian_study` | writing scenes | desk [0.2, 0.96, -0.6] (study) |
| `shore_chilika` | lake shore road, boats, village | road z=2, shore z=-9 |
| `war_plain` | open dirt lane \|x\| < 11, flags from \|x\| 19, tents from \|x\| 27 | `height(x,z)`, `camp`, `dust` (`c.set.dust.visible = false` if a wide shot looks washed out) |
| `fort_hill` | fort on a hill | gate, top |
| `dig_site` | excavation pit | floor -2.52 |
| `map3d`, `map_odisha` | relief maps (India east, Odisha close) | `ll([lon,lat])`, `S`, `height` |
| `puri_courtyard` | forecourt before the Lion Gate, deul behind, lamps, pigeons | gate, doorway, steps, lionL/R, stallL/R; `alarm(k)`, `gate(k)` |
| `road_march` | wide dirt road through paddy country, room for elephants and an army | road \|x\| < 5.2 along z; onlookersL/R, shrine, banyan; exports `hay`, `bullockCart`, `well` |
| `chilika_isle` | reed-ringed lagoon island (a hiding place) | stage origin, shelter, landing, boats |
| `ganga_ghat` | wide river bank, army camp, pyre | pyre, pyreFront, tentDoor, shore; `fire(k)`, `night(k)` |
| `night_river` | moonlit forest river | landing, boatHome, farBank; `boatAt(x, z, heading, {wake})` returns seats |
| `kujang_garh` | walled delta fort village, grain store, shrine, pond | store, storeFront, drumSpot, shrine, gate; `night(k)`, `rain(k)`, `drum(show, glow)`, `gate(k)` |

`sets/life.js` adds birds, cloth, smoke and animals to the older sets; `world/alive.js` has the pieces (fire, rain,
mist, flock, cow, hens, fish, diyas, pennants) for making any new place move. `shots/props_extra.js` has a two-headed drum,
cloth-wrapped loads, a bundle, a soft glow and a torch.

New set: a function returning `{ root, preset, anchors?, shadowSize?, tick?(t), reset?(), crowds? }`, registered in `SETS`
in `src/film.js` (the linter reads that list). Reuse `world/kit.js` (`terrain`, `water`, `house`, `tent`, `flagPole`,
`lamp`, `particles`, `palms`, `model`, `pbr`, `flat`, `gold`) and `sets/common.js` (`scatterTrees`, `shrubs`, `boat`, `mountains`).

## Maps (`sets/map.js`)
```js
const curve = curveOn(c.set, [PLACE.cuttack, PLACE.puri, PLACE.ganjam]);        // [lon, lat] points
const line = route(c.set, c.root, curve, { color: "#e2231a", width: 0.35 });     // dashed: true for a plan
const army = column(c.set, c.root, curve, { scale: 0.55, elephants: 2, horses: 4, foot: 40 });  // kind, lanes
label(c.root, "କଟକ", c.set.ll(PLACE.cuttack).clone().add(V(0, 5, 0)), { h: 3 });
// in run(), k = 0..1 along the route:
line.userData.reveal(k + 0.03); army.userData.update(k, t, c.camera);
```
Also `mapBoats`, `templeMarker`, `fortMarker().userData.flip(k)`. A column is tiny from high up: keep the camera low
enough that the elephants read at 480p. Places are `[lon, lat]` in `PLACE`; a region outside the two maps needs a new
`withCenter({lon0, lon1, lat0, lat1, S, texW, detail})`. Check coasts and lakes on the new area before routing across them.

## Cast
`cast/looks.js`: `LOOKS.<id> = L({...})`: head (oval, round, square, long, pear), hair, mous, beard, hat (mukut, kireetam,
turban, helmet, sunhat, veil), top (kurta, silk, bare, saree, armor, coat, shirt, tee, stripe, check), lower (dhoti,
saree, skirt, pants, shorts), colours, `height` in metres. Existing looks cover kings, queens, ministers, soldiers of
three armies, priests, scribes, scholars, townsfolk, an old man and a girl.
`cast/poses.js`: poses `P.*` (idle, hips, point, pointUp, offer, explain, shrug, chin, cross, namaste, raise, wave,
clutch, kneel, sit, sitTalk, sitPoint, reins, spear, flag, staff, scroll, ring, lamp, garland, brush…), `sweep(s)`,
`walk(phase)`, `mix(a,b,k)`; faces `F.*` (calm, happy, laugh, proud, smug, angry, rage, sad, worried, surprised, curious,
think, closed, down, firm). A forward gesture needs reach about x +240 to read.

## Framing
- Speaker's head wholly in frame, mouth above y = 840 of 1080 (a two-line caption starts there).
- Face at least 5 % of frame height; if the shot is wider than that, cut closer for the line.
- If the camera cranes away, do it after the line ends, or cut to a second shot (`share`).
- In crowds call `hole()` so no head sits between the lens and the speaker.
- Check the first and last frame of each move: that is where cameras end up inside walls.
- Seated or kneeling figures: `sitAt`, and confirm feet do not float.

## Before using a new model
Open its node names, bounds and floor height first (the first film found the elephant already had a howdah and the
raths had named parts). Record title, author, licence and link in `docs/CREDITS.md` when you copy it in.
