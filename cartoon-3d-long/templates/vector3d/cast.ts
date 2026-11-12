// The Great Hedge short's cast, on the skeletal rig (rig.ts). British India, 1860s-1870s, plus one 1998 visitor.
// Customs guards in a uniform (blue coat, red cummerbund, red pagri with a brass badge, bamboo lathi); villagers and smugglers in
// kurta + dhoti + pagri; women in saris; Allan Hume (real, Commissioner of Inland Customs 1867-70) in a white coat and sola topee;
// the English writer (real: Roy Moxham, who found the remnant in 1998) in a 1990s shirt and sun hat. No caricature: everyone is
// drawn with the same face kit as the approved house cast. The smugglers' camel is the unreal mocker.
import { G, Expr, OUT, LW, ink, cel, gloss, ell, pth, rect, d2r, Face, glasses } from "./kit";
import { Costume, Ctx, Dims, ADULT, BIG, SLIM, KID, RigPose, drawRig, sleeveArm, footShoe, tube, handFrame, V, along } from "./rig";

export const GOLD = "#F2C230", GOLD_D = "#B88A14", BRASS = "#E8B83A";
const add = (a: V, b: V): V => ({ x: a.x + b.x, y: a.y + b.y });
const sv = (v: V) => `${v.x} ${v.y}`;

/* ================= PROPS ================= */
/** a jute salt sack, centred on (0,0), ~150 x 170, with a pinch of salt spilling from the tied neck */
export const sack = (g: G, x: number, y: number, s = 1, rot = 0, spill = 0) => {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s);
  const b = pth("M-70 -40 Q-84 40 -60 80 Q0 100 60 80 Q84 40 70 -40 Q40 -64 18 -70 L-18 -70 Q-40 -64 -70 -40Z");
  ink(g, b, "#D8B070", 10); cel(g, b, "#B08440", 50, 40, 50, 70); gloss(g, b, -30, -20, 22, 40, 0.2, 0.3);
  g.save(); g.clip(b); g.strokeStyle = "rgba(120,80,30,0.35)"; g.lineWidth = 3; for (let k = -80; k < 90; k += 14) { g.beginPath(); g.moveTo(k, -80); g.lineTo(k + 20, 100); g.stroke(); } g.restore();
  const nk = pth("M-22 -70 Q0 -60 22 -70 L30 -104 Q0 -116 -30 -104Z"); ink(g, nk, "#D8B070", 9);
  g.strokeStyle = OUT; g.lineWidth = 8; g.beginPath(); g.moveTo(-26, -76); g.quadraticCurveTo(0, -66, 26, -76); g.stroke();
  g.strokeStyle = "#8A5A2A"; g.lineWidth = 5; g.stroke();
  if (spill > 0) { g.fillStyle = "#FFFFFF"; for (let i = 0; i < 9; i++) { const a = i * 1.7; g.beginPath(); g.arc(Math.cos(a) * 20, -116 - (i % 4) * 10 * spill, 6 - (i % 3), 0, 7); g.fill(); } }
  g.restore();
};
const pole = (g: G, a: V, b: V, w: number, col: string, band?: string) => {
  g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = w + LW * 2; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke();
  g.strokeStyle = col; g.lineWidth = w; g.stroke();
  if (band) for (const k of [0.04, 0.96]) { const m = along(a, b, k); g.strokeStyle = band; g.lineWidth = w + 6; g.beginPath(); g.moveTo(m.x - (b.x - a.x) * 0.02, m.y - (b.y - a.y) * 0.02); g.lineTo(m.x + (b.x - a.x) * 0.02, m.y + (b.y - a.y) * 0.02); g.stroke(); }
};
const book = (g: G, x: number, y: number, ang: number) => { g.save(); g.translate(x, y); g.rotate(ang); const p = rect(-56, -10, 112, 80); ink(g, p, "#F8F4E8", 8); ink(g, rect(-56, -10, 10, 80), "#2E6AC8", 6); g.strokeStyle = "#8A90A8"; g.lineWidth = 4; for (let k = 8; k < 64; k += 14) { g.beginPath(); g.moveTo(-36, k); g.lineTo(44, k); g.stroke(); } g.restore(); };
const lantern = (g: G, x: number, y: number) => { g.strokeStyle = OUT; g.lineWidth = 6; g.beginPath(); g.arc(x, y + 20, 22, Math.PI, 0); g.stroke(); const b = pth(`M${x - 30} ${y + 30} L${x + 30} ${y + 30} L${x + 26} ${y + 110} L${x - 26} ${y + 110}Z`); ink(g, b, "#FFD86A", 8); gloss(g, b, x - 8, y + 60, 8, 28, 0, 0.6); ink(g, rect(x - 36, y + 104, 72, 16), "#5A4A3A", 6); ink(g, rect(x - 32, y + 22, 64, 12), "#5A4A3A", 6); };
const drawProp = (c: Ctx, name: string | undefined, i: number) => {
  if (!name) return; const g = c.g; const { hc, ang } = handFrame(c, i);
  if (name === "lathi") pole(g, { x: hc.x - 6, y: hc.y - 190 }, { x: hc.x + 6, y: 970 }, 16, "#D8B060", BRASS);
  if (name === "cane") pole(g, { x: hc.x, y: hc.y - 20 }, { x: hc.x + (i ? 40 : -40), y: 972 }, 12, "#6A3A1A", GOLD);
  if (name === "sack") sack(g, hc.x + (i ? 30 : -30), hc.y - 50, 0.9, i ? 0.2 : -0.2);
  if (name === "book") book(g, hc.x, hc.y - 10, ang + Math.PI);
  if (name === "lantern") lantern(g, hc.x, hc.y + 10);
  if (name === "sapling") { pole(g, { x: hc.x, y: hc.y + 40 }, { x: hc.x + 10, y: hc.y - 120 }, 10, "#7A5A2A"); thornTuft(g, hc.x + 10, hc.y - 150, 0.55); }
};
const drawBothProp = (c: Ctx, name: string | undefined) => {
  if (!name) return; const a = handFrame(c, 0).hc, b = handFrame(c, 1).hc; const m = along(a, b, 0.5);
  if (name === "sack") sack(c.g, m.x, m.y - 120, 1.05, 0, 1);
  if (name === "map") { const g = c.g; const p = pth(`M${a.x - 10} ${a.y - 60} L${b.x + 10} ${b.y - 70} L${b.x + 14} ${b.y + 70} L${a.x - 14} ${a.y + 76}Z`); ink(g, p, "#F4E8C4", 8); g.strokeStyle = "#C8423A"; g.lineWidth = 6; g.setLineDash([12, 10]); g.beginPath(); g.moveTo(a.x + 10, a.y + 40); g.quadraticCurveTo(m.x, m.y - 50, b.x - 10, b.y - 30); g.stroke(); g.setLineDash([]); g.strokeStyle = "#5A9A4A"; g.lineWidth = 5; for (const k of [0.3, 0.6]) { const q = along(a, b, k); g.beginPath(); g.arc(q.x, q.y + 30, 10, 0, 7); g.stroke(); } }
};
/** a little thorn tuft (the hedge's leaf + thorn motif, reused by the world) */
export const thornTuft = (g: G, x: number, y: number, s = 1) => {
  g.save(); g.translate(x, y); g.scale(s, s);
  const p = pth("M-60 20 Q-70 -30 -30 -40 Q-20 -76 14 -64 Q50 -80 60 -36 Q86 -10 60 22 Q0 40 -60 20Z"); ink(g, p, "#3E9A3A", 9); cel(g, p, "#2A6E2A", 30, 16, 40, 20); gloss(g, p, -20, -40, 20, 8, -0.3, 0.3);
  g.strokeStyle = OUT; g.lineWidth = 4; g.lineCap = "round"; for (const [a, r] of [[-2.6, 64], [-1.9, 74], [-1.1, 76], [-0.4, 70], [0.3, 62], [2.8, 62]] as const) { g.beginPath(); g.moveTo(Math.cos(a) * (r - 14), Math.sin(a) * (r - 14) - 8); g.lineTo(Math.cos(a) * (r + 6), Math.sin(a) * (r + 6) - 8); g.stroke(); }
  g.restore();
};

