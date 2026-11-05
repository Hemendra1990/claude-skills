// Story-built cast for "The King Who Packed His Own Water". Design rules: head about 1/3 of height, one pure garment colour plus
// one accent, thick near-black outline, a big clean readable face, proper limbs, costume taken from the story. Faces are ours.
// Design space 600 x 1000, feet on y = 975, facing screen left of centre by `look`.
export type G = CanvasRenderingContext2D;
export type Expr = "neutral" | "happy" | "laugh" | "surprised" | "worried" | "smug" | "shocked" | "asleep";
export type Pose = { expr?: Expr; l?: [number, number]; r?: [number, number]; look?: number; step?: number; mouth?: number; front?: boolean; noCrown?: boolean };
const OUT = "#14101c", LW = 13;
const d2r = (d: number) => (d * Math.PI) / 180;
const ink = (g: G, p: Path2D, fill: string | CanvasGradient, lw = LW) => { g.fillStyle = fill; g.fill(p); g.lineWidth = lw; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(p); };
const cel = (g: G, p: Path2D, shade: string, x: number, y: number, rx: number, ry: number, rot = 0) => { g.save(); g.clip(p); g.fillStyle = shade; g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, 7); g.fill(); g.restore(); };
const gloss = (g: G, p: Path2D, x: number, y: number, rx: number, ry: number, rot = 0, a = 0.32) => { g.save(); g.clip(p); g.fillStyle = `rgba(255,255,255,${a})`; g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, 7); g.fill(); g.restore(); };
const ell = (x: number, y: number, rx: number, ry: number, rot = 0) => { const p = new Path2D(); p.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2); return p; };
const pth = (s: string) => new Path2D(s);
/** an arm from shoulder (sx, sy): [upper angle, lower angle] in degrees, 0 = straight down, positive = outward */
const arm = (g: G, sx: number, sy: number, side: number, a: [number, number], sleeve: string, cuff: string, skin: string, w = 58) => {
  const u = d2r(a[0]) * side, v = d2r(a[1]) * side, ex = sx + Math.sin(u) * 112, ey = sy + Math.cos(u) * 112, hx = ex + Math.sin(v) * 104, hy = ey + Math.cos(v) * 104;
  const line = (c: string, wd: number) => { g.strokeStyle = c; g.lineWidth = wd; g.lineCap = "round"; g.lineJoin = "round"; g.beginPath(); g.moveTo(sx, sy); g.lineTo(ex, ey); g.lineTo(hx, hy); g.stroke(); };
  line(OUT, w + LW * 2); line(sleeve, w);
  const cx = hx + Math.sin(v) * 8, cy = hy + Math.cos(v) * 8; g.lineCap = "butt"; g.strokeStyle = OUT; g.lineWidth = w + LW * 2; g.beginPath(); g.moveTo(hx - Math.sin(v) * 12, hy - Math.cos(v) * 12); g.lineTo(cx, cy); g.stroke(); g.strokeStyle = cuff; g.lineWidth = w; g.beginPath(); g.moveTo(hx - Math.sin(v) * 10, hy - Math.cos(v) * 10); g.lineTo(cx - Math.sin(v) * 2, cy - Math.cos(v) * 2); g.stroke();
  const px = hx + Math.sin(v) * 38, py = hy + Math.cos(v) * 38, th = ell(px + Math.cos(v) * 30 * -side, py + Math.sin(v) * 26 * side, 13, 20, -v); ink(g, th, skin, 9); ink(g, ell(px, py, 34, 34), skin); return { px, py };
};
const leg = (g: G, x: number, top: number, col: string, step: number, shoe: string, w = 74, curl = false) => {
  const y = 915 - Math.max(0, step) * 30, dx = step * 34; const p = pth(`M${x - w / 2} ${top} L${x + w / 2} ${top} L${x + w / 2 - 6 + dx} ${y} L${x - w / 2 + 6 + dx} ${y} Z`); ink(g, p, col);
  const s = curl ? pth(`M${x - 44 + dx} ${y + 2} L${x + 42 + dx} ${y + 2} Q${x + 58 + dx} ${y + 54} ${x + 34 + dx} ${y + 54} L${x - 66 + dx} ${y + 54} Q${x - 114 + dx} ${y + 50} ${x - 104 + dx} ${y + 12} Q${x - 84 + dx} ${y + 34} ${x - 44 + dx} ${y + 2}Z`) : pth(`M${x - 44 + dx} ${y + 2} L${x + 42 + dx} ${y + 2} L${x + 46 + dx} ${y + 54} L${x - 80 + dx} ${y + 54} Q${x - 84 + dx} ${y + 18} ${x - 44 + dx} ${y + 2}Z`); ink(g, s, shoe);
};
type Face = { skin: string; shade: string; cheek: string; brow: string; browW?: number; wrinkle?: boolean; neckW?: number; collar?: (g: G, cx: number, y: number) => void };
/** a stand collar that wraps the neck and sits on the shoulders */
const stand = (fill: string, trim: string, nw = 74) => (g: G, cx: number, y: number) => { const p = pth(`M${cx - nw} ${y - 2} Q${cx} ${y + 26} ${cx + nw} ${y - 2} L${cx + nw + 12} ${y + 46} Q${cx} ${y + 78} ${cx - nw - 12} ${y + 46}Z`); ink(g, p, fill, 11); g.strokeStyle = trim; g.lineWidth = 9; g.lineCap = "butt"; g.beginPath(); g.moveTo(cx - nw - 3, y + 30); g.quadraticCurveTo(cx, y + 60, cx + nw + 3, y + 30); g.stroke(); };
const head = (g: G, cx: number, cy: number, f: Face, e: Expr, look: number, w = 140, h = 138) => {
  const nw = f.neckW ?? 60, ny = cy + h - 52; const neck = pth(`M${cx - nw} ${ny} L${cx - nw} ${ny + 96} Q${cx} ${ny + 124} ${cx + nw} ${ny + 96} L${cx + nw} ${ny}Z`); ink(g, neck, f.skin); g.save(); g.clip(neck); g.fillStyle = f.shade; g.beginPath(); g.ellipse(cx, ny + 46, nw + 14, 34, 0, 0, 7); g.fill(); g.restore();
  f.collar?.(g, cx, cy + h + 4);
  const ear = ell(cx + w * 0.96 * (look < 0 ? 1 : -1), cy + 8, 26, 36); ink(g, ear, f.skin);
  const p = pth(`M${cx - w} ${cy - 14} C${cx - w} ${cy - h * 1.14} ${cx + w} ${cy - h * 1.14} ${cx + w} ${cy - 14} C${cx + w} ${cy + h * 0.72} ${cx + w * 0.66} ${cy + h} ${cx} ${cy + h} C${cx - w * 0.66} ${cy + h} ${cx - w} ${cy + h * 0.72} ${cx - w} ${cy - 14}Z`);
  ink(g, p, f.skin); g.globalAlpha = 0.55; cel(g, p, f.shade, cx + w * 1.04, cy + 46, w * 0.4, h * 1.0, 0.1); g.globalAlpha = 1; gloss(g, p, cx - w * 0.3, cy - h * 0.62, w * 0.46, h * 0.2, -0.3);
  const ex = cx + look * 34, ey = cy - 18, sp = 64, big = e === "surprised" || e === "shocked" ? 1.2 : 1;
  g.save(); g.clip(p); g.fillStyle = f.cheek; g.globalAlpha = 0.5; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(ex + s * 88, cy + 50, 30, 20, 0, 0, 7); g.fill(); } g.restore(); g.globalAlpha = 1;
  g.save(); g.clip(p);
  for (const s of [-1, 1]) {
    const x = ex + s * sp;
    if (e === "asleep") { g.strokeStyle = OUT; g.lineWidth = 11; g.lineCap = "round"; g.beginPath(); g.arc(x, ey - 6, 28, Math.PI * 0.15, Math.PI * 0.85); g.stroke(); }
    else if (e === "laugh") { g.strokeStyle = OUT; g.lineWidth = 11; g.lineCap = "round"; g.beginPath(); g.arc(x, ey + 8, 28, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); }
    else { const eye = ell(x, ey, 37 * big, 43 * big); ink(g, eye, "#ffffff", 9); const lid = e === "smug" ? 18 : 0; g.fillStyle = "#17121c"; g.beginPath(); g.ellipse(x + look * 13, ey + 4 + lid * 0.3, 17 / (e === "shocked" ? 1.4 : 1), 21 / (e === "shocked" ? 1.4 : 1), 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(x + look * 13 - 6, ey - 5, 6.5, 0, 7); g.fill(); if (lid) { g.fillStyle = f.skin; g.fillRect(x - 42, ey - 50, 84, 34 + lid); g.strokeStyle = OUT; g.lineWidth = 9; g.beginPath(); g.moveTo(x - 38, ey - 16 + lid); g.lineTo(x + 38, ey - 16 + lid); g.stroke(); } }
    g.strokeStyle = f.brow; g.lineWidth = f.browW ?? 17; g.lineCap = "round"; g.beginPath(); const b = e === "worried" ? [20, -12] : e === "surprised" || e === "shocked" ? [-16, -16] : e === "smug" ? [-6, 8] : [2, -2], yb = ey - 62 + (e === "surprised" || e === "shocked" ? -14 : 0); g.moveTo(x - 36, yb + (s < 0 ? b[0] : b[1]) * (s < 0 ? -1 : -1) * (s < 0 ? -1 : 1) * 0 + (s < 0 ? b[1] : b[0])); g.lineTo(x + 36, yb + (s < 0 ? b[0] : b[1])); g.stroke();
  }
  g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(p);
  return { ex, my: cy + 76 };
};
const mouth = (g: G, x: number, y: number, e: Expr, open = 0) => {
  g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 11;
  if (e === "laugh" || open > 0.4) { const p = pth(`M${x - 50} ${y - 4} Q${x} ${y + 2} ${x + 50} ${y - 4} Q${x + 36} ${y + 58} ${x} ${y + 58} Q${x - 36} ${y + 58} ${x - 50} ${y - 4}Z`); ink(g, p, "#7a1426", 10); g.save(); g.clip(p); g.fillStyle = "#f4f0ea"; g.fillRect(x - 56, y - 8, 112, 18); g.fillStyle = "#e8506a"; g.beginPath(); g.ellipse(x, y + 56, 30, 20, 0, 0, 7); g.fill(); g.restore(); }
  else if (e === "surprised" || e === "shocked") { ink(g, ell(x, y + 20, 26, 34), "#7a1426", 10); }
  else if (e === "asleep") { ink(g, ell(x, y + 10, 13, 10), "#7a1426", 8); }
  else if (e === "worried") { g.beginPath(); g.moveTo(x - 38, y + 18); g.quadraticCurveTo(x, y - 8, x + 38, y + 18); g.stroke(); }
  else if (e === "smug") { g.beginPath(); g.moveTo(x - 36, y + 8); g.quadraticCurveTo(x + 10, y + 26, x + 44, y - 8); g.stroke(); }
  else { g.beginPath(); g.moveTo(x - 40, y); g.quadraticCurveTo(x, y + 30, x + 40, y); g.stroke(); }
};
const nose = (g: G, x: number, y: number, skin: string) => { const p = pth(`M${x - 8} ${y - 22} Q${x + 34} ${y + 8} ${x + 8} ${y + 24} Q${x - 16} ${y + 28} ${x - 20} ${y + 12}`); g.fillStyle = skin; g.fill(p); g.strokeStyle = OUT; g.lineWidth = 9; g.lineCap = "round"; g.stroke(p); };
const gold = "#FFC42E", goldD = "#D98A10";
const brocade = (g: G, p: Path2D, a: string, b: string, step = 40) => { g.save(); g.clip(p); g.fillStyle = a; g.fillRect(0, 0, 600, 1000); g.fillStyle = b; for (let y = 0; y < 1000; y += step) for (let x = (y / step) % 2 ? step / 2 : 0; x < 600; x += step) { g.save(); g.translate(x, y); g.rotate(0.785); g.fillRect(-7, -7, 14, 14); g.restore(); } g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.stroke(p); };

