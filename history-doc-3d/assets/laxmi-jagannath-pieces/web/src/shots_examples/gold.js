// gold: Part 4 (the poem): Lakshmi's gold palace and the Lion Gate scenes S411-S437.
// gold_palace shots use sets/gold_palace.js; the Lion Gate and wedding shots dress puri_courtyard / puri_court inside build(c).
import * as THREE from "three";
import { P, F, cam, cam3, talk, keys, stroll, lookTo, facing, mix, rnd, clamp, lerp, smooth, V, walk, splitShots, k as kk } from "./lib.js";
import { mesh, box, cyl, flat, pbr, gold, glow, lamp, mixPreset, WIND } from "../world/kit.js";
import { smoke, motes, pennants } from "../world/alive.js";
import { LOOKS, townsperson } from "../cast/looks.js";
import { GP } from "../sets/gold_palace.js";
import { LK, FS, gateDais, carvedScreen, stool, stoolBehind, feast, crownProp, puddle, inHand, brassPot, brassTumbler, leafPlate, paleFlames, hearthPots, ornamentHeap, cowrie, stickProp, mallet, thali, pourStream, maidLook, fl, dishTable } from "./gold_x.js";

const { COURT, HALL } = GP;
const REST = { armN: [-46, -232, "rest", 1], armF: [48, -226, "rest", -1] };
const DEITY = /^(jagannath|balabhadra|lakshmi)/, OPEN_MOUTH = new Set(["gasp", "roar", "grit", "grin", "laugh", "ooh", "o", "wobble", "grimace", "cry", "shout", "plead", "awe", "mad", "sigh"]);
const put = (a, x, y, z, st) => { // the poem's deities keep closed mouths: any open mouth becomes a closed one
  if (DEITY.test(a.lookId) && st.face && OPEN_MOUTH.has(st.face.mouth)) st = { ...st, face: { ...st.face, mouth: st.face.mouth === "grin" || st.face.mouth === "laugh" || st.face.mouth === "sigh" ? "smile" : "press", ...(st.face.mouth === "grin" || st.face.mouth === "laugh" ? { squint: 0.5, raise: 0.9, curve: 1 } : {}) } };
  a.at(x, y, z); a.set(st); return a;
};
const DIN = { bal: [-1.5, HALL, -8.0], jag: [0.2, HALL, -8.0], plateZ: -8.95 };

// ---------------------------------------------------------------- Lion Gate shots: light, the brothers on the dais, the row of eaters, the porch, the wedding pavilion
const NOON = { sunI: 3.4, hemiI: 0.82, sun: "#fff8ea", exposure: 0.94 };
const HOT = { sunI: 3.9, hemiI: 0.62, sun: "#fffbf0", exposure: 0.9, fog: "#d8dcd2" };
const EVE = { sun: "#ffb85a", sunI: 2.6, hemiI: 1.05, exposure: 1.0, tint: "#ffe6bc", dir: [-0.6, 0.3, 0.5] };
const TH = 0.16, SZ = -8.22; // the threshold top and the dais front edge (z) where the brothers sit
const gate = (c) => gateDais(c, { y: 0.46 });
const seatPose = (extra = {}) => ({ legs: "sit", seat: 149, armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1], farFront: true, ...extra });
function brothers(c) {
  return { bal: c.actor("balabhadra_prince", { look: fl("balabhadra_prince", 149), res: 1.0 }), jag: c.actor("jagannath_prince", { look: fl("jagannath_prince", 149), res: 1.0 }) };
}
const ROW = Array.from({ length: 9 }, (_, i) => townsperson(i + 3)), ROWX = (i) => -5.6 + i * 1.28;
function row(c, z) { // a long cloth on the paving with a leaf plate at each place
  box(13, 0.02, 1.9, flat("#b83a2a", 0.9), 0.4, 0.01, z + 0.2, c.root); box(13.2, 0.016, 2.0, flat("#f4e8c8", 0.9), 0.4, 0.008, z + 0.2, c.root);
  ROW.forEach((_, i) => leafPlate(c.root, ROWX(i), 0.02, z + 0.62, { food: i < 7 ? 0.8 : 0.35, s: 1.3, ry: 0 }));
}
const PORCH_Y = 0.35;
function porch(c) { // the temple porch: a stone plinth with a red band, steps, pillars and a back wall
  const stone = pbr("large_sandstone_blocks", [3, 1], "#f2d6a0", 0.95, { boost: 2.0 }), red = flat("#b3352a"), white = flat("#fbf1dc");
  box(8.4, PORCH_Y, 3.6, stone, 0, PORCH_Y / 2, -3.0, c.root); box(8.6, 0.06, 3.8, red, 0, PORCH_Y - 0.03, -3.0, c.root); box(8.6, 0.05, 3.8, white, 0, 0.03, -3.0, c.root);
  box(5.2, 0.17, 0.5, stone, 0, 0.085, -0.95, c.root);
  box(8.6, 3.4, 0.35, stone, 0, PORCH_Y + 1.7, -4.95, c.root); box(8.6, 0.3, 0.4, red, 0, PORCH_Y + 3.5, -4.95, c.root);
  for (const x of [-3.7, 3.7]) { cyl(0.2, 0.24, 3.1, stone, x, PORCH_Y + 1.55, -1.6, c.root); cyl(0.26, 0.26, 0.2, red, x, PORCH_Y + 0.1, -1.6, c.root); cyl(0.26, 0.26, 0.14, gold(), x, PORCH_Y + 3.1, -1.6, c.root); }
  box(8.8, 0.34, 0.5, red, 0, PORCH_Y + 3.3, -1.6, c.root);
}
function pavilion(c, x, z) { // a wedding pavilion: carpet, a dice board strewn with cowries, banana-stem posts, marigold swags, brass lamps
  const g = new THREE.Group(); g.position.set(x, 0, z); c.add(g);
  const red = flat("#a8242c", 0.85), au = gold();
  box(5.6, 0.05, 4.2, red, 0, 0.025, 0, g); box(5.8, 0.05, 4.4, flat("#e0a824", 0.6, { metalness: 0.3 }), 0, 0.015, 0, g);
  box(1.05, 0.03, 1.05, flat("#f0d49a", 0.7), 0, 0.065, 0, g);
  for (let a = 0; a < 4; a++) { const R = new THREE.Group(); R.rotation.y = (a * Math.PI) / 2; g.add(R); box(0.3, 0.006, 0.7, flat(a % 2 ? "#2f9a62" : "#c4231c", 0.7), 0, 0.083, 0.34, R); for (let k = 0; k < 3; k++) box(0.3, 0.007, 0.012, flat("#7a4a1a"), 0, 0.087, 0.14 + k * 0.2, R); }
  box(0.28, 0.008, 0.28, flat("#e0a824", 0.5), 0, 0.085, 0, g);
  const cows = []; for (let i = 0; i < 12; i++) cows.push(cowrie(g, (rnd(i, 7) - 0.5) * 1.5, 0.11, (rnd(i, 8) - 0.5) * 0.9 + 0.35, 1.8, rnd(i, 9) * 6));
  for (const [px, pz] of [[-2.6, -1.9], [2.6, -1.9], [-2.6, 1.9], [2.6, 1.9]]) { cyl(0.1, 0.12, 2.9, flat("#9ccf6a", 0.7), px, 1.45, pz, g); cyl(0.14, 0.14, 0.12, au, px, 2.92, pz, g); }
  for (const [ax, az, bx, bz] of [[-2.6, -1.9, 2.6, -1.9], [-2.6, 1.9, 2.6, 1.9], [-2.6, -1.9, -2.6, 1.9], [2.6, -1.9, 2.6, 1.9]]) for (let i = 1; i < 16; i++) { const q = i / 16; mesh(new THREE.SphereGeometry(0.075, 8, 6), flat(i % 2 ? "#ff9a1f" : "#ffd23b", 0.6), lerp(ax, bx, q), 2.78 - Math.sin(q * Math.PI) * 0.3, lerp(az, bz, q), g, { cast: false }); }
  mesh(new THREE.PlaneGeometry(5.4, 4.1), new THREE.MeshStandardMaterial({ color: "#e8a21f", roughness: 0.9, side: THREE.DoubleSide }), 0, 2.95, 0, g, { rx: -Math.PI / 2, cast: false });
  for (const sx of [-1.7, 1.7]) { cyl(0.05, 0.14, 0.55, au, x + sx, 0.275, z + 0.9, c.root); lamp(c.root, x + sx, 0.55, z + 0.9, { s: 1.2, light: true, power: 5, seed: sx }); }
  return { board: g, cows };
}

