// Shared drawing kit for the Viking short cast (copied from the frog short, + blink) (helpers from the approved royal/veal/kind cast).
// Design space for people: 600 x 1000, feet on y = 975.
export type G = CanvasRenderingContext2D;
export type Expr = "neutral" | "happy" | "laugh" | "surprised" | "worried" | "smug" | "shocked" | "grumpy" | "shout" | "whistle" | "sad" | "content" | "dizzy" | "thrilled" | "fierce";
export type Prop = "clipboard" | "phone" | "tape" | "camera" | "cornDog" | "fan" | "flag" | "frog" | "rental" | "none";
export type Pose = { expr?: Expr; l?: [number, number]; r?: [number, number]; look?: number; step?: number; mouth?: number; front?: boolean; prop?: Prop; propL?: Prop; hat?: boolean; neck?: boolean; tilt?: number; seated?: boolean; dive?: number; prone?: boolean; crouch?: number };
export const OUT = "#14101c", LW = 13;
export const d2r = (d: number) => (d * Math.PI) / 180;
export const ink = (g: G, p: Path2D, fill: string | CanvasGradient, lw = LW) => { g.fillStyle = fill; g.fill(p); if (lw > 0) { g.lineWidth = lw; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(p); } };
export const cel = (g: G, p: Path2D, shade: string, x: number, y: number, rx: number, ry: number, rot = 0) => { g.save(); g.clip(p); g.fillStyle = shade; g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, 7); g.fill(); g.restore(); };
export const gloss = (g: G, p: Path2D, x: number, y: number, rx: number, ry: number, rot = 0, a = 0.32) => { g.save(); g.clip(p); g.fillStyle = `rgba(255,255,255,${a})`; g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, 7); g.fill(); g.restore(); };
export const ell = (x: number, y: number, rx: number, ry: number, rot = 0) => { const p = new Path2D(); p.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2); return p; };
export const pth = (s: string) => new Path2D(s);
export const rect = (x: number, y: number, w: number, h: number) => pth(`M${x} ${y} L${x + w} ${y} L${x + w} ${y + h} L${x} ${y + h}Z`);
/** an arm from shoulder (sx, sy): [upper angle, lower angle] in degrees, 0 = straight down, positive = outward */
export const arm = (g: G, sx: number, sy: number, side: number, a: [number, number], sleeve: string, cuff: string, skin: string, w = 58) => {
  const u = d2r(a[0]) * side, v = d2r(a[1]) * side, ex = sx + Math.sin(u) * 112, ey = sy + Math.cos(u) * 112, hx = ex + Math.sin(v) * 104, hy = ey + Math.cos(v) * 104;
  const line = (c: string, wd: number) => { g.strokeStyle = c; g.lineWidth = wd; g.lineCap = "round"; g.lineJoin = "round"; g.beginPath(); g.moveTo(sx, sy); g.lineTo(ex, ey); g.lineTo(hx, hy); g.stroke(); };
  line(OUT, w + LW * 2); line(sleeve, w);
  const cx = hx + Math.sin(v) * 8, cy = hy + Math.cos(v) * 8; g.lineCap = "butt"; g.strokeStyle = OUT; g.lineWidth = w + LW * 2; g.beginPath(); g.moveTo(hx - Math.sin(v) * 12, hy - Math.cos(v) * 12); g.lineTo(cx, cy); g.stroke(); g.strokeStyle = cuff; g.lineWidth = w; g.beginPath(); g.moveTo(hx - Math.sin(v) * 10, hy - Math.cos(v) * 10); g.lineTo(cx - Math.sin(v) * 2, cy - Math.cos(v) * 2); g.stroke();
  const px = hx + Math.sin(v) * 38, py = hy + Math.cos(v) * 38, th = ell(px + Math.cos(v) * 30 * -side, py + Math.sin(v) * 26 * side, 13, 20, -v); ink(g, th, skin, 9); ink(g, ell(px, py, 34, 34), skin); return { px, py };
};
/** where arm() puts the hand centre */
export const handAt = (sx: number, sy: number, side: number, a: [number, number]) => { const u = d2r(a[0]) * side, v = d2r(a[1]) * side, ex = sx + Math.sin(u) * 112, ey = sy + Math.cos(u) * 112, hx = ex + Math.sin(v) * 104, hy = ey + Math.cos(v) * 104; return { x: hx + Math.sin(v) * 38, y: hy + Math.cos(v) * 38 }; };
export const leg = (g: G, x: number, top: number, col: string, step: number, shoe: string, w = 74, slipper = false) => {
  const y = 915 - Math.max(0, step) * 30, dx = step * 34; const p = pth(`M${x - w / 2} ${top} L${x + w / 2} ${top} L${x + w / 2 - 6 + dx} ${y} L${x - w / 2 + 6 + dx} ${y} Z`); ink(g, p, col);
  const s = slipper ? pth(`M${x - 56 + dx} ${y - 6} Q${x + dx} ${y - 30} ${x + 52 + dx} ${y - 6} Q${x + 64 + dx} ${y + 50} ${x + dx} ${y + 54} Q${x - 92 + dx} ${y + 54} ${x - 56 + dx} ${y - 6}Z`) : pth(`M${x - 44 + dx} ${y + 2} L${x + 42 + dx} ${y + 2} L${x + 46 + dx} ${y + 54} L${x - 80 + dx} ${y + 54} Q${x - 84 + dx} ${y + 18} ${x - 44 + dx} ${y + 2}Z`);
  ink(g, s, shoe); if (slipper) gloss(g, s, x - 10 + dx, y + 6, 30, 10, 0, 0.45);
};
export type Face = { skin: string; shade: string; cheek: string; brow: string; browW?: number; neckW?: number; collar?: (g: G, cx: number, y: number) => void; lashes?: boolean };
export const ANGRY = new Set<Expr>(["grumpy", "shout", "fierce"]);
export const head = (g: G, cx: number, cy: number, f: Face, e: Expr, look: number, w = 140, h = 138, blink = 0) => {
  const nw = f.neckW ?? 60, ny = cy + h - 52; const neck = pth(`M${cx - nw} ${ny} L${cx - nw} ${ny + 96} Q${cx} ${ny + 124} ${cx + nw} ${ny + 96} L${cx + nw} ${ny}Z`); ink(g, neck, f.skin); g.save(); g.clip(neck); g.fillStyle = f.shade; g.beginPath(); g.ellipse(cx, ny + 46, nw + 14, 34, 0, 0, 7); g.fill(); g.restore();
  f.collar?.(g, cx, cy + h + 4);
  const ear = ell(cx + w * 0.96 * (look < 0 ? 1 : -1), cy + 8, 26, 36); ink(g, ear, f.skin);
  const p = pth(`M${cx - w} ${cy - 14} C${cx - w} ${cy - h * 1.14} ${cx + w} ${cy - h * 1.14} ${cx + w} ${cy - 14} C${cx + w} ${cy + h * 0.72} ${cx + w * 0.66} ${cy + h} ${cx} ${cy + h} C${cx - w * 0.66} ${cy + h} ${cx - w} ${cy + h * 0.72} ${cx - w} ${cy - 14}Z`);
  ink(g, p, f.skin); g.globalAlpha = 0.55; cel(g, p, f.shade, cx + w * 1.04, cy + 46, w * 0.4, h * 1.0, 0.1); g.globalAlpha = 1; gloss(g, p, cx - w * 0.3, cy - h * 0.62, w * 0.46, h * 0.2, -0.3);
  const ex = cx + look * 34, ey = cy - 18, sp = 64, big = e === "surprised" || e === "shocked" || e === "thrilled" ? 1.22 : 1;
  g.save(); g.clip(p); g.fillStyle = f.cheek; g.globalAlpha = ANGRY.has(e) ? 0.75 : 0.5; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(ex + s * 88, cy + 50, 30, 20, 0, 0, 7); g.fill(); } g.restore(); g.globalAlpha = 1;
  g.save(); g.clip(p);
  for (const s of [-1, 1]) {
    const x = ex + s * sp;
    if (e === "dizzy") { ink(g, ell(x, ey, 37, 43), "#ffffff", 9); g.strokeStyle = "#17121c"; g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); for (let k = 0; k < 40; k++) { const a = k * 0.42 * s, r = 2 + k * 0.72; const px = x + Math.cos(a) * r, py = ey + Math.sin(a) * r * 1.1; if (k) g.lineTo(px, py); else g.moveTo(px, py); } g.stroke(); }
    else if (blink > 0.5 && e !== "laugh" && e !== "content" && e !== "whistle") { g.fillStyle = f.skin; g.beginPath(); g.ellipse(x, ey, 40, 46, 0, 0, 7); g.fill(); g.strokeStyle = OUT; g.lineWidth = 11; g.lineCap = "round"; g.beginPath(); g.arc(x, ey - 20, 32, Math.PI * 0.18, Math.PI * 0.82); g.stroke(); }
    else if (e === "laugh" || e === "content" || e === "whistle") { g.strokeStyle = OUT; g.lineWidth = 11; g.lineCap = "round"; g.beginPath(); g.arc(x, ey + 8, 28, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); }
    else {
      const eye = ell(x, ey, 37 * big, 43 * big); ink(g, eye, "#ffffff", 9);
      const lid = e === "smug" ? 18 : e === "grumpy" ? 22 : e === "sad" ? 12 : 0, sm = e === "shocked" ? 1.5 : 1;
      g.fillStyle = "#17121c"; g.beginPath(); g.ellipse(x + look * 13, ey + 4 + lid * 0.3, 17 / sm, 21 / sm, 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(x + look * 13 - 6, ey - 5, 6.5, 0, 7); g.fill();
      if (lid) { g.save(); g.clip(eye); g.fillStyle = f.skin; const tilt = e === "grumpy" ? s * -10 : e === "sad" ? s * 10 : 0; g.beginPath(); g.moveTo(x - 46, ey - 60); g.lineTo(x + 46, ey - 60); g.lineTo(x + 46, ey - 18 + lid - tilt); g.lineTo(x - 46, ey - 18 + lid + tilt); g.closePath(); g.fill(); g.strokeStyle = OUT; g.lineWidth = 9; g.beginPath(); g.moveTo(x - 46, ey - 18 + lid + tilt); g.lineTo(x + 46, ey - 18 + lid - tilt); g.stroke(); g.restore(); g.lineWidth = 9; g.strokeStyle = OUT; g.stroke(eye); }
      if (f.lashes) { g.strokeStyle = OUT; g.lineWidth = 7; g.lineCap = "round"; for (const k of [0, 1]) { g.beginPath(); g.moveTo(x + s * (26 + k * 8), ey - 34 + k * 12); g.lineTo(x + s * (44 + k * 8), ey - 48 + k * 12); g.stroke(); } }
    }
    // brows: [inner, outer] offsets (negative = up)
    const b: [number, number] = ANGRY.has(e) ? [20, -10] : e === "worried" || e === "sad" || e === "dizzy" ? [-14, 18] : e === "surprised" || e === "shocked" || e === "thrilled" ? [-16, -16] : e === "smug" ? [-6, 8] : [2, -2];
    const yb = ey - 62 + (e === "surprised" || e === "shocked" || e === "thrilled" ? -14 : 0);
    g.strokeStyle = f.brow; g.lineWidth = f.browW ?? 17; g.lineCap = "round"; g.beginPath();
    g.moveTo(x - 36, yb + (s < 0 ? b[1] : b[0])); g.lineTo(x + 36, yb + (s < 0 ? b[0] : b[1])); g.stroke();
  }
  g.restore(); g.lineWidth = LW; g.strokeStyle = OUT; g.lineJoin = "round"; g.stroke(p);
  return { ex, ey, my: cy + 76 };
};
export const mouth = (g: G, x: number, y: number, e: Expr, open = 0) => {
  g.lineCap = "round"; g.strokeStyle = OUT; g.lineWidth = 11;
  if (e === "laugh" || e === "shout" || e === "thrilled" || open > 0.4) { const k = e === "shout" ? 1.15 : 1; const p = pth(`M${x - 50 * k} ${y - 4} Q${x} ${y + (e === "shout" ? 8 : 2)} ${x + 50 * k} ${y - 4} Q${x + 36 * k} ${y + 62 * k} ${x} ${y + 62 * k} Q${x - 36 * k} ${y + 62 * k} ${x - 50 * k} ${y - 4}Z`); ink(g, p, "#7a1426", 10); g.save(); g.clip(p); g.fillStyle = "#f4f0ea"; g.fillRect(x - 60, y - 8, 120, 18); g.fillStyle = "#e8506a"; g.beginPath(); g.ellipse(x, y + 60 * k, 30, 20, 0, 0, 7); g.fill(); g.restore(); }
  else if (e === "fierce") { const p = pth(`M${x - 52} ${y + 2} Q${x} ${y + 14} ${x + 52} ${y + 2} L${x + 46} ${y + 36} Q${x} ${y + 46} ${x - 46} ${y + 36}Z`); ink(g, p, "#f4f0ea", 9); g.lineWidth = 5; for (const dx of [-24, 0, 24]) { g.beginPath(); g.moveTo(x + dx, y + 8); g.lineTo(x + dx, y + 40); g.stroke(); } g.beginPath(); g.moveTo(x - 48, y + 21); g.lineTo(x + 48, y + 21); g.stroke(); }
  else if (e === "surprised" || e === "shocked") { ink(g, ell(x, y + 20, 26, 34), "#7a1426", 10); }
  else if (e === "whistle") { ink(g, ell(x + 14, y + 14, 15, 15), "#7a1426", 9); }
  else if (e === "dizzy") { g.beginPath(); g.moveTo(x - 40, y + 14); g.quadraticCurveTo(x - 20, y - 2, x, y + 14); g.quadraticCurveTo(x + 20, y + 30, x + 40, y + 14); g.stroke(); }
  else if (e === "worried" || e === "sad" || e === "grumpy") { g.beginPath(); g.moveTo(x - 38, y + 22); g.quadraticCurveTo(x, y - 10, x + 38, y + 22); g.stroke(); }
  else if (e === "smug") { g.beginPath(); g.moveTo(x - 36, y + 8); g.quadraticCurveTo(x + 10, y + 26, x + 44, y - 8); g.stroke(); }
  else { g.beginPath(); g.moveTo(x - 42, y); g.quadraticCurveTo(x, y + 34, x + 42, y); g.stroke(); }
};
export const nose = (g: G, x: number, y: number, skin: string, k = 1) => { const p = pth(`M${x - 8 * k} ${y - 22 * k} Q${x + 34 * k} ${y + 8 * k} ${x + 8 * k} ${y + 24 * k} Q${x - 16 * k} ${y + 28 * k} ${x - 20 * k} ${y + 12 * k}`); g.fillStyle = skin; g.fill(p); g.strokeStyle = OUT; g.lineWidth = 9; g.lineCap = "round"; g.stroke(p); };
export const glasses = (g: G, ex: number, ey: number, col = OUT) => { g.strokeStyle = col; g.lineWidth = 9; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(ex + s * 64, ey, 48, 46, 0, 0, 7); g.stroke(); } g.beginPath(); g.moveTo(ex - 18, ey - 6); g.quadraticCurveTo(ex, ey - 16, ex + 18, ey - 6); g.stroke(); g.fillStyle = "rgba(255,255,255,0.35)"; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(ex + s * 64 - 18, ey - 18, 12, 7, -0.6, 0, 7); g.fill(); } };
export const notes = (g: G, x: number, y: number, look: number) => { g.fillStyle = OUT; g.strokeStyle = OUT; g.lineWidth = 7; g.lineCap = "round"; for (const [dx, dy, s] of [[150, -10, 1], [196, -80, 0.8]] as const) { const nx = x + dx * look, ny = y + dy; g.beginPath(); g.ellipse(nx, ny, 16 * s, 12 * s, -0.4, 0, 7); g.fill(); g.beginPath(); g.moveTo(nx + 14 * s, ny); g.lineTo(nx + 14 * s, ny - 54 * s); g.lineTo(nx + 34 * s, ny - 40 * s); g.stroke(); } };
/** a shirt collar around the neck */
export const shirtCol = (fill: string, nw = 60) => (g: G, cx: number, y: number) => { for (const s of [-1, 1]) ink(g, pth(`M${cx} ${y + 10} L${cx + s * (nw + 18)} ${y - 18} L${cx + s * (nw + 26)} ${y + 34} Z`), fill, 9); };
export const crew = (fill: string, nw = 60) => (g: G, cx: number, y: number) => { const p = pth(`M${cx - nw - 10} ${y - 8} Q${cx} ${y + 34} ${cx + nw + 10} ${y - 8} L${cx + nw + 16} ${y + 14} Q${cx} ${y + 58} ${cx - nw - 16} ${y + 14}Z`); ink(g, p, fill, 9); };
