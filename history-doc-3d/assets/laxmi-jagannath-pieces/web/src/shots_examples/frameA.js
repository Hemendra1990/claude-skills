// frameA: the present-day veranda, Aja and Mili, shots S003_1 .. S327_1 (first 21 ids of "frame").
// Light, jhoti, mana, lamps and books come from frame_props.js (one continuous evening with frameB.js).
// Times inside a run are fractions of the shot (u) or of c.dur, never fixed seconds, except the match strike (hit at 1.6 s).
import * as THREE from "three";
import { P, F, cam, cam3, talk, mix, lerp, clamp, splitShots } from "./lib.js";
import { vshot, tray, FP } from "./frame_props.js";
import { faceBook, grainStream, matchStick, clothBundle, ease, seg } from "./frameA_x.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const SEAT_M = [0.45, 0.76, -0.55];                   // Mili's step (veranda() seats her there each frame)
const J = FP.jhoti;                                   // lotus on the floor
const MKNEEL = [0.92, 0.5, -0.04];                    // Mili kneeling at the right edge of the lotus
const KA = [-0.3, 0.5, -0.12], KB = [0.05, 0.5, -0.15], STAND = [0.72, 0.5, -0.02];   // kneeling beside Aja / a little further / standing
const S = (id, camera, run, make) => vshot(id, { camera, run, make });
const sit = (armN, armF, extra = {}) => ({ legs: "sit", armN, armF, ...extra });
const kneel = (armN, armF, extra = {}) => ({ legs: "kneel", armN, armF, farFront: true, ...extra });
const lapBook = (c, props, x = -0.86, y = 0.97, z = -0.62, k = 0.9) => faceBook(c, props.books.translation, x, y, z, 1.05, k);

