// Story-built people for the loop short (Coney Island 1895-1901, plus a modern queue at the end).
// Approved house style: big clean face, one pure garment colour + one accent, thick near-black outline, neck built into head().
// Everyone is a generic illustrative figure; nobody real is depicted.
// Design space 600 x 1000, feet on y = 975.
import { G, Expr, Pose, OUT, ink, cel, gloss, ell, pth, rect, arm, handAt, leg, head, mouth, nose } from "./kit";
export type { Pose, Expr } from "./kit";

const scaleAt = (g: G, k: number) => { g.translate(300, 975); g.scale(k, k); g.translate(-300, -975); };
export const RED = "#E8283E", GOLD = "#F2C230";

/* ---------------- PROPS ---------------- */
const megaphone = (g: G, x: number, y: number, s = 1, rot = 0) => {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s);
  const cone = pth("M-10 -26 L170 -90 Q196 0 170 90 L-10 26Z"); ink(g, cone, "#FFFFFF", 10); g.save(); g.clip(cone); g.fillStyle = RED; for (let i = 0; i < 4; i++) g.fillRect(14 + i * 44, -100, 22, 200); g.restore(); g.lineWidth = 10; g.strokeStyle = OUT; g.stroke(cone);
  ink(g, ell(172, 0, 22, 90), "#3A2A30", 9); ink(g, rect(-34, -18, 30, 36), GOLD, 8); g.restore();
};
const clipboard = (g: G, x: number, y: number, s = 1, rot = 0) => {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s);
  ink(g, rect(-90, -120, 180, 240), "#B8844A", 9); ink(g, rect(-70, -96, 140, 196), "#FFFDF2", 6);
  // one big "1" with a car under it: the inspectors' one-car rule, readable without text
  g.fillStyle = OUT; g.font = "bold 120px Arial"; g.textAlign = "center"; g.fillText("1", 0, 24);
  ink(g, rect(-40, 44, 80, 34), RED, 6); for (const k of [-1, 1]) ink(g, ell(k * 24, 84, 12, 12), OUT, 0);
  ink(g, rect(-34, -132, 68, 30), "#A8B0C0", 7); g.restore();
};
const phone = (g: G, x: number, y: number, s = 1, rot = 0) => { g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s); ink(g, pth("M-38 -70 Q-38 -80 -28 -80 L28 -80 Q38 -80 38 -70 L38 70 Q38 80 28 80 L-28 80 Q-38 80 -38 70Z"), "#22202A", 8); ink(g, rect(-28, -66, 56, 128), "#6FD0FF", 0); g.fillStyle = "rgba(255,255,255,.5)"; g.fillRect(-22, -60, 18, 40); g.restore(); };
/** a paper ticket, drawn with a big "LOOK" eye glyph instead of text */
export const ticket = (g: G, x: number, y: number, s = 1, rot = 0) => {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s);
  const t = pth("M-80 -44 L80 -44 Q72 -22 80 0 Q72 22 80 44 L-80 44 Q-72 22 -80 0 Q-72 -22 -80 -44Z"); ink(g, t, "#FFE07A", 8);
  ink(g, pth("M-46 0 Q0 -34 46 0 Q0 34 -46 0Z"), "#FFFFFF", 6); ink(g, ell(0, 0, 14, 14), "#2E64D8", 5); g.restore();
};
const drawProp = (g: G, p: string | undefined, sx: number, sy: number, side: number, a: [number, number]) => {
  if (!p || p === "none") return; const h = handAt(sx, sy, side, a);
  if (p === "megaphone") megaphone(g, h.x + side * 6, h.y - 8, 0.95, side > 0 ? -0.35 : Math.PI + 0.35);
  if (p === "clipboard") clipboard(g, h.x - side * 30, h.y - 70, 0.8, -0.1 * side);
  if (p === "phone") phone(g, h.x, h.y - 40, 0.9, 0.1 * side);
  if (p === "ticket") ticket(g, h.x + side * 20, h.y - 40, 0.8, -0.3 * side);
};
/** hand behind the neck (the whiplash clutch) */
const NECK: [number, number] = [75, 217];

/* ---------------- CAST ---------------- */
/** RIDER (lead, unnamed): an 1890s everyman out for the day. One pure colour: mustard sack jacket. Accent: red bow tie.
 *  Brown bowler hat (brim above the brows), big brown handlebar moustache (below the nose), round cheeks. */
