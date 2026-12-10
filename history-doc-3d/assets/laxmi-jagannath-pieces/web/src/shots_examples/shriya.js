// Shriya's yard (S400-S405) and the road shots of the poem (S406-S417).
// Deities of the poem (Jagannath, Balabhadra, the old woman) keep closed mouths and never call talk(); only Shriya speaks (S403).
import * as THREE from "three";
import { P, F, cam, cam3, talk, walk, mix, facing, lookTo, splitShots, k as seg, V, clamp, lerp, smooth, rnd } from "./lib.js";
import { LOOKS, townsperson } from "../cast/looks.js";
import { cow } from "../world/alive.js";
import { LK, reedMat, speechSegs, sitG, kneelG, forest, deer, ploughBanner, riderHorse, sandals, fan, clayBowl, leafPlate, skyline, graze, house, mixPreset, PRESETS, cowYard, crackedGround, doorFront, limeHouse, leafCrown, heldUmbrella, addFlowers } from "./shriya_x.js";
import { Inst, flat, pbr, box } from "../world/kit.js";
import { TRAIL, LOTUS } from "../sets/shriya_house.js";

// ------------------------------------------------------------------ shared pieces of the yard
const KS = [-0.95, 0.1, 0.42];                                      // where Shriya kneels, left of the lotus, facing it
const yard = (c, t, o = {}) => {                                   // light state, lotus, mist and flame of the set: a pure function of time
  const s = c.set, { lotus = 1, wash = 1, mist = 0.55, gold = 0, light = ["mist", 1, "mist"], glow = 1 } = o;
  s.chita(lotus, wash); s.mist(mist); s.gold(gold); s.glow(glow); s.light(...light);
  s.flame.rotation.z = 0.3 * Math.sin(t * 1.9) + 0.14 + (o.lean ?? 0);
};
// a walking line: returns point and heading at fraction q of its length
const route = (pts) => {
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const tot = L[L.length - 1];
  return (q) => {
    const d = clamp(q) * tot; let i = 1; while (i < pts.length - 1 && d > L[i]) i++;
    const a = pts[i - 1], b = pts[i], f = (d - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]);
    return { x: lerp(a[0], b[0], f), z: lerp(a[1], b[1], f), dx: b[0] - a[0], dz: b[1] - a[1], dist: d, total: tot };
  };
};
const SHRIYA = (c, o = {}) => c.actor("shriya", { res: 1.15, ...o });
const OLDW = (c) => c.actor("lakshmi_oldwoman", { res: 1.15, look: LK.oldWoman });
const STICK = [168, -152, "hold", 1, "stick", 0.08];
const OLD_WALK = route([[5.4, 2.12], ...TRAIL.slice(3).map(([x, z]) => [x, z]), [LOTUS[0], LOTUS[1]]]);

// Shriya's poses: kneeling forward to paint, sitting back on her heels, hand to her mouth
const KNEEL_PAINT = { ...P.kneel, lean: 0.5, armN: [208, -332, "open", 1], armF: [60, -300, "open", -1], farFront: true };
const HEELS = { ...P.kneel, lean: -0.02, armN: [116, -122, "palm", 1], armF: [22, -122, "palm", -1], farFront: true };
const MOUTH = { ...P.kneel, lean: 0, armN: [66, 74, "open", 1], armF: [20, -124, "palm", -1], farFront: true };
const WASH = (u) => ({ legs: "stand", drop: 230, lean: 0.7, farFront: true, armN: [180 + 90 * Math.abs(Math.sin(u * 9.6)), -214 + 10 * Math.sin(u * 19.2), "open", 1], armF: [58, -200, "open", -1] });


// ------------------------------------------------------------------ S403: the wishes (one scene, two cameras; the action runs on scene time)
const FINGERS = [null, "point", "two", "open", "palm", "palm"];
const bump = (x, d) => (x < 0 || x > d ? 0 : Math.sin((x / d) * Math.PI));
const S403 = {
  set: "shriya_house", preset: "dawn",
  build(c) {
    const sh = SHRIYA(c), ow = OLDW(c), L0 = c.item.t0, T = c.dur;
    reedMat(c, KS[0] - 0.05, 0.1, KS[2] + 0.05, { w: 1.0, d: 0.78 });
    // the five wishes start where the spoken phrases start (read from the lip track), else evenly through the line
    const segs = speechSegs(c, c.shot.line, L0, L0 + T).map(([a, b]) => [a - L0, b - L0]);
    const W = segs.length >= 5 ? [segs[1][0] + 0.05, (segs[1][0] + segs[1][1]) / 2 + 0.12, segs[2][0], segs[3][0], segs[4][0]] : [0.2, 0.2 + T * 0.18, 0.2 + T * 0.38, 0.2 + T * 0.58, 0.2 + T * 0.78];
    return {
      run(u, lt, t) {
        const L = t - L0;
        yard(c, t, { gold: 0.8, light: ["gold", 0.85, "mist"], mist: 0.45 });
        kneelG(sh, KS[0], KS[2]);
        const n = W.filter((w) => L >= w).length, last = W[4];
        const hit = n ? bump(L - W[n - 1], 0.34) : 0;
        const done = smooth(last + 0.75, last + 1.5, L);
        const count = { ...P.kneel, lean: 0.06 + 0.04 * hit, farFront: true,
          armN: [150 + 12 * hit, 6 + 22 * hit, FINGERS[n] ?? "open", 1], armF: n >= 5 ? [92, 22 + 18 * hit, "palm", -1] : [22, -124, "palm", -1] };
        const pray = { ...P.kneel, lean: 0.44, farFront: true, armN: [120, -150, "palm", 1], armF: [28, -150, "palm", -1] };
        const raised = n >= 5 ? count : count;
        const face = L < last ? { ...F.happy, raise: 0.8, lookX: 0.5 } : { mouth: "plead", brow: -0.9, raise: 0.7, wide: true, pupil: 1.2, lookX: 0.5, curve: 0.2 };
        sh.set({ pose: mix(raised, pray, done), face: talk(c, t, done > 0.5 ? { mouth: "flat", lookY: 0.9, lid: 0.5 } : face), flip: 1, t });
        // the old woman nods at each wish; after the last she smiles and slowly shakes her head once
        let nod = 0; for (let i = 0; i < 4; i++) nod += bump(L - W[i] - 0.2, 0.36);
        const sk = bump(L - last - 0.55, 0.9);
        ow.at(LOTUS[0], 0.1, LOTUS[1] - 0.05);
        ow.set({ pose: { armN: STICK, headY: -15 * nod, headX: 15 * Math.sin(sk * Math.PI * 2) * sk, tilt: 0.1 * Math.sin(sk * Math.PI * 2) }, face: { mouth: "smile", lid: 0.3, lookX: -0.8 }, flip: -1, t });
      },
    };
  },
};

