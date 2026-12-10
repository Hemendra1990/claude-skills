// flood.js: the great flood (storm), the milk ocean, and the copper-plate workshop (Part 2).
import * as THREE from "three";
import { P, F, V, cam, cam3, talk, keys, sitAt, lookTo, mix, lerp, clamp, smooth, horseman, walk, splitShots } from "./lib.js";
import { PRESETS, mixPreset } from "../world/kit.js";
import { lightning, stormFigures, leafBaby, wakeRing, swellAt, workshop, treeline, splash, bore, FLOOR } from "./flood_x.js";
import { LOOKS } from "../cast/looks.js";

// the Lord of the milk ocean: nilamadhava without his pedestal, seated on the white rock (hands on knees, stiff, lips closed)
const LORD_SC = 2.0, LAK_SC = 1.7;
const milkLord = (c) => c.actor("nilamadhava", { look: { ...LOOKS.nilamadhava, pedestal: null }, scale: LORD_SC, res: 1.0, shadow: true });
const stiff = { legs: "sit", armF: [118, -140, "rest", 1], armN: [112, -150, "rest", 1] };
const hemSoak = (lord, y) => y;

const SET = "pralaya_flood";
const smoothU = (u, a, b) => smooth(a, b, u);


// ---- the workshop: light that drops from copper afternoon to sunset, shot by shot
const AFTER = { ...PRESETS.day, fill: "#ffe2c0", fillI: 1.0, zenith: "#4f78c0", horizon: "#ffdcb0", sun: "#ffc47e", sunI: 2.8, hemiS: "#d4def8", hemiG: "#9a7a58", fog: "#f2d6b0", clouds: 0.4, exposure: 0.95, tint: "#fff0dc" };
const LATE = { ...PRESETS.dusk, fill: "#ffc8a0", fillI: 1.6, zenith: "#3c3a82", horizon: "#ff8844", sun: "#ff7a2c", sunI: 3.2, hemiS: "#a89cdc", hemiG: "#7a4a3a", fog: "#e08a62", clouds: 0.45, tint: "#ffe0c8" };
const duskLight = (k, dir) => ({ ...mixPreset(AFTER, LATE, k), dir });
// sun direction (to the sun) lying along the camera's view: the sun stands behind the subject. off = degrees to the right of the view axis
const sunOver = (from, to, elev, off = 0) => { const a = Math.atan2(to[2] - from[2], to[0] - from[0]) + (off * Math.PI) / 180; return [Math.cos(a), elev, Math.sin(a)]; };
const MP = [-0.78, FLOOR + 0.025, 0.2], AP = [0.85, FLOOR + 0.025, 0.2];
const KN = { legs: "kneel", farFront: true };
const hand = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];

// the engraver at the block: mallet in the near hand, chisel in the far hand on the copper. arms are [handX forward, handY up] from the shoulder
function workM(c, M, W, { swing = 0, face = F.calm, turn = 0, t = 0, wipe = 0, tools = true, lean = 0.12 } = {}) {
  M.at(...MP);
  const up = Math.max(0, swing), hn = hand([205, -128], [188, -52], up), hw = hand(hn, [110, -150], wipe), hf = hand([212, -140], [92, -150], wipe);
  const pose = { ...KN, lean: lean + 0.03 * Math.sin(t * 2), armN: [hw[0], hw[1], wipe > 0.5 ? "palm" : "fist", 1], armF: [hf[0], hf[1], wipe > 0.5 ? "palm" : "fist", -1], headY: 24 * turn };
  M.set({ pose, face, flip: lookTo(c, M, AP), t });
  if (tools) W.tools(M.handPos(c.camera, "N"), M.handPos(c.camera, "F"), -M.flip * (0.12 + 0.95 * up), 0.12); else W.hideTools();
}
// the courier beside his horse at the veranda edge
function courier(C, { t = 0, look = "x", shift = 0, snap = 0 } = {}) {
  const [cx, cz] = C.at, [hx, hz, dir] = C.horseAt, r = C.rider;
  C.H.place(hx, 0, hz, dir, 0, t, "idle");
  r.at(cx + shift, Math.abs(cx) > 4.5 ? 0 : FLOOR, cz);
  const pose = snap > 0 ? { armN: [214, 14 + 30 * Math.abs(Math.sin(snap * Math.PI * 4)), "open", 1] } : {};
  r.set({ pose, face: look === "sun" ? { mouth: "flat", lookY: -0.7, lookX: 0.6, lid: 0.45 } : { mouth: "flat", lid: 0.3 }, flip: lookTo(C.c, r, MP), t });
}
function workshopShot({ k, sun, cam: camKeys, speaker, courier: cAt, horse: hAt, gap = false, act }) {
  const az = Math.atan2(sun[2], sun[0]);
  return {
    set: "scribe_veranda", light: duskLight(k, sun), sunSky: sun, fillI: 1.0 + 0.5 * k,
    build(c) {
      const W = workshop(c); treeline(c, { gap: gap ? az : null });
      const M = c.actor("scribe", { res: 1.2 }), A = c.actor("apprentice", { res: 1.2 });
      const H = horseman(c, "courier", "bay", { h: 2.3, res: 1.1 });
      const C = { H, rider: H.rider, at: cAt, horseAt: hAt, c };
      return { cam: camKeys, run(u, lt, t) { act({ c, W, M, A, C, t, u, lt, face: (who, f) => (speaker === who ? talk(c, t, f) : f) }); } };
    },
  };
}

