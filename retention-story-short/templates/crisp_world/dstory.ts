// The langur men short: every camera key, light, world state and actor pose is keyed to a spoken word (beats.json).
import BEATS from "./beats.json";
import { V3, D, LIGHTS, Light, mixLight } from "./dworld";
import { RigPose, GEST, idle, walk } from "./rig";
import { P } from "./LangurSheet";

export const B = BEATS as Record<string, number>;
export const TOTAL = B.total;
const cl = (x: number) => Math.min(1, Math.max(0, x));
const ss = (x: number) => { const t = cl(x); return t * t * (3 - 2 * t); };
export const ramp = (f: number, a: number, b: number) => ss((f - a) / Math.max(1, b - a));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lv = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const in_ = (f: number, a: number, b: number) => f >= a && f < b;
const jabAt = (f: number, at: number, w = 6) => Math.max(0, 1 - Math.abs(f - at) / w);
/** piecewise-linear path through timed points */
const path = (K: [number, V3][], f: number): V3 => { if (f <= K[0][0]) return K[0][1]; for (let i = 0; i < K.length - 1; i++) if (f < K[i + 1][0]) return lv(K[i][1], K[i + 1][1], ss((f - K[i][0]) / (K[i + 1][0] - K[i][0]))); return K[K.length - 1][1]; };

/* ================= PLACES AND MOVERS ================= */
const G = (x: number, y: number, z: number): V3 => [D.gate[0] + x, y, z];
const O = (x: number, y: number, z: number): V3 => [D.off[0] + x, y, D.off[2] + z];
const Pm = (x: number, y: number, z: number): V3 => [D.pmo[0] + x, y, D.pmo[2] + z];
const F = (x: number, y: number, z: number): V3 => [D.feed[0] + x, y, D.feed[2] + z];
export const CUT_X = (k: number) => 52 + k * 4.5;
export const patX = (f: number) => 44 + (f - B.about) * 0.11;
const cutX1 = (_f: number) => CUT_X(1);
export const trainDx = (_f: number) => 900;  // the metro scene was cut from the 56 s version: the train stays away
const HL = G(21.6, 0, 0.5), LR = F(7, 0, 5), BN: V3 = [-88, 0, -12.4], ROWX = 18.6, ROWZ = [-4.4, -2.8, -1.2, 0.4, 2.0, 3.6];
const ANCH: Record<string, (f: number) => V3> = { pat: (f) => [patX(f), 0, 0] };