const rider = (g: G, o: Pose) => {
  const e = o.expr ?? "happy", look = o.look ?? 1, st = o.step ?? 0;
  const skin = "#F2C29A", sh = "#D49A74", coat = "#F2B21E", coatD = "#C2820A", hair = "#6A3A1A", hat = "#5A341E";
  g.save(); scaleAt(g, 0.9);
  if (!o.seated) { leg(g, 262, 760, "#4E4660", -st, "#17121C", 62); leg(g, 338, 760, "#4E4660", st, "#17121C", 62); }
  const ra = o.r ?? (o.neck ? NECK : [10, 6]), la = o.l ?? [10, 6];
  const L = () => arm(g, 176, 412, -1, la, coat, "#FFFFFF", skin, 60), R = () => arm(g, 424, 412, 1, ra, coat, "#FFFFFF", skin, 60);
  if (!o.front) { L(); if (!o.neck) R(); }
  const b = pth("M214 362 Q300 394 386 362 Q446 392 448 520 L452 780 Q300 812 148 780 L152 520 Q154 392 214 362Z"); ink(g, b, coat); cel(g, b, coatD, 466, 640, 84, 250); gloss(g, b, 226, 500, 30, 110, 0.1, 0.3);
  // shirt front, lapels, three buttons, a pocket square
  ink(g, pth("M256 370 Q300 388 344 370 L318 520 L282 520Z"), "#FFFFFF", 9);
  for (const s of [-1, 1]) ink(g, pth(`M${300 + s * 44} 368 L${300 + s * 96} 384 L${300 + s * 30} 600 L${300 + s * 18} 520Z`), coatD, 8);
  for (let i = 0; i < 3; i++) ink(g, ell(300, 560 + i * 54, 9, 9), "#5A3A10", 4);
  ink(g, pth("M352 470 L396 462 L392 480 L354 486Z"), RED, 6);
  const { ex } = head(g, 300, 216, {
    skin, shade: sh, cheek: "#FF7A6A", brow: hair, browW: 19, neckW: 50,
    collar: (g2, cx, y) => { for (const s of [-1, 1]) ink(g2, pth(`M${cx + s * 6} ${y - 30} L${cx + s * 58} ${y - 36} L${cx + s * 40} ${y + 6} L${cx + s * 10} ${y + 2}Z`), "#FFFFFF", 8);
      for (const s of [-1, 1]) ink(g2, pth(`M${cx} ${y - 4} L${cx + s * 46} ${y - 30} Q${cx + s * 54} ${y - 4} ${cx + s * 46} ${y + 22}Z`), RED, 8); ink(g2, ell(cx, y - 4, 14, 14), "#B81428", 6); },
  }, e, look, 130, 134);
  // sideburns hug the face below the hat line
  for (const s of [-1, 1]) ink(g, pth(`M${300 + s * 126} 150 Q${300 + s * 140} 196 ${300 + s * 122} 244 Q${300 + s * 108} 214 ${300 + s * 110} 160Z`), hair, 8);
  nose(g, ex + look * 8, 238, skin, 1.1);
  const my = 216 + 76; mouth(g, ex, my + 18, e, o.mouth ?? 0);
  // handlebar moustache with curled tips
  const ms = pth(`M${ex} ${my - 6} Q${ex - 46} ${my - 26} ${ex - 92} ${my - 2} Q${ex - 118} ${my - 14} ${ex - 112} ${my - 40} Q${ex - 98} ${my - 30} ${ex - 104} ${my - 14} Q${ex - 60} ${my + 22} ${ex} ${my + 8} Q${ex + 60} ${my + 22} ${ex + 104} ${my - 14} Q${ex + 98} ${my - 30} ${ex + 112} ${my - 40} Q${ex + 118} ${my - 14} ${ex + 92} ${my - 2} Q${ex + 46} ${my - 26} ${ex} ${my - 6}Z`);
  ink(g, ms, hair, 9); gloss(g, ms, ex - 40, my - 8, 20, 6, -0.2, 0.25);
  if (o.hat !== false) {
    g.save(); g.translate(0, -30);
    const brim = pth("M150 120 Q300 92 450 120 Q470 138 446 146 Q300 122 154 146 Q130 138 150 120Z"); ink(g, brim, hat, 10);
    const crown = pth("M190 124 C186 20 414 20 410 124 Q300 106 190 124Z"); ink(g, crown, hat, 11); cel(g, crown, "#3A2010", 420, 90, 60, 80); gloss(g, crown, 250, 56, 34, 16, -0.3, 0.3);
    ink(g, pth("M194 96 Q300 82 406 96 L409 120 Q300 106 191 120Z"), "#2A1408", 7);
    g.restore();
  } else {
    ink(g, pth("M172 170 C150 60 450 60 428 170 Q400 110 300 106 Q200 110 172 170Z"), hair, 10);
  }
  if (o.front) L();
  if (o.neck || o.front) R();
  drawProp(g, o.prop, 424, 412, 1, ra); drawProp(g, o.propL, 176, 412, -1, la);
  g.restore();
};

