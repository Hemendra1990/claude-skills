// Assemble the film: sets, shot stagings, timeline, lips.
// Every file in ./shots except lib/common/props/props_extra is a story file: export default { "<sceneId>_<n>": { set, build(c) } }.
import { createFilm } from "./engine.js";
import * as town from "./sets/town.js";
import * as halls from "./sets/halls.js";
import * as land from "./sets/land.js";
import { map3d, map_odisha, loadMapData } from "./sets/map.js";
import { puri_courtyard } from "./sets/courtyard.js";
import { chilika_isle } from "./sets/lagoon.js";
import { road_march } from "./sets/road.js";
import { ganga_ghat } from "./sets/ghat.js";
import { night_river } from "./sets/nightriver.js";
import { kujang_garh } from "./sets/kujang.js";
import { addLife } from "./sets/life.js";
import * as village from "./sets/village.js";

// register new set builders here (lint_story.py reads the names between the braces)
export const SETS = {
  puri_danda: town.puri_danda, veranda_today: town.veranda_today, temple_gate: town.temple_gate,
  puri_court: halls.puri_court, kanchi_court: halls.kanchi_court, ganesha_shrine: halls.ganesha_shrine,
  theatre_cuttack: halls.theatre_cuttack, scribe_veranda: halls.scribe_veranda, historian_study: halls.historian_study,
  shore_chilika: land.shore_chilika, war_plain: land.war_plain, fort_hill: land.fort_hill, dig_site: land.dig_site,
  map3d, map_odisha,
  puri_courtyard, chilika_isle, road_march, ganga_ghat, night_river, kujang_garh,
  village_lane: village.village_lane, home_yard: village.home_yard, wayside_shed: village.wayside_shed,
  district_ward: village.district_ward, forest_track: village.forest_track, inquiry_room: village.inquiry_room,
};
addLife(SETS); // birds, cloth, smoke, animals in the older sets

export async function loadFilm({ width, height } = {}) {
  const get = (u) => fetch(u, { cache: "no-store" }).then((r) => r.json());
  const [timeline, lips] = await Promise.all([get("/timeline.json"), get("/lips.json"), loadMapData()]);
  const mods = import.meta.glob(["./shots/*.js", "!./shots/{lib,common,props,props_extra}.js"], { eager: true });
  const shotDefs = {}, files = {};
  for (const [path, m] of Object.entries(mods)) for (const [id, def] of Object.entries(m.default || {})) { shotDefs[id] = def; files[id] = path.replace("./", ""); }
  const missing = timeline.shots.filter((s) => !shotDefs[s.id]).map((s) => s.id);
  // shots not staged yet show their set from a wide angle, so a partial film still plays
  for (const s of timeline.shots) {
    if (shotDefs[s.id]) continue;
    const set = SETS[s.set] ? s.set : "veranda_today";
    shotDefs[s.id] = { set, build: () => ({ cam: [[0, [10, 8, 18], [0, 1, 0], 40], [1, [7, 7, 16], [0, 1, 0], 40]] }) };
  }
  const film = await createFilm({ width, height, setBuilders: SETS, shotDefs, timeline, lips });
  return { ...film, timeline, lips, missing, files };
}
