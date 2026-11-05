// Savanna cast v2: proper 2D cartoon characters in the channel's ToonStudio look (bezier silhouettes, flat colour +
// cel-shadow crescent + soft highlight, one dark-brown outline #3A2416 of constant weight, big glossy eyes with two
// glints, blush, shaped mouths). Every animal is a layered vector puppet drawn into the 1000 x 900 design canvas,
// soles at y = 870, FACING LEFT (the card is mirrored for a right-facing animal); legs are jointed tubes so walk / run
// / crouch poses are continuous. Ants are 400 x 240 cards (facing left, feet at y = 196).
// Public API is unchanged from v1 (cast.ts imports drawAnimal / ant / elephantTrunk / ANCHOR / SPECIES_SCALE).
import { Pen } from "./toon";
export { fxWind, fxIsland, fxPlate, fxPant, fxScuffle, fxSpeed, fxWhistle } from "./animals_v1";

type P2 = [number, number];
type G = CanvasRenderingContext2D;
const rad = (d: number) => (d * Math.PI) / 180;
const TWO = Math.PI * 2;
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

// ---------------- style (ToonStudio palette) ----------------
export const OUT = "#3A2416";
const EYE_W = "#FFFFFF", PUPIL = "#231815", MOUTH_IN = "#5E1A1A", TONGUE = "#D8605A", TEETH = "#FFFDF5", CHEEK = "rgba(208,122,98,0.55)";
const OL = 7.5;                        // outline weight in design units (~0.9 % of character height)

export const SPECIES_SCALE = { elephant: 1, lion: 0.52, zebra: 0.5, buffalo: 0.56 } as const;
export type Species = keyof typeof SPECIES_SCALE;
export type Gait = "stand" | "walk" | "run" | "crouch" | "pounce" | "sit" | "graze" | "brace" | "back";
export type AnimalOpts = {
  mode?: Gait; walk?: number; expr?: string; blink?: number; look?: number; light?: number; seed?: number;
  trunkReach?: number; trunkUp?: number; ear?: number; young?: number;
  mouth?: "closed" | "open" | "lick" | "pant" | "smirk"; tail?: number; head?: number; tilt?: number;
};

// ---------------- drawing kit ----------------
/** Catmull-Rom resample of a polyline (n samples per segment) */
const smoothPts = (pts: P2[], n = 8): P2[] => {
  if (pts.length < 3) return pts;
  const out: P2[] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let k = 0; k < n; k++) {
      const t = k / n, t2 = t * t, t3 = t2 * t;
      out.push([0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
        0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)]);
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
};
/** closed tube outline along a centre line with per-point widths, round caps */
const tube = (ctr: P2[], w: number[], capA = true, capB = true): Path2D => {
  const c = smoothPts(ctr, 8);
  const ww = c.map((_, i) => { const u = (i / (c.length - 1)) * (w.length - 1), k = Math.floor(u), f = u - k; return (w[k] + ((w[Math.min(w.length - 1, k + 1)] ?? w[k]) - w[k]) * f) / 2; });
  const L: P2[] = [], R: P2[] = [];
  c.forEach((q, i) => {
    const a = c[Math.max(0, i - 1)], b = c[Math.min(c.length - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1]; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l;
    L.push([q[0] - dy * ww[i], q[1] + dx * ww[i]]); R.push([q[0] + dy * ww[i], q[1] - dx * ww[i]]);
  });
  const p = new Path2D();
  p.moveTo(...L[0]);
  for (const q of L) p.lineTo(...q);
  const e = c[c.length - 1], e0 = c[c.length - 2], ae = Math.atan2(e[1] - e0[1], e[0] - e0[0]);
  if (capB) p.arc(e[0], e[1], ww[ww.length - 1], ae + Math.PI / 2, ae - Math.PI / 2, true); else p.lineTo(...R[R.length - 1]);
  for (let i = R.length - 1; i >= 0; i--) p.lineTo(...R[i]);
  const s = c[0], s1 = c[1], as = Math.atan2(s1[1] - s[1], s1[0] - s[0]);
  if (capA) p.arc(s[0], s[1], ww[0], as - Math.PI / 2, as + Math.PI / 2, true);
  p.closePath();
  return p;
};
const ell = (cx: number, cy: number, rx: number, ry: number, rot = 0) => { const p = new Path2D(); p.ellipse(cx, cy, rx, ry, rot, 0, TWO); return p; };
/** flat fill + cel shadow crescent (bottom-right, away from the upper-left key) + soft rim light + outline */
const cel = (g: G, p: Path2D, base: string, shade: string, o: { off?: P2; light?: string; loff?: P2; ol?: number } = {}) => {
  const [ox, oy] = o.off ?? [14, 16];
  g.fillStyle = shade; g.fill(p);
  g.save(); g.clip(p); g.translate(-ox, -oy); g.fillStyle = base; g.fill(p); g.restore();
  if (o.light) { const [lx, ly] = o.loff ?? [10, 12]; g.save(); g.clip(p); g.fillStyle = o.light; g.fill(p); g.translate(lx, ly); g.fillStyle = base; g.fill(p); g.restore(); }
  const w = o.ol ?? OL;
  if (w > 0) { g.lineWidth = w; g.strokeStyle = OUT; g.lineJoin = "round"; g.lineCap = "round"; g.stroke(p); }
};
const flat = (g: G, p: Path2D, fill: string, ol = OL) => { g.fillStyle = fill; g.fill(p); if (ol) { g.lineWidth = ol; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(p); } };
const line = (g: G, pts: P2[], w: number, col = OUT) => {
  g.beginPath(); smoothPts(pts, 6).forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])));
  g.lineWidth = w; g.strokeStyle = col; g.lineCap = "round"; g.lineJoin = "round"; g.stroke();
};
const dot = (g: G, x: number, y: number, r: number, c: string) => { g.beginPath(); g.arc(x, y, r, 0, TWO); g.fillStyle = c; g.fill(); };

