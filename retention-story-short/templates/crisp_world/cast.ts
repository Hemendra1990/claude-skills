// "Gaon ki bus ka anokha safar": the village-bus film cast, on the skeletal rig (rig.ts). All invented characters.
import { G, Expr, OUT, LW, ink, cel, gloss, ell, pth, rect, d2r, Face, glasses } from "./kit";
import { pattern, sash, epaulettes, necklace, Pattern } from "./ornament";
import { Costume, Ctx, Dims, ADULT, BIG, SLIM, KID, RigPose, drawRig, sleeveArm, footShoe, tube, handFrame, V, along } from "./rig";

export const GOLD = "#F2C230", GOLD_D = "#B88A14", BRASS = "#E8B83A";
const add = (a: V, b: V): V => ({ x: a.x + b.x, y: a.y + b.y });
const sv = (v: V) => `${v.x} ${v.y}`;

/* ================= PROPS ================= */
/** the "raincoat": a washable yellow cover for the foot of a steel hanger (also carried by the fitters) */
export const raincoat = (g: G, x: number, y: number, s = 1) => {
  g.save(); g.translate(x, y); g.scale(s, s);
  const b = pth("M-70 -90 Q0 -110 70 -90 L120 110 Q0 140 -120 110Z"); ink(g, b, "#FFD21E", 11); cel(g, b, "#D8A000", 80, 40, 50, 120); gloss(g, b, -40, -10, 16, 70, 0.2, 0.4);
  const col = pth("M-78 -96 Q0 -124 78 -96 L84 -64 Q0 -84 -84 -64Z"); ink(g, col, "#FFE46A", 9);
  g.strokeStyle = OUT; g.lineWidth = 5; g.beginPath(); g.moveTo(0, -78); g.lineTo(0, 124); g.stroke();
  for (const k of [-20, 36]) ink(g, ell(16, k, 11, 11), "#F8F4E8", 5);
  g.restore();
};
const pole = (g: G, a: V, b: V, w: number, col: string, band?: string) => {
  g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = w + LW * 2; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke();
  g.strokeStyle = col; g.lineWidth = w; g.stroke();
  if (band) for (const k of [0.04, 0.96]) { const m = along(a, b, k); g.strokeStyle = band; g.lineWidth = w + 6; g.beginPath(); g.moveTo(m.x - (b.x - a.x) * 0.02, m.y - (b.y - a.y) * 0.02); g.lineTo(m.x + (b.x - a.x) * 0.02, m.y + (b.y - a.y) * 0.02); g.stroke(); }
};
const book = (g: G, x: number, y: number, ang: number) => { g.save(); g.translate(x, y); g.rotate(ang); const p = rect(-56, -10, 112, 80); ink(g, p, "#F8F4E8", 8); ink(g, rect(-56, -10, 10, 80), "#2E6AC8", 6); g.strokeStyle = "#8A90A8"; g.lineWidth = 4; for (let k = 8; k < 64; k += 14) { g.beginPath(); g.moveTo(-36, k); g.lineTo(44, k); g.stroke(); } g.restore(); };
const lantern = (g: G, x: number, y: number) => { g.strokeStyle = OUT; g.lineWidth = 6; g.beginPath(); g.arc(x, y + 20, 22, Math.PI, 0); g.stroke(); const b = pth(`M${x - 30} ${y + 30} L${x + 30} ${y + 30} L${x + 26} ${y + 110} L${x - 26} ${y + 110}Z`); ink(g, b, "#FFD86A", 8); gloss(g, b, x - 8, y + 60, 8, 28, 0, 0.6); ink(g, rect(x - 36, y + 104, 72, 16), "#5A4A3A", 6); ink(g, rect(x - 32, y + 22, 64, 12), "#5A4A3A", 6); };
/** small story props are drawn a third larger so they read on a phone (user: "objects clearly visible") */
const BIGP = new Set(["tiffin", "phone", "banana", "bananas", "torn", "slip", "rulebook", "cap", "file"]);
const drawProp = (c: Ctx, name: string | undefined, i: number) => {
  if (!name) return; const g = c.g; const { hc, ang } = handFrame(c, i); const s = i ? 1 : -1;
  const big = BIGP.has(name); if (big) { g.save(); g.translate(hc.x, hc.y); g.scale(1.6, 1.6); g.translate(-hc.x, -hc.y); }
  if (name === "cane") pole(g, { x: hc.x, y: hc.y - 20 }, { x: hc.x + s * 40, y: 972 }, 12, "#6A3A1A", GOLD);
  if (name === "umbrella") {
    const a = { x: hc.x + s * 3, y: hc.y + 20 }, b = { x: hc.x + s * 30, y: 940 };
    pole(g, { x: hc.x, y: hc.y - 30 }, { x: b.x, y: 972 }, 8, "#2A2630");
    const p = pth(`M${a.x - 22} ${a.y} Q${(a.x + b.x) / 2 - 40} ${(a.y + b.y) / 2} ${b.x} ${b.y} Q${(a.x + b.x) / 2 + 40} ${(a.y + b.y) / 2} ${a.x + 22} ${a.y}Z`); ink(g, p, "#2A2630", 8);
    g.strokeStyle = "rgba(255,255,255,0.28)"; g.lineWidth = 4; g.beginPath(); g.moveTo(a.x, a.y + 10); g.lineTo(b.x, b.y - 20); g.stroke();
    const hk = pth(`M${hc.x} ${hc.y - 30} q0 -40 ${s * 26} -40 q${s * 24} 0 ${s * 24} 22`); g.strokeStyle = OUT; g.lineWidth = 18; g.lineCap = "round"; g.stroke(hk); g.strokeStyle = "#8A5A2A"; g.lineWidth = 8; g.stroke(hk);
  }
  if (name === "book") book(g, hc.x, hc.y - 10, ang + Math.PI);
  if (name === "lantern") lantern(g, hc.x, hc.y + 10);
  if (name === "briefcase") { g.strokeStyle = OUT; g.lineWidth = 8; g.beginPath(); g.arc(hc.x, hc.y + 28, 22, Math.PI, 0); g.stroke(); const b = rect(hc.x - 78, hc.y + 28, 156, 112); ink(g, b, "#8A5226", 10); cel(g, b, "#5E3414", hc.x + 60, hc.y + 104, 60, 50); ink(g, rect(hc.x - 14, hc.y + 28, 28, 26), BRASS, 5); }
  if (name === "clipboard") { g.save(); g.translate(hc.x, hc.y - 24); g.rotate(s * -0.12); ink(g, rect(-66, -96, 132, 176), "#9A6A3A", 9); ink(g, rect(-52, -78, 104, 146), "#FBF8EE", 5); ink(g, rect(-26, -108, 52, 26), "#C8CCD8", 6); g.strokeStyle = "#8A90A8"; g.lineWidth = 5; for (let k = 0; k < 5; k++) { g.beginPath(); g.moveTo(-38, -50 + k * 24); g.lineTo(38 - (k % 2) * 20, -50 + k * 24); g.stroke(); } g.restore(); }
  if (name === "caliper") { g.save(); g.translate(hc.x, hc.y - 6); g.rotate(s * 0.08); ink(g, rect(-130, -15, 260, 30), "#D4D8E4", 8); g.strokeStyle = OUT; g.lineWidth = 3; for (let k = -110; k <= 110; k += 20) { g.beginPath(); g.moveTo(k, -15); g.lineTo(k, -1); g.stroke(); } ink(g, pth("M-130 15 L-130 104 L-104 104 L-92 15Z"), "#D4D8E4", 8); ink(g, pth("M-44 -24 L26 -24 L26 24 L-12 24 L-26 104 L-50 104Z"), "#F2C230", 8); g.restore(); }
  if (name === "clicker") { const b = ell(hc.x, hc.y - 8, 42, 42); ink(g, rect(hc.x + s * 26 - 11, hc.y - 60, 22, 26), "#8A90A8", 6); ink(g, b, "#D4D8E4", 9); gloss(g, b, hc.x - 14, hc.y - 26, 14, 8, -0.4, 0.6); ink(g, rect(hc.x - 26, hc.y - 20, 52, 22), "#17121c", 4); g.fillStyle = "#F4F0E0"; for (let k = 0; k < 4; k++) g.fillRect(hc.x - 23 + k * 12, hc.y - 17, 9, 16); }
  if (name === "hammer") { g.save(); g.translate(hc.x, hc.y); g.rotate(ang); pole(g, { x: 0, y: -34 }, { x: 0, y: 150 }, 16, "#9A6A3A"); const h = rect(-62, 138, 124, 60); ink(g, h, "#6A7084", 10); cel(g, h, "#444A5C", 44, 180, 40, 30); g.restore(); }
  if (name === "leaf") { const x = hc.x, y = hc.y - 40; const p = pth(`M${x - 46} ${y - 26} Q${x} ${y - 66} ${x + 46} ${y - 26} L${x} ${y + 46}Z`); ink(g, p, "#2EA84A", 9); cel(g, p, "#1A7A30", x + 28, y, 24, 50); g.strokeStyle = "#1A7A30"; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y - 46); g.lineTo(x, y + 30); g.stroke(); ink(g, ell(x, y - 30, 9, 9), "#E8283E", 5); }
  if (name === "tiffin") { const x = hc.x, y = hc.y + 34; g.strokeStyle = OUT; g.lineWidth = 15; g.lineJoin = "round"; g.beginPath(); g.moveTo(x - 52, y + 150); g.lineTo(x - 52, y - 8); g.quadraticCurveTo(x, y - 40, x + 52, y - 8); g.lineTo(x + 52, y + 150); g.stroke(); g.strokeStyle = "#E8283E"; g.lineWidth = 8; g.stroke();
    for (let k = 0; k < 3; k++) { const t = pth(`M${x - 44} ${y + 14 + k * 46} Q${x} ${y + 4 + k * 46} ${x + 44} ${y + 14 + k * 46} L${x + 44} ${y + 54 + k * 46} Q${x} ${y + 64 + k * 46} ${x - 44} ${y + 54 + k * 46}Z`); ink(g, t, k === 1 ? "#F2C230" : "#E6ECF6", 8); cel(g, t, k === 1 ? "#C8961A" : "#9AA2B8", x + 40, y + 40 + k * 46, 20, 30); gloss(g, t, x - 22, y + 30 + k * 46, 8, 14, 0, 0.8); } }
  if (name === "phone") { g.save(); g.translate(hc.x, hc.y - 34); g.rotate(s * 0.12); const f = pth("M-40 -74 Q-40 -86 -28 -86 L28 -86 Q40 -86 40 -74 L40 74 Q40 86 28 86 L-28 86 Q-40 86 -40 74Z"); ink(g, f, "#2A2630", 9); ink(g, rect(-30, -70, 60, 124), "#5AC8F0", 0); gloss(g, f, -12, -40, 10, 30, 0.3, 0.5); ink(g, ell(0, 70, 7, 7), "#8A90A8", 0); g.restore(); }
  if (name === "banana") { g.save(); g.translate(hc.x, hc.y - 10); g.rotate(s * 0.5); const b = pth("M-70 -30 Q-10 40 76 -4 Q84 -2 80 10 Q-6 86 -84 -18 Q-86 -32 -70 -30Z"); ink(g, b, "#FFD21E", 9); cel(g, b, "#D09A00", 10, 50, 70, 22, -0.2); ink(g, rect(-90, -36, 16, 18), "#6A4A1A", 5); g.restore(); }
  if (name === "bananas") { for (const k of [-1, 0, 1]) { g.save(); g.translate(hc.x + k * 6, hc.y - 6); g.rotate(s * 0.5 + k * 0.34); const b = pth("M-70 -30 Q-10 40 76 -4 Q84 -2 80 10 Q-6 86 -84 -18 Q-86 -32 -70 -30Z"); ink(g, b, "#FFD21E", 9); cel(g, b, "#D09A00", 10, 50, 70, 22, -0.2); g.restore(); } ink(g, rect(hc.x - s * 74 - 12, hc.y - 50, 24, 26), "#6A4A1A", 6); }
  if (name === "torn") { g.save(); g.translate(hc.x, hc.y - 40); g.rotate(s * 0.25); const f = pth(`M-58 -80 L58 -80 L58 60 L34 44 L14 70 L-8 46 L-30 72 L-58 50Z`); ink(g, f, "#FBF8EE", 9); g.strokeStyle = "#8A90A8"; g.lineWidth = 5; for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(-40, -58 + k * 24); g.lineTo(40, -58 + k * 24); g.stroke(); } g.strokeStyle = "#C8201E"; g.lineWidth = 7; g.strokeRect(-36, -70, 44, 22); g.restore(); }
  if (name === "slip") { g.save(); g.translate(hc.x, hc.y - 50); g.rotate(s * -0.12); const f = rect(-62, -84, 124, 156); ink(g, f, "#FF9AB8", 9); g.strokeStyle = "#A8284E"; g.lineWidth = 6; for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(-42, -56 + k * 26); g.lineTo(42, -56 + k * 26); g.stroke(); } g.lineWidth = 11; g.lineCap = "round"; g.beginPath(); g.moveTo(-28, 22); g.lineTo(28, 58); g.moveTo(28, 22); g.lineTo(-28, 58); g.stroke(); g.restore(); }
  if (name === "rulebook") { g.save(); g.translate(hc.x, hc.y - 40); g.rotate(s * -0.1); const f = rect(-70, -96, 140, 180); ink(g, f, "#1FAE6A", 10); cel(g, f, "#12784A", 60, 40, 30, 90); ink(g, rect(-70, -96, 18, 180), "#12784A", 5); ink(g, ell(8, -4, 22, 20), "#FBF8EE", 0); for (const [dx, dy] of [[-18, -34], [0, -44], [18, -42], [34, -28]] as const) ink(g, ell(8 + dx - 4, -4 + dy, 8, 10), "#FBF8EE", 0); g.restore(); }
  if (name === "leash") { const a = { x: hc.x, y: hc.y }, b = { x: hc.x + s * 250, y: hc.y + 40 }; g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 15; g.beginPath(); g.moveTo(a.x, a.y); g.quadraticCurveTo((a.x + b.x) / 2, a.y + 120, b.x, b.y); g.stroke(); g.strokeStyle = "#E8283E"; g.lineWidth = 7; g.stroke(); }
  if (name === "cap") HATS.cap(g, hc.x, hc.y + 176, 96, "#22305A", "#141E3E", true);
  if (name === "stop") { pole(g, { x: hc.x, y: hc.y + 44 }, { x: hc.x, y: hc.y - 150 }, 14, "#F4F0E4"); const d = ell(hc.x, hc.y - 232, 100, 100); ink(g, d, "#E8283E", 12); gloss(g, d, hc.x - 34, hc.y - 270, 30, 16, -0.4, 0.3); ink(g, rect(hc.x - 64, hc.y - 252, 128, 40), "#FFFFFF", 6); }
  if (name === "paddle") { pole(g, { x: hc.x, y: hc.y + 30 }, { x: hc.x, y: hc.y - 90 }, 12, "#9A6A3A"); const d = ell(hc.x, hc.y - 150, 70, 70); ink(g, d, "#FFD21E", 11); gloss(g, d, hc.x - 22, hc.y - 176, 22, 12, -0.4, 0.4); }
  if (name === "brick") { const b = rect(hc.x - 84, hc.y - 96, 168, 88); ink(g, b, "#E0603E", 11); cel(g, b, "#A83A22", hc.x + 60, hc.y - 30, 50, 26); gloss(g, b, hc.x - 40, hc.y - 78, 30, 8, 0, 0.3); for (const k of [-44, 0, 44]) ink(g, ell(hc.x + k, hc.y - 52, 13, 13), "#A83A22", 5); }
  if (name === "bat") { g.save(); g.translate(hc.x, hc.y); g.rotate(ang + s * 0.25); ink(g, rect(-10, -50, 20, 90), "#2456C8", 7); const bl = pth("M-30 36 L30 36 L34 240 Q0 262 -34 240Z"); ink(g, bl, "#F0D49A", 10); cel(g, bl, "#C8A462", 26, 150, 14, 110); g.restore(); }
  if (name === "telescope") { g.save(); g.translate(hc.x, hc.y - 6); g.rotate(s * -0.06); ink(g, rect(s > 0 ? -40 : -200, -22, 240, 44), BRASS, 9); ink(g, rect(s > 0 ? 150 : -230, -30, 80, 60), GOLD, 9); ink(g, rect(s > 0 ? 40 : -52, -27, 12, 54), GOLD_D, 0); const le = ell(s * 232, 0, 12, 30); ink(g, le, "#9ADCF8", 7); g.restore(); }
  if (name === "plan") { g.save(); g.translate(hc.x, hc.y - 30); g.rotate(s * -0.1); const pp = rect(-92, -110, 184, 170); ink(g, pp, "#3E7BD8", 9); g.strokeStyle = "#EAF2FF"; g.lineWidth = 5; g.beginPath(); for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2 + 0.39, b = ((k + 1) / 8) * Math.PI * 2 + 0.39; g.moveTo(Math.cos(a) * 58, -26 + Math.sin(a) * 58); g.lineTo(Math.cos(b) * 58, -26 + Math.sin(b) * 58); } g.stroke(); ink(g, rect(-100, -124, 200, 22), "#F4F0E4", 6); ink(g, rect(-100, 50, 200, 22), "#F4F0E4", 6); g.restore(); }
  if (name === "tower") { const x = hc.x, y = hc.y - 16; g.save(); g.translate(x, y); g.scale(1.45, 1.45); g.translate(-x, -y); ink(g, rect(x - 62, y - 10, 124, 26), "#8A90A8", 8); const tw = rect(x - 44, y - 270, 88, 262); ink(g, tw, "#7ED0F4", 10); cel(g, tw, "#3E9AC8", x + 30, y - 130, 18, 140); g.fillStyle = "#EAF8FF"; for (let r = 0; r < 7; r++) for (const c of [-26, 6]) g.fillRect(x + c, y - 252 + r * 34, 20, 20); ink(g, rect(x - 8, y - 310, 16, 40), "#8A90A8", 6); g.restore(); }
  if (name === "camera") { const x = hc.x, y = hc.y - 20; const b = rect(x - 62, y - 40, 124, 84); ink(g, b, "#2A2630", 9); ink(g, rect(x - 40, y - 58, 44, 20), "#2A2630", 7); const l = ell(x + 6, y + 2, 34, 34); ink(g, l, "#8A90A8", 8); ink(g, ell(x + 6, y + 2, 18, 18), "#9ADCF8", 5); }
  if (name === "tickets") { g.save(); g.translate(hc.x, hc.y - 26); g.rotate(s * -0.15); for (const k of [2, 1, 0]) ink(g, rect(-44 + k * 9, -84 - k * 7, 88, 120), k ? "#FFD0E4" : "#FF8AC0", 7); g.strokeStyle = "#B02A64"; g.lineWidth = 5; for (const y of [-58, -34, -10]) { g.beginPath(); g.moveTo(-28, y); g.lineTo(28, y); g.stroke(); } g.restore(); }
  if (name === "collar") { const x = hc.x, y = hc.y + 44; g.strokeStyle = OUT; g.lineWidth = 34; g.beginPath(); g.ellipse(x, y, 54, 40, 0, 0, 7); g.stroke(); g.strokeStyle = "#E8283E"; g.lineWidth = 20; g.stroke(); ink(g, rect(x - 15, y + 28, 30, 26), BRASS, 5); ink(g, ell(x, y + 76, 16, 16), GOLD, 5); }
  if (name === "potli") { const x = hc.x, y = hc.y + 70; const b = pth(`M${x - 84} ${y} C${x - 96} ${y - 80} ${x + 96} ${y - 80} ${x + 84} ${y} C${x + 90} ${y + 70} ${x - 90} ${y + 70} ${x - 84} ${y}Z`); ink(g, b, "#FBF8EE", 10); cel(g, b, "#CFC8B4", x + 60, y + 20, 40, 50); g.fillStyle = "#E8283E"; for (const [dx, dy] of [[-40, -10], [10, -30], [40, 14], [-10, 26]]) { g.beginPath(); g.arc(x + dx, y + dy, 8, 0, 7); g.fill(); } for (const k of [-1, 1]) ink(g, pth(`M${x} ${y - 58} L${x + k * 46} ${y - 104} L${x + k * 20} ${y - 50}Z`), "#FBF8EE", 8); }
  if (name === "biscuit") { const b = ell(hc.x, hc.y - 14, 34, 34); ink(g, b, "#E8B46A", 8); g.fillStyle = "#A8743A"; for (const [dx, dy] of [[-12, -10], [12, -8], [0, 10], [-14, 12], [14, 12]]) { g.beginPath(); g.arc(hc.x + dx, hc.y - 14 + dy, 4, 0, 7); g.fill(); } }
  if (name === "chai") { const x = hc.x, y = hc.y - 20; const gl = pth(`M${x - 30} ${y - 46} L${x + 30} ${y - 46} L${x + 22} ${y + 40} L${x - 22} ${y + 40}Z`); ink(g, gl, "#EAF4FA", 8); g.save(); g.clip(gl); g.fillStyle = "#C87A3A"; g.fillRect(x - 40, y - 26, 80, 80); g.restore(); g.lineWidth = 8; g.strokeStyle = OUT; g.stroke(gl); }
  if (name === "bag") { const x = hc.x, y = hc.y + 30; g.strokeStyle = OUT; g.lineWidth = 9; g.beginPath(); g.arc(x, y + 4, 26, Math.PI, 0); g.stroke(); const b = pth(`M${x - 74} ${y + 4} Q${x} ${y - 14} ${x + 74} ${y + 4} L${x + 80} ${y + 128} Q${x} ${y + 144} ${x - 80} ${y + 128}Z`); ink(g, b, "#2456C8", 10); cel(g, b, "#173A90", x + 60, y + 90, 40, 60); ink(g, rect(x - 44, y + 56, 88, 50), "#FFD21E", 7); }
  if (name === "twig") { g.save(); g.translate(hc.x, hc.y); g.rotate(s * 0.5); pole(g, { x: 0, y: 40 }, { x: 0, y: -150 }, 12, "#8A5A2A"); for (const [dx, dy, r] of [[-30, -110, -0.7], [30, -70, 0.7], [-28, -30, -0.7], [0, -160, 0]] as const) { g.save(); g.translate(dx, dy); g.rotate(r); const lf = ell(0, 0, 18, 36); ink(g, lf, "#3EC24A", 6); g.restore(); } g.restore(); }
  if (name === "lens") { g.save(); g.translate(hc.x, hc.y - 10); g.rotate(s * 0.5); pole(g, { x: 0, y: 30 }, { x: 0, y: -60 }, 16, "#3A2A1A"); const r = ell(0, -128, 74, 74); ink(g, r, "#BFEAFF", 14); gloss(g, r, -24, -154, 26, 12, -0.5, 0.7); g.strokeStyle = BRASS; g.lineWidth = 7; g.beginPath(); g.arc(0, -128, 66, 0, 7); g.stroke(); g.restore(); }
  if (name === "file") { g.save(); g.translate(hc.x, hc.y - 30); g.rotate(s * -0.1); const f = rect(-78, -104, 156, 196); ink(g, f, "#E8B86A", 10); cel(g, f, "#B8823A", 60, 60, 40, 70); ink(g, rect(-78, -124, 70, 24), "#E8B86A", 8); ink(g, rect(-50, -70, 100, 44), "#FBF8EE", 5); g.strokeStyle = "#C8201E"; g.lineWidth = 8; g.strokeRect(-44, 4, 88, 40); g.beginPath(); g.moveTo(-30, 24); g.lineTo(30, 24); g.stroke(); g.restore(); }
  if (name === "stamp") { const x = hc.x, y = hc.y + 6; ink(g, rect(x - 20, y - 70, 40, 60), "#8A5226", 8); ink(g, ell(x, y - 78, 30, 22), "#6E3E1A", 8); ink(g, rect(x - 46, y - 14, 92, 34), "#3A2A1A", 8); ink(g, rect(x - 40, y + 18, 80, 10), "#C8201E", 4); }
  if (name === "keys") { const x = hc.x, y = hc.y + 20; g.strokeStyle = OUT; g.lineWidth = 16; g.beginPath(); g.arc(x, y, 30, 0, 7); g.stroke(); g.strokeStyle = "#C8CCD8"; g.lineWidth = 7; g.stroke(); for (const k of [-1, 0, 1]) { g.save(); g.translate(x, y + 30); g.rotate(k * 0.45); ink(g, rect(-7, 0, 14, 74), BRASS, 6); ink(g, rect(7, 44, 16, 10), BRASS, 5); ink(g, rect(7, 60, 12, 10), BRASS, 5); g.restore(); } }
  if (name === "cash") { g.save(); g.translate(hc.x, hc.y - 30); for (const k of [-1, 0, 1]) { g.save(); g.rotate(k * 0.36 + s * 0.1); const b = rect(-34, -128, 68, 128); ink(g, b, k ? "#6EDC8A" : "#3EC86A", 7); ink(g, ell(0, -64, 17, 22), "#EAFFF0", 4); g.restore(); } g.restore(); }
  if (name === "seed") { const x = hc.x, y = hc.y - 6; const b = pth(`M${x - 62} ${y - 20} L${x + 62} ${y - 20} Q${x + 54} ${y + 44} ${x} ${y + 46} Q${x - 54} ${y + 44} ${x - 62} ${y - 20}Z`); for (let k = 0; k < 9; k++) ink(g, ell(x - 44 + k * 11, y - 26 - (k % 3) * 7, 9, 7), "#F2C230", 4); ink(g, b, "#E8283E", 9); gloss(g, b, x - 26, y, 14, 8, -0.3, 0.4); }
  if (name === "flag") { pole(g, { x: hc.x, y: hc.y + 40 }, { x: hc.x, y: hc.y - 250 }, 12, "#F4F0E4"); const w = Math.sin(c.t / 3) * 10; const f = pth(`M${hc.x} ${hc.y - 250} Q${hc.x + s * 80} ${hc.y - 270 + w} ${hc.x + s * 170} ${hc.y - 246} L${hc.x + s * 170} ${hc.y - 140} Q${hc.x + s * 80} ${hc.y - 164 + w} ${hc.x} ${hc.y - 144}Z`); ink(g, f, "#FBFBF4", 9); g.save(); g.clip(f); g.fillStyle = "#17121c"; for (let r = 0; r < 4; r++) for (let q = 0; q < 6; q++) if ((r + q) % 2) g.fillRect(hc.x + (s > 0 ? q * 30 : -180 + q * 30), hc.y - 276 + r * 34, 30, 34); g.restore(); g.lineWidth = 9; g.strokeStyle = OUT; g.stroke(f); }
  if (name === "binoc") { const x = hc.x, y = hc.y - 20; for (const k of [-1, 1]) { const b = rect(x + k * 34 - 28, y - 46, 56, 96); ink(g, b, "#2A2630", 9); ink(g, ell(x + k * 34, y - 46, 26, 12), "#9ADCF8", 6); } ink(g, rect(x - 12, y - 16, 24, 24), "#2A2630", 6); }
  if (name === "basket") { const x = hc.x + s * 10, y = hc.y + 14; const b = pth(`M${x - 88} ${y} L${x + 88} ${y} L${x + 62} ${y + 86} L${x - 62} ${y + 86}Z`); for (let k = 0; k < 10; k++) ink(g, ell(x - 72 + k * 16, y - 12 - (k % 3) * 14, 20, 20), k % 2 ? "#FFB21E" : "#F0741E", 6); ink(g, b, "#C8964A", 9); g.save(); g.clip(b); g.strokeStyle = "#8A5A22"; g.lineWidth = 5; for (let k = -80; k < 100; k += 22) { g.beginPath(); g.moveTo(x + k, y); g.lineTo(x + k * 0.72, y + 86); g.stroke(); } g.restore(); }
  if (big) g.restore();
};
const drawBothProp = (c: Ctx, name: string | undefined) => {
  if (!name) return; const g = c.g; const a = handFrame(c, 0).hc, b = handFrame(c, 1).hc; const m = along(a, b, 0.5);
  if (name === "box") { const x = m.x, y = m.y - 40; ink(g, rect(x - 70, y - 150, 40, 110), "#22305A", 8); ink(g, rect(x - 84, y - 60, 68, 20), "#141E3E", 6); ink(g, ell(x - 50, y - 108, 12, 12), BRASS, 4);
    g.save(); g.translate(x + 40, y - 70); g.rotate(-0.5); const bn = pth("M-70 -30 Q-10 40 76 -4 Q84 -2 80 10 Q-6 86 -84 -18 Q-86 -32 -70 -30Z"); ink(g, bn, "#FFD21E", 9); g.restore();
    const bx = pth(`M${x - 118} ${y - 44} L${x + 118} ${y - 44} L${x + 104} ${y + 104} L${x - 104} ${y + 104}Z`); ink(g, bx, "#D8A468", 11); cel(g, bx, "#A87840", x + 100, y + 40, 50, 90); ink(g, rect(x - 130, y - 62, 260, 30), "#E8BC84", 9); ink(g, rect(x - 34, y + 8, 68, 30), "#FBF8EE", 5); }
  if (name === "hood") raincoat(g, m.x, m.y - 70, 0.8);
  if (name === "ledger") { ink(g, rect(m.x - 104, m.y - 76, 208, 124), "#FBF8EE", 9); ink(g, rect(m.x - 5, m.y - 76, 10, 124), "#8A5226", 4); g.strokeStyle = "#8A90A8"; g.lineWidth = 4; for (let k = 0; k < 4; k++) for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(m.x + sx * 18, m.y - 54 + k * 24); g.lineTo(m.x + sx * 86, m.y - 54 + k * 24); g.stroke(); } }
};
/** hi-vis vest over a shirt */
const vest = (c: Ctx, col: string) => {
  const { g, d, P } = c, T = d.torso, sw = d.shW, wa = d.waist;
  for (const sx of [-1, 1]) {
    const p = pth(`M${sv(P(sx * sw * 0.36, -T - 2))} L${sv(P(sx * (sw + 6), -T + 34))} L${sv(P(sx * (wa + 6), -T + 150))} L${sv(P(sx * (wa + 4), -84))} L${sv(P(sx * 12, -84))} L${sv(P(sx * 12, -T + 120))}Z`); ink(g, p, col, 9);
    g.save(); g.clip(p); g.strokeStyle = "#F4F4EC"; g.lineWidth = 18; for (const yy of [-T + 160, -122]) { const a = P(sx * 4, yy), b = P(sx * (wa + 30), yy); g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); } g.restore(); g.lineWidth = 9; g.strokeStyle = OUT; g.stroke(p);
  }
};
/** a porter's head-load: cloth ring, a strapped trunk and a bedroll */
const loadDraw = (c: Ctx, hc: V, col: string) => {
  const g = c.g; ink(g, ell(hc.x, hc.y - 156, 84, 24), "#F2C230", 8);
  const cs = rect(hc.x - 156, hc.y - 312, 312, 140); ink(g, cs, col, 11); cel(g, cs, "#5E3414", hc.x + 120, hc.y - 230, 60, 80);
  g.save(); g.clip(cs); g.strokeStyle = "#3A2414"; g.lineWidth = 12; for (const k of [-84, 84]) { g.beginPath(); g.moveTo(hc.x + k, hc.y - 312); g.lineTo(hc.x + k, hc.y - 172); g.stroke(); } g.restore();
  const roll = ell(hc.x, hc.y - 348, 124, 36); ink(g, roll, "#2EA8E8", 9); g.strokeStyle = OUT; g.lineWidth = 5; for (const k of [-60, 60]) { g.beginPath(); g.moveTo(hc.x + k, hc.y - 382); g.lineTo(hc.x + k, hc.y - 314); g.stroke(); }
};