/* ================= CAMERA ================= */
type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Key = { f: number; pos: V3; look: V3; fov: number; roll?: number; a?: string };
const k = (f: number, pos: V3, look: V3, fov: number, roll = 0): Key => ({ f, pos, look, fov, roll });
const ka = (a: string, f: number, pos: V3, look: V3, fov: number, roll = 0): Key => ({ f, pos, look, fov, roll, a });
/** like k, with the camera swung `deg` round its look point: gate shots taken three-quarter on, so the facade recedes and trees, lamps and sky layer behind the cast (blind review: frontal shots against one wall have no depth) */
const kq = (f: number, pos: V3, look: V3, fov: number, roll = 0, deg = 34): Key => { const r = (deg * Math.PI) / 180, dx = pos[0] - look[0], dz = pos[2] - look[2]; return { f, pos: [look[0] + dx * Math.cos(r) - dz * Math.sin(r), pos[1], look[2] + dx * Math.sin(r) + dz * Math.cos(r)], look, fov, roll }; };
export const KEYS: Key[] = [
  // HOOK: the fired langur with his box; then the forty men march in and scream
  kq(0, G(25.3, 1.3, 1.25), G(21.3, 0.86, 1.0), 55, -0.02, 22), kq(B.fired + 6, G(25.1, 1.3, 1.15), G(21.3, 0.86, 1.0), 53, 0.01, 22), k(B.hired + 2, G(26.6, 1.45, 1.0), G(18, 0.9, 0.3), 52, 0.02), k(B.forty + 5, G(27.6, 1.5, 1.1), G(16, 0.9, 0.2), 54, 0.01),
  k(B.men + 6, G(26.3, 1.6, 1.25), G(6, 2.1, -0.3), 58, -0.01), k(B.place + 8, G(25.7, 1.55, 1.15), G(6, 2.0, -0.3), 56, 0.01),
  // THIS IS NEW DELHI: up over the gate, the round Parliament, the dome, down into the monkeys
  k(B.delhi, G(27, 6.4, 4.5), G(-14, 4.6, -3), 58, 0.02), k(B.parliament + 4, G(52, 30, 14), [D.par[0], 8, D.par[2] + 10], 56, -0.02), k(B.president + 8, G(58, 26, 4), G(-40, 22, 0), 52, 0.015),
  k(B.tens + 8, G(46, 14, 2), G(6, 3, 0), 56, -0.01), k(B.monkeys, G(27, 3.2, 1.5), G(2, 3.6, 0), 58, 0.01), k(B.they1 - 3, G(26, 3, 1.5), G(2, 3.6, 0), 58, 0),
  // THE THEFTS: lunch, phone, files
  k(B.they1 + 4, [-74, 13, 24], O(0, 2, -5), 56, 0.02), kq(B.they1 + 10, O(-0.15, 1.75, -10.2), O(-0.15, 1.0, -5.4), 50, -0.01, -36), kq(B.lunches + 14, O(-0.25, 1.75, -9.9), O(-0.2, 1.0, -5.4), 49, 0.01, -36),
  kq(B.they2 + 6, O(4.7, 1.75, -9.6), O(4.65, 1.05, -5.0), 49, -0.01, -36), kq(B.phones + 14, O(4.6, 1.75, -9.3), O(4.55, 1.05, -5.0), 48, 0.01, -36),
  k(B.shred + 8, O(-3.2, 1.95, 2.4), O(-5.3, 2.0, 8.6), 50, -0.01), k(B.files + 12, O(-3.9, 1.95, 4.0), O(-5.3, 2.05, 8.6), 46, 0.01),
  // THE PRIME MINISTER'S OFFICE
  k(B.they5 + 5, [20, 5, 50], Pm(-2, 2, 4), 58, 0.02), k(B.strolled + 8, Pm(-1.5, 2.2, -9.5), Pm(-1, 1.8, 3), 56, -0.01), k(B.prime, Pm(-0.4, 2.1, -4.5), Pm(0, 1.9, 6.4), 52, 0.01), k(B.office + 1, Pm(0.9, 2.3, 3.9), Pm(-0.05, 2.5, 8.3), 46, 0),
  k(B.nobody - 5, Pm(0.88, 2.3, 3.8), Pm(-0.05, 2.5, 8.3), 45, 0), k(B.nobody + 4, Pm(-0.6, 2.3, 1.6), Pm(-0.5, 1.72, 7.5), 50, 0.01), k(B.hurt + 6, Pm(-0.65, 2.3, 1.85), Pm(-0.5, 1.72, 7.5), 48, -0.01),
  // SACRED: across the avenue to the banyan
  k(B.hurt + 12, Pm(-1.4, 2.4, 0.4), Pm(-9, 2.3, 1.2), 54, 0), k(B.hurt + 19, Pm(-3.5, 5.5, -6), Pm(-12, 4, -30), 56, 0.01),
  k(B.sacred - 22, [78, 14, 22], F(0, 2, 0), 58, 0.02), k(B.sacred - 6, F(1.5, 3.2, 13), F(0, 1.6, 2), 54, -0.01), k(B.sacred + 10, F(0.25, 1.5, 9.6), F(0.1, 1.3, 3.4), 54, 0.01), k(B.so1 + 6, F(0.55, 1.4, 8.0), F(0.5, 1.3, 3.4), 48, 0),
  k(B.hired2 + 10, F(0.6, 1.4, 7.7), F(0.6, 1.3, 3.4), 46, -0.01), k(B.fear - 6, F(0.65, 1.4, 7.5), F(0.65, 1.3, 3.4), 46, 0.01),
  // THE LANGUR: low-angle reveal
  k(B.fear + 12, F(5.5, 0.5, 9.1), F(7, 1.06, 5), 54, -0.02), k(B.bigger + 10, F(5.8, 0.48, 8.6), F(7, 1.06, 5), 52, 0.01), k(B.langur + 10, F(6.1, 0.46, 8.2), F(7, 1.08, 5), 50, 0),
  // THE PATROL marches at the lens with the dome behind it; the thieves run past
  ka("pat", B.about + 6, [7.2, 3.6, 2.4], [-6, 1.0, 0], 56, 0.02), ka("pat", B.patrolled, [8.6, 5.0, 1.6], [-7, 0.9, 0], 58, -0.01), ka("pat", B.capital + 8, [6.8, 3.6, -2.4], [-6, 1.0, 0], 54, 0.01), ka("pat", B.ran, [7.4, 3.2, -4.0], [-5, 0.9, -0.5], 54, -0.02),
  // FIRED: back at the gate, the moment of the hook
  k(B.then + 6, G(60, 10, 2), G(0, 8, 0), 56, 0.02), kq(B.fired2 - 2, G(26.5, 1.6, 1.0), G(21.6, 1.3, 0.5), 48, 0), kq(B.every, G(26.8, 1.7, 1.4), G(21.6, 1.3, 0.3), 50, -0.01), k(B.langur2 + 6, G(30, 2.4, 3.4), G(10, 1.6, -3.4), 56, 0.01),
  kq(B.wait, G(25.0, 1.5, 0.9), G(21.6, 1.42, 0.5), 44, 0.02, 24), kq(B.working + 8, G(25.2, 1.5, 0.9), G(21.6, 1.42, 0.5), 42, -0.01, 24),
  // YOU SEE: the wildlife officer, the leash, three years, illegal
  kq(B.see + 8, G(29.6, 1.7, 0.6), G(21.6, 1.3, 0.5), 52, 0.01), kq(B.protected + 6, G(26.6, 1.6, 2.7), G(21.2, 1.35, 2.7), 44, -0.01), kq(B.wildlife + 14, G(26.2, 1.6, 2.5), G(21.2, 1.35, 2.6), 42, 0),
  kq(B.keeping + 5, G(30.2, 1.5, -0.5), G(21.8, 1.2, -0.6), 48, 0.01), kq(B.three - 5, G(29.8, 1.4, -0.7), G(21.9, 1.2, -0.7), 46, -0.01), kq(B.three + 7, G(27.6, 1.6, -1.8), G(22.2, 1.45, -1.9), 46, 0.01), kq(B.jail + 10, G(27.2, 1.6, -1.9), G(22.2, 1.45, -1.9), 44, 0),
  kq(B.best, G(26.4, 1.5, 0.7), G(21.6, 1.3, 0.5), 46, -0.01), kq(B.illegal + 10, G(25.7, 1.5, 0.7), G(21.6, 1.1, 0.5), 47, 0.01),
  // FORTY MEN: the swap, the ranks, hoot / bark / screech
  kq(B.so2 + 10, G(27.8, 1.6, 0.9), G(20.8, 1.35, 0.9), 50, 0), kq(B.replaced, G(27.4, 1.6, 0.2), G(21.2, 1.35, 0.0), 50, 0.01), kq(B.monkey2 + 6, G(27.0, 1.6, 0.0), G(21.5, 1.35, 0.2), 46, -0.01),
  k(B.men2 + 6, G(32, 4.2, 2), G(8, 3.5, 0), 58, 0.02), k(B.hoot, G(22.8, 1.62, -4.4), G(18.6, 1.1, -3.5), 50, -0.01), k(B.bark, G(22.8, 1.62, -1.0), G(18.6, 1.1, -0.4), 50, 0.01), k(B.screech, G(22.8, 1.62, 2.4), G(18.6, 1.1, 2.8), 50, -0.01),
  k(B.like + 8, G(27.4, 1.9, 1.0), G(6, 3.6, 0), 58, 0.01), k(B.worked - 3, G(27.0, 1.85, 1.0), G(6, 3.7, 0), 57, 0),
  // UNTIL THE MEN WENT HOME: a fast sunset, the men leave, the thieves pop back
  k(B.temp + 6, G(30, 2.6, 1.2), G(4, 6.0, 0), 56, -0.01), k(B.home, G(26, 2.1, 1.2), G(2, 3.6, 0), 54, 0.01), k(B.for - 2, G(23.5, 1.9, 1.0), G(2, 3.2, 0), 52, -0.01),
  // THE SUMMIT: gantry, convoy, the cutouts
  k(B.for + 8, [-20, 12, 3], [42, 7, 0], 58, 0.02), k(B.summit + 6, [9, 4.6, -1.5], [44, 7.0, 0], 56, -0.01), k(B.added - 2, [20, 3.4, -2.6], [50, 4.6, 0], 56, 0.01),
  k(B.life + 6, [50.6, 0.95, -5.6], [52.0, 1.2, -8.4], 50, -0.01), k(B.cutouts + 4, [55.6, 1.15, -5.1], [56.5, 1.12, -8.4], 50, 0.01),
  // THE MONKEYS SIT ON TOP OF THEM
  k(B.officials + 8, [50, 1.9, -2.8], [62, 2.2, -8.4], 56, 0.01), k(B.top + 8, [52.5, 2.2, -3.6], [66, 2.4, -8.4], 52, -0.01),
  // A NEW PLAN: the notice board at the gate
  k(B.so3 + 8, G(60, 9, -4), G(9, 3, -10), 56, 0.02), k(B.year + 6, G(17.8, 2.4, -10.2), G(9, 2.5, -10), 48, 0), k(B.out + 4, G(17.2, 2.4, -10.1), G(9, 2.5, -10), 46, 0.01),
  k(B.hire + 6, G(27, 2.2, -3), G(15, 1.8, 0), 56, -0.01), k(B.screaming + 10, G(26, 2.0, -2), G(15, 1.7, 0), 54, 0.01), k(B.time, G(17.6, 2.4, -10.1), G(9, 2.5, -10), 46, -0.01), k(B.langur3 + 10, G(17.0, 2.4, -10), G(9, 2.5, -10), 46, 0),
  // PAYOFF: fourteen years on a bench; the cap comes back; then the real reference
  k(B.fourteen + 6, [-88.4, 1.4, -6.6], [-88, 1.0, -12.2], 52, 0.01), k(B.firing + 8, [-88.2, 1.3, -7.4], [-88, 1.0, -12.2], 48, -0.01), k(B.delhi2 + 4, [-88.62, 1.3, -7.3], [-88.64, 1.02, -11.6], 58, 0.01), k(B.back2 + 6, [-88.58, 1.22, -7.5], [-88.6, 1.05, -11.2], 56, 0),
  k(B.turns + 6, [-88.7, 0.62, -7.2], [-88, 0.95, -11], 54, -0.01), k(B.job2, [-88.5, 0.55, -7.6], [-88, 0.95, -11], 52, 0.01), k(B.end + 4, [-88.4, 0.52, -7.8], [-88, 0.98, -11], 50, 0.01), k(TOTAL, [-88.3, 0.6, -8.6], [-88, 1.0, -11], 52, 0),
];
const KICKS: [number, number][] = [[B.fired + 1, 0.05], [B.scream, 0.09], [B.lunches, 0.05], [B.phones, 0.05], [B.office, 0.05], [B.langur, 0.08], [B.fired2 + 1, 0.06], [B.jail, 0.12], [B.illegal, 0.1], [B.screech, 0.09], [B.real, 0.07], [B.was + 4, 0.12]];
export const camAt = (f: number): Cam => {
  let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1].f <= f) i++;
  const a = KEYS[i], b = KEYS[i + 1], A = a.a ? ANCH[a.a](f) : [0, 0, 0] as V3, Bn = b.a ? ANCH[b.a](f) : [0, 0, 0] as V3;
  const t = ss((f - a.f) / Math.max(1, b.f - a.f));
  const pos = add(lv(add(a.pos, A), add(b.pos, Bn), t), [Math.sin(f / 41) * 0.04, Math.sin(f / 33) * 0.025, Math.sin(f / 47) * 0.03]);
  const look0 = lv(add(a.look, A), add(b.look, Bn), t), dist = Math.hypot(look0[0] - pos[0], look0[1] - pos[1], look0[2] - pos[2]);
  const yaw = (0.9 * Math.PI / 180) * Math.sin((f / 48) * Math.PI * 2 / 3.0 + 0.7), pit = (0.5 * Math.PI / 180) * Math.sin((f / 39) * Math.PI * 2 / 3.0);
  const look: V3 = [look0[0] + Math.cos(f / 61) * dist * yaw, look0[1] + dist * pit, look0[2] + Math.sin(f / 61) * dist * yaw];
  let kick = 0; for (const [kf, amp] of KICKS) if (f >= kf && f < kf + 7) kick += amp * (1 - (f - kf) / 7) * ((f - kf) % 2 ? -1 : 1);
  return { pos: [pos[0], pos[1] + kick, pos[2]], look: [look[0], look[1] + kick * 0.6, look[2]], fov: lerp(a.fov, b.fov, t) * (0.9 + 0.1 * ss((pos[1] - 3) / 3)), roll: lerp(a.roll ?? 0, b.roll ?? 0, t) + kick * 0.05 };
};

