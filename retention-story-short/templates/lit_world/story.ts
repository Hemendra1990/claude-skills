// Story timeline for "The Roller Coaster You Paid to Watch": one camera through one world, everything keyed to spoken words
// (beats.json from gen_timeline.py). Per frame: camera, card poses and positions, cars along their tracks, light preset, overlays.
import * as THREE from "three";
import BEATS from "./beats.json";
import { World, LTL, FF, MOD, V3 } from "./world";

export const B = BEATS as Record<string, number>;
export const TOTAL = B.total;
const cl = (x: number) => Math.min(1, Math.max(0, x));
const ss = (x: number) => { const t = cl(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const ramp = (f: number, a: number, b: number) => ss((f - a) / Math.max(1, b - a));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lv = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

/* ---------------- camera: keys joined by smootherstep glides; holds drift so nothing ever freezes ---------------- */
type Key = { f: number; pos: V3; look: V3; fov: number; roll?: number };
const L0: V3 = [0, 7.4, -14];
export const KEYS: Key[] = [
  // hook: close on the rider paying the barker, then crane up and back to the loop and the watching crowd
  { f: 0, pos: [-0.3, 1.45, 7.0], look: [-1.0, 1.75, 1.2], fov: 58, roll: 0.03 },
  { f: B.coney - 18, pos: [0.4, 1.2, 7.3], look: [0, 6.6, -14], fov: 62, roll: -0.03 },
  // Coney Island 1901: rise to the sign, then swing right to the GALLERY sign and the people who only looked
  { f: B.gallery - 6, pos: [1.0, 3.2, 9.2], look: [0, 12.5, -14], fov: 60 },
  { f: B.look + 4, pos: [5.4, 2.4, 10.0], look: [6.3, 2.7, 1.0], fov: 50, roll: 0.02 },
  // go back six years: travel down the beach to the 1895 circle
  { f: B.circle + 4, pos: [FF.x - 0.6, 2.4, 2.6], look: [FF.x, 5.6, FF.z], fov: 60, roll: -0.02 },
  { f: B.two + 6, pos: [FF.x + 0.8, 2.0, 1.6], look: [FF.x + 0.6, 5.2, FF.z], fov: 60 },
  // they stagger off toward us
  { f: B.stagger + 14, pos: [FF.x + 4.6, 1.5, 6.2], look: [FF.x + 5.4, 1.5, 1.4], fov: 50, roll: 0.03 },
  // "Wait. A circle." close on the rider, the circle behind him
  { f: B.wait + 4, pos: [FF.x + 3.4, 1.35, 5.8], look: [FF.x + 2.4, 1.05, 1.0], fov: 48, roll: -0.02 },
  { f: B.hurting + 4, pos: [FF.x + 2.6, 1.9, 4.6], look: [FF.x + 1.6, 3.6, -2], fov: 50 },
  // plenty tried once: the empty queue, a man walks away
  { f: B.never + 10, pos: [FF.x + 9.5, 1.9, 7.5], look: [FF.x + 11.5, 1.4, 0], fov: 50 },
  // the next builders squeezed it into an oval: back up the beach to the 1901 oval
  { f: B.oval + 8, pos: [1.2, 2.0, 5.0], look: [0, 7.4, -14], fov: 60 },
  // safety inspectors: one small car
  { f: B.insp + 12, pos: [12.4, 2.7, -6.6], look: [14.2, 2.5, -12.2], fov: 44, roll: 0.02 },
  { f: B.onecar + 26, pos: [3.4, 2.6, 4.2], look: [0.6, 7.0, -14], fov: 62 },
  // hardly any riders: the crowd that cannot get on; the owners sell the view
  { f: B.riders2 + 10, pos: [-7.0, 1.7, -2.6], look: [-10.4, 1.6, -9.2], fov: 50, roll: -0.02 },
  { f: B.view + 4, pos: [0.4, 1.3, 7.6], look: [0.4, 4.6, -14], fov: 62 },
  // closed for good (night)
  { f: B.closed + 20, pos: [-0.6, 2.4, 10.5], look: [0, 12.0, -12], fov: 58, roll: 0.02 },
  // you see: the force view at the circle
  { f: B.bend + 6, pos: [FF.x, 6.0, 9.0], look: [FF.x, FF.base + FF.H * 0.55, FF.z], fov: 54 },
  { f: B.carry + 10, pos: [FF.x - 0.4, 5.2, 7.8], look: [FF.x, FF.base + FF.H * 0.5, FF.z], fov: 56 },
  { f: B.six + 10, pos: [FF.x + 0.2, 2.6, 4.4], look: [FF.x, FF.base + 1.0, FF.z], fov: 54, roll: 0.03 },
  // the fix is a teardrop
  { f: B.teardrop + 6, pos: [FF.x, 6.2, 10.5], look: [FF.x, FF.base + FF.H * 0.52, FF.z], fov: 54 },
  { f: B.fast + 14, pos: [FF.x + 0.4, 5.4, 9.6], look: [FF.x, FF.base + FF.H * 0.48, FF.z], fov: 56 },
  // 1976: today's steel teardrop (the move jumps with a flash)
  { f: B.y1976 + 2, pos: [MOD.x + 1.5, 1.4, 9.5], look: [MOD.x, 9.5, MOD.z], fov: 62 },
  { f: B.copied, pos: [MOD.x - 1.0, 2.2, 7.6], look: [MOD.x, 10.0, MOD.z], fov: 62, roll: -0.02 },
  // today: the queue, push in on the teen
  { f: B.fortune + 6, pos: [MOD.x + 1.4, 1.8, 7.8], look: [MOD.x + 0.6, 2.2, 2.4], fov: 50 },
  { f: B.watching + 6, pos: [MOD.x + 1.0, 1.4, 7.6], look: [MOD.x - 0.4, 6.0, MOD.z], fov: 58 },
  { f: B.coney2 + 4, pos: [MOD.x + 0.8, 1.45, 6.6], look: [MOD.x + 0.4, 1.15, 3.6], fov: 46 },
  { f: B.total, pos: [MOD.x + 0.75, 1.45, 6.05], look: [MOD.x + 0.4, 1.15, 3.6], fov: 44 },
];
/** frames where the camera jumps (flash) instead of gliding */
export const JUMPS = [B.y1976];
/** how long each glide takes (frames) before arriving at its key; the rest of the gap drifts slowly */
const GLIDE: Record<number, number> = {};
export const camAt = (f: number) => {
  let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1].f <= f) i++;
  const a = KEYS[i], b = KEYS[i + 1];
  if (JUMPS.includes(b.f) && f < b.f) {
    // before a jump: keep drifting at the old key
    const t = (f - a.f) / 60; return { pos: lv(a.pos, [a.pos[0] - 0.15, a.pos[1] + 0.05, a.pos[2] - 0.3], cl(t)), look: a.look, fov: a.fov, roll: a.roll ?? 0 };
  }
  const span = b.f - a.f, glide = GLIDE[b.f] ?? Math.min(span, Math.max(22, span * 0.72));
  const t0 = b.f - glide, t = f < t0 ? 0 : ss((f - t0) / glide);
  // drift during the hold part: creep 3 % toward the next key (counts as movement, keeps every frame alive)
  const hold = f < t0 ? ((f - a.f) / Math.max(1, t0 - a.f)) * 0.06 : 0.06 + t * 0.94;
  const k = f < t0 ? hold : 0.06 + 0.94 * t;
  return { pos: lv(a.pos, b.pos, k), look: lv(a.look, b.look, k), fov: lerp(a.fov, b.fov, k), roll: lerp(a.roll ?? 0, b.roll ?? 0, k) };
};

