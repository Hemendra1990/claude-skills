// Exploding Whale cast: ToonStudio-look vector puppets (sperm whale, seagull) + effect drawings (blubber chunks,
// stink lines, dynamite, ketchup packet). Drawing kit copied from ants/animals.ts (tube/cel/eye/brow/mouth/blush).
import { Pen } from "./toon";

export type P2 = [number, number];
export type G = CanvasRenderingContext2D;
export const rad = (d: number) => (d * Math.PI) / 180;
export const TWO = Math.PI * 2;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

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
export const smoothPts = (pts: P2[], n = 8): P2[] => {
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
export const tube = (ctr: P2[], w: number[], capA = true, capB = true): Path2D => {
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
export const ell = (cx: number, cy: number, rx: number, ry: number, rot = 0) => { const p = new Path2D(); p.ellipse(cx, cy, rx, ry, rot, 0, TWO); return p; };
/** flat fill + cel shadow crescent (bottom-right, away from the upper-left key) + soft rim light + outline */
export const cel = (g: G, p: Path2D, base: string, shade: string, o: { off?: P2; light?: string; loff?: P2; ol?: number } = {}) => {
  const [ox, oy] = o.off ?? [14, 16];
  g.fillStyle = shade; g.fill(p);
  g.save(); g.clip(p); g.translate(-ox, -oy); g.fillStyle = base; g.fill(p); g.restore();
  if (o.light) { const [lx, ly] = o.loff ?? [10, 12]; g.save(); g.clip(p); g.fillStyle = o.light; g.fill(p); g.translate(lx, ly); g.fillStyle = base; g.fill(p); g.restore(); }
  const w = o.ol ?? OL;
  if (w > 0) { g.lineWidth = w; g.strokeStyle = OUT; g.lineJoin = "round"; g.lineCap = "round"; g.stroke(p); }
};
export const flat = (g: G, p: Path2D, fill: string, ol = OL) => { g.fillStyle = fill; g.fill(p); if (ol) { g.lineWidth = ol; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(p); } };
export const line = (g: G, pts: P2[], w: number, col = OUT) => {
  g.beginPath(); smoothPts(pts, 6).forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])));
  g.lineWidth = w; g.strokeStyle = col; g.lineCap = "round"; g.lineJoin = "round"; g.stroke();
};
export const dot = (g: G, x: number, y: number, r: number, c: string) => { g.beginPath(); g.arc(x, y, r, 0, TWO); g.fillStyle = c; g.fill(); };

