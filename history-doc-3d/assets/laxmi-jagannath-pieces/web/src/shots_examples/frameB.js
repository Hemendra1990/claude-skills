// frameB: the present-day veranda, Aja and Mili, shots S405_2 .. S901_1 (last 25 ids of "frame"): the late evening, night, the Mahaprasad, the sources cards.
// Light, jhoti, mana, lamps and books come from frame_props.js (one continuous evening with frameA.js); helpers are in frameB_x.js.
// Times inside a run are fractions of the shot (u) or shot seconds (lt) read from the line's own lip track (phrases), never fixed film seconds.
import * as THREE from "three";
import { P, F, cam, cam3, talk, mix, lerp, clamp, splitShots } from "./lib.js";
import { vshot, FP } from "./frame_props.js";
import { box, lamp } from "../world/kit.js";
import { V, ease, seg, faceBook, heldBook, phrases, setReach, headTop, headPoint, pageFlip, flowerProp, leafPlate, brassPlate, doorway, DOOR, dilVeil, dilBare, elderBro, betel, waterCorner, footTrail, driftStars, walkPath, pidha, moth, toPlane } from "./frameB_x.js";

const S = (id, camera, run, make) => vshot(id, { camera, run, make });
const once = (c, k, f) => ((c.__fb ||= {})[k] ||= f());
const sit = (armN, armF, extra = {}) => ({ legs: "sit", armN, armF, ...extra });
const kneel = (armN, armF, extra = {}) => ({ legs: "kneel", armN, armF, farFront: true, ...extra });
const REST_N = [10, -150, "rest", 1], REST_F = [20, -150, "rest", -1];
const NEAR = [-0.2, 0.5, -0.45];                       // Mili kneeling beside Aja (as frameA ends the evening)
const STAND = [0.95, 0.5, -0.12];                      // right of the lotus, clear of the rice paste
const BENCH = FP.benchTop + 0.002;
const lapBook = (c, g, k = 0.85, y = 0.98, tilt = 1.05) => faceBook(c, g, -0.86, y, -0.62, tilt, k);
const rice = (c, props) => { props.jhoti.userData.setStage(3); hideFloatingFeet(props.jhoti); };
// frame_props puts Lakshmi's two footprints at local z 0.9, past the veranda edge (z 0.9): hide them, footTrail draws the real ones on the floor
function hideFloatingFeet(j) { j.children.slice(41, 53).forEach((m) => { m.visible = false; }); }
// the evening lamp low and steady (S607 on)
const lampLow = (props, k, still = false) => { const m = props.lamps.main; m.userData.lit = k; if (still && !m.userData.still) { const tk = m.userData.tick; m.userData.still = true; m.userData.tick = () => tk(0.3); } };
// the Mahaprasad pot sits in Aja's lap from S601 (leaf cover on until he unties it); the two books stacked on the bench at his hip
const potLap = (props, covered = false) => { const pot = props.books.pot; pot.position.set(-0.86, 0.93, -0.58); pot.rotation.set(0, 0, 0); pot.children[1].visible = pot.children[2].visible = covered; return pot; };
const stack = (props) => { const tr = props.books.translation, red = props.books.red; onBench(tr, -1.42, -1.02, -0.15); onBench(red, -1.42, -1.02, 0.1, BENCH + 0.062); return [tr, red]; };
// the leaf plate: held in Aja's far hand at lap height, tilted to the lens so the pinches read
const LEAF_HOLD = V(-0.68, 1.04, -0.3);
const leafAt = (leaf, p, tilt = 0.8, yaw = 0.08) => { leaf.visible = true; leaf.position.copy(p); leaf.rotation.set(tilt, yaw, 0.05); };
// lift the frame a little so Aja's whole head stays in (target up, a touch wider)
const L = (kf, dy = 0.07, df = 3) => kf.map(([u, p, t, f]) => [u, p, [t[0], t[1] + dy, t[2]], f + df]);
const hide = (...a) => a.forEach((x) => { x.group.visible = false; });
const calm = { mouth: "smile", lid: 0.4, raise: 0.5 };
const onBench = (g, x, z, ry = 0, y = BENCH) => { g.position.set(x, y, z); g.rotation.set(0, ry, 0); g.userData.open?.(0); return g; };

// the full mana stands on the floor about 0.4 m left of the lotus, facing the lens, the three betel nuts at its foot (S608 on; S900/S901 keep it there)
const MANA_X = FP.jhoti.x - FP.jhoti.r - 0.4, MANA_Z = 0.1;
const manaFloor = (c, props, z = MANA_Z) => {
  once(c, "manaFloor", () => { const m = props.mana.userData.mana; c.add(m); m.position.set(MANA_X, FP.floor + 0.002, z); m.scale.setScalar(1.35); return m; });
  once(c, "nuts", () => betel(c, props, { at: [MANA_X + 0.02, FP.floor + 0.016, z + 0.3], s: 1.6 }));
};

// ---- S440: the last question, the translation open again, four fingers; Mili's chin on the bench
const S440 = S("S440_1", L(cam([-1.5, 1.4, 2.9], [-1.35, 1.1, -0.9], [-1.3, 1.42, 2.4], [-1.25, 1.12, -0.88], 37, 34)), ({ aja, mili, c, u, lt, t, props }) => {
  const tr = props.books.translation, red = props.books.red;
  onBench(red, -1.95, -1.3, 0.2);
  const open = ease(0, 0.1, u);
  const f1 = ease(1.9, 2.1, lt), count = Math.floor(clamp((lt - 2.2) / 0.5, 0, 3.99)) * (lt > 2.2 ? 1 : 0);   // 1 point, 2 two, 3 open, 4 palm
  const kinds = ["point", "two", "open", "palm"];
  const nodK = ease(8.35, 8.6, lt) * (1 - ease(8.6, 8.95, lt));
  const handUp = f1 * (1 - ease(4.6, 5.0, lt));
  const base = { pose: sit(REST_N, [150, 60, "open", 1], { lean: 0.1 - 0.06 * handUp, headY: -22 * nodK }), face: talk(c, t, { mouth: "smile", lid: 0.4, raise: 0.6, lookX: 1 }), flip: 1, t };
  aja.set(base);
  // the book rides in the far hand: up in front of his chin while he reads, lower and to the side once the fingers go up; the counting hand rises clear of it beside his head
  const hp = (dy, dr) => headPoint(aja, c.camera, dy, dr);
  const bookP = hp(-0.55, 0.95).lerp(hp(-1.75, 0.35), f1), fingP = hp(0.3, 2.5), restP = hp(-1.9, 1.5);
  setReach(aja, c.camera, base, [["armF", bookP, "hold", 1], ["armN", restP.clone().lerp(fingP, handUp), handUp > 0.02 && lt > 2.1 ? kinds[count] : "palm", 1]]);
  heldBook(c, tr, aja, 0.9 * open, "F", [0.0, 0.07, 0.04], 1.2);
  const up = ease(8.33, 8.55, lt);
  mili.at(-1.8, 0.5, -1.0);
  mili.set({ pose: kneel([200, -215, "palm", 1], [180, -222, "palm", -1], { lean: lerp(1.02, 0.08, up), tilt: lerp(0.0, -0.1, up) * (up < 1 ? 1 : 0) }), face: up < 0.3 ? { mouth: "smile", lid: 0.65, raise: 0.2, lookX: 1, lookY: 0.2 } : { mouth: "gasp", raise: 1.5, wide: true, pupil: 0.7, lookX: 1, lookY: -0.4 }, flip: 1, t });
});

