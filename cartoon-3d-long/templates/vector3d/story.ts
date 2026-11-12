// Story timeline for "Why 14,000 Men Guarded a Hedge": one camera through one world, everything keyed to spoken words
// (beats.json from ~/great-hedge-short/gen_timeline.py). Per frame: camera, light, world state, every rigged actor's position and pose.
import BEATS from "./beats.json";
import { V3, LIGHTS, Light, mixLight, CAMEL, POST2, BANK, LON, CON, EZ } from "./world";
import { RigPose, GEST, idle, walk, over, talkAt, blinkAt, mix } from "./rig";
import { QPose } from "./cast";

export const B = BEATS as Record<string, number>;
export const TOTAL = B.total;
const cl = (x: number) => Math.min(1, Math.max(0, x));
const ss = (x: number) => { const t = cl(x); return t * t * (3 - 2 * t); };
export const ramp = (f: number, a: number, b: number) => ss((f - a) / Math.max(1, b - a));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lv = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const in_ = (f: number, a: number, b: number) => f >= a && f < b;

/* ================= CAMERA ================= */
type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Key = { f: number; pos: V3; look: V3; fov: number; roll?: number; cut?: boolean };
const P2 = POST2.x, BX = 36.2;
export const KEYS: Key[] = [
  // HOOK: a drone flies along the line: thousands of saluting guards both sides of the hedge, all the way to the horizon
  { f: 0, pos: [5.0, 3.0, 8.2], look: [-14, 2.0, 2.0], fov: 54, roll: 0.03 },
  { f: B.day - 4, pos: [12, 15, 13], look: [-70, 2, 0], fov: 54, roll: -0.02 },
  // every day and every night: a time-lapse (sun sets ahead, moon, dawn) while the drone glides lower along the line
  { f: B.night, pos: [6, 14, 9], look: [-80, 4, 0], fov: 54, roll: -0.03 },
  { f: B.guarding + 4, pos: [-8, 7, 9], look: [-60, 3, 1], fov: 54, roll: 0.02 },
  // one giant hedge: a low-angle reveal from behind the villagers, tilting up the wall of thorns
  { f: B.hedge - 2, pos: [-19.8, 0.45, 5.6], look: [-22.4, 3.6, 0.6], fov: 62, roll: 0.04 },
  { f: B.thorns + 6, pos: [-20.2, 0.4, 5.0], look: [-23.0, 4.6, 0.4], fov: 62, roll: 0.06 },
  { f: B.line + 2, pos: [-20.6, 1.2, 4.6], look: [-23.2, 6.0, -0.6], fov: 60, roll: 0.02 },
  { f: B.aslong - 3, pos: [-21.0, 3.2, 6.0], look: [-24, 60, -30], fov: 62 },
  // as long as London (cut hidden in the sky): tilt down on the clock tower where the hedge begins
  { f: B.aslong - 2, cut: true, pos: [LON.x + 20, 6, EZ - 22], look: [LON.x + 4, 70, EZ + 20], fov: 60 },
  { f: B.london - 2, pos: [LON.x + 26, 4.0, EZ - 20], look: [LON.x - 2, 22, EZ + 8], fov: 56, roll: 0.03 },
  { f: B.london + 8, pos: [LON.x + 34, 12, EZ - 24], look: [LON.x + 70, 4, EZ], fov: 56, roll: -0.04 },
  // to: a fast flight along the hedge over hills, a strait and snowy mountains
  { f: B.const - 2, pos: [CON.x - 60, 24, EZ - 26], look: [CON.x + 10, 8, EZ + 4], fov: 58, roll: -0.06 },
  // Constantinople: low-angle reveal of the domes and minarets where the hedge ends, at sunset
  { f: B.const + 8, pos: [CON.x - 46, 3.0, EZ - 30], look: [CON.x + 12, 16, EZ + 16], fov: 56, roll: 0.03 },
  { f: B.posts - 4, pos: [CON.x - 40, 2.6, EZ - 26], look: [CON.x + 12, 19, EZ + 16], fov: 54, roll: -0.02 },
  { f: B.posts - 3, pos: [CON.x - 40, 3.2, EZ - 26], look: [CON.x - 20, 90, EZ - 30], fov: 60 },
  // guard posts every single mile (cut hidden in the sky): down from the sky over the line and its towers
  { f: B.posts - 2, cut: true, pos: [14, 30, 30], look: [-10, 60, -20], fov: 58 },
  { f: B.posts + 14, pos: [12, 22, 26], look: [-70, 0, -8], fov: 56, roll: 0.03 },
  { f: B.mile + 8, pos: [9, 17, 20], look: [-50, 0, -2], fov: 56, roll: -0.02 },
  // hunting for salt: swoop down into a close-up of the sack as the lathi pokes it and the salt pours out
  { f: B.hunting + 4, pos: [1.6, 1.25, 7.0], look: [-0.4, 0.8, 3.8], fov: 48 },
  { f: B.salt1 + 6, pos: [1.3, 1.0, 6.4], look: [-0.3, 0.7, 3.9], fov: 46, roll: 0.03 },
  { f: B.salt1 + 40, pos: [2.0, 1.4, 6.6], look: [-0.4, 1.2, 3.2], fov: 48, roll: -0.01 },
  { f: B.taxed + 10, pos: [2.4, 1.65, 7.0], look: [-0.1, 1.55, 3.0], fov: 48, roll: 0.015 },
  // up and over the hedge to the far side: smugglers creeping in with sacks
  { f: B.smugglers + 4, pos: [5.0, 6.2, 3.0], look: [8, 1.0, -9], fov: 54 },
  { f: B.sneak + 6, pos: [3.6, 2.1, -4.4], look: [7.4, 1.2, -13], fov: 52, roll: -0.01 },
  // track along the far side to Hume and his new row
  { f: B.hume + 4, pos: [17.6, 1.8, -15.2], look: [17.4, 2.3, -5], fov: 52 },
  { f: B.thick + 10, pos: [18.4, 2.4, -16.2], look: [17.6, 2.8, -4], fov: 56, roll: 0.015 },
  { f: B.camel - 12, pos: [18.4, 1.75, -13.8], look: [17.7, 2.1, -5], fov: 50 },
  // the camel and the thorns
  { f: B.thornsC + 6, pos: [31.6, 1.9, -11.0], look: [30.9, 2.1, 0], fov: 50 },
  { f: B.crunchy - 4, pos: [31.4, 2.1, -9.9], look: [31.0, 2.3, 0], fov: 46, roll: -0.02 },
  { f: B.crunchy + 12, pos: [31.0, 2.0, -9.6], look: [30.6, 2.2, 0], fov: 47, roll: 0.01 },
  // crane up over the breach and come down on the near side as the camels burst through
  { f: B.drove, pos: [33.5, 7.8, -4], look: [36.5, 1.0, 6], fov: 56 },
  { f: B.straight - 22, pos: [37.6, 6.4, 7.5], look: [36.2, 1.4, 0], fov: 56 },
  { f: B.straight - 6, pos: [39.6, 2.2, 13.0], look: [36.2, 1.9, 1], fov: 54, roll: 0.02 },
  { f: B.then + 4, pos: [39.0, 2.0, 12.0], look: [36.4, 1.8, 2], fov: 52 },
  // high side view: sacks fly over the top to the catchers
  { f: B.threw - 4, pos: [38.4, 4.8, 10.8], look: [41.0, 1.7, -1], fov: 54 },
  { f: B.overtop + 16, pos: [39.4, 4.2, 10.2], look: [41.4, 1.6, -1], fov: 52, roll: -0.02 },
  // the tally board
  { f: B.n2 - 2, pos: [P2 + 1.4, 1.95, 10.6], look: [P2 + 0.5, 2.15, 4.4], fov: 50 },
  { f: B.n3 + 2, pos: [P2 + 0.6, 1.9, 9.4], look: [P2 + 0.3, 2.15, 4.4], fov: 48, roll: -0.015 },
  { f: B.n6 + 12, pos: [P2 + 1.0, 2.0, 8.6], look: [P2 + 0.1, 2.2, 4.4], fov: 46, roll: 0.02 },
  // Wait: pull back into the night, sacks flying all along the line
  { f: B.single2, pos: [P2 + 3.5, 3.0, 15.0], look: [P2 - 3, 3.2, 0], fov: 54 },
  { f: B.gotover + 10, pos: [P2 + 6, 5.5, 20.0], look: [P2 - 8, 3.6, 0], fov: 56, roll: -0.02 },
  // x-ray: salt is water
  { f: B.see + 16, pos: [58, 15, 30], look: [32, 0.5, 0], fov: 52 },
  { f: B.cheap, pos: [52, 12, 30], look: [33, 0.8, 0], fov: 52, roll: -0.02 },
  { f: B.pours + 10, pos: [55, 13, 27], look: [32, 0.8, 0], fov: 50, roll: 0.02 },
  { f: B.never - 4, pos: [60, 7.0, 0], look: [22, 1.2, 0], fov: 52 },
  { f: B.y1879 + 6, pos: [59, 6.8, 0], look: [22, 1.2, 0], fov: 50 },
  { f: B.evened + 34, pos: [55, 12, 26], look: [32, 0.8, 0], fov: 52 },
  // everyone walks away from the post
  { f: B.same + 24, pos: [P2 + 2.4, 1.9, 12.5], look: [P2 - 1.5, 1.9, 3.5], fov: 54 },
  { f: B.everyone, pos: [P2 + 0.6, 1.8, 11.6], look: [P2 - 2.0, 1.9, 3.5], fov: 53, roll: -0.015 },
  { f: B.walked + 8, pos: [P2 + 2.0, 2.0, 12.0], look: [P2 - 1.5, 2.0, 3.5], fov: 52 },
  { f: B.century - 1, pos: [P2 + 2.0, 2.2, 12.0], look: [P2 - 4, 40, -20], fov: 60 },
  // a century later: down from the same sky onto the fields
  { f: B.century, cut: true, pos: [P2 + 1.0, 2.4, 14.5], look: [P2 - 5, 40, -20], fov: 60 },
  { f: B.century + 14, pos: [P2 + 0.2, 2.1, 15.0], look: [BANK.x - 2.5, 3.0, 4], fov: 54 },
  { f: B.writer + 6, pos: [BANK.x + 1.8, 1.8, 15.0], look: [BANK.x - 1.8, 1.8, 5], fov: 52 },
  { f: B.greatest, pos: [BANK.x + 0.6, 1.9, 12.5], look: [BANK.x - 1.0, 1.7, 3], fov: 52, roll: -0.015 },
  { f: B.allhe - 4, pos: [BANK.x + 1.7, 1.75, 7.6], look: [BANK.x + 0.9, 1.5, 0.5], fov: 52 },
  { f: B.built, pos: [BANK.x + 1.5, 1.65, 6.2], look: [BANK.x + 1.3, 1.5, 0.2], fov: 52, roll: 0.015 },
  { f: B.total, pos: [BANK.x + 1.5, 1.6, 5.5], look: [BANK.x + 1.45, 1.5, 0], fov: 52 },
];
export const camAt = (f: number): Cam => {
  let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1].f <= f) i++;
  const a = KEYS[i], b = KEYS[i + 1];
  if (b.cut && f < b.f) return { pos: a.pos, look: a.look, fov: a.fov, roll: a.roll ?? 0 };
  const t = ss((f - a.f) / Math.max(1, b.f - a.f));
  const pos = add(lv(a.pos, b.pos, t), [Math.sin(f / 41) * 0.22, Math.sin(f / 33) * 0.12, Math.sin(f / 47) * 0.18]);
  const look0 = lv(a.look, b.look, t), dist = Math.hypot(look0[0] - pos[0], look0[1] - pos[1], look0[2] - pos[2]);
  const yaw = (2.4 * Math.PI / 180) * Math.sin((f / 48) * Math.PI * 2 / 3.0 + 0.7), pit = (0.9 * Math.PI / 180) * Math.sin((f / 39) * Math.PI * 2 / 3.0);
  const look: V3 = [look0[0] + Math.cos(f / 61) * dist * yaw, look0[1] + dist * pit, look0[2] + Math.sin(f / 61) * dist * yaw];
  return { pos, look, fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll ?? 0, b.roll ?? 0, t) };
};