/* ================= HAIR, HATS, BEARDS (head space: centre cx 300, cy 230) ================= */
type HairFn = (g: G, cx: number, cy: number, w: number, h: number, col: string, dark: string, c: Ctx) => void;
const HAIR_BACK: Record<string, HairFn> = {
  pigtails: (g, cx, cy, w, _h, col, dark) => { for (const s of [-1, 1]) { g.save(); g.translate(cx + s * (w + 30), cy + 24); g.rotate(s * -0.32); const b = ell(0, 30, 44, 84); ink(g, b, col, 10); cel(g, b, dark, s * 22, 50, 22, 60); g.restore(); const bx = cx + s * (w + 4), by = cy - 36; for (const k of [-1, 1]) ink(g, pth(`M${bx} ${by} L${bx + k * 44} ${by - 30} L${bx + k * 44} ${by + 30}Z`), "#FF4E9A", 7); ink(g, ell(bx, by, 13, 13), "#FF8AC0", 6); }
    const p = pth(`M${cx - w - 2} ${cy - 30} C${cx - w - 20} ${cy + 40} ${cx - w + 10} ${cy + 70} ${cx - w + 30} ${cy + 60} L${cx + w - 30} ${cy + 60} C${cx + w - 10} ${cy + 70} ${cx + w + 20} ${cy + 40} ${cx + w + 2} ${cy - 30}Z`); ink(g, p, col, 10); },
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
// safety helmet: dome with a centre ridge and a short front brim
HATS.hardhat = (g, cx, cy, w, col, dark) => {
  const dome = pth(`M${cx - w - 12} ${cy - 96} C${cx - w - 16} ${cy - 286} ${cx + w + 16} ${cy - 286} ${cx + w + 12} ${cy - 96} Q${cx} ${cy - 128} ${cx - w - 12} ${cy - 96}Z`);
  ink(g, dome, col, 11); cel(g, dome, dark, cx + w + 10, cy - 170, 50, 110); gloss(g, dome, cx - 56, cy - 226, 40, 20, -0.4, 0.5);
  const ridge = pth(`M${cx - 16} ${cy - 122} Q${cx - 20} ${cy - 250} ${cx} ${cy - 262} Q${cx + 20} ${cy - 250} ${cx + 16} ${cy - 122}Z`); ink(g, ridge, col, 7);
  const brim = pth(`M${cx - w - 40} ${cy - 76} Q${cx} ${cy - 134} ${cx + w + 40} ${cy - 76} Q${cx + w + 44} ${cy - 62} ${cx + w + 24} ${cy - 64} Q${cx} ${cy - 110} ${cx - w - 24} ${cy - 64} Q${cx - w - 44} ${cy - 62} ${cx - w - 40} ${cy - 76}Z`); ink(g, brim, col, 10); cel(g, brim, dark, cx + w + 30, cy - 66, 40, 16);
};
// peaked uniform cap: wide flat crown, band, dark visor, brass badge
HATS.cap = (g, cx, cy0, w, col, dark, badge) => {
  const cy = cy0 - 16;
  const crown = pth(`M${cx - w - 2} ${cy - 98} L${cx - w - 34} ${cy - 196} Q${cx} ${cy - 262} ${cx + w + 34} ${cy - 196} L${cx + w + 2} ${cy - 98} Q${cx} ${cy - 128} ${cx - w - 2} ${cy - 98}Z`);
  ink(g, crown, col, 11); cel(g, crown, dark, cx + w + 20, cy - 160, 50, 80); gloss(g, crown, cx - 50, cy - 206, 44, 16, -0.2, 0.4);
  const band = pth(`M${cx - w - 2} ${cy - 98} Q${cx} ${cy - 128} ${cx + w + 2} ${cy - 98} L${cx + w + 8} ${cy - 132} Q${cx} ${cy - 162} ${cx - w - 8} ${cy - 132}Z`); ink(g, band, dark, 8);
  const visor = pth(`M${cx - w + 6} ${cy - 96} Q${cx} ${cy - 128} ${cx + w - 6} ${cy - 96} Q${cx + w - 30} ${cy - 76} ${cx} ${cy - 92} Q${cx - w + 30} ${cy - 76} ${cx - w + 6} ${cy - 96}Z`); ink(g, visor, "#1E1A24", 9); gloss(g, visor, cx - 30, cy - 104, 30, 6, 0, 0.4);
  if (badge) { const b = ell(cx, cy - 170, 22, 26); ink(g, b, BRASS, 7); gloss(g, b, cx - 6, cy - 178, 7, 10, -0.3, 0.6); }
};
// tricorne (1750s-80s): low crown, wide brim turned up, gold braid, optional cockade
HATS.tricorne = (g, cx, cy, w, col, dark, badge) => {
  const crown = pth(`M${cx - w + 14} ${cy - 112} C${cx - w + 14} ${cy - 240} ${cx + w - 14} ${cy - 240} ${cx + w - 14} ${cy - 112}Z`); ink(g, crown, col, 11); cel(g, crown, dark, cx + w - 24, cy - 170, 40, 60);
  const brim = pth(`M${cx - w - 92} ${cy - 158} Q${cx - w - 30} ${cy - 84} ${cx} ${cy - 80} Q${cx + w + 30} ${cy - 84} ${cx + w + 92} ${cy - 158} Q${cx + w + 20} ${cy - 150} ${cx} ${cy - 184} Q${cx - w - 20} ${cy - 150} ${cx - w - 92} ${cy - 158}Z`);
  ink(g, brim, col, 11); cel(g, brim, dark, cx + w + 40, cy - 110, 50, 30);
  g.save(); g.clip(brim); g.strokeStyle = GOLD; g.lineWidth = 16; g.beginPath(); g.moveTo(cx - w - 92, cy - 158); g.quadraticCurveTo(cx - w - 20, cy - 150, cx, cy - 184); g.quadraticCurveTo(cx + w + 20, cy - 150, cx + w + 92, cy - 158); g.stroke(); g.restore(); g.lineWidth = 11; g.strokeStyle = OUT; g.stroke(brim);
  if (badge) { ink(g, ell(cx - w * 0.6, cy - 128, 22, 22), "#F8F4E8", 6); ink(g, ell(cx - w * 0.6, cy - 128, 9, 9), GOLD, 4); }
};
// army beret pulled to one side, with a cap badge
HATS.beret = (g, cx, cy, w, col, dark, badge) => {
  const p = pth(`M${cx - w - 10} ${cy - 86} C${cx - w - 34} ${cy - 226} ${cx + w - 30} ${cy - 262} ${cx + w + 56} ${cy - 176} C${cx + w + 78} ${cy - 132} ${cx + w + 34} ${cy - 94} ${cx + w + 6} ${cy - 86} Q${cx} ${cy - 118} ${cx - w - 10} ${cy - 86}Z`);
  ink(g, p, col, 11); cel(g, p, dark, cx + w + 20, cy - 140, 54, 60); gloss(g, p, cx - 30, cy - 200, 40, 14, -0.2, 0.3);
  const band = pth(`M${cx - w - 10} ${cy - 86} Q${cx} ${cy - 118} ${cx + w + 6} ${cy - 86} L${cx + w + 4} ${cy - 108} Q${cx} ${cy - 140} ${cx - w - 8} ${cy - 108}Z`); ink(g, band, dark, 8);
  if (badge) { const b = ell(cx - w * 0.5, cy - 158, 20, 24); ink(g, b, BRASS, 7); gloss(g, b, cx - w * 0.5 - 6, cy - 166, 7, 9, -0.3, 0.6); }
};
// 1940s leather flying helmet with goggles pushed up
HATS.flyer = (g, cx, cy, w, col, dark) => {
  const p = pth(`M${cx - w - 14} ${cy + 44} C${cx - w - 30} ${cy - 256} ${cx + w + 30} ${cy - 256} ${cx + w + 14} ${cy + 44} L${cx + w - 16} ${cy + 44} Q${cx + w - 4} ${cy - 72} ${cx} ${cy - 98} Q${cx - w + 4} ${cy - 72} ${cx - w + 16} ${cy + 44}Z`);
  ink(g, p, col, 11); cel(g, p, dark, cx + w + 4, cy - 100, 40, 150); gloss(g, p, cx - 50, cy - 200, 34, 16, -0.4, 0.3);
  g.strokeStyle = OUT; g.lineWidth = 26; g.beginPath(); g.moveTo(cx - w - 12, cy - 140); g.quadraticCurveTo(cx, cy - 176, cx + w + 12, cy - 140); g.stroke(); g.strokeStyle = "#3A2A1A"; g.lineWidth = 14; g.stroke();
  for (const s of [-1, 1]) { const l = ell(cx + s * 56, cy - 150, 48, 36); ink(g, l, "#9ADCF8", 10); gloss(g, l, cx + s * 56 - 14, cy - 162, 14, 8, -0.4, 0.6); }
};
const wigRolls = (g: G, cx: number, cy: number, w: number, col: string, dark: string) => { for (const s of [-1, 1]) for (const k of [0, 1, 2]) { const r = ell(cx + s * (w + 12), cy - 44 + k * 44, 32, 24); ink(g, r, col, 8); g.strokeStyle = dark; g.lineWidth = 5; g.beginPath(); g.arc(cx + s * (w + 12), cy - 44 + k * 44, 12, 0, 5); g.stroke(); } };
type BeardFn = (g: G, cx: number, cy: number, w: number, h: number, col: string, dark: string) => void;
const moustache = (g: G, cx: number, cy: number, col: string, k = 1) => { for (const s of [-1, 1]) { const p = pth(`M${cx} ${cy + 52} Q${cx + s * 40 * k} ${cy + 38} ${cx + s * 78 * k} ${cy + 66} Q${cx + s * 90 * k} ${cy + 50} ${cx + s * 96 * k} ${cy + 44} Q${cx + s * 92 * k} ${cy + 80} ${cx + s * 50 * k} ${cy + 74} Q${cx + s * 20 * k} ${cy + 72} ${cx} ${cy + 66}Z`); ink(g, p, col, 8); } };
const BEARD: Record<string, BeardFn> = {
  full: (g, cx, cy, w, h, col, dark) => { const p = pth(`M${cx - w + 4} ${cy + 4} Q${cx - w} ${cy + h + 40} ${cx} ${cy + h + 70} Q${cx + w} ${cy + h + 40} ${cx + w - 4} ${cy + 4} Q${cx + w - 20} ${cy + 60} ${cx + 70} ${cy + 64} Q${cx} ${cy + 44} ${cx - 70} ${cy + 64} Q${cx - w + 20} ${cy + 60} ${cx - w + 4} ${cy + 4}Z`); ink(g, p, col, 11); cel(g, p, dark, cx + w, cy + 100, 60, 100); g.strokeStyle = dark; g.lineWidth = 4; for (const k of [-50, 0, 50]) { g.beginPath(); g.moveTo(cx + k, cy + 120); g.lineTo(cx + k * 0.7, cy + h + 40); g.stroke(); } moustache(g, cx, cy, col, 0.85); },
  short: (g, cx, cy, w, h, col, dark) => { const p = pth(`M${cx - w + 6} ${cy} Q${cx - w + 10} ${cy + 100} ${cx - 60} ${cy + h + 4} Q${cx} ${cy + h + 30} ${cx + 60} ${cy + h + 4} Q${cx + w - 10} ${cy + 100} ${cx + w - 6} ${cy} Q${cx + w - 16} ${cy + 76} ${cx + 66} ${cy + 104} Q${cx} ${cy + 120} ${cx - 66} ${cy + 104} Q${cx - w + 16} ${cy + 76} ${cx - w + 6} ${cy}Z`); ink(g, p, col, 9); cel(g, p, dark, cx, cy + h + 20, 100, 20); moustache(g, cx, cy, col, 0.75); },
  mous: (g, cx, cy, _w, _h, col) => moustache(g, cx, cy, col, 1),
  // the beard of a man who has waited 250 years: down to the belt
  long: (g, cx, cy, w, h, col, dark) => { const p = pth(`M${cx - w + 4} ${cy + 4} Q${cx - w - 10} ${cy + h + 90} ${cx - 70} ${cy + h + 260} Q${cx} ${cy + h + 400} ${cx + 70} ${cy + h + 260} Q${cx + w + 10} ${cy + h + 90} ${cx + w - 4} ${cy + 4} Q${cx + w - 20} ${cy + 60} ${cx + 70} ${cy + 64} Q${cx} ${cy + 44} ${cx - 70} ${cy + 64} Q${cx - w + 20} ${cy + 60} ${cx - w + 4} ${cy + 4}Z`); ink(g, p, col, 11); cel(g, p, dark, cx + w, cy + 220, 60, 220); g.strokeStyle = dark; g.lineWidth = 5; for (const k of [-56, -20, 20, 56]) { g.beginPath(); g.moveTo(cx + k, cy + 120); g.quadraticCurveTo(cx + k * 1.1, cy + h + 150, cx + k * 0.5, cy + h + 300); g.stroke(); } moustache(g, cx, cy, col, 1); },
};

/* ================= COSTUME BUILDER ================= */
export type Look = {
  d: Dims; skin: string; shade: string; cheek: string; hair: string; hairD: string; style?: string; back?: string; beard?: string; lashes?: boolean;
  kind: "kurta" | "coat" | "shirt" | "sari" | "skirt";
  top: string; topD: string; trim: string;            // kurta / coat / shirt / blouse
  belt?: string; buttons?: string;                    // cummerbund sash colour; button colour down the front
  low: string; lowD: string; legs: "dhoti" | "trou" | "shorts" | "skirt"; shoe: string;
  sleeve?: number;                                    // 0 = full sleeve, 0.4 = short sleeve (bare forearm)
  hat?: "pagri" | "topee" | "sunhat" | "hardhat" | "cap" | "tricorne" | "beret" | "flyer"; hatC?: string; hatD?: string; badge?: boolean;
  sari?: { c: string; cD: string; border: string; veil?: boolean };
  pattern?: Pattern; patC?: string; sash?: string; epaul?: string; neck?: string; garland?: boolean;
  bangles?: string; specs?: boolean; pack?: string; sling?: string; gamcha?: string; tee?: string; dot?: boolean; vest?: string; chew?: boolean; load?: string;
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
  if (L.pattern) pattern(g, L.pattern, L.patC ?? "rgba(255,255,255,0.4)", pts.sl.x - 60, pts.nl.y - 20, pts.sr.x + 60, hemY + 30);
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
  if (L.tee) { const a = P(-wa + 6, -T + 150), b = P(wa - 6, -T + 150); g.save(); g.clip(body); g.lineCap = "butt"; g.strokeStyle = OUT; g.lineWidth = 46; g.beginPath(); g.moveTo(a.x - 30, a.y); g.lineTo(b.x + 30, b.y); g.stroke(); g.strokeStyle = L.tee; g.lineWidth = 34; g.stroke(); g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(body); }
  if (L.gamcha) { const a = P(sw * 0.5, -T + 2), b = P(sw * 0.86, -T + 230); g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 62; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); g.strokeStyle = L.gamcha; g.lineWidth = 46; g.stroke(); g.strokeStyle = "#FBF8EE"; g.lineWidth = 6; for (const k of [0.2, 0.4, 0.6, 0.8]) { const m = along(a, b, k); g.beginPath(); g.moveTo(m.x - 22, m.y - 4); g.lineTo(m.x + 22, m.y + 4); g.stroke(); } }
  if (L.sling) { const a = P(-sw * 0.62, -T + 6), b = P(wa + 6, -70); g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 28; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); g.strokeStyle = L.sling; g.lineWidth = 16; g.stroke(); const bg = rect(b.x - 62, b.y - 14, 116, 104); ink(g, bg, L.sling, 10); cel(g, bg, "#5E3414", b.x + 40, b.y + 60, 40, 50); ink(g, rect(b.x - 62, b.y - 14, 116, 34), "#A86A36", 7); ink(g, ell(b.x - 4, b.y + 22, 9, 9), BRASS, 4); }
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
  if (L.pattern) pattern(g, L.pattern, L.patC ?? Sr.border, hl.x - 40, c.root.y - d.torso, hr.x + 40, hemY);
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
    face, hair: L.sari?.veil ? L.sari.c : L.hair,
    back: (c) => { if (L.pack) { const { g, P } = c; const b = P(0, -c.d.torso + 150); const p = pth(`M${b.x - 110} ${b.y - 120} Q${b.x} ${b.y - 150} ${b.x + 110} ${b.y - 120} L${b.x + 120} ${b.y + 90} Q${b.x} ${b.y + 116} ${b.x - 120} ${b.y + 90}Z`); ink(g, p, L.pack, 10); } },
    headBack: (c, hc) => { const f = back ? HAIR_BACK[back] : undefined; if (f) f(c.g, hc.x, hc.y, c.d.headW, c.d.headH, back === "veil" ? L.sari!.c : L.hair, back === "veil" ? L.sari!.cD : L.hairD, c); },
    leg: (c, i) => plainLeg(c, i, L),
    body: (c) => { if (L.sari || L.kind === "skirt") sariBody(c, L); else tunicBody(c, L); if (L.vest) vest(c, L.vest); },
    arm: (c, i) => { sleeveArm(c, i, L.top, L.topD, L.trim, L.skin, bare);
      if (L.bangles) { const m = along(c.el[i], c.wr[i], 0.86), a = Math.atan2(c.wr[i].y - c.el[i].y, c.wr[i].x - c.el[i].x) + Math.PI / 2; for (const k of [0, 1]) ink(c.g, ell(m.x + Math.cos(a - Math.PI / 2) * k * 10, m.y + Math.sin(a - Math.PI / 2) * k * 10, c.d.armW * 0.42 + 2, 6, a), L.bangles, 4); } },
    faceExtra: (c, hc, ex) => { if (L.beard) BEARD[L.beard](c.g, hc.x, hc.y, c.d.headW, c.d.headH, L.hair, L.hairD); if (L.specs) glasses(c.g, ex, hc.y - 18); if (L.dot) ink(c.g, ell(ex, hc.y - 92, 9, 9), "#D8283E", 0);
      if (L.chew) { const g = c.g, k = Math.sin(c.t / 2.6), bx = ex + 106, by = hc.y + 58 + k * 6; const b = ell(bx, by, 42 + k * 3, 39 - k * 3); ink(g, b, L.skin, 9); gloss(g, b, bx - 8, by - 12, 14, 8, -0.3, 0.3); g.fillStyle = L.cheek; g.globalAlpha = 0.55; g.beginPath(); g.ellipse(bx + 4, by + 6, 19, 15, 0, 0, 7); g.fill(); g.globalAlpha = 1; } },
    headTop: (c, hc, ex) => { hTop(c, hc); if (L.load) loadDraw(c, hc, L.load); if (L.chew) ink(c.g, ell(ex + 48, hc.y + 106, 7, 10), "#C8201E", 0); },
    props: (c) => { drawBothProp(c, c.p.propBoth); drawProp(c, c.p.propL, 0); drawProp(c, c.p.propR, 1); },
    over: (c) => { if (c.p.back) return; if (L.sash) sash(c, L.sash); if (L.epaul) epaulettes(c, L.epaul); if (L.neck || L.garland) necklace(c, L.neck, !!L.garland); },
  };
  function hTop(c: Ctx, hc: V) {
      if (L.sari?.veil) { const g = c.g, w = c.d.headW; const p = pth(`M${hc.x - w - 30} ${hc.y + 20} C${hc.x - w - 44} ${hc.y - 210} ${hc.x + w + 44} ${hc.y - 210} ${hc.x + w + 30} ${hc.y + 20} L${hc.x + w + 6} ${hc.y + 10} Q${hc.x + w + 6} ${hc.y - 70} ${hc.x + w - 30} ${hc.y - 100} Q${hc.x} ${hc.y - 124} ${hc.x - w + 30} ${hc.y - 100} Q${hc.x - w - 6} ${hc.y - 70} ${hc.x - w - 6} ${hc.y + 10}Z`); ink(g, p, L.sari.c, 11); cel(g, p, L.sari.cD, hc.x + w + 20, hc.y - 40, 40, 140); g.save(); g.clip(p); g.strokeStyle = L.sari.border; g.lineWidth = 14; g.beginPath(); g.moveTo(hc.x - w - 8, hc.y + 14); g.quadraticCurveTo(hc.x - w, hc.y - 110, hc.x, hc.y - 114); g.quadraticCurveTo(hc.x + w, hc.y - 110, hc.x + w + 8, hc.y + 14); g.stroke(); g.restore(); return; }
      if (L.hat) { if (L.style === "wig") wigRolls(c.g, hc.x, hc.y, c.d.headW, L.hair, L.hairD); else if (L.style === "side" || L.hat === "sunhat" || L.hat === "hardhat" || L.hat === "cap") HAIR_TOP.side(c.g, hc.x, hc.y, c.d.headW, c.d.headH, L.hair, L.hairD, c); HATS[L.hat](c.g, hc.x, hc.y, c.d.headW, L.hatC ?? "#E8283E", L.hatD ?? "#A8182A", !!L.badge); return; }
      const f = L.style ? HAIR_TOP[L.style] : undefined; if (f) f(c.g, hc.x, hc.y, c.d.headW, c.d.headH, L.hair, L.hairD, c);
  }
};
void S;

