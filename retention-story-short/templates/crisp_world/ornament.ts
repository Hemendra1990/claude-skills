// Costume ornaments shared by people and monkeys (2026-11-11, user: "the dress has to be ornament ready and colourful and different colours").
// Fabric patterns are drawn inside the garment's clip; sashes, epaulettes and necklaces sit on the bones so they move with the pose.
import { G, OUT, ink, ell, pth } from "./kit";
import { Ctx, V } from "./rig";

export const GOLDC = "#F2C230";
export type Pattern = "quilt" | "stripes" | "checks" | "dots" | "bandhani";
const lerpV = (a: V, b: V, k: number): V => ({ x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k });
/** fill the current clip with a fabric pattern over the box x0..x1, y0..y1 */
export const pattern = (g: G, kind: Pattern, col: string, x0: number, y0: number, x1: number, y1: number) => {
  g.save(); g.strokeStyle = col; g.fillStyle = col; g.lineCap = "round";
  if (kind === "quilt") { g.lineWidth = 5; for (let k = -900; k < 900; k += 46) { g.beginPath(); g.moveTo(x0 + k, y0); g.lineTo(x0 + k + (y1 - y0), y1); g.moveTo(x1 - k, y0); g.lineTo(x1 - k - (y1 - y0), y1); g.stroke(); } }
  else if (kind === "stripes") { g.lineWidth = 15; for (let x = x0 + 8; x < x1; x += 44) { g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.stroke(); } }
  else if (kind === "checks") { g.lineWidth = 9; g.globalAlpha = 0.85; for (let x = x0 + 6; x < x1; x += 46) { g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.stroke(); } for (let y = y0 + 6; y < y1; y += 46) { g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); } }
  else if (kind === "dots") { let r = 0; for (let y = y0 + 16; y < y1; y += 40, r++) for (let x = x0 + (r % 2) * 22; x < x1; x += 44) { g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); } }
  else { let r = 0; g.lineWidth = 4; for (let y = y0 + 18; y < y1; y += 46, r++) for (let x = x0 + (r % 2) * 25; x < x1; x += 50) { g.beginPath(); g.moveTo(x, y - 11); g.lineTo(x + 11, y); g.lineTo(x, y + 11); g.lineTo(x - 11, y); g.closePath(); g.stroke(); g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); } }
  g.restore();
};
/** a diagonal sash with a medal */
export const sash = (c: Ctx, col: string, edge = GOLDC) => { const { g, P, d } = c, a = P(-d.shW * 0.74, -d.torso + 10), b = P(d.waist * 0.92, -64);
  const band = (w: number, s: string) => { g.strokeStyle = s; g.lineWidth = w; g.lineCap = "butt"; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); };
  band(56, OUT); band(44, edge); band(30, col); const m = lerpV(a, b, 0.56); ink(g, ell(m.x, m.y, 24, 24), edge, 8); ink(g, ell(m.x, m.y, 10, 10), "#E8283E", 0);
  const rb = pth(`M${m.x - 14} ${m.y + 20} L${m.x - 20} ${m.y + 56} L${m.x} ${m.y + 44} L${m.x + 20} ${m.y + 56} L${m.x + 14} ${m.y + 20}Z`); ink(g, rb, "#E8283E", 7); };
/** fringed shoulder boards */
export const epaulettes = (c: Ctx, col = GOLDC) => { const g = c.g; for (const s of c.sh) { g.strokeStyle = OUT; g.lineWidth = 10; g.lineCap = "round"; for (const k of [-24, -8, 8, 24]) { g.beginPath(); g.moveTo(s.x + k, s.y - 4); g.lineTo(s.x + k * 1.15, s.y + 22); g.stroke(); } g.strokeStyle = col; g.lineWidth = 5; for (const k of [-24, -8, 8, 24]) { g.beginPath(); g.moveTo(s.x + k, s.y - 4); g.lineTo(s.x + k * 1.15, s.y + 20); g.stroke(); } ink(g, ell(s.x, s.y - 12, 42, 17), col, 8); } };
/** a bead necklace, or a marigold garland when big */
export const necklace = (c: Ctx, col = GOLDC, garland = false) => { const { g, P, d } = c, a = P(-d.shW * 0.5, -d.torso + 6), b = P(d.shW * 0.5, -d.torso + 6), m = P(0, -d.torso + (garland ? 210 : 96)), n = garland ? 13 : 11;
  for (let i = 0; i <= n; i++) { const t = i / n, q = { x: (1 - t) * (1 - t) * a.x + 2 * t * (1 - t) * m.x + t * t * b.x, y: (1 - t) * (1 - t) * a.y + 2 * t * (1 - t) * m.y + t * t * b.y }; ink(g, ell(q.x, q.y, garland ? 19 : 10, garland ? 19 : 10), garland ? (i % 2 ? "#FFD21E" : "#FF8A1E") : col, garland ? 6 : 5); }
  if (!garland) { const q = P(0, -d.torso + 56); ink(g, pth(`M${q.x} ${q.y - 4} L${q.x + 16} ${q.y + 18} L${q.x} ${q.y + 40} L${q.x - 16} ${q.y + 18}Z`), "#E8283E", 6); } };