export default {
  // ---- S003: Mili breaks off drawing the lotus, spins to Aja
  S003_1: S("S003_1", cam([-1.4, 2.0, 3.4], [-0.1, 0.95, -0.1], [-1.0, 1.95, 3.0], [-0.05, 0.95, -0.1], 40, 37), ({ aja, mili, c, u, lt, t, props }) => {
    props.jhoti.userData.setStage(0.2 + 0.1 * seg(lt, 0, 0.55));
    const tr = c.__tray ||= tray(c); tr.scale.setScalar(0.8); tr.position.set(-1.95, FP.benchTop + 0.002, -1.35);
    lapBook(c, props);
    aja.set({ pose: sit([128, -126, "rest", 1], [96, -134, "rest", 1]), face: { mouth: "smile", lid: 0.4, raise: 0.5, lookX: 1 }, flip: 1, t });
    mili.at(...MKNEEL);
    const k = ease(0.45, 0.85, lt), draw = kneel([170 + 16 * Math.sin(lt * 9), -176, "point", 1], [30, -92, "palm", -1], { lean: 0.24 }), turn = kneel([118, -74, "palm", 1], [-4, -72, "palm", -1], { lean: 0.02 });
    mili.set({ pose: mix(draw, turn, k), face: talk(c, t, k < 0.5 ? F.down : F.surprised), flip: -1, t });
  }),

  // ---- S004: first handful into the mana; over Mili's shoulder to Aja
  S004_1: S("S004_1", cam([0.5, 1.5, 3.0], [-0.4, 1.3, -0.6], [0.2, 1.5, 2.6], [-0.45, 1.3, -0.6], 34, 31), ({ aja, mili, c, u, lt, t, props }) => {
    const tr = c.__tray ||= tray(c); tr.scale.setScalar(0.7); tr.position.set(-0.96, 0.99, -0.66); tr.rotation.set(0.12, 0, 0);
    const st = c.__grain ||= grainStream(c, 14);
    const drop = seg(u, 0.1, 0.42), wag = seg(u, 0.55, 0.95);
    props.mana.userData.setFill(0.12 * ease(0.2, 0.4, u));
    const reach = [236 * drop + 120 * (1 - drop), -60 - 70 * (1 - drop), "open", 1];
    const wagging = [190, 40 + 22 * Math.sin(lt * 13), "point", 1];
    aja.set({ pose: wag > 0 ? sit(wagging, [96, -134, "rest", 1], { lean: 0.06 }) : sit(reach, [96, -134, "rest", 1], { lean: 0.36 * Math.sin(drop * Math.PI) }), face: talk(c, t, { mouth: "smile", raise: 0.6, lid: 0.3 }), flip: 1, t });
    const m = props.mana.userData.top, hand = aja.handPos(c.camera, "N");
    st.update(V(hand.x, hand.y - 0.02, hand.z), V(m[0], m[1] - 0.06, m[2]), t, drop > 0.05 && drop < 0.95 ? 1 : 0);
    mili.at(...KB);
    const wipe = Math.sin(lt * 10) * 24;
    mili.set({ pose: kneel([62 + wipe, -150, "palm", 1], [0, -90, "palm", -1], { lean: 0.06 }), face: { mouth: "ooh", raise: 0.8, lookY: -0.7, lookX: 1 }, flip: -1, t });
  }),
  S004_2: S("S004_2", cam([0.3, 1.4, 2.3], [-0.8, 1.5, -0.82], [0.15, 1.4, 2.0], [-0.8, 1.5, -0.82], 34, 31), ({ aja, mili, c, u, lt, t, props }) => {
    const tr = c.__tray ||= tray(c); tr.scale.setScalar(0.7); tr.position.set(-1.95, FP.benchTop + 0.002, -1.35);
    props.mana.userData.setFill(0.12);
    const tap = Math.abs(Math.sin(seg(u, 0.12, 0.52) * Math.PI * 2)) * (u > 0.12 && u < 0.52 ? 1 : 0), lean = ease(0.6, 0.85, u);
    lapBook(c, props, -0.88, 0.97, -0.62, 0.9);
    aja.set({ pose: sit([128, -112 - 26 * tap, "point", 1], [96, -134, "rest", 1], { lean: 0.3 * lean }), face: talk(c, t, { mouth: "smile", raise: 0.7, lid: 0.3 }), flip: 1, t });
    const x = lerp(KB[0] + 0.1, -0.1, ease(0.0, 0.8, u)), z = lerp(KB[2], KA[2], ease(0.0, 0.8, u));
    mili.at(x, 0.5, z);
    mili.set({ pose: { ...kneel([-10, -150, "rest", 1], [20, -150, "rest", -1]), view: "b", lean: 0.12 }, face: F.curious, flip: -1, t });
  }),

  // ---- S111/S112: worried, then the answer: ma, and a wide circle
  S111_1: S("S111_1", cam([-0.9, 0.95, 2.5], [-0.35, 1.3, -0.4], [-0.7, 0.95, 2.1], [-0.35, 1.32, -0.4], 36, 33), ({ aja, mili, c, u, lt, t, props }) => {
    lapBook(c, props, -0.9, 1.0, -0.62, 0.15);
    const shake = Math.sin(seg(u, 0.35, 0.95) * Math.PI * 4) * 0.1 * (u > 0.35 ? 1 : 0);
    aja.set({ pose: { ...sit([128, -126, "rest", 1], [96, -134, "rest", 1]), tilt: shake }, face: u < 0.4 ? { mouth: "smile", lid: 0.4, raise: 0.5, lookX: 0.6, lookY: 0.35 } : { ...F.happy, lookX: 0.6, lookY: 0.2 }, flip: 1, t });
    mili.at(...KA);
    const tug = Math.sin(lt * 9) * 12 * (u < 0.4 ? 1 : 0);
    mili.set({ pose: kneel([78 + tug, -170, "fist", 1], [30, -165, "fist", -1], { lean: 0.08 }), face: talk(c, t, F.worried), flip: -1, t });
  }),
  S112_1: S("S112_1", cam([-0.9, 1.55, 2.4], [-0.5, 1.4, -0.5], [-0.75, 1.55, 2.0], [-0.5, 1.4, -0.5], 32, 29), ({ aja, mili, c, u, lt, t, props }) => {
    lapBook(c, props, -0.9, 1.0, -0.62, 0.15);
    const chest = 1 - ease(0.22, 0.34, u), a = seg(u, 0.38, 0.88) * Math.PI * 2;
    const arm = chest > 0.01 ? [55, -105, "palm", 1] : [185 + 46 * Math.sin(a), -42 + 38 * Math.cos(a), "point", 1];
    aja.set({ pose: sit(arm, [96, -134, "rest", 1], { lean: 0.04 }), face: talk(c, t, { mouth: "smile", lid: 0.4, raise: 0.6 }), flip: 1, t });
    mili.at(...KA);
    const copy = seg(u, 0.62, 0.97) * Math.PI * 2, opening = ease(0.3, 0.5, u);
    mili.set({ pose: kneel(u > 0.62 ? [140 + 46 * Math.sin(copy), 20 + 46 * Math.cos(copy), "point", 1] : [10, -150, "rest", 1], [20, -150, "rest", -1], { lean: -0.06 }), face: opening < 0.5 ? F.curious : { mouth: "gasp", raise: 1.5, wide: true, pupil: 0.7, lookY: -0.7, lookX: 1 }, flip: -1, t });
  }),

  // ---- S115: the line Aja reads; S117: the two books
  S115_1: S("S115_1", cam([-1.0, 1.7, 2.2], [-0.55, 1.4, -0.5], [-0.85, 1.65, 1.8], [-0.55, 1.4, -0.5], 32, 28), ({ aja, mili, c, u, lt, t, props }) => {
    lapBook(c, props, -0.86, 1.0, -0.6, 0.95);
    const glasses = ease(0.28, 0.4, u) * (1 - ease(0.52, 0.6, u)), tapping = Math.abs(Math.sin(seg(u, 0.62, 0.95) * Math.PI * 2)) * (u > 0.62 ? 1 : 0);
    const arm = glasses > 0.02 ? mix([128, -62, "point", 1], [78, 208, "point", 1], glasses) : [140, -100 - 20 * tapping, "point", 1];
    aja.set({ pose: sit(arm, [96, -134, "rest", 1], { lean: 0.1 }), face: talk(c, t, u < 0.3 ? { mouth: "smile", lid: 0.35, raise: 0.5 } : { mouth: "flat", brow: 0.5, lid: 0.4 }), flip: 1, t });
    mili.at(...KA);
    mili.set({ pose: kneel([10, -150, "rest", 1], [20, -150, "rest", -1], { lean: 0.2 }), face: u < 0.45 ? { mouth: "smile", raise: 0.5, lookX: 1, lookY: 0.6 } : { mouth: "flat", brow: -0.5, lookX: 1, lookY: 0.7, lid: 0.3 }, flip: -1, t });
  }),
  S117_1: S("S117_1", cam([-1.0, 1.6, 2.5], [-0.6, 1.25, -0.8], [-0.8, 1.55, 2.1], [-0.6, 1.2, -0.9], 34, 32), ({ aja, mili, c, u, lt, t, props }) => {
    const b = props.books, onBundle = ease(0.3, 0.52, u) * (1 - ease(0.72, 0.9, u));
    lapBook(c, props, -0.9, 0.99, -0.62, 0.9);
    b.bundle.visible = false; const bd = c.__cb ||= clothBundle(c); bd.position.set(-1.2, 0.965, -0.64); bd.rotation.y = -0.3;     // across his left thigh, beside the book                  // cloth-wrapped palm-leaf bundle on the bench at his hip, knot toward us
    const hand = mix([128, -110, "rest", 1], [-140, -58 + 5 * Math.sin(lt * 14) * onBundle, "palm", 1], onBundle);
    aja.set({ pose: sit(hand, [96, -134, "rest", 1], { lean: -0.06 * onBundle }), face: { mouth: "flat", lid: 0.3, raise: 0.3, lookX: 1 - 1.8 * onBundle, lookY: 0.5 }, flip: 1, t });
    mili.at(...KA);
    mili.set({ pose: kneel([10, -150, "rest", 1], [20, -150, "rest", -1], { lean: 0.14 }), face: { mouth: "flat", wide: true, pupil: 0.8, raise: 0.5, lookX: 0.6 + 0.4 * onBundle, lookY: 0.2 + 0.6 * onBundle }, flip: -1, t });
    void b;
  }),

  // ---- S118/S119: Mili stands up for Lakshmi; Aja's "later"
  S118_1: S("S118_1", cam([-0.9, 2.2, 3.7], [0.1, 0.95, -0.2], [-0.6, 2.1, 3.3], [0.15, 0.95, -0.2], 40, 37), ({ aja, mili, c, u, lt, t, props }) => {
    props.jhoti.userData.setStage(0.52);
    const stamp = Math.abs(Math.sin(seg(lt, 0.15, 0.55) * Math.PI)) * 0.05, shake = Math.sin(lt * 15) * 0.16 * (u > 0.2 ? 1 : 0);
    lapBook(c, props, -0.9, 1.0, -0.62, 0.0);
    const palms = ease(0.35, 0.55, u);
    aja.set({ pose: sit(mix([128, -126, "rest", 1], [196, -60, "palm", 1], palms), mix([96, -134, "rest", 1], [150, -60, "palm", -1], palms), { lean: 0.04 }), face: u < 0.3 ? { ...F.happy } : { ...F.laugh }, flip: 1, t });
    mili.at(STAND[0], 0.5 + stamp * (u < 0.5 ? 1 : 0), STAND[2]);
    mili.set({ pose: { ...P.hips, tilt: shake }, face: talk(c, t, F.angry), flip: -1, t });
  }),
  S119_1: S("S119_1", cam([-0.4, 1.5, 3.1], [-0.1, 1.4, -0.4], [-0.35, 1.5, 2.7], [-0.15, 1.4, -0.4], 36, 32), ({ aja, mili, c, u, lt, t, props }) => {
    lapBook(c, props, -0.88, 0.99, -0.62, 0.0);
    const pat = Math.abs(Math.sin(seg(u, 0.1, 0.5) * Math.PI * 2)) * (u < 0.5 ? 1 : 0), shrug = ease(0.5, 0.65, u);
    aja.set({ pose: mix(sit([132, -108 - 18 * pat, "palm", 1], [96, -134, "rest", 1]), { ...P.shrug, legs: "sit" }, shrug), face: talk(c, t, { mouth: "smile", lid: 0.35, raise: 0.5 + shrug * 0.6 }), flip: 1, t });
    mili.at(...STAND);
    const away = ease(0.6, 0.9, u);
    mili.set({ pose: { ...P.clutch, tilt: -0.1 * away }, face: u < 0.6 ? F.firm : { mouth: "flat", brow: 0.4, lid: 0.4, lookX: -1.1 }, flip: -1, t });
  }),
  S119_2: S("S119_2", cam([1.4, 1.5, 2.3], [-0.1, 1.45, -0.4], [1.2, 1.5, 2.0], [-0.1, 1.45, -0.4], 30, 27), ({ aja, mili, c, u, lt, t, props }) => {
    const open = ease(0.12, 0.3, u), hide = ease(0.55, 0.7, u), four = ease(0.3, 0.42, u) * (1 - hide);
    faceBook(c, props.books.translation, -0.88, 0.99 + 0.12 * hide, -0.62 + 0.0, 1.05 + 0.2 * hide, 0.9 * open);
    aja.set({ pose: sit(mix([132, -108, "palm", 1], [232, 4, "open", 1], four), [96, -134, "rest", 1], { lean: 0.22 * (1 - hide) }), face: talk(c, t, hide > 0.5 ? { mouth: "grin", raise: 0.8, squint: 0.4, curve: 1 } : { mouth: "smile", raise: 0.7, lid: 0.3 }), flip: 1, t });
    const down = ease(0.6, 0.9, u), unfold = ease(0.38, 0.5, u);
    if (u < 0.9) {      // she backs toward her step lowering her hips; at u 0.9 the hips are at seat height, so the switch to the seated pose changes nothing visible
      mili.at(lerp(STAND[0], SEAT_M[0], down), 0.5, lerp(STAND[2], SEAT_M[2], down));
      mili.set({ pose: { ...mix(P.clutch, P.idle, unfold), drop: 0.38 * mili.look.legL * down, lean: 0.12 * down }, face: u < 0.4 ? { mouth: "flat", lookX: -1 } : F.curious, flip: -1, t });
    } else { mili.set({ pose: { ...P.sit, lean: 0.12 }, face: F.curious, flip: -1, t }); }
  }),

  // ---- S122/S123: paddy through her fingers, the secret
  S122_1: S("S122_1", cam([-0.9, 1.4, 2.4], [-0.15, 1.25, -0.5], [-0.6, 1.4, 2.0], [-0.05, 1.25, -0.5], 35, 31), ({ aja, mili, c, u, lt, t, props }) => {
    props.mana.userData.setFill(0.5 + 0.06 * ease(0.55, 0.8, u));
    const tr = c.__tray ||= tray(c); tr.scale.setScalar(0.7); tr.position.set(0.5, 0.9, -0.3);
    const st = c.__grain ||= grainStream(c, 16);
    const run = seg(u, 0.18, 0.7);
    mili.set({ pose: sit(mix([150, -70, "fist", 1], [170, -62, "open", 1], ease(0.2, 0.32, u)), [100, -90, "palm", -1], { lean: 0.1 }), face: talk(c, t, F.awe), flip: -1, t });
    const mh = mili.handPos(c.camera, "N");
    st.update(V(mh.x, mh.y - 0.02, mh.z), V(0.5, 0.97, -0.3), t, run > 0.01 && run < 0.99 ? 1 : 0);
    const catchK = ease(0.45, 0.7, u);
    aja.set({ pose: sit(mix([128, -126, "rest", 1], [225, -76, "palm", 1], catchK), [96, -134, "rest", 1], { lean: 0.18 * catchK }), face: { mouth: "smile", lid: 0.35, raise: 0.5, lookX: 1 }, flip: 1, t });
    lapBook(c, props, -0.9, 0.99, -0.62, 0.0);
  }),

  ...splitShots("S123", S("S123", cam([-1.55, 1.2, 3.0], [0.6, 1.5, -2.2], [-1.3, 1.28, 2.4], [-0.1, 1.6, -1.2], 40, 35), ({ aja, mili, c, u, lt, t, props }) => {
    const lean = ease(0.05, 0.25, u), glance = ease(0.22, 0.34, u) * (1 - ease(0.4, 0.48, u)), cup = ease(0.5, 0.58, u) * (1 - ease(0.68, 0.75, u)), ask = ease(0.7, 0.8, u);
    lapBook(c, props, -0.88, 0.99, -0.62, 0.0);
    const arm = mix(mix([128, -126, "rest", 1], [104, 80, "palm", 1], cup), [228, -34, "palm", 1], ask);
    aja.set({ pose: sit(arm, [96, -134, "rest", 1], { lean: 0.3 * lean, tilt: 0.05 * ask }), face: talk(c, t, { mouth: "smile", lid: 0.4, raise: 0.5, lookX: 1, lookY: -0.95 * glance }), flip: 1, t });
    const back = ease(0.84, 0.94, u);
    mili.set({ pose: sit([120, -150, "rest", 1], [130, -140, "rest", 1], { lean: -0.3 * back, tilt: -0.1 * back }), face: back > 0.3 ? F.surprised : { mouth: "ooh", asym: -1.5, raise: 0.6, wide: true, lookX: 0.9, lookY: -0.4 }, flip: -1, t });
  }), [cam([-1.55, 1.2, 3.0], [0.6, 1.5, -2.2], [-1.3, 1.28, 2.4], [-0.1, 1.6, -1.2], 40, 35), cam([0.2, 1.2, 1.6], [-0.6, 1.55, -0.6], [0.65, 1.35, 2.25], [-0.25, 1.5, -0.6], 26, 33)]),

  // ---- S206: the joke about the father-in-law's house
  S206_1: S("S206_1", cam([-1.6, 1.6, 3.4], [0.0, 1.1, -0.3], [-1.2, 1.5, 2.9], [0.05, 1.1, -0.3], 38, 34), ({ aja, mili, c, u, lt, t, props }) => {
    props.jhoti.userData.setStage(0.88);
    const tr = c.__tray ||= tray(c); tr.scale.setScalar(0.7); tr.position.set(-0.8, 0.99, -0.66); tr.rotation.set(0.12, 0, 0);
    const st = c.__grain ||= grainStream(c, 14), pour = seg(u, 0.05, 0.55);
    props.mana.userData.setFill(0.62 + 0.04 * pour);
    const burst = ease(0.3, 0.45, u), straight = u < 0.62, wag = Math.sin(lt * 12);
    mili.at(...MKNEEL);
    mili.set({ pose: mix(kneel([112, 146, "open", 1], [100, 150, "open", -1], { lean: 0.04 }), kneel([-20, -80, "open", 1], [60, -90, "open", -1], { lean: -0.32 }), burst), face: talk(c, t, burst < 0.5 ? { mouth: "smile", lid: 1, eyeArc: "happy", raise: 1 } : F.laugh), flip: -1, t });
    const hand = aja.handPos(c.camera, "N"), m = props.mana.userData.top;
    st.update(V(hand.x, hand.y - 0.02, hand.z), V(m[0], m[1] - 0.05, m[2]), t, pour > 0.05 && pour < 0.95 ? 1 : 0);
    aja.set({ pose: u < 0.58 ? sit([186 + 48 * Math.sin(pour * Math.PI), -60, "open", 1], [96, -134, "rest", 1], { lean: 0.3 * Math.sin(Math.min(pour, 1) * Math.PI) }) : sit([160, 60 + 18 * wag, "point", 1], [96, -134, "rest", 1], { lean: 0.08 }), face: straight ? { mouth: "flat", lid: 0.3, brow: 0.5 } : { mouth: "laugh", lid: 1, eyeArc: "happy", raise: 1, curve: 1 }, flip: 1, t });
  }),

  // ---- S214/S215: lamp-lighting time; the pot; the match
  S214_1: S("S214_1", cam([-1.5, 2.2, 3.3], [0.1, 0.95, -0.1], [-1.1, 2.1, 2.9], [0.15, 0.95, -0.1], 40, 37), ({ aja, mili, c, u, lt, t, props }) => {
    props.jhoti.userData.setStage(0.93 + 0.07 * ease(0.1, 0.5, u));
    const pot = props.books.pot, down = ease(0.18, 0.45, u), tap = Math.abs(Math.sin(seg(u, 0.5, 0.8) * Math.PI * 2)) * (u > 0.5 && u < 0.8 ? 1 : 0);
    const hand = aja.handPos(c.camera, "N");
    const held = V(hand.x + 0.03, hand.y - 0.1, hand.z + 0.04), floorP = V(-0.5, 0.502, -0.12);
    pot.position.copy(held).lerp(floorP, down); pot.position.y = lerp(held.y, floorP.y, down) + 0.05 * Math.sin(down * Math.PI);
    aja.set({ pose: sit(mix([200, -86, "palm", 1], u < 0.5 ? [196, -204, "palm", 1] : [172, -202 + 30 * tap, "point", 1], down), [96, -134, "rest", 1], { lean: 0.12 + 0.2 * Math.sin(down * Math.PI) * (u < 0.5 ? 1 : 0) + 0.12 * (u >= 0.5 ? 1 : 0) }), face: talk(c, t, { mouth: "smile", raise: 0.7, lid: 0.3 }), flip: 1, t });
    mili.at(...MKNEEL);
    const look = ease(0.5, 0.62, u);
    mili.set({ pose: kneel([162 + 10 * Math.sin(lt * 7) * (u < 0.3 ? 1 : 0), -176, "point", 1], [30, -92, "palm", -1], { lean: 0.22 - 0.14 * ease(0.1, 0.3, u) }), face: u < 0.28 ? { mouth: "smile", lid: 0.4, raise: 0.5, lookX: -1, lookY: 0.9, sniff: true } : { mouth: "smile", raise: 0.9, lookX: -1, lookY: lerp(0.2, 0.8, look) - 0.7 * (u > 0.62 ? 1 : 0) }, flip: -1, t });
  }),
  S215_1: S("S215_1", cam([-0.2, 1.45, 3.0], [0.25, 1.3, -0.3], [-0.05, 1.45, 2.6], [0.35, 1.3, -0.3], 36, 32), ({ aja, mili, c, u, lt, t, props }) => {
    const L = props.lamps, m = c.__match ||= matchStick(c);
    const strike = seg(lt, 1.3, 1.6), lit = seg(lt, 1.75, 2.35);
    L.ignite(lit);
    const arm = mix([128, -126, "rest", 1], [215, -112, "hold", 1], ease(0.15, 0.3, u));
    aja.set({ pose: sit(arm, [96, -134, "rest", 1], { lean: 0.18 * ease(0.15, 0.3, u) }), face: u < 0.4 ? { mouth: "smile", lid: 0.4, lookX: 1 } : { mouth: "smile", raise: 1.4, lid: 0.2, asym: 0.9, lookX: 1 }, flip: 1, t });
    const h = aja.handPos(c.camera, "N"), lp = L.main.position;
    m.visible = u > 0.2; m.position.copy(V(lerp(h.x, lp.x - 0.04, ease(0.2, 0.34, u) * ease(0.3, 0.4, u)), lerp(h.y, lp.y + 0.18, ease(0.28, 0.4, u)), lerp(h.z, lp.z + 0.04, ease(0.28, 0.4, u)))); m.rotation.z = -0.25;
    m.userData.flame(strike > 0.5 ? 1 : 0, t);
    const spread = [100 + 130 * ease(0.1, 0.45, u) + 28 * Math.sin(seg(u, 0.5, 1) * Math.PI * 3), 60 + 70 * ease(0.1, 0.45, u), "open", 1];
    mili.set({ pose: sit(spread, [-60 - 40 * ease(0.1, 0.45, u), 120 + 70 * ease(0.1, 0.45, u), "open", -1], { lean: -0.05 }), face: talk(c, t, F.happy), flip: -1, t });
  }),

  // ---- S306/S307: "Lakshmi herself! then the cooks?" and the plate pushed away
  S306_1: S("S306_1", cam([-0.35, 1.45, 3.0], [0.0, 1.3, -0.3], [-0.2, 1.45, 2.6], [0.1, 1.3, -0.3], 36, 32), ({ aja, mili, c, u, lt, t, props }) => {
    const m = c.__match ||= matchStick(c), drop = ease(0.0, 0.3, u), turn = ease(0.35, 0.5, u), nod = Math.sin(seg(u, 0.55, 1) * Math.PI) * 0.12;
    const h = aja.handPos(c.camera, "N");
    m.position.set(h.x + 0.03, h.y + 0.02, h.z + 0.03); m.rotation.z = 0.5 + 0.9 * Math.sin(lt * 12) * (u < 0.35 ? 1 : 0); m.userData.flame(u < 0.3 ? 1 - ease(0.05, 0.3, u) : 0, t);
    aja.set({ pose: sit([200, 40 + 40 * Math.sin(lt * 12) * (u < 0.35 ? 1 : 0), "hold", 1], [96, -134, "rest", 1], { lean: 0.06 + nod }), face: u < 0.5 ? { mouth: "smile", lid: 0.4, lookX: 1 } : { mouth: "smile", lid: 0.5, raise: 0.6, lookX: 1, lookY: -0.2 }, flip: 1, t });
    const arm = mix([240, 30, "open", 1], [120, -150, "rest", 1], drop);
    mili.set({ pose: turn < 0.5 ? sit(arm, mix([130, 100, "open", 1], [130, -140, "rest", 1], drop), { lean: 0.04 }) : sit([240, 6, "point", 1], [130, -140, "rest", 1], { lean: 0.06 }), face: talk(c, t, turn > 0.5 ? { mouth: "flat", brow: 0.9, lid: 0.3, lookX: 1 } : F.curious), flip: turn > 0.5 ? 1 : -1, t });
  }),
  ...splitShots("S307", S("S307", cam([-0.7, 1.35, 2.4], [-0.65, 1.35, -0.5], [-0.65, 1.35, 2.3], [-0.65, 1.35, -0.5], 36, 34), ({ aja, mili, c, u, lt, t, props }) => {
    const hold = 1 - ease(0.36, 0.46, u), press = Math.sin(seg(u, 0.22, 0.4) * Math.PI), push = ease(0.5, 0.64, u) * (1 - ease(0.8, 0.9, u)), gasp = ease(0.64, 0.74, u), shake = Math.sin(seg(u, 0.74, 0.98) * Math.PI * 4) * 0.1 * (u > 0.74 ? 1 : 0);
    mili.at(KA[0] + 0.38 * ease(0.44, 0.6, u), KA[1], KA[2]);                                                      // she recoils from the pushed-away plate, clear of his hand
    mili.set({ pose: kneel(mix([120, 8, "palm", 1], [60, -110, "palm", 1], 1 - hold), [10, -120, "palm", -1], { lean: 0.06 - 0.1 * gasp, tilt: shake }), face: gasp > 0.3 ? F.surprised : { mouth: "smile", raise: 0.5, lookX: 1, lookY: -0.55 }, flip: -1, t });
    const grip = mix([185, -112 + 8 * press, "palm", 1], [235, -10, "open", 1], 1 - hold);
    aja.set({ pose: sit(mix(grip, [240, 105, "fist", 1], push), [96, -134, "rest", 1], { lean: 0.14 }), face: talk(c, t, push > 0.3 ? { mouth: "flat", lid: 0.3, raise: 0.9, lookY: -0.6, brow: 0.5 } : { mouth: "smile", lid: 0.4, raise: 0.6 }), flip: 1, t });
  }), [cam([-0.7, 1.35, 2.4], [-0.65, 1.35, -0.5], [-0.65, 1.35, 2.3], [-0.65, 1.35, -0.5], 36, 34), cam([-2.4, 1.25, 2.0], [-0.5, 1.41, -0.4], [-2.15, 1.25, 1.8], [-0.45, 1.41, -0.4], 32, 30)]),

  // ---- S324 night: the hand up like a pupil
  S324_1: S("S324_1", cam([-3.0, 2.3, 0.9], [1.0, 0.95, -0.2], [-2.85, 2.25, 0.75], [0.9, 0.95, -0.2], 42, 40), ({ aja, mili, c, u, lt, t, props }) => {
    const turn = ease(0.35, 0.5, u), point = ease(0.62, 0.78, u);
    props.jhoti.userData.setStage(2.0);
    aja.set({ pose: sit(mix([128, -126, "rest", 1], [235, 10, "point", 1], point), [96, -134, "rest", 1], { lean: 0.04 }), face: { mouth: point > 0.3 ? "grin" : "smile", lid: 0.4, raise: point > 0.3 ? 1.4 : 0.4, lookX: 1 }, flip: turn > 0.5 ? 1 : -1, t });
    const wave = Math.sin(lt * 9) * 22 * (u < 0.35 ? 1 : 0);
    mili.set({ pose: sit(mix([-70 + wave, 232, "open", -1], [60, -100, "palm", 1], ease(0.55, 0.72, u)), [130, -140, "rest", 1], { lean: 0.02 }), face: talk(c, t, u < 0.35 ? { mouth: "smile", raise: 1, lookX: -1 } : F.proud), flip: -1, t });
  }),
  ...splitShots("S325", S("S325", cam([-1.5, 1.3, 2.0], [-0.5, 1.45, -0.55], [-1.3, 1.35, 1.8], [-0.45, 1.45, -0.55], 30, 28), ({ aja, mili, c, u, lt, t, props }) => {
    const a = ease(0.1, 0.24, u), b = ease(0.3, 0.44, u), push = Math.sin(seg(u, 0.56, 0.82) * Math.PI * 3) * (u > 0.56 && u < 0.84 ? 1 : 0), giveUp = ease(0.84, 0.94, u);
    const rise = ease(0.5, 0.62, u);   // second half (S325_2, high camera): Aja leans in so the near fist clears the stalks seen from the right, far fist drops back to the left, so both read apart
    aja.set({ pose: sit(mix([128, -126, "rest", 1], [286, 22, "fist", 1], a), mix(mix([96, -134, "rest", 1], [40, -50, "fist", 1], b), [-70, -45, "fist", 1], rise), { lean: 0.06 * b + 0.3 * rise, farFront: true }), face: talk(c, t, { mouth: "smile", raise: 0.6, lid: 0.3 }), flip: 1, t });
    mili.at(...KB);
    mili.set({ pose: kneel([196 + 30 * push, -34 + 12 * Math.abs(push), "open", 1], [90 + 16 * push, -64, "open", -1], { lean: 0.16 - 0.1 * giveUp }), face: giveUp > 0.3 ? F.laugh : { mouth: "grit", brow: 0.6, lid: 0.3, lookX: 1, lookY: -0.5 }, flip: -1, t });
  }), [cam([-1.5, 1.3, 2.0], [-0.5, 1.45, -0.55], [-1.3, 1.35, 1.8], [-0.45, 1.45, -0.55], 30, 28), cam([0.9, 3.0, 3.4], [-0.45, 1.2, -0.5], [0.8, 2.9, 3.1], [-0.4, 1.2, -0.5], 30, 27)]),
  S326_1: S("S326_1", cam([0.5, 1.5, 3.0], [-0.4, 1.5, -0.5], [0.3, 1.5, 2.7], [-0.4, 1.5, -0.5], 32, 29), ({ aja, mili, c, u, lt, t, props }) => {
    const red = props.books.red, lift = ease(0.1, 0.34, u), reachM = ease(0.34, 0.5, u);
    const h = aja.handPos(c.camera, "N"), at = V(h.x + 0.04, h.y + 0.12, h.z + 0.03), benchP = V(-1.5, FP.benchTop + 0.002, -1.2);
    faceBook(c, red, lerp(benchP.x, at.x, lift), lerp(benchP.y, at.y, lift), lerp(benchP.z, at.z, lift), lerp(0, 1.3, lift), 0, 0);
    aja.set({ pose: sit(mix([-60, -110, "palm", 1], [186, 40, "hold", 1], lift), mix([96, -134, "rest", 1], [150, 60, "open", 1], ease(0.4, 0.55, u)), { lean: 0.1 - 0.06 * lift + 0.1 * (u > 0.5 ? 1 : 0) }), face: talk(c, t, { mouth: "smile", raise: 0.8, lid: 0.3, lookX: 1 }), flip: 1, t });
    mili.at(0.3, 0.5, -0.15);                                    // a little further right: the book stays just out of her reach
    mili.set({ pose: kneel(mix([100, -60, "palm", 1], [190, 140, "open", 1], ease(0.3, 0.45, u)), [20, -120, "palm", -1], { lean: 0.12 + 0.08 * reachM }), face: { mouth: "grin", raise: 0.6, squint: 0.4, curve: 1, lookX: 0.8, lookY: -0.7 }, flip: -1, t });
    void reachM;
  }),
  S327_1: S("S327_1", cam([-0.6, 1.1, 2.5], [-0.35, 1.45, -0.5], [-0.5, 1.15, 2.1], [-0.3, 1.45, -0.5], 34, 31), ({ aja, mili, c, u, lt, t, props }) => {
    const red = props.books.red, open = ease(0.62, 0.85, u), slip = ease(0.1, 0.3, u), drop = ease(0.0, 0.5, u);
    const h = aja.handPos(c.camera, "N");
    faceBook(c, red, h.x + 0.05, h.y + 0.12, h.z + 0.04, 1.3, 0.9 * open);
    aja.set({ pose: sit([186, 40, "hold", 1], [150, 60, "open", 1], { lean: 0.1 }), face: open > 0.3 ? { mouth: "smile", lid: 0.5, raise: 0.4, curve: 1, lookY: 0.4 } : { mouth: "smile", lid: 0.3, lookX: 1 }, flip: 1, t });
    mili.at(...KB);
    const own = seg(u, 0.3, 0.55), headShake = Math.sin(seg(u, 0.6, 0.95) * Math.PI * 3) * 0.1 * (u > 0.6 ? 1 : 0);
    mili.set({ pose: kneel(mix([190, 140, "open", 1], [120, -20, "open", 1], drop), [20, -120, "palm", -1], { lean: 0.2 - 0.12 * slip, tilt: headShake }), face: talk(c, t, slip < 0.5 ? F.happy : own < 0.5 ? { mouth: "flat", brow: -0.7, lid: 0.3, lookX: 0.4, lookY: 0.2 } : { mouth: "flat", brow: -0.7, lookX: 1, lookY: -0.4 }), flip: -1, t });
  }),
};