/* ================= HAIR, HATS, BEARDS (head space: centre cx 300, cy 230) ================= */
type HairFn = (g: G, cx: number, cy: number, w: number, h: number, col: string, dark: string, c: Ctx) => void;
const HAIR_BACK: Record<string, HairFn> = {
  bun: (g, cx, cy, w, _h, col, dark) => { const b = ell(cx + w * 0.7, cy - 70, 54, 50); ink(g, b, col, 10); cel(g, b, dark, cx + w * 0.9, cy - 50, 30, 30); const p = pth(`M${cx - w - 4} ${cy - 20} C${cx - w - 20} ${cy + 40} ${cx - w + 10} ${cy + 70} ${cx - w + 30} ${cy + 60} L${cx + w - 30} ${cy + 60} C${cx + w - 10} ${cy + 70} ${cx + w + 20} ${cy + 40} ${cx + w + 4} ${cy - 20}Z`); ink(g, p, col, 10); },
  braid: (g, cx, cy, w, h, col, dark) => { const p = pth(`M${cx - w - 2} ${cy - 30} C${cx - w - 20} ${cy + 40} ${cx - w + 10} ${cy + 70} ${cx - w + 30} ${cy + 60} L${cx + w - 30} ${cy + 60} C${cx + w - 10} ${cy + 70} ${cx + w + 20} ${cy + 40} ${cx + w + 2} ${cy - 30}Z`); ink(g, p, col, 10); for (let k = 0; k < 5; k++) { const by = cy + h * 0.6 + k * 36; ink(g, ell(cx + w + 10, by, 22, 22), col, 8); cel(g, ell(cx + w + 10, by, 22, 22), dark, cx + w + 20, by + 8, 14, 12); } ink(g, ell(cx + w + 10, cy + h * 0.6 + 196, 14, 12), "#E8283E", 6); },
  veil: (g, cx, cy, w, h, col, dark) => { const p = pth(`M${cx - w - 34} ${cy - 30} C${cx - w - 50} ${cy - 210} ${cx + w + 50} ${cy - 210} ${cx + w + 34} ${cy - 30} L${cx + w + 60} ${cy + h + 90} L${cx - w - 60} ${cy + h + 90}Z`); ink(g, p, col, 11); cel(g, p, dark, cx + w + 30, cy + 40, 60, 200); },
};
const HAIR_TOP: Record<string, HairFn> = {
  short: (g, cx, cy, w, _h, col, dark) => { const p = pth(`M${cx - w - 8} ${cy - 4} C${cx - w - 22} ${cy - 196} ${cx + w + 22} ${cy - 196} ${cx + w + 8} ${cy - 4} Q${cx + w - 8} ${cy - 60} ${cx + w - 24} ${cy - 92} L${cx + 50} ${cy - 104} L${cx + 14} ${cy - 96} L${cx - 26} ${cy - 108} Q${cx - w + 30} ${cy - 104} ${cx - w + 24} ${cy - 92} Q${cx - w + 8} ${cy - 60} ${cx - w - 8} ${cy - 4}Z`); ink(g, p, col, 11); cel(g, p, dark, cx + w, cy - 60, 40, 80); gloss(g, p, cx - 40, cy - 128, 50, 12, -0.2, 0.3); },
  side: (g, cx, cy, w, _h, col, dark) => { for (const s of [-1, 1]) { const p = pth(`M${cx + s * (w + 8)} ${cy - 4} Q${cx + s * (w + 16)} ${cy - 70} ${cx + s * (w - 24)} ${cy - 88} Q${cx + s * (w - 8)} ${cy - 50} ${cx + s * (w - 16)} ${cy - 8}Z`); ink(g, p, col, 9); cel(g, p, dark, cx + s * w, cy - 20, 20, 40); } },
  parted: (g, cx, cy, w, _h, col, dark) => { const p = pth(`M${cx - w - 6} ${cy + 10} C${cx - w - 20} ${cy - 190} ${cx + w + 20} ${cy - 190} ${cx + w + 6} ${cy + 10} Q${cx + w - 10} ${cy - 60} ${cx + w - 36} ${cy - 96} Q${cx + 20} ${cy - 110} ${cx} ${cy - 124} Q${cx - 20} ${cy - 110} ${cx - w + 36} ${cy - 96} Q${cx - w + 10} ${cy - 60} ${cx - w - 6} ${cy + 10}Z`); ink(g, p, col, 11); cel(g, p, dark, cx + w, cy - 60, 40, 90); gloss(g, p, cx - 50, cy - 130, 50, 12, -0.3, 0.32); },
};
type HatFn = (g: G, cx: number, cy: number, w: number, col: string, dark: string, badge: boolean) => void;
const HATS: Record<string, HatFn> = {
  // wrapped pagri: bottom edge rides above the brows, big rounded wrapped dome, diagonal folds, optional brass badge
  pagri: (g, cx, cy, w, col, dark, badge) => {
    // a tall wrapped turban: wide at the temples, a rounded crown, and a pleated crest rising at the front
    const top = pth(`M${cx - w - 18} ${cy - 70} C${cx - w - 40} ${cy - 170} ${cx - w + 10} ${cy - 286} ${cx - 10} ${cy - 290} C${cx + w - 10} ${cy - 286} ${cx + w + 40} ${cy - 170} ${cx + w + 18} ${cy - 70} Q${cx} ${cy - 118} ${cx - w - 18} ${cy - 70}Z`);
    ink(g, top, col, 11); cel(g, top, dark, cx + w + 10, cy - 150, 56, 150);
    g.save(); g.clip(top); g.lineCap = "round";
    // wrap folds crossing over the front
    for (const k of [0, 1, 2, 3]) { g.strokeStyle = dark; g.lineWidth = 10; g.beginPath(); g.moveTo(cx - w - 30, cy - 96 - k * 46); g.quadraticCurveTo(cx - 10, cy - 128 - k * 46, cx + w + 30, cy - 176 - k * 34); g.stroke();
      g.strokeStyle = "rgba(255,255,255,0.32)"; g.lineWidth = 6; g.beginPath(); g.moveTo(cx - w - 20, cy - 114 - k * 46); g.quadraticCurveTo(cx - 20, cy - 144 - k * 46, cx + w * 0.5, cy - 172 - k * 40); g.stroke(); }
    for (const k of [0, 1, 2]) { g.strokeStyle = dark; g.lineWidth = 8; g.beginPath(); g.moveTo(cx + w + 30, cy - 100 - k * 50); g.quadraticCurveTo(cx + 10, cy - 150 - k * 44, cx - w - 10, cy - 210 - k * 30); g.stroke(); }
    g.restore();
    // folded crest at the front-top
    const cr = pth(`M${cx - 30} ${cy - 250} Q${cx - 6} ${cy - 330} ${cx + 46} ${cy - 318} Q${cx + 30} ${cy - 290} ${cx + 40} ${cy - 254} Q${cx + 6} ${cy - 240} ${cx - 30} ${cy - 250}Z`); ink(g, cr, col, 9); cel(g, cr, dark, cx + 40, cy - 280, 16, 40);
    const band = pth(`M${cx - w - 20} ${cy - 68} Q${cx} ${cy - 116} ${cx + w + 20} ${cy - 68} L${cx + w + 16} ${cy - 98} Q${cx} ${cy - 146} ${cx - w - 16} ${cy - 98}Z`); ink(g, band, dark, 9);
    if (badge) { const b = ell(cx, cy - 168, 26, 32); ink(g, b, BRASS, 8); gloss(g, b, cx - 8, cy - 178, 8, 12, -0.3, 0.6); g.strokeStyle = GOLD_D; g.lineWidth = 4; g.beginPath(); g.ellipse(cx, cy - 168, 13, 18, 0, 0, 7); g.stroke(); }
  },
  // sola topee: white dome + sloping brim + a cloth band
  topee: (g, cx, cy, w, col, dark) => {
    const brim = pth(`M${cx - w - 60} ${cy - 66} Q${cx} ${cy - 128} ${cx + w + 60} ${cy - 66} Q${cx + w + 66} ${cy - 54} ${cx + w + 40} ${cy - 56} Q${cx} ${cy - 104} ${cx - w - 40} ${cy - 56} Q${cx - w - 66} ${cy - 54} ${cx - w - 60} ${cy - 66}Z`);
    const dome = pth(`M${cx - w - 6} ${cy - 92} C${cx - w - 10} ${cy - 290} ${cx + w + 10} ${cy - 290} ${cx + w + 6} ${cy - 92} Q${cx} ${cy - 120} ${cx - w - 6} ${cy - 92}Z`);
    ink(g, dome, col, 11); cel(g, dome, dark, cx + w + 10, cy - 160, 50, 110); gloss(g, dome, cx - 50, cy - 220, 40, 22, -0.4, 0.5);
    const band = pth(`M${cx - w - 6} ${cy - 92} Q${cx} ${cy - 120} ${cx + w + 6} ${cy - 92} L${cx + w + 2} ${cy - 128} Q${cx} ${cy - 156} ${cx - w - 2} ${cy - 128}Z`); ink(g, band, "#C8B48A", 8);
    ink(g, brim, col, 10); cel(g, brim, dark, cx + w + 40, cy - 60, 50, 20);
    ink(g, ell(cx, cy - 238, 16, 9), dark, 6);
  },
  // 1990s cotton sun hat
  sunhat: (g, cx, cy, w, col, dark) => {
    const crown = pth(`M${cx - w + 4} ${cy - 92} C${cx - w} ${cy - 236} ${cx + w} ${cy - 236} ${cx + w - 4} ${cy - 92} Q${cx} ${cy - 112} ${cx - w + 4} ${cy - 92}Z`);
    ink(g, crown, col, 11); cel(g, crown, dark, cx + w, cy - 150, 40, 80); gloss(g, crown, cx - 40, cy - 190, 30, 14, -0.3, 0.35);
    ink(g, pth(`M${cx - w + 4} ${cy - 92} Q${cx} ${cy - 112} ${cx + w - 4} ${cy - 92} L${cx + w - 2} ${cy - 120} Q${cx} ${cy - 140} ${cx - w + 2} ${cy - 120}Z`), "#6A5A3A", 8);
    const brim = pth(`M${cx - w - 64} ${cy - 50} Q${cx - w - 40} ${cy - 104} ${cx} ${cy - 108} Q${cx + w + 40} ${cy - 104} ${cx + w + 64} ${cy - 50} Q${cx + w + 30} ${cy - 76} ${cx} ${cy - 84} Q${cx - w - 30} ${cy - 76} ${cx - w - 64} ${cy - 50}Z`); ink(g, brim, col, 10); cel(g, brim, dark, cx + w + 30, cy - 76, 40, 12);
  },
};
type BeardFn = (g: G, cx: number, cy: number, w: number, h: number, col: string, dark: string) => void;
const moustache = (g: G, cx: number, cy: number, col: string, k = 1) => { for (const s of [-1, 1]) { const p = pth(`M${cx} ${cy + 52} Q${cx + s * 40 * k} ${cy + 38} ${cx + s * 78 * k} ${cy + 66} Q${cx + s * 90 * k} ${cy + 50} ${cx + s * 96 * k} ${cy + 44} Q${cx + s * 92 * k} ${cy + 80} ${cx + s * 50 * k} ${cy + 74} Q${cx + s * 20 * k} ${cy + 72} ${cx} ${cy + 66}Z`); ink(g, p, col, 8); } };
const BEARD: Record<string, BeardFn> = {
  full: (g, cx, cy, w, h, col, dark) => { const p = pth(`M${cx - w + 4} ${cy + 4} Q${cx - w} ${cy + h + 40} ${cx} ${cy + h + 70} Q${cx + w} ${cy + h + 40} ${cx + w - 4} ${cy + 4} Q${cx + w - 20} ${cy + 60} ${cx + 70} ${cy + 64} Q${cx} ${cy + 44} ${cx - 70} ${cy + 64} Q${cx - w + 20} ${cy + 60} ${cx - w + 4} ${cy + 4}Z`); ink(g, p, col, 11); cel(g, p, dark, cx + w, cy + 100, 60, 100); g.strokeStyle = dark; g.lineWidth = 4; for (const k of [-50, 0, 50]) { g.beginPath(); g.moveTo(cx + k, cy + 120); g.lineTo(cx + k * 0.7, cy + h + 40); g.stroke(); } moustache(g, cx, cy, col, 0.85); },
  short: (g, cx, cy, w, h, col, dark) => { const p = pth(`M${cx - w + 6} ${cy} Q${cx - w + 10} ${cy + 100} ${cx - 60} ${cy + h + 4} Q${cx} ${cy + h + 30} ${cx + 60} ${cy + h + 4} Q${cx + w - 10} ${cy + 100} ${cx + w - 6} ${cy} Q${cx + w - 16} ${cy + 76} ${cx + 66} ${cy + 104} Q${cx} ${cy + 120} ${cx - 66} ${cy + 104} Q${cx - w + 16} ${cy + 76} ${cx - w + 6} ${cy}Z`); ink(g, p, col, 9); cel(g, p, dark, cx, cy + h + 20, 100, 20); moustache(g, cx, cy, col, 0.75); },
  mous: (g, cx, cy, _w, _h, col) => moustache(g, cx, cy, col, 1),
};

