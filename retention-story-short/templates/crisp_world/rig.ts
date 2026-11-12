// A real 2D skeletal rig for the film's people (drawn live every frame, not pre-baked cards).
// Skeleton: root (pelvis) -> spine -> neck -> head;  neck -> shoulder -> elbow -> wrist -> hand;  pelvis -> hip -> knee -> ankle -> foot.
// Arms are forward kinematics (shoulder + elbow angles). Legs are two-bone IK to planted foot targets, so feet stick to the ground
// while the body bobs, crouches or leans. Costume is drawn on the bones (sleeves follow the elbows, the tunic skirt follows the knees).
// Design space 600 x 1000, ground at y = 975, same as the approved house-style cast.
import { G, Expr, OUT, LW, ink, cel, gloss, ell, pth, head, nose, d2r, Face } from "./kit";

export type V = { x: number; y: number };
export type Hand = "relax" | "fist" | "open" | "point" | "grip" | "wave";
/** sh: shoulder angle from straight down, + = outward (away from the body). el: elbow bend added to it (- = forearm swings inward). */
export type Arm = { sh: number; el: number; hand?: Hand; wr?: number; at?: [number, number] }; // at: IK wrist target relative to the pelvis (overrides sh/el)
export type RigPose = {
  x?: number; y?: number; lean?: number; sq?: number; tilt?: number; nod?: number; look?: number; face?: number;
  expr?: Expr; blink?: number; mouth?: number; shrug?: number; crouch?: number; air?: number; sit?: number; back?: boolean; // sit: 0 standing .. 1 seated facing the camera (thighs foreshortened)
  L?: Arm; R?: Arm; fL?: [number, number]; fR?: [number, number]; front?: boolean; sway?: number;
  propL?: string; propR?: string; propBoth?: string;
};
export type Dims = { thigh: number; shin: number; torso: number; shW: number; hipW: number; waist: number; up: number; fore: number; armW: number; legW: number; headW: number; headH: number; foot: number; hand: number; spread: number };
export const ADULT: Dims = { thigh: 124, shin: 122, torso: 318, shW: 112, hipW: 44, waist: 118, up: 118, fore: 108, armW: 54, legW: 62, headW: 134, headH: 138, foot: 58, hand: 31, spread: 40 };
export const BIG: Dims = { ...ADULT, shW: 124, waist: 140, armW: 60, legW: 70, torso: 322 };
export const SLIM: Dims = { ...ADULT, shW: 102, waist: 104, armW: 48, legW: 56, thigh: 130, shin: 128, torso: 312 };
export const KID: Dims = { thigh: 78, shin: 76, torso: 196, shW: 78, hipW: 30, waist: 82, up: 80, fore: 72, armW: 40, legW: 46, headW: 118, headH: 120, foot: 44, hand: 25, spread: 28 };

export type Ctx = {
  g: G; p: RigPose; d: Dims; root: V; neck: V; sh: [V, V]; el: [V, V]; wr: [V, V]; hip: [V, V]; knee: [V, V]; ank: [V, V];
  lean: number; face: number; P: (lx: number, ly: number) => V; t: number;
};
export type Costume = {
  face: Face; hair?: string; brow?: string;
  back?: (c: Ctx) => void;          // behind everything: cloak, back hair
  leg: (c: Ctx, s: number) => void; // one leg (s = 0 left, 1 right)
  body: (c: Ctx) => void;           // tunic / dress over the legs
  arm: (c: Ctx, s: number) => void; // one arm with sleeve + hand
  headBack?: (c: Ctx, hc: V) => void; // long hair behind the head (head space)
  headTop?: (c: Ctx, hc: V, ex: number) => void; // hair, hat (drawn in head space)
  props?: (c: Ctx) => void;         // held props, drawn just before the arms so hands close over them
  faceExtra?: (c: Ctx, hc: V, ex: number) => void; // beard, moustache (before mouth)
  over?: (c: Ctx) => void;          // things on top: brooch, raven on shoulder
  noNose?: boolean; mouthY?: number; // monkeys: a muzzle instead of a human nose, mouth higher on the face
};

const rot = (x: number, y: number, a: number): V => ({ x: x * Math.cos(a) - y * Math.sin(a), y: x * Math.sin(a) + y * Math.cos(a) });
const add = (a: V, b: V): V => ({ x: a.x + b.x, y: a.y + b.y });
const dirA = (a: number, s: number): V => ({ x: Math.sin(a) * s, y: Math.cos(a) });

