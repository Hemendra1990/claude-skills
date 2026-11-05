// Farm cast of "Please Do Not Clap": ToonStudio-look vector puppets (same kit and construction as the skill library).
//  goatFront(): 800 x 900 card, soles y = 860, centre x = 400. Head-on, so a stiff goat tips over SIDEWAYS in the card
//    plane like a plank, its bug eyes still open: stiff 0..1 straightens and splays the legs, ripped 0..1 adds the gym.
//  goatSide(): 1000 x 800 card, soles y = 760, facing LEFT: stand / walk / run / graze / stiff.
//  zebu(): the sacred cow, 1200 x 900 card, soles y = 860, facing LEFT. dog(): 600 x 500 card, soles y = 470, facing LEFT.
import { Pen } from "./toon";
import { P2, G, TWO, OUT, tube, ell, cel, flat, line, dot, eye, brow, mouth, blush, setLid, smoothPts, MouthK } from "./creatures";

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const COATS = [
  { base: "#F4EDE0", shade: "#D5C8B4", light: "#FFFFFF", patch: "#2E2A2C", patchS: "#1E1B1D", horn: "#CDB893", hornS: "#A68F6C", hoof: "#3B302B", nose: "#E2A7A0", beard: "#D9CDBA" },
  { base: "#8A5A3A", shade: "#6D452B", light: "#A6764F", patch: "#F4EDE0", patchS: "#D5C8B4", horn: "#D4C09C", hornS: "#AC9672", hoof: "#2E2522", nose: "#3B2A26", beard: "#5A3A26" },
  { base: "#3C3739", shade: "#2A2628", light: "#5A5356", patch: "#F4EDE0", patchS: "#D5C8B4", horn: "#D4C09C", hornS: "#AC9672", hoof: "#1F1A1A", nose: "#6D5A5C", beard: "#262224" },
  { base: "#D9B98A", shade: "#BC9A6C", light: "#ECD3AC", patch: "#F4EDE0", patchS: "#D5C8B4", horn: "#C9B48E", hornS: "#A28C69", hoof: "#3B302B", nose: "#C58D84", beard: "#BFA278" },
];
export type GoatFrontOpts = {
  coat?: number; stiff?: number; expr?: string; blink?: number; look?: number; mouth?: MouthK | "chew"; chew?: number; ripped?: number;
  old?: number; sweat?: number; ear?: number; quiver?: number; lean?: number;
};
const hoofLeg = (g: G, c: typeof COATS[0], hip: P2, foot: P2, w: number, col: string, shade: string, sock?: string) => {
  const dx = foot[0] - hip[0], dy = foot[1] - hip[1], l = Math.hypot(dx, dy) || 1, ux = dx / l, uy = dy / l;
  const knee: P2 = [hip[0] + dx * 0.5, hip[1] + dy * 0.5];
  cel(g, tube([hip, knee, [foot[0] - ux * 26, foot[1] - uy * 26]], [w * 1.2, w * 0.86, w * 0.74], true, false), col, shade, { off: [7, 2] });
  if (sock) { cel(g, tube([[foot[0] - ux * 94, foot[1] - uy * 94], [foot[0] - ux * 26, foot[1] - uy * 26]], [w * 0.8, w * 0.74], false, false), sock, c.shade, { off: [5, 0] }); }
  const f = new Path2D(`M ${foot[0] - w * 0.46} ${foot[1] - 34} L ${foot[0] + w * 0.46} ${foot[1] - 34} C ${foot[0] + w * 0.62} ${foot[1] - 14} ${foot[0] + w * 0.62} ${foot[1] + 2} ${foot[0] + w * 0.56} ${foot[1] + 2} L ${foot[0] - w * 0.56} ${foot[1] + 2} C ${foot[0] - w * 0.62} ${foot[1] + 2} ${foot[0] - w * 0.62} ${foot[1] - 14} ${foot[0] - w * 0.46} ${foot[1] - 34} Z`);
  flat(g, f, c.hoof, 6);
  line(g, [[foot[0], foot[1] - 28], [foot[0], foot[1] + 1]], 4, "rgba(255,240,220,0.3)");
};
/** the head, centred on (0, 0): wide bug-eyed forehead, narrow muzzle, wavy horizontal ears, curved horns, beard */
const headFront = (g: G, c: typeof COATS[0], o: GoatFrontOpts, coatI: number) => {
  const expr = o.expr ?? (o.stiff ? "shock" : "neutral"), blink = o.blink ?? 0, look = o.look ?? 0;
  // horns (behind the head): curve up and out
  for (const s of [-1, 1] as const) {
    const pts: P2[] = [[s * 44, -108], [s * 76, -176], [s * 128, -214], [s * 186, -206]];
    cel(g, tube(smoothPts(pts, 6), Array.from({ length: 19 }, (_, i) => lerp(34, 9, i / 18)), true, true), c.horn, c.hornS, { off: [5, 7] });
    for (const k of [0.25, 0.42, 0.6]) { const i = Math.floor(k * 3); const a = pts[i], b = pts[i + 1], t = k * 3 - i, x = lerp(a[0], b[0], t), y = lerp(a[1], b[1], t); line(g, [[x - 12, y - 8], [x + 12, y + 8]], 4, "rgba(58,36,22,0.4)"); }
  }
  // ears: long, horizontal, a ripple half-way down (breed trait)
  const ear = o.ear ?? 0;
  for (const s of [-1, 1] as const) {
    const y0 = -44, droop = o.stiff ? -12 : 14 + ear * 20;
    const e = new Path2D(`M ${s * 118} ${y0 - 18} C ${s * 170} ${y0 - 36} ${s * 210} ${y0 - 8 + droop} ${s * 244} ${y0 + 2 + droop} C ${s * 256} ${y0 + 14 + droop} ${s * 240} ${y0 + 30 + droop} ${s * 218} ${y0 + 26 + droop} C ${s * 190} ${y0 + 40 + droop} ${s * 150} ${y0 + 22} ${s * 116} ${y0 + 22} Z`);
    cel(g, e, c.base, c.shade, { off: [4, 8] });
    flat(g, ell(s * 176, y0 + 8 + droop * 0.6, 36, 9, s * 0.2), "#E7B3AC", 0);
  }
  // head shape
  const hp = new Path2D("M -128 -92 C -142 -30 -128 26 -96 74 C -86 118 -76 150 -52 166 C -24 180 24 180 52 166 C 76 150 86 118 96 74 C 128 26 142 -30 128 -92 C 94 -146 -94 -146 -128 -92 Z");
  cel(g, hp, c.base, c.shade, { off: [12, 12], light: c.light, loff: [6, 8] });
  // patches
  g.save(); g.clip(hp);
  if (coatI === 0) { flat(g, ell(70, -44, 74, 88, 0.3), c.patch, 0); flat(g, ell(-90, 100, 30, 44, 0.2), c.patch, 0); }
  if (coatI === 1 || coatI === 2) flat(g, new Path2D("M -26 -150 C -14 -60 -34 40 -46 170 L 46 170 C 34 40 14 -60 26 -150 Z"), c.patch, 0);
  if (coatI === 3) flat(g, ell(-64, -70, 70, 56, -0.3), c.patch, 0);
  g.restore();
  g.lineWidth = 7.5; g.strokeStyle = OUT; g.stroke(hp);
  // hair tuft between the horns
  flat(g, new Path2D("M -40 -118 C -34 -158 -14 -150 -8 -170 C 6 -148 24 -160 36 -116 C 12 -108 -14 -108 -40 -118 Z"), c.beard, 5);
  // muzzle pad + nostrils + mouth
  const mz = ell(0, 122, 74, 54);
  flat(g, mz, coatI === 1 || coatI === 2 ? c.patch : c.light, 0);
  for (const s of [-1, 1]) { const n = ell(s * 22, 104, 11, 8, s * 0.5); flat(g, n, c.nose === "#3B2A26" ? c.nose : "#6B4A46", 0); }
  line(g, [[0, 112], [0, 132]], 5);
  const m = o.mouth ?? (expr === "shock" ? "line" : "smile");
  if (m === "chew") { const ph = Math.sin((o.chew ?? 0) * TWO), x = ph * 18; line(g, [[-42 + x, 140], [x, 150 + Math.abs(ph) * 5], [42 + x, 140]], 6.5); }
  else mouth(g, 0, 142, m === "O" || m === "open" ? 38 : 44, m as MouthK);
  // eyes: huge, high and slightly bulging (breed trait)
  const es = expr === "shock" ? 60 : 54, ex = 76, ey = -36;
  for (const s of [-1, 1] as const) {
    const pat = coatI === 0 && s > 0; // the black eye patch of the white goat stays in every expression
    setLid(g, pat ? c.patch : c.base);
    if (expr === "shock" || expr === "alert") flat(g, ell(s * ex, ey, es * 1.24, es * 1.46), pat ? c.patch : c.shade, 0);
    eye(g, s * ex, ey, es, expr, blink, look, s > 0 ? -1 : 1);
    brow(g, s * ex, ey - 4, es * 0.86, expr, s > 0 ? -1 : 1);
  }
  blush(g, -106, 34, 22); blush(g, 106, 34, 22);
  // beard
  const bl = 66 + (o.old ?? 0) * 60;
  const old = (o.old ?? 0) > 0;
  flat(g, new Path2D(`M -30 164 C -24 ${176 + bl * 0.6} -12 ${176 + bl} 2 ${176 + bl + 8} C 12 ${176 + bl} 26 ${176 + bl * 0.6} 30 164 C 14 176 -14 176 -30 164 Z`), old ? "#E8E4DA" : c.beard, 6.5);
};
export const goatFront = (p: Pen, o: GoatFrontOpts = {}) => {
  const g = p.g, ci = o.coat ?? 0, c = COATS[ci], k = o.stiff ?? 0, rp = o.ripped ?? 0, qv = o.quiver ?? 0, wid = 1 + rp * 0.34;
  g.save();
  g.lineJoin = "round"; g.lineCap = "round";
  // far (hind) legs, then body, then near legs
  const spreadH = lerp(112, 160, k) * wid, spreadF = lerp(78, 112, k) * wid;
  const hipY = 500;
  for (const s of [-1, 1] as const) hoofLeg(g, c, [400 + s * 92 * wid, hipY], [400 + s * spreadH + (s * qv * 4), 842], 54 + rp * 16, c.shade, c.base === "#F4EDE0" ? "#B9AB96" : c.shade);
  // body: seen head-on the barrel is a wide round mass behind the chest
  const bw = 196 * wid, body = ell(400, 462, bw, 150);
  cel(g, body, c.base, c.shade, { off: [20, 22], light: c.light, loff: [10, 12] });
  if (ci === 0) { g.save(); g.clip(body); flat(g, ell(400 - 150, 430, 96, 104), c.patch, 0); g.restore(); g.lineWidth = 7.5; g.strokeStyle = OUT; g.stroke(body); }
  if (rp > 0) { // shoulders and pecs
    for (const s of [-1, 1] as const) {
      cel(g, ell(400 + s * 196 * wid * 0.93, 430, 84 + rp * 14, 92 + rp * 18), c.base, c.shade, { off: [11, 12], light: c.light, loff: [6, 7] });
      cel(g, new Path2D(`M 400 ${410} C ${400 + s * 40} 386 ${400 + s * 130} 386 ${400 + s * 158} 424 C ${400 + s * 164} 490 ${400 + s * 100} 530 ${400 + s * 12} 520 C 402 490 400 450 400 410 Z`), c.base, c.shade, { off: [8, 12], light: c.light, loff: [5, 7], ol: 6.5 });
    }
    for (let i = 0; i < 2; i++) for (const s of [-1, 1] as const) flat(g, ell(400 + s * 30, 500 + i * 30, 25, 14), c.base, 5);
  }
  // front legs
  for (const s of [-1, 1] as const) hoofLeg(g, c, [400 + s * 74 * wid, 540], [400 + s * spreadF + (s * qv * 4), 860], 66 + rp * 26, c.base, c.shade, ci === 1 || ci === 3 ? c.patch : undefined);
  // neck + head
  cel(g, new Path2D(`M ${400 - 98 - rp * 40} 470 C ${400 - 92} 380 ${400 - 74} 340 ${400 - 72} 300 L ${400 + 72} 300 C ${400 + 74} 340 ${400 + 92} 380 ${400 + 98 + rp * 40} 470 C ${400 + 50} 500 ${400 - 50} 500 ${400 - 98 - rp * 40} 470 Z`), c.base, c.shade, { off: [10, 8], ol: 0 });
  g.save(); g.translate(400, 214 + qv * Math.sin(qv * 77)); headFront(g, c, o, ci); g.restore();
  if (o.sweat) for (const [x, y, s] of [[150, 170, 1], [640, 150, 0.8], [190, 90, 0.7]] as const) {
    const u = (o.sweat * (1 + s)) % 1, yy = y + u * 40;
    flat(g, new Path2D(`M ${x} ${yy - 26 * s} C ${x + 18 * s} ${yy} ${x + 16 * s} ${yy + 18 * s} ${x} ${yy + 18 * s} C ${x - 16 * s} ${yy + 18 * s} ${x - 18 * s} ${yy} ${x} ${yy - 26 * s} Z`), "#BFE6F5", 5);
  }
  g.restore();
};