/** LADY (rider's companion): 1890s day dress in teal with huge puffed sleeves, narrow waist, bell skirt to the ground.
 *  Accent: pink. Straw boater with a pink ribbon and a flower sits on a dark-auburn updo (brim above the brows). */
const lady = (g: G, o: Pose) => {
  const e = o.expr ?? "happy", look = o.look ?? -1;
  const skin = "#F4C8A6", sh = "#D8A084", dress = "#10A898", dressD = "#0A7468", hair = "#7A2E1A", pink = "#FF5A8A";
  g.save(); scaleAt(g, 0.88);
  const ra = o.r ?? (o.neck ? NECK : [12, 10]), la = o.l ?? [12, 10];
  const L = () => arm(g, 196, 420, -1, la, dress, "#FFFFFF", skin, 46), R = () => arm(g, 404, 420, 1, ra, dress, "#FFFFFF", skin, 46);
  if (!o.front) { L(); if (!o.neck) R(); }
  // bell skirt + shoe tips
  if (!o.seated) { for (const s of [-1, 1]) ink(g, pth(`M${300 + s * 40} 950 Q${300 + s * 70} 930 ${300 + s * 96} 958 Q${300 + s * 90} 980 ${300 + s * 40} 978Z`), "#2A1A20", 8); }
  const sk = pth("M240 590 Q300 604 360 590 Q430 760 470 950 Q300 984 130 950 Q170 760 240 590Z"); ink(g, sk, dress); cel(g, sk, dressD, 480, 800, 90, 220); gloss(g, sk, 220, 780, 26, 120, 0.15, 0.25);
  ink(g, pth("M150 900 Q300 934 450 900 L462 940 Q300 976 138 940Z"), dressD, 8);
  const bod = pth("M232 372 Q300 396 368 372 Q392 470 364 600 Q300 616 236 600 Q208 470 232 372Z"); ink(g, bod, dress); cel(g, bod, dressD, 380, 520, 40, 120);
  ink(g, pth("M236 580 Q300 596 364 580 L368 612 Q300 628 232 612Z"), pink, 8);
  // high white collar, a cameo at the throat
  // puffed leg-of-mutton sleeves over the shoulders
  for (const s of [-1, 1]) { const pf = ell(300 + s * 104, 418, 62, 70, s * 0.3); ink(g, pf, dress); cel(g, pf, dressD, 300 + s * 130, 450, 30, 40); gloss(g, pf, 300 + s * 90, 392, 18, 12, 0, 0.35); }
  const { ex, ey } = head(g, 300, 222, {
    skin, shade: sh, cheek: "#FF6A8A", brow: hair, browW: 14, neckW: 40, lashes: true,
    collar: (g2, cx, y) => { ink(g2, pth(`M${cx - 52} ${y - 44} L${cx + 52} ${y - 44} L${cx + 58} ${y + 14} Q${cx} ${y + 30} ${cx - 58} ${y + 14}Z`), "#FFFFFF", 8); ink(g2, ell(cx, y + 2, 16, 20), pink, 6); },
  }, e, look, 120, 126);
  void ey;
  nose(g, ex + look * 6, 240, skin, 0.8); mouth(g, ex, 222 + 76 + 6, e, o.mouth ?? 0);
  // hair: soft sides + updo bun
  for (const s of [-1, 1]) ink(g, pth(`M${300 + s * 120} 120 Q${300 + s * 150} 190 ${300 + s * 120} 250 Q${300 + s * 104} 190 ${300 + s * 100} 150Z`), hair, 8);
  ink(g, pth("M170 170 C150 60 450 60 430 170 Q400 120 300 116 Q200 120 170 170Z"), hair, 10);
  if (o.hat !== false) {
    const brim = pth("M146 96 Q300 76 454 96 Q470 112 450 118 Q300 98 150 118 Q130 112 146 96Z"); ink(g, brim, "#F2D48A", 9);
    const crown = pth("M206 98 L212 40 Q300 30 388 40 L394 98 Q300 86 206 98Z"); ink(g, crown, "#F2D48A", 9); g.strokeStyle = "#C8A050"; g.lineWidth = 4; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(214, 52 + i * 14); g.lineTo(386, 52 + i * 14); g.stroke(); }
    ink(g, pth("M208 74 Q300 64 392 74 L394 96 Q300 86 206 96Z"), pink, 7);
    for (let i = 0; i < 5; i++) { const a = i * 1.256; ink(g, ell(372 + Math.cos(a) * 16, 62 + Math.sin(a) * 16, 13, 13), "#FFFFFF", 5); } ink(g, ell(372, 62, 10, 10), GOLD, 5);
  }
  if (o.front) L();
  if (o.neck || o.front) R();
  drawProp(g, o.prop, 404, 420, 1, ra); drawProp(g, o.propL, 196, 420, -1, la);
  g.restore();
};