/* ================= COSTUME BUILDER ================= */
export type Look = {
  d: Dims; skin: string; shade: string; cheek: string; hair: string; hairD: string; style?: string; back?: string; beard?: string; lashes?: boolean;
  kind: "kurta" | "coat" | "shirt" | "sari" | "skirt";
  top: string; topD: string; trim: string;            // kurta / coat / shirt / blouse
  belt?: string; buttons?: string;                    // cummerbund sash colour; button colour down the front
  low: string; lowD: string; legs: "dhoti" | "trou" | "shorts" | "skirt"; shoe: string;
  sleeve?: number;                                    // 0 = full sleeve, 0.4 = short sleeve (bare forearm)
  hat?: "pagri" | "topee" | "sunhat"; hatC?: string; hatD?: string; badge?: boolean;
  sari?: { c: string; cD: string; border: string; veil?: boolean };
  bangles?: string; specs?: boolean; pack?: string; dot?: boolean;
};
const S = { p: (c: Ctx, x: number, y: number) => c.P(x, y) };
/** long tunic body (kurta to the knee, coat to mid-thigh, shirt to the hip) */
const tunicBody = (c: Ctx, L: Look) => {
  const { g, d, P, knee } = c, T = d.torso, sw = d.shW, wa = d.waist;
  const hemY = L.kind === "kurta" ? Math.max(knee[0].y, knee[1].y) + 24 : L.kind === "coat" ? (c.root.y + Math.max(knee[0].y, knee[1].y)) / 2 + 10 : c.root.y + 10;
  const flare = L.kind === "kurta" ? 0.9 : L.kind === "coat" ? 0.55 : 0.2;
  const hl: V = { x: Math.min(knee[0].x, c.hip[0].x) - d.legW * flare, y: hemY }, hr: V = { x: Math.max(knee[1].x, c.hip[1].x) + d.legW * flare, y: hemY };
  const pts = { nl: P(-sw * 0.42, -T - 4), sl: P(-sw - 16, -T + 44), al: P(-wa - 2, -T + 150), wl: P(-wa + 4, -78), il: P(-wa - 8, -6), nr: P(sw * 0.42, -T - 4), sr: P(sw + 16, -T + 44), ar: P(wa + 2, -T + 150), wr: P(wa - 4, -78), ir: P(wa + 8, -6) };
  const mid: V = { x: (hl.x + hr.x) / 2, y: hemY + 14 };
  const body = pth(`M${sv(pts.nl)} Q${sv(P(-sw, -T + 6))} ${sv(pts.sl)} Q${sv(P(-wa - 10, -T + 90))} ${sv(pts.al)} L${sv(pts.wl)} Q${sv(P(-wa - 12, -40))} ${sv(pts.il)} L${sv(hl)} Q${sv(mid)} ${sv(hr)} L${sv(pts.ir)} Q${sv(P(wa + 12, -40))} ${sv(pts.wr)} L${sv(pts.ar)} Q${sv(P(wa + 10, -T + 90))} ${sv(pts.sr)} Q${sv(P(sw, -T + 6))} ${sv(pts.nr)} Q${sv(P(0, -T + 30))} ${sv(pts.nl)}Z`);
  ink(g, body, L.top); cel(g, body, L.topD, pts.ar.x + 50, (pts.ar.y + hemY) / 2, 90, 320, c.lean); gloss(g, body, pts.al.x + 60, pts.al.y - 40, 26, 80, 0.1, 0.25);
  g.save(); g.clip(body);
  // hem trim band
  g.strokeStyle = OUT; g.lineWidth = 22; g.beginPath(); g.moveTo(hl.x - 20, hl.y - 4); g.quadraticCurveTo(mid.x, mid.y - 4, hr.x + 20, hr.y - 4); g.stroke(); g.strokeStyle = L.trim; g.lineWidth = 12; g.stroke();
  // front placket down to the waist (kurta) or to the hem (coat, shirt)
  const p0 = P(0, -T + 30), p1 = L.kind === "kurta" ? P(0, -T + 170) : { x: mid.x, y: hemY };
  g.strokeStyle = OUT; g.lineWidth = 4; g.beginPath(); g.moveTo(p0.x, p0.y); g.lineTo(p1.x, p1.y); g.stroke();
  if (L.buttons) { const n = L.kind === "kurta" ? 3 : 5; for (let k = 0; k < n; k++) { const q = along(p0, p1, (k + 0.6) / (n + 0.4)); ink(g, ell(q.x + 10, q.y, 9, 9), L.buttons, 4); } }
  if (L.kind === "coat") { for (const sx of [-1, 1]) { const pk = P(sx * wa * 0.5, -40); ink(g, rect(pk.x - 34, pk.y, 68, 50), L.topD, 5); } }
  g.restore();
  // cummerbund sash or belt
  if (L.belt) { const b0 = P(-wa - 8, -80), b1 = P(wa + 8, -80); g.lineCap = "butt"; g.strokeStyle = OUT; g.lineWidth = L.kind === "shirt" ? 28 : 54; g.beginPath(); g.moveTo(b0.x, b0.y); g.lineTo(b1.x, b1.y); g.stroke(); g.strokeStyle = L.belt; g.lineWidth = L.kind === "shirt" ? 16 : 40; g.stroke();
    if (L.kind !== "shirt") { g.strokeStyle = "rgba(0,0,0,0.22)"; g.lineWidth = 4; for (const k of [-10, 6]) { g.beginPath(); g.moveTo(b0.x + 6, b0.y + k); g.lineTo(b1.x - 6, b1.y + k); g.stroke(); } const kn = P(wa * 0.55, -80); ink(g, pth(`M${kn.x} ${kn.y} L${kn.x + 14} ${kn.y + 70} L${kn.x - 18} ${kn.y + 66}Z`), L.belt, 7); }
    else { const bk = P(0, -80); ink(g, rect(bk.x - 14, bk.y - 12, 28, 24), "#C8C8D0", 5); } }
  if (L.pack) for (const sx of [-1, 1]) { const a = P(sx * sw * 0.5, -T + 2), b = P(sx * wa * 0.7, -T + 200); g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 26; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); g.strokeStyle = L.pack; g.lineWidth = 14; g.stroke(); }
};
/** sari: blouse top, a full skirt with a border, and the pallu drawn across the body from the right hip over the left shoulder */
const sariBody = (c: Ctx, L: Look) => {
  const { g, d, P } = c, Sr = L.sari!, T = d.torso, sw = d.shW, wa = d.waist;
  const kid = L.kind === "skirt";
  const hemY = 960, hl: V = { x: Math.min(c.ank[0].x, c.hip[0].x) - 62, y: hemY }, hr: V = { x: Math.max(c.ank[1].x, c.hip[1].x) + 62, y: hemY };
  const mid: V = { x: (hl.x + hr.x) / 2, y: hemY + 12 };
  const blouse = pth(`M${sv(P(-sw * 0.4, -T - 4))} Q${sv(P(-sw, -T + 6))} ${sv(P(-sw - 14, -T + 44))} Q${sv(P(-wa - 8, -T + 120))} ${sv(P(-wa, -T + 190))} L${sv(P(wa, -T + 190))} Q${sv(P(wa + 8, -T + 120))} ${sv(P(sw + 14, -T + 44))} Q${sv(P(sw, -T + 6))} ${sv(P(sw * 0.4, -T - 4))} Q${sv(P(0, -T + 30))} ${sv(P(-sw * 0.4, -T - 4))}Z`);
  ink(g, blouse, L.top); cel(g, blouse, L.topD, P(sw, -T + 120).x, P(0, -T + 120).y, 50, 90);
  const skirt = pth(`M${sv(P(-wa - 6, -T + 170))} Q${sv(P(-wa - 24, 0))} ${sv(hl)} Q${sv(mid)} ${sv(hr)} Q${sv(P(wa + 24, 0))} ${sv(P(wa + 6, -T + 170))} Q${sv(P(0, -T + 160))} ${sv(P(-wa - 6, -T + 170))}Z`);
  ink(g, skirt, Sr.c); cel(g, skirt, Sr.cD, hr.x - 10, (hemY + c.root.y) / 2, 70, 340);
  g.save(); g.clip(skirt);
  g.strokeStyle = OUT; g.lineWidth = 34; g.beginPath(); g.moveTo(hl.x - 20, hl.y - 6); g.quadraticCurveTo(mid.x, mid.y - 6, hr.x + 20, hr.y - 6); g.stroke(); g.strokeStyle = Sr.border; g.lineWidth = 24; g.stroke();
  g.strokeStyle = "rgba(0,0,0,0.18)"; g.lineWidth = 5; for (const k of [-0.25, 0, 0.25]) { const a = P(wa * k, -T + 200), b = { x: mid.x + (hr.x - hl.x) * k * 0.9, y: hemY - 20 }; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); }
  g.restore();
  if (kid) return;
  // pallu: a wide band from the right hip up across the chest to the left shoulder, border on its lower edge
  const a0 = P(wa + 10, -60), a1 = P(wa - 30, -10), b0 = P(-sw - 10, -T + 30), b1 = P(-sw + 70, -T - 6);
  const pal = pth(`M${sv(a0)} Q${sv(P(0, -T + 110))} ${sv(b0)} L${sv(b1)} Q${sv(P(sw * 0.3, -T + 130))} ${sv(a1)}Z`);
  ink(g, pal, Sr.c, 10); cel(g, pal, Sr.cD, P(sw * 0.4, -T + 160).x, P(0, -T + 160).y, 60, 40);
  g.save(); g.clip(pal); g.strokeStyle = Sr.border; g.lineWidth = 18; g.beginPath(); g.moveTo(a0.x, a0.y); g.quadraticCurveTo(P(0, -T + 110).x, P(0, -T + 110).y, b0.x, b0.y); g.stroke(); g.restore();
  g.lineWidth = 10; g.strokeStyle = OUT; g.stroke(pal);
};
const plainLeg = (c: Ctx, i: number, L: Look) => {
  const { g, d } = c, H = c.hip[i], K = c.knee[i], A = c.ank[i];
  if (L.legs === "dhoti") { tube(g, [H, K, along(K, A, 0.62)], d.legW * 1.25, L.low, L.lowD, d.legW * 1.1); tube(g, [along(K, A, 0.55), A], d.legW * 0.62, L.skin, L.shade); footShoe(c, i, L.shoe); }
  else if (L.legs === "shorts") { tube(g, [H, along(H, K, 1.05)], d.legW * 1.15, L.low, L.lowD); tube(g, [along(H, K, 1.0), K, A], d.legW * 0.66, L.skin, L.shade, d.legW * 0.6); footShoe(c, i, L.shoe); }
  else if (L.legs === "skirt") { tube(g, [H, K, A], d.legW * 0.7, L.skin, L.shade, d.legW * 0.6); footShoe(c, i, L.shoe); }
  else { tube(g, [H, K, A], d.legW, L.low, L.lowD, d.legW * 0.9); footShoe(c, i, L.shoe); }
};
export const costume = (L: Look): Costume => {
  const face: Face = { skin: L.skin, shade: L.shade, cheek: L.cheek, brow: L.hairD, browW: 18, neckW: L.d.headW * 0.36, lashes: L.lashes,
    collar: (g, cx, y) => {
      if (L.sari || L.kind === "skirt") { ink(g, pth(`M${cx - 66} ${y - 26} Q${cx} ${y + 26} ${cx + 66} ${y - 26} L${cx + 74} ${y + 6} Q${cx} ${y + 54} ${cx - 74} ${y + 6}Z`), L.top, 8); return; }
      if (L.kind === "shirt") { for (const s of [-1, 1]) ink(g, pth(`M${cx} ${y + 14} L${cx + s * 76} ${y - 22} L${cx + s * 88} ${y + 34} Z`), L.top, 9); return; }
      // band (mandarin) collar on kurta and coat
      const p = pth(`M${cx - 66} ${y - 30} Q${cx} ${y - 6} ${cx + 66} ${y - 30} L${cx + 70} ${y + 4} Q${cx} ${y + 34} ${cx - 70} ${y + 4}Z`); ink(g, p, L.trim, 8);
    } };
  const back = L.sari?.veil ? "veil" : L.back;
  const bare = L.sleeve ?? 0;
  return {
    face,
    back: (c) => { if (L.pack) { const { g, P } = c; const b = P(0, -c.d.torso + 150); const p = pth(`M${b.x - 110} ${b.y - 120} Q${b.x} ${b.y - 150} ${b.x + 110} ${b.y - 120} L${b.x + 120} ${b.y + 90} Q${b.x} ${b.y + 116} ${b.x - 120} ${b.y + 90}Z`); ink(g, p, L.pack, 10); } },
    headBack: (c, hc) => { const f = back ? HAIR_BACK[back] : undefined; if (f) f(c.g, hc.x, hc.y, c.d.headW, c.d.headH, back === "veil" ? L.sari!.c : L.hair, back === "veil" ? L.sari!.cD : L.hairD, c); },
    leg: (c, i) => plainLeg(c, i, L),
    body: (c) => (L.sari || L.kind === "skirt" ? sariBody(c, L) : tunicBody(c, L)),
    arm: (c, i) => { sleeveArm(c, i, L.top, L.topD, L.trim, L.skin, bare);
      if (L.bangles) { const m = along(c.el[i], c.wr[i], 0.86), a = Math.atan2(c.wr[i].y - c.el[i].y, c.wr[i].x - c.el[i].x) + Math.PI / 2; for (const k of [0, 1]) ink(c.g, ell(m.x + Math.cos(a - Math.PI / 2) * k * 10, m.y + Math.sin(a - Math.PI / 2) * k * 10, c.d.armW * 0.42 + 2, 6, a), L.bangles, 4); } },
    faceExtra: (c, hc, ex) => { if (L.beard) BEARD[L.beard](c.g, hc.x, hc.y, c.d.headW, c.d.headH, L.hair, L.hairD); if (L.specs) glasses(c.g, ex, hc.y - 18); if (L.dot) ink(c.g, ell(ex, hc.y - 92, 9, 9), "#D8283E", 0); },
    headTop: (c, hc) => {
      if (L.sari?.veil) { const g = c.g, w = c.d.headW; const p = pth(`M${hc.x - w - 30} ${hc.y + 20} C${hc.x - w - 44} ${hc.y - 210} ${hc.x + w + 44} ${hc.y - 210} ${hc.x + w + 30} ${hc.y + 20} L${hc.x + w + 6} ${hc.y + 10} Q${hc.x + w + 6} ${hc.y - 70} ${hc.x + w - 30} ${hc.y - 100} Q${hc.x} ${hc.y - 124} ${hc.x - w + 30} ${hc.y - 100} Q${hc.x - w - 6} ${hc.y - 70} ${hc.x - w - 6} ${hc.y + 10}Z`); ink(g, p, L.sari.c, 11); cel(g, p, L.sari.cD, hc.x + w + 20, hc.y - 40, 40, 140); g.save(); g.clip(p); g.strokeStyle = L.sari.border; g.lineWidth = 14; g.beginPath(); g.moveTo(hc.x - w - 8, hc.y + 14); g.quadraticCurveTo(hc.x - w, hc.y - 110, hc.x, hc.y - 114); g.quadraticCurveTo(hc.x + w, hc.y - 110, hc.x + w + 8, hc.y + 14); g.stroke(); g.restore(); return; }
      if (L.hat) { if (L.style === "side" || L.hat === "sunhat") HAIR_TOP.side(c.g, hc.x, hc.y, c.d.headW, c.d.headH, L.hair, L.hairD, c); HATS[L.hat](c.g, hc.x, hc.y, c.d.headW, L.hatC ?? "#E8283E", L.hatD ?? "#A8182A", !!L.badge); return; }
      const f = L.style ? HAIR_TOP[L.style] : undefined; if (f) f(c.g, hc.x, hc.y, c.d.headW, c.d.headH, L.hair, L.hairD, c);
    },
    props: (c) => { drawBothProp(c, c.p.propBoth); drawProp(c, c.p.propL, 0); drawProp(c, c.p.propR, 1); },
  };
};
void S; void d2r; void gloss;