// S415 and S425 are one acted scene each seen from two cameras (splitShots): the action runs once on scene time.
const S415 = {
  set: "puri_courtyard", light: NOON,
  build(c) {
    gate(c);
    const lak = c.actor("lakshmi", { res: 1.1 }), mid = c.actor("lakshmi", { look: LK.lakshmiMid, res: 1.1 }), bare = c.actor("lakshmi", { look: LK.lakshmiBare, res: 1.1 }), { bal, jag } = brothers(c);
    const crown = crownProp(c.root, 1.0), hn = new THREE.Vector3(), HEAP3 = new THREE.Vector3(0.1, 0.27, -7.7);
    const heaps = [[-0.18, 0.2], [-0.02, 0.08], [0.1, 0.16]].map(([x, ry], i) => ornamentHeap(c.root, x, 0.22, -7.62 - i * 0.05, 1.9));
    const flags = pennants(c.root, [-2.2, 3.1, -8.4], [2.2, 3.1, -8.4], { n: 16, sag: 0.35, size: 0.4 });
    const base = (k) => c.set.preset_override = mixPreset("day", { ...NOON, sunI: 4.6, hemiI: 0.5, sun: "#fffbf0", exposure: 0.86, fog: "#d8dcd2", tint: "#f6f0e2" }, k);
    void flags;
    return {
        run(u, lt, t) {
        const D = [0.125, 0.4, 0.68], dk = (q) => smooth(q - 0.07, q, u) - smooth(q, q + 0.09, u), d1 = dk(D[0]), d2 = dk(D[1]), d3 = dk(D[2]);
        heaps.forEach((h, i) => { h.visible = u > D[i]; h.scale.setScalar(1.9 * smooth(D[i], D[i] + 0.04, u)); });
        const dip = Math.max(d1, d2, d3), straight = smooth(0.8, 0.9, u), palm = smooth(0.86, 0.94, u);
        // the rest of the gold is off by the cut to the second angle; the crown comes off by her hand: up to the head, down to the heap
        const idx = u < 0.45 ? 0 : u < 0.62 ? 1 : 2, L = [lak, mid, bare][idx];
        lak.group.visible = idx === 0; mid.group.visible = idx === 1; bare.group.visible = idx === 2;
        const up = smooth(0.55, 0.6, u) - smooth(0.63, 0.66, u), carry = smooth(0.66, 0.72, u);
        const pose = { lean: 0.28 * dip * (1 - straight), armN: [lerp(lerp(lerp(130, 170, dip), 238, palm), 46, up), lerp(lerp(lerp(-120, -210, dip), 8, palm), 228, up), palm > 0.3 ? "palm" : up > 0.3 ? "hold" : dip > 0.4 ? "open" : "fist", 1], armF: [6, -150, "fist", -1] };
        L.at(-0.95, 0.22, -7.55); L.set({ pose, face: palm > 0.4 ? { ...F.firm, lid: 0.3 } : F.down, flip: 1, t });
        crown.visible = u >= 0.62;
        if (crown.visible) {
          L.handPos(c.camera, "N", hn);
          crown.position.set(lerp(hn.x, HEAP3.x, carry), lerp(hn.y, HEAP3.y, carry), lerp(hn.z, HEAP3.z, carry));
          crown.rotation.set(0.3 * carry, Math.atan2(c.camera.position.x - crown.position.x, c.camera.position.z - crown.position.z), 0.25 * carry);
        }
        put(bal, 0.25, TH, SZ, { pose: seatPose(), face: F.firm, flip: -1, t }); put(jag, 1.2, TH, SZ, { pose: seatPose(), face: F.down, flip: -1, t });
        const slack = smooth(0.78, 0.9, u); WIND.value = lerp(1, 0.04, slack); base(smooth(0.78, 1.0, u));
      },
    };
  },

};
const S425 = {
  set: "gold_palace",
  build(c) {
    const T = c.dur, tb = [0.596, 0.626, 0.66, 0.695, 0.73].map((f) => f * T);
    const pots = hearthPots(c, { burst: tb });
    const top = COURT + GP.hearth.h + 0.06, hz = GP.hearth.z, px0 = [-2.0, -1.3, -0.6, 0.1, 0.8];
    const flames = paleFlames(c.root, px0.flatMap((px) => [[px - 0.2, top, hz + 0.14], [px + 0.2, top, hz + 0.14], [px, top, hz - 0.16]]), { h: 0.85 });
    const bal = c.actor("balabhadra_beggar", { res: 1.0 }), jag = c.actor("jagannath_beggar", { look: fl("jagannath_beggar", 149), res: 1.0 });
    const maids = [[-4.2, -6.5], [-2.4, -6.55], [2.4, -6.55], [4.2, -6.5]].map(([x, z], i) => ({ a: c.actor("manika", { look: maidLook(i), res: 0.9 }), x, z, i }));
    const lak = c.actor("lakshmi_cook", { res: 1.0 });
    const stick = stickProp(c.root, 1.15);
    carvedScreen(c.root, -5.0, COURT, -3.0, 0.55); const seat = stool(c.root);
    return {
        run(u, lt, t) {
        pots.update(lt);
        const burstK = smooth(0.59, 0.66, u);
        // Balabhadra: blows on the flames, dips a finger, finds it cold, looks toward the screen, jumps up, strikes
        const puff = u < 0.2 ? Math.max(0, Math.sin(lt * 5.2)) : 0, dip = smooth(0.22, 0.3, u) - smooth(0.34, 0.4, u), up = smooth(0.5, 0.54, u);
        flames.userData.k = (1 + 0.3 * puff) * (1 - burstK);
        const raise = smooth(0.54, 0.585, u), hit = smooth(0.585, 0.6, u), after = smooth(0.62, 0.72, u);
        const stand = u > 0.51;
        const blowFace = { ...F.firm, mouth: "press" }; // the flame flicker shows the blowing, the mouth stays shut
        const face = u < 0.2 ? blowFace : u < 0.36 ? (dip > 0.3 ? F.determined : { ...F.surprised, mouth: "gasp" }) : u < 0.52 ? { ...F.suspicious, lookX: -1 } : u < 0.6 ? F.rage : F.angry;
        const kneelPose = { ...P.kneel, lean: 0.3 + 0.12 * Math.sin(Math.min(lt, 1.0) * 5.2) * (u < 0.2 ? 1 : 0) - 0.1 * smooth(0.36, 0.5, u), armN: [150 + 100 * dip, -70 + 20 * dip, dip > 0.3 ? "point" : "fist", 1], armF: [30, -110, "fist", -1], farFront: true };
        const standPose = { armN: [lerp(110 + 90 * hit + 40 * raise * (1 - hit), 75, after), lerp(40 + 190 * raise * (1 - hit) - 40 * hit, -120, after), "hold", 1], armF: [20, -150, "fist", -1], lean: 0.1 + 0.2 * hit - 0.12 * after };
        put(bal, -2.65, COURT, -1.7, { pose: stand ? standPose : kneelPose, face, flip: u > 0.36 && u < 0.52 ? -1 : 1, t });
        // the stick lies by the hearth, then is in his hand
        if (u < 0.52) { stick.position.set(-3.25, COURT + 0.04, -1.75); stick.rotation.set(0, 0.4, Math.PI / 2 - 0.1); }
        else { inHand(c, bal, stick, "N", 0.0, 0.05); stick.rotation.z = -bal.flip * (-0.2 - 0.1 * raise + 2.3 * hit - 0.3 * after); }
        // Jagannath sits on the step, hungry
        put(jag, u < 0.45 ? 2.6 : 0.35, COURT, -5.4, { pose: { legs: "sit", lean: 0.1, armN: [60, -120, "palm", 1], armF: [100, -90, "fist", -1], farFront: true, seat: 149 }, face: { ...F.down, lookY: 0.2, lookX: 0.5 }, flip: -1, t }); // across the cut he sits clear of the pots in the wide, back by the pillar in the second angle
        stoolBehind(c, seat, jag, COURT);
        // maids at the hall pillars: jump back at the bursts; one hides her laugh in her saree end
        const jump = (i) => smooth(0.59 + i * 0.012, 0.64 + i * 0.012, u);
        maids.forEach(({ a, x, z, i }) => {
          const j = jump(i), air = Math.sin(Math.PI * clamp((u - 0.6 - i * 0.012) / 0.08)) * 0.1;
          const hide = i === 2 ? smooth(0.7, 0.78, u) : 0;
          put(a, x + (x > 0 ? 0.25 : -0.25) * j, HALL + air, z - 0.3 * j, { pose: i === 2 && hide > 0.3 ? { armN: [70, 150, "palm", 1], armF: [-20, -90, "fist", -1], tilt: 0.1 } : j > 0.3 ? P.raise : { ...REST, armN: [-46, -232, "rest", 1] }, face: i === 2 && hide > 0.3 ? F.laugh : j > 0.3 ? F.surprised : { mouth: "smile", raise: 0.3 }, flip: x < 0 ? 1 : -1, t });
        });
        // behind the screen: Lakshmi's small sign
        const sign = smooth(0.44, 0.5, u) - smooth(0.56, 0.62, u);
        put(lak, -5.3, COURT, -3.5, { pose: { view: "f", armN: [30 + 40 * sign, -60 + 130 * sign, sign > 0.3 ? "point" : "palm", 1], armF: [-20, -90, "fist", -1] }, face: sign > 0.3 ? { ...F.calm, lid: 0.3 } : F.calm, flip: 1, t });
      },
    };
  },

};