// ---------------- eyes / brows / mouths (ToonStudio construction) ----------------
type EyeExpr = "neutral" | "happy" | "relief" | "angry" | "stern" | "shock" | "alert" | "sly" | "squint" | "tired" | "sad" | "sleep";
/** one eye: white sclera, big dark iris, two glints, upper lid line; s = size (rx), near = slightly bigger + rounder */
const eye = (g: G, x: number, y: number, s: number, expr: string, blink: number, look: number, flipLid = 1) => {
  const e = expr as EyeExpr;
  if (blink >= 0.75 || e === "sleep") { line(g, [[x - s, y + s * 0.1], [x, y + s * 0.45], [x + s, y + s * 0.1]], s * 0.28); return; }
  if (e === "happy" || e === "relief") { line(g, [[x - s, y + s * 0.35], [x, y - s * 0.4], [x + s, y + s * 0.35]], s * 0.3); return; }
  const ry = s * (e === "shock" ? 1.32 : e === "alert" ? 1.22 : 1.15);
  const scl = ell(x, y, s * (e === "shock" ? 1.08 : 1), ry);
  g.fillStyle = EYE_W; g.fill(scl);
  g.save(); g.clip(scl);
  const pr = s * (e === "shock" ? 0.42 : 0.66);
  const px = x + look * s * 0.32 - s * 0.06, py = y + s * 0.08;
  dot(g, px, py, pr, PUPIL);
  dot(g, px - pr * 0.38, py - pr * 0.42, pr * 0.3, "#ffffff");
  dot(g, px + pr * 0.35, py + pr * 0.38, pr * 0.13, "#ffffff");
  // lids
  const lid = e === "sly" || e === "squint" ? 0.52 : e === "tired" || e === "sad" ? 0.42 : e === "angry" || e === "stern" ? 0.38 : 0;
  if (lid > 0) {
    const top = y - ry, h = ry * 2 * lid;
    const p = new Path2D();
    if (e === "angry" || e === "stern") { p.moveTo(x - s * 1.3, top - 5); p.lineTo(x + s * 1.3, top - 5); p.lineTo(x + s * 1.3, top + h * (flipLid > 0 ? 1.6 : 0.4)); p.lineTo(x - s * 1.3, top + h * (flipLid > 0 ? 0.4 : 1.6)); p.closePath(); }
    else if (e === "sad") { p.moveTo(x - s * 1.3, top - 5); p.lineTo(x + s * 1.3, top - 5); p.lineTo(x + s * 1.3, top + h * (flipLid > 0 ? 0.5 : 1.5)); p.lineTo(x - s * 1.3, top + h * (flipLid > 0 ? 1.5 : 0.5)); p.closePath(); }
    else p.rect(x - s * 1.3, top - 5, s * 2.6, h + 5);
    g.restore();
    g.save(); g.clip(scl); g.fillStyle = (g as unknown as { _lid?: string })._lid ?? "#999"; g.fill(p); g.restore();
    g.save(); g.clip(scl); g.lineWidth = s * 0.22; g.strokeStyle = OUT; g.stroke(p); g.restore();
  } else g.restore();
  g.lineWidth = Math.max(4, s * 0.17); g.strokeStyle = OUT; g.stroke(scl);
};
const setLid = (g: G, c: string) => { (g as unknown as { _lid?: string })._lid = c; };
/** brow over an eye: thick tapered dash; tilt + = inner end down (angry), - = inner end up (sad/worried) */
let browCol = OUT;
const brow = (g: G, x: number, y: number, s: number, expr: string, inner: 1 | -1) => {
  const e = expr as EyeExpr;
  if (e === "sleep" || e === "happy" || e === "relief") return;
  const lift = e === "shock" || e === "alert" ? -s * 0.55 : e === "angry" || e === "stern" ? s * 0.15 : 0;
  const tilt = e === "angry" || e === "stern" ? 0.5 : e === "sad" || e === "tired" ? -0.45 : e === "sly" ? 0.18 : 0;
  const by = y - s * 1.75 + lift;
  const a: P2 = [x + inner * s * 0.95, by + tilt * s * 0.6], b: P2 = [x - inner * s * 0.85, by - tilt * s * 0.6];
  line(g, [a, [(a[0] + b[0]) / 2, Math.min(a[1], b[1]) - s * 0.18], b], s * 0.4, browCol);
};
type MouthK = "smile" | "grin" | "open" | "O" | "frown" | "smirk" | "lick" | "pant" | "roar" | "line";
const mouth = (g: G, x: number, y: number, s: number, k: MouthK) => {
  if (k === "smile") { line(g, [[x - s, y - s * 0.15], [x, y + s * 0.35], [x + s, y - s * 0.2]], s * 0.2); return; }
  if (k === "line") { line(g, [[x - s * 0.7, y], [x + s * 0.7, y + s * 0.05]], s * 0.2); return; }
  if (k === "frown") { line(g, [[x - s * 0.8, y + s * 0.25], [x, y - s * 0.15], [x + s * 0.8, y + s * 0.25]], s * 0.2); return; }
  if (k === "smirk") { line(g, [[x - s, y + s * 0.05], [x + s * 0.2, y + s * 0.2], [x + s * 0.9, y - s * 0.25]], s * 0.2); return; }
  if (k === "lick") {
    line(g, [[x - s, y - s * 0.1], [x, y + s * 0.25], [x + s, y - s * 0.15]], s * 0.2);
    const t = ell(x - s * 0.35, y + s * 0.45, s * 0.38, s * 0.42, 0.3); flat(g, t, TONGUE, s * 0.16);
    line(g, [[x - s * 0.35, y + s * 0.2], [x - s * 0.33, y + s * 0.55]], s * 0.08, "rgba(94,26,26,0.6)");
    return;
  }
  // open mouths: dark inside + tongue + teeth
  const w = k === "O" ? s * 0.55 : k === "roar" ? s * 1.15 : s * 0.95, h = k === "O" ? s * 0.65 : k === "roar" ? s * 1.05 : k === "pant" ? s * 0.75 : s * 0.6;
  const m = new Path2D();
  if (k === "O") m.ellipse(x, y + h * 0.3, w, h, 0, 0, TWO);
  else { m.moveTo(x - w, y - h * 0.1); m.quadraticCurveTo(x, y + h * 0.15, x + w, y - h * 0.1); m.quadraticCurveTo(x + w * 0.8, y + h * 1.4, x, y + h * 1.25); m.quadraticCurveTo(x - w * 0.8, y + h * 1.4, x - w, y - h * 0.1); m.closePath(); }
  g.fillStyle = MOUTH_IN; g.fill(m);
  g.save(); g.clip(m);
  dot(g, x + w * 0.1, y + h * 1.2, w * 0.62, TONGUE);
  if (k === "grin" || k === "roar" || k === "open") { g.fillStyle = TEETH; g.fillRect(x - w, y - h * 0.3, w * 2, h * 0.32); }
  if (k === "roar") { for (const sx of [-0.6, 0.55]) { const f = new Path2D(); f.moveTo(x + sx * w - 9, y); f.lineTo(x + sx * w, y + h * 0.42); f.lineTo(x + sx * w + 9, y); f.closePath(); g.fillStyle = TEETH; g.fill(f); } }
  g.restore();
  g.lineWidth = s * 0.17; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(m);
  if (k === "pant") { const t = tube([[x + w * 0.2, y + h * 0.9], [x + w * 0.35, y + h * 1.7], [x + w * 0.2, y + h * 2.3]], [s * 0.6, s * 0.62, s * 0.5]); flat(g, t, TONGUE, s * 0.15); }
};
const blush = (g: G, x: number, y: number, s: number) => { g.fillStyle = CHEEK; g.beginPath(); g.ellipse(x, y, s, s * 0.6, 0, 0, TWO); g.fill(); };

// ---------------- legs ----------------
/** a leg as a 3-joint chain: hip -> knee -> ankle -> toe; walk phase swings it. Front legs: elbow back, wrist low;
 *  hind legs: stifle forward, hock back (the dog-leg shape) */
