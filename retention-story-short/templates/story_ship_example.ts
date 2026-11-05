// "The King Who Packed His Own Water": one continuous camera path through one connected world, timed to the words (beats.json).
import B from "./beats.json";
import { DECK, HOLD, PAL, LON, OPR, SHRINE, GALLEY, JARX, landH, V3 } from "./terrain";
export { DECK, HOLD, PAL, LON, OPR, SHRINE, GALLEY, JARX, landH }; export type { V3 };
export const FPS = 30;
export const TOTAL_OUT: number = B.total;
export const W = B;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
export type Light = "day" | "golden" | "night";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: string; near?: number };
export const SHOTS: ShotDef[] = [{ id: 1, a: 0, b: TOTAL_OUT, light: "day", crowd: "all", near: 0.12 }];
export const shotAt = (_f: number) => SHOTS[0];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
/** [frame the move starts, frames it takes, camera x, y, z, look x, y, fov, roll] */
type K = [number, number, number, number, number, number, number, number, number];
export const KEYS: K[] = [
  [0, 1, 1.4, DECK + 0.6, 6.2, 1.1, DECK + 2.1, 66, 0.03],                          // low on the deck: jar swinging, king pointing
  [1, Math.max(20, B.notb - 8), 0.2, DECK + 0.9, 4.6, 0.8, DECK + 1.9, 62, -0.02],                    // the hook travels, it never parks
  [B.notb - 2, 16, 1.3, DECK + 1.0, 4.2, 0.6, DECK + 1.55, 54, -0.02],
  [B.giant - 6, 14, 2.2, DECK + 1.0, 5.4, JARX, DECK + 2.3, 60, 0.02],
  [B.giant + 16, 36, 3.4, HOLD + 0.9, 4.8, JARX, HOLD + 1.25, 62, 0],               // follow the jar down through the ship
  [B.filled - 2, 18, 0.2, HOLD + 1.5, 3.6, 1.4, HOLD + 1.9, 52, -0.02],
  [B.coins - 2, 18, -0.9, HOLD + 0.8, 4.6, -1.7, HOLD + 1.9, 60, 0.02],
  [B.today - 2, 22, 1.6, HOLD + 0.7, 6.3, 1.6, HOLD + 1.5, 74, 0],
  [B.eng - 8, 26, 6.4, DECK + 0.8, 5, 4.2, DECK + 1.5, 58, 0.02],
  [B.surr + 2, 28, 0, 2, 88, 0, 1.4, 40, 0],                                        // a tiny ship, all that water
  [B.care - 12, 24, 0.5, DECK + 1.2, 3.2, 0.1, DECK + 1.62, 50, -0.02],
  [B.this - 6, 30, PAL + 0.6, 1.1, 2.6, PAL + 0.1, 1.75, 54, 0.02],
  [B.invited - 2, 18, PAL + 0.15, 1.7, 1.2, PAL + 0.15, 1.85, 50, -0.02],
  [B.now - 2, 20, PAL + 2.4, 1.1, 3.0, PAL + 1.2, 1.7, 56, 0.02],
  [B.stranger + 2, 34, GALLEY + 1.4, 1.0, 4.6, GALLEY + 0.4, 1.3, 56, 0],
  [B.beef - 2, 14, GALLEY + 0.4, 1.25, 2.3, GALLEY - 0.1, 1.5, 50, -0.03],
  [B.god - 8, 22, SHRINE + 0.4, 0.9, 3.9, SHRINE, 2.1, 56, 0.02],
  [B.wait - 2, 12, SHRINE + 2.7, 1.45, 2.4, SHRINE + 2.5, 1.65, 46, -0.03],
  [B.see - 2, 22, SHRINE - 2.8, 1.0, 4.2, SHRINE - 3.6, 2.0, 56, 0.02],
  [B.priests - 2, 16, SHRINE - 3.0, 1.45, 2.2, SHRINE - 3.3, 1.62, 48, -0.02],
  [B.meal - 6, 24, GALLEY - 0.1, 1.45, 1.6, GALLEY - 0.2, 1.05, 50, 0.02],
  [B.holy - 6, 24, 3.2, HOLD + 0.9, 3.8, JARX, HOLD + 1.5, 54, 0],
  [B.reached - 8, 34, LON - 2, 1.0, 5.8, LON, 2.3, 58, 0],
  [B.kings - 2, 22, LON - 4.8, 0.9, 5, LON - 3.6, 1.65, 60, 0.02],
  [B.ready - 2, 16, LON, 1.5, 0.2, LON, 1.72, 50, -0.02],
  [B.then2, 18, LON + 3, 1.0, 5, LON + 4, 1.8, 54, 0.02],
  [B.surgery - 4, 18, LON + 7.6, 1.1, 4.8, LON + 8.6, 2.2, 58, 0],
  [B.off - 2, 20, LON - 1, 1.0, 6, LON - 1, 1.9, 62, -0.02],
  [B.final - 4, 22, LON - 6.2, 1.4, 1.6, LON - 7.0, 1.55, 50, 0.02],
  [B.other - 14, 24, OPR - 0.8, 1.4, 5.2, OPR, 1.5, 56, 0],
  [B.table - 10, 30, OPR + 0.1, 1.45, 4.9, OPR + 0.1, 1.3, 50, 0],
];
const roomOf = (x: number, y: number) => (y < -0.4 ? "hold" : y > 6.6 ? "deck" : x < -25 ? "palace" : x > OPR - 8 ? "opr" : x > 30 ? "hall" : x < 0.5 ? "shrine" : "galley");
/** near cameras look ahead into the room instead of tilting steeply toward z = 0 */
const K0 = (k: K): Cam => ({ pos: [k[2], k[3], k[4]], look: [k[5], k[6], k[4] < 3.5 ? k[4] - 4 : 0], fov: k[7], roll: k[8] });
const mix = (a: Cam, b: Cam, u: number): Cam => ({ pos: a.pos.map((v, i) => v + (b.pos[i] - v) * u) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * u) as V3, fov: a.fov + (b.fov - a.fov) * u, roll: a.roll + (b.roll - a.roll) * u });
export const camAt = (_id: number, f: number): Cam => {
  let c = K0(KEYS[0]), bump = 0;
  for (let i = 1; i < KEYS.length; i++) {
    const k = KEYS[i], a = KEYS[i - 1]; if (f < k[0]) break;
    const u = clamp01((f - k[0]) / k[1]);
    c = mix(c, K0(k), glide(u));
    // leaving a room: step out past the open front, so the path never crosses a floor or a side wall
    if (u < 1 && roomOf(a[2], a[3]) !== roomOf(k[2], k[3])) bump = Math.max(bump, Math.min(1, Math.min(u, 1 - u) * 4.5));
  }
  if (bump > 0) c.pos[2] += (Math.max(c.pos[2], 8.8) - c.pos[2]) * smooth(bump);
  // keep drifting between moves: never a parked camera
  const s = Math.sin(f / 13), d = Math.sin(f / 19 + 1), z = Math.max(0.7, c.pos[2] / 8);
  c.pos = [c.pos[0] + 1.05 * s * z, c.pos[1] + 0.42 * d * z, c.pos[2]];
  c.roll += 0.012 * Math.sin(f / 31);
  return c;
};
export type Dof = { cInf: number; focus?: (f: number) => V3 };
/** real depth: blur what is behind the subject in close work, keep wide shots sharp (user limit: hero action stays readable) */
export const dofAt = (f: number): Dof => { const c = camAt(1, f), near = clamp01((9 - c.pos[2]) / 5); return { cInf: 0.6 + 2.2 * near }; };
export const FLASH_AT = -99;
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [];
export const D0 = 0;