/* ================= THE CAST ================= */
const FEM: Dims = { ...ADULT, shW: 98, waist: 102, armW: 46, legW: 54, headW: 130, headH: 134 };
const OLD: Dims = { ...ADULT, torso: 300, shW: 104, waist: 120 };
const TALL: Dims = { ...SLIM, thigh: 136, shin: 134, torso: 326 };
const B1 = { skin: "#C8865A", shade: "#A0643C", cheek: "#E06A50" }, B2 = { skin: "#B87648", shade: "#8E5430", cheek: "#D8604A" }, B3 = { skin: "#D89A6A", shade: "#B0764A", cheek: "#EC7A5E" }, B4 = { skin: "#A86A40", shade: "#7E4A28", cheek: "#C85844" };
const E2 = { skin: "#F4C4A0", shade: "#D49C78", cheek: "#FF7E6E" };
const BLACK = { hair: "#2A2026", hairD: "#16101A" }, GREY = { hair: "#B8B4BC", hairD: "#7E7A86" };
const KHAKI = "#D2AC5E", KHAKI_D = "#9E7C38", OLIVE = "#8A9A4E", OLIVE_D = "#5E6E30";
/** modern Kolkata (2005-2013): shirt + trousers */
const modern = (o: Partial<Look>): Look => { const top = o.top ?? "#5AB4F0"; return { d: ADULT, ...B1, ...BLACK, style: "short", kind: "shirt", top, topD: "#2E86C8", trim: top, belt: "#3A2A1A", buttons: "#F4F4F4", low: "#3A4060", lowD: "#242A44", legs: "trou", shoe: "#2A2020", sleeve: 0.42, ...o }; };
/** 1930s-40s Calcutta: kurta + dhoti */
const oldtime = (o: Partial<Look>): Look => { const top = o.top ?? "#F8F4E8"; return { d: ADULT, ...B2, ...BLACK, style: "parted", kind: "kurta", top, topD: "#CFC8B4", trim: top, low: "#F6F2E6", lowD: "#CFC8B4", legs: "dhoti", shoe: "#6A3A1A", ...o }; };
const woman = (o: Partial<Look>): Look => ({ d: FEM, ...B3, ...BLACK, back: "bun", style: "parted", lashes: true, kind: "sari", top: "#F2C230", topD: "#C8961A", trim: "#F2C230", low: "#000", lowD: "#000", legs: "skirt", shoe: "#6A3A1A", sleeve: 0.45, bangles: "#E8B83A", dot: true, sari: { c: "#E8283E", cD: "#A8182A", border: "#F2C230" }, ...o });
const RED = "#E8283E", RED_D = "#A8182A", WHITE = "#F8F4E8", WHITE_D = "#CFC8B4", TRI = { hat: "tricorne" as const, hatC: "#2A2630", hatD: "#121018" };
const ARMY = "#7E9442", ARMY_D = "#566A26";
const T1 = { skin: "#F8D2A8", shade: "#DCA878", cheek: "#FF8A7A" };
/** khaki police uniform with a dark peaked cap */
const police = (o: Partial<Look>): Look => modern({ top: KHAKI, topD: KHAKI_D, trim: KHAKI, buttons: BRASS, low: KHAKI, lowD: KHAKI_D, belt: "#5A2A1A", shoe: "#3A1E12", sleeve: 0.42, hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true, ...o });
const sentry = (o: Partial<Look>): Look => modern({ top: ARMY, topD: ARMY_D, low: ARMY, lowD: ARMY_D, belt: "#3A2A1A", buttons: ARMY_D, shoe: "#1E1A1A", hat: "beret", hatC: "#1E6A44", hatD: "#0E4028", badge: true, ...o });
const whites = (o: Partial<Look>): Look => modern({ top: "#FDFDF6", topD: "#CCCCBE", low: "#FDFDF6", lowD: "#CCCCBE", belt: undefined, buttons: "#CCCCBE", shoe: "#F4F4F4", ...o });
const redcoat = (o: Partial<Look>): Look => ({ d: ADULT, ...E2, hair: "#B8763A", hairD: "#8A5220", style: "side", kind: "coat", top: RED, topD: RED_D, trim: WHITE, buttons: BRASS, belt: WHITE, low: WHITE, lowD: WHITE_D, legs: "trou", shoe: "#22202A", ...TRI, ...o });
const OLDF: Dims = { ...FEM, torso: 292, shW: 96, waist: 112 };
const KID10: Dims = { ...KID, thigh: 88, shin: 86, torso: 214, shW: 82, waist: 86 };
export const LOOKS: Record<string, Look> = {
  // ---- main cast ----
  chintu: modern({ d: KID10, ...B1, style: "short", top: "#F0342E", topD: "#B81E1E", trim: "#FFD21E", buttons: undefined, belt: undefined, legs: "shorts", low: "#2456C8", lowD: "#173A90", shoe: "#F4F4F4", sleeve: 0.5, kind: "shirt", tee: "#FFD21E" }),
  dadi: woman({ d: OLDF, ...B3, ...GREY, specs: true, top: "#F2C230", topD: "#C8961A", trim: "#F2C230", sari: { c: "#8E4FD8", cD: "#6230A8", border: "#F2C230" }, bangles: "#E8283E", shoe: "#6A3A1A" }),
  bhola: modern({ d: BIG, ...B4, hair: "#4A444E", hairD: "#2A2630", beard: "mous", top: KHAKI, topD: KHAKI_D, trim: KHAKI, buttons: BRASS, low: "#6A5230", lowD: "#463618", belt: "#3A2A1A", sleeve: 0.42, hat: "cap", hatC: "#2456C8", hatD: "#173A90", badge: true, gamcha: "#E8283E" }),
  nandu: modern({ d: SLIM, ...B2, style: "parted", beard: "mous", top: "#FF7A1E", topD: "#C8520A", trim: "#FF7A1E", buttons: "#F4F4F4", low: "#3A4060", lowD: "#242A44", sling: "#8A5226" }),
  munni: woman({ d: KID, ...B3, back: "pigtails", style: "parted", kind: "skirt", top: "#FFD21E", topD: "#D09A00", trim: "#FFD21E", sari: { c: "#FFD21E", cD: "#D09A00", border: "#FF4E9A" }, dot: false, bangles: undefined, sleeve: 0.5, shoe: "#FF4E9A" }),
  maa: woman({ ...B3, top: "#FF4E9A", topD: "#C82A70", trim: "#FF4E9A", sari: { c: "#1FAE6A", cD: "#12784A", border: "#FF4E9A" } }),
  // ---- speaking extras ----
  buzurg: oldtime({ ...B1, d: OLD, ...GREY, beard: "full", top: "#FBF8EE", topD: "#CFC8B4", trim: "#F2C230", hat: "pagri", hatC: "#E8283E", hatD: "#A8182A" }),
  yatri: modern({ ...B2, d: BIG, beard: "mous", style: "parted", top: "#8A3AC8", topD: "#5E2290", low: "#5A4A3A", lowD: "#3A2E22" }),
  chaiwala: oldtime({ ...B3, beard: "mous", style: "short", kind: "shirt", sleeve: 0.45, top: "#14B8A8", topD: "#0A8478", trim: "#14B8A8", legs: "trou", low: "#F6F2E6", lowD: "#CFC8B4", gamcha: "#F2C230" , pattern: "stripes", patC: "rgba(255,255,255,0.5)" }),
  ramu: oldtime({ ...B4, d: BIG, beard: "mous", top: "#F8F4E8", topD: "#CFC8B4", trim: "#F2C230", hat: "pagri", hatC: "#F2C230", hatD: "#B88A14" }),
  charwaha: oldtime({ ...B4, d: SLIM, beard: "short", kind: "shirt", sleeve: 0.45, top: "#2EA8E8", topD: "#1A78B0", trim: "#2EA8E8", hat: "pagri", hatC: "#FF7A1E", hatD: "#C8520A" }),
  // ---- passengers and village extras ----
  sabziwali: woman({ ...B4, top: "#1FAE6A", topD: "#12784A", sari: { c: "#FFB21E", cD: "#D08400", border: "#E8283E", veil: true } }),
  kisan: oldtime({ ...B4, beard: "mous", top: "#F0741E", topD: "#B84E0C", trim: "#F4E0B0", hat: "pagri", hatC: "#FBF8EE", hatD: "#CFC8B4" }),
  cyclewala: oldtime({ ...B2, d: SLIM, style: "short", kind: "shirt", sleeve: 0.45, top: "#3E7BD8", topD: "#2456A8", trim: "#3E7BD8", legs: "trou", low: "#F6F2E6", lowD: "#CFC8B4" }),
  auntie: woman({ ...B1, top: "#2456C8", topD: "#173A90", sari: { c: "#E84A8A", cD: "#B02A64", border: "#F2C230" } , pattern: "dots", patC: "#F2C230", neck: "#F2C230" }),
  paniwali: woman({ ...B2, top: "#E8283E", topD: "#A8182A", sari: { c: "#14B8A8", cD: "#0A8478", border: "#F2C230", veil: true } }),
  womanRed: woman({ pattern: "bandhani", patC: "#F2C230", neck: "#F2C230" }),
  student: modern({ ...B3, d: SLIM, top: "#F2C230", topD: "#C8961A", low: "#2456C8", lowD: "#173A90", pack: "#E8283E" , pattern: "stripes", patC: "rgba(232,40,62,0.55)" }),
  babu: oldtime({ ...B1, specs: true, beard: "mous", top: "#FBF8EE", trim: "#F2C230" , pattern: "dots", patC: "rgba(232,40,62,0.6)" }),
  teal: modern({ ...B3, d: SLIM, style: "short", top: "#14B8A8", topD: "#0A8478" , pattern: "quilt", patC: "rgba(255,255,255,0.45)" }),
  boy: modern({ d: KID, ...B3, top: "#FBF8EE", topD: "#CFC8B4", legs: "shorts", low: "#2456C8", lowD: "#173A90", belt: undefined, pack: "#1FAE6A" , pattern: "checks", patC: "rgba(36,86,200,0.4)" }),
  girl: woman({ d: KID, ...B2, back: "braid", style: "parted", kind: "skirt", top: "#FBF8EE", topD: "#CFC8B4", sari: { c: "#2456C8", cD: "#173A90", border: "#FBF8EE" }, dot: false, sleeve: 0.5 , pattern: "dots", patC: "#FBF8EE" }),
  dukandar: oldtime({ ...B3, d: BIG, beard: "mous", style: "short", top: "#FBF8EE", topD: "#CFC8B4", trim: "#E8283E", buttons: "#E8283E", legs: "trou", low: "#F6F2E6", lowD: "#CFC8B4" , pattern: "checks", patC: "rgba(232,40,62,0.45)" }),
  // ---- the spy pigeon short ----
  inspector: police({ d: BIG, ...B4, beard: "mous" }),
  constable: police({ d: SLIM, ...B2 , epaul: "#E8283E" }),
  constableF: police({ d: FEM, ...B3, lashes: true, back: "bun", sleeve: 0.2 }),
  guard: police({ d: BIG, ...B1, beard: "mous", hat: "beret", hatC: "#1E6A44", hatD: "#0E4028" }),
  vet: modern({ d: FEM, ...B3, lashes: true, back: "bun", specs: true, kind: "coat", sleeve: 0, top: "#FDFDF6", topD: "#C8CCD4", trim: "#14B8A8", buttons: "#14B8A8", belt: undefined, low: "#14B8A8", lowD: "#0A8478", shoe: "#F4F4F4" }),
  docker: modern({ d: BIG, ...B4, beard: "mous", top: "#2456C8", topD: "#173A90", vest: "#FF7A1E", hat: "hardhat", hatC: "#FFD21E", hatD: "#D09A00" }),
  docker2: modern({ ...B2, top: "#E8283E", topD: "#A8182A", vest: "#C8F03A", hat: "hardhat", hatC: "#FF7A1E", hatD: "#C8520A" }),
  fisher: oldtime({ ...B4, d: SLIM, beard: "short", kind: "shirt", sleeve: 0.45, top: "#14B8A8", topD: "#0A8478", trim: "#14B8A8", gamcha: "#E8283E", low: "#F2C230", lowD: "#C8961A" }),
  fisherwoman: woman({ ...B4, top: "#8E4FD8", topD: "#6230A8", sari: { c: "#1FAE6A", cD: "#12784A", border: "#FF4E9A" } }),
  owner: modern({ d: OLD, ...T1, ...GREY, specs: true, top: "#E8283E", topD: "#A8182A", vest: "#F2C230", hat: "cap", hatC: "#1FAE6A", hatD: "#12784A", low: "#5A4A3A", lowD: "#3A2E22" }),
  bettor1: modern({ ...T1, top: "#FFD21E", topD: "#D09A00", style: "short" }),
  bettor2: modern({ d: BIG, ...T1, top: "#8A3AC8", topD: "#5E2290", style: "parted", specs: true }),
  bettor3: modern({ d: FEM, ...T1, lashes: true, back: "bun", style: "parted", top: "#FF4E9A", topD: "#C82A70", low: "#2456C8", lowD: "#173A90", belt: undefined }),
  bettor4: modern({ d: SLIM, ...T1, top: "#14B8A8", topD: "#0A8478", hat: "sunhat", hatC: "#FBF8EE", hatD: "#CFC8B4" }),
  captain: modern({ d: BIG, ...T1, ...GREY, beard: "short", kind: "coat", sleeve: 0, top: "#22305A", topD: "#141E3E", trim: "#F2C230", buttons: BRASS, belt: undefined, low: "#FBF8EE", lowD: "#CFC8B4", hat: "cap", hatC: "#FBF8EE", hatD: "#CFC8B4", badge: true }),
  // ---- the langur men short ----
  mimic: modern({ d: SLIM, ...B2, beard: "mous", top: "#FF7A1E", topD: "#C8520A", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "quilt", patC: "rgba(120,40,0,0.45)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic2: modern({ d: BIG, ...B4, top: "#14B8A8", topD: "#0A8478", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "stripes", patC: "rgba(0,70,64,0.38)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic3: modern({ ...B1, beard: "short", top: "#E0288A", topD: "#A8145E", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "dots", patC: "rgba(255,226,120,0.9)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic4: modern({ d: TALL, ...B3, beard: "mous", top: "#7A4AE0", topD: "#4E28A8", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "checks", patC: "rgba(255,255,255,0.35)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic5: modern({ d: BIG, ...B3, beard: "full", top: "#FF7A1E", topD: "#C8520A", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "quilt", patC: "rgba(120,40,0,0.45)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic6: modern({ d: TALL, ...B1, beard: "mous", top: "#14B8A8", topD: "#0A8478", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "stripes", patC: "rgba(0,70,64,0.38)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic7: modern({ d: SLIM, ...B4, top: "#E0288A", topD: "#A8145E", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "dots", patC: "rgba(255,226,120,0.9)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic8: modern({ ...B2, beard: "short", top: "#7A4AE0", topD: "#4E28A8", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "checks", patC: "rgba(255,255,255,0.35)", sash: "#FBF8EE", epaul: "#F2C230" }),
  // eight more faces for the ranks (2026-11-12, blind review: "the crowd is one face repeated"): glasses, grey hair, other beards and builds on the same four uniforms
  mimic9: modern({ ...B3, specs: true, beard: "mous", top: "#14B8A8", topD: "#0A8478", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "stripes", patC: "rgba(0,70,64,0.38)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic10: modern({ d: BIG, ...B1, ...GREY, beard: "full", top: "#E0288A", topD: "#A8145E", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "dots", patC: "rgba(255,226,120,0.9)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic11: modern({ d: SLIM, ...B4, specs: true, top: "#FF7A1E", topD: "#C8520A", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "quilt", patC: "rgba(120,40,0,0.45)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic12: modern({ d: TALL, ...B2, ...GREY, beard: "mous", top: "#7A4AE0", topD: "#4E28A8", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "checks", patC: "rgba(255,255,255,0.35)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic13: modern({ d: BIG, ...B2, beard: "short", specs: true, top: "#FF7A1E", topD: "#C8520A", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "quilt", patC: "rgba(120,40,0,0.45)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic14: modern({ d: SLIM, ...B3, beard: "full", top: "#7A4AE0", topD: "#4E28A8", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "checks", patC: "rgba(255,255,255,0.35)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic15: modern({ d: TALL, ...B4, beard: "short", top: "#14B8A8", topD: "#0A8478", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "stripes", patC: "rgba(0,70,64,0.38)", sash: "#FBF8EE", epaul: "#F2C230" }),
  mimic16: modern({ ...B1, ...GREY, specs: true, beard: "mous", top: "#E0288A", topD: "#A8145E", trim: "#F2C230", buttons: "#FBF8EE", low: "#22305A", lowD: "#141E3E", hat: "cap", hatC: "#22305A", hatD: "#141E3E", badge: true , pattern: "dots", patC: "rgba(255,226,120,0.9)", sash: "#FBF8EE", epaul: "#F2C230" }),
  clerk: modern({ ...B1, specs: true, beard: "mous", style: "parted", top: "#FBF8EE", topD: "#CFC8B4", trim: "#FBF8EE", buttons: "#8A90A8", low: "#5A5E72", lowD: "#3A3E52" , pattern: "checks", patC: "rgba(46,106,200,0.5)" }),
  officerF: woman({ ...B2, specs: true, top: "#2456C8", topD: "#173A90", trim: "#2456C8", sari: { c: "#14B8A8", cD: "#0A8478", border: "#F2C230" } , pattern: "dots", patC: "#F2C230", neck: "#F2C230" }),
  chief: modern({ d: BIG, ...B3, ...GREY, specs: true, beard: "mous", style: "parted", kind: "coat", sleeve: 0, top: "#2456C8", topD: "#173A90", trim: "#F2C230", buttons: BRASS, belt: undefined, low: "#FBF8EE", lowD: "#CFC8B4" , pattern: "bandhani", patC: "rgba(242,194,48,0.85)", sash: "#F2C230", epaul: "#F2C230" }),
  handler: oldtime({ ...B4, d: SLIM, beard: "short", style: "short", kind: "shirt", sleeve: 0.45, top: "#1FAE6A", topD: "#12784A", trim: "#1FAE6A", legs: "trou", low: "#F6F2E6", lowD: "#CFC8B4", gamcha: "#E8283E" , pattern: "checks", patC: "rgba(255,255,255,0.45)" }),
  ranger: sentry({ d: FEM, ...B3, lashes: true, back: "bun", sleeve: 0.2 , epaul: "#F2C230", sash: "#E8283E" }),
  delegate1: modern({ d: BIG, ...E2, hair: "#B8763A", hairD: "#8A5220", style: "side", kind: "coat", sleeve: 0, top: "#2A3050", topD: "#161A30", trim: "#FBF8EE", buttons: "#8A90A8", belt: undefined, low: "#2A3050", lowD: "#161A30" , pattern: "stripes", patC: "rgba(255,255,255,0.14)", sash: "#E8283E" }),
  delegate2: modern({ d: FEM, ...T1, lashes: true, back: "bun", style: "parted", kind: "coat", sleeve: 0, top: "#E8283E", topD: "#A8182A", trim: "#FBF8EE", buttons: BRASS, belt: undefined, low: "#2A3050", lowD: "#161A30" , neck: "#FBF8EE", pattern: "dots", patC: "rgba(255,255,255,0.5)" }),
  delegate3: modern({ d: TALL, skin: "#8A5634", shade: "#643A1E", cheek: "#B8503E", style: "short", kind: "coat", sleeve: 0, top: "#5A5E72", topD: "#3A3E52", trim: "#FBF8EE", buttons: "#8A90A8", belt: undefined, low: "#5A5E72", lowD: "#3A3E52" , pattern: "stripes", patC: "rgba(255,255,255,0.16)", sash: "#14B8A8" }),
  feeder: woman({ ...B1, top: "#FF7A1E", topD: "#C8520A", trim: "#FF7A1E", sari: { c: "#FFD21E", cD: "#D09A00", border: "#E8283E" } , pattern: "bandhani", patC: "#E8283E", garland: true }),
};
const COS: Record<string, Costume> = Object.fromEntries(Object.entries(LOOKS).map(([k, l]) => [k, costume(l)]));
import { MONKEY_CFG, monkeyCostume } from "./monkey";
for (const [k, m] of Object.entries(MONKEY_CFG)) { COS[k] = monkeyCostume(m, { props: (c) => { drawBothProp(c, c.p.propBoth); drawProp(c, c.p.propL, 0); drawProp(c, c.p.propR, 1); }, cap: (g, cx, cy, w) => HATS.cap(g, cx, cy, w, "#22305A", "#141E3E", true) }); (LOOKS as Record<string, unknown>)[k] = { d: m.d }; }
export const PEOPLE = Object.keys(LOOKS);
/** draw a rigged person in design space (600 x 1000 body box, feet on y 975; props may reach outside the box) */
export const person = (g: G, who: string, p: RigPose, t = 0) => drawRig(g, COS[who], p, LOOKS[who].d, t);

/* ================= ANIMALS (design space 1000 x 700, ground y 660) ================= */
export type QPose = { x?: number; y?: number; face?: number; ph?: number; stride?: number; headA?: number; headY?: number; jaw?: number; chew?: number;
  expr?: "deadpan" | "smug" | "surprised" | "happy" | "worried" | "shout" | "guilty" | "shocked"; blink?: number; tail?: number; ear?: number; sq?: number; look?: number;
  air?: number; flap?: number; coat?: boolean; splat?: number; garland?: boolean; sweat?: boolean;
  rings?: boolean; band?: boolean; spy?: boolean; board?: string; wingsUp?: number; write?: boolean; pal?: number; bib?: boolean; pitch?: number; tag?: boolean; cone?: boolean };
export const quad = (g: G, sp: string, o: QPose, t = 0) => { if (sp === "cow") cow(g, o, t); else if (sp === "pigeon") pigeon(g, o, t); else if (sp === "racer") racer(g, o, t); else if (sp === "racerFly") racerFly(g, o, t); else if (sp === "legs") legs(g, o); else if (sp === "statue") statue(g, o); else if (BEASTS[sp]) beast(g, BEASTS[sp], o, t); };

/** big cartoon eye pair shared by the animals. e: lid/brow recipe */
const eyes = (g: G, o: QPose, lidCol: string, sp: number, y: number, r: number, browCol: string, ring?: string) => {
  const e = o.expr ?? "deadpan", look = o.look ?? 0;
  for (const s of [-1, 1]) {
    const x = s * sp + look * 6, big = e === "surprised" || e === "shocked" ? 1.2 : 1, ey = ell(x, y, r * big, r * 1.12 * big);
    if ((o.blink ?? 0) > 0.5) { g.strokeStyle = OUT; g.lineWidth = 9; g.lineCap = "round"; g.beginPath(); g.arc(x, y - 10, r * 0.86, Math.PI * 0.2, Math.PI * 0.8); g.stroke(); continue; }
    ink(g, ey, "#ffffff", 9);
    if (ring) { g.strokeStyle = ring; g.lineWidth = 7; g.beginPath(); g.ellipse(x, y, r * big - 8, r * 1.12 * big - 8, 0, 0, 7); g.stroke(); }
    const lk = e === "guilty" ? (look || 0.9) * 1.5 : look, ps = e === "shocked" ? 0.6 : e === "guilty" ? 0.8 : 1;
    g.fillStyle = "#17121c"; g.beginPath(); g.ellipse(x + lk * r * 0.36, y + 5, r * 0.46 * ps, r * 0.56 * ps, 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(x + lk * r * 0.36 - r * 0.16, y - r * 0.12, r * 0.17, 0, 7); g.fill();
    const lid = e === "deadpan" ? r * 0.98 : e === "smug" ? r * 0.84 : e === "happy" ? r * 0.5 : e === "worried" ? r * 0.4 : 0;
    const ly = y - r * 1.2 + lid, tl = e === "smug" ? s * -6 : 0;
    if (lid) { g.save(); g.clip(ey); g.fillStyle = lidCol; g.beginPath(); g.moveTo(x - r - 6, y - r * 1.6); g.lineTo(x + r + 6, y - r * 1.6); g.lineTo(x + r + 6, ly - tl); g.lineTo(x - r - 6, ly + tl); g.fill(); g.strokeStyle = OUT; g.lineWidth = 9; g.beginPath(); g.moveTo(x - r - 6, ly + tl); g.lineTo(x + r + 6, ly - tl); g.stroke(); g.restore(); g.lineWidth = 9; g.strokeStyle = OUT; g.stroke(ey); }
    const b = e === "worried" || e === "guilty" ? [-14, 12] : e === "surprised" || e === "shocked" ? [-20, -20] : e === "smug" ? (s > 0 ? [-8, -10] : [6, -2]) : e === "deadpan" ? [4, 0] : e === "shout" ? [14, -8] : [0, 0];
    g.strokeStyle = browCol; g.lineWidth = 12; g.lineCap = "round"; g.beginPath(); g.moveTo(x - s * r * 0.7, y - r * 1.62 + b[0]); g.lineTo(x + s * r * 0.8, y - r * 1.62 + b[1]); g.stroke();
  }
};

/* ---------- THE COW (zebu, side view, head turned 3/4 to camera): one of the 2,997 ---------- */
const COW = { body: "#F7F2E6", bodyD: "#CFC6B2", leg: "#EFE8D8", legD: "#C4BAA4", hoof: "#4A3A30", face: "#FAF6EC", faceD: "#D4CAB6", muzzle: "#F4B4B0", horn: "#E8DCC0", hornD: "#B8A888" };
export const cow = (g: G, o: QPose, t = 0) => {
  const C = COW, face = o.face ?? -1;
  const ground = 660, legU = 100, legL = 96, rx = 205, ry = 106;
  const bx = 500 + (o.x ?? 0), by = ground - (legU + legL - 4) - ry * 0.5 + (o.y ?? 0);
  const ph = o.ph, stride = o.stride ?? 0;
  const hips = [{ x: bx + face * rx * 0.6, front: true }, { x: bx - face * rx * 0.64, front: false }];
  const legsDraw = (near: boolean) => {
    for (const hp of hips) {
      const phase = (ph ?? 0) + (hp.front ? 0 : Math.PI) + (near ? 0 : Math.PI);
      const off = ph === undefined ? 0 : Math.cos(phase) * stride * -face, lift = ph === undefined ? 0 : Math.max(0, Math.sin(phase)) * 28;
      const H = { x: hp.x + (near ? 0 : face * 24), y: by + ry * 0.5 }, F = { x: hp.x + (near ? 0 : face * 24) + off, y: ground - 12 - lift };
      const kx = hp.front ? face : -face;
      let dx = F.x - H.x, dy = F.y - H.y, dd = Math.hypot(dx, dy); const mx = legU + legL - 1; if (dd > mx) { dx *= mx / dd; dy *= mx / dd; dd = mx; }
      const base = Math.atan2(dy, dx), A = Math.acos(Math.max(-1, Math.min(1, (legU ** 2 + dd ** 2 - legL ** 2) / (2 * legU * dd))));
      const k1 = { x: H.x + Math.cos(base + A) * legU, y: H.y + Math.sin(base + A) * legU }, k2 = { x: H.x + Math.cos(base - A) * legU, y: H.y + Math.sin(base - A) * legU };
      const K = (k1.x - k2.x) * kx >= 0 ? k1 : k2, Fp = { x: H.x + dx, y: H.y + dy };
      tube(g, [H, K, Fp], 50, near ? C.leg : C.legD, near ? C.legD : undefined, 34);
      g.save(); g.translate(Fp.x, Fp.y); ink(g, pth("M-30 -8 Q0 -18 30 -8 L34 16 L-34 16Z"), C.hoof, 8); g.restore();
    }
  };
  legsDraw(false);
  const tw = Math.sin(t / 6) * 0.3 + (o.tail ?? 0);
  g.save(); g.translate(bx - face * rx * 0.97, by - ry * 0.4); g.rotate(-face * (0.25 + tw)); g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 12 + LW * 2; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(-face * 12, 90, 0, 170); g.stroke(); g.strokeStyle = C.body; g.lineWidth = 12; g.stroke(); ink(g, ell(0, 186, 16, 28), "#4A3A30", 7); g.restore();
  legsDraw(true);
  const sq = o.sq ?? 1, Rx = rx / Math.sqrt(sq), Ry = ry * sq;
  const hx0 = bx + face * Rx * 0.5, hTop = by - Ry - 62;
  const barrel = pth(`M${bx - Rx} ${by} C${bx - Rx} ${by - Ry * 1.25} ${bx + Rx} ${by - Ry * 1.25} ${bx + Rx} ${by} C${bx + Rx} ${by + Ry * 1.15} ${bx - Rx} ${by + Ry * 1.15} ${bx - Rx} ${by}Z`);
  const hump = pth(`M${hx0 - 92} ${by - Ry * 0.6} C${hx0 - 80} ${hTop - 16} ${hx0 + 80} ${hTop - 16} ${hx0 + 92} ${by - Ry * 0.6}Z`);
  g.lineJoin = "round"; g.strokeStyle = OUT; g.lineWidth = LW * 2; g.stroke(hump); g.stroke(barrel); g.fillStyle = C.body; g.fill(hump); g.fill(barrel);
  cel(g, barrel, C.bodyD, bx, by + Ry * 0.98, Rx * 1.1, Ry * 0.5); gloss(g, hump, hx0 - 20, hTop + 34, 34, 14, -0.3, 0.5);
  // head on a short thick neck with a soft dewlap
  const hA = d2r(o.headA ?? 0), Hx = bx + face * (Rx + 84), Hy = by - Ry * 0.62 + (o.headY ?? 0);
  const n0 = { x: bx + face * Rx * 0.66, y: by - Ry * 0.86 }, n1 = { x: bx + face * Rx * 0.8, y: by + Ry * 0.62 };
  const nk = pth(`M${n0.x} ${n0.y} Q${Hx - face * 30} ${Hy - 90} ${Hx - face * 10} ${Hy - 40} L${Hx + face * 30} ${Hy + 110} Q${Hx - face * 30} ${by + Ry * 0.9} ${n1.x} ${n1.y}Z`);
  ink(g, nk, C.body); cel(g, nk, C.bodyD, Hx - face * 10, Hy + 130, 60, 50);
  if (o.garland ?? true) { for (let k = 0; k < 9; k++) { const u = k / 8, gx = n0.x + (n1.x - n0.x) * u + face * Math.sin(u * Math.PI) * 44, gy = n0.y + 20 + (n1.y - n0.y - 10) * u; ink(g, ell(gx, gy, 20, 20), k % 2 ? "#FFB21E" : "#F0741E", 6); } }
  g.save(); g.translate(Hx, Hy); g.rotate(hA * face);
  const e = o.expr ?? "deadpan", chew = o.chew ?? 0, jaw = Math.max(o.jaw ?? 0, e === "shout" ? 0.8 : 0);
  for (const s of [-1, 1]) { const hn = pth(`M${s * 44} -104 Q${s * 70} -180 ${s * 124} -196 Q${s * 100} -150 ${s * 84} -92Z`); ink(g, hn, C.horn, 9); cel(g, hn, C.hornD, s * 100, -130, 14, 40); }
  for (const s of [-1, 1]) { g.save(); g.translate(s * 86, -56); g.rotate(s * (0.5 + (o.ear ?? 0))); const ear = pth("M0 -16 Q70 -30 104 6 Q66 36 0 22Z"); g.scale(s, 1); ink(g, ear, C.face, 9); cel(g, ear, "#F0B8B0", 56, 6, 34, 10); g.restore(); }
  const hd = pth("M-88 -54 C-94 -128 94 -128 88 -54 C86 0 74 44 70 78 C66 132 36 152 0 152 C-36 152 -66 132 -70 78 C-74 44 -86 0 -88 -54Z"); ink(g, hd, C.face); cel(g, hd, C.faceD, 70, 40, 28, 110); gloss(g, hd, -34, -88, 32, 12, -0.3, 0.4);
  const cx = Math.sin(t / 3.2) * 12 * chew;
  if (jaw > 0.05) { const m = pth(`M-46 128 Q0 122 46 128 Q42 ${150 + jaw * 60} 0 ${154 + jaw * 64} Q-42 ${150 + jaw * 60} -46 128Z`); ink(g, m, "#7a1426", 9); g.save(); g.clip(m); g.fillStyle = "#e8506a"; g.beginPath(); g.ellipse(0, 152 + jaw * 62, 26, 14, 0, 0, 7); g.fill(); g.restore(); }
  else { const lip = pth(`M${-40 + cx} 138 Q${cx} 158 ${40 + cx} 138 Q${36 + cx} 170 ${cx} 174 Q${-36 + cx} 170 ${-40 + cx} 138Z`); ink(g, lip, "#E89C98", 8); }
  const mz = ell(0, 106, 70, 46); ink(g, mz, C.muzzle, 10); gloss(g, mz, -24, 88, 22, 8, -0.2, 0.4);
  for (const s of [-1, 1]) ink(g, ell(s * 28, 100, 10, 14, s * 0.3), "#B86A6A", 5);
  g.strokeStyle = OUT; g.lineWidth = 7; g.lineCap = "round"; g.beginPath(); if (e === "smug" || e === "happy") { g.moveTo(-34, 134); g.quadraticCurveTo(8, 148, 40, 126); } else { g.moveTo(-34, 134); g.lineTo(34, 134); } if (jaw <= 0.05) g.stroke();
  eyes(g, o, C.face, 40, -40, 30, "#8A7A5A");
  // long lashes
  if ((o.blink ?? 0) <= 0.5) { g.strokeStyle = OUT; g.lineWidth = 6; for (const s of [-1, 1]) for (const q of [0, 1]) { g.beginPath(); g.moveTo(s * (62 + q * 6), -56 + q * 12); g.lineTo(s * (80 + q * 6), -68 + q * 12); g.stroke(); } }
  g.restore();
};

/* ---------- THE PIGEON (the bridge's resident critic; unreal device), facing the camera ---------- */
const PIG = { body: "#93A1BE", bodyD: "#6C7A98", head: "#7E8CAC", headD: "#5C6A8A", wing: "#AEBAD2", bar: "#3A4258", neckG: "#2EC8A0", neckP: "#9A5AD8", beak: "#4A4A5A", cere: "#F8F4EC", foot: "#F0607A", belly: "#BCC8DC" };
export const pigeon = (g: G, o: QPose, t = 0) => {
  const face = o.face ?? 1, e = o.expr ?? "deadpan", say = o.jaw ?? 0, flap = o.flap ?? 0, sq = o.sq ?? 1;
  g.save(); g.translate(500 + (o.x ?? 0), 660 + (o.y ?? 0) - (o.air ?? 0)); g.scale(0.82 * face / Math.sqrt(sq), 0.82 * sq);
  const bob = Math.sin(t / 4) * 5 * (o.chew ?? 0);
  ink(g, pth("M-60 -170 L-200 -66 L-150 -34 L-40 -96Z"), PIG.bar, 10);
  for (const fx of [-46, 46]) {
    g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 22; g.beginPath(); g.moveTo(fx, -70); g.lineTo(fx, -14); g.stroke(); g.strokeStyle = PIG.foot; g.lineWidth = 11; g.stroke();
    for (const k of [-1, 0, 1]) { g.strokeStyle = OUT; g.lineWidth = 20; g.beginPath(); g.moveTo(fx, -14); g.lineTo(fx + k * 30 + 8, -4); g.stroke(); g.strokeStyle = PIG.foot; g.lineWidth = 10; g.stroke(); }
  }
  const body = pth("M0 -410 C-150 -410 -192 -264 -182 -190 C-172 -92 -92 -50 0 -50 C92 -50 172 -92 182 -190 C192 -264 150 -410 0 -410Z");
  ink(g, body, PIG.body); cel(g, body, PIG.bodyD, 150, -170, 90, 170, 0.2);
  g.save(); g.clip(body); g.fillStyle = PIG.belly; g.beginPath(); g.ellipse(-10, -130, 112, 92, 0, 0, 7); g.fill();
  g.fillStyle = PIG.neckG; g.beginPath(); g.ellipse(0, -384, 160, 70, 0, 0, 7); g.fill(); g.fillStyle = PIG.neckP; g.beginPath(); g.ellipse(0, -338, 160, 36, 0, 0, 7); g.fill();
  g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.ellipse(-60, -360, 30, 14, -0.3, 0, 7); g.fill(); g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.stroke(body);
  const wings = () => { for (const s of [-1, 1]) { g.save(); g.translate(s * 150, -326); g.rotate(-s * flap * 1.9); const w = pth(`M0 -10 C${s * 88} 40 ${s * 78} 184 ${s * 4} 240 C${s * -36} 172 ${s * -32} 60 0 -10Z`); ink(g, w, PIG.wing, 11); g.save(); g.clip(w); g.strokeStyle = PIG.bar; g.lineWidth = 17; for (const yy of [132, 180]) { g.beginPath(); g.moveTo(s * -44, yy + 18); g.lineTo(s * 96, yy - 18); g.stroke(); } g.restore(); g.restore(); } };
  if (!o.coat || flap > 0.05) wings();
  if (o.coat) {
    const ct = pth("M-124 -396 Q0 -426 124 -396 L220 -86 Q0 -38 -220 -86Z"); ink(g, ct, "#FFD21E", 12); cel(g, ct, "#D8A000", 160, -200, 70, 170, 0.2); gloss(g, ct, -80, -240, 18, 90, 0.2, 0.4);
    g.strokeStyle = OUT; g.lineWidth = 6; g.beginPath(); g.moveTo(0, -404); g.lineTo(0, -60); g.stroke(); for (const yy of [-320, -240, -160]) ink(g, ell(24, yy, 13, 13), "#F8F4E8", 5);
    const hood = ell(0, -486 + bob, 146, 142); ink(g, hood, "#FFD21E", 12); cel(g, hood, "#D8A000", 100, -470 + bob, 60, 120);
  }
  const hy = -480 + bob; const hd = ell(0, hy, 114, 110); ink(g, hd, PIG.head); cel(g, hd, PIG.headD, 104, hy + 30, 50, 90); gloss(g, hd, -44, hy - 62, 34, 14, -0.3, 0.3);
  // beak: lower mandible opens for his one-word reviews
  const by = hy + 34;
  if (say > 0.05) { const lo = pth(`M-32 ${by + 20} L32 ${by + 20} L0 ${by + 58 + say * 70}Z`); ink(g, lo, "#C8425A", 8); }
  const up = pth(`M-34 ${by} Q0 ${by - 16} 34 ${by} L0 ${by + 62 - say * 14}Z`); ink(g, up, PIG.beak, 9); gloss(g, up, -8, by + 16, 8, 14, 0, 0.3);
  ink(g, ell(0, by, 30, 15), PIG.cere, 7);
  if (e === "smug" || e === "happy") { g.strokeStyle = OUT; g.lineWidth = 8; g.lineCap = "round"; g.beginPath(); g.moveTo(30, by + 22); g.quadraticCurveTo(48, by + 20, 58, by + 2); g.stroke(); }
  g.save(); g.translate(0, hy); eyes(g, o, PIG.head, 50, -14, 38, "#2A3046", "#FF9A1E"); g.restore();
  if (o.sweat || e === "guilty") { const d = pth(`M132 ${hy - 96} Q108 ${hy - 56} 132 ${hy - 40} Q156 ${hy - 56} 132 ${hy - 96}Z`); ink(g, d, "#7EC8F8", 7); }
  if ((o.splat ?? 0) > 0) { const k = o.splat!; g.save(); g.translate(26, hy - 92); g.scale(k, k); const sp = pth("M-70 0 Q-96 -30 -60 -34 Q-64 -70 -24 -52 Q0 -86 24 -52 Q66 -66 58 -30 Q96 -20 70 6 Q84 40 44 26 L40 70 Q30 84 22 68 L20 30 Q0 44 -22 28 L-30 54 Q-40 62 -44 50 L-42 22 Q-80 30 -70 0Z"); ink(g, sp, "#C8201E", 9); gloss(g, sp, -14, -24, 22, 9, -0.2, 0.5); g.restore(); }
  g.restore();
};

/* ---------- GOAT, TIGER, HORSE: one side-view body builder, heads turned to the camera ---------- */
type BCfg = { rx: number; ry: number; legU: number; legL: number; legW: number; legW2: number; body: string; bodyD: string; leg: string; legD: string; foot: string; paw?: boolean; hd: [number, number]; neckT: number;
  tail: (g: G, face: number, tw: number, C: BCfg) => void; deco?: (g: G, bx: number, by: number, Rx: number, Ry: number, face: number) => void; mane?: string; head: (g: G, o: QPose, t: number, C: BCfg) => void };
const beast = (g: G, C: BCfg, o: QPose, t: number) => {
  const face = o.face ?? -1, ground = 660, { rx, ry, legU, legL } = C;
  const bx = 500 + (o.x ?? 0), by = ground - (legU + legL - 4) - ry * 0.5 + (o.y ?? 0), ph = o.ph, stride = o.stride ?? 0;
  const hips = [{ x: bx + face * rx * 0.62, front: true }, { x: bx - face * rx * 0.66, front: false }];
  const legsDraw = (near: boolean) => {
    for (const hp of hips) {
      const phase = (ph ?? 0) + (hp.front ? 0 : Math.PI) + (near ? 0 : Math.PI);
      const off = ph === undefined ? 0 : Math.cos(phase) * stride * -face, lift = ph === undefined ? 0 : Math.max(0, Math.sin(phase)) * 26;
      const H = { x: hp.x + (near ? 0 : face * 20), y: by + ry * 0.45 }, F = { x: hp.x + (near ? 0 : face * 20) + off, y: ground - 12 - lift };
      const kx = hp.front ? face : -face;
      let dx = F.x - H.x, dy = F.y - H.y, dd = Math.hypot(dx, dy); const mx = legU + legL - 1; if (dd > mx) { dx *= mx / dd; dy *= mx / dd; dd = mx; }
      const base = Math.atan2(dy, dx), A = Math.acos(Math.max(-1, Math.min(1, (legU ** 2 + dd ** 2 - legL ** 2) / (2 * legU * dd))));
      const k1 = { x: H.x + Math.cos(base + A) * legU, y: H.y + Math.sin(base + A) * legU }, k2 = { x: H.x + Math.cos(base - A) * legU, y: H.y + Math.sin(base - A) * legU };
      const K = (k1.x - k2.x) * kx >= 0 ? k1 : k2, Fp = { x: H.x + dx, y: H.y + dy };
      tube(g, [H, K, Fp], C.legW, near ? C.leg : C.legD, near ? C.legD : undefined, C.legW2);
      g.save(); g.translate(Fp.x, Fp.y); const k = C.legW2 / 34;
      if (C.paw) ink(g, ell(face * 10, 2, C.legW2 * 0.78, 17), near ? C.foot : C.legD, 8); else ink(g, pth(`M${-30 * k} -8 Q0 ${-18 * k} ${30 * k} -8 L${34 * k} 16 L${-34 * k} 16Z`), C.foot, 8);
      g.restore();
    }
  };
  legsDraw(false);
  g.save(); g.translate(bx - face * rx * 0.95, by - ry * 0.4); C.tail(g, face, Math.sin(t / 6) * 0.3 + (o.tail ?? 0), C); g.restore();
  legsDraw(true);
  const sq = o.sq ?? 1, Rx = rx / Math.sqrt(sq), Ry = ry * sq;
  const barrel = pth(`M${bx - Rx} ${by} C${bx - Rx} ${by - Ry * 1.25} ${bx + Rx} ${by - Ry * 1.25} ${bx + Rx} ${by} C${bx + Rx} ${by + Ry * 1.15} ${bx - Rx} ${by + Ry * 1.15} ${bx - Rx} ${by}Z`);
  const Hx = bx + face * (Rx + C.hd[0]), Hy = by + C.hd[1] + (o.headY ?? 0);
  const n0 = { x: bx + face * Rx * 0.42, y: by - Ry * 0.84 }, n1 = { x: bx + face * Rx * 0.9, y: by + Ry * 0.5 };
  const nk = pth(`M${n0.x} ${n0.y} Q${(n0.x + Hx) / 2 - face * 10} ${(n0.y + Hy) / 2 - 30} ${Hx - face * C.neckT} ${Hy - 30} L${Hx + face * C.neckT * 0.5} ${Hy + 60} Q${(n1.x + Hx) / 2 + face * 10} ${(n1.y + Hy) / 2 + 20} ${n1.x} ${n1.y}Z`);
  if (C.mane) { g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 62; g.beginPath(); g.moveTo(n0.x - face * 6, n0.y + 16); g.quadraticCurveTo((n0.x + Hx) / 2 - face * 34, (n0.y + Hy) / 2 - 44, Hx - face * (C.neckT + 6), Hy - 60); g.stroke(); g.strokeStyle = C.mane; g.lineWidth = 44; g.stroke(); }
  ink(g, nk, C.body); ink(g, barrel, C.body); cel(g, barrel, C.bodyD, bx, by + Ry * 0.98, Rx * 1.1, Ry * 0.5);
  if (C.deco) { g.save(); g.clip(barrel); C.deco(g, bx, by, Rx, Ry, face); g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(barrel); }
  // blend the neck into the chest
  g.save(); g.clip(nk); g.fillStyle = C.body; g.beginPath(); g.ellipse(bx + face * Rx * 0.62, by - Ry * 0.2, Rx * 0.42, Ry * 0.9, 0, 0, 7); g.fill(); g.restore();
  g.save(); g.translate(Hx, Hy); g.rotate(d2r(o.headA ?? 0) * face); C.head(g, o, t, C); g.restore();
};
const hairTail = (col: string, len: number) => (g: G, face: number, tw: number) => { g.rotate(-face * (0.3 + tw)); const p = pth(`M-14 0 Q${-face * 60} ${len * 0.5} ${-face * 20} ${len} Q${face * 10} ${len * 0.6} 14 0Z`); ink(g, p, col, 10); };
const mouthLine = (g: G, y: number, w: number, e: string, jaw: number, cx = 0) => {
  if (jaw > 0.05) { const m = pth(`M${-w} ${y} Q0 ${y - 6} ${w} ${y} Q${w - 4} ${y + 22 + jaw * 50} 0 ${y + 26 + jaw * 54} Q${-w + 4} ${y + 22 + jaw * 50} ${-w} ${y}Z`); ink(g, m, "#7a1426", 8); g.save(); g.clip(m); g.fillStyle = "#e8506a"; g.beginPath(); g.ellipse(0, y + 26 + jaw * 52, w * 0.6, 12, 0, 0, 7); g.fill(); g.restore(); return; }
  g.strokeStyle = OUT; g.lineWidth = 7; g.lineCap = "round"; g.beginPath(); if (e === "smug" || e === "happy") { g.moveTo(-w + cx, y); g.quadraticCurveTo(cx + 6, y + 16, w + cx, y - 8); } else if (e === "worried" || e === "guilty") { g.moveTo(-w + cx, y + 6); g.quadraticCurveTo(cx, y - 8, w + cx, y + 6); } else { g.moveTo(-w + cx, y); g.lineTo(w + cx, y); } g.stroke();
};
const goatHead = (g: G, o: QPose, t: number, C: BCfg) => {
  const e = o.expr ?? "deadpan", jaw = Math.max(o.jaw ?? 0, e === "shout" ? 0.8 : 0), cx = Math.sin(t / 2.6) * 10 * (o.chew ?? 0);
  g.scale(0.8, 0.8);
  for (const s of [-1, 1]) { const hn = pth(`M${s * 26} -104 Q${s * 40} -196 ${s * 112} -214 Q${s * 78} -170 ${s * 66} -96Z`); ink(g, hn, "#D8C8A0", 9); cel(g, hn, "#A89468", s * 90, -150, 12, 44); }
  for (const s of [-1, 1]) { g.save(); g.translate(s * 76, -44); g.rotate(s * (1.0 + (o.ear ?? 0))); const ear = pth("M0 -16 Q70 -30 108 6 Q66 36 0 22Z"); g.scale(s, 1); ink(g, ear, C.body, 9); cel(g, ear, "#F0B8B0", 56, 6, 34, 10); g.restore(); }
  const bd = pth("M-26 132 Q0 146 26 132 L8 232 Q0 246 -8 232Z"); ink(g, bd, C.bodyD, 9);
  const hd = pth("M-80 -54 C-86 -124 86 -124 80 -54 C78 0 64 44 58 78 C54 126 30 144 0 144 C-30 144 -54 126 -58 78 C-64 44 -78 0 -80 -54Z"); ink(g, hd, C.body); cel(g, hd, C.bodyD, 64, 40, 24, 100); gloss(g, hd, -30, -88, 28, 11, -0.3, 0.4);
  const mz = ell(cx * 0.5, 102, 54, 36); ink(g, mz, "#F4C4BC", 9); for (const s of [-1, 1]) ink(g, ell(s * 20 + cx * 0.5, 96, 7, 10, s * 0.3), "#B86A6A", 4);
  mouthLine(g, 118, 26, e, jaw, cx);
  eyes(g, o, C.body, 38, -38, 28, "#6A5A3A", "#F2C230");
};
const tigerHead = (g: G, o: QPose) => {
  const e = o.expr ?? "deadpan", jaw = Math.max(o.jaw ?? 0, e === "shout" ? 0.9 : 0), OR = "#FF8A1E", ORD = "#D85E0A", BK = "#241A1C";
  for (const s of [-1, 1]) { const er = ell(s * 92, -92, 40, 40); ink(g, er, OR, 10); ink(g, ell(s * 92, -88, 20, 20), "#F8D8C8", 5); }
  const hd = pth("M-136 -10 C-140 -124 140 -124 136 -10 C132 76 78 118 0 118 C-78 118 -132 76 -136 -10Z"); ink(g, hd, OR); cel(g, hd, ORD, 110, 30, 44, 100);
  g.save(); g.clip(hd); g.fillStyle = "#FFF8EC"; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 86, 60, 62, 50, 0, 0, 7); g.fill(); }
  g.strokeStyle = BK; g.lineCap = "round"; g.lineWidth = 15; for (const k of [-34, 0, 34]) { g.beginPath(); g.moveTo(k, -122); g.lineTo(k * 0.7, -78 - (k ? 0 : 14)); g.stroke(); }
  for (const s of [-1, 1]) for (const yy of [-16, 22, 60]) { g.beginPath(); g.moveTo(s * 144, yy); g.lineTo(s * 104, yy + 8); g.stroke(); }
  g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.stroke(hd);
  const mz = ell(0, 58, 66, 46); ink(g, mz, "#FFF8EC", 9);
  ink(g, pth("M-22 30 L22 30 L0 54Z"), "#F0607A", 8);
  if (jaw > 0.05) mouthLine(g, 70, 30, e, jaw); else { g.strokeStyle = OUT; g.lineWidth = 7; g.lineCap = "round"; g.beginPath(); g.moveTo(0, 54); g.lineTo(0, 70); g.moveTo(-34, 66 + (e === "worried" ? 8 : 0)); g.quadraticCurveTo(-16, 84, 0, 70); g.quadraticCurveTo(16, 84, 34, 66 + (e === "worried" ? 8 : 0)); g.stroke(); }
  g.strokeStyle = OUT; g.lineWidth = 4; for (const s of [-1, 1]) for (const k of [0, 1]) { g.beginPath(); g.moveTo(s * 50, 56 + k * 14); g.lineTo(s * 150, 44 + k * 30); g.stroke(); }
  eyes(g, o, OR, 50, -26, 30, BK, "#FFD21E");
};
const horseHead = (g: G, o: QPose, _t: number, C: BCfg) => {
  const e = o.expr ?? "deadpan", jaw = o.jaw ?? 0;
  for (const s of [-1, 1]) { const er = pth(`M${s * 30} -112 L${s * 62} -196 L${s * 84} -104Z`); ink(g, er, C.body, 9); }
  const hd = pth("M-70 -70 C-76 -134 76 -134 70 -70 C68 0 56 70 52 124 C48 176 28 194 0 194 C-28 194 -48 176 -52 124 C-56 70 -68 0 -70 -70Z"); ink(g, hd, C.body); cel(g, hd, C.bodyD, 56, 40, 22, 130);
  g.save(); g.clip(hd); g.fillStyle = "#FFF8EC"; g.beginPath(); g.moveTo(-16, -130); g.quadraticCurveTo(-30, 20, -22, 110); g.lineTo(22, 110); g.quadraticCurveTo(30, 20, 16, -130); g.fill(); g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.stroke(hd);
  const fl = pth("M-50 -116 Q0 -170 50 -116 Q30 -70 6 -84 Q-20 -60 -50 -116Z"); ink(g, fl, C.mane ?? "#2A2026", 9);
  const mz = ell(0, 150, 50, 42); ink(g, mz, "#C8A084", 9); for (const s of [-1, 1]) ink(g, ell(s * 20, 144, 8, 12, s * 0.3), "#5E3A2A", 4);
  mouthLine(g, 168, 24, e, jaw);
  g.strokeStyle = "#E8283E"; g.lineWidth = 9; g.beginPath(); g.moveTo(-58, 84); g.lineTo(58, 84); g.stroke();
  eyes(g, o, C.body, 36, -44, 25, "#3A2414");
};
const bullHead = (g: G, o: QPose, t: number, C: BCfg) => {
  const e = o.expr ?? "deadpan", jaw = o.jaw ?? 0, dark = C.body === "#4A4656", cx = Math.sin(t / 2.6) * 8 * (o.chew ?? 0);
  for (const s of [-1, 1]) { const hn = dark ? pth(`M${s * 50} -96 Q${s * 150} -110 ${s * 170} -190 Q${s * 110} -150 ${s * 60} -130Z`) : pth(`M${s * 40} -104 Q${s * 70} -200 ${s * 30} -236 Q${s * 96} -196 ${s * 84} -100Z`); ink(g, hn, dark ? "#B8B0A0" : "#E8DCC0", 9); }
  for (const s of [-1, 1]) { g.save(); g.translate(s * 86, -50); g.rotate(s * (0.5 + (o.ear ?? 0))); const ear = pth("M0 -18 Q70 -34 110 4 Q66 38 0 22Z"); g.scale(s, 1); ink(g, ear, C.body, 9); cel(g, ear, "#F0B8B0", 56, 6, 34, 10); g.restore(); }
  const hd = pth("M-92 -60 C-98 -134 98 -134 92 -60 C90 0 74 50 68 90 C64 140 34 160 0 160 C-34 160 -64 140 -68 90 C-74 50 -90 0 -92 -60Z"); ink(g, hd, C.body); cel(g, hd, C.bodyD, 74, 40, 26, 110);
  const mz = ell(cx * 0.5, 112, 64, 44); ink(g, mz, dark ? "#6A6676" : "#F4B4B0", 9); for (const s of [-1, 1]) ink(g, ell(s * 24 + cx * 0.5, 104, 9, 12, s * 0.3), "#3A2A30", 4);
  mouthLine(g, 132, 28, e, jaw, cx);
  if (!dark) { g.strokeStyle = "#E8283E"; g.lineWidth = 10; g.beginPath(); g.moveTo(-70, -96); g.quadraticCurveTo(0, -76, 70, -96); g.stroke(); ink(g, ell(0, -80, 13, 13), GOLD, 5); }
  eyes(g, o, C.body, 44, -40, 30, "#3A2414");
};
/** Sheru: a small white-and-brown puppy with floppy ears, a wagging tail and a red collar */
const pupHead = (g: G, o: QPose, t: number, C: BCfg) => {
  const e = o.expr ?? "happy", jaw = Math.max(o.jaw ?? 0, e === "shout" ? 0.9 : 0), dark = C.body === "#1E1828", BR = dark ? "#1E1828" : "#B8703A", BRD = dark ? "#141020" : "#8A4E22";
  // red collar under the chin
  if (o.garland) { const col = pth("M-70 96 Q0 136 70 96 L74 126 Q0 168 -74 126Z"); ink(g, col, "#E8283E", 9); ink(g, ell(0, 150, 15, 15), GOLD, 5); }
  for (const s of [-1, 1]) { g.save(); g.translate(s * 92, -60); g.rotate(s * (0.25 + (o.ear ?? 0) + Math.sin(t / 5 + s) * 0.04)); const ear = pth("M-30 -20 Q10 -40 34 -10 Q50 70 16 120 Q-20 132 -34 90 Q-44 30 -30 -20Z"); g.scale(s, 1); ink(g, ear, BR, 10); cel(g, ear, BRD, 20, 70, 22, 50); g.restore(); }
  const hd = pth("M-112 -20 C-116 -128 116 -128 112 -20 C110 60 70 112 0 112 C-70 112 -110 60 -112 -20Z"); ink(g, hd, C.body); cel(g, hd, C.bodyD, 92, 30, 36, 90); gloss(g, hd, -40, -84, 34, 12, -0.3, 0.4);
  g.save(); g.clip(hd); g.fillStyle = BR; g.beginPath(); g.ellipse(58, -34, 62, 70, 0.2, 0, 7); g.fill(); g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.stroke(hd);
  const mz = ell(0, 52, 56, 42); ink(g, mz, dark ? "#241C30" : "#FFFDF6", 9);
  ink(g, pth("M-22 22 Q0 12 22 22 Q14 48 0 50 Q-14 48 -22 22Z"), dark ? "#0E0A14" : "#2A2026", 6);
  if (jaw > 0.05 || e === "happy") { const j = Math.max(jaw, e === "happy" ? 0.35 : 0); const m = pth(`M-30 62 Q0 56 30 62 Q26 ${84 + j * 44} 0 ${88 + j * 46} Q-26 ${84 + j * 44} -30 62Z`); ink(g, m, "#7a1426", 8); const tg = ell(0, 84 + j * 40, 15, 12 + j * 16); ink(g, tg, "#FF7A9A", 5); }
  else mouthLine(g, 68, 24, e, 0);
  eyes(g, o, C.body, 46, -26, 30, "#6A4A2A");
};
const BEASTS: Record<string, BCfg> = {
  pup: { rx: 118, ry: 74, legU: 50, legL: 46, legW: 40, legW2: 34, paw: true, body: "#FFFDF6", bodyD: "#D8D0BC", leg: "#FFFDF6", legD: "#D8D0BC", foot: "#FFFDF6", hd: [10, -96], neckT: 56,
    tail: (g, face, tw) => { g.rotate(-face * (2.2 + tw * 2.4)); const p = pth("M-14 0 Q-10 70 0 96 Q18 70 14 0Z"); ink(g, p, "#B8703A", 9); },
    deco: (g, bx, by, Rx, Ry, face) => { g.fillStyle = "#B8703A"; g.beginPath(); g.ellipse(bx - face * Rx * 0.35, by - Ry * 0.5, Rx * 0.42, Ry * 0.7, 0.3, 0, 7); g.fill(); g.beginPath(); g.ellipse(bx + face * Rx * 0.5, by + Ry * 0.7, Rx * 0.2, Ry * 0.4, 0, 0, 7); g.fill(); }, head: pupHead },
  pupS: { rx: 118, ry: 74, legU: 50, legL: 46, legW: 40, legW2: 34, paw: true, body: "#1E1828", bodyD: "#141020", leg: "#1E1828", legD: "#141020", foot: "#1E1828", hd: [10, -96], neckT: 56,
    tail: (g, face, tw) => { g.rotate(-face * (2.2 + tw * 2.4)); const p = pth("M-14 0 Q-10 70 0 96 Q18 70 14 0Z"); ink(g, p, "#1E1828", 9); },
    deco: (g, bx, by, Rx, Ry, face) => { g.fillStyle = "#1E1828"; g.beginPath(); g.ellipse(bx - face * Rx * 0.35, by - Ry * 0.5, Rx * 0.42, Ry * 0.7, 0.3, 0, 7); g.fill(); g.beginPath(); g.ellipse(bx + face * Rx * 0.5, by + Ry * 0.7, Rx * 0.2, Ry * 0.4, 0, 0, 7); g.fill(); }, head: pupHead },
  bull: { rx: 215, ry: 104, legU: 96, legL: 92, legW: 46, legW2: 34, body: "#F7F2E6", bodyD: "#CFC6B2", leg: "#EFE8D8", legD: "#C4BAA4", foot: "#4A3A30", hd: [44, -120], neckT: 70, tail: hairTail("#4A3A30", 200),
    deco: (g, bx, by, Rx, Ry, face) => { g.fillStyle = "#E4DCC8"; g.beginPath(); g.ellipse(bx + face * Rx * 0.5, by - Ry * 1.1, Rx * 0.26, Ry * 0.5, 0, 0, 7); g.fill(); }, head: bullHead },
  buffalo: { rx: 215, ry: 108, legU: 90, legL: 86, legW: 50, legW2: 38, body: "#4A4656", bodyD: "#2E2A38", leg: "#4A4656", legD: "#2E2A38", foot: "#1E1A22", hd: [44, -110], neckT: 74, tail: hairTail("#1E1A22", 190), head: bullHead },
  goat: { rx: 150, ry: 82, legU: 70, legL: 66, legW: 34, legW2: 24, body: "#F8F4EA", bodyD: "#CFC8B6", leg: "#EFE9DA", legD: "#C4BCA8", foot: "#4A3A30", hd: [34, -150], neckT: 40, tail: (g, face) => { g.rotate(face * 0.9); ink(g, pth("M-12 0 Q0 -64 16 -56 Q20 -20 12 0Z"), "#F8F4EA", 9); }, head: goatHead },
  goatB: { rx: 150, ry: 82, legU: 70, legL: 66, legW: 34, legW2: 24, body: "#C88A4A", bodyD: "#96602A", leg: "#B87A3E", legD: "#8A5626", foot: "#3A2A20", hd: [34, -150], neckT: 40, tail: (g, face) => { g.rotate(face * 0.9); ink(g, pth("M-12 0 Q0 -64 16 -56 Q20 -20 12 0Z"), "#C88A4A", 9); },
    deco: (g, bx, by, Rx, Ry) => { g.fillStyle = "#F8F4EA"; g.beginPath(); g.ellipse(bx - Rx * 0.2, by + Ry * 0.3, Rx * 0.36, Ry * 0.8, 0.3, 0, 7); g.fill(); }, head: goatHead },
  tiger: { rx: 205, ry: 92, legU: 84, legL: 80, legW: 54, legW2: 46, paw: true, body: "#FF8A1E", bodyD: "#D85E0A", leg: "#FF8A1E", legD: "#D85E0A", foot: "#FFF8EC", hd: [40, -92], neckT: 80,
    tail: (g, face, tw) => { g.rotate(-face * (0.9 + tw)); const p = pth(`M0 0 Q${-face * 30} 110 ${-face * 90} 170 Q${-face * 150} 210 ${-face * 170} 150`); g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 46; g.stroke(p); g.strokeStyle = "#FF8A1E"; g.lineWidth = 26; g.stroke(p); g.strokeStyle = "#241A1C"; g.lineWidth = 26; g.setLineDash([16, 34]); g.stroke(p); g.setLineDash([]); },
    deco: (g, bx, by, Rx, Ry, face) => { g.fillStyle = "#FFF8EC"; g.beginPath(); g.ellipse(bx, by + Ry * 1.1, Rx * 0.8, Ry * 0.42, 0, 0, 7); g.fill(); g.strokeStyle = "#241A1C"; g.lineCap = "round"; for (let k = -3; k <= 3; k++) { const x = bx + k * Rx * 0.25; g.lineWidth = 24; g.beginPath(); g.moveTo(x, by - Ry * 1.3); g.quadraticCurveTo(x - face * 16, by - Ry * 0.5, x - face * 4, by + Ry * 0.05); g.stroke(); } },
    head: tigerHead },
  horse: { rx: 205, ry: 90, legU: 112, legL: 108, legW: 40, legW2: 28, body: "#A8683A", bodyD: "#7A4420", leg: "#A8683A", legD: "#7A4420", foot: "#2A2020", hd: [64, -210], neckT: 62, mane: "#2A2026", tail: hairTail("#2A2026", 230), head: horseHead },
  horseW: { rx: 205, ry: 90, legU: 112, legL: 108, legW: 40, legW2: 28, body: "#F8F4EA", bodyD: "#CFC8B6", leg: "#EFE9DA", legD: "#C4BCA8", foot: "#4A3A30", hd: [64, -210], neckT: 62, mane: "#B8B4BC", tail: hairTail("#B8B4BC", 230), head: horseHead },
};
/** Queen Victoria as her bronze statue on a marble plinth (the only way she appears) */
export const statue = (g: G, o: QPose) => {
  const BR = "#5E8A76", BRD = "#3A5E4E", BRL = "#9AC4AE";
  g.save(); g.translate(500 + (o.x ?? 0), 660);
  const pl = pth("M-196 0 L196 0 L176 -40 L176 -196 L196 -220 L-196 -220 L-176 -196 L-176 -40Z"); ink(g, pl, "#F8F4EA", 11); cel(g, pl, "#CFC8B8", 160, -110, 40, 130);
  ink(g, rect(-124, -166, 248, 84), "#E8E0CC", 6); g.fillStyle = "#7A6A4A"; g.font = "bold 46px Georgia"; g.textAlign = "center"; g.fillText("VICTORIA", 0, -108);
  const th = pth("M-118 -220 L-118 -500 Q0 -548 118 -500 L118 -220Z"); ink(g, th, BRD, 11);
  const body = pth("M-180 -220 Q-194 -336 -112 -444 Q0 -486 112 -444 Q194 -336 180 -220Z"); ink(g, body, BR, 12); cel(g, body, BRD, 146, -300, 60, 130); gloss(g, body, -74, -366, 20, 60, 0.3, 0.25);
  g.save(); g.clip(body); g.strokeStyle = BRD; g.lineWidth = 9; g.lineCap = "round"; for (const k of [-96, -34, 40, 104]) { g.beginPath(); g.moveTo(k * 0.5, -430); g.quadraticCurveTo(k, -320, k * 1.3, -220); g.stroke(); } g.restore();
  g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 22; g.beginPath(); g.moveTo(118, -250); g.lineTo(158, -520); g.stroke(); g.strokeStyle = BRL; g.lineWidth = 10; g.stroke(); ink(g, ell(160, -534, 18, 18), BRL, 8);
  const orb = ell(-112, -330, 36, 36); ink(g, orb, BRL, 9); g.strokeStyle = OUT; g.lineWidth = 7; g.beginPath(); g.moveTo(-112, -366); g.lineTo(-112, -396); g.moveTo(-126, -384); g.lineTo(-98, -384); g.stroke();
  const veil = pth("M-88 -424 C-116 -566 116 -566 88 -424 L104 -366 L-104 -366Z"); ink(g, veil, BRD, 10);
  const hd = ell(0, -500, 70, 72); ink(g, hd, BRL, 10); cel(g, hd, BRD, 42, -480, 30, 50); gloss(g, hd, -24, -530, 18, 9, -0.3, 0.3);
  g.strokeStyle = OUT; g.lineWidth = 6; for (const s of [-1, 1]) { g.beginPath(); g.arc(s * 24, -510, 12, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); } g.beginPath(); g.moveTo(-12, -468); g.lineTo(12, -468); g.stroke();
  const cr = pth("M-38 -558 L-38 -600 L-19 -580 L0 -610 L19 -580 L38 -600 L38 -558Z"); ink(g, cr, BRL, 8);
  g.restore();
};
export type { Expr };

/* ================= THE SPY PIGEON SHORT ================= */
/* ---------- THE RACER (the suspect): front view built on the bridge pigeon, plus race rings, a headband, wing writing and a few unreal props ---------- */
type RPal = typeof PIG;
const RPALS: RPal[] = [
  { ...PIG, body: "#A9B7D6", bodyD: "#7E8CB0", head: "#93A1C4", headD: "#6E7CA0", wing: "#C2CCE2", belly: "#DCE4F2" },
  { ...PIG, body: "#F4EDE0", bodyD: "#CDBFA8", head: "#EFE6D6", headD: "#C8B89C", wing: "#C89A6A", bar: "#8A5A32", neckG: "#E8C8A0", neckP: "#D8A878", belly: "#FFFFFF" },
  { ...PIG, body: "#3A3A4E", bodyD: "#22222E", head: "#2E2E40", headD: "#1A1A26", wing: "#4A4A62", bar: "#16161E", neckG: "#4A4A6A", neckP: "#3A3A5A", beak: "#16161E", cere: "#3A3A4E", foot: "#4A4A5A", belly: "#4E4E66" },
  { ...PIG, body: "#FFFFFF", bodyD: "#CCD4E4", head: "#FFFFFF", headD: "#CCD4E4", wing: "#B8C4D8", bar: "#3A4258", neckG: "#FFFFFF", neckP: "#F0F4FA", beak: "#FFB21E", cere: "#FFD86A", foot: "#FFB21E", belly: "#FFFFFF" },
];
/** scribbles that look like writing and say nothing */
const glyph = (g: G, x: number, y: number, k: number, v: number) => {
  g.save(); g.translate(x, y); g.scale(k, k); g.beginPath();
  if (v % 3 === 0) { g.moveTo(-14, -14); g.lineTo(14, -14); g.moveTo(2, -20); g.lineTo(-2, 18); g.moveTo(-16, 2); g.lineTo(16, 4); g.moveTo(-12, 18); g.lineTo(14, 16); }
  else if (v % 3 === 1) { g.moveTo(-13, -15); g.lineTo(13, -15); g.lineTo(11, 4); g.moveTo(-13, -15); g.lineTo(-11, 6); g.moveTo(-16, 18); g.lineTo(-4, 8); g.moveTo(16, 18); g.lineTo(4, 8); }
  else { g.moveTo(-16, -12); g.lineTo(16, -12); g.moveTo(-6, -20); g.lineTo(-10, 16); g.moveTo(8, -20); g.lineTo(8, 10); g.quadraticCurveTo(8, 18, 16, 16); g.moveTo(-16, 4); g.lineTo(12, 2); }
  g.stroke(); g.restore();
};
const legRing = (g: G, x: number, y: number, w: number, h: number, col: string, dark: string) => { const r = pth(`M${x - w / 2} ${y - h / 2} Q${x} ${y - h / 2 - h * 0.18} ${x + w / 2} ${y - h / 2} L${x + w / 2} ${y + h / 2} Q${x} ${y + h / 2 + h * 0.18} ${x - w / 2} ${y + h / 2}Z`); ink(g, r, col, Math.max(5, w * 0.12)); cel(g, r, dark, x + w * 0.4, y, w * 0.26, h); gloss(g, r, x - w * 0.22, y - h * 0.1, w * 0.1, h * 0.3, 0, 0.7); };
export const racer = (g: G, o: QPose, t = 0) => {
  const C = RPALS[o.pal ?? 0], face = o.face ?? 1, e = o.expr ?? "deadpan", say = o.jaw ?? 0, flap = o.flap ?? 0, sq = o.sq ?? 1, up = o.wingsUp ?? 0;
  g.save(); g.translate(500 + (o.x ?? 0), 660 + (o.y ?? 0) - (o.air ?? 0)); g.scale(0.82 * face / Math.sqrt(sq), 0.82 * sq);
  const bob = Math.sin(t / 4) * 5 * (o.chew ?? 0);
  ink(g, pth("M-60 -170 L-200 -66 L-150 -34 L-40 -96Z"), C.bar, 10);
  const tuck = (o.air ?? 0) > 40 ? 30 : 0;
  for (const fx of [-46, 46]) {
    g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 22; g.beginPath(); g.moveTo(fx, -70); g.lineTo(fx, -14 - tuck); g.stroke(); g.strokeStyle = C.foot; g.lineWidth = 11; g.stroke();
    for (const k of [-1, 0, 1]) { g.strokeStyle = OUT; g.lineWidth = 20; g.beginPath(); g.moveTo(fx, -14 - tuck); g.lineTo(fx + k * 30 + 8, -4 - tuck); g.stroke(); g.strokeStyle = C.foot; g.lineWidth = 10; g.stroke(); }
    if (o.rings) legRing(g, fx, -40 - tuck, 34, 20, fx < 0 ? "#F0914A" : "#E4E9F2", fx < 0 ? "#B85A1E" : "#9AA4B8");
  }
  const body = pth("M0 -410 C-150 -410 -192 -264 -182 -190 C-172 -92 -92 -50 0 -50 C92 -50 172 -92 182 -190 C192 -264 150 -410 0 -410Z");
  ink(g, body, C.body); cel(g, body, C.bodyD, 150, -170, 90, 170, 0.2);
  g.save(); g.clip(body); g.fillStyle = C.belly; g.beginPath(); g.ellipse(-10, -130, 112, 92, 0, 0, 7); g.fill();
  g.fillStyle = C.neckG; g.beginPath(); g.ellipse(0, -384, 160, 70, 0, 0, 7); g.fill(); g.fillStyle = C.neckP; g.beginPath(); g.ellipse(0, -338, 160, 36, 0, 0, 7); g.fill();
  g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.ellipse(-60, -360, 30, 14, -0.3, 0, 7); g.fill(); g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.stroke(body);
  if (o.bib) { const b = pth("M-70 -250 L70 -250 L64 -120 Q0 -104 -64 -120Z"); ink(g, b, "#FDFDF6", 9); g.fillStyle = "#17121c"; g.font = "900 120px Arial Black, Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("7", 0, -180); }
  const wings = (extra = 0) => { for (const s of [-1, 1]) { const a = flap * 1.9 + up * 2.5 + extra; g.save(); g.translate(s * 150, -326); g.rotate(-s * a); const w = pth(`M0 -10 C${s * 88} 40 ${s * 78} 184 ${s * 4} 240 C${s * -36} 172 ${s * -32} 60 0 -10Z`);
    const under = a > 1.25; ink(g, w, under ? "#EEF2FA" : C.wing, 11); g.save(); g.clip(w);
    if (under) { g.fillStyle = C.wing; g.beginPath(); g.ellipse(s * 70, 150, 40, 120, 0, 0, 7); g.fill(); if (o.write) { g.strokeStyle = "#D8283E"; g.lineWidth = 6.5; g.lineCap = "round"; [0, 1, 2].forEach((k) => glyph(g, s * (26 - k * 2), 62 + k * 52, 1.05, k + (s > 0 ? 0 : 1))); } }
    else { g.strokeStyle = C.bar; g.lineWidth = 17; for (const yy of [132, 180]) { g.beginPath(); g.moveTo(s * -44, yy + 18); g.lineTo(s * 96, yy - 18); g.stroke(); } }
    g.restore(); g.restore(); } };
  wings();
  if (o.board) {   // the booking placard, held against the chest
    const b = rect(-150, -292, 300, 150); ink(g, b, "#2A2E3E", 11); ink(g, rect(-138, -280, 276, 126), "#3A4058", 0);
    g.fillStyle = "#FDFDF6"; g.textAlign = "center"; g.textBaseline = "middle"; const ln = o.board.split("|"); g.font = "900 44px Arial Black, Arial"; g.fillText(ln[0], 0, -248); g.font = "900 62px Arial Black, Arial"; g.fillText(ln[1] ?? "", 0, -188);
    for (const s of [-1, 1]) { const w = pth(`M${s * 190} -330 C${s * 214} -280 ${s * 196} -214 ${s * 132} -196 C${s * 150} -250 ${s * 150} -296 ${s * 190} -330Z`); ink(g, w, C.wing, 10); }
  }
  const hy = -480 + bob; const hd = ell(0, hy, 114, 110); ink(g, hd, C.head); cel(g, hd, C.headD, 104, hy + 30, 50, 90); gloss(g, hd, -44, hy - 62, 34, 14, -0.3, 0.3);
  const by = hy + 34;
  if (say > 0.05) { const lo = pth(`M-32 ${by + 20} L32 ${by + 20} L0 ${by + 58 + say * 70}Z`); ink(g, lo, "#C8425A", 8); }
  const upb = pth(`M-34 ${by} Q0 ${by - 16} 34 ${by} L0 ${by + 62 - say * 14}Z`); ink(g, upb, C.beak, 9); gloss(g, upb, -8, by + 16, 8, 14, 0, 0.3);
  ink(g, ell(0, by, 30, 15), C.cere, 7);
  if (e === "smug" || e === "happy") { g.strokeStyle = OUT; g.lineWidth = 8; g.lineCap = "round"; g.beginPath(); g.moveTo(30, by + 22); g.quadraticCurveTo(48, by + 20, 58, by + 2); g.stroke(); }
  g.save(); g.translate(0, hy); eyes(g, o, C.head, 50, -14, 38, "#2A3046", o.pal === 2 ? "#F8F4EC" : "#FF9A1E"); g.restore();
  if (o.band) {   // the racer's headband, knot tails flying
    const w = Math.sin(t / 3) * 10; for (const k of [0, 1]) { const tl = pth(`M104 ${hy - 76} Q${170 + k * 10} ${hy - 96 + w - k * 30} ${214 + k * 16} ${hy - 60 + w * 1.5 - k * 44} L${200 + k * 14} ${hy - 34 + w * 1.5 - k * 44} Q${160} ${hy - 62 + w} 104 ${hy - 50}Z`); ink(g, tl, "#E8283E", 8); }
    const bd = pth(`M-112 ${hy - 62} Q0 ${hy - 104} 112 ${hy - 62} L108 ${hy - 28} Q0 ${hy - 72} -108 ${hy - 28}Z`); ink(g, bd, "#E8283E", 9); ink(g, ell(0, hy - 68, 15, 15), "#FDFDF6", 5);
  }
  if (o.spy) {    // what the police imagined
    for (const s of [-1, 1]) ink(g, ell(s * 50, hy - 14, 46, 36), "#17121c", 8); g.strokeStyle = OUT; g.lineWidth = 10; g.beginPath(); g.moveTo(-10, hy - 16); g.lineTo(10, hy - 16); g.stroke(); for (const s of [-1, 1]) { g.fillStyle = "rgba(255,255,255,0.5)"; g.beginPath(); g.ellipse(s * 50 - 14, hy - 26, 12, 6, -0.4, 0, 7); g.fill(); }
    const brim = ell(0, hy - 74, 176, 34); ink(g, brim, "#4A4458", 11); const cr = pth(`M-104 ${hy - 80} Q-108 ${hy - 206} -30 ${hy - 196} Q0 ${hy - 174} 30 ${hy - 196} Q108 ${hy - 206} 104 ${hy - 80}Z`); ink(g, cr, "#5A546A", 11); cel(g, cr, "#3A3448", 90, hy - 130, 40, 70); ink(g, pth(`M-106 ${hy - 110} Q0 ${hy - 86} 106 ${hy - 110} L104 ${hy - 80} Q0 ${hy - 56} -104 ${hy - 80}Z`), "#17121c", 6);
  }
  if (o.sweat || e === "guilty") { const d = pth(`M132 ${hy - 96} Q108 ${hy - 56} 132 ${hy - 40} Q156 ${hy - 56} 132 ${hy - 96}Z`); ink(g, d, "#7EC8F8", 7); }
  g.restore();
};

/* ---------- side view in flight (travel shots, the flock): faces +x, face -1 mirrors. flap 1 = wings up, -1 = down. pitch in degrees ---------- */
export const racerFly = (g: G, o: QPose, t = 0) => {
  const C = RPALS[o.pal ?? 0], face = o.face ?? 1, fl = o.flap ?? Math.sin(t * 0.9), e = o.expr ?? "deadpan";
  g.save(); g.translate(500 + (o.x ?? 0), 400 + (o.y ?? 0)); g.scale(0.92 * face, 0.92); g.rotate(((o.pitch ?? 0) * Math.PI) / 180);
  const wing = (dx: number, dy: number, col: string, k: number) => { g.save(); g.translate(dx, dy); const sy = fl * k; g.scale(1, Math.abs(sy) < 0.16 ? (sy < 0 ? -0.16 : 0.16) : sy); const w = pth("M-86 0 C-150 -110 -120 -260 -60 -318 C40 -240 96 -110 84 0Z"); ink(g, w, col, 11); g.save(); g.clip(w); g.strokeStyle = C.bar; g.lineWidth = 18; for (const yy of [-150, -210]) { g.beginPath(); g.moveTo(-160, yy - 20); g.lineTo(90, yy + 30); g.stroke(); } g.restore(); g.restore(); };
  wing(40, -60, C.bodyD, 0.9);
  ink(g, pth("M-150 -24 L-350 -70 L-366 0 L-340 62 L-150 44Z"), C.bar, 10);
  for (const k of [0, 1]) { const x = -70 + k * 44; g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 22; g.beginPath(); g.moveTo(x, 70); g.lineTo(x - 54, 112); g.stroke(); g.strokeStyle = C.foot; g.lineWidth = 11; g.stroke(); if (o.rings) { g.save(); g.translate(x - 30, 93); g.rotate(-0.66); legRing(g, 0, 0, 26, 18, k ? "#E4E9F2" : "#F0914A", k ? "#9AA4B8" : "#B85A1E"); g.restore(); } }
  const body = pth("M-196 6 C-150 -96 60 -128 156 -76 C214 -34 204 72 122 104 C20 136 -134 104 -196 6Z"); ink(g, body, C.body); cel(g, body, C.bodyD, -20, 110, 190, 50);
  g.save(); g.clip(body); g.fillStyle = C.belly; g.beginPath(); g.ellipse(20, 86, 150, 44, 0, 0, 7); g.fill(); g.fillStyle = C.neckG; g.beginPath(); g.ellipse(150, -50, 60, 110, 0.3, 0, 7); g.fill(); g.fillStyle = C.neckP; g.beginPath(); g.ellipse(110, -30, 26, 110, 0.3, 0, 7); g.fill(); g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.stroke(body);
  if (o.bib) { const b = rect(-60, -36, 104, 96); ink(g, b, "#FDFDF6", 8); g.save(); g.scale(face, 1); g.fillStyle = "#17121c"; g.font = "900 84px Arial Black, Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("7", face * -8, 14); g.restore(); }
  const hx = 196, hy = -96, hd = ell(hx, hy, 96, 92); ink(g, hd, C.head); cel(g, hd, C.headD, hx - 30, hy + 60, 80, 40); gloss(g, hd, hx - 30, hy - 56, 30, 12, -0.3, 0.3);
  const say = o.jaw ?? 0; if (say > 0.05) ink(g, pth(`M${hx + 74} ${hy + 18} L${hx + 150} ${hy + 30 + say * 44} L${hx + 70} ${hy + 44}Z`), "#C8425A", 7);
  const bk = pth(`M${hx + 70} ${hy - 22} Q${hx + 120} ${hy - 20} ${hx + 168} ${hy + 14} L${hx + 72} ${hy + 30}Z`); ink(g, bk, C.beak, 9); ink(g, ell(hx + 86, hy - 14, 22, 15, 0.2), C.cere, 6);
  // one big eye
  const ex = hx + 28, ey = hy - 20, r = 36, big = e === "surprised" || e === "shocked" ? 1.15 : 1; const eye = ell(ex, ey, r * big, r * 1.08 * big);
  if ((o.blink ?? 0) > 0.5) { g.strokeStyle = OUT; g.lineWidth = 9; g.lineCap = "round"; g.beginPath(); g.arc(ex, ey - 8, r * 0.8, Math.PI * 0.2, Math.PI * 0.8); g.stroke(); }
  else { ink(g, eye, "#fff", 9); g.strokeStyle = o.pal === 2 ? "#F8F4EC" : "#FF9A1E"; g.lineWidth = 7; g.beginPath(); g.ellipse(ex, ey, r * big - 8, r * 1.08 * big - 8, 0, 0, 7); g.stroke(); g.fillStyle = "#17121c"; g.beginPath(); g.ellipse(ex + 12 + (o.look ?? 0) * 8, ey + 4, r * 0.46, r * 0.56, 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(ex + 6, ey - 6, r * 0.17, 0, 7); g.fill();
    const lid = e === "deadpan" ? r * 0.9 : e === "smug" ? r * 0.8 : e === "happy" ? r * 0.45 : e === "worried" ? r * 0.5 : 0;
    if (lid) { g.save(); g.clip(eye); g.fillStyle = C.head; g.fillRect(ex - r - 8, ey - r * 1.5, r * 2 + 16, r * 0.4 + lid); g.strokeStyle = OUT; g.lineWidth = 9; g.beginPath(); g.moveTo(ex - r - 8, ey - r * 1.1 + lid + (e === "smug" ? 8 : 0)); g.lineTo(ex + r + 8, ey - r * 1.1 + lid - (e === "smug" ? 8 : 0)); g.stroke(); g.restore(); g.lineWidth = 9; g.strokeStyle = OUT; g.stroke(eye); }
    const b = e === "worried" ? [12, -14] : e === "surprised" || e === "shocked" ? [-22, -22] : e === "smug" || e === "shout" ? [-12, 8] : [0, 0]; g.strokeStyle = "#2A3046"; g.lineWidth = 12; g.lineCap = "round"; g.beginPath(); g.moveTo(ex - r * 0.8, ey - r * 1.5 + b[0]); g.lineTo(ex + r * 0.8, ey - r * 1.5 + b[1]); g.stroke(); }
  if (o.band) { const w = Math.sin(t / 2.4) * 12; for (const k of [0, 1]) { const tl = pth(`M${hx - 80} ${hy - 50} Q${hx - 150} ${hy - 76 + w - k * 26} ${hx - 232 - k * 20} ${hy - 48 + w * 1.6 - k * 40} L${hx - 222 - k * 20} ${hy - 20 + w * 1.6 - k * 40} Q${hx - 150} ${hy - 40 + w} ${hx - 84} ${hy - 22}Z`); ink(g, tl, "#E8283E", 8); }
    const bd = pth(`M${hx - 88} ${hy - 44} Q${hx} ${hy - 96} ${hx + 82} ${hy - 62} L${hx + 90} ${hy - 30} Q${hx} ${hy - 64} ${hx - 92} ${hy - 12}Z`); ink(g, bd, "#E8283E", 9); ink(g, ell(hx + 36, hy - 62, 13, 13), "#FDFDF6", 5); }
  if (o.sweat) for (const [dx, dy] of [[-70, -120], [-130, -90]]) { const d = pth(`M${hx + dx} ${hy + dy - 30} Q${hx + dx - 20} ${hy + dy} ${hx + dx} ${hy + dy + 14} Q${hx + dx + 20} ${hy + dy} ${hx + dx} ${hy + dy - 30}Z`); ink(g, d, "#7EC8F8", 6); }
  wing(-10, -70, C.wing, 1);
  g.restore();
};

/* ---------- insert: the two legs on a bollard, rings filling the frame. spy = the gadgets the police imagined, tag = the racing flag ---------- */
export const legs = (g: G, o: QPose) => {
  const C = RPALS[o.pal ?? 0];
  g.save(); g.translate(500 + (o.x ?? 0), 0 + (o.y ?? 0));
  const post = pth("M-330 700 L-330 560 Q-330 500 -250 500 L250 500 Q330 500 330 560 L330 700Z"); ink(g, post, "#E8553A", 13); cel(g, post, "#A8321E", 260, 640, 90, 150); gloss(g, post, -200, 540, 90, 14, 0, 0.35);
  const belly = pth("M-420 -60 L420 -60 L420 40 C300 190 -300 190 -420 40Z"); ink(g, belly, C.belly, 13); cel(g, belly, C.bodyD, 330, 60, 120, 120);
  for (const s of [-1, 1]) {
    const x = s * 150; g.lineCap = "round"; g.lineJoin = "round";
    for (const k of [-1, 0, 1]) { g.strokeStyle = OUT; g.lineWidth = 74; g.beginPath(); g.moveTo(x, 470); g.lineTo(x + k * 96 + 14, 512); g.stroke(); g.strokeStyle = C.foot; g.lineWidth = 50; g.stroke(); }
    g.strokeStyle = OUT; g.lineWidth = 86; g.beginPath(); g.moveTo(x, 120); g.lineTo(x, 470); g.stroke(); g.strokeStyle = C.foot; g.lineWidth = 62; g.stroke();
    g.strokeStyle = "rgba(120,20,50,0.3)"; g.lineWidth = 6; for (let y = 180; y < 460; y += 34) { g.beginPath(); g.moveTo(x - 24, y); g.lineTo(x + 24, y + 6); g.stroke(); }
    if (o.rings !== false) {
      legRing(g, x, 320, 132, 104, s < 0 ? "#F0914A" : "#E4E9F2", s < 0 ? "#B85A1E" : "#9AA4B8");
      g.fillStyle = s < 0 ? "#7A3410" : "#5A6478"; g.font = "900 46px Arial Black, Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s < 0 ? "0427" : "23-7", x, 326);
      if (o.spy) { g.strokeStyle = OUT; g.lineWidth = 10; g.beginPath(); g.moveTo(x + s * 66, 300); g.lineTo(x + s * 150, 190); g.stroke(); ink(g, ell(x + s * 150, 190, 17, 17), "#E8283E", 7); ink(g, ell(x - s * 66, 330, 30, 30), "#2A2630", 8); ink(g, ell(x - s * 70, 330, 15, 15), "#9ADCF8", 4); for (const r of [34, 54]) { g.strokeStyle = "#E8283E"; g.lineWidth = 6; g.beginPath(); g.arc(x + s * 150, 190, r, -1.2 - (s > 0 ? 0 : Math.PI - 2.4) , -0.2 - (s > 0 ? 0 : Math.PI - 2.4)); g.stroke(); } }
      if (o.tag) { g.strokeStyle = OUT; g.lineWidth = 9; g.beginPath(); g.moveTo(x + s * 66, 320); g.lineTo(x + s * 104, 250); g.stroke(); const fx = x + s * 104, f = s > 0 ? rect(fx, 180, 120, 76) : rect(fx - 120, 180, 120, 76); ink(g, f, "#FDFDF6", 8); g.save(); g.clip(f); g.fillStyle = "#17121c"; for (let r = 0; r < 2; r++) for (let q = 0; q < 4; q++) if ((r + q) % 2) g.fillRect((s > 0 ? fx : fx - 120) + q * 30, 180 + r * 38, 30, 38); g.restore(); g.lineWidth = 8; g.strokeStyle = OUT; g.stroke(f); }
    }
  }
  g.restore();
};