const legChain = (hip: P2, len0: number, mode: Gait, walk: number, ph: number, front: boolean, k = 1): P2[] => {
  const len = mode === "crouch" ? len0 : Math.max(60, 860 - hip[1]);
  const c = Math.sin(TWO * walk + ph), up = Math.max(0, Math.sin(TWO * walk + ph));
  let sw = 0, lift = 0, bend = 0;
  if (mode === "walk") { sw = c * 0.22 * len; lift = up * 0.12 * len; bend = up * 0.3; }
  else if (mode === "run") { sw = c * 0.45 * len; lift = up * 0.28 * len; bend = up * 0.6; }
  else if (mode === "pounce") { sw = (front ? -0.6 : 0.5) * len; lift = front ? 0.22 * len : 0.05 * len; bend = front ? 0.2 : 0.4; }
  else if (mode === "brace") { sw = (front ? -0.25 : 0.18) * len; }
  else if (mode === "back") { sw = (front ? 0.32 : 0.2) * len; lift = front ? 0.2 * len : 0; bend = front ? 0.45 : 0.15; }
  else if (mode === "crouch") { sw = (front ? -0.5 : 0.26) * len; bend = 0.9; }
  const foot: P2 = [hip[0] + sw, (mode === "crouch" ? 860 : hip[1] + len) - lift];
  const fl = foot[1] - hip[1];
  if (front) {
    const knee: P2 = [hip[0] + sw * 0.35 + len * (0.07 + 0.25 * bend) * k, hip[1] + fl * 0.45];
    const ankle: P2 = [foot[0] + len * 0.02, foot[1] - len * 0.12];
    return [hip, knee, ankle, foot];
  }
  const knee: P2 = [hip[0] + sw * 0.3 - len * (0.12 + 0.2 * bend) * k, hip[1] + fl * 0.4];
  const ankle: P2 = [foot[0] + len * (0.1 + 0.12 * bend) * k, foot[1] - len * 0.26];
  return [hip, knee, ankle, foot];
};
type LimbStyle = { up: [number, number]; low: [number, number, number]; base: string; shade: string; foot: (f: P2) => void };
/** jointed limb: shank + foot first, then the big upper mass (thigh / shoulder) overlapping the knee */
const limb = (g: G, L: P2[], s: LimbStyle) => {
  const [hip, knee, ankle, foot] = L;
  const mid: P2 = [(hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2];
  cel(g, tube([[hip[0], hip[1] - s.up[0] * 0.3], mid, knee, ankle, [foot[0], foot[1] - 12]], [s.up[0], s.up[0] * 0.78, s.up[1], s.low[1], s.low[2]], true, false), s.base, s.shade, { off: [10, 2] });
  s.foot(foot);
};

// =====================================================================================================
// ELEPHANT: chunky blue-grey, big African ear, 3/4 head with both eyes, curling trunk, small tusks
// =====================================================================================================
const EL = { base: "#9EA6B8", shade: "#7F889C", light: "#BFC6D3", far: "#8A92A5", farShade: "#6F788B", ear: "#A9B0C1", earIn: "#D4A7A8", nail: "#F3EAD8", tusk: "#FFF6E2" };
const trunkLocal = (o: AnimalOpts): P2[] => {
  const { trunkReach = 0, trunkUp = 0 } = o;
  const b: P2 = [235, 470];
  const hang: P2[] = [b, [b[0] - 30, b[1] + 110], [b[0] - 38, b[1] + 230], [b[0] - 16, b[1] + 320]];
  const reach: P2[] = [b, [b[0] - 95, b[1] + 40], [b[0] - 205, b[1] - 40], [b[0] - 270, b[1] - 160]];
  const upP: P2[] = [b, [b[0] - 70, b[1] - 10], [b[0] - 95, b[1] - 130], [b[0] - 40, b[1] - 230]];
  const mixP = (A: P2[], B: P2[], t: number) => A.map((p, i): P2 => [p[0] + (B[i][0] - p[0]) * t, p[1] + (B[i][1] - p[1]) * t]);
  return smoothPts(mixP(mixP(hang, reach, trunkReach), upP, trunkUp), 5);
};
/** trunk centre line in final design coords (base at the face -> tip); shared with cast.ts (ants run up it) */
export const elephantTrunk = (o: AnimalOpts): P2[] => {
  const k = 1 - 0.3 * (o.young ?? 0);
  return trunkLocal(o).map(([x, y]): P2 => [560 + (x - 560) * k, 870 - 10 + (y - 870) * k]);
};
export const ANCHOR = { elephantEye: [340, 375] as P2, lionNose: [250, 478] as P2 };
const elephant = (p: Pen, o: AnimalOpts) => {
  const g = p.g;
  const { mode = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, ear = 0, young = 0, tilt = 0, mouth: mo } = o;
  const k = 1 - 0.3 * young;
  g.save();
  if (tilt) { g.translate(560, 870); g.rotate(rad(tilt)); g.translate(-560, -870); }
  g.translate(560 * (1 - k), 870 * (1 - k)); g.scale(k, k);
  const bx = 580, by = 470;
  const leg = (hip: P2, front: boolean, ph: number, far: boolean) => {
    const base = far ? EL.far : EL.base, shade = far ? EL.farShade : EL.shade;
    limb(g, legChain(hip, 330, mode, walk, ph, front, 0.35), { up: [150, 112], low: [108, 100, 112], base, shade, foot: (f) => {
      cel(g, new Path2D(`M ${f[0] - 62} ${f[1] - 30} C ${f[0] - 62} ${f[1] - 2} ${f[0] - 50} ${f[1] + 4} ${f[0]} ${f[1] + 4} C ${f[0] + 50} ${f[1] + 4} ${f[0] + 62} ${f[1] - 2} ${f[0] + 62} ${f[1] - 30} Z`), base, shade, { off: [6, 0] });
      for (const dx of [-30, 0, 30]) flat(g, ell(f[0] + dx - 4, f[1] - 6, 13, 9), EL.nail, 4);
    } });
  };
  leg([bx - 160, by + 90], true, Math.PI, true);
  leg([bx + 165, by + 90], false, 0, true);
  const tl = tube([[bx + 238, by - 40], [bx + 268, by + 30], [bx + 262, by + 120]], [20, 16, 12]);
  cel(g, tl, EL.base, EL.shade, { off: [4, 4] });
  flat(g, new Path2D(`M ${bx + 248} ${by + 118} C ${bx + 236} ${by + 150} ${bx + 250} ${by + 172} ${bx + 262} ${by + 176} C ${bx + 276} ${by + 172} ${bx + 286} ${by + 150} ${bx + 274} ${by + 118} Z`), "#4B4F5C", 5);
  const body = new Path2D(`M ${bx - 230} ${by - 30} C ${bx - 230} ${by - 160} ${bx - 110} ${by - 215} ${bx + 20} ${by - 215} C ${bx + 160} ${by - 215} ${bx + 262} ${by - 140} ${bx + 262} ${by - 10}
    C ${bx + 262} ${by + 110} ${bx + 190} ${by + 175} ${bx + 70} ${by + 170} C ${bx} ${by + 165} ${bx - 60} ${by + 185} ${bx - 120} ${by + 178} C ${bx - 205} ${by + 165} ${bx - 232} ${by + 80} ${bx - 230} ${by - 30} Z`);
  cel(g, body, EL.base, EL.shade, { off: [26, 34], light: EL.light, loff: [16, 20] });
  line(g, [[bx - 60, by + 150], [bx - 20, by + 160], [bx + 20, by + 152]], 5, "rgba(58,36,22,0.3)");
  leg([bx + 150, by + 100], false, Math.PI, false);
  leg([bx - 150, by + 100], true, 0, false);
  const hx = 330, hy = 400;
  flat(g, new Path2D(`M ${hx - 40} ${hy - 120} C ${hx - 110} ${hy - 170} ${hx - 190} ${hy - 130} ${hx - 185} ${hy - 60} C ${hx - 180} ${hy - 20} ${hx - 140} ${hy} ${hx - 100} ${hy - 20} Z`), EL.far);
  const head = new Path2D(`M ${hx - 140} ${hy - 10} C ${hx - 150} ${hy - 120} ${hx - 70} ${hy - 175} ${hx + 20} ${hy - 172} C ${hx + 120} ${hy - 168} ${hx + 170} ${hy - 90} ${hx + 160} ${hy}
    C ${hx + 150} ${hy + 90} ${hx + 80} ${hy + 140} ${hx - 10} ${hy + 140} C ${hx - 90} ${hy + 138} ${hx - 132} ${hy + 80} ${hx - 140} ${hy - 10} Z`);
  cel(g, head, EL.base, EL.shade, { off: [18, 22], light: EL.light, loff: [12, 14] });
  const tc = trunkLocal(o);
  const tw = tc.map((_, i) => 100 - (60 * i) / (tc.length - 1));
  cel(g, tube(tc, tw, true, true), EL.base, EL.shade, { off: [10, 12] });
  // blend the trunk root into the face (no seam where the trunk leaves the head)
  g.save(); g.clip(head); flat(g, ell(tc[0][0] + 4, tc[0][1] - 6, 46, 44), EL.base, 0); g.restore();
  for (let i = 3; i < tc.length - 2; i += 2) {
    const a = tc[i - 1], b2 = tc[i + 1], q = tc[i], dx = b2[0] - a[0], dy = b2[1] - a[1], l = Math.hypot(dx, dy) || 1, w = tw[i] * 0.34;
    line(g, [[q[0] - (dy / l) * w, q[1] + (dx / l) * w], [q[0] + (dy / l) * w * 0.7, q[1] - (dx / l) * w * 0.7]], 4.5, "rgba(58,36,22,0.45)");
  }
  const tip = tc[tc.length - 1], pre = tc[tc.length - 3], ta = Math.atan2(tip[1] - pre[1], tip[0] - pre[0]);
  flat(g, ell(tip[0] + Math.cos(ta) * 4, tip[1] + Math.sin(ta) * 4, 23, 17, ta + Math.PI / 2), "#B9A4A8", 6);
  for (const s of [-1, 1]) dot(g, tip[0] + Math.cos(ta) * 6 + Math.cos(ta + Math.PI / 2) * s * 8, tip[1] + Math.sin(ta) * 6 + Math.sin(ta + Math.PI / 2) * s * 8, 4.5, "#4A3238");
  if (young < 0.6) for (const [dx, sc] of [[-48, 0.85], [40, 1]] as const) {
    const t = tube([[hx + dx - 60, hy + 95], [hx + dx - 92, hy + 130], [hx + dx - 128, hy + 128]], [24 * sc, 18 * sc, 8 * sc]);
    cel(g, t, EL.tusk, "#E6D6B5", { off: [3, 4], ol: 6 });
  }
  const mk: MouthK = mo === "open" || expr === "shock" ? "O" : expr === "happy" || expr === "relief" ? "smile" : expr === "angry" || expr === "stern" ? "frown" : expr === "sly" ? "smirk" : "line";
  mouth(g, hx + 30, hy + 110, 26, mk);
  g.save(); g.translate(hx + 110, hy - 60); g.rotate(rad(-14 * ear));
  const er = new Path2D(`M -20 -95 C 60 -150 190 -120 200 -10 C 210 90 150 190 60 200 C 10 205 -30 170 -20 120 C -10 80 -50 40 -40 0 Z`);
  cel(g, er, EL.ear, EL.shade, { off: [16, 18] });
  g.save(); g.clip(er); flat(g, new Path2D(`M 10 -60 C 70 -95 160 -70 165 0 C 170 80 120 150 60 158 C 30 160 15 130 20 100 C 25 70 0 30 10 -60 Z`), EL.earIn, 0); g.restore();
  g.lineWidth = OL; g.strokeStyle = OUT; g.stroke(er);
  g.restore();
  setLid(g, EL.base);
  eye(g, hx - 78, hy - 20, 21, expr, blink, look, 1);
  eye(g, hx + 10, hy - 15, 27, expr, blink, look, -1);
  brow(g, hx - 78, hy - 20, 21, expr, 1); brow(g, hx + 10, hy - 15, 27, expr, -1);
  blush(g, hx + 62, hy + 50, 26);
  g.restore();
};

// =====================================================================================================
// LION: tawny; deep chest, tucked belly, round haunch; jointed legs with big paws; scalloped mane, 3/4 face
// =====================================================================================================
const LI = { base: "#E7A84E", shade: "#C88534", light: "#F6C77B", far: "#D49440", farShade: "#B5762D", belly: "#F7DDA6", mane: "#A9542A", maneD: "#8A3F1F", maneL: "#C46A33", nose: "#5A2E1E" };
const lionPaw = (g: G, f: P2, base: string, shade: string) => {
  cel(g, new Path2D(`M ${f[0] - 54} ${f[1] - 4} C ${f[0] - 60} ${f[1] - 40} ${f[0] - 20} ${f[1] - 50} ${f[0] + 8} ${f[1] - 44} C ${f[0] + 34} ${f[1] - 38} ${f[0] + 36} ${f[1] - 8} ${f[0] + 26} ${f[1] + 2} Z`), base, shade, { off: [5, 5] });
  for (const dx of [-36, -20, -4]) line(g, [[f[0] + dx, f[1] - 26], [f[0] + dx + 2, f[1] - 4]], 4, "rgba(58,36,22,0.7)");
};
const lion = (p: Pen, o: AnimalOpts) => {
  const g = p.g;
  const { mode = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, mouth: mo = "closed", tail = 0, head = 0, tilt = 0 } = o;
  const sit = mode === "sit", crouch = mode === "crouch";
  const pitch = mode === "pounce" ? 12 : sit ? 24 : mode === "back" ? 10 : mode === "brace" ? -4 : 0;
  const by = 870 - (crouch ? 215 : 330), bx = 560;
  const base0 = g.getTransform();
  g.save();
  if (pitch || tilt) { g.translate(bx + 200, 870 - 40); g.rotate(rad(pitch - tilt)); g.translate(-(bx + 200), -(870 - 40)); }
  const legLen = crouch ? 280 : 310;
  const leg = (hip: P2, front: boolean, ph: number, far: boolean) => {
    const base = far ? LI.far : LI.base, shade = far ? LI.farShade : LI.shade;
    limb(g, legChain(hip, legLen, mode, walk, ph, front), { up: front ? [104, 70] : [132, 64], low: front ? [66, 58, 56] : [58, 46, 46], base, shade, foot: (f) => lionPaw(g, f, base, shade) });
  };
  if (!sit) { leg([bx - 175, by - 10], true, Math.PI, true); leg([bx + 180, by - 10], false, 0, true); }
  // tail
  const tt: P2[] = [[bx + 270, by - 50], [bx + 340, by - 10 - 120 * tail], [bx + 385 - 30 * tail, by - 110 - 150 * tail + 30 * Math.sin(walk * TWO)]];
  cel(g, tube(tt, [22, 18, 14]), LI.base, LI.shade, { off: [4, 4] });
  const tp = tt[2];
  cel(g, new Path2D(`M ${tp[0] - 8} ${tp[1] + 18} C ${tp[0] - 40} ${tp[1] - 10} ${tp[0] - 10} ${tp[1] - 60} ${tp[0] + 18} ${tp[1] - 52} C ${tp[0] + 46} ${tp[1] - 40} ${tp[0] + 40} ${tp[1] + 10} ${tp[0] + 10} ${tp[1] + 22} Z`), LI.mane, LI.maneD, { off: [5, 6] });
  // body: deep chest, dipping back, round rump, tucked belly
  const body = new Path2D(`M ${bx - 250} ${by - 40} C ${bx - 200} ${by - 140} ${bx - 80} ${by - 125} ${bx + 40} ${by - 118} C ${bx + 150} ${by - 112} ${bx + 250} ${by - 140} ${bx + 285} ${by - 50}
    C ${bx + 310} ${by + 20} ${bx + 290} ${by + 105} ${bx + 220} ${by + 125} C ${bx + 150} ${by + 140} ${bx + 90} ${by + 95} ${bx + 20} ${by + 90}
    C ${bx - 80} ${by + 86} ${bx - 150} ${by + 140} ${bx - 215} ${by + 120} C ${bx - 270} ${by + 95} ${bx - 275} ${by + 20} ${bx - 250} ${by - 40} Z`);
  cel(g, body, LI.base, LI.shade, { off: [18, 24], light: LI.light, loff: [10, 14] });
  g.save(); g.clip(body); flat(g, new Path2D(`M ${bx - 230} ${by + 70} C ${bx - 150} ${by + 150} ${bx - 60} ${by + 70} ${bx + 20} ${by + 74} C ${bx + 90} ${by + 78} ${bx + 120} ${by + 140} ${bx + 60} ${by + 160} L ${bx - 260} ${by + 160} Z`), LI.belly, 0); g.restore();
  g.lineWidth = OL; g.strokeStyle = OUT; g.stroke(body);
  line(g, [[bx - 40, by - 100], [bx + 10, by - 70], [bx + 60, by - 90]], 4.5, "rgba(58,36,22,0.28)");
  let chest: DOMPoint | null = null;
  if (sit) {
    cel(g, ell(bx + 175, by + 55, 130, 115, 0.2), LI.base, LI.shade, { off: [12, 14] });
    lionPaw(g, [bx + 70, by + 185], LI.base, LI.shade);
    chest = g.getTransform().transformPoint(new DOMPoint(bx - 180, by + 60));
    g.save(); g.setTransform(base0);
    const c0 = base0.inverse().transformPoint(chest);
    for (const [dx, far] of [[24, true], [-16, false]] as const) {
      const b = far ? LI.far : LI.base, s = far ? LI.farShade : LI.shade;
      limb(g, [[c0.x + dx, c0.y - 20], [c0.x + dx - 6, (c0.y + 860) / 2], [c0.x + dx - 2, 820], [c0.x + dx - 4, 860]], { up: [92, 60], low: [58, 48, 46], base: b, shade: s, foot: (f) => lionPaw(g, f, b, s) });
    }
    g.restore();
  } else { leg([bx + 175, by + 5], false, Math.PI, false); leg([bx - 185, by + 5], true, 0, false); }
  // head: mane (scalloped) + face + muzzle; head = 0..1 lowers it
  const hx = 300, hy = by - 75 + head * 50 + (crouch ? 40 : 0);
  const mane = new Path2D();
  const N = 16;
  for (let i = 0; i <= N; i++) {
    const a = rad(i * (360 / N) - 90), a2 = rad((i + 0.5) * (360 / N) - 90);
    const r1 = 180, r2 = 212 + 14 * Math.sin(i * 2.1);
    const x1 = hx + 40 + r1 * Math.cos(a), y1 = hy + 20 + r1 * 1.02 * Math.sin(a);
    const x2 = hx + 40 + r2 * Math.cos(a2), y2 = hy + 20 + r2 * 1.02 * Math.sin(a2);
    if (i === 0) mane.moveTo(x1, y1); else mane.quadraticCurveTo(x2 + (x1 - x2) * 0.1, y2, x1, y1);
  }
  mane.closePath();
  cel(g, mane, LI.mane, LI.maneD, { off: [16, 20], light: LI.maneL, loff: [10, 12] });
  for (let i = 0; i < 10; i++) { const a = rad(i * 36 + 12); line(g, [[hx + 40 + 120 * Math.cos(a), hy + 20 + 124 * Math.sin(a)], [hx + 40 + 165 * Math.cos(a + 0.06), hy + 20 + 170 * Math.sin(a + 0.06)]], 6, "rgba(58,36,22,0.35)"); }
  for (const [ex, ey] of [[hx - 30, hy - 125], [hx + 85, hy - 118]] as const) {
    cel(g, ell(ex, ey, 36, 32), LI.base, LI.shade, { off: [5, 6] });
    flat(g, ell(ex + 2, ey + 4, 18, 15), "#C9785A", 0);
  }
  const face = new Path2D(`M ${hx - 120} ${hy + 10} C ${hx - 125} ${hy - 80} ${hx - 60} ${hy - 120} ${hx + 10} ${hy - 118} C ${hx + 90} ${hy - 116} ${hx + 140} ${hy - 60} ${hx + 132} ${hy + 20}
    C ${hx + 125} ${hy + 100} ${hx + 60} ${hy + 140} ${hx - 10} ${hy + 140} C ${hx - 80} ${hy + 138} ${hx - 118} ${hy + 90} ${hx - 120} ${hy + 10} Z`);
  cel(g, face, LI.base, LI.shade, { off: [12, 16], light: LI.light, loff: [8, 10] });
  const mzx = hx - 50, mzy = hy + 60;
  const muz = new Path2D(); muz.ellipse(mzx - 30, mzy, 50, 38, 0, 0, TWO); muz.ellipse(mzx + 32, mzy + 2, 48, 36, 0, 0, TWO);
  g.fillStyle = LI.belly; g.fill(muz, "nonzero");
  g.lineWidth = 6; g.strokeStyle = OUT; g.stroke(muz);
  g.fillStyle = LI.belly; g.beginPath(); g.ellipse(mzx, mzy + 2, 70, 30, 0, 0, TWO); g.fill();
  for (const [dx, dy] of [[-45, 8], [-30, 22], [30, 10], [45, 24], [-58, 26], [58, 6]]) dot(g, mzx + dx, mzy + dy, 3.6, "rgba(90,46,30,0.7)");
  flat(g, new Path2D(`M ${mzx - 30} ${mzy - 36} C ${mzx - 10} ${mzy - 46} ${mzx + 20} ${mzy - 44} ${mzx + 32} ${mzy - 34} C ${mzx + 22} ${mzy - 12} ${mzx + 8} ${mzy - 4} ${mzx + 1} ${mzy - 4} C ${mzx - 8} ${mzy - 4} ${mzx - 22} ${mzy - 14} ${mzx - 30} ${mzy - 36} Z`), LI.nose, 5);
  dot(g, mzx - 6, mzy - 34, 5, "rgba(255,255,255,0.7)");
  const mk: MouthK = mo === "open" ? "roar" : mo === "lick" ? "lick" : mo === "pant" ? "pant" : mo === "smirk" ? "smirk" : expr === "sad" || expr === "tired" ? "frown" : "smile";
  mouth(g, mzx + 2, mzy + 34, 30, mk);
  setLid(g, LI.base);
  eye(g, hx - 72, hy - 30, 20, expr, blink, look, 1);
  eye(g, hx + 22, hy - 28, 25, expr, blink, look, -1);
  brow(g, hx - 72, hy - 30, 20, expr, 1); brow(g, hx + 22, hy - 28, 25, expr, -1);
  blush(g, hx + 75, hy + 40, 22);
  g.restore();
};

// =====================================================================================================
// ZEBRA: horse build (deep chest, round rump), contour stripes (wedges thick on the back, thin at the belly,
// chevrons on the rump), striped jointed legs, big profile head with a white eye patch and dark muzzle
// =====================================================================================================
const ZB = { base: "#FBF8F1", shade: "#D9D6E3", far: "#E7E4EC", stripe: "#25202A", muzzle: "#3A3238", hoof: "#2B2428" };
const clipDo = (g: G, clip: Path2D, f: () => void, ol = OL) => { g.save(); g.clip(clip); f(); g.restore(); if (ol) { g.lineWidth = ol; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(clip); } };
const wedge = (g: G, pts: P2[], w0: number, w1: number) => { flat(g, tube(pts, [w0, (w0 + w1) / 2, w1], true, true), ZB.stripe, 0); };
const zebra = (p: Pen, o: AnimalOpts) => {
  const g = p.g;
  const { mode = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, tilt = 0 } = o;
  const graze = mode === "graze";
  const bx = 570, by = 440;
  g.save();
  if (tilt || mode === "back") { g.translate(bx, 870); g.rotate(rad(-(tilt + (mode === "back" ? 8 : 0)))); g.translate(-bx, -870); }
  const leg = (hip: P2, front: boolean, ph: number, far: boolean) => {
    const L = legChain(hip, 380, graze ? "stand" : mode, walk, ph, front);
    const base = far ? ZB.far : ZB.base;
    const [h, k2, a2, f] = L;
    const legP = tube([[h[0], h[1] - 30], [(h[0] + k2[0]) / 2, (h[1] + k2[1]) / 2], k2, a2, [f[0], f[1] - 26]], [96, 74, 46, 34, 32], true, false);
    clipDo(g, legP, () => { flat(g, legP, base, 0); for (let i = 0; i < 16; i++) { const y = h[1] - 20 + i * 27; line(g, [[h[0] - 140, y + 12], [h[0], y + (i < 6 ? -8 : 0)], [h[0] + 140, y + 14]], i < 6 ? 15 : 11, ZB.stripe); } });
    flat(g, new Path2D(`M ${f[0] - 22} ${f[1] - 32} L ${f[0] + 20} ${f[1] - 32} L ${f[0] + 26} ${f[1] + 2} L ${f[0] - 28} ${f[1] + 2} Z`), ZB.hoof, 5);
  };
  leg([bx - 175, by + 40], true, Math.PI, true);
  leg([bx + 170, by + 40], false, 0, true);
  cel(g, tube([[bx + 235, by - 50], [bx + 270, by + 20], [bx + 262, by + 140]], [16, 12, 10]), ZB.base, ZB.shade, { off: [3, 3] });
  flat(g, ell(bx + 262, by + 165, 14, 32), ZB.stripe, 5);
  const body = new Path2D(`M ${bx - 240} ${by - 30} C ${bx - 230} ${by - 120} ${bx - 150} ${by - 140} ${bx - 40} ${by - 128} C ${bx + 60} ${by - 118} ${bx + 180} ${by - 140} ${bx + 240} ${by - 80}
    C ${bx + 290} ${by - 30} ${bx + 280} ${by + 70} ${bx + 220} ${by + 105} C ${bx + 150} ${by + 135} ${bx + 60} ${by + 110} ${bx - 20} ${by + 115}
    C ${bx - 120} ${by + 120} ${bx - 200} ${by + 120} ${bx - 235} ${by + 60} C ${bx - 250} ${by + 30} ${bx - 248} ${by} ${bx - 240} ${by - 30} Z`);
  clipDo(g, body, () => {
    cel(g, body, ZB.base, ZB.shade, { off: [16, 22], ol: 0 });
    for (let i = 0; i < 8; i++) { const x = bx - 210 + i * 42; wedge(g, [[x - 6, by - 150], [x + 26, by - 60], [x - 4, by + 40], [x + 10 + i * 3, by + 135]], 30 - (i % 2) * 7, 6); }
    for (let i = 0; i < 4; i++) wedge(g, [[bx + 150 + i * 30, by - 150], [bx + 175 + i * 26, by - 70], [bx + 230 + i * 12, by - 10 + i * 10], [bx + 300, by + 30 + i * 30]], 22, 7);
  });
  leg([bx + 165, by + 50], false, Math.PI, false);
  leg([bx - 185, by + 50], true, 0, false);
  // neck + mane + head
  const nb: P2 = [bx - 185, by - 50];
  const hd: P2 = graze ? [bx - 330, 870 - 205] : [bx - 300, by - 255];
  const neck = tube([[nb[0] + 30, nb[1] + 30], [nb[0] - 40, graze ? by + 30 : by - 140], [hd[0] + 30, hd[1] + 30]], [180, 140, 110], true, true);
  clipDo(g, neck, () => {
    cel(g, neck, ZB.base, ZB.shade, { off: [10, 14], ol: 0 });
    for (let i = 0; i < 9; i++) wedge(g, [[nb[0] + 150 - i * 36, by - 320], [nb[0] + 110 - i * 36, by - 120], [nb[0] + 130 - i * 40, by + 90]], 26, 12);
  });
  const mane = tube([[nb[0] + 60, nb[1] - 70], [nb[0] - 30, graze ? by - 35 : by - 185], [hd[0] + 72, hd[1] - 40]], [36, 38, 30], true, true);
  clipDo(g, mane, () => { flat(g, mane, ZB.stripe, 0); for (let i = 0; i < 18; i++) line(g, [[nb[0] + 100 - i * 22, by + 80], [nb[0] + 80 - i * 22, by - 420]], 7, ZB.base); }, 6);
  const rot = graze ? rad(95) : rad(118);
  g.save(); g.translate(hd[0], hd[1]); g.rotate(rot - Math.PI / 2);
  for (const [ex, sc] of [[-22, 0.9], [20, 1]] as const) cel(g, new Path2D(`M ${ex - 18} -10 C ${ex - 24} -64 ${ex - 8} -108 ${ex + 2} -120 C ${ex + 14} -108 ${ex + 26} -64 ${ex + 20} -10 Z`), ZB.base, ZB.shade, { off: [3, 3], ol: 6 * sc });
  const headP = new Path2D(`M -70 0 C -74 -64 -22 -84 10 -82 C 54 -80 80 -42 76 12 C 72 84 64 146 56 190 C 50 226 22 244 -4 244 C -34 244 -56 226 -60 190 C -66 136 -66 64 -70 0 Z`);
  clipDo(g, headP, () => {
    cel(g, headP, ZB.base, ZB.shade, { off: [10, 14], ol: 0 });
    for (let i = 0; i < 6; i++) { const y = -48 + i * 30; line(g, [[-90, y + 6], [-10, y + 20], [90, y]], 12, ZB.stripe); }
    flat(g, ell(-4, 210, 70, 56), ZB.muzzle, 0);
    flat(g, ell(-2, 30, 46, 40), ZB.base, 0);   // white eye patch (keeps the eye readable)
  });
  dot(g, -30, 212, 7, "#14100f"); dot(g, 22, 212, 7, "#14100f");
  if (expr === "shock") flat(g, ell(-4, 252, 14, 10), MOUTH_IN, 5); else line(g, [[-24, 248], [-4, expr === "happy" ? 256 : 252], [16, 246]], 5);
  setLid(g, ZB.base);
  g.rotate(-(rot - Math.PI / 2));
  eye(g, -6, 28, 27, expr, blink, look, 1);
  brow(g, -6, 28, 27, expr, 1);
  g.restore();
  g.restore();
};

// =====================================================================================================
// BUFFALO: heavy dark body, high shoulder hump, deep chest; jointed legs; low head with boss + hooked horns
// =====================================================================================================
const BU = { base: "#5B4F4A", shade: "#43393A", light: "#76695F", far: "#4D433F", farShade: "#3A3130", muzzle: "#8A7B70", horn: "#3B3330", hornL: "#5A4E48" };
const buffalo = (p: Pen, o: AnimalOpts) => {
  const g = p.g;
  const { mode = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, head = 0, tilt = 0 } = o;
  const bx = 570, by = 480;
  g.save();
  if (tilt || mode === "brace") { g.translate(bx, 870); g.rotate(rad(-(tilt + (mode === "brace" ? -4 : 0)))); g.translate(-bx, -870); }
  const leg = (hip: P2, front: boolean, ph: number, far: boolean) => {
    const base = far ? BU.far : BU.base, shade = far ? BU.farShade : BU.shade;
    limb(g, legChain(hip, 320, mode === "graze" ? "stand" : mode, walk, ph, front), { up: front ? [118, 70] : [140, 70], low: [62, 50, 48], base, shade, foot: (f) =>
      flat(g, new Path2D(`M ${f[0] - 30} ${f[1] - 34} L ${f[0] + 26} ${f[1] - 34} L ${f[0] + 30} ${f[1] + 2} L ${f[0] - 34} ${f[1] + 2} Z`), "#2C2523", 5) });
  };
  leg([bx - 175, by + 60], true, Math.PI, true);
  leg([bx + 175, by + 60], false, 0, true);
  cel(g, tube([[bx + 265, by - 50], [bx + 298, by + 40], [bx + 290, by + 170]], [18, 14, 12]), BU.base, BU.shade, { off: [3, 3] });
  flat(g, ell(bx + 290, by + 190, 15, 28), "#2C2523", 5);
  const body = new Path2D(`M ${bx - 250} ${by - 20} C ${bx - 260} ${by - 150} ${bx - 170} ${by - 230} ${bx - 60} ${by - 220} C ${bx + 30} ${by - 212} ${bx + 90} ${by - 160} ${bx + 180} ${by - 150}
    C ${bx + 270} ${by - 140} ${bx + 300} ${by - 60} ${bx + 290} ${by + 30} C ${bx + 280} ${by + 110} ${bx + 220} ${by + 150} ${bx + 140} ${by + 150}
    C ${bx + 60} ${by + 150} ${bx - 20} ${by + 130} ${bx - 90} ${by + 150} C ${bx - 180} ${by + 170} ${bx - 245} ${by + 110} ${bx - 250} ${by - 20} Z`);
  cel(g, body, BU.base, BU.shade, { off: [22, 28], light: BU.light, loff: [14, 16] });
  line(g, [[bx - 150, by - 160], [bx - 90, by - 190], [bx - 10, by - 175]], 5, "rgba(255,240,230,0.2)");
  line(g, [[bx - 30, by - 120], [bx - 10, by - 40], [bx - 40, by + 60]], 5, "rgba(20,10,8,0.35)");
  line(g, [[bx + 150, by - 100], [bx + 190, by - 20], [bx + 170, by + 70]], 5, "rgba(20,10,8,0.35)");
  leg([bx + 160, by + 70], false, Math.PI, false);
  leg([bx - 185, by + 70], true, 0, false);
  const down = mode === "graze" ? 200 : mode === "brace" ? 90 : mode === "run" ? 70 : 20 + head * 40;
  const hx = 300, hy = by + down;
  for (const [ex, ey, r] of [[hx - 120, hy - 50, -0.5], [hx + 125, hy - 45, 0.5]] as const) {
    cel(g, ell(ex, ey, 62, 30, r), BU.light, BU.shade, { off: [5, 6] });
    flat(g, ell(ex, ey + 4, 36, 14, r), "#9C8478", 0);
  }
  const headP = new Path2D(`M ${hx - 92} ${hy - 50} C ${hx - 96} ${hy - 110} ${hx - 40} ${hy - 128} ${hx} ${hy - 126} C ${hx + 50} ${hy - 124} ${hx + 100} ${hy - 104} ${hx + 96} ${hy - 40}
    C ${hx + 92} ${hy + 30} ${hx + 70} ${hy + 90} ${hx + 2} ${hy + 104} C ${hx - 66} ${hy + 92} ${hx - 88} ${hy + 30} ${hx - 92} ${hy - 50} Z`);
  cel(g, headP, BU.base, BU.shade, { off: [12, 14], light: BU.light, loff: [8, 10] });
  line(g, [[hx - 70, hy - 66], [hx, hy - 76], [hx + 70, hy - 64]], 5, "rgba(20,10,8,0.4)");
  const mz = ell(hx, hy + 70, 70, 46);
  cel(g, mz, BU.muzzle, "#6E6158", { off: [6, 8], ol: 6 });
  flat(g, ell(hx - 26, hy + 64, 12, 9, -0.3), "#2A2220", 0); flat(g, ell(hx + 26, hy + 64, 12, 9, 0.3), "#2A2220", 0);
  const mk: MouthK = expr === "shock" ? "O" : expr === "angry" || expr === "stern" ? "frown" : expr === "happy" ? "smile" : "line";
  mouth(g, hx, hy + 100, 18, mk);
  const horn = (s: 1 | -1) => {
    const p0: P2 = [hx + s * 10, hy - 118], p1: P2 = [hx + s * 120, hy - 120], p2: P2 = [hx + s * 175, hy - 55], p3: P2 = [hx + s * 165, hy - 165];
    cel(g, tube([p0, p1, p2, p3], [62, 46, 30, 10], true, true), BU.horn, "#2A2321", { off: [-s * 4, 6], light: BU.hornL, loff: [0, 6] });
  };
  horn(-1); horn(1);
  // light eye rings so the eyes read on the dark face
  setLid(g, BU.base);
  eye(g, hx - 42, hy - 32, 21, expr, blink, look, 1);
  eye(g, hx + 40, hy - 30, 22, expr, blink, look, -1);
  browCol = "#D9C7B8";
  brow(g, hx - 42, hy - 32, 21, expr, 1); brow(g, hx + 40, hy - 30, 22, expr, -1);
  browCol = OUT;
  g.restore();
};

export const drawAnimal = (p: Pen, sp: Species, o: AnimalOpts) => {
  // the whole drawing sits 10 units up so hooves / paws / feet never dip under the ground plane
  p.g.save(); p.g.translate(0, -10);
  if (sp === "elephant") elephant(p, o); else if (sp === "lion") lion(p, o); else if (sp === "zebra") zebra(p, o); else buffalo(p, o);
  p.g.restore();
};

// =====================================================================================================
// ANTS (400 x 240 cards, facing left, feet at y = 196): cute big-eyed heads, segmented bodies, jointed legs
// =====================================================================================================
export type AntOpts = { kind: "native" | "bighead"; walk?: number; expr?: string; pose?: "walk" | "stand" | "alarm" | "lie" | "salute"; blink?: number };
const AN = { native: { base: "#7A3E2E", shade: "#552A20", light: "#A5634E", leg: "#3A2416" }, bighead: { base: "#D2742E", shade: "#A9531F", light: "#EFA05C", leg: "#7A3A16" } };
export const ant = (p: Pen, o: AntOpts) => {
  const g = p.g;
  const { kind, walk = 0, expr = "stern", pose = "walk", blink = 0 } = o;
  const big = kind === "bighead", C = AN[kind];
  const lie = pose === "lie";
  const ol = 5;
  g.save();
  if (lie) g.translate(0, 26);
  const ph = TWO * walk;
  const tx = 210, ty = 132;
  // legs (far side first, darker)
  const legs = (far: boolean) => {
    for (let i = 0; i < 3; i++) {
      const s = Math.sin(ph + (i % 2 ? Math.PI : 0) + (far ? Math.PI : 0)) * (pose === "walk" ? 1 : 0);
      const hip: P2 = [tx - 16 + i * 16, ty + 12];
      const foot: P2 = lie ? [tx - 80 + i * 75 + (far ? 16 : 0), ty + 34] : [tx - 70 + i * 66 + s * 18, 196 - Math.max(0, -s) * 10];
      const knee: P2 = lie ? [(hip[0] + foot[0]) / 2, ty + 20] : [(hip[0] + foot[0]) / 2 + (i - 1) * 6, ty - 22 + (far ? 6 : 0)];
      const lc = far ? C.shade : C.base;
      cel(g, tube([knee, foot], [9, 5], true, true), lc, C.shade, { off: [1, 1], ol: 3 });
      cel(g, tube([hip, knee], [13, 9], true, true), lc, C.shade, { off: [1, 1], ol: 3 });
      dot(g, foot[0], foot[1], 4, OUT);
    }
  };
  legs(true);
  // gaster (abdomen): native flips it up when alarmed (Crematogaster's heart-shaped gaster)
  const up = pose === "alarm" && !big;
  g.save(); g.translate(305, 128); g.rotate(up ? rad(-48) : rad(-8));
  const gp = big ? ell(0, 4, 60, 44) : new Path2D("M -30 0 C -30 -44 20 -54 58 -30 C 86 -12 84 26 50 40 C 20 52 -30 44 -30 0 Z");
  cel(g, gp, C.base, C.shade, { off: [8, 10], light: C.light, loff: [6, 7], ol });
  line(g, [[-6, -30], [-2, 0], [-6, 34]], 3.5, "rgba(58,36,22,0.45)");
  line(g, [[18, -38], [22, 0], [18, 40]], 3.5, "rgba(58,36,22,0.45)");
  g.restore();
  // waist + thorax
  cel(g, ell(tx + 40, 132, 17, 15), C.base, C.shade, { off: [3, 4], ol });
  cel(g, ell(tx, ty, 40, 27, rad(-12)), C.base, C.shade, { off: [5, 6], light: C.light, loff: [4, 5], ol });
  legs(false);
  // head
  const hr = big ? 66 : 44, hx = big ? 120 : 140, hy = big ? 108 : 112;
  // antennae (elbowed, with knobs)
  for (const d of [1, 0]) {
    const ax = hx - hr * 0.25 + d * 18, ay = hy - hr * 0.8, sw = Math.sin(ph * 0.7 + d) * 5;
    line(g, [[ax, ay], [ax - 24 + d * 8, ay - 44 + sw], [ax - 66 + d * 16, ay - 46 + sw]], 6, d ? C.leg : OUT);
    dot(g, ax - 66 + d * 16, ay - 46 + sw, 6.5, d ? C.leg : OUT);
  }
  const head = new Path2D(`M ${hx - hr} ${hy} C ${hx - hr} ${hy - hr * 0.95} ${hx + hr} ${hy - hr * 1.05} ${hx + hr * 0.98} ${hy - hr * 0.05} C ${hx + hr * 0.95} ${hy + hr * 0.8} ${hx - hr * 0.95} ${hy + hr * 0.95} ${hx - hr} ${hy} Z`);
  cel(g, head, C.base, C.shade, { off: [7, 9], light: C.light, loff: [5, 6], ol });
  // mandibles
  for (const s of [-1, 1]) cel(g, new Path2D(`M ${hx - hr * 0.7} ${hy + hr * 0.45 + s * 6} Q ${hx - hr * 1.2} ${hy + hr * 0.62 + s * 8} ${hx - hr * 1.12} ${hy + hr * 0.82 + s * 4} Q ${hx - hr * 0.92} ${hy + hr * 0.72} ${hx - hr * 0.6} ${hy + hr * 0.62 + s * 4} Z`), C.light, C.base, { off: [2, 2], ol: 4 });
  // big glossy eye (the head is turned toward the lens: two eyes, far one smaller)
  const es = big ? 24 : 17;
  setLid(g, C.base);
  const ex1 = hx - hr * 0.42, ex2 = hx + hr * 0.18, ey = hy - hr * 0.12;
  const e2 = lie ? "sleep" : expr;
  eye(g, ex1, ey, es * 0.82, e2, blink, -0.6, 1);
  eye(g, ex2, ey, es, e2, blink, -0.6, -1);
  if (!lie) { brow(g, ex1, ey, es * 0.82, e2, 1); brow(g, ex2, ey, es, e2, -1); }
  const mk: MouthK = lie ? "smile" : expr === "smug" ? "smirk" : expr === "shock" ? "O" : expr === "angry" ? "grin" : expr === "stern" ? "line" : "smile";
  mouth(g, hx - hr * 0.22, hy + hr * 0.5, big ? 16 : 12, mk);
  if (pose === "salute") cel(g, tube([[tx - 18, ty - 4], [hx + hr * 1.15, hy - hr * 0.55], [hx + hr * 0.95, hy - hr * 1.05]], [13, 10, 8], true, true), C.base, C.shade, { off: [1, 1], ol: 3 });
  g.restore();
};
void clamp01;