// ---- S604: two-shot over the lamp: he bends her last finger down, taps the books, shrugs, taps her forehead, hands her the leaf
const S604 = S("S604_1", L(cam3([[0.9, 1.25, 1.9], [-0.55, 1.2, -0.5], 34], [[0.6, 1.25, 1.7], [-0.55, 1.22, -0.5], 32], [[0.3, 1.25, 1.55], [-0.55, 1.25, -0.5], 30], 0.5)), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); once(c, "nuts", () => betel(c, props));
    const leaf = once(c, "leaf", () => leafPlate(c)); const [tr, red] = stack(props); potLap(props); leaf.userData.setPinches(4);
    // beats from the line's own gaps: bend the finger .3-1, tap the books at 1.5 and 3.7, shrug 5.7-6.2, wrap her fist 6.3-6.7, forehead 6.8-7.2, leaf over 7.25-7.8
    const bend = ease(0.3, 1.0, lt), tap1 = lt > 1.35 && lt < 2.0 ? Math.sin(seg(lt, 1.35, 2.0) * Math.PI) : 0, tap2 = lt > 3.5 && lt < 4.15 ? Math.sin(seg(lt, 3.5, 4.15) * Math.PI) : 0;
    const give = ease(7.25, 7.85, lt), eat = ease(7.95, 8.15, lt);
    mili.at(-0.18, 0.5, -0.45);
    const raised = V(-0.76, lerp(1.4, 1.28, bend), -0.3), fistKind = bend > 0.55 ? "fist" : "point";
    const mfBase = { mouth: "smile", raise: 0.7, lookX: 1, lookY: give > 0.5 ? 0.7 : -0.15 };
    const takeHands = give > 0.55 ? [["armN", V(-0.52, 0.99, -0.42), "palm", 1], ["armF", V(-0.44, 0.97, -0.42), "palm", -1]] : [["armN", raised, fistKind, 1]];
    setReach(mili, c.camera, { pose: kneel(REST_N, REST_F, { lean: 0.03 + 0.21 * give }), face: mfBase, flip: -1, t }, eat > 0.5 ? [["armN", headPoint(mili, c.camera, -0.3, -0.35), "palm", 1]] : takeHands);
    const mh = mili.handPos(c.camera, "N");
    const bookTop = red.localToWorld(V(0, 0.05, 0));
    // the leaf: in his far hand until he hands it over (7.25-7.85), then in her hands
    const TGT = V(-0.5, 1.0, -0.42), gk = ease(0, 1, give), leafPos = V(lerp(LEAF_HOLD.x, TGT.x, gk), lerp(LEAF_HOLD.y, TGT.y, gk) + 0.04 * Math.sin(gk * Math.PI), lerp(LEAF_HOLD.z, TGT.z, gk));
    leafAt(leaf, leafPos, lerp(0.8, 0.5, gk));
    const far = give < 1 ? [["armF", leafPos, "palm", -1]] : [];
    const ab = (extra = {}) => ({ pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.1, ...extra }), face: talk(c, t, { mouth: "smile", lid: 0.35, raise: 0.7, lookX: 1 }), flip: 1, t });
    if (lt < 1.25) setReach(aja, c.camera, ab({ lean: 0.14 }), [["armN", mh.clone().add(V(-0.05, 0.02, 0)).lerp(mh.clone().add(V(-0.03, -0.06, 0)), bend), "palm", 1], ...far]);
    else if (lt < 5.5) setReach(aja, c.camera, ab({ lean: 0.04 }), [["armN", bookTop.clone().add(V(0.0, 0.14 - 0.12 * (lt < 3 ? tap1 : tap2), 0.18)), "point", 1], ...far]);
    else if (lt < 6.25) setReach(aja, c.camera, { ...ab({ lean: 0.05 }), face: talk(c, t, { mouth: "smile", raise: 1.0, lid: 0.3, lookX: 1 }) }, [["armN", V(-0.72, 1.18, -0.05), "open", 1], ...far]);
    else if (lt < 6.75) setReach(aja, c.camera, ab({ lean: 0.16 }), [["armN", mh.clone().add(V(-0.05, 0.0, 0)), "fist", 1], ...far]);
    else if (lt < 7.25) setReach(aja, c.camera, ab({ lean: 0.16 }), [["armN", headPoint(mili, c.camera, 0.6, -0.1), "point", 1], ...far]);
    else setReach(aja, c.camera, ab({ lean: 0.14 }), [["armN", V(-0.8, 1.0, -0.5), "rest", 1], ...far]);
    void tr;
});

// ---- S509: the custom, shown once: the young daughter-in-law and her husband's elder brother at an Odia doorway (silent cutaway)
const S509 = S("S509_1", cam([-2.0, 1.6, 7.8], [-3.5, 1.0, -0.9], [-2.7, 1.4, 3.8], [-3.65, 1.1, -1.8], 36, 31), ({ aja, mili, c, u, lt, t, props }) => {
    hide(aja, mili);
    once(c, "door", () => doorway(c));
    once(c, "diya", () => { lamp(c.root, -3.3, FP.floor + 0.0, -2.8, { s: 1.15, light: true, power: 2.2, seed: 9 }); return 1; });
    once(c, "step", () => { box(1.4, 0.24, 0.55, new THREE.MeshStandardMaterial({ color: "#c9b79a", roughness: 0.9 }), -1.9, 0.12, 1.2, c.root); return 1; });
    const dilB = once(c, "dilB", () => c.actor("daughter_in_law", { res: 1.1, look: dilBare })), dilV = once(c, "dilV", () => c.actor("daughter_in_law", { res: 1.1, look: dilVeil, phase: 0.1 }));
    const bro = once(c, "bro", () => c.actor("courtierB", { res: 1.1, look: elderBro }));
    const plate = once(c, "plate", () => brassPlate(c, 1.0));
    const dur = c.dur, tOut = 1.0, tSee = 2.2, tVeil = 2.8, tBack = 3.5, tSet = 4.1, tGone = 5.1, tGo = 5.1, tTake = 6.25, tAway = 6.85;
    // her: out of the doorway, sees him, draws the saree end over her head, steps back, sets the plate on the sill
    const D = DOOR, inZ = -2.96, outZ = -2.35, sill = [D.x + 0.05, FP.floor + 0.07, -2.82];
    let pos, flip = 1, pose = {}, face = { mouth: "smile", lid: 0.35 }, handsUp = 0, veil = false, plateAt = null;
    const walking = lt < tOut;
    const sx = D.x + 0.05, wz = lt < tOut ? lerp(inZ, outZ, ease(0, tOut, lt)) : lt < tBack ? outZ : lt < tSet ? lerp(outZ, inZ + 0.05, ease(tBack, tSet - 0.4, lt)) : lerp(inZ + 0.05, -3.5, ease(tSet + 0.75, tGone, lt));   // after the plate she goes back into the dark of the house
    pos = [sx, FP.floor, wz];
    if (lt < tSee) { pose = { armN: [160, -80, "palm", 1], armF: [100, -80, "palm", -1], farFront: true }; face = { mouth: "smile", lookX: 1, lookY: 0.3 }; flip = 1; }
    else if (lt < tVeil) { pose = { armN: [160, -80, "palm", 1], armF: [100, -80, "palm", -1], farFront: true, lean: -0.05 }; face = { mouth: "ooh", raise: 0.8, wide: true, lookX: 1 }; flip = 1; }
    else if (lt < tBack) { const k = ease(tVeil, tBack - 0.3, lt); pose = { armN: [90, 150 + 80 * k, "palm", 1], armF: [100, -80, "palm", -1], farFront: true, lean: 0.04, headY: -10 }; face = { mouth: "flat", lid: 0.7, lookY: 0.8, lookX: 0.2 }; flip = -1; veil = k > 0.6; }
    else if (lt < tSet) { pose = { armN: [150, -80, "palm", 1], armF: [100, -80, "palm", -1], farFront: true, tilt: 0.06 }; face = { mouth: "flat", lid: 0.8, lookY: 1 }; flip = -1; veil = true; }
    else if (lt >= tSet + 0.75) { pose = { armN: [110, -80, "palm", 1], armF: [100, -80, "palm", -1], farFront: true, tilt: 0.06, lean: 0.12 }; face = { mouth: "flat", lid: 0.8, lookY: 1 }; flip = -1; veil = true; }
    else { const k = ease(tSet, tSet + 0.7, lt); pose = { legs: "kneel", armN: [200, -140 - 40 * k, "palm", 1], armF: [150, -120, "palm", -1], farFront: true, lean: 0.35 * (1 - ease(tSet + 0.9, tSet + 1.4, lt)) }; face = { mouth: "flat", lid: 0.8, lookY: 1 }; flip = -1; veil = true; }
    const dil = veil ? dilV : dilB, other = veil ? dilB : dilV; other.group.visible = false; dil.group.visible = true;
    dil.at(...pos); dil.set({ pose: lt >= tSet ? pose : pose, face, flip, t });
    // the plate: in her hand until she sets it on the sill, then waiting there until he lifts it
    plate.visible = true;
    const hp = dil.handPos(c.camera, "N"), holding = lt < tSet + 0.7;
    const sillP = V(sill[0] + 0.15, sill[1] + 0.01, sill[2] - 0.0);
    const takeK = ease(tTake, tTake + 0.5, lt);
    if (holding) plate.position.set(hp.x, hp.y + 0.03, hp.z + 0.02); else if (lt < tTake) plate.position.copy(sillP);
    // him: up the yard step to a respectful distance and waits there, eyes lowered, until she has gone in; only then to the sill for the plate, then away
    const WAIT = [-1.9, 0.5, -0.8], walkIn = [[-1.7, 0, 3.6], [-1.9, 0.25, 1.2], [-1.9, 0.5, 0.65], WAIT], toSill = [WAIT, [-3.7, 0.5, -2.35]], away = [[-3.7, 0.5, -2.35], [-2.9, 0.5, -0.5]];   // WAIT is 2.8 m from the door, never under 1.2 m until she is inside
    const waitPose = { armN: [-30, -200, "rest", 1] }, wface = { mouth: "flat", lid: 0.4, lookY: 0.7 };
    if (lt < 2.2) walkPath(c, bro, walkIn, lt, 0.1, 2.2, { pose: waitPose, face: { mouth: "flat", lid: 0.4, lookY: 0.6 }, t });
    else if (lt < tGo) { bro.at(...walkIn[3]); bro.set({ pose: waitPose, face: wface, flip: -1, t }); }
    else if (lt < tTake) {
      if (lt < tGo + 1.0) walkPath(c, bro, toSill, lt, tGo, tGo + 1.0, { pose: waitPose, face: wface, t });
      else { bro.at(...toSill[1]); bro.set({ pose: waitPose, face: wface, flip: -1, t }); }
    } else if (lt < tAway) {
      bro.at(...toSill[1]);
      const stoop = ease(tTake, tTake + 0.4, lt) * (1 - ease(tTake + 0.5, tAway, lt));
      bro.set({ pose: { lean: 0.5 * stoop, armN: [140, -150 - 60 * stoop, "palm", 1], armF: [100, -150, "palm", -1], farFront: true }, face: { mouth: "flat", lid: 0.6, lookY: 0.9 }, flip: -1, t });
      const hb = bro.handPos(c.camera, "N"); plate.position.copy(V(lerp(sillP.x, hb.x, takeK), lerp(sillP.y, hb.y + 0.02, takeK), lerp(sillP.z, hb.z, takeK)));
    } else {
      walkPath(c, bro, away, lt, tAway, dur, { pose: { armN: [180, -110, "palm", 1], armF: [100, -110, "palm", -1], farFront: true }, face: { mouth: "flat", lid: 0.6, lookY: 0.8 }, t, flip: 1 });
      const hb = bro.handPos(c.camera, "N"); plate.position.set(hb.x, hb.y + 0.02, hb.z);
    }
});