/* ---------------- light presets ---------------- */
type Light = { day: number; night: number; sun: number; sunCol: string; hemi: number; fill: number; bulb: number; fog: string; xray: number; sepia: number };
const P: Record<string, Light> = {
  dusk: { day: 0, night: 0, sun: 3.2, sunCol: "#FFB46E", hemi: 1.5, fill: 1.3, bulb: 1, fog: "#F4A890", xray: 0, sepia: 0 },
  flash: { day: 0.35, night: 0, sun: 3.4, sunCol: "#FFC27A", hemi: 1.6, fill: 1.3, bulb: 0.7, fog: "#F4B890", xray: 0, sepia: 0.45 },
  night: { day: 0, night: 1, sun: 0.35, sunCol: "#8A9AFF", hemi: 0.55, fill: 0.35, bulb: 0, fog: "#2A2850", xray: 0, sepia: 0 },
  xray: { day: 0, night: 0.85, sun: 0.5, sunCol: "#8AB0FF", hemi: 0.45, fill: 0.5, bulb: 0, fog: "#1A2450", xray: 1, sepia: 0 },
  day: { day: 1, night: 0, sun: 3.4, sunCol: "#FFF1DC", hemi: 1.7, fill: 1.1, bulb: 0.4, fog: "#C8DEF4", xray: 0, sepia: 0 },
};
const LKEYS: [number, keyof typeof P][] = [[0, "dusk"], [B.goback, "dusk"], [B.goback + 30, "flash"], [B.squeezed + 10, "flash"], [B.oval, "dusk"], [B.even, "dusk"], [B.closed, "night"], [B.see + 4, "night"], [B.bend, "xray"], [B.y1976 - 1, "xray"], [B.y1976, "day"]];
const mixHex = (a: string, b: string, t: number) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), t).getHexString();
export const lightAt = (f: number): Light => {
  let i = 0; while (i < LKEYS.length - 1 && LKEYS[i + 1][0] <= f) i++;
  const [fa, ka] = LKEYS[i], nx = LKEYS[Math.min(i + 1, LKEYS.length - 1)], A = P[ka], Bp = P[nx[1]];
  const t = i === LKEYS.length - 1 ? 0 : ramp(f, fa, nx[0]);
  const o = {} as Light; (Object.keys(A) as (keyof Light)[]).forEach((k) => { (o as Record<string, unknown>)[k] = typeof A[k] === "number" ? lerp(A[k] as number, Bp[k] as number, t) : mixHex(A[k] as string, Bp[k] as string, t); });
  return o;
};

