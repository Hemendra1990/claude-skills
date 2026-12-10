// court3: second half of Part 3 on the forecourt (Skanda Purana ch. 37-38): Shandilya refuses the prasad, the family falls ill and goes
// mute, the fever night, the black-and-red vision, the cure, the rule. Shots S312-S322, all on puri_courtyard dressed inside build(c).
import * as THREE from "three";
import { P, F, cam, cam3, talk, keys, facing, mix, walk, splitShots, k as seg } from "./lib.js";
import { mesh, box, cyl, flat, glow, PRESETS } from "../world/kit.js";
import { LOOKS, townsperson } from "../cast/looks.js";
import {
  PO, SPOT, LK, onFloor, restPorch, reedMat, lieDown, atHip, standUp, sitFloor, kneelOn, diya, lidPot, POT_TOP, leafPlate, crowAt, mothAt, streetDog, grainStream, darkSpace, reachHand, brassPot,
  LT, full, blendLight, rnd, clamp, lerp, smooth,
} from "./court3_x.js";

const TOP = PO.top, STEP = PO.stepTop;
const ILL = { mouth: "wobble", brow: -1.0, lid: 0.5, sweat: true, curve: -0.8 };      // pain, eyes half shut
const HURT = { mouth: "grimace", brow: -1.2, lid: 0.45, sweat: true, curve: -0.9, squint: 0.5 };
const RULE = { mouth: "flat", lid: 0.28, brow: 0.15, curve: 0 };                     // level, exact, not angry
const WINCE = { mouth: "grimace", brow: -1.0, lid: 0.7, sweat: true, curve: -0.7 };

// ---------------------------------------------------------------- the vision (S317_2..4): the lion-faced Lord eats between the two stone lions
const FEVER = full("night", LT.fever), VISION = full("night", { ...LT.vision, near: 3, far: 26 }), GREY = full("dawn", LT.greyDawn);
// S317_1: the forecourt behind him falls away into darkness (fog closes in to about 13 m) while a red glow comes nearer
const VOID = full("night", { ...LT.vision, near: 2.5, far: 13 });
// The vision is a black dream-space (the courtyard set is hidden by dark.hide() every frame): a dark glossy floor, rising embers, and the huge
// lion-faced Lord seated at the back, lit by his own mane. Lakshmi sits small at his left (screen-right), Shandilya small at his feet.
const V = { lord: [0.7, 0, -6.6], lak: [1.8, 0, -5.9], sh: [-1.6, 0, -4.7], pots: [[-2.8, 0, -5.5], [-3.3, 0, -5.1], [-2.3, 0, -5.0]] };
const HANDOFF = new THREE.Vector3(1.25, 1.0, -6.0);     // where Lakshmi holds the dish and the Lord's hand takes the food from it (FACTS D3)
function visionStage(c) {
  const dark = darkSpace(c, { x: 0, z: -5, poolR: 7 });
  const lord = c.actor("narasimha", { look: onFloor(LOOKS.narasimha, 50), scale: 2.3, res: 1.5 });
  const lak = c.actor("lakshmi", { look: onFloor(LOOKS.lakshmi, 50), res: 1.1 });
  const sh = c.actor("shandilya", { res: 1.2 });
  const pots = V.pots.map((q) => { const p = lidPot(c, { lid: true }); p.group.position.set(q[0], q[1], q[2]); return p; });
  // the mane: a fire-coloured glow behind the head and a flickering red-gold light that throws moving highlights on the floor, the pots and the grains
  const mane = glow(c.root, V.lord[0], 3.4, V.lord[2] - 0.3, 7, "#ff7a2a", 0.5);
  const fire = new THREE.PointLight("#ff7a3a", 26, 24, 1.4); fire.position.set(V.lord[0], 3.2, V.lord[2] + 1.6); c.add(fire);
  const rice = flat("#fffbea", 0.7), morsel = new THREE.Group(); c.add(morsel);
  for (let i = 0; i < 5; i++) mesh(new THREE.SphereGeometry(0.06, 8, 6), rice, (i - 2) * 0.05, 0.02 * (i % 2), 0.03 * (i % 3), morsel, { cast: false });
  const grains = grainStream(c.root, 34);
  return {
    lord, lak, sh, pots, grains, morsel, dark,
    flicker(t, k = 1) {
      dark.hide(); dark.set(t);
      const f = 1 + 0.16 * Math.sin(t * 9.3) + 0.1 * Math.sin(t * 17.1 + 1) + 0.06 * Math.sin(t * 31);
      fire.intensity = 26 * k * f; fire.position.x = V.lord[0] + 0.6 * Math.sin(t * 2.1); fire.position.y = 3.2 + 0.4 * Math.sin(t * 3.3);
      mane.material.opacity = 0.5 * k * (0.88 + 0.12 * f); mane.scale.setScalar(7 * (0.94 + 0.08 * f));
    },
    // the Lord eats: his hand takes the food from Lakshmi's dish (cycle 0) and carries it to his mouth (cycle 1); flick sends it toward Shandilya
    eating(t, lt, o = {}) {
      const cyc = o.hold ?? (0.5 - 0.5 * Math.cos(Math.max(0, lt - 0.1) * 2.3)), bite = smooth(0.8, 1, cyc);
      kneelOn(lord, V.lord[0], 0, V.lord[2]);
      const fl = clamp(o.flick ?? 0);
      const face = { mouth: "smile", lid: 0.55 + 0.1 * (1 - bite), brow: 0.2, curve: 0.5, blush: true };
      const setL = (arm) => lord.set({ pose: { view: "f", legs: "sit", lean: 0.0, armN: arm, armF: [-30, -120, "rest", -1], farFront: true }, face, flip: 1, t });
      if (!lord.hands) setL([-60, -90, "open", 1]);
      const hb = lord.headBox(c.camera), toC = new THREE.Vector3(c.camera.position.x - lord.position.x, 0, c.camera.position.z - lord.position.z).normalize();
      const mouth = hb.centre.clone(); mouth.y -= 0.5; mouth.addScaledVector(toC, 0.3);
      const tgt = new THREE.Vector3().lerpVectors(HANDOFF, mouth, cyc); tgt.y += 0.12 * Math.sin(Math.PI * cyc);
      if (fl > 0.001) tgt.lerp(new THREE.Vector3(V.sh[0] + 0.1, 1.1, V.sh[2] + 0.2), fl);
      setL(reachHand(lord, c.camera, "N", tgt, [-30, -90, "open", 1], setL, 2));
      const hp = lord.handPos(c.camera, "N"); morsel.position.copy(hp); morsel.position.y += 0.06; morsel.visible = (o.rice ?? 1) > 0;
    },
    serving(t, lt, o = {}) {
      lak.group.visible = !o.hide;      // S317_3 and S317_4 frame only the Lord and Shandilya: she stays out of those shots rather than being cut by the edge
      if (o.hide) return;
      sitFloor(lak, V.lak[0], 0, V.lak[2]);
      const face = { mouth: "smile", lid: 0.3, curve: 0.3, lookX: -0.8 };
      const setK = (arm) => lak.set({ pose: { legs: "sit", lean: 0.06, armN: arm, armF: [60, -130, "rest", -1], farFront: true }, face, flip: -1, t });
      const tgt = HANDOFF.clone(); tgt.y += 0.04 * Math.sin((o.k ?? 0.5) * Math.PI * 2);
      setK(reachHand(lak, c.camera, "N", tgt, [150, -50, "hold", 1, "bowl", 0], setK, 2));
    },
    kneeling(t, lt, pose = {}, face = {}) {
      kneelOn(sh, V.sh[0], 0, V.sh[2]);
      sh.set({ pose: { legs: "kneel", lean: 0.08, armN: [90, -110, "fist", 1], armF: [60, -120, "fist", -1], farFront: true, ...pose }, face: { mouth: "flat", lid: 0.3, curve: -0.3, ...face }, flip: 1, t });
    },
  };
}

