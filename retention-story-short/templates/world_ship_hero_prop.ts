// 1902: a cross-section steamship, the Jaipur palace on one side, the London hall on the other. Open towards the camera.
import * as THREE from "three";
import { Batch, lam } from "./build";
import { ctex } from "./paint";
import { NOINK } from "./ink";
import { DECK, HOLD, PAL, LON, OPR, SHRINE, GALLEY, JARX } from "./terrain";
import { W as B, smooth } from "./story";
import { G, mottle, specks, weather, corners, shaft, pool, grain, bricks as paintBricks, planks, checks, cobbles, damask, shade } from "./artkit";

const TAU = Math.PI * 2;
const box = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
const cyl = (r0: number, r1: number, h: number, n = 16) => new THREE.CylinderGeometry(r1, r0, h, n).translate(0, h / 2, 0);
const col = (key: string, color: string) => lam(key, () => ({ color }));
/** painted wall: base colour + a pattern painted per set */
const wallTex = (key: string, base: string, draw: (g: CanvasRenderingContext2D, S: number) => void) => { const t = ctex(key, 1024, 1024, (g) => { g.fillStyle = base; g.fillRect(0, 0, 1024, 1024); draw(g, 1024); }); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const stripes = (c: string, n: number) => (g: CanvasRenderingContext2D, S: number) => { g.fillStyle = c; for (let i = 0; i < n; i += 2) g.fillRect((i * S) / n, 0, S / n, S); };
const tiles = (a: string, b: string, n: number) => (g: CanvasRenderingContext2D, S: number) => { const s = S / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = (i + j) % 2 ? a : b; g.fillRect(i * s, j * s, s, s); } };
const bricks = (c: string, m: string) => (g: CanvasRenderingContext2D, S: number) => { g.fillStyle = m; g.fillRect(0, 0, S, S); const h = S / 16, w = S / 8; for (let r = 0; r < 16; r++) for (let i = -1; i < 9; i++) { g.fillStyle = c; g.globalAlpha = 0.86 + ((r * 7 + i * 13) % 5) * 0.03; g.fillRect(i * w + (r % 2) * w * 0.5 + 3, r * h + 3, w - 6, h - 6); } g.globalAlpha = 1; };
const planks2 = (a: string, b: string) => (g: CanvasRenderingContext2D, S: number) => { const n = 8; for (let i = 0; i < n; i++) { g.fillStyle = i % 2 ? a : b; g.fillRect(0, (i * S) / n, S, S / n - 4); } };

const windowOn = (b: Batch, x: number, y: number, z: number, w: number, h: number, sky = "#a9d4f2") => {
  const t = col("winTrim", "#f6f1e4"), s = col("winSky" + sky, sky);
  b.add(box(x - w / 2, x + w / 2, y, y + h, z, z + 0.04), s);
  b.add(box(x - w / 2 - 0.08, x + w / 2 + 0.08, y - 0.08, y, z, z + 0.1), t); b.add(box(x - w / 2 - 0.08, x + w / 2 + 0.08, y + h, y + h + 0.08, z, z + 0.1), t);
  for (const s2 of [-1, 1]) b.add(box(x + (s2 * w) / 2 - 0.05, x + (s2 * w) / 2 + 0.05, y, y + h, z, z + 0.1), t);
  b.add(box(x - 0.03, x + 0.03, y, y + h, z, z + 0.08), t); b.add(box(x - w / 2, x + w / 2, y + h / 2 - 0.03, y + h / 2 + 0.03, z, z + 0.08), t);
};

const plane = (w: number, h: number) => new THREE.PlaneGeometry(w, h);
/** back wall + floor + side walls of one open-fronted bay; each surface is painted for this bay, with its light baked in */
const bay = (R: THREE.Object3D, key: string, x: number, y: number, w: number, h: number, rx: number, fx: number, wall: (g: G, r: () => number, W: number, H: number) => void, floor: (g: G, r: () => number, W: number, H: number) => void) => {
  const b = new Batch(), zb = -4, zf = 6.8, hw = w / 2, WW = 2048, WH = Math.min(2048, Math.round(WW * (h * rx) / w)), FH = 1024;
  // painted at 2x with the same strokes, then a 1:1 grain pass: stays crisp close to a wide lens
  const hi = (paint: (g: G, r: () => number, W: number, H: number) => void, W: number, H: number) => (g: G, r: () => number) => { g.save(); g.scale(2, 2); paint(g, r, W, H); g.restore(); grain(g, r, W * 2, H * 2); };
  const wt = ctex("W" + key, WW * 2, WH * 2, hi(wall, WW, WH)), ft = ctex("F" + key, WW * 2, FH * 2, hi(floor, WW, FH));
  wt.repeat.set(rx, 1); ft.repeat.set(fx, fx * ((zf - zb) / w) * 2);
  const wm = lam("w" + key, () => ({ map: wt })), fm = lam("f" + key, () => ({ map: ft }));
  b.add(plane(w, zf - zb).rotateX(-Math.PI / 2).translate(x, y + 0.01, (zb + zf) / 2), fm);
  b.add(plane(w, h).translate(x, y + h / 2, zb), wm);
  b.add(plane(zf - zb, h).rotateY(Math.PI / 2).translate(x - hw, y + h / 2, (zb + zf) / 2), wm);
  b.add(plane(zf - zb, h).rotateY(-Math.PI / 2).translate(x + hw, y + h / 2, (zb + zf) / 2), wm);
  b.build(R, false);
};