/** BARKER (the ticket seller who sells the view): tall and lean, bright red blazer with white piping, straw boater with a
 *  navy band, slick black hair, a curled black moustache, a megaphone. Generic, unnamed. */
const barker = (g: G, o: Pose) => {
  const e = o.expr ?? "shout", look = o.look ?? 1, st = o.step ?? 0;
  const skin = "#E8B08A", sh = "#C88A66", coat = RED, coatD = "#A0142A", hair = "#1E1418";
  g.save(); scaleAt(g, 0.94);
  leg(g, 266, 740, "#F4F0E4", -st, "#3A2A20", 56); leg(g, 334, 740, "#F4F0E4", st, "#3A2A20", 56);
  const ra = o.r ?? (o.prop === "megaphone" ? [70, 120] as [number, number] : [10, 6]), la = o.l ?? [10, 6];
  const L = () => arm(g, 190, 400, -1, la, coat, "#FFFFFF", skin, 54), R = () => arm(g, 410, 400, 1, ra, coat, "#FFFFFF", skin, 54);
  if (!o.front) L();
  const b = pth("M226 356 Q300 386 374 356 Q426 386 428 510 L432 760 Q300 786 168 760 L172 510 Q174 386 226 356Z"); ink(g, b, coat); cel(g, b, coatD, 446, 620, 76, 240); gloss(g, b, 236, 490, 26, 110, 0.1, 0.28);
  // white piping down the front and hem
  g.strokeStyle = "#FFFFFF"; g.lineWidth = 9; g.lineCap = "round"; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(300 + s * 40, 366); g.lineTo(300 + s * 14, 740); g.stroke(); } g.beginPath(); g.moveTo(176, 744); g.quadraticCurveTo(300, 770, 424, 744); g.stroke();
  ink(g, pth("M262 366 Q300 382 338 366 L322 500 L278 500Z"), "#FFFFFF", 8); ink(g, pth("M290 380 L310 380 L316 470 L300 486 L284 470Z"), "#1E3A8A", 6);
  for (let i = 0; i < 3; i++) ink(g, ell(300, 540 + i * 56, 9, 9), GOLD, 4);
  const { ex } = head(g, 300, 210, { skin, shade: sh, cheek: "#FF6A6A", brow: hair, browW: 18, neckW: 44, collar: (g2, cx, y) => { for (const s of [-1, 1]) ink(g2, pth(`M${cx + s * 6} ${y - 28} L${cx + s * 54} ${y - 34} L${cx + s * 38} ${y + 6} L${cx + s * 10} ${y + 2}Z`), "#FFFFFF", 8); } }, e, look, 118, 132);
  nose(g, ex + look * 10, 232, skin, 1.15);
  const my = 210 + 76; mouth(g, ex, my + 16, e, o.mouth ?? 0);
  const ms = pth(`M${ex} ${my - 4} Q${ex - 40} ${my - 18} ${ex - 70} ${my + 4} Q${ex - 92} ${my - 4} ${ex - 86} ${my - 30} Q${ex - 76} ${my - 6} ${ex - 66} ${my - 14} Q${ex - 36} ${my + 10} ${ex} ${my + 6} Q${ex + 36} ${my + 10} ${ex + 66} ${my - 14} Q${ex + 76} ${my - 6} ${ex + 86} ${my - 30} Q${ex + 92} ${my - 4} ${ex + 70} ${my + 4} Q${ex + 40} ${my - 18} ${ex} ${my - 4}Z`); ink(g, ms, hair, 8);
  ink(g, pth("M184 160 C170 60 430 60 416 160 Q390 104 300 100 Q210 104 184 160Z"), hair, 10);
  if (o.hat !== false) {
    const brim = pth("M140 112 Q300 92 460 112 Q474 128 456 134 Q300 114 144 134 Q126 128 140 112Z"); ink(g, brim, "#F4D890", 9);
    const crown = pth("M200 116 L204 40 Q300 30 396 40 L400 116 Q300 104 200 116Z"); ink(g, crown, "#F4D890", 9); g.strokeStyle = "#C8A456"; g.lineWidth = 4; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(208, 50 + i * 12); g.lineTo(392, 50 + i * 12); g.stroke(); }
    ink(g, pth("M202 84 Q300 74 398 84 L400 112 Q300 100 200 112Z"), "#1E3A8A", 7);
  }
  if (o.front) L();
  R(); drawProp(g, o.prop, 410, 400, 1, ra); drawProp(g, o.propL, 190, 400, -1, la);
  g.restore();
};