// ---- S404: the gifts; the old woman leaves
const COWS = [[5.0, 0.4, -1.57, "#efe7da", null], [6.1, -0.3, -1.8, "#b9743a", "#f1e9da"], [3.7, -0.9, -1.4, "#d9c4a0", null], [2.9, 3.0, -1.2, "#5a3c2c", null], [7.9, 1.2, -1.57, "#f1e9da", "#c7864a"], [4.3, 4.2, -1.5, "#d9c4a0", "#8a5a30"]];
const LEAVE = route([[4.8, 2.12], [6.55, 2.25], [7.9, 2.3]]);
const S404 = {
  set: "shriya_house", preset: "dawn",
  build(c) {
    const sh = SHRIYA(c, { look: LK.shriyaGold }), ow = OLDW(c), baby = c.actor("baby", { res: 1.0, look: { ...LK.baby, height: 0.72 } });
    reedMat(c, KS[0] - 0.05, 0.1, KS[2] + 0.05, { w: 1.0, d: 0.78 });
    COWS.forEach(([x, z, ry, col, patch], i) => cow(c.root, x, 0.1, z, ry, { color: col, patch, seed: i + 3 }));
    return {
      cam: cam3([[-1.3, 1.0, 3.3], [-0.45, 0.6, 0.5], 34], [[-3.0, 1.3, 6.2], [1.5, 0.8, 1.3], 44], [[-2.2, 1.3, 6.4], [1.2, 0.85, 1.6], 48], 0.36),
      run(u, lt, t) {
        const out = smooth(0.55, 0.98, u);
        yard(c, t, { gold: 1 - 0.55 * out, light: ["gold", 1 - 0.8 * out, "mist"], mist: 0.5 + 0.5 * out });
        // Shriya sits on her mat, the gold bangle on the raised wrist, the baby across her lap
        kneelG(sh, KS[0], KS[2]);
        const look = u < 0.2 ? { lookX: 0.9, lookY: 0.2 } : u < 0.36 ? { lookX: 0.2, lookY: 0.9 } : { lookX: 1.0, lookY: 0.0 };
        sh.set({ pose: { ...P.kneel, lean: 0.05, armN: mixArm([176, 36 - 60 * smooth(0.18, 0.3, u), "open", 1], [116, -122, "palm", 1], smooth(0.36, 0.5, u)), armF: [22, -122, "palm", -1], farFront: true }, face: { ...F.awe, ...look, curve: 0.6 }, flip: 1, t });
        baby.at(KS[0] + 0.3, 0.1 + 0.3, KS[2] + 0.12); baby.card.rotation.z = 1.5;
        baby.set({ pose: { armN: [60, 120, "open", 1], armF: [-40, 110, "open", -1] }, face: { ...F.laugh }, flip: 1, t });
        if (baby.shadow) baby.shadow.visible = false;
        // the old woman walks out through the gate, looks back once and is gone into the mist
        const pause = smooth(0.42, 0.5, u) * (1 - smooth(0.6, 0.66, u)), q = u < 0.42 ? u / 0.42 * 0.55 : u < 0.62 ? 0.55 : 0.55 + (u - 0.62) / 0.38 * 0.45;
        const r = LEAVE(q), moving = !(u > 0.42 && u < 0.62);
        ow.at(r.x, 0.1, r.z);
        ow.set({ pose: moving ? walk((r.dist / (1.45 * 0.36)) * Math.PI, { armN: STICK }, 0.75) : { armN: STICK }, face: { mouth: "smile", lid: 0.3, lookX: pause ? -0.8 : 0.5 }, flip: moving ? facing(c.camera, r.dx, r.dz) : -1, t });
        ow.mat.opacity = 1 - 0.68 * smooth(0.72, 0.97, u); ow.group.visible = u < 0.985;
      },
    };
  },
};