/** two-bone IK: from hip h to ankle target f, bones a, b; knee bends toward kx (sign) */
export const ik2 = (h: V, f: V, a: number, b: number, kx: number): { k: V; f: V } => {
  let dx = f.x - h.x, dy = f.y - h.y; let d = Math.hypot(dx, dy); const mx = a + b - 0.5;
  if (d > mx) { dx *= mx / d; dy *= mx / d; d = mx; f = { x: h.x + dx, y: h.y + dy }; }
  const base = Math.atan2(dy, dx), cosA = (a * a + d * d - b * b) / (2 * a * d), A = Math.acos(Math.max(-1, Math.min(1, cosA)));
  const k1 = { x: h.x + Math.cos(base + A) * a, y: h.y + Math.sin(base + A) * a }, k2 = { x: h.x + Math.cos(base - A) * a, y: h.y + Math.sin(base - A) * a };
  return { k: (k1.x - k2.x) * kx >= 0 ? k1 : k2, f };
};

/** solve the skeleton for a pose */
export const solve = (g: G, p: RigPose, d: Dims, t = 0): Ctx => {
  const sq = p.sq ?? 1, crouch = p.crouch ?? 0, air = p.air ?? 0;
  const legL = d.thigh + d.shin - 3, ankY = 975 - 30;
  const sit = p.sit ?? 0, sitY = ankY - d.shin - d.thigh * 0.3 - 4;
  const root: V = { x: 300 + (p.x ?? 0), y: (ankY - legL) * (1 - sit) + sitY * sit + crouch * 70 + (p.y ?? 0) - air };
  const lean = d2r(p.lean ?? 0);
  const face = p.face ?? (Math.abs(p.look ?? 0) > 0.25 ? Math.sign(p.look!) : 0);
  const P = (lx: number, ly: number) => add(root, rot(lx, ly, lean));
  const neck = P(0, -d.torso * sq);
  const shr = p.shrug ?? 0;
  const sh: [V, V] = [P(-d.shW / Math.sqrt(sq), -d.torso * sq + 30 - shr), P(d.shW / Math.sqrt(sq), -d.torso * sq + 30 - shr)];
  const el: [V, V] = [{ x: 0, y: 0 }, { x: 0, y: 0 }], wr: [V, V] = [{ x: 0, y: 0 }, { x: 0, y: 0 }];
  ([p.L, p.R] as (Arm | undefined)[]).forEach((a, i) => {
    const s = i ? 1 : -1, A = a ?? { sh: 8, el: -6 };
    if (A.at) { const r = ik2(sh[i], add(root, { x: A.at[0], y: A.at[1] }), d.up, d.fore, s); el[i] = r.k; wr[i] = r.f; return; }
    const u = d2r(A.sh), v = d2r(A.sh + A.el);
    el[i] = add(sh[i], { x: dirA(u, s).x * d.up, y: dirA(u, s).y * d.up });
    wr[i] = add(el[i], { x: dirA(v, s).x * d.fore, y: dirA(v, s).y * d.fore });
  });
  const hip: [V, V] = [P(-d.hipW, 4), P(d.hipW, 4)];
  const knee: [V, V] = [{ x: 0, y: 0 }, { x: 0, y: 0 }], ank: [V, V] = [{ x: 0, y: 0 }, { x: 0, y: 0 }];
  ([p.fL, p.fR] as ([number, number] | undefined)[]).forEach((f, i) => {
    const s = i ? 1 : -1, F = f ?? [0, 0];
    const tgt: V = { x: 300 + (p.x ?? 0) + s * d.spread + F[0] + crouch * s * 30, y: ankY - F[1] - air };
    const kx = face !== 0 ? face : s;
    const r = ik2(hip[i], tgt, d.thigh, d.shin, kx); knee[i] = r.k; ank[i] = r.f;
    if (sit > 0) { const sk = { x: hip[i].x + s * 18, y: hip[i].y + d.thigh * 0.3 }, sa = { x: sk.x + s * 4, y: sk.y + d.shin }; knee[i] = { x: knee[i].x + (sk.x - knee[i].x) * sit, y: knee[i].y + (sk.y - knee[i].y) * sit }; ank[i] = { x: ank[i].x + (sa.x - ank[i].x) * sit, y: ank[i].y + (sa.y - ank[i].y) * sit }; }
  });
  return { g, p, d, root, neck, sh, el, wr, hip, knee, ank, lean, face, P, t };
};