// a banana leaf with rice, held between the two hands of a card (placed every frame from handPos, tilted toward the lens)
function heldLeaf(c, { s = 0.7, rice = 1 } = {}) {
  const g = leafPlate(c.root, 0, 0, 0, { rice, s });
  const pa = new THREE.Vector3(), pb = new THREE.Vector3();
  g.userData.hold = (a, { lift = 0, k = 1 } = {}) => {
    a.handPos(c.camera, "N", pa); a.handPos(c.camera, "F", pb);
    g.position.copy(pa).add(pb).multiplyScalar(0.5); g.position.y += 0.02 + lift; g.rotation.x = -0.35; g.visible = k > 0.01;
  };
  return g;
}

// S319 is one acted scene seen from two lenses (splitShots): A over the wife's shoulder (wife right, son left), B from the front of the porch
// (wife left, son right). The action runs once on scene time; every hand goes to a WORLD point (reachHand), so both lenses show the same acting:
// 0.0-0.5 he pinches rice from the leaf, 0.5-1.4 his hand carries it to the son's mouth, the son chews (to 2.4), 2.6-3.4 the leaf turns to the wife,
// 3.4-4.8 she stares, 4.8-5.5 her hand reaches into the leaf, 5.5-6.1 the pinch goes to her mouth.
const S319_POS = { sh: [-6.8, -1.4], son: [-7.65, -0.55], wife: [-5.95, -1.75], att: [-8.5, -0.2] };
const S319 = {
  set: "puri_courtyard", preset: "dawn", light: { ...LT.dawn, tint: "#ffe9cf" },
  build(c) {
    restPorch(c);
    const sh = c.actor("shandilya", { res: 1.3 }), wife = c.actor("shandilya_wife", { look: onFloor(LK.wife, 50), res: 1.3 });
    const son = c.actor("shandilya_son", { look: onFloor(LK.son, 50), res: 1.2 }), att = c.actor("folkA", { look: onFloor(LK.attendant, 50), res: 1.0 });
    const Z = S319_POS, m = c.shot.id.endsWith("_2") ? -1 : 1;
    reedMat(c.root, Z.wife[0] + 0.2, TOP, Z.wife[1] + 0.3, { w: 1.95, d: 0.8 }); reedMat(c.root, Z.son[0] - 0.4, TOP, Z.son[1] - 0.1, { w: 1.95, d: 0.8 }); reedMat(c.root, Z.att[0], TOP, Z.att[1] + 0.2, { w: 1.95, d: 0.8 });
    brassPot(c.root, -5.3, TOP, -2.15, { s: 0.95 });
    const leaf = heldLeaf(c, { s: 0.75, rice: 1 });
    const morsel = new THREE.Group(); c.add(morsel);
    for (let i = 0; i < 4; i++) mesh(new THREE.SphereGeometry(0.03, 8, 6), flat("#fffdf0", 0.6), (i - 1.5) * 0.025, 0.012 * (i % 2), 0.015 * (i % 3), morsel, { cast: false });
    const say = (t, face) => { const l = c.lip("S319", t); return l ? { ...face, vis: l.vis, open: l.open } : face; };
    const toCam = new THREE.Vector3(), P0 = new THREE.Vector3(), P1 = new THREE.Vector3(), HB = new THREE.Vector3();
    return {
      cam: [],
      run(u, lt, t) {
        const cam3_ = c.camera.position;
        const turn = smooth(2.6, 3.4, lt), pick = smooth(0.0, 0.5, lt), carry = smooth(0.5, 1.3, lt), back = smooth(1.6, 2.3, lt), eaten = smooth(0.9, 1.7, lt);
        const stare = smooth(3.4, 3.8, lt), reach = smooth(4.8, 5.5, lt), bite = smooth(5.5, 6.05, lt);
        kneelOn(sh, Z.sh[0], TOP, Z.sh[1]); sitFloor(son, Z.son[0], TOP, Z.son[1]); sitFloor(wife, Z.wife[0], TOP, Z.wife[1]); sitFloor(att, Z.att[0], TOP, Z.att[1]);
        const toCamOf = (a) => toCam.set(cam3_.x - a.position.x, 0, cam3_.z - a.position.z).normalize();
        // the leaf: held in front of his belly, drifting from the son's side to the wife's side as he turns
        toCamOf(sh);
        const leafAt = new THREE.Vector3(Z.sh[0] + lerp(-0.2, 0.42, turn), TOP + 0.5, Z.sh[1]).addScaledVector(toCam, 0.3);
        leaf.position.copy(leafAt); leaf.position.y += 0.04; leaf.rotation.x = -0.35; leaf.visible = true;
        leaf.userData.rice.scale.set(1.2 * (1 - 0.3 * eaten - 0.2 * bite), 0.5, 1 - 0.3 * eaten - 0.2 * bite);
        // his hands: the far hand always holds the leaf; the near hand picks a pinch, takes it to the son's mouth and comes back, then both hold the leaf as it turns
        const shFace = say(t, { mouth: "smile", tear: true, brow: -0.7, lid: 0.35, curve: 0.9 });
        const shSet = (nArm, fArm) => sh.set({ pose: { view: "f", legs: "kneel", armN: nArm, armF: fArm, farFront: true, tilt: 0.08 * Math.sin(lt * 2.5) }, face: shFace, flip: 1, t });
        // the son opens his mouth as the hand comes, chews, smiles
        const open = smooth(0.9, 1.2, lt) * (1 - smooth(1.35, 1.5, lt)), chew = Math.sin(lt * 9) * smooth(1.5, 1.7, lt) * (1 - smooth(2.3, 2.6, lt));
        son.set({ pose: { legs: "sit", lean: 0.1 + 0.08 * open, armN: [60, -140, "fist", 1], armF: [40, -150, "fist", -1], farFront: true }, face: { mouth: open > 0.5 ? "o" : lt > 1.45 && lt < 2.5 ? (chew > 0 ? "smile" : "press") : lt > 2.5 ? "smile" : "flat", lid: 0.45 - 0.2 * open, brow: -0.2, curve: 0.3 + 0.4 * smooth(1.6, 2.0, lt), blush: lt > 1.6 }, flip: m, t });
        // son's mouth in the world
        const hb = son.headBox(c.camera); HB.copy(hb.centre); HB.y -= 0.06; toCamOf(son); HB.addScaledVector(toCam, 0.12);
        const carryK = carry * (1 - back), hold = Math.max(carryK, 0);
        // near-hand target: leaf (pick) -> son's mouth (carry) -> leaf
        mix3(leafAt, HB, hold, P0); P0.y += 0.04 * Math.sin(Math.PI * Math.min(1, carry)) * (1 - back);
        const nT = turn > 0.01 ? leafAt.clone() : P0;
        const farT = leafAt.clone();
        let fArm = reachHand(sh, c.camera, "F", farT, [-60, -70, "palm", -1], (arm) => shSet([60, -70, "palm", 1], arm), 2);
        let nArm = reachHand(sh, c.camera, "N", nT, [60, -70, "palm", 1], (arm) => shSet(arm, fArm), 2);
        shSet(nArm, fArm);
        morsel.visible = carry > 0.15 && hold > 0.02 && lt < 1.55;
        sh.handPos(c.camera, "N", P1); morsel.position.copy(P1); morsel.position.y += 0.03;
        // the wife: stares, then her hand goes into the leaf and the pinch goes to her mouth
        toCamOf(wife);
        if (!wife.hands) wife.set({ pose: { legs: "sit", armN: [40, -130, "fist", 1], armF: [60, -120, "rest", -1], farFront: true }, face: { mouth: "ooh" }, flip: -m, t });
        const wHB = wife.headBox(c.camera).centre.clone(); wHB.y -= 0.06; wHB.addScaledVector(toCam, 0.1);
        const wT = new THREE.Vector3(); mix3(leafAt.clone().add(new THREE.Vector3(0, 0.03, 0)), wHB, bite, wT);
        const wFace = { mouth: bite > 0.6 ? "press" : "ooh", lid: 0.05, wide: true, pupil: 1.2, brow: 0.7 - 0.3 * bite, curve: 0.2, lookX: 0.5 };
        const wSet = (arm) => wife.set({ pose: { legs: "sit", lean: 0.1 + 0.06 * reach, armN: arm, armF: [60, -120, "rest", -1], farFront: true }, face: wFace, flip: -m, t });
        if (reach > 0.001) wSet(reachHand(wife, c.camera, "N", wT, [60, -120, "fist", 1], wSet, 2)); else wSet([40, -130, "fist", 1]);
        att.set({ pose: { legs: "sit", lean: 0.2, armN: [60, -140, "rest", 1], armF: [40, -150, "rest", -1], farFront: true }, face: { mouth: "ooh", lid: 0.2, brow: 0.2, curve: 0.2, lookX: 0.5 }, flip: m, t });
      },
    };
  },
};
const S319_CAMS = [
  cam([-3.6, 1.25, 0.4], [-6.4, 0.95, -1.5], [-3.9, 1.2, 0.15], [-6.4, 0.95, -1.5], 40, 36),       // A: over the wife's shoulder to Shandilya feeding the son
  cam([-6.35, 1.05, -4.6], [-6.4, 1.0, -1.2], [-6.25, 1.0, -4.0], [-6.45, 1.02, -1.2], 38, 33),       // B: low and close from the front: the leaf turns to the wife, she stares, takes a pinch
];