/* ---------------- staging ---------------- */
type Pose = { key: string; pos: V3; vis?: boolean; sway?: number; squash?: number };
const at = (f: number, list: [number, string][]) => { let k = list[0][1]; for (const [ff, kk] of list) if (f >= ff) k = kk; return k; };
const path = (f: number, pts: [number, V3][]): V3 => { let i = 0; while (i < pts.length - 2 && pts[i + 1][0] <= f) i++; const [fa, a] = pts[i], [fb, b] = pts[Math.min(i + 1, pts.length - 1)]; return lv(a, b, fb === fa ? 1 : ss((f - fa) / (fb - fa))); };
const GAL = { rider: [-0.55, 0, 3.0] as V3, lady: [0.6, 0, 2.2] as V3, gentG: [1.8, 0, 1.6] as V3, gentP: [2.9, 0, 2.4] as V3 };
const FFX = FF.x;
export const castAt = (f: number): Record<string, Pose> => {
  const s: Record<string, Pose> = {};
  const inLTL1 = f < B.goback + 40, inFF1 = f >= B.goback && f < B.oval + 6, inLTL2 = f >= B.squeezed + 10 && f < B.see + 26;
  // rider
  if (inLTL1) s.rider = { key: at(f, [[0, "rider_pay"], [36, "rider_smug_ticket"], [B.gallery, "rider_happy"], [B.look, "rider_smug_ticket"]]), pos: path(f, [[0, [-0.7, 0, 3.0]], [40, [-0.55, 0, 3.0]]]) };
  else if (inFF1) s.rider = { key: at(f, [[0, "rider_dizzy_neck"], [B.wait, "rider_surprised"], [B.smooth, "rider_shocked"], [B.plenty, "rider_worried_neck"]]), pos: path(f, [[B.stagger, [FFX + 7.6, 0, 0.8]], [B.wait, [FFX + 2.6, 0, 1.8]], [B.plenty, [FFX + 2.6, 0, 1.8]], [B.never + 20, [FFX + 8, 0, 3.6]]]), vis: f >= B.stagger, sway: f < B.wait ? 0.14 : 0.03 };
  else if (inLTL2 && f >= B.sold) s.rider = { key: at(f, [[0, "rider_smug_ticket"], [B.view, "rider_laugh"]]), pos: GAL.rider };
  // lady
  if (inLTL1) s.lady = { key: at(f, [[0, "lady_laugh"], [B.ten, "lady_happy"], [B.gallery + 10, "lady_laugh"]]), pos: GAL.lady };
  else if (inFF1) s.lady = { key: at(f, [[0, "lady_dizzy_neck"], [B.plenty, "lady_worried"]]), pos: path(f, [[B.stagger, [FFX + 8.8, 0, 0.0]], [B.wait, [FFX + 6.4, 0, 1.2]], [B.never + 20, [FFX + 9.6, 0, 3.2]]]), vis: f >= B.stagger + 6, sway: 0.12 };
  else if (inLTL2 && f >= B.tiny && f < B.see) s.lady = { key: f < B.sold ? "lady_worried" : "lady_laugh", pos: path(f, [[B.tiny, [-9.6, 0, -8.6]], [B.sold, [-9.6, 0, -8.6]], [B.sold + 40, GAL.lady]]) };
  // onlookers
  if (inLTL1) { s.gentG = { key: at(f, [[0, "gentGreen_surprised"], [B.gallery, "gentGreen_laugh"]]), pos: GAL.gentG }; s.gentP = { key: "gentPlum_happy", pos: [2.9, 0, 2.6], vis: f > B.coney }; }
  if (inFF1 && f >= B.plenty) s.gentG = { key: "gentGreen_grumpy", pos: path(f, [[B.plenty, [FFX + 10, 0, -0.6]], [B.squeezed, [FFX + 15, 0, 1.6]]]), sway: 0.05 };
  if (inLTL2 && f >= B.tiny && f < B.see) {
    s.gentG = { key: f < B.sold ? "gentGreen_grumpy" : "gentGreen_laugh", pos: path(f, [[B.tiny, [-10.8, 0, -9.6]], [B.sold, [-10.8, 0, -9.6]], [B.sold + 40, GAL.gentG]]) };
    s.gentP = { key: f < B.sold ? "gentPlum_sad" : "gentPlum_laugh", pos: path(f, [[B.tiny, [-8.4, 0, -9.8]], [B.sold, [-8.4, 0, -9.8]], [B.sold + 40, GAL.gentP]]) };
  }
  // barker
  if (inLTL1) s.barker = { key: at(f, [[0, "barker_smug"], [40, "barker_shout"], [B.coney, "barker_side"]]), pos: path(f, [[0, [-1.95, 0, 2.5]], [B.coney, [-1.95, 0, 2.5]], [B.gallery, [-3.0, 0, -2.9]]]) };
  if (inLTL2 && f >= B.sold) s.barker = { key: at(f, [[0, "barker_smug"], [B.view, "barker_shout"], [B.lost, "barker_sad"]]), pos: f < B.even ? [-1.95, 0, 2.6] : [-1.4, 0, 3.4] };
  // inspector on the LTL exit platform (top of the platform at y 1.2)
  if (inLTL2 && f < B.tiny) s.insp = { key: at(f, [[0, "inspector_shout"], [B.onecar, "inspector_clip"]]), pos: [14.2, 1.2, -12.2] };
  // modern queue
  if (f >= B.y1976) {
    s.teen = { key: at(f, [[0, "teen_bored"], [B.today, "teen_phone"], [B.watching, "teen_bored"], [B.coney2, "teen_smug"], [B.honest, "teen_phone"]]), pos: [MOD.x + 0.4, 0.05, 3.6] };
    s.dad = { key: f < B.watching ? "dadTeal_grumpy" : "dadTeal_worried", pos: [MOD.x - 1.6, 0.05, 2.3] };
    s.guy = { key: "guyOrange_bored", pos: [MOD.x + 2.8, 0.05, 1.0] };
  }
  return s;
};