/* ---------------- limb drawing ---------------- */
/** a smooth limb tube through joints: dark outline pass, colour pass, soft shade + highlight strokes that stay inside the tube */
export const tube = (g: G, pts: V[], w: number, col: string, shade?: string, w2?: number) => {
  const path = () => { g.beginPath(); g.moveTo(pts[0].x, pts[0].y); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i].x, pts[i].y); };
  g.lineCap = "round"; g.lineJoin = "round";
  if (w2 && pts.length === 3) {
    // tapered: two segments, outlines first so the joint has no seam
    g.strokeStyle = OUT; g.lineWidth = w + LW * 2; g.beginPath(); g.moveTo(pts[0].x, pts[0].y); g.lineTo(pts[1].x, pts[1].y); g.stroke();
    g.lineWidth = w2 + LW * 2; g.beginPath(); g.moveTo(pts[1].x, pts[1].y); g.lineTo(pts[2].x, pts[2].y); g.stroke();
    g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(pts[0].x, pts[0].y); g.lineTo(pts[1].x, pts[1].y); g.stroke();
    g.lineWidth = w2; g.beginPath(); g.moveTo(pts[1].x, pts[1].y); g.lineTo(pts[2].x, pts[2].y); g.stroke();
    g.fillStyle = col; g.beginPath(); g.arc(pts[1].x, pts[1].y, Math.min(w, w2) / 2, 0, 7); g.fill();
  } else { g.strokeStyle = OUT; g.lineWidth = w + LW * 2; path(); g.stroke(); g.strokeStyle = col; g.lineWidth = w; path(); g.stroke(); }
  const wm = Math.min(w, w2 ?? w);
  if (shade) { g.save(); g.translate(wm * 0.2, 0); g.strokeStyle = shade; g.globalAlpha = 0.55; g.lineWidth = wm * 0.5; path(); g.stroke(); g.restore(); }
  g.save(); g.translate(-wm * 0.2, -2); g.strokeStyle = "rgba(255,255,255,0.22)"; g.lineWidth = wm * 0.22; path(); g.stroke(); g.restore();
};
const lerpV = (a: V, b: V, k: number): V => ({ x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k });
export const along = lerpV;

/** a hand at wrist w, pointing along angle ang (radians, screen), side s (-1 left, 1 right) */
export const drawHand = (g: G, w: V, ang: number, s: number, kind: Hand, skin: string, r: number) => {
  g.save(); g.translate(w.x, w.y); g.rotate(ang); // local +y = along the forearm, away from the elbow
  const th = s; // thumb toward the body midline when relaxed... mirrored per side
  if (kind === "open" || kind === "wave") {
    for (const [fx, fl] of [[-0.55, 1.15], [-0.18, 1.32], [0.2, 1.3], [0.55, 1.1]] as const) ink(g, ell(fx * r, r * 0.9 + fl * r * 0.55, r * 0.24, r * 0.5), skin, 8);
    ink(g, ell(-th * r * 0.95, r * 0.55, r * 0.26, r * 0.48, th * 0.8), skin, 8);
    ink(g, ell(0, r * 0.8, r * 0.85, r * 0.78), skin, 9);
  } else if (kind === "point") {
    ink(g, pth(`M${-r * 0.2} ${r * 0.9} L${-r * 0.2} ${r * 2.5} Q${0} ${r * 2.75} ${r * 0.2} ${r * 2.5} L${r * 0.2} ${r * 0.9}Z`), skin, 8);
    ink(g, ell(0, r * 0.9, r, r * 0.92), skin, 9);
    ink(g, ell(-th * r * 0.7, r * 0.7, r * 0.28, r * 0.42, th * 0.6), skin, 7);
  } else if (kind === "grip") {
    ink(g, ell(0, r * 0.9, r, r * 0.95), skin, 9); g.strokeStyle = OUT; g.lineWidth = 5; for (const k of [-0.35, 0, 0.35]) { g.beginPath(); g.moveTo(-r * 0.75, r * (0.9 + k)); g.lineTo(-r * 0.25, r * (0.9 + k)); g.stroke(); }
  } else {
    ink(g, ell(0, r * 0.9, r, r * 0.95), skin, 9);
    if (kind === "fist") { g.strokeStyle = OUT; g.lineWidth = 5; for (const k of [-0.3, 0.1]) { g.beginPath(); g.moveTo(-r * 0.5, r * (1.1 + k)); g.quadraticCurveTo(0, r * (1.25 + k), r * 0.5, r * (1.1 + k)); g.stroke(); } }
    ink(g, ell(-th * r * 0.78, r * 0.62, r * 0.27, r * 0.42, th * 0.5), skin, 7);
  }
  g.restore();
};
/** where a held prop sits: hand centre and the forearm direction */
export const handFrame = (c: Ctx, i: number) => { const e = c.el[i], w = c.wr[i]; const ang = Math.atan2(w.y - e.y, w.x - e.x) - Math.PI / 2; const hc = add(w, rot(0, c.d.hand * 0.9, ang)); return { hc, ang }; };

