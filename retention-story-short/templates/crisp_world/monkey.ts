// Monkeys on the same skeletal rig as the people (rig.ts), so they can act: steal, sit in chairs, hold phones, scream, patrol.
// Two species: the rhesus macaque (tan fur, pink face, short tail: the thieves) and the grey langur (silver fur, black face,
// very long tail: the guard). All invented characters.
import { G, OUT, LW, ink, cel, gloss, ell, pth, Face } from "./kit";
import { Costume, Ctx, Dims, V, tube, drawHand, Hand } from "./rig";
import { sash, epaulettes } from "./ornament";

export type MCfg = {
  d: Dims; fur: string; furD: string; belly: string; face: string; faceD: string; muzzle: string; hand: string; earIn: string; brow: string; cheek: string;
  tail: "short" | "long"; ruff?: string; ruffD?: string; tuft?: boolean; tie?: string; cap?: boolean; lanyard?: boolean; scarf?: string; sash?: string; epaul?: boolean; vest?: string;
};
export type MHooks = { props: (c: Ctx) => void; cap: (g: G, cx: number, cy: number, w: number) => void };
const sv = (v: V) => `${v.x} ${v.y}`;

export const MAC: Dims = { thigh: 74, shin: 72, torso: 236, shW: 92, hipW: 46, waist: 112, up: 112, fore: 112, armW: 46, legW: 54, headW: 152, headH: 136, foot: 56, hand: 31, spread: 50 };
export const MAC_BIG: Dims = { ...MAC, torso: 252, shW: 104, waist: 132, armW: 52, legW: 60, headW: 158, up: 116, fore: 114 };
export const MAC_KID: Dims = { ...MAC, thigh: 54, shin: 52, torso: 170, shW: 70, waist: 84, up: 84, fore: 82, armW: 36, legW: 42, headW: 132, headH: 120, foot: 44, hand: 25, spread: 38, hipW: 34 };
export const LANG: Dims = { thigh: 104, shin: 100, torso: 282, shW: 102, hipW: 46, waist: 114, up: 138, fore: 136, armW: 44, legW: 50, headW: 142, headH: 136, foot: 58, hand: 31, spread: 46 };

const tail = (c: Ctx, C: MCfg) => {
  const { g } = c, side = c.face !== 0 ? -c.face : 1, o = c.P(0, 6), sw = Math.sin(c.t / 9) * 12, sit = c.p.sit ?? 0;
  g.save(); g.translate(o.x, o.y); g.lineCap = "round"; g.lineJoin = "round";
  const path = () => {
    g.beginPath(); g.moveTo(0, 0);
    if (C.tail === "long") { const up = 1 - sit * 0.75; g.bezierCurveTo(side * 150, 70, side * (300 + sw), -30 * up, side * (286 + sw), -250 * up); g.bezierCurveTo(side * (276 + sw), -420 * up, side * (150 + sw * 2), -470 * up, side * (118 + sw * 2), -372 * up); }
    else { g.bezierCurveTo(side * 90, 40, side * (190 + sw), -10, side * (176 + sw), -120); g.quadraticCurveTo(side * (168 + sw), -176, side * (128 + sw), -168); }
  };
  const w = C.tail === "long" ? 30 : 28;
  g.strokeStyle = OUT; g.lineWidth = w + LW * 2; path(); g.stroke(); g.strokeStyle = C.fur; g.lineWidth = w; path(); g.stroke();
  g.strokeStyle = C.furD; g.globalAlpha = 0.5; g.lineWidth = w * 0.4; g.save(); g.translate(side * 5, 5); path(); g.stroke(); g.restore(); g.globalAlpha = 1;
  g.restore();
};

