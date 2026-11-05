// Our savanna cast for "The Ant That Picks the Lion's Dinner": side-view animals drawn with the same Pen family as the
// people (shaded fill toward the light + thick-thin plum ink ring). Every animal is drawn in the 1000 x 900 design
// space, soles at y = 870, FACING LEFT (head toward small x); the card is mirrored for a right-facing animal.
// Each species fills ~75 % of the width; world.ts/cast.ts scale the card to the real size (SPECIES_SCALE).
// Ants are effect cards (400 x 240, facing left).
import { Pen, INK, blobPts, thickAngle, mul, mix, Blob } from "./toon";

type P2 = [number, number];
const rad = (d: number) => (d * Math.PI) / 180;
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));
const WHITE = "#ffffff";
const SH: [number, number, number] = [0.64, 0.66, 0.74];
const DEF_LIGHT = rad(-120);
const TWO = Math.PI * 2;

/** card scale per species (1 = the elephant card, ~6 m nose-to-tail) */
export const SPECIES_SCALE = { elephant: 1, lion: 0.5, zebra: 0.48, buffalo: 0.55 } as const;
export type Species = keyof typeof SPECIES_SCALE;

export type Gait = "stand" | "walk" | "run" | "crouch" | "pounce" | "sit" | "graze" | "brace" | "back";
export type AnimalOpts = {
  mode?: Gait; walk?: number; expr?: string; blink?: number; look?: number; light?: number; seed?: number;
  /** elephant: 0 hang .. 1 reach forward-up to grab a branch; trunkUp curls the tip up (alarm) */
  trunkReach?: number; trunkUp?: number; ear?: number; young?: number;
  /** lion / zebra / buffalo */
  mouth?: "closed" | "open" | "lick" | "pant" | "smirk"; tail?: number; head?: number;
  /** wobble of the whole body (shiver / shake), degrees */
  tilt?: number;
};

// ---------------- shared helpers ----------------
const shaded = (p: Pen, pts: P2[], base: string, light: number, w: number, flat = 0.3) => {
  p.gradFill(pts, base, mul(base, SH), light, flat);
  if (w > 0) p.inkRing(pts, w, thickAngle(light));
};
const blob = (cx: number, cy: number, a: number, b: number, seed: number, o: Partial<Blob> = {}): P2[] =>
  blobPts(cx, cy, { a, b, nTop: 2.3, nBot: 2.6, egg: 0, asym: 0, rot: 0, noise: 0.01, seed, ...o });
/** tapered ribbon along a polyline (tails, trunks, necks): w0 at the start, w1 at the end */
const ribbon = (pts: P2[], w0: number, w1: number): P2[] => {
  const L: P2[] = [], R: P2[] = [];
  pts.forEach((q, i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
    const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l;
    const w = (w0 + (w1 - w0) * (i / (pts.length - 1))) / 2;
    L.push([q[0] + nx * w, q[1] + ny * w]); R.push([q[0] - nx * w, q[1] - ny * w]);
  });
  return [...L, ...R.reverse()];
};
const bez = (a: P2, k: P2, b: P2, n = 12): P2[] => {
  const o: P2[] = [];
  for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; o.push([u * u * a[0] + 2 * u * t * k[0] + t * t * b[0], u * u * a[1] + 2 * u * t * k[1] + t * t * b[1]]); }
  return o;
};
/** two-segment leg (hip -> knee -> foot) with walk/run swing; returns [hip, knee, foot] */
const legAt = (hip: P2, len: number, mode: Gait, walk: number, phase: number, front: boolean, kneeBack: boolean): [P2, P2, P2] => {
  let sw = 0, lift = 0;
  const c = Math.sin(TWO * walk + phase);
  if (mode === "walk") { sw = c * 0.22 * len; lift = Math.max(0, c) * 0.1 * len; }
  else if (mode === "run") { sw = c * 0.48 * len; lift = Math.max(0, c) * 0.22 * len; }
  else if (mode === "pounce") { sw = (front ? -0.55 : 0.45) * len; lift = front ? 0.25 * len : 0; }
  else if (mode === "brace") { sw = (front ? -0.22 : 0.12) * len; }
  else if (mode === "back") { sw = (front ? 0.3 : 0.25) * len; lift = front ? 0.18 * len : 0; }
  const foot: P2 = [hip[0] + sw, hip[1] + len - lift];
  const kx = (hip[0] + foot[0]) / 2 + (kneeBack ? 1 : -1) * 0.1 * len * (1 + lift / (0.2 * len + 1));
  return [hip, [kx, (hip[1] + foot[1]) / 2], foot];
};
const eyeDot = (p: Pen, x: number, y: number, s: number, expr: string, blink: number, look: number) => {
  if (blink >= 0.75) { p.stroke([[x - 11 * s, y], [x + 11 * s, y]], 4 * s); return; }
  switch (expr) {
    case "shock":
      p.ell(x, y, 16 * s, 17 * s, WHITE, 3.5 * s); p.ell(x + look * 3 * s, y + 2 * s, 5 * s, 5.5 * s, INK, 0);
      p.arc(x, y - 24 * s, 15 * s, 9 * s, 200, 340, 5 * s); break;
    case "alert":
      p.ell(x, y, 11 * s, 12 * s, WHITE, 3 * s); p.ell(x + look * 2.5 * s, y, 5 * s, 5.5 * s, INK, 0);
      p.arc(x, y - 19 * s, 14 * s, 8 * s, 200, 340, 4.6 * s); break;
    case "sly": case "squint":
      p.stroke([[x - 11 * s, y - 2 * s], [x + 11 * s, y - 4 * s]], 4.2 * s);
      p.ell(x + 3 * s + look * 2 * s, y + 3 * s, 4.5 * s, 4 * s, INK, 0);
      p.stroke([[x - 12 * s, y - 14 * s], [x + 11 * s, y - 9 * s]], 5 * s); break;
    case "angry": case "stern":
      p.ell(x, y, 8 * s, 8 * s, WHITE, 2.6 * s); p.ell(x - 1 * s + look * 2 * s, y + 1 * s, 4.5 * s, 4.8 * s, INK, 0);
      p.stroke([[x - 14 * s, y - 20 * s], [x + 12 * s, y - 9 * s]], 6 * s); break;
    case "happy": case "relief":
      p.arc(x, y + 4 * s, 10 * s, 8 * s, 200, 340, 4.2 * s); break;
    case "tired": case "sad":
      p.stroke([[x - 11 * s, y - 1 * s], [x + 11 * s, y - 1 * s]], 4 * s);
      p.arc(x, y, 9 * s, 7 * s, 10, 170, 3.8 * s);
      p.stroke([[x - 12 * s, y - 12 * s], [x + 10 * s, y - 18 * s]], 4.4 * s); break;
    case "sleep":
      p.arc(x, y - 2 * s, 10 * s, 7 * s, 20, 160, 4 * s); break;
    default:
      p.ell(x, y, 7.5 * s, 7 * s, WHITE, 2.6 * s); p.ell(x + look * 2 * s, y + 0.5 * s, 4 * s, 4.4 * s, INK, 0);
      p.stroke([[x - 11 * s, y - 16 * s], [x + 10 * s, y - 19 * s]], 4.4 * s);
  }
};