/* ================= LIGHT ================= */
/* The sun's azimuth follows the place: three-quarter light for the direction each scene is shot in (west at the gate, south into the offices,
   north at the banyan and the bench, east along the summit stretch). It turns only during the fast flights between places. */
const AZ_W = -0.6, AZ_S = -1.0, AZ_N = 0.95, AZ_E = 2.2;
const AZK: [number, number][] = [[0, AZ_W], [B.they1 - 3, AZ_W], [B.they1 + 8, AZ_S], [B.sacred - 22, AZ_S], [B.sacred - 8, AZ_N], [B.langur + 10, AZ_N], [B.about + 6, AZ_W], [B.for - 4, AZ_W], [B.for + 6, AZ_E], [B.so3 - 2, AZ_E], [B.so3 + 8, AZ_W], [B.fourteen - 6, AZ_W], [B.fourteen + 4, AZ_N], [TOTAL + 1, AZ_N]];
export const azAt = (f: number) => { for (let i = 0; i < AZK.length - 1; i++) if (f < AZK[i + 1][0]) return lerp(AZK[i][1], AZK[i + 1][1], ss((f - AZK[i][0]) / (AZK[i + 1][0] - AZK[i][0]))); return AZ_N; };
/* The mood follows the story, so the light is never the same flat noon twice: a low warm morning sun at the gate, late morning in the offices,
   high noon under the banyan and on patrol, afternoon gold for the forty men, crisp midday at the summit, late afternoon at the notice board. */