/** INSPECTOR (generic safety inspector): stout, navy frock uniform with brass buttons, peaked cap with a brass badge,
 *  grey walrus moustache, heavy grey brows (fully visible under the peak), clipboard showing "1". */
const inspector = (g: G, o: Pose) => {
  const e = o.expr ?? "grumpy", look = o.look ?? -1, st = o.step ?? 0;
  const skin = "#F0B898", sh = "#D09078", coat = "#24408E", coatD = "#162A60", grey = "#D4D6DE", greyD = "#9A9EAE";
  g.save(); scaleAt(g, 0.9);
  leg(g, 258, 790, "#1E2440", -st, "#17121C", 66); leg(g, 342, 790, "#1E2440", st, "#17121C", 66);
  const ra = o.r ?? (o.prop === "clipboard" ? [16, 150] as [number, number] : [16, 8]), la = o.l ?? [16, 8];
  const L = () => arm(g, 160, 416, -1, la, coat, GOLD, skin, 62), R = () => arm(g, 440, 416, 1, ra, coat, GOLD, skin, 62);
  if (!o.front) L();
  const b = pth("M200 358 Q300 390 400 358 Q484 396 486 570 L480 846 Q300 878 120 846 L114 570 Q116 396 200 358Z"); ink(g, b, coat); cel(g, b, coatD, 486, 650, 96, 260); gloss(g, b, 214, 520, 36, 120, 0.1, 0.22);
  for (let i = 0; i < 5; i++) for (const s of [-1, 1]) ink(g, ell(300 + s * 46, 430 + i * 72, 11, 11), GOLD, 4);
  ink(g, pth("M120 640 Q300 664 480 640 L482 684 Q300 708 118 684Z"), "#1A1420", 8); ink(g, rect(276, 640, 48, 46), GOLD, 6);
  const { ex } = head(g, 300, 214, { skin, shade: sh, cheek: "#FF6A6A", brow: greyD, browW: 24, neckW: 66, collar: (g2, cx, y) => { ink(g2, pth(`M${cx - 78} ${y - 40} L${cx + 78} ${y - 40} L${cx + 84} ${y + 10} Q${cx} ${y + 24} ${cx - 84} ${y + 10}Z`), coat, 8); for (const s of [-1, 1]) ink(g2, rect(cx + s * 50 - 12, y - 30, 24, 24), GOLD, 5); } }, e, look, 140, 136);
  nose(g, ex + look * 8, 240, "#F09A84", 1.25); mouth(g, ex, 214 + 76 + 30, e, o.mouth ?? 0);
  const mx = ex, my = 214 + 78;
  const ms = pth(`M${mx - 100} ${my + 34} Q${mx - 86} ${my - 22} ${mx} ${my - 14} Q${mx + 86} ${my - 22} ${mx + 100} ${my + 34} Q${mx + 66} ${my + 20} ${mx + 46} ${my + 30} Q${mx + 22} ${my + 14} ${mx} ${my + 24} Q${mx - 22} ${my + 14} ${mx - 46} ${my + 30} Q${mx - 66} ${my + 20} ${mx - 100} ${my + 34}Z`); ink(g, ms, grey, 9); cel(g, ms, greyD, mx + 80, my + 30, 40, 20);
  for (const s of [-1, 1]) ink(g, pth(`M${300 + s * 132} 140 Q${300 + s * 166} 180 ${300 + s * 144} 226 Q${300 + s * 132} 196 ${300 + s * 126} 170Z`), grey, 8);
  if (o.hat !== false) {
    const top = pth("M166 120 Q160 56 300 44 Q440 56 434 120 Q300 104 166 120Z"); ink(g, top, coat, 11); gloss(g, top, 240, 70, 40, 12, -0.2, 0.25);
    ink(g, pth("M168 104 Q300 90 432 104 L434 132 Q300 118 166 132Z"), "#1A1420", 8);
    ink(g, pth("M196 128 Q300 116 404 128 Q392 150 300 146 Q208 150 196 128Z"), "#1A1420", 8);
    ink(g, ell(300, 92, 22, 18), GOLD, 6);
  }
  if (o.front) L();
  R(); drawProp(g, o.prop, 440, 416, 1, ra); drawProp(g, o.propL, 160, 416, -1, la);
  g.restore();
};