// ---------------- side view ----------------
export type GoatSideOpts = { coat?: number; mode?: "stand" | "walk" | "run" | "graze" | "stiff"; walk?: number; expr?: string; blink?: number; look?: number; chew?: number; old?: number; tail?: number };
export const goatSide = (p: Pen, o: GoatSideOpts = {}) => {
  const g = p.g, ci = o.coat ?? 0, c = COATS[ci], mode = o.mode ?? "stand", ph = (o.walk ?? 0) * TWO;
  const amp = mode === "walk" ? 46 : mode === "run" ? 92 : 0, bob = mode === "walk" ? Math.abs(Math.sin(ph)) * 6 : mode === "run" ? Math.abs(Math.sin(ph)) * 22 : 0;
  g.save(); g.lineJoin = "round"; g.lineCap = "round"; g.translate(0, -bob);
  const stiff = mode === "stiff";
  const legAt = (hx: number, sh: number, lift: number, far: boolean) => {
    const dx = stiff ? (hx < 500 ? -44 : 44) : Math.sin(ph + sh) * amp, up = stiff ? 0 : Math.max(0, Math.cos(ph + sh)) * lift;
    hoofLeg(g, c, [hx, 470], [hx + dx, 760 + bob - up], far ? 42 : 50, far ? c.shade : c.base, c.shade);
  };
  legAt(330, Math.PI, 60, true); legAt(710, 0, 60, true);
  // tail
  const t = o.tail ?? 0;
  cel(g, tube(smoothPts([[780, 346], [832, 300 + t * 20], [850, 258 + t * 26]], 6), [30, 24, 10], true, true), c.base, c.shade, { off: [4, 5], ol: 6.5 });
  // barrel
  const b = new Path2D("M 300 350 C 420 310 640 300 770 340 C 820 380 820 500 760 530 C 620 570 420 570 310 530 C 250 490 250 400 300 350 Z");
  cel(g, b, c.base, c.shade, { off: [14, 20], light: c.light, loff: [8, 10] });
  g.save(); g.clip(b);
  if (ci === 0) { flat(g, ell(610, 380, 120, 100, 0.2), c.patch, 0); flat(g, ell(420, 520, 70, 50), c.patch, 0); }
  if (ci === 1 || ci === 3) flat(g, new Path2D("M 480 300 C 500 420 480 500 520 580 L 300 580 C 330 480 340 400 380 300 Z"), c.patch, 0);
  if (ci === 2) flat(g, ell(740, 520, 90, 60), c.patch, 0);
  g.restore(); g.lineWidth = 7.5; g.strokeStyle = OUT; g.stroke(b);
  legAt(370, 0, 60, false); legAt(740, Math.PI, 60, false);
  // neck + head (head-local origin = top of the neck)
  const graze = mode === "graze", hx = graze ? 240 : mode === "run" ? 200 : 232, hy = graze ? 600 : mode === "run" ? 210 : 196;
  cel(g, tube(smoothPts([[350, 420], [(350 + hx) / 2 + 6, (420 + hy) / 2 - (graze ? -20 : 20)], [hx + 20, hy + 26]], 6), [150, 118, 98], true, true), c.base, c.shade, { off: [10, 12], ol: 0 });
  g.save(); g.translate(hx, hy); if (graze) g.rotate(-1.0);
  const expr = o.expr ?? (stiff ? "shock" : "neutral");
  // horn + far horn
  for (const dx of [28, 62]) cel(g, tube(smoothPts([[dx, -66], [dx + 34, -132], [dx + 92, -168], [dx + 150, -164]], 6), Array.from({ length: 19 }, (_, i) => lerp(32, 9, i / 18)), true, true), dx > 40 ? c.horn : c.hornS, c.hornS, { off: [5, 7] });
  // ear
  cel(g, new Path2D("M 66 -40 C 110 -56 160 -30 196 -8 C 206 8 190 24 170 20 C 136 34 96 18 62 8 Z"), c.base, c.shade, { off: [4, 8] });
  flat(g, ell(136, -4, 34, 8, 0.2), "#E7B3AC", 0);
  // skull + muzzle, profile facing left
  const h = new Path2D("M 90 -70 C 40 -92 -22 -72 -50 -22 C -82 16 -128 42 -146 70 C -158 96 -142 124 -112 128 C -70 136 -28 122 14 98 C 66 80 106 40 110 -14 C 112 -40 104 -58 90 -70 Z");
  cel(g, h, c.base, c.shade, { off: [12, 12], light: c.light, loff: [6, 8] });
  g.save(); g.clip(h); if (ci !== 0) flat(g, new Path2D("M -160 70 C -100 30 -60 -10 -30 -90 L -60 -100 L -180 40 Z"), c.patch, 0); else flat(g, ell(60, -18, 56, 72), c.patch, 0); g.restore();
  g.lineWidth = 7.5; g.strokeStyle = OUT; g.stroke(h);
  flat(g, ell(-124, 78, 12, 9, 0.5), "#6B4A46", 0);
  const chew = Math.sin((o.chew ?? 0) * TWO) * 8;
  line(g, [[-142, 104 + chew * 0.3], [-96, 112 + chew], [-52, 100 + chew * 0.6]], 6.5);
  setLid(g, c.base);
  eye(g, -6, -26, expr === "shock" ? 44 : 40, expr, o.blink ?? 0, o.look ?? 0, 1);
  brow(g, -6, -28, 34, expr, 1);
  blush(g, 34, 34, 18);
  const old = (o.old ?? 0) > 0, bl = 70 + (o.old ?? 0) * 60;
  flat(g, new Path2D(`M -116 124 C -112 ${150 + bl * 0.5} -98 ${150 + bl} -86 ${158 + bl} C -74 ${150 + bl} -60 ${150 + bl * 0.5} -56 118 C -74 128 -96 130 -116 124 Z`), old ? "#E8E4DA" : c.beard, 6.5);
  g.restore();
  g.restore();
};