const PI = Math.PI;
/** the hero prop: a lathe-turned silver jar, about as tall as a man, with engraved bands and painted reflections */
const jarTex = () => ctex("jarSilver", 2048, 1024, (g, r) => {
  const q = g.createLinearGradient(0, 0, 2048, 0); const st = [[0, "#6e7680"], [0.08, "#f4f6f8"], [0.16, "#9aa2ac"], [0.3, "#d8dde2"], [0.36, "#59616c"], [0.5, "#c6ccd4"], [0.58, "#fbfcfd"], [0.66, "#868e98"], [0.82, "#dfe3e8"], [0.92, "#5e6670"], [1, "#6e7680"]] as const;
  st.forEach(([o, c]) => q.addColorStop(o, c)); g.fillStyle = q; g.fillRect(0, 0, 2048, 1024);
  const v = g.createLinearGradient(0, 0, 0, 1024); v.addColorStop(0, "rgba(255,255,255,0.28)"); v.addColorStop(0.5, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(16,20,34,0.5)"); g.fillStyle = v; g.fillRect(0, 0, 2048, 1024);
  const band = (y: number, h: number) => { g.fillStyle = "rgba(30,34,46,0.62)"; g.fillRect(0, y, 2048, 4); g.fillRect(0, y + h, 2048, 4); g.fillStyle = "rgba(255,255,255,0.5)"; g.fillRect(0, y + 5, 2048, 2); };
  band(150, 90); band(470, 200); band(830, 80);
  g.strokeStyle = "rgba(30,34,46,0.7)"; g.lineWidth = 5; for (let i = 0; i < 32; i++) { const x = i * 64 + 32; g.beginPath(); g.moveTo(x - 26, 660); g.quadraticCurveTo(x - 24, 540, x, 490); g.quadraticCurveTo(x + 24, 540, x + 26, 660); g.stroke(); g.beginPath(); g.moveTo(x - 12, 660); g.quadraticCurveTo(x - 10, 590, x, 550); g.quadraticCurveTo(x + 10, 590, x + 12, 660); g.stroke(); }
  for (let i = 0; i < 80; i++) { g.fillStyle = "rgba(30,34,46,0.6)"; g.beginPath(); g.arc(i * 26 + 12, 195, 7, 0, 7); g.fill(); g.fillStyle = "rgba(255,255,255,0.6)"; g.beginPath(); g.arc(i * 26 + 10, 193, 2.5, 0, 7); g.fill(); }
  for (let i = 0; i < 44; i++) { g.strokeStyle = "rgba(30,34,46,0.6)"; g.lineWidth = 4; g.beginPath(); g.arc(i * 47 + 20, 870, 15, 0, 7); g.stroke(); }
  specks(g, r, 2048, 1024, 1500, "#20242e", 2, 0.16);
});
const makeJar = () => {
  const p: [number, number][] = [[0, 0], [0.46, 0], [0.5, 0.05], [0.42, 0.13], [0.6, 0.34], [0.8, 0.66], [0.86, 0.92], [0.8, 1.14], [0.62, 1.3], [0.4, 1.38], [0.3, 1.42], [0.31, 1.46], [0.42, 1.5], [0.46, 1.54], [0.42, 1.58], [0.2, 1.62], [0.12, 1.68], [0.14, 1.72], [0.09, 1.78], [0, 1.82]];
  const geo = new THREE.LatheGeometry(p.map(([x, y]) => new THREE.Vector2(x, y)), 64);
  const m = lam("jarM", () => ({ map: jarTex() })), jar = new THREE.Group(), body = new THREE.Mesh(geo, m); body.castShadow = true; jar.add(body);
  for (const s of [-1, 1]) { const h = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.05, 12, 24), m); h.position.set(s * 0.72, 1.32, 0); h.rotation.y = 0; h.castShadow = true; jar.add(h); }
  return jar;
};
const paintWall = (fn: (g: G, r: () => number, W: number, H: number) => void, base: string) => (g: G, r: () => number, W: number, H: number) => { g.fillStyle = base; g.fillRect(0, 0, W, H); fn(g, r, W, H); };
export type Sets = { animate: (f: number) => void };
export function buildTown(R: THREE.Object3D): Sets {
  // ---- painted surfaces
  const deckWall = paintWall((g, r, W, H) => { const s = g.createLinearGradient(0, 0, 0, H * 0.72); s.addColorStop(0, "#3f8fd8"); s.addColorStop(1, "#d4ecf4"); g.fillStyle = s; g.fillRect(0, 0, W, H * 0.72);
    g.fillStyle = "#fff"; for (let i = 0; i < 16; i++) { const x = r() * W, y = H * (0.12 + r() * 0.4), w = 70 + r() * 150; g.globalAlpha = 0.75; for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(x + k * w * 0.3, y + (k % 2) * 12, w * 0.3, w * 0.13, 0, 0, 7); g.fill(); } } g.globalAlpha = 1;
    const q = g.createLinearGradient(0, H * 0.72, 0, H); q.addColorStop(0, "#2f86b8"); q.addColorStop(1, "#14507c"); g.fillStyle = q; g.fillRect(0, H * 0.72, W, H * 0.28); for (let i = 0; i < 600; i++) { g.strokeStyle = `rgba(226,246,250,${0.15 + r() * 0.4})`; g.lineWidth = 2; const x = r() * W, y = H * (0.73 + r() * 0.27), w = 20 + r() * 60; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + w / 2, y - 7, x + w, y); g.stroke(); } }, "#3f8fd8");
  const deckFloor = (g: G, r: () => number, W: number, H: number) => { planks(g, r, W, H, 16, ["#b78a5a", "#a87a4e", "#c29664", "#9a6e46"]); mottle(g, r, W, H, ["rgb(70,46,30)", "rgb(210,170,120)"], 0.8); specks(g, r, W, H, 900, "#2a1c12"); };
  const holdWall = paintWall((g, r, W, H) => { for (let y = 0; y < H; y += 170) { g.fillStyle = shade("#6a5a50", (r() - 0.5) * 30); g.fillRect(0, y, W, 166); } mottle(g, r, W, H, ["rgb(70,50,44)", "rgb(120,90,70)", "rgb(50,60,70)"], 1.5); for (let y = 0; y < H; y += 170) { g.fillStyle = "rgba(15,12,14,0.6)"; g.fillRect(0, y + 164, W, 7); for (let x = 20; x < W; x += 62) { g.fillStyle = "#3a3232"; g.beginPath(); g.arc(x, y + 14, 9, 0, 7); g.arc(x, y + 150, 9, 0, 7); g.fill(); g.fillStyle = "rgba(255,240,220,0.3)"; g.beginPath(); g.arc(x - 2, y + 12, 3, 0, 7); g.arc(x - 2, y + 148, 3, 0, 7); g.fill(); } } weather(g, r, W, H, 70, 0.26, "rgb(30,18,14)"); specks(g, r, W, H, 2200, "#1a1210"); for (const x of [W * 0.2, W * 0.5, W * 0.8]) pool(g, x, H * 0.25, W * 0.2, "rgb(255,190,110)", 0.4); corners(g, W, H, 0.42); }, "#6a5a50");
  const holdFloor = (g: G, r: () => number, W: number, H: number) => { planks(g, r, W, H, 12, ["#5e4634", "#6a5040", "#50402e"]); mottle(g, r, W, H, ["rgb(30,20,16)", "rgb(130,100,70)"], 0.9); };
  const cabinWall = paintWall((g, r, W, H) => { planks(g, r, W, H, 9, ["#8a5c34", "#7c5230", "#946440"]); mottle(g, r, W, H, ["rgb(60,34,20)", "rgb(180,130,80)"], 1); const wy = H * 0.1; g.fillStyle = "#3e2616"; g.fillRect(0, wy, W, 14); g.fillStyle = "#c9a24a"; g.fillRect(0, wy + 14, W, 6); weather(g, r, W, H, 20, 0.12); corners(g, W, H, 0.5); }, "#8a5c34");
  const shrineFloor = (g: G, r: () => number, W: number, H: number) => { planks(g, r, W, H, 11, ["#74482c", "#6a4028", "#804e30"]); mottle(g, r, W, H, ["rgb(40,20,14)", "rgb(190,130,70)"], 0.9); pool(g, W * 0.35, H * 0.3, W * 0.3, "rgb(255,180,90)", 0.45); };
  const galleyWall = paintWall((g, r, W, H) => { const wy = H * 0.5; g.fillStyle = "#d8ccb4"; g.fillRect(0, 0, W, wy); mottle(g, r, W, wy, ["rgb(190,170,134)", "rgb(236,224,200)"], 1.2); g.save(); g.translate(0, wy); checks(g, r, W, H - wy, 28, "#e8dcc4", "#7fa6a2", "#8c8474"); g.restore(); g.fillStyle = "#6a4a30"; g.fillRect(0, wy - 8, W, 16); weather(g, r, W, H, 26, 0.14); specks(g, r, W, H, 1400, "#2e2622"); corners(g, W, H, 0.42); }, "#d8ccb4");
  const galleyFloor = (g: G, r: () => number, W: number, H: number) => { checks(g, r, W, H, 22, "#b0a08a", "#7c6c5c", "#4a4238"); mottle(g, r, W, H, ["rgb(60,50,44)", "rgb(190,170,150)"], 0.8); };
  const palaceWall = paintWall((g, r, W, H) => { mottle(g, r, W, H, ["rgb(200,120,110)", "rgb(236,170,150)", "rgb(180,100,110)", "rgb(240,190,150)"], 1.5);
    const n = 3, aw = W / n; for (let i = 0; i < n; i++) { const x = i * aw, cx = x + aw / 2, top = H * 0.16, by = H * 0.8, w = aw * 0.36;
      g.fillStyle = "#f4e4c8"; g.beginPath(); g.moveTo(cx - w - 22, by); g.lineTo(cx - w - 22, top + 150); g.quadraticCurveTo(cx - w - 22, top + 40, cx, top - 34); g.quadraticCurveTo(cx + w + 22, top + 40, cx + w + 22, top + 150); g.lineTo(cx + w + 22, by); g.closePath(); g.fill();
      const q = g.createLinearGradient(0, top, 0, by); q.addColorStop(0, "#7ec0e8"); q.addColorStop(1, "#f4e2b8"); g.fillStyle = q; g.beginPath(); g.moveTo(cx - w, by); g.lineTo(cx - w, top + 150); g.quadraticCurveTo(cx - w, top + 60, cx, top); g.quadraticCurveTo(cx + w, top + 60, cx + w, top + 150); g.lineTo(cx + w, by); g.closePath(); g.fill(); g.save(); g.clip(); g.strokeStyle = "rgba(120,60,50,0.75)"; g.lineWidth = 7; for (let k = -40; k < 40; k++) { g.beginPath(); g.moveTo(cx + k * 40, top); g.lineTo(cx + k * 40 + 800, by); g.moveTo(cx + k * 40, top); g.lineTo(cx + k * 40 - 800, by); g.stroke(); } g.restore();
      for (let k = 0; k < 7; k++) { g.fillStyle = "#c8574e"; g.beginPath(); g.arc(cx + (k - 3) * 54, top - 60 - 26 * (3 - Math.abs(k - 3)) * 0.4, 13, 0, 7); g.fill(); } }
    g.fillStyle = "#e8d4b0"; g.fillRect(0, H * 0.04, W, 22); g.fillStyle = "#b45a4c"; for (let i = 0; i < 60; i++) { g.beginPath(); g.moveTo(i * W / 60, H * 0.07); g.lineTo((i + 0.5) * W / 60, H * 0.07 + 26); g.lineTo((i + 1) * W / 60, H * 0.07); g.fill(); }
    g.fillStyle = "#e8d4b0"; g.fillRect(0, H * 0.8, W, H * 0.2); for (let i = 0; i < 18; i++) { g.strokeStyle = "#b45a4c"; g.lineWidth = 5; g.strokeRect(i * W / 18 + 8, H * 0.84, W / 18 - 16, H * 0.12); } weather(g, r, W, H, 42, 0.14); specks(g, r, W, H, 2200, "#5e2c2c"); corners(g, W, H, 0.34); }, "#d88a7a");
  const palaceFloor = (g: G, r: () => number, W: number, H: number) => { checks(g, r, W, H, 22, "#f0e4cc", "#d8a890", "#a87060"); mottle(g, r, W, H, ["rgb(190,130,110)", "rgb(250,240,220)"], 0.8); };
  const hallWall = paintWall((g, r, W, H) => { damask(g, r, W, H, 16, "#7a3a38", "#8e5048"); mottle(g, r, W, H, ["rgb(96,44,44)", "rgb(150,84,70)", "rgb(84,44,60)"], 1.4);
    for (let i = 0; i <= 6; i++) { const x = i * (W / 6) - 44; g.fillStyle = "#e6d2a8"; g.fillRect(x, 0, 88, H); g.fillStyle = "rgba(90,60,30,0.4)"; for (let k = 0; k < 4; k++) g.fillRect(x + 12 + k * 20, 60, 7, H - 120); g.fillStyle = "#c9a24a"; g.fillRect(x - 16, H * 0.1, 120, 26); g.fillRect(x - 16, H * 0.88, 120, 26); }
    g.fillStyle = "#3a2018"; g.fillRect(0, H * 0.88, W, H * 0.12); g.fillStyle = "#c9a24a"; g.fillRect(0, H * 0.87, W, 12); weather(g, r, W, H, 30, 0.1); specks(g, r, W, H, 1600, "#2a0e10"); corners(g, W, H, 0.45); }, "#7a3a38");
  const hallFloor = (g: G, r: () => number, W: number, H: number) => { planks(g, r, W, H, 14, ["#7a4a2c", "#6a3e24", "#8a5634"]); mottle(g, r, W, H, ["rgb(40,20,14)", "rgb(190,130,80)"], 0.8); };
  bay(R, "deck", 0, DECK, 34, 13, 1, 1.4, deckWall, deckFloor);
  bay(R, "hold", 0, HOLD, 32, 6, 1, 1.2, holdWall, holdFloor);
  bay(R, "shrine", SHRINE, 0, 15, 6.2, 1, 1, cabinWall, shrineFloor);
  bay(R, "galley", GALLEY, 0, 17, 6.2, 1, 1, galleyWall, galleyFloor);
  bay(R, "palace", PAL, 0, 24, 9, 1, 1, palaceWall, palaceFloor);
  bay(R, "hall", LON, 0, 26, 9, 1, 1, hallWall, hallFloor);
  const oprWall = paintWall((g, r, W, H) => { damask(g, r, W, H, 12, "#9fb8c8", "#8aa6b8"); mottle(g, r, W, H, ["rgb(130,160,176)", "rgb(190,206,214)", "rgb(120,130,160)"], 1.2);
    const wy = H * 0.66; g.save(); g.translate(0, wy); planks(g, r, W, H - wy, 1, ["#e8dcc4", "#dccfb6"]); g.restore(); for (let i = 0; i < 6; i++) { g.strokeStyle = "#b8a884"; g.lineWidth = 7; g.strokeRect(i * W / 6 + 20, wy + 30, W / 6 - 40, H - wy - 70); } g.fillStyle = "#c9a24a"; g.fillRect(0, wy - 12, W, 14);
    const wx = W * 0.56, wT = H * 0.1, ww = W * 0.24, wh = H * 0.46; const q = g.createLinearGradient(0, wT, 0, wT + wh); q.addColorStop(0, "#9fd0ee"); q.addColorStop(1, "#e8f2e8"); g.fillStyle = q; g.fillRect(wx, wT, ww, wh); g.strokeStyle = "#f4ead2"; g.lineWidth = 18; g.strokeRect(wx, wT, ww, wh); g.lineWidth = 9; g.beginPath(); g.moveTo(wx + ww / 2, wT); g.lineTo(wx + ww / 2, wT + wh); g.moveTo(wx, wT + wh / 2); g.lineTo(wx + ww, wT + wh / 2); g.stroke();
    for (const [x0, x1] of [[wx - 110, wx + 26], [wx + ww - 26, wx + ww + 110]] as const) { g.fillStyle = "#a01c28"; g.fillRect(x0, wT - 40, x1 - x0, wh + 110); g.fillStyle = "rgba(60,8,14,0.45)"; for (let k = 0; k < 5; k++) g.fillRect(x0 + 12 + k * 26, wT - 40, 9, wh + 110); } g.fillStyle = "#c9a24a"; g.fillRect(wx - 130, wT - 54, ww + 260, 18);
    const pf = W * 0.14; g.fillStyle = "#c9a24a"; g.fillRect(pf, H * 0.16, W * 0.2, H * 0.3); g.fillStyle = "#54708a"; g.fillRect(pf + 22, H * 0.16 + 22, W * 0.2 - 44, H * 0.3 - 44); g.fillStyle = "#e8d8a8"; g.beginPath(); g.ellipse(pf + W * 0.1, H * 0.34, 90, 30, 0, 0, 7); g.fill();
    weather(g, r, W, H, 22, 0.1); specks(g, r, W, H, 1400, "#2c3440"); corners(g, W, H, 0.42); }, "#9fb8c8");
  bay(R, "opr", OPR, 0, 16, 6.2, 1, 1, oprWall, hallFloor);
  // ---- hull
  const dec = new Batch(), iron = col("iron", "#2b2d33"), gold = col("gold", "#c9a24a"), cream = col("cream", "#f3ead2"), red = col("red", "#b3202a"), blue = col("blue", "#2f6fb0"), wood = col("wood", "#8a5a34"), wood2 = col("wood2", "#b78a5a"), brass = col("brass", "#c98f3c"), white = col("white", "#f4f0e6"), black = col("funnelB", "#22232a"), flame = new THREE.MeshBasicMaterial({ color: "#ffd884" });
  const mapped = (key: string, W: number, H: number, rx: number, ry: number, p: (g: G, r: () => number) => void) => { const q = ctex(key, W, H, (g, r) => { p(g, r); grain(g, r, W, H); }); q.repeat.set(rx, ry); return lam("m" + key, () => ({ map: q })); };
  const hull = mapped("pHull", 2048, 512, 2, 1, (g, r) => { g.fillStyle = "#1e2a44"; g.fillRect(0, 0, 2048, 512); g.fillStyle = "#b3302a"; g.fillRect(0, 300, 2048, 212); g.fillStyle = "#e8dcc0"; g.fillRect(0, 288, 2048, 14); mottle(g, r, 2048, 512, ["rgb(20,24,40)", "rgb(120,60,50)"], 1); for (let y = 30; y < 512; y += 60) for (let x = 10; x < 2048; x += 42) { g.fillStyle = "rgba(10,10,16,0.6)"; g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); } weather(g, r, 2048, 512, 40, 0.24); });
  const crateM = mapped("pCrate", 512, 512, 1, 1, (g, r) => { planks(g, r, 512, 512, 6, ["#a87c50", "#946c44", "#b88a58"]); g.strokeStyle = "#5a3c24"; g.lineWidth = 26; g.strokeRect(13, 13, 486, 486); g.beginPath(); g.moveTo(20, 20); g.lineTo(492, 492); g.stroke(); });
  const slab = new Batch(); slab.add(box(-17, 17, -0.4, 0, -4, 6.8), hull); slab.add(box(-17, 17, 6.2, DECK, -4, 6.8), hull); slab.add(box(-18, 18, HOLD - 2.1, HOLD, -4, 6.8), hull);
  // ceilings: slabs must not cast shadows, or every room below goes purple
  slab.add(box(PAL - 12, PAL + 12, 9, 9.3, -4, 6.8), mapped("pPalC", 1024, 256, 2, 1, (g, r) => { g.fillStyle = "#e8d4b0"; g.fillRect(0, 0, 1024, 256); mottle(g, r, 1024, 256, ["rgb(190,150,120)", "rgb(240,226,196)"], 1.2); })); slab.add(box(OPR - 8, OPR + 8, 6.2, 6.5, -4, 6.8), mapped("pOprC", 512, 256, 2, 1, (g, r) => { g.fillStyle = "#e6dcc4"; g.fillRect(0, 0, 512, 256); mottle(g, r, 512, 256, ["rgb(190,170,140)", "rgb(240,230,206)"], 1); }));
  slab.add(box(LON - 13, LON + 13, 9, 9.3, -4, 6.8), mapped("pHallC", 1024, 256, 2, 1, (g, r) => { g.fillStyle = "#cdb892"; g.fillRect(0, 0, 1024, 256); mottle(g, r, 1024, 256, ["rgb(170,140,100)", "rgb(230,214,180)"], 1.2); g.strokeStyle = "#8c6a3c"; g.lineWidth = 8; for (let i = 0; i < 6; i++) g.strokeRect(i * 170 + 12, 20, 150, 216); }));
  slab.build(R, false);
  // sea, far below the cut-away so the camera can step past the hull
  const sea = ctex("sea", 1024, 1024, (g, r) => { g.fillStyle = "#1e6a9e"; g.fillRect(0, 0, 1024, 1024); mottle(g, r, 1024, 1024, ["rgb(20,80,130)", "rgb(60,150,180)", "rgb(16,60,110)"], 1.6); for (let i = 0; i < 1100; i++) { g.strokeStyle = `rgba(226,246,250,${0.12 + r() * 0.34})`; g.lineWidth = 2.5; const x = r() * 1024, y = r() * 1024, w = 18 + r() * 40; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + w / 2, y - 7, x + w, y); g.stroke(); } }); sea.repeat.set(30, 30);
  dec.add(plane(1600, 1600).rotateX(-PI / 2).translate(0, HOLD - 2, 0), lam("seaM", () => ({ map: sea })));
  // ---- deck: funnel, mast, boom, rails, lifeboat, rope, hatch
  dec.add(cyl(1.0, 1.0, 5.4).translate(-9.5, DECK, -2.6), red); dec.add(cyl(1.03, 1.03, 1.1).translate(-9.5, DECK + 4.3, -2.6), black); dec.add(cyl(1.05, 1.05, 0.2).translate(-9.5, DECK + 3.9, -2.6), gold);
  dec.add(cyl(0.2, 0.13, 13).translate(4.5, DECK, -2.2), wood); dec.add(cyl(0.08, 0.05, 7).rotateZ(PI / 2.5).translate(4.5, DECK + 4.2, -1.2), wood);
  dec.add(box(-17, 17, DECK + 1.0, DECK + 1.1, -3.7, -3.6), white); dec.add(box(-17, 17, DECK + 0.5, DECK + 0.56, -3.7, -3.62), white); for (let i = 0; i < 36; i++) dec.add(box(-17 + i, -16.92 + i, DECK, DECK + 1.04, -3.7, -3.62), white);
  dec.add(box(JARX - 1.2, JARX + 1.2, DECK + 0.015, DECK + 0.03, -1.1, 1.1), col("hatch", "#14100e")); for (const [a, b] of [[-1.3, -1.1], [1.1, 1.3]] as const) { dec.add(box(JARX + a, JARX + b, DECK, DECK + 0.3, -1.3, 1.3), wood); dec.add(box(JARX - 1.3, JARX + 1.3, DECK, DECK + 0.3, a, b), wood); }
  dec.add(new THREE.SphereGeometry(1.1, 18, 12).scale(2.4, 0.44, 0.9).translate(10, DECK + 2.3, -3), white); dec.add(box(8, 8.1, DECK, DECK + 2.3, -3.2, -3.0), iron); dec.add(box(12, 12.1, DECK, DECK + 2.3, -3.2, -3.0), iron);
  for (let i = 0; i < 6; i++) { dec.add(new THREE.TorusGeometry(0.3 + i * 0.015, 0.05, 8, 18).rotateX(PI / 2).translate(-3.4, DECK + 0.05 + i * 0.08, 2.0), col("rope", "#c9b07a")); }
  dec.add(box(-6.6, -5.6, DECK, DECK + 1, 0.4, 1.4), crateM); dec.add(box(-6.2, -5.4, DECK + 1, DECK + 1.7, 0.5, 1.3), crateM); dec.add(cyl(0.34, 0.38, 0.95).translate(9, DECK, 2), wood2);
  // ---- hold: frames, crates, lamps, ropes
  for (let i = 0; i < 8; i++) { const x = -14 + i * 4; dec.add(box(x - 0.2, x + 0.2, HOLD, -0.4, -3.98, -3.6), col("frame", "#3e3438")); dec.add(box(x + 1.2, x + 1.34, HOLD + 4.2, HOLD + 4.7, -3.9, -3.7), iron); dec.add(new THREE.SphereGeometry(0.17, 12, 8).translate(x + 1.27, HOLD + 4.1, -3.6), flame); }
  for (const [x, z, s] of [[-13, -2.6, 1.1], [-11.6, -1.2, 0.9], [13, -2.4, 1.2], [11.4, -1, 0.9], [-12.4, -2.5, 0.8]] as const) dec.add(box(x - s / 2, x + s / 2, HOLD + (x === -12.4 ? 1.1 : 0), HOLD + s + (x === -12.4 ? 1.1 : 0), z - s / 2, z + s / 2), crateM);
  // ---- shrine cabin: closed shrine with garlands and lamps; the deity is never shown
  { const x = SHRINE; dec.add(box(x - 1.5, x + 1.5, 0, 0.9, -3.9, -2.8), col("sb", "#7c2f28")); dec.add(box(x - 1.3, x + 1.3, 0.9, 3.1, -3.8, -2.9), wood); dec.add(box(x - 1.2, x - 0.02, 1.0, 3.0, -2.9, -2.86), col("sd", "#c9a24a")); dec.add(box(x + 0.02, x + 1.2, 1.0, 3.0, -2.9, -2.86), col("sd", "#c9a24a")); dec.add(new THREE.ConeGeometry(1.6, 1.1, 4).rotateY(PI / 4).translate(x, 3.6, -3.35), red); dec.add(new THREE.SphereGeometry(0.16, 12, 8).translate(x, 4.25, -3.35), gold);
    for (let i = 0; i < 26; i++) { const u = i / 25, gx = x - 1.45 + u * 2.9, gy = 2.3 + 0.75 * (2 * Math.abs(u - 0.5)) ** 2; dec.add(new THREE.SphereGeometry(0.1, 8, 6).translate(gx, gy, -2.78), col(i % 2 ? "mar1" : "mar2", i % 2 ? "#f29a1e" : "#f6c42a")); }
    for (const s of [-1, 1]) { dec.add(cyl(0.12, 0.06, 0.8).translate(x + s * 1.1, 0.9, -2.75), brass); dec.add(new THREE.SphereGeometry(0.1, 10, 8).scale(0.7, 1.4, 0.7).translate(x + s * 1.1, 1.82, -2.75), flame); }
    dec.add(new THREE.CircleGeometry(2.4, 48).rotateX(-PI / 2).translate(x, 0.03, -0.9), mapped("pRug", 1024, 1024, 1, 1, (g, r) => { const c = 512; for (const [rad, col2] of [[512, "#7c2f28"], [470, "#e0b84a"], [440, "#28405c"], [300, "#8e3a30"], [150, "#e0b84a"], [120, "#7c2f28"]] as const) { g.fillStyle = col2; g.beginPath(); g.arc(c, c, rad, 0, 7); g.fill(); } g.fillStyle = "#f2c14e"; for (let i = 0; i < 24; i++) { const a = (i / 24) * 6.283; g.save(); g.translate(c + Math.cos(a) * 370, c + Math.sin(a) * 370); g.rotate(a); g.beginPath(); g.ellipse(0, 0, 44, 15, 0, 0, 7); g.fill(); g.restore(); } mottle(g, r, 1024, 1024, ["rgb(40,20,20)", "rgb(200,160,110)"], 0.8); })); }
  // ---- galley: range, shelf of brass, pots, table
  { const x = GALLEY; dec.add(box(x - 7, x - 2.4, 0, 1.0, -3.9, -2.9), iron); dec.add(box(x - 7.04, x - 2.36, 1.0, 1.1, -3.94, -2.86), col("hob", "#52545c")); for (let i = 0; i < 3; i++) dec.add(cyl(0.34, 0.26, 0.5).translate(x - 6 + i * 1.5, 1.1, -3.3), brass);
    dec.add(box(x - 7, x + 7, 3.0, 3.08, -3.98, -3.6), wood); for (let i = 0; i < 16; i++) dec.add(cyl(0.14, 0.1, 0.34).translate(x - 6.6 + i * 0.9, 3.08, -3.8), i % 3 ? brass : col("blueP", "#3e6f9a"));
    dec.add(box(x - 1.8, x + 1.8, 0.88, 0.98, -1.4, 0.2), crateM); for (const [a, b] of [[-1.7, -1.3], [1.7, -1.3], [-1.7, 0.1], [1.7, 0.1]] as const) dec.add(box(x + a - 0.06, x + a + 0.06, 0, 0.88, b - 0.06, b + 0.06), wood);
    dec.add(new THREE.CylinderGeometry(0.46, 0.4, 0.04, 28).translate(x - 0.3, 1.0, -0.6), brass); for (let i = 0; i < 5; i++) dec.add(cyl(0.1, 0.09, 0.08).translate(x - 0.3 + Math.cos(i * 1.26) * 0.27, 1.02, -0.6 + Math.sin(i * 1.26) * 0.27), i % 2 ? gold : white); dec.add(cyl(0.08, 0.06, 0.2).translate(x + 0.5, 0.98, -0.4), brass); }
  // ---- palace: throne and fountain
  { const x = PAL; dec.add(box(x - 1.6, x + 1.6, 0, 0.5, -3.6, -2), col("step", "#e8d4b0")); dec.add(box(x - 0.9, x + 0.9, 0.5, 1.1, -3.3, -2.3), gold); dec.add(box(x - 0.9, x + 0.9, 1.1, 2.8, -3.5, -3.2), red); dec.add(box(x - 1.0, x + 1.0, 2.8, 3.0, -3.5, -3.1), gold);
    dec.add(cyl(1.6, 1.8, 0.3).translate(x + 6.8, 0, 0.5), col("mar", "#f0e4cc")); dec.add(cyl(1.4, 1.4, 0.04).translate(x + 6.8, 0.3, 0.5), col("wat", "#6ec8e0")); dec.add(cyl(0.12, 0.2, 1).translate(x + 6.8, 0.3, 0.5), col("mar", "#f0e4cc"));
    for (const s of [-1, 1]) { dec.add(cyl(0.36, 0.42, 5.6).translate(x + s * 10.6, 0, -3.1), col("mar", "#f0e4cc")); dec.add(cyl(0.6, 0.4, 0.4).translate(x + s * 10.6, 5.6, -3.1), gold); } }
  // ---- London hall: carpet, columns, chandeliers, velvet ropes, the crown stand, the double doors
  { const x = LON; dec.add(box(x - 11, x + 11, 0.012, 0.03, -1.6, 1.4), mapped("pRun", 1024, 256, 3, 1, (g, r) => { g.fillStyle = "#a01c28"; g.fillRect(0, 0, 1024, 256); g.fillStyle = "#e0b84a"; g.fillRect(0, 22, 1024, 10); g.fillRect(0, 224, 1024, 10); for (let i = 0; i < 16; i++) { g.save(); g.translate(i * 64 + 32, 128); g.rotate(0.78); g.strokeStyle = "#e0b84a"; g.lineWidth = 6; g.strokeRect(-26, -26, 52, 52); g.restore(); } mottle(g, r, 1024, 256, ["rgb(70,10,16)", "rgb(190,60,60)"], 0.8); }));
    const ch = new Batch(); for (let i = 0; i < 3; i++) { const cx = x - 8 + i * 8, cy = 7.3; ch.add(cyl(0.02, 0.02, 1.7).translate(cx, cy, -0.5), iron); ch.add(new THREE.TorusGeometry(0.8, 0.05, 8, 24).rotateX(PI / 2).translate(cx, cy, -0.5), gold); for (let k = 0; k < 10; k++) { const a = k * 0.628; ch.add(new THREE.SphereGeometry(0.1, 8, 6).translate(cx + Math.cos(a) * 0.8, cy + 0.1, -0.5 + Math.sin(a) * 0.8), flame); } } ch.build(R, false);
    dec.add(box(x - 0.5, x + 0.5, 0, 1.2, -3.2, -2.2), col("stand", "#3a2018")); dec.add(box(x - 0.56, x + 0.56, 1.2, 1.3, -3.26, -2.14), gold); dec.add(box(x - 0.42, x + 0.42, 1.3, 1.46, -3.1, -2.3), col("cush", "#8a1c2a"));
    const dx = x + 8.6; dec.add(box(dx - 2.0, dx + 2.0, 0, 5.2, -3.98, -3.8), gold); dec.add(box(dx - 1.8, dx - 0.04, 0.1, 5.0, -3.8, -3.72), white); dec.add(box(dx + 0.04, dx + 1.8, 0.1, 5.0, -3.8, -3.72), white); for (const s of [-1, 1]) { dec.add(box(dx + s * 0.92 - 0.6, dx + s * 0.92 + 0.6, 2.8, 4.6, -3.72, -3.7), gold); dec.add(box(dx + s * 0.92 - 0.6, dx + s * 0.92 + 0.6, 0.5, 2.3, -3.72, -3.7), gold); dec.add(new THREE.SphereGeometry(0.09, 10, 8).translate(dx + s * 0.2, 2.4, -3.66), brass); } }
  { const x = OPR; dec.add(box(x + 0.95, x + 1.75, 0, 1.2, -2.7, -2.0), wood); dec.add(box(x + 0.9, x + 1.8, 1.2, 1.27, -2.75, -1.95), wood2); }
  dec.build(R);
  // ---- moving things: the crane line and three jars
  const hang = makeJar(); R.add(hang);
  const rope = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1, 8), col("rope", "#c9b07a")); R.add(rope);
  for (const x of [-1.7, 4.9]) { const j = makeJar(); j.position.set(x, HOLD, -0.9); j.rotation.y = x; R.add(j); }
  const lon = makeJar(); lon.position.set(LON - 8.2, 0, -2.4); lon.rotation.y = 2; R.add(lon);
  const top = DECK + 11.3;
  return { animate: (f) => { const u = smooth((f - B.giant - 16) / 36), y = DECK + 2.3 + (HOLD - DECK - 2.3) * u; hang.position.set(JARX + Math.sin(f / 14) * 0.08 * (1 - u), y, 0); hang.rotation.y = Math.sin(f / 22) * 0.3; rope.position.set(JARX, (y + 1.8 + top) / 2, 0); rope.scale.y = top - y - 1.8; } };
}