/** Maharaja Sawai Madho Singh II of Jaipur: broad, dignified, big moustache, pink safa, crimson angarkha, gold front, pearls on the chest */
const maharaja = (g: G, o: Pose) => {
  const e = o.expr ?? "neutral", look = o.look ?? -1, st = o.step ?? 0, skin = "#C8824E", sh = "#A8643A";
  leg(g, 232, 720, "#FFF6E0", -st, gold, 84, true); leg(g, 368, 720, "#FFF6E0", st, gold, 84, true);
  const arms = () => { arm(g, 152, 408, -1, o.l ?? [14, 8], "#E8102E", gold, skin, 70); arm(g, 448, 408, 1, o.r ?? [14, 8], "#E8102E", gold, skin, 70); };
  if (!o.front) arms();
  const coat = pth("M196 350 Q300 392 404 350 Q486 392 490 520 L520 792 Q300 846 80 792 L110 520 Q114 392 196 350Z"); ink(g, coat, "#E8102E");
  cel(g, coat, "#B8061F", 500, 640, 120, 300); gloss(g, coat, 200, 480, 58, 130, 0.1, 0.2);
  const panel = pth("M250 366 Q300 392 350 366 L372 826 Q300 836 228 826Z"); brocade(g, panel, gold, goldD, 34);
  const hem = pth("M84 760 Q300 812 516 760 L520 792 Q300 846 80 792Z"); brocade(g, hem, gold, goldD, 26);
  const sash = pth("M112 590 Q300 642 488 590 L492 646 Q300 700 108 646Z"); ink(g, sash, "#00B8A9"); cel(g, sash, "#008C84", 440, 660, 120, 60);
  g.strokeStyle = OUT; g.lineWidth = 3; for (let r = 0; r < 3; r++) { const n = 12 + r * 2; for (let i = 0; i <= n; i++) { const t = i / n, x = 214 + t * 172 - 0, y = 400 + Math.sin(t * Math.PI) * (70 + r * 42); g.fillStyle = "#FFF9EA"; g.beginPath(); g.arc(x, y, 12, 0, 7); g.fill(); g.lineWidth = 5; g.stroke(); } }
  ink(g, ell(300, 548 + 12, 30, 34), "#00C98C", 9); gloss(g, ell(300, 560, 30, 34), 290, 548, 12, 10, 0, 0.7);
  if (o.front) arms();
  const { ex, my } = head(g, 300, 214, { skin, shade: sh, cheek: "#E8506A", brow: "#14101c", browW: 20, neckW: 66, collar: stand("#E8102E", gold, 80) }, e, look, 146, 136);
  nose(g, ex + look * 8, 240, skin); mouth(g, ex, my + 28, e, o.mouth ?? 0);
  // the moustache: the thing you remember
  const m = pth(`M${ex} ${my - 22} C${ex + 40} ${my - 40} ${ex + 94} ${my - 12} ${ex + 132} ${my - 34} C${ex + 146} ${my - 4} ${ex + 96} ${my + 26} ${ex + 30} ${my + 8} Q${ex} ${my + 2} ${ex} ${my - 6} Q${ex} ${my + 2} ${ex - 30} ${my + 8} C${ex - 96} ${my + 26} ${ex - 146} ${my - 4} ${ex - 132} ${my - 34} C${ex - 94} ${my - 12} ${ex - 40} ${my - 40} ${ex} ${my - 22}Z`); g.fillStyle = "#14101c"; g.fill(m);
  // pink safa, gold bands, plume, and the jewel set into the turban front
  g.save(); g.translate(0, -78);
  const t = pth("M140 176 C112 30 488 16 460 176 Q440 200 300 182 Q160 200 140 176Z"); ink(g, t, "#FF2E88"); g.globalAlpha = 0.7; cel(g, t, "#CF0F66", 440, 170, 80, 100); g.globalAlpha = 1;
  g.save(); g.clip(t); g.strokeStyle = gold; g.lineWidth = 14; g.lineCap = "butt"; for (const k of [0, 62, 124]) { g.beginPath(); g.moveTo(120, 188 - k); g.quadraticCurveTo(300, 100 - k, 480, 170 - k); g.stroke(); } g.strokeStyle = "#B8104F"; g.lineWidth = 7; for (const k of [30, 94]) { g.beginPath(); g.moveTo(120, 188 - k); g.quadraticCurveTo(300, 100 - k, 480, 170 - k); g.stroke(); } g.restore();
  const pl = pth("M430 96 Q500 16 548 40 Q520 66 516 96 Q546 92 556 118 Q512 124 454 138Z"); ink(g, pl, gold);
  const j = pth("M300 58 L340 106 L300 158 L260 106Z"); ink(g, j, gold, 10); ink(g, ell(300, 107, 20, 24), "#00C98C", 8); gloss(g, ell(300, 107, 20, 24), 293, 98, 8, 7, 0, 0.8);
  g.restore();
};
/** the royal priest: saffron robe, white beard, tilak */
const priest = (g: G, o: Pose) => {
  const e = o.expr ?? "neutral", look = o.look ?? -1, st = o.step ?? 0, skin = "#B9754A", sh = "#975A36";
  leg(g, 244, 760, "#FFF4DC", -st, "#8A5A2E", 70); leg(g, 356, 760, "#FFF4DC", st, "#8A5A2E", 70);
  arm(g, 174, 410, -1, o.l ?? [10, 6], "#FF8A00", "#FFF4DC", skin, 60); arm(g, 426, 410, 1, o.r ?? [10, 6], "#FF8A00", "#FFF4DC", skin, 60);
  const c = pth("M214 360 Q300 392 386 360 Q448 396 452 520 L474 840 Q300 876 126 840 L148 520 Q152 396 214 360Z"); ink(g, c, "#FF8A00"); cel(g, c, "#D66800", 450, 640, 100, 300); gloss(g, c, 214, 500, 50, 120, 0.1, 0.22);
  const shawl = pth("M210 362 L330 366 L190 800 L126 760Z"); ink(g, shawl, "#FFF4DC"); g.strokeStyle = "#E8102E"; g.lineWidth = 12; g.beginPath(); g.moveTo(330, 372); g.lineTo(194, 790); g.stroke();
  for (let i = 0; i <= 15; i++) { const t = i / 15, x = 226 + t * 148, y = 396 + Math.sin(t * Math.PI) * 112; g.fillStyle = "#7A3C1C"; g.beginPath(); g.arc(x, y, 12, 0, 7); g.fill(); g.lineWidth = 5; g.strokeStyle = OUT; g.stroke(); }
  const { ex, my } = head(g, 300, 220, { skin, shade: sh, cheek: "#E8506A", brow: "#F4F0E8", browW: 22, neckW: 56 }, e, look, 134, 134);
  nose(g, ex + look * 8, 240, skin);
  const b = pth(`M${ex - 124} ${my - 40} Q${ex - 130} ${my + 96} ${ex} ${my + 130} Q${ex + 130} ${my + 96} ${ex + 124} ${my - 40} Q${ex + 86} ${my + 2} ${ex} ${my - 2} Q${ex - 86} ${my + 2} ${ex - 124} ${my - 40}Z`); ink(g, b, "#F7F3EA"); cel(g, b, "#D6D2CC", ex + 90, my + 60, 70, 80);
  mouth(g, ex, my + 26, e, o.mouth ?? 0);
  g.save(); g.translate(0, -44); const t = pth("M156 176 C142 54 458 54 444 176 Q300 146 156 176Z"); ink(g, t, "#FF5A1F"); g.globalAlpha = 0.7; cel(g, t, "#D63E0A", 430, 170, 70, 80); g.globalAlpha = 1; g.restore();
  g.fillStyle = "#FFF4DC"; g.fillRect(ex - 44, 148, 88, 7); g.fillRect(ex - 44, 160, 88, 7); g.fillStyle = "#E8102E"; g.beginPath(); g.arc(ex, 153, 10, 0, 7); g.fill();
};
/** Edward VII, stout, grey beard: ermine cape, royal blue coat */
const edward = (g: G, o: Pose) => {
  const e = o.expr ?? "neutral", look = o.look ?? 1, st = o.step ?? 0, skin = "#F2B48C", sh = "#D88E68";
  leg(g, 238, 720, "#14205A", -st, "#17121c", 84); leg(g, 362, 720, "#14205A", st, "#17121c", 84);
  const cape = pth("M170 372 Q60 520 44 860 Q300 910 556 860 Q540 520 430 372Z"); ink(g, cape, "#D0102C"); cel(g, cape, "#A00820", 520, 700, 120, 320);
  arm(g, 160, 412, -1, o.l ?? [12, 6], "#1F4DFF", gold, skin, 66); arm(g, 440, 412, 1, o.r ?? [12, 6], "#1F4DFF", gold, skin, 66);
  const c = pth("M204 358 Q300 392 396 358 Q470 396 474 530 L486 780 Q300 824 114 780 L126 530 Q130 396 204 358Z"); ink(g, c, "#1F4DFF"); cel(g, c, "#0F2CC0", 470, 640, 100, 260); gloss(g, c, 214, 500, 50, 120, 0.1, 0.25);
  const sash = pth("M180 372 L240 366 L420 760 L356 790Z"); ink(g, sash, "#D0102C"); for (let i = 0; i < 4; i++) { g.fillStyle = gold; g.beginPath(); g.arc(344, 450 + i * 34, 11, 0, 7); g.fill(); }
  const col = pth("M150 356 Q300 444 450 356 Q470 410 430 442 Q300 500 170 442 Q130 410 150 356Z"); ink(g, col, "#FFFFFF"); g.fillStyle = "#14101c"; for (const [x, y] of [[190, 410], [250, 446], [320, 452], [392, 420], [226, 396], [360, 396]] as const) { g.beginPath(); g.ellipse(x, y, 7, 13, 0, 0, 7); g.fill(); }
  const { ex, my } = head(g, 300, 216, { skin, shade: sh, cheek: "#F0506A", brow: "#7A7A84", browW: 18, neckW: 64, collar: stand("#1F4DFF", gold, 76) }, e, look, 140, 134);
  nose(g, ex + look * 8, 234, skin);
  const b = pth(`M${ex - 134} ${my - 66} Q${ex - 140} ${my + 70} ${ex} ${my + 86} Q${ex + 140} ${my + 70} ${ex + 134} ${my - 66} Q${ex + 80} ${my - 16} ${ex + 40} ${my - 26} Q${ex} ${my - 40} ${ex - 40} ${my - 26} Q${ex - 80} ${my - 16} ${ex - 134} ${my - 66}Z`); ink(g, b, "#8E8E98"); cel(g, b, "#6E6E78", ex + 90, my + 40, 60, 60); mouth(g, ex, my + 4, e, o.mouth ?? 0);
  if (!o.noCrown) { g.save(); g.translate(0, -38); const cr = pth("M176 158 L156 34 L228 90 L300 8 L372 90 L444 34 L424 158 Q300 124 176 158Z"); ink(g, cr, gold); g.globalAlpha = 0.7; cel(g, cr, goldD, 430, 130, 50, 70); g.globalAlpha = 1; const band = pth("M170 128 Q300 92 430 128 L426 172 Q300 138 174 172Z"); ink(g, band, "#D0102C"); g.fillStyle = "#fff"; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(190 + i * 28, 150 - Math.sin((i / 8) * Math.PI) * 18, 7, 0, 7); g.fill(); } g.restore(); }
  else { ink(g, pth("M172 150 Q300 40 428 150 Q300 104 172 150Z"), "#8E8E98"); }
};
/** a visiting prince or duke: uniform, sash, plumed hat; `c` is the one pure colour */
const guest = (c: string, d: string, a: string, skin: string, sh: string, hair: string, kind: number) => (g: G, o: Pose) => {
  const e = o.expr ?? "neutral", look = o.look ?? (kind % 2 ? 1 : -1), st = o.step ?? 0;
  leg(g, 246, 700, "#FFFFFF", -st, "#17121c", 72); leg(g, 354, 700, "#FFFFFF", st, "#17121c", 72);
  arm(g, 170, 412, -1, o.l ?? [10, 6], c, a, skin, 58); arm(g, 430, 412, 1, o.r ?? [10, 6], c, a, skin, 58);
  const b = pth("M212 356 Q300 392 388 356 Q444 390 448 510 L456 736 Q300 772 144 736 L152 510 Q156 390 212 356Z"); ink(g, b, c); cel(g, b, d, 450, 600, 90, 240); gloss(g, b, 222, 480, 44, 110, 0.1, 0.25);
  for (let i = 0; i < 6; i++) { g.fillStyle = a; g.beginPath(); g.arc(300, 420 + i * 52, 12, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = OUT; g.stroke(); }
  for (const s of [-1, 1]) { const p = pth(`M${300 + s * 96} 362 L${300 + s * 182} 390 L${300 + s * 170} 430 L${300 + s * 96} 412Z`); ink(g, p, a, 10); }
  const { ex, my } = head(g, 300, 218, { skin, shade: sh, cheek: "#F0506A", brow: hair, neckW: 56, collar: stand(c, a, 70) }, e, look, 132, 130); nose(g, ex + look * 8, 236, skin); mouth(g, ex, my + 8, e, o.mouth ?? 0);
  g.save(); g.translate(0, -36);
  if (kind === 0) { const h = pth("M172 174 Q172 66 300 58 Q428 66 428 174 Q300 136 172 174Z"); ink(g, h, c); ink(g, pth("M164 160 Q300 124 436 160 L436 188 Q300 150 164 188Z"), a, 10); ink(g, pth("M300 60 Q280 -2 340 -6 Q322 22 336 56Z"), "#FFFFFF", 9); }
  else if (kind === 1) { const h = pth("M186 160 L204 44 L396 44 L414 160 Q300 130 186 160Z"); ink(g, h, "#E8102E"); ink(g, pth("M180 148 Q300 118 420 148 L420 176 Q300 146 180 176Z"), a, 10); ink(g, ell(340, 52, 9, 44), "#14101c", 6); }
  else { const h = pth("M160 158 Q300 20 440 158 Q300 118 160 158Z"); ink(g, h, hair); const cr = pth("M210 104 L196 40 L244 74 L300 22 L356 74 L404 40 L390 104 Q300 84 210 104Z"); ink(g, cr, a, 10); }
  g.restore();
};
/** a visiting queen: full gown, hair up, tiara */
const queen = (g: G, o: Pose) => {
  const e = o.expr ?? "happy", look = o.look ?? -1, skin = "#F2B48C", sh = "#D88E68";
  arm(g, 186, 410, -1, o.l ?? [14, 10], "#F2B48C", "#FFFFFF", skin, 46); arm(g, 414, 410, 1, o.r ?? [14, 10], "#F2B48C", "#FFFFFF", skin, 46);
  const gown = pth("M226 372 Q300 408 374 372 Q396 470 380 560 Q540 800 556 950 Q300 1000 44 950 Q60 800 220 560 Q204 470 226 372Z"); ink(g, gown, "#FF7A00"); g.globalAlpha = 0.7; cel(g, gown, "#D65A00", 520, 800, 130, 260); g.globalAlpha = 1; gloss(g, gown, 200, 760, 50, 150, 0.3, 0.24);
  const belt = pth("M216 548 Q300 576 384 548 L388 590 Q300 618 212 590Z"); ink(g, belt, gold, 10); const hem = pth("M60 900 Q300 950 540 900 L556 950 Q300 1000 44 950Z"); brocade(g, hem, gold, goldD, 26);
 ink(g, pth("M168 150 Q156 300 196 330 Q170 200 300 170 Q430 200 404 330 Q444 300 432 150 Q300 20 168 150Z"), "#8A3A14");
  const { ex, my } = head(g, 300, 222, { skin, shade: sh, cheek: "#FF5078", brow: "#8A3A14", browW: 11, neckW: 40, collar: (g2) => { for (let i = 0; i <= 12; i++) { const t = i / 12, x = 244 + t * 112, y = 376 + Math.sin(t * Math.PI) * 50; g2.fillStyle = "#FFF9EA"; g2.beginPath(); g2.arc(x, y, 9, 0, 7); g2.fill(); g2.lineWidth = 4; g2.strokeStyle = OUT; g2.stroke(); } } }, e, look, 122, 124); nose(g, ex + look * 6, 238, skin); mouth(g, ex, my + 6, e, o.mouth ?? 0); g.strokeStyle = "#D0102C";
  ink(g, pth("M172 170 Q190 70 300 66 Q410 70 428 170 Q370 110 300 112 Q230 110 172 170Z"), "#8A3A14"); ink(g, ell(300, 54, 60, 40), "#8A3A14");
  ink(g, pth("M226 104 L212 48 L256 80 L300 34 L344 80 L388 48 L374 104 Q300 84 226 104Z"), "#FFFFFF", 9); ink(g, ell(300, 76, 10, 12), "#E8102E", 6);
};
/** the ship's sailor: striped jersey, red neckerchief, flat cap */
const sailor = (g: G, o: Pose) => {
  const e = o.expr ?? "neutral", look = o.look ?? 1, st = o.step ?? 0, skin = "#F2B48C", sh = "#D88E68";
  leg(g, 246, 700, "#1C2C78", -st, "#17121c", 76); leg(g, 354, 700, "#1C2C78", st, "#17121c", 76);
  arm(g, 170, 412, -1, o.l ?? [10, 6], "#FFFFFF", "#1F4DFF", skin, 58); arm(g, 430, 412, 1, o.r ?? [10, 6], "#FFFFFF", "#1F4DFF", skin, 58);
  const b = pth("M212 356 Q300 392 388 356 Q440 390 444 510 L452 730 Q300 766 148 730 L156 510 Q160 390 212 356Z"); ink(g, b, "#FFFFFF"); g.save(); g.clip(b); g.fillStyle = "#1F4DFF"; for (let y = 400; y < 760; y += 64) g.fillRect(120, y, 360, 28); g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.stroke(b);
  ink(g, pth("M222 356 Q300 400 378 356 L300 470Z"), "#E8102E", 10);
  const { ex, my } = head(g, 300, 218, { skin, shade: sh, cheek: "#F0506A", brow: "#5A3414", neckW: 54, collar: stand("#E8102E", "#B8061F", 66) }, e, look, 130, 128); nose(g, ex + look * 8, 236, skin); mouth(g, ex, my + 8, e, o.mouth ?? 0);
  g.save(); g.translate(0, -36); ink(g, pth("M170 170 Q170 86 300 84 Q430 86 430 170 Q300 138 170 170Z"), "#FFFFFF"); ink(g, pth("M164 156 Q300 120 436 156 L436 186 Q300 150 164 186Z"), "#1C2C78", 10); g.restore();
};
/** the royal surgeon: black frock coat, top hat, bag */
const surgeon = (g: G, o: Pose) => {
  const e = o.expr ?? "worried", look = o.look ?? 1, st = o.step ?? 0, skin = "#F2B48C", sh = "#D88E68";
  leg(g, 246, 720, "#2A2A34", -st, "#17121c", 72); leg(g, 354, 720, "#2A2A34", st, "#17121c", 72);
  arm(g, 170, 412, -1, o.l ?? [10, 6], "#2A2A3C", "#FFFFFF", skin, 58); arm(g, 430, 412, 1, o.r ?? [10, 6], "#2A2A3C", "#FFFFFF", skin, 58);
  const b = pth("M212 356 Q300 392 388 356 Q444 390 448 510 L476 800 Q300 836 124 800 L152 510 Q156 390 212 356Z"); ink(g, b, "#2A2A3C"); gloss(g, b, 222, 480, 44, 110, 0.1, 0.16);
  ink(g, pth("M250 364 Q300 386 350 364 L320 620 L280 620Z"), "#FFFFFF", 9); 
  const { ex, my } = head(g, 300, 218, { skin, shade: sh, cheek: "#F0506A", brow: "#8E8E98", neckW: 54, collar: (g2, cx, y) => { stand("#FFFFFF", "#D8D8E0", 66)(g2, cx, y); ink(g2, pth(`M${cx - 44} ${y + 26} L${cx} ${y + 46} L${cx + 44} ${y + 26} L${cx + 44} ${y + 74} L${cx} ${y + 54} L${cx - 44} ${y + 74}Z`), "#E8102E", 8); } }, e, look, 130, 128); nose(g, ex + look * 8, 236, skin); mouth(g, ex, my + 6, e, o.mouth ?? 0);
  g.save(); g.translate(0, -36); ink(g, pth("M196 150 L208 14 L392 14 L404 150 Q300 128 196 150Z"), "#17121c"); ink(g, pth("M150 160 Q300 120 450 160 L452 182 Q300 146 148 182Z"), "#17121c", 10); g.fillStyle = "#E8102E"; g.fillRect(202, 118, 196, 16); g.restore();
};
export const CAST: Record<string, (g: G, o: Pose) => void> = {
  maharaja, priest, edward, sailor, surgeon,
  duke: guest("#00A86B", "#007A50", gold, "#F2B48C", "#D88E68", "#5A3414", 0),
  prince: guest("#7A2BFF", "#5414CC", gold, "#D89A6A", "#B8784C", "#14101c", 1),
  queen,
};