const body = (c: Ctx, C: MCfg) => {
  const { g, d, P } = c, T = d.torso, sw = d.shW, wa = d.waist;
  const b = pth(`M${sv(P(-sw * 0.5, -T - 6))} Q${sv(P(-sw - 8, -T + 2))} ${sv(P(-sw - 16, -T + 54))} Q${sv(P(-wa - 40, -T * 0.36))} ${sv(P(-wa + 2, 14))} Q${sv(P(0, 70))} ${sv(P(wa - 2, 14))} Q${sv(P(wa + 40, -T * 0.36))} ${sv(P(sw + 16, -T + 54))} Q${sv(P(sw + 8, -T + 2))} ${sv(P(sw * 0.5, -T - 6))} Q${sv(P(0, -T + 26))} ${sv(P(-sw * 0.5, -T - 6))}Z`);
  ink(g, b, C.fur); cel(g, b, C.furD, P(wa + 26, -T * 0.5).x, P(0, -T * 0.5).y, 64, T * 0.62, c.lean);
  g.save(); g.clip(b); const m = P(0, -T * 0.4); g.fillStyle = C.belly; g.beginPath(); g.ellipse(m.x, m.y, wa * 0.7, T * 0.4, c.lean, 0, 7); g.fill();
  g.strokeStyle = C.furD; g.globalAlpha = 0.5; g.lineWidth = 5; g.lineCap = "round"; for (const k of [-1, 0, 1]) { const q = P(k * 26, -T * 0.72); g.beginPath(); g.moveTo(q.x - 8, q.y); g.lineTo(q.x, q.y + 14); g.lineTo(q.x + 8, q.y); g.stroke(); } g.globalAlpha = 1;
  if (C.vest) { for (const sd of [-1, 1]) { const v = pth(`M${sv(P(sd * sw * 0.46, -T - 8))} L${sv(P(sd * (sw + 30), -T + 40))} L${sv(P(sd * (wa + 50), -T * 0.3))} L${sv(P(sd * 30, -T * 0.26))} L${sv(P(sd * 46, -T + 80))}Z`); g.fillStyle = C.vest; g.fill(v); g.strokeStyle = OUT; g.lineWidth = 8; g.stroke(v); for (const k of [0.5, 0.36]) { const q = P(sd * 52, -T * k); g.fillStyle = "#F2C230"; g.beginPath(); g.arc(q.x, q.y, 9, 0, 7); g.fill(); g.lineWidth = 4; g.stroke(); } } }
  g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(b);
  if (C.tie) { const k = P(0, -T + 34), e = P(8, -T + 190); const kn = pth(`M${k.x - 24} ${k.y - 12} L${k.x + 24} ${k.y - 12} L${k.x + 14} ${k.y + 26} L${k.x - 14} ${k.y + 26}Z`); const bl = pth(`M${k.x - 14} ${k.y + 22} L${k.x + 14} ${k.y + 22} L${e.x + 30} ${e.y - 24} L${e.x} ${e.y + 14} L${e.x - 30} ${e.y - 24}Z`); ink(g, bl, C.tie, 9); cel(g, bl, "rgba(0,0,0,0.25)", e.x + 26, e.y - 60, 20, 90); ink(g, kn, C.tie, 9);
    g.strokeStyle = "#FBF8EE"; g.lineWidth = 7; g.save(); g.clip(bl); for (let q = 0; q < 5; q++) { g.beginPath(); g.moveTo(k.x - 50, k.y + 50 + q * 32); g.lineTo(k.x + 50, k.y + 24 + q * 32); g.stroke(); } g.restore(); }
  if (C.lanyard) { const a = P(-sw * 0.46, -T + 6), b2 = P(sw * 0.46, -T + 6), m2 = P(0, -T + 150); g.lineCap = "round"; g.lineJoin = "round"; g.strokeStyle = OUT; g.lineWidth = 15; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(m2.x, m2.y); g.lineTo(b2.x, b2.y); g.stroke(); g.strokeStyle = "#2E6AC8"; g.lineWidth = 8; g.stroke();
    const cd = pth(`M${m2.x - 40} ${m2.y - 6} L${m2.x + 40} ${m2.y - 6} L${m2.x + 40} ${m2.y + 92} L${m2.x - 40} ${m2.y + 92}Z`); ink(g, cd, "#FBF8EE", 8); ink(g, ell(m2.x - 14, m2.y + 26, 14, 16), "#3A3644", 0); g.fillStyle = "#2E6AC8"; g.fillRect(m2.x - 34, m2.y + 56, 68, 9); g.fillStyle = "#8A90A8"; g.fillRect(m2.x - 34, m2.y + 72, 50, 7); g.fillRect(m2.x + 6, m2.y + 14, 28, 7); g.fillRect(m2.x + 6, m2.y + 28, 22, 7); }
};
const leg = (c: Ctx, i: number, C: MCfg) => {
  const { g, d } = c, H = c.hip[i], K = c.knee[i], A = c.ank[i], s = i ? 1 : -1, dir = c.face !== 0 ? c.face : s * 0.5;
  tube(g, [H, K, A], d.legW, C.fur, C.furD, d.legW * 0.82);
  const f = (i ? c.p.fR : c.p.fL) ?? [0, 0], tilt = f[1] > 2 ? -Math.sign(dir) * Math.min(0.5, f[1] / 70) : 0, L = d.foot, sx = Math.sign(dir), k = Math.abs(dir) < 0.6 ? 0.7 : 1;
  g.save(); g.translate(A.x, A.y); g.rotate(tilt);
  const p = pth(`M${-L * 0.5 * k * sx} ${-L * 0.2} Q${L * 0.3 * sx} ${-L * 0.4} ${L * 1.0 * k * sx} ${L * 0.16} Q${L * 1.14 * k * sx} ${L * 0.54} ${L * 0.66 * k * sx} ${L * 0.54} L${-L * 0.56 * k * sx} ${L * 0.54} Q${-L * 0.8 * k * sx} ${L * 0.14} ${-L * 0.5 * k * sx} ${-L * 0.2}Z`);
  ink(g, p, C.hand, 10); g.strokeStyle = OUT; g.lineWidth = 5; g.lineCap = "round"; for (const q of [0.5, 0.74]) { g.beginPath(); g.moveTo(L * q * k * sx, L * 0.16); g.lineTo(L * (q + 0.06) * k * sx, L * 0.5); g.stroke(); }
  g.restore();
};
const arm = (c: Ctx, i: number, C: MCfg) => {
  const { g, d } = c, s = i ? 1 : -1, a = (i ? c.p.R : c.p.L) ?? { sh: 8, el: -6, hand: "relax" as Hand }, S = c.sh[i], E = c.el[i], W = c.wr[i];
  tube(g, [S, E, W], d.armW, C.fur, C.furD, d.armW * 0.86);
  const ang = Math.atan2(W.y - E.y, W.x - E.x) - Math.PI / 2; drawHand(g, W, ang + ((a.wr ?? 0) * Math.PI) / 180, s, a.hand ?? "relax", C.hand, d.hand);
};