// =====================================================================================================
// ELEPHANT (African bush elephant: big ears, tusks)
// =====================================================================================================
const EL = "#a9adb8", EL_EAR = "#b5b9c3", EL_DARK = "#8d929e", TUSK = "#f3ead2";
/** the trunk centre line in design coords (base at the jaw -> tip), 15 points; shared with cast.ts (ants run up it) */
export const elephantTrunk = (o: AnimalOpts): P2[] => {
  const { trunkReach = 0, trunkUp = 0, young = 0 } = o;
  const k = 1 - 0.35 * young, sole = 870, by = sole - 420 * k, bx = 560;
  const hx = bx - 265 * k, hy = by - 85 * k;
  const tb: P2 = [hx - 95 * k, hy + 80 * k];
  const hangTip: P2 = [tb[0] - 30 * k, sole - 60 * k], hangK: P2 = [tb[0] - 40 * k, tb[1] + 200 * k];
  const reachTip: P2 = [tb[0] - 300 * k, tb[1] - 210 * k], reachK: P2 = [tb[0] - 210 * k, tb[1] + 60 * k];
  const upTip: P2 = [tb[0] - 70 * k, tb[1] - 260 * k], upK: P2 = [tb[0] - 190 * k, tb[1] + 40 * k];
  const lerp = (a: P2, b: P2, t: number): P2 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  const tip = lerp(lerp(hangTip, reachTip, trunkReach), upTip, trunkUp), knee = lerp(lerp(hangK, reachK, trunkReach), upK, trunkUp);
  return bez(tb, knee, tip, 14);
};
/** design-space anchor points other modules need (elephant face, lion muzzle) */
export const ANCHOR = { elephantEye: [295 - 45, 870 - 420 - 85 - 10] as P2, lionNose: [560 - 280 - 145, 870 - 330 - 95 + 20] as P2 };
export const elephant2 = (p: Pen, o: AnimalOpts) => {
  const { mode = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, light = DEF_LIGHT, seed = 1,
    trunkReach = 0, trunkUp = 0, ear = 0, young = 0, tilt = 0 } = o;
  const k = 1 - 0.35 * young, sole = 870;
  const by = sole - 420 * k, bx = 560;
  p.rot = tilt ? [rad(tilt), bx, sole] : null;
  const legLen = 330 * k, legW = 76 * k;
  const thick = thickAngle(light);
  const legs: [P2, boolean, boolean, number][] = [
    [[bx - 150 * k, by + 60 * k], false, true, Math.PI], [[bx + 150 * k, by + 60 * k], false, false, 0],
  ];
  const near: [P2, boolean, boolean, number][] = [[[bx + 170 * k, by + 70 * k], true, false, Math.PI], [[bx - 130 * k, by + 70 * k], true, true, 0]];
  const drawLeg = (h: P2, isNear: boolean, front: boolean, ph: number) => {
    const L = legAt(h, by + 60 * k + legLen > sole ? sole - h[1] : legLen, mode === "back" ? "walk" : mode, walk, ph, front, !front);
    const col = isNear ? EL_DARK : mix(EL_DARK, INK, 0.3);
    const pts = ribbon([L[0], L[1], L[2]], legW, legW * 0.92);
    shaded(p, pts, col, light, 12 * k);
    const f = L[2];
    p.ell(f[0], f[1] - 6 * k, legW * 0.6, 16 * k, mix(col, "#e8e2d6", 0.2), 9 * k);
    for (const i of [-1, 0, 1]) p.ell(f[0] - legW * 0.42 + i * 0 + (i + 1) * legW * 0.2, f[1] - 4 * k, 6 * k, 7 * k, "#e8e2d6", 3 * k);
  };
  for (const l of legs) drawLeg(...l);
  // tail
  const tl = bez([bx + 250 * k, by - 60 * k], [bx + 300 * k, by + 40 * k], [bx + 285 * k, by + 170 * k], 8);
  p.line(tl, EL_DARK, 12 * k); p.ell(tl[8][0], tl[8][1] + 10 * k, 10 * k, 20 * k, INK, 0);
  // body
  const body = blob(bx, by, 275 * k, 195 * k, seed + 3, { nTop: 2.2, nBot: 2.8, egg: -0.04, asym: 0.04 });
  shaded(p, body, EL, light, 18 * k);
  p.clip(body, () => { p.arc(bx + 30 * k, by - 120 * k, 200 * k, 70 * k, 200, 330, 16 * k, "rgba(255,255,255,0.18)"); });
  for (const l of near) drawLeg(...l);
  // head (forward + up of the body)
  const hx = bx - 265 * k, hy = by - 85 * k;
  const head = blob(hx, hy, 140 * k, 150 * k, seed + 8, { nTop: 2.0, nBot: 2.2, egg: -0.12 });
  const tPath = elephantTrunk(o);
  const tb = tPath[0];

  // far ear peeks over the back of the head
  shaded(p, head, EL, light, 18 * k);
  // trunk (in front of the head)
  const tr = ribbon(tPath, 92 * k, 40 * k);
  shaded(p, tr, EL, light, 15 * k, 0.4);
  for (let i = 3; i < tPath.length - 1; i += 2) {
    const q = tPath[i], a = tPath[i - 1], b = tPath[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
    const w = (92 - (52 * i) / 14) * k * 0.32;
    p.stroke([[q[0] - (dy / l) * w, q[1] + (dx / l) * w], [q[0] + (dy / l) * w, q[1] - (dx / l) * w]], 3.4 * k, "rgba(70,74,88,0.45)");
  }
  // trunk tip: two "fingers"
  const end = tPath[14], pre = tPath[12], ex = end[0] - pre[0], ey = end[1] - pre[1], el = Math.hypot(ex, ey) || 1;
  p.ell(end[0] + (ex / el) * 4 * k, end[1] + (ey / el) * 4 * k, 22 * k, 22 * k, mix(EL, "#d9b7b2", 0.35), 9 * k);
  p.dot(end[0] + (ex / el) * 8 * k, end[1] + (ey / el) * 8 * k, 6 * k, "#3a2a34");
  // tusk (over the trunk root)
  if (young < 0.6) {
    const tu = ribbon(bez([hx - 70 * k, hy + 95 * k], [hx - 120 * k, hy + 175 * k], [hx - 175 * k, hy + 150 * k], 8), 30 * k, 10 * k);
    shaded(p, tu, TUSK, light, 9 * k, 0.5);
  }
  // near ear: big African ear over the back of the head; ear>0 flares it out (alarm)
  const ea = rad(-8 - 26 * ear);
  const earPts = blob(hx + 150 * k + 30 * k * ear, hy + 45 * k, (130 + 25 * ear) * k, 165 * k, seed + 11, { nTop: 1.8, nBot: 2.0, egg: 0.18, rot: ea });
  shaded(p, earPts, EL_EAR, light, 15 * k, 0.4);
  p.clip(earPts, () => p.arc(hx + 150 * k, hy + 45 * k, 95 * k, 120 * k, 120, 250, 18 * k, "rgba(120,110,130,0.28)"));
  // face
  const s = 1.25 * k;
  eyeDot(p, hx - 45 * k, hy - 10 * k, s, expr, blink, look);
  if (expr === "shock") { p.ell(hx - 5 * k, hy + 128 * k, 15 * k, 18 * k, "#2e1a26", 5 * k); p.ell(hx - 5 * k, hy + 136 * k, 8 * k, 7 * k, "#e86e78", 0); }
  if (expr === "happy" || expr === "relief") p.arc(hx - 30 * k, hy + 100 * k, 26 * k, 14 * k, 20, 160, 6 * k);
  p.rot = null;
};

// =====================================================================================================
// LION (male, big mane)
// =====================================================================================================
const LION = "#d9a650", LION_LT = "#ecc883", MANE = "#9a5528", MANE_LT = "#b86a30", NOSE = "#4a2a26";
export const lion = (p: Pen, o: AnimalOpts) => {
  const { mode = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, light = DEF_LIGHT, seed = 2, mouth = "closed", tail = 0, head = 0, tilt = 0 } = o;
  const sole = 870;
  const low = mode === "crouch" ? 120 : mode === "sit" ? 0 : 0;
  const by = sole - 330 + low, bx = 560;
  const pitch = mode === "pounce" ? 14 : mode === "sit" ? 28 : mode === "back" ? 12 : mode === "brace" ? -4 : 0;
  p.rot = (pitch || tilt) ? [rad(pitch + tilt), bx, sole - 60, ...(mode === "sit" ? [0, 30] : [])] : null;
  const legLen = mode === "crouch" ? 210 : 270;
  const thick = thickAngle(light); void thick;
  const drawLeg = (h: P2, isNear: boolean, front: boolean, ph: number) => {
    let L = legAt(h, legLen, mode === "crouch" ? "stand" : mode, walk, ph, front, !front);
    if (mode === "sit" && !front) L = [h, [h[0] + 60, h[1] + 90], [h[0] - 40, h[1] + 120]];
    if (mode === "crouch") L = [h, [h[0] + (front ? -60 : 70), h[1] + 70], [h[0] + (front ? -10 : 30), sole - 4 - low]];
    const col = isNear ? LION : mul(LION, [0.78, 0.76, 0.8]);
    shaded(p, ribbon([L[0], L[1], L[2]], 62, 44), col, light, 12, 0.35);
    p.ell(L[2][0] - 14, L[2][1] - 8, 40, 22, col, 10);
  };
  const sit = mode === "sit";
  const rotP = (q: P2): P2 => p.P(q[0], q[1]);
  const sitFront = (h: P2, isNear: boolean) => {
    const save = p.rot; const S = rotP(h); p.rot = null;
    const col = isNear ? LION : mul(LION, [0.78, 0.76, 0.8]);
    shaded(p, ribbon([S, [S[0] - 6, (S[1] + sole) / 2], [S[0] - 4, sole - 12]], 60, 46), col, light, 12, 0.35);
    p.ell(S[0] - 18, sole - 14, 42, 22, col, 10);
    p.rot = save;
  };
  // far legs
  if (sit) sitFront([bx - 175, by + 40], false);
  else { drawLeg([bx - 160, by + 40], false, true, Math.PI); drawLeg([bx + 170, by + 40], false, false, 0); }
  // tail: S curve with a dark tuft; tail lifts with interest (0..1)
  const t0: P2 = [bx + 245, by - 20];
  const tt = bez(t0, [bx + 360, by + 40 - 160 * tail], [bx + 400 - 40 * tail, by - 130 - 160 * tail + 40 * Math.sin(walk * TWO)], 12);
  p.line(tt, LION, 14);
  p.ell(tt[12][0], tt[12][1], 26, 34, MANE, 9, 0, 360, -20);
  // body
  const body = blob(bx, by, 270, 135, seed + 3, { nTop: 2.4, nBot: 2.2, egg: 0.08, asym: 0.04 });
  shaded(p, body, LION, light, 16);
  p.clip(body, () => p.ell(bx - 20, by + 115, 230, 40, LION_LT, 0));
  // near legs
  if (sit) {
    // haunch: a big thigh pad at the rear, paw tucked forward on the ground
    const save = p.rot; const H = rotP([bx + 170, by + 70]); p.rot = null;
    shaded(p, blob(H[0] - 10, H[1] + 10, 120, 95, seed + 21, { nTop: 2, nBot: 2 }), LION, light, 14, 0.35);
    p.ell(H[0] - 110, sole - 14, 52, 22, LION, 10);
    p.rot = save;
    sitFront([bx - 190, by + 55], true);
  } else { drawLeg([bx + 150, by + 55], true, false, Math.PI); drawLeg([bx - 175, by + 55], true, true, 0); }
  // head: mane disc, face, ears, muzzle
  const hx = bx - 280 + (mode === "graze" ? 0 : 0), hy = by - 95 + head * 60 + (mode === "crouch" ? 30 : 0);
  for (let i = 0; i < 16; i++) {
    const a = rad(i * 22.5 + 8), a1 = a - 0.16, a2 = a + 0.16, R0 = 160, R1 = 212 + 18 * Math.sin(i * 2.3);
    p.poly([[hx + 25 + R0 * Math.cos(a1), hy + 10 + R0 * 1.05 * Math.sin(a1)], [hx + 25 + R1 * Math.cos(a), hy + 10 + R1 * 1.05 * Math.sin(a)],
      [hx + 25 + R0 * Math.cos(a2), hy + 10 + R0 * 1.05 * Math.sin(a2)]], i % 2 ? MANE : mul(MANE, [0.85, 0.82, 0.86]), 11);
  }
  const mane = blob(hx + 25, hy + 10, 175, 185, seed + 5, { noise: 0.05, nTop: 1.9, nBot: 1.9 });
  shaded(p, mane, MANE, light, 16, 0.35);
  // mane tufts (a darker spiky ring)
  p.clip(mane, () => { for (let i = 0; i < 9; i++) { const a = rad(i * 40 + 10); p.stroke([[hx + 25 + 120 * Math.cos(a), hy + 10 + 125 * Math.sin(a)], [hx + 25 + 165 * Math.cos(a + 0.08), hy + 10 + 172 * Math.sin(a + 0.08)]], 10, MANE_LT); } });
  // ears
  for (const ex of [hx + 30, hx - 40]) { const e = blob(ex, hy - 95, 34, 32, seed + ex, { nTop: 2, nBot: 2 }); shaded(p, e, LION, light, 10); p.ell(ex, hy - 92, 15, 14, "#7a4a3a", 0); }
  const face = blob(hx - 30, hy + 10, 108, 112, seed + 7, { egg: -0.1, nTop: 2.1, nBot: 2.3 });
  shaded(p, face, LION, light, 14);
  // muzzle
  const mx = hx - 105, my = hy + 55;
  const muz = blob(mx, my, 70, 52, seed + 9, { nTop: 2.2, nBot: 2.4 });
  shaded(p, muz, LION_LT, light, 11, 0.45);
  p.poly([[mx - 62, my - 40], [mx - 22, my - 46], [mx - 34, my - 16]], NOSE, 6);
  // mouth
  if (mouth === "open" || mouth === "pant") {
    const mo = blob(mx - 10, my + 48, 42, mouth === "pant" ? 30 : 40, seed + 13, { nTop: 2, nBot: 2 });
    p.poly(mo, "#5a1e28", 8);
    p.ell(mx - 12, my + 66, 22, mouth === "pant" ? 26 : 14, "#e86e78", 5);
    if (mouth === "open") { p.poly([[mx - 40, my + 18], [mx - 30, my + 40], [mx - 22, my + 18]], WHITE, 3); p.poly([[mx + 4, my + 18], [mx + 12, my + 40], [mx + 20, my + 18]], WHITE, 3); }
  } else if (mouth === "lick") {
    p.stroke([[mx - 50, my + 22], [mx - 10, my + 30], [mx + 30, my + 20]], 6);
    p.poly(blob(mx - 36, my + 36, 22, 18, seed + 4), "#e86e78", 5);
  } else if (mouth === "smirk") {
    p.stroke([[mx - 50, my + 26], [mx - 6, my + 30], [mx + 34, my + 14]], 6);
  } else p.stroke([[mx - 46, my + 26], [mx, my + 30], [mx + 26, my + 24]], 6);
  for (const [dx, dy] of [[-8, 4], [8, -2], [18, 10]]) p.dot(mx + dx, my + dy, 4, "rgba(80,40,30,0.7)");
  eyeDot(p, hx - 70, hy - 20, 1.25, expr, blink, look);
  p.rot = null;
};

// =====================================================================================================
// ZEBRA (plains zebra: bold stripes, upright mane)
// =====================================================================================================
const ZW = "#f4f1ea", ZB = "#26222a";
export const zebra = (p: Pen, o: AnimalOpts) => {
  const { mode = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, light = DEF_LIGHT, seed = 3, head = 0, tilt = 0 } = o;
  const sole = 870, by = sole - 390, bx = 560;
  p.rot = tilt || mode === "back" ? [rad(tilt + (mode === "back" ? -8 : 0)), bx, sole] : null;
  const legLen = 330;
  const stripeLeg = (L: [P2, P2, P2], col: string) => {
    const pts = ribbon([L[0], L[1], L[2]], 46, 30);
    shaded(p, pts, col, light, 11, 0.35);
    p.clip(pts, () => { for (let i = 0; i < 6; i++) { const y = L[0][1] + 40 + i * 48; p.stroke([[L[0][0] - 80, y], [L[0][0] + 80, y + 12]], 16, ZB); } });
    p.poly([[L[2][0] - 22, L[2][1] - 26], [L[2][0] + 20, L[2][1] - 26], [L[2][0] + 24, L[2][1] + 2], [L[2][0] - 26, L[2][1] + 2]], ZB, 6);
  };
  const leg = (h: P2, front: boolean, ph: number, near: boolean) => stripeLeg(legAt(h, legLen, mode === "back" ? "walk" : mode === "graze" ? "stand" : mode, walk, ph, front, !front), near ? ZW : mul(ZW, [0.8, 0.8, 0.86]));
  leg([bx - 165, by + 70], true, Math.PI, false);
  leg([bx + 165, by + 70], false, 0, false);
  // tail
  const tl = bez([bx + 230, by - 40], [bx + 280, by + 30], [bx + 265, by + 170], 8);
  p.line(tl, ZW, 12); p.ell(tl[8][0], tl[8][1] + 12, 12, 26, ZB, 0);
  // body + stripes
  const body = blob(bx, by, 245, 135, seed + 3, { nTop: 2.4, nBot: 2.4, egg: 0.05 });
  shaded(p, body, ZW, light, 15);
  p.clip(body, () => {
    for (let i = 0; i < 9; i++) {
      const x = bx - 200 + i * 52, bend = i > 5 ? (i - 5) * 22 : 0;
      p.stroke(bez([x, by - 150], [x + 14 + bend * 0.4, by], [x - 10 + bend, by + 150], 8), 22 - (i % 2) * 6, ZB);
    }
  });
  leg([bx + 150, by + 85], false, Math.PI, true);
  leg([bx - 180, by + 85], true, 0, true);
  // neck + head: up (stand) or down (graze); head 0..1 turns from forward to looking back
  const graze = mode === "graze";
  const nb: P2 = [bx - 190, by - 50];
  const hd: P2 = graze ? [bx - 330, sole - 120] : [bx - 330, by - 250 + head * 10];
  const neck = ribbon(bez(nb, [nb[0] - 60, graze ? by + 60 : by - 140], hd, 10), 150, 90);
  shaded(p, neck, ZW, light, 14, 0.35);
  p.clip(neck, () => { for (let i = 0; i < 6; i++) p.stroke([[nb[0] + 60 - i * 34, by + 80], [nb[0] - 60 - i * 34, by - 300]], 16, ZB); });
  // mane: upright black-white bristles along the top of the neck
  const ridge = bez([nb[0] + 30, nb[1] - 70], [nb[0] - 20, graze ? by - 20 : by - 210], [hd[0] + 40, hd[1] - 50], 9);
  ridge.forEach((q, i) => { if (i < 9) p.stroke([q, [q[0] + 6, q[1] - 34]], 16, i % 2 ? ZW : ZB); });
  // head: long blob from the poll down-forward to the nose (canvas angle rot: 128 deg standing, 100 deg grazing)
  const rot = graze ? rad(100) : rad(128), cr = Math.cos(rot), sr = Math.sin(rot);
  const hc: P2 = [hd[0] + cr * 70, hd[1] + sr * 70];
  // ears first (behind the head, at the poll)
  for (const dx of [0, 26]) p.poly([[hd[0] + dx - 14, hd[1] - 6], [hd[0] + dx + 4 - cr * 40, hd[1] - 80], [hd[0] + dx + 22, hd[1] + 2]], ZW, 9);
  const hpts = blob(hc[0], hc[1], 118, 56, seed + 5, { rot, egg: 0, nTop: 2.2, nBot: 2.2, asym: 0.12 });
  shaded(p, hpts, ZW, light, 13);
  p.clip(hpts, () => {
    for (let i = 0; i < 6; i++) { const t = -60 + i * 26; p.stroke([[hc[0] + cr * t - sr * 80, hc[1] + sr * t + cr * 80], [hc[0] + cr * t + sr * 80, hc[1] + sr * t - cr * 80]], 10, ZB); }
    p.ell(hc[0] + cr * 108, hc[1] + sr * 108, 52, 52, "#3a3238", 0);
  });
  p.poly(hpts, null, 13);
  eyeDot(p, hc[0] - cr * 30 - sr * 22, hc[1] - sr * 30 + cr * 22 - 10, 1.1, expr, blink, look);
  p.rot = null;
};

// =====================================================================================================
// BUFFALO (Cape buffalo: heavy body, boss + hooked horns)
// =====================================================================================================
const BUF = "#5a504d", BUF_LT = "#736864", HORN = "#3d3634";
export const buffalo = (p: Pen, o: AnimalOpts) => {
  const { mode = "stand", walk = 0, expr = "neutral", blink = 0, look = 0, light = DEF_LIGHT, seed = 4, head = 0, tilt = 0 } = o;
  const sole = 870, by = sole - 380, bx = 560;
  const pitch = mode === "brace" ? 5 : 0;
  p.rot = pitch || tilt ? [rad(pitch + tilt), bx, sole] : null;
  const legLen = 270;
  const leg = (h: P2, front: boolean, ph: number, near: boolean) => {
    const L = legAt(h, legLen, mode === "graze" ? "stand" : mode, walk, ph, front, !front);
    const col = near ? BUF : mul(BUF, [0.78, 0.78, 0.84]);
    shaded(p, ribbon([L[0], L[1], L[2]], 64, 44), col, light, 12, 0.35);
    p.poly([[L[2][0] - 26, L[2][1] - 30], [L[2][0] + 24, L[2][1] - 30], [L[2][0] + 28, L[2][1] + 2], [L[2][0] - 30, L[2][1] + 2]], "#2e2826", 6);
  };
  leg([bx - 170, by + 80], true, Math.PI, false);
  leg([bx + 170, by + 80], false, 0, false);
  const tl = bez([bx + 255, by - 50], [bx + 300, by + 40], [bx + 290, by + 180], 8);
  p.line(tl, BUF, 12); p.ell(tl[8][0], tl[8][1] + 10, 12, 24, "#2e2826", 0);
  const body = blob(bx, by, 280, 175, seed + 3, { nTop: 2.0, nBot: 2.6, egg: -0.12, asym: -0.06 });
  shaded(p, body, BUF, light, 17);
  p.clip(body, () => p.arc(bx - 60, by - 150, 180, 60, 200, 330, 18, "rgba(255,255,255,0.12)"));
  leg([bx + 155, by + 100], false, Math.PI, true);
  leg([bx - 185, by + 100], true, 0, true);
  // head: low and forward; brace/graze lowers it more
  const down = mode === "graze" ? 230 : mode === "brace" ? 90 : 30 + head * 40;
  const hx = bx - 290, hy = by + down;
  const hp = blob(hx, hy, 105, 100, seed + 5, { egg: -0.2, nTop: 2.2, nBot: 2.1 });
  shaded(p, hp, BUF, light, 15);
  // muzzle
  const mz = blob(hx - 55, hy + 60, 60, 48, seed + 7, { nTop: 2.2, nBot: 2.4 });
  shaded(p, mz, BUF_LT, light, 11, 0.45);
  p.ell(hx - 92, hy + 54, 9, 7, "#1e1a1a", 0); p.ell(hx - 70, hy + 50, 9, 7, "#1e1a1a", 0);
  // ears (drooping, fringed)
  const ep = blob(hx + 85, hy - 5, 55, 30, seed + 9, { rot: rad(18), nTop: 2, nBot: 2 });
  shaded(p, ep, BUF_LT, light, 10);
  // horns: boss across the top, hooking down then up on each side (the near hook in front)
  const boss = blob(hx + 5, hy - 85, 95, 34, seed + 11, { nTop: 2.4, nBot: 2.4 });
  shaded(p, boss, HORN, light, 11, 0.45);
  const hook = ribbon(bez([hx + 60, hy - 85], [hx + 170, hy - 50], [hx + 140, hy - 170], 12), 46, 12);
  shaded(p, hook, HORN, light, 10, 0.45);
  const hook2 = ribbon(bez([hx - 50, hy - 85], [hx - 160, hy - 55], [hx - 135, hy - 175], 12), 46, 12);
  shaded(p, hook2, HORN, light, 10, 0.45);
  eyeDot(p, hx - 18, hy - 22, 1.15, expr, blink, look);
  if (expr === "angry" || expr === "stern") { p.dot(hx - 92, hy + 40, 8, "rgba(240,240,240,0.8)"); }
  p.rot = null;
};

export const drawAnimal = (p: Pen, sp: Species, o: AnimalOpts) =>
  sp === "elephant" ? elephant2(p, o) : sp === "lion" ? lion(p, o) : sp === "zebra" ? zebra(p, o) : buffalo(p, o);

// =====================================================================================================
// ANTS (400 x 240 cards, side view facing left). native = Crematogaster acacia ant (dark, heart-shaped gaster it
// flips up when alarmed); bighead = Pheidole megacephala (amber, huge head).
// =====================================================================================================
export type AntOpts = { kind: "native" | "bighead"; walk?: number; expr?: string; pose?: "walk" | "stand" | "alarm" | "lie" | "salute"; blink?: number };
export const ant = (p: Pen, o: AntOpts) => {
  const { kind, walk = 0, expr = "stern", pose = "walk", blink = 0 } = o;
  const big = kind === "bighead";
  const body = big ? "#a8421e" : "#3b2420", lt = big ? "#d77a46" : "#6a4238";
  const g = p.g;
  g.save();
  const lie = pose === "lie";
  if (lie) g.translate(0, 34);
  const legY = 196;
  const ph = TWO * walk;
  // legs: three pairs from the thorax, alternating tripod gait
  const tx = 205, ty = 128;
  for (let i = 0; i < 3; i++) {
    for (const side of [0, 1]) {
      const s = Math.sin(ph + (i % 2 ? Math.PI : 0) + side * Math.PI) * (pose === "walk" ? 1 : 0);
      const fx = tx - 60 + i * 60 + s * 20, kx = tx - 30 + i * 30 + s * 8;
      if (lie) { p.stroke([[tx - 12 + i * 12, ty + 10], [tx - 70 + i * 70 + (side ? 14 : 0), ty + 26 + (side ? -4 : 0)]], side ? 7 : 8, side ? mix(body, INK, 0.5) : INK); continue; }
      p.stroke([[tx - 12 + i * 12, ty + 10], [kx, ty - 6 + (side ? 6 : 0)], [fx, legY - Math.max(0, -s) * 10]], side ? 7 : 8, side ? mix(body, INK, 0.5) : INK);
    }
  }
  // gaster (abdomen): native raises it when alarmed
  const gUp = pose === "alarm" ? -1 : 0;
  const gx = 300, gy = 126 + gUp * 40;
  const gaster = big ? blob(gx, gy + 6, 62, 44, 3, { nTop: 2, nBot: 2 }) : blob(gx, gy, 70, 50, 5, { egg: 0.3, nTop: 2.1, nBot: 1.9, rot: gUp ? rad(-40) : rad(-6) });
  shaded(p, gaster, body, rad(-120), 8);
  p.clip(gaster, () => { p.arc(gx - 6, gy - 30, 46, 16, 200, 330, 8, "rgba(255,255,255,0.28)"); });
  // waist + thorax
  shaded(p, blob(tx + 38, 130, 16, 14, 7), body, rad(-120), 6);
  const th = blob(tx, ty, 38, 26, 9, { rot: rad(-12) });
  shaded(p, th, body, rad(-120), 7);
  // head
  const hr = big ? 62 : 38;
  const hx = big ? 118 : 140, hy = big ? 112 : 118;
  const hd = blob(hx, hy, hr * 1.05, hr * (big ? 0.95 : 0.9), 11, { nTop: 2.1, nBot: 2.2 });
  // antennae (elbowed)
  for (const d of [0, 1]) {
    const ax = hx - hr * 0.3 + d * 14, ay = hy - hr * 0.7;
    const sway = Math.sin(ph * 0.7 + d) * 6;
    p.stroke([[ax, ay], [ax - 28 + d * 10, ay - 46 + sway], [ax - 72 + d * 16, ay - 44 + sway]], 6, d ? mix(body, INK, 0.5) : INK);
  }
  shaded(p, hd, body, rad(-120), 8);
  p.clip(hd, () => p.arc(hx + 4, hy - hr * 0.6, hr * 0.6, hr * 0.3, 200, 330, 7, `rgba(255,255,255,${big ? 0.3 : 0.22})`));
  // mandibles
  p.poly([[hx - hr * 0.95, hy + hr * 0.25], [hx - hr * 1.38, hy + hr * 0.42], [hx - hr * 0.98, hy + hr * 0.55]], lt, 5);
  // face: big white eye (cartoon) + brow
  const ex = hx - hr * 0.35, ey = hy - hr * 0.12, s = big ? 1.5 : 1.05;
  if (lie || expr === "sleep" || blink >= 0.75) p.arc(ex, ey, 11 * s, 8 * s, 20, 160, 4.5 * s);
  else {
    p.ell(ex, ey, 13 * s, 14 * s, WHITE, 3.4);
    p.ell(ex - 3 * s, ey + 1 * s, 5.5 * s, 6 * s, INK, 0);
    if (expr === "stern" || expr === "angry") p.stroke([[ex - 16 * s, ey - 22 * s], [ex + 14 * s, ey - 13 * s]], 5.5 * s);
    else if (expr === "smug" || lie) p.stroke([[ex - 16 * s, ey - 11 * s], [ex + 14 * s, ey - 13 * s]], 5.5 * s);
    else if (expr === "shock") p.arc(ex, ey - 24 * s, 14 * s, 8 * s, 200, 340, 4.5 * s);
  }
  if (expr === "smug" || lie) p.stroke([[hx - hr * 0.7, hy + hr * 0.45], [hx - hr * 0.35, hy + hr * 0.5], [hx - hr * 0.1, hy + hr * 0.35]], 5);
  if (pose === "salute") p.stroke([[tx - 20, ty - 10], [hx - 10, hy - hr * 0.9], [hx - hr * 0.6, hy - hr * 0.75]], 8);
  g.restore();
};

// =====================================================================================================
// effect cards
// =====================================================================================================
/** wind gust lines on a 600 x 300 card, t 0..1 phase */
export const fxWind = (p: Pen, t: number) => {
  for (let r = 0; r < 3; r++) {
    const y = 70 + r * 80, x0 = 40 + ((t * 300 + r * 90) % 120);
    const pts: P2[] = [];
    for (let i = 0; i <= 16; i++) pts.push([x0 + i * 26, y + 12 * Math.sin(i * 0.7 + t * 9 + r)]);
    const end = pts[16];
    pts.push([end[0] + 26, end[1] - 22], [end[0] + 6, end[1] - 34], [end[0] - 6, end[1] - 18]);
    p.stroke(pts, 9, "rgba(255,255,255,0.85)");
  }
};
/** thought bubble with an island + palm + sea (no text) on a 600 x 520 card */
export const fxIsland = (p: Pen) => {
  p.ell(300, 230, 270, 210, WHITE, 12);
  p.ell(80, 470, 34, 30, WHITE, 9); p.ell(140, 420, 22, 20, WHITE, 8);
  p.clip(ellArr(300, 230, 262, 202), () => {
    p.g.fillStyle = "#8fd2f2"; p.g.fillRect(0, 0, 600, 300);
    p.g.fillStyle = "#3f9fd6"; p.g.fillRect(0, 300, 600, 300);
    for (let i = 0; i < 5; i++) p.arc(120 + i * 90, 330 + (i % 2) * 40, 26, 10, 200, 340, 6, "rgba(255,255,255,0.7)");
    p.ell(300, 312, 150, 46, "#f2d58a", 9);
    p.line([[300, 300], [312, 220], [330, 150]], "#8a5a3c", 16);
    for (const a of [-150, -110, -60, -20, 20]) { const r = rad(a); p.poly([[330, 150], [330 + 110 * Math.cos(r), 150 + 60 * Math.sin(r) + 30], [330 + 60 * Math.cos(r), 150 + 30 * Math.sin(r) + 40]], "#4f9a3c", 7); }
  });
  p.ell(300, 230, 270, 210, null, 12);
};
const ellArr = (cx: number, cy: number, rx: number, ry: number): P2[] => { const o: P2[] = []; for (let i = 0; i < 48; i++) { const a = (i / 48) * TWO; o.push([cx + rx * Math.cos(a), cy + ry * Math.sin(a)]); } return o; };
/** dinner plate pie on a 700 x 520 card (seen at an angle): zebra slice (stripes), buffalo slice (dark), rest grey-tan.
 *  buf = buffalo share 0..1, zeb = zebra share */
export const fxPlate = (p: Pen, zeb: number, buf: number) => {
  const cx = 350, cy = 270, rx = 300, ry = 190;
  p.ell(cx, cy + 22, rx + 10, ry + 8, "#c9c4bb", 12);
  p.ell(cx, cy, rx, ry, "#f6f3ec", 12);
  p.ell(cx, cy, rx * 0.78, ry * 0.78, "#ece7dc", 5);
  const R = 0.7;
  const wedge = (a0: number, a1: number): P2[] => {
    const o: P2[] = [[cx, cy]];
    for (let i = 0; i <= 30; i++) { const a = a0 + ((a1 - a0) * i) / 30; o.push([cx + rx * R * Math.cos(a), cy + ry * R * Math.sin(a)]); }
    return o;
  };
  let a = -Math.PI / 2;
  const zA = a + zeb * TWO;
  if (zeb > 0.001) {
    const w = wedge(a, zA);
    p.poly(w, ZW, 0);
    p.clip(w, () => { for (let i = -10; i < 20; i++) p.stroke([[cx - 260 + i * 34, cy - 220], [cx - 200 + i * 34, cy + 220]], 15, ZB); });
    p.poly(w, null, 8);
  }
  a = zA;
  const bA = a + buf * TWO;
  if (buf > 0.001) { const w = wedge(a, bA); p.poly(w, "#5a504d", 8); }
  if (bA < -Math.PI / 2 + TWO - 0.01) { const w = wedge(bA, -Math.PI / 2 + TWO); p.poly(w, "#cdb48a", 8); }
};
/** sweat drops + pant puffs on a 300 x 300 card */
export const fxPant = (p: Pen, t: number) => {
  for (let i = 0; i < 3; i++) {
    const u = (t + i / 3) % 1;
    p.ell(70 + i * 70, 200 - 120 * u, 26 * (1 - u) + 8, 20 * (1 - u) + 6, `rgba(255,255,255,${(0.85 * (1 - u)).toFixed(3)})`, 0);
  }
  p.poly([[230, 40], [244, 76], [230, 84], [216, 76]], "#bfe8ff", 5);
};
/** scuffle cloud (ants fighting) on a 400 x 300 card */
export const fxScuffle = (p: Pen, t: number) => {
  const c: P2 = [200, 160];
  for (let i = 0; i < 9; i++) {
    const a = rad(i * 40 + t * 90), r = 70 + 14 * Math.sin(t * 20 + i);
    p.ell(c[0] + r * Math.cos(a), c[1] + 0.7 * r * Math.sin(a), 52, 44, "#efe6d2", 8);
  }
  p.ell(c[0], c[1], 100, 76, "#efe6d2", 0);
  for (let i = 0; i < 4; i++) {
    const a = rad(i * 90 + t * 200);
    p.stroke([[c[0] + 60 * Math.cos(a), c[1] + 40 * Math.sin(a)], [c[0] + 120 * Math.cos(a), c[1] + 90 * Math.sin(a)]], 9, i % 2 ? "#3b2420" : "#c27a2e");
  }
  for (const [x, y] of [[130, 120], [270, 200]]) { const pts: P2[] = []; for (let k = 0; k < 10; k++) { const r = k % 2 ? 9 : 22, b = rad(k * 36 - 90 + t * 300); pts.push([x + r * Math.cos(b), y + r * Math.sin(b)]); } p.poly(pts, "#ffd84a", 5); }
};
/** small speed lines (for the run-away beats) on a 400 x 200 card */
export const fxSpeed = (p: Pen) => { for (let i = 0; i < 4; i++) p.stroke([[40 + i * 20, 40 + i * 40], [360, 40 + i * 40]], 10, "rgba(255,255,255,0.8)"); };
/** two little white "notes" (the whistle) on a 220 x 240 card */
export const fxWhistle = (p: Pen, k: number) => {
  const col = "#ffffff";
  p.ell(70, 190, 40, 30, col, 8, 0, 360, -20);
  p.stroke([[106, 182], [106, 40]], 13);
  p.stroke([[106, 182], [106, 40]], 6, col);
  if (k % 2) p.poly([[106, 40], [176, 70], [176, 106], [106, 76]], col, 8);
  else { p.ell(160, 160, 36, 27, col, 8, 0, 360, -20); p.stroke([[192, 152], [192, 24]], 12); p.poly([[106, 40], [192, 24], [192, 54], [106, 70]], col, 8); }
};
export { clamp };