// ---- S405: the poet sings on the veranda to the whole village (reconstruction)
const SEATS = { women: [[-1.55, -1.45, 5], [-2.3, -1.1, 8], [-1.9, -0.4, 21], [0.75, -1.5, 12], [1.45, -1.15, 17], [1.1, -0.5, 25]], men: [[-3.5, -0.8, 3], [-3.0, -0.1, 6], [-4.1, -0.3, 10], [2.9, -0.9, 14], [3.5, -0.2, 18], [4.1, -0.7, 22]] };
const S405 = {
  set: "shriya_house", preset: "dawn",
  build(c) {
    const poet = c.actor("poet", { res: 1.15 }), child = c.actor("shandilya_son", { res: 1.0 }), crone = c.actor("crone", { res: 1.0 });
    const ring = (arr, test) => arr.map(([x, z, i], n) => { let k = i; while (!test(townsperson(k))) k += 1; return [x, z, c.actor("poet", { res: 0.85, look: townsperson(k), phase: n * 1.9 })]; });
    const women = ring(SEATS.women, (l) => l.top === "saree"), men = ring(SEATS.men, (l) => l.top !== "saree");
    reedMat(c, -0.4, 0.5, -2.7, { w: 1.5, d: 1.0 });
    const at = V(-0.4, 0.6, -2.7);
    return {
      cam: cam([1.0, 2.1, 4.9], [-0.4, 0.95, -1.6], [0.5, 1.9, 4.2], [-0.4, 1.0, -1.6], 38),
      run(u, lt, t) {
        yard(c, t, { lotus: 0, mist: 0.75 - 0.6 * u, light: ["morning", smooth(0.05, 1, u), "mist"], glow: 0.15 });
        // poet: sits on the veranda mat, palm leaves in the near hand, the other hand keeping time on his knee
        const beat = Math.max(0, Math.sin(t * 2 * Math.PI * 1.7)), vis = ["A", "O", "E", "U", "A", "M"][Math.floor(t * 6) % 6], open = 0.25 + 0.55 * Math.abs(Math.sin(t * 7.3));
        poet.at(-0.4, 0.5 - poet.look.legL * 0.62 * poet.unit + 0.02, -2.7); if (poet.shadow) poet.shadow.visible = false;
        poet.set({ pose: { legs: "sit", armN: [150, -64, "hold", 1, "leaf", -0.1], armF: [104, -128 + 16 * beat, "palm", 1], farFront: true, tilt: 0.04 * Math.sin(t * 1.7 * 3.1416) }, face: { mouth: "smile", vis, open, raise: 0.4 }, flip: 1, t });
        // villagers: women sit in front, men stand behind; all look at the poet
        women.forEach(([x, z, a], i) => {
          kneelG(a, x, z); a.set({ pose: { ...P.kneel, lean: 0, armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1], farFront: true, tilt: 0.02 * Math.sin(t * 1.2 + i) }, face: F.calm, flip: lookTo(c, a, at), t });
        });
        men.forEach(([x, z, a], i) => { a.at(x, 0.1, z); a.set({ pose: { armN: [-46, -232, "rest", 1] }, face: i % 2 ? F.calm : F.awe, flip: lookTo(c, a, at), t }); });
        // the child in front claps out of time; an old woman wipes her eyes
        kneelG(child, -0.95, -0.95); const cl = Math.abs(Math.sin(t * 5.1 + 0.8));
        child.set({ pose: { ...P.kneel, lean: 0, armN: [96 + 34 * cl, -60 + 10 * cl, "palm", 1], armF: [60 + 30 * cl, -60, "palm", -1], farFront: true }, face: cl > 0.5 ? F.happy : F.laugh, flip: lookTo(c, child, at), t });
        kneelG(crone, 2.15, -1.35); const wipe = smooth(0.25, 0.4, u) * (1 - smooth(0.7, 0.85, u));
        crone.set({ pose: { ...P.kneel, armN: mixArm([120, -150, "rest", 1], [88, 74 + 8 * Math.sin(t * 6), "open", 1], wipe), armF: [130, -140, "rest", 1], farFront: true }, face: wipe > 0.5 ? F.relief : F.calm, flip: lookTo(c, crone, at), t });
      },
    };
  },
};
const mixArm = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), k > 0.5 ? b[2] : a[2], 1];


// ------------------------------------------------------------------ the poem's road (road_march), brothers as princes: closed mouths, no talk()
const ZC = -96;                                                    // the forest road lies around this z
const easeOut = (q) => 1 - (1 - clamp(q)) * (1 - clamp(q));
const BAL_FACE = { calm: { mouth: "press", brow: 0.3, lid: 0.3 }, shut: { mouth: "press", lid: 1, brow: 0.2, eyeArc: "soft" }, anger: { mouth: "press", brow: 1.4, wide: true, lid: 0.2, slant: 0.85, pupil: 0.55, flush: true, curve: -0.7 } };
const JAG_FACE = { calm: { mouth: "smile", raise: 0.3 }, worried: { mouth: "flat", brow: -1.1, raise: 0.7, wide: true, pupil: 0.9, curve: -0.5 }, hope: { mouth: "smile", brow: -1.1, raise: 0.8, wide: true, pupil: 1.3, shine: true, curve: 0.3 } };
const BOW_F = [130, -40, "hold", 1, "bow", 0.15];
const dirFlip = (c, dx, dz) => facing(c.camera, dx, dz);

const S406_1 = {
  set: "road_march", preset: "day",
  build(c) {
    forest(c, ZC);
    const bal = c.actor("balabhadra_prince", { res: 0.95, look: LOOKS.balabhadra_prince }), jag = c.actor("jagannath_prince", { res: 0.95 });
    const hb = riderHorse(c, bal, "white"), hj = riderHorse(c, jag, "black"), dr = deer(c), bn = ploughBanner(c, 3.1);
    hb.group.add(bn); bn.position.set(0.2, 0.0, -1.6); bn.rotation.y = Math.PI / 2;
    const jagPath = new THREE.CatmullRomCurve3([V(-3.9, 0, ZC - 0.9), V(0.4, 0, ZC - 1.1), V(2.2, 0, ZC - 0.7), V(2.3, 0, ZC + 0.4), V(1.5, 0, ZC + 1.0), V(0.8, 0, ZC + 0.7)], false, "centripetal");
    return {
      cam: cam([-5.2, 1.5, ZC + 8.0], [-3.0, 1.3, ZC], [-2.4, 1.5, ZC + 7.6], [-0.2, 1.3, ZC], 38),
      run(u, lt, t) {
        // deer bounds away to the right and into the trees
        const du = clamp(u / 0.5), dx = lerp(1.0, 10.5, du), dz = ZC - 1.6 - Math.sin(du * 2.1) * 0.9;
        dr.position.set(dx, 0, dz); dr.rotation.y = -0.1; dr.userData.pose(t * 11.5, u < 0.55 ? 1 : 0); dr.visible = u < 0.55;
        // Balabhadra: trots in, reins in hard, shuts his eyes, opens them in anger, the horse rears
        const stop = 0.38, bx = lerp(-5.2, -0.8, easeOut(u / stop)), moving = u < stop - 0.03;
        const rear = smooth(0.6, 0.72, u) * (1 - smooth(0.86, 0.97, u)) * 0.9;
        hb.place(bx, 0, ZC, 1, 0, t, moving ? "trot" : "idle", rear);
        const face = u < stop ? BAL_FACE.calm : u < 0.56 ? BAL_FACE.shut : BAL_FACE.anger;
        const pull = smooth(stop - 0.04, stop + 0.03, u), up = rear / 0.9;
        hb.ride({ armN: [lerp(186, 150, pull) + 30 * up, lerp(-108, -80, pull) + 70 * up, "fist", 1], armF: BOW_F, lean: -0.18 * pull - 0.3 * up }, face, t, 1);
        bn.userData.wave(t, 1 + 0.7 * (moving ? 1 : 0));
        // Jagannath: rides past, turns his horse in a wide circle and comes back to his brother
        const q = easeOut(clamp(u / 0.95) * 0.98 + 0.01) , P0 = jagPath.getPointAt(clamp(q)), T0 = jagPath.getTangentAt(clamp(q));
        hj.place(P0.x, 0, P0.z, T0.x, T0.z, t, u < 0.88 ? "trot" : "walk");
        hj.ride({ armF: BOW_F }, u < 0.5 ? JAG_FACE.calm : JAG_FACE.worried, t, dirFlip(c, T0.x, T0.z));
      },
    };
  },
};

