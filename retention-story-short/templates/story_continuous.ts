// "The Rats With No Tails": one continuous camera path through one doll-house world, timed to the words (beats.json).
import B from "./beats.json";
import { SEW, BATH, BX, OFF, FARM, landH, V3 } from "./terrain";
export { SEW, BATH, BX, OFF, FARM, landH }; export type { V3 };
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
  [0, 1, 2.75, 0.62, 4.3, 2.35, 1.05, 54, 0.03],                                    // low and wide, on the catcher
  [B.letting - 2, 18, 0.7, 0.42, 3.7, 0.1, 0.62, 54, -0.03],
  [B.gov - 6, 26, OFF - 0.7, 0.95, 4.6, OFF, 1.65, 50, 0.02],
  [B.hanoi - 8, 30, 10.6, SEW + 0.9, 4.9, 9.8, SEW + 1.7, 56, -0.02],
  [B.loved - 4, 20, 4.5, SEW + 0.62, 3.9, 3.4, SEW + 1.0, 56, 0.03],
  [B.came - 4, 34, BX[1] + 0.2, 0.7, 3.9, BX[1] + 1.6, 3.4, 62, 0],                 // worm's-eye up the pipe
  [B.pipes + 8, 26, BX[1] - 0.5, BATH + 0.8, 3.9, BX[1], BATH + 1.2, 54, -0.02],
  [B.french - 2, 16, BX[1] + 0.5, BATH + 0.7, 1.0, BX[1], BATH + 0.95, 50, 0.04],
  [B.houses - 6, 24, BX[1] + 0.4, BATH + 1.7, 44, BX[1] + 0.4, BATH + 1.7, 42, 0],
  [B.plague - 4, 26, OFF - 0.3, 0.95, 4.2, OFF + 0.3, 1.8, 50, -0.02],
  [B.hired - 2, 30, 11.4, SEW + 0.9, 4.7, 12, SEW + 1.7, 56, 0.02],
  [B.killed - 2, 22, 14.9, SEW + 0.9, 4.9, 15.5, SEW + 2.5, 60, -0.02],
  [B.kept - 2, 18, 10, SEW + 0.62, 4.4, 8, SEW + 0.9, 60, 0.03],
  [B.walked, 24, 13.6, SEW + 0.85, 4.7, 14.4, SEW + 1.5, 56, 0],
  [B.official - 2, 22, OFF - 0.5, 1.2, 3.2, OFF, 1.55, 50, 0.02],
  [B.pay - 4, 18, OFF - 1.5, 1.2, 2.0, OFF - 2.9, 2.6, 54, -0.03],
  [B.proud - 2, 16, OFF + 0.3, 1.45, 1.5, OFF, 1.62, 46, 0.03],
  [B.nobody - 2, 18, OFF - 0.5, 1.5, 1.2, OFF - 0.3, 1.2, 48, -0.02],
  [B.poured - 2, 20, OFF - 2.3, 0.95, 4.5, OFF - 1.6, 1.4, 56, 0.02],
  [B.plan - 2, 14, OFF + 0.5, 1.45, 1.6, OFF, 1.6, 50, -0.03],
  [B.ran - 4, 18, OFF - 1.5, 0.34, 3.9, OFF - 1.5, 0.62, 60, 0.04],
  [B.notail - 4, 12, OFF + 0.2, 0.34, 3.2, OFF + 0.8, 0.56, 48, 0],
  [B.another - 2, 16, OFF - 0.8, 0.6, 4.6, OFF - 1, 0.95, 58, 0.03],
  [B.wait - 3, 10, OFF, 1.5, 1.2, OFF, 1.68, 44, -0.03],
  [B.see - 2, 30, 8.5, SEW + 0.7, 4.1, 8.2, SEW + 1.0, 56, 0.02],
  [B.makes - 4, 22, 9.3, SEW + 0.5, 3.8, 9, SEW + 0.72, 52, -0.02],
  [B.why - 2, 18, 9.9, SEW + 0.8, 3.7, 10, SEW + 1.35, 52, 0.03],
  [B.insp - 4, 36, 44, 0.9, 4.6, 44, 1.6, 54, 0],
  [B.farms - 8, 26, FARM, 1.5, 9, FARM, 1.2, 54, 0.02],
  [B.ratf - 2, 18, FARM - 1, 0.7, 4.4, FARM - 1, 0.62, 50, -0.02],
  [B.hunting - 4, 18, FARM + 6.2, 0.8, 4.6, FARM + 6, 1.15, 52, 0.03],
  [B.raising - 2, 16, FARM + 6.8, 0.45, 3.5, FARM + 7, 0.58, 48, 0],
  [B.cancel - 6, 26, OFF - 0.3, 0.95, 4.4, OFF, 1.85, 50, -0.02],
  [B.city - 2, B.total - B.city - 8, 8, 1.8, 46, 8, 1.8, 40, 0],
];
const roomOf = (x: number, y: number) => (y < -1 ? "sewer" : y > 8 ? `bath${Math.round((x + 10) / 12)}` : x > OFF - 6 && x < OFF + 6 ? "office" : x > 52 ? "farm" : "street");
const K0 = (k: K): Cam => ({ pos: [k[2], k[3], k[4]], look: [k[5], k[6], 0], fov: k[7], roll: k[8] });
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
  const s = Math.sin(f / 17), d = Math.sin(f / 23 + 1), z = Math.max(0.5, c.pos[2] / 10);
  c.pos = [c.pos[0] + 0.5 * s * z, c.pos[1] + 0.2 * d * z, c.pos[2]];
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