// ---------------- the sacred cow ----------------
export type ZebuOpts = { walk?: number; mode?: "stand" | "walk"; expr?: string; blink?: number };
export const zebu = (p: Pen, o: ZebuOpts = {}) => {
  const g = p.g, ph = (o.walk ?? 0) * TWO, amp = o.mode === "walk" ? 54 : 0;
  const B = "#E6DCCB", S = "#C4B5A0", L = "#F7F0E4", H = "#3B302B";
  g.save(); g.lineJoin = "round"; g.lineCap = "round";
  const c = { ...COATS[0], base: B, shade: S, hoof: H };
  const leg = (hx: number, sh: number, far: boolean) => hoofLeg(g, c, [hx, 500], [hx + Math.sin(ph + sh) * amp, 860 - Math.max(0, Math.cos(ph + sh)) * (amp ? 40 : 0)], far ? 62 : 74, far ? S : B, S);
  leg(380, Math.PI, true); leg(900, 0, true);
  cel(g, tube(smoothPts([[1020, 370], [1080, 400], [1096, 520]], 6), [36, 24, 16], true, true), B, S, { off: [5, 5], ol: 6.5 });
  flat(g, ell(1098, 548, 22, 40), H, 6);
  const b = new Path2D("M 300 340 C 420 300 860 290 1000 340 C 1050 400 1050 520 980 570 C 800 620 480 620 330 570 C 250 520 240 410 300 340 Z");
  cel(g, b, B, S, { off: [18, 24], light: L, loff: [9, 12] });
  // the hump + dewlap
  cel(g, new Path2D("M 340 360 C 330 260 400 200 470 216 C 530 240 540 310 540 350 C 480 370 410 370 340 360 Z"), B, S, { off: [12, 12], light: L, loff: [6, 8] });
  leg(420, 0, false); leg(940, Math.PI, false);
  cel(g, new Path2D("M 250 380 C 220 460 250 540 310 590 C 360 600 390 540 380 460 Z"), B, S, { off: [8, 10] });
  g.save(); g.translate(230, 300);
  for (const dx of [10, 56]) cel(g, tube(smoothPts([[dx, -100], [dx - 16, -170], [dx + 30, -240], [dx + 92, -262]], 6), Array.from({ length: 19 }, (_, i) => lerp(42, 10, i / 18)), true, true), dx > 20 ? "#CDB893" : "#A68F6C", "#A68F6C", { off: [5, 7] });
  cel(g, new Path2D("M 80 -56 C 140 -60 200 -10 220 50 C 210 76 170 70 140 40 C 110 20 80 0 60 -10 Z"), B, S, { off: [5, 9] });
  flat(g, ell(150, 16, 42, 14, 0.8), "#E7B3AC", 0);
  const h = new Path2D("M 96 -96 C 30 -124 -40 -100 -60 -30 C -82 24 -112 74 -108 110 C -96 146 -30 146 10 126 C 70 96 120 40 120 -30 C 120 -60 112 -82 96 -96 Z");
  cel(g, h, B, S, { off: [12, 12], light: L, loff: [6, 8] });
  flat(g, ell(-62, 112, 50, 30), "#D9B2AA", 0); dot(g, -82, 100, 10, "#6B4A46");
  line(g, [[-104, 126], [-58, 132], [-16, 118]], 6.5);
  setLid(g, B);
  eye(g, -4, -32, 42, o.expr ?? "sly", o.blink ?? 0, 0, 1); brow(g, -4, -34, 36, o.expr ?? "sly", 1);
  blush(g, 40, 30, 20);
  g.restore();
  // marigold garland: that's what "sacred" looks like in one glance
  for (let i = 0; i < 15; i++) {
    const u = i / 14, x = lerp(262, 400, u), y = 386 + Math.sin(u * Math.PI) * 196 - u * 20;
    flat(g, ell(x, y, 25, 23), i % 2 ? "#F39C2B" : "#E8483A", 5);
    dot(g, x - 5, y - 5, 7, i % 2 ? "#FBD36A" : "#F4907F");
  }
  g.restore();
};