/** QUEUE TEEN (modern, the ending): hot-pink hoodie, denim, white trainers, high dark ponytail, phone in hand. Generic. */
const teen = (g: G, o: Pose) => {
  const e = o.expr ?? "grumpy", look = o.look ?? 1, st = o.step ?? 0;
  const skin = "#C88A62", sh = "#A86E4A", hood = "#FF3E8E", hoodD = "#C81E66", hair = "#24161A";
  g.save(); scaleAt(g, 0.84);
  leg(g, 266, 760, "#3E66B8", -st, "#FFFFFF", 56); leg(g, 334, 760, "#3E66B8", st, "#FFFFFF", 56);
  const ra = o.r ?? (o.prop === "phone" ? [14, 150] as [number, number] : [10, 6]), la = o.l ?? [10, 6];
  const L = () => arm(g, 196, 414, -1, la, hood, hoodD, skin, 58), R = () => arm(g, 404, 414, 1, ra, hood, hoodD, skin, 58);
  // ponytail behind
  ink(g, pth("M380 90 Q470 120 450 260 Q430 330 400 360 Q420 250 360 150Z"), hair, 10);
  if (!o.front) L();
  const b = pth("M226 366 Q300 396 374 366 Q426 396 428 520 L432 780 Q300 806 168 780 L172 520 Q174 396 226 366Z"); ink(g, b, hood); cel(g, b, hoodD, 446, 640, 76, 240); gloss(g, b, 236, 500, 26, 110, 0.1, 0.3);
  ink(g, pth("M222 620 L378 620 L370 720 L230 720Z"), hoodD, 8);
  g.strokeStyle = "#FFFFFF"; g.lineWidth = 7; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(300 + s * 20, 384); g.lineTo(300 + s * 24, 470); g.stroke(); }
  const { ex } = head(g, 300, 222, { skin, shade: sh, cheek: "#FF5A7A", brow: hair, browW: 14, neckW: 40, lashes: true, collar: (g2, cx, y) => { ink(g2, pth(`M${cx - 96} ${y - 30} Q${cx} ${y + 36} ${cx + 96} ${y - 30} L${cx + 110} ${y + 6} Q${cx} ${y + 70} ${cx - 110} ${y + 6}Z`), hoodD, 9); } }, e, look, 120, 128);
  nose(g, ex + look * 6, 240, skin, 0.8); mouth(g, ex, 222 + 76 + 6, e, o.mouth ?? 0);
  ink(g, pth("M172 160 C150 50 450 50 428 160 Q404 96 320 94 Q250 118 172 160Z"), hair, 10);
  ink(g, ell(372, 96, 20, 16), "#FFD23A", 6);
  if (o.front) L();
  R(); drawProp(g, o.prop, 404, 414, 1, ra); drawProp(g, o.propL, 196, 414, -1, la);
  g.restore();
};