export const monkeyCostume = (C: MCfg, H: MHooks): Costume & { noNose: boolean; mouthY: number } => {
  const lang = !!C.ruff;
  const face: Face = { skin: C.face, shade: C.faceD, cheek: C.cheek, brow: C.brow, browW: 17, neckW: C.d.headW * 0.34,
    collar: (g, cx, y) => { const r = ell(cx, y - 26, C.d.headW * 0.34 + 34, 64); g.fillStyle = C.fur; g.fill(r); } };
  return {
    face, hair: C.fur, noNose: true, mouthY: 64,
    back: (c) => tail(c, C),
    leg: (c, i) => leg(c, i, C),
    body: (c) => body(c, C),
    arm: (c, i) => arm(c, i, C),
    props: H.props,
    headBack: (c, hc) => {
      const g = c.g, w = c.d.headW, cx = hc.x, cy = hc.y;
      if (lang) { // pale spiky ruff framing the black face
        const n = 18, p = new Path2D(); for (let k = 0; k < n * 2; k++) { const a = (k / (n * 2)) * Math.PI * 2 - Math.PI / 2, r = k % 2 ? 1.0 : 1.26, x = cx + Math.cos(a) * (w + 20) * r, y = cy + 8 + Math.sin(a) * (c.d.headH + 6) * r * (Math.sin(a) < 0 ? 1.0 : 0.96); if (k) p.lineTo(x, y); else p.moveTo(x, y); } p.closePath();
        ink(g, p, C.ruff!, 11); cel(g, p, C.ruffD!, cx + w + 30, cy + 30, 60, 170);
      }
      for (const s of [-1, 1]) { const ex = cx + s * (w + (lang ? 2 : 16)), ey = cy - (lang ? 6 : 10), R = lang ? 34 : 58; const e = ell(ex, ey, R, R * 1.08); ink(g, e, lang ? C.face : C.fur, 11); const inn = ell(ex + s * 2, ey + 2, R * 0.62, R * 0.68); g.fillStyle = C.earIn; g.fill(inn); }
    },
    faceExtra: (c, hc, ex) => {
      const g = c.g, cy = hc.y, x = (ex + hc.x) / 2 + (ex - hc.x) * 0.5;
      const m = ell(x, cy + 74, 86, 60); ink(g, m, C.muzzle, 9); gloss(g, m, x - 30, cy + 40, 30, 10, -0.2, lang ? 0.12 : 0.4);
      g.fillStyle = lang ? "#14101c" : "#8A3A30"; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(x + s * 15, cy + 36, 7, 10, s * 0.4, 0, 7); g.fill(); }
    },
    headTop: (c, hc) => {
      const g = c.g, w = c.d.headW, cx = hc.x, cy = hc.y, col = lang ? C.ruff! : C.fur, dk = lang ? C.ruffD! : C.furD;
      const p = pth(`M${cx - w - 12} ${cy + 64} C${cx - w - 40} ${cy - 236} ${cx + w + 40} ${cy - 236} ${cx + w + 12} ${cy + 64} Q${cx + w - 4} ${cy + 10} ${cx + w - 20} ${cy - 44} Q${cx + w - 40} ${cy - 108} ${cx + 46} ${cy - 114} Q${cx + 16} ${cy - 114} ${cx} ${cy - 90} Q${cx - 16} ${cy - 114} ${cx - 46} ${cy - 114} Q${cx - w + 40} ${cy - 108} ${cx - w + 20} ${cy - 44} Q${cx - w + 4} ${cy + 10} ${cx - w - 12} ${cy + 64}Z`);
      ink(g, p, col, 11); cel(g, p, dk, cx + w + 6, cy - 50, 44, 120); gloss(g, p, cx - 56, cy - 136, 46, 12, -0.3, 0.3);
      if (C.cap) H.cap(g, cx, cy, w);
      else if (C.tuft || lang) { const t = lang ? pth(`M${cx - 54} ${cy - 138} Q${cx - 30} ${cy - 232} ${cx + 56} ${cy - 218} Q${cx + 20} ${cy - 196} ${cx + 56} ${cy - 138}Z`) : pth(`M${cx - 34} ${cy - 150} Q${cx - 30} ${cy - 214} ${cx + 6} ${cy - 196} Q${cx + 2} ${cy - 222} ${cx + 34} ${cy - 214} Q${cx + 30} ${cy - 176} ${cx + 38} ${cy - 150}Z`); ink(g, t, col, 10); g.fillStyle = col; g.fillRect(cx - 50, cy - 152, 104, 16); }
    },
    over: (c) => { if (C.sash) sash(c, C.sash); if (C.epaul) epaulettes(c); if (C.scarf) { const { g, P, d } = c; const a = P(-d.shW * 0.7, -d.torso + 4), b = P(d.shW * 0.7, -d.torso + 4), m = P(0, -d.torso + 46); const p = pth(`M${sv(a)} Q${sv(m)} ${sv(b)} L${sv(P(d.shW * 0.5, -d.torso - 22))} Q${sv(P(0, -d.torso + 10))} ${sv(P(-d.shW * 0.5, -d.torso - 22))}Z`); ink(g, p, C.scarf, 9); } },
  };
};