const S406_2 = {
  set: "road_march", preset: "day",
  build(c) {
    forest(c, ZC);
    const bal = c.actor("balabhadra_prince", { res: 1.05 }), jag = c.actor("jagannath_prince", { res: 1.05 });
    const hb = riderHorse(c, bal, "white"), hj = riderHorse(c, jag, "black"), bn = ploughBanner(c, 3.1);
    hb.group.add(bn); bn.position.set(0.2, 0.0, -1.6); bn.rotation.y = Math.PI / 2;
    return {
      cam: cam([0.3, 2.0, ZC + 6.2], [1.2, 1.95, ZC], [0.9, 2.05, ZC + 5.6], [1.3, 1.95, ZC], 34),
      run(u, lt, t) {
        hb.place(0.35, 0, ZC, 1, 0, t, "idle"); bn.userData.wave(t, 0.7);
        // Balabhadra stabs his finger back toward the town (screen left) again and again
        const stab = Math.max(0, Math.sin(u * Math.PI * 2 * 3.0 - 0.6)), set_ = smooth(0.02, 0.12, u);
        hb.ride({ armN: [lerp(150, 238 + 34 * stab, set_), lerp(-90, 14 + 10 * stab, set_), "point", 1], armF: [60, -150, "hold", 1, "bow", 0.4], lean: 0.05 + 0.1 * stab }, BAL_FACE.anger, t, -1);
        // Jagannath looks where he points, then down at his reins, turning his horse one way and then the other
        const swing = 0.55 * Math.sin(u * Math.PI * 2 * 1.1 + 0.6);
        hj.place(2.75, 0, ZC + 0.1, Math.cos(swing), Math.sin(swing), t, "idle");
        const look = u < 0.4 ? { lookX: -1, lookY: 0 } : { lookX: 0, lookY: 0.9 };
        hj.ride({ armN: [150, -80, "fist", 1], armF: [100, -100, "fist", 1], lean: 0.08 }, { ...JAG_FACE.worried, ...look }, t, u < 0.4 ? -1 : -1);
      },
    };
  },
};

const S407_1 = {
  set: "road_march", preset: "day",
  build(c) {
    forest(c, ZC, { gap: 7.5 });
    const banyan = new Inst("peepal"); banyan.add(6.6, c.set.height(6.6, ZC - 3.6) - 0.1, ZC - 3.6, 11, 0.7); banyan.build(c.root);
    const jag = c.actor("jagannath_prince", { res: 1.05 }), bal = c.actor("balabhadra_prince", { res: 1.05 });
    const hb = riderHorse(c, null, "white");
    const hj = riderHorse(c, null, "black");
    return {
      cam: cam([2.6, 1.4, ZC + 5.4], [3.7, 1.05, ZC], [3.2, 1.4, ZC + 5.0], [4.0, 1.05, ZC], 35),
      run(u, lt, t) {
        const g1 = Math.max(0, Math.sin(t * 0.9) * 0.5 + 0.55), g2 = Math.max(0, Math.sin(t * 0.8 + 2) * 0.5 + 0.55);
        hb.place(1.3, 0, ZC - 2.6, 1, 0.1, t, "idle"); graze(hb.group, 0.55 + 0.6 * g1, "x", 1, 1.3);
        hj.place(7.1, 0, ZC - 1.5, -1, 0.1, t, "idle"); graze(hj.group, 0.55 + 0.6 * g2, "x", 1, 1.3);
        // Jagannath holds up five fingers, steps round to face his brother and shows them again; Balabhadra turns further away
        const step = smooth(0.35, 0.6, u), dip = u > 0.44 && u < 0.56 ? Math.sin(((u - 0.44) / 0.12) * Math.PI) : 0;
        const hand = smooth(0.0, 0.06, u) * (1 - 0.35 * dip);                 // the palm stays up (a quick dip while he steps round)
        jag.at(lerp(3.2, 3.85, step), 0, lerp(ZC - 0.6, ZC + 0.15, step));
        jag.set({ pose: { armN: [lerp(-30, 270, hand), lerp(-230, 70 + 5 * Math.sin(t * 7), hand), hand > 0.4 ? "palm" : "rest", 1], armF: [48, -226, "rest", -1], lean: 0.08 * hand }, face: JAG_FACE.hope, flip: 1, t });
        bal.at(4.7, 0, ZC + 0.2);
        const away = smooth(0.7, 0.9, u);
        bal.set({ pose: { view: away > 0.5 ? "b" : "q", armN: P.cross.armN, armF: P.cross.armF, farFront: true, lean: 0.03 }, face: u > 0.35 && u < 0.62 ? { ...BAL_FACE.calm, lookX: -1 } : BAL_FACE.calm, flip: 1, t });
      },
    };
  },
};