/* ================= LIGHT ================= */
const LK: [number, string, number][] = [[0, "day", 0], [B.day, "tlDusk", 18], [B.night - 4, "tlNight", 10], [B.guarding, "dawn", 8], [B.guarding + 9, "day", 10], [B.aslong - 2, "day", 0], [B.const + 2, "golden", 8], [B.posts - 2, "day", 0], [B.wait, "night", 24], [B.see, "xray", 14], [B.same, "golden", 24], [B.century, "haze", 0]];
export const lightAt = (f: number): { l: Light; key: string } => {
  let i = 0; while (i < LK.length - 1 && LK[i + 1][0] <= f) i++;
  const cur = LK[i], prev = LK[Math.max(0, i - 1)];
  const k = cur[2] ? cl((f - cur[0]) / cur[2]) : 1;
  return { l: mixLight(LIGHTS[prev[1]], LIGHTS[cur[1]], ss(k)), key: cur[1] };
};

/* ================= WORLD STATE ================= */
export type SackState = { pos: V3; rot: number; vis: boolean };
const arc = (a: V3, b: V3, h: number, t: number): V3 => { const p = lv(a, b, t); return [p[0], p[1] + Math.sin(Math.PI * t) * h, p[2]]; };
export const worldAt = (f: number) => {
  const era = f >= B.century ? 1998 : 1870;
  const grow = 0.15 + 0.85 * ramp(f, B.bigger - 4, B.thick + 8);
  const water = in_(f, B.see, B.same) ? (() => { const ev = ramp(f, B.evened - 6, B.evened + 30); const fill = ramp(f, B.see, B.see + 24); const hA = lerp(0.5, 1.8, ev) * fill, hB = lerp(3.1, 1.8, ev) * fill;
    const flow = ramp(f, B.pours - 12, B.pours + 4) * lerp(1, 0.45, ramp(f, B.holes - 4, B.holes + 14)) * (1 - ramp(f, B.evened, B.evened + 24)); return [Math.max(0.02, hA), Math.max(0.02, hB), flow] as [number, number, number]; })() : undefined;
  const coinsK = ramp(f, B.cheap - 6, B.cheap + 6);
  const tally = f < B.n3 ? "2,000" : f < B.n6 ? "3,000" : "6,000";
  const tallyPop = Math.max(...[B.n2, B.n3, B.n6].map((b) => (f >= b && f < b + 8 ? 1 - (f - b) / 8 : 0)));
  const breachGone = f >= B.straight - 4;
  // burst lumps: 18 leaf clumps flung out of the breach toward the near side
  const burst: (V3 | null)[] = Array.from({ length: 18 }, (_, k) => { const t = (f - (B.straight - 4)) / 24; if (t < 0 || t > 1.6 || era > 1870) return null; const a = (k * 2.4) % 6.28, sp = 2 + (k % 5) * 0.9; return [BX + Math.cos(a) * sp * t * 1.4, Math.max(0.2, 1.6 + Math.sin(a) * 1.2 + 4 * t - 5 * t * t), 1.2 + sp * t * 2.4]; });
  // flying sacks: 4 caught at the throw, then a stream all along the line at night
  const sacks: SackState[] = Array.from({ length: 16 }, (_, k) => {
    if (k < 4 && in_(f, B.threw - 8, B.guards + 6)) { const t0 = B.threw - 8 + k * 12, t = (f - t0) / 26; if (t < 0) return { pos: [0, -9, 0], rot: 0, vis: false }; const x = 40.2 + k * 0.9; const p = t >= 1 ? ([x + (k % 2 ? 1.5 : -0.2), 0.4, 4.4] as V3) : arc([x, 1.6, -3.8], [x + (k % 2 ? 1.5 : -0.2), 2.0, 4.2], 4.3, t); return { pos: p, rot: t * 7, vis: true }; }
    if (in_(f, B.wait + 6, B.see)) { const per = 30, t = (((f + k * 11) % per) / per); const x = 26 + k * 2.1; return { pos: arc([x, 1.6, -4], [x + 0.5, 0.4, 5.2], 4.6, t), rot: t * 8 + k, vis: true }; }
    return { pos: [0, -9, 0], rot: 0, vis: false };
  });
  const lastBush = 1 - ramp(f, B.find - 6, B.find + 2);
  const salt = f >= B.hunting - 10 && f < B.smugglers ? (f - (B.salt1 - 8)) / 30 : -1;
  const crowd = f < B.guarding + 8 || in_(f, B.posts - 2, B.hunting + 4);
  return { salt, crowd, era, grow, water, coinsK, tally, tallyPop, breachGone, burst, sacks, lastBush, xray: in_(f, B.see, B.same) ? ramp(f, B.see, B.see + 14) * (1 - ramp(f, B.same - 10, B.same)) : 0 };
};

