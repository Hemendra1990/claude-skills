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
export const SHOTS: ShotDef[] = [{ id: 1, a: 0, b: TOTAL_OUT, light: "day", crowd: "all", near: 0.3 }];
export const shotAt = (_f: number) => SHOTS[0];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
/** [frame the move starts, frames it takes, camera x, y, z, look x, y, fov, roll] */
type K = [number, number, number, number, number, number, number, number, number];
const FL = 1.1; // lens height above a floor when framing a person
export const KEYS: K[] = [
  [0, 1, 2.4, 1.3, 9, 2.3, 1.15, 25, 0.02],
  [B.letting - 2, 18, 0.2, 0.9, 9, 0.0, 0.85, 22, -0.03],                // rat runs away
  [B.gov - 6, 26, OFF, 1.5, 11, OFF, 1.5, 26, 0.02],                    // the whole street to the office
  [B.hanoi - 8, 30, 10, SEW + 2.4, 13, 10, SEW + 2.3, 34, -0.02],       // down into the sewer
  [B.loved - 4, 20, 4, SEW + 1.4, 10, 3, SEW + 1.1, 28, 0.03],
  [B.came - 4, 34, BX[1] + 1.4, 2.4, 10, BX[1] + 1.5, 2.4, 14, 0],      // up the pipe
  [B.pipes + 8, 26, BX[1], BATH + 1.7, 10, BX[1], BATH + 1.5, 20, -0.02],
  [B.french - 2, 16, BX[1], BATH + 1.2, 9, BX[1], BATH + 1.0, 14, 0.04],
  [B.houses - 6, 24, BX[1] + 0.4, BATH + 1.7, 44, BX[1] + 0.4, BATH + 1.7, 42, 0],
  [B.plague - 4, 26, OFF, 1.7, 11, OFF, 1.6, 26, -0.02],
  [B.hired - 2, 30, 12, SEW + 2.2, 12, 12, SEW + 2.1, 30, 0.02],
  [B.killed - 2, 22, 15.5, SEW + 2.6, 12, 15.5, SEW + 2.6, 26, -0.02],
  [B.kept - 2, 18, 10, SEW + 1.6, 14, 8, SEW + 1.6, 34, 0.03],
  [B.walked, 24, 14.4, SEW + 1.6, 12, 14.4, SEW + 1.6, 26, 0],
  [B.official - 2, 22, OFF, 1.8, 10, OFF, 1.75, 20, 0.02],
  [B.pay - 4, 18, OFF - 2.6, 2.9, 10, OFF - 2.6, 2.8, 20, -0.03],
  [B.proud - 2, 16, OFF, 1.7, 9.2, OFF, 1.8, 15, 0.03],
  [B.nobody - 2, 18, OFF, 1.3, 9, OFF - 0.2, 1.2, 14, -0.02],
  [B.poured - 2, 20, OFF - 1, 1.5, 13, OFF - 2, 1.4, 30, 0.02],
  [B.plan - 2, 14, OFF, 1.7, 9.4, OFF, 1.7, 15, -0.03],
  [B.ran - 4, 18, OFF - 1.4, 0.8, 9, OFF - 1.2, 0.7, 20, 0.04],
  [B.notail - 4, 12, OFF + 0.5, 0.6, 8.6, OFF + 0.5, 0.5, 12, 0],
  [B.another - 2, 16, OFF - 0.6, 1.0, 12, OFF - 0.8, 0.9, 28, 0.03],
  [B.wait - 3, 10, OFF, 1.8, 9, OFF, 1.85, 16, -0.03],
  [B.see - 2, 30, 8, SEW + 1.5, 9.5, 8, SEW + 1.3, 22, 0.02],           // down: the mechanism
  [B.makes - 4, 22, 8.6, SEW + 1.0, 9, 8.6, SEW + 0.9, 16, -0.02],
  [B.why - 2, 18, 9.8, SEW + 1.2, 9, 9.8, SEW + 1.2, 16, 0.03],
  [B.insp - 4, 36, 44, 1.5, 13, 44, 1.5, 30, 0],                        // out along the street
  [B.farms - 8, 26, FARM, 1.6, 15, FARM, 1.3, 34, 0.02],
  [B.ratf - 2, 18, FARM - 1, 1.0, 9, FARM - 1, 0.8, 18, -0.02],
  [B.hunting - 4, 18, FARM + 6.6, 1.2, 10, FARM + 6.6, 1.1, 22, 0.03],
  [B.raising - 2, 16, FARM + 7, 0.8, 9, FARM + 7, 0.7, 13, 0],
  [B.cancel - 6, 26, OFF, 1.7, 11, OFF, 1.7, 24, -0.02],
  [B.city - 2, B.total - B.city - 8, 8, 1.8, 46, 8, 1.8, 40, 0],        // everything, full of rats
];
const K0 = (k: K): Cam => ({ pos: [k[2], k[3], k[4]], look: [k[5], k[6], 0], fov: k[7], roll: k[8] });
const mix = (a: Cam, b: Cam, u: number): Cam => ({ pos: a.pos.map((v, i) => v + (b.pos[i] - v) * u) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * u) as V3, fov: a.fov + (b.fov - a.fov) * u, roll: a.roll + (b.roll - a.roll) * u });
export const camAt = (_id: number, f: number): Cam => {
  let c = K0(KEYS[0]);
  for (let i = 1; i < KEYS.length; i++) { const k = KEYS[i]; if (f < k[0]) break; c = mix(c, K0(k), glide((f - k[0]) / k[1])); }
  // keep drifting between moves: never a parked camera
  const s = Math.sin(f / 26), d = Math.sin(f / 41 + 1);
  c.pos = [c.pos[0] + 0.32 * s, c.pos[1] + 0.16 * d, c.pos[2]];
  return c;
};
export type Dof = { cInf: number; focus?: (f: number) => V3 };
export const dofAt = (_f: number): Dof => ({ cInf: 1.5 });
export const FLASH_AT = -99;
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [];
export const D0 = 0;
