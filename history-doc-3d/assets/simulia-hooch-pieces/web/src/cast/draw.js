import { paintPouch } from "./pouchart.js";
// Flat 2D cartoon rig in the producer's reference style: thick warm-black outline, flat colour with one cel shade,
// big head, big white eyes with small pupils, protruding nose, thin limbs, big feet. Original designs.
// draw(g, look, pose, face) paints one character on a 800x1200 logical canvas, feet on GY, facing right.
export const CW = 800, CH = 1200, GY = 1150, CX = 400;
const INK = "#2A1A14", OL = 9, TAU = Math.PI * 2;

// ------------------------------------------------------------------ ink doodle cast: look.ink = "full" (all black and
// white) or "head" (black-and-white face and hair, clothes in colour). Every colour set while on is snapped to paper or ink.
const PAPER = "243,240,232", BLACK = "24,21,26";
function monoColor(v) {
  if (typeof v !== "string") return v;
  let r, g, b, a = 1;
  if (v[0] === "#") { const h = v.length === 4 ? [...v.slice(1)].map((x) => x + x).join("") : v.slice(1, 7); r = parseInt(h.slice(0, 2), 16); g = parseInt(h.slice(2, 4), 16); b = parseInt(h.slice(4, 6), 16); }
  else { const m = v.match(/[\d.]+/g); if (!m) return v; [r, g, b] = m.map(Number); if (m.length > 3) a = Number(m[3]); }
  return `rgba(${0.299 * r + 0.587 * g + 0.114 * b > 140 ? PAPER : BLACK},${a})`;
}
function mono(g, on) {
  if (!on) { if (g.__mono) { delete g.fillStyle; delete g.strokeStyle; g.__mono = false; } return; }
  if (g.__mono) return;
  for (const k of ["fillStyle", "strokeStyle"]) {
    const d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(g), k);
    Object.defineProperty(g, k, { configurable: true, get() { return d.get.call(this); }, set(v) { d.set.call(this, monoColor(v)); } });
  }
  g.__mono = true;
}
const inColour = (g, fn) => { const was = g.__mono; mono(g, false); fn(); if (was) mono(g, true); };   // hand props keep their colour
const inInk = (g, look, fn) => { if (look.ink !== "head") return fn(); mono(g, true); fn(); mono(g, false); };

// ------------------------------------------------------------------ small path helpers
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
function shade(hex, k) { // k<0 darker, k>0 lighter
  const n = parseInt(hex.slice(1), 16);
  let r = n >> 16, g = (n >> 8) & 255, b = n & 255;
  if (k < 0) { r *= 1 + k; g *= 1 + k * 1.15; b *= 1 + k * 0.9; } else { r += (255 - r) * k; g += (255 - g) * k; b += (255 - b) * k; }
  return `rgb(${r | 0},${g | 0},${b | 0})`;
}
function poly(g, pts, close = true) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); if (close) g.closePath(); }
// closed smooth blob through points (Catmull-Rom)
function blob(g, pts, t = 0.9) {
  const n = pts.length; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
  for (let i = 0; i < n; i++) {
    const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
    const k = t / 6;
    g.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k, p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k, p2[0], p2[1]);
  }
  g.closePath();
}
function paint(g, fill, ol = OL, ink = INK) { g.fillStyle = fill; g.fill(); if (ol > 0) { g.lineWidth = ol; g.strokeStyle = ink; g.lineJoin = "round"; g.stroke(); } }
// fill + one cel shade on the back/bottom side, then outline. path() must rebuild the current path.
function cel(g, path, fill, { dx = 22, dy = -14, k = -0.16, ol = OL } = {}) {
  g.save(); path(); g.clip(); path(); g.fillStyle = shade(fill, k); g.fill();
  g.translate(dx, dy); path(); g.fillStyle = fill; g.fill(); g.restore();
  path(); g.lineWidth = ol; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke();
}
function line(g, pts, w = OL, color = INK) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); if (pts.length === 3) g.quadraticCurveTo(pts[1][0], pts[1][1], pts[2][0], pts[2][1]); else for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.lineWidth = w; g.strokeStyle = color; g.lineCap = "round"; g.lineJoin = "round"; g.stroke(); }
// outlined thick polyline: the limbs
function tube(g, pts, w, fill, ol = OL) { line(g, pts, w + ol * 2, INK); line(g, pts, w, fill); }
function ell(g, x, y, rx, ry, rot = 0) { g.beginPath(); g.ellipse(x, y, Math.abs(rx), Math.abs(ry), rot, 0, TAU); }
function ik(a, b, l1, l2, bend) { // elbow/knee position from root a to target b
  let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1;
  const dd = clamp(d, Math.abs(l1 - l2) + 2, l1 + l2 - 1);
  const ux = dx / d, uy = dy / d, x = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)) * bend;
  return { j: [a[0] + ux * x - uy * h, a[1] + uy * x + ux * h], e: [a[0] + ux * dd, a[1] + uy * dd] };
}