// ---------------- the dog ----------------
export type DogOpts = { bark?: number; blink?: number };
export const dog = (p: Pen, o: DogOpts = {}) => {
  const g = p.g, b = o.bark ?? 0, B = "#C8894E", S = "#A36C39", L = "#E2AC74", W = "#F7EEDD";
  g.save(); g.lineJoin = "round"; g.lineCap = "round"; g.translate(0, -b * 8);
  const c = { ...COATS[0], base: B, shade: S, hoof: "#3B2A26" };
  for (const [x, far] of [[200, true], [430, true], [230, false], [456, false]] as const) hoofLeg(g, c, [x, 300], [x, 470 + b * 8], far ? 34 : 40, far ? S : B, S);
  cel(g, tube(smoothPts([[480, 240], [540, 196 - b * 30], [560, 136 - b * 40]], 6), [34, 26, 12], true, true), B, S, { off: [4, 5], ol: 6.5 });
  cel(g, new Path2D("M 170 210 C 260 180 420 180 490 214 C 520 260 510 320 470 336 C 360 356 250 356 190 332 C 150 300 140 240 170 210 Z"), B, S, { off: [10, 14], light: L, loff: [6, 8] });
  g.save(); g.translate(170, 160); g.rotate(-b * 0.26);
  const h = new Path2D("M 66 -70 C 10 -96 -50 -70 -66 -16 C -100 -4 -128 14 -128 40 C -120 70 -60 76 -20 66 C 40 66 86 30 90 -20 C 90 -42 82 -60 66 -70 Z");
  cel(g, h, B, S, { off: [9, 10], light: L, loff: [5, 7] });
  flat(g, ell(-124, 26, 15, 12), "#2E2522", 0);
  if (b > 0.3) { const m = new Path2D("M -112 56 C -80 64 -40 66 -14 60 C -28 110 -78 126 -106 100 Z"); flat(g, m, "#5E1A1A", 6.5); flat(g, ell(-68, 100, 22, 13), "#D8605A", 0); }
  else line(g, [[-112, 56], [-60, 66], [-20, 60]], 6);
  setLid(g, B);
  eye(g, -16, -22, 30, b > 0.3 ? "angry" : "alert", o.blink ?? 0, 0, 1); brow(g, -16, -24, 24, b > 0.3 ? "angry" : "alert", 1);
  cel(g, new Path2D("M 50 -66 C 96 -72 124 -20 110 40 C 96 60 66 44 54 10 C 40 -20 38 -50 50 -66 Z"), "#7E5128", "#5F3D1E", { off: [5, 7] });
  g.restore();
  void W;
  g.restore();
};
