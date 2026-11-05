// Elephant family cast: ToonStudio-look vector puppets. Same construction as the skill library (bezier silhouettes,
// #3A2416 outline, flat + cel crescent + highlight, glossy eyes, blush). Both face LEFT on a 1000 x 900 canvas, soles at
// y = 870. calf(): baby proportions (head ~45 % of height, huge eyes, stubby legs, hair tuft, over-long floppy trunk);
// cow(): adult female (slim tusks, lashes), variants by `who`. Trunks are 6-point centre lines in head-local coords so
// cast.ts can blend between the TR_* poses frame by frame.
import { Pen } from "./toon";
import { P2, G, rad, TWO, OUT, tube, ell, cel, flat, line, dot, eye, brow, mouth, blush, setLid, smoothPts } from "./beach_creatures";

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const mixPts = (A: P2[], B: P2[], t: number) => A.map((p, i): P2 => [lerp(p[0], B[i][0], t), lerp(p[1], B[i][1], t)]);

// ---------------- eyes the kit does not have ----------------
const spiral = (g: G, x: number, y: number, s: number) => {
  g.fillStyle = "#fff"; g.beginPath(); g.ellipse(x, y, s * 1.05, s * 1.2, 0, 0, TWO); g.fill();
  g.lineWidth = Math.max(4, s * 0.17); g.strokeStyle = OUT; g.stroke();
  const pts: P2[] = []; for (let a = 0; a < TWO * 2.2; a += 0.35) { const r = (a / (TWO * 2.2)) * s * 0.85; pts.push([x + Math.cos(a) * r, y + Math.sin(a) * r * 1.1]); }
  line(g, pts, s * 0.15);
};
const wince = (g: G, x: number, y: number, s: number, dir: 1 | -1) => line(g, [[x - dir * s, y - s * 0.55], [x + dir * s * 0.8, y], [x - dir * s, y + s * 0.55]], s * 0.3);
const lashes = (g: G, x: number, y: number, s: number, dir: 1 | -1) => {
  for (const [dx, dy, len] of [[0.7, -1.0, 0.55], [0.95, -0.72, 0.5], [0.42, -1.14, 0.45]] as const)
    line(g, [[x + dir * dx * s, y + dy * s], [x + dir * (dx + 0.28) * s, y + (dy - len) * s]], s * 0.15);
};
const eyeX = (g: G, x: number, y: number, s: number, expr: string, blink: number, look: number, flip: 1 | -1) => {
  if (expr === "dizzy") spiral(g, x, y, s);
  else if (expr === "wince") wince(g, x, y, s, flip);
  else { eye(g, x, y, s, expr, blink, look, flip); if (blink < 0.75 && !["happy", "relief", "sleep"].includes(expr)) lashes(g, x, y, s, flip); }
};

// ---------------- limbs ----------------
const CA = { base: "#B4B6C6", shade: "#9296AB", light: "#D2D4DE", far: "#9FA2B5", farShade: "#83879C", ear: "#BEC0CE", earIn: "#EBB9B6", nail: "#F7EEDD", hair: "#6A5A62", tip: "#E2B9B8" };
type Pal = typeof CA;
/** a stubby leg hip -> knee -> foot with a round elephant foot + toenails. fold > 0 bends the knee forward */
const stub = (g: G, hip: P2, foot: P2, w: number, base: string, shade: string, nail: string, fold = 0, kneeBack = 0) => {
  const knee: P2 = [(hip[0] + foot[0]) / 2 - fold + kneeBack, (hip[1] + foot[1]) / 2];
  const f = foot, fw = w * 0.62;
  if (Math.abs(fold) > 30) {                                       // folded leg: a soft rounded stump, the foot tucked under
    cel(g, tube([[hip[0], hip[1] - w * 0.45], knee, [f[0], f[1] - w * 0.3]], [w * 1.3, w * 1.06, w * 0.9], true, true), base, shade, { off: [9, 2] });
    return;
  }
  cel(g, tube([[hip[0], hip[1] - w * 0.45], knee, [f[0], f[1] - 16]], [w * 1.3, w * 1.02, w * 0.98], true, false), base, shade, { off: [9, 2] });
  for (const [dy, l] of [[-14, 0.3], [0, 0.36], [14, 0.28]]) line(g, [[knee[0] - w * l, knee[1] + dy], [knee[0], knee[1] + dy + 7], [knee[0] + w * l, knee[1] + dy]], 3.6, "rgba(58,36,22,0.32)");
  cel(g, new Path2D(`M ${f[0] - fw} ${f[1] - 26} C ${f[0] - fw} ${f[1] - 2} ${f[0] - fw * 0.8} ${f[1] + 4} ${f[0]} ${f[1] + 4} C ${f[0] + fw * 0.8} ${f[1] + 4} ${f[0] + fw} ${f[1] - 2} ${f[0] + fw} ${f[1] - 26} Z`), base, shade, { off: [6, 0] });
  for (const dx of [-0.5, 0, 0.5]) flat(g, ell(f[0] + dx * fw - 4, f[1] - 6, w * 0.12, w * 0.085), nail, 3.5);
};