/** standard sleeved arm: sleeve over shoulder->elbow->wrist, cuff band, hand */
export const sleeveArm = (c: Ctx, i: number, sleeve: string, shade: string, cuff: string, skin: string, bare = 0) => {
  const { g, d } = c, s = i ? 1 : -1, a = (i ? c.p.R : c.p.L) ?? { sh: 8, el: -6, hand: "relax" as Hand };
  const S = c.sh[i], E = c.el[i], W = c.wr[i];
  if (bare > 0) { tube(g, [S, E, W], d.armW, skin, undefined, d.armW * 0.9); const sE = lerpV(S, E, bare); tube(g, [S, sE], d.armW + 14, sleeve, shade); }
  else tube(g, [S, E, W], d.armW, sleeve, shade, d.armW * 0.92);
  const ang = Math.atan2(W.y - E.y, W.x - E.x) - Math.PI / 2;
  if (!bare) { const c0 = lerpV(E, W, 0.84), c1 = lerpV(E, W, 1.02); g.lineCap = "butt"; g.strokeStyle = OUT; g.lineWidth = d.armW * 0.92 + LW * 2; g.beginPath(); g.moveTo(c0.x, c0.y); g.lineTo(c1.x, c1.y); g.stroke(); g.strokeStyle = cuff; g.lineWidth = d.armW * 0.92; g.stroke(); }
  drawHand(g, W, ang + d2r(a.wr ?? 0), s, a.hand ?? "relax", skin, d.hand);
};

/** trousered leg with Viking leg-wraps on the shin and a soft turnshoe */
export const wrapLeg = (c: Ctx, i: number, trou: string, trouD: string, wrap: string, wrapLine: string, shoe: string) => {
  const { g, d } = c, H = c.hip[i], K = c.knee[i], A = c.ank[i];
  tube(g, [H, K, A], d.legW, trou, trouD, d.legW * 0.86);
  // wraps: a band over the lower shin with diagonal bindings
  const w0 = lerpV(K, A, 0.18), w1 = lerpV(K, A, 1.0); const wl = d.legW * 0.86;
  g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = wl + LW * 2; g.beginPath(); g.moveTo(w0.x, w0.y); g.lineTo(w1.x, w1.y); g.stroke();
  g.strokeStyle = wrap; g.lineWidth = wl; g.stroke();
  const ang = Math.atan2(A.y - K.y, A.x - K.x); g.save(); g.strokeStyle = wrapLine; g.lineWidth = 4;
  for (let k = 0.22; k < 0.98; k += 0.13) { const m = lerpV(K, A, k); g.save(); g.translate(m.x, m.y); g.rotate(ang); g.beginPath(); g.moveTo(-wl * 0.12, -wl * 0.5); g.lineTo(wl * 0.12, wl * 0.5); g.stroke(); g.restore(); }
  g.restore();
  footShoe(c, i, shoe);
};
/** a turnshoe at the ankle, toe toward the facing direction (or outward when facing front), tilting when lifted */
export const footShoe = (c: Ctx, i: number, col: string) => {
  const { g, d } = c, A = c.ank[i], s = i ? 1 : -1, dir = c.face !== 0 ? c.face : s * 0.35;
  const f = (i ? c.p.fR : c.p.fL) ?? [0, 0]; const tilt = f[1] > 2 ? -Math.sign(dir || s) * Math.min(0.5, f[1] / 70) : 0;
  g.save(); g.translate(A.x, A.y); g.rotate(tilt); const L = d.foot, k = Math.abs(dir) < 0.5 ? 0.62 : 1, sx = Math.sign(dir || s);
  const p = pth(`M${-L * 0.55 * k * sx} ${-L * 0.25} Q${L * 0.2 * sx} ${-L * 0.42} ${L * 0.85 * k * sx} ${L * 0.1} Q${L * 1.05 * k * sx} ${L * 0.5} ${L * 0.6 * k * sx} ${L * 0.52} L${-L * 0.6 * k * sx} ${L * 0.52} Q${-L * 0.82 * k * sx} ${L * 0.12} ${-L * 0.55 * k * sx} ${-L * 0.25}Z`);
  ink(g, p, col, 10); gloss(g, p, L * 0.1 * sx, -L * 0.05, L * 0.3, L * 0.12, 0, 0.3); g.restore();
};