// ---- S602: four pinches on a leaf, one for each place: the flood, the kitchen, Shriya's house, the street
const S602 = S("S602_1", L(cam([-0.95, 1.4, 2.0], [-0.7, 1.15, -0.7], [-0.7, 1.4, 1.65], [-0.7, 1.15, -0.7], 33, 30), 0.14, 5), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); once(c, "nuts", () => betel(c, props));
    const leaf = once(c, "leaf", () => leafPlate(c)); stack(props); potLap(props);
    const beats = [0.45, 2.0, 3.8, 5.4], n = beats.filter((b) => lt > b + 0.35).length;
    const dip = beats.map((b) => Math.sin(seg(lt, b - 0.25, b + 0.45) * Math.PI) * (lt > b - 0.25 && lt < b + 0.45 ? 1 : 0)).reduce((a, b) => Math.max(a, b), 0);
    // leaf in his far hand, the near hand dips into the pot in his lap and brings the pinch to the leaf
    leaf.userData.setPinches(n); leafAt(leaf, LEAF_HOLD);
    const potMouth = V(-0.86, 1.2, -0.56), leafP = V(-0.7, 1.1, -0.28);
    const ab = { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.1 + 0.08 * dip }), face: talk(c, t, { mouth: "smile", lid: 0.35, raise: 0.6, lookX: 1, lookY: 0.3 }), flip: 1, t };
    setReach(aja, c.camera, ab, [["armN", leafP.clone().lerp(potMouth, dip), "palm", 1], ["armF", LEAF_HOLD, "palm", -1]]);
    mili.at(-0.18, 0.5, -0.4);
    const fold = (b) => ease(b + 0.3, b + 0.6, lt);
    const count = beats.map((b, i) => fold(b)).reduce((a, b) => a + b, 0);
    const kinds = ["palm", "open", "two", "point", "fist"];   // fingers still standing: 5, 4, 2, 1, none
    setReach(mili, c.camera, { pose: kneel(REST_N, REST_F, { lean: 0.1 }), face: { mouth: "smile", raise: 0.6, lookX: 1, lookY: 0.2 }, flip: -1, t }, [["armN", V(-0.64, 1.3, -0.32), kinds[clamp(Math.round(count), 0, 4)], 1]]);   // counting hand held up between the two faces, clear of her mouth
});

// ---- S606: wide from the yard, only the household: Mili runs the leaf to her mother in the blue saree at the door; Aja fills the next leaf
const S606 = S("S606_1", cam([-1.4, 1.65, 5.6], [-2.3, 1.1, -1.0], [-2.0, 1.55, 4.7], [-2.6, 1.15, -1.2], 38, 34), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); once(c, "nuts", () => betel(c, props)); once(c, "door", () => doorway(c, { power: 3.0 })); once(c, "water", () => waterCorner(c, 1.9, -0.2));
    const mom = once(c, "mom", () => c.actor("mili_mother", { res: 1.1 })), leafM = once(c, "leafM", () => leafPlate(c)), leafA = once(c, "leafA", () => leafPlate(c)), leafN = once(c, "leafN", () => leafPlate(c));
    stack(props); potLap(props);
    // timeline: Mili leaves 0.35, reaches the door 2.1; mother takes a pinch 2.4, eats 3.2, wipes on Mili's head 3.7; Aja holds the next leaf out 4.4
    const t0 = 0.35, t1 = 2.1, tTake = 2.5, tEat = 3.2, tWipe = 3.8;
    const doorSpot = [DOOR.x + 0.62, 0.5, -2.35];
    const path = [NEAR, [-1.0, 0.5, -0.42], [-2.8, 0.5, -0.5], [-3.1, 0.5, -1.2], doorSpot];
    const mp = [DOOR.x - 0.12, FP.floor, -2.92];
    // mother: appears in the doorway, steps out a pace to meet her
    const out = ease(0.0, 0.8, lt) , mz = lerp(-2.98, -2.5, out);
    mom.at(DOOR.x + 0.0, FP.floor, mz);
    const handsTake = lt > tTake - 0.3 && lt < tEat - 0.4, toMouth = ease(tEat - 0.4, tEat, lt) * (1 - ease(tEat + 0.3, tEat + 0.5, lt)), onHead = ease(tWipe - 0.3, tWipe, lt) * (1 - ease(tWipe + 0.7, tWipe + 1.0, lt));
    // Mili
    const moving = lt > t0 && lt < t1;
    const carry = { armN: [150, -40, "palm", 1], armF: [110, -50, "palm", -1], farFront: true };
    if (lt < t0) { mili.at(...NEAR); mili.set({ pose: kneel([60, -40, "palm", 1], [20, -60, "palm", -1], { lean: 0.1 }), face: { mouth: "grin", raise: 0.8, lookX: 1 }, flip: -1, t }); }
    else if (lt < t1) walkPath(c, mili, path, lt, t0, t1, { pose: carry, face: { mouth: "grin", raise: 0.8, lookX: 1 }, t, stride: 1.7 });
    else { mili.at(...doorSpot); mili.set({ pose: carry, face: lt < tWipe ? { mouth: "grin", raise: 0.8, lookX: -1, lookY: -0.2 } : F.laugh, flip: -1, t }); }
    // Mili's leaf in her hands, pinches on it until the mother takes one
    leafM.visible = lt < tEat + 0.6 || true; leafM.userData.setPinches(lt < tTake ? 3 : 2);
    const mhn = mili.handPos(c.camera, "N"); leafM.position.set(mhn.x, mhn.y + 0.02, mhn.z); leafM.rotation.set(0.2, 0.3, 0); leafM.scale.setScalar(0.85);
    // mother
    const mb = { pose: { armN: [120, -110, "palm", 1], armF: [60, -120, "palm", -1], farFront: true }, face: lt < tWipe ? { mouth: "smile", lid: 0.3, raise: 0.6, lookX: 1, lookY: 0.3 } : F.laugh, flip: 1, t };
    mom.set(mb);
    let W = null;
    if (handsTake) W = mhn.clone().add(V(0.0, 0.03, 0)); else if (toMouth > 0.01) W = headPoint(mom, c.camera, -0.25, 0.4); else if (onHead > 0.01) W = headTop(mili, c.camera).lerp(headPoint(mom, c.camera, -0.25, 0.4), 1 - onHead);
    if (W) setReach(mom, c.camera, mb, [["armN", handsTake ? W : (toMouth > 0.01 && onHead < 0.01 ? headPoint(mom, c.camera, -0.25, 0.4) : W), "palm", 1]]);
    // Aja fills the next leaf, then holds it out toward them both
    const hold = ease(4.3, 4.8, lt);
    leafA.visible = true; leafA.userData.setPinches(lt < 4.3 ? 1 + Math.floor(clamp((lt - 0.4) / 1.0, 0, 2.5)) : 3);
    const ax = FP.ajaX - 0.3, potMouth = V(ax - 0.1, 1.2, -0.56), lapLeaf = V(ax - 0.2, 1.03, -0.4);   // lap and pot, Aja now seated at ax facing the door
    const dip = Math.max(0, Math.sin(seg(lt, 0.3, 1.9) * Math.PI * 2)) * (lt < 2 ? 1 : 0);
    aja.position.x = FP.ajaX - 0.3; props.books.pot.position.x = FP.ajaX - 0.3 - 0.1;   // flipped to face the door: the mirrored card seats 0.3 m to the right of its hip, so move him back onto the bench
    const ab = { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.1 }), face: { mouth: "smile", lid: 0.3, raise: 0.8, lookX: 1 }, flip: -1, t };
    if (lt < 4.3) { setReach(aja, c.camera, ab, [["armN", lapLeaf.clone().lerp(potMouth, dip), "palm", 1]]); leafA.position.set(lapLeaf.x, lapLeaf.y - 0.03, lapLeaf.z); leafA.rotation.set(-0.3, 0.1, 0); }
    else { const Wo = lapLeaf.clone().lerp(V(ax - 0.55, 1.2, -0.5), hold); setReach(aja, c.camera, { ...ab, pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.12 }) }, [["armN", Wo, "palm", 1]]); leafA.position.set(Wo.x, Wo.y + 0.02, Wo.z); leafA.rotation.set(0.2, 0.2, 0); }
    leafN.visible = false;
    void mp; void moving;
});