const MOOD: [number, number, string, number, number][] = [   // frame, sun elevation, sun colour, sun intensity, sky warmth
  [0, 0.33, "#FFC480", 5.6, 0.22], [B.they1 - 3, 0.36, "#FFC886", 5.6, 0.2], [B.they1 + 8, 0.52, "#FFE2B4", 5.3, 0.08], [B.sacred - 22, 0.52, "#FFE2B4", 5.3, 0.08], [B.sacred - 8, 0.6, "#FFEAC6", 5.5, 0.05], [B.langur + 10, 0.6, "#FFEAC6", 5.5, 0.05],
  [B.about + 6, 0.68, "#FFE6BC", 5.6, 0.06], [B.so2, 0.68, "#FFE6BC", 5.4, 0.06], [B.so2 + 14, 0.36, "#FFBE78", 5.6, 0.32], [B.for - 4, 0.36, "#FFBE78", 5.6, 0.32], [B.for + 6, 0.5, "#FFE4B8", 5.5, 0.1], [B.so3 - 2, 0.5, "#FFE4B8", 5.5, 0.1], [B.so3 + 8, 0.42, "#FFCA8E", 5.5, 0.25], [TOTAL + 1, 0.42, "#FFCA8E", 5.5, 0.25]];
const hx = (h: string) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
const mixH = (a: string, b: string, t: number) => { const A = hx(a), Bc = hx(b); return "#" + A.map((v, i) => Math.round(v + (Bc[i] - v) * t).toString(16).padStart(2, "0")).join(""); };
const moodAt = (f: number) => { for (let i = 0; i < MOOD.length - 1; i++) if (f < MOOD[i + 1][0]) { const a = MOOD[i], b = MOOD[i + 1], t = ss((f - a[0]) / (b[0] - a[0])); const w = lerp(a[4], b[4], t); return { el: lerp(a[1], b[1], t), sun: mixH(a[2], b[2], t), sunI: lerp(a[3], b[3], t), warm: w, fog: mixH("#D2ECFF", "#FFE0BC", w) }; } const z = MOOD[MOOD.length - 1]; return { el: z[1], sun: z[2], sunI: z[3], warm: z[4], fog: mixH("#D2ECFF", "#FFE0BC", z[4]) }; };
export const lightAt = (f: number): Light => { const L = presetAt(f, { ...LIGHTS.day, ...moodAt(f) }); return { ...L, az: L.az + azAt(f) }; };
const presetAt = (f: number, day: Light): Light => {
  if (in_(f, B.then, B.so2 + 12)) return mixLight(day, LIGHTS.dim, (ramp(f, B.then, B.fired2 + 6) * 0.62 + ramp(f, B.see - 6, B.protected) * 0.22) * (1 - ramp(f, B.so2 - 2, B.so2 + 12)));
  if (in_(f, B.temp - 4, B.for + 6)) return mixLight(mixLight(mixLight(day, LIGHTS.golden, ramp(f, B.temp - 4, B.thieves)), LIGHTS.night, ramp(f, B.thieves, B.home + 6) * 0.5), day, ramp(f, B.for - 4, B.for + 6));
  if (in_(f, B.fourteen - 2, B.delhi2)) { const u = cl((f - B.fourteen) / (B.firing + 6 - B.fourteen)); return mixLight(day, LIGHTS.night, u < 1 ? (0.5 - 0.5 * Math.cos(u * Math.PI * 2 * 3)) * 0.75 : 0); }
  if (f >= B.delhi2) return mixLight(day, LIGHTS.morning, ramp(f, B.delhi2, B.back2));
  return day;
};

/* ================= WORLD STATE ================= */
export const worldAt = (f: number) => {
  const sumOn = in_(f, B.for - 2, B.so3 + 10);
  const cut = Array.from({ length: 10 }, (_, i) => ({ on: sumOn, x: CUT_X(i), y: 0, tilt: 0 }));
  return {
    t: f / 30, traffic: !in_(f, B.langur, B.fired2) && !sumOn, train: trainDx(f), sumOn, convoy: 26 + (f - B.for) * 0.25, cut,
    notice: f < B.plan2 ? 0 : f < B.real - 2 ? 1 : 2,
    jailOn: in_(f, B.three + 6, B.so2), jail: G(22.2, Math.pow(1 - cl((f - (B.three + 8)) / (B.jail - 1 - (B.three + 8))), 0.5) * 9, -1.9) as V3,
    paper: ramp(f, B.shred - 4, B.shred + 4) * (1 - ramp(f, B.they5 - 2, B.they5 + 4)), paperC: O(-5.5, 1.9, 8.4),
    label: in_(f, B.langur - 4, B.about - 2) ? "THE LANGUR" : "", ref: f > B.end + 3 ? f - (B.end + 3) : 0, stamp: in_(f, B.illegal - 1, B.so2 - 2) ? Math.min(1, (f - (B.illegal - 1)) / 4) : 0,
    year: in_(f, B.fourteen - 2, B.delhi2 - 8) ? 2012 + Math.round(14 * cl((f - B.fourteen) / (B.firing + 6 - B.fourteen))) : 0,
  };
};

