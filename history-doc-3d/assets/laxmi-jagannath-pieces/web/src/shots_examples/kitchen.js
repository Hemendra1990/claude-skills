// kitchen: Part 3 (kitchen, King Sveta, Shandilya): S300-S311 and the smashed-pot night S417_2.
// Kitchen shots use set temple_kitchen (sets/temple_kitchen.js); the forecourt shots dress puri_courtyard inside build(c).
import * as THREE from "three";
import { P, F, cam, cam3, talk, keys, lookTo, sitAt, facing, walk, mix, rnd, clamp, lerp, smooth, V, splitShots } from "./lib.js";
import { mesh, box, cyl, flat, gold, pbr, glow } from "../world/kit.js";
import { fire, embers } from "../world/alive.js";
import { LOOKS } from "../cast/looks.js";
import { KX, hearthPos, stackTop, POT_H, potGeo, potMat } from "../sets/temple_kitchen.js";
import { cookCrowd, cookSpot, armLerp, fwdVec, stirArm, STIR_ANG, poleCarriers, woodBoy, steamBurst, riceTop, lidProp, logProp, onHands, potProp, shoulderY, vetalaLook,
  BLUE_DAWN, MORNING, NOON, innerHall, chamber, spill, restPorch, bundleProp, censer, leafPlates, flowerBits, onHand, pigeons, flock, steamPot } from "./kitchen_x.js";

const TAU = Math.PI * 2;
const LORD = { ...LOOKS.nilamadhava, pedestal: undefined };
const WIFE = { ...LOOKS.shandilya_wife, topC: "#C4262E", lowerC: "#2E5FB0", trim: "#E8C86A" };                // red-and-blue saree per the story
const WIFE_V = { ...WIFE, hat: "veil", hatC: "#C4262E" };                                                       // the saree drawn over her hair

  // ---------------------------------------------------------------- S305: Lakshmi, seen only by us, blows on the embers (6.2 s scene split into two cameras by splitShots; the action runs once on scene time)
const S305 = {
  set: "temple_kitchen",
  build(c) {
    const ROW = 2, I = 2, [hx, hz] = hearthPos(ROW, I);
    const crowd = cookCrowd(c, { zNear: -1.5, skip: [[ROW, I], [ROW, 3], [ROW, 4], [ROW, 1], [1, 1], [1, 2], [1, 3]], keepOut: [[0.6, 0.5, 2.2]] });
    const lak = c.actor("lakshmi_cook", { res: 1.3 });
    const big = fire(c.root, [hx - 0.46, 0.08, hz], { radius: 0.42, height: 0.95, tongues: 12, light: 0, smokeH: 5, smokeOpacity: 0.2, seed: 77 });
    const spark = embers(c.root, 70, { at: [hx - 0.46, 0.2, hz], radius: 0.3, height: 3, size: 0.05, seed: 9, k: 0 });
    const cooks = [["cook_old", 3], ["cook_young", 4]].map(([id, i]) => ({ a: c.actor(id, { res: 1.0 }), i }));
    return {
      run(u, lt, t) {
        const lean = smooth(0.34, 0.5, u) - smooth(0.6, 0.72, u), flare = smooth(0.46, 0.56, u), calm = 0.3 + 0.08 * Math.sin(t * 3);
        c.set.fires(lerp(calm, 1, flare)); big.set(lerp(0.4, 1, flare)); spark.material.uniforms.uK.value = flare * (1 - smooth(0.88, 1, u));
        crowd.update(t);
        // Lakshmi kneels at the largest fire, fans it, then bends and blows
        const fan = 0.5 + 0.5 * Math.sin(lt * 5.5), fanning = u < 0.34 ? 1 : 0;
        lak.at(hx - 1.25, 0, hz);
        lak.set({ pose: { ...P.kneel, lean: 0.14 + 0.34 * lean, armN: [140 + 40 * fan * fanning, -150 + 40 * fan * fanning, "open", 1], armF: [60, -170, "fist", -1], farFront: true }, face: { ...F.calm, mouth: lean > 0.5 ? "flat" : "smile" }, flip: facing(c.camera, 1, 0), t });
        cooks.forEach(({ a, i }, k) => {
          const [sx, , sz] = cookSpot(ROW, i, 0.95), w = lt * 4.2 + k * 1.3, look = smooth(0.52, 0.6, u) - smooth(0.8, 0.88, u), toEach = smooth(0.66, 0.72, u) - smooth(0.8, 0.88, u);
          a.at(sx, 0, sz);
          const at = look > 0.3 ? (toEach > 0.3 ? (k ? 1 : -1) : -1) : 1;                       // first at the blaze (toward the aisle), then at each other, then back to the pot
          a.set({ pose: { lean: 0.1 - 0.06 * look, armN: stirArm(w, k ? 150 : 160), armF: [40, -120, "fist", -1], farFront: true }, face: look > 0.3 ? F.surprised : F.calm, flip: facing(c.camera, at, 0), t });
        });
      },
    };
  },
};