const TAN = { fur: "#C08A4E", furD: "#8E5E2C", belly: "#F2DCB4", face: "#F6A890", faceD: "#D87E6A", muzzle: "#FCD2BC", hand: "#E8947C", earIn: "#F6A890", brow: "#6A4220", cheek: "#F0606A", tail: "short" as const };
export const MONKEY_CFG: Record<string, MCfg> = {
  // the thieves (rhesus macaques)
  boss: { ...TAN, d: MAC_BIG, fur: "#B87A3C", furD: "#855220", tuft: true, tie: "#E8283E", vest: "#7A3AC8" },
  mac1: { ...TAN, d: MAC, scarf: "#E8283E" },
  mac2: { ...TAN, d: MAC, fur: "#D29A5C", furD: "#A06E36", belly: "#F8E6C4", tuft: true, scarf: "#2456C8" },
  mac3: { ...TAN, d: MAC, fur: "#A8743E", furD: "#784E22", face: "#F4988A", faceD: "#D07264", scarf: "#1FAE6A" },
  macKid: { ...TAN, d: MAC_KID, fur: "#D8A468", furD: "#A87840", tuft: true, scarf: "#FFD21E" },
  // the guard (grey langur)
  langur: { d: LANG, fur: "#BDB29C", furD: "#8C8370", belly: "#F6E3A6", face: "#35313F", faceD: "#221E2A", muzzle: "#57526A", hand: "#2A2632", earIn: "#57526A", brow: "#F9E9B8", cheek: "#57526A", tail: "long", ruff: "#F9E9B8", ruffD: "#D9BE7E", cap: true, lanyard: true, sash: "#E8283E", epaul: true, vest: "#22305A" },
  // patrol variants (2026-11-12, blind review: "the crowd is the same two or three figures"): other fur tones and uniform colours
  langurB: { d: LANG, fur: "#A89C86", furD: "#7A705E", belly: "#EAD596", face: "#2E2A36", faceD: "#1C1822", muzzle: "#4E4960", hand: "#2A2632", earIn: "#4E4960", brow: "#EEDCA6", cheek: "#4E4960", tail: "long", ruff: "#EEDCA6", ruffD: "#C8AC6C", cap: true, lanyard: true, sash: "#F2C230", epaul: true, vest: "#7A2230" },
  langurC: { d: LANG, fur: "#CFC6B2", furD: "#9E9582", belly: "#FBEBB8", face: "#3B3746", faceD: "#26222E", muzzle: "#5E5972", hand: "#2A2632", earIn: "#5E5972", brow: "#FFF2C8", cheek: "#5E5972", tail: "long", ruff: "#FFF2C8", ruffD: "#E2CA8C", cap: true, lanyard: true, sash: "#FBF8EE", epaul: true, vest: "#1E6A5C" },
  langurD: { d: LANG, fur: "#B4A690", furD: "#84786A", belly: "#F2DE9E", face: "#35313F", faceD: "#221E2A", muzzle: "#57526A", hand: "#2A2632", earIn: "#57526A", brow: "#F4E2B0", cheek: "#57526A", tail: "long", ruff: "#F4E2B0", ruffD: "#D2B878", cap: true, sash: "#3AA0E8", epaul: true, vest: "#4A3A8A" },
  langurOff: { d: LANG, fur: "#BDB29C", furD: "#8C8370", belly: "#F6E3A6", face: "#35313F", faceD: "#221E2A", muzzle: "#57526A", hand: "#2A2632", earIn: "#57526A", brow: "#F9E9B8", cheek: "#57526A", tail: "long", ruff: "#F9E9B8", ruffD: "#D9BE7E", sash: "#E8283E", epaul: true, vest: "#22305A" },
};