/* ================= CAST ================= */
export type ADef = { id: string; who: string; h: number; quad?: boolean; res?: number };
const MAC = 1.45, BOSS = 1.6, LAN = 1.7, MAN = 1.78;
const MIMW = ["mimic2", "mimic3", "mimic4", "mimic", "mimic2", "mimic3"];
export const ACTORS: ADef[] = [
  { id: "lanOff", who: "langurOff", h: LAN }, { id: "lanOn", who: "langur", h: LAN }, { id: "chief", who: "chief", h: MAN }, { id: "boss", who: "boss", h: BOSS },
  { id: "m1", who: "mac1", h: MAC }, { id: "m2", who: "mac2", h: MAC }, { id: "m3", who: "mac3", h: MAC }, { id: "kid", who: "macKid", h: 1.25 },
  ...MIMW.map((w, i) => ({ id: "mim" + i, who: w, h: MAN })),
  { id: "clerk", who: "clerk", h: MAN }, { id: "offF", who: "officerF", h: 1.68 }, { id: "babu", who: "babu", h: MAN }, { id: "handler", who: "handler", h: MAN }, { id: "ranger", who: "ranger", h: 1.7 },
  { id: "cop", who: "constable", h: MAN }, { id: "feeder", who: "feeder", h: 1.68 }, { id: "student", who: "student", h: MAN }, { id: "auntie", who: "auntie", h: 1.66 },
];
type St = { pos: V3; pose: RigPose; h?: number } | undefined;
const I = (f: number, s: number, o: RigPose = {}): RigPose => ({ ...idle(f, s), ...o });
const Wk = (f: number, s: number, face: number, o: RigPose = {}, speed = 70): RigPose => ({ ...walk(f, speed, face, s), ...o });
const BOXA = { L: P.box.L, R: P.box.R, propBoth: "box", front: true };
const leashL: RigPose = { front: true, L: { sh: 40, el: -50, hand: "grip" }, R: { sh: 14, el: -20 }, propL: "leash" };
const cheeks: RigPose = { front: true, L: { sh: 0, el: 0, hand: "open", at: [-76, -372] }, R: { sh: 0, el: 0, hand: "open", at: [76, -372] }, expr: "shocked" };
const bark: RigPose = { front: true, crouch: 0.3, lean: 0, L: { sh: 50, el: -80, hand: "fist" }, R: { sh: 50, el: -80, hand: "fist" }, expr: "shout", mouth: 1, nod: 8 };
const beamOn = (f: number) => f < B.this || in_(f, B.then - 6, B.temp + 12);
const beamDrop = (f: number) => ramp(f, B.worked + 4, B.temp + 8) * 5.5;