export default {
  // ---------------------------------------------------------------- S300 card: the kitchen by firelight
  S300_1: {
    set: "temple_kitchen",
    build(c) {
      const crowd = cookCrowd(c, { zNear: -6, skip: [[1, 3]] });
      const carry = poleCarriers(c, { z: -2.05, x0: -4.2, x1: 3.6 });
      const boy = woodBoy(c, { z: -8.95, x0: 4.8, x1: -4.8 });
      const feeder = c.actor("cook_old", { res: 0.8 }), log = logProp(c, 0.45);
      return {
        cam: cam([0.5, 1.55, 7.6], [0.2, 1.5, -30], [0.3, 1.62, 4.6], [-0.1, 1.5, -30], 36, 38),
        run(u, lt, t) {
          crowd.update(t);
          carry.run(clamp(u * 1.04), t); boy.run(smooth(0.05, 0.95, u), t);
          const [fx, , fz] = cookSpot(1, 3, 1.05), k = 0.5 + 0.5 * Math.sin(lt * 7.5);
          feeder.at(fx, 0, fz);
          feeder.set({ pose: { legs: "kneel", lean: 0.42, armN: [190 + 40 * k, -150, "fist", 1], armF: [60, -150, "fist", -1], farFront: true }, face: F.determined, flip: facing(c.camera, -1, 0), t });
          const h = feeder.handPos(c.camera, "N", new THREE.Vector3());
          log.position.set(h.x - 0.14, h.y, fz + 0.02);
        },
      };
    },
  },

  // ---------------------------------------------------------------- S301: the aisle, lid lifted, a pole of pots, a boy with firewood (2 shots)
  S301_1: {
    set: "temple_kitchen",
    build(c) {
      const ROW = 1, I = 3, [hx, hz] = hearthPos(ROW, I), top = stackTop(ROW, I), pot0 = c.set.potIndex(ROW, I, 2);
      const crowd = cookCrowd(c, { zNear: -4, skip: [[ROW, I]] });
      const carry = poleCarriers(c, { z: -2.05, x0: -3.6, x1: 4.0, pots: 2 });
      const boy = woodBoy(c, { z: -4.35, x0: -4.8, x1: 4.8 });
      const cook = c.actor("cook_young", { res: 0.9 }), lid = lidProp(c), rice = riceTop(c, ROW, I), steam = steamBurst(c, ROW, I, 11);
      const [cx, , cz] = cookSpot(ROW, I, 0.95), lidRest = new THREE.Vector3(hx, top, hz), hp = new THREE.Vector3(), fw = new THREE.Vector3(), toCam = new THREE.Vector3();
      return {
        cam: cam([0.5, 1.4, 3.2], [-0.2, 1.2, -10], [-0.9, 1.4, -0.2], [-3.0, 1.15, -5.5], 34, 30),
        run(u, lt, t) {
          c.set.hideLids([pot0]);
          crowd.update(t);
          carry.run(clamp(u / 0.62), t); boy.run(smooth(0.04, 0.78, u), t);
          // the cook: step to the pot, hand on the lid edge, lift it, then swing it back behind him as the steam bursts
          const reach = smooth(0.18, 0.4, u), lift = smooth(0.42, 0.52, u), swing = smooth(0.54, 0.68, u);
          cook.at(cx, 0, cz);
          const hand = armLerp(armLerp(armLerp([60, -90, "fist", 1], [205, 95, "fist", 1], reach), [190, 215, "fist", 1], lift), [-110, 60, "fist", 1], swing);
          cook.set({ pose: { lean: lerp(0.06, 0.2, reach) - 0.34 * swing, armN: hand, armF: [40, -120, "fist", -1], farFront: true }, face: lift > 0.2 ? F.surprised : F.calm, flip: facing(c.camera, -1, 0), t });
          cook.handPos(c.camera, "N", hp); fwdVec(c, cook, fw);
          toCam.set(c.camera.position.x - cx, 0, c.camera.position.z - cz).normalize();
          const g = u > 0.4 ? smooth(0.4, 0.44, u) : 0;
          lid.position.copy(lidRest).lerp(hp.addScaledVector(fw, lerp(0.17, -0.17, swing)).addScaledVector(toCam, 0.06), g);
          lid.rotation.set(0.9 * lift, 0, 0.2 * lift);
          rice.visible = u > 0.5; steam.set(smooth(0.46, 0.58, u) * (0.75 + 0.25 * Math.sin(lt * 5)));
        },
      };
    },
  },
  S301_2: {
    set: "temple_kitchen",
    build(c) {
      const ROW = 2, I = 3, [hx, hz] = hearthPos(ROW, I);
      const crowd = cookCrowd(c, { zNear: -1, skip: [[ROW, I], [ROW, I - 1], [ROW, I - 2], [ROW, I + 1], [3, I], [3, I - 1], [3, I + 1]], keepOut: [[1.2, -1.8, 2.2]] });
      const old = c.actor("cook_old", { res: 1.0 }), young = c.actor("cook_young", { res: 1.0 });
      const ox = hx - 0.95, yx = hx + 0.5;
      return {
        cam: cam([1.5, 1.36, -1.0], [3.1, 1.25, -5.5], [2.0, 1.36, -2.4], [3.4, 1.25, -5.5], 27),
        run(u, lt, t) {
          crowd.update(t);
          const w = lt * 4.4, ang = 0.3;
          const ready = [95, 150, "hold", 1, "ladle", 0.12], fore = [105, 160, "hold", 1, "ladle", -0.12];
          const a1 = smooth(0.06, 0.26, u), a2 = smooth(0.58, 0.72, u), bow = smooth(0.3, 0.44, u) - smooth(0.5, 0.62, u);
          const low = [140, -40, "hold", 1, "ladle", 0.05];
          const arm = u < 0.58 ? armLerp(armLerp(low, ready, 1), fore, a1) : armLerp(fore, stirArm(w), a2);
          old.at(ox, 0, hz);
          old.set({ pose: { lean: 0.04 + 0.22 * bow + 0.1 * a2, armN: u < 0.06 ? low : arm, armF: [40, -120, "fist", -1], farFront: true }, face: bow > 0.2 ? F.closed : F.calm, flip: facing(c.camera, 1, 0), t });
          // the young cook, across the stack, copies the bow a beat later
          const b = smooth(0.4, 0.52, u) - smooth(0.62, 0.74, u);
          young.at(yx, 0, hz);
          young.set({ pose: { ...P.namaste, lean: 0.04 + 0.26 * b }, face: b > 0.2 ? F.closed : F.calm, flip: facing(c.camera, -1, 0), t });
        },
      };
    },
  },
  ...splitShots("S305", S305, [
    cam([-2.2, 1.7, 3.0], [3.0, 1.1, -6.0], [-0.9, 1.55, 1.6], [3.0, 1.1, -6.4], 48, 42),   // A: the rows of fires wide, Lakshmi small at the largest hearth
    cam([0.5, 1.05, -1.0], [2.65, 0.9, -3.5], [0.9, 1.1, -1.6], [2.8, 0.95, -3.8], 36, 32),     // B: close on Lakshmi at the hearth, the blaze, the cooks behind
  ]),
  // ---------------------------------------------------------------- S417_2: night, every fire out, eight shadowy long-armed spirits smash the kitchen pots in one heap; the brothers sleep
  S417_2: {
    set: "temple_kitchen",
    light: { exposure: 2.15, hemiS: "#7a98e8", hemiI: 2.2, sunI: 1.8, sun: "#a8c0ff", fill: "#90b0ff", fillI: 1.8, tint: "#d4e0ff" },    // moonlit night, brighter than the shared night preset so the shot never goes black
    build(c) {
      const H = c.set.anchors.heap, DOOR = c.set.anchors.doorStore;
      const spirits = Array.from({ length: 8 }, (_, k) => ({ a: c.actor("spirit" + k, { res: 0.7, look: vetalaLook(LOOKS, k) }), pot: potProp(c, 1.0), ang: (((k * 3) % 8) / 8) * TAU + 0.35 }));        // consecutive spirits stand on opposite sides of the heap
      const sacks = [0, 1].map(() => { const m = mesh(new THREE.SphereGeometry(0.22, 12, 9), flat("#8a6a3a", 0.9), 0, 0, 0, c.root); m.scale.set(1, 1.25, 0.9); return m; });
      // the little sleeping room beyond the right doorway: walls, mats, one lamp
      const room = new THREE.Group(); c.add(room); const wallM = flat("#6a5a4a", 0.9), mat = flat("#8a5a2a", 0.9);
      box(3.4, 3.4, 0.3, wallM, 4, 1.7, 12.6, room); box(0.3, 3.4, 3.8, wallM, 2.3, 1.7, 10.8, room); box(0.3, 3.4, 3.8, wallM, 5.7, 1.7, 10.8, room); box(3.4, 0.1, 3.6, flat("#4a3a2a", 0.9), 4, 0.02, 10.8, room); box(3.4, 0.2, 3.8, wallM, 4, 3.4, 10.8, room);
      box(1.1, 0.04, 1.8, mat, 3.3, 0.06, 10.6, room); box(1.1, 0.04, 1.8, mat, 4.7, 0.06, 10.6, room);
      glow(room, 5.0, 0.55, 11.8, 1.3, "#ffb45a", 0.38); const lamp = new THREE.PointLight("#ffa850", 5, 6, 1.6); lamp.position.set(4.8, 1.2, 11.6); room.add(lamp);
      // the store-room beyond the left doorway: dark, sacks and jars
      const store = new THREE.Group(); c.add(store); box(3.4, 3.4, 0.3, wallM, -4, 1.7, 12.6, store); box(0.3, 3.4, 3.8, wallM, -5.7, 1.7, 10.8, store); box(0.3, 3.4, 3.8, wallM, -2.3, 1.7, 10.8, store); box(3.4, 0.1, 3.6, flat("#3a2c20", 0.9), -4, 0.02, 10.8, store); box(3.4, 0.2, 3.8, wallM, -4, 3.4, 10.8, store);
      for (let q = 0; q < 6; q++) { const sm = mesh(new THREE.SphereGeometry(0.34, 10, 8), flat(q % 2 ? "#8a6a3a" : "#a88a58", 0.9), -5.0 + (q % 3) * 0.9, 0.3, 12.0 - Math.floor(q / 3) * 0.1, store); sm.scale.set(1, 0.85, 0.8); }
      for (let q = 0; q < 3; q++) mesh(potGeo(), potMat(), -4.9 + q * 1.0, 0, 10.2, store);
      const jag = c.actor("jag", { res: 1.0, look: LOOKS.jagannath_silk }), bal = c.actor("bal", { res: 1.0, look: LOOKS.balabhadra_silk });
      return {
        cam: cam([0.2, 1.5, -2.5], [0.8, 1.0, 6.0], [1.2, 1.4, 1.6], [0.2, 0.9, 9.5], 48, 44),
        run(u, lt, t) {
          c.set.fires(0); c.set.light("night"); c.set.steam(0); c.set.smashed(smooth(0.12, 0.85, u));
          sacks.forEach((m) => { m.visible = false; });
          spirits.forEach(({ a, pot, ang }, k) => {
            const ts = 0.2 + 0.07 * k, tin = ts - 0.07, td0 = ts + 0.03, td1 = td0 + 0.34;
            const start = [H[0] + 2.7 * Math.cos(ang), H[2] + 2.4 * Math.sin(ang)], hit = [H[0] + 1.25 * Math.cos(ang), H[2] + 1.05 * Math.sin(ang)];
            let x, z, pose, vis = true, carry = null;
            const reg = (A, B, q) => [lerp(A[0], B[0], q), lerp(A[1], B[1], q)];
            if (u < tin) { [x, z] = reg(start, hit, smooth(0, tin, u)); const d = u / Math.max(tin, 1e-3); pose = walk(d * 9 + k, { armN: [200, -60, "fist", 1], armF: [200, -70, "fist", -1], farFront: true, lean: 0.12 }, 0.9); carry = [x, 1.15, z]; }
            else if (u < ts) { [x, z] = hit; const r = smooth(tin, tin + 0.03, u), dn = smooth(ts - 0.025, ts, u); pose = { armN: [-30, 235 * r, "fist", -1], armF: [90, 235 * r, "fist", 1], farFront: true, lean: -0.1 * r + 0.3 * dn }; carry = [x, lerp(1.15, 2.35, r) * (1 - dn) + 0.25 * dn, z]; }
            else if (u < td0) { [x, z] = hit; pose = { armN: [20, -190, "fist", 1], armF: [60, -190, "fist", -1], farFront: true, lean: 0.12 }; }
            else if (u < td1) { [x, z] = reg(hit, [DOOR[0], DOOR[2] - 0.3], smooth(td0, td1, u)); pose = walk((u - td0) * 26 + k, { armN: [-40, -226, "rest", 1], armF: [40, -222, "rest", -1] }, 0.9); }
            else if (k < 2 && u > 0.86) { const q = smooth(0.86, 1.0, u); [x, z] = reg([DOOR[0] + 0.4 * (k ? 1 : -1), DOOR[2] + 0.5], [DOOR[0] + (k ? 1 : -1) * 0.8, DOOR[2] - 3.0], q); pose = walk((u - 0.86) * 24 + k, { armN: [200, -50, "fist", 1], armF: [190, -60, "fist", -1], farFront: true, lean: 0.14 }, 0.9); carry = [x, 1.0, z]; sacks[k].visible = true; sacks[k].position.set(x, 1.05, z + 0.05); }
            else { x = DOOR[0]; z = DOOR[2] + 0.5; pose = {}; vis = false; }
            a.at(x, vis ? 0 : -20, z);
            const dir = u < tin ? facing(c.camera, H[0] - x, H[2] - z) : u > td0 ? facing(c.camera, DOOR[0] - x, DOOR[2] - z) : facing(c.camera, H[0] - x, H[2] - z);
            a.set({ pose, face: { ...F.calm, mouth: "flat" }, flip: k < 2 && u > 0.86 ? facing(c.camera, 0.3, -1) : dir, t });
            pot.visible = !!carry && u < ts; if (carry) pot.position.set(carry[0] + 0.0, carry[1] - 0.2, carry[2] + 0.05);
          });
          // the brothers, fast asleep on their mats; Balabhadra rolls over
          const roll = smooth(0.68, 0.84, u), breathe = 1 + 0.012 * Math.sin(t * 2.4);
          jag.at(3.3, 0.14, 10.6); jag.set({ pose: { armN: [30, -200, "rest", 1], armF: [60, -200, "rest", -1], farFront: true }, face: { ...F.closed, lid: 1 }, flip: 1, t });
          bal.at(4.7, 0.14, 10.5); bal.set({ pose: { armN: [30, -200, "rest", 1], armF: [60, -200, "rest", -1], farFront: true }, face: { ...F.closed, lid: 1, mouth: Math.sin(t * 2.4) > 0 ? "gasp" : "smile" }, flip: roll > 0.5 ? -1 : 1, t });
          for (const [a, side] of [[jag, 1], [bal, -1]]) { a.group.rotation.set(0, 0, side * (Math.PI / 2) * 0.98); a.group.scale.setScalar(breathe); }
        },
      };
    },
  },

  // ================================================================ puri_courtyard: King Sveta at the doorway (S302-S304)
  // ---- S302_1: blue dawn, the procession crosses the paving toward the inner doorway
  S302_1: {
    set: "puri_courtyard", preset: "dawn", light: BLUE_DAWN,
    build(c) {
      innerHall(c);
      const king = c.actor("sveta", { res: 1.0 }), bearer = c.actor("apprentice", { res: 0.9 }), cen = censer(c), hp = new THREE.Vector3();
      const A = poleCarriers(c, { z: -5.0, x0: -12.1, x1: -3.5, ids: ["courtierA", "courtierB"], covered: true }), B = poleCarriers(c, { z: -5.3, x0: -16.4, x1: -7.8, ids: ["folkA", "courtierB"], covered: true });
      const doves = pigeons(c.root, { n: 6, cx: -3.6, cz: -4.4, rx: 1.0, rz: 0.7, sky: [-3, 7, -9], seed: 61 });
      return {
        cam: cam([-9.2, 1.5, 0.4], [-7.0, 1.55, -5.2], [-4.4, 1.5, 0.0], [-0.4, 1.9, -6.4], 30, 32),
        run(u, lt, t) {
          const xk = lerp(-8.6, -0.9, u), dist = xk + 8.6, f = facing(c.camera, 1, 0);
          king.at(xk, 0, -5.1); king.set({ pose: walk((dist / (1.8 * 0.36)) * Math.PI, { armN: [-30, -226, "rest", 1], armF: [40, -222, "rest", -1] }, 0.8), face: F.calm, flip: f, t });
          const xb = xk - 1.9; bearer.at(xb, 0, -5.4);
          bearer.set({ pose: walk(((xb + 10.5) / (1.45 * 0.36)) * Math.PI, { armN: [120, -70, "hold", 1], armF: [20, -150, "fist", -1], farFront: true }, 0.8), face: F.calm, flip: f, t });
          onHand(c, bearer, cen.g, { up: -0.06, fwd: 0.04 }); cen.move(cen.g.position);
          A.run(u, t); B.run(u, t);
          doves.scatter(0.22 * smooth(0.35, 0.55, u));                                 // the pigeons near the path hop aside
        },
      };
    },
  },
  // ---- S302_2: the threshold: foot raised, lowered; the first servant nearly bumps him and steadies his pole
  S302_2: {
    set: "puri_courtyard", preset: "dawn", light: BLUE_DAWN,
    build(c) {
      innerHall(c);
      const king = c.actor("sveta", { res: 1.0 });
      const A = poleCarriers(c, { z: -8.1, x0: 3.6, x1: 1.35, ids: ["courtierA", "courtierB"], covered: true, gap: 1.6 }), B = poleCarriers(c, { z: -7.2, x0: 5.6, x1: 3.4, ids: ["folkA", "courtierB"], covered: true, gap: 1.6 });
      return {
        cam: cam([-4.4, 1.35, -5.2], [0.5, 1.35, -9.0], [-3.7, 1.3, -5.8], [0.7, 1.3, -9.0], 28),
        run(u, lt, t) {
          const lower = smooth(0.2, 0.42, u), downLook = smooth(0.4, 0.55, u), doorLook = smooth(0.62, 0.8, u);
          const foot = walk(1.35 * (1 - lower), { armN: [-30, -226, "rest", 1], armF: [40, -222, "rest", -1], lean: 0.06 * (1 - lower) }, 0.9);
          king.at(0, 0.16, -9.0);
          king.set({ pose: lower >= 1 ? { lean: 0.05 * downLook, headY: -22 * downLook * (1 - doorLook) } : foot, face: downLook < 0.5 ? F.calm : doorLook > 0.5 ? { ...F.worried, lookX: 0.9, lookY: 0 } : { ...F.down }, flip: -1, t });
          const q = smooth(0, 0.5, u);
          A.run(q, t, F.calm, 0.04 - 0.1 * (smooth(0.46, 0.55, u) - smooth(0.58, 0.72, u)));
          B.run(smooth(0.1, 0.62, u), t);
        },
      };
    },
  },
  // ---- S303_1: King Sveta murmurs (lip sync), servant's worried face behind his shoulder
  S303_1: {
    set: "puri_courtyard", preset: "dawn", light: BLUE_DAWN,
    build(c) {
      innerHall(c);
      const king = c.actor("sveta", { res: 1.1 }), serv = c.actor("folkA", { res: 1.0 }), s2 = c.actor("courtierB", { res: 0.9 });
      const A = poleCarriers(c, { z: -7.4, x0: 3.4, x1: 3.4, ids: ["courtierA", "courtierB"], covered: true, gap: 1.6 });
      return {
        cam: cam([-2.1, 1.55, -6.3], [0.2, 1.55, -8.9], [-1.5, 1.55, -6.7], [0.3, 1.55, -8.9], 24),
        run(u, lt, t) {
          const eyes = smooth(0.0, 0.2, u);
          king.at(0, 0.16, -8.9);
          king.set({ pose: { armN: [118, 10, "fist", 1], armF: [20, -150, "fist", -1], farFront: true, headY: -10 }, face: talk(c, t, { ...F.think, lookX: 0.5, lookY: 0.9, raise: 0.2 }), flip: -1, t });
          serv.at(0.95, 0.16, -9.1); serv.set({ pose: { armN: [-40, -200, "fist", 1], armF: [60, -140, "fist", -1], farFront: true }, face: { ...F.worried, lookX: lerp(0.9, 1.4, smooth(0.4, 0.7, u)) }, flip: -1, t });
          s2.at(1.9, 0.16, -8.4); s2.set({ pose: P.namaste, face: F.worried, flip: -1, t });
          A.run(0, t); void eyes;
        },
      };
    },
  },

  // ---- S304_1: through the doorway a gold light opens: the Lord eats from leaf plates, Lakshmi serves him
  S304_1: {
    set: "puri_courtyard", preset: "dawn", light: BLUE_DAWN,
    build(c) {
      innerHall(c, { lit: true }); const room = chamber(c), sp = spill(c);
      const king = c.actor("sveta", { res: 1.0 }), lord = c.actor("lord", { res: 1.4, look: LORD }), lak = c.actor("lakshmi_cook", { res: 1.2 });
      return {
        cam: cam([0.8, 1.7, -4.6], [0, 2.4, -17.5], [0.35, 2.0, -9.6], [0, 2.55, -17.5], 36, 34),
        run(u, lt, t) {
          const open = smooth(0.0, 0.35, u); room.setK(open); sp.set(smooth(0.1, 0.8, u));
          king.at(-0.9, 0.16, -8.4); king.set({ pose: { view: "b", armN: [-30, -226, "rest", 1], armF: [40, -222, "rest", -1] }, face: F.calm, flip: 1, t });
          // the Lord: hand from leaf to mouth and back
          const eat = 0.5 + 0.5 * Math.sin(lt * 2.4);
          sitAt(lord, 0, 2.18, -17.9);
          lord.set({ pose: { legs: "sit", armN: armLerp([205, -150, "palm", 1], [116, 38, "palm", 1], eat), armF: [130, -150, "rest", 1], farFront: true }, face: eat > 0.7 ? { ...F.calm, mouth: "press" } : F.calm, flip: 1, t });
          // Lakshmi: dips the ladle in the bowl, carries it to his leaf and pours, comes back
          const goUp = smooth(0.28, 0.5, u) - smooth(0.7, 0.92, u), x = lerp(-1.6, -0.55, goUp), walking = (u > 0.28 && u < 0.5) || (u > 0.7 && u < 0.92);
          const dip = 0.5 + 0.5 * Math.sin(lt * 6), pour = smooth(0.52, 0.62, u) - smooth(0.66, 0.72, u);
          lak.at(x, 1.8, -16.2);                                            // on the landing floor, 0.3 m in front of the table's front face (z -16.5)
          lak.set({ pose: walking ? walk(lt * 7, { armN: [190, -80, "hold", 1, "ladle", 0.3], armF: [0, -200, "fist", -1] }, 0.7) : { armN: armLerp([190, -120, "hold", 1, "ladle", Math.PI - 0.5 + 0.2 * dip], [210, -60, "hold", 1, "ladle", 0.3 + 1.3 * pour], goUp), armF: [10, -200, "fist", -1] }, face: F.calm, flip: facing(c.camera, goUp > 0.5 ? -1 : 1, 0), t });
        },
      };
    },
  },
  // ---- S304_2: close and low in the light: hem, anklets, the ladle across the frame, a drop on the stone
  S304_2: {
    set: "puri_courtyard", preset: "dawn", light: BLUE_DAWN,
    build(c) {
      innerHall(c, { lit: true }); const room = chamber(c), lak = c.actor("lakshmi_cook", { res: 1.3 });
      const drop = mesh(new THREE.SphereGeometry(0.032, 12, 9), new THREE.MeshBasicMaterial({ color: "#fffbe6" }), 0, 0, 0, c.root, { cast: false }), tip = new THREE.Vector3(), land = new THREE.Vector3();
      const pool = mesh(new THREE.CircleGeometry(1, 28), new THREE.MeshBasicMaterial({ color: "#fff6cc", transparent: true, opacity: 0, depthWrite: false }), 0, 1.812, 0, c.root, { cast: false }); pool.rotation.x = -Math.PI / 2;
      const glint = glow(c.root, 0, 1.86, 0, 0.3, "#ffffff", 0);
      const X = (q) => lerp(-1.3, 0.6, q), LADLE = (lt) => Math.PI - 0.25 + 0.35 * Math.sin(lt * 3.4);
      const posed = (q, lt) => { lak.at(X(q), 1.8, -16.4); lak.set({ pose: walk(lt * 10, { armN: [150, -245, "hold", 1, "ladle", LADLE(lt)], armF: [10, -210, "fist", -1] }, 0.9), face: F.calm, flip: 1, t: lt }); };
      return {
        cam: cam([1.2, 2.0, -14.9], [-0.8, 2.0, -16.4], [0.8, 2.02, -15.2], [-0.3, 1.98, -16.4], 30, 28),
        run(u, lt, t) {
          room.setK(1);
          // where the drop lands: the ladle tip at the moment it reaches the stone (a pure function of the shot time)
          posed(0.59, 0.59 * c.dur); lak.handPos(c.camera, "N", land);
          posed(u, lt); lak.handPos(c.camera, "N", tip); tip.y -= 0.32;
          const fall = clamp((u - 0.45) / 0.14), fy = lerp(tip.y, 1.815, fall * fall), splash = smooth(0.59, 0.68, u);
          drop.visible = u > 0.45 && fall < 1; drop.position.set(lerp(tip.x, land.x, fall), fy, lerp(tip.z, land.z, fall));
          pool.position.set(land.x, 1.812, land.z); pool.scale.setScalar(0.02 + 0.13 * splash); pool.material.opacity = 0.95 * smooth(0.59, 0.64, u);
          glint.position.set(land.x, 1.86, land.z); glint.scale.setScalar(0.22 + 0.06 * Math.sin(lt * 9)); glint.material.opacity = smooth(0.6, 0.66, u) * (0.75 + 0.25 * Math.sin(lt * 7));
        },
      };
    },
  },
  // ---- S304_3: Sveta's face in the gold light; palms to the forehead; he sinks to his knees; the servants kneel, puzzled
  S304_3: {
    set: "puri_courtyard", preset: "dawn", light: BLUE_DAWN, tint: "#ffe3b0",
    build(c) {
      innerHall(c, { lit: true }); const room = chamber(c), sp = spill(c);
      const king = c.actor("sveta", { res: 1.1 }), sv = [["folkA", 1.15, -9.0], ["courtierA", 2.1, -8.4], ["courtierB", 1.6, -7.5]].map(([id, x, z]) => ({ a: c.actor(id, { res: 0.9 }), x, z }));
      return {
        cam: cam([-2.3, 1.45, -5.2], [0.2, 1.35, -8.7], [-1.9, 1.2, -5.9], [0.2, 1.1, -8.7], 28, 30),
        run(u, lt, t) {
          room.setK(1); sp.set(1);
          const palms = smooth(0.25, 0.5, u), sink = smooth(0.58, 0.8, u);
          const hands = armLerp([112, -62, "palm", 1], [215, 125, "palm", 1], palms), handF = armLerp([-8, -64, "palm", -1], [168, 132, "palm", -1], palms);
          king.at(0, 0.16, -8.7);
          const standing = sink < 0.999 ? { drop: 150 * sink, lean: 0.02 + 0.1 * sink, armN: hands, armF: handF, farFront: true, headY: 8 * (1 - sink) } : { legs: "kneel", lean: 0.12, armN: hands, armF: handF, farFront: true };
          king.set({ pose: standing, face: u < 0.2 ? { ...F.awe, shine: true } : { ...F.relief, tear: true, mouth: "awe", lid: 0.2, raise: 1 }, flip: -1, t });
          sv.forEach(({ a, x, z }, i) => {
            const d = 0.62 + i * 0.05, k = smooth(d, d + 0.18, u);
            a.at(x, 0.16, z);
            a.set({ pose: k < 0.999 ? { drop: 140 * k, lean: 0.05 * k, armN: armLerp([-40, -200, "fist", 1], [112, -62, "palm", 1], k), armF: armLerp([60, -140, "fist", -1], [-8, -64, "palm", -1], k), farFront: true } : { ...P.kneel, lean: 0.08 }, face: { ...F.curious, lookX: -0.2 }, flip: -1, t });
          });
        },
      };
    },
  },

  // ================================================================ Shandilya's household arrives (S308) and refuses the leftover prasad (S309-S311)
  // ---- S308_1: blue dawn, the family crosses the paving in single file; he stops, looks up at the tower, joins his palms
  S308_1: {
    set: "puri_courtyard", preset: "dawn", light: BLUE_DAWN,
    build(c) {
      const who = [["shandilya", null, 1.0], ["shandilya_wife", WIFE, 0.9], ["shandilya_son", LOOKS.shandilya_son, 0.9], ["folkA", LOOKS.folkA, 0.9]].map(([id, look, res]) => c.actor(id, { res, look: look || LOOKS[id] }));
      const bundles = [bundleProp(c, "#c4262e"), bundleProp(c, "#e8c25a")], doves = pigeons(c.root, { n: 7, cx: 1.6, cz: -3.4, rx: 1.1, rz: 0.8, sky: [1, 8, -9], seed: 71 });
      const gulls = flock(c.root, { n: 7, at: [0, 11, -6], r: [9, 4], speed: 0.4, size: 0.5, color: "#f4f6fa", seed: 17 });
      void gulls;
      const GAP = 1.45, ZZ = -4.0;
      return {
        cam: cam([-4.6, 1.35, 2.2], [-3.0, 1.45, -4.0], [-2.4, 1.3, 1.6], [-1.0, 1.7, -4.0], 38, 36),
        run(u, lt, t) {
          const faceDir = facing(c.camera, 1, 0);
          who.forEach((a, k) => {
            const lag = 0.03 * k, q = clamp((u - lag) / 0.65), x = lerp(-2.6 - GAP * k, 0.6 - GAP * k, q), moving = q > 0 && q < 1, dist = x + 2.6 + GAP * k;
            const hand = k === 2 ? { armN: [-40, 70, "fist", 1], armF: [20, -200, "fist", -1] } : k === 3 ? P.pot : { armN: [-30, -226, "rest", 1], armF: [40, -222, "rest", -1] };
            a.at(x, 0, ZZ - 0.12 * k);
            let pose = moving ? walk((dist / (a.look.height * 0.36)) * Math.PI + k, { ...hand, farFront: !!hand.farFront }, 0.8) : { ...hand };
            let face = F.calm, flip = faceDir;
            if (k === 0 && q >= 1) { const up = smooth(0.7, 0.84, u); pose = { ...P.namaste, headY: 22 * up, lean: -0.03 * up }; face = up > 0.3 ? { ...F.awe, shine: false } : F.calm; }
            if (k === 1 && q >= 1) { pose = { armN: [112, -62, "palm", 1], armF: [-8, -64, "palm", -1], farFront: true }; face = F.calm; }
            a.set({ pose, face, flip, t });
          });
          onHand(c, who[2], bundles[0], { up: 0.12, fwd: -0.04, toCam: -0.12 }); onHand(c, who[3], bundles[1], { up: 0.04 }); bundles[1].visible = false;
          doves.scatter(smooth(0.7, 0.86, u));
        },
      };
    },
  },
  // ---- S308_2: morning, a slow circle with flowers in joined hands, a bow together toward the tower, Shandilya corrects his son's hands
  S308_2: {
    set: "puri_courtyard", preset: "dawn", light: MORNING,
    build(c) {
      const who = [["shandilya", null], ["shandilya_son", LOOKS.shandilya_son], ["shandilya_wife", WIFE], ["folkA", LOOKS.folkA]].map(([id, look]) => c.actor(id, { res: 1.0, look: look || LOOKS[id] }));
      const fl = who.map(() => flowerBits(c, 3)), CX = 0, CZ = -3.6, RX = 2.9, RZ = 1.6, SLOT = [1.2, 0.0, -1.2, -2.4], SZ = -3.0;
      return {
        cam: cam([-2.9, 4.4, 2.2], [-0.7, 0.6, -3.5], [-1.6, 1.5, 1.6], [-0.2, 1.3, -3.5], 38, 36),   // a crane down from above the ring, so walkers passing in depth never stack on the lens line
        run(u, lt, t) {
          const circ = smooth(0.0, 0.48, u), slot = smooth(0.46, 0.58, u), walking = u < 0.58;
          const bow = smooth(0.62, 0.72, u) - smooth(0.76, 0.84, u), sbow = smooth(0.66, 0.8, u) - smooth(0.82, 0.9, u), fix = smooth(0.86, 0.95, u);
          who.forEach((a, k) => {
            const th = lerp(4.0, 6.4, circ) - 1.1 * k, cx = CX + RX * Math.cos(th), cz = CZ - RZ * Math.sin(th);
            const side = [0, 0.1, 0.55, 1.0][k] * (1 - smooth(0.2, 0.5, u));        // a wide, flat ring and followers spread a little to the leader's screen-left, so no head stacks on another on the lens line; they close up into the row
            const x = lerp(cx, SLOT[k], slot) - 0.91 * side, z = lerp(cz, SZ, slot) - 0.4 * side, tx = Math.sin(th) * RX, tz = Math.cos(th) * RZ, dist = (th - 4.0 + 1.1 * k) * 2.3 + slot * 1.2;
            a.at(x, 0, z);
            const hands = { armN: [112, -62, "palm", 1], armF: [-8, -64, "palm", -1], farFront: true };
            let pose = walking ? walk((dist / (a.look.height * 0.36)) * Math.PI, hands, 0.7) : { ...hands, view: "b", lean: 0.42 * (k === 0 ? sbow : bow) };
            if (!walking && k === 0 && fix > 0) pose = { view: "b", armN: [112, -62, "palm", 1], armF: [150, 10, "point", -1], farFront: true, lean: 0.06 * fix };
            if (!walking && k === 1 && fix > 0) pose = { view: "b", armN: [112 + 24 * fix, -62 + 20 * fix, "palm", 1], armF: [-8 + 12 * fix, -64 + 12 * fix, "palm", -1], farFront: true, lean: 0.02 };
            a.set({ pose, face: bow > 0.4 ? F.closed : F.calm, flip: walking ? facing(c.camera, tx, tz) : 1, t });
            onHand(c, a, fl[k], { up: 0.02, fwd: 0.05 }); fl[k].visible = walking;
          });
        },
      };
    },
  },
  // ---- S309_1: the rest-porch; the attendant lifts the lid, breathes the steam, holds up a leaf plate; Shandilya's flat hand stops him
  S309_1: {
    set: "puri_courtyard", preset: "day", light: NOON, fillI: 1.0,
    build(c) {
      const porch = restPorch(c), Y = 0.35;
      const sh = c.actor("shandilya", { res: 1.2, look: { ...LOOKS.shandilya, seat: 50 } }), att = c.actor("folkA", { res: 1.2, look: LOOKS.folkA }), wife = c.actor("shandilya_wife", { res: 1.0, look: WIFE }), son = c.actor("shandilya_son", { res: 1.0, look: { ...LOOKS.shandilya_son, seat: 46 } });
      const pot = potProp(c, 0.95), lid = lidProp(c), steam = steamPot(c), plates = leafPlates(c, 5), fw = new THREE.Vector3(), hp = new THREE.Vector3();
      pot.position.set(-3.55, Y, -3.85); plates.position.set(-2.6, Y + 0.02, -4.3);
      return {
        cam: cam([-2.9, 1.5, 0.5], [-3.4, 1.05, -4.3], [-3.15, 1.4, -0.2], [-3.4, 1.0, -4.3], 32, 29),
        run(u, lt, t) {
          const reach = smooth(0.1, 0.3, u), lift = smooth(0.32, 0.46, u), up = smooth(0.55, 0.68, u), stop = smooth(0.6, 0.72, u), hungry = smooth(0.35, 0.6, u);
          // Shandilya, back to us, seated straight; his hand comes up flat
          sh.at(-4.0, Y, -2.85);
          sh.set({ pose: { view: "b", legs: "sit", armN: [112, -150, "rest", 1], armF: armLerp([20, -150, "rest", -1], [170, 50, "palm", -1], stop), farFront: true }, face: F.calm, flip: 1, t });
          // the attendant: hand on the lid, lifts it, steam, a leaf plate held up
          att.at(-3.3, Y, -4.35);
          const hand = armLerp(armLerp([100, -170, "fist", 1], [215, -200, "fist", 1], reach), [170, 20, "fist", 1], lift), leaf = armLerp([60, -140, "fist", -1], [150, 70, "hold", -1, "leaf", -0.1], up);
          att.set({ pose: { legs: "kneel", lean: 0.12 * reach - 0.08 * lift, armN: hand, armF: leaf, farFront: true }, face: talk(c, t, lift > 0.5 ? { ...F.happy, lid: 0.7 } : F.happy), flip: 1, t });
          att.handPos(c.camera, "N", hp); fwdVec(c, att, fw);
          lid.position.copy(u > 0.3 ? hp.addScaledVector(fw, 0.17).setY(Math.max(hp.y, Y + 0.38)) : new THREE.Vector3(-3.55, Y + 0.38, -3.85)); lid.rotation.set(0.6 * lift, 0, 0.3 * lift);
          steam.set(smooth(0.34, 0.5, u) * 0.8, -3.55, Y + 0.36, -3.85);
          // wife and son behind the attendant lean in hungrily
          wife.at(-4.35, Y, -4.95); wife.set({ pose: { legs: "kneel", lean: 0.05 + 0.2 * hungry, armN: [112, -62, "palm", 1], armF: [-8, -64, "palm", -1], farFront: true }, face: hungry > 0.3 ? F.happy : F.calm, flip: 1, t });
          son.at(-1.8, Y, -4.9); son.set({ pose: { legs: "sit", lean: 0.05 + 0.22 * hungry, armN: [20, -150, "fist", 1], armF: [60, -140, "fist", -1], farFront: true }, face: hungry > 0.3 ? F.happy : F.calm, flip: -1, t });
          void porch;
        },
      };
    },
  },
  // ---- S310_1: over the attendant's shoulder to Shandilya (lip sync): looks into the pot, away, draws his shawl in; the leaf sinks
  S310_1: {
    set: "puri_courtyard", preset: "day", light: NOON, fillI: 1.0,
    build(c) {
      restPorch(c); const Y = 0.35;
      const sh = c.actor("shandilya", { res: 1.3, look: { ...LOOKS.shandilya, seat: 50 } }), att = c.actor("folkA", { res: 1.1, look: LOOKS.folkA });
      const pot = potProp(c, 0.95), lid = lidProp(c), steam = steamPot(c), leaf = leafPlates(c, 1);
      pot.position.set(-3.15, Y, -3.0); lid.position.set(-2.9, Y + 0.02, -3.15); lid.rotation.set(0.1, 0, 0); steam.set(0.22, -3.15, Y + 0.36, -3.0);
      const hp = new THREE.Vector3(), fw = new THREE.Vector3();
      return {
        cam: cam([-2.6, 1.3, -5.15], [-3.4, 1.0, -2.1], [-2.5, 1.26, -5.0], [-3.4, 1.0, -2.1], 42, 38),
        run(u, lt, t) {
          const look = smooth(0.0, 0.2, u), away = smooth(0.4, 0.55, u), draw = smooth(0.5, 0.7, u), lower = smooth(0.62, 0.95, u);
          sh.at(-3.4, Y, -2.1);
          sh.set({ pose: { legs: "sit", lean: -0.05 * draw, armN: armLerp([112, -150, "rest", 1], [95, -105, "fist", 1], draw), armF: [20, -150, "rest", -1], farFront: true, headY: -14 * look * (1 - away) }, face: talk(c, t, away > 0.5 ? { ...F.firm, lookX: -0.9, lookY: 0 } : { ...F.firm, lookY: 0.9, lid: 0.3 }), flip: -1, t });
          att.at(-3.6, Y, -4.5);
          att.set({ pose: { view: "b", legs: "kneel", armN: armLerp([150, 60, "hold", 1, "leaf", -0.1], [130, -150, "hold", 1, "leaf", -0.1], lower), armF: [20, -150, "fist", -1], farFront: true }, face: F.calm, flip: 1, t });
          att.handPos(c.camera, "N", hp); fwdVec(c, att, fw); leaf.position.copy(hp).addScaledVector(fw, 0.12); leaf.rotation.set(0.6 * (1 - lower), 0, 0);
        },
      };
    },
  },
  // ---- S311_1: the wife close, saree over her hair, whispers (lip sync); Shandilya's stiff shoulder at the frame edge; the son looks from mother to father
  S311_1: {
    set: "puri_courtyard", preset: "day", light: NOON, fillI: 1.0,
    build(c) {
      restPorch(c); const Y = 0.35;
      const wife = c.actor("shandilya_wife", { res: 1.4, look: WIFE_V }), sh = c.actor("shandilya", { res: 1.1, look: { ...LOOKS.shandilya, seat: 50 } }), son = c.actor("shandilya_son", { res: 1.0, look: { ...LOOKS.shandilya_son, seat: 46 } });
      const pot = potProp(c, 0.95); pot.position.set(-3.0, Y, -3.9);
      return {
        cam: cam([-3.3, 1.15, -0.2], [-3.6, 1.3, -3.4], [-3.4, 1.2, -0.9], [-3.7, 1.35, -3.4], 30, 27),
        run(u, lt, t) {
          const lean = smooth(0.0, 0.3, u), tower = smooth(0.45, 0.62, u);
          wife.at(-3.55, Y, -3.4);
          wife.set({ pose: { legs: "kneel", lean: 0.1 + 0.16 * lean, armN: [112, -62, "palm", 1], armF: [-8, -64, "palm", -1], farFront: true }, face: talk(c, t, { ...F.fear, sweat: false, lookX: -0.4, lookY: tower > 0.5 ? -0.85 : 0.2, brow: -0.8 }), flip: -1, t });
          sh.at(-4.55, Y, -3.55); sh.set({ pose: { view: "b", legs: "sit", lean: 0, armN: [20, -150, "rest", 1], armF: [20, -150, "rest", -1], farFront: true }, face: F.firm, flip: 1, t });
          const look = smooth(0.3, 0.5, u) - smooth(0.62, 0.8, u);
          son.at(-2.3, Y, -4.1); son.set({ pose: { legs: "sit", armN: [20, -150, "fist", 1], armF: [60, -140, "fist", -1], farFront: true }, face: { ...F.worried, lookX: look > 0.5 ? 0.9 : -0.9 }, flip: -1, t });
        },
      };
    },
  },
};