/* ---------------- whole figure ---------------- */
export const drawRig = (g: G, cos: Costume, p: RigPose, d: Dims, t = 0) => {
  const c = solve(g, p, d, t);
  cos.back?.(c);
  const front = p.front;
  if (!front) { cos.props?.(c); cos.arm(c, 0); cos.arm(c, 1); }
  cos.leg(c, 0); cos.leg(c, 1);
  cos.body(c);
  // head: rotate about the neck base with the spine lean + tilt
  const e = p.expr ?? "happy", look = p.look ?? 0, H = d.headH, cy = 230;
  g.save(); g.translate(c.neck.x, c.neck.y + (p.nod ?? 0)); g.rotate(c.lean * 0.6 + d2r(p.tilt ?? 0)); g.translate(-300, -(cy + H + 30));
  const hc = { x: 300, y: cy };
  cos.headBack?.(c, hc);
  const r = head(g, 300, cy, cos.face, e, p.back ? 0 : look, d.headW, H, p.blink ?? 0);
  if (p.back) { // seen from behind: the hair covers the face (cards are flat, so the back of a head is the same outline with no features)
    const bk = pth(`M${300 - d.headW - 4} ${cy + 30} C${300 - d.headW - 16} ${cy - H - 60} ${300 + d.headW + 16} ${cy - H - 60} ${300 + d.headW + 4} ${cy + 30} C${300 + d.headW} ${cy + H + 6} ${300 - d.headW} ${cy + H + 6} ${300 - d.headW - 4} ${cy + 30}Z`);
    ink(g, bk, cos.hair ?? "#2A2026", 11); cel(g, bk, "rgba(0,0,0,0.28)", 300 + d.headW, cy + 30, d.headW * 0.6, H * 1.1); gloss(g, bk, 300 - d.headW * 0.4, cy - H * 0.5, d.headW * 0.36, 12, -0.3, 0.2);
  } else {
    cos.faceExtra?.(c, hc, r.ex);
    if (!cos.noNose) nose(g, r.ex + look * 8, cy + 22, cos.face.skin, 1.12);
    mouthRig(g, r.ex, cy + (cos.mouthY ?? 86), e, p.mouth ?? 0);
  }
  cos.headTop?.(c, hc, p.back ? 300 : r.ex);
  g.restore();
  if (front) { cos.props?.(c); cos.arm(c, 0); cos.arm(c, 1); }
  cos.over?.(c);
  return c;
};