const lanOff = (f: number): St => {
  if (f < B.this) return { pos: HL, pose: I(f, 1, { ...P.box, expr: f >= B.scream - 2 ? "shocked" : "sad", nod: f >= B.fired ? 16 : 8, tilt: f >= B.scream - 2 ? -8 : 0 }) };
  if (in_(f, B.then - 6, B.so2)) return { pos: HL, pose: I(f, 1, { ...P.box, expr: f < B.wait ? "sad" : f < B.see ? "surprised" : f < B.best ? "worried" : f < B.illegal - 1 ? "sad" : "shocked", look: f < B.see ? 0 : f < B.keeping ? -0.7 : f < B.best ? 0.7 : 0, nod: f < B.wait ? 12 : 3 }) };
  if (in_(f, B.so2, B.forty2 + 12)) { const u = ramp(f, B.replaced - 2, B.monkey2 + 8); return { pos: lv(HL, G(22.6, 0, 6.4), u), pose: u > 0 && u < 1 ? Wk(f, 1, -1, { ...BOXA, expr: "sad" }) : I(f, 1, { ...P.box, expr: "sad", look: u >= 1 ? 0.6 : -0.6 }) }; }
  if (in_(f, B.fourteen - 8, B.back2 - 6)) { const up = f > B.firing + 10; return { pos: [BN[0], 0.3, BN[2] + 0.66], pose: I(f, 1, { ...P.sitSad, expr: up ? "surprised" : "sad", look: up ? -0.6 : 0, nod: up ? 0 : 12 }) }; }
  return undefined;
};
const lanOn = (f: number): St => {
  if (in_(f, B.fear - 14, B.about + 8)) return { pos: LR, pose: in_(f, B.langur - 3, B.langur + 12) ? I(f, 2, { ...P.scare }) : I(f, 2, { ...GEST.hips, expr: "fierce" }) };
  if (f >= B.back2 - 6) return { pos: [BN[0], 0, BN[2] + 1.4], pose: f < B.turns ? I(f, 2, { ...P.salute }) : f < B.was + 2 || f > B.end + 8 ? I(f, 2, { ...GEST.hips, expr: "smug" }) : I(f, 2, { ...P.scare }) };
  return undefined;
};
const slipPose = (f: number, at: number): RigPose => { const j = jabAt(f, at, 7); return I(f, 3, { front: true, R: { sh: 60 + j * 28, el: -14 + j * 14, hand: "grip" }, L: { sh: 30, el: -62, hand: "fist" }, propR: "slip", expr: "grumpy", look: 0.7 }); };
const chief = (f: number): St => {
  if (f < B.this) return { pos: lv(G(21.0, 0, 1.55), G(20.0, 0, 3.9), ramp(f, B.hired - 2, B.forty + 6)), pose: f < B.hired - 2 ? slipPose(f, B.fired) : I(f, 3, { ...GEST.pointR, expr: "happy" }) };
  if (in_(f, B.then - 6, B.see)) return { pos: G(20.4, 0, 1.75), pose: f < B.every + 4 ? slipPose(f, B.fired2) : I(f, 3, { ...GEST.hips, expr: "grumpy" }) };
  if (in_(f, B.so2, B.forty2 + 10)) return { pos: G(20.5, 0, 2.6), pose: f < B.replaced - 2 ? I(f, 3, { ...GEST.hips, expr: "grumpy", look: 0.6 }) : f < B.monkey2 - 4 ? I(f, 3, { ...GEST.pointL, expr: "fierce" }) : I(f, 3, { ...GEST.pointR, expr: "happy" }) };
  if (in_(f, B.forty2 + 10, B.back)) return { pos: G(21.2, 0, 6.4), pose: I(f, 3, f < B.thieves ? { ...GEST.hips, expr: "happy", look: 0.6 } : { ...P.tired }) };
  if (in_(f, B.officials - 4, B.so3 + 4)) return { pos: [57.6, 0, -6.9], pose: I(f, 3, { ...P.tired }) };
  if (in_(f, B.so3 + 4, B.fourteen - 8)) { const j = Math.max(jabAt(f, B.plan2), jabAt(f, B.real - 1)); return { pos: G(9.9, 0, -12.2), pose: I(f, 3, { ...GEST.pointL, L: { sh: 92 + j * 22, el: 4, hand: "point" }, expr: "happy" }) }; }
  if (f >= B.firing + 4) { const u = ramp(f, B.firing + 4, B.delhi2 - 4); const hold: RigPose = { front: true, R: { sh: 78, el: -6, hand: "grip" }, L: { sh: 14, el: -20 }, propR: "cap", expr: "happy", look: 0.7 };
    return { pos: lv([-93.6, 0, -10.8], [-89.1, 0, -11.2], u), pose: u < 1 ? Wk(f, 3, 1, { front: true, R: { sh: 60, el: -40, hand: "grip" }, propR: "cap", expr: "happy" }) : I(f, 3, f < B.back2 - 6 ? hold : { ...GEST.hips, expr: "happy", look: 0.6 }) }; }
  return undefined;
};
const boss = (f: number): St => {
  if (beamOn(f)) return { pos: G(0.3, 9.42 - beamDrop(f), -3), pose: f > B.worked + 4 ? I(f, 4, { ...P.panic, air: 0 }) : I(f, 4, { ...P.boss, expr: f < B.this || f < B.wait ? "laugh" : f < B.forty2 ? "smug" : "grumpy" }) };
  if (in_(f, B.they1 - 6, B.they3)) { const grab = B.lunches - 2, u = ramp(f, B.they1 + 4, grab), v = ramp(f, grab + 8, grab + 30);
    return { pos: f < grab + 8 ? lv(O(-3.8, 0, -4.9), O(-0.72, 0, -5.3), u) : lv(O(-0.72, 0, -5.3), O(-7, 0, -5.0), v),
      pose: f < grab ? I(f, 4, { crouch: 0.35, L: { sh: 74, el: 6, hand: "open" }, R: { sh: 20, el: -40 }, expr: "smug", look: -0.7, lean: -6 }) : v > 0 ? Wk(f, 4, 1, { front: true, L: { sh: 150, el: 12, hand: "grip" }, propL: "tiffin", expr: "laugh" }, 150) : I(f, 4, { front: true, L: { sh: 150, el: 12, hand: "grip" }, R: { sh: 34, el: -62, hand: "fist" }, propL: "tiffin", expr: "laugh" }) }; }
  if (in_(f, B.they5 + 8, B.so1)) { const K: [number, V3][] = [[B.they5 + 8, Pm(-7, 0, -3)], [B.into, Pm(-3.0, 0.4, 2.6)], [B.prime + 4, Pm(-1.7, 0.4, 7.4)], [B.office - 8, Pm(0, 1.62, 8.0)]];
    return f < B.office - 8 ? { pos: path(K, f), pose: Wk(f, 4, -1, { front: true, R: { sh: 44, el: -20, hand: "grip" }, propR: "tiffin", expr: "smug" }) } : { pos: Pm(0, 1.3, 8.0), pose: I(f, 4, { ...P.boss, sit: 1, expr: f < B.nobody ? "smug" : f < B.dare + 6 ? "grumpy" : "laugh" }) }; }
  if (in_(f, B.temp + 10, B.for + 2)) return { pos: lv(G(3, 0, -1), G(12.5, 0, 0.5), ramp(f, B.thieves, B.for)), pose: Wk(f, 4, 0, { front: true, R: { sh: 44, el: -20, hand: "grip" }, propR: "tiffin", expr: "smug" }) };
  if (in_(f, B.officials - 6, B.so3 + 6)) return { pos: [CUT_X(2), 2.22 - (1 - ramp(f, B.officials - 6, B.officials + 2)) * 2.2, -8.3], pose: I(f, 4, { ...P.boss }) };
  if (f >= B.turns - 4) { const u = ramp(f, B.was + 5, B.amonkey + 8); return { pos: [BN[0] + 1.0 + u * 1.5, 0.62 + Math.sin(u * Math.PI * 0.6) * 2.0, BN[2] + 0.1], pose: u > 0 ? I(f, 4, { ...P.panic }) : I(f, 4, { ...P.tiffin, look: -0.6 }) }; }
  return undefined;
};
const m1 = (f: number): St => {
  if (beamOn(f)) return { pos: G(0.3, 9.42 - beamDrop(f), 1.6), pose: f > B.worked + 4 ? I(f, 5, { ...P.panic, air: 0 }) : I(f, 5, f < B.this || f < B.see ? { ...P.selfie, sit: 1, expr: "laugh" } : { ...P.bored, sit: 1 }) };
  if (in_(f, B.they2 - 8, B.they3 + 6)) { const up = ramp(f, B.they2, B.phones - 3), got = f >= B.phones - 1; return { pos: O(4.05, -1.3 * (1 - up), -4.5), pose: got ? I(f, 5, { ...P.selfie, expr: "laugh" }) : I(f, 5, { L: { sh: 150, el: -10, hand: "open" }, R: { sh: 20, el: -30 }, expr: "smug", look: -0.5 }) }; }
  if (in_(f, B.they3 + 6, B.they5 + 2)) return { pos: O(-5.5, 1.26, 8.6), pose: I(f, 5, { ...P.shred, L: { sh: 96 + Math.sin(f * 0.9) * 22, el: -20, hand: "grip" }, R: { sh: 96 - Math.sin(f * 0.9) * 22, el: -20, hand: "grip" } }) };
  if (in_(f, B.hurt, B.fear + 14)) return { pos: F(-1.0, 1.9, 2.7), pose: f < B.fear - 10 ? I(f, 5, { L: { sh: 170, el: 6, hand: "grip" }, R: { sh: 40, el: -100, hand: "grip" }, propR: "banana", expr: "happy", fL: [-10, 16], fR: [14, 0] }) : I(f, 5, { L: { sh: 170, el: 6, hand: "grip" }, R: { sh: 120, el: 20, hand: "open" }, expr: "shocked", look: 0.8 }) };
  if (in_(f, B.officials - 3, B.so3 + 6)) return { pos: [cutX1(f), 2.22 - (1 - ramp(f, B.officials - 3, B.officials + 5)) * 2.2, -8.3], pose: I(f, 5, { ...P.selfie, sit: 1 }) };
  if (f >= B.turns - 4) { const u = ramp(f, B.was + 4, B.amonkey + 8); return { pos: [BN[0] - 1.05 - u * 1.6, 1.25 + Math.sin(u * Math.PI * 0.6) * 1.8, BN[2] - 0.3], pose: u > 0 ? I(f, 5, { ...P.panic, look: -0.8 }) : I(f, 5, { ...P.selfie, sit: 1 }) }; }
  return undefined;
};
const m2 = (f: number): St => {
  if (in_(f, B.they5 + 8, B.sacred)) return { pos: Pm(1.55, 1.6, 6.4), pose: I(f, 6, { front: true, R: { sh: 40, el: -150, hand: "grip" }, L: { sh: 30, el: -62, hand: "fist" }, propR: "phone", expr: "laugh", tilt: 8 }) };
  if (in_(f, B.hurt, B.fear + 14)) return { pos: F(1.25, 0.5, 3.2), pose: f < B.fear - 10 ? I(f, 6, { L: { sh: 80, el: -20, hand: "open" }, R: { sh: 80, el: -20, hand: "open" }, expr: "thrilled", front: true }) : I(f, 6, { ...P.panic, air: 0, look: 0.8 }) };
  if (in_(f, B.plan - 2, B.see + 2)) return { pos: G(20.7, -1.5 * (1 - ramp(f, B.plan, B.working - 2)), -0.5), pose: I(f, 6, { ...P.tiffin, expr: "smug", look: -0.5 }) };
  if (in_(f, B.added, B.so3 + 6)) return { pos: [54, 4.72, -12.35], pose: I(f, 6, { ...P.bored, sit: 1, expr: "smug", look: 0.5, tilt: -6 }) };
  return undefined;
};
const m3 = (f: number): St => {
  if (in_(f, B.shred - 4, B.they5 + 2)) return { pos: O(-3.0, 0.4, 7.0), pose: I(f, 7, { ...P.shred, expr: "thrilled", L: { sh: 110 - Math.sin(f * 0.7) * 26, el: -10, hand: "grip" }, R: { sh: 110 + Math.sin(f * 0.7) * 26, el: -10, hand: "grip" } }) };
  if (in_(f, B.hurt, B.fear + 14)) return { pos: F(0.1, 0.5, 3.4), pose: f < B.fear - 10 ? I(f, 7, { front: true, R: { sh: 40, el: -110, hand: "grip" }, L: { sh: 40, el: -110, hand: "grip" }, propR: "bananas", expr: "happy", mouth: 0.3 + 0.3 * Math.sin(f * 0.8) }) : I(f, 7, { ...P.panic, air: 0, look: 0.8 }) };
  if (in_(f, B.plan - 2, B.see + 2)) return { pos: G(20.7, -1.5 * (1 - ramp(f, B.plan + 4, B.working + 2)), 1.6), pose: I(f, 7, { ...P.bored, expr: "smug", look: 0.5 }) };
  if (in_(f, B.officials, B.so3 + 6)) return { pos: [CUT_X(3), 2.22 - (1 - ramp(f, B.officials, B.officials + 8)) * 2.2, -8.3], pose: I(f, 7, { ...P.bored, sit: 1, expr: "smug" }) };
  return undefined;
};
const kid = (f: number): St => {
  if (beamOn(f)) return { pos: G(0.3, 9.42 - beamDrop(f), 4.2), pose: I(f, 8, { ...GEST.cheer }) };
  if (in_(f, B.shred - 4, B.they5 + 2)) { const a = (f / 30) * 9 + 1; return { pos: O(-5.5 + Math.cos(a) * 1.0, 3.0, 8.6 - Math.sin(a) * 1.0), pose: I(f, 8, { ...P.panic, air: 0, expr: "thrilled" }) }; }
  if (in_(f, B.they5 + 8, B.sacred)) return { pos: Pm(-1.75, 1.6, 6.9), pose: I(f, 8, { ...GEST.cheer }) };
  if (in_(f, B.hurt, B.fear + 14)) return { pos: F(0.75, 0.5, 4.1), pose: f < B.fear - 10 ? I(f, 8, { ...GEST.cheer }) : I(f, 8, { ...P.panic, air: 0, look: 0.8 }) };
  if (in_(f, B.officials + 3, B.so3 + 6)) return { pos: [CUT_X(4), 2.22 - (1 - ramp(f, B.officials + 3, B.officials + 11)) * 2.2, -8.3], pose: I(f, 8, { ...GEST.cheer, sit: 1 }) };
  if (f >= B.turns - 4) { const u = ramp(f, B.was + 3, B.amonkey + 6); return { pos: [BN[0] + 0.45 + u * 0.6, 1.28 + Math.sin(u * Math.PI * 0.6) * 2.4, BN[2] - 0.3], pose: u > 0 ? I(f, 8, { ...P.panic }) : I(f, 8, { ...GEST.cheer, sit: 1 }) }; }
  return undefined;
};
const sound = (f: number, i: number): RigPose => i < 2 ? I(f, 10 + i, { ...P.hoot, y: -4 - Math.abs(Math.sin(f * 0.6 + i)) * 10 }) : i < 4 ? I(f, 10 + i, { ...bark, lean: Math.sin(f * 0.9 + i) * 5 }) : I(f, 10 + i, { ...P.scream, lean: -5 + Math.sin(f * 0.5 + i) * 3 });
const mim = (i: number) => (f: number): St => {
  const z = ROWZ[i], s = z >= 0 ? 1 : -1, row: V3 = G(ROWX, 0, z);
  if (in_(f, B.hired - 6, B.delhi)) { const u = ramp(f, B.hired - 4, B.men + 2); return { pos: G(ROWX, 0, z + s * (1 - u) * 9), pose: u < 1 ? Wk(f, 10 + i, -s, { expr: "neutral" }) : f < B.scream - 2 ? I(f, 10 + i, { ...GEST.hips, expr: "neutral" }) : I(f, 10 + i, i % 2 ? { ...P.hoot } : { ...P.scream }) }; }
  if (i === 3 && in_(f, B.replaced - 8, B.forty2 + 14)) { const u = ramp(f, B.replaced - 6, B.monkey2 - 2), v = ramp(f, B.forty2, B.forty2 + 14); return { pos: v > 0 ? lv(G(21.6, 0, 0.2), row, v) : lv(G(21.4, 0, -7), G(21.6, 0, 0.2), u), pose: u < 1 ? Wk(f, 13, -1, { expr: "happy" }) : v > 0 ? Wk(f, 13, 0, { back: true }) : I(f, 13, { ...P.salute, expr: "happy" }) }; }
  if (in_(f, B.forty2 + 2, B.for)) { const u = i === 3 ? 1 : ramp(f, B.forty2 + 2, B.men2 + 6), cue = [B.hoot, B.hoot, B.bark, B.bark, B.screech, B.screech][i] - 2, home = Math.max(0, f - (B.temp + 6)) * 0.45;
    return { pos: G(ROWX, 0, z + s * ((1 - u) * 9 + home)), pose: u < 1 || home > 0 ? Wk(f, 10 + i, home > 0 ? s : -s, { expr: home > 0 ? "happy" : "neutral" }) : f < cue ? I(f, 10 + i, { ...GEST.hips, expr: "neutral" }) : f < B.worked ? sound(f, i) : I(f, 10 + i, { ...GEST.hips, expr: "smug" }) }; }
  if (in_(f, B.so3 + 2, B.fourteen - 6)) return { pos: row, pose: sound(f, i) };
  if ((i === 0 || i === 4) && f >= B.back2 - 6) return { pos: [BN[0] + (i === 0 ? -2.5 : 2.4), 0, BN[2] - 1.5], pose: f < B.was + 4 ? I(f, 10 + i, { ...GEST.hips, expr: "worried" }) : I(f, 10 + i, { ...GEST.cheer }) };
  return undefined;
};
const clerk = (f: number): St => in_(f, B.they1 - 10, B.they3) ? { pos: O(0.4, 0, -5.5), pose: f < B.lunches - 2 ? I(f, 20, { ...P.lunch }) : I(f, 20, { front: true, R: { sh: 88, el: 6, hand: "open" }, L: { sh: 30, el: -40 }, expr: "shocked", look: 0.8, lean: 6 }) } : undefined;
const offF = (f: number): St => in_(f, B.they1 - 10, B.they3 + 6) ? { pos: O(5.2, 0, -5.0), pose: f < B.phones - 1 ? I(f, 21, { front: true, R: { sh: 96, el: -70, hand: "grip" }, L: { sh: 14, el: -20 }, propR: "phone", expr: "happy", tilt: 8 }) : I(f, 21, { ...cheeks }) } : undefined;
const babu = (f: number): St => in_(f, B.shred - 10, B.they5 + 2) ? { pos: O(-8.0, 0.4, 7.4), pose: I(f, 22, { front: true, L: { sh: 0, el: 0, hand: "open", at: [-70, -440] }, R: { sh: 0, el: 0, hand: "open", at: [70, -440] }, expr: "shocked" }) } : undefined;
const handler = (f: number): St => {
  if (in_(f, B.fear - 14, B.about + 8)) return { pos: F(4.2, 0, 3.4), pose: I(f, 23, { ...leashL, expr: "happy" }) };
  if (in_(f, B.see - 6, B.so2)) return { pos: G(22.2, 0, -1.9), pose: f < B.three ? I(f, 23, { ...leashL, expr: f < B.leash ? "happy" : "worried" }) : f < B.jail ? I(f, 23, { ...leashL, expr: "shocked" }) : I(f, 23, { front: true, L: { sh: 0, el: 0, hand: "grip", at: [-70, -250] }, R: { sh: 0, el: 0, hand: "grip", at: [70, -250] }, expr: "worried" }) };
  return undefined;
};
const ranger = (f: number): St => { if (!in_(f, B.see - 6, B.so2)) return undefined; const u = ramp(f, B.see - 6, B.see + 10), j = jabAt(f, B.leash, 6);
  return { pos: lv(G(20.8, 0, 7.5), G(21.4, 0, 2.7), u), pose: u < 1 ? Wk(f, 24, 1, { front: true, L: { sh: 34, el: -96, hand: "grip" }, propL: "rulebook", expr: "fierce" }) : f < B.best ? I(f, 24, { ...P.law, R: { sh: 80 + j * 14, el: 10, hand: "point" } }) : I(f, 24, { ...GEST.hips, expr: "fierce", look: 0.6 }) }; };