/* ================= CAST ================= */
export type ActorDef = { id: string; kind: "person" | "quad"; who: string; h: number; res: number };
const p = (id: string, who: string, h = 1.85, res = 0.6): ActorDef => ({ id, kind: "person", who, h, res });
const q = (id: string, res = 0.55): ActorDef => ({ id, kind: "quad", who: "camel", h: 1.7, res });
export const ACTORS: ActorDef[] = [
  p("gA", "guard", 1.85, 0.9), p("gB", "guard2", 1.9, 0.8), p("gC", "guard3", 1.8, 0.8), p("gD", "guard"), p("gE", "guard2", 1.9), p("gF", "guard3", 1.8),
  p("sA", "smug1", 1.9, 0.7), p("sB", "smug2", 1.88, 0.7), p("sC", "smug3"), p("sD", "smug4"),
  q("cA", 0.9), q("cB", 0.6), q("cC"), q("cD"),
  p("hume", "hume", 1.95, 0.9), p("writer", "writer", 1.9, 0.9),
  p("farmer", "farmer"), p("vendor", "vendor", 1.85, 0.75), p("wRed", "womanRed", 1.7), p("wTeal", "womanTeal", 1.7), p("wGold", "womanGold", 1.7), p("boy", "boy", 1.2), p("girl", "girl", 1.15),
  p("wk1", "worker1", 1.85, 0.7), p("wk2", "worker2", 1.85, 0.7),
];
export type ActorState = { pos: V3; pose: RigPose | QPose };
const I = (f: number, seed: number, o: RigPose = {}): RigPose => ({ ...idle(f, seed), ...o });
const Wk = (f: number, seed: number, face: number, sp = 300, o: RigPose = {}): RigPose => over(walk(f, sp, face, seed), o);
const SALUTE: RigPose = { front: true, R: { sh: 0, el: 0, hand: "open", wr: -70, at: [150, -540] }, L: { sh: 8, el: -10, hand: "grip" }, propL: "lathi", expr: "fierce" };
const LATHI: RigPose = { L: { sh: 8, el: -10, hand: "grip" }, propL: "lathi" };
const CARRY: RigPose = { R: { sh: 0, el: 0, hand: "grip", at: [190, -420] }, L: { sh: 10, el: -10 }, propR: "sack", expr: "smug", front: true };
const CATCH: RigPose = { L: { sh: 150, el: 10, hand: "open" }, R: { sh: 150, el: 10, hand: "open" }, expr: "thrilled", front: true };
const LANTERN: RigPose = { R: { sh: 10, el: -20, hand: "grip" }, propR: "lantern" };
const SAPLING: RigPose = { R: { sh: 0, el: 0, hand: "grip", at: [160, -300] }, propR: "sapling", front: true };
const pt = (x: number, z: number, y = 0): V3 => [x, y, z];
const path = (f: number, a: number, b: number, A: V3, Bp: V3): V3 => lv(A, Bp, cl((f - a) / Math.max(1, b - a)));
const talk = (f: number, a: number, b: number, seed: number) => (in_(f, a, b) ? talkAt(f, seed) : 0);
const cam = (f: number, o: QPose = {}): QPose => ({ chew: 1, blink: blinkAt(f, o.look ?? 3), ...o });