const BAL_SANDAL = { ...LOOKS.balabhadra_prince, feet: "juti", footC: "#8A5B2E" };
const S407_2 = {
  set: "road_march", preset: "day",
  build(c) {
    forest(c, ZC, { gap: 7.5 });
    const bal = c.actor("balabhadra_prince", { res: 1.2, look: BAL_SANDAL }), jag = c.actor("jagannath_prince", { res: 1.1 });
    return {
      cam: cam([2.3, 1.15, ZC + 5.0], [2.4, 0.95, ZC], [2.2, 1.12, ZC + 4.4], [2.35, 0.95, ZC], 36),
      run(u, lt, t) {
        // Balabhadra lifts one foot and points at the sandal, taps it on the ground twice, then sweeps his arm over countless more
        const lift = smooth(0.04, 0.18, u) * (1 - smooth(0.62, 0.72, u)), tap = u > 0.3 && u < 0.58 ? Math.max(0, Math.sin((u - 0.3) / 0.28 * Math.PI * 4)) : 0;
        const sweep = smooth(0.58, 0.74, u);
        const ph = 1.25 * lift - 0.55 * tap;
        const armN = lerp3([150, -60, "fist"], [90, -232, "point"], smooth(0.04, 0.18, u), [226, 50 + 20 * Math.sin(u * 5), "open"], sweep);
        bal.at(2.7, 0, ZC + 0.1);
        bal.set({ pose: { legs: "walk", phase: ph, stride: 0.55, armN: [armN[0], armN[1], armN[2], 1], armF: P.cross.armF, lean: 0.06 + 0.1 * lift, farFront: true }, face: { ...BAL_FACE.calm, lookY: 0.7 * (1 - sweep) }, flip: -1, t });
        // Jagannath's raised hand slowly closes and drops
        const drop = smooth(0.5, 0.85, u);
        jag.at(1.1, 0, ZC + 0.25);
        jag.set({ pose: { armN: [lerp(210, 40, drop), lerp(56, -150, drop), drop > 0.2 ? "fist" : "palm", 1], armF: [48, -226, "rest", -1] }, face: drop < 0.4 ? JAG_FACE.hope : JAG_FACE.worried, flip: 1, t });
      },
    };
  },
};
const lerp3 = (a, b, k1, c, k2) => { const m = [lerp(a[0], b[0], k1), lerp(a[1], b[1], k1), k1 > 0.5 ? b[2] : a[2]]; return [lerp(m[0], c[0], k2), lerp(m[1], c[1], k2), k2 > 0.5 ? c[2] : m[2]]; };

const S408_1 = {
  set: "road_march", preset: "day",
  build(c) {
    forest(c, ZC, { gap: 7.8 });
    sandals(c.root, 0.0, 0, ZC - 1.8, -0.5, 1.5);
    const bal = c.actor("balabhadra_prince", { res: 0.85 }), jag = c.actor("jagannath_prince", { res: 0.85 });
    const hb = riderHorse(c, bal, "white"), hj = riderHorse(c, jag, "black");
    return {
      cam: cam([0.9, 0.78, ZC + 3.7], [-0.7, 1.25, ZC - 6.0], [0.7, 0.78, ZC + 3.4], [-1.0, 1.3, ZC - 6.6], 40),
      run(u, lt, t) {
        c.set.dust(0.1 + 0.14 * smooth(0.0, 0.4, u), ZC - 3, 12);
        const dir = V(-0.12, 0, -1).normalize();
        const bq = easeOut(u * 0.9 + 0.05), jq = u * 0.62 + 0.0;
        const B = V(-1.6 + dir.x * lerp(0, 8.5, bq), 0, ZC - 7.0 + dir.z * lerp(0, 8.5, bq)), J = V(-0.2 + dir.x * lerp(0, 5.5, jq), 0, ZC - 5.4 + dir.z * lerp(0, 5.5, jq));
        hb.place(B.x, 0, B.z, dir.x, dir.z, t, u < 0.85 ? "trot" : "walk");
        hb.ride({ armF: BOW_F }, BAL_FACE.calm, t, dirFlip(c, dir.x, dir.z));
        hj.place(J.x, 0, J.z, dir.x, dir.z, t, u < 0.5 ? "walk" : "walk");
        const turn = smooth(0.25, 0.42, u) * (1 - smooth(0.82, 0.95, u));
        hj.ride({ armF: BOW_F, lean: -0.12 * turn }, { ...JAG_FACE.worried, lookX: turn ? 1 : -1 }, t, turn > 0.5 ? 1 : dirFlip(c, dir.x, dir.z));
      },
    };
  },
};

// ------------------------------------------------------------------ S413: the list she counts, in warm memory light
const WARM = (() => { const w = mixPreset(PRESETS.dawn, PRESETS.day, 0.35); return { ...w, tint: "#ffe8c8", sunI: 3.3, fog: "#f0d2a4", exposure: 0.96 }; })();
const sipHand = (t, ph, ground, mouth) => { const w = 0.5 + 0.5 * Math.sin(t * 5.4 + ph); return [lerp(ground[0], mouth[0], w), lerp(ground[1], mouth[1], w)]; };