/* ================= THE CAST ================= */
const FEM: Dims = { ...ADULT, shW: 98, waist: 102, armW: 46, legW: 54, headW: 130, headH: 134 };
const OLD: Dims = { ...ADULT, torso: 300, shW: 104, waist: 120 };
const TALL: Dims = { ...SLIM, thigh: 136, shin: 134, torso: 326 };
// skin tones: warm browns for the Indian cast, a lighter tone for the two Englishmen
const B1 = { skin: "#C8865A", shade: "#A0643C", cheek: "#E06A50" }, B2 = { skin: "#B87648", shade: "#8E5430", cheek: "#D8604A" }, B3 = { skin: "#D89A6A", shade: "#B0764A", cheek: "#EC7A5E" }, B4 = { skin: "#A86A40", shade: "#7E4A28", cheek: "#C85844" };
const E1 = { skin: "#F8D0B0", shade: "#DCA884", cheek: "#FF8A7A" }, E2 = { skin: "#F4C4A0", shade: "#D49C78", cheek: "#FF7E6E" };
const BLACK = { hair: "#2A2026", hairD: "#16101A" }, GREY = { hair: "#B8B4BC", hairD: "#7E7A86" };
const guard = (o: Partial<Look>): Look => ({ d: ADULT, ...B1, ...BLACK, beard: "mous", kind: "kurta", top: "#2456C8", topD: "#173A90", trim: "#F2C230", belt: "#E8283E", buttons: BRASS, low: "#F4F0E4", lowD: "#C8C2B0", legs: "trou", shoe: "#3A2414", hat: "pagri", hatC: "#E8283E", hatD: "#A8182A", badge: true, ...o });
const villager = (o: Partial<Look>): Look => ({ d: ADULT, ...B2, ...BLACK, beard: "mous", kind: "kurta", top: "#F08A24", topD: "#B85E10", trim: "#F4E0B0", low: "#F6F2E6", lowD: "#CFC8B4", legs: "dhoti", shoe: "#6A3A1A", hat: "pagri", hatC: "#F4F0E0", hatD: "#C8C0A8", ...o });
const woman = (o: Partial<Look>): Look => ({ d: FEM, ...B3, ...BLACK, back: "bun", style: "parted", lashes: true, kind: "sari", top: "#F2C230", topD: "#C8961A", trim: "#F2C230", low: "#000", lowD: "#000", legs: "skirt", shoe: "#6A3A1A", sleeve: 0.45, bangles: "#E8B83A", dot: true, sari: { c: "#E8283E", cD: "#A8182A", border: "#F2C230" }, ...o });
export const LOOKS: Record<string, Look> = {
  // ALLAN HUME (real; Commissioner of Inland Customs 1867-70): white coat, brass buttons, sola topee, full dark beard, cane
  hume: { d: BIG, ...E2, hair: "#4A3020", hairD: "#2E1C10", style: "side", beard: "full", kind: "coat", top: "#F8F6EE", topD: "#CFCBC0", trim: "#F8F6EE", buttons: GOLD, low: "#3A3A4A", lowD: "#24242E", legs: "trou", shoe: "#1E1A1A", hat: "topee", hatC: "#FBF8EE", hatD: "#D0CABA" },
  // the customs guards (three recolours: captain with a bigger moustache, plus two privates)
  guard: guard({}),
  guard2: guard({ ...B4, beard: "short", d: BIG }),
  guard3: guard({ ...B3, d: SLIM, beard: undefined, hatC: "#2456C8", hatD: "#173A90" }),
  // smugglers (generic villagers with salt sacks)
  smug1: villager({ d: TALL, top: "#1FAE6A", topD: "#12784A", hatC: "#F2C230", hatD: "#C8961A" }),
  smug2: villager({ ...B4, d: BIG, beard: "short", top: "#8A3AC8", topD: "#5E2290", hatC: "#F08A24", hatD: "#B85E10" }),
  smug3: villager({ ...B3, d: SLIM, top: "#E8283E", topD: "#A8182A", hatC: "#2EA8E8", hatD: "#1A78B0" }),
  smug4: villager({ ...B1, d: ADULT, beard: "full", top: "#F2C230", topD: "#C8961A", hatC: "#8A3AC8", hatD: "#5E2290" }),
  worker1: villager({ ...B2, d: SLIM, beard: undefined, top: "#F4F0E0", topD: "#C8C0A8", hatC: "#E8283E", hatD: "#A8182A" }),
  worker2: villager({ ...B4, d: ADULT, top: "#1FAE6A", topD: "#12784A", hatC: "#F4F0E0", hatD: "#C8C0A8" }),
  // villagers / extras
  farmer: villager({ ...B1, d: OLD, ...GREY, beard: "full" }),
  vendor: villager({ ...B3, top: "#2EA8E8", topD: "#1A78B0", hatC: "#E8283E", hatD: "#A8182A" }),
  womanRed: woman({}),
  womanTeal: woman({ ...B2, top: "#E8283E", topD: "#A8182A", sari: { c: "#14B8A8", cD: "#0A8478", border: "#F2C230", veil: true } }),
  womanGold: woman({ ...B4, top: "#2456C8", topD: "#173A90", sari: { c: "#FFB21E", cD: "#D08400", border: "#E8283E" } }),
  boy: villager({ d: KID, ...B3, beard: undefined, style: "short", hat: undefined, top: "#F2C230", topD: "#C8961A", trim: "#E8283E", legs: "shorts", low: "#2E7AE8", lowD: "#1A54B0" }),
  girl: woman({ d: KID, ...B2, back: "braid", style: "parted", kind: "skirt", top: "#14B8A8", topD: "#0A8478", sari: { c: "#E84A8A", cD: "#B02A64", border: "#F2C230" }, dot: false, sleeve: 0.5 }),
  // ROY MOXHAM (real; English writer who went looking for the hedge and found a remnant in 1998): shirt, sun hat, backpack, notebook
  writer: { d: TALL, ...E1, ...GREY, style: "side", kind: "shirt", top: "#7EC0EE", topD: "#4E90C8", trim: "#7EC0EE", belt: "#5A3A1A", buttons: "#F4F4F4", low: "#C8A870", lowD: "#9A7A44", legs: "trou", shoe: "#5A3A22", sleeve: 0.42, hat: "sunhat", hatC: "#7E9A4E", hatD: "#56702E", specs: true, pack: "#D8502A" },
};
const COS: Record<string, Costume> = Object.fromEntries(Object.entries(LOOKS).map(([k, l]) => [k, costume(l)]));
export const PEOPLE = Object.keys(LOOKS);
/** draw a rigged person in design space (600 x 1000 body box, feet on y 975; props may reach outside the box) */
export const person = (g: G, who: string, p: RigPose, t = 0) => drawRig(g, COS[who], p, LOOKS[who].d, t);