/* ---------------- cars ---------------- */
/** u along the track: lead-in, loop, lead-out. A loop is about 0.84 of the track length for these shapes. */
export const carsAt = (f: number) => {
  const out: { id: string; key: string; track: "ltl" | "ff" | "mod"; u: number; vis: boolean; squash?: number }[] = [];
  // LTL: the one car circles while people watch (hook through "look"), again for "one small car" and "the view"
  const ltlRun = (f0: number, period: number) => ((f - f0) / period) % 1;
  if (f < B.goback + 30) out.push({ id: "ltlCar", key: "car_plum", track: "ltl", u: 0.08 + 0.84 * ltlRun(-48, 96), vis: true });
  else if (f >= B.oval && f < B.even) out.push({ id: "ltlCar", key: f < B.sold ? "car_empty" : "car_plum", track: "ltl", u: 0.08 + 0.84 * ltlRun(B.oval, 110), vis: true });
  else if (f >= B.even && f < B.closed) out.push({ id: "ltlCar", key: "car_empty", track: "ltl", u: 0.04, vis: true });
  // FF 1895: the riders go round once (riders -> two), then the car rolls off
  if (f >= B.riders - 10 && f < B.stagger + 10) {
    const u = ramp(f, B.riders - 10, B.stagger + 4);
    out.push({ id: "ffCar", key: u > 0.28 && u < 0.62 ? "car_riders_shocked" : u > 0.75 ? "car_riders_dizzy" : "car_riders_thrilled", track: "ff", u, vis: true });
  }
  // force view: car crawls over the top, plunges to the bottom (squash), then rides the teardrop
  if (f >= B.see && f < B.y1976) {
    let u: number, sq = 0;
    if (f < B.carry) u = lerp(0.4, 0.5, ramp(f, B.see, B.carry));
    else if (f < B.fix) { u = lerp(0.5, 0.795, ramp(f, B.carry, B.bottom + 10)); sq = ramp(f, B.bottom, B.crush) * (1 - ramp(f, B.fix - 10, B.fix)); }
    else u = 0.17 + 0.66 * ((((f - B.fix) / 70) % 1));
    out.push({ id: "ffCar", key: sq > 0.3 ? "car_riders_shocked" : "car_riders_thrilled", track: "ff", u, vis: true, squash: sq });
  }
  // MOD: today's car keeps looping
  if (f >= B.y1976) out.push({ id: "modCar", key: "modern_riders", track: "mod", u: 0.06 + 0.88 * (((f - B.y1976) / 84) % 1), vis: true });
  return out;
};
/** circle (0) to teardrop (1) */
export const morphAt = (f: number) => ramp(f, B.teardrop - 4, B.tight + 6);
/** force-view overlays */
export const fxAt = (f: number) => ({
  glow: ramp(f, B.bend - 10, B.bend + 6) * (1 - ramp(f, B.y1976 - 8, B.y1976)),
  hot: ramp(f, B.bottom - 6, B.crush) * (1 - ramp(f, B.teardrop, B.wide)),
  cold: ramp(f, B.wide - 4, B.fast) * (1 - ramp(f, B.y1976 - 8, B.y1976)),
  speed: ramp(f, B.crest - 6, B.crest + 6) * (1 - ramp(f, B.carry + 10, B.carry + 22)),
  push: ramp(f, B.crush - 6, B.crush + 4) * (1 - ramp(f, B.fix - 4, B.fix + 8)),
  counter: f >= B.bottom - 4 && f < B.fix + 6 ? Math.min(6, 1 + Math.floor(5 * ramp(f, B.bottom - 4, B.six + 4))) : 0,
  closed: ramp(f, B.closed - 2, B.closed + 8),
  flash: f >= B.y1976 - 2 && f < B.y1976 + 4 ? 1 - Math.abs(f - (B.y1976 + 1)) / 3 : 0,
});
export const applyWorld = (w: World, f: number, cam: THREE.PerspectiveCamera) => {
  // light
  const l = lightAt(f);
  w.skyU.day.value = l.day; w.skyU.night.value = l.night;
  const focus = cam.position.clone();
  w.sun.intensity = l.sun; w.sun.color.set(l.sunCol);
  const sunOff = new THREE.Vector3(-18, 9, -26).lerp(new THREE.Vector3(-12, 30, 14), l.day);
  w.sun.target.position.set(focus.x, 0, focus.z - 8); w.sun.position.copy(w.sun.target.position).add(sunOff); w.sun.target.updateMatrixWorld();
  w.hemi.intensity = l.hemi; w.fill.intensity = l.fill; w.fill.position.set(focus.x + 6, 8, focus.z + 14); w.fill.target.position.set(focus.x, 0, focus.z - 6); w.fill.target.updateMatrixWorld();
  w.bulbs[0].emissiveIntensity = 7 * l.bulb; w.bulbs[1].emissiveIntensity = 6 * l.bulb;
  w.signMat.emissiveIntensity = 0.35 * (l.bulb > 0.05 ? 1 : 0.2);
  // force view
  w.ffRebuild(morphAt(f));
  const fx = fxAt(f);
  w.ffGlowMat.opacity = fx.glow * 0.85; w.ffHotMat.opacity = fx.hot; w.ffColdMat.opacity = fx.cold;
  w.closed.visible = fx.closed > 0; w.closed.position.y = LTL.H + 4.9 + (1 - fx.closed) * 3; w.closed.rotation.z = -0.12 - (1 - fx.closed) * 0.4;
  return { l, fx };
};