// ---------------- eyes / brows / mouths (ToonStudio construction) ----------------
export type EyeExpr = "neutral" | "happy" | "relief" | "angry" | "stern" | "shock" | "alert" | "sly" | "squint" | "tired" | "sad" | "sleep";
/** one eye: white sclera, big dark iris, two glints, upper lid line; s = size (rx), near = slightly bigger + rounder */
export const eye = (g: G, x: number, y: number, s: number, expr: string, blink: number, look: number, flipLid = 1) => {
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
export const setLid = (g: G, c: string) => { (g as unknown as { _lid?: string })._lid = c; };
/** brow over an eye: thick tapered dash; tilt + = inner end down (angry), - = inner end up (sad/worried) */
let browCol = OUT;
export const brow = (g: G, x: number, y: number, s: number, expr: string, inner: 1 | -1) => {
  const e = expr as EyeExpr;
  if (e === "sleep" || e === "happy" || e === "relief") return;
  const lift = e === "shock" || e === "alert" ? -s * 0.55 : e === "angry" || e === "stern" ? s * 0.15 : 0;
  const tilt = e === "angry" || e === "stern" ? 0.5 : e === "sad" || e === "tired" ? -0.45 : e === "sly" ? 0.18 : 0;
  const by = y - s * 1.75 + lift;
  const a: P2 = [x + inner * s * 0.95, by + tilt * s * 0.6], b: P2 = [x - inner * s * 0.85, by - tilt * s * 0.6];
  line(g, [a, [(a[0] + b[0]) / 2, Math.min(a[1], b[1]) - s * 0.18], b], s * 0.4, browCol);
};
export type MouthK = "smile" | "grin" | "open" | "O" | "frown" | "smirk" | "lick" | "pant" | "roar" | "line";
export const mouth = (g: G, x: number, y: number, s: number, k: MouthK) => {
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
export const blush = (g: G, x: number, y: number, s: number) => { g.fillStyle = CHEEK; g.beginPath(); g.ellipse(x, y, s, s * 0.6, 0, 0, TWO); g.fill(); };

// ---------------- legs ----------------
/** a leg as a 3-joint chain: hip -> knee -> ankle -> toe; walk phase swings it. Front legs: elbow back, wrist low;
 *  hind legs: stifle forward, hock back (the dog-leg shape) */
export const legChain = (hip: P2, len0: number, mode: Gait, walk: number, ph: number, front: boolean, k = 1): P2[] => {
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
export const limb = (g: G, L: P2[], s: LimbStyle) => {
  const [hip, knee, ankle, foot] = L;
  const mid: P2 = [(hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2];
  cel(g, tube([[hip[0], hip[1] - s.up[0] * 0.3], mid, knee, ankle, [foot[0], foot[1] - 12]], [s.up[0], s.up[0] * 0.78, s.up[1], s.low[1], s.low[2]], true, false), s.base, s.shade, { off: [10, 2] });
  s.foot(foot);
};


// =====================================================================================================
// SPERM WHALE: 1400 x 700 design canvas, FACING LEFT, belly resting at y = 640. Huge boxy head, narrow pale lower jaw
// with a row of little teeth, small eye behind the mouth corner, wrinkled rear body, dorsal hump, two-lobed flukes.
// =====================================================================================================
const WH = { base: "#6E7A91", shade: "#55607A", light: "#8F9BB2", jaw: "#E4E1D8", jawShade: "#C5C1B5", wrinkle: "rgba(58,36,22,0.26)", far: "#5E6981" };
export type WhaleOpts = { expr?: string; blink?: number; look?: number; bloat?: number; mouth?: "line" | "open" | "smile"; fluke?: number; flip?: number };
export const WHALE_W = 1400, WHALE_H = 700;
export const whale = (p: Pen, o: WhaleOpts = {}) => {
  const g = p.g;
  const { expr = "sleep", blink = 0, look = 0, bloat = 0, mouth: mk = "line", fluke = 0, flip = 0 } = o;
  g.save();
  // gas bloat: puff the body up from the belly line (cartoon swelling before the blast)
  g.translate(700, 640); g.scale(1 + 0.06 * bloat, 1 + 0.16 * bloat); g.translate(-700, -640);
  // far pectoral flipper (peeks under the belly)
  cel(g, tube([[700, 590], [760, 640], [800, 660]], [52, 38, 16]), WH.far, WH.shade, { off: [4, 6] });
  // flukes (behind the tail stock): upper lobe back-up, lower lobe flopped toward the camera; fluke = lift 0..1
  g.save(); g.translate(1250, 410); g.rotate(rad(-14 * fluke + flip * 4));
  const fl = new Path2D("M 0 -26 C 50 -55 92 -118 138 -168 C 150 -112 128 -50 84 -6 C 128 30 150 92 140 140 C 94 98 50 50 4 22 Z");
  cel(g, fl, WH.base, WH.shade, { off: [10, 12], light: WH.light, loff: [8, 10] });
  line(g, [[86, -6], [60, 0], [12, 0]], 5, WH.wrinkle);
  g.restore();
  // body
  const body = new Path2D(`M 150 232 C 230 190 420 186 600 200 C 760 212 860 228 930 250 C 960 214 1000 214 1032 262
    C 1100 292 1180 334 1262 384 L 1266 432 C 1160 458 1020 522 860 586 C 760 626 600 642 480 642 C 360 642 262 632 202 602
    C 142 572 110 502 108 420 C 106 332 112 262 150 232 Z`);
  cel(g, body, WH.base, WH.shade, { off: [26, 34], light: WH.light, loff: [18, 22] });
  // knuckles along the back behind the hump
  for (const [x, y] of [[1080, 300], [1140, 330], [1196, 362]] as P2[]) line(g, [[x - 18, y - 2], [x, y - 12], [x + 18, y + 4]], 6, WH.wrinkle);
  // prune-like wrinkles on the rear body
  g.save(); g.clip(body);
  const wr: P2[][] = [[[760, 330], [790, 380], [770, 440]], [[850, 330], [880, 390], [860, 470]], [[940, 340], [968, 400], [950, 470]],
    [[1030, 350], [1052, 400], [1036, 450]], [[1110, 370], [1128, 410], [1116, 440]], [[700, 420], [740, 470], [720, 540]], [[810, 470], [836, 520], [812, 570]]];
  for (const w of wr) line(g, w, 6, WH.wrinkle);
  line(g, [[230, 600], [400, 625], [560, 622]], 7, "rgba(58,36,22,0.18)");
  g.restore();
  // lower jaw (pale, narrow) with tiny teeth and the mouth line
  const jaw = new Path2D("M 572 548 C 480 600 300 616 206 594 C 178 588 172 566 192 558 C 300 568 450 562 572 540 Z");
  cel(g, jaw, WH.jaw, WH.jawShade, { off: [6, 8], ol: 6 });
  if (mk === "open") {
    const m = new Path2D("M 196 556 C 320 520 470 520 566 538 C 470 470 300 470 196 556 Z");
    flat(g, m, "#5E1A1A", 6);
  }
  for (let i = 0; i < 9; i++) { const x = 232 + i * 34, y = 562 - i * 1.6; flat(g, new Path2D(`M ${x - 8} ${y} L ${x} ${y - 16} L ${x + 8} ${y} Z`), "#FFFDF5", 3.5); }
  line(g, mk === "smile" ? [[192, 556], [380, 566], [568, 534]] : [[192, 556], [380, 560], [574, 538]], 7);
  // white lip at the mouth corner, blowhole slit, near flipper
  flat(g, ell(582, 540, 14, 10, -0.3), WH.jaw, 5);
  line(g, [[168, 236], [190, 228], [210, 232]], 7);
  cel(g, tube([[730, 590], [790, 640], [830, 664]], [70, 50, 20]), WH.base, WH.shade, { off: [6, 8] });
  // eye + brow (small, as on a real sperm whale, but cartoon-glossy)
  setLid(g, WH.base);
  eye(g, 636, 452, 34, expr, blink, look, -1);
  brow(g, 636, 452, 34, expr, -1);
  g.restore();
};

// =====================================================================================================
// SEAGULL: 500 x 500 design canvas, FACING LEFT, feet at y = 470. White body + head, grey folded wing with black
// tips and white dots, yellow hooked beak with the red spot, pink-orange legs with webbed feet. pose: stand / walk /
// fly / flee / peck; flap 0..1 = wing phase (fly/flee).
// =====================================================================================================
const GU = { base: "#FBFBF7", shade: "#D5DAE3", wing: "#9AA6B7", wingShade: "#7C889B", tip: "#2A2730", beak: "#F5C83A", beakShade: "#D9A520", spot: "#E2453C", leg: "#EC9A6E", legShade: "#C9784F" };
export type GullOpts = { pose?: "stand" | "walk" | "fly" | "flee" | "peck"; flap?: number; walk?: number; expr?: string; blink?: number; look?: number; beakOpen?: number };
export const gull = (p: Pen, o: GullOpts = {}) => {
  const g = p.g;
  const { pose = "stand", flap = 0, walk = 0, expr = "neutral", blink = 0, look = 0, beakOpen = 0 } = o;
  const flying = pose === "fly" || pose === "flee";
  const wa = Math.sin(TWO * flap);                        // +1 wings up, -1 wings down
  g.save();
  if (flying) { g.translate(0, -90 + wa * 10); g.translate(260, 300); g.rotate(rad(pose === "flee" ? -16 : -6)); g.translate(-260, -300); }
  if (pose === "peck") { g.translate(170, 380); g.rotate(rad(-28)); g.translate(-170, -380); }
  const wing = (far: boolean) => {
    const sh: P2 = far ? [292, 246] : [268, 262];
    let elb: P2, tipA: P2, w: number[];
    if (flying) {
      // wing beat: theta from -78 deg (up, raised over the back) to +62 deg (down); the hand bends back toward the tail
      const th = rad(-8 - 70 * wa + (far ? -10 : 0)), bend = th < 0 ? rad(28) : rad(-28);
      const L1 = far ? 140 : 158, L2 = far ? 190 : 222;
      elb = [sh[0] + Math.cos(th) * L1, sh[1] + Math.sin(th) * L1];
      tipA = [elb[0] + Math.cos(th + bend) * L2, elb[1] + Math.sin(th + bend) * L2];
      w = [118, 104, 34];
    } else { elb = [370, 276]; tipA = [470, 318]; w = [92, 66, 18]; }
    const c = tube([sh, elb, tipA], w);
    cel(g, c, far ? GU.wingShade : GU.wing, far ? "#6A7588" : GU.wingShade, { off: [6, 8] });
    // black primaries + white mirror dot near the tip
    g.save(); g.clip(c);
    const t0: P2 = [elb[0] + (tipA[0] - elb[0]) * 0.45, elb[1] + (tipA[1] - elb[1]) * 0.45];
    g.lineWidth = 200; g.strokeStyle = GU.tip; g.lineCap = "butt"; g.beginPath();
    g.moveTo(tipA[0] + (tipA[0] - t0[0]) * 2, tipA[1] + (tipA[1] - t0[1]) * 2); g.lineTo(t0[0], t0[1]); g.stroke();
    g.restore();
    dot(g, (t0[0] * 0.35 + tipA[0] * 0.65), (t0[1] * 0.35 + tipA[1] * 0.65), 6, "#FFFFFF");
    g.lineWidth = OL; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(c);
  };
  if (flying) wing(true);
  // legs
  const legs = (ph: number, far: boolean) => {
    const sw = pose === "walk" ? Math.sin(TWO * walk + ph) * 26 : 0, lift = pose === "walk" ? Math.max(0, Math.sin(TWO * walk + ph)) * 16 : 0;
    const hip: P2 = [262 + (far ? 16 : 0), 360];
    let foot: P2 = [hip[0] + sw, 466 - lift];
    if (flying) foot = [hip[0] + 70, 400];
    line(g, [hip, [hip[0] + sw * 0.4 + 6, 418 - lift * 0.4], foot], 11, far ? GU.legShade : GU.leg);
    if (!flying) flat(g, new Path2D(`M ${foot[0] + 8} ${foot[1] - 4} L ${foot[0] - 34} ${foot[1] + 4} L ${foot[0] - 28} ${foot[1] - 8} L ${foot[0] - 30} ${foot[1] - 18} Z`), far ? GU.legShade : GU.leg, 5);
  };
  if (!flying) legs(Math.PI, true);
  // body + tail
  const body = new Path2D("M 168 262 C 196 212 300 202 362 230 C 420 258 452 296 474 326 L 444 346 C 382 362 300 384 238 372 C 186 360 158 320 168 262 Z");
  cel(g, body, GU.base, GU.shade, { off: [16, 20] });
  const tail = new Path2D("M 420 300 C 450 304 480 318 496 330 C 478 344 452 350 430 344 Z");
  cel(g, tail, GU.tip, "#1C1A20", { off: [3, 3], ol: 6 });
  if (!flying) legs(0, false);
  wing(false);
  // head
  const head = ell(180, 206, 64, 60);
  cel(g, head, GU.base, GU.shade, { off: [12, 14] });
  // beak: upper mandible with hooked tip, lower with the red spot
  const bo = beakOpen * 18;
  const lower = new Path2D(`M 128 222 C 100 226 76 230 56 ${232 + bo} C 70 ${244 + bo} 100 ${242 + bo * 0.5} 130 234 Z`);
  cel(g, lower, GU.beak, GU.beakShade, { off: [3, 4], ol: 6 });
  dot(g, 76, 238 + bo * 0.9, 7, GU.spot);
  if (bo > 4) flat(g, new Path2D(`M 124 222 L 62 ${226 + bo * 0.4} L 124 230 Z`), "#5E1A1A", 0);
  const upper = new Path2D("M 130 198 C 104 200 70 206 46 222 C 42 228 46 236 54 234 C 80 228 104 224 132 224 Z");
  cel(g, upper, GU.beak, GU.beakShade, { off: [3, 4], ol: 6 });
  setLid(g, GU.base);
  eye(g, 170, 192, 17, expr, blink, look, -1);
  brow(g, 170, 192, 17, expr, -1);
  g.restore();
};

// =====================================================================================================
// EFFECTS
// =====================================================================================================
const rng = (seed: number) => { let s = (seed * 9301 + 49297) % 233280; return () => ((s = (s * 9301 + 49297) % 233280) / 233280); };
/** a chunk of blubber (r = radius in canvas px): pale pink-cream fat with a slate skin side, seeded lumpy outline */
export const blubber = (g: G, seed: number, r: number) => {
  const R = rng(seed + 7), n = 9, pts: P2[] = [];
  for (let i = 0; i < n; i++) { const a = (i / n) * TWO, rr = r * (0.72 + R() * 0.45); pts.push([Math.cos(a) * rr, Math.sin(a) * rr * 0.82]); }
  const sm = smoothPts([...pts, pts[0], pts[1]], 6).slice(6);
  const p = new Path2D(); sm.forEach((q, i) => (i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1]))); p.closePath();
  const ol = Math.max(2.5, r * 0.09);
  cel(g, p, "#F1D3BF", "#D8A894", { off: [r * 0.14, r * 0.16], ol: 0 });
  g.save(); g.clip(p); g.translate(-r * (0.2 + R() * 0.3), -r * (0.55 + R() * 0.2)); g.rotate(R() * 0.8 - 0.4);
  g.fillStyle = WH.base; g.beginPath(); g.ellipse(0, -r * 0.5, r * 1.3, r * 0.75, 0, 0, TWO); g.fill(); g.restore();
  for (let i = 0; i < 2; i++) dot(g, (R() - 0.5) * r * 0.8, r * 0.2 + R() * r * 0.3, r * 0.08, "rgba(255,255,255,0.7)");
  g.lineWidth = ol; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(p);
};
/** wavy stink lines rising (t = time s): three green-yellow squiggles */
export const stink = (g: G, t: number, s = 1) => {
  for (let k = 0; k < 3; k++) {
    const ph = (t * 0.6 + k / 3) % 1, x0 = (k - 1) * 70 * s, y0 = -ph * 220 * s, a = Math.sin(Math.PI * ph);
    const pts: P2[] = []; for (let i = 0; i <= 8; i++) pts.push([x0 + Math.sin(i * 1.3 + t * 5 + k) * 14 * s, y0 - i * 18 * s]);
    g.globalAlpha = a * 0.9; line(g, pts, 13 * s, OUT); line(g, pts, 7 * s, "#A9C95A"); g.globalAlpha = 1;
  }
};
/** bundle of dynamite sticks taped together with a fuse (cx, cy = centre, s = scale) */
export const dynamite = (g: G, cx: number, cy: number, s: number, fuseT = -1) => {
  g.save(); g.translate(cx, cy); g.scale(s, s);
  for (const dx of [-36, 0, 36]) { const st = new Path2D(); st.roundRect(dx - 17, -70, 34, 140, 10); cel(g, st, "#D8392E", "#A9241C", { off: [5, 0], light: "#F06A52", loff: [4, 0], ol: 6 }); }
  flat(g, (() => { const t = new Path2D(); t.rect(-56, -14, 112, 26); return t; })(), "#3C3640", 5);
  line(g, [[0, -70], [10, -100], [-6, -126], [8, -150]], 6, "#3A2416");
  if (fuseT >= 0) { const f = 0.5 + 0.5 * Math.sin(fuseT * 40); dot(g, 8, -150, 16 + 6 * f, "rgba(255,220,90,0.9)"); dot(g, 8, -150, 8, "#FFFFFF"); }
  g.restore();
};