export const castAt = (f: number): Record<string, ActorState> => {
  const S: Record<string, ActorState> = {};
  const put = (id: string, pos: V3, pose: RigPose | QPose) => { S[id] = { pos, pose }; };
  if (f < B.smugglers + 10) {
    // HOOK + gate: the saluting row, the queue at the boom, the salt check
    const gate = f >= B.hunting;
    put("gA", pt(1.2, 3.6), gate ? I(f, 1, { ...GEST.hips, expr: "smug", look: -0.4 }) : I(f, 1, { ...SALUTE, look: -0.2 }));
    put("gB", gate ? pt(0.8, 3.3) : pt(-0.8, 3.4), gate ? (f < B.taxed ? I(f, 2, { ...GEST.pointL, expr: "shout", mouth: talk(f, B.salt1 - 6, B.salt1 + 10, 2) }) : I(f, 2, { R: { sh: 70, el: 6, hand: "open", wr: 20 }, ...LATHI, expr: "smug", look: -0.6 })) : I(f, 2, { ...SALUTE }));
    put("gC", pt(-2.8, 3.3), I(f, 3, { ...SALUTE, expr: "worried" })); put("gD", pt(-5.0, 3.2), I(f, 4, { ...SALUTE })); put("gE", pt(-7.4, 3.1), I(f, 5, { ...SALUTE })); put("gF", pt(-10, 3.0), I(f, 6, { ...SALUTE }));
    if (!in_(f, B.guarding, B.aslong)) put("vendor", gate ? pt(-1.3, 2.9) : path(f, 0, B.hunting, pt(-6, 9), pt(-1.4, 4.4)), gate ? I(f, 10, f < B.taxed ? { ...GEST.hug, expr: "shocked", look: 0.6 } : { expr: "worried", look: 0.6 }) : Wk(f, 10, 1, 260, CARRY));
    put("wTeal", pt(3.8, 6.2), I(f, 7, { expr: "surprised", look: -0.6 })); put("boy", gate ? pt(-3.2, 7.2) : pt(0.6, 5.6), I(f, 8, { ...GEST.pointL, expr: "laugh" }));
    put("farmer", pt(-3.8, 7.6), I(f, 9, { expr: "grumpy", R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" })); put("wGold", path(f, 0, 300, pt(-9, 11), pt(-2, 11.5)), Wk(f, 11, 1, 220));
    put("girl", pt(-1.5, 9.8), I(f, 12, { expr: "happy", look: -0.5 })); put("wRed", pt(-2.6, 5.4), I(f, 13, { expr: "worried", look: 0.6 }));
    if (in_(f, B.guarding, B.aslong)) {
      for (const id of ["gA", "gB", "gC", "gD", "gE", "gF", "wRed"]) delete S[id];
      // the low-angle reveal: villagers in the foreground stare up at the wall of thorns
      const up = (seed: number, o: RigPose = {}): RigPose => I(f, seed, { expr: "surprised", look: -0.7, tilt: -14, nod: -10, ...o });
      put("boy", pt(-21.5, 3.15), up(80, { ...GEST.pointUp })); put("girl", pt(-20.85, 3.55), up(81, { expr: "shocked" })); put("wTeal", pt(-25.2, 2.9), up(82, { ...GEST.hug }));
      put("farmer", pt(-25.6, 4.6), up(83, { R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" })); put("vendor", pt(-27.0, 5.2), up(84, { ...GEST.shrug, expr: "worried" })); put("wGold", pt(-24.6, 5.4), up(85, {}));
    }
  }
  if (in_(f, B.smugglers - 20, B.hume + 20)) {
    // far side: smugglers creep in toward the hedge, camels at the camp
    const cr = (k: number): RigPose => ({ ...CARRY, crouch: 0.35, expr: "smug", look: k % 2 ? 0.7 : -0.7, lean: 6 });
    put("sA", path(f, B.smugglers - 20, B.hume, pt(7.0, -13), pt(7.4, -8.0)), Wk(f, 14, 1, 160, cr(0)));
    put("sB", path(f, B.smugglers - 20, B.hume, pt(10.4, -14), pt(10.2, -8.8)), Wk(f, 15, -1, 160, cr(1)));
    put("sC", path(f, B.smugglers - 20, B.hume, pt(5.0, -17), pt(5.6, -11.5)), Wk(f, 16, 1, 160, cr(2)));
    put("sD", path(f, B.smugglers - 20, B.hume, pt(12.4, -18), pt(12.2, -12.6)), Wk(f, 17, -1, 160, cr(3)));
    put("cB", pt(3.6, -13), cam(f, { expr: "happy", face: 1, load: true })); put("cC", pt(14.2, -14.5), cam(f, { expr: "deadpan", face: -1, load: true }));
  }
  if (in_(f, B.boss - 30, B.camel - 4)) {
    // Hume grows the hedge
    const smug = f >= B.nothing - 4;
    put("hume", pt(17.8, -9.4), I(f, 18, smug ? { ...GEST.hips, expr: "smug", look: 0.3 } : f >= B.bigger - 6 ? { ...GEST.cheer, expr: "thrilled" } : { ...GEST.pointR, expr: "happy", mouth: talk(f, B.boss, B.bigger, 18) }));
    put("wk1", pt(14.6, -8.8), I(f, 19, { ...SAPLING, expr: f >= B.bigger ? "surprised" : "happy", look: 0.4 })); put("wk2", pt(21.0, -8.9), I(f, 20, { ...SAPLING, expr: f >= B.bigger ? "shocked" : "worried", look: -0.4 }));
    put("gD", pt(23.6, -11.8), I(f, 21, { ...SALUTE })); put("sC", path(f, B.boss - 30, B.camel, pt(10, -17.5), pt(15, -17.5)), Wk(f, 22, 1, 200, CARRY));
    put("sD", pt(12.2, -14.2), I(f, 23, { ...GEST.shrug })); put("cC", pt(25.6, -17), cam(f, { expr: "deadpan", face: -1, load: true }));
    put("farmer", pt(20.6, -14.6), I(f, 24, { expr: "laugh", R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" }));
  }
  if (in_(f, B.camel - 30, B.then)) {
    // the camel tastes the thorns, then the herd drives through the breach
    const through = cl((f - (B.straight - 18)) / 50);
    const say = in_(f, B.crunchy - 2, B.crunchy + 10);
    if (f < B.first) put("cA", pt(CAMEL.x, CAMEL.z - 1.6), cam(f, { expr: say ? "shout" : f >= B.oneword ? "deadpan" : "smug", face: -1, look: f >= B.oneword ? -0.5 : 0.8, jaw: say ? 0.9 : 0, headA: f < B.oneword ? -14 : 0, chew: say ? 0 : 1 }));
    else put("cA", lv(pt(BX - 0.4, -5.5), pt(BX - 0.8, 7.5), through), cam(f, { expr: "smug", face: -1, ph: (f / 16) * Math.PI * 2, stride: 70, load: true }));
    put("cB", lv(pt(BX + 1.4, -8.5), pt(BX + 1.6, 5.0), cl((f - (B.straight - 10)) / 50)), cam(f, { expr: "happy", face: 1, ph: (f / 15) * Math.PI * 2, stride: 70, load: true }));
    put("cD", lv(pt(BX - 1.4, -11), pt(BX - 2.2, 3.0), cl((f - (B.straight - 2)) / 50)), cam(f, { expr: "deadpan", face: -1, ph: (f / 17) * Math.PI * 2, stride: 70, load: true }));
    put("sA", f < B.first ? pt(27.2, -8.2) : lv(pt(BX + 0.6, -7), pt(BX + 0.2, 8.6), cl((f - (B.straight - 14)) / 50)), f < B.first ? I(f, 25, { ...GEST.laugh }) : Wk(f, 25, 1, 380, { ...GEST.cheer, expr: "thrilled" }));
    put("sB", f < B.first ? pt(32.6, -10.6) : lv(pt(BX - 1.8, -9), pt(BX - 3.0, 7.4), cl((f - (B.straight - 6)) / 50)), f < B.first ? I(f, 26, { ...CARRY, look: -0.4 }) : Wk(f, 26, -1, 380, CARRY));
    if (f >= B.first) { put("wTeal", pt(40.2, 9.2), I(f, 27, { expr: f >= B.straight ? "shocked" : "neutral", look: -0.6, ...(f >= B.straight ? GEST.hug : {}) })); put("boy", pt(38.6, 10.6), I(f, 28, f >= B.straight ? { ...GEST.cheer } : { expr: "happy" }));
      put("farmer", pt(32.4, 10.2), I(f, 29, { expr: f >= B.straight ? "surprised" : "neutral", look: 0.6, R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" })); put("gE", pt(42.0, 7.8), I(f, 30, { ...LATHI, expr: f >= B.straight ? "shocked" : "neutral", look: -0.7 }));
      put("vendor", pt(31.0, 13.5), Wk(f, 31, 1, 200)); put("wGold", pt(43.5, 12.5), I(f, 32, { ...GEST.pointL, expr: "laugh" })); }
  }
  if (in_(f, B.then - 10, B.wait)) {
    // over the top: catchers on the near side, the guards dozing at the post
    put("sA", pt(40.4, 4.4), I(f, 33, f >= B.threw - 6 ? CATCH : { expr: "smug", look: -0.5 })); put("sC", pt(42.6, 4.7), I(f, 34, f >= B.threw ? CATCH : { expr: "happy" }));
    put("gA", pt(46.4, 6.4), I(f, 35, { expr: "content", blink: 1, ...LATHI, tilt: 12 })); put("gB", pt(47.6, 5.6), I(f, 36, { expr: "content", blink: 1, tilt: -10 }));
    put("cA", pt(37.0, 8.0), cam(f, { expr: "deadpan", face: 1, look: 0.5, load: true })); put("wRed", pt(44.0, 10.4), I(f, 37, { expr: "surprised", ...GEST.pointL }));
    put("girl", pt(42.0, 11.0), I(f, 38, { expr: "laugh" })); put("vendor", pt(39.5, 11.8), I(f, 39, { ...GEST.laugh }));
    // tally board
    if (f >= B.guards - 10) {
      const chalk = in_(f, B.n2 - 6, B.n2 + 4) || in_(f, B.n3 - 6, B.n3 + 4) || in_(f, B.n6 - 6, B.n6 + 4);
      put("gC", pt(P2 + 1.7, 5.7), I(f, 40, { R: { sh: chalk ? 140 : 110, el: -30, hand: "grip" }, expr: f >= B.n6 ? "shocked" : "worried", look: -0.8, front: true }));
      put("gD", pt(P2 - 1.6, 5.6), I(f, 41, { ...LATHI, expr: f >= B.n3 ? "surprised" : "neutral", look: 0.6 })); put("gF", pt(P2 + 2.8, 6.4), I(f, 42, { ...GEST.hug, expr: "worried" }));
      put("farmer", pt(P2 - 3.2, 8.4), I(f, 43, { expr: "laugh", R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" })); put("wTeal", pt(P2 + 4.2, 9.0), I(f, 44, { expr: "surprised" }));
      put("boy", pt(P2 - 0.8, 8.8), I(f, 45, { ...GEST.cheer })); put("wGold", pt(P2 + 3.0, 11.4), Wk(f, 46, -1, 200));
    }
  }
  if (in_(f, B.wait - 4, B.see)) {
    // night: lanterns, everyone staring up at sacks flying all along the line
    put("gC", pt(P2 - 1.0, 5.6), I(f, 47, { ...LANTERN, expr: "shocked", look: -0.2, tilt: -10 })); put("gD", pt(P2 - 5.5, 6.4), I(f, 48, { ...LANTERN, expr: "surprised", ...GEST.pointUp }));
    put("gF", pt(P2 + 2.6, 6.8), I(f, 49, { ...LANTERN, expr: "worried" })); put("gA", pt(P2 - 9.5, 6.0), I(f, 50, { ...LANTERN, expr: "shocked" })); put("gB", pt(P2 - 13, 6.6), I(f, 51, { ...LANTERN, expr: "worried", ...GEST.hug }));
    put("sA", pt(P2 - 7.6, 4.2), I(f, 52, CATCH)); put("sC", pt(P2 - 16, 4.6), I(f, 53, CATCH));
  }
  if (in_(f, B.see, B.same)) {
    put("gC", pt(P2 - 1.0, 5.6), I(f, 54, { expr: "surprised", look: -0.4 })); put("sA", pt(30, -7), I(f, 55, { ...CARRY }));
  }
  if (in_(f, B.same, B.century)) {
    // same price on both sides: everyone just walks away
    const go = (k: number) => cl((f - B.everyone - k * 4) / 70);
    put("gA", lv(pt(P2 - 1.5, 5.2), pt(P2 - 9, 7.4), go(0)), go(0) > 0 ? Wk(f, 56, -1, 240, LATHI) : I(f, 56, { ...GEST.shrug }));
    put("gB", lv(pt(P2 + 0.8, 5.4), pt(P2 + 7, 7.6), go(1)), go(1) > 0 ? Wk(f, 57, 1, 240, LATHI) : I(f, 57, { ...GEST.shrug }));
    put("gC", lv(pt(P2 - 3.4, 6.6), pt(P2 - 10, 9.6), go(2)), go(2) > 0 ? Wk(f, 58, -1, 240) : I(f, 58, { expr: "happy" }));
    put("gD", lv(pt(P2 + 2.6, 6.8), pt(P2 + 9, 9.6), go(3)), go(3) > 0 ? Wk(f, 59, 1, 240) : I(f, 59, { expr: "content" }));
    put("sA", lv(pt(P2 - 5, 4.8), pt(P2 - 12, 4.8), go(1)), Wk(f, 60, -1, 220, { ...CARRY, expr: "happy" })); put("cA", lv(pt(P2 + 5.5, 4.6), pt(P2 + 14, 4.6), go(2)), cam(f, { expr: "smug", face: 1, ph: (f / 16) * Math.PI * 2, stride: 60 }));
    put("wTeal", pt(P2 + 3.6, 10), I(f, 61, { expr: "laugh" })); put("boy", pt(P2 - 3.2, 7.4), I(f, 62, { ...GEST.wave })); put("farmer", pt(P2 - 3.5, 10.8), I(f, 63, { expr: "content", R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" }));
  }
  if (f >= B.century) {
    // 1998: the writer walks the fields to the last bank of earth; the camel eats the last bush
    const onBank = f >= B.allhe - 6;
    const step = cl((f - B.through2 + 10) / 20);
    const wpos: V3 = !onBank ? path(f, B.century, B.allhe - 6, pt(BANK.x - 4.2, 9.5), pt(BANK.x, 1.0, 0.67)) : lv(pt(BANK.x, 1.0, 0.67), pt(BANK.x + 0.4, -1.0, 0.67), step);
    const shrug = f >= B.nowb;
    put("writer", wpos, !onBank ? Wk(f, 64, 1, 220, { L: { sh: 60, el: -40, hand: "grip" }, R: { sh: 60, el: -40, hand: "grip" }, propBoth: "map", front: true, expr: "happy" })
      : step > 0 && step < 1 ? Wk(f, 64, 1, 300, { expr: "smug" }) : I(f, 64, shrug ? { ...GEST.shrug, expr: "smug", look: 0.2 } : f >= B.dirt ? { expr: "surprised", look: -0.2, L: { sh: 60, el: -40, hand: "grip" }, R: { sh: 60, el: -40, hand: "grip" }, propBoth: "map", front: true } : { ...GEST.pointL, expr: "thrilled" }));
    const munch = in_(f, B.find - 8, B.find + 2);
    put("cA", pt(BANK.x + 3.3, -2.5, 0), cam(f, { expr: f >= B.find + 2 ? "happy" : "deadpan", face: -1, look: f >= B.find + 2 ? 0.5 : -0.6, jaw: munch ? 0.7 : 0, chew: munch ? 0 : 1, headA: munch ? 14 : 0 }));
    put("farmer", path(f, B.century, B.total, pt(BANK.x - 5.6, 5.8), pt(BANK.x - 4.6, 5.4)), I(f, 65, { expr: f >= B.through2 ? "laugh" : "neutral", look: 0.6, R: { sh: 14, el: -10, hand: "grip" }, propR: "cane" }));
    put("wGold", path(f, B.century, B.total, pt(BANK.x + 9, 9), pt(BANK.x + 3, 9.4)), Wk(f, 66, -1, 200));
    put("boy", pt(BANK.x - 1.6, 5.8), I(f, 67, f >= B.through2 ? { ...GEST.laugh } : { ...GEST.cheer }));
    put("girl", pt(BANK.x - 3.4, 7.8), I(f, 68, { expr: "laugh", look: -0.4 })); put("wTeal", path(f, B.century, B.total, pt(BANK.x - 2, -9.5), pt(BANK.x + 3, -9.5)), Wk(f, 69, 1, 160));
    put("vendor", pt(BANK.x + 2.4, -7.0), I(f, 70, { ...GEST.wave, expr: f >= B.through2 ? "laugh" : "happy" })); put("wRed", pt(BANK.x - 1.4, -8.0), I(f, 71, { expr: f >= B.find ? "laugh" : "happy", look: 0.4 }));
    put("wk1", pt(BANK.x - 0.6, -12.0), I(f, 72, { expr: "content", R: { sh: 14, el: -10, hand: "grip" }, propR: "lathi" })); put("wk2", path(f, B.century, B.total, pt(BANK.x + 5, -13), pt(BANK.x, -13)), Wk(f, 73, -1, 160));
  }
  void mix;
  return S;
};