const S413_2 = {
  set: "road_march", light: WARM,
  build(c) {
    cowYard(c, ZC); forest(c, ZC - 4, { len: 60, gap: 9.5 });
    [[-3.7, ZC - 1.6, 0.9, "#efe7da", null], [4.0, ZC - 1.0, -2.2, "#b9743a", "#f1e9da"], [-4.6, ZC - 3.2, 1.4, "#d9c4a0", null]].forEach(([x, z, ry, col, patch], i) => cow(c.root, x, 0, z, ry, { color: col, patch, seed: i + 5 }));
    const calf = cow(c.root, -0.85, 0, ZC - 1.05, 0.6435, { color: "#cba77a", s: 0.55, seed: 9 });
    clayBowl(c.root, 0.05, 0.0, ZC + 0.05, 1.0);
    const jb = c.actor("jagannath_boy", { res: 1.2 }), bb = c.actor("balabhadra_boy", { res: 1.2 }), cw = c.actor("cowherd_woman", { res: 1.1 });
    return {
      cam: cam([1.2, 1.25, ZC + 5.6], [0.0, 0.75, ZC - 0.3], [0.5, 1.15, ZC + 4.9], [0.0, 0.78, ZC - 0.3], 38),
      run(u, lt, t) {
        const push = smooth(0.4, 0.52, u) * (1 - smooth(0.66, 0.8, u)), f = 0.62 * push;
        calf.position.set(-0.85 + 0.6 * f, 0, ZC - 1.05 + 0.8 * f);
        const hj = sipHand(t, 0.0, [212, -172], [112, 80]), hb = sipHand(t, 2.1, [212, -172], [112, 80]), shove = smooth(0.56, 0.62, u) * (1 - smooth(0.72, 0.78, u));
        sitG(jb, -0.46, ZC, 0); sitG(bb, 0.5, ZC, 0);
        jb.set({ pose: { legs: "sit", armN: [hj[0], hj[1], "open", 1], armF: [100, -150, "rest", 1], lean: 0.14, farFront: true }, face: Math.sin(t * 5.4) > 0 ? { mouth: "smile", raise: 0.7, squint: 0.4, curve: 1 } : { mouth: "smile", lid: 1, eyeArc: "happy", raise: 1.1, curve: 1 }, flip: 1, t });
        bb.set({ pose: { legs: "sit", armN: [lerp(hb[0], 300, shove), lerp(hb[1], 8, shove), shove > 0.4 ? "palm" : "open", 1], armF: [100, -150, "rest", 1], lean: 0.14 + 0.1 * shove, farFront: true }, face: shove > 0.3 ? { mouth: "smile", lid: 1, eyeArc: "happy", raise: 1.1, curve: 1 } : { mouth: "smile", raise: 0.6, squint: 0.4, curve: 1 }, flip: -1, t });
        // the cowherd woman pours more from her pot
        const pour = smooth(0.1, 0.25, u) * (1 - smooth(0.5, 0.6, u)) + smooth(0.8, 0.9, u);
        cw.at(0.66, 0, ZC - 0.65);
        cw.set({ pose: { armN: [236, -46 + 20 * pour, "hold", 1, "pot", 0.2 + 0.7 * pour], armF: [90, -100, "hold", -1], farFront: true, lean: 0.08 }, face: F.calm, flip: -1, t });
      },
    };
  },
};

const S413_3 = {
  set: "road_march", light: { ...mixPreset(PRESETS.dawn, PRESETS.day, 0.6), tint: "#fff3e2", fog: "#e9d9be", exposure: 0.98 },
  build(c) {
    const Zh = ZC;
    limeHouse(c.root, 0, Zh, { w: 6, h: 3.0, d: 5, wall: "#f8efd6" });
    skyline(c, 0, Zh - 15, { spread: 70, n: 11 });
    const guest = c.actor("jagannath_silk", { res: 1.2, look: LK.envoyJ }), host = c.actor("cook_old", { res: 1.2, look: LK.vidura });
    const plate = leafPlate(c.root, -0.2, 0.35, Zh + 3.4, { s: 1.2 }), fn = fan(c, 1.2);
    return {
      cam: cam([-0.4, 1.3, Zh + 15.5], [0.0, 2.2, Zh + 3.0], [-0.1, 1.05, Zh + 9.0], [0.1, 0.85, Zh + 3.2], 34),
      run(u, lt, t) {
        const hold = smooth(0.36, 0.46, u) * (1 - smooth(0.6, 0.7, u)), hand = sipHand(t, 0.0, [196, -190], [118, 70]);
        sitG(guest, -0.95, Zh + 3.2, 0.35);
        guest.set({ pose: { legs: "sit", armN: hold > 0.1 ? [236, -40, "open", 1] : [hand[0], hand[1], "open", 1], armF: [100, -150, "rest", 1], lean: hold > 0.1 ? 0.04 : 0.14, farFront: true }, face: hold > 0.1 ? { mouth: "smile", raise: 0.6, wide: true } : { mouth: "smile", lookY: 0.4 }, flip: 1, t });
        const hp = guest.handPos(c.camera, "N"), rest = V(-0.2, 0.37, Zh + 3.4);
        plate.position.set(lerp(rest.x, hp.x + 0.18, hold), lerp(rest.y, hp.y + 0.05, hold), lerp(rest.z, hp.z + 0.05, hold)); plate.rotation.z = -0.2 * hold;
        // the host fans him, then serves with shaking hands and wipes his eyes on his shoulder cloth
        const fanning = 1 - smooth(0.3, 0.38, u), serve = smooth(0.4, 0.5, u) * (1 - smooth(0.7, 0.78, u)), wipe = smooth(0.74, 0.82, u);
        host.at(1.15, 0.35, Zh + 3.0);
        host.set({ pose: { armN: wipe > 0.4 ? [88, 78 + 6 * Math.sin(t * 6), "open", 1] : serve > 0.1 ? [226 + 5 * Math.sin(t * 31), -60 + 4 * Math.sin(t * 27), "hold", 1, "ladle", 0.2] : [150, -80, "rest", 1], armF: fanning > 0.1 ? [150, -30, "hold", 1] : [48, -226, "rest", -1], farFront: true, lean: 0.05 + 0.05 * serve }, face: wipe > 0.3 ? { ...F.grief, mouth: "smile", tear: true } : { mouth: "smile", brow: -0.7, raise: 0.5, lookX: -1 }, flip: -1, t });
        fn.visible = fanning > 0.1;
        if (fn.visible) { const fp = host.handPos(c.camera, "F"); fn.position.set(fp.x - 0.05, fp.y - 0.12, fp.z + 0.04); fn.rotation.z = 0.5 + 0.35 * Math.sin(t * 7); }
      },
    };
  },
};

