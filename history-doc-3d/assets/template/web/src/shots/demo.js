// Demo staging for the four demo scenes. Delete this file once your own act files exist; copy its patterns.
import { P, F, V, cam, talk, keys, lookTo, path } from "./lib.js";
import { veranda } from "./common.js";
import { column, route, curveOn, label, PLACE } from "../sets/map.js";

// dialogue pattern: the speaker's face goes through talk(c, t, face) for lip-sync; the listener looks at the speaker
const pair = (who) => veranda({
  time: "evening",
  run({ aja, mili, c, lt, t }) {
    const speak = (id, face) => (who === id ? talk(c, t, face) : face);
    const ask = keys(lt, [[0, P.idle], [0.2, who === "mili" ? P.pointUp : P.idle]]);
    const tell = keys(lt, [[0, P.sit], [0.2, who === "aja" ? P.sitTalk : P.sit]]);
    aja.set({ pose: tell.pose, face: speak("aja", F.calm), flip: lookTo(c, aja, mili.position), t });
    mili.set({ pose: { ...ask.pose, legs: "sit" }, face: speak("mili", who === "mili" ? F.surprised : F.curious), flip: lookTo(c, mili, aja.position), t });
  },
});

export default {
  // crowd shot: the Puri road set animates its own crowd
  S001_1: { set: "puri_danda", build: () => ({ cam: cam([-17, 25, 37], [0, 4.5, -18], [-12, 14, 26], [0, 4, -12], 40) }) },
  S002_1: pair("mili"),
  S003_1: pair("aja"),
  // map pattern: never a bare map, something travels on it
  S004_1: {
    set: "map3d",
    build(c) {
      const curve = curveOn(c.set, [PLACE.cuttack, PLACE.puri, PLACE.ganjam, PLACE.rajahmundry]);
      const line = route(c.set, c.root, curve);
      const army = column(c.set, c.root, curve, { scale: 0.55, elephants: 2, horses: 4, foot: 40 });
      label(c.root, "କଟକ", c.set.ll(PLACE.cuttack).clone().add(V(0, 5, 0)), { h: 3 });
      const a = c.set.ll(PLACE.cuttack), b = c.set.ll(PLACE.ganjam), mid = a.clone().lerp(b, 0.55);
      return {
        cam: cam([a.x + 18, 38, a.z + 44], [a.x, 0, a.z + 6], [mid.x + 14, 28, mid.z + 34], [mid.x, 0, mid.z], 36),
        run(u, lt, t) { const k = 0.12 + u * 0.55; line.userData.reveal(k + 0.03); army.userData.update(k, t, c.camera); },
      };
    },
  },
};