// ---------------- trunks: head-local poses, 6 points, base -> tip (head centre = 0,0, x left is forward) ----------------
export const TR_HANG: P2[] = [[-108, 62], [-136, 150], [-146, 250], [-122, 330], [-140, 395], [-178, 420]];
export const TR_DRAG: P2[] = [[-108, 62], [-138, 150], [-150, 245], [-164, 325], [-225, 372], [-300, 372]];
export const TR_SWINGL: P2[] = [[-108, 62], [-175, 105], [-262, 122], [-340, 92], [-402, 42], [-430, -20]];
export const TR_SWINGR: P2[] = [[-108, 62], [-112, 150], [-76, 228], [-6, 268], [70, 262], [132, 222]];
export const TR_EYE: P2[] = [[-108, 62], [-190, 88], [-250, 40], [-232, -44], [-152, -78], [-82, -40]];
export const TR_MOUTH: P2[] = [[-108, 62], [-178, 100], [-196, 176], [-140, 222], [-62, 200], [-30, 132]];
export const TR_OVER: P2[] = [[-108, 62], [-192, 40], [-214, -60], [-150, -158], [-50, -190], [46, -170]];
export const TR_UP: P2[] = [[-108, 62], [-184, 78], [-240, 18], [-262, -66], [-240, -150], [-180, -196]];
export const TR_STEP: P2[] = [[-108, 62], [-160, 150], [-164, 268], [-96, 372], [10, 418], [118, 424]];
export const TR_DRINK: P2[] = [[-108, 62], [-150, 140], [-190, 230], [-250, 300], [-318, 352], [-372, 372]];
export const TR_DOWN: P2[] = [[-108, 62], [-178, 150], [-212, 260], [-214, 370], [-186, 470], [-132, 540]];
export const TR_REACH: P2[] = [[-108, 62], [-178, 112], [-262, 150], [-344, 170], [-428, 176], [-500, 150]];

const drawTrunk = (g: G, pal: Pal, tr: P2[], w0: number, w1: number, tipCol: string, nostril: string) => {
  const c = smoothPts(tr, 6);
  const tw = c.map((_, i) => lerp(w0, w1, Math.pow(i / (c.length - 1), 0.85)));
  cel(g, tube(c, tw, true, true), pal.base, pal.shade, { off: [9, 11] });
  for (let i = 8; i < c.length - 2; i += 3) {
    const a = c[i - 1], b = c[i + 1], q = c[i], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, w = tw[i] * 0.34;
    line(g, [[q[0] - (dy / l) * w, q[1] + (dx / l) * w], [q[0] + (dy / l) * w * 0.7, q[1] - (dx / l) * w * 0.7]], 4.5, "rgba(58,36,22,0.42)");
  }
  const tip = c[c.length - 1], pre = c[c.length - 3], ta = Math.atan2(tip[1] - pre[1], tip[0] - pre[0]);
  flat(g, ell(tip[0] + Math.cos(ta) * 3, tip[1] + Math.sin(ta) * 3, w1 * 0.5, w1 * 0.38, ta + Math.PI / 2), tipCol, 6);
  for (const s of [-1, 1]) dot(g, tip[0] + Math.cos(ta) * 5 + Math.cos(ta + Math.PI / 2) * s * w1 * 0.17, tip[1] + Math.sin(ta) * 5 + Math.sin(ta + Math.PI / 2) * s * w1 * 0.17, w1 * 0.085, nostril);
};

