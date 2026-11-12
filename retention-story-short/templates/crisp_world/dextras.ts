// Crowds for the langur men short: the forty men, the monkey mass, the langur patrol, the fired queue, city walkers, delegates.
import * as THREE from "three";
import { DWorld, D, V3 } from "./dworld";
import { makeCrowd } from "./crowd";
import { idle, walk, GEST, RigPose } from "./rig";
import { P } from "./LangurSheet";
import { B, ramp, CUT_X, patX } from "./dstory";

const hsh = (n: number) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
const st = (o: RigPose, i = 0): RigPose => ({ ...idle(0, i), blink: 0, ...o });
const HIDE: V3 = [0, -80, 0];
export const addDExtras = (w: DWorld) => {
  const root = w.root, g = D.gate, o = D.off, m = D.met, F = D.feed;
  // the forty men, in ranks before the gate (the front row is live actors)
  const menPts: V3[] = []; for (let r = 0; r < 5; r++) for (let c = 0; c < 8; c++) menPts.push([g[0] + 16.4 - r * 2.0, 0, -5.6 + c * 1.6 + (r % 2) * 0.6]);
  const MW = ["mimic", "mimic2", "mimic3", "mimic4", "mimic7", "mimic5", "mimic8", "mimic6", "mimic9", "mimic10", "mimic11", "mimic12", "mimic13", "mimic14", "mimic15", "mimic16"];   // four costumes x four faces, each with its own stance, so neighbours never match
  const IDLE = [{ ...GEST.hips, expr: "neutral" }, { ...P.salute, expr: "happy" }, { expr: "smug", look: -0.5 }, { ...GEST.hips, expr: "happy", look: 0.4 }, { expr: "neutral", look: 0.5 }, { ...P.salute, expr: "neutral" }, { ...GEST.hips, expr: "smug", look: -0.4 }, { expr: "happy", look: 0.3 }];
  const menIdle = makeCrowd(root, MW, menPts, 1.78, false, MW.map((_, i) => st(IDLE[(i * 3 + (i >> 3)) % IDLE.length] as never, i)));
  const SCR = [P.scream, P.hoot, { ...P.scream, lean: 5 }, { ...P.hoot, crouch: 0 }, { ...P.scare }, { ...GEST.cheer, expr: "shout", mouth: 1 }, { ...P.scream, lean: -6 }, { ...P.hoot, lean: 6 }];
  const menScream = makeCrowd(root, MW, menPts, 1.78, false, MW.map((_, i) => st(SCR[(i * 3 + (i >> 3)) % SCR.length] as never, i)));
  // tens of thousands of monkeys: on the railings, the sign beam, the lawns, the road
  const macPts: V3[] = [];
  for (const s of [-1, 1]) for (let z = 9.5; z < 52; z += 1.7) macPts.push([g[0], 3.12, s * z]);
  for (let z = -7; z <= 7; z += 1.75) macPts.push([g[0] + 0.3, 9.42, z]);
  for (let i = 0; i < 96; i++) macPts.push([g[0] + 3 + hsh(i) * 36, 0, (hsh(i + 50) < 0.5 ? -1 : 1) * (7.8 + hsh(i + 9) * 22)]);
  for (let i = 0; i < 18; i++) macPts.push([g[0] + 2 + hsh(i + 200) * 12, 0, -6 + hsh(i + 300) * 12]);
  const MQ = ["mac1", "mac2", "mac3", "macKid", "boss"];
  const macC = makeCrowd(root, MQ, macPts, 1.45, false, [st({ ...P.selfie, expr: "laugh" }), st({ ...P.bored, sit: 1, expr: "smug" }, 1), st({ ...P.tiffin }, 2), st(GEST.cheer, 3), st({ ...P.boss }, 4)]);
  // the thieves who run from the patrol
  const fleePts: V3[] = []; for (let i = 0; i < 44; i++) fleePts.push([50 + hsh(i + 400) * 34, 0, i % 4 === 0 ? -3 + hsh(i + 500) * 6 : (i % 2 ? -1 : 1) * (7.8 + hsh(i + 500) * 5)]);
  const fleeC = makeCrowd(root, ["mac1", "mac2", "mac3", "macKid"], fleePts, 1.45, false, [st(P.panic), st({ ...P.panic, air: 10, lean: -8 }, 1), st({ ...P.panic, lean: -12 }, 2), st(P.panic, 3)]);
  // about thirty langurs on patrol, each with a handler
  const patPts: V3[] = [], hanPts: V3[] = []; for (let r = 0; r < 10; r++) for (let c = 0; c < 3; c++) { patPts.push([-r * 3.4, 0, -2.6 + c * 2.6]); hanPts.push([-r * 3.4 - 1.5, 0, -2.6 + c * 2.6 + 1.0]); }
  const PATW = ["langur", "langurB", "langurC", "langurD", "langurC", "langur", "langurD", "langurB"];
  const patC = makeCrowd(root, PATW, patPts, 1.7, false, [st({ ...GEST.hips, expr: "fierce" }), st({ ...P.salute, expr: "fierce" }, 1), st({ ...P.scare }, 2), st({ ...walk(8, 60, -1, 3), expr: "smug" }, 3), st({ ...P.salute, expr: "smug" }, 4), st({ ...walk(22, 60, 1, 5), expr: "fierce" }, 5), st({ ...GEST.hips, expr: "smug", look: 0.5 }, 6), st({ ...P.scare, lean: 6 }, 7)]);
  const hanC = makeCrowd(root, ["handler", "chaiwala", "handler", "dukandar", "teal"], hanPts, 1.78, false, [st({ expr: "happy" }, 2), st({ ...GEST.wave }, 1), st({ ...GEST.hips, expr: "smug" }, 3), st({ expr: "happy", look: 0.5 }, 4), st({ ...GEST.cheer }, 5)]);
  // every single langur, fired: a queue with boxes
  const firedPts: V3[] = []; for (let i = 0; i < 14; i++) firedPts.push([g[0] + 3 + i * 2.5, 0, -3.3 - (i % 2) * 0.5]);
  const firedC = makeCrowd(root, ["langurOff"], firedPts, 1.7, false, [st({ ...P.box })]);
  // city walkers on both footpaths
  const CW = ["babu", "teal", "student", "auntie", "womanRed", "chaiwala", "dukandar", "boy", "girl", "clerk", "officerF", "feeder"];
  const cityPts: V3[] = []; for (let i = 0; i < 76; i++) cityPts.push([-112 + hsh(i + 700) * 250, 0, (i % 2 ? -1 : 1) * (10.6 + hsh(i + 800) * 1.3)]);
  const cityC = makeCrowd(root, CW, cityPts, 1.74, false, CW.map((_, i) => st({ ...walk(i * 7, 60, i % 2 ? 1 : -1, i), expr: i % 3 ? "happy" : "neutral" }, i)));
  const ZONES: [number, number, number, number, number][] = [[-88, -11, 9, B.so3, B.total + 1], [F[0] + 3, -11, 10, B.hurt, B.ran + 30], [g[0] + 13, -10, 8, B.so3 - 10, B.fourteen]];
  // summit delegates, platform commuters, office staff, people at the banyan
  const delPts: V3[] = []; for (let i = 0; i < 18; i++) delPts.push([40 + i * 3.1, 0, 8.2 + (i % 3) * 0.7]);
  const delC = makeCrowd(root, ["delegate1", "delegate2", "delegate3"], delPts, 1.76, false, [st(GEST.wave), st(P.phone, 1), st({ expr: "happy" }, 2)]);
  const platPts: V3[] = [-21, -18, -14.5, -11, -8, -4.5, -1, 12, 14.5, 17.5, 20.5, 23].map((x, i) => [m[0] + x, 1.1, m[2] + 2 + (i % 3) * 1.3] as V3);
  const platC = makeCrowd(root, ["student", "auntie", "teal", "womanRed", "babu", "girl"], platPts, 1.74, false, [st({ back: true }), st({ expr: "surprised", look: -0.5 }, 1), st({ back: true }, 2), st({ expr: "happy" }, 3), st({ expr: "worried", look: 0.5 }, 4), st({ back: true }, 5)]);
  const offPts: V3[] = [[-17.6, 7.8], [-13.4, 10.4], [2.8, 10.2], [8.2, 7.2], [12.4, 10.6], [17.4, 8.2], [-20, 4.4], [19.6, 4.2]].map(([x, z]) => [o[0] + x, 0.4, o[2] + z] as V3);
  const offC = makeCrowd(root, ["clerk", "officerF", "babu", "teal"], offPts, 1.74, false, [st({ ...P.files, expr: "shocked" }), st({ expr: "shocked", L: { sh: 130, el: 20, hand: "open" }, R: { sh: 130, el: 20, hand: "open" } }, 1), st({ expr: "worried" }, 2), st({ expr: "surprised" }, 3)]);
  const feedPts: V3[] = [[-5, 3], [-6.6, 5.6], [-4.4, 7.6], [-8.4, 2], [-3.4, -4.6], [3.8, -4.4], [12, -1.5], [-10.5, 6.5]].map(([x, z]) => [F[0] + x, 0, F[2] + z] as V3);
  const feedC = makeCrowd(root, ["feeder", "auntie", "student", "boy", "womanRed", "dukandar"], feedPts, 1.74, false, [st({ ...P.feed }), st({ expr: "laugh" }, 1), st({ ...P.phone }, 2), st(GEST.cheer, 3), st({ ...P.feed, expr: "laugh" }, 4), st({ expr: "happy" }, 5)]);
  // monkeys sitting on top of the cutouts
  const sitPts: V3[] = [5, 6, 7, 8, 9].map((k) => [CUT_X(k), 2.22, -8.3] as V3);
  const sitC = makeCrowd(root, ["mac2", "mac3", "mac1", "macKid", "mac2"], sitPts, 1.45, false, [st({ ...P.boss }), st({ ...P.selfie, sit: 1 }, 1), st({ ...P.bored, sit: 1 }, 2), st({ ...GEST.cheer, sit: 1 }, 3), st({ ...P.boss, expr: "laugh" }, 4)]);

  const within = (f: number, a: number, b: number) => f >= a && f < b;
  const update = (f: number, cam: THREE.Vector3) => {
    // the men
    const hookIn = ramp(f, B.hired - 4, B.men + 4), fortyIn = ramp(f, B.forty2 + 2, B.men2 + 8), home = Math.max(0, f - (B.temp + 6)) * 0.45;
    const slide = (k: number) => (p: V3, j: number): V3 => { const s = p[2] >= 0 ? 1 : -1; return [p[0], Math.abs(Math.sin(f * 0.5 + j)) * 0.05, p[2] + s * ((1 - k) * 15 + home)]; };
    const idleOn = within(f, B.hired - 4, B.scream - 2) || within(f, B.forty2 + 2, B.hoot - 2) || within(f, B.worked, B.for), scrOn = within(f, B.scream - 2, B.delhi) || within(f, B.hoot - 2, B.worked) || within(f, B.so3 + 2, B.fourteen - 6);
    menIdle.show(idleOn); menScream.show(scrOn);
    if (idleOn) menIdle.update(cam, slide(f < B.this ? hookIn : fortyIn), 2.2);
    if (scrOn) menScream.update(cam, slide(1), 2.2);
    // the monkey mass
    const macOn = within(f, B.delhi - 6, B.they1 + 10) || within(f, B.temp + 8, B.for + 4); macC.show(macOn);
    if (macOn) macC.update(cam, (p, j): V3 => { const k = f < B.they1 + 10 ? 1 : ramp(f, B.temp + 8 + (j % 6) * 2, B.temp + 16 + (j % 6) * 2); return k <= 0 ? HIDE : [p[0], p[1] - (1 - k) * 3 + Math.abs(Math.sin(f * 0.4 + j * 1.7)) * 0.1, p[2]]; }, 3);
    // patrol + flee
    const patOn = within(f, B.about - 2, B.then + 8); patC.show(patOn); hanC.show(patOn); fleeC.show(patOn);
    if (patOn) { const px = patX(f); const mv = (p: V3, j: number): V3 => [px + p[0], Math.abs(Math.sin(f * 0.42 + j * 1.3)) * 0.07, p[2]]; patC.update(cam, mv, 3); hanC.update(cam, mv, 3);
      fleeC.update(cam, (p, j): V3 => [p[0] + Math.max(0, f - B.thirty) * 0.36 * (1 + (j % 3) * 0.25), Math.abs(Math.sin(f * 0.7 + j)) * 0.5, p[2]], 3.5); }
    const firedOn = within(f, B.then, B.see + 6); firedC.show(firedOn);
    if (firedOn) firedC.update(cam, (p, j): V3 => [p[0] + (f - B.then) * 0.03, Math.abs(Math.sin(f * 0.3 + j * 1.3)) * 0.04, p[2]], 2.6);
    // the city
    cityC.update(cam, (p, j): V3 => { const dir = j % 2 ? 1 : -1, x = ((p[0] + 112 + dir * f * 0.03) % 250 + 250) % 250 - 112; for (const [zx, zz, r, a, b] of ZONES) if (f >= a && f < b && Math.hypot(x - zx, p[2] - zz) < r) return HIDE; return [x, Math.abs(Math.sin(f * 0.3 + j * 2.1)) * 0.035, p[2]]; }, 3.2);
    const sumOn = within(f, B.for - 2, B.so3 + 10); delC.show(sumOn); if (sumOn) delC.update(cam, (p, j): V3 => [p[0], Math.abs(Math.sin(f * 0.2 + j)) * 0.03, p[2]], 3);
    const early = f < B.so1; platC.show(false); offC.show(early); if (early) offC.update(cam, undefined, 2.4);
    const feedOn = within(f, B.nobody, B.then + 8); feedC.show(feedOn); if (feedOn) feedC.update(cam, undefined, 2.6);
    const sitOn = within(f, B.officials - 2, B.so3 + 6); sitC.show(sitOn); if (sitOn) sitC.update(cam, (p, j): V3 => [p[0], p[1] + Math.abs(Math.sin(f * 0.3 + j * 2)) * 0.04, p[2]], 1.5);
  };
  return { update };
};