const CAMS = {
  S440: [
    L(cam([-1.5, 1.4, 2.9], [-1.35, 1.1, -0.9], [-1.3, 1.42, 2.4], [-1.25, 1.12, -0.88], 37, 34)),
    L(cam([-0.2, 1.4, 2.1], [-0.85, 1.35, -0.7], [-0.4, 1.42, 1.85], [-0.85, 1.37, -0.7], 31, 28), 0.04, 2),
    L(cam([-2.3, 0.85, 2.1], [-1.45, 1.2, -0.9], [-1.9, 0.95, 1.6], [-1.6, 1.15, -0.9], 32, 27), 0.14, 3),
  ],
  S604: [
    L(cam([-0.6, 1.35, 2.0], [-0.6, 1.25, -0.5], [-0.65, 1.35, 1.7], [-0.62, 1.25, -0.5], 34, 31)),
    L(cam([-1.7, 1.4, 1.6], [-1.0, 1.3, -0.7], [-1.5, 1.4, 1.4], [-1.0, 1.3, -0.7], 30, 28)),
    L(cam([-0.75, 0.9, 1.75], [-0.6, 1.25, -0.5], [-0.55, 0.98, 1.5], [-0.52, 1.2, -0.45], 34, 30), 0.12, 4),
  ],
  S509: [
    cam([-2.0, 1.6, 7.8], [-3.5, 1.0, -0.9], [-1.8, 1.5, 5.6], [-3.7, 1.05, -1.6], 36, 32),
    cam([-2.6, 1.55, 5.0], [-3.7, 1.35, -1.5], [-3.1, 1.5, 4.2], [-3.7, 1.35, -1.6], 35, 31),
  ],
  S602: [
    L(cam([-1.5, 1.3, 1.8], [-0.85, 1.25, -0.45], [-1.3, 1.35, 1.65], [-0.85, 1.25, -0.45], 31, 29), 0.12, 3),
    L(cam([0.8, 2.0, 1.4], [-0.7, 1.25, -0.4], [0.68, 1.95, 1.3], [-0.7, 1.25, -0.4], 42, 39), 0.03, 2),
  ],
  S606: [
    cam([-1.4, 1.65, 5.6], [-2.3, 1.1, -1.0], [-2.0, 1.55, 5.0], [-2.7, 1.12, -1.2], 38, 35),
    cam3([[-2.6, 1.25, 2.9], [-4.1, 1.1, -2.4], 30], [[-2.5, 1.25, 3.0], [-4.0, 1.1, -2.4], 30], [[-1.9, 1.3, 3.2], [-1.6, 1.05, -0.9], 34], 0.55),
  ],
};