const S413_4 = {
  set: "road_march", light: WARM,
  build(c) {
    forest(c, ZC, { gap: 8.5 });
    const tree = new Inst("peepal"); tree.add(-2.6, 0, ZC - 2.8, 10, 0.3); tree.build(c.root);
    const jag = c.actor("jagannath_prince", { res: 1.2 }), jara = c.actor("jara", { res: 1.2, look: { ...LOOKS.jara, hat: null, beads: 4 } });
    const plate = addFlowers(leafPlate(c.root, 0.9, 0, ZC - 0.35, { s: 1.5, fruit: [[-0.1, 0.02, "#d8321e"], [0.0, -0.03, "#e8a21f"], [0.09, 0.03, "#d8321e"], [-0.05, 0.07, "#e8a21f"], [0.12, -0.04, "#d8321e"]] }));
    const fruit = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8), flat("#d8321e", 0.5)); c.add(fruit);
    const REST = V(0.9, 0, ZC - 0.35), FIN = V(0.15, 0, ZC - 0.3);
    return {
      cam: cam([2.4, 1.0, ZC + 3.4], [0.5, 0.78, ZC - 0.5], [1.7, 0.95, ZC + 3.0], [0.35, 0.82, ZC - 0.5], 36),
      run(u, lt, t) {
        sitG(jag, -0.55, ZC - 0.5, 0); kneelG(jara, 1.45, ZC - 0.1, 0);
        // Jara kneels and bows with joined palms (u 0-.25), lifts the leaf of fruit and flowers in both hands (.3-.5), sets it down before the seated figure (.5-.6),
        // bows again (.64-.95); the seated figure reaches out, takes one fruit and eats (.6-.95). Nobody bites a fruit to test it.
        const bow1 = 1 - smooth(0.18, 0.3, u), hold = smooth(0.3, 0.4, u) * (1 - smooth(0.52, 0.6, u)), bow2 = smooth(0.64, 0.74, u) * (1 - smooth(0.92, 0.99, u));
        const join = 1 - smooth(0.26, 0.32, u) * (1 - smooth(0.58, 0.64, u));
        const bow = Math.max(bow1 * smooth(0.0, 0.1, u), bow2);
        const armN = mixArm(P.namaste.armN, [236, -42, "open", 1], 1 - join), armF = mixArm(P.namaste.armF, [206, -46, "open", 1], 1 - join);
        jara.set({ pose: { ...P.kneel, lean: 0.06 + 0.95 * bow, headY: -26 * bow, armN, armF, farFront: true }, face: { mouth: "smile", raise: 0.7, brow: -0.5, lookY: 0.2 - 0.4 * bow }, flip: -1, t });
        leafCrown(jara);
        // the plate: on the ground, in his hands while lifted, then set down before the guest
        const hn = jara.handPos(c.camera, "N"), hf = jara.handPos(c.camera, "F"), a = smooth(0.3, 0.4, u), b2 = smooth(0.5, 0.6, u);
        const hx = (hn.x + hf.x) / 2, hy = (hn.y + hf.y) / 2 - 0.04, hz = (hn.z + hf.z) / 2;
        plate.position.set(lerp(lerp(REST.x, hx, a), FIN.x, b2), lerp(lerp(0, hy, a), 0, b2), lerp(lerp(REST.z, hz, a), FIN.z, b2));
        const reach = smooth(0.52, 0.64, u) * (1 - smooth(0.7, 0.78, u)), eat = smooth(0.7, 0.8, u);
        jag.set({ pose: { legs: "sit", armN: eat > 0.1 ? sipHand(t, 0.4, [160, -110], [112, 66]).concat(["open", 1]) : reach > 0.05 ? [lerp(140, 232, reach), lerp(-140, -50, reach), "open", 1] : [140, -140, "rest", 1], armF: [100, -150, "rest", 1], farFront: true }, face: eat > 0.5 ? { ...F.happy, mouth: "smile" } : JAG_FACE.calm, flip: 1, t });
        // the one fruit he takes: from the leaf into his hand, then to his mouth
        const hp = reach > 0.05 || eat > 0.05 ? jag.handPos(c.camera, "N") : null;
        fruit.visible = !!hp && u > 0.6 && u < 0.97; if (hp) fruit.position.set(hp.x, hp.y + 0.02, hp.z + 0.05);
      },
    };
  },
};

const DROUGHT = { ...PRESETS.day, zenith: "#86a8d4", horizon: "#f4e6c8", fog: "#ecdcb8", near: 40, far: 280, sunI: 3.8, exposure: 1.0, tint: "#fff6e4", clouds: 0.08, hemiI: 1.1 };
const S417_3 = {
  set: "road_march", light: DROUGHT,
  build(c) {
    crackedGround(c, 1.0, 0, 16, 40);
    const house_ = doorFront(c, { x: -2.4, zd: 0, z0: -16, z1: 14 });
    // the far side of the lane: plain lime walls
    const lime = flat("#f3ead2", 0.92), roof = flat("#b1492f", 0.85);
    box(0.5, 3.0, 40, lime, 5.6, 1.5, -2, c.root); box(0.9, 0.26, 40, roof, 5.4, 3.14, -2, c.root);
    const RAG = { shawl: "#DCCDA4", patchC: "#B04A35" };       // a light torn shoulder cloth with a red-brown patch, so the rags read against the wall
    const jag = c.actor("jagannath_beggar", { res: 1.2, look: { ...LOOKS.jagannath_beggar, ...RAG } }), bal = c.actor("balabhadra_beggar", { res: 1.2, look: { ...LOOKS.balabhadra_beggar, ...RAG } }), widow = c.actor("crone", { res: 1.2, look: { ...LOOKS.crone, hat: null, hair: "bun", hairC: "#B9B4A8", topC: "#5E6F94", lowerC: "#5E6F94", trim: "#3A2A24", borderW: 6 } });
    return {
      cam: cam([2.0, 1.45, 3.9], [-1.5, 1.2, 0.1], [3.0, 1.6, 6.0], [-1.4, 1.2, -1.2], 34),
      run(u, lt, t) {
        const point = smooth(0.34, 0.42, u) * (1 - smooth(0.58, 0.64, u)), shut = smooth(0.62, 0.74, u), gone = smooth(0.74, 0.8, u), walk_ = smooth(0.84, 1.0, u);
        house_.door(1.15 * (1 - shut));
        // the widow in the half-open door: looks them up and down, points at the soot, shakes her head, shuts the door
        widow.at(-2.2 - 0.5 * shut, 0.18, 0.05); widow.group.visible = shut < 0.7;
        widow.set({ pose: { armN: point > 0.1 ? [236 + 14 * Math.sin(t * 9), 20, "point", 1] : [92, -150, "rest", 1], armF: [60, -120, "hold", 1], farFront: true, headX: 10 * Math.sin(Math.max(0, u - 0.5) * 24) * smooth(0.5, 0.58, u) * (1 - shut) }, face: { mouth: "frown", brow: 0.6, lid: 0.4, lookY: 0.3 }, flip: 1, t });
        // the brothers: palms joined at the door, look at each other, share the umbrella's good side and walk on down the lane
        const look = smooth(0.62, 0.74, u);
        const wx = lerp(0, -3.6, walk_);
        jag.at(-0.55 + 0.2 * walk_, 0, 0.25 + lerp(0, -6.5, walk_)); bal.at(0.35 + 0.2 * walk_, 0, 0.55 + lerp(0, -6.8, walk_)); void wx;
        const wk = (a) => walk_ > 0.02 && walk_ < 0.999 ? walk((Math.abs(lerp(0, 6.5, walk_)) / 0.65) * Math.PI, a, 0.7) : a;
        jag.set({ pose: wk({ ...P.namaste, lean: 0.06 + 0.08 * (1 - look) }), face: look > 0.5 ? { ...JAG_FACE.worried, lookX: 1 } : { ...JAG_FACE.hope, lookY: -0.3 }, flip: walk_ > 0.02 ? -1 : -1, t });
        bal.set({ pose: wk({ armN: P.namaste.armN, armF: [150, -60, "hold", 1], farFront: true, lean: 0.06 }), face: look > 0.5 ? { ...BAL_FACE.calm, lookX: -1 } : { ...BAL_FACE.calm, lookY: -0.3 }, flip: -1, t });
        heldUmbrella(bal, "F", { s: 2.2, ang: -0.2 });
      },
    };
  },
};