/** mouth with continuous openness for lip flaps (0 closed = expression mouth, 1 = wide) */
export const mouthRig = (g: G, x: number, y: number, e: Expr, open: number) => {
  g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 11;
  const big = e === "laugh" || e === "shout" || e === "thrilled";
  const o = big ? Math.max(open, 0.85) : open;
  if (o > 0.08 || e === "surprised" || e === "shocked") {
    const oo = e === "surprised" || e === "shocked" ? Math.max(o, 0.6) : o;
    const smile = e === "happy" || e === "laugh" || e === "thrilled" || e === "smug" ? 1 : e === "worried" || e === "sad" ? -1 : 0;
    const wdt = e === "surprised" || e === "shocked" ? 26 + oo * 8 : 34 + oo * 18, hgt = 10 + oo * 50;
    const p = pth(`M${x - wdt} ${y - smile * 6} Q${x} ${y + 6 - smile * 4} ${x + wdt} ${y - smile * 6} Q${x + wdt * 0.8} ${y + hgt} ${x} ${y + hgt} Q${x - wdt * 0.8} ${y + hgt} ${x - wdt} ${y - smile * 6}Z`);
    ink(g, p, "#7a1426", 10); g.save(); g.clip(p); g.fillStyle = "#f4f0ea"; g.fillRect(x - wdt, y - 12, wdt * 2, 6 + oo * 12); g.fillStyle = "#e8506a"; g.beginPath(); g.ellipse(x, y + hgt, wdt * 0.6, hgt * 0.38, 0, 0, 7); g.fill(); g.restore();
    return;
  }
  if (e === "fierce") { const p = pth(`M${x - 50} ${y + 2} Q${x} ${y + 14} ${x + 50} ${y + 2} L${x + 44} ${y + 34} Q${x} ${y + 44} ${x - 44} ${y + 34}Z`); ink(g, p, "#f4f0ea", 9); return; }
  g.beginPath();
  if (e === "worried" || e === "sad" || e === "grumpy") { g.moveTo(x - 36, y + 20); g.quadraticCurveTo(x, y - 8, x + 36, y + 20); }
  else if (e === "smug") { g.moveTo(x - 34, y + 8); g.quadraticCurveTo(x + 10, y + 26, x + 42, y - 8); }
  else if (e === "neutral") { g.moveTo(x - 30, y + 8); g.lineTo(x + 30, y + 8); }
  else if (e === "dizzy") { g.moveTo(x - 38, y + 12); g.quadraticCurveTo(x - 18, y - 2, x, y + 12); g.quadraticCurveTo(x + 18, y + 26, x + 38, y + 12); }
  else { g.moveTo(x - 40, y); g.quadraticCurveTo(x, y + 34, x + 40, y); }
  g.stroke();
};

/* ---------------- pose blending + motion clips ---------------- */
const isNum = (v: unknown): v is number => typeof v === "number";
export const mix = (a: RigPose, b: RigPose, k: number): RigPose => {
  const o: RigPose = { ...(k < 0.5 ? a : b) };
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]) as Set<keyof RigPose>;
  const def: Partial<Record<keyof RigPose, number>> = { sq: 1 };
  for (const key of keys) {
    const va = a[key], vb = b[key];
    if (isNum(va) || isNum(vb)) { const x = isNum(va) ? va : def[key] ?? 0, y = isNum(vb) ? vb : def[key] ?? 0; (o as Record<string, unknown>)[key] = x + (y - x) * k; }
    else if (key === "L" || key === "R") { const A = (va as Arm) ?? { sh: 8, el: -6 }, B = (vb as Arm) ?? { sh: 8, el: -6 }; o[key] = { sh: A.sh + (B.sh - A.sh) * k, el: A.el + (B.el - A.el) * k, wr: (A.wr ?? 0) + ((B.wr ?? 0) - (A.wr ?? 0)) * k, hand: k < 0.5 ? A.hand : B.hand, at: A.at && B.at ? [A.at[0] + (B.at[0] - A.at[0]) * k, A.at[1] + (B.at[1] - A.at[1]) * k] : k < 0.5 ? A.at : B.at }; }
    else if (key === "fL" || key === "fR") { const A = (va as [number, number]) ?? [0, 0], B = (vb as [number, number]) ?? [0, 0]; o[key] = [A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k]; }
  }
  return o;
};
export const ease = (k: number) => { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); };
const hash = (n: number) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
/** blink: closes for 3 frames every 2.6-4.2 s, per-actor phase */
export const blinkAt = (f: number, seed = 0) => { const period = 78 + Math.floor(hash(seed) * 48), ph = (f + Math.floor(hash(seed + 3) * period)) % period; return ph < 3 ? 1 : 0; };
/** a talking mouth: syllable-rate flaps with variety (0 when not speaking) */
export const talkAt = (f: number, seed = 0) => { const a = Math.sin(f * 1.9 + seed) * 0.5 + 0.5, b = Math.sin(f * 0.83 + seed * 2) * 0.5 + 0.5; return 0.15 + 0.75 * a * (0.4 + 0.6 * b); };
/** idle: breathing, weight shift, small head drift, arms hanging */
export const idle = (f: number, seed = 0): RigPose => {
  const t = f / 30 + hash(seed) * 10;
  return { sq: 1 + Math.sin(t * 2.1) * 0.012, lean: Math.sin(t * 0.7) * 1.6, tilt: Math.sin(t * 0.9 + 1) * 2.5, x: Math.sin(t * 0.7) * 3,
    L: { sh: 9 + Math.sin(t * 2.1) * 1.5, el: -8, hand: "relax" }, R: { sh: 9 + Math.sin(t * 2.1 + 0.4) * 1.5, el: -8, hand: "relax" }, blink: blinkAt(f, seed) };
};
/** walk cycle in place (the card itself glides through the world); stride matched to speed so feet do not slide.
 *  speed in design px per second; face = direction of travel (-1 / 1) */