export default {
  ...splitShots("S415", S415, [cam([0.3, 1.0, -2.7], [-0.3, 1.5, -8.3], [0.15, 1.05, -3.4], [-0.3, 1.5, -8.3], 46, 44),
    cam([0.35, 0.6, -5.1], [-0.45, 1.0, -7.7], [0.35, 1.2, -4.9], [-0.7, 1.95, -7.8], 42, 44)]),
  ...splitShots("S425", S425, [cam([0.3, 1.8, 7.6], [-0.9, 1.45, -3.8], [0.1, 1.7, 3.0], [-1.0, 1.35, -3.6], 32, 34),
    cam([0.0, 2.3, 1.6], [-2.0, 1.05, -2.6], [1.8, 2.8, 2.8], [-2.2, 1.1, -3.4], 40, 44)]),

  // ================================================================ S417: the palace rises, the builder sets the last coral pillar
  S417_1: {
    set: "gold_palace",
    build(c) {
      const pil = c.set.gatePillars[1];
      const bld = c.actor("builder", { look: LK.builder, res: 1 }), lak = c.actor("lakshmi", { res: 1 }), mal = mallet(c.root);
      const flash = glow(c.root, 2.35, COURT + 2.2, 4.75, 1.6, "#fff0b0", 0);
      return {
        cam: cam([-4.4, 1.85, 14.6], [0.6, 2.0, 4.6], [-1.0, 1.9, 11.2], [0.5, 1.95, 4.4], 38, 35),
        run(u, lt, t) {
          const lock = 0.4, k1 = smooth(0.03, lock, u);
          pil.rotation.z = -0.5 * (1 - k1) + (u > lock ? 0.03 * Math.sin((u - lock) * 40) * Math.max(0, 1 - (u - lock) / 0.1) : 0);
          c.set.shine(smooth(0.36, 0.95, u));
          flash.material.opacity = 0.9 * Math.max(0, 1 - Math.abs(u - lock - 0.03) / 0.07);
          const push = 1 - smooth(0.03, lock, u), tap = smooth(0.42, 0.52, u) - smooth(0.52, 0.6, u);
          put(bld, 3.7 - 0.0 * push, COURT, 4.55, { pose: { lean: 0.12 * push + 0.05, armN: [150 + 70 * push, 20 + 30 * push, "open", 1], armF: [60 + 130 * (smooth(0.42, 0.5, u) - smooth(0.5, 0.57, u) * 0.6), -150 + 300 * smooth(0.42, 0.5, u) - 190 * smooth(0.5, 0.57, u), "hold", -1], farFront: true }, face: u < lock ? F.determined : F.happy, flip: facing(c.camera, -1, 0), t });
          const rise = smooth(0.42, 0.5, u), hit = smooth(0.5, 0.57, u), back = smooth(0.62, 0.72, u), A = lerp(2.9, -0.3, rise) + 1.7 * hit + 1.5 * back;
          inHand(c, bld, mal, "F", 0.0, 0.05); mal.rotation.z = -bld.flip * A;
          // Lakshmi: stands and watches, then walks in under the arch
          const w = stroll(c, lak, [-1.5, 0, 7.6], [-0.4, 0, 3.6], lt, c.at(0.4), c.at(0.98), { face: F.calm, t });
          lak.position.y = c.set.height(lak.position.x, lak.position.z) + 0.02;
        },
      };
    },
  },

  // ================================================================ S424: the maid in the arch (she speaks), the two dusty beggars below
  S424_1: {
    set: "gold_palace",
    build(c) {
      const maid = c.actor("manika", { res: 1.1 });
      const bal = c.actor("balabhadra_beggar", { res: 1.0 }), jag = c.actor("jagannath_beggar", { res: 1.0 });
      const steam = smoke(c.root, 24, { at: [0.2, 1.3, 3.3], radius: 0.5, height: 2.2, size: 0.22, grow: 0.5, color: "#fff2d8", opacity: 0.2, rate: 0.35, drift: 0.9, seed: 5 });
      return {
        cam: cam([-2.4, 1.25, 14.2], [0.0, 2.0, 3.6], [-0.8, 1.35, 11.8], [0.0, 1.95, 3.6], 30, 28),
        run(u, lt, t) {
          const ask = smooth(0.05, 0.2, u);
          const face = talk(c, t, { mouth: "smile", asym: -1.3 * ask, raise: 0.5 * ask, lid: 0.25, curve: 0.6 });
          put(maid, 0, COURT, 3.5, { pose: { ...P.hips, view: "f" }, face, flip: 1, t });
          const stiff = smooth(0.12, 0.25, u);
          put(bal, -1.2, 0, 6.0, { pose: { lean: -0.05 * stiff, tilt: -0.06 * stiff, armN: [-46, -232 + 20 * stiff, "fist", 1], armF: [20, -226, "fist", -1] }, face: stiff > 0.5 ? { ...F.firm, lookX: -0.6 } : F.calm, flip: 1, t });
          const gulp = smooth(0.62, 0.7, u) - smooth(0.7, 0.78, u);
          put(jag, 1.2, 0, 6.0, { pose: { lean: -0.04, tilt: -0.14 * smooth(0.25, 0.4, u), armN: [-46, -232, "rest", 1], armF: [60, -150, "fist", -1] }, face: { mouth: gulp > 0.4 ? "press" : "flat", raise: 0.9, wide: true, pupil: 1.3, shine: true, lookY: -0.7, lookX: 0.8, brow: -0.3, curve: -0.2 }, flip: -1, t });
          steam.visible = true;
        },
      };
    },
  },

  // ================================================================ S425: the hearth court, the new pots, the pale flames, the stick

  // ================================================================ S426: past the broken pots to the hall, the brothers sit to eat
  S426_1: {
    set: "gold_palace",
    build(c) {
      const pots = hearthPots(c, { burst: [-9, -9, -9, -9, -9] });
      const bal = c.actor("balabhadra_beggar", { look: fl("balabhadra_beggar", FS), res: 1.0 }), jag = c.actor("jagannath_beggar", { look: fl("jagannath_beggar", 149), res: 1.0 });
      const plates = [DIN.bal[0], DIN.jag[0]].map((x) => leafPlate(c.root, x, HALL + 0.035, DIN.plateZ + 1.3, { food: 0, s: 1.5 }));
      const maids = [[-2.4, -6.55], [2.4, -6.55]].map(([x, z], i) => ({ a: c.actor("manika", { look: maidLook(i), res: 0.9 }), x, z, i }));
      const lak = c.actor("lakshmi_cook", { res: 1.0 }), seat = stool(c.root);
      const up = (z) => COURT + 0.3 * smooth(-5.45, -5.85, z);
      return {
        cam: cam([0.3, 1.8, 1.6], [-1.0, 1.25, -7.5], [0.2, 1.65, -1.2], [-0.9, 1.2, -8.0], 38, 34),
        run(u, lt, t) {
          pots.update(lt); plates.forEach((pl) => { pl.visible = u > 0.56; });
          // Balabhadra walks, then sits and pats the floor beside him
          const w = clamp(u / 0.5), x = lerp(-2.3, DIN.bal[0], smooth(0, 1, w)), z = lerp(-3.2, DIN.bal[2], w);
          const walking = u < 0.5, sit = smooth(0.5, 0.56, u), pat = smooth(0.58, 0.66, u) - smooth(0.78, 0.86, u);
          const dist = Math.hypot(x + 2.3, z + 3.2);
          const wk = { legs: "walk", view: "b", phase: (dist / (1.82 * 0.36)) * Math.PI, stride: 1, armN: [-46 + 70 * Math.sin((dist / 0.65) * Math.PI + 3.14), -228, "rest", 1], armF: [48 + 70 * Math.sin((dist / 0.65) * Math.PI), -222, "rest", -1] };
          const pose = walking ? wk : { legs: "sit", armN: [120 + 100 * pat, -150 - 40 * pat, pat > 0.3 ? "palm" : "rest", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS };
          put(bal, x, walking ? up(z) : HALL, z, { pose, face: walking ? F.determined : F.firm, flip: 1, t });
          // Jagannath scrambles up from the step and sits beside him
          const go = smooth(0.52, 0.56, u), jw = clamp((u - 0.54) / 0.4), jx = lerp(0.35, DIN.jag[0], jw), jz = lerp(-5.4, DIN.jag[2], jw), jd = Math.hypot(jx - 0.35, jz + 5.4);
          const jState = u < 0.54 ? 0 : u < 0.94 ? 1 : 2;
          jag.look.seat = jState === 0 ? 149 : FS;
          const jpose = jState === 0 ? { legs: "sit", lean: 0.1, armN: [60, -120, "palm", 1], armF: [100, -90, "fist", -1], farFront: true, seat: 149 } : jState === 1 ? { legs: "walk", view: "b", phase: (jd / (1.8 * 0.36)) * Math.PI, stride: 1.2, armN: [-46 + 70 * Math.sin((jd / 0.65) * Math.PI + 3.14), -228, "rest", 1], armF: [48 + 70 * Math.sin((jd / 0.65) * Math.PI), -222, "rest", -1], lean: 0.12 } : { legs: "sit", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS };
          put(jag, jState === 0 ? 0.35 : jx, jState === 0 ? COURT : up(jz), jz, { pose: jpose, face: jState === 1 ? F.happy : jState === 2 ? { ...F.happy, mouth: "smile" } : F.down, flip: jState === 0 ? -1 : jState === 2 ? -1 : 1, t });
          seat.visible = jState === 0; if (jState === 0) stoolBehind(c, seat, jag, COURT);
          // the maids look at each other, then run inside
          maids.forEach(({ a, x: mx, z: mz, i }) => {
            const look = smooth(0.38, 0.48, u), run = clamp((u - 0.55) / 0.45), tx = i ? 1.5 : -2.9, tz = -12.0;
            const px = run <= 0 ? mx : run < 0.5 ? lerp(mx, i ? 1.3 : -3.0, run * 2) : lerp(i ? 1.3 : -3.0, i ? -0.9 : -1.4, (run - 0.5) * 2), pz = lerp(mz, tz, run);
            const moving = run > 0 && run < 1, d = Math.hypot(px - mx, pz - mz);
            put(a, px, HALL, pz, { pose: moving ? { legs: "walk", phase: (d / 0.6) * Math.PI, stride: 1.2, armN: [-46 + 80 * Math.sin((d / 0.5) * Math.PI + 3.14), -228, "rest", 1], armF: [48 + 80 * Math.sin((d / 0.5) * Math.PI), -222, "rest", -1] } : { ...REST }, face: moving ? F.surprised : look > 0.4 ? { ...F.curious } : F.surprised, flip: moving ? facing(c.camera, px - mx, pz - mz) : i ? -1 : 1, t });
          });
          const turn = smooth(0.6, 0.72, u);
          put(lak, -4.7, HALL, -13.75, { pose: { view: turn > 0.5 ? undefined : "f", armN: [-46, -232, "rest", 1], armF: [48, -226, "rest", -1] }, face: F.calm, flip: 1, t });
        },
      };
    },
  },

  // ================================================================ S428: the kitchen doorway, then the dining hall and the first plate
  S428_1: {
    set: "gold_palace",
    build(c) {
      const lakA = c.actor("lakshmi_cook", { res: 1.1 }), lakB = c.actor("lakshmi_cook", { look: { ...LOOKS.lakshmi_cook, hat: "veil", hatC: "#F4B52E" }, res: 1.1 }), tul = c.actor("tulasi", { look: LK.tulasi, res: 1.0 });
      const bal = c.actor("balabhadra_silk", { look: fl("balabhadra_silk", FS), res: 0.9 });
      const plate = thali(c.root, { food: 1 }), dishes = dishTable(c, -3.4, HALL, -14.9);
      return {
        cam: cam([-1.7, 1.6, -19.4], [-1.45, 1.5, -11.4], [-1.5, 1.65, -17.6], [-1.6, 1.55, -11.4], 38, 34),
        run(u, lt, t) {
          const step = smooth(0.3, 0.42, u) - smooth(0.45, 0.55, u), veil = smooth(0.38, 0.47, u) - smooth(0.52, 0.6, u), turn = smooth(0.6, 0.72, u), offer = smooth(0.72, 0.84, u);
          const back = turn < 0.5, drawn = u >= 0.43, lak = drawn ? lakB : lakA; // the saree end goes over her head at the raise
          lakA.group.visible = !drawn; lakB.group.visible = drawn;
          const armN = back ? [150 - 90 * veil, -70 + 290 * veil, veil > 0.3 ? "palm" : "hold", 1] : [200 + 30 * offer, -64, "hold", 1];
          put(lak, -0.85, HALL, -13.25 + 0.4 * step, { pose: back ? { view: "b", armN, armF: [110, -80, "hold", 1], farFront: true } : { armN: [210 + 22 * offer, -62, "hold", 1], armF: [160 + 40 * offer, -80, "hold", 1], farFront: true }, face: F.calm, flip: 1, t });
          // the plate held in both hands
          const n = lak.handPos(c.camera, "N", new THREE.Vector3()), f = lak.handPos(c.camera, "F", new THREE.Vector3());
          plate.position.set((n.x + f.x) / 2, (n.y + f.y) / 2 + 0.03 + (veil > 0.3 ? 0.0 : 0), (n.z + f.z) / 2); plate.rotation.set(0, 0, 0);
          put(tul, -2.05, HALL, -14.1, { pose: { ...REST, armN: [110, -150, "rest", 1], armF: [60, -120, "rest", -1], lean: 0.02 }, face: F.calm, flip: -1, t });
          put(bal, DIN.bal[0], HALL + 0.03, DIN.bal[2], { pose: { legs: "sit", view: "b", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS }, face: F.calm, flip: 1, t });
        },
      };
    },
  },
  S428_2: {
    set: "gold_palace",
    build(c) {
      const bal = c.actor("balabhadra_silk", { look: fl("balabhadra_silk", FS), res: 1.0 }), jag = c.actor("jagannath_silk", { look: fl("jagannath_silk", FS), res: 1.0 });
      const tul = c.actor("tulasi", { look: LK.tulasi, res: 1.0 }), lak = c.actor("lakshmi_cook", { res: 1.0 });
      const plates = [DIN.bal[0], DIN.jag[0]].map((x) => leafPlate(c.root, x, HALL + 0.035, DIN.plateZ, { food: 0, s: 1.4 }));
      const first = thali(c.root, { food: 1 });
      return {
        cam: cam([3.3, 1.6, -6.6], [-0.9, 1.35, -9.4], [2.8, 1.55, -6.9], [-0.9, 1.35, -9.6], 36, 33),
        run(u, lt, t) {
          const w = smooth(0.0, 0.62, u), tx = lerp(-1.1, -0.65, w), tz = lerp(-12.3, -9.7, w), moving = u < 0.62, d = Math.hypot(tx + 1.1, tz + 12.3);
          const look = smooth(0.66, 0.74, u) - smooth(0.82, 0.9, u);
          put(tul, tx, HALL, tz, { pose: moving ? { legs: "walk", phase: (d / (1.62 * 0.36)) * Math.PI, stride: 0.8, armN: [150, -96, "hold", 1], armF: [90, -100, "hold", 1], farFront: true } : { armN: [150, -96, "hold", 1], armF: [90, -100, "hold", 1], farFront: true }, face: F.calm, flip: facing(c.camera, 0.1, 1), t });
          const n = tul.handPos(c.camera, "N", new THREE.Vector3()), f = tul.handPos(c.camera, "F", new THREE.Vector3());
          first.position.set((n.x + f.x) / 2, (n.y + f.y) / 2 + 0.03, (n.z + f.z) / 2);
          const fb = facing(c.camera, 0, -1), glance = look > 0.4;
          put(bal, DIN.bal[0], HALL + 0.03, DIN.bal[2], { pose: { legs: "sit", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS, tilt: 0.04 }, face: { ...F.firm, mouth: "smile", lookX: 0.8 }, flip: fb, t });
          put(jag, DIN.jag[0], HALL + 0.03, DIN.jag[2], { pose: { legs: "sit", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS }, face: { ...F.calm, raise: 0.6, wide: true, lookX: 0.8, lookY: 0.2 }, flip: fb, t });
          put(lak, -4.7, HALL, -13.75, { pose: { view: "f", armN: [30, -90, "palm", 1], armF: [-30, -90, "palm", -1], tilt: 0.06 }, face: F.calm, flip: 1, t });
        },
      };
    },
  },

  // ================================================================ S429: Tulasi Brahmani with the plate (she speaks): who is elder?
  S429_1: {
    set: "gold_palace",
    build(c) {
      const tul = c.actor("tulasi", { look: LK.tulasi, res: 1.2 });
      const bal = c.actor("balabhadra_silk", { look: fl("balabhadra_silk", FS), res: 0.9 }), jag = c.actor("jagannath_silk", { look: fl("jagannath_silk", FS), res: 0.9 });
      const plate = thali(c.root, { food: 1 }), lak = c.actor("lakshmi_cook", { res: 1.0 });
      const plates = [DIN.bal[0], DIN.jag[0]].map((x) => leafPlate(c.root, x, HALL + 0.035, DIN.plateZ, { food: 0, s: 1.4 }));
      return {
        cam: cam([-0.65, 2.6, -3.2], [-0.65, 2.15, -9.7], [-0.65, 2.5, -3.9], [-0.65, 2.15, -9.7], 18, 17),
        run(u, lt, t) {
          const thump = smooth(0.38, 0.46, u) - smooth(0.52, 0.6, u), set = smooth(0.62, 0.78, u);
          const face = talk(c, t, { mouth: "smile", brow: 0.3, raise: 0.5, lid: 0.15 });
          put(tul, -0.65, HALL, -9.7, { pose: { view: "f", armN: [150 + 40 * set, -96 + 20 * set, "hold", 1], armF: [90 + 40 * set, -100, "hold", 1], farFront: true, lean: 0.04 }, face, flip: 1, t });
          const n = tul.handPos(c.camera, "N", new THREE.Vector3()), f = tul.handPos(c.camera, "F", new THREE.Vector3());
          const toBal = new THREE.Vector3(DIN.bal[0], HALL + 0.06, DIN.plateZ);
          plate.position.set((n.x + f.x) / 2, (n.y + f.y) / 2 + 0.03, (n.z + f.z) / 2).lerp(toBal, set > 0.98 ? 1 : 0);
          put(bal, DIN.bal[0], HALL + 0.03, DIN.bal[2], { pose: { legs: "sit", armN: [70 + 20 * thump, -40 + 40 * thump, "fist", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS, lean: 0.04 + 0.05 * thump }, face: { ...F.determined, mouth: "set" }, flip: 1, t });
          put(jag, DIN.jag[0], HALL + 0.03, DIN.jag[2], { pose: { legs: "sit", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS, lean: 0.08 }, face: { ...F.pleading, lookX: 0.8 }, flip: -1, t });
          put(lak, -4.7, HALL, -13.75, { pose: { view: "f", armN: [30, -90, "palm", 1], armF: [-30, -90, "palm", -1] }, face: F.calm, flip: 1, t });
        },
      };
    },
  },

  // ================================================================ S430: the feast, then the poda pitha and the smile
  S430_1: {
    set: "gold_palace",
    build(c) {
      const bal = c.actor("balabhadra_silk", { look: fl("balabhadra_silk", FS), res: 1.0 }), jag = c.actor("jagannath_silk", { look: fl("jagannath_silk", FS), res: 1.0 });
      const lak = c.actor("lakshmi_cook", { res: 1.0 });
      const plates = [DIN.bal[0], DIN.jag[0]].map((x) => leafPlate(c.root, x, HALL + 0.035, DIN.plateZ, { food: 1, s: 1.4 }));
      [DIN.bal[0], DIN.jag[0]].forEach((x) => feast(c.root, x, HALL + 0.035, DIN.plateZ, 1.5));
      return {
        cam: cam([1.2, 1.8, -5.2], [-0.8, 1.55, -8.8], [0.8, 1.75, -5.5], [-0.8, 1.55, -9.0], 36, 33),
        run(u, lt, t) {
          const fb = facing(c.camera, 0, -1), stop = smooth(0.5, 0.56, u), pt = smooth(0.7, 0.78, u) - smooth(0.9, 0.96, u), toBro = smooth(0.58, 0.66, u) - smooth(0.7, 0.76, u), toScreen = smooth(0.62, 0.72, u);
          const eatB = u < 0.5 ? eatArm(lt, 0.0) : [190, -110, "fist", 1], eatJ = eatArm(lt, 0.45);
          const chewB = u < 0.5 && Math.sin(lt * 9) > 0 ? "press" : "smile", chewJ = Math.sin(lt * 9 + 1) > 0 ? "press" : "smile";
          put(bal, DIN.bal[0], HALL + 0.03, DIN.bal[2], { pose: { legs: "sit", armN: pt > 0.1 ? [200, -100 + 10 * pt, "point", 1] : eatB, armF: [130, -140, "rest", 1], farFront: true, seat: FS, lean: 0.08 - 0.03 * stop, tilt: 0.1 * pt * Math.sin(lt * 10) }, face: u < 0.5 ? { mouth: chewB, lid: 0.1 } : { mouth: "smile", raise: 0.8, wide: true, lookX: toBro > 0.3 ? 0.9 : 0.1, lookY: toBro > 0.3 ? 0 : 0.6, asym: pt * 0.8 }, flip: fb, t });
          put(jag, DIN.jag[0], HALL + 0.03, DIN.jag[2], { pose: { legs: "sit", armN: eatJ, armF: u < 0.62 ? [120, -140, "rest", 1] : [130, -140, "rest", 1], farFront: true, seat: FS, lean: 0.1 - 0.06 * toScreen, tilt: -0.1 * toScreen }, face: toScreen > 0.3 ? { mouth: "smile", raise: 0.6, wide: true, lookX: 0.9, lookY: -0.3 } : { mouth: chewJ, lid: 0.1 }, flip: fb, t });
          const lean = smooth(0.7, 0.85, u);
          put(lak, -4.7, HALL, -13.75 + 0.35 * lean, { pose: { view: "f", armN: [30, -90, "palm", 1], armF: [-30, -90, "palm", -1] }, face: F.calm, flip: 1, t });
        },
      };
    },
  },
  S430_2: {
    set: "gold_palace",
    build(c) {
      const bal = c.actor("balabhadra_silk", { look: fl("balabhadra_silk", FS), res: 0.9 }), jag = c.actor("jagannath_silk", { look: fl("jagannath_silk", FS), res: 1.1 });
      const tul = c.actor("tulasi", { look: LK.tulasi, res: 1.0 }), lak = c.actor("lakshmi_cook", { res: 1.0 });
      const plates = [DIN.bal[0], DIN.jag[0]].map((x, i) => leafPlate(c.root, x, HALL + 0.035, DIN.plateZ, { food: 1, pitha: 0, s: 1.4 }));
      [DIN.bal[0], DIN.jag[0]].forEach((x) => feast(c.root, x, HALL + 0.035, DIN.plateZ, 1.5));
      const cake = mesh(new THREE.CylinderGeometry(0.1, 0.11, 0.05, 14), flat("#3a1f12", 0.85), 0, 0, 0, c.root); cake.scale.set(1.15, 1, 0.9);
      return {
        cam: cam([3.1, 1.4, -6.7], [-1.0, 1.8, -10.4], [2.7, 1.4, -6.9], [-1.1, 1.8, -10.5], 36, 33),
        run(u, lt, t) {
          const fb = facing(c.camera, 0, -1), come = smooth(0.0, 0.25, u), set = smooth(0.25, 0.36, u), away = smooth(0.4, 0.6, u);
          const tx = lerp(-0.4, 0.2, come), tz = lerp(-10.8, -9.45, come);
          const looksCake = u < 0.5, atScreen = smooth(0.5, 0.58, u), smile = smooth(0.58, 0.68, u);
          // Tulasi walks in with the cake, sets it on Jagannath's leaf and steps back
          const moving = come < 1 && u < 0.25, d = Math.hypot(tx + 0.4, tz + 10.8);
          const ax = lerp(-0.2, -0.2, 0), outx = lerp(tx, -0.2, 0);
          put(tul, away > 0 ? lerp(tx, -0.8, away) : tx, HALL, away > 0 ? lerp(tz, -10.3, away) : tz, { pose: moving ? { legs: "walk", phase: (d / (1.62 * 0.36)) * Math.PI, stride: 0.8, armN: [160, -90, "hold", 1], armF: [100, -100, "hold", 1], farFront: true } : { lean: 0.34 * (set - away), armN: [170 + 30 * set, -90 - 60 * set, "hold", 1], armF: [100, -100, "hold", 1], farFront: true }, face: F.calm, flip: facing(c.camera, 0.1, 1), t });
          const n = tul.handPos(c.camera, "N", new THREE.Vector3());
          cake.position.set(lerp(n.x, DIN.jag[0], set), lerp(n.y + 0.02, HALL + 0.06, set), lerp(n.z, DIN.plateZ, set)); // carried down with her hands, then laid on the leaf
          cake.visible = true;
          put(bal, DIN.bal[0], HALL + 0.03, DIN.bal[2], { pose: { legs: "sit", armN: [190, -110, "fist", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS, lean: 0.08 }, face: { mouth: "smile", lid: 0.1 }, flip: fb, t });
          put(jag, DIN.jag[0], HALL + 0.03, DIN.jag[2], { pose: { legs: "sit", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS, lean: 0.12 - 0.08 * atScreen, tilt: -0.1 * atScreen }, face: smile > 0.2 ? { ...F.happy, mouth: "grin", lookX: 0.9, lookY: -0.2 } : atScreen > 0.3 ? { mouth: "smile", raise: 0.5, wide: true, lookX: 0.9, lookY: -0.3 } : { mouth: "flat", raise: 0.6, wide: true, lookY: 0.8, lookX: 0.4 }, flip: fb, t });
          const lean = smooth(0.1, 0.4, u), hide = smooth(0.62, 0.72, u);
          put(lak, -4.7, HALL, -13.75 + 0.5 * lean, { pose: { view: "f", armN: hide > 0.1 ? [30 + 20 * hide, -60 + 150 * hide, "palm", 1] : [30, -90, "palm", 1], armF: [-30, -90, "palm", -1], tilt: 0.1 * hide }, face: hide > 0.3 ? F.laugh : F.calm, flip: 1, t });
        },
      };
    },
  },

  // ================================================================ S431: the inner chamber, Lakshmi washes Jagannath's feet; Balabhadra waits small and far in the hall
  S431_1: {
    set: "gold_palace",
    build(c) {
      const lak = c.actor("lakshmi", { res: 1.1 }), jag = c.actor("jagannath_silk", { res: 1.1 });
      const bal = c.actor("balabhadra_silk", { look: fl("balabhadra_silk", FS), res: 0.9 });
      const pot = brassPot(c.root, 1.0), stream = pourStream(c.root, 3.0), wet = puddle(c.root, 2.7, HALL + 0.05, -15.55, 0.4);
      const FLOOR = new THREE.Vector3(2.4, HALL + 0.03, -15.8), lipL = new THREE.Vector3(0.1, 0.36, 0), n = new THREE.Vector3(), lip = new THREE.Vector3(), foot = new THREE.Vector3(2.75, HALL + 0.05, -15.5);
      return {
        cam: cam([3.3, 1.55, -19.9], [2.6, 1.65, -15.4], [2.9, 1.5, -19.2], [2.6, 1.65, -15.4], 40, 36),
        run(u, lt, t) {
          const pour = smooth(0.02, 0.1, u) - smooth(0.26, 0.32, u), down = smooth(0.3, 0.44, u), wipe = smooth(0.44, 0.49, u) - smooth(0.53, 0.57, u), head = smooth(0.57, 0.64, u) - smooth(0.67, 0.72, u), rise = smooth(0.66, 0.76, u);
          const kneeling = u < 0.7;
          put(jag, 2.85, HALL, -15.4, { pose: { armN: [-20, -150, "palm", 1], armF: [-30, -100, "palm", -1], farFront: true }, face: F.calm, flip: 1, t });
          // the pot is in her near hand until she has lowered it to the floor; the hand and the pot go down together
          const armN = u < 0.3 ? [250, -130 + 40 * pour, "hold", 1] : u < 0.44 ? [250 - 70 * down, -130 - 160 * down, "hold", 1] : wipe > 0.05 ? [300, -300 - 20 * Math.sin(lt * 14), "palm", 1] : head > 0.05 ? [40, 200 + 20 * head, "palm", 1] : [200, -120, "palm", 1];
          put(lak, 2.05, HALL, -15.4, { pose: kneeling ? { ...P.kneel, lean: 0.3 - 0.2 * head, armN, armF: wipe > 0.05 ? [280, -280, "palm", 1] : [110, -150, "palm", -1], farFront: true } : { armN: [-30, -150, "palm", 1], armF: [130, -130, "palm", -1], farFront: true, lean: 0 }, face: kneeling ? F.calm : { ...F.firm, lookY: -0.4 }, flip: -1, t });
          lak.handPos(c.camera, "N", n);
          pot.position.set(lerp(n.x + 0.02, FLOOR.x, smooth(0.36, 0.46, u)), lerp(n.y - 0.13, FLOOR.y, smooth(0.36, 0.46, u)), lerp(n.z, FLOOR.z, smooth(0.36, 0.46, u)));
          pot.rotation.set(0, 0, -1.05 * pour);
          pot.updateMatrixWorld(true); lip.copy(lipL); pot.localToWorld(lip);
          stream.userData.set(lip, foot, smooth(0.07, 0.13, u) * (1 - smooth(0.26, 0.3, u)));
          wet.material.opacity = 0.55 * smooth(0.1, 0.34, u); wet.scale.set(0.5 + 1.0 * smooth(0.1, 0.36, u), 0.3 + 0.55 * smooth(0.1, 0.36, u), 1);
          put(bal, 7.0, HALL, -8.3, { pose: { legs: "sit", view: "b", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS }, face: F.calm, flip: 1, t });
        },
      };
    },
  },
  S431_2: {
    set: "gold_palace",
    build(c) {
      const lak = c.actor("lakshmi", { res: 1.2 }), jag = c.actor("jagannath_silk", { res: 1.2 });
      return {
        cam: cam([2.7, 2.15, -18.4], [2.5, 2.15, -15.6], [2.8, 2.2, -17.8], [2.5, 2.2, -15.6], 40, 36),
        run(u, lt, t) {
          const finger = smooth(0.7, 0.8, u), nod = Math.max(0, Math.sin(clamp((u - 0.35) / 0.3) * Math.PI * 2)) * (u > 0.35 && u < 0.65 ? 1 : 0);
          const three = u < 0.12;
          put(lak, 2.0, HALL, -15.4, { pose: { armN: finger > 0.1 ? [150, 110, "point", 1] : three ? [190, 70, "open", 1] : [150, -92, "fist", 1], armF: three ? [-20, -80, "fist", -1] : [-120, -104, "fist", -1], farFront: true }, face: { mouth: "press", brow: 0.5, lid: 0.15 }, flip: -1, t });
          put(jag, 2.85, HALL, -15.4, { pose: { ...P.namaste, tilt: 0.12 * nod, lean: 0.05 * nod }, face: { ...F.pleading, mouth: "smile", brow: -0.6 }, flip: 1, t });
        },
      };
    },
  },

  // ================================================================ S437: the second book, the brothers in the gold hall
  S437_2: {
    set: "gold_palace",
    build(c) {
      const bal = c.actor("balabhadra_silk", { look: fl("balabhadra_silk", FS), res: 1.0 }), jag = c.actor("jagannath_silk", { look: fl("jagannath_silk", FS), res: 1.0 });
      const tul = c.actor("tulasi", { look: LK.tulasi, res: 1.0 }), lak = c.actor("lakshmi_cook", { res: 1.0 });
      const pl = [DIN.bal[0], DIN.jag[0]].map((x) => leafPlate(c.root, x, HALL + 0.035, DIN.plateZ, { food: 0.55, s: 1.4 }));
      [DIN.bal[0], DIN.jag[0]].forEach((x) => feast(c.root, x, HALL + 0.035, DIN.plateZ, 1.5));
      const bowl = brassPot(c.root, 0.9), jleaf = leafPlate(c.root, 0, 0, 0, { food: 0.1, s: 0.8 });
      return {
        cam: cam([1.3, 2.1, -5.3], [-0.7, 1.6, -9.0], [0.7, 2.05, -5.6], [-0.7, 1.6, -9.2], 38, 35),
        run(u, lt, t) {
          const fb = facing(c.camera, 0, -1), heap = smooth(0.25, 0.45, u), hold = smooth(0.5, 0.62, u) - smooth(0.88, 0.96, u);
          pl[0].userData.set(lerp(0.5, 1, heap), 0);
          const eatB = u < 0.3 ? eatArm(lt, 0.2) : [190, -110, "fist", 1];
          put(bal, DIN.bal[0], HALL + 0.03, DIN.bal[2], { pose: { legs: "sit", armN: eatB, armF: [130, -140, "rest", 1], farFront: true, seat: FS, lean: 0.12 }, face: { mouth: Math.sin(lt * 9) > 0 ? "press" : "smile", lid: 0.35, lookY: 1 }, flip: fb, t });
          put(jag, DIN.jag[0], HALL + 0.03, DIN.jag[2], { pose: { legs: "sit", armN: [90 + 120 * hold, -80 + 70 * hold, "hold", 1], armF: [130, -140, "rest", 1], farFront: true, seat: FS, lean: 0.06 }, face: { ...F.happy, mouth: "smile", lookX: 0.8 }, flip: fb, t });
          // Jagannath's own leaf rises in his hand toward Tulasi
          const jn = jag.handPos(c.camera, "N", new THREE.Vector3());
          jleaf.visible = hold > 0.05; jleaf.position.set(jn.x, jn.y, jn.z); jleaf.rotation.set(0.25, 0, 0);
          pl[1].visible = hold < 0.05;
          const bx = DIN.bal[0] + 0.35, ps = u < 0.2 ? 0 : 1;
          put(tul, -1.7, HALL + 0.03, -9.5, { pose: { lean: 0.06 + 0.1 * (smooth(0.25, 0.4, u) - smooth(0.42, 0.55, u)), armN: [170 + 50 * (smooth(0.25, 0.4, u) - smooth(0.42, 0.55, u)), -86 - 50 * (smooth(0.25, 0.4, u) - smooth(0.42, 0.55, u)), "hold", 1], armF: [100, -100, "hold", 1], farFront: true }, face: F.calm, flip: facing(c.camera, 0.1, 1), t });
          const tn = tul.handPos(c.camera, "N", new THREE.Vector3()); bowl.position.set(tn.x, tn.y - 0.04, tn.z);
          put(lak, -4.7, HALL, -13.75, { pose: { view: "f", armN: [30, -90, "palm", 1], armF: [-30, -90, "palm", -1] }, face: F.calm, flip: 1, t });
        },
      };
    },
  },

  // ================================================================ S411-S416: the Lion Gate at white noon; the wedding memory
  S411_1: {
    set: "puri_courtyard", light: NOON,
    build(c) {
      gate(c);
      const lak = c.actor("lakshmi", { res: 1.1 }), { bal, jag } = brothers(c);
      const maids = [0, 1, 2].map((i) => c.actor("manika", { look: maidLook(i), res: 0.9 }));
      return {
        cam: cam([0.9, 1.45, -2.6], [-0.4, 1.0, -8.3], [0.4, 1.45, -3.8], [-0.4, 1.05, -8.3], 36, 32),
        run(u, lt, t) {
          const go = smooth(0.0, 0.42, u), up = smooth(0.3, 0.42, u);
          const x = lerp(-2.0, -1.15, go), z = lerp(-6.5, -7.6, go), dist = Math.hypot(x + 2.0, z + 6.5);
          lak.at(x, 0.22 * up, z);
          lak.set({ pose: u < 0.42 ? walk((dist / (1.82 * 0.36)) * Math.PI, {}, 0.75) : { ...P.hips, lean: -0.04 }, face: F.firm, flip: 1, t });
          const arm = smooth(0.3, 0.48, u);
          put(bal, -0.1, TH, SZ, { pose: seatPose({ armN: [lerp(120, 238, arm), lerp(-150, 4, arm), arm > 0.4 ? "palm" : "rest", 1], lean: 0.06 * arm }), face: { ...F.firm, brow: 0.8 }, flip: -1, t });
          put(jag, 1.0, TH, SZ, { pose: seatPose({ tilt: -0.06 }), face: { ...F.angry, mouth: "press" }, flip: -1, t });
          const g = smooth(0.5, 0.62, u);
          maids.forEach((m, i) => {
            put(m, -3.5 + i * 0.6, 0, -6.9 + (i % 2) * 0.45, { pose: { armN: [lerp(30, 112, g), lerp(-120, 108, g), "fist", 1], armF: [4, -150, "fist", -1], lean: -0.04 * g }, face: g > 0.4 ? { mouth: "flat", raise: 1.5, wide: true, pupil: 0.65 } : F.calm, flip: 1, t });
          });
        },
      };
    },
  },

  S411_2: {
    set: "puri_court", preset: "dusk", light: { sunI: 1.1, hemiI: 0.9, exposure: 0.98, tint: "#ffe2bc" },
    build(c) {
      const { board, cows } = pavilion(c, 0, 1.0);
      const lak = c.actor("lakshmi", { look: fl("lakshmi", FS), res: 1.2 }), jag = c.actor("jagannath_prince", { look: fl("jagannath_prince", FS), res: 1.2 });
      const glint = glow(c.root, 0, 0.3, 1.0, 0.22, "#ffd24a", 0);
      const n = new THREE.Vector3();
      return {
        cam: cam([0.15, 0.95, 4.6], [0.0, 0.56, 1.0], [0.1, 0.9, 4.2], [0.0, 0.56, 1.0], 38, 35),
        run(u, lt, t) {
          const tug = Math.sin(u * 38) * (u < 0.55 ? 1 : 0), fingers = smooth(0.1, 0.5, u), giveUp = smooth(0.55, 0.68, u);
          put(lak, 0.5, 0.05, 1.0, { pose: { legs: "sit", seat: FS, lean: 0.03, armN: [126 + 3 * tug * (1 - giveUp), -112, "fist", 1], armF: [100, -140, "rest", 1], farFront: true }, face: giveUp > 0.5 ? { mouth: "smile", raise: 0.9, curve: 1, lid: 0.3 } : { mouth: "smile", lid: 0.3, curve: 0.5 }, flip: -1, t });
          const lift = giveUp;
          // the groom's two hands round her fist, working at the fingers one by one; then both palms up
          put(jag, -0.46, 0.05, 1.0, { pose: { legs: "sit", seat: FS, lean: 0.17 * (1 - lift), armN: [lerp(150 + 10 * tug, 120, lift), lerp(-118 + 6 * Math.cos(u * 30) * (1 - lift), 30, lift), lift > 0.4 ? "palm" : "open", 1], armF: [lerp(146 + 8 * Math.cos(u * 38), 130, lift), lerp(-124, 24, lift), lift > 0.4 ? "palm" : "open", 1], farFront: true }, face: lift > 0.3 ? { mouth: "smile", raise: 0.9, curve: 1, lid: 0.15 } : { mouth: "smile", raise: 0.4, lid: 0.2, lookX: 0.7, lookY: 0.9 }, flip: 1, t });
          lak.handPos(c.camera, "N", n); glint.position.set(n.x - 0.02, n.y + 0.03, n.z + 0.05); glint.material.opacity = 0.85 * smooth(0.6, 0.78, u) * (0.8 + 0.2 * Math.sin(lt * 14));
          cows.forEach((m, i) => { m.visible = !(i === 4 && u > 0.2); });
          void board;
        },
      };
    },
  },

  S411_3: {
    set: "puri_courtyard", light: NOON,
    build(c) {
      gate(c);
      const lak = c.actor("lakshmi", { res: 1.1 }), { bal, jag } = brothers(c);
      const maids = [0, 1, 2].map((i) => c.actor("manika", { look: maidLook(i), res: 0.9 }));
      return {
        cam: cam([-0.4, 1.5, -3.2], [-0.2, 1.1, -8.2], [0.5, 1.5, -4.0], [0.0, 1.15, -8.2], 36, 33),
        run(u, lt, t) {
          const turn = u > 0.42, sweep = smooth(0.5, 0.95, u), palm = smooth(0.04, 0.2, u);
          lak.at(-1.15, 0.22, -7.6);
          const pose = !turn ? { armN: [lerp(120, 236, palm), lerp(-120, 10, palm), "palm", 1], armF: [4, -150, "fist", -1], lean: 0.02 } : { armN: [lerp(236, 248, sweep), lerp(14, 28 + 34 * Math.sin(sweep * 3.1416 * 2.5), sweep), sweep > 0.05 ? "point" : "palm", 1], armF: [4, -150, "fist", -1], lean: 0.03 };
          lak.set({ pose, face: F.firm, flip: turn ? -1 : 1, t });
          put(bal, -0.1, TH, SZ, { pose: seatPose({ armN: [238, 4, "palm", 1] }), face: F.firm, flip: -1, t });
          const away = smooth(0.15, 0.3, u);
          put(jag, 1.0, TH, SZ, { pose: seatPose({ tilt: 0.08 * away }), face: { ...F.down, lookX: 1, lookY: 0.2, brow: 0.2 }, flip: 1 - 2 * (1 - away) > 0 ? 1 : -1, t });
          maids.forEach((m, i) => {
            const nod = Math.max(0, Math.sin(clamp((u - 0.55 - i * 0.07) / 0.2) * Math.PI * 2)) * (u > 0.55 ? 1 : 0);
            put(m, -3.5 + i * 0.6, 0, -6.9 + (i % 2) * 0.45, { pose: { armN: [4, -150, "fist", 1], armF: [4, -150, "fist", -1], lean: 0.07 * nod, tilt: 0.1 * nod }, face: F.calm, flip: 1, t });
          });
        },
      };
    },
  },

  S411_4: {
    set: "puri_courtyard", light: NOON,
    build(c) {
      gate(c);
      const lak = c.actor("lakshmi", { res: 1.1 }), { bal, jag } = brothers(c, true);
      return {
        cam: cam([2.5, 0.6, -5.3], [0.8, 1.4, -7.9], [2.3, 0.7, -5.0], [0.7, 1.45, -7.9], 44, 42), // low and close from the right: a new picture after the three-shot
        run(u, lt, t) {
          const jab = smooth(0.12, 0.28, u) - smooth(0.46, 0.55, u), slap = smooth(0.58, 0.66, u) - smooth(0.66, 0.78, u), sea = smooth(0.1, 0.5, u);
          const slapK = smooth(0.58, 0.63, u), thump = u > 0.63 && u < 0.84 ? Math.sin((u - 0.63) * 75) : 0, turned = u > 0.57; // palm beats on the pier
          put(jag, 1.65, 0.22, -7.7, { pose: { lean: 0.05 + 0.03 * thump, armN: turned ? [lerp(20, 228, slapK) + 30 * thump, lerp(-120, 52, slapK) + 10 * thump, "palm", 1] : [lerp(10, 252, jab), lerp(-150, 30, jab), jab > 0.2 ? "point" : "fist", 1], armF: [20, -150, "fist", -1] }, face: { ...F.angry, mouth: "press" }, flip: turned ? 1 : -1, t });
          put(bal, 0.25, TH, SZ, { pose: seatPose(), face: F.firm, flip: -1, t });
          const eyes = smooth(0.64, 0.8, u);
          lak.at(-0.9, 0.22, -7.6);
          lak.set({ pose: { ...P.hips, tilt: -0.1 * eyes }, face: eyes > 0.3 ? { ...F.determined, lookX: 0, lid: 0.45, mouth: "press" } : F.firm, flip: 1, t });
          void sea;
        },
      };
    },
  },

  S413_1: {
    set: "puri_courtyard", light: NOON,
    build(c) {
      gate(c);
      const lak = c.actor("lakshmi", { res: 1.1 }), { bal, jag } = brothers(c);
      return {
        cam: cam([0.5, 1.45, -3.4], [-0.3, 1.1, -8.2], [0.2, 1.45, -4.3], [-0.2, 1.12, -8.2], 36, 32),
        run(u, lt, t) {
          const f1 = smooth(0.3, 0.38, u), f2 = smooth(0.62, 0.7, u);
          lak.at(-1.2, 0.22, -7.6);
          lak.set({ pose: { armN: [236, -4 + 4 * Math.sin(lt * 3), f2 > 0.5 ? "point" : f1 > 0.5 ? "two" : "open", 1], armF: [4, -150, "fist", -1] }, face: F.firm, flip: 1, t });
          put(bal, -0.1, TH, SZ, { pose: seatPose({ tilt: lerp(-0.12, 0.1, smooth(0.3, 0.9, u)) }), face: { ...F.firm, brow: lerp(0.8, -0.2, smooth(0.3, 0.9, u)), lookY: -0.2 * (1 - f1) }, flip: -1, t });
          put(jag, 1.0, TH, SZ, { pose: seatPose({ lean: 0.04 * smooth(0.3, 0.9, u) }), face: { ...F.angry, mouth: "press", brow: lerp(1.1, -0.2, smooth(0.25, 0.9, u)), curve: lerp(-0.8, 0, smooth(0.25, 0.9, u)), lid: lerp(0.26, 0.5, smooth(0.25, 0.9, u)) }, flip: -1, t });
        },
      };
    },
  },


  S416_1: {
    set: "puri_courtyard", light: HOT,
    build(c) {
      gate(c);
      const lak = c.actor("lakshmi", { look: LK.lakshmiBare, res: 1.0 }), { bal, jag } = brothers(c, false, "b");
      const maids = [0, 1, 2].map((i) => c.actor("manika", { look: maidLook(i), res: 0.8 }));
      ornamentHeap(c.root, 0.45, 0.22, -7.7, 1.6);
      const leaf = mesh(new THREE.SphereGeometry(0.08, 8, 6), flat("#9a6a2a", 0.9), 0, 0.05, 0, c.root, { cast: false }); leaf.scale.set(1, 0.18, 0.7);
      return {
        cam: cam([-0.2, 2.3, -12.8], [0.1, 0.9, -3.0], [0.1, 2.2, -11.9], [0.0, 0.9, -3.2], 38, 34),
        run(u, lt, t) {
          c.set.preset_override = mixPreset("day", { ...HOT }, 1);
          const w = smooth(0.0, 1.0, u), dist = w * 6.4, ph = (dist / (1.82 * 0.36)) * Math.PI;
          const wk = (d) => walk(((d) / (1.82 * 0.36)) * Math.PI, { view: "b" }, 0.7);
          lak.at(lerp(-0.7, -2.0, w), 0, lerp(-6.8, -0.2, w)); lak.set({ pose: wk(dist), face: F.firm, flip: 1, t });
          maids.forEach((m, i) => { const d = Math.max(0, dist * (1.06 + 0.04 * i) - 0.5 * i); m.at(lerp(-0.9 - i * 0.55, -2.3 - i * 0.6, w), 0, lerp(-6.3 - i * 0.4, -0.2 - i * 0.2, w)); m.set({ pose: wk(d + i), face: F.calm, flip: 1, t }); });
          const half = smooth(0.4, 0.55, u) - smooth(0.58, 0.72, u);
          put(bal, -0.1, TH + 0.2 * half, SZ, { pose: seatPose({ lean: 0.18 * half, view: "b" }), face: F.firm, flip: 1, t });
          put(jag, 1.0, TH, SZ, { pose: seatPose({ view: "b" }), face: F.down, flip: 1, t });
          const q = smooth(0.15, 1.0, u); leaf.position.set(lerp(3.2, -3.0, q), 0.05 + 0.03 * Math.abs(Math.sin(lt * 7)), -5.0 + 0.2 * Math.sin(lt * 2)); leaf.rotation.set(lt * 5, lt * 3, 0);
        },
      };
    },
  },

  // ================================================================ S434: the equal meal; S437_1: the first book's family
  S434_1: {
    set: "puri_courtyard", preset: "dusk", light: EVE,
    build(c) {
      row(c, -2.0);
      const eaters = ROW.map((id, i) => ({ x: ROWX(i), look: i === 7 ? LK.brahmin : i === 8 ? LK.labourer : id }));
      const act = eaters.map((e, i) => c.actor("folkA", { look: fl(e.look, FS), res: 0.55, shadow: false }));
      const boy = c.actor("folkA", { look: LK.waterBoy, res: 0.8 }), pot = brassPot(c.root, 0.9);
      return {
        cam: cam([4.6, 1.15, 3.3], [3.3, 0.7, -2.0], [0.4, 1.15, 3.3], [-1.0, 0.7, -2.0], 38, 38),
        run(u, lt, t) {
          act.forEach((a, i) => { const e = eaters[i], fin = i >= 7 ? smooth(0.1, 0.22, u) : 0, ph = (i * 0.37) % 1;
            put(a, e.x, 0.0, -2.0, { pose: { legs: "sit", seat: FS, view: "f", lean: 0.1, armN: u < 0.25 || i < 7 ? eatArm(lt, ph) : [150, -120, "rest", 1], armF: [100, -130, "rest", 1], farFront: true }, face: { mouth: "smile", lid: 0.3, lookY: 0.8 }, flip: 1, t }); });
          const bx = lerp(5.4, -5.0, smooth(0.15, 1.0, u)), shrug = smooth(0.6, 0.7, u) - smooth(0.78, 0.9, u);
          put(boy, bx, 0, -0.75, { pose: walk((Math.abs(bx - 5.4) / (boy.look.height * 0.36)) * Math.PI, { armN: [90, -100 + 0 * shrug, "hold", 1], armF: [-30, -140, "rest", -1] }, 0.7), face: shrug > 0.3 ? F.worried : F.calm, flip: -1, t });
          const hn = boy.handPos(c.camera, "N", new THREE.Vector3()); pot.position.set(hn.x, hn.y - 0.04, hn.z + 0.04);
        },
      };
    },
  },
  S434_2: {
    set: "puri_courtyard", preset: "dusk", light: EVE,
    build(c) {
      row(c, -2.0);
      const br = c.actor("folkA", { look: fl(LK.brahmin, FS), res: 1.1 }), lab = c.actor("cook_young", { look: fl(LK.labourer, FS), res: 1.1 });
      return {
        cam: cam([4.4, 1.0, 1.7], [4.0, 0.62, -2.0], [4.2, 0.95, 2.2], [4.0, 0.62, -2.0], 34, 31),
        run(u, lt, t) {
          const w = smooth(0.2, 0.5, u) - smooth(0.5, 0.62, u), look = smooth(0.62, 0.72, u), laugh = smooth(0.7, 0.8, u);
          put(br, ROWX(7), 0, -2.0, { pose: { legs: "sit", seat: FS, view: "f", armN: [lerp(150, -30, w), lerp(-120, 236, w), "palm", 1], armF: [100, -130, "rest", 1], farFront: true, tilt: 0.06 * laugh }, face: laugh > 0.4 ? F.laugh : { mouth: "smile", lid: 0.3 }, flip: 1, t });
          put(lab, ROWX(8), 0, -2.0, { pose: { legs: "sit", seat: FS, view: "f", armN: [lerp(150, -30, smooth(0.28, 0.55, u) - smooth(0.55, 0.64, u)), lerp(-120, 236, smooth(0.28, 0.55, u) - smooth(0.55, 0.64, u)), "palm", 1], armF: [100, -130, "rest", 1], farFront: true, tilt: -0.06 * laugh }, face: laugh > 0.4 ? F.laugh : { mouth: "smile", lid: 0.3 }, flip: -1, t });
          void look;
        },
      };
    },
  },
  S437_1: {
    set: "puri_courtyard", preset: "dawn", light: { exposure: 0.96, sunI: 2.5 },
    build(c) {
      porch(c);
      const sh = c.actor("shandilya", { look: fl("shandilya", FS), res: 1.0 }), at = c.actor("folkA", { look: fl("folkA", FS), res: 1.0 }), wf = c.actor("shandilya_wife", { look: fl("shandilya_wife", FS), res: 1.0 });
      const morsel = mesh(new THREE.SphereGeometry(0.04, 10, 8), flat("#fffdf0", 0.7), 0, 0, 0, c.root, { cast: false });
      return {
        cam: cam([0.9, 1.15, 2.1], [0.0, 0.7, -2.6], [0.3, 1.1, 1.6], [0.0, 0.72, -2.6], 38, 33),
        run(u, lt, t) {
          const give = smooth(0.2, 0.5, u), take = smooth(0.45, 0.6, u), smile = smooth(0.55, 0.7, u);
          put(wf, -1.55, PORCH_Y, -2.6, { pose: { legs: "sit", seat: FS, view: "f", armN: [150, -120, "rest", 1], armF: [100, -130, "rest", 1], farFront: true }, face: smile > 0.4 ? { ...F.happy, mouth: "smile" } : F.calm, flip: 1, t });
          put(sh, 0.0, PORCH_Y, -2.6, { pose: { legs: "sit", seat: FS, lean: 0.06, armN: [lerp(190, 232, give), lerp(-110, -60, give), "fist", 1], armF: [100, -130, "rest", 1], farFront: true }, face: F.calm, flip: 1, t });
          put(at, 1.35, PORCH_Y, -2.6, { pose: { legs: "sit", seat: FS, lean: -0.04 * take, armN: [lerp(150, 212, take), -110, "open", 1], armF: [100, -130, "rest", 1], farFront: true }, face: take > 0.3 ? F.surprised : { mouth: "flat", lid: 0.3 }, flip: -1, t });
          const hm = sh.handPos(c.camera, "N", new THREE.Vector3()), mx = lerp(hm.x, hm.x + 0.5, smooth(0.35, 0.55, u));
          morsel.visible = u > 0.2 && u < 0.62; morsel.position.set(u < 0.45 ? hm.x : mx, hm.y, hm.z + 0.04);
        },
      };
    },
  },

};

// eating with a hand: from the leaf up to the mouth and back (period seconds); ph shifts the cycle
function eatArm(lt, ph, per = 1.5) {
  const q = (((lt / per + ph) % 1) + 1) % 1, up = smooth(0.28, 0.5, q) - smooth(0.7, 0.92, q);
  return [lerp(190, 112, up), lerp(-110, 110, up), "fist", 1];
}