/** crowd variants of the 1900s gallery (recoloured onlookers, same construction as the rider) */
const onlooker = (coat: string, coatD: string, hatCol: string, skinT: [string, string], modern = false) => (g: G, o: Pose) => {
  const e = o.expr ?? "surprised", look = o.look ?? 1;
  const [skin, sh] = skinT;
  g.save(); scaleAt(g, 0.86);
  const jeans = modern ? "#3E66B8" : "#3A3448", shoe = modern ? "#F4F4F8" : "#17121C", cuff = modern ? coat : "#FFFFFF";
  if (!o.seated) { leg(g, 266, 760, jeans, 0, shoe, 60); leg(g, 334, 760, jeans, 0, shoe, 60); }
  const ra = o.r ?? [10, 6], la = o.l ?? [10, 6];
  arm(g, 186, 412, -1, la, coat, cuff, skin, 58);
  const b = pth("M220 362 Q300 394 380 362 Q436 392 438 520 L442 780 Q300 808 158 780 L162 520 Q164 392 220 362Z"); ink(g, b, coat); cel(g, b, coatD, 456, 640, 80, 250);
  if (!modern) ink(g, pth("M262 370 Q300 388 338 370 L316 500 L284 500Z"), "#FFFFFF", 8);
  else { ink(g, pth("M160 520 Q300 540 440 520 L441 556 Q300 576 159 556Z"), "#FFFFFF", 7); }
  const collar = modern ? (g2: G, cx: number, y: number) => { ink(g2, pth(`M${cx - 70} ${y - 26} Q${cx} ${y + 22} ${cx + 70} ${y - 26} L${cx + 80} ${y - 2} Q${cx} ${y + 46} ${cx - 80} ${y - 2}Z`), coatD, 8); }
    : (g2: G, cx: number, y: number) => { for (const s of [-1, 1]) ink(g2, pth(`M${cx + s * 6} ${y - 28} L${cx + s * 54} ${y - 34} L${cx + s * 38} ${y + 6} L${cx + s * 10} ${y + 2}Z`), "#FFFFFF", 8); };
  const { ex } = head(g, 300, 216, { skin, shade: sh, cheek: "#FF7A6A", brow: "#2A1A14", browW: 17, neckW: 46, collar }, e, look, 124, 130);
  nose(g, ex + look * 8, 236, skin, 1); mouth(g, ex, 216 + 86, e, o.mouth ?? 0);
  g.save(); g.translate(0, -28);
  if (modern) { // baseball cap, peak forward, brim above the brows
    ink(g, pth("M174 150 C170 50 430 50 426 150 Q300 132 174 150Z"), hatCol, 10); ink(g, pth("M300 146 Q420 128 480 150 Q470 168 420 166 Q340 160 300 162Z"), hatCol, 9); ink(g, ell(300, 64, 12, 8), "#FFFFFF", 5);
  } else {
    const brim = pth("M150 120 Q300 94 450 120 Q466 136 444 142 Q300 120 156 142 Q134 136 150 120Z"); ink(g, brim, hatCol, 9);
    ink(g, pth("M200 124 L206 52 Q300 40 394 52 L400 124 Q300 110 200 124Z"), hatCol, 10);
  }
  g.restore();
  arm(g, 414, 412, 1, ra, coat, cuff, skin, 58);
  g.restore();
};

export const PEOPLE: Record<string, (g: G, o: Pose) => void> = {
  rider, lady, barker, inspector, teen,
  gentGreen: onlooker("#2E9A4E", "#1E6A34", "#3A2A1E", ["#E8B08A", "#C88A66"]),
  gentPlum: onlooker("#8A3AA8", "#5E2474", "#F2D48A", ["#B8784E", "#96603A"]),
  dadTeal: onlooker("#14B0C8", "#0A7A8E", "#E8283E", ["#F0C09A", "#D09A78"], true),
  guyOrange: onlooker("#FF7A1E", "#C8540A", "#24408E", ["#8E5A3A", "#6E4028"], true),
};
export type _E = Expr;