// ------------------------------------------------------------------ hands, feet, props
function hand(g, at, ang, kind, skin, s = 1) {
  g.save(); g.translate(at[0], at[1]); g.rotate(ang); g.scale(s, s); // +x = along the forearm
  const f = (x0, y0, x1, y1, w = 19) => tube(g, [[x0, y0], [x1, y1]], w, skin, 7);
  if (kind === "point") { f(18, -10, 72, -14); ell(g, 22, 4, 28, 27); paint(g, skin, 8); line(g, [[24, 4], [46, 6]], 5); line(g, [[22, 17], [40, 20]], 5); }
  else if (kind === "two") { f(18, -16, 70, -30); f(20, 0, 76, 0); ell(g, 22, 8, 28, 26); paint(g, skin, 8); line(g, [[24, 12], [46, 15]], 5); line(g, [[20, 24], [38, 28]], 5); }
  else if (kind === "fist" || kind === "hold") { ell(g, 24, 0, 31, 29); paint(g, skin, 8); line(g, [[36, -14], [50, -10]], 5); line(g, [[38, 0], [53, 2]], 5); line(g, [[34, 14], [48, 15]], 5); }
  else if (kind === "palm") { f(20, -20, 52, -34); f(26, -6, 66, -10); f(26, 8, 66, 10); f(22, 20, 56, 28); f(6, -18, 20, -46, 17); ell(g, 22, 0, 26, 27); paint(g, skin, 0); }
  else if (kind === "open") { f(24, -14, 58, -22); f(28, 0, 66, 0); f(24, 14, 56, 22); f(8, -16, 28, -38, 17); ell(g, 22, 0, 25, 25); paint(g, skin, 0); }
  else { f(24, -6, 52, -2, 20); f(22, 10, 48, 18, 18); f(10, -16, 30, -30, 16); ell(g, 20, 2, 25, 24); paint(g, skin, 0); } // relaxed
  g.restore();
}
function foot(g, x, y, kind, color, dir = 1, rot = 0) {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(dir, 1);
  if (kind === "bare") {
    blob(g, [[-30, -22], [10, -34], [60, -18], [78, -2], [50, 8], [-18, 8], [-34, -4]]); paint(g, color, 8);
    line(g, [[56, -10], [66, -2]], 4); line(g, [[44, -12], [52, -3]], 4);
  } else if (kind === "boot") {
    poly(g, [[-30, -92], [24, -92], [28, -18], [-32, -12]]); paint(g, color, 8);
    blob(g, [[-34, -26], [8, -34], [62, -24], [90, -4], [76, 10], [-26, 10], [-38, -6]]); paint(g, color, 8);
    line(g, [[-30, -80], [24, -80]], 9, "#B98E3C");
  } else if (kind === "juti") {
    blob(g, [[-30, -24], [20, -30], [62, -16], [96, -34], [88, 6], [40, 10], [-24, 10], [-34, -6]]); paint(g, color, 8);
    line(g, [[-14, -8], [40, -6]], 6, "#F6D44A");
  } else { // shoe
    blob(g, [[-34, -26], [8, -36], [62, -24], [92, -4], [78, 10], [-26, 10], [-38, -6]]); paint(g, color, 8);
    line(g, [[-26, 1], [80, 1]], 9, "#F3EFE6"); line(g, [[2, -28], [34, -16]], 5, "#F3EFE6");
  }
  g.restore();
}
let mirrored = false;
// the actor flips its whole card to face left; lettering on a prop has to be flipped back
export const setMirror = (v) => { mirrored = v; };
export function prop(g, name, at, ang = 0, t = 0, turn = 0) {
  g.save(); g.translate(at[0], at[1]); g.rotate(ang);
  const gold = "#F2BE2E", wood = "#8A5427";
  if (name === "broom") { // golden-handled Chhera Pahanra broom, grip at origin, bristles toward +y
    g.scale(1.05, 1.02);
    tube(g, [[0, -150], [0, 170]], 20, gold, 7);
    for (const y of [-130, -60, 20, 100]) { ell(g, 0, y, 17, 10); paint(g, "#FFDE6B", 6); }
    ell(g, 0, -162, 20, 22); paint(g, gold, 7);
    for (let i = -6; i <= 6; i++) line(g, [[i * 3, 175], [i * 9, 250], [i * 17, 318]], 13, INK);
    for (let i = -6; i <= 6; i++) line(g, [[i * 3, 175], [i * 9, 250], [i * 17, 316]], 7, i % 2 ? "#F7D675" : "#E5B64A");
    poly(g, [[-22, 168], [22, 168], [28, 205], [-28, 205]]); paint(g, "#C8342C", 7);
  } else if (name === "spear") { tube(g, [[0, -430], [0, 230]], 15, wood, 6); poly(g, [[0, -520], [26, -445], [0, -420], [-26, -445]]); paint(g, "#C9D2DC", 7); ell(g, 0, -418, 18, 12); paint(g, "#C8342C", 6); }
  else if (name === "flag") { tube(g, [[0, -450], [0, 200]], 14, wood, 6); poly(g, [[4, -445], [200, -405], [150, -360], [205, -318], [4, -300]]); paint(g, "#F5731F", 8); ell(g, 74, -374, 24, 24); paint(g, "#FFE08A", 6); }
  else if (name === "flagBack") { tube(g, [[0, -450], [0, 200]], 14, wood, 6); poly(g, [[-4, -445], [-170, -408], [-124, -366], [-174, -326], [-4, -308]]); paint(g, "#F5731F", 8); ell(g, -66, -376, 23, 23); paint(g, "#FFE08A", 6); }
  else if (name === "pot") { // clay curd pot held in front
    blob(g, [[-66, 6], [-40, -40], [40, -40], [66, 6], [46, 62], [-46, 62]]); cel(g, () => blob(g, [[-66, 6], [-40, -40], [40, -40], [66, 6], [46, 62], [-46, 62]]), "#C4653A");
    ell(g, 0, -44, 44, 14); paint(g, "#A9512D", 8); ell(g, 0, -46, 30, 8); paint(g, "#FFF6E4", 0);
  } else if (name === "scroll") { poly(g, [[-20, -90], [120, -70], [105, 95], [-35, 75]]); paint(g, "#F3E2B8", 8); for (let i = 0; i < 5; i++) line(g, [[-6, -52 + i * 27], [90, -38 + i * 27]], 6, "#8A6A45"); tube(g, [[-26, -96], [126, -75]], 18, "#C8342C", 6); }
  else if (name === "leaf") { for (let i = 0; i < 3; i++) { g.save(); g.translate(0, i * 16); poly(g, [[-30, -16], [190, -26], [192, 8], [-28, 18]]); paint(g, i % 2 ? "#DDB76A" : "#E8C77C", 7); g.restore(); } for (let i = 0; i < 6; i++) line(g, [[-10 + i * 30, 34], [10 + i * 30, 32]], 5, "#5A3B1C"); }
  else if (name === "stylus") { tube(g, [[-10, 60], [34, -60]], 12, "#6C7480", 6); poly(g, [[34, -60], [56, -96], [46, -54]]); paint(g, "#AEB6C0", 6); }
  else if (name === "ring") { ell(g, 20, -10, 26, 26); g.lineWidth = 20; g.strokeStyle = INK; g.stroke(); g.lineWidth = 10; g.strokeStyle = gold; g.stroke(); ell(g, 20, -38, 19, 16); paint(g, "#E4264F", 6);
    const s = 0.6 + 0.4 * Math.sin(t * 6); for (const [x, y, r] of [[52, -62, 26], [-14, -46, 16], [56, -8, 12]]) { g.save(); g.translate(x, y); poly(g, [[0, -r * s], [6, -6], [r * s, 0], [6, 6], [0, r * s], [-6, 6], [-r * s, 0], [-6, -6]]); g.fillStyle = "#FFF7C2"; g.fill(); g.restore(); } }
  else if (name === "brush") { tube(g, [[0, 20], [60, -30]], 18, wood, 6); poly(g, [[52, -40], [92, -72], [102, -46], [70, -18]]); paint(g, "#E9D3A0", 7); }
  else if (name === "staff") { tube(g, [[0, -200], [0, 260]], 18, wood, 7); ell(g, 0, -214, 22, 22); paint(g, gold, 7); }
  else if (name === "oar") { tube(g, [[0, -170], [0, 210]], 17, wood, 7); ell(g, 0, -176, 26, 14); paint(g, wood, 7); blob(g, [[-13, 185], [13, 185], [30, 255], [19, 312], [-19, 312], [-30, 255]]); paint(g, "#A46A33", 8); }
  else if (name === "torch") { tube(g, [[0, 90], [0, -90]], 17, wood, 6); poly(g, [[-22, -84], [22, -84], [27, -128], [-27, -128]]); paint(g, "#5A3620", 7);
    const k = 1 + 0.14 * Math.sin(t * 19) + 0.09 * Math.sin(t * 31 + 1), s = 12 * Math.sin(t * 11);
    blob(g, [[s, -128 - 112 * k], [24, -178], [40, -138], [0, -118], [-40, -138], [-24, -180]]); paint(g, "#FF8A1F", 7); blob(g, [[s * 0.6, -128 - 66 * k], [18, -146], [0, -126], [-18, -146]]); g.fillStyle = "#FFE066"; g.fill(); }
  else if (name === "sword") { const blade = () => { g.beginPath(); g.moveTo(-9, -22); g.quadraticCurveTo(-26, -170, 44, -292); g.quadraticCurveTo(20, -160, 13, -22); g.closePath(); };
    blade(); paint(g, "#D5DDE6", 7); line(g, [[2, -40], [-6, -160], [28, -256]], 5, "#8E9AAA"); tube(g, [[0, -14], [0, 34]], 16, "#3A2418", 6); line(g, [[-30, -18], [30, -18]], 24); line(g, [[-27, -18], [27, -18]], 12, "#E0B040"); ell(g, 0, 42, 13, 13); paint(g, "#E0B040", 6); }
  else if (name === "quill") { tube(g, [[0, 30], [40, -80]], 9, "#F4F0E6", 6); }
  else if (name === "paper") { poly(g, [[-20, -100], [130, -88], [118, 96], [-32, 84]]); paint(g, "#FBF7EC", 8); for (let i = 0; i < 6; i++) line(g, [[-4, -66 + i * 25], [100, -57 + i * 25]], 5, "#6B6B6B"); }
  else if (name === "lamp") { blob(g, [[-52, 0], [52, 0], [32, 30], [-32, 30]]); paint(g, gold, 8); const f = 1 + 0.12 * Math.sin(t * 17) + 0.08 * Math.sin(t * 29); blob(g, [[0, -70 * f], [18, -22], [0, -4], [-18, -22]]); paint(g, "#FF9A1F", 6); ell(g, 0, -22, 8, 15 * f); g.fillStyle = "#FFF1A0"; g.fill(); }
  else if (name === "garland") { for (let i = 0; i <= 12; i++) { const a = (i / 12) * Math.PI; ell(g, Math.cos(a) * 90, Math.sin(a) * 120 - 20, 19, 19); paint(g, i % 2 ? "#FF9A1F" : "#FFD23B", 6); } }
  else if (name === "spoon") { tube(g, [[0, 30], [26, -62]], 11, "#C9D2DC", 6); ell(g, 33, -86, 20, 27); paint(g, "#E4EAF0", 7); ell(g, 33, -88, 12, 14); paint(g, "#FFF9EC", 0); }
  else if (name === "bowl") { poly(g, [[-62, -22], [62, -22], [40, 36], [-40, 36]]); paint(g, "#C9D2DC", 8); ell(g, 0, -24, 62, 15); paint(g, "#FFF9EC", 8); }
  else if (name === "trowel") { tube(g, [[0, 20], [30, -30]], 18, wood, 6); poly(g, [[22, -36], [40, -46], [108, -96], [66, -30]]); paint(g, "#AEB6C0", 7); }
  else if (name === "phone") { // plain keypad phone, small lit screen
    g.beginPath(); g.roundRect(-27, -66, 54, 108, 12); paint(g, "#2B2F3A", 8); g.beginPath(); g.roundRect(-18, -55, 36, 38, 5); paint(g, "#BFE8F0", 4);
    for (let r = 0; r < 3; r++) for (let k = 0; k < 3; k++) { ell(g, -13 + k * 13, -2 + r * 13, 4.5, 4); g.fillStyle = "#D9DEE5"; g.fill(); } }
  else if (name === "pouch") { // country-liquor pouch: generic Odia label, no brand
    const shape = () => { g.beginPath(); g.moveTo(-44, -66); g.quadraticCurveTo(0, -56, 46, -68); g.quadraticCurveTo(64, 4, 50, 64); g.quadraticCurveTo(2, 80, -46, 66); g.quadraticCurveTo(-60, 6, -44, -66); g.closePath(); };
    g.translate(0, 60);   // the fist holds the top seal, so the lettering hangs below the hand
    // turn = radians about the vertical: the pouch narrows to a sliver edge-on and comes round showing its back (the lettering reads from both sides, as on the 3D pouch)
    const cs = Math.cos(turn), back = cs < 0; g.scale(Math.max(0.1, Math.abs(cs)), 1);
    shape(); g.save(); g.clip(); paintPouch(g, -58, -70, 118, 150, mirrored); g.restore();
    shape(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
    if (!back) line(g, [[-46, -22], [-48, 28]], 5, "#FFFFFF"); else line(g, [[46, -22], [48, 28]], 5, "#FFFFFF"); }
  else if (name === "sickle") { // wooden grip at the hand, curved blade above it
    tube(g, [[0, 46], [0, -26]], 20, wood, 7);
    g.beginPath(); g.moveTo(-7, -28); g.bezierCurveTo(-24, -128, 56, -176, 118, -118); g.bezierCurveTo(60, -136, 8, -112, 9, -28); g.closePath(); paint(g, "#C3CCD6", 7);
    line(g, [[0, -40], [4, -108], [56, -140]], 4, "#8E9AAA"); }
  else if (name === "book") { // open exercise book
    poly(g, [[-30, -52], [60, -34], [150, -58], [152, 40], [60, 62], [-28, 44]]); paint(g, "#2F6FB0", 8);
    poly(g, [[-20, -56], [60, -40], [60, 50], [-18, 34]]); paint(g, "#FBF7EC", 6); poly(g, [[60, -40], [140, -62], [142, 30], [60, 50]]); paint(g, "#F4EFE0", 6);
    for (let i = 0; i < 4; i++) { line(g, [[-8, -34 + i * 18], [48, -23 + i * 18]], 4, "#5A6C9A"); line(g, [[72, -24 + i * 18], [130, -40 + i * 18]], 4, "#5A6C9A"); } }
  else if (name === "fan") { // round palm-leaf hand fan
    tube(g, [[0, 44], [0, -14]], 15, wood, 6); ell(g, 0, -76, 62, 66); paint(g, "#E2C173", 8); ell(g, 0, -76, 44, 47); g.lineWidth = 6; g.strokeStyle = "#B8863A"; g.stroke();
    for (let i = -3; i <= 3; i++) line(g, [[0, -16], [i * 17, -118 + Math.abs(i) * 9]], 4, "#B8863A"); }
  else if (name === "penlight") { tube(g, [[-8, 22], [34, -26]], 20, "#C9D2DC", 6); ell(g, 42, -36, 15, 15); paint(g, "#FFF6B8", 5); g.save(); g.globalAlpha = 0.45; poly(g, [[44, -40], [150, -100], [168, -20]]); g.fillStyle = "#FFF3A8"; g.fill(); g.restore(); }
  else if (name === "cup") { poly(g, [[-26, -40], [30, -40], [24, 34], [-20, 34]]); paint(g, "#D9DEE5", 8); line(g, [[30, -22], [52, -8], [28, 8]], 9); }
  g.restore();
}

// ------------------------------------------------------------------ head
const HEADS = { // outline points as fractions of (w, h), facing right
  oval: [[-0.02, -0.52], [0.34, -0.40], [0.45, -0.08], [0.43, 0.22], [0.26, 0.47], [-0.02, 0.50], [-0.28, 0.34], [-0.44, 0.02], [-0.37, -0.36]],
  round: [[0, -0.50], [0.37, -0.38], [0.50, -0.02], [0.43, 0.34], [0.14, 0.50], [-0.20, 0.48], [-0.45, 0.24], [-0.49, -0.12], [-0.34, -0.40]],
  square: [[-0.02, -0.50], [0.36, -0.46], [0.44, -0.12], [0.45, 0.30], [0.36, 0.49], [-0.06, 0.50], [-0.36, 0.36], [-0.44, -0.06], [-0.38, -0.44]],
  long: [[0.0, -0.52], [0.30, -0.38], [0.34, -0.02], [0.38, 0.32], [0.30, 0.54], [0.06, 0.56], [-0.18, 0.36], [-0.38, 0.02], [-0.32, -0.38]],
  pear: [[0.0, -0.50], [0.28, -0.38], [0.40, -0.04], [0.52, 0.24], [0.38, 0.47], [-0.06, 0.52], [-0.40, 0.40], [-0.42, 0.08], [-0.30, -0.36]],
};
function headPath(g, look, hx, hy) { const { hw: w, hh: h } = look; blob(g, HEADS[look.head].map(([x, y]) => [hx + x * w, hy + y * h]), 1.0); }

function eyeSpots(look, hx, hy, front) {
  const w = look.hw, h = look.hh, r = w * (look.eyeR ?? 0.145);
  const cx = hx + w * (front ? 0 : 0.14), cy = hy - h * 0.05, gap = r * (look.ink ? 1.9 : 0.98);
  return { r, cx, cy, pos: [[cx - gap, cy, r], [cx + gap, cy - 2, r * (front ? 1 : 0.92)]] };
}
function glasses(g, look, hx, pos, r, cy) {
  const R = r * (look.ink ? 1.75 : 1.25);
  for (const [x, y] of pos) { ell(g, x, y, R, R * 1.02); g.lineWidth = look.ink ? 9 : 11; g.strokeStyle = look.glasses; g.stroke(); }
  line(g, [[pos[0][0] - R, cy], [hx - look.hw * 0.30, cy + r * 0.2]], 9, look.glasses);
}
// doodle eyes: a dot under one lid stroke; a white ring only when the eyes go wide
function inkEyes(g, look, f, hx, hy, front) {
  const { r, cy, pos } = eyeSpots(look, hx, hy, front);
  for (const [i, [x, y, rr]] of pos.entries()) {
    const inner = i === 0 ? 1 : -1, lid = Math.min(1, f.wide ? 0 : Math.max(f.lid ?? 0, look.lid ?? 0));
    if (f.blink || lid > 0.92 || (f.wink && i === 1)) {
      const happy = (f.eyeArc ?? (f.mouth === "grin" || f.mouth === "smile" ? "happy" : "soft")) === "happy";
      line(g, [[x - rr, y + 2], [x, y + (happy ? -rr * 0.8 : rr * 0.7)], [x + rr, y + 2]], 10); continue;
    }
    if (f.wide) { ell(g, x, y + 2, rr * 1.2, rr * 1.3); paint(g, "#FFFFFF", 8); }
    const px = x + clamp((f.lookX ?? (front ? 0 : 0.35)) + (f.gx ?? 0), -1.15, 1.15) * rr * 0.4;
    const py = y + clamp((f.lookY ?? 0) + (f.gy ?? 0), -1.1, 1.1) * rr * 0.35 + 4;
    const top = y - rr * 0.95 + lid * rr * 1.3, d = (f.slant ?? 0) * inner * rr * 0.5, ps = Math.min(1.3, f.pupil ?? 1);
    g.save(); g.beginPath(); g.rect(x - rr * 2, top - rr * 0.1, rr * 4, rr * 4); g.clip(); ell(g, px, py, rr * 0.5 * ps, rr * 0.62 * ps); g.fillStyle = INK; g.fill();
    if (f.shine) { ell(g, px - rr * 0.16, py - rr * 0.2, rr * 0.17, rr * 0.19); g.fillStyle = "#FFFFFF"; g.fill(); }
    g.restore();
    line(g, [[x - rr * 1.05, top + rr * 0.3 - d], [x, top - rr * 0.28], [x + rr * 1.05, top + rr * 0.3 + d]], 9);
    if (f.squint) line(g, [[x - rr * 0.8, y + rr * 1.25], [x, y + rr * (1.25 - 0.5 * f.squint)], [x + rr * 0.8, y + rr * 1.25]], 7);
    if (look.lash) line(g, [[x - inner * rr * 1.0, top + rr * 0.25], [x - inner * rr * 1.6, top - rr * 0.15]], 8);
  }
  if (look.glasses) glasses(g, look, hx, pos, r, cy);
}
function eyes(g, look, f, hx, hy, front) {
  if (look.ink) return inkEyes(g, look, f, hx, hy, front);
  const { r, cy, pos } = eyeSpots(look, hx, hy, front), skin = look.skin, wide = f.wide ? 1.1 : 1;
  for (const [i, [x, y, base]] of pos.entries()) {
    const rr = base * wide, inner = i === 0 ? 1 : -1; // +1: the inner corner is on the right
    const lid = Math.min(1, f.wide ? (f.lid ?? 0) : Math.max(f.lid ?? 0, look.lid ?? 0));
    const closed = f.blink || lid > 0.92 || (f.wink && i === 1);
    if (closed) {
      const arc = f.eyeArc ?? (f.mouth === "grin" || f.mouth === "smile" ? "happy" : "soft");
      if (arc === "squeeze") line(g, [[x - rr * 0.8 * inner, y - rr * 0.45], [x + rr * 0.55 * inner, y + 4], [x - rr * 0.8 * inner, y + rr * 0.5]], 10);
      else line(g, [[x - rr, y + 2], [x, y + (arc === "happy" ? -rr * 0.7 : rr * 0.6)], [x + rr, y + 2]], 10);
      continue;
    }
    ell(g, x, y, rr, rr * 1.08); paint(g, "#EDEAE0", 8);
    let lx = f.lookX ?? (front ? 0 : 0.35), ly = f.lookY ?? 0;
    if (f.cross) { lx = i === 0 ? -0.75 : 0.75; ly = i === 0 ? -0.55 : 0.6; }
    const ps = f.pupil ?? 1;
    const px = x + clamp(lx + (f.gx ?? 0), -1.15, 1.15) * rr * 0.55, py = y + clamp(ly + (f.gy ?? 0), -1.1, 1.1) * rr * 0.55 + 3;
    const dot = look.ink ? 1.9 : 1;
    ell(g, px, py, rr * 0.23 * dot * ps, rr * 0.27 * dot * ps); g.fillStyle = INK; g.fill();
    if (f.shine) { g.fillStyle = "#FFFFFF"; ell(g, px - rr * 0.09, py - rr * 0.11, rr * 0.1, rr * 0.11); g.fill(); ell(g, px + rr * 0.1, py + rr * 0.12, rr * 0.05, rr * 0.05); g.fill(); }
    const slant = f.slant ?? 0, lidFill = shade(skin, -0.05);
    if (lid > 0.05 || slant) { // upper eyelid in skin colour, tilted by the emotion
      g.save(); ell(g, x, y, rr - 2, rr * 1.08 - 2); g.clip();
      const edge = y - rr * 1.1 + Math.max(lid, Math.abs(slant) * 0.2) * rr * 2.0, d = slant * inner * rr * 0.42;
      poly(g, [[x - rr * 2, y - rr * 2], [x + rr * 2, y - rr * 2], [x + rr * 2, edge + d * 2], [x - rr * 2, edge - d * 2]]); g.fillStyle = lidFill; g.fill();
      line(g, [[x - rr * 1.2, edge - d * 1.2], [x + rr * 1.2, edge + d * 1.2]], 9); g.restore();
    }
    if (f.squint) { // lower lid pushed up by the cheek
      g.save(); ell(g, x, y, rr - 2, rr * 1.08 - 2); g.clip();
      const edge = y + rr * 1.1 - f.squint * rr * 1.15;
      g.beginPath(); g.moveTo(x - rr * 1.2, edge + rr * 0.3); g.quadraticCurveTo(x, edge - rr * 0.35, x + rr * 1.2, edge + rr * 0.3); g.lineTo(x + rr * 1.2, y + rr * 2); g.lineTo(x - rr * 1.2, y + rr * 2); g.closePath();
      g.fillStyle = lidFill; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke(); g.restore();
    }
    if (f.tear) { g.save(); ell(g, x, y, rr - 3, rr * 1.08 - 3); g.clip(); ell(g, x, y + rr * 0.98, rr * 0.85, rr * 0.3); g.fillStyle = "rgba(120,200,255,0.85)"; g.fill(); g.restore(); }
    if (look.lash) { line(g, [[x - rr * 0.8, y - rr * 0.8], [x - rr * 1.25, y - rr * 1.15]], 7); line(g, [[x - rr * 0.3, y - rr * 1.05], [x - rr * 0.5, y - rr * 1.45]], 7); }
  }
  if (look.glasses) glasses(g, look, hx, pos, r, cy);
}
// brows are painted after hair and hat so a crown or head cloth never hides the expression
// angry (+) inner ends down, worried (-) inner ends up; asym (+) lifts the far brow and drops the near one
function brows(g, look, f, hx, hy, front) {
  const { r: eyeR_, cy, pos } = eyeSpots(look, hx, hy, front), r = look.ink ? eyeR_ * 1.5 : eyeR_;
  const a = f.brow ?? 0, asym = f.asym ?? 0, up = (f.raise ?? 0) * r * 0.42 + (f.wide ? r * 0.12 : 0);
  const bc = look.browC ?? INK, bw = look.browW ?? (look.ink ? 18 : 15), [l, rg] = pos, by = cy - r * 1.5 - up;
  const yl = by + asym * r * 0.22, yr = by - asym * r * 0.42 - 3;
  line(g, [[l[0] - r * 0.75, yl - a * r * 0.32], [l[0], yl - r * 0.24], [l[0] + r * 0.72, yl + a * r * 0.52]], bw, bc);
  line(g, [[rg[0] - r * 0.62, yr + a * r * 0.52], [rg[0], yr - r * 0.26], [rg[0] + r * 0.75, yr - a * r * 0.32]], bw, bc);
  if (Math.abs(a) >= 1) for (const d of [-1, 1]) line(g, [[(l[0] + rg[0]) / 2 + d * 7, by + (a > 0 ? 4 : -r * 0.5)], [(l[0] + rg[0]) / 2 + d * 11, by + (a > 0 ? 24 : -r * 0.22)]], 6);
}
// white cloth tied over the eyes
function blindfold(g, look, hx, hy, front, printed = false) {
  const { r, cy } = eyeSpots(look, hx, hy, front), w = look.hw, h = look.hh;
  const cloth = printed ? look.hatC ?? "#F4DE96" : "#FBF8EF", fold = printed ? "#D9B95C" : "#CFC8B6", mark = look.printC ?? "#A8321F";
  const band = () => { g.beginPath(); g.moveTo(hx - w * 0.54, cy - r * 0.9); g.quadraticCurveTo(hx + w * 0.05, cy - r * 1.55, hx + w * 0.54, cy - r * 1.05); g.lineTo(hx + w * 0.54, cy + r * 1.05); g.quadraticCurveTo(hx + w * 0.05, cy + r * 1.4, hx - w * 0.54, cy + r * 0.75); g.closePath(); };
  g.save(); headPath(g, look, hx, hy); g.clip(); band(); g.fillStyle = cloth; g.fill();
  line(g, [[hx - w * 0.5, cy - r * 0.2], [hx, cy - r * 0.55], [hx + w * 0.5, cy - r * 0.3]], 6, fold);
  line(g, [[hx - w * 0.5, cy + r * 0.4], [hx, cy + r * 0.7], [hx + w * 0.5, cy + r * 0.35]], 6, fold);
  if (printed) for (let i = 0; i < 6; i++) { const x = hx + w * (-0.30 + i * 0.14), y = cy + (i % 2 ? 8 : -6); line(g, [[x - 11, y - 14], [x - 7, y + 8], [x + 2, y + 12], [x + 11, y + 8], [x + 14, y - 14]], 6, mark); }
  band(); g.lineWidth = 10; g.strokeStyle = INK; g.stroke(); g.restore();
  headPath(g, look, hx, hy); g.lineWidth = OL; g.strokeStyle = INK; g.stroke();
  const kx = hx - w * 0.47, ky = cy - r * 0.1;
  blob(g, [[kx - 4, ky], [kx - w * 0.14, ky + h * 0.12], [kx - w * 0.20, ky + h * 0.36], [kx - w * 0.07, ky + h * 0.34], [kx - w * 0.03, ky + h * 0.14]]); paint(g, shade(cloth, -0.05), 8);
  blob(g, [[kx, ky], [kx - w * 0.22, ky + h * 0.06], [kx - w * 0.30, ky + h * 0.22], [kx - w * 0.19, ky + h * 0.24], [kx - w * 0.10, ky + h * 0.12]]); paint(g, cloth, 8);
  ell(g, kx - 4, ky, 30, 26); paint(g, cloth, 8);
}
function tear(g, look, f, hx, hy, front, t) {
  const { r, pos } = eyeSpots(look, hx, hy, front);
  const drop = (x, y, s) => { g.beginPath(); g.moveTo(x, y - 26 * s); g.bezierCurveTo(x + 4 * s, y - 10 * s, x + 17 * s, y - 2, x + 15 * s, y + 9 * s); g.bezierCurveTo(x + 12 * s, y + 24 * s, x - 12 * s, y + 24 * s, x - 15 * s, y + 9 * s); g.bezierCurveTo(x - 17 * s, y - 2, x - 4 * s, y - 10 * s, x, y - 26 * s); g.closePath(); paint(g, "#8FD3FF", 6); ell(g, x - 5 * s, y + 6 * s, 3.5 * s, 6 * s); g.fillStyle = "#FFFFFF"; g.fill(); };
  const k = ((t * 0.55) % 1 + 1) % 1, [x, y] = pos[0];
  line(g, [[x - r * 0.35, y + r * (f.below ? 1.45 : 1.1)], [x - r * 0.55, y + r * 1.8], [x - r * 0.45, y + r * 2.3]], 11, "rgba(143,211,255,0.9)");
  drop(x - r * 0.48, y + r * ((f.below ? 1.9 : 1.55) + k * (f.below ? 0.8 : 1.15)), 1.05);
}
function nose(g, look, hx, hy, front) {
  const w = look.hw, h = look.hh, x = hx + w * (front ? 0 : 0.30), y = hy + h * 0.09, s = look.noseS ?? 1, c = look.skin;
  if (front) { line(g, [[x - 20 * s, y + 16 * s], [x, y + 34 * s], [x + 22 * s, y + 12 * s]], 9); return; }
  if (look.ink) { // doodle nose: a long line down the bridge and a small hook, no fill
    const long = look.nose === "button" ? 0.62 : look.nose === "point" || look.nose === "hook" ? 1.18 : 1;
    g.beginPath(); g.moveTo(x - 6, y - 52 * s * long); g.quadraticCurveTo(x + 16 * s, y - 6, x + 40 * s * long, y + 18 * s); g.quadraticCurveTo(x + 34 * s * long, y + 38 * s, x + 4, y + 31 * s);
    g.lineWidth = 10; g.strokeStyle = INK; g.lineCap = "round"; g.stroke(); return;
  }
  const pts = {
    point: [[x - 8, y - 28 * s], [x + 40 * s, y - 2], [x + 92 * s, y + 22 * s], [x + 40 * s, y + 34 * s], [x - 2, y + 28 * s]],
    bulb: [[x - 10, y - 30 * s], [x + 26 * s, y - 14], [x + 58 * s, y + 8], [x + 50 * s, y + 38 * s], [x + 6, y + 36 * s]],
    button: [[x - 4, y - 8], [x + 22 * s, y - 4], [x + 34 * s, y + 14], [x + 20 * s, y + 28 * s], [x - 2, y + 22 * s]],
    hook: [[x - 6, y - 34 * s], [x + 40 * s, y - 12], [x + 62 * s, y + 26 * s], [x + 40 * s, y + 44 * s], [x + 6, y + 30 * s]],
  }[look.nose ?? "bulb"];
  g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
  g.quadraticCurveTo(pts[1][0], pts[1][1], pts[2][0], pts[2][1]); g.quadraticCurveTo(pts[3][0], pts[3][1], pts[4][0], pts[4][1]);
  g.fillStyle = c; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.lineCap = "round"; g.stroke();
}
// mouth shapes: rest expressions plus lip-sync visemes A E I O U M F. f.curve (-1..1) keeps the mood in the mouth corners while talking.
function mouthSpot(look, hx, hy, front) {
  const w = look.hw, h = look.hh, walrus = look.mous === "walrus";
  const drop = walrus ? 0.09 : look.mous ? 0.075 : 0; // sit below the moustache
  return { x: hx + w * (front ? 0 : 0.17), y: hy + h * (0.29 + drop), s: (look.mouthS ?? 1) * (look.mous ? 0.84 : look.beard ? 0.92 : 1) * w / 300 };
}
function mouth(g, look, f, hx, hy, front) {
  const { x, y, s } = mouthSpot(look, hx, hy, front);
  const dark = "#5B1420", tongue = "#E2646C", teeth = "#FFFDF6";
  const ink = (path, w = 9) => { path(); g.lineWidth = w; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke(); };
  const cv = (f.curve ?? 0) * 11 * s;
  const open = (wid, top, bot, upperTeeth = true, tng = true, c = 0) => {
    const path = () => { g.beginPath(); g.moveTo(x - wid, y - c); g.bezierCurveTo(x - wid * 0.5, y - top, x + wid * 0.5, y - top, x + wid, y - 3 - c); g.bezierCurveTo(x + wid * 0.7, y + bot * 1.25, x - wid * 0.6, y + bot * 1.3, x - wid, y - c); g.closePath(); };
    path(); g.fillStyle = dark; g.fill(); g.save(); path(); g.clip();
    if (upperTeeth) { g.fillStyle = teeth; g.fillRect(x - wid, y - top - 18, wid * 2, top * 0.75 + Math.min(18, bot * 0.35) + 18); }
    if (tng && bot > 24) { ell(g, x + 4, y + bot * 0.95, wid * 0.62, bot * 0.42); g.fillStyle = tongue; g.fill(); }
    g.restore(); ink(path);
  };
  const v = f.vis, o = f.open ?? 0;
  if (v) {
    const k = clamp(0.35 + o * 0.85, 0.3, 1.15);
    if (v === "A") return open(44 * s, 8 * s, 62 * s * k, true, true, cv);
    if (v === "E") return open(54 * s, 6 * s, 36 * s * k, true, true, cv);
    if (v === "I") return open(56 * s, 4 * s, 22 * s * k, true, false, cv);
    if (v === "O") { const ry = 38 * s * k; ell(g, x + 6, y + ry * 0.45, 27 * s, ry); paint(g, dark, 9); if (ry > 26) { ell(g, x + 6, y + ry * 1.05, 18 * s, ry * 0.3); g.fillStyle = tongue; g.fill(); } return; }
    if (v === "U") { ell(g, x + 14, y + 8, 18 * s, 17 * s * k + 4); paint(g, dark, 12); return; }
    if (v === "F") { open(40 * s, 6 * s, 14 * s, true, false, cv); line(g, [[x - 28 * s, y + 18 * s - cv * 0.5], [x, y + 26 * s], [x + 30 * s, y + 15 * s - cv * 0.5]], 8); return; }
    line(g, [[x - 36 * s, y + 6 - cv], [x, y + 9 + cv * 0.5], [x + 36 * s, y + 4 - cv]], 10); return; // M
  }
  const m = f.mouth ?? "smile";
  if (m === "grin") { const path = () => { g.beginPath(); g.moveTo(x - 62 * s, y - 6); g.quadraticCurveTo(x, y + 4, x + 62 * s, y - 14); g.quadraticCurveTo(x + 30 * s, y + 52 * s, x - 12 * s, y + 46 * s); g.quadraticCurveTo(x - 52 * s, y + 32 * s, x - 62 * s, y - 6); g.closePath(); }; path(); g.fillStyle = teeth; g.fill(); ink(path); line(g, [[x - 46 * s, y + 20], [x + 8, y + 23], [x + 44 * s, y + 8]], 5); return; }
  if (m === "laugh") return open(60 * s, 4 * s, 68 * s);
  if (m === "o") { ell(g, x + 8, y + 12, 22 * s, 30 * s); paint(g, dark, 9); return; }
  if (m === "shout") return open(52 * s, 22 * s, 70 * s);
  if (m === "roar") { open(56 * s, 28 * s, 66 * s); g.save(); poly(g, [[x - 30 * s, y + 44 * s], [x + 32 * s, y + 42 * s], [x + 20 * s, y + 66 * s], [x - 18 * s, y + 68 * s]]); g.fillStyle = teeth; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(); g.restore(); return; }
  if (m === "gasp") { ell(g, x + 8, y + 18 * s, 30 * s, 44 * s); paint(g, dark, 10); ell(g, x + 8, y + 46 * s, 18 * s, 12 * s); g.fillStyle = tongue; g.fill(); return; }
  if (m === "awe") { const path = () => { g.beginPath(); g.moveTo(x - 24 * s, y); g.quadraticCurveTo(x + 6, y - 10, x + 34 * s, y - 4); g.quadraticCurveTo(x + 30 * s, y + 38 * s, x + 6, y + 40 * s); g.quadraticCurveTo(x - 20 * s, y + 36 * s, x - 24 * s, y); g.closePath(); }; path(); g.fillStyle = dark; g.fill(); ink(path); return; }
  if (m === "retch") { // heaving: mouth wide open, tongue out, a yellow-green string of bile hanging from the lip
    open(50 * s, 22 * s, 76 * s, false, true);
    const bx = x + 8 * s; tube(g, [[bx, y + 76 * s], [bx + 7 * s, y + 112 * s], [bx + 3 * s, y + 142 * s]], 16 * s, "#B9C531", 6);
    ell(g, bx + 3 * s, y + 152 * s, 14 * s, 18 * s); paint(g, "#B9C531", 6); return;
  }
  if (m === "grit" || m === "grimace") {
    const fear = m === "grimace", H = fear ? 40 : 30;
    const path = () => { g.beginPath(); g.moveTo(x - 52 * s, y + 16 * s); g.quadraticCurveTo(x - 40 * s, y - 8 * s, x, y - 8 * s); g.quadraticCurveTo(x + 42 * s, y - 10 * s, x + 54 * s, y + 14 * s); g.quadraticCurveTo(x + 52 * s, y + H * s, x + 34 * s, y + (H - 4) * s); g.quadraticCurveTo(x, y + (H - 16) * s, x - 34 * s, y + H * s); g.quadraticCurveTo(x - 54 * s, y + H * s, x - 52 * s, y + 16 * s); g.closePath(); };
    path(); g.fillStyle = teeth; g.fill(); g.save(); path(); g.clip();
    if (fear) { g.beginPath(); g.moveTo(x - 56 * s, y + 16 * s); for (let i = 0; i <= 6; i++) g.lineTo(x - 52 * s + i * 18 * s, y + (i % 2 ? 9 : 20) * s); g.lineTo(x + 56 * s, y + 15 * s); g.lineWidth = 8; g.strokeStyle = dark; g.stroke(); }
    else { line(g, [[x - 56 * s, y + 15 * s], [x, y + 7 * s], [x + 56 * s, y + 14 * s]], 6); for (const dx of [-22, 6, 30]) line(g, [[x + dx * s, y - 12 * s], [x + dx * s, y + 28 * s]], 4); }
    g.restore(); ink(path); return;
  }
  if (m === "mad") { // wide open silly grin, a missing tooth, tongue hanging out
    const path = () => { g.beginPath(); g.moveTo(x - 68 * s, y - 18 * s); g.quadraticCurveTo(x, y + 2, x + 70 * s, y - 28 * s); g.quadraticCurveTo(x + 52 * s, y + 66 * s, x, y + 66 * s); g.quadraticCurveTo(x - 52 * s, y + 52 * s, x - 68 * s, y - 18 * s); g.closePath(); };
    path(); g.fillStyle = dark; g.fill(); g.save(); path(); g.clip(); g.fillStyle = teeth; g.fillRect(x - 72 * s, y - 34 * s, 144 * s, 48 * s); g.fillStyle = dark; g.fillRect(x - 6 * s, y - 20 * s, 20 * s, 36 * s); g.restore(); ink(path);
    blob(g, [[x + 2 * s, y + 40 * s], [x + 44 * s, y + 34 * s], [x + 52 * s, y + 74 * s], [x + 30 * s, y + 92 * s], [x + 8 * s, y + 76 * s]]); paint(g, tongue, 8); line(g, [[x + 25 * s, y + 46 * s], [x + 30 * s, y + 74 * s]], 5); return;
  }
  if (m === "cry") { const path = () => { g.beginPath(); g.moveTo(x - 46 * s, y + 38 * s); g.bezierCurveTo(x - 36 * s, y - 14 * s, x + 36 * s, y - 16 * s, x + 48 * s, y + 34 * s); g.quadraticCurveTo(x + 24 * s, y + 22 * s, x, y + 28 * s); g.quadraticCurveTo(x - 24 * s, y + 22 * s, x - 46 * s, y + 38 * s); g.closePath(); }; path(); g.fillStyle = dark; g.fill(); g.save(); path(); g.clip(); g.fillStyle = teeth; g.fillRect(x - 40 * s, y - 20 * s, 80 * s, 24 * s); g.restore(); ink(path); return; }
  if (m === "plead") { const path = () => { g.beginPath(); g.moveTo(x - 27 * s, y + 24 * s); g.bezierCurveTo(x - 18 * s, y - 6 * s, x + 24 * s, y - 6 * s, x + 31 * s, y + 22 * s); g.quadraticCurveTo(x + 2, y + 36 * s, x - 27 * s, y + 24 * s); g.closePath(); }; path(); g.fillStyle = dark; g.fill(); ink(path); return; }
  if (m === "sigh") { const path = () => { g.beginPath(); g.moveTo(x - 40 * s, y - 4); g.quadraticCurveTo(x, y + 8, x + 44 * s, y - 8); g.quadraticCurveTo(x + 28 * s, y + 32 * s, x, y + 32 * s); g.quadraticCurveTo(x - 30 * s, y + 28 * s, x - 40 * s, y - 4); g.closePath(); }; path(); g.fillStyle = dark; g.fill(); ink(path); return; }
  if (m === "wobble") { g.beginPath(); g.moveTo(x - 44 * s, y + 16); g.bezierCurveTo(x - 30 * s, y - 14, x - 16 * s, y - 6, x - 6 * s, y + 8); g.bezierCurveTo(x + 6 * s, y + 24, x + 18 * s, y + 16, x + 24 * s, y + 4); g.bezierCurveTo(x + 32 * s, y - 10, x + 42 * s, y + 4, x + 46 * s, y + 18); g.lineWidth = 10; g.strokeStyle = INK; g.lineCap = "round"; g.stroke(); return; }
  if (m === "press") { line(g, [[x - 44 * s, y + 17], [x - 34 * s, y + 6], [x - 20 * s, y + 6]], 10); line(g, [[x - 24 * s, y + 6], [x + 28 * s, y + 4]], 14); line(g, [[x + 26 * s, y + 4], [x + 40 * s, y + 3], [x + 48 * s, y + 15]], 10); return; }
  if (m === "ooh") { ell(g, x + 18 * s, y + 12 * s, 16 * s, 19 * s, 0.2); paint(g, dark, 9); return; }
  if (m === "set") { line(g, [[x - 46 * s, y + 20], [x - 2, y - 2], [x + 46 * s, y + 8]], 12); line(g, [[x - 16 * s, y + 30 * s], [x + 4, y + 25 * s], [x + 22 * s, y + 29 * s]], 7); return; }
  if (m === "sneer") { poly(g, [[x + 2 * s, y + 6], [x + 52 * s, y - 24 * s], [x + 46 * s, y + 8 * s], [x + 20 * s, y + 16 * s]]); paint(g, teeth, 8); line(g, [[x - 42 * s, y + 18], [x - 8 * s, y + 8], [x + 4 * s, y + 8]], 10); line(g, [[x + 52 * s, y - 34 * s], [x + 68 * s, y - 20 * s]], 6); return; }
  if (m === "side") { line(g, [[x - 54 * s, y - 6], [x - 30 * s, y + 10], [x + 6 * s, y + 10]], 11); line(g, [[x - 66 * s, y - 14], [x - 52 * s, y + 8]], 6); return; }
  if (m === "purse") { ell(g, x + 26 * s, y + 6, 17 * s, 12 * s, -0.25); paint(g, shade(look.skin, -0.22), 9); line(g, [[x + 14 * s, y + 7], [x + 38 * s, y + 3]], 5); return; }
  if (m === "frown") return line(g, [[x - 42 * s, y + 22], [x, y - 14], [x + 42 * s, y + 20]], 10);
  if (m === "flat") return line(g, [[x - 36 * s, y + 6], [x + 36 * s, y + 2]], 10);
  if (m === "smirk") { line(g, [[x - 40 * s, y + 10], [x + 8, y + 18], [x + 46 * s, y - 14]], 10); return line(g, [[x + 40 * s, y - 24], [x + 56 * s, y - 6]], 7); }
  line(g, [[x - 46 * s, y - 4], [x, y + 30 * s], [x + 48 * s, y - 10]], 10);
}
function facialHair(g, look, hx, hy, front) {
  const w = look.hw, h = look.hh, x = hx + w * (front ? 0 : 0.19), y = hy + h * 0.235, c = look.hairC, s = w / 300;
  if (look.beard === "trim") { // neat jaw beard that leaves the mouth clear
    const bc = look.beardC ?? c, m = mouthSpot(look, hx, hy, front);
    const path = () => blob(g, [[hx - w * 0.32, hy + h * 0.10], [hx - w * 0.16, hy + h * 0.28], [m.x - 62 * s, m.y - 2], [m.x - 52 * s, m.y + 40 * s], [m.x, m.y + 56 * s], [m.x + 54 * s, m.y + 36 * s], [m.x + 66 * s, m.y - 4], [hx + w * 0.45, hy + h * 0.20], [hx + w * 0.41, hy + h * 0.42], [hx + w * 0.18, hy + h * 0.575], [hx - w * 0.12, hy + h * 0.55], [hx - w * 0.31, hy + h * 0.36]], 0.75);
    path(); paint(g, bc, 8);
  } else if (look.beard === "full" || look.beard === "long") {
    const L = look.beard === "long" ? 0.34 : 0.14;
    blob(g, [[hx - w * 0.30, hy + h * 0.18], [x - 50 * s, y + 62 * s], [x, y + 74 * s], [x + 58 * s, y + 50 * s], [hx + w * 0.45, hy + h * 0.24], [hx + w * 0.37, hy + h * 0.48], [x - 6, hy + h * (0.52 + L)], [hx - w * 0.18, hy + h * 0.44]]);
    paint(g, look.beardC ?? c, 9);
  } else if (look.beard === "goatee") { blob(g, [[x - 30 * s, y + 66 * s], [x + 34 * s, y + 62 * s], [x + 8, y + 120 * s]]); paint(g, look.beardC ?? c, 8); }
  else if (look.beard === "stubble") { g.save(); headPath(g, look, hx, hy); g.clip(); g.fillStyle = "rgba(60,30,20,0.45)"; for (let i = 0; i < 46; i++) { const a = (i * 2.399) % TAU, r = Math.sqrt((i + 0.5) / 46); ell(g, x + Math.cos(a) * r * 74 * s, y + 66 * s + Math.sin(a) * r * 40 * s, 3.2, 3.2); g.fill(); } g.restore(); }
  const m = look.mous; if (!m) return;
  const mc = look.mousC ?? c, my = y + 6 * s;
  if (m === "trimmed") { blob(g, [[x - 64 * s, my + 24 * s], [x - 34 * s, my - 4], [x, my - 10], [x + 36 * s, my - 6], [x + 70 * s, my + 20 * s], [x + 32 * s, my + 10 * s], [x, my + 8 * s], [x - 30 * s, my + 12 * s]], 0.8); paint(g, mc, 7); return; }
  if (m === "curl") { for (const d of [-1, 1]) { g.beginPath(); g.moveTo(x, my - 8); g.bezierCurveTo(x + d * 36 * s, my - 22, x + d * 66 * s, my + 24, x + d * 92 * s, my - 28 * s); g.bezierCurveTo(x + d * 88 * s, my + 22 * s, x + d * 40 * s, my + 30 * s, x, my + 12); g.closePath(); paint(g, mc, 7); } }
  else if (m === "walrus") { blob(g, [[x - 74 * s, my + 38 * s], [x - 40 * s, my - 8], [x, my - 12], [x + 44 * s, my - 10], [x + 80 * s, my + 34 * s], [x + 34 * s, my + 20 * s], [x, my + 14 * s], [x - 32 * s, my + 24 * s]]); paint(g, mc, 8); }
  else if (m === "thin") line(g, [[x - 48 * s, my + 10], [x, my - 10], [x + 52 * s, my + 6]], 12, mc);
  else if (m === "droop") for (const d of [-1, 1]) tube(g, [[x, my - 4], [x + d * 58 * s, my], [x + d * 76 * s, my + 74 * s]], 14, mc, 6);
}
function ear(g, look, x, y) {
  ell(g, x, y, look.hw * 0.105, look.hh * 0.11); paint(g, look.skin, 9);
  line(g, [[x + 12, y - 18], [x - 14, y - 6], [x + 4, y + 16]], 6);
  if (look.earring === "ring") { ell(g, x - 2, y + look.hh * 0.14, 17, 20); g.lineWidth = 13; g.strokeStyle = INK; g.stroke(); g.lineWidth = 6; g.strokeStyle = "#F2BE2E"; g.stroke(); }
  else if (look.earring === "jhumka") { const yy = y + look.hh * 0.13; blob(g, [[x, yy - 8], [x + 22, yy + 24], [x - 22, yy + 24]]); paint(g, "#F2BE2E", 7); ell(g, x, yy + 36, 7, 7); paint(g, "#E4264F", 5); }
  else if (look.earring === "stud") { ell(g, x, y + look.hh * 0.09, 9, 9); paint(g, "#F2BE2E", 5); }
}
// hair behind the head (long styles)
function hairBack(g, look, hx, hy) {
  const w = look.hw, h = look.hh, c = look.hairC, P = (a) => a.map(([x, y]) => [hx + x * w, hy + y * h]);
  if (look.hair === "wavy") { blob(g, P([[0, -0.52], [0.30, -0.38], [0.0, 0.0], [-0.12, 0.62], [-0.34, 0.74], [-0.50, 0.56], [-0.66, 0.62], [-0.56, 0.30], [-0.62, 0.0], [-0.50, -0.36]])); paint(g, c, 9); }
  if (look.hair === "long") { blob(g, P([[0, -0.54], [0.34, -0.36], [0.20, 0.3], [-0.05, 0.95], [-0.40, 1.1], [-0.60, 0.8], [-0.58, 0.1], [-0.50, -0.34]])); paint(g, c, 9); }
  if (look.hair === "braid") { for (let i = 0; i < 7; i++) { ell(g, hx - w * (0.42 + 0.02 * Math.sin(i)), hy + h * (0.18 + i * 0.15), w * (0.13 - i * 0.008), h * 0.095, i % 2 ? 0.5 : -0.5); paint(g, c, 8); } ell(g, hx - w * 0.41, hy + h * 1.2, w * 0.06, h * 0.05); paint(g, "#E4264F", 6); }
  if (look.hair === "bun") { ell(g, hx - w * 0.52, hy - h * 0.02, w * 0.22, h * 0.20); paint(g, c, 9); if (!look.plain) for (let i = 0; i < 9; i++) { const a = -1.9 + i * 0.42 + Math.PI; ell(g, hx - w * 0.52 + Math.cos(a) * w * 0.23, hy - h * 0.02 + Math.sin(a) * h * 0.21, 17, 17); paint(g, "#FFFDF2", 5); } }
  if (look.hair === "pigtails") { for (const [dx, s] of [[-0.50, 1], [0.46, 0.85]]) { blob(g, P([[dx, -0.28], [dx + 0.16, -0.12], [dx + 0.12, 0.2], [dx, 0.34], [dx - 0.17, 0.12], [dx - 0.14, -0.16]])); paint(g, c, 9); ell(g, hx + w * (dx + (dx < 0 ? 0.12 : -0.08)), hy - h * 0.27, 22 * s, 18 * s); if (look.ink === "head") inColour(g, () => paint(g, "#E4264F", 7)); else paint(g, "#E4264F", 7); } }
  if (look.hair === "shikha") { // tied tuft at the back of a part-shaved head
    blob(g, P([[-0.30, -0.42], [-0.46, -0.54], [-0.62, -0.46], [-0.62, -0.28], [-0.68, -0.12], [-0.52, -0.18], [-0.50, -0.30], [-0.40, -0.28]])); paint(g, c, 9);
    ell(g, hx - w * 0.42, hy - h * 0.38, w * 0.045, h * 0.06, 0.9); paint(g, "#F2A31F", 6);
  }
  if (look.hair === "wild") {
    blob(g, P([[0, -0.54], [0.30, -0.40], [0.0, 0.0], [-0.08, 0.52], [-0.20, 0.40], [-0.30, 0.78], [-0.42, 0.48], [-0.66, 0.70], [-0.58, 0.34], [-0.84, 0.36], [-0.62, 0.08], [-0.82, -0.10], [-0.60, -0.18], [-0.74, -0.46], [-0.46, -0.42], [-0.42, -0.66], [-0.20, -0.50]]), 0.45); paint(g, c, 9);
  }
  if (look.hair === "curly") { for (let i = 0; i < 12; i++) { const a = 2.0 + (i / 11) * 3.9; ell(g, hx + Math.cos(a) * w * 0.46, hy + Math.sin(a) * h * 0.46, w * 0.17, h * 0.15); paint(g, c, 8); } }
}
function hairFront(g, look, hx, hy, front) {
  const w = look.hw, h = look.hh, c = look.hairC, P = (a) => a.map(([x, y]) => [hx + x * w, hy + y * h]), hl = look.ink ? (monoColor(c).includes(BLACK) ? "#FFFFFF" : INK) : shade(c, 0.22);
  const t = look.hair;
  if (["wavy", "long", "braid", "bun", "pigtails", "short", "side", "curly", "part"].includes(t)) {
    const caps = {
      wavy: [[-0.46, -0.02], [-0.44, -0.38], [-0.10, -0.60], [0.24, -0.54], [0.42, -0.28], [0.22, -0.34], [0.02, -0.26], [-0.18, -0.30], [-0.28, -0.12]],
      long: [[-0.46, 0.02], [-0.46, -0.38], [-0.08, -0.60], [0.28, -0.50], [0.44, -0.20], [0.16, -0.38], [-0.14, -0.36], [-0.30, -0.14]],
      braid: [[-0.46, 0.02], [-0.45, -0.38], [-0.08, -0.60], [0.30, -0.50], [0.43, -0.20], [0.18, -0.36], [-0.02, -0.40], [-0.28, -0.16]],
      bun: [[-0.46, 0.04], [-0.45, -0.38], [-0.08, -0.59], [0.30, -0.48], [0.42, -0.20], [0.10, -0.40], [-0.16, -0.34], [-0.30, -0.10]],
      pigtails: [[-0.45, -0.06], [-0.40, -0.42], [-0.02, -0.60], [0.34, -0.46], [0.44, -0.14], [0.24, -0.28], [0.14, -0.38], [-0.02, -0.26], [-0.14, -0.38], [-0.30, -0.18]],
      short: [[-0.45, 0.02], [-0.42, -0.40], [-0.06, -0.57], [0.28, -0.50], [0.40, -0.30], [0.14, -0.38], [-0.20, -0.34], [-0.30, -0.06]],
      side: [[-0.45, 0.0], [-0.44, -0.40], [-0.12, -0.60], [0.34, -0.62], [0.48, -0.40], [0.34, -0.30], [0.04, -0.40], [-0.24, -0.30], [-0.30, -0.04]],
      part: [[-0.45, 0.04], [-0.44, -0.40], [-0.08, -0.59], [0.06, -0.46], [0.22, -0.56], [0.42, -0.30], [0.30, -0.32], [0.04, -0.34], [-0.28, -0.20]],
      curly: [[-0.42, -0.20], [-0.30, -0.52], [0.04, -0.62], [0.36, -0.44], [0.40, -0.24], [0.10, -0.36], [-0.20, -0.30]],
    };
    const pts = P(caps[t]); blob(g, pts, 0.8); paint(g, c, 9);
    line(g, P([[-0.30, -0.36], [-0.12, -0.50], [0.14, -0.50]]), 7, hl);
  } else if (t === "bald") {
    for (const [dx, dy] of [[-0.40, -0.12], [-0.42, 0.02], [-0.36, -0.26]]) { ell(g, hx + dx * w, hy + dy * h, w * 0.09, h * 0.08); paint(g, c, 7); }
    line(g, P([[-0.12, -0.44], [0.04, -0.47], [0.18, -0.43]]), 6, shade(look.skin, 0.35));
  } else if (t === "topknot") {
    blob(g, P([[-0.42, -0.22], [-0.30, -0.50], [0.06, -0.56], [0.34, -0.40], [0.12, -0.46], [-0.20, -0.40]])); paint(g, c, 8);
    ell(g, hx - w * 0.14, hy - h * 0.62, w * 0.15, h * 0.12); paint(g, c, 9);
  } else if (t === "shikha") {
    g.save(); headPath(g, look, hx, hy); g.clip(); // short stubble behind the shaved front
    blob(g, P([[-0.6, 0.06], [-0.6, -0.7], [-0.06, -0.7], [-0.10, -0.42], [-0.24, -0.28], [-0.34, -0.02]]), 0.7); g.fillStyle = shade(c, 0.12); g.fill(); g.restore();
    headPath(g, look, hx, hy); g.lineWidth = OL; g.strokeStyle = INK; g.stroke();
    line(g, P([[-0.02, -0.45], [0.10, -0.47], [0.20, -0.44]]), 6, shade(look.skin, 0.35));
    ear(g, look, hx - w * 0.29, hy + h * 0.07);
  } else if (t === "wild") {
    blob(g, P([[-0.46, 0.06], [-0.58, -0.14], [-0.46, -0.20], [-0.56, -0.44], [-0.34, -0.42], [-0.28, -0.66], [-0.14, -0.52], [0.04, -0.70], [0.12, -0.52], [0.34, -0.62], [0.32, -0.42], [0.50, -0.36], [0.40, -0.26], [0.18, -0.38], [-0.06, -0.34], [-0.22, -0.22], [-0.28, -0.02], [-0.34, 0.28], [-0.40, 0.10]]), 0.35); paint(g, c, 9);
  } else if (t === "tuft") { blob(g, P([[-0.20, -0.46], [-0.10, -0.66], [0.02, -0.52], [0.18, -0.68], [0.18, -0.46]])); paint(g, c, 9); }
}
const HAT_LIFT = { mukut: 0.04, kireetam: 0.07, turban: 0.06, helmet: 0.06 };
function hat(g, look, hx, hy0) {
  const hy = hy0 - (HAT_LIFT[look.hat] ?? 0) * look.hh;
  const w = look.hw, h = look.hh, P = (a) => a.map(([x, y]) => [hx + x * w, hy + y * h]);
  const gold = "#F4C02C", red = "#D4232F", c = look.hatC;
  if (look.hat === "mukut") { // Gajapati crown: arched gold plate with petals
    blob(g, P([[-0.44, -0.30], [-0.46, -0.62], [-0.22, -0.82], [-0.04, -1.04], [0.14, -0.82], [0.40, -0.62], [0.40, -0.34], [0.0, -0.42]]), 0.6); cel(g, () => blob(g, P([[-0.44, -0.30], [-0.46, -0.62], [-0.22, -0.82], [-0.04, -1.04], [0.14, -0.82], [0.40, -0.62], [0.40, -0.34], [0.0, -0.42]]), 0.6), gold);
    for (const [x, y, r] of [[-0.30, -0.68, 0.07], [-0.04, -0.82, 0.09], [0.22, -0.68, 0.07]]) { ell(g, hx + x * w, hy + y * h, w * r, h * r); paint(g, "#FFE58A", 6); }
    poly(g, P([[-0.45, -0.38], [0.40, -0.42], [0.40, -0.30], [-0.45, -0.25]])); paint(g, look.band ?? red, 8);
    ell(g, hx - w * 0.02, hy - h * 0.58, w * 0.085, h * 0.095); paint(g, red, 7); ell(g, hx - w * 0.04, hy - h * 0.61, w * 0.025, h * 0.028); g.fillStyle = "#FFD9DC"; g.fill();
    ell(g, hx - w * 0.04, hy - h * 1.06, w * 0.05, h * 0.05); paint(g, red, 6);
  } else if (look.hat === "kireetam") { // tall South Indian crown
    const tiers = [[0.43, -0.30, -0.48], [0.36, -0.48, -0.70], [0.28, -0.70, -0.92], [0.18, -0.92, -1.10]];
    for (const [hw2, y0, y1] of tiers) { poly(g, P([[-hw2 - 0.02, y0], [hw2 - 0.02, y0 - 0.03], [hw2 * 0.8 - 0.02, y1], [-hw2 * 0.8 - 0.02, y1]])); cel(g, () => poly(g, P([[-hw2 - 0.02, y0], [hw2 - 0.02, y0 - 0.03], [hw2 * 0.8 - 0.02, y1], [-hw2 * 0.8 - 0.02, y1]])), gold); ell(g, hx - w * 0.02, hy + (y0 + y1) / 2 * h, w * 0.045, h * 0.05); paint(g, c ?? "#1F9E6E", 5); }
    ell(g, hx - w * 0.02, hy - h * 1.15, w * 0.08, h * 0.08); paint(g, red, 8);
  } else if (look.hat === "turban") {
    blob(g, P([[-0.48, -0.24], [-0.50, -0.56], [-0.14, -0.76], [0.28, -0.68], [0.46, -0.40], [0.06, -0.38]])); cel(g, () => blob(g, P([[-0.48, -0.24], [-0.50, -0.56], [-0.14, -0.76], [0.28, -0.68], [0.46, -0.40], [0.06, -0.38]])), c ?? "#F08A24");
    line(g, P([[-0.44, -0.40], [-0.10, -0.68], [0.30, -0.62]]), 7); line(g, P([[-0.42, -0.30], [0.0, -0.54], [0.40, -0.48]]), 7);
    ell(g, hx + w * 0.16, hy - h * 0.55, w * 0.06, h * 0.07); paint(g, gold, 6);
    if (look.plume) { blob(g, P([[0.16, -0.60], [0.08, -0.90], [0.22, -1.02], [0.26, -0.78]])); paint(g, look.plume, 7); }
  } else if (look.hat === "helmet") {
    blob(g, P([[-0.48, -0.16], [-0.46, -0.52], [-0.16, -0.72], [0.22, -0.68], [0.46, -0.38], [0.44, -0.24], [0.0, -0.36]]), 0.8); cel(g, () => blob(g, P([[-0.48, -0.16], [-0.46, -0.52], [-0.16, -0.72], [0.22, -0.68], [0.46, -0.38], [0.44, -0.24], [0.0, -0.36]]), 0.8), "#AEB8C6");
    poly(g, P([[-0.10, -0.68], [0.0, -0.94], [0.08, -0.69]])); paint(g, gold, 7);
    line(g, P([[-0.46, -0.24], [0.0, -0.42], [0.43, -0.30]]), 16, gold);
    ell(g, hx - w * 0.01, hy - h * 0.96, w * 0.07, h * 0.08); paint(g, c ?? red, 7);
  } else if (look.hat === "cap") { // peaked uniform cap
    blob(g, P([[-0.46, -0.34], [-0.44, -0.58], [-0.10, -0.68], [0.28, -0.64], [0.44, -0.44], [0.40, -0.34], [0.0, -0.40]]), 0.6); paint(g, c ?? "#8A7747", 9);
    line(g, P([[-0.44, -0.37], [0.0, -0.43], [0.41, -0.37]]), 20, "#3A2E1E");
    blob(g, P([[0.10, -0.38], [0.52, -0.37], [0.66, -0.27], [0.36, -0.28]]), 0.5); paint(g, "#2A2118", 8);
    ell(g, hx + w * 0.12, hy - h * 0.52, w * 0.05, h * 0.055); paint(g, "#F4C02C", 5);
  } else if (look.hat === "sunhat") {
    ell(g, hx + w * 0.02, hy - h * 0.36, w * 0.74, h * 0.13, -0.05); paint(g, c ?? "#D8B56A", 9);
    blob(g, P([[-0.34, -0.38], [-0.28, -0.64], [0.02, -0.72], [0.32, -0.62], [0.36, -0.40], [0.0, -0.34]])); paint(g, c ?? "#D8B56A", 9);
    line(g, P([[-0.32, -0.44], [0.0, -0.40], [0.34, -0.46]]), 18, "#7B5A32");
  } else if (look.hat === "headcloth") { // printed cloth tied round the head, tail hanging behind
    const cloth = c ?? "#F3DC93", mark = look.printC ?? "#A8321F";
    const tail = () => blob(g, P([[-0.40, -0.36], [-0.62, -0.20], [-0.76, 0.14], [-0.60, 0.16], [-0.56, -0.02], [-0.42, -0.24]]), 0.7);
    tail(); paint(g, cloth, 8);
    const cap = () => blob(g, P([[-0.48, -0.26], [-0.48, -0.52], [-0.20, -0.68], [0.16, -0.68], [0.42, -0.52], [0.46, -0.38], [0.16, -0.43], [-0.20, -0.38]]), 0.8);
    cap(); cel(g, cap, cloth, { k: -0.12 });
    g.save(); cap(); g.clip();
    for (let i = 0; i < 11; i++) { const x = hx + w * (-0.42 + (i % 6) * 0.17 + (i > 5 ? 0.08 : 0)), y = hy + h * (i > 5 ? -0.61 : -0.49); line(g, [[x - 11, y - 13], [x - 7, y + 8], [x + 2, y + 12], [x + 11, y + 8], [x + 14, y - 13]], 6, mark); ell(g, x + 2, y - 4, 4, 5); g.fillStyle = mark; g.fill(); }
    g.restore(); cap(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke();
    line(g, P([[-0.46, -0.31], [-0.10, -0.43], [0.45, -0.42]]), 11, mark);
    ell(g, hx - w * 0.47, hy - h * 0.33, w * 0.08, h * 0.07); paint(g, cloth, 8);
  } else if (look.hat === "warturban") { // pointed steel helmet with a turban cloth wound round it
    const dome = () => blob(g, P([[-0.34, -0.52], [-0.24, -0.76], [-0.04, -0.88], [0.18, -0.76], [0.30, -0.52]]), 0.7);
    dome(); cel(g, dome, "#AEB8C6");
    poly(g, P([[-0.075, -0.86], [-0.03, -1.03], [0.025, -0.86]])); paint(g, "#C9D2DC", 7);
    ell(g, hx - w * 0.03, hy - h * 0.87, w * 0.07, h * 0.028); paint(g, "#B98E3C", 6);
    const wrap = () => blob(g, P([[-0.50, -0.30], [-0.52, -0.52], [-0.32, -0.66], [0.02, -0.58], [0.32, -0.68], [0.50, -0.52], [0.47, -0.37], [0.04, -0.43]]), 0.75);
    wrap(); cel(g, wrap, c ?? "#E4D9BC");
    line(g, P([[-0.49, -0.40], [-0.12, -0.56], [0.28, -0.62]]), 7); line(g, P([[-0.40, -0.34], [0.04, -0.49], [0.46, -0.47]]), 7); line(g, P([[-0.46, -0.52], [-0.20, -0.55], [0.0, -0.46]]), 6);
    blob(g, P([[-0.46, -0.36], [-0.60, -0.14], [-0.62, 0.18], [-0.50, 0.16], [-0.45, -0.10], [-0.40, -0.26]]), 0.7); paint(g, c ?? "#E4D9BC", 8);
  } else if (look.hat === "gamcha") { // boatman's tied cloth
    const cloth = c ?? "#D8442F";
    const cap = () => blob(g, P([[-0.48, -0.24], [-0.44, -0.50], [-0.14, -0.64], [0.24, -0.60], [0.45, -0.40], [0.12, -0.44], [-0.16, -0.39]]), 0.8);
    cap(); cel(g, cap, cloth);
    g.save(); cap(); g.clip(); g.globalAlpha = 0.6; for (let i = -4; i <= 4; i++) line(g, [[hx + i * w * 0.11, hy - h * 0.7], [hx + i * w * 0.11 + 14, hy - h * 0.34]], 7, "#F7EBD0"); for (const y of [-0.56, -0.47]) line(g, [[hx - w * 0.5, hy + h * y], [hx + w * 0.5, hy + h * (y - 0.02)]], 7, "#F7EBD0"); g.globalAlpha = 1; g.restore();
    cap(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke();
    blob(g, P([[-0.44, -0.32], [-0.68, -0.40], [-0.64, -0.22], [-0.74, -0.04], [-0.54, -0.10], [-0.46, -0.22]]), 0.6); paint(g, cloth, 8);
    ell(g, hx - w * 0.45, hy - h * 0.30, w * 0.07, h * 0.065); paint(g, cloth, 8);
  } else if (look.hat === "hood") { // a cloth pulled over the head, gathered on the shoulders
    const cloth = c ?? "#566274";
    const hood = () => blob(g, P([[-0.70, 0.60], [-0.56, 0.30], [-0.66, -0.12], [-0.60, -0.50], [-0.80, -0.66], [-0.40, -0.70], [-0.04, -0.72], [0.34, -0.62], [0.55, -0.38], [0.52, -0.25], [0.28, -0.38], [0.0, -0.40], [-0.22, -0.24], [-0.34, 0.08], [-0.26, 0.40], [0.02, 0.58], [-0.20, 0.70], [-0.46, 0.68]]), 0.7);
    hood(); cel(g, hood, cloth);
    line(g, P([[0.48, -0.32], [0.06, -0.48], [-0.24, -0.32], [-0.40, 0.08], [-0.32, 0.42], [-0.08, 0.60]]), 15, "#C9B98A");
    line(g, P([[-0.60, -0.40], [-0.48, -0.10], [-0.54, 0.24]]), 7); line(g, P([[-0.42, -0.58], [-0.16, -0.62], [0.10, -0.58]]), 7);
  } else if (look.hat === "veil") { // saree end over the head
    blob(g, P([[-0.34, -0.50], [0.04, -0.64], [0.42, -0.34], [0.16, -0.40], [-0.18, -0.34], [-0.36, -0.06], [-0.38, 0.42], [-0.62, 0.56], [-0.58, -0.10]])); paint(g, c, 9);
    line(g, P([[0.40, -0.35], [0.10, -0.44], [-0.20, -0.38]]), 12, gold);
  }
  if (look.flowers) for (let i = 0; i < 5; i++) { ell(g, hx - w * (0.30 - i * 0.14), hy - h * (0.54 + 0.04 * Math.sin(i * 1.4)), 20, 20); paint(g, i % 2 ? "#FF9A1F" : "#FFFDF2", 6); }
}

function head(g, look, f, hx, hy, view, t = 0) {
  const w = look.hw, h = look.hh, front = view === "f";
  if (view === "b") {
    ear(g, look, hx - w * 0.46, hy + h * 0.04); ear(g, look, hx + w * 0.46, hy + h * 0.04);
    headPath(g, look, hx, hy); paint(g, look.skin);
    const flowing = ["long", "wavy", "braid", "wild"].includes(look.hair);
    if (look.hair === "shikha") { // stubble and a tied knot high on the crown: no line or shape that could read as a face
      g.save(); headPath(g, look, hx, hy); g.clip(); ell(g, hx, hy - h * 0.08, w * 0.6, h * 0.52); g.fillStyle = shade(look.hairC, 0.12); g.fill(); g.restore(); headPath(g, look, hx, hy); g.lineWidth = OL; g.strokeStyle = INK; g.stroke();
      const ky = hy - h * 0.46;
      blob(g, [[hx + w * 0.08, ky - h * 0.04], [hx + w * 0.26, ky - h * 0.08], [hx + w * 0.36, ky + h * 0.06], [hx + w * 0.34, ky + h * 0.17], [hx + w * 0.24, ky + h * 0.08], [hx + w * 0.10, ky + h * 0.07]]); paint(g, look.hairC, 9);
      ell(g, hx, ky, w * 0.19, h * 0.14); paint(g, look.hairC, 9);
      line(g, [[hx - w * 0.11, ky - h * 0.03], [hx, ky - h * 0.08], [hx + w * 0.11, ky - h * 0.03]], 9, shade(look.hairC, 0.2));
      line(g, [[hx - w * 0.15, ky + h * 0.10], [hx, ky + h * 0.14], [hx + w * 0.15, ky + h * 0.10]], 20, "#F2A31F");
    } else if (look.hair !== "bald") { blob(g, [[hx - w * 0.47, hy], [hx - w * 0.38, hy - h * 0.44], [hx, hy - h * 0.57], [hx + w * 0.4, hy - h * 0.42], [hx + w * 0.47, hy], [hx + w * 0.30, hy + h * (flowing ? 0.62 : 0.30)], [hx - w * 0.30, hy + h * (flowing ? 0.62 : 0.30)]]); paint(g, look.hairC); }
    if (f.blindfold) { line(g, [[hx - w * 0.47, hy - h * 0.06], [hx, hy - h * 0.03], [hx + w * 0.47, hy - h * 0.06]], 62, "#FBF8EF"); ell(g, hx, hy - h * 0.03, 30, 24); paint(g, "#FBF8EF", 8); }
    if (look.hair !== "shikha" && look.hair !== "bald") { // shine and parting, or the back of the head reads as a hole
      const sheen = look.ink ? (monoColor(look.hairC).includes(BLACK) ? "#FFFFFF" : INK) : shade(look.hairC.startsWith("#") ? look.hairC : "#241611", 0.14);
      if (flowing) for (const dx of [-0.22, -0.02, 0.19]) line(g, [[hx + w * dx, hy - h * 0.06], [hx + w * (dx - 0.05), hy + h * 0.22], [hx + w * (dx + 0.01), hy + h * 0.46]], 8, sheen);
      line(g, [[hx - w * 0.27, hy - h * 0.24], [hx - w * 0.10, hy - h * 0.41], [hx + w * 0.12, hy - h * 0.43]], 14, sheen);
      line(g, [[hx + w * 0.22, hy - h * 0.34], [hx + w * 0.31, hy - h * 0.18]], 12, sheen);
      line(g, [[hx, hy - h * 0.52], [hx + 4, hy - h * 0.14]], 7);
    }
    if (look.hat === "veil") { // from behind the saree end covers the head and falls to the shoulders
      const cloth = () => blob(g, [[hx - w * 0.56, hy + h * 0.46], [hx - w * 0.53, hy - h * 0.20], [hx - w * 0.25, hy - h * 0.60], [hx + w * 0.25, hy - h * 0.60], [hx + w * 0.54, hy - h * 0.18], [hx + w * 0.56, hy + h * 0.46], [hx, hy + h * 0.60]]);
      cel(g, cloth, look.hatC);
      line(g, [[hx - w * 0.50, hy + h * 0.42], [hx, hy + h * 0.55], [hx + w * 0.50, hy + h * 0.42]], 14, look.trim ?? "#F4C02C");
      line(g, [[hx - w * 0.08, hy - h * 0.48], [hx - w * 0.16, hy + h * 0.18]], 7);
      return;
    }
    if (look.hat === "veil" && look.ink === "head") inColour(g, () => hat(g, look, hx, hy)); else hat(g, look, hx, hy); return;
  }
  if (front) { ear(g, look, hx - w * 0.46, hy + h * 0.03); ear(g, look, hx + w * 0.46, hy + h * 0.03); }
  cel(g, () => headPath(g, look, hx, hy), look.skin, { dx: 30, dy: -18, k: -0.13 });
  if (!front) ear(g, look, hx - w * 0.29, hy + h * 0.07);
  if (!look.ink && (look.cheeks || f.blush || f.flush)) { g.fillStyle = f.flush ? "rgba(214,42,36,0.46)" : "rgba(232,90,90,0.32)"; ell(g, hx - w * 0.06, hy + h * 0.17, w * (f.flush ? 0.13 : 0.09), h * (f.flush ? 0.08 : 0.055)); g.fill(); ell(g, hx + w * 0.36, hy + h * 0.15, w * (f.flush ? 0.09 : 0.06), h * (f.flush ? 0.07 : 0.05)); g.fill(); }
  if (!f.blindfold) eyes(g, look, f, hx, hy, front);
  facialHair(g, look, hx, hy, front);
  if (look.beard === "full" || look.beard === "long") { // a clear opening in a heavy beard so the mouth reads
    const m = mouthSpot(look, hx, hy, front), tall = f.vis || ["laugh", "shout", "roar", "gasp", "mad", "grimace", "cry"].includes(f.mouth);
    ell(g, m.x + 3, m.y + (tall ? 22 : 10), 62 * m.s, (tall ? 44 : 27) * m.s); g.fillStyle = shade(look.skin, -0.06); g.fill();
  }
  mouth(g, look, f, hx, hy, front);
  if (f.blindfold) blindfold(g, look, hx, hy, front, f.blindfold === "print");
  nose(g, look, hx, hy, front);
  hairFront(g, look, hx, hy, front);
  if (look.tilak) {
    const x = hx + w * (front ? 0 : 0.14), y = hy - h * 0.30, sandal = look.tilak === "sandal", c = sandal ? "#F6D67A" : "#FFF3C4";
    line(g, [[x - 15, y - 28], [x - 12, y + 12], [x + 2, y + 18]], sandal ? 10 : 8, c); line(g, [[x + 17, y - 28], [x + 14, y + 12], [x + 2, y + 18]], sandal ? 10 : 8, c);
    if (sandal) { ell(g, x + 2, y + 30, 7, 11); g.fillStyle = c; g.fill(); } else line(g, [[x + 1, y - 22], [x + 1, y + 6]], 8, "#D4232F");
  }
  if (look.bindi) inColour(g, () => { ell(g, hx + w * (front ? 0 : 0.17), hy - h * 0.26, 11, 12); g.fillStyle = look.ink === "full" ? INK : "#D4232F"; g.fill(); });
  if (!f.noHat) { if (look.hat === "veil" && look.ink === "head") inColour(g, () => hat(g, look, hx, hy)); else hat(g, look, hx, hy); }
  if (!f.blindfold) brows(g, look, f, hx, hy, front);
  else brows(g, look, { ...f, raise: (f.raise ?? 0) + 0.5, wide: false }, hx, hy, front);
  if (f.tear) inColour(g, () => tear(g, look, f.blindfold ? { ...f, below: true } : f, hx, hy, front, t));
  if (f.sweat) inColour(g, () => { blob(g, [[hx - w * 0.30, hy - h * 0.24], [hx - w * 0.23, hy - h * 0.12], [hx - w * 0.30, hy - h * 0.06], [hx - w * 0.37, hy - h * 0.12]]); paint(g, "#9AD8FF", 6); });
}

// ------------------------------------------------------------------ mridanga: two-headed barrel drum on a red strap
const DRUM = { half: 138, rl: 60, rr: 72, mid: 84 };
const STRAP = "#C9252D";
export function mridanga(g, cx, cy, tilt = 0, glow = 0) {
  const { half: L, rl, rr, mid: M } = DRUM;
  g.save(); g.translate(cx, cy); g.rotate(tilt);
  const body = () => { g.beginPath(); g.moveTo(-L, -rl); g.bezierCurveTo(-L * 0.55, -M * 1.04, L * 0.30, -M * 1.12, L, -rr); g.lineTo(L, rr); g.bezierCurveTo(L * 0.30, M * 1.12, -L * 0.55, M * 1.04, -L, rl); g.closePath(); };
  cel(g, body, "#7A3A20", { dx: 10, dy: -20, k: -0.24 });
  g.save(); body(); g.clip();
  if (glow > 0) { const q = g.createRadialGradient(0, 0, 4, 0, 0, L * 1.05); q.addColorStop(0, `rgba(255,236,150,${0.95 * glow})`); q.addColorStop(0.45, `rgba(255,178,55,${0.6 * glow})`); q.addColorStop(1, "rgba(255,150,30,0)"); g.fillStyle = q; g.fillRect(-L, -M * 1.2, L * 2, M * 2.4); }
  const lace = glow > 0.3 ? "#FFF2B8" : "#E8C084", n = 4, step = (L * 2) / n;
  const zig = () => { g.beginPath(); for (let i = 0; i <= n; i++) { const x = -L + i * step; g.lineTo(x, -M * 0.9); if (i < n) g.lineTo(x + step / 2, M * 0.9); } };
  zig(); g.lineWidth = 17; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke(); zig(); g.lineWidth = 9; g.strokeStyle = lace; g.stroke(); // side lacing
  for (let i = 0; i < n; i++) { const x = -L + (i + 0.5) * step - step / 4; ell(g, x, 0, 9, 14); paint(g, "#3E1C0E", 5); ell(g, x + step / 2, 0, 9, 14); paint(g, "#3E1C0E", 5); } // tuning blocks
  g.restore(); body(); g.lineWidth = OL; g.strokeStyle = INK; g.stroke();
  const headFace = (x, r, black) => {
    ell(g, x, 0, r * 0.62, r * 1.07); paint(g, "#B07E46", 10);
    ell(g, x + (black ? -4 : 4), 0, r * 0.47, r * 0.83); paint(g, glow > 0 ? "#FFEBB0" : "#F7E4BB", 6);
    if (black) { ell(g, x - 5, 2, r * 0.27, r * 0.47); g.fillStyle = "#1D120D"; g.fill(); }
    for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; ell(g, x + Math.cos(a) * r * 0.55, Math.sin(a) * r * 0.95, 4, 4); g.fillStyle = "#4A2A14"; g.fill(); }
  };
  headFace(-L, rl, true); headFace(L, rr, false);
  for (const x of [-L * 0.68, L * 0.68]) { ell(g, x, -M * 0.80, 13, 11); paint(g, "#F2BE2E", 7); } // strap rings
  g.restore();
}
// the two ends of the strap run from the drum's rings up round the neck
function strap(g, cx, cy, tilt, sh) {
  const c = Math.cos(tilt), n = Math.sin(tilt), at = (x, y) => [cx + x * c - y * n, cy + x * n + y * c];
  const a = at(-DRUM.half * 0.68, -DRUM.mid * 0.80), b = at(DRUM.half * 0.68, -DRUM.mid * 0.80);
  tube(g, [a, [sh[0] - 56, sh[1] + 16], [sh[0] - 34, sh[1] - 24]], 21, STRAP, 7);
  tube(g, [b, [sh[0] + 66, sh[1] + 14], [sh[0] + 40, sh[1] - 24]], 21, STRAP, 7);
}
// a small knotted cloth with a warm light in its folds. Nothing inside it is ever drawn.
export function clothBundle(g, x, y, glow = 1) {
  const body = () => blob(g, [[x - 72, y + 8], [x - 56, y - 34], [x - 16, y - 46], [x + 24, y - 44], [x + 62, y - 28], [x + 74, y + 12], [x + 46, y + 48], [x - 4, y + 56], [x - 52, y + 46]], 0.9);
  for (const d of [-1, 1]) { blob(g, [[x + d * 4, y - 40], [x + d * 30, y - 90], [x + d * 52, y - 76], [x + d * 30, y - 52], [x + d * 18, y - 36]], 0.8); paint(g, "#F3E3BC", 8); }
  cel(g, body, "#F8ECC8");
  g.save(); body(); g.clip();
  const q = g.createRadialGradient(x, y - 6, 2, x, y - 6, 92); q.addColorStop(0, `rgba(255,214,80,${0.95 * glow})`); q.addColorStop(0.55, `rgba(255,176,50,${0.45 * glow})`); q.addColorStop(1, "rgba(255,160,30,0)"); g.fillStyle = q; g.fillRect(x - 90, y - 70, 180, 140);
  line(g, [[x - 70, y + 22], [x, y + 40], [x + 72, y + 20]], 15, "#C23B26");
  g.restore(); body(); g.lineWidth = OL; g.strokeStyle = INK; g.stroke();
  line(g, [[x - 4, y - 36], [x - 30, y - 4], [x - 40, y + 26]], 7); line(g, [[x + 8, y - 36], [x + 28, y - 8], [x + 46, y + 18]], 7); line(g, [[x + 2, y - 34], [x - 2, y + 8], [x + 8, y + 34]], 6);
  ell(g, x + 2, y - 44, 24, 18); paint(g, "#C23B26", 8);
}

// ------------------------------------------------------------------ body
const DEF_POSE = { view: "q", lean: 0, tilt: 0, headX: 0, headY: 0, legs: "stand", phase: 0, stride: 1, drop: 0, armN: [-46, -232, "rest", 1], armF: [48, -226, "rest", -1], farFront: false };

// ------------------------------------------------------------------ Odia saree (look.sari): one cloth with a broad
// temple-tooth border at the hem, front pleats, a pallu across the chest and its end falling from the shoulder
const edgeOf = (look) => look.trim ?? "#F4C02C";
function sariHem(g, look, pts, h) {   // pts: hem line left to right
  const c = edgeOf(look), up = pts.map(([x, y]) => [x, y - h]);
  poly(g, [...up, ...[...pts].reverse()]); paint(g, c, 8);
  for (let s = 0; s < up.length - 1; s++) {
    const [a, b] = [up[s], up[s + 1]], n = Math.max(2, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 30));
    for (let i = 0; i < n; i++) { const at = (u) => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u], p0 = at(i / n), p1 = at((i + 1) / n), m = at((i + 0.5) / n); poly(g, [[p0[0], p0[1] + 3], [m[0], m[1] - h * 0.5], [p1[0], p1[1] + 3]]); g.fillStyle = c; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); }
  }
  line(g, pts.map(([x, y]) => [x, y - h * 0.45]), 6, look.lowerC);
}
const butis = (g, look, pts) => { for (const [x, y] of pts) { poly(g, [[x, y - 11], [x + 9, y], [x, y + 11], [x - 9, y]]); g.fillStyle = edgeOf(look); g.fill(); } };
function sariTail(g, look, sh, hip, SW, HW, TL) {
  const pts = [[sh[0] - SW * 0.40, sh[1] + 8], [sh[0] - SW * 0.64, sh[1] + TL * 0.55], [hip[0] - HW * 0.82, hip[1] + 150]], end = pts[2];
  tube(g, pts, 54, look.lowerC);
  line(g, pts.map(([x, y]) => [x - 17, y]), 11, edgeOf(look));
  line(g, [[end[0] - 26, end[1] - 28], [end[0] + 28, end[1] - 20]], 24, edgeOf(look));
}
export function draw(g, look, pose = {}, face = {}, t = 0) {
  if (look.ink !== "full") return rig(g, look, pose, face, t);
  mono(g, true);
  try { return rig(g, look, pose, face, t); } finally { mono(g, false); }
}
function rig(g, look, pose, face, t) {
  if (look.only === "drum") { // LOOKS.mridanga: the drum alone, resting on the ground with its strap
    const k = pose.glow ?? 0, y = GY - DRUM.mid - 4;
    tube(g, [[CX - 94, y - 68], [CX - 150, y + 20], [CX - 196, GY - 14], [CX - 250, GY - 12]], 21, STRAP, 7);
    mridanga(g, CX, y, 0, k);
    return { N: [0, GY - y], F: [0, GY - y], head: null, glow: k > 0 ? { x: 0, y: GY - y, r: 240, k } : null };
  }
  const p = { ...DEF_POSE, ...pose };
  const view = p.view, front = view === "f" || view === "b";
  const L = look.legL, TL = look.torsoL, SW = look.sw, HW = look.hipW, lt = look.legT ?? 30, at = look.armT ?? 30;
  const kneel = p.legs === "kneel", sit = p.legs === "sit", ride = p.legs === "ride", walk = p.legs === "walk";
  let hipUp = L - (p.drop || 0);
  if (kneel) hipUp = L * 0.56; if (sit) hipUp = look.seat ?? L * 0.62;
  if (walk) hipUp = L - Math.abs(Math.cos(p.phase)) * 12 * p.stride;
  const hip = [CX, GY - hipUp];
  const sh = [hip[0] + Math.sin(p.lean) * TL, hip[1] - Math.cos(p.lean) * TL];
  const neck = [sh[0] + Math.sin(p.lean) * 26, sh[1] - Math.cos(p.lean) * 26];
  const hx = neck[0] + (front ? 0 : 12) + p.headX, hy = neck[1] - look.hh * 0.45 - p.headY;
  const shN = [sh[0] - (front ? SW * 0.46 : SW * 0.30), sh[1] + 34], shF = [sh[0] + (front ? SW * 0.46 : SW * 0.34), sh[1] + 30];
  const skin = look.skin, feet = look.feet ?? "bare", footC = feet === "bare" ? skin : (look.footC ?? "#4A2E22");
  const lower = look.lower ?? "dhoti";

  // legs
  const legColor = lower === "pants" ? look.lowerC : skin;
  const legs = [];
  const sep = front ? HW * 0.34 : HW * 0.27;
  for (const side of [1, 0]) { // 1 = far leg first
    const rootX = hip[0] + (side ? sep : -sep), root = [rootX, hip[1] - 6];
    let ft, bend = front ? (side ? 1 : -1) * 0.25 : -1;
    if (walk) { const ph = p.phase + (side ? Math.PI : 0); ft = [rootX + Math.sin(ph) * 105 * p.stride, GY - 18 - Math.max(0, Math.cos(ph)) * 60 * p.stride]; }
    else if (kneel) {
      if (side) { ft = [rootX + 150, GY - 16]; legs.push({ root, knee: [rootX + 150, GY - 190], ft }); continue; } // far: foot planted, knee up
      legs.push({ root, knee: [rootX + 56, GY - 28], ft: [rootX - 66, GY - 24] }); continue; // near: knee on ground, shin tucked under
    } else if (sit) { const knee = [rootX + 135, hip[1] + 14]; legs.push({ root, knee, ft: [knee[0] + 8, Math.min(GY - 18, knee[1] + L * 0.52)] }); continue; }
    else if (ride) { const knee = [rootX + 100, hip[1] + 70]; legs.push({ root, knee, ft: [knee[0] - 12, knee[1] + 150] }); continue; }
    else ft = [rootX + (front ? (side ? 14 : -14) : (side ? 30 : -34)), GY - 18 - (side && !front ? 8 : 0)];
    const half = (L - 10) / 2 + 4;
    const k = ik(root, ft, half, half, front ? bend * 0.2 : -0.35);
    legs.push({ root, knee: k.j, ft });
  }
  const drum = p.drum ? { x: 0, y: 0, tilt: 0, ...(p.drum === true ? {} : p.drum) } : null;
  const dx0 = sh[0] + (front ? 0 : 16) + (drum?.x ?? 0), dy0 = sh[1] + TL * 0.74 + (drum?.y ?? 0), glowK = p.glow ?? 0;
  const drawFoot = (l, side) => { const back = kneel && side === 0; foot(g, l.ft[0], l.ft[1] + (back ? (feet === "bare" ? -18 : -26) : 6), back && feet === "boot" ? "shoe" : feet, footC, (front || p.legs === "stand") && side === 0 ? -1 : 1, back ? Math.PI : 0); };

  // arms (hand target relative to shoulder, x forward, y up)
  const UA = look.armL * 0.52 * (p.short ?? 1), FA = look.armL * 0.48 * (p.short ?? 1);
  const arm = (which) => {
    const a = which === "N" ? p.armN : p.armF, root = which === "N" ? shN : shF;
    let tx = a[0], ty = a[1];
    if (front && which === "N") tx = -tx;
    const target = [root[0] + tx, root[1] - ty];
    const bend = a[3] ?? (front ? (which === "N" ? 1 : -1) : 1);
    const k = ik(root, target, UA, FA, bend);
    return { root, elbow: k.j, wrist: k.e, kind: a[2] ?? "rest", ang: Math.atan2(k.e[1] - k.j[1], k.e[0] - k.j[0]), prop: a[4], propAng: a[5] ?? 0, turn: a[6] ?? 0 };
  };
  const drawArm = (a, far) => {
    const sc = far ? 0.94 : 1;
    if (look.sleeve === "none") { tube(g, [a.root, a.elbow, a.wrist], at * sc, skin); if (look.armlet) { const m = [(a.root[0] + a.elbow[0]) / 2, (a.root[1] + a.elbow[1]) / 2]; ell(g, m[0], m[1], at * 0.72, at * 0.45, Math.atan2(a.elbow[1] - a.root[1], a.elbow[0] - a.root[0]) + 1.57); paint(g, "#F4C02C", 6); } }
    else if (look.sleeve === "short") { tube(g, [a.root, a.elbow, a.wrist], at * sc, skin); tube(g, [a.root, [(a.root[0] + a.elbow[0] * 2) / 3, (a.root[1] + a.elbow[1] * 2) / 3]], at * 1.5 * sc, look.topC); }
    else { tube(g, [a.root, a.elbow, a.wrist], at * 1.28 * sc, far ? shade(look.topC, -0.12) : look.topC); const c = [a.wrist[0] - Math.cos(a.ang) * 14, a.wrist[1] - Math.sin(a.ang) * 14]; line(g, [[c[0] - Math.sin(a.ang) * at * 0.66, c[1] + Math.cos(a.ang) * at * 0.66], [c[0] + Math.sin(a.ang) * at * 0.66, c[1] - Math.cos(a.ang) * at * 0.66]], 12, look.trim ?? shade(look.topC, -0.3)); }
    if (look.bangle) { ell(g, a.wrist[0] - Math.cos(a.ang) * 8, a.wrist[1] - Math.sin(a.ang) * 8, 10, at * 0.68, a.ang); paint(g, look.bangle, 5); }
    const grip = [a.wrist[0] + Math.cos(a.ang) * 26, a.wrist[1] + Math.sin(a.ang) * 26], onPalm = a.prop === "lamp" ? 46 : a.prop === "ring" ? 18 : 0; // small things rest on top of the hand
    if (a.prop && !onPalm) inColour(g, () => prop(g, a.prop, grip, a.propAng, t, a.turn));
    if (a.kind !== "none") hand(g, a.wrist, a.ang, a.kind, p.wrapped ? "#F6F0DC" : skin, (look.handS ?? 1) * sc);
    if (p.wrapped) { // cloth wound round the hand, one loose end hanging
      const [wx, wy] = a.wrist, k = (look.handS ?? 1) * sc;
      tube(g, [[wx, wy], [wx - 12, wy + 38 * k], [wx - 4, wy + 74 * k]], 22 * k, "#EDE3C6", 7);
      ell(g, wx, wy, 13, at * 0.8, a.ang); paint(g, "#F6F0DC", 7);
      g.save(); g.translate(wx, wy); g.rotate(a.ang); g.scale(k, k);
      for (const x of [10, 26, 42]) line(g, [[x - 8, -23], [x + 8, 23]], 6, "#B49B6A");
      g.restore();
    }
    if (onPalm) inColour(g, () => prop(g, a.prop, [grip[0], grip[1] - onPalm], a.propAng, t));
  };
  const aN = arm("N"), aF = arm("F");

  // ---- paint back to front (a drum seen from behind sits in front of the body, so it goes down first)
  const drawDrum = () => drum && mridanga(g, dx0, dy0, drum.tilt, glowK);
  const shieldRaised = look.shield && (p.armF[1] > -90 || drum || p.bundle);   // a raised or busy hand: sling the shield on the back
  const drawShield = (c) => { ell(g, c[0], c[1], 92, 100); cel(g, () => ell(g, c[0], c[1], 92, 100), look.shield); ell(g, c[0], c[1], 34, 37); paint(g, look.boss ?? "#F4C02C", 8); };
  if (shieldRaised && view !== "b") drawShield([sh[0] - SW * 0.52, sh[1] + 96]);
  if (look.cape) { blob(g, [[sh[0] - SW * 0.5, sh[1] + 10], [sh[0] + SW * 0.45, sh[1] + 10], [hip[0] + HW * 0.4, hip[1] + 90], [hip[0] - HW * 0.95, hip[1] + 140]], 0.7); paint(g, look.cape); }
  if (drum && view === "b") drawDrum();
  if (view !== "b") inInk(g, look, () => hairBack(g, look, hx + Math.sin(p.tilt) * look.hh * 0.45, hy));   // the back hair tilts with the head
  if (!p.farFront) drawArm(aF, true);
  for (const [i, l] of legs.entries()) {
    const side = i === 0 ? 1 : 0;
    if ((lower === "skirt" && look.hideLegs) || lower === "saree") { if (!kneel) drawFoot(l, side); continue; }
    tube(g, [l.root, l.knee, l.ft], lt, side ? shade(legColor.startsWith("#") ? legColor : "#888888", -0.12) : legColor);
    drawFoot(l, side);
  }
  // lower garment
  const hx0 = hip[0], hy0 = hip[1];
  if (lower === "dhoti") {
    const hem = kneel || sit || ride ? 0 : L * (look.dhotiLen ?? 0.46), c = look.lowerC;
    if (hem) {
      const up = look.dhotiShort ?? 0, pair = [legs[1].knee, legs[0].knee].sort((u, v) => u[0] - v[0]), kN = [pair[0][0], pair[0][1] - up], kF = [pair[1][0], pair[1][1] - up];
      const path = () => blob(g, [[hx0 - HW * 0.52, hy0 - 16], [hx0 + HW * 0.52, hy0 - 16], [kF[0] + lt * 1.25, kF[1] + 40], [kF[0] - lt * 0.7, kF[1] + 58], [hx0 + 4, hy0 + hem * 0.52], [kN[0] + lt * 0.8, kN[1] + 56], [kN[0] - lt * 1.3, kN[1] + 36]], 0.55);
      cel(g, path, c, { dx: 18, dy: -10, k: -0.12 });
      line(g, [[kN[0] - lt * 1.2, kN[1] + 26], [kN[0] + lt * 0.7, kN[1] + 45]], 13, look.trim ?? "#C8342C"); line(g, [[kF[0] - lt * 0.5, kF[1] + 46], [kF[0] + lt * 1.1, kF[1] + 30]], 13, look.trim ?? "#C8342C");
      line(g, [[hx0 + 6, hy0 + 6], [hx0 - 8, hy0 + hem * 0.55]], 7); line(g, [[hx0 + 26, hy0 + 6], [hx0 + 22, hy0 + hem * 0.52]], 7);
    } else {
      for (const [i, l] of legs.entries()) tube(g, [l.root, l.knee], lt * 2.0, i === 0 ? shade(c, -0.12) : c);
      if (kneel) { const kF = legs[0].knee, kN = legs[1].knee; cel(g, () => blob(g, [[hx0 - HW * 0.55, hy0 - 14], [hx0 + HW * 0.55, hy0 - 14], [kF[0] + lt * 0.6, kF[1] - 14], [kF[0] - lt * 0.4, kF[1] + 32], [hx0 + 30, hy0 + 66], [kN[0] + lt * 1.1, kN[1] + 14], [kN[0] - lt * 1.8, kN[1] + 12], [hx0 - HW * 0.72, hy0 + 40]], 0.6), c); line(g, [[kN[0] - lt * 1.5, kN[1] - 2], [kN[0] + lt * 0.9, kN[1] + 2]], 13, look.trim ?? "#C8342C"); }
      else { ell(g, hx0, hy0, HW * 0.55, 48); paint(g, c, 9); }
    }
  } else if (lower === "saree" || lower === "skirt") {
    const c = look.lowerC, len = lower === "saree" ? hipUp - 34 : hipUp * 0.55;
    const sway = walk ? Math.sin(p.phase) * 18 : 0;
    const path = () => blob(g, kneel ? [[hx0 - HW * 0.48, hy0 - 16], [hx0 + HW * 0.48, hy0 - 16], [hx0 + HW * 0.9, GY - 90], [hx0 + HW * 1.15, GY + 4], [hx0, GY + 12], [hx0 - HW * 1.25, GY + 4], [hx0 - HW * 0.8, GY - 90]] : sit ? [[hx0 - HW * 0.5, hy0 - 20], [hx0 + HW * 0.5, hy0 - 20], [hx0 + 190, hy0 + 20], [hx0 + 196, GY - 40], [hx0 + 100, GY - 36], [hx0 - HW * 0.55, hy0 + 50]]
      : [[hx0 - HW * 0.48, hy0 - 16], [hx0 + HW * 0.48, hy0 - 16], [hx0 + HW * 0.74 + sway, hy0 + len], [hx0 + sway * 0.5, hy0 + len + 16], [hx0 - HW * 0.74 + sway, hy0 + len]], 0.45);
    cel(g, path, c);
    if (look.sari) {
      const pleat = look.ink === "full" && !monoColor(c).includes(BLACK) ? INK : look.ink === "full" ? "#FFFFFF" : shade(c, -0.3);
      if (sit) { line(g, [[hx0 + 188, hy0 + 30], [hx0 + 190, GY - 46], [hx0 + 108, GY - 42]], 15, edgeOf(look)); line(g, [[hx0 + 10, hy0 + 6], [hx0 + 150, hy0 + 34]], 6, pleat); line(g, [[hx0 + 4, hy0 + 34], [hx0 + 140, hy0 + 66]], 6, pleat); butis(g, look, [[hx0 + 60, hy0 + 34], [hx0 + 130, GY - 110]]); }
      else if (kneel) { sariHem(g, look, [[hx0 - HW * 1.12, GY + 2], [hx0, GY + 10], [hx0 + HW * 1.04, GY + 2]], 36); for (const dx of [-0.1, 0.18, 0.46]) line(g, [[hx0 + dx * HW * 0.6, hy0 + 20], [hx0 + dx * HW * 1.3, GY - 44]], 6, pleat); }
      else {
        sariHem(g, look, [[hx0 - HW * 0.73 + sway, hy0 + len - 2], [hx0 + sway * 0.5, hy0 + len + 12], [hx0 + HW * 0.73 + sway, hy0 + len - 2]], 50);
        for (const dx of [-0.04, 0.12, 0.28, 0.44]) line(g, [[hx0 + dx * HW * 0.55, hy0 + 18], [hx0 + dx * HW * 1.35 + sway, hy0 + len - 62]], 6, pleat);
        butis(g, look, [[hx0 - HW * 0.36, hy0 + len * 0.34], [hx0 - HW * 0.44 + sway * 0.5, hy0 + len * 0.62], [hx0 - HW * 0.22, hy0 + len * 0.52]]);
      }
    }
    else if (!sit && !kneel) { line(g, [[hx0 - HW * 0.70 + sway, hy0 + len - 22], [hx0 + sway * 0.5, hy0 + len - 8], [hx0 + HW * 0.70 + sway, hy0 + len - 22]], 18, look.trim ?? "#F4C02C"); for (const dx of [-0.12, 0.08, 0.28]) line(g, [[hx0 + dx * HW, hy0 + 20], [hx0 + dx * HW * 1.7 + sway, hy0 + len - 34]], 6, shade(c, -0.28)); }
  } else if (lower === "shorts" || lower === "pants") {
    const c = look.lowerC;
    for (const [i, l] of legs.entries()) { const knee = lower === "shorts" ? [(l.root[0] + l.knee[0]) / 2, (l.root[1] + l.knee[1]) / 2] : l.knee; tube(g, [l.root, knee], lt * 1.45, i === 0 ? shade(c, -0.14) : c); if (lower === "pants") tube(g, [l.knee, [l.ft[0], l.ft[1] - 12]], lt * 1.2, i === 0 ? shade(c, -0.14) : c); }
    ell(g, hx0, hy0, HW * 0.48, 34); paint(g, c, 9);
  }
  const lowerGown = () => { // long coat, tunic or gown below the waist
    if (!look.gown) return;
    const c = look.gown, k = look.gownLen ?? 1, hem = look.trim ?? "#F4C02C";
    if (kneel) { const kF = legs[0].knee, kN = legs[1].knee, at2 = (kn, u) => [hip[0] + (kn[0] - hip[0]) * u, hip[1] + (kn[1] - hip[1]) * u];
      const a = at2(kF, 0.86), b = at2(kN, 0.8);
      cel(g, () => blob(g, [[hip[0] - HW * 0.54, hip[1] - 28], [hip[0] + HW * 0.54, hip[1] - 28], [a[0] + lt * 0.6, a[1] - 24], [a[0] - lt * 0.2, a[1] + 32], [hip[0] + 24, hip[1] + 52], [b[0] + lt, b[1] + 16], [b[0] - lt * 1.8, b[1] + 8], [hip[0] - HW * 0.7, hip[1] + 20]], 0.6), c);
      line(g, [[b[0] - lt * 1.5, b[1] - 6], [b[0] + lt * 0.8, b[1] + 2]], 13, hem); return; }
    if (sit || ride) { for (const [i, l] of legs.entries()) tube(g, [l.root, [l.root[0] + (l.knee[0] - l.root[0]) * Math.min(1, k), l.root[1] + (l.knee[1] - l.root[1]) * Math.min(1, k)]], lt * 2.15, i === 0 ? shade(c, -0.14) : c); ell(g, hip[0], hip[1], HW * 0.56, 46); paint(g, c, 9); return; }
    const end = (l) => [l.root[0] + (l.knee[0] - l.root[0]) * k, hip[1] + (l.knee[1] - hip[1]) * k];
    const [kN, kF] = [end(legs[1]), end(legs[0])].sort((u, v) => u[0] - v[0]), mid = [hip[0] + 6, Math.max(kF[1], kN[1]) + 14];
    const a = [kF[0] + lt * 1.5, kF[1]], b = [kN[0] - lt * 1.5, kN[1]];
    const path = () => blob(g, [[hip[0] - HW * 0.52, hip[1] - 30], [hip[0] + HW * 0.52, hip[1] - 30], a, mid, b], 0.4);
    cel(g, path, c);
    line(g, [[b[0] + 6, b[1] - 6], [mid[0], mid[1] - 18], [a[0] - 6, a[1] - 6]], 14, hem);
    line(g, [[hip[0] + 8, hip[1]], [mid[0], mid[1] - 20]], 7);
  };
  // neck + torso
  tube(g, [[sh[0], sh[1] + 20], [neck[0] + (front ? 0 : 8), neck[1] - 26]], look.neckT ?? 52, skin);
  const lx = (hip[0] - sh[0]);
  const torso = () => blob(g, [[sh[0] - SW * 0.50, sh[1] + 30], [sh[0] - SW * 0.30, sh[1] - 6], [sh[0] + SW * 0.28, sh[1] - 6], [sh[0] + SW * 0.50, sh[1] + 28], [sh[0] + lx * 0.5 + (look.belly ? SW * 0.50 + look.belly : SW * 0.36), sh[1] + TL * 0.62], [hip[0] + HW * 0.48, hip[1] + 4], [hip[0], hip[1] + 18], [hip[0] - HW * 0.48, hip[1] + 4], [sh[0] + lx * 0.5 - SW * 0.38, sh[1] + TL * 0.6]], 0.7);
  const top = look.top ?? "kurta", tc = top === "bare" ? skin : look.topC;
  cel(g, torso, tc, { dx: 24, dy: -8, k: -0.14 });
  g.save(); torso(); g.clip();
  const mx = sh[0] + (front ? 0 : SW * 0.12);
  if (top === "check") { g.globalAlpha = 0.5; for (let i = -3; i <= 3; i++) line(g, [[mx + i * 44, sh[1] - 20], [mx + i * 44 + lx, hip[1] + 30]], 9, look.trim); for (let j = 0; j < 7; j++) line(g, [[sh[0] - SW, sh[1] + 20 + j * 46], [sh[0] + SW, sh[1] + 10 + j * 46]], 9, look.trim); g.globalAlpha = 1; }
  if (top === "stripe") for (let i = -3; i <= 3; i++) line(g, [[mx + i * 42, sh[1] - 20], [mx + i * 42 + lx, hip[1] + 30]], 14, look.trim);
  if (top === "silk" && view !== "b") { line(g, [[mx - SW * 0.30, sh[1]], [mx + 6, sh[1] + 80], [mx + SW * 0.30, sh[1] - 4]], 22, look.trim ?? "#F4C02C"); line(g, [[mx + 6, sh[1] + 76], [hip[0] + 14, hip[1]]], 16, look.trim ?? "#F4C02C"); }
  if (top === "armor") { for (let j = 0; j < 5; j++) for (let i = -4; i <= 4; i++) { ell(g, mx + i * 34 + (j % 2) * 17, sh[1] + 60 + j * 34, 18, 18); g.lineWidth = 5; g.strokeStyle = shade(tc, -0.4); g.stroke(); } ell(g, mx, sh[1] + 84, 40, 40); paint(g, "#F4C02C", 8); }
  if (top === "coat" && view !== "b") { poly(g, [[mx - 34, sh[1] - 14], [mx + 34, sh[1] - 14], [mx + 4, sh[1] + 130]]); paint(g, "#FBF7EC", 8); line(g, [[mx + 4, sh[1] + 130], [hip[0] + 10, hip[1] + 20]], 8); for (const y of [165, 215]) { ell(g, mx + 22, sh[1] + y, 9, 9); g.fillStyle = "#E8C55A"; g.fill(); } }
  if (top === "shirt" && view !== "b") { line(g, [[mx, sh[1] + 4], [hip[0] + 8, hip[1] + 10]], 7); for (let j = 0; j < 4; j++) { ell(g, mx + 12, sh[1] + 46 + j * 44, 6, 6); g.fillStyle = INK; g.fill(); } line(g, [[mx - 44, sh[1] - 6], [mx, sh[1] + 30], [mx + 44, sh[1] - 6]], 9); }
  if (top === "kurta" && view !== "b") { line(g, [[mx, sh[1] + 6], [mx + lx * 0.4, sh[1] + 110]], 7); for (let j = 0; j < 3; j++) { ell(g, mx + 12, sh[1] + 36 + j * 34, 6, 6); g.fillStyle = look.trim ?? "#8A6A2A"; g.fill(); } }
  if (top === "plate") { // leather breastplate with steel plates over the coat
    poly(g, [[sh[0] - SW * 0.34, sh[1] + 10], [sh[0] + SW * 0.40, sh[1] + 6], [sh[0] + lx * 0.6 + SW * 0.34, sh[1] + TL * 0.86], [sh[0] + lx * 0.6 - SW * 0.32, sh[1] + TL * 0.90]]); paint(g, "#6B4226", 9);
    for (let j = 0; j < 3; j++) { const y = sh[1] + 78 + j * 50; poly(g, [[mx - SW * 0.34, y], [mx + SW * 0.30, y - 8], [mx + SW * 0.30, y + 28], [mx - SW * 0.34, y + 36]]); paint(g, j % 2 ? "#98A4B4" : "#B7C1CD", 7); for (const dx of [-0.26, 0.22]) { ell(g, mx + SW * dx, y + 14, 6, 6); g.fillStyle = INK; g.fill(); } }
  }
  if (top === "tunic" && view !== "b") { line(g, [[mx - SW * 0.34, sh[1]], [hip[0] + HW * 0.4, hip[1] - 10]], 34, "#5A3620"); line(g, [[mx, sh[1] - 8], [mx + 4, sh[1] + 70]], 8); ell(g, mx + SW * 0.02, sh[1] + TL * 0.46, 20, 20); paint(g, "#B7C1CD", 7); }
  if (top === "tee" && view !== "b") { ell(g, mx, sh[1] + 100, 36, 36); paint(g, look.trim ?? "#FFD23B", 7); }
  if (top === "bare" && view !== "b") { line(g, [[mx - 50, sh[1] + 92], [mx - 16, sh[1] + 110], [mx - 2, sh[1] + 94]], 5); line(g, [[mx + 4, sh[1] + 94], [mx + 20, sh[1] + 110], [mx + 52, sh[1] + 90]], 5); line(g, [[sh[0] - SW * 0.30, sh[1]], [hip[0] + HW * 0.30, hip[1] - 20]], 7, "#F3E9C8"); }
  if (top === "saree" && look.sari) {
    const a = [sh[0] - SW * 0.62, sh[1] - 22], b = [sh[0] + SW * 0.04, sh[1] - 22], d = [hip[0] + HW * 0.72, hip[1] + 22], e = [hip[0] - HW * 0.06, hip[1] + 48];
    poly(g, [a, b, d, e]); paint(g, look.lowerC, 9);
    line(g, [[b[0] - 6, b[1]], [d[0] - 8, d[1] - 6]], 20, edgeOf(look)); line(g, [[a[0] + 12, a[1]], [e[0] + 10, e[1] - 4]], 12, edgeOf(look));
    butis(g, look, [0.3, 0.52, 0.74].map((u) => [(a[0] + b[0]) / 2 + ((d[0] + e[0]) / 2 - (a[0] + b[0]) / 2) * u, (a[1] + b[1]) / 2 + ((d[1] + e[1]) / 2 - (a[1] + b[1]) / 2) * u]));
  } else if (top === "saree") { poly(g, [[sh[0] - SW * 0.55, sh[1] - 20], [sh[0] - SW * 0.10, sh[1] - 20], [hip[0] + HW * 0.65, hip[1] + 30], [hip[0] + HW * 0.1, hip[1] + 40]]); paint(g, look.lowerC, 9); line(g, [[sh[0] - SW * 0.10, sh[1] - 20], [hip[0] + HW * 0.62, hip[1] + 20]], 16, look.trim ?? "#F4C02C"); }
  g.restore(); torso(); g.lineWidth = OL; g.strokeStyle = INK; g.stroke();
  lowerGown();
  if (look.sari && top === "saree") sariTail(g, look, sh, hip, SW, HW, TL);
  if (top === "plate") for (const x of [sh[0] - SW * 0.38, sh[0] + SW * 0.40]) { ell(g, x, sh[1] + 20, 40, 30); paint(g, "#6B4226", 9); ell(g, x, sh[1] + 12, 16, 11); paint(g, "#B7C1CD", 6); }
  if (look.drape) for (const d of [-1, 1]) { // shawl over both shoulders, ends hanging in front
    const pts = [[sh[0] + d * SW * 0.20, sh[1] + 2], [sh[0] + lx * 0.5 + d * SW * 0.34, sh[1] + TL * 0.5], [hip[0] + d * HW * 0.42, hip[1] + 76]];
    tube(g, pts, 44, d > 0 ? look.drape : shade(look.drape, -0.08)); line(g, [[pts[2][0] - 22, pts[2][1] - 16], [pts[2][0] + 22, pts[2][1] - 16]], 11, look.trim ?? "#F4C02C");
  }
  if (look.shawl) { const pts = [[sh[0] - SW * 0.38, sh[1] + 2], [sh[0] + lx * 0.5 + 6, sh[1] + TL * 0.55], [hip[0] + HW * 0.34, hip[1] - 8]]; tube(g, pts, 50, look.shawl); line(g, pts, 9, look.trim ?? "#F4C02C"); tube(g, [[sh[0] - SW * 0.38, sh[1] + 2], [sh[0] - SW * 0.52, sh[1] + 110], [sh[0] - SW * 0.54, sh[1] + 215]], 40, look.shawl); }
  if (look.sash) { tube(g, [[hip[0] - HW * 0.46, hip[1] - 14], [hip[0], hip[1] - 2], [hip[0] + HW * 0.46, hip[1] - 14]], 30, look.sash); tube(g, [[hip[0] + 20, hip[1] + 2], [hip[0] + 34, hip[1] + 60], [hip[0] + 30, hip[1] + 120]], 24, look.sash); }
  if (look.necklace && view !== "b") { line(g, [[mx - 52, sh[1] + 4], [mx, sh[1] + 78], [mx + 52, sh[1] + 2]], 18); line(g, [[mx - 52, sh[1] + 4], [mx, sh[1] + 78], [mx + 52, sh[1] + 2]], 10, "#F4C02C"); ell(g, mx, sh[1] + 56, 17, 20); paint(g, look.pendant ?? "#D4232F", 7); }
  if (look.sword) { // curved sword in its scabbard at the hip
    const a = [hip[0] - HW * 0.24, hip[1] - 4], b = [hip[0] - HW * 0.78, hip[1] + 104], c = [hip[0] - HW * 1.42, hip[1] + 138];
    const sc = () => { g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(b[0], b[1], c[0], c[1]); };
    sc(); g.lineWidth = 40; g.strokeStyle = INK; g.lineCap = "round"; g.stroke(); sc(); g.lineWidth = 23; g.strokeStyle = "#5A2A1E"; g.stroke();
    ell(g, c[0], c[1], 13, 13); paint(g, "#B98E3C", 6);
    if (p.armN[4] !== "sword" && p.armF[4] !== "sword") { tube(g, [a, [a[0] + 26, a[1] - 54]], 19, "#3A2418", 7); line(g, [[a[0] - 26, a[1] - 14], [a[0] + 28, a[1] + 12]], 22); line(g, [[a[0] - 24, a[1] - 13], [a[0] + 26, a[1] + 11]], 11, "#E0B040"); ell(g, a[0] + 30, a[1] - 62, 15, 15); paint(g, "#E0B040", 7); }
  }
  if (look.beads && view !== "b") for (let k = 0; k < look.beads; k++) { // tulsi bead strings (not seen from behind)
    const deep = 56 + k * 38, half = 42 + k * 11;
    for (let i = 0; i <= 12; i++) { const u = i / 12; ell(g, mx - half + 2 * half * u, sh[1] + 2 + Math.sin(u * Math.PI) * deep, 10, 10); paint(g, "#C58A4E", 5); }
  }
  if (look.steth && view !== "b") { // stethoscope: two tubes from the neck, chest piece on one side
    const tubes = [[[mx - 40, sh[1] - 2], [mx - 46, sh[1] + 70], [mx - 20, sh[1] + 112]], [[mx + 40, sh[1] - 2], [mx + 48, sh[1] + 84], [mx + 40, sh[1] + 140]]];
    for (const pts of tubes) { line(g, pts, 19); line(g, pts, 9, "#3D4A57"); }
    ell(g, mx + 40, sh[1] + 150, 21, 21); paint(g, "#C9D2DC", 7); ell(g, mx - 20, sh[1] + 114, 9, 9); paint(g, "#C9D2DC", 5);
  }
  if (look.garland) { for (let i = 0; i <= 14; i++) { const a = (i / 14) * Math.PI; ell(g, mx - Math.cos(a) * SW * 0.34, sh[1] + 4 + Math.sin(a) * TL * 0.72, 19, 19); paint(g, i % 2 ? "#FF9A1F" : "#FFD23B", 6); } }

  const headX = hx + Math.sin(p.tilt) * look.hh * 0.45;
  if (drum && !drum.loose) strap(g, dx0, dy0, drum.tilt, sh);
  inInk(g, look, () => head(g, look, face, headX, hy, view, t));
  let bundle = null;
  if (view !== "b") drawDrum();
  if (p.bundle) { bundle = [(aN.wrist[0] + aF.wrist[0]) / 2 + (p.bundle.x ?? 0), (aN.wrist[1] + aF.wrist[1]) / 2 - 40 + (p.bundle.y ?? 0)]; clothBundle(g, bundle[0], bundle[1], p.glow ?? 1); }
  if (p.farFront) drawArm(aF, true);
  if (look.shield && !shieldRaised) drawShield([aF.wrist[0] + 14, aF.wrist[1] - 6]);
  drawArm(aN, false);
  if (p.headPot) prop(g, "pot", [hx, hy - look.hh * 0.62], 0, t);
  const at_ = (a) => [a.wrist[0] + Math.cos(a.ang) * 34 - CX, GY - (a.wrist[1] + Math.sin(a.ang) * 34)];
  const lit = bundle ? { x: bundle[0] - CX, y: GY - bundle[1], r: 170, k: p.glow ?? 1 } : drum && glowK > 0 && view !== "b" ? { x: dx0 - CX, y: GY - dy0, r: 240, k: glowK } : null;
  return { N: at_(aN), F: at_(aF), head: [headX - CX, GY - hy], glow: lit };
}