const cop = (f: number): St => {
  if (f < B.this) return { pos: G(4.4, 0, -9.6), pose: I(f, 25, { expr: f < B.scream ? "neutral" : "surprised", look: -0.5 }) };
  if (in_(f, B.they5, B.sacred)) return { pos: lv(Pm(-3.4, 0.4, 4.6), Pm(-0.9, 0.4, 5.0), ramp(f, B.nobody - 7, B.nobody + 1)), pose: f < B.nobody - 6 ? I(f, 25, { ...cheeks }) : f < B.dare + 2 ? I(f, 25, { ...GEST.pointL, expr: "fierce" }) : I(f, 25, { front: true, L: { sh: 20, el: -100, hand: "fist" }, R: { sh: 20, el: -100, hand: "fist" }, expr: "whistle", look: 0.7, tilt: 8 }) };
  return undefined;
};
const feeder = (f: number): St => in_(f, B.hurt, B.fear + 14) ? { pos: F(-0.55, 0, 4.9), pose: I(f, 26, { back: true, R: { sh: 70 + Math.sin(f * 0.25) * 8, el: -24, hand: "grip" }, L: { sh: 12, el: -10 }, propR: "banana" }) } : undefined;
const student = (_f: number): St => undefined;
const auntie = (_f: number): St => undefined;
const FN: Record<string, (f: number) => St> = { lanOff, lanOn, chief, boss, m1, m2, m3, kid, clerk, offF, babu, handler, ranger, cop, feeder, student, auntie, ...Object.fromEntries(MIMW.map((_, i) => ["mim" + i, mim(i)])) };
export const castAt = (f: number) => Object.fromEntries(ACTORS.map((a) => [a.id, FN[a.id](f)])) as Record<string, St>;