/* ================= THE CAMEL (quadruped, side view, head turned 3/4 to camera) ================= */
// Design space 1000 x 700, ground y 660, facing -1 = head to the left. Long-lashed, heavy-lidded, always chewing.
export type QPose = { x?: number; y?: number; face?: number; ph?: number; stride?: number; headA?: number; headY?: number; jaw?: number; chew?: number; expr?: "deadpan" | "smug" | "surprised" | "happy" | "worried" | "shout"; blink?: number; tail?: number; ear?: number; sq?: number; look?: number; air?: number; load?: boolean; kneel?: number };
const CAM = { body: "#E0A85A", bodyD: "#B47A34", leg: "#D89C50", legD: "#A86E2C", hoof: "#5A3A22", face: "#E8B468", faceD: "#B88038", muzzle: "#F0C890", lip: "#C88A48" };
export const quad = (g: G, sp: string, o: QPose, t = 0) => { if (sp === "camel") camel(g, o, t); };
export const camel = (g: G, o: QPose, t = 0) => {
  const C = CAM, face = o.face ?? -1, air = o.air ?? 0, kn = o.kneel ?? 0;
  const ground = 660, legU = 118 * (1 - kn * 0.55), legL = 116 * (1 - kn * 0.55), rx = 190, ry = 92;
  const bx = 500 + (o.x ?? 0), by = ground - (legU + legL - 4) - ry * 0.55 + (o.y ?? 0) - air;
  const ph = o.ph, stride = o.stride ?? 0;
  const hips = [{ x: bx + face * rx * 0.55, front: true }, { x: bx - face * rx * 0.62, front: false }];
  const legsDraw = (near: boolean) => {
    for (const hp of hips) {
      const phase = (ph ?? 0) + (hp.front ? 0 : Math.PI) + (near ? 0 : Math.PI);
      const off = ph === undefined ? 0 : Math.cos(phase) * stride * -face, lift = ph === undefined ? 0 : Math.max(0, Math.sin(phase)) * 30;
      const H = { x: hp.x + (near ? 0 : face * 22), y: by + ry * 0.5 }, F = { x: hp.x + (near ? 0 : face * 22) + off, y: ground - 12 - lift - air };
      const kx = hp.front ? face : -face;
      let dx = F.x - H.x, dy = F.y - H.y, dd = Math.hypot(dx, dy); const mx = legU + legL - 1; if (dd > mx) { dx *= mx / dd; dy *= mx / dd; dd = mx; }
      const base = Math.atan2(dy, dx), A = Math.acos(Math.max(-1, Math.min(1, (legU ** 2 + dd ** 2 - legL ** 2) / (2 * legU * dd))));
      const k1 = { x: H.x + Math.cos(base + A) * legU, y: H.y + Math.sin(base + A) * legU }, k2 = { x: H.x + Math.cos(base - A) * legU, y: H.y + Math.sin(base - A) * legU };
      const K = (k1.x - k2.x) * kx >= 0 ? k1 : k2, Fp = { x: H.x + dx, y: H.y + dy };
      tube(g, [H, K, Fp], 40, near ? C.leg : C.legD, near ? C.legD : undefined, 26);
      ink(g, ell(K.x, K.y, 22, 20), near ? C.leg : C.legD, 8); // knobbly knee
      g.save(); g.translate(Fp.x, Fp.y); ink(g, pth("M-30 -6 Q0 -16 30 -6 L36 16 L-36 16Z"), C.hoof, 8); g.restore();
    }
  };
  legsDraw(false);
  // tail with a dark tuft
  const tw = Math.sin(t / 6) * 0.3 + (o.tail ?? 0);
  g.save(); g.translate(bx - face * rx * 0.96, by - ry * 0.3); g.rotate(-face * (0.35 + tw)); g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 10 + LW * 2; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(-face * 10, 70, 0, 130); g.stroke(); g.strokeStyle = C.body; g.lineWidth = 10; g.stroke(); ink(g, ell(0, 140, 14, 24), "#5A3A22", 7); g.restore();
  legsDraw(true);
  // body + one big hump
  const sq = o.sq ?? 1, Rx = rx / Math.sqrt(sq), Ry = ry * sq;
  const hx0 = bx - face * 10, hTop = by - Ry - 92;
  const barrel = pth(`M${bx - Rx} ${by} C${bx - Rx} ${by - Ry * 1.25} ${bx + Rx} ${by - Ry * 1.25} ${bx + Rx} ${by} C${bx + Rx} ${by + Ry * 1.15} ${bx - Rx} ${by + Ry * 1.15} ${bx - Rx} ${by}Z`);
  const hump = pth(`M${hx0 - 130} ${by - Ry * 0.5} C${hx0 - 110} ${hTop - 20} ${hx0 + 110} ${hTop - 20} ${hx0 + 130} ${by - Ry * 0.5}Z`);
  g.lineJoin = "round"; g.strokeStyle = OUT; g.lineWidth = LW * 2; g.stroke(hump); g.stroke(barrel); g.fillStyle = C.body; g.fill(hump); g.fill(barrel);

  cel(g, barrel, C.bodyD, bx, by + Ry * 0.95, Rx * 1.1, Ry * 0.5); gloss(g, hump, hx0 - 30, hTop + 30, 44, 16, -0.3, 0.4);
  // salt sacks slung over a saddle cloth
  if (o.load) { const sc = pth(`M${hx0 - 112} ${by - Ry * 0.4} Q${hx0} ${hTop + 40} ${hx0 + 112} ${by - Ry * 0.4} L${hx0 + 104} ${by + 14} L${hx0 - 104} ${by + 14}Z`); ink(g, sc, "#E8283E", 9); g.save(); g.clip(sc); g.strokeStyle = "#F2C230"; g.lineWidth = 12; g.beginPath(); g.moveTo(hx0 - 120, by - 4); g.lineTo(hx0 + 120, by - 4); g.stroke(); g.restore(); sack(g, hx0 - 70, by + 46, 0.62, 0.12); sack(g, hx0 + 66, by + 50, 0.58, -0.1); }
  // neck: long and curving up-forward, then the head
  const k = 1, hA = d2r(o.headA ?? 0), Hx = bx + face * (Rx + 150), Hy = by - Ry - 120 + (o.headY ?? 0);
  const n0 = { x: bx + face * Rx * 0.62, y: by - Ry * 0.6 }, n1 = { x: bx + face * Rx * 0.92, y: by + Ry * 0.2 };
  const nk = pth(`M${n0.x} ${n0.y} Q${Hx - face * 40} ${by - Ry} ${Hx - face * 34} ${Hy + 10} L${Hx + face * 46} ${Hy + 60} Q${Hx + face * 20} ${by + 20} ${n1.x} ${n1.y}Z`);
  ink(g, nk, C.body); cel(g, nk, C.bodyD, Hx + face * 30, Hy + 90, 40, 80);
  g.save(); g.translate(Hx, Hy); g.rotate(hA * face); g.scale(k, k);
  const e = o.expr ?? "deadpan", chew = o.chew ?? 0, jaw = Math.max(o.jaw ?? 0, e === "shout" ? 0.8 : 0), look = o.look ?? face * 0.5;
  // small round ears
  for (const s of [-1, 1]) { const ear = ell(s * 72, -72, 22, 30, s * 0.5 + (o.ear ?? 0)); ink(g, ear, C.face, 8); cel(g, ear, "#C87A5A", s * 72, -66, 10, 16); }
  // head: tall rounded skull, long soft muzzle below
  const hd = pth("M-74 -50 C-80 -120 80 -120 74 -50 C72 0 64 40 60 70 C58 130 30 150 0 150 C-30 150 -58 130 -60 70 C-64 40 -72 0 -74 -50Z"); ink(g, hd, C.face); cel(g, hd, C.faceD, 60, 40, 26, 110); gloss(g, hd, -30, -80, 30, 12, -0.3, 0.3);
  // tuft of hair on top
  const tf = pth("M-40 -98 Q-46 -136 -14 -126 Q-4 -152 20 -132 Q46 -144 46 -108 Q20 -96 -40 -98Z"); ink(g, tf, "#C8883A", 8);
  // muzzle + big lips, the lower lip chewing side to side
  const cx = Math.sin(t / 3.2) * 10 * chew;
  const mz = ell(0, 112, 58, 42); ink(g, mz, C.muzzle, 10);
  for (const s of [-1, 1]) { g.strokeStyle = OUT; g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); g.moveTo(s * 14, 92); g.quadraticCurveTo(s * 26, 86, s * 30, 98); g.stroke(); }
  if (jaw > 0.05) { const m = pth(`M-44 128 Q0 ${120} 44 128 Q40 ${148 + jaw * 60} 0 ${152 + jaw * 64} Q-40 ${148 + jaw * 60} -44 128Z`); ink(g, m, "#7a1426", 9); g.save(); g.clip(m); g.fillStyle = "#f4f0ea"; g.fillRect(-44, 118, 88, 16); g.fillStyle = "#e8506a"; g.beginPath(); g.ellipse(0, 150 + jaw * 62, 24, 14, 0, 0, 7); g.fill(); g.restore(); }
  else { const lip = pth(`M${-40 + cx} 136 Q${cx} ${158} ${40 + cx} 136 Q${36 + cx} 166 ${cx} 170 Q${-36 + cx} 166 ${-40 + cx} 136Z`); ink(g, lip, C.lip, 8); g.strokeStyle = OUT; g.lineWidth = 7; g.beginPath(); if (e === "smug" || e === "happy") { g.moveTo(-36, 132); g.quadraticCurveTo(10, 146, 40, 124); } else { g.moveTo(-36, 132); g.lineTo(36, 132); } g.stroke(); }
  // eyes: big, glossy, heavy-lidded, with long lashes
  for (const s of [-1, 1]) {
    const x = s * 36 + look * 6, y = -40, big = e === "surprised" ? 1.2 : 1, ey = ell(x, y, 28 * big, 32 * big);
    if ((o.blink ?? 0) > 0.5) { g.strokeStyle = OUT; g.lineWidth = 8; g.beginPath(); g.arc(x, y - 10, 24, Math.PI * 0.2, Math.PI * 0.8); g.stroke(); continue; }
    ink(g, ey, "#ffffff", 8); g.fillStyle = "#17121c"; g.beginPath(); g.ellipse(x + look * 10, y + 6, 13, 16, 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(x + look * 10 - 5, y - 2, 5, 0, 7); g.fill();
    const lid = e === "deadpan" ? 28 : e === "smug" ? 24 : e === "worried" ? 12 : e === "happy" ? 14 : 0;
    const ly = y - 34 + lid;
    if (lid) { g.save(); g.clip(ey); g.fillStyle = C.face; g.beginPath(); g.moveTo(x - 34, y - 50); g.lineTo(x + 34, y - 50); g.lineTo(x + 34, ly); g.lineTo(x - 34, ly); g.fill(); g.restore(); g.lineWidth = 8; g.strokeStyle = OUT; g.stroke(ey); g.beginPath(); g.moveTo(x - 30, ly); g.lineTo(x + 30, ly); g.stroke(); }
    // lashes off the lid line
    const lashY = lid ? ly : y - 30; g.strokeStyle = OUT; g.lineWidth = 6; g.lineCap = "round"; for (const q of [-18, -2, 14]) { g.beginPath(); g.moveTo(x + q, lashY); g.lineTo(x + q * 1.5 + s * 4, lashY + (lid ? 18 : -18)); g.stroke(); }
    const b = e === "worried" ? [-10, 10] : e === "surprised" ? [-16, -16] : e === "smug" || e === "deadpan" ? [6, -4] : e === "shout" ? [12, -8] : [0, 0];
    g.strokeStyle = "#8A5A22"; g.lineWidth = 10; g.beginPath(); g.moveTo(x - s * 22, y - 58 + b[0]); g.lineTo(x + s * 24, y - 58 + b[1]); g.stroke();
  }
  g.restore();
};
export type { Expr };
void add;