export default {
  // ---- S400 card: dawn at Shriya's house, she smooths fresh cow-dung wash over the yard with her palm
  S400_1: {
    set: "shriya_house", preset: "dawn",
    build(c) {
      const sh = SHRIYA(c);
      return {
        cam: cam([-3.8, 1.5, 7.6], [-0.1, 1.0, 0.7], [-2.2, 1.0, 5.3], [-0.5, 0.7, 1.5], 40),
        run(u, lt, t) {
          yard(c, t, { lotus: 0, wash: 0.3 + 0.62 * u, mist: 0.85, light: ["mist", 1, "mist"], glow: 1 });
          kneelG(sh, -0.9, 1.6); sh.set({ pose: WASH(u), face: F.calm, flip: 1, t });
        },
      };
    },
  },

  // ---- S402: the lotus nearly finished; the last petal; she sits back on her heels
  S402_1: {
    set: "shriya_house", preset: "dawn",
    build(c) {
      const sh = SHRIYA(c);
      reedMat(c, KS[0] - 0.05, 0.1, KS[2] + 0.05, { w: 1.0, d: 0.78 });
      return {
        cam: cam([-3.6, 1.0, 5.6], [0.0, 0.5, 0.5], [-2.4, 0.9, 4.3], [-0.1, 0.55, 0.45], 38),
        run(u, lt, t) {
          const k = 0.915 + 0.085 * smooth(0.1, 0.45, u);
          yard(c, t, { lotus: k, mist: 0.75 });
          kneelG(sh, KS[0], KS[2]);
          const back = smooth(0.5, 0.68, u);
          const paint = { ...KNEEL_PAINT, armN: [208 + 22 * smooth(0.1, 0.4, u) + 5 * Math.sin(t * 5), -332, "open", 1] };
          sh.set({ pose: mix(paint, HEELS, back), face: { mouth: "smile", lookY: 0.9 - 1.5 * back, lookX: 0.6 * back, raise: 0.5 * back }, flip: 1, t });
        },
      };
    },
  },
  S402_2: {
    set: "shriya_house", preset: "dawn",
    build(c) {
      const sh = SHRIYA(c), ow = OLDW(c);
      reedMat(c, KS[0] - 0.05, 0.1, KS[2] + 0.05, { w: 1.0, d: 0.78 });
      return {
        cam: cam3([[-1.6, 1.25, 5.0], [2.9, 0.85, 1.2], 40], [[-1.4, 1.2, 4.7], [0.9, 0.8, 0.7], 38], [[-1.2, 1.15, 4.3], [0.2, 0.8, 0.5], 36], 0.5),
        run(u, lt, t) {
          const land = 0.6, q = clamp(u / land), g = smooth(land, land + 0.28, u);
          yard(c, t, { gold: g, light: ["gold", g, "mist"], mist: 0.75 - 0.2 * g });
          kneelG(sh, KS[0], KS[2]);
          const up = smooth(land + 0.04, land + 0.16, u);
          sh.set({ pose: mix(HEELS, MOUTH, up), face: up > 0.5 ? { ...F.surprised, lookX: 0.8 } : { mouth: "smile", lookX: 0.8 }, flip: 1, t });
          const r = OLD_WALK(q), moving = u < land;
          ow.at(r.x, 0.1, r.z);
          ow.set({ pose: moving ? walk((r.dist / (1.45 * 0.36)) * Math.PI, { armN: STICK }, 0.75) : { armN: STICK }, face: { mouth: "smile", lookY: 0.3, lid: 0.3 }, flip: moving ? facing(c.camera, r.dx, r.dz) : -1, t });
          if (ow.shadow) ow.shadow.visible = true;
        },
      };
    },
  },

  // ---- S403 (dialogue, Shriya speaks): two cameras on one action
  ...splitShots("S403", S403, [cam([-0.1, 1.0, 3.9], [-0.15, 0.95, 0.5], [-0.1, 1.0, 3.2], [-0.15, 0.95, 0.5], 36), cam([1.9, 0.75, 3.5], [-0.1, 0.8, 0.5], [1.5, 0.7, 3.1], [-0.1, 0.85, 0.5], 40)]),
  S404_1: S404,
  S405_1: S405,
  S406_1: S406_1,
  S406_2: S406_2,
  S407_1: S407_1,
  S407_2: S407_2,
  S408_1: S408_1,
  S413_2: S413_2,
  S413_3: S413_3,
  S413_4: S413_4,
  S417_3: S417_3,
};