const mix3 = (a, b, k, out) => out.set(lerp(a.x, b.x, k), lerp(a.y, b.y, k), lerp(a.z, b.z, k));

const SHOTS = {
  // ---------------------------------------------------------------- S312: "I have read the scripture. No one in my house will eat this."
  S312_1: {
    set: "puri_courtyard", preset: "day", light: LT.noon,
    build(c) {
      restPorch(c);
      const sh = c.actor("shandilya", { res: 1.2 }), wife = c.actor("shandilya_wife", { look: LK.wife, res: 1.0 }), son = c.actor("shandilya_son", { res: 1.0 });
      const att = c.actor("folkA", { look: onFloor(LK.attendant, 50), res: 1.0 });
      const pot = lidPot(c, { lid: false });
      const cover = new THREE.Group(); c.add(cover);
      mesh(new THREE.LatheGeometry([[0.001, 0.05], [0.1, 0.045], [0.19, 0.02], [0.215, 0]].map(([r, y]) => new THREE.Vector2(r * 0.8, y * 0.8)), 18), new THREE.MeshStandardMaterial({ color: "#c46a3a", roughness: 0.6 }), 0, 0, 0, cover);
      return {
        cam: cam([-6.0, 1.9, -6.5], [-6.5, 0.95, -1.0], [-6.4, 1.75, -5.6], [-6.8, 0.95, -1.0], 41, 38),
        run(u, lt, t) {
          const turn = smooth(3.0, 3.25, lt), up = smooth(1.1, 1.5, lt), put = smooth(2.2, 2.9, lt), lidOn = smooth(1.1, 1.7, lt);
          // pot: open on the floor by the attendant, lid on, then set on the step
          const px = lerp(-7.7, -7.4, put), py = lerp(TOP, STEP, put) + 0.12 * Math.sin(put * Math.PI), pz = lerp(-2.0, PO.stepZ + 0.1, put);
          pot.group.position.set(px, py, pz);
          cover.position.set(lerp(-7.3, px, lidOn), lerp(TOP + 0.02, py + POT_TOP, lidOn) + 0.22 * Math.sin(lidOn * Math.PI), lerp(-1.9, pz, lidOn)); cover.rotation.z = (1 - lidOn) * 0.4;
          sh.at(-6.0, TOP, -2.2);
          sh.set({ pose: mix(P.explain, { armN: [150, -96, "fist", 1], armF: [4, -150, "fist", -1] }, turn), face: talk(c, t, RULE), flip: turn > 0.5 ? -1 : 1, t });
          son.at(-6.95, TOP, -1.0);
          son.set({ pose: { armN: [lerp(220, 20, up), lerp(-70, -222, up), "palm", 1] }, face: up > 0.5 ? F.worried : F.curious, flip: 1, t });
          wife.at(-4.5, TOP, -0.9);
          wife.set({ pose: P.clutch, face: F.worried, flip: 1, t });
          sitFloor(att, -8.35, TOP, -2.1);
          att.set({ pose: { legs: "sit", lean: 0.2 + 0.1 * put, armN: [lerp(150, 200, put), lerp(-110, -150, put), "hold", 1], armF: [60, -150, "rest", 1] }, face: lt < 2.2 ? F.worried : F.down, flip: 1, t });
        },
      };
    },
  },

  // ---------------------------------------------------------------- S313: three days of puja at the porch (a), the fever night (b)
  S313_1: {
    set: "puri_courtyard", preset: "day",
    build(c) {
      restPorch(c);
      const sh = c.actor("shandilya", { res: 1.0 });
      const att = c.actor("folkA", { res: 0.9 });
      const pots = [-7.25, -6.55, -5.85].map((x) => { const p = lidPot(c, { lid: true }); p.group.position.set(x, STEP, PO.stepZ - 0.02); return p; });
      const crow = crowAt(c.root, -4.7, 3.27, -2.82, { s: 1.5, ry: Math.PI * 0.5 });
      const DAWNB = full("dawn", { sun: "#a8bcff", sunI: 2.0, zenith: "#3a56a0", horizon: "#b4c0ec", tint: "#e6eeff", dir: [0.55, 0.3, -0.7], fog: "#b8c4e8", clouds: 0.4 });
      const NOON = full("day", LT.noon), EVE = full("dusk", LT.evening);
      return {
        cam: cam([-1.9, 1.95, -7.2], [-5.0, 1.55, -3.0], [-2.7, 1.85, -6.5], [-5.2, 1.5, -3.1], 50, 46),
        run(u, lt, t) {
          const D = c.dur / 3, day = Math.min(2, Math.floor(lt / D)), q = lt / D - day;
          c.set.preset_override = q < 0.5 ? blendLight(DAWNB, NOON, q / 0.5) : blendLight(NOON, EVE, (q - 0.5) / 0.5);
          pots.forEach((p, i) => { p.group.visible = i <= day; });
          crow.userData.look(t);
          // worship: lift the flowers toward the gate, bow, rise; once per day
          const s = Math.sin(clamp(q / 0.9) * Math.PI);
          sh.at(-5.4, 0, -4.4);
          sh.set({ pose: { lean: 0.05 + 0.2 * s, armN: [lerp(130, 215, s), lerp(-70, 60, s), "hold", 1, "garland", 0], armF: [lerp(70, 160, s), lerp(-72, 40, s), "hold", 1], farFront: true }, face: s > 0.4 ? F.closed : F.calm, flip: -1, t });
          // the attendant stands apart on the porch edge with his hands joined
          att.at(-5.0, TOP, -2.0);
          att.set({ pose: P.namaste, face: F.calm, flip: -1, t });
        },
      };
    },
  },
  S313_2: {
    set: "puri_courtyard", preset: "night", light: LT.fever,
    build(c) {
      restPorch(c, { dim: 0.55 });
      const wife = c.actor("shandilya_wife", { look: LK.wife, res: 1.0 }), son = c.actor("shandilya_son", { res: 1.0 }), att = c.actor("folkA", { res: 1.0 });
      const sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.1 });
      reedMat(c.root, -6.7, TOP, -0.8, { w: 1.95, d: 0.8 }); reedMat(c.root, -5.2, TOP, 0.5, { w: 1.95, d: 0.8 }); reedMat(c.root, -7.7, TOP, 1.4, { w: 1.95, d: 0.8 });
      const lamp = diya(c, -3.9, TOP, -0.2, { s: 0.55, power: 6 });
      const water = lidPot(c, { lid: false }); water.group.position.set(-4.2, TOP, 1.2); water.group.scale.setScalar(0.7);
      return {
        cam: cam([-5.7, 2.5, -5.6], [-6.0, 0.6, 0.2], [-5.9, 2.2, -4.6], [-6.0, 0.65, 0.2], 40, 37),
        run(u, lt, t) {
          const w = lt * 5;
          const f = lieDown(c, wife, -6.9, TOP + 0.022, -0.8, -1);
          wife.set({ pose: { lean: 0.02, armN: [96 + 12 * Math.sin(w), -150, "fist", 1], armF: [128, -156, "fist", -1], farFront: true }, face: ILL, flip: f, t });
          const curl = smooth(1.1, 1.5, lt);
          const f2 = lieDown(c, son, -5.0, TOP + 0.022, 0.5, 1, { legs: curl > 0.5 ? "sit" : "stand" });
          son.set({ pose: curl < 0.5 ? { lean: 0.02, armN: [70, -140, "fist", 1], armF: [100, -150, "fist", -1], farFront: true } : { legs: "sit", lean: 0.1, armN: [150, 20, "fist", 1], armF: [150, -90, "fist", -1], farFront: true }, face: curl < 0.5 ? ILL : HURT, flip: f2, t });
          const rise = Math.sin(clamp((lt - 1.6) / 1.5) * Math.PI);
          atHip(c, att, -7.8, TOP + 0.022 + 0.13 * att.look.height, 1.22, Math.PI / 2);
          att.set({ pose: { lean: 0.02 + 0.45 * rise, headY: 14 * rise, armN: [90 + 70 * rise, -130 + 30 * rise, "fist", 1], armF: [60 + 40 * rise, -140, "fist", -1] }, face: ILL, flip: 1, t });
          const shake = Math.sin(t * 38) * 5, reach = smooth(1.5, 3.0, lt);
          sitFloor(sh, -4.35, TOP, -0.3);
          sh.set({ pose: { legs: "sit", lean: 0.32, armN: [lerp(120, 200, reach) + shake, lerp(-150, -170, reach), "palm", 1], armF: [60, -170, "fist", -1], farFront: true }, face: WINCE, flip: -1, t });
          lamp.set(1);
        },
      };
    },
  },

  // ---------------------------------------------------------------- S314: the son's groan, the father's hand on his forehead
  S314_1: {
    set: "puri_courtyard", preset: "night", light: LT.fever,
    build(c) {
      restPorch(c, { dim: 0.55 });
      const son = c.actor("shandilya_son", { res: 1.3 }), sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.3 });
      reedMat(c.root, -5.2, TOP, 0.5, { w: 1.95, d: 0.8 });
      const lamp = diya(c, -4.0, TOP, -0.15, { s: 0.55, power: 6 });
      return {
        cam: cam([-4.6, 1.35, -2.6], [-5.8, 0.85, 0.5], [-4.95, 1.25, -2.1], [-5.85, 0.88, 0.5], 36, 32),
        run(u, lt, t) {
          const grip = smooth(0.5, 1.0, lt), lay = smooth(1.2, 1.9, lt);
          const f2 = lieDown(c, son, -5.0, TOP + 0.022, 0.5, 1);
          son.set({ pose: { lean: 0.02, armN: [lerp(60, 205, grip), lerp(-150, -20, grip), "fist", 1], armF: [100, -150, "fist", -1], farFront: true }, face: { ...HURT, lid: 0.35 + 0.1 * Math.sin(lt * 9), squint: 0.7 }, flip: f2, t });
          sitFloor(sh, -6.5, TOP, 0.9);
          sh.set({ pose: { legs: "sit", lean: 0.22 + 0.1 * lay, armN: [lerp(120, 170, lay), lerp(-60, -120, lay), lay > 0.5 ? "palm" : "fist", 1], armF: [90, -150, "rest", -1], farFront: true }, face: lay < 0.5 ? { mouth: "flat", brow: 0.6, lid: 0.3, curve: -0.2 } : { mouth: "wobble", brow: -1.2, lid: 0.45, curve: -0.8, sweat: true }, flip: -1, t });
          lamp.set(1);
        },
      };
    },
  },

  // ---------------------------------------------------------------- S315: "What did we do?" then he turns to face the tower and prays
  S315_1: {
    set: "puri_courtyard", preset: "night", light: LT.fever,
    build(c) {
      restPorch(c, { dim: 0.55 });
      const wife = c.actor("shandilya_wife", { look: LK.wife, res: 1.0 }), son = c.actor("shandilya_son", { res: 1.0 }), att = c.actor("folkA", { res: 1.0 });
      const sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.1 });
      reedMat(c.root, -6.7, TOP, -0.8, { w: 1.95, d: 0.8 }); reedMat(c.root, -5.2, TOP, 0.5, { w: 1.95, d: 0.8 }); reedMat(c.root, -7.7, TOP, 1.4, { w: 1.95, d: 0.8 });
      const lamp = diya(c, -3.9, TOP, -0.2, { s: 0.55, power: 6 });
      return {
        cam: cam([-5.3, 1.3, -3.7], [-5.9, 0.8, 0.2], [-5.5, 1.35, -3.3], [-5.9, 0.9, 0.2], 42, 40),
        run(u, lt, t) {
          const f = lieDown(c, wife, -6.9, TOP + 0.022, -0.8, -1);
          wife.set({ pose: { lean: 0.02, armN: [100, -150, "fist", 1], armF: [128, -156, "fist", -1], farFront: true }, face: { ...ILL, lid: 0.7 }, flip: f, t });
          const f2 = lieDown(c, son, -5.0, TOP + 0.022, 0.5, 1);
          son.set({ pose: { lean: 0.02, armN: [70, -140, "fist", 1], armF: [100, -150, "fist", -1], farFront: true }, face: { ...ILL, lid: 0.7 }, flip: f2, t });
          atHip(c, att, -7.8, TOP + 0.022 + 0.13 * att.look.height, 1.22, Math.PI / 2);
          att.set({ pose: { lean: 0.02, armN: [90, -130, "fist", 1], armF: [60, -140, "fist", -1] }, face: { ...ILL, lid: 0.7 }, flip: 1, t });
          // eyes: wife, son, attendant (a long way off, up the porch), then up to the tower, then the open hands
          const look = lt < 0.9 ? { lookX: 0.95, lookY: 0.55 } : lt < 1.7 ? { lookX: 0.5, lookY: 0.7 } : lt < 2.4 ? { lookX: 1.0, lookY: 0.2 } : { lookX: 0.2, lookY: -0.95 };
          const spread = smooth(3.0, 3.6, lt), up = smooth(2.4, 2.9, lt);
          sitFloor(sh, -4.45, TOP, -0.3);
          sh.set({ pose: { legs: "sit", lean: 0.1 - 0.12 * up, headY: 0, armN: [lerp(120, 215, spread) + 3 * Math.sin(t * 38), lerp(-150, -30, spread), spread > 0.3 ? "open" : "fist", 1], armF: [lerp(60, 190, spread), lerp(-170, -60, spread), spread > 0.3 ? "open" : "fist", -1], farFront: true }, face: { mouth: spread > 0.4 ? "ooh" : "wobble", brow: -1.0, lid: 0.35, sweat: true, curve: -0.6, ...look }, flip: 1, t });
          lamp.set(1);
        },
      };
    },
  },
  S315_2: {
    set: "puri_courtyard", preset: "night", light: LT.fever,
    build(c) {
      restPorch(c, { dim: 0.55 });
      const sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.3, scale: 1.2 });
      const pots = [-7.25, -6.55, -5.85].map((x, i) => { const p = lidPot(c, { lid: true }); p.group.position.set(x + 0.9, STEP, PO.stepZ + 0.1 + (i === 1 ? 0.05 : 0)); return p; });
      const lamp = diya(c, -5.2, TOP, -1.7, { s: 0.55, power: 6 });
      const moth = mothAt(c.root, 2.2);
      return {
        cam: cam([-6.2, 0.8, -0.7], [-3.4, 3.0, -12], [-6.1, 0.75, -1.0], [-3.2, 3.5, -12], 66, 62),
        run(u, lt, t) {
          const swing = lt < 0.5 ? 0 : lt < 1.0 ? 1 : 2, tw = smooth(0.2, 1.4, lt);
          lamp.set(1);
          const mp = pots[1].group.position, mu = smooth(1.8, 4.2, lt);
          moth.position.set(mp.x - 0.18 + 0.36 * mu, mp.y + POT_TOP + 0.01 + 0.03 * Math.sin(mu * Math.PI), mp.z + 0.05 * Math.sin(mu * 6)); moth.rotation.y = 0; moth.userData.flap(t);
          sitFloor(sh, -5.8, 0, -4.6);
          const arms = { armN: [lerp(120, 70, tw), lerp(-150, -130, tw), "fist", 1], armF: [lerp(90, 50, tw), lerp(-150, -130, tw), "fist", -1], farFront: true };
          sh.set({ pose: { view: swing === 0 ? "f" : swing === 1 ? "q" : "b", legs: "sit", lean: 0.22 - 0.1 * tw, ...arms }, face: WINCE, flip: swing === 1 ? -1 : 1, t });
        },
      };
    },
  },

  // ---------------------------------------------------------------- S316: the prayer
  S316_1: {
    set: "puri_courtyard", preset: "night", light: LT.fever,
    build(c) {
      restPorch(c, { dim: 0.55 });
      const wife = c.actor("shandilya_wife", { look: onFloor(LK.wife, 50), res: 0.9 });
      const sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.5 });
      reedMat(c.root, -6.2, TOP, 1.0, { w: 1.95, d: 0.8 });
      const lamp = diya(c, -5.5, TOP, -0.5, { s: 0.55, power: 6 });
      return {
        // close from the front: his face fills the upper half, the wife small and soft on her mat behind him
        cam: cam([-6.5, 1.15, -4.3], [-6.8, 1.1, -1.2], [-6.5, 1.1, -3.9], [-6.8, 1.02, -1.2], 33, 30),
        run(u, lt, t) {
          const bow = smooth(2.4, 4.6, lt), join = smooth(4.2, 5.0, lt);
          sitFloor(sh, -6.4, TOP, -1.2);
          sh.set({ pose: { ...P.namaste, legs: "sit", lean: 0.06 + 0.34 * bow, headY: -30 * bow, armN: [112, -62 + 25 * bow, "palm", 1], armF: [-8, -64 + 25 * bow, "palm", -1] }, face: talk(c, t, { mouth: "smile", lid: 1, tear: true, brow: -1.1, curve: -0.6, eyeArc: "soft" }), flip: 1, t });
          sitFloor(wife, -7.6, TOP, 1.0);
          wife.set({ pose: { legs: "sit", lean: 0.08, armN: [lerp(90, 112, join), lerp(-150, -62, join), "palm", 1], armF: [lerp(60, -8, join), lerp(-150, -64, join), "palm", -1], farFront: true }, face: join > 0.5 ? { ...ILL, lid: 0.55 } : { ...ILL, lid: 0.7 }, flip: 1, t });
          lamp.set(1);
        },
      };
    },
  },

  // ---------------------------------------------------------------- S317: pain leaves, the lamp dies, the red glow comes; the vision; the grains; he wakes
  S317_1: {
    set: "puri_courtyard", preset: "night",
    build(c) {
      restPorch(c, { dim: 0.55 });
      const sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.3, scale: 1.2 });
      const pots = [-7.25, -6.55, -5.85].map((x, i) => { const p = lidPot(c, { lid: true }); p.group.position.set(x + 0.9, STEP, PO.stepZ + 0.1 + (i === 1 ? 0.05 : 0)); return p; });
      const lamp = diya(c, -5.2, TOP, -1.7, { s: 0.55, power: 6 });
      const orb = glow(c.root, -1.5, 3.2, -30, 8, "#ff4a1c", 0);
      const red = new THREE.PointLight("#ff4a24", 0, 24, 1.4); c.add(red);
      return {
        cam: cam([-6.2, 0.8, -0.7], [-3.4, 3.0, -12], [-6.1, 0.8, -1.4], [-3.0, 2.6, -12], 66, 58),
        run(u, lt, t) {
          const k = smooth(0.9, 2.6, lt);
          c.set.preset_override = blendLight(FEVER, VOID, k);
          lamp.set(1 - smooth(0.6, 1.6, lt));
          // far red glow that comes nearer
          orb.position.set(lerp(-1.5, -4.5, k), lerp(3.2, 2.0, k), lerp(-30, -10, k * k)); orb.scale.setScalar(lerp(7, 17, k)); orb.material.opacity = 0.75 * smooth(0.9, 1.5, lt);
          red.position.set(-6.2, 1.8, lerp(-14, -4, k)); red.intensity = 14 * k;
          const loose = smooth(0.0, 1.0, lt);
          sitFloor(sh, -5.8, 0, -4.6);
          sh.set({ pose: { view: "b", legs: "sit", lean: 0.12 - 0.1 * loose, armN: [lerp(70, 90, loose), lerp(-110, -150, loose), "fist", 1], armF: [lerp(50, 100, loose), lerp(-110, -150, loose), "fist", -1], farFront: true }, face: WINCE, flip: 1, t });
        },
      };
    },
  },
  S317_2: {
    set: "puri_courtyard", preset: "night", light: { ...VISION },
    build(c) {
      const v = visionStage(c);
      return {
        cam: cam([-0.9, 0.9, -1.0], [0.4, 1.8, -6.6], [-0.9, 1.0, -1.6], [0.3, 1.9, -6.6], 48, 45),
        run(u, lt, t) {
          v.flicker(t); v.eating(t, lt); v.serving(t, lt, { k: 0.5 + 0.5 * Math.sin(lt * 2.3) });
          v.kneeling(t, lt, {}, { mouth: "flat", lid: 0.4, curve: -0.2 });
          v.pots.forEach((p) => p.setGlow(0)); v.grains.set(0, new THREE.Vector3(), () => new THREE.Vector3(), c.camera, { stuck: 0 });
        },
      };
    },
  },
  S317_3: {
    set: "puri_courtyard", preset: "night", light: { ...VISION },
    build(c) {
      const v = visionStage(c);
      return {
        cam: cam([-1.0, 1.0, -1.4], [-1.3, 1.25, -5.6], [-1.3, 1.0, -2.0], [-1.4, 1.45, -5.6], 48, 44),
        run(u, lt, t) {
          v.flicker(t); v.eating(t, lt, { hold: 0.88 }); v.serving(t, lt, { hide: true });
          const dn = smooth(0.9, 1.4, lt), flash = Math.sin(smooth(0.5, 1.8, lt) * Math.PI), mouth = smooth(1.7, 2.1, lt);
          v.kneeling(t, lt, { lean: 0.12 + 0.05 * dn, armN: [lerp(90, 150, mouth) - 30 * dn, lerp(-110, 40, mouth) + 0 * dn, mouth > 0.4 ? "palm" : "open", 1], armF: [lerp(60, 70, dn), lerp(-120, -150, dn), "open", -1] },
            { mouth: mouth > 0.4 ? "o" : "ooh", lid: 0.1, brow: 0.9 * (1 - dn) - 0.6 * dn, wide: true, pupil: 1.3, lookX: lerp(0.8, 0.1, dn), lookY: lerp(-0.7, 0.9, dn), curve: 0.2 });
          v.pots.forEach((p, i) => p.setGlow(flash * (1 - 0.15 * i))); v.grains.set(0, new THREE.Vector3(), () => new THREE.Vector3(), c.camera, { stuck: 0 });
        },
      };
    },
  },
  S317_4: {
    set: "puri_courtyard", preset: "night", light: { ...VISION },
    build(c) {
      const v = visionStage(c);
      return {
        cam: cam([-0.4, 1.2, -1.4], [-0.9, 1.6, -5.5], [-0.7, 1.25, -2.1], [-1.0, 1.6, -5.5], 46, 42),
        run(u, lt, t) {
          v.flicker(t, 1);
          const fl = smooth(0.7, 1.0, lt), back = smooth(2.0, 2.5, lt);     // the hand stays pointed at him while the grains fly
          v.eating(t, lt, { hold: 0.6, flick: fl - 0.7 * back, rice: lt < 1.0 ? 1 : 0 }); v.serving(t, lt, { hide: true });
          const flinch = Math.sin(smooth(1.55, 2.0, lt) * Math.PI) * (lt < 2.3 ? 1 : 0), still = smooth(2.1, 2.5, lt);
          v.kneeling(t, lt, { lean: 0.08 - 0.12 * flinch, headY: -6 * flinch, armN: [90, -110, "fist", 1], armF: [60, -120, "fist", -1] }, { mouth: "flat", lid: 0.1 + 0.7 * flinch + 0.4 * still, brow: 0.5, curve: 0 });
          const from = v.lord.handPos(c.camera, "N"); from.y += 0.03; if (lt < 0.9) from.set(0, -9, 0);
          const head = v.sh.group.position, shW = v.sh.unit;
          v.grains.set(smooth(1.0, 2.1, lt), from, (i) => new THREE.Vector3(head.x + (rnd(i, 21) - 0.5) * 0.5, head.y + [1.42, 1.0, 0.82, 1.14][i % 4] + (rnd(i, 23) - 0.5) * 0.1, head.z + 0.18), c.camera, { arc: 0.3, spread: 0.3, stuck: 1 });
          v.pots.forEach((p) => p.setGlow(0));
        },
      };
    },
  },
  S317_5: {
    set: "puri_courtyard", preset: "dawn",
    build(c) {
      restPorch(c);
      const sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.3 });
      const pots = [-7.25, -6.55, -5.85].map((x) => { const p = lidPot(c, { lid: true }); p.group.position.set(x, STEP, PO.stepZ - 0.02); return p; });
      // the one grain of rice on his fingertip, shown close before it goes on his tongue
      const grain = mesh(new THREE.SphereGeometry(0.03, 10, 8), new THREE.MeshBasicMaterial({ color: "#fffdf0", toneMapped: false }), 0, 0, 0, c.root, { cast: false });
      const gl = glow(c.root, 0, 0, 0, 0.22, "#ffe6a8", 0.8);
      // one continuous track: close on his face at the porch, then the camera follows BEHIND him (offset about 3 m back along his run, always clear of the
      // pillars) so he runs away from the lens toward the Lion Gate; it turns about 11 deg while he runs, far below 40 deg/s
      const runK = (lt) => { const r = smooth(1.45, 2.7, lt); return r * r * (3 - 2 * r); };
      return {
        cam: (u, lt) => {
          const e = runK(lt), q = smooth(1.3, 2.7, lt), a = lerp(0.6, 0.8, q), D = 2.5 - 0.4 * smooth(0, 1.3, lt) + 1.4 * q;
          const x = lerp(-6.4, -2.6, e), z = lerp(-1.9, -5.6, e), ty = lerp(0.95, 1.05, q);
          const tgt = [x, ty, z], pos = [x - Math.sin(a) * D, lerp(1.0, 1.35, q), z + Math.cos(a) * D], f = lerp(36, 40, q);
          return [[0, pos, tgt, f], [1, pos, tgt, f]];
        },
        run(u, lt, t) {
          c.set.preset_override = blendLight(VISION, GREY, smooth(0.1, 1.2, lt));
          const eat = smooth(0.5, 1.0, lt), wake = smooth(1.15, 1.35, lt), run = smooth(1.45, 2.7, lt);
          const e = runK(lt);
          const x = lerp(-6.4, -2.6, e), z = lerp(-1.9, -5.6, e), step = smooth(0.0, 0.12, e), ph = e * 26;
          grain.visible = gl.visible = false;
          if (run < 0.02) {
            sitFloor(sh, -6.4, TOP, -1.9);
            sh.set({ pose: { legs: "sit", lean: 0.12 - 0.08 * wake, armN: [lerp(120, 70, eat), lerp(-60, 90, eat), "fist", 1], armF: [60, -140, "fist", -1], farFront: true }, face: wake < 0.5 ? { mouth: eat > 0.6 ? "flat" : "ooh", lid: 0.6 * (1 - eat) + 0.1, curve: 0, lookY: 0.4 } : { mouth: "o", lid: 0, wide: true, pupil: 1.4, brow: 1.2, curve: 0.2 }, flip: -1, t });
            if (eat < 0.9) { const hp = sh.handPos(c.camera, "N"); grain.position.copy(hp); gl.position.copy(hp); grain.visible = gl.visible = true; }
          } else {
            standUp(sh); sh.at(x, lerp(TOP, 0, smooth(0.0, 0.1, e)), z);
            sh.set({ pose: { ...walk(ph, { lean: 0.22 }, 1.5), view: e > 0.3 ? "b" : "q" }, face: { mouth: "o", lid: 0, wide: true, pupil: 1.2, brow: 1.0, curve: 0.2 }, flip: facing(c.camera, 3.8, -3.7), t });
          }
        },
      };
    },
  },

  // ---------------------------------------------------------------- S319: dawn, he feeds them the prasad from the leaf
  S320_1: {
    set: "puri_courtyard", preset: "day", light: { ...LT.morning },
    build(c) {
      restPorch(c);
      const sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.3 }), wife = c.actor("shandilya_wife", { look: onFloor(LK.wife, 50), res: 1.3 });
      const son = c.actor("shandilya_son", { look: onFloor(LK.son, 50), res: 1.1 }), att = c.actor("folkA", { res: 1.1 });
      reedMat(c.root, -6.2, TOP, 0.3, { w: 1.95, d: 0.8 }); reedMat(c.root, -7.8, TOP, 0.9, { w: 1.95, d: 0.8 }); reedMat(c.root, -4.7, TOP, 1.2, { w: 1.95, d: 0.8 });
      return {
        cam: cam([-5.1, 1.15, -3.2], [-6.5, 0.95, 0.2], [-5.6, 1.15, -2.6], [-6.4, 0.95, 0.2], 40, 36),
        run(u, lt, t) {
          const smile = smooth(1.3, 2.0, lt);
          sitFloor(sh, -5.0, TOP, -1.1);
          sh.set({ pose: { view: "b", legs: "sit", lean: 0.1, armN: [60, -140, "fist", 1], armF: [40, -150, "fist", -1], farFront: true }, face: F.calm, flip: 1, t });
          sitFloor(wife, -6.4, TOP, 0.0);
          const fx = Math.sin(lt * 9) * 0.5 + 0.5, wr = Math.sin(lt * 4.5);
          wife.set({ pose: { view: "f", legs: "sit", armN: [lerp(-60, -90, fx) * (lt < 1.2 ? 1 : 0.6), lerp(-30, -10, fx) + 20 * wr, lt < 1.2 ? (fx > 0.5 ? "open" : "fist") : "open", 1], armF: [-60, -30 + 20 * wr, lt < 1.2 ? (fx > 0.5 ? "fist" : "open") : "open", -1], farFront: true }, face: talk(c, t, { mouth: "smile", lid: 0.1, wide: true, brow: lerp(0.5, 0.2, smile), curve: lerp(-0.2, 0.9, smile), tear: smile > 0.5 }), flip: 1, t });
          sitFloor(son, -7.7, TOP, 1.1);
          son.set({ pose: { legs: "sit", lean: 0.0, armN: [60, -140, "fist", 1], armF: [40, -150, "fist", -1], farFront: true }, face: { mouth: "smile", lid: 0.1, curve: 0.7 }, flip: 1, t });
          // the attendant rises and tests his knees
          const up = smooth(1.2, 2.0, lt), bend = Math.sin(smooth(2.1, 2.8, lt) * Math.PI);
          if (up < 0.5) sitFloor(att, -4.8, TOP, 1.4); else standUp(att).at(-4.8, TOP, 1.4);
          att.set({ pose: up < 0.5 ? { legs: "sit", lean: 0.3 * (1 - up), armN: [60, -140, "fist", 1], farFront: true } : { legs: "stand", drop: 24 * bend, armN: [40, -150, "fist", 1], armF: [60, -150, "fist", -1] }, face: { mouth: "smile", lid: 0.2, curve: 0.5, brow: 0.3 }, flip: 1, t });
        },
      };
    },
  },
  S321_1: {
    set: "puri_courtyard", preset: "day", light: { ...LT.morning },
    build(c) {
      restPorch(c);
      const son = c.actor("shandilya_son", { look: onFloor(LK.son, 50), res: 1.5 }), sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.4 }), wife = c.actor("shandilya_wife", { look: onFloor(LK.wife, 50), res: 1.1 });
      reedMat(c.root, -6.3, TOP, 0.0, { w: 1.95, d: 0.8 });
      const leaf = heldLeaf(c, { s: 0.55, rice: 0 });
      // Shandilya keeps a closed smile while the son's voice plays (a 0.25 s window so the mouth does not flicker between words) and laughs aloud in the gaps
      const sonSpeaks = (t) => [-0.25, -0.1, 0, 0.1, 0.25].some((d) => c.lip("S321", t + d));
      const hand = leafPlate(c.root, 0, 0, 0, { rice: 1, s: 0.3 }); hand.children[0].visible = false;
      return {
        cam: cam([-5.0, 1.05, -3.3], [-6.5, 0.95, 0.0], [-5.3, 1.0, -2.8], [-6.55, 0.95, 0.0], 36, 32),
        run(u, lt, t) {
          const hold = smooth(0.2, 0.6, lt), heapK = smooth(1.4, 2.6, lt), wipe = smooth(0.8, 1.3, lt);
          sitFloor(son, -6.35, TOP, 0.0);
          son.set({ pose: { view: "f", legs: "sit", lean: 0, armN: [lerp(-6, -34, hold), lerp(-120, -78, hold), "palm", 1], armF: [lerp(-6, -34, hold), lerp(-120, -78, hold), "palm", -1], farFront: true }, face: talk(c, t, { mouth: "laugh", lid: 0.1, brow: 0.5, curve: 0.9 }), flip: 1, t });
          leaf.userData.hold(son, { lift: 0.0 }); leaf.userData.rice.scale.set(1.3 * heapK, 0.6 * heapK + 0.001, 1.1 * heapK); leaf.userData.rice.visible = heapK > 0.03;
          // Shandilya, laughing, reaches in from the frame edge with a handful and heaps it on the leaf
          kneelOn(sh, -7.3, TOP, -0.8);
          const give = smooth(1.0, 1.6, lt), back = smooth(2.0, 2.6, lt);
          sh.set({ pose: { legs: "kneel", lean: 0.1, armN: [lerp(40, 190, give) - 90 * back, lerp(-120, -40, give) - 40 * back, "palm", 1], armF: [60, -110, "rest", -1], farFront: true }, face: { mouth: sonSpeaks(t) ? "smile" : "laugh", lid: 0.2, curve: 0.9, tear: true }, flip: -1, t });
          const hp = sh.handPos(c.camera, "N"); hand.position.set(hp.x, hp.y + 0.04, hp.z + 0.02); hand.visible = give > 0.05 && back < 0.5; hand.userData.rice.scale.set(1.2, 0.8, 1);
          sitFloor(wife, -5.0, TOP, 1.0);
          wife.set({ pose: { legs: "sit", lean: 0.04, armN: [lerp(60, 130, wipe), lerp(-140, 60, wipe), "fist", 1], armF: [40, -150, "rest", -1], farFront: true }, face: { mouth: "smile", lid: 0.4, curve: 0.8, tear: true }, flip: -1, t });
        },
      };
    },
  },

  // ---------------------------------------------------------------- S322: the chapter's rule: the same rice eaten by everyone; even a dog's leaf
  S322_1: {
    set: "puri_courtyard", preset: "day", light: { ...LT.noon, sun: "#fff0d4", dir: [0.45, 0.7, -0.5] },
    build(c) {
      restPorch(c);
      const wife = c.actor("shandilya_wife", { look: onFloor(LK.wife, 50), res: 1.1 }), son = c.actor("shandilya_son", { look: onFloor(LK.son, 50), res: 1.1 }), att = c.actor("folkA", { look: onFloor(LK.attendant, 50), res: 1.1 });
      const sh = c.actor("shandilya", { look: onFloor(LK.shandilya, 50), res: 1.1 });
      const X = { wife: -4.7, son: -5.65, att: -6.6, sh: -7.55 };
      for (const k of ["wife", "son", "att"]) reedMat(c.root, X[k] - 0.05, TOP, -0.4, { w: 0.95, d: 0.8 });
      reedMat(c.root, X.sh - 0.05, TOP, -0.4, { w: 0.95, d: 0.8 });
      const pot = lidPot(c, { lid: false }); pot.group.position.set(-8.35, TOP, -0.9);
      const plates = { wife: leafPlate(c.root, X.wife + 0.5, TOP, -0.85, { rice: 1, s: 1.0 }), son: leafPlate(c.root, X.son + 0.5, TOP, -0.85, { rice: 1, s: 1.0 }), att: leafPlate(c.root, X.att + 0.5, TOP, -0.85, { rice: 0, s: 1.0 }), sh: leafPlate(c.root, X.sh + 0.5, TOP, -0.85, { rice: 0, s: 1.0 }) };
      return {
        cam: cam([-6.2, 1.2, -5.2], [-6.2, 0.9, -0.4], [-6.0, 1.1, -4.6], [-6.2, 0.85, -0.4], 44, 40),
        run(u, lt, t) {
          const eat = (a, ph, on) => { const e = 0.5 - 0.5 * Math.cos((t + ph) * 3.6); return { pose: { legs: "sit", lean: 0.12 + 0.1 * e * on, armN: [lerp(80, 48, e * on), lerp(-110, 70, e * on), "fist", 1], armF: [40, -150, "rest", -1], farFront: true }, bite: e }; };
          let e = eat(wife, 0, 1); sitFloor(wife, X.wife, TOP, -0.4); wife.set({ pose: e.pose, face: { mouth: "smile", lid: 0.35, curve: 0.5 }, flip: -1, t });
          e = eat(son, 1.1, 1); sitFloor(son, X.son, TOP, -0.4); son.set({ pose: e.pose, face: { mouth: "smile", lid: 0.35, curve: 0.5 }, flip: -1, t });
          const ladle = smooth(0.0, 0.5, lt) * (1 - smooth(1.4, 1.7, lt)), serve = smooth(0.7, 1.4, lt), sit = smooth(1.9, 2.4, lt), amaze = smooth(1.5, 2.0, lt), eatA = smooth(2.6, 3.0, lt);
          plates.att.userData.rice.visible = serve > 0.02; plates.att.userData.rice.scale.set(1.2 * serve, 0.5 * serve, serve);
          plates.sh.userData.rice.visible = sit > 0.6; plates.sh.userData.rice.scale.set(1.2 * sit, 0.5 * sit, sit);
          sitFloor(att, X.att, TOP, -0.4); e = eat(att, 2.2, eatA);
          att.set({ pose: e.pose, face: amaze > 0.4 && eatA < 0.3 ? { mouth: "ooh", lid: 0.0, wide: true, pupil: 1.2, brow: 0.8, lookX: -0.8, curve: 0.2 } : { mouth: "smile", lid: 0.3, curve: 0.5 }, flip: -1, t });
          if (sit < 0.5) {
            standUp(sh); sh.at(X.sh - 0.2, TOP, -0.9);
            sh.set({ pose: { legs: "stand", lean: 0.12, armN: [lerp(150, 200, serve), lerp(-60, -90, serve), "hold", 1, "ladle", lerp(0.2, -0.2, serve)], armF: [40, -150, "fist", -1] }, face: { mouth: "smile", lid: 0.2, curve: 0.6 }, flip: -1, t });
          } else {
            sitFloor(sh, X.sh, TOP, -0.4); e = eat(sh, 0.4, smooth(2.8, 3.2, lt));
            sh.set({ pose: e.pose, face: { mouth: "smile", lid: 0.3, curve: 0.6 }, flip: -1, t });
          }
        },
      };
    },
  },
  S322_2: {
    set: "puri_courtyard", preset: "day", light: { ...LT.noon, sun: "#fff0d4", dir: [0.45, 0.7, -0.5] },
    build(c) {
      const RICH = ["#8e1f6b", "#1f5aa0", "#a8431f", "#2f7a4a", "#c0392b", "#6a3fa0"], RAG = ["#d8c9a8", "#b9a98a"];
      const lookOf = (i, rich) => onFloor({ ...townsperson(30 + i), top: "bare", sleeve: "none", ...(rich ? { drape: RICH[i % RICH.length], necklace: true } : { drape: null, lowerC: RAG[i % 2], skin: ["#8a5a3a", "#6e4528"][i % 2] }) }, 50);
      // two long rows of seated people, rich and poor alternating. The rows run across the frame (the camera looks along -z): in the near row the ragged man
      // R (index 7) sits right of the silk-shawled man S (index 6); the child (index 15) sits close behind them, between.
      const spots = [];
      for (let r = 0; r < 2; r++) for (let i = 0; i < 9; i++) spots.push({ x: -5.5 + i * 1.3 + (r ? 0.55 : 0), z: -3.0 - r * 1.3, rich: (i + r) % 2 === 0 });
      const IR = 7, IS = 6, IC = 15;
      let MAN = 60; while (townsperson(30 + MAN).lash) MAN++;           // R is a ragged man: first townsperson look that is not a woman
      spots[IS].x = 1.95; spots[IR].x = 2.95; spots[IC].x = 2.45; spots[IC].z = -2.4;     // S and R a body-and-head width apart (1.0 m, the heads are wide); the child 0.6 m in front of them, between, low
      const people = spots.map((p, i) => {
        const a = c.actor("folkA", { look: lookOf(i === IR ? MAN : i, p.rich), res: i === IS || i === IR || i === IC ? 1.0 : 0.7, scale: i === IC ? 0.66 : 1 });
        const pl = i === IR ? null : leafPlate(c.root, p.x - 0.1, 0, p.z + 0.5, { rice: 1, s: 0.95 });   // plates in front (toward the lens)
        if (i === IS) pl.visible = false;     // S eats from the leaf he is handed
        return { a, p, pl, ph: i * 0.9 };
      });
      const L = leafPlate(c.root, 0, 0, 0, { rice: 1, s: 0.8 });          // the leaf of rice that travels from R to S
      const R = people[IR], S = people[IS], C = people[IC];
      const pR = new THREE.Vector3(R.p.x - 0.3, 0.52, R.p.z + 0.3), pS = new THREE.Vector3(S.p.x + 0.1, 0.5, S.p.z + 0.3), hand = new THREE.Vector3(), tgt = new THREE.Vector3();
      return {
        cam: cam([3.0, 1.45, 0.4], [2.45, 0.45, -3.0], [2.45, 1.4, -0.1], [2.45, 0.5, -3.0], 44, 38),
        run(u, lt, t) {
          const give = smooth(0.85, 1.9, lt), eat = smooth(2.1, 2.5, lt);
          people.forEach(({ a, p, ph }, i) => {
            sitFloor(a, p.x, 0, p.z);
            if (i === IR || i === IS || i === IC) return;
            const e = 0.5 - 0.5 * Math.cos((t + ph) * 3.4);
            a.set({ pose: { legs: "sit", lean: 0.1 + 0.1 * e, armN: [lerp(80, 48, e), lerp(-110, 70, e), "fist", 1], armF: [40, -150, "rest", -1], farFront: true }, face: { mouth: "smile", lid: 0.3, curve: 0.5 }, flip: 1, t });
          });
          // the leaf: R holds it, passes it along the row, S takes it and eats
          mix3(pR, pS, give, tgt); tgt.y += 0.14 * Math.sin(Math.PI * give);
          L.position.copy(tgt); L.rotation.x = -0.25; L.visible = true;
          L.userData.rice.scale.set(1.2 * (1 - 0.35 * eat), 0.5, 1 - 0.35 * eat);
          // R: arm out with the leaf, then lap; S: reaches, takes it, eats from it
          const rFace = { mouth: "smile", lid: 0.25, curve: 0.6 }, sFace = { mouth: eat > 0.5 ? "smile" : "o", lid: 0.2, curve: 0.5, brow: 0.3 };
          const rSet = (arm) => R.a.set({ pose: { legs: "sit", lean: 0.1, armN: arm, armF: [40, -150, "rest", -1], farFront: true }, face: rFace, flip: -1, t });
          rSet([60, -90, "palm", 1]);
          if (give < 0.97) rSet(reachHand(R.a, c.camera, "N", tgt, [60, -90, "palm", 1], rSet, 2)); else rSet([lerp(60, 30, smooth(1.9, 2.3, lt)), -150, "rest", 1]);
          const eatC = 0.5 - 0.5 * Math.cos(Math.max(0, lt - 2.1) * 3.2);
          const sSet = (arm) => S.a.set({ pose: { legs: "sit", lean: 0.1 + 0.08 * eatC * eat, armN: arm, armF: [40, -150, "rest", -1], farFront: true }, face: sFace, flip: 1, t });
          sSet([60, -110, "fist", 1]);
          if (lt < 2.05) sSet(reachHand(S.a, c.camera, "N", tgt, [60, -110, "palm", 1], sSet, 2));
          else { sSet([lerp(70, 48, eatC), lerp(-100, 60, eatC), "fist", 1]); L.position.set(S.p.x + 0.1, 0.5, S.p.z + 0.3); }
          // the child leans over their laps and reaches for more
          const reachC = Math.sin(smooth(2.5, 3.8, lt) * Math.PI) * 0.5 + 0.5 * smooth(2.5, 3.2, lt) * (1 - smooth(3.6, 4.1, lt));
          const cSet = (arm) => C.a.set({ pose: { legs: "sit", lean: 0.12 + 0.18 * reachC, armN: arm, armF: [40, -150, "rest", -1], farFront: true }, face: { mouth: reachC > 0.3 ? "o" : "smile", lid: 0.1, curve: 0.5, brow: 0.5 }, flip: 1, t });
          cSet([60, -110, "fist", 1]);
          if (reachC > 0.02) { const ct = L.position.clone(); ct.y += 0.08; const k = clamp(reachC); mix3(new THREE.Vector3(C.p.x + 0.1, 0.35, C.p.z + 0.2), ct, k, hand); cSet(reachHand(C.a, c.camera, "N", hand, [60, -110, "palm", 1], cSet, 2)); }
        },
      };
    },
  },
  S322_3: {
    set: "puri_courtyard", preset: "day", light: { ...LT.noon, sun: "#fff0d4", dir: [0.45, 0.7, -0.5] },
    build(c) {
      const dog = streetDog(c.root, { s: 1.1 });
      const br = c.actor("shandilya", { look: LK.shandilya, res: 1.2 }), on1 = c.actor("folkA", { res: 0.8 }), on2 = c.actor("folkB", { res: 0.8 });
      const leaf = leafPlate(c.root, 0, 0, 0, { rice: 1, s: 0.8 });
      return {
        cam: cam([1.0, 1.0, -5.9], [-0.5, 0.95, -1.5], [0.7, 1.0, -5.6], [-0.7, 0.95, -1.5], 46, 42),
        run(u, lt, t) {
          const trot = smooth(0.0, 1.35, lt), flee = smooth(1.5, 2.4, lt);
          // dog heads toward -x (screen-right), drops the leaf at the Brahmin's feet, then bolts back
          const dx = lt < 1.5 ? lerp(2.9, 1.0, trot) : lerp(1.0, 5.0, flee * flee), dz = -3.2;
          dog.g.position.set(dx, 0, dz); dog.g.rotation.y = lt < 1.5 ? Math.PI : 0;
          dog.pose(lt < 1.5 ? 0.5 : 1.0, t * (lt < 1.5 ? 11 : 20), lt < 1.35, 0);
          const lx = lt < 1.35 ? 0 : -1.15; leaf.visible = lt >= 1.35 && lt < 2.7; leaf.position.set(0.45, 0, -3.25);
                    // the Brahmin bends, takes the leaf in both hands and lifts it to his forehead
          const bend = smooth(1.9, 2.4, lt), lift = smooth(2.8, 3.5, lt);
          br.at(-0.2, 0, -3.1);
          br.set({ pose: { lean: 0.5 * bend * (1 - lift), armN: [lerp(40, 120, bend) , lerp(-120, -170, bend) + 220 * lift, "palm", 1], armF: [lerp(20, 90, bend), lerp(-120, -165, bend) + 220 * lift, "palm", -1], farFront: true }, face: lift > 0.5 ? F.closed : bend > 0.1 ? { mouth: "flat", lid: 0.35 } : { mouth: "flat", lid: 0.3, brow: 0.5, curve: -0.2 }, flip: 1, t });
          if (bend > 0.3) { const hp = br.handPos(c.camera, "N"); leaf.position.set(hp.x, hp.y + 0.05, hp.z); leaf.visible = lt < 4.4; }
          const nod = 0.5 + 0.5 * Math.sin(smooth(3.4, 4.0, lt) * Math.PI * 2);
          on1.at(-1.7, 0, -3.0); on1.set({ pose: { headY: -8 * nod, armN: [-46, -232, "rest", 1] }, face: F.calm, flip: 1, t });
          on2.at(-2.35, 0, -3.2); on2.set({ pose: { headY: -8 * nod }, face: F.calm, flip: 1, t });
        },
      };
    },
  },
};

Object.assign(SHOTS, splitShots("S319", S319, S319_CAMS));
export default SHOTS;