export const walk = (f: number, speed: number, face: number, seed = 0, period = 26): RigPose => {
  const ph = ((f + hash(seed) * period) / period) * Math.PI * 2, A = Math.min(70, (speed * period) / 30 / 4);
  const fx = (q: number) => -face * A * Math.cos(q), lift = (q: number) => Math.max(0, Math.sin(q)) * 34;
  return { face, look: face * 0.6, lean: face * 4, y: -Math.abs(Math.sin(ph)) * 9 + 4, sq: 1 + Math.abs(Math.cos(ph)) * 0.015,
    fL: [fx(ph), lift(ph)], fR: [fx(ph + Math.PI), lift(ph + Math.PI)],
    L: { sh: 10 + Math.cos(ph) * 16 * face * -1, el: -14, hand: "relax" }, R: { sh: 10 + Math.cos(ph) * 16 * face, el: -14, hand: "relax" }, blink: blinkAt(f, seed) };
};
/** layer a gesture over a base motion: upper body from g, legs/root from base */
export const over = (base: RigPose, gst: RigPose, k = 1): RigPose => {
  const up: RigPose = { ...base, ...gst, x: (base.x ?? 0) + (gst.x ?? 0), y: (base.y ?? 0) + (gst.y ?? 0), fL: base.fL, fR: base.fR, face: base.face ?? gst.face, crouch: gst.crouch ?? base.crouch };
  return k >= 1 ? up : mix(base, up, k);
};
/** named gestures (upper-body targets) */
export const GEST: Record<string, RigPose> = {
  present: { L: { sh: 62, el: 20, hand: "open", wr: -20 }, R: { sh: 62, el: 20, hand: "open", wr: 20 }, expr: "happy", lean: 0, shrug: 4 },
  pointR: { R: { sh: 92, el: 4, hand: "point" }, L: { sh: 12, el: -30, hand: "fist" }, look: 0.8, face: 1, lean: 4 },
  pointL: { L: { sh: 92, el: 4, hand: "point" }, R: { sh: 12, el: -30, hand: "fist" }, look: -0.8, face: -1, lean: -4 },
  pointUp: { R: { sh: 160, el: 4, hand: "point" }, L: { sh: 14, el: -20 }, tilt: -6 },
  cheer: { L: { sh: 128, el: 22, hand: "fist" }, R: { sh: 128, el: 22, hand: "fist" }, expr: "thrilled", y: -6, sq: 1.03 },
  shrug: { L: { sh: 16, el: 74, hand: "open", wr: 0 }, R: { sh: 16, el: 74, hand: "open", wr: 0 }, shrug: 22, tilt: 8, expr: "smug" },
  hips: { L: { sh: 32, el: -62, hand: "fist" }, R: { sh: 32, el: -62, hand: "fist" }, lean: -2, expr: "smug" },
  hug: { L: { sh: 30, el: -128, hand: "fist" }, R: { sh: 30, el: -128, hand: "fist" }, front: true, shrug: 18, expr: "worried", sq: 0.97 },
  wave: { R: { sh: 140, el: 30, hand: "wave" }, L: { sh: 10, el: -10 }, expr: "happy" },
  grip: { L: { sh: 0, el: 0, hand: "grip", at: [70, -190] }, R: { sh: 0, el: 0, hand: "grip", at: [92, -100] }, front: true },
  plant: { R: { sh: 0, el: 0, hand: "grip", at: [310, -220] }, L: { sh: 120, el: 30, hand: "fist" }, crouch: 0.3, lean: 6, look: 0.5, face: 1, expr: "thrilled", propR: "sign" },
  laugh: { L: { sh: 40, el: -110, hand: "fist" }, R: { sh: 40, el: -110, hand: "fist" }, expr: "laugh", lean: -6, tilt: -10 },
  think: { R: { sh: 30, el: -150, hand: "fist" }, L: { sh: 30, el: -110, hand: "relax" }, front: true, expr: "neutral", tilt: 8 },
};