// ---------------- mud / wet coat (card must be a transparent canvas: source-atop) ----------------
export const coat = (g: G, level: number, col: string, drip = 1) => {
  if (level <= 0) return;
  g.save(); g.globalCompositeOperation = "source-atop"; g.fillStyle = col; g.globalAlpha = col.startsWith("#") ? 0.62 : 1;
  const y0 = 900 - level * 860;
  g.beginPath(); g.moveTo(-200, 1100); g.lineTo(-200, y0);
  for (let x = -200; x <= 1200; x += 60) { const n = Math.sin(x * 0.037) + Math.sin(x * 0.11 + 1.4) * 0.6; g.lineTo(x, y0 + n * 16 + (Math.sin(x * 0.07) > 0.55 ? 34 * drip : 0)); }
  g.lineTo(1200, 1100); g.closePath(); g.fill();
  g.fillStyle = "rgba(255,255,255,0.14)";
  for (let i = 0; i < 12; i++) { const x = 130 + (i * 277) % 740, y = y0 + 40 + (i * 131) % 300; g.beginPath(); g.ellipse(x, y, 22, 9, 0.2, 0, TWO); g.fill(); }
  g.restore();
};

// =====================================================================================================
// CALF
// =====================================================================================================
export type CalfPose = "stand" | "walk" | "run" | "trip" | "plant" | "sit" | "kneel" | "belly" | "cling";
export type CalfOpts = {
  pose?: CalfPose; walk?: number; expr?: string; blink?: number; look?: number; mouth?: "line" | "smile" | "open" | "O" | "frown";
  trunk?: P2[]; ear?: number; head?: number; pitch?: number; mud?: number; wet?: number; tongue?: number; tusks?: boolean; from?: CalfPose; blend?: number;
};
export const calf = (p: Pen, o: CalfOpts) => {
  const g = p.g, pal = CA;
  const { pose = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, ear = 0, head = 0, mouth: mo, mud = 0, wet = 0 } = o;
  const W = 96;                                                    // leg width
  const bx = 610, by = 590;                                        // body centre
  const hip = { nf: [bx - 118, by + 92] as P2, ff: [bx - 92, by + 76] as P2, nh: [bx + 128, by + 92] as P2, fh: [bx + 150, by + 76] as P2 };
  const G0 = 860;
  type Cfg = { pitch: number; dy: number; hr: number; tr: P2[]; ft: { nf: P2; ff: P2; nh: P2; fh: P2 }; fold: { nf: number; ff: number; nh: number; fh: number } };
  const sw = (a: number, ph: number, lift: number): [number, number] => { const c = Math.sin(TWO * walk + ph), u = Math.max(0, Math.sin(TWO * walk + ph)); return [c * a, -u * lift]; };
  // one pose as numbers: foot targets in body space BEFORE the pitch rotation, so two poses can be blended
  const cfg = (pz: CalfPose): Cfg => {
    let pitch = 0, dy = 0, hr = 0, tr = TR_HANG;
    let ft = { nf: [hip.nf[0] - 6, G0] as P2, ff: [hip.ff[0] - 16, G0] as P2, nh: [hip.nh[0] + 2, G0] as P2, fh: [hip.fh[0] + 12, G0] as P2 };
    const fold = { nf: 0, ff: 0, nh: 0, fh: 0 };
    if (pz === "walk" || pz === "run") {
      const a = pz === "run" ? 84 : 46, l = pz === "run" ? 62 : 34;
      ft = { nf: [ft.nf[0] + sw(a, 0, l)[0], G0 + sw(a, 0, l)[1]], ff: [ft.ff[0] + sw(a, Math.PI, l)[0], G0 + sw(a, Math.PI, l)[1]],
        nh: [ft.nh[0] + sw(a, Math.PI, l)[0], G0 + sw(a, Math.PI, l)[1]], fh: [ft.fh[0] + sw(a, 0, l)[0], G0 + sw(a, 0, l)[1]] };
      dy = Math.abs(Math.sin(TWO * walk)) * -12;
      tr = pz === "run" ? TR_SWINGR : TR_HANG;
    } else if (pz === "trip") {                                    // front foot lands on her own trunk, she pitches forward
      pitch = 13; ft.nf = [ft.nf[0] - 92, G0 - 4]; ft.ff = [ft.ff[0] - 30, G0 - 30]; tr = TR_STEP; hr = 6;
    } else if (pz === "plant") {                                   // face in the dirt, bottom in the air
      pitch = 34; dy = 26; ft.nf = [hip.nf[0] + 74, G0 - 6]; ft.ff = [hip.ff[0] + 96, G0 - 14]; fold.nf = 44; fold.ff = 44;
      ft.nh = [hip.nh[0] + 70, G0 - 66]; ft.fh = [hip.fh[0] + 120, G0 - 22]; hr = 17; tr = TR_DRAG;
    } else if (pz === "sit") {                                     // bottom on the ground, front legs braced
      pitch = -26; dy = 62; ft.nf = [hip.nf[0] - 76, G0]; ft.ff = [hip.ff[0] - 26, G0]; ft.nh = [hip.nh[0] - 112, G0 + 2]; ft.fh = [hip.fh[0] - 62, G0 - 4]; fold.nh = 58; fold.fh = 58; hr = -14;
    } else if (pz === "kneel") {                                   // kneeling on the front legs to get her mouth to the water; trunk flopped over her head
      pitch = 34; dy = 40; ft.nf = [hip.nf[0] + 84, G0 - 2]; ft.ff = [hip.ff[0] + 118, G0 - 2]; fold.nf = 76; fold.ff = 76; hr = 16; tr = TR_OVER;
    } else if (pz === "belly") {                                   // flat on her belly on the mud, legs splayed
      dy = 152; ft = { nf: [hip.nf[0] - 134, G0 + 4], ff: [hip.ff[0] - 158, G0 - 6], nh: [hip.nh[0] + 138, G0 + 4], fh: [hip.fh[0] + 170, G0 - 6] }; hr = -6; tr = TR_DRAG;
    } else if (pz === "cling") {                                   // scrabbling up: front legs reaching forward and up
      pitch = -20; dy = 34; ft.nf = [hip.nf[0] - 190, G0 - 170]; ft.ff = [hip.ff[0] - 120, G0 - 80]; ft.nh = [hip.nh[0] + 66, G0 + 2]; ft.fh = [hip.fh[0] + 120, G0 + 2]; hr = -12; tr = TR_UP;
    }
    return { pitch, dy, hr, tr, ft, fold };
  };
  const A = cfg(pose), Fr = o.from ? cfg(o.from) : null, k = Fr ? (o.blend ?? 1) : 1;
  const mx = (a: number, b: number) => a + (b - a) * k, mp = (a: P2, b: P2): P2 => [mx(a[0], b[0]), mx(a[1], b[1])];
  const B = Fr ?? A;
  let pitch = mx(B.pitch, A.pitch), hr = mx(B.hr, A.hr), tr = Fr ? mixPts(B.tr, A.tr, k) : A.tr;
  const dy = mx(B.dy, A.dy);
  const ft = { nf: mp(B.ft.nf, A.ft.nf), ff: mp(B.ft.ff, A.ft.ff), nh: mp(B.ft.nh, A.ft.nh), fh: mp(B.ft.fh, A.ft.fh) };
  const fold = { nf: mx(B.fold.nf, A.fold.nf), ff: mx(B.fold.ff, A.fold.ff), nh: mx(B.fold.nh, A.fold.nh), fh: mx(B.fold.fh, A.fold.fh) };
  if (o.pitch !== undefined) pitch = o.pitch;
  if (o.trunk) tr = o.trunk;
  hr += head;

  const rotAbout = (cx: number, cy: number, a: number) => { g.translate(cx, cy); g.rotate(rad(a)); g.translate(-cx, -cy); };
  // foot positions must stay on the ground while the body pitches: invert the pitch for foot targets
  const inv = (q: P2): P2 => { const a = rad(pitch), c = Math.cos(a), s = Math.sin(a), x = q[0] - bx, y = q[1] - (by + dy); return [bx + x * c - y * s, by + x * s + y * c]; };
  g.save();
  g.translate(0, dy);
  rotAbout(bx, by, -pitch);
  const D = (q: P2): P2 => { const r = inv([q[0], q[1]]); return [r[0], r[1]]; };
  // far legs
  stub(g, hip.ff, D(ft.ff), W * 0.92, pal.far, pal.farShade, pal.nail, fold.ff);
  stub(g, hip.fh, D(ft.fh), W * 0.92, pal.far, pal.farShade, pal.nail, -8 + fold.fh);
  // tail with tuft
  const tw = Math.sin(TWO * walk * 2) * 14;
  cel(g, tube([[bx + 196, by - 62], [bx + 240, by - 22 + tw * 0.3], [bx + 252 + tw, by + 58]], [16, 13, 10]), pal.base, pal.shade, { off: [3, 3] });
  flat(g, new Path2D(`M ${bx + 240 + tw} ${by + 56} C ${bx + 232 + tw} ${by + 86} ${bx + 246 + tw} ${by + 106} ${bx + 254 + tw} ${by + 112} C ${bx + 268 + tw} ${by + 104} ${bx + 274 + tw} ${by + 82} ${bx + 264 + tw} ${by + 54} Z`), pal.hair, 4.5);
  // body: round, short, high rump
  const body = new Path2D(`M ${bx - 212} ${by - 16} C ${bx - 212} ${by - 128} ${bx - 104} ${by - 178} ${bx + 18} ${by - 176} C ${bx + 142} ${by - 174} ${bx + 222} ${by - 112} ${bx + 222} ${by - 8}
    C ${bx + 222} ${by + 96} ${bx + 160} ${by + 150} ${bx + 60} ${by + 148} C ${bx} ${by + 146} ${bx - 46} ${by + 156} ${bx - 100} ${by + 150} C ${bx - 176} ${by + 140} ${bx - 212} ${by + 76} ${bx - 212} ${by - 16} Z`);
  cel(g, body, pal.base, pal.shade, { off: [24, 30], light: pal.light, loff: [15, 18] });
  // soft baby-fuzz ticks along the back
  for (let i = 0; i < 7; i++) { const x = bx - 96 + i * 46, y = by - 176 + Math.abs(i - 2.6) * Math.abs(i - 2.6) * 2.6; line(g, [[x, y + 2], [x + 3, y - 16]], 3.6, "rgba(58,36,22,0.55)"); }
  // near legs
  stub(g, hip.nh, D(ft.nh), W, pal.base, pal.shade, pal.nail, -10 + fold.nh);
  stub(g, hip.nf, D(ft.nf), W, pal.base, pal.shade, pal.nail, fold.nf);

  // ---- head group ----
  const hx = 335, hy = 410;
  g.save();
  rotAbout(hx + 120, hy + 80, -hr);
  g.translate(hx, hy);
  // far ear
  flat(g, new Path2D(`M -70 -130 C -150 -210 -258 -178 -258 -92 C -258 -36 -204 -6 -150 -36 Z`), pal.far);
  g.save(); g.clip(new Path2D(`M -70 -130 C -150 -210 -258 -178 -258 -92 C -258 -36 -204 -6 -150 -36 Z`)); flat(g, ell(-182, -96, 56, 50), pal.earIn, 0); g.restore();
  // head: big round skull, chubby cheek
  const headP = new Path2D(`M -176 -8 C -188 -134 -92 -208 18 -206 C 134 -204 200 -116 190 -6 C 182 96 104 168 -6 170 C -106 170 -166 96 -176 -8 Z`);
  cel(g, headP, pal.base, pal.shade, { off: [20, 24], light: pal.light, loff: [13, 15] });
  // hair tuft
  for (const [x, a, l] of [[-46, -22, 44], [-18, -8, 56], [12, 6, 52], [40, 20, 38]] as const) {
    const y = -204, c = Math.cos(rad(a - 90)), s = Math.sin(rad(a - 90));
    line(g, [[x, y + 6], [x + c * l * 0.55 - 6, y + s * l * 0.55], [x + c * l, y + s * l]], 9.5, pal.hair);
  }
  // mouth sits behind the trunk root, on the cheek side
  const trI = tr;
  const inMouth = Math.hypot(trI[5][0] + 30, trI[5][1] - 132) < 70;
  const mk = (mo ?? (expr === "shock" ? "O" : expr === "happy" || expr === "relief" ? "smile" : expr === "sad" ? "frown" : expr === "dizzy" || expr === "wince" ? "open" : "smile")) as "smile";
  if (!inMouth) mouth(g, -18, 118, 30, o.tongue ? "open" as "smile" : mk);
  if (o.tusks) for (const [dx, sc] of [[-60, 0.8], [8, 1]] as const) cel(g, tube([[dx, 128], [dx - 16, 150], [dx - 34, 158]], [15 * sc, 11 * sc, 5 * sc]), "#FFF6E2", "#E6D6B5", { off: [2, 3], ol: 5 });
  drawTrunk(g, pal, tr, 98, 50, pal.tip, "#4A3238");
  g.save(); g.clip(headP); flat(g, ell(tr[0][0] + 8, tr[0][1] - 10, 50, 50), pal.base, 0); g.restore();
  if (inMouth) flat(g, ell(-30, 120, 30, 20), "#8a4b4e", 5);
  if (o.tongue) { // a big cartoon tongue poking out: the "stick out your tongue" beat
    const n = o.tongue, t = tube([[-16, 128], [-20, 128 + 52 * n], [-12, 128 + 96 * n]], [52, 56, 44]);
    cel(g, t, "#E0716A", "#C2524E", { off: [6, 6], ol: 6 }); line(g, [[-17, 136], [-18, 128 + 74 * n]], 4.5, "rgba(94,26,26,0.6)");
  }
  // near ear (big, floppy, pink inside)
  g.save(); g.translate(112, -80); g.rotate(rad(-16 * ear));
  const er = new Path2D(`M -22 -96 C 66 -176 238 -142 252 -12 C 262 96 196 214 84 226 C 22 232 -28 188 -18 128 C -8 86 -56 44 -44 0 Z`);
  cel(g, er, pal.ear, pal.shade, { off: [15, 17] });
  g.save(); g.clip(er); flat(g, new Path2D(`M 14 -68 C 84 -116 202 -84 210 -6 C 216 84 158 172 76 182 C 40 184 20 150 26 116 C 32 80 2 32 14 -68 Z`), pal.earIn, 0); g.restore();
  g.lineWidth = 7.5; g.strokeStyle = OUT; g.stroke(er);
  g.restore();
  // eyes: much bigger than the adult
  setLid(g, pal.base);
  eyeX(g, -86, -22, 37, expr, blink, look, 1);
  eyeX(g, 42, -18, 48, expr, blink, look, -1);
  if (!["dizzy", "wince"].includes(expr)) { brow(g, -86, -34, 30, expr, 1); brow(g, 42, -32, 37, expr, -1); }
  blush(g, 104, 62, 36); blush(g, -142, 50, 16);
  g.restore();
  // stepping on her own trunk: the foot goes back on top of it
  if (pose === "trip") { g.save(); const c = new Path2D(); c.rect(-200, by + 150, 900, 300); g.clip(c); stub(g, hip.nf, D(ft.nf), W, pal.base, pal.shade, pal.nail, fold.nf); g.restore(); }
  g.restore();
  if (wet) coat(g, wet, "rgba(70,86,120,0.28)", 0);
  if (mud) coat(g, mud, "#7d5539", 0);
};