export default {
  // frame 0 of the film: the hook picture
  S001_1: {
    set: SET,
    build(c) {
      const fig = stormFigures(c);
      return {
        cam: cam([-1.6, 2.1, 33], [-0.6, 6.9, 0], [-0.4, 3.0, 25.5], [-0.9, 6.5, 0], 43),
        run(u, lt, t) {
          const f = lightning(lt, [[-0.12, 0.95], [c.dur * 0.44, 0.8], [c.dur * 0.76, 1.0]]);
          c.set.state(0); c.set.flash(f, 0.2); fig.update(t, f, lt);
        },
      };
    },
  },

  // her memory: Markandeya swims toward the land, the baby on the banyan leaf, the Lord seated with Lakshmi
  S113_2: {
    set: SET, hides: ["markandeya"],
    build(c) {
      const fig = stormFigures(c);
      const sage = c.actor("markandeya", { scale: 2.0, res: 1.0, shadow: false });
      const B = c.set.anchors.banyan, baby = leafBaby(c.root, 2.6);
      const wake = wakeRing(c.root, 1.6);
      const bx = B[0] - 1.0, bz = B[2] + 2.6; baby.position.set(bx, c.set.anchors.land.h(bx, bz) + 0.9, bz); baby.rotation.order = "XYZ"; baby.rotation.set(0.55, Math.PI / 2 + 0.12, 0);
      return {
        cam: cam([-13, 3.0, 31], [-4.0, 3.2, 0], [-10.5, 3.3, 25.5], [-3.4, 3.7, 0], 46),
        run(u, lt, t) {
          const f = lightning(lt, [[0.15, 0.9], [c.dur * 0.42, 0.85], [c.dur * 0.7, 1.0]]);
          c.set.state(0); c.set.flash(f, 0.15);
          // the great wave rears behind the sage, between him and the banyan, low and translucent, and breaks short of the land
          const wp = smoothU(u, 0.3, 0.97); c.set.wave(wp, { x: -3.0, z: lerp(11.5, 7.6, wp), width: 4.5, amp: 0.6, foam: 0.55 });
          fig.update(t, f, lt);
          baby.userData.update(t, 0.85 + 0.15 * f);
          // the sage swims in from the front, then stops, looks, and joins his palms
          const q = smoothU(u, 0, 0.62), sx = lerp(-11.2, -8.6, q), sz = lerp(18.5, 12.6, q);
          const wy = swellAt(sx, sz, t), stroke = Math.sin(lt * 3.3) * (1 - smoothU(u, 0.55, 0.7));
          const swim = { armN: [150 + 70 * stroke, 60 + 70 * stroke, "open", 1], armF: [70 - 60 * stroke, 20 - 60 * stroke, "open", 1] };
          const look = smoothU(u, 0.6, 0.72), pose = mix(swim, { ...P.namaste, armN: [150, 60, "palm", 1], armF: [20, 60, "palm", -1] }, look);
          const face = u < 0.4 ? F.worried : u < 0.62 ? F.surprised : F.awe;
          sage.at(sx, wy - 2.2, sz); sage.set({ pose, face, flip: 1, t });
          wake.update(t, sx, wy, sz, f);
        },
      };
    },
  },

  // ---- the part opens on the milk ocean: the Lord sits like a guest on the white rock; a wave soaks his hem
  S200_1: {
    set: SET,
    build(c) {
      const R = c.set.anchors.rock, lord = milkLord(c), z0 = R.z + 0.35, spray = splash(c.root), wave = bore(c.root);
      return {
        cam: cam([-6.5, 3.6, 15], [-1.2, -0.9, -2], [-4.4, 3.0, 11.5], [-0.4, -0.7, -2], 42),
        run(u, lt, t) {
          c.set.state(1); c.set.stairShow(false);
          const w = smoothU(u, 0.08, 0.5), drain = smoothU(u, 0.62, 1);
          c.set.surge(lerp(16, z0 - 0.4, w), 0.22 * (1 - 0.85 * drain), 0, 4.2);
          // a white bore runs up the ledge to his hem (kept in view from the first frame to the last, thinning at the end)
          const run = smoothU(u, 0.02, 0.5), hgt = 0.5 + 0.5 * Math.sin(Math.PI * smoothU(u, 0.02, 0.75));
          wave.place(lerp(R.z + 4.2, z0 + 0.1, run), hgt, R.x, R.ledgeY);
          const rec = smoothU(u, 0.42, 0.62) * (1 - smoothU(u, 0.82, 1) * 0.5);
          spray.update(Math.max(Math.sin(Math.PI * smoothU(u, 0.3, 0.8)), 0.3 * smoothU(u, 0.02, 0.1) * (1 - smoothU(u, 0.9, 1))), R.x + 0.1, R.ledgeY + 0.3, z0 + 0.5, 1.7, t);   // the wave breaks on his hem
          lord.at(R.x, R.ledgeY + 0.1 * Math.sin(Math.PI * smoothU(u, 0.4, 0.75)), z0);   // he draws his feet up as the wave passes
          lord.set({ pose: { ...stiff, lean: -0.1 * rec, headY: -14 * rec }, face: { mouth: "press", lid: 0.35 + 0.2 * rec, lookY: 0.9 * rec, brow: -0.4 * rec, blush: rec > 0.5, raise: 0.3 }, flip: 1, t });
        },
      };
    },
  },

  // ---- the milk ocean closer: Lakshmi stands in the surf beside the stiff Lord
  S205_1: {
    set: SET,
    build(c) {
      const R = c.set.anchors.rock, lord = milkLord(c), lak = c.actor("lakshmi", { scale: LAK_SC, res: 1.0, shadow: true }), z0 = R.z + 0.35;
      return {
        cam: cam([-1.2, 1.9, 11.5], [0.9, 2.8, -2], [1.0, 1.7, 9.2], [1.2, 2.9, -2], 36, 34),
        run(u, lt, t) {
          c.set.state(1, { veil: 0.46 }); c.set.stairShow(false);
          c.set.surge(lerp(12, z0 - 1.2, smoothU(u, 0.05, 0.55)), 0.18 * (1 - smoothU(u, 0.6, 1) * 0.7), 2.6, 3.2);
          const away = smoothU(u, 0.3, 0.7);
          lord.at(R.x - 0.6, R.ledgeY, z0);
          lord.set({ pose: { ...stiff, headY: 10 * away, lean: 0.03 }, face: { mouth: "press", lid: 0.4, lookX: -1.0 * away, raise: 0.3 }, flip: 1, t });
          lak.at(R.x + 2.9, R.ledgeY, z0 + 0.9);
          const hide = smoothU(u, 0.25, 0.45) * (1 - smoothU(u, 0.78, 0.95));
          lak.set({ pose: { legs: "stand", armF: [168 + 30 * hide, -92 + 30 * hide, "hold", -1, "lotus", -0.12 + 0.2 * hide], armN: [20, -80, "palm", 1] }, face: { mouth: "smile", lid: 0.2, squint: 0.4 * hide, blush: hide > 0.5, lookX: 0.8 }, flip: -1, t });
        },
      };
    },
  },

  // ---- milk turning warm: Lakshmi steps out of the white water onto the first step of the new stair and climbs; the Lord waits at the top
  S210_2: {
    set: SET,
    build(c) {
      const S = c.set.anchors.stair, lord = milkLord(c), lak = c.actor("lakshmi", { scale: LAK_SC, res: 1.0, shadow: true });
      const sx = S.x, tz = (i) => S.z - i * S.tread - S.tread / 2, ty = (i) => S.y0 + i * S.rise;   // tread i: world z, top y
      const lordZ = S.z + S.benchFront + 0.28;                  // in front of the bench, which stands behind his card
      return {
        cam: cam([sx - 4.8, 1.2, 7.4], [sx - 0.3, 1.5, -1.5], [sx - 3.2, 2.5, 2.4], [sx - 0.5, 3.4, -8], 42, 40),
        run(u, lt, t) {
          c.set.state(1, { warm: smoothU(u, 0.3, 1), veil: 0.46 }); c.set.stairShow(true);
          const w = smoothU(u, 0.12, 0.88);                       // her climb: from the shallows to the third tread
          const pz = lerp(S.z + 2.6, tz(2), w), px = sx - 0.1 + 1.0 * w;
          const stepIn = (i) => smoothU(w, (i + 0.0) / 3 * 0.9 + 0.1, (i + 0.0) / 3 * 0.9 + 0.1 + 0.16);
          const y = lerp(-0.12, S.y0, stepIn(0)) + (ty(1) - ty(0)) * stepIn(1) + (ty(2) - ty(1)) * stepIn(2);
          const walking = w > 0.01 && w < 0.99;
          lak.at(px, y, pz);
          lak.set({ pose: walking ? walk(t * 3.2, { armF: [150, -100, "hold", -1, "lotus", -0.1], armN: [10, -150, "fist", 1] }, 0.6) : { armF: [150, -100, "hold", -1, "lotus", -0.1], armN: [10, -150, "fist", 1] }, face: { mouth: "smile", lid: 0.15 }, flip: -1, t });
          c.set.surge(lerp(S.z + 0.2, S.z + 8, smoothU(u, 0.2, 0.9)), 0.2 * (1 - smoothU(u, 0.2, 0.9)), sx, 4);
          const up = smoothU(u, 0.45, 0.8);
          lord.at(sx - 2.1, S.topY, lordZ);
          lord.set({ pose: { legs: "sit", armF: [118, -140, "rest", 1], armN: [112 + 90 * up, -150 + 60 * up, up > 0.5 ? "palm" : "rest", 1], lean: -0.04 + 0.07 * up }, face: { mouth: "smile", lid: 0.32 - 0.22 * up, raise: 0.3 + 0.4 * up }, flip: 1, t });
        },
      };
    },
  },

  // ================================================================= Part 2: the copper-plate workshop (scribe_veranda)
  S202_1: workshopShot({
    k: 0.0, sun: [-0.8, 0.3, 0.45], speaker: "A", courier: [4.95, 1.3], horse: [6.3, 1.7, -1],
    cam: cam([-2.7, 1.5, 1.95], [0.85, 1.2, 0.2], [-2.4, 1.46, 1.65], [0.95, 1.32, 0.2], 36, 33),
    act({ c, W, M, A, C, t, u, lt, face }) {
      const stop = smoothU(u, 0.1, 0.16), turn = smoothU(u, 0.12, 0.3);
      workM(c, M, W, { swing: stop > 0.5 ? 0.42 : Math.sin(lt * 9) * 0.5, face: F.calm, turn, t });
      A.at(...AP);
      A.set({ pose: { ...KN, lean: 0.14, armN: [222, -34, "point", 1], armF: [172, -52, "fist", -1] }, face: face("A", F.worried), flip: lookTo(c, A, M.position), t });
      W.hold(A.handPos(c.camera, "F"), A.handPos(c.camera, "N"), 0);
      courier(C, { t, look: "sun", shift: Math.sin(lt * 2.2) * 0.04 });
    },
  }),

  ...splitShots("S203", workshopShot({
    k: 0.2, sun: sunOver([2.9, 1.5, 1.95], [-0.7, 1.15, 0.2], 0.26, 2), speaker: "M", courier: [-4.95, 1.3], horse: [-6.3, 1.7, 1],
    cam: cam([2.9, 1.5, 1.95], [-0.7, 1.15, 0.2], [2.55, 1.46, 1.65], [-0.75, 1.2, 0.2], 36, 34),
    act({ c, W, M, A, C, t, u, lt, face }) {
      const toC = smoothU(u, 0.12, 0.24) * (1 - smoothU(u, 0.36, 0.46)), toSun = smoothU(u, 0.4, 0.5) * (1 - smoothU(u, 0.62, 0.7)), rap = smoothU(u, 0.72, 0.76) * (1 - smoothU(u, 0.78, 0.84));
      M.at(...MP);
      const point = Math.max(toC, toSun), hf = hand([212, -140], [226, 30 + 40 * toSun], point);
      M.set({ pose: { ...KN, lean: 0.06, armN: [hand([205, -128], [170, -40], rap)[0], hand([205, -128], [170, -40], rap)[1], "fist", 1], armF: [hf[0], hf[1], point > 0.3 ? "point" : "fist", -1] }, face: face("M", { mouth: "smile", lid: 0.3, raise: 0.4 }), flip: lookTo(c, M, AP), t });
      W.tools(M.handPos(c.camera, "N"), M.handPos(c.camera, "F"), -M.flip * (0.12 + 0.8 * rap), 0.3 * point);
      A.at(...AP);
      A.set({ pose: { ...KN, lean: 0.1 + 0.2 * smoothU(u, 0.82, 0.95), armN: [190, -80, "fist", 1], armF: [160, -120, "palm", -1] }, face: smoothU(u, 0.55, 0.65) > 0.5 ? F.fear : F.worried, flip: lookTo(c, A, M.position), t });
      W.lay(0.1, FLOOR + 0.2, 0.3, 0.2);
      courier(C, { t, look: toSun > 0.3 ? "sun" : "x", shift: 0 });
    },
  }), [cam([2.9, 1.5, 1.95], [-0.7, 1.15, 0.2], [2.55, 1.46, 1.65], [-0.75, 1.2, 0.2], 36, 34), cam([0.9, 1.35, 3.4], [0.0, 1.18, 0.2], [0.6, 1.32, 3.1], [-0.05, 1.2, 0.2], 32, 29)]),

  ...splitShots("S204", workshopShot({
    k: 0.35, sun: [0.55, 0.2, 0.8], speaker: "A", courier: [4.95, 1.3], horse: [6.3, 1.7, -1],
    cam: cam([-0.5, 1.3, 3.0], [0.05, 1.22, 0.2], [-0.2, 1.28, 2.7], [0.1, 1.34, 0.2], 32, 30),
    act({ c, W, M, A, C, t, u, lt, face }) {
      const slap = smoothU(u, 0.64, 0.7) * (1 - smoothU(u, 0.8, 0.88)), aha = smoothU(u, 0.56, 0.62);
      workM(c, M, W, { swing: Math.sin(lt * 8) * 0.5, face: { mouth: "smile", lid: 0.4, raise: 0.2 + 0.5 * smoothU(u, 0.7, 0.8) }, turn: 0, t });
      A.at(...AP);
      const hn = hand([196, 6], [104, 152], slap);
      A.set({ pose: { ...KN, lean: 0.02, armN: [hn[0], hn[1], slap > 0.4 ? "palm" : "fist", 1], armF: [168, 4, "fist", -1] }, face: face("A", { ...F.curious, raise: 0.4 + 1.2 * aha, wide: aha > 0.5 }), flip: lookTo(c, A, M.position), t });
      if (slap > 0.3) W.lay(AP[0] - 0.4, FLOOR + 0.25, AP[2] + 0.2, 0.5); else W.hold(A.handPos(c.camera, "N"), A.handPos(c.camera, "F"), 0);
      courier(C, { t, look: "x", shift: 0 });
    },
  }), [cam([-0.5, 1.3, 3.0], [0.05, 1.22, 0.2], [-0.2, 1.28, 2.7], [0.1, 1.34, 0.2], 32, 30), cam([1.5, 1.0, 2.6], [0.0, 1.25, 0.2], [1.3, 1.0, 2.35], [0.0, 1.27, 0.2], 34, 31)]),

  S207_1: workshopShot({
    k: 0.55, sun: [0.25, 0.14, 0.95], speaker: "M", courier: [4.95, 1.3], horse: [6.3, 1.7, -1],
    cam: cam([1.3, 1.25, 2.85], [-0.3, 1.15, 0.2], [1.0, 1.25, 2.55], [-0.3, 1.2, 0.2], 32, 30),
    act({ c, W, M, A, C, t, u, lt, face }) {
      const blow = smoothU(u, 0.0, 0.12) * (1 - smoothU(u, 0.2, 0.3)), read = smoothU(u, 0.3, 0.45);
      M.at(...MP);
      const hn = hand([205, -128], [226, 8], read);
      M.set({ pose: { ...KN, lean: 0.1 * blow, armN: [hn[0], hn[1], read > 0.5 ? "point" : "fist", 1], armF: [190, -110, "fist", -1] }, face: face("M", { mouth: "smile", lid: 0.3, raise: 0.4 }), flip: lookTo(c, M, AP), t });
      A.at(0.45, FLOOR + 0.025, 0.25);
      const grin = smoothU(u, 0.6, 0.75);
      A.set({ pose: { ...KN, lean: 0.16, armN: [126, 18, "fist", 1], armF: [96, 10, "fist", -1] }, face: grin > 0.5 ? F.happy : F.curious, flip: lookTo(c, A, M.position), t });
      W.lay(-0.1, FLOOR + 0.2, 0.75, -0.1); W.hideTools();
      courier(C, { t, look: "x", shift: 0 });
    },
  }),

  S208_1: workshopShot({
    k: 0.75, sun: sunOver([-2.9, 1.5, 2.0], [0.9, 1.1, 0.2], 0.16, 10), speaker: "A", courier: [4.95, 1.3], horse: [6.3, 1.7, -1],
    cam: cam([-2.9, 1.5, 2.0], [0.9, 1.1, 0.2], [-2.6, 1.46, 1.72], [0.95, 1.12, 0.2], 36, 34),
    act({ c, W, M, A, C, t, u, lt, face }) {
      const cut = 1 - smoothU(u, 0.35, 0.42), lay = smoothU(u, 0.42, 0.5), wipe = smoothU(u, 0.55, 0.65);
      workM(c, M, W, { swing: Math.sin(lt * 9) * 0.6 * cut, face: F.calm, turn: lay, t, wipe, tools: cut > 0.1 });
      A.at(...AP);
      A.set({ pose: { ...KN, lean: 0.08, armN: [140, -110, "palm", 1], armF: [120, -120, "palm", -1] }, face: face("A", F.down), flip: lookTo(c, A, M.position), t });
      W.hideDraft();
      courier(C, { t, look: "sun", shift: 0 });
    },
  }),

  S209_1: workshopShot({
    k: 0.9, sun: [-0.5, 0.08, 0.86], speaker: "M", courier: [-2.7, 1.0], horse: [6.4, 2.0, -1],
    cam: cam([3.9, 1.5, 0.8], [-0.75, 1.54, 0.15], [3.55, 1.52, 0.7], [-0.78, 1.56, 0.15], 18, 16),
    act({ c, W, M, A, C, t, u, lt, face }) {
      const rap = Math.abs(Math.sin(smoothU(u, 0.35, 0.55) * Math.PI * 3)) * (u > 0.35 && u < 0.55 ? 1 : 0), chin = smoothU(u, 0.55, 0.65), scramble = smoothU(u, 0.62, 0.9);
      const sheet = smoothU(u, 0.0, 0.1) * (1 - smoothU(u, 0.62, 0.72));        // the copper sheet held up edge-on from the first beat to the shrug
      const hh = hand([205, -128], [214, 74 - 10 * rap], sheet);
      M.at(...MP);
      M.set({ pose: { ...KN, lean: 0.02, armN: [hh[0], hh[1], "fist", 1], armF: [170, -60, "fist", -1], headY: 18 * chin }, face: face("M", { mouth: "smile", lid: 0.35, raise: 0.5 }), flip: lookTo(c, M, AP), t });
      const home = c.__sheetHome ||= { p: W.main.position.clone(), q: W.main.quaternion.clone() };
      if (sheet > 0.02) {
        const h = M.handPos(c.camera, "N");
        const rt = new THREE.Vector3(1, 0, 0).applyQuaternion(c.camera.quaternion); W.main.position.set(h.x + rt.x * 0.26, h.y + 0.3, h.z + rt.z * 0.26); W.main.scale.setScalar(1.7); W.main.quaternion.copy(c.camera.quaternion); W.main.rotateY(Math.PI / 2 - 0.5); W.main.rotateX(Math.PI / 2);
        W.main.material.emissiveIntensity = 1.3;
      } else { W.main.position.copy(home.p); W.main.quaternion.copy(home.q); W.main.scale.setScalar(1); W.main.material.emissiveIntensity = 0.7; }
      W.hideTools();
      A.at(lerp(-0.2, -0.5, scramble), FLOOR + 0.025, lerp(1.0, 0.95, scramble));
      A.set({ pose: { ...KN, lean: 0.1 + 0.2 * scramble, armN: [150 + 40 * scramble, -100, "open", 1], armF: [130, -110, "fist", -1] }, face: F.curious, flip: lookTo(c, A, M.position), t });
      W.hideDraft();
      courier(C, { t, look: "x", shift: 0, snap: smoothU(u, 0.7, 0.78) * (1 - smoothU(u, 0.9, 0.95)) });
    },
  }),

  S210_1: workshopShot({
    k: 1.0, sun: sunOver([-3.6, 1.7, 2.4], [1.6, 1.0, 0.5], 0.05, 6), speaker: null, courier: [2.4, 1.0], horse: [4.4, 1.2, 1], gap: true,
    cam: cam([-3.6, 1.7, 2.4], [1.6, 1.0, 0.5], [-2.7, 1.62, 2.05], [1.9, 1.05, 0.5], 38, 36),
    act({ c, W, M, A, C, t, u, lt }) {
      M.at(...MP); A.at(...AP);
      const thread = smoothU(u, 0.05, 0.34), close = u > 0.36, meet = smoothU(u, 0.36, 0.5), pocket = smoothU(u, 0.56, 0.64), walkTo = smoothU(u, 0.62, 0.74), ride = smoothU(u, 0.74, 1.0);
      const stretch = smoothU(u, 0.7, 0.84), wave = smoothU(u, 0.76, 0.84);
      const hs = hand([196, -110], [-80, 232], stretch);
      M.set({ pose: { ...KN, lean: 0.1 * (1 - stretch) - 0.1 * stretch, armN: [hs[0], hs[1], stretch > 0.5 ? "open" : "fist", stretch > 0.5 ? -1 : 1], armF: stretch > 0.5 ? [110, 226, "open", 1] : [200, -130, "fist", -1] }, face: stretch > 0.5 ? F.relief : F.calm, flip: lookTo(c, M, AP), t });
      A.set({ pose: { ...KN, lean: 0.14 * (1 - meet), armN: wave > 0.05 ? [150, 160 + 14 * Math.sin(lt * 7), "open", 1] : [196 - 20 * thread, -110, "fist", 1], armF: [170, -120, "fist", -1] }, face: wave > 0.05 ? F.happy : F.calm, flip: lookTo(c, A, MP), t });
      W.hideTools(); W.hideDraft(); W.closeRing(close);
      const R = W.ring.position, Pp = W.pile.position, rh = W.ringHome, ph = W.pileHome;
      R.copy(rh); Pp.set(lerp(ph.x, rh.x, thread), lerp(ph.y, rh.y, thread), lerp(ph.z, rh.z, thread));
      const [cx, cz] = C.at, [hx, hz] = C.horseAt;
      const near = [lerp(cx, 1.6, meet), lerp(cz, 0.9, meet)];
      const away = [lerp(near[0], hx - 0.6, walkTo), lerp(near[1], hz, walkTo)];
      if (u < 0.74) {
        C.H.place(hx, 0, hz, 1, 0, t, "idle");
        const moving = (walkTo > 0.02 && walkTo < 0.98) || (meet > 0.02 && meet < 0.98);
        C.rider.at(away[0], FLOOR - 0.45 * smoothU(away[0], 4.2, 4.8), away[1]);
        C.rider.set({ pose: moving ? walk(t * 6, { armN: [150, -120, "fist", 1], armF: [150, -120, "fist", -1] }) : { armN: [196, -70, "open", 1], armF: [196, -70, "open", -1] }, face: F.calm, flip: lookTo(c, C.rider, V(hx, 0, hz)), t });
        if (meet > 0.5 && pocket < 0.9) { const h = C.rider.handPos(c.camera, "N"); R.set(h.x, h.y, h.z); Pp.set(h.x, h.y - 0.02, h.z); }
        if (pocket > 0.9) { R.set(0, -9, 0); Pp.set(0, -9, 0); }
      } else {
        const x = hx + lerp(0, 24, ride * ride);
        C.H.place(x, 0, hz - 0.6 * ride, 1, -0.02, t, ride < 0.12 ? "walk" : "trot");
        C.H.ride({ armN: [160, -100, "fist", 1] }, F.calm, t, lookTo(c, C.rider, V(x + 1, 0, hz)));
        R.set(0, -9, 0); Pp.set(0, -9, 0);
      }
    },
  }),
};
