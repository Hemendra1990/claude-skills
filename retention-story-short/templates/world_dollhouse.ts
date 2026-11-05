// Hanoi, 1902, as one doll-house: bathrooms over a French Quarter street, an office on the street, the new sewer
// underneath, a farm past the end of the street. Everything is open towards the camera.
import * as THREE from "three";
import { Batch, lam } from "./build";
import { ctex } from "./paint";
import { NOINK } from "./ink";
import { SEW, BATH, BX, OFF, FARM } from "./terrain";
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
const toilet = (b: Batch, x: number, y: number) => {
  const w = col("porc", "#f7f4ec"), s = col("seat", "#d9b48a"), p = col("brass", "#d8ab4a");
  b.add(cyl(0.34, 0.22, 0.46).translate(x, y, -2.1), w);
  b.add(new THREE.CylinderGeometry(0.4, 0.36, 0.1, 22).translate(x, y + 0.5, -2.1), s);
  b.add(box(x - 0.42, x + 0.42, y + 0.56, y + 1.3, -3.0, -2.62), w);
  b.add(box(x + 0.3, x + 0.42, y + 1.1, y + 1.16, -2.62, -2.56), p);
};
const PLASTER = () => { const q = ctex("pBand", 1024, 128, (g, r) => { g.fillStyle = "#e6d6b6"; g.fillRect(0, 0, 1024, 128); mottle(g, r, 1024, 128, ["rgb(190,170,134)", "rgb(240,226,196)"], 1.3); g.fillStyle = "#a89270"; g.fillRect(0, 18, 1024, 6); g.fillRect(0, 104, 1024, 7); for (let i = 0; i < 26; i++) { g.fillStyle = "#cdb892"; g.fillRect(i * 40, 34, 24, 60); g.fillStyle = "rgba(60,44,30,0.35)"; g.fillRect(i * 40 + 22, 34, 3, 60); } grain(g, r, 1024, 128); }); q.repeat.set(5, 1); return lam("mBand", () => ({ map: q })); };
const DESK = () => { const q = ctex("pDesk", 1024, 512, (g, r) => { planks(g, r, 1024, 512, 4, ["#6e4a2e", "#5e3f2a", "#7a5436"]); mottle(g, r, 1024, 512, ["rgb(40,24,16)", "rgb(150,104,70)"], 0.9); grain(g, r, 1024, 512); }); return lam("mDesk", () => ({ map: q })); };
export type Sets = Record<string, never>;
export function buildTown(R: THREE.Object3D): Sets {
  // ---- painted surfaces
  const streetWall = (g: G, r: () => number, W: number, H: number) => {
    g.fillStyle = "#d9c08e"; g.fillRect(0, 0, W, H); mottle(g, r, W, H, ["rgb(198,160,104)", "rgb(232,212,166)", "rgb(176,142,104)", "rgb(214,178,150)"], 1.5);
    for (let p = 0; p < 7; p++) { const x = r() * W * 0.9, y = H * 0.3 + r() * H * 0.5, w = 90 + r() * 170, h = 50 + r() * 90; paintBricks(g, r, x, y, x + w, y + h, 44, 20, ["#a85d44", "#94503c", "#b56a4c"], "#c9b08a"); }
    for (let i = 0; i < 2; i++) { const x = 170 + i * 1000; const wx = x, wy = H * 0.14, ww = 300, wh = H * 0.5;
      g.fillStyle = "#2a3350"; g.fillRect(wx, wy, ww, wh); const q = g.createLinearGradient(wx, wy, wx + ww, wy + wh); q.addColorStop(0, "rgba(150,190,230,0.55)"); q.addColorStop(0.5, "rgba(60,80,120,0.1)"); q.addColorStop(1, "rgba(20,24,44,0.4)"); g.fillStyle = q; g.fillRect(wx, wy, ww, wh);
      g.fillStyle = "#efe3c8"; g.fillRect(wx + ww / 2 - 6, wy, 12, wh); g.fillRect(wx, wy + wh * 0.42, ww, 10); g.strokeStyle = "#f4ead2"; g.lineWidth = 22; g.strokeRect(wx, wy, ww, wh); g.strokeStyle = "#7c6a4c"; g.lineWidth = 3; g.strokeRect(wx - 13, wy - 13, ww + 26, wh + 26);
      for (const s of [wx - 170, wx + ww + 10]) { g.fillStyle = "#3f6e5e"; g.fillRect(s, wy - 8, 160, wh + 16); for (let k = 0; k < 22; k++) { g.fillStyle = k % 2 ? "#2f5649" : "#4f8270"; g.fillRect(s + 10, wy + 4 + k * (wh / 22), 140, wh / 44); } g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(s + 74, wy - 8, 12, wh + 16); }
      g.fillStyle = "#e9dcc0"; g.fillRect(wx - 180, wy + wh + 8, ww + 360, 22); g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(wx - 180, wy + wh + 30, ww + 360, 16); }
    g.fillStyle = "#b9a27a"; g.fillRect(0, H * 0.86, W, H * 0.14); paintBricks(g, r, 0, H * 0.88, W, H, 60, 28, ["#85786a", "#6f645a", "#94857a"], "#4a4238");
    weather(g, r, W, H, 80, 0.2); specks(g, r, W, H, 2600, "#3a2c22"); shaft(g, [[W * 0.1, 0], [W * 0.5, 0], [W * 0.3, H], [-W * 0.1, H]], "#fff0c8", 40, 0.14); corners(g, W, H, 0.22, false);
  };
  const streetFloor = (g: G, r: () => number, W: number, H: number) => { cobbles(g, r, W, H, 40, ["#a09484", "#8c8074", "#b0a28e", "#7c7468", "#98806c"], "#3e362e"); mottle(g, r, W, H, ["rgb(60,50,44)", "rgb(170,150,120)"], 0.9); specks(g, r, W, H, 900, "#2a2420"); };
  const officeWall = (g: G, r: () => number, W: number, H: number) => {
    damask(g, r, W, H, 12, "#7f9a8c", "#6a8678"); mottle(g, r, W, H, ["rgb(96,128,116)", "rgb(150,170,150)", "rgb(112,110,96)"], 1.2);
    const wy = H * 0.68; g.fillStyle = "#5a3a26"; g.fillRect(0, wy, W, H - wy); planks(g, r, W, H - wy, 1, ["#6a452c", "#5e3c26"]); g.save(); g.translate(0, wy); planks(g, r, W, H - wy, 1, ["#6a452c", "#5e3c26"]); g.restore();
    for (let i = 0; i < 9; i++) { const x = i * (W / 9) + 22; g.strokeStyle = "#3e2616"; g.lineWidth = 8; g.strokeRect(x, wy + 34, W / 9 - 44, H - wy - 74); g.strokeStyle = "rgba(255,220,170,0.2)"; g.lineWidth = 3; g.strokeRect(x + 9, wy + 43, W / 9 - 62, H - wy - 92); }
    g.fillStyle = "#3e2616"; g.fillRect(0, wy - 12, W, 16); g.fillStyle = "#a6825a"; g.fillRect(0, wy - 20, W, 8); g.fillStyle = "#e9dfc6"; g.fillRect(0, H * 0.06, W, 26); g.fillStyle = "rgba(0,0,0,0.32)"; g.fillRect(0, H * 0.06 + 26, W, 14);
    weather(g, r, W, H, 34, 0.1); specks(g, r, W, H, 1800, "#2c2a24"); shaft(g, [[W * 0.1, H * 0.12], [W * 0.34, H * 0.12], [W * 0.62, H * 0.86], [W * 0.26, H * 0.86]], "#ffe8b0", 22, 0.2); corners(g, W, H, 0.5);
  };
  const officeFloor = (g: G, r: () => number, W: number, H: number) => { planks(g, r, W, H, 11, ["#8a5a3c", "#7c5034", "#94664a", "#6e4630"]); mottle(g, r, W, H, ["rgb(50,30,20)", "rgb(170,120,80)"], 0.8); specks(g, r, W, H, 700, "#22140c"); shaft(g, [[W * 0.14, 0], [W * 0.44, 0], [W * 0.66, H * 0.8], [W * 0.26, H * 0.8]], "#ffe2a4", 18, 0.3); };
  const bathWall = (g: G, r: () => number, W: number, H: number) => {
    damask(g, r, W, H, 14, "#d9bcb4", "#c29c98"); mottle(g, r, W, H, ["rgb(196,158,152)", "rgb(236,216,202)", "rgb(168,150,160)"], 1.1);
    const wy = H * 0.56; damask(g, r, W, wy, 14, "#d9bcb4", "#c29c98"); mottle(g, r, W, wy, ["rgb(196,158,152)", "rgb(236,216,202)", "rgb(168,150,160)"], 1.1);
    g.save(); g.translate(0, wy); checks(g, r, W, H - wy, 22, "#e8e0d2", "#dcd0c0", "#a89a8c"); g.restore();
    g.fillStyle = "#3e6a8c"; g.fillRect(0, wy - 6, W, 22); g.fillStyle = "#efe6d6"; g.fillRect(0, wy - 14, W, 8);
    weather(g, r, W, H, 26, 0.09); specks(g, r, W, H, 1200, "#463c3c"); shaft(g, [[W * 0.56, H * 0.1], [W * 0.82, H * 0.1], [W * 0.6, H], [W * 0.2, H]], "#fff2d0", 22, 0.2); corners(g, W, H, 0.42);
  };
  const bathFloor = (g: G, r: () => number, W: number, H: number) => { checks(g, r, W, H, 24, "#efe6d6", "#3e5e7a", "#6c6660"); mottle(g, r, W, H, ["rgb(70,60,60)", "rgb(240,224,200)"], 0.7); shaft(g, [[W * 0.4, 0], [W * 0.7, 0], [W * 0.56, H], [W * 0.14, H]], "#fff0cc", 18, 0.26); };
  const sewerWall = (g: G, r: () => number, W: number, H: number) => {
    paintBricks(g, r, 0, 0, W, H, 92, 40, ["#4a6a6e", "#3e5c62", "#567476", "#46606a", "#5c6e68"], "#22363a");
    mottle(g, r, W, H, ["rgb(30,60,60)", "rgb(90,120,100)", "rgb(70,60,50)"], 1.5);
    weather(g, r, W, H, 90, 0.28, "rgb(14,26,28)");
    for (let i = 0; i < 40; i++) { const x = r() * W, y = H * (0.62 + r() * 0.36); g.fillStyle = `rgba(90,150,90,${0.2 + r() * 0.3})`; g.beginPath(); g.ellipse(x, y, 30 + r() * 70, 8 + r() * 22, 0, 0, 7); g.fill(); }
    specks(g, r, W, H, 2400, "#0c1618"); for (const x of [W * 0.25, W * 0.75]) pool(g, x, H * 0.32, W * 0.3, "rgb(255,196,110)", 0.5); corners(g, W, H, 0.34);
  };
  const sewerFloor = (g: G, r: () => number, W: number, H: number) => { cobbles(g, r, W, H, 30, ["#3e5458", "#34484c", "#4a6062"], "#16242a"); mottle(g, r, W, H, ["rgb(20,40,44)", "rgb(90,130,130)"], 1); for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(150,210,210,${0.05 + r() * 0.13})`; g.beginPath(); g.ellipse(r() * W, r() * H, 60 + r() * 160, 14 + r() * 40, 0, 0, 7); g.fill(); } };
  bay(R, "st1", 0, 0, 32, 8.1, 2, 2.4, streetWall, streetFloor);
  bay(R, "st2", 40, 0, 24, 8.1, 1.5, 1.8, streetWall, streetFloor);
  bay(R, "off", OFF, 0, 12, 8.1, 1, 1, officeWall, officeFloor);
  BX.forEach((x, i) => bay(R, "bath" + i, x, BATH, 12, 5.2, 1, 1, bathWall, bathFloor));
  bay(R, "sew", 16, SEW, 64, 5.6, 5.3, 4, sewerWall, sewerFloor);
  const b = new Batch();
  const soil = ctex("soil", 2048, 512, (g, r) => { g.fillStyle = "#6e4a33"; g.fillRect(0, 0, 2048, 512); mottle(g, r, 2048, 512, ["rgb(70,44,30)", "rgb(130,96,66)", "rgb(50,36,30)"], 1.6); for (let i = 0; i < 190; i++) { const x = r() * 2048, y = r() * 512, q = 5 + r() * 22; g.fillStyle = shade("#8a7866", (r() - 0.5) * 60); g.beginPath(); g.ellipse(x, y, q, q * 0.7, r() * 3, 0, 7); g.fill(); g.strokeStyle = "rgba(20,12,8,0.5)"; g.lineWidth = 2; g.stroke(); } specks(g, r, 2048, 512, 3000, "#22160e"); });
  soil.repeat.set(5, 1);
  const so = lam("so" + soil.uuid, () => ({ map: soil })), plaster = col("plaster", "#f1e4c8"), roof = col("roof", "#b9583c");
  b.add(box(-16, 60, -1.42, 0, -4, 6.8), so); b.add(box(-16, 60, -1.46, -1.42, -4, 6.8), col("sewCeil", "#1c2a30")); b.add(box(-30, 60, SEW - 16, SEW, -4, 6.8), so);
  b.add(box(-16, 20, 8.1, BATH, -4, 6.8), PLASTER()); b.add(box(-16, 20, BATH + 5.2, BATH + 5.7, -4, 6.8), roof);
  // water in the sewer, the pipe up to the middle toilet, lamps
  b.add(box(-16, 48, SEW + 0.02, SEW + 0.06, -2.6, -0.6), col("water", "#4fb7a8"));
  const brass = col("pipe", "#c98f3c");
  b.add(cyl(0.3, 0.3, BATH - SEW).translate(BX[1] + 1.6, SEW, -3.4), brass);
  for (let i = 0; i < 6; i++) b.add(cyl(0.38, 0.38, 0.16).translate(BX[1] + 1.6, SEW + 1 + i * 2.9, -3.4), col("pipeR", "#e0b057"));
  for (const x of BX) toilet(b, x, BATH);
  for (const x of BX) windowOn(b, x + 2.8, BATH + 1.7, -3.96, 1.4, 1.6);
  // sewer pride: brass lamps along the tunnel
  for (let i = 0; i < 9; i++) { const x = -10 + i * 7; b.add(cyl(0.12, 0.2, 0.3).translate(x, SEW + 3.6, -3.8), col("pipeR", "#e0b057")); b.add(new THREE.SphereGeometry(0.2, 12, 8).translate(x, SEW + 3.4, -3.7), new THREE.MeshBasicMaterial({ color: "#ffe9a8" })); }
  // drain in the street
  b.add(box(1.1, 2.9, 0.02, 0.05, -1.2, 0.2), col("grate", "#2b2b30"));
  for (let i = 0; i < 6; i++) b.add(box(1.2 + i * 0.3, 1.28 + i * 0.3, 0.05, 0.07, -1.15, 0.15), col("grateB", "#6a6a70"));
  // office: desk, lamp, board frame
  const dk = DESK();
  b.add(box(OFF - 1.9, OFF + 1.9, 0.92, 1.04, -1.4, 0.0), dk); for (const s of [-1, 1]) b.add(box(OFF + s * 1.5 - 0.3, OFF + s * 1.5 + 0.3, 0, 0.92, -1.35, -0.05), dk);
  b.add(cyl(0.08, 0.05, 0.4).translate(OFF + 1.5, 1.04, -1.1), col("lampG", "#c9a24a")); b.add(cyl(0.3, 0.13, 0.2).translate(OFF + 1.5, 1.42, -1.1), col("lampS", "#3e8a6a"));
  // ---- farm: green field, hills, pens, a hut
  const grass = ctex("grass", 1024, 1024, (g, r) => { g.fillStyle = "#6a9a4e"; g.fillRect(0, 0, 1024, 1024); mottle(g, r, 1024, 1024, ["rgb(90,130,60)", "rgb(150,170,80)", "rgb(60,104,60)", "rgb(170,160,90)"], 1.6); for (let i = 0; i < 5200; i++) { const x = r() * 1024, y = r() * 1024, h = 9 + r() * 20; g.strokeStyle = ["#7fae5a", "#5a8c46", "#a2b868", "#487a42", "#c2b872"][Math.floor(r() * 5)]; g.lineWidth = 1 + r() * 1.6; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + (r() - 0.5) * 8, y - h * 0.6, x + (r() - 0.5) * 12, y - h); g.stroke(); } });
  grass.repeat.set(8, 4);
  const gm = lam("gr" + grass.uuid, () => ({ map: grass }));
  b.add(plane(60, 30).rotateX(-Math.PI / 2).translate(FARM + 4, 0.02, -10 + 15 - 4), gm);
  const hills = ctex("hills", 2048, 512, (g) => { const s = g.createLinearGradient(0, 0, 0, 512); s.addColorStop(0, "#4f9fe6"); s.addColorStop(0.7, "#bfe4f5"); g.fillStyle = s; g.fillRect(0, 0, 2048, 512);
    g.fillStyle = "#6ca85a"; for (const [x, r] of [[300, 300], [900, 420], [1500, 340], [1950, 300]] as const) { g.beginPath(); g.ellipse(x, 512, r, 250, 0, 0, TAU); g.fill(); }
    g.fillStyle = "#fff"; for (const [x, y] of [[420, 90], [1100, 60], [1700, 120]] as const) { g.beginPath(); g.ellipse(x, y, 110, 32, 0, 0, TAU); g.ellipse(x + 70, y - 14, 70, 28, 0, 0, TAU); g.fill(); } });
  b.add(plane(70, 16).translate(FARM + 4, 8, -14), lam("hl" + hills.uuid, () => ({ map: hills })));
  const wood = col("fence", "#9a7044"), thatch = col("thatch", "#d4b25e"), hut = col("hut", "#c79a64");
  for (const px of [-7, 0, 7]) { const x = FARM + px, x0 = x - 3, x1 = x + 3, z0 = -3.4, z1 = 0.6;
    for (const r of [0.34, 0.74]) { b.add(box(x0, x1, r, r + 0.1, z1, z1 + 0.06), wood); b.add(box(x0, x1, r, r + 0.1, z0, z0 + 0.06), wood); b.add(box(x0, x0 + 0.06, r, r + 0.1, z0, z1), wood); b.add(box(x1, x1 + 0.06, r, r + 0.1, z0, z1), wood); }
    for (let i = 0; i <= 4; i++) { b.add(box(x0 + i * 1.5 - 0.05, x0 + i * 1.5 + 0.05, 0, 1.0, z1, z1 + 0.08), wood); b.add(box(x0 + i * 1.5 - 0.05, x0 + i * 1.5 + 0.05, 0, 1.0, z0, z0 + 0.08), wood); } }
  b.add(box(FARM + 11, FARM + 15, 0, 2.2, -7, -4), hut); b.add(new THREE.ConeGeometry(3.3, 1.9, 4).rotateY(Math.PI / 4).translate(FARM + 13, 3.1, -5.5), thatch);
  b.build(R);

  // ---- set dressing: the reference frames carry far more drawn detail than ours
  const mapped = (key: string, W: number, H: number, rx: number, ry: number, p: (g: G, r: () => number) => void) => { const q = ctex(key, W, H, (g, r) => { p(g, r); grain(g, r, W, H); }); q.repeat.set(rx, ry); return lam("m" + key, () => ({ map: q })); };
  const woodM = mapped("pWood", 1024, 512, 1, 1, (g, r) => { planks(g, r, 1024, 512, 5, ["#6e4a2e", "#5e3f2a", "#7a5436"]); mottle(g, r, 1024, 512, ["rgb(40,24,16)", "rgb(150,104,70)"], 0.9); });
  const rugM = mapped("pRug", 1024, 1024, 1, 1, (g, r) => { const c = 512; g.fillStyle = "#6e2a26"; g.fillRect(0, 0, 1024, 1024); for (const [rad, col] of [[500, "#c9a24a"], [478, "#7c2f28"], [430, "#28405c"], [410, "#8e3a30"], [250, "#c9a24a"], [232, "#6e2a26"], [120, "#28405c"]] as const) { g.fillStyle = col; g.beginPath(); g.arc(c, c, rad, 0, 7); g.fill(); } g.fillStyle = "#e0c07a"; for (let i = 0; i < 28; i++) { const a2 = (i / 28) * 6.283; g.save(); g.translate(c + Math.cos(a2) * 330, c + Math.sin(a2) * 330); g.rotate(a2); g.beginPath(); g.ellipse(0, 0, 44, 13, 0, 0, 7); g.fill(); g.restore(); } g.fillStyle = "#28405c"; for (let i = 0; i < 12; i++) { const a2 = (i / 12) * 6.283; g.beginPath(); g.arc(c + Math.cos(a2) * 180, c + Math.sin(a2) * 180, 24, 0, 7); g.fill(); } mottle(g, r, 1024, 1024, ["rgb(40,20,20)", "rgb(190,150,110)"], 0.9); specks(g, r, 1024, 1024, 5000, "#1e1210", 2, 0.22); });
  const stoneM = mapped("pStone", 1024, 1024, 1, 3, (g, r) => { paintBricks(g, r, 0, 0, 1024, 1024, 150, 66, ["#3e585c", "#4a6468", "#34505a"], "#1c2c30"); mottle(g, r, 1024, 1024, ["rgb(20,40,44)", "rgb(90,130,110)"], 1.2); weather(g, r, 1024, 1024, 30, 0.24, "rgb(14,26,28)"); });
  const plasterM = mapped("pPlaster", 1024, 256, 4, 1, (g, r) => { g.fillStyle = "#e6d6b6"; g.fillRect(0, 0, 1024, 256); mottle(g, r, 1024, 256, ["rgb(190,170,134)", "rgb(240,226,196)"], 1.3); g.fillStyle = "#b09a74"; g.fillRect(0, 34, 1024, 8); g.fillRect(0, 200, 1024, 12); for (let i = 0; i < 26; i++) { g.fillStyle = "#c9b48c"; g.fillRect(i * 40, 60, 24, 120); g.fillStyle = "rgba(60,44,30,0.3)"; g.fillRect(i * 40 + 22, 60, 3, 120); } weather(g, r, 1024, 256, 16, 0.16); });
  const shelfM = woodM;
  const dec = new Batch(), iron = col("iron", "#2b2d33"), wd = col("wd", "#7a4f2e"), wd2 = col("wd2", "#a8743f"), cream = col("cream", "#f3ead2"), leaf = col("leaf", "#3f8f52"), leaf2 = col("leaf2", "#2f7344"), terr = col("terr", "#c0623c"), red = col("awn", "#c43b2f"), gold = col("gold", "#e0b84a"), blue = col("awnB", "#2f6fb0");
  const plant = (x: number, y: number, z: number, s = 1) => { dec.add(cyl(0.22 * s, 0.16 * s, 0.34 * s).translate(x, y, z), terr); for (let i = 0; i < 5; i++) dec.add(new THREE.SphereGeometry(0.26 * s, 10, 8).translate(x + Math.sin(i * 2.4) * 0.22 * s, y + 0.46 * s + i * 0.09 * s, z + Math.cos(i * 2.4) * 0.16 * s), i % 2 ? leaf : leaf2); };
  const lantern = (x: number, y: number, z: number) => { dec.add(box(x - 0.03, x + 0.03, y, y + 0.5, z, z + 0.06), iron); dec.add(box(x - 0.16, x + 0.16, y - 0.42, y, z - 0.16, z + 0.16), new THREE.MeshBasicMaterial({ color: "#ffd884" })); dec.add(box(x - 0.2, x + 0.2, y, y + 0.05, z - 0.2, z + 0.2), iron); dec.add(box(x - 0.2, x + 0.2, y - 0.46, y - 0.42, z - 0.2, z + 0.2), iron); };
  // street: awnings, signs, lamps, plants, crates, bricks showing through the plaster
  for (let i = 0; i < 9; i++) { const x = -15 + i * 3.55; if (x > 15.5) break; const c = i % 2 ? red : blue;
    dec.add(box(x - 0.9, x + 0.9, 2.5, 2.58, -3.9, -2.9), c); for (let k = 0; k < 7; k++) dec.add(box(x - 0.9 + k * 0.3, x - 0.75 + k * 0.3, 2.42, 2.5, -3.0, -2.9), k % 2 ? cream : c);
    dec.add(box(x - 0.6, x + 0.6, 3.0, 3.4, -3.92, -3.86), wd); dec.add(box(x - 0.5, x + 0.5, 3.08, 3.32, -3.86, -3.83), cream);
    for (let k = 0; k < 5; k++) dec.add(box(x - 1.5 + k * 0.17, x - 1.38 + k * 0.17, 0.5 + (k * 37 % 5) * 0.32, 0.56 + (k * 37 % 5) * 0.32, -3.97, -3.95), terr);
    lantern(x + 1.75, 3.6, -3.5); if (i % 3 === 0) plant(x + 0.2, 0, -3.3, 1.1); }
  for (const [x, z] of [[-3.4, -2.4], [6.2, -2.8], [10.4, -2.3]] as const) { dec.add(box(x - 0.45, x + 0.45, 0, 0.72, z - 0.4, z + 0.4), wd2); for (let k = 0; k < 3; k++) dec.add(box(x - 0.46, x + 0.46, 0.12 + k * 0.24, 0.17 + k * 0.24, z + 0.4, z + 0.42), wd); }
  // office: shelves of ledgers, frames, rug, cabinet, window, plant
  { const x = OFF; const cols = ["#a53a30", "#2f6fb0", "#e0b84a", "#3e6a50", "#e8e0cc", "#7a4a8a"];
    dec.add(box(x + 2.4, x + 5.6, 0, 3.6, -4, -3.5), shelfM);
    for (let s = 0; s < 4; s++) { dec.add(box(x + 2.45, x + 5.55, 0.1 + s * 0.88, 0.16 + s * 0.88, -3.5, -3.45), wd2); for (let k = 0; k < 16; k++) { const bw = 0.13 + ((k * 7) % 4) * 0.02, bh = 0.5 + ((k * 13) % 5) * 0.05; dec.add(box(x + 2.5 + k * 0.19, x + 2.5 + k * 0.19 + bw, 0.16 + s * 0.88, 0.16 + s * 0.88 + bh, -3.48, -3.42), col("bk" + cols[(k + s) % 6], cols[(k + s) % 6])); } }
    windowOn(dec, x - 5.0, 1.5, -3.96, 1.2, 2.0);
    for (const [fx, fy] of [[-0.6, 2.9], [0.5, 3.2], [1.4, 2.7]] as const) { dec.add(box(x + fx - 0.34, x + fx + 0.34, fy - 0.4, fy + 0.4, -3.97, -3.93), gold); dec.add(box(x + fx - 0.27, x + fx + 0.27, fy - 0.33, fy + 0.33, -3.93, -3.91), cream); dec.add(new THREE.SphereGeometry(0.1, 10, 8).translate(x + fx, fy + 0.04, -3.9), wd); }
    dec.add(new THREE.CircleGeometry(3.4, 64).rotateX(-Math.PI / 2).translate(x, 0.03, 0.9), rugM);
    plant(x - 4.9, 0, -3.1, 1.3); plant(x + 5.1, 0, 0.3, 1.2);
    dec.add(box(x - 1.7, x - 0.9, 1.04, 1.1, -1.25, -0.8), cream); dec.add(box(x + 0.5, x + 0.72, 1.04, 1.24, -0.9, -0.68), col("ink", "#22304a")); }
  // bathrooms: mirror, sink, towels, a rug
  for (const x of BX) { const y = BATH;
    dec.add(box(x - 3.4, x - 2.2, y + 1.6, y + 3.0, -3.97, -3.93), gold); dec.add(box(x - 3.3, x - 2.3, y + 1.7, y + 2.9, -3.93, -3.91), col("mir", "#bfe4ef"));
    dec.add(box(x - 3.5, x - 2.1, y + 0.9, y + 1.08, -3.9, -3.2), cream); dec.add(cyl(0.1, 0.16, 0.9).translate(x - 2.8, y, -3.5), cream);
    dec.add(box(x + 0.9, x + 1.8, y + 2.3, y + 2.34, -3.97, -3.9), gold); dec.add(box(x + 1.0, x + 1.4, y + 1.5, y + 2.3, -3.93, -3.9), blue); dec.add(box(x + 1.42, x + 1.72, y + 1.7, y + 2.3, -3.93, -3.9), red);
    dec.add(new THREE.CylinderGeometry(1.3, 1.3, 0.02, 30).translate(x, y + 0.03, -0.6), col("bmat", "#3f6f9a")); dec.add(new THREE.CylinderGeometry(1.0, 1.0, 0.024, 30).translate(x, y + 0.03, -0.6), cream); }
  // sewer: arches, side pipes, valves, puddles, ladders
  for (let i = 0; i < 12; i++) { const x = -14 + i * 5.4, y = SEW;
    dec.add(box(x - 0.34, x + 0.34, y, y + 5.6, -3.98, -3.62), stoneM);
    for (let k = 0; k < 2; k++) dec.add(box(x + 1.0 + k * 1.2, x + 1.5 + k * 1.2, y + 0.3, y + 0.6 + k * 0.2, -3.97, -3.93), col("moss", "#3f8a5a"));
    dec.add(new THREE.CylinderGeometry(0.14, 0.14, 4.8, 12).rotateZ(Math.PI / 2).translate(x + 2.7, y + 4.5, -3.55), brass);
    dec.add(new THREE.TorusGeometry(0.22, 0.05, 8, 16).translate(x + 2.7, y + 3.9, -3.5), red);
    if (i % 3 === 0) for (let k = 0; k < 7; k++) dec.add(box(x + 1.5, x + 2.0, y + 0.5 + k * 0.7, y + 0.56 + k * 0.7, -3.9, -3.82), iron); }
  // farm: trees, hay, a cart
  for (const [x, z, s] of [[FARM - 16, -9, 1.5], [FARM - 11, -11, 1.2], [FARM + 18, -9, 1.6], [FARM + 3, -11, 1.1], [FARM + 9, -10, 1.3]] as const) { dec.add(cyl(0.3 * s, 0.22 * s, 2.2 * s).translate(x, 0, z), wd); for (let i = 0; i < 6; i++) dec.add(new THREE.SphereGeometry(1.1 * s, 12, 10).translate(x + Math.sin(i * 2.1) * 0.9 * s, 2.5 * s + (i % 3) * 0.5 * s, z + Math.cos(i * 2.1) * 0.5), i % 2 ? leaf : leaf2); }
  for (const [x, z] of [[FARM - 12, -1.2], [FARM + 11, 0.4], [FARM + 12.6, -1.4]] as const) dec.add(new THREE.SphereGeometry(0.85, 12, 10).scale(1, 0.8, 1).translate(x, 0.6, z), thatch);
  dec.build(R);
  void NOINK; void windowOn;
  return {};
}