export default {
  ...splitShots("S440", S440, CAMS.S440),
  ...splitShots("S604", S604, CAMS.S604),
  ...splitShots("S509", S509, CAMS.S509),
  ...splitShots("S602", S602, CAMS.S602),
  ...splitShots("S606", S606, CAMS.S606),
  // ---- S405_2: tonight's song is the red book; the pressed flower slides out and Mili catches it
  S405_2: S("S405_2", cam([-0.3, 1.4, 2.8], [-0.5, 1.25, -0.5], [-0.15, 1.4, 2.35], [-0.5, 1.25, -0.5], 34, 31), ({ aja, mili, c, u, lt, t, props }) => {
    const red = props.books.red, pg = once(c, "pg", () => pageFlip(red)), fl = once(c, "fl", () => flowerProp(c));
    const emb = once(c, "emb", () => red.children.find((o) => o.isGroup && o.children.length === 9));
    lapBook(c, red, 0.88 * ease(0, 0.1, u), 1.0, 1.0);
    setReach(aja, c.camera, { pose: sit(REST_N, REST_F, { lean: 0.1 }), face: { mouth: "smile", lid: 0.45, raise: 0.4, lookX: 0.6, lookY: -0.6 }, flip: 1, t }, [["armN", V(-0.73, 1.02, -0.56), "hold", 1], ["armF", V(-1.0, 1.0, -0.56), "palm", -1]]);
    pg.set(seg(lt, 0.35, 0.8));
    mili.at(-0.3, 0.5, -0.45);
    const run = seg(lt, 0.95, 2.0), slide = seg(lt, 2.1, 2.65), C = V(-0.56, 1.02, -0.38);
    const wp = (z) => red.localToWorld(V(0.06, 0.05, z));
    const W = slide > 0 ? wp(0.06).lerp(C, ease(0, 1, slide)) : wp(lerp(-0.065, 0.06, run));
    setReach(mili, c.camera, { pose: kneel(REST_N, REST_F, { lean: 0.3 }), face: { mouth: "smile", raise: 0.5, lookX: 1, lookY: slide > 0.5 ? 0.2 : 0.35 }, flip: -1, t }, [["armN", W, slide > 0.25 ? "open" : "point", 1]]);
    emb.visible = slide <= 0;
    fl.visible = slide > 0; fl.userData.face();
    const e = ease(0, 1, slide); fl.position.copy(wp(0.0).setY(0).add(V(0, 0, 0)));
    const p0 = wp(0.0), q = e * e;
    fl.position.set(lerp(p0.x, C.x, e), lerp(p0.y, C.y, q), lerp(p0.z, C.z, e));
  }),

  // ---- S409: "the wife is a foot-wiper? I am no longer on the big Lord's side!": Mili, arms folded, back half turned
  S409_1: S("S409_1", cam([-0.95, 1.45, 3.4], [0.0, 1.2, -0.4], [-0.55, 1.42, 2.8], [0.05, 1.2, -0.4], 38, 34), ({ aja, mili, c, u, lt, t, props }) => {
    lapBook(c, props.books.red, 0.8);
    const sh = Math.sin(lt * 21) * 0.035;
    aja.set({ pose: sit([128, -126, "rest", 1], [96, -134, "rest", 1], { lean: 0.05 + sh, tilt: 0.04 * Math.sin(lt * 10.5) }), face: { mouth: "laugh", lid: 1, eyeArc: "happy", raise: 1.1, curve: 1 }, flip: 1, t });
    mili.at(...STAND);
    const away = ease(0.38, 0.5, u), fold = ease(0, 0.18, u);
    mili.set({ pose: { ...mix(P.idle, P.cross, fold), tilt: -0.07 * away, lean: -0.05 * away }, face: talk(c, t, F.angry), flip: away > 0.5 ? 1 : -1, t });
  }),

  // ---- S410: Aja beckons her back with the red book; she unfolds her arms and comes
  S410_1: S("S410_1", L(cam([0.95, 1.38, 3.0], [-0.1, 1.2, -0.4], [-0.45, 1.4, 2.3], [-0.62, 1.25, -0.5], 30, 27), 0.05, 2), ({ aja, mili, c, u, lt, t, props }) => {
    const red = props.books.red, pg = once(c, "pg", () => pageFlip(red));
    const beck = Math.sin(lt * 9) * 26 * (u < 0.38 ? 1 : 0), tap = Math.abs(Math.sin(seg(u, 0.6, 0.98) * Math.PI * 3)) * (u > 0.6 ? 1 : 0);
    lapBook(c, red, 0.85); pg.set(seg(u, 0.4, 0.5));
    aja.set({ pose: sit(u < 0.42 ? [236, 14 + beck, "palm", 1] : [140, -100 - 24 * tap, "point", 1], [96, -134, "rest", 1], { lean: 0.06 + 0.08 * ease(0.4, 0.55, u) }), face: talk(c, t, F.laugh), flip: 1, t });
    const t0 = 0.3 * c.dur, t1 = 0.7 * c.dur, t2 = 0.82 * c.dur;
    const path = [STAND, [0.55, 0.5, -0.42], NEAR];
    if (lt < t0) { mili.at(...STAND); mili.set({ pose: { ...P.cross, tilt: 0.05 }, face: { mouth: "flat", brow: 0.5, lid: 0.35, lookX: -1.1 }, flip: 1, t }); }
    else if (lt < t1) walkPath(c, mili, path, lt, t0, t1, { face: { mouth: "smile", raise: 0.6, lookX: 1, lookY: 0.2 }, t });
    else if (lt < t2) { mili.at(...NEAR); mili.set({ pose: { legs: "stand", drop: 120 * ease(t1, t2, lt), armN: [60, -150, "rest", 1], armF: [60, -150, "rest", -1] }, face: { mouth: "smile", raise: 0.9, lookX: 1 }, flip: -1, t }); }
    else { mili.at(...NEAR); mili.set({ pose: kneel(REST_N, REST_F, { lean: 0.12 }), face: { mouth: "smile", raise: 1, lookX: 1, lookY: 0.4 }, flip: -1, t }); }
  }),

  // ---- S412: "father the ocean ... scolding the father-in-law's house!"
  S412_1: S("S412_1", L(cam([-0.1, 1.35, 2.0], [-0.62, 1.22, -0.5], [-0.35, 1.38, 1.65], [-0.62, 1.22, -0.5], 32, 29)), ({ aja, mili, c, u, lt, t, props }) => {
    lapBook(c, props.books.red, 0.8);
    const nod = Math.abs(Math.sin(seg(u, 0.5, 0.92) * Math.PI * 2)) * (u > 0.5 && u < 0.92 ? 1 : 0);
    aja.set({ pose: sit([128, -126, "rest", 1], [96, -134, "rest", 1], { lean: 0.05, headY: -26 * nod }), face: { mouth: "smile", lid: 0.4, raise: 0.8, lookX: 1 }, flip: 1, t });
    mili.at(...NEAR);
    const mouth = ease(0.9, 0.98, u), back = 1 - mouth, wag = Math.sin(lt * 11) * 14 * (u < 0.85 ? 1 : 0);
    const face = talk(c, t, { mouth: "gasp", raise: 1.6, wide: true, pupil: 0.65, lookX: 0.4 });
    const pose = kneel(back > 0.5 ? [-150, 140 + wag, "point", -1] : REST_N, REST_F, { lean: 0.14 });
    mili.set({ pose, face, flip: -1, t });
    if (mouth > 0.02) setReach(mili, c.camera, { pose: kneel(REST_N, REST_F, { lean: 0.14 }), face: { mouth: "gasp", raise: 1.6, wide: true, pupil: 0.65, lookX: 0.4 }, flip: -1, t }, [["armN", headPoint(mili, c.camera, -0.3, -0.42), "palm", 1]]);
  }),

  // ---- S414: "so they do not keep their own caste rule!": her fist up, Aja bumps it
  S414_1: S("S414_1", L(cam([-0.05, 1.35, 2.0], [-0.62, 1.28, -0.5], [-0.3, 1.38, 1.7], [-0.62, 1.28, -0.5], 32, 29)), ({ aja, mili, c, u, lt, t, props }) => {
    const red = props.books.red, pgs = once(c, "pgs", () => [pageFlip(red), pageFlip(red), pageFlip(red)]);
    lapBook(c, red, 0.85);
    pgs.forEach((p, i) => p.set(seg(lt, 2.05 + 0.1 * i, 2.35 + 0.1 * i)));
    mili.at(...NEAR);
    const up = ease(0.05, 0.3, u), Wm = V(lerp(-0.56, -0.64, up), lerp(1.0, 1.42, up), -0.36);
    setReach(mili, c.camera, { pose: kneel(REST_N, REST_F, { lean: 0.12 }), face: talk(c, t, { mouth: "grin", raise: 0.6, squint: 0.4, curve: 1 }), flip: -1, t }, [["armN", Wm, "fist", 1]]);
    const bump = ease(0.45, 0.62, u) * (1 - ease(0.72, 0.84, u));
    const target = mili.handPos(c.camera, "N").add(V(-0.1, 0, 0)).lerp(V(-0.8, 1.0, -0.62), 1 - bump);
    setReach(aja, c.camera, { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.1 }), face: { mouth: "smile", lid: 0.3, raise: 0.8, lookX: 1 }, flip: 1, t }, [["armN", target, bump > 0.5 ? "fist" : "palm", 1]]);
  }),

  // ---- S427: "the big Lord will now eat in that very house!": bouncing on her knees, jabbing the page
  S427_1: S("S427_1", cam([-0.55, 1.15, 1.95], [-0.62, 1.28, -0.55], [-0.3, 1.25, 1.65], [-0.62, 1.3, -0.55], 33, 30), ({ aja, mili, c, u, lt, t, props }) => {
    const red = props.books.red;
    lapBook(c, red, 0.85, 1.0, 1.1);
    const bounce = Math.abs(Math.sin(seg(lt, 0.4, 3.0) * Math.PI * 4)) * (lt > 0.4 && lt < 3.0 ? 1 : 0);
    mili.at(NEAR[0] - 0.05, 0.5 + 0.03 * bounce, NEAR[2]);
    const jab = Math.abs(Math.sin(seg(lt, 0.9, 3.2) * Math.PI * 3)) * (lt > 0.9 && lt < 3.2 ? 1 : 0);
    red.updateMatrixWorld(true);
    const W = red.localToWorld(V(0.05, 0.05, 0.0)).add(V(0, 0, 0.12 * (1 - jab)));
    setReach(mili, c.camera, { pose: kneel(REST_N, REST_F, { lean: 0.26 }), face: talk(c, t, F.laugh), flip: -1, t }, [["armN", W, "point", 1]]);
    const one = ease(0.55, 0.7, u);
    aja.set({ pose: sit(mix(REST_N, [215, 150, "point", 1], one), [96, -134, "rest", 1], { lean: 0.06 }), face: { mouth: "laugh", lid: 1, eyeArc: "happy", raise: 1.1, curve: 1 }, flip: 1, t });
  }),

  // ---- S435: "wipe the hand on the head! we do exactly that after Mahaprasad!": her palm flat on her own head
  S435_1: S("S435_1", L(cam([-0.1, 1.3, 1.9], [-0.5, 1.3, -0.45], [-0.3, 1.3, 1.6], [-0.52, 1.3, -0.45], 32, 29)), ({ aja, mili, c, u, lt, t, props }) => {
    lapBook(c, props.books.red, 0.8);
    aja.set({ pose: sit([128, -126, "rest", 1], [96, -134, "rest", 1], { lean: 0.04 }), face: { mouth: "smile", lid: 0.3, raise: 0.5, lookX: 1 }, flip: 1, t });
    mili.at(...NEAR);
    const base = { pose: kneel(REST_N, REST_F, { lean: 0.08, short: 1.2, headY: -30 }), face: talk(c, t, { mouth: "gasp", raise: 1.6, wide: true, pupil: 0.65, lookX: 0.5 }), flip: -1, t };
    mili.set(base);
    const fly = ease(0.1, 0.2, u);
    const W = headTop(mili, c.camera).lerp(V(-0.5, 1.0, -0.4), 1 - fly);
    setReach(mili, c.camera, base, [["armN", W, "palm", 1]]);
  }),

  // ---- S436: "the poem does not say it; we see the match": closed book on his knee, two fingers to his eyes and hers
  S436_1: S("S436_1", cam([-1.35, 1.45, 2.0], [-0.8, 1.35, -0.55], [-1.05, 1.45, 1.7], [-0.78, 1.35, -0.55], 33, 30), ({ aja, mili, c, u, lt, t, props }) => {
    const red = props.books.red;
    lapBook(c, red, 0, 0.97, 0.75);
    mili.at(...NEAR);
    const down = ease(0.15, 0.7, u);
    const mb = { pose: kneel(REST_N, REST_F, { lean: 0.1, short: 1.2, headY: -30 * (1 - down) }), face: u < 0.7 ? { mouth: "purse", lookX: 0.3, lookY: -0.9, asym: 0.9, raise: 0.4 } : { mouth: "smile", lookX: 1, lookY: 0.2 }, flip: -1, t };
    mili.set(mb);
    setReach(mili, c.camera, mb, [["armN", headTop(mili, c.camera).lerp(V(-0.5, 1.0, -0.4), down), "palm", 1]]);
    const shake = Math.sin(seg(u, 0.05, 0.3) * Math.PI * 4) * 0.08 * (u < 0.3 ? 1 : 0), tapk = Math.abs(Math.sin(seg(u, 0.3, 0.45) * Math.PI * 2)) * (u > 0.3 && u < 0.45 ? 1 : 0);
    const own = ease(0.5, 0.6, u) * (1 - ease(0.68, 0.76, u)), hers = ease(0.68, 0.78, u);
    const ab = { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.08, tilt: shake }), face: talk(c, t, { mouth: "smile", lid: 0.3, raise: 0.6, lookX: 1 }), flip: 1, t };
    aja.set(ab);
    const Wa = u < 0.45 ? V(-0.74, 0.96 + 0.1 - 0.05 * tapk, -0.66) : own > 0.01 || hers < 0.5 ? headPoint(aja, c.camera, 0.05, 0.4) : headPoint(mili, c.camera, 0.1, -0.4);
    setReach(aja, c.camera, ab, [["armN", Wa, u < 0.45 ? "point" : "two", 1]]);
  }),


  // ---- S504: "Lakshmi? Aja, in the middle is Subhadra! the Lord's sister!": both hands in her hair, then three fingers
  S504_1: S("S504_1", L(cam([-0.1, 1.35, 2.0], [-0.6, 1.25, -0.5], [-0.35, 1.38, 1.65], [-0.6, 1.25, -0.5], 32, 29)), ({ aja, mili, c, u, lt, t, props }) => {
    lapBook(c, props.books.translation, 0.9, 0.98, 1.0);
    aja.set({ pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.05 }), face: { mouth: "smile", lid: 0.3, raise: 1.0, brow: 0.3, lookX: 1, lookY: 0.15 }, flip: 1, t });
    mili.at(...NEAR);
    const base = { pose: kneel(REST_N, REST_F, { lean: 0.1 }), face: talk(c, t, { mouth: "gasp", raise: 1.6, wide: true, pupil: 0.7, lookX: 1 }), flip: -1, t };
    mili.set(base);
    const clutch = 1 - ease(0.38, 0.5, u), wag = Math.sin(seg(u, 0.55, 0.95) * Math.PI * 4) * 12;
    const arms = clutch > 0.5 ? [["armN", headPoint(mili, c.camera, 0.35, 0.95), "fist", 1], ["armF", headPoint(mili, c.camera, 0.35, -0.95), "fist", -1]] : [["armN", V(-0.62 + 0.02 * Math.sin(lt * 5), 1.3 + wag * 0.004, -0.36), "open", 1]];
    setReach(mili, c.camera, base, arms);
  }),

  // ---- S505: "yes, Subhadra; this chapter calls her Lakshmi": his hand closes over her raised finger
  S505_1: S("S505_1", L(cam([-2.1, 0.95, 1.9], [-0.4, 1.3, -0.5], [-1.8, 1.0, 1.55], [-0.38, 1.3, -0.5], 30, 27), 0.06, 3), ({ aja, mili, c, u, lt, t, props }) => {
    lapBook(c, props.books.translation, 0.9, 0.98, 1.0);
    mili.at(0.08, 0.5, -0.45);
    const Wm = V(-0.42, 1.45, -0.4);
    setReach(mili, c.camera, { pose: kneel(REST_N, REST_F, { lean: 0.1 }), face: { mouth: "ooh", raise: 1.2, wide: true, pupil: 0.8, lookX: 0.8, lookY: -0.7 }, flip: -1, t }, [["armN", Wm, "point", 1]]);
    const close = ease(0.14, 0.3, u), nod = Math.abs(Math.sin(seg(u, 0.4, 0.8) * Math.PI * 2)) * (u > 0.4 && u < 0.8 ? 1 : 0), th = Math.abs(Math.sin(seg(u, 0.5, 0.9) * Math.PI * 2)) * (u > 0.5 && u < 0.9 ? 1 : 0);
    const hv = mili.handPos(c.camera, "N");
    setReach(aja, c.camera, { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.12, headY: -22 * nod }), face: talk(c, t, { mouth: "smile", lid: 0.3, raise: 0.8, lookX: 1 }), flip: 1, t }, [["armN", V(lerp(-0.9, hv.x - 0.03, close), lerp(1.0, hv.y + 0.02, close), lerp(-0.62, hv.z, close)), close > 0.5 ? "fist" : "palm", 1], ["armF", V(-0.78, 0.98 + 0.03 * th, -0.62), "point", -1]]);
  }),

  // ---- S507_3: the small print at the very bottom of the page; Mili brings the lamp down to it
  S507_3: S("S507_3", L(cam([-0.2, 1.2, 2.3], [-0.7, 1.12, -0.55], [-0.45, 1.12, 1.85], [-0.7, 1.08, -0.55], 32, 29), 0.12, 4), ({ aja, mili, c, u, lt, t, props }) => {
    const tr = props.books.translation, lampG = once(c, "lamp", () => { const g = new THREE.Group(); c.add(g); const L = lamp(g, 0, 0, 0, { s: 0.7, light: true, power: 3.2, seed: 5 }); return g; });
    props.lamps.main.visible = false;
    faceBook(c, tr, -0.82, 0.98, -0.6, 1.0, 0.9);
    mili.at(...NEAR);
    const down = ease(0.1, 0.55, u), mb = { pose: kneel(REST_N, REST_F, { lean: 0.3 }), face: { mouth: "smile", raise: 0.5, lookX: 1, lookY: 0.5 }, flip: -1, t };
    const start = V(-0.28, 0.9, -0.3), end = V(-0.62, 0.9, -0.4);
    const Wl = start.clone().lerp(end, down);
    setReach(mili, c.camera, mb, [["armN", Wl, "palm", 1]]);
    lampG.position.set(Wl.x, Wl.y + 0.03, Wl.z);
    const mf = u > 0.78 ? { mouth: "smile", raise: 0.9, lookX: -1, lookY: -0.3 } : mb.face;
    if (u > 0.78) mili.set({ ...mb, face: mf });
    const line = ease(0.35, 0.8, u);
    const Wa = V(lerp(-0.98, -0.62, line), 0.97, -0.48);
    setReach(aja, c.camera, { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.14 }), face: { mouth: "smile", lid: 0.35, raise: 0.5, lookX: u > 0.8 ? 1 : 0.3, lookY: u > 0.8 ? -0.1 : 0.55 }, flip: 1, t }, [["armN", Wa, "point", 1]]);
  }),


  // ---- S510: "father-in-law rule! that is why Tulasi Brahmani served!": she slaps the red book twice, Aja lifts the other book
  S510_1: S("S510_1", L(cam([-0.3, 0.72, 2.4], [-1.2, 1.2, -0.9], [-0.65, 0.78, 1.95], [-1.2, 1.22, -0.88], 34, 31), 0.1, 3), ({ aja, mili, c, u, lt, t, props }) => {
    const red = props.books.red, tr = props.books.translation;
    onBench(red, -1.5, -1.25, 0.1); red.userData.open(0);
    const lift = ease(0.55, 0.78, u);
    faceBook(c, tr, lerp(-0.86, -0.78, lift), lerp(0.96, 1.1, lift), -0.62, lerp(0.3, 1.3, lift), 0);
    aja.set({ pose: sit(mix(REST_N, [200, 40, "hold", 1], lift), [96, -134, "rest", 1], { lean: 0.06 }), face: { mouth: "smile", lid: 0.4, raise: 0.8, lookX: -0.4, tilt: 0 }, flip: 1, t });
    aja.set({ pose: sit(mix(REST_N, [200, 40, "hold", 1], lift), [96, -134, "rest", 1], { lean: 0.04, tilt: 0.12 * ease(0.45, 0.6, u) }), face: { mouth: "smile", lid: 0.4, raise: 0.8, lookX: 0.5 }, flip: 1, t });
    mili.at(-1.9, 0.5, -1.0);
    const pulse = (c0) => Math.exp(-(((u - c0) / 0.03) ** 2)), slap = Math.max(pulse(0.3), pulse(0.45));   // palms land on the red book at 0.3 and 0.45
    red.updateMatrixWorld(true);
    const top = V(-1.5, BENCH + 0.03, -1.15);
    const hi = (k) => V(top.x + 0.03 * k, top.y + 0.1 * k, top.z + 0.1);
    setReach(mili, c.camera, { pose: kneel(REST_N, REST_F, { lean: 0.2 }), face: talk(c, t, { mouth: "gasp", raise: 1.4, wide: true, pupil: 0.7, lookX: u > 0.5 ? 0.9 : 0.2, lookY: u > 0.5 ? -0.4 : 0.5 }), flip: 1, t }, [["armN", hi(1 - slap), "palm", 1], ["armF", hi(1 - slap).add(V(-0.12, 0, 0)), "palm", -1]]);
  }),

  // ---- S518: "the father-in-law rule here, too!": she waves the red book, Aja takes it and lays it on the other book
  S518_1: S("S518_1", L(cam([1.6, 2.0, 1.8], [-0.6, 1.15, -0.5], [1.3, 1.95, 1.65], [-0.62, 1.15, -0.5], 34, 31), 0.03, 2), ({ aja, mili, c, u, lt, t, props }) => {
    const red = props.books.red, tr = props.books.translation;
    faceBook(c, tr, -0.86, 0.95, -0.62, 0.3, 0);
    mili.at(...NEAR);
    const wave = Math.sin(lt * 12) * 0.05 * (u < 0.35 ? 1 : 0), pass = ease(0.38, 0.55, u), lay = ease(0.62, 0.8, u), pat = Math.abs(Math.sin(seg(u, 0.82, 1) * Math.PI * 3)) * (u > 0.82 ? 1 : 0);
    const mb = { pose: kneel([225, -15 + 20 * Math.sin(lt * 12) * (u < 0.35 ? 1 : 0), "hold", 1], [20, -120, "palm", -1], { lean: 0.12 }), face: talk(c, t, F.laugh), flip: -1, t };
    mili.set(pose2(mb, pass));
    function pose2(b, k) { return k > 0.5 ? { ...b, pose: kneel([60, -80, "palm", 1], [20, -120, "palm", -1], { lean: 0.08 }) } : b; }
    const mh = mili.handPos(c.camera, "N");
    const topP = V(-0.86, 0.95 + 0.07, -0.62);
    const ah = (() => { aja.set({ pose: sit([186, 40, "hold", 1], [96, -134, "rest", 1], { lean: 0.1 }), face: { mouth: "smile", lid: 0.3, raise: 0.9, lookX: 1 }, flip: 1, t }); return aja.handPos(c.camera, "N"); })();
    const inHand = pass < 1 ? V(lerp(mh.x, ah.x, pass), lerp(mh.y, ah.y, pass), lerp(mh.z, ah.z, pass)) : ah;
    const pos = lay > 0 ? V(lerp(ah.x, topP.x, lay), lerp(ah.y, topP.y, lay), lerp(ah.z, topP.z, lay)) : inHand;
    faceBook(c, red, pos.x + 0.04 * (1 - lay), pos.y + 0.1 * (1 - lay), pos.z + 0.03 * (1 - lay), lerp(1.3, 0.3, lay), 0);
    setReach(aja, c.camera, { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.1 }), face: { mouth: "smile", lid: 0.3, raise: 0.9, lookX: 1 }, flip: 1, t }, [["armN", lay > 0.9 ? V(-0.82, 0.95 + 0.09 + 0.02 * pat, -0.6) : V(pos.x - 0.03, pos.y - 0.04, pos.z), "palm", 1]]);
    void wave;
  }),

  // ---- S601: night; the lamps, the finished lotus, the full mana; "Aja, then where does Lakshmi live in Puri?"; he unties the pot
  S601_1: S("S601_1", cam([-2.0, 1.5, 3.7], [-0.15, 1.05, -0.3], [-1.55, 1.45, 3.1], [-0.2, 1.05, -0.35], 38, 35), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); once(c, "nuts", () => betel(c, props)); once(c, "water", () => waterCorner(c));
    stack(props);
    const untie = ease(0.35, 0.6, u), pot = potLap(props, true);
    pot.children[1].visible = pot.children[2].visible = untie < 1;
    const ab = { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.12 * untie }), face: { mouth: "smile", lid: 0.3, raise: 0.8, lookX: 1 }, flip: 1, t };
    setReach(aja, c.camera, ab, [["armN", V(-0.8, 1.2, -0.58), "palm", 1], ["armF", V(-0.93, 1.16, -0.56), "palm", -1]]);
    mili.set({ pose: { ...P.sit, legs: "sit" }, face: talk(c, t, { mouth: "ooh", asym: -1.5, raise: 0.6, wide: true, lookX: 0.9, curve: 0.3 }), flip: -1, t });
  }),


  // ---- S603: her last finger still standing: "and in the middle of the Ratna Simhasana, who, Aja?"
  S603_1: S("S603_1", L(cam([-1.8, 1.25, 2.1], [-0.5, 1.3, -0.5], [-1.5, 1.25, 1.85], [-0.48, 1.3, -0.5], 32, 28), 0.05, 2), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); once(c, "nuts", () => betel(c, props));
    const leaf = once(c, "leaf", () => leafPlate(c)); stack(props); potLap(props);
    leaf.userData.setPinches(4); leafAt(leaf, LEAF_HOLD);
    setReach(aja, c.camera, { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.08 }), face: { mouth: "smile", lid: 0.3, raise: 0.9, curve: 1, lookX: 0.6, lookY: -0.2 }, flip: 1, t }, [["armF", LEAF_HOLD, "palm", -1]]);
    mili.at(-0.2, 0.5, -0.42);
    const wig = Math.sin(lt * 10) * 0.025 * (lt > 0.4 ? 1 : 0);
    setReach(mili, c.camera, { pose: kneel(REST_N, REST_F, { lean: 0.14 }), face: talk(c, t, { mouth: "ooh", raise: 0.9, wide: true, lookX: 1, lookY: -0.5 }), flip: -1, t }, [["armN", V(-0.73 + wig, 1.35, -0.3), "point", 1]]);
  }),


  // ---- S605: she has eaten; the water pot; she wipes her hand on her own head instead, and Aja laughs and does the same
  S605_1: S("S605_1", cam([0.0, 1.45, 4.0], [0.55, 1.1, -0.4], [0.35, 1.4, 3.5], [0.5, 1.1, -0.4], 38, 34), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); once(c, "nuts", () => betel(c, props)); const wc = once(c, "water", () => waterCorner(c, 1.9, -0.2));
    const leaf = once(c, "leaf", () => leafPlate(c)); stack(props); potLap(props);
    const tUp = 0.5, tGo = 1.1, tStop = 2.1, tGrin = 2.35, tWipe = 2.9;
    const jar = V(wc.userData.jarTop[0], wc.userData.jarTop[1] + 0.02, wc.userData.jarTop[2]);
    const spot = [jar.x - 0.45, 0.5, -0.3];
    const path = [NEAR, [-0.05, 0.5, -0.55], spot];
    const mf = { mouth: "smile", raise: 0.7, lookX: 1 };
    if (lt < tUp) { mili.at(...NEAR); mili.set({ pose: kneel([60, -90, "palm", 1], [20, -150, "palm", -1], { lean: 0.1 }), face: mf, flip: -1, t }); }
    else if (lt < tGo) { mili.at(...NEAR); mili.set({ pose: { legs: "stand", drop: 120 * (1 - ease(tUp, tGo, lt)), armN: [60, -150, "rest", 1], armF: [60, -150, "rest", -1] }, face: mf, flip: 1, t }); }
    else if (lt < tStop) walkPath(c, mili, path, lt, tGo, tStop, { pose: { armN: [60, -90, "palm", 1] }, face: { mouth: "smile", raise: 0.6, lookX: 1, lookY: 0.3 }, t, flip: 1 });
    else {
      mili.at(...spot);
      const over = lt < tGrin ? 1 : 0, wipe = ease(tGrin + 0.2, tWipe, lt), fl = lt < tGrin ? 1 : -1;
      const base = { pose: { legs: "stand", short: 1.2, headY: -30 * wipe }, face: lt < tGrin ? { mouth: "flat", raise: 0.7, lookX: 1, lookY: 0.6 } : { mouth: "grin", raise: 0.8, squint: 0.4, curve: 1, lookX: -1 }, flip: fl, t };
      mili.set(base);
      const W = lt < tGrin ? V(jar.x - 0.02, jar.y + 0.12, jar.z) : headTop(mili, c.camera).lerp(V(jar.x, jar.y + 0.12, jar.z), 1 - wipe);
      setReach(mili, c.camera, base, [["armN", W, lt < tGrin ? "palm" : "palm", 1]]);
      void over;
    }
    // her leaf: empty, in the other hand, until she sets out
    leaf.visible = lt < tGo + 0.6; leaf.userData.setPinches(0);
    if (leaf.visible) { const lh = mili.handPos(c.camera, "F"); leaf.position.set(lh.x, lh.y, lh.z + 0.02); leaf.rotation.set(0.5, 0.2, 0); }
    const laugh = ease(tWipe, tWipe + 0.25, lt), ah = Math.sin(lt * 20) * 0.03 * laugh;
    const ab = { pose: sit(REST_N, [96, -134, "rest", 1], { lean: lerp(0.06, -0.14, laugh) + ah, short: 1.2, headY: -30 * laugh }), face: lt < tWipe ? { mouth: "smile", lid: 0.3, raise: 0.7, lookX: 1 } : { mouth: "laugh", lid: 1, eyeArc: "happy", raise: 1.1, curve: 1 }, flip: 1, t };
    aja.set(ab);
    if (laugh > 0.3) setReach(aja, c.camera, ab, [["armN", headTop(aja, c.camera).lerp(V(-0.85, 1.3, -0.8), 1 - ease(tWipe + 0.2, tWipe + 0.5, lt)), "palm", 1]]);
  }),


  // ---- S607: "tomorrow, when the puja is done, another story, Aja?": sleepy, leaning on his arm; he tucks the books away and puts his arm round her
  S607_1: S("S607_1", L(cam([0.05, 2.1, 3.0], [-0.65, 1.0, -0.55], [-0.2, 1.85, 2.5], [-0.68, 1.05, -0.55], 36, 32), 0.05, 2), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); once(c, "nuts", () => betel(c, props)); lampLow(props, 0.5);
    const tr = props.books.translation, red = props.books.red, pot = props.books.pot;
    pot.position.set(-0.3, BENCH, -1.3); pot.rotation.set(0, 0, 0); pot.children[1].visible = pot.children[2].visible = false;
    const tuck = ease(2.7, 3.45, lt);
    const bp = V(-1.42, lerp(BENCH, FP.floor + 0.02, tuck), lerp(-1.02, -1.3, tuck));
    onBench(tr, bp.x, bp.z, -0.15, bp.y); onBench(red, bp.x, bp.z, 0.1, bp.y + 0.062);
    mili.at(-0.58, 0.5, -0.5);
    const mb = { pose: kneel(REST_N, REST_F, { lean: 0.25, tilt: 0.12 }), face: talk(c, t, { mouth: "smile", lid: 0.75, raise: 0.2, lookX: 1, lookY: 0.2 }), flip: -1, t };
    mili.set(mb);
    const hug = ease(2.9, 3.4, lt), nod = Math.abs(Math.sin(seg(lt, 2.85, 3.3) * Math.PI)) * (lt > 2.85 ? 1 : 0);
    const ab = { pose: sit(REST_N, [96, -134, "rest", 1], { lean: 0.1, headY: -20 * nod }), face: { mouth: "smile", lid: 0.4, raise: 0.6, lookX: 1, lookY: 0.2 }, flip: 1, t };
    aja.set(ab);
    if (hug > 0.02) setReach(aja, c.camera, ab, [["armN", V(-0.66, lerp(0.95, 1.12, hug), -0.45), "palm", 1]]);
  }),

  // ---- S608: the ending image, low over the floor: whole lotus, full mana, still flame, breeze in the paddy; Mili's pasted finger dabs the last footprint
  S608_1: S("S608_1", cam([0.7, 1.0, 2.5], [0.62, 0.7, -0.1], [0.78, 1.08, 2.2], [0.7, 0.7, -0.05], 50, 46), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); lampLow(props, 0.55, true);
    hide(aja); manaFloor(c, props);
    // after S607: the pot back on the bench, both books tucked on the floor under it
    props.books.pot.position.set(-0.3, BENCH, -1.3); props.books.pot.rotation.set(0, 0, 0); props.books.pot.children[1].visible = props.books.pot.children[2].visible = false;
    onBench(props.books.translation, -1.42, -1.3, -0.15, FP.floor + 0.02); onBench(props.books.red, -1.42, -1.3, 0.1, FP.floor + 0.082);
    const trail = once(c, "trail", () => footTrail(c, [[1.95, 0.8], [1.7, 0.72], [1.45, 0.64], [1.2, 0.56], [1.0, 0.5], [0.86, 0.45]], { scale: 1.35 }));
    const dab = ease(0.62, 0.74, u) * (1 - ease(0.78, 0.9, u));
    trail.userData.setToes(ease(0.66, 0.7, u) > 0.5 ? 1 : 0);
    const land = trail.userData.last, W = V(land.x, FP.floor + 0.02, land.z).lerp(V(land.x + 0.3, FP.floor + 0.14, land.z + 0.02), 1 - dab);
    const hand = ease(0.3, 0.6, u);
    mili.at(land.x + 0.62 + 0.4 * (1 - hand), 0.5, land.z - 0.5);
    const mb = { pose: kneel([200, -60, "point", 1], REST_F, { lean: 0.25, short: 1.5 }), face: { mouth: "smile", raise: 0.6, lookX: -1, lookY: 0.8 }, flip: -1, t };
    setReach(mili, c.camera, mb, [["armN", toPlane(mili, c.camera, W), "point", 1]]);
    // the breeze: paddy ears on the mana stir; the flame does not
    const m = props.mana.userData; m.mana.rotation.z = 0.012 * Math.sin(t * 2.2); m.mana.rotation.x = 0.01 * Math.sin(t * 1.7 + 1);
  }),

  // ---- S900: sources card 1 over the veranda by lamp light: the red book with the pressed flower at the left edge, the flame at the right edge, a moth round it (the card covers the middle); slow crane up
  S900_1: S("S900_1", cam([-0.8, 0.9, 0.45], [-0.8, 0.88, -1.0], [-0.8, 1.12, 0.45], [-0.8, 1.02, -1.0], 36, 36), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); manaFloor(c, props, 0.8); lampLow(props, 0.8);   // the lens is at z 0.45: the measure stands on the floor just behind it, beside the lotus's near edge
    hide(aja, mili);
    const fl = once(c, "fl", () => flowerProp(c, 1.6)), mo = once(c, "moth", () => moth(c, 1.6));
    const tr = props.books.translation, red = props.books.red, pot = props.books.pot;
    onBench(tr, -1.55, -1.02, -0.15); onBench(red, -1.55, -1.02, 0.1, BENCH + 0.062);
    pot.position.set(-0.3, BENCH, -1.3); pot.children[1].visible = pot.children[2].visible = false;
    fl.visible = true; fl.position.set(-1.5, BENCH + 0.062 + 0.02, -1.02); fl.userData.face(); fl.rotation.set(-Math.PI / 2 + 0.2, 0, 0.5 + 0.4 * Math.sin(t * 1.6) + 0.15 * Math.sin(t * 4.1));
    fl.position.y += 0.004 * Math.sin(t * 2.4);
    const lm = props.lamps.main; const lp = lm.getWorldPosition ? lm.getWorldPosition(V(0, 0, 0)) : V(FP.lamp.x, FP.stool.top, FP.stool.z);
    mo.userData.at(V(lp.x, lp.y + 0.16, lp.z + 0.12), t, 0.1);
  }),

  // ---- S901: sources card 2: the veranda floor, the lotus and mana, the lamp burning low, stars drifting above the roof (slow crane up)
  S901_1: S("S901_1", cam3([[0.45, 0.72, 3.2], [0.1, 0.62, -0.2], 38], [[0.3, 0.95, 2.9], [0.1, 0.7, -0.3], 40], [[0.5, 0.95, 2.4], [0.3, 0.68, -0.15], 44], 0.55), ({ aja, mili, c, u, lt, t, props }) => {
    rice(c, props); manaFloor(c, props); lampLow(props, 1.0, true); props.lamps.main.scale.setScalar(1.5);   // warm, readable at phone size: full flame, a third bigger
    hide(aja, mili); once(c, "stars", () => driftStars(c));
    once(c, "trail", () => footTrail(c, [[2.45, 0.8], [2.15, 0.7], [1.85, 0.62], [1.55, 0.55], [1.25, 0.5], [0.98, 0.46], [0.86, 0.44]]));
    const pot = props.books.pot; pot.position.set(-0.45, BENCH, -1.35); pot.children[1].visible = pot.children[2].visible = false;
    props.books.translation.position.set(-1.2, BENCH, -1.4); props.books.red.position.set(-1.2, BENCH + 0.062, -1.4);
  }),
};