// =====================================================================================================
// COW (adult female): who = "mum" | "aunt" | "gran"
// =====================================================================================================
const PAL = {
  mum: { base: "#9EA6B8", shade: "#7F889C", light: "#BFC6D3", far: "#8A92A5", farShade: "#6F788B", ear: "#A9B0C1", earIn: "#D9ABAA", nail: "#F3EAD8", hair: "#5a4d55", tip: "#B9A4A8" },
  aunt: { base: "#A99F9F", shade: "#8B8284", light: "#C7BFBC", far: "#938A8B", farShade: "#766E71", ear: "#B4AAA9", earIn: "#D8A99C", nail: "#F3EAD8", hair: "#5a4d55", tip: "#BFA39F" },
  gran: { base: "#8D8EA0", shade: "#70718A", light: "#ACADBC", far: "#7A7B8E", farShade: "#616277", ear: "#9798A9", earIn: "#C8A0A4", nail: "#EBE0CC", hair: "#5a4d55", tip: "#A99398" },
};
export type CowPose = "stand" | "walk" | "run" | "brace" | "kneel" | "wade";
export type CowOpts = { who?: keyof typeof PAL; pose?: CowPose; walk?: number; expr?: string; blink?: number; look?: number; mouth?: "line" | "smile" | "open" | "O" | "frown"; trunk?: P2[]; ear?: number; head?: number; pitch?: number; mud?: number; wet?: number; bump?: number };
export const cow = (p: Pen, o: CowOpts) => {
  const g = p.g, pal = PAL[o.who ?? "mum"];
  const { pose = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, ear = 0, head = 0, mouth: mo, mud = 0, wet = 0, bump = 0 } = o;
  const bx = 590, by = 410, W = 132, G0 = 866;
  const hip = { nf: [bx - 158, by + 120] as P2, ff: [bx - 130, by + 104] as P2, nh: [bx + 170, by + 120] as P2, fh: [bx + 196, by + 104] as P2 };
  let ft = { nf: [hip.nf[0] - 4, G0] as P2, ff: [hip.ff[0] - 14, G0] as P2, nh: [hip.nh[0] + 2, G0] as P2, fh: [hip.fh[0] + 12, G0] as P2 };
  const fold = { nf: 0, ff: 0, nh: 0, fh: 0 };
  let pitch = 0, dy = 0, hr = 0, tr: P2[] = TR_HANG.map(([x, y]) => [x * 1.0, y * 1.02]);
  const sw = (a: number, ph: number, l: number): [number, number] => [Math.sin(TWO * walk + ph) * a, -Math.max(0, Math.sin(TWO * walk + ph)) * l];
  if (pose === "walk" || pose === "run" || pose === "wade") {
    const a = pose === "run" ? 120 : 72, l = pose === "run" ? 70 : 38;
    const s0 = sw(a, 0, l), s1 = sw(a, Math.PI, l);
    ft = { nf: [ft.nf[0] + s0[0], G0 + s0[1]], ff: [ft.ff[0] + s1[0], G0 + s1[1]], nh: [ft.nh[0] + s1[0], G0 + s1[1]], fh: [ft.fh[0] + s0[0], G0 + s0[1]] };
    dy = Math.abs(Math.sin(TWO * walk)) * -10;
    if (pose === "run") { hr = -6; tr = TR_UP; }
  } else if (pose === "brace") { ft.nf[0] -= 72; ft.ff[0] -= 40; ft.nh[0] += 32; pitch = 5; hr = 8; tr = TR_REACH; }
  else if (pose === "kneel") { pitch = 16; dy = 40; ft.nf = [hip.nf[0] + 96, G0]; ft.ff = [hip.ff[0] + 118, G0]; fold.nf = 92; fold.ff = 92; hr = 10; tr = TR_REACH; }
  if (o.pitch !== undefined) pitch = o.pitch;
  if (o.trunk) tr = o.trunk;
  hr += head;
  const rotAbout = (cx: number, cy: number, a: number) => { g.translate(cx, cy); g.rotate(rad(a)); g.translate(-cx, -cy); };
  const inv = (q: P2): P2 => { const a = rad(pitch), c = Math.cos(a), s = Math.sin(a), x = q[0] - bx, y = q[1] - (by + dy); return [bx + x * c - y * s, by + x * s + y * c]; };
  g.save(); g.translate(0, dy); rotAbout(bx, by, -pitch);
  stub(g, hip.ff, inv(ft.ff), W * 0.94, pal.far, pal.farShade, pal.nail, fold.ff);
  stub(g, hip.fh, inv(ft.fh), W * 0.94, pal.far, pal.farShade, pal.nail, -10);
  const twg = Math.sin(TWO * walk * 2) * 14;
  cel(g, tube([[bx + 240, by - 90], [bx + 298, by - 30 + twg * 0.3], [bx + 304 + twg, by + 70]], [20, 16, 12]), pal.base, pal.shade, { off: [4, 4] });
  flat(g, new Path2D(`M ${bx + 292 + twg} ${by + 68} C ${bx + 280 + twg} ${by + 100} ${bx + 294 + twg} ${by + 122} ${bx + 306 + twg} ${by + 126} C ${bx + 320 + twg} ${by + 122} ${bx + 330 + twg} ${by + 100} ${bx + 318 + twg} ${by + 68} Z`), "#4B4F5C", 5);
  const belly = bump * 96;
  const body = new Path2D(`M ${bx - 232} ${by - 30} C ${bx - 232} ${by - 160} ${bx - 110} ${by - 212} ${bx + 20} ${by - 214} C ${bx + 160} ${by - 214} ${bx + 262} ${by - 140} ${bx + 262} ${by - 10}
    C ${bx + 262} ${by + 110} ${bx + 190} ${by + 180} ${bx + 70} ${by + 176 + belly} C ${bx} ${by + 172 + belly} ${bx - 60} ${by + 190} ${bx - 120} ${by + 182} C ${bx - 205} ${by + 168} ${bx - 234} ${by + 80} ${bx - 232} ${by - 30} Z`);
  if (bump > 0) cel(g, ell(bx + 12, by + 172, 200, 44 + 64 * bump), pal.base, pal.shade, { off: [12, 18] });
  cel(g, body, pal.base, pal.shade, { off: [26, 34], light: pal.light, loff: [16, 20] });
  // skin folds
  for (const [x0, y0, x1, y1] of [[bx - 170, by + 40, bx - 150, by + 92], [bx + 186, by + 46, bx + 205, by + 92], [bx + 60, by - 150, bx + 90, by - 118]]) line(g, [[x0, y0], [(x0 + x1) / 2 - 6, (y0 + y1) / 2], [x1, y1]], 4.5, "rgba(58,36,22,0.3)");
  stub(g, hip.nh, inv(ft.nh), W, pal.base, pal.shade, pal.nail, -16);
  stub(g, hip.nf, inv(ft.nf), W, pal.base, pal.shade, pal.nail, fold.nf + 14);
  const hx = 325, hy = 370;
  g.save(); rotAbout(hx + 130, hy + 90, -hr); g.translate(hx, hy);
  flat(g, new Path2D(`M -40 -120 C -110 -170 -190 -130 -185 -60 C -180 -20 -140 0 -100 -20 Z`), pal.far);
  const headP = new Path2D(`M -140 -10 C -150 -120 -70 -175 20 -172 C 120 -168 170 -90 160 0 C 150 90 80 140 -10 140 C -90 138 -132 80 -140 -10 Z`);
  cel(g, headP, pal.base, pal.shade, { off: [18, 22], light: pal.light, loff: [12, 14] });
  // forehead wrinkle
  line(g, [[-70, -96], [-20, -112], [30, -100]], 4.5, "rgba(58,36,22,0.3)");
  const scale: P2[] = tr.map(([x, y]) => [x * 1.0 + 32, y + 0]);
  scale[0] = [-74, 66];
  const mk = (mo ?? (expr === "shock" ? "O" : expr === "happy" || expr === "relief" ? "smile" : expr === "angry" || expr === "stern" ? "frown" : expr === "sad" ? "frown" : "smile")) as "smile";
  mouth(g, 26, 110, 26, mk);
  // tusks behind the trunk base, slim (female)
  for (const [dx, sc] of [[-20, 0.85], [66, 1]] as const) {
    cel(g, tube([[dx - 60, 92], [dx - 90, 136], [dx - 132, 148]], [20 * sc, 15 * sc, 6 * sc]), "#FFF6E2", "#E6D6B5", { off: [3, 4], ol: 6 });
  }
  drawTrunk(g, pal, scale, 104, 42, pal.tip, "#4A3238");
  g.save(); g.clip(headP); flat(g, ell(scale[0][0] + 6, scale[0][1] - 8, 46, 44), pal.base, 0); g.restore();
  g.save(); g.translate(110, -60); g.rotate(rad(-14 * ear));
  const er = new Path2D(`M -20 -95 C 60 -150 190 -120 200 -10 C 210 90 150 190 60 200 C 10 205 -30 170 -20 120 C -10 80 -50 40 -40 0 Z`);
  cel(g, er, pal.ear, pal.shade, { off: [16, 18] });
  g.save(); g.clip(er); flat(g, new Path2D(`M 10 -60 C 70 -95 160 -70 165 0 C 170 80 120 150 60 158 C 30 160 15 130 20 100 C 25 70 0 30 10 -60 Z`), pal.earIn, 0); g.restore();
  g.lineWidth = 7.5; g.strokeStyle = OUT; g.stroke(er);
  g.restore();
  setLid(g, pal.base);
  eyeX(g, -78, -20, 21, expr, blink, look, 1);
  eyeX(g, 10, -15, 27, expr, blink, look, -1);
  if (!["dizzy", "wince"].includes(expr)) { brow(g, -78, -20, 21, expr, 1); brow(g, 10, -15, 27, expr, -1); }
  blush(g, 62, 50, 26);
  g.restore(); g.restore();
  if (wet) coat(g, wet, "rgba(70,86,120,0.28)", 0);
  if (mud) coat(g, mud, "#7d5539", 0);
};
