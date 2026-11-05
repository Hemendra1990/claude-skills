// Hanoi, 1902, as one doll-house: bathrooms over a French Quarter street, an office on the street, the new sewer
// underneath, a farm past the end of the street. Everything is open towards the camera.
import * as THREE from "three";
import { Batch, lam } from "./build";
import { ctex } from "./paint";
import { NOINK } from "./ink";
import { SEW, BATH, BX, OFF, FARM } from "./terrain";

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
/** back wall + floor + side walls of one open-fronted bay */
const bay = (R: THREE.Object3D, x: number, y: number, w: number, h: number, wall: THREE.Texture, floor: THREE.Texture, rx: number, fx: number) => {
  const b = new Batch(), zb = -4, zf = 6.8, hw = w / 2;
  const wm = lam("w" + wall.uuid, () => ({ map: wall })), fm = lam("f" + floor.uuid, () => ({ map: floor }));
  wall.repeat.set(rx, 1); floor.repeat.set(fx, fx * 0.5);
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
export type Sets = Record<string, never>;
export function buildTown(R: THREE.Object3D): Sets {
  // ---- street level: painted French Quarter facade, x -16..16 and 28..52
  const facade = ctex("facade", 2048, 512, (g, ) => {
    g.fillStyle = "#e6be6e"; g.fillRect(0, 0, 2048, 512);
    g.fillStyle = "#d9a957"; g.fillRect(0, 410, 2048, 102);
    for (let i = 0; i < 9; i++) { const x = 40 + i * 225;
      g.fillStyle = "#3f7a63"; g.fillRect(x, 120, 44, 230); g.fillRect(x + 126, 120, 44, 230);
      g.fillStyle = "#2f5d4c"; for (let k = 0; k < 11; k++) { g.fillRect(x, 126 + k * 20, 44, 5); g.fillRect(x + 126, 126 + k * 20, 44, 5); }
      g.fillStyle = "#26324c"; g.fillRect(x + 44, 120, 82, 230); g.strokeStyle = "#f6efdc"; g.lineWidth = 8; g.strokeRect(x + 44, 120, 82, 230);
      g.fillStyle = "#b9654a"; g.fillRect(x - 6, 100, 182, 14); }
  });
  const cobble = wallTex("cobble", "#a99a86", (g, S) => { const n = 12, s = S / n; g.fillStyle = "#8d7f6d"; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.beginPath(); g.ellipse((i + 0.5 + (j % 2) * 0.5) * s, (j + 0.5) * s, s * 0.42, s * 0.36, 0, 0, TAU); g.fill(); } });
  const brick = wallTex("sewBrick", "#2f5a60", bricks("#3d7077", "#234449"));
  const sewFloor = wallTex("sewFloor", "#2a4a50", tiles("#2f5258", "#27454b", 6));
  const pink = wallTex("bathW", "#f0b9c0", tiles("#f4c7cc", "#eaaab3", 6));
  const bathF = wallTex("bathF", "#efe6d6", tiles("#f4ecdd", "#3e5e7a", 6));
  const office = wallTex("offW", "#3f7a63", stripes("#46856c", 14));
  const offF = wallTex("offF", "#8a5a3c", planks2("#8a5a3c", "#7c5034"));
  bay(R, 0, 0, 32, 8.1, facade, cobble, 1.2, 4);
  bay(R, 40, 0, 24, 8.1, facade, cobble, 0.9, 3);
  bay(R, OFF, 0, 12, 8.1, office, offF, 2, 3);
  for (const x of BX) bay(R, x, BATH, 12, 5.2, pink, bathF, 2, 3);
  bay(R, 16, SEW, 64, 5.6, brick, sewFloor, 8, 8);
  const b = new Batch();
  const soil = wallTex("soil", "#6e4a33", (g, S) => { g.fillStyle = "#5a3b28"; for (let i = 0; i < 90; i++) { g.beginPath(); g.ellipse((i * 137) % S, (i * 89) % S, 10 + (i % 5) * 4, 6 + (i % 3) * 3, 0, 0, TAU); g.fill(); } });
  soil.repeat.set(10, 1);
  const so = lam("so" + soil.uuid, () => ({ map: soil })), plaster = col("plaster", "#f1e4c8"), roof = col("roof", "#b9583c");
  b.add(box(-16, 60, -1.42, 0, -4, 6.8), so); b.add(box(-30, 60, SEW - 16, SEW, -4, 6.8), so);
  b.add(box(-16, 20, 8.1, BATH, -4, 6.8), plaster); b.add(box(-16, 20, BATH + 5.2, BATH + 5.7, -4, 6.8), roof);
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
  const dk = col("desk", "#5e3f2a");
  b.add(box(OFF - 1.9, OFF + 1.9, 0.92, 1.04, -1.4, 0.0), dk); for (const s of [-1, 1]) b.add(box(OFF + s * 1.5 - 0.3, OFF + s * 1.5 + 0.3, 0, 0.92, -1.35, -0.05), dk);
  b.add(cyl(0.08, 0.05, 0.4).translate(OFF + 1.5, 1.04, -1.1), col("lampG", "#c9a24a")); b.add(cyl(0.3, 0.13, 0.2).translate(OFF + 1.5, 1.42, -1.1), col("lampS", "#3e8a6a"));
  // ---- farm: green field, hills, pens, a hut
  const grass = wallTex("grass", "#6fae4e", (g, S) => { g.fillStyle = "#7fbe58"; for (let i = 0; i < 140; i++) g.fillRect((i * 211) % S, (i * 97) % S, 12, 34); });
  grass.repeat.set(14, 4);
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
  void NOINK; void windowOn;
  return {};
}
