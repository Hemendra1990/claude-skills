// "Gaon ki bus ka anokha safar": the film's world (three.js, y up, metres).
// One straight country road. The bus travels toward -x: journey distance S (0 at the Rampur stop) sits at world x = -S.
// The bus's LEFT side (door, Indian traffic) faces +z, so the "home" camera side is +z and the bus crosses the screen right-to-left.
// Places along the road (S): Rampur village -150..-30, banyan bus stop 0, paddy fields + duck pond 140, dhaba 320, river bridge 470,
// pothole 520, fallen branch 960, roadside market 1150..1280, Sonpur bus stand 1320.
// Look = the house lit world (PBR + painted textures, sun shadows, hemisphere fill, N8AO, navy ink, bloom).
import * as THREE from "three";
import { NOINK } from "./ink";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

export type V3 = [number, number, number];
const C = (h: string) => new THREE.Color(h);
let seed = 91; export const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
export const X = (s: number) => -s;                       // journey distance -> world x
export const PLACE = { village: -90, home: -118, stop: 0, pond: 140, dhaba: 320, bridge: 470, pothole: 540, branch: 960, market: 1200, stand: 1320 };
export const ROAD_W = 6.4;
/** bus geometry constants (bus-local: front toward -x, left/door side +z, floor at FLOOR) */
export const BUS = { len: 9, w: 2.5, floor: 0.85, roof: 2.95, seatH: 0.42, rows: [-2.0, -1.15, -0.3, 0.55, 1.4, 2.25, 3.1], bench: 3.95, zWin: 0.92, zAisle: 0.47 };

export const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t;
};
const grain = (g: CanvasRenderingContext2D, w: number, h: number, a = 0.06, n = 9000) => { for (let i = 0; i < n; i++) { const k = rnd() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${k},${k},${k},${a * rnd()})`; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 1.5, 1 + rnd() * 1.5); } };
const paintTex = (rep: [number, number] = [1, 1]) => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); grain(g, 256, 256, 0.07, 6000); for (let i = 0; i < 20; i++) { g.fillStyle = `rgba(60,70,110,${0.03 + rnd() * 0.04})`; g.fillRect(rnd() * 256, rnd() * 256, 30 + rnd() * 60, 4 + rnd() * 10); } }, rep);
/** paddy patchwork (one tile = 96 m): fields of different greens and mustard yellow, earth bunds between them, crop rows */
const fieldTex = () => canvasTex(1024, 1024, (g) => {
  g.fillStyle = "#8ED04A"; g.fillRect(0, 0, 1024, 1024);
  const cols = ["#5FCB3A", "#7FDA46", "#3FB83A", "#A6E24E", "#FFD93A", "#58C84A", "#8FE060", "#F4C830", "#49BE48"];
  const xs = [0, 180, 420, 610, 820, 1024], ys = [0, 230, 430, 700, 880, 1024];
  for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) { const x0 = xs[i], x1 = xs[i + 1], y0 = ys[j], y1 = ys[j + 1], col = cols[(i * 3 + j * 5) % cols.length]; g.fillStyle = col; g.fillRect(x0, y0, x1 - x0, y1 - y0);
    g.strokeStyle = col === "#FFD93A" || col === "#F4C830" ? "rgba(190,130,0,0.34)" : "rgba(0,90,30,0.26)"; g.lineWidth = 3; const vert = (i + j) % 2 === 0; for (let k = 8; k < (vert ? x1 - x0 : y1 - y0); k += 11) { g.beginPath(); if (vert) { g.moveTo(x0 + k, y0 + 6); g.lineTo(x0 + k, y1 - 6); } else { g.moveTo(x0 + 6, y0 + k); g.lineTo(x1 - 6, y0 + k); } g.stroke(); }
    g.strokeStyle = "#B98A4E"; g.lineWidth = 9; g.strokeRect(x0, y0, x1 - x0, y1 - y0); g.strokeStyle = "rgba(255,240,200,0.4)"; g.lineWidth = 2; g.strokeRect(x0 + 3, y0 + 3, x1 - x0 - 6, y1 - y0 - 6); }
  grain(g, 1024, 1024, 0.05, 30000);
}, [1 / 96, 1 / 96]);
/** half-paved village road: worn tarmac in the middle, dusty earth shoulders, patches */
const roadTex = () => canvasTex(512, 256, (g) => { g.fillStyle = "#D9B27A"; g.fillRect(0, 0, 512, 256); g.fillStyle = "#8C86A8"; g.fillRect(0, 44, 512, 168);
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(217,178,122,${0.5 + rnd() * 0.5})`; g.beginPath(); g.ellipse(rnd() * 512, rnd() < 0.5 ? 40 + rnd() * 16 : 200 + rnd() * 16, 12 + rnd() * 30, 4 + rnd() * 9, 0, 0, 7); g.fill(); }
  for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(60,56,90,${0.18 + rnd() * 0.2})`; g.beginPath(); g.ellipse(rnd() * 512, 60 + rnd() * 136, 10 + rnd() * 26, 5 + rnd() * 10, rnd(), 0, 7); g.fill(); }
  g.fillStyle = "rgba(255,246,200,0.75)"; for (let x = 20; x < 512; x += 128) g.fillRect(x, 124, 60, 7);
  grain(g, 512, 256, 0.16, 16000); }, [1, 1]);
const waterTex = (rep: [number, number]) => canvasTex(512, 512, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 380; i++) { const x = rnd() * 512, y = rnd() * 512, w = 16 + rnd() * 50; g.strokeStyle = rnd() < 0.5 ? `rgba(255,255,255,${0.3 + rnd() * 0.4})` : `rgba(0,60,120,${0.12 + rnd() * 0.2})`; g.lineWidth = 2 + rnd() * 2; g.lineCap = "round"; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + w / 2, y - 4, x + w, y); g.stroke(); } }, rep);
const mudTex = (rep: [number, number] = [1, 1]) => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 26; i++) { g.strokeStyle = `rgba(120,70,30,${0.07 + rnd() * 0.1})`; g.lineWidth = 2 + rnd() * 3; g.beginPath(); const x = rnd() * 256, y = rnd() * 256; g.moveTo(x, y); g.quadraticCurveTo(x + 30, y + (rnd() - 0.5) * 30, x + 60 + rnd() * 40, y + (rnd() - 0.5) * 20); g.stroke(); } g.fillStyle = "rgba(255,255,255,0.9)"; g.fillRect(0, 214, 256, 10); g.fillStyle = "rgba(200,60,40,0.55)"; g.fillRect(0, 224, 256, 32); grain(g, 256, 256, 0.06, 5000); }, rep);
const thatchTex = () => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 900; i++) { const x = rnd() * 256, y = rnd() * 256; g.strokeStyle = rnd() < 0.5 ? `rgba(120,70,0,${0.12 + rnd() * 0.2})` : `rgba(255,240,170,${0.2 + rnd() * 0.3})`; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 6, y + 14 + rnd() * 18); g.stroke(); } }, [3, 2]);
const tileTex = () => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) { g.fillStyle = `rgba(150,40,10,${0.08 + rnd() * 0.16})`; g.beginPath(); g.ellipse(c * 32 + 16 + (r % 2) * 16, r * 32 + 22, 15, 13, 0, 0, Math.PI); g.fill(); g.strokeStyle = "rgba(90,20,0,0.35)"; g.lineWidth = 3; g.stroke(); } }, [4, 3]);
export const signTex = (text: string, bg: string, fg = "#FFFFFF", w = 1024, h = 160, font = "'Kohinoor Devanagari', 'Devanagari MT', 'Noto Sans Devanagari', Arial") => canvasTex(w, h, (g) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = fg; g.lineWidth = 8; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = fg; let fs = h * 0.6; g.font = `900 ${fs}px ${font}`; while (g.measureText(text).width > w - 60) { fs -= 4; g.font = `900 ${fs}px ${font}`; } g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, w / 2, h / 2 + 4); });
export const sh = <T extends THREE.Object3D>(o: T) => { o.castShadow = o.receiveShadow = true; return o; };

export type BWorld = ReturnType<typeof buildBWorld>;
export const buildBWorld = () => {
  const root = new THREE.Group();
  const std = (col: string, o: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: col, roughness: 0.8, ...o });
  const paint = paintTex();
  const box = (w: number, h: number, d: number, m: THREE.Material | THREE.Material[], x: number, y: number, z: number, parent: THREE.Object3D = root, ry = 0) => { const b = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m)); b.position.set(x, y, z); b.rotation.y = ry; parent.add(b); return b; };
  const cyl = (r0: number, r1: number, h: number, m: THREE.Material, x: number, y: number, z: number, parent: THREE.Object3D = root, seg = 12) => { const b = sh(new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), m)); b.position.set(x, y, z); parent.add(b); return b; };
  const M = {
    field: std("#FFFFFF", { map: fieldTex(), roughness: 0.95 }), road: std("#FFFFFF", { map: roadTex(), roughness: 0.9 }), earth: std("#D9B27A", { map: paintTex([40, 40]), roughness: 0.95 }),
    water: std("#22B6F0", { map: waterTex([6, 6]), roughness: 0.2, metalness: 0.15 }), trunk: std("#A8623A", { map: paint }), leaf: std("#22B24E", { map: paint, flatShading: true }), leaf2: std("#7AD82E", { map: paint, flatShading: true }), leaf3: std("#149A5A", { map: paint, flatShading: true }),
    palm: std("#18A860", { map: paint, flatShading: true, side: THREE.DoubleSide }), mud: std("#F2C88A", { map: mudTex([2, 1]) }), mudW: std("#FFF1D6", { map: mudTex([2, 1]) }), mudB: std("#7EC8F0", { map: mudTex([2, 1]) }), mudP: std("#FF9AB8", { map: mudTex([2, 1]) }),
    thatch: std("#E0B44A", { map: thatchTex(), flatShading: true }), tile: std("#E86A3A", { map: tileTex() }), wood: std("#A8622A", { map: paint }), woodD: std("#6E3E1A", { map: paint }), brick: std("#D8603A", { map: paint }), stone: std("#C8C4D0", { map: paint }),
    white: std("#FFFFFF", { map: paint }), cream: std("#FFE9B8", { map: paint }), iron: std("#4E5684", { roughness: 0.4, metalness: 0.45 }), steel: std("#E4E8F2", { roughness: 0.35, metalness: 0.1 }), brass: std("#F2B830", { roughness: 0.3, metalness: 0.8 }),
    tyre: std("#22202A"), hay: std("#F2CE5A", { map: thatchTex(), flatShading: true }), crop: std("#3FC83C", { flatShading: true }), cropY: std("#FFD93A", { flatShading: true }), hill: std("#6FC878", { flatShading: true }), hill2: std("#8AD4A0", { flatShading: true }),
    cloud: new THREE.MeshStandardMaterial({ color: "#FFFFFF", roughness: 1, emissive: C("#FFE6F0"), emissiveIntensity: 0.3 }), red: std("#E8283E", { map: paint }), blue: std("#2456C8", { map: paint }), green: std("#1FAE6A", { map: paint }), yellow: std("#FFD21E", { map: paint }), orange: std("#FF8A1E", { map: paint }), pink: std("#FF4E9A", { map: paint }),
    tulsi: std("#2EA84A", { flatShading: true }), clay: std("#D8703A", { map: paint }),
    // the bus
    busY: std("#FFC81E", { map: paint, roughness: 0.45 }), busB: std("#1E6AE0", { map: paint, roughness: 0.45 }), busIn: std("#F4EAD0", { map: paint }), busFloor: std("#7A6A5A", { map: paintTex([4, 1]) }), seat: std("#2E6AC8", { map: paint, roughness: 0.7 }), seatD: std("#1E4A98", { map: paint }),
    chrome: std("#DCE0EC", { roughness: 0.25, metalness: 0.8 }), lampOn: new THREE.MeshStandardMaterial({ color: "#FFF4C8", emissive: C("#FFD880"), emissiveIntensity: 1.6 }), rubber: std("#2A2630"),
    glass: new THREE.MeshStandardMaterial({ color: "#BFE6FF", transparent: true, opacity: 0.16, roughness: 0.1, metalness: 0.2, depthWrite: false }),
  };
  /* ===== ground, road ===== */
  const LEN = 1900, X0 = X(-260), XC = X0 - LEN / 2;      // road centre in world x
  { const g = new THREE.Mesh(new THREE.PlaneGeometry(LEN + 600, 1400).rotateX(-Math.PI / 2), M.field); const uv = g.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * (LEN + 600), uv.getY(i) * 1400); g.position.set(XC, -0.04, 0); g.receiveShadow = true; root.add(g); }
  { const r = new THREE.Mesh(new THREE.PlaneGeometry(LEN, ROAD_W + 2.6).rotateX(-Math.PI / 2), M.road); const uv = r.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * (LEN / 12)); r.position.set(XC, 0.02, 0); r.receiveShadow = true; root.add(r); }
  /* ===== instanced scenery helpers ===== */
  const inst = (parts: [THREE.BufferGeometry, THREE.Material][], pts: [number, number, number, number?][], parent: THREE.Object3D = root) => {
    const d = new THREE.Object3D(); return parts.map(([geo, mat]) => { const im = new THREE.InstancedMesh(geo, mat, pts.length); pts.forEach(([x, z, s, ry], i) => { d.position.set(x, 0, z); d.scale.setScalar(s); d.rotation.set(0, ry ?? (i * 2.4), 0); d.updateMatrix(); im.setMatrixAt(i, d.matrix); }); im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; parent.add(im); return im; });
  };
  const treeParts: [THREE.BufferGeometry, THREE.Material][] = [[new THREE.CylinderGeometry(0.35, 0.6, 5, 8).translate(0, 2.5, 0), M.trunk], [mergeGeometries([new THREE.IcosahedronGeometry(3.6, 1).translate(0, 7.4, 0), new THREE.IcosahedronGeometry(2.6, 1).translate(-2.6, 6.2, 1)])!, M.leaf], [new THREE.IcosahedronGeometry(2.8, 1).translate(2.4, 6.4, -0.8), M.leaf2]];
  const mangoParts: [THREE.BufferGeometry, THREE.Material][] = [[new THREE.CylinderGeometry(0.4, 0.7, 4, 8).translate(0, 2, 0), M.trunk], [mergeGeometries([new THREE.IcosahedronGeometry(4.2, 1).scale(1.2, 0.8, 1.2).translate(0, 6.6, 0), new THREE.IcosahedronGeometry(2.8, 1).translate(3, 5.6, 1.4), new THREE.IcosahedronGeometry(2.6, 1).translate(-3, 5.4, -1)])!, M.leaf3]];
  const frond = (len: number, n: number, y: number, droop: number) => mergeGeometries(Array.from({ length: n }, (_, i) => new THREE.ConeGeometry(0.6, len, 4).scale(1, 1, 0.12).translate(0, len / 2, 0).rotateZ(-droop).rotateY((i / n) * Math.PI * 2).translate(0, y, 0)))!;
  const palmParts: [THREE.BufferGeometry, THREE.Material][] = [[new THREE.CylinderGeometry(0.2, 0.32, 9, 7).translate(0, 4.5, 0), M.trunk], [frond(3.8, 9, 9, 1.2), M.palm]];
  const poleParts: [THREE.BufferGeometry, THREE.Material][] = [[mergeGeometries([new THREE.CylinderGeometry(0.11, 0.14, 7.4, 6).translate(0, 3.7, 0), new THREE.BoxGeometry(0.12, 0.12, 2.2).translate(0, 6.9, 0)])!, M.woodD]];
  const tuft = (m: THREE.Material): [THREE.BufferGeometry, THREE.Material][] => [[mergeGeometries([0, 1, 2, 3, 4].map((k) => new THREE.ConeGeometry(0.16, 0.75 + (k % 3) * 0.16, 4).translate(Math.cos(k * 1.3) * 0.26, 0.4, Math.sin(k * 1.3) * 0.26)))!, m]];
  const hayParts: [THREE.BufferGeometry, THREE.Material][] = [[mergeGeometries([new THREE.CylinderGeometry(1.5, 1.7, 1.8, 10).translate(0, 0.9, 0), new THREE.ConeGeometry(1.75, 1.6, 10).translate(0, 2.6, 0)])!, M.hay]];
  // keep-out zones along the road for set pieces (in journey S): [from, to, zmin, zmax]
  const KEEP: [number, number, number, number][] = [[-175, 40, -60, 60], [120, 165, 6, 50], [300, 345, -6, 40], [445, 500, -400, 400], [1100, 1440, -60, 60], [950, 972, -14, 14]];
  const free = (s: number, z: number) => !KEEP.some(([a, b, z0, z1]) => s > a && s < b && z > z0 && z < z1);
  { const trees: [number, number, number][] = [], mango: [number, number, number][] = [], palms: [number, number, number][] = [], poles: [number, number, number, number][] = [], tA: [number, number, number][] = [], tB: [number, number, number][] = [], hay: [number, number, number][] = [];
    for (let s = -240; s < 1560; s += 17) for (const side of [-1, 1]) { const z = side * (ROAD_W / 2 + 4.2 + rnd() * 2.5), ss = s + rnd() * 8; if (!free(ss, z)) continue; const r = rnd(); if (r < 0.5) trees.push([X(ss), z, 0.75 + rnd() * 0.4]); else if (r < 0.72) mango.push([X(ss), z, 0.8 + rnd() * 0.3]); else if (r < 0.86) palms.push([X(ss), z, 0.8 + rnd() * 0.4]); }
    for (let i = 0; i < 260; i++) { const s = -260 + rnd() * 1840, z = (rnd() < 0.5 ? -1 : 1) * (26 + rnd() * 230); if (!free(s, z)) continue; (rnd() < 0.6 ? trees : rnd() < 0.5 ? mango : palms).push([X(s), z, 0.8 + rnd() * 0.7]); }
    for (let s = -240; s < 1560; s += 34) poles.push([X(s), -(ROAD_W / 2 + 2.3), 1, 0]);
    for (let i = 0; i < 5200; i++) { const s = -250 + rnd() * 1800, z = (rnd() < 0.5 ? -1 : 1) * (ROAD_W / 2 + 7.5 + rnd() * rnd() * 46); if (!free(s, z)) continue; (Math.floor(s / 37 + z / 53) % 4 === 0 ? tB : tA).push([X(s), z, 0.7 + rnd() * 0.7]); }
    for (let i = 0; i < 40; i++) { const s = -230 + rnd() * 1700, z = (rnd() < 0.5 ? -1 : 1) * (16 + rnd() * 60); if (free(s, z)) hay.push([X(s), z, 0.7 + rnd() * 0.5]); }
    inst(treeParts, trees); inst(mangoParts, mango); inst(palmParts, palms); inst(poleParts, poles); inst(tuft(M.crop), tA); inst(tuft(M.cropY), tB); inst(hayParts, hay);
  }
  // far hills on both horizons
  { const parts: THREE.BufferGeometry[] = [], parts2: THREE.BufferGeometry[] = []; for (let i = 0; i < 44; i++) { const s = -400 + i * 52 + rnd() * 30, side = i % 2 ? 1 : -1, r = 50 + rnd() * 70; (i % 3 ? parts : parts2).push(new THREE.ConeGeometry(r, 26 + rnd() * 40, 7).translate(X(s), 8, side * (330 + rnd() * 120))); } root.add(new THREE.Mesh(mergeGeometries(parts)!, M.hill), new THREE.Mesh(mergeGeometries(parts2)!, M.hill2)); }
  const clouds: THREE.Mesh[] = []; for (let i = 0; i < 26; i++) { const parts = [0, 1, 2, 3, 4].map((k) => new THREE.IcosahedronGeometry(9 + rnd() * 8, 1).translate((k - 2) * 12, rnd() * 5, rnd() * 8)); const c = new THREE.Mesh(mergeGeometries(parts)!, M.cloud); c.position.set(X(-300 + rnd() * 1900), 95 + rnd() * 60, (rnd() < 0.5 ? -1 : 1) * (150 + rnd() * 330)); c.scale.set(1.4, 0.7, 1); c.layers.set(NOINK); root.add(c); clouds.push(c); }

  /* ===== houses ===== */
  const house = (x: number, z: number, ry: number, wall: THREE.Material, roof: "thatch" | "tile" | "flat", w = 6, d = 5, h = 3, parent: THREE.Object3D = root) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; parent.add(g);
    box(w, h, d, wall, 0, h / 2, 0, g); box(w + 0.5, 0.35, d + 0.5, M.clay, 0, 0.17, 0, g);
    if (roof === "flat") { box(w + 0.4, 0.3, d + 0.4, M.cream, 0, h + 0.15, 0, g); box(w + 0.4, 0.5, 0.2, M.cream, 0, h + 0.5, d / 2 + 0.1, g); }
    else { const rg = new THREE.CylinderGeometry(0.01, (d + 1.6) / Math.SQRT2, 1.9, 4, 1).rotateY(Math.PI / 4).scale((w + 1.6) / (d + 1.6), 1, 1); const r = sh(new THREE.Mesh(rg, roof === "thatch" ? M.thatch : M.tile)); r.position.y = h + 0.95; g.add(r); }
    box(1.1, 2.0, 0.14, M.woodD, -w * 0.18, 1.0, d / 2 + 0.04, g); box(1.3, 0.14, 0.2, M.blue, -w * 0.18, 2.08, d / 2 + 0.06, g);
    box(1.0, 0.9, 0.12, M.blue, w * 0.24, 1.75, d / 2 + 0.04, g); box(1.2, 0.1, 0.3, M.wood, w * 0.24, 1.26, d / 2 + 0.1, g);
    box(w * 0.5, 0.3, 1.3, M.clay, w * 0.1, 0.3, d / 2 + 0.75, g);                                    // otla (front step)
    return g;
  };
  const tulsiPlant = (x: number, z: number, parent: THREE.Object3D = root) => { const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g); box(0.8, 0.9, 0.8, M.mudW, 0, 0.45, 0, g); box(0.95, 0.14, 0.95, M.red, 0, 0.92, 0, g); const p = sh(new THREE.Mesh(new THREE.IcosahedronGeometry(0.45, 1), M.tulsi)); p.position.y = 1.45; p.scale.y = 1.3; g.add(p); cyl(0.05, 0.05, 0.3, M.orange, 0.3, 1.12, 0.3, g, 6); return g; };
  const charpai = (x: number, z: number, ry: number, parent: THREE.Object3D = root) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; parent.add(g); box(1.9, 0.1, 0.95, M.cream, 0, 0.5, 0, g); for (const [a, b] of [[-0.9, -0.42], [0.9, -0.42], [-0.9, 0.42], [0.9, 0.42]]) cyl(0.05, 0.05, 0.5, M.woodD, a, 0.25, b, g, 6); for (const b of [-0.46, 0.46]) box(1.95, 0.08, 0.08, M.woodD, 0, 0.52, b, g); return g; };
  const pot = (x: number, y: number, z: number, m: THREE.Material, parent: THREE.Object3D = root, s = 1) => { const p = sh(new THREE.Mesh(new THREE.SphereGeometry(0.26 * s, 12, 10), m)); p.scale.y = 0.9; p.position.set(x, y + 0.24 * s, z); parent.add(p); cyl(0.12 * s, 0.16 * s, 0.1 * s, m, x, y + 0.5 * s, z, parent, 10); return p; };

  /* ===== RAMPUR VILLAGE (S -150..-30), houses on both sides, the well, cattle shed; Chintu's courtyard at PLACE.home on +z ===== */
  const village = new THREE.Group(); root.add(village);
  { const walls = [M.mud, M.mudW, M.mudB, M.mudP, M.brick, M.cream];
    let k = 0; for (let s = -160; s <= -36; s += 13) for (const side of [-1, 1]) { if (side === 1 && Math.abs(s - PLACE.home) < 9) continue; if (side === -1 && Math.abs(s + 72) < 9) continue; k++; house(X(s + rnd() * 2), side * (ROAD_W / 2 + 8.5 + rnd() * 3), side === 1 ? Math.PI : 0, walls[k % walls.length], k % 3 === 0 ? "tile" : k % 3 === 1 ? "thatch" : "flat", 5.4 + rnd() * 1.6, 4.6 + rnd(), 2.8 + rnd() * 0.5, village); if (k % 2) tulsiPlant(X(s + 3.4), side * (ROAD_W / 2 + 4.6), village); }
    for (let s = -165; s <= -40; s += 21) for (const side of [-1, 1]) house(X(s + 6), side * (ROAD_W / 2 + 22 + rnd() * 5), side === 1 ? Math.PI : 0, walls[(k++) % walls.length], k % 2 ? "thatch" : "tile", 6, 5, 3, village);
    // Chintu and Dadi's home: a bigger sky-blue house set back, courtyard in front (toward the road) with a charpai, tulsi, pots
    house(X(PLACE.home), ROAD_W / 2 + 13, Math.PI, M.mudB, "tile", 8, 5.6, 3.2, village); tulsiPlant(X(PLACE.home) - 3.6, ROAD_W / 2 + 7.4, village); charpai(X(PLACE.home) + 1.2, ROAD_W / 2 + 7.2, 0.15, village);
    pot(X(PLACE.home) + 4.2, 0, ROAD_W / 2 + 9.6, M.clay, village, 1.3); pot(X(PLACE.home) + 4.9, 0, ROAD_W / 2 + 9.1, M.clay, village, 1); box(0.1, 1.1, 5, M.woodD, X(PLACE.home) - 6, 0.55, ROAD_W / 2 + 7.5, village); box(0.1, 1.1, 5, M.woodD, X(PLACE.home) + 6, 0.55, ROAD_W / 2 + 7.5, village);
    // the well (far side of the road, S -72) with a pulley frame and pots
    const wx = X(-72), wz = -(ROAD_W / 2 + 8); const ring = sh(new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.6, 0.9, 20, 1, true), M.brick)); (ring.material as THREE.MeshStandardMaterial).side = THREE.DoubleSide; ring.position.set(wx, 0.45, wz); village.add(ring);
    const wtr = new THREE.Mesh(new THREE.CircleGeometry(1.45, 20).rotateX(-Math.PI / 2), M.water); wtr.position.set(wx, 0.5, wz); village.add(wtr); const rim = sh(new THREE.Mesh(new THREE.TorusGeometry(1.55, 0.14, 8, 22).rotateX(Math.PI / 2), M.stone)); rim.position.set(wx, 0.92, wz); village.add(rim);
    for (const sx of [-1.7, 1.7]) cyl(0.09, 0.11, 2.9, M.woodD, wx + sx, 1.45, wz, village, 8); const bar = cyl(0.08, 0.08, 3.6, M.woodD, wx, 2.85, wz, village, 8); bar.rotation.z = Math.PI / 2; cyl(0.28, 0.28, 0.14, M.wood, wx, 2.6, wz, village, 14).rotation.x = Math.PI / 2;
    pot(wx + 2.2, 0, wz + 1.0, M.brass, village, 1.1); pot(wx - 2.3, 0, wz + 0.6, M.clay, village, 1.1); pot(wx + 0.4, 0, wz + 2.2, M.brass, village, 0.9);
    // cattle shed (near side, S -98): posts + thatch, a trough
    const cx = X(-96), cz = ROAD_W / 2 + 9; for (const [a, b] of [[-2.6, -1.8], [2.6, -1.8], [-2.6, 1.8], [2.6, 1.8]]) cyl(0.1, 0.12, 2.6, M.woodD, cx + a, 1.3, cz + b, village, 7); const th = sh(new THREE.Mesh(new THREE.BoxGeometry(6.2, 0.3, 4.6), M.thatch)); th.position.set(cx, 2.75, cz); th.rotation.x = -0.12; village.add(th); box(2.4, 0.5, 0.7, M.clay, cx, 0.25, cz - 2.6, village);
  }
  /* ===== BANYAN BUS STOP (S 0): the big tree, bench, chai stall, on the door side (+z) ===== */
  const stop = new THREE.Group(); stop.position.set(X(PLACE.stop), 0, 0); root.add(stop);
  { const bz = ROAD_W / 2 + 7.5, bx = 6;
    const trunk = sh(new THREE.Mesh(new THREE.CylinderGeometry(1.3, 2.0, 5.2, 12), M.trunk)); trunk.position.set(bx, 2.6, bz); stop.add(trunk);
    for (let i = 0; i < 12; i++) { const a = (i / 12) * 6.28 + rnd(), r = 3 + rnd() * 3.4; cyl(0.07 + rnd() * 0.07, 0.1 + rnd() * 0.08, 4.6 + rnd(), M.trunk, bx + Math.cos(a) * r, 2.4, bz + Math.sin(a) * r * 0.8, stop, 6); }   // aerial roots
    const cg: THREE.BufferGeometry[] = []; for (let i = 0; i < 16; i++) { const a = (i / 16) * 6.28, r = 2.5 + (i % 3) * 2.1; cg.push(new THREE.IcosahedronGeometry(3 + rnd() * 1.4, 1).translate(Math.cos(a) * r, 7.4 + rnd() * 2.4, Math.sin(a) * r * 0.85)); } cg.push(new THREE.IcosahedronGeometry(4.6, 1).translate(0, 9.6, 0));
    const crown = sh(new THREE.Mesh(mergeGeometries(cg)!, M.leaf3)); crown.position.set(bx, 0, bz); stop.add(crown);
    const chab = sh(new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.4, 0.55, 18), M.clay)); chab.position.set(bx, 0.27, bz); stop.add(chab);                                // chabutra round the trunk
    box(2.6, 0.12, 0.6, M.wood, -1.5, 0.52, ROAD_W / 2 + 3.4, stop); for (const a of [-2.6, -0.4]) box(0.14, 0.5, 0.5, M.woodD, a, 0.25, ROAD_W / 2 + 3.4, stop);                // bench
    // chai stall: counter, striped awning, kettle + glasses, a sign
    const cs = new THREE.Group(); cs.position.set(-8.5, 0, ROAD_W / 2 + 5.2); cs.rotation.y = 3.67; stop.add(cs);
    box(3.0, 1.0, 1.1, M.wood, 0, 0.5, 0, cs); box(3.2, 0.1, 1.3, M.cream, 0, 1.05, 0, cs); for (const a of [-1.5, 1.5]) for (const b of [-0.6, 0.6]) cyl(0.05, 0.05, 2.5, M.woodD, a, 1.25, b, cs, 6);
    for (let k = 0; k < 6; k++) { const aw = box(0.55, 0.06, 1.9, k % 2 ? M.red : M.white, -1.37 + k * 0.55, 2.5, 0.1, cs); aw.rotation.x = 0.16; }
    const kt = sh(new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 10), M.steel)); kt.position.set(-0.8, 1.32, 0); cs.add(kt); cyl(0.3, 0.34, 0.3, M.clay, 0.2, 1.25, -0.1, cs, 12);
    for (let k = 0; k < 5; k++) cyl(0.045, 0.035, 0.11, M.glass, 0.8 + (k % 3) * 0.13, 1.16, 0.3 - Math.floor(k / 3) * 0.14, cs, 8);
    const sg = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.5), new THREE.MeshStandardMaterial({ map: signTex("चाय की दुकान", "#E8283E", "#FFF6C8", 512, 100) })); sg.position.set(0, 2.2, 0.72); cs.add(sg);
    // bus stop board
    cyl(0.06, 0.06, 2.6, M.iron, 3.2, 1.3, ROAD_W / 2 + 1.7, stop, 8); const bd = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.6), new THREE.MeshStandardMaterial({ map: signTex("रामपुर बस स्टॉप", "#1E6AE0", "#FFFFFF", 512, 180), side: THREE.DoubleSide })); bd.position.set(3.2, 2.5, ROAD_W / 2 + 1.7); stop.add(bd);
    // baskets of vegetables waiting by the road
    for (const [a, b, m] of [[-3.6, 2.2, M.red], [-4.3, 2.6, M.green], [-3.9, 3.0, M.orange]] as [number, number, THREE.Material][]) { cyl(0.36, 0.28, 0.32, M.hay, a, 0.16, ROAD_W / 2 + b, stop, 12); const v = sh(new THREE.Mesh(new THREE.SphereGeometry(0.3, 10, 8), m)); v.scale.y = 0.5; v.position.set(a, 0.36, ROAD_W / 2 + b); stop.add(v); }
  }
  /* ===== DUCK POND (S 140, door side) ===== */
  const pond = new THREE.Group(); pond.position.set(X(PLACE.pond), 0, ROAD_W / 2 + 21); root.add(pond);
  { const w = new THREE.Mesh(new THREE.CircleGeometry(15, 40).rotateX(-Math.PI / 2), M.water); w.scale.set(1.35, 1, 1); w.position.y = 0.03; w.receiveShadow = true; pond.add(w); const bank = new THREE.Mesh(new THREE.RingGeometry(14.6, 16.6, 40).rotateX(-Math.PI / 2), M.earth); bank.scale.set(1.35, 1, 1); bank.position.y = 0.05; pond.add(bank);
    for (let i = 0; i < 16; i++) { const a = rnd() * 6.28, r = 3 + rnd() * 10; const lp = new THREE.Mesh(new THREE.CircleGeometry(0.5 + rnd() * 0.4, 9).rotateX(-Math.PI / 2), M.leaf2); lp.position.set(Math.cos(a) * r * 1.3, 0.06, Math.sin(a) * r); pond.add(lp); if (i % 3 === 0) { const fl = sh(new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.4, 6), M.pink)); fl.position.set(Math.cos(a) * r * 1.3, 0.28, Math.sin(a) * r); fl.rotation.x = Math.PI; pond.add(fl); } }
    for (let i = 0; i < 20; i++) { const a = rnd() * 6.28; const rd = sh(new THREE.Mesh(new THREE.ConeGeometry(0.1, 1.6 + rnd(), 4), M.leaf)); rd.position.set(Math.cos(a) * 15.6 * 1.35, 0.8, Math.sin(a) * 15.6); pond.add(rd); } }
  // ducks: little 3D birds that paddle in a loop (white body, orange bill)
  const duckGeo = mergeGeometries([new THREE.SphereGeometry(0.34, 10, 8).scale(1.5, 0.9, 1), new THREE.SphereGeometry(0.2, 10, 8).translate(-0.42, 0.36, 0), new THREE.ConeGeometry(0.16, 0.36, 4).rotateZ(-Math.PI / 2 - 0.5).translate(0.52, 0.2, 0)])!;
  const billGeo = new THREE.ConeGeometry(0.07, 0.24, 5).rotateZ(Math.PI / 2).translate(-0.7, 0.34, 0);
  const NDUCK = 14, duckIM = new THREE.InstancedMesh(duckGeo, std("#FFFFFF", { roughness: 0.6 }), NDUCK), billIM = new THREE.InstancedMesh(billGeo, M.orange, NDUCK); duckIM.castShadow = true; duckIM.frustumCulled = billIM.frustumCulled = false; pond.add(duckIM, billIM);
  const dd = new THREE.Object3D(); const setDucks = (t: number) => { for (let i = 0; i < NDUCK; i++) { const row = i % 2, k = Math.floor(i / 2), a = t * 0.16 + k * 0.42 + row * 3.2, r = 6 + row * 4; dd.position.set(Math.cos(a) * r * 1.3, 0.16 + Math.sin(t * 3 + i) * 0.03, Math.sin(a) * r); dd.rotation.set(0, -a + Math.PI / 2 + Math.PI, Math.sin(t * 2.4 + i) * 0.06); dd.scale.setScalar(i % 5 === 4 ? 0.62 : 1); dd.updateMatrix(); duckIM.setMatrixAt(i, dd.matrix); billIM.setMatrixAt(i, dd.matrix); } duckIM.instanceMatrix.needsUpdate = billIM.instanceMatrix.needsUpdate = true; };

  /* ===== THE BUS: old blue-and-yellow rural bus. Local: front -x, door side +z, floor at BUS.floor ===== */
  const bus = new THREE.Group(), busBody = new THREE.Group(); bus.add(busBody); root.add(bus);
  const wallL = new THREE.Group(), wallR = new THREE.Group(), roofG = new THREE.Group(), frontG = new THREE.Group(); busBody.add(wallL, wallR, roofG, frontG);
  const wheels: THREE.Object3D[] = []; let doorG: THREE.Group, steer: THREE.Object3D;
  { const L = BUS.len, W = BUS.w, F = BUS.floor, R = BUS.roof, hw = W / 2, sill = F + 0.8, top = R - 0.42;
    // chassis + floor
    box(L, 0.16, W, M.busFloor, 0, F - 0.08, 0, busBody); box(L - 0.4, 0.3, W - 0.5, M.rubber, 0, F - 0.3, 0, busBody);
    // side walls: lower yellow panel with a blue band, window pillars, top band. Inside faces cream.
    const side = (g: THREE.Group, s: number) => {
      const zz = s * hw, door = s > 0;                         // door at the front of the +z side: x -4.2..-3.15
      const x0 = door ? -3.1 : -L / 2 + 0.1, len = L / 2 - x0, cx = x0 + len / 2;
      const twoTone = (m: THREE.Material) => (s > 0 ? [M.busIn, M.busIn, M.busIn, M.busIn, m, M.busIn] : [M.busIn, M.busIn, M.busIn, M.busIn, M.busIn, m]);
      box(len, sill - F - 0.3, 0.07, twoTone(M.busY), cx, F + (sill - F - 0.3) / 2, zz, g); box(len, 0.3, 0.075, twoTone(M.busB), cx, sill - 0.15, zz, g); box(len + (door ? 1.2 : 0), R - top, 0.07, twoTone(M.busB), cx - (door ? 0.6 : 0), (R + top) / 2, zz, g);
      box(len, 0.07, 0.11, M.chrome, cx, F + 0.22, zz + s * 0.02, g);                                           // chrome strip
      for (const x of [x0 + 0.05, ...BUS.rows.map((r) => r + 0.32), L / 2 - 0.05]) box(0.1, top - sill, 0.08, twoTone(M.busY), x, (top + sill) / 2, zz, g);        // pillars sit behind each seat row, so a seated head is always in a window
      for (const y of [0.05, 0.14]) box(len, 0.035, 0.035, M.iron, cx, sill + (top - sill) * y, zz + s * 0.03, g);        // window grille bars
      box(len, F - 0.54, 0.06, M.busY, cx, (F + 0.5) / 2, zz, g);                                          // skirt below the floor
    };
    side(wallL, 1); side(wallR, -1);
    // door (front-left, opens by folding flat against the body)
    doorG = new THREE.Group(); doorG.position.set(-3.1, 0, hw); wallL.add(doorG); box(1.0, R - F - 0.5, 0.06, M.busB, -0.52, F + (R - F - 0.5) / 2, 0, doorG); box(0.7, 0.7, 0.07, M.glass, -0.52, F + 1.35, 0, doorG);
    box(1.0, 0.07, 0.5, M.chrome, -3.62, F - 0.28, hw - 0.2, busBody); box(1.0, 0.07, 0.5, M.chrome, -3.62, F - 0.02, hw - 0.5, busBody);                            // steps
    box(0.1, R - F, 0.08, M.busY, -4.2, (R + F) / 2, hw, wallL);
    // rear wall with a small window, ladder
    box(0.07, sill - F + 0.2, W, [M.busY, M.busIn, M.busIn, M.busIn, M.busIn, M.busIn], L / 2, F + (sill - F + 0.2) / 2, 0, busBody); box(0.07, R - top, W, M.busB, L / 2, (R + top) / 2, 0, busBody); for (const z of [-hw + 0.05, 0, hw - 0.05]) box(0.08, top - sill, 0.1, M.busY, L / 2, (top + sill) / 2, z, busBody);
    box(0.07, F - 0.54, W, M.busY, L / 2, (F + 0.5) / 2, 0, busBody);
    for (const z of [-0.5, -0.2]) cyl(0.025, 0.025, R - 0.9, M.chrome, L / 2 + 0.08, (R + 0.9) / 2, z, busBody, 6); for (let y = 1.1; y < R; y += 0.36) box(0.03, 0.03, 0.3, M.chrome, L / 2 + 0.08, y, -0.35, busBody);
    box(0.5, 0.2, W + 0.1, M.chrome, L / 2 + 0.1, 0.55, 0, busBody);                                           // rear bumper
    for (const z of [-0.9, 0.9]) box(0.06, 0.2, 0.3, M.red, L / 2 + 0.05, F + 0.4, z, busBody);
    // front: bonnet-less flat front, windshield, destination board, grille, headlights, bumper
    box(0.08, sill - F + 0.1, W, [M.busIn, M.busY, M.busIn, M.busIn, M.busIn, M.busIn], -L / 2, F + (sill - F + 0.1) / 2, 0, frontG); box(0.08, F - 0.54, W, M.busY, -L / 2, (F + 0.5) / 2, 0, frontG);
    box(0.04, 0.26, W, M.busB, -L / 2 - 0.035, sill - 0.05, 0, frontG);
    for (const z of [-hw + 0.06, 0, hw - 0.06]) box(0.1, top - sill, 0.1, M.busY, -L / 2, (top + sill) / 2, z, frontG);
    const ws = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.2, top - sill).rotateY(-Math.PI / 2), M.glass); ws.position.set(-L / 2 - 0.02, (top + sill) / 2, 0); ws.layers.set(NOINK); frontG.add(ws);
    box(0.12, R - top + 0.1, W, M.busB, -L / 2, (R + top) / 2, 0, frontG);
    const board = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.3, 0.42).rotateY(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: signTex("रामपुर – सोनपुर ग्रामीण सेवा", "#FFF6C8", "#C81E2E", 1024, 180), roughness: 0.6 })); board.position.set(-L / 2 - 0.075, (R + top) / 2 + 0.02, 0); frontG.add(board);
    const side2 = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 0.3), new THREE.MeshStandardMaterial({ map: signTex("रामपुर – सोनपुर ग्रामीण सेवा", "#FFC81E", "#1E3E98", 1024, 100), roughness: 0.6 })); side2.position.set(0.6, F + 0.42, hw + 0.045); wallL.add(side2);
    for (let k = 0; k < 7; k++) box(0.05, 0.05, 1.0, M.chrome, -L / 2 - 0.06, F - 0.05 + k * 0.075 - 0.25, 0, frontG);                                      // grille
    for (const z of [-0.85, 0.85]) { const hl = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.1, 16).rotateZ(Math.PI / 2), M.lampOn)); hl.position.set(-L / 2 - 0.06, F - 0.02, z); frontG.add(hl); const rimL = sh(new THREE.Mesh(new THREE.TorusGeometry(0.18, 0.035, 8, 18).rotateY(Math.PI / 2), M.chrome)); rimL.position.copy(hl.position); rimL.position.x -= 0.03; frontG.add(rimL); }
    box(0.3, 0.22, W + 0.16, M.chrome, -L / 2 - 0.12, 0.5, 0, frontG);
    for (const z of [-hw - 0.22, hw + 0.22]) { cyl(0.02, 0.02, 0.5, M.chrome, -L / 2 + 0.1, sill + 0.5, z, frontG, 6).rotation.x = Math.PI / 2; box(0.05, 0.36, 0.22, M.chrome, -L / 2 + 0.06, sill + 0.5, z + Math.sign(z) * 0.22, frontG); }   // mirrors
    // roof + luggage rack with bundles, trunk, a bicycle-less heap
    box(L + 0.1, 0.1, W + 0.1, [M.busB, M.busB, M.busB, M.busIn, M.busB, M.busB], 0, R + 0.05, 0, roofG);
    for (const z of [-hw + 0.1, hw - 0.1]) cyl(0.03, 0.03, L - 2.4, M.chrome, 0.8, R + 0.42, z, roofG, 6).rotation.z = Math.PI / 2; for (let x = -1.2; x <= 2.8; x += 1) for (const z of [-hw + 0.1, hw - 0.1]) cyl(0.025, 0.025, 0.36, M.chrome, x, R + 0.26, z, roofG, 6);
    const lug: [number, number, number, number, number, THREE.Material][] = [[-0.6, 0.9, 0.5, 0.9, -0.4, M.red], [0.5, 1.1, 0.6, 1.2, 0.3, M.green], [1.7, 0.8, 0.45, 0.7, -0.5, M.wood], [2.4, 0.9, 0.7, 1.0, 0.4, M.blue], [1.3, 0.7, 0.4, 0.6, 0.55, M.orange]];
    for (const [x, w2, h2, d2, z, m] of lug) box(w2, h2, d2, m, x, R + 0.1 + h2 / 2, z, roofG, rnd() * 0.3); for (const [x, z] of [[-0.1, 0.5], [0.9, -0.5]]) { const sack = sh(new THREE.Mesh(new THREE.SphereGeometry(0.42, 10, 8), M.cream)); sack.scale.set(1.2, 0.8, 1); sack.position.set(x, R + 0.45, z); roofG.add(sack); }
    // wheels
    for (const x of [-2.9, 2.6]) for (const z of [-hw + 0.02, hw - 0.02]) { const wg = new THREE.Group(); wg.position.set(x, 0.5, z); busBody.add(wg); const t = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.3, 20).rotateX(Math.PI / 2), M.tyre)); wg.add(t); const hub = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.32, 12).rotateX(Math.PI / 2), M.busY)); wg.add(hub); for (let k = 0; k < 4; k++) { const nut = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.07, 0.34), M.chrome); nut.position.set(Math.cos(k * 1.57) * 0.13, Math.sin(k * 1.57) * 0.13, 0); wg.add(nut); } wheels.push(wg);
      const arch = sh(new THREE.Mesh(new THREE.TorusGeometry(0.58, 0.06, 6, 14, Math.PI), M.busB)); arch.position.set(x, 0.52, z + Math.sign(z) * 0.03); busBody.add(arch); }
    // interior: seats (2 + 2 with an aisle), back bench, poles and a ceiling rail, driver's seat, steering wheel, dashboard, engine cover
    const seat = (x: number, z: number, w: number) => { box(0.46, 0.12, w, M.seat, x, F + BUS.seatH - 0.06, z, busBody); box(0.1, 0.46, w, M.seat, x + 0.25, F + BUS.seatH + 0.2, z, busBody); box(0.05, 0.04, w + 0.02, M.chrome, x + 0.25, F + BUS.seatH + 0.45, z, busBody); for (const dz of [-w / 2 + 0.08, w / 2 - 0.08]) box(0.05, BUS.seatH - 0.1, 0.05, M.chrome, x, F + (BUS.seatH - 0.1) / 2, z + dz, busBody); };
    for (const x of BUS.rows) { seat(x, -0.72, 0.96); seat(x, 0.72, 0.96); }
    box(0.5, 0.12, W - 0.2, M.seat, BUS.bench, F + BUS.seatH - 0.06, 0, busBody); box(0.1, 0.5, W - 0.2, M.seat, BUS.bench + 0.27, F + BUS.seatH + 0.22, 0, busBody); box(0.44, BUS.seatH - 0.24, 0.06, M.seatD, BUS.bench, F + (BUS.seatH - 0.24) / 2 + 0.2, -hw + 0.3, busBody);
    for (const x of [-2.4, 0.2, 2.6]) for (const z of [-0.2, 0.2]) cyl(0.022, 0.022, R - F, M.chrome, x, (R + F) / 2, z, busBody, 6);
    for (const z of [-0.2, 0.2]) cyl(0.018, 0.018, L - 2, M.chrome, 0.3, R - 0.14, z, busBody, 6).rotation.z = Math.PI / 2;
    seat(-3.45, -0.72, 0.7); box(0.5, 0.7, W - 0.3, M.busIn, -4.14, F + 0.35, 0, busBody); box(0.9, 0.5, 0.9, M.seatD, -3.5, F + 0.25, 0.1, busBody);                // dashboard, engine cover
    steer = new THREE.Group(); steer.position.set(-3.86, F + 1.02, -0.72); steer.rotation.z = -0.5; busBody.add(steer); const sw = sh(new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.03, 8, 22).rotateX(Math.PI / 2), M.rubber)); steer.add(sw); for (let k = 0; k < 3; k++) { const sp = new THREE.Mesh(new THREE.BoxGeometry(0.27, 0.025, 0.04), M.chrome); sp.rotation.y = (k * Math.PI * 2) / 3; sp.position.set(Math.cos(-sp.rotation.y) * 0.13, 0, Math.sin(-sp.rotation.y) * 0.13); steer.add(sp); } cyl(0.03, 0.03, 0.5, M.chrome, 0, -0.25, 0, steer, 6);
  }
  const setBus = (s: number, o: { bounce?: number; roll?: number; door?: number; spin?: number; hide?: ("L" | "R" | "roof" | "front")[] } = {}) => {
    bus.position.set(X(s), roadY(s), 0); busBody.position.y = o.bounce ?? 0; busBody.rotation.x = o.roll ?? 0;
    for (const w of wheels) w.rotation.z = (o.spin ?? s / 0.5);
    doorG.rotation.y = -(o.door ?? 0) * 1.5; const hide = o.hide ?? []; wallL.visible = !hide.includes("L"); wallR.visible = !hide.includes("R"); roofG.visible = !hide.includes("roof"); frontG.visible = !hide.includes("front");
  };
  /** seat position in bus-local coords for a seated actor: row index 0..6 (or "bench"), side +1 = door side, window or aisle seat */
  const seatAt = (row: number | "bench", z: number): V3 => [row === "bench" ? BUS.bench - 0.05 : BUS.rows[row] - 0.05, BUS.floor + BUS.seatH, z];

  /* ===== DHABA (S 320, door side): open shed, clay stove with a fire, kettle, benches, charpais ===== */
  const dhaba = new THREE.Group(); dhaba.position.set(X(PLACE.dhaba), 0, ROAD_W / 2 + 7.5); root.add(dhaba);
  const steam: THREE.Mesh[] = [];
  { for (const [a, b] of [[-3.6, -2], [3.6, -2], [-3.6, 2], [3.6, 2]]) cyl(0.1, 0.12, 3.0, M.woodD, a, 1.5, b, dhaba, 7);
    const rf = sh(new THREE.Mesh(new THREE.BoxGeometry(8.4, 0.25, 5.4), M.thatch)); rf.position.set(0, 3.15, 0); rf.rotation.x = -0.1; dhaba.add(rf);
    box(4.4, 0.95, 1.0, M.clay, -1.2, 0.47, -1.2, dhaba); box(4.6, 0.08, 1.2, M.cream, -1.2, 0.98, -1.2, dhaba);                    // counter
    box(1.3, 0.8, 1.1, M.clay, 2.4, 0.4, -1.2, dhaba); const fire = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.36, 0.1), new THREE.MeshStandardMaterial({ color: "#FF8A1E", emissive: C("#FF5A00"), emissiveIntensity: 3 })); fire.position.set(2.4, 0.3, -1.76); dhaba.add(fire);
    const ktl = sh(new THREE.Mesh(new THREE.SphereGeometry(0.34, 14, 10), M.steel)); ktl.scale.y = 0.85; ktl.position.set(2.4, 1.08, -1.2); dhaba.add(ktl); cyl(0.05, 0.03, 0.4, M.steel, 2.75, 1.2, -1.2, dhaba, 6).rotation.z = -0.9;
    for (let k = 0; k < 5; k++) { const st = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), new THREE.MeshBasicMaterial({ color: "#FFFFFF", transparent: true, opacity: 0.5, depthWrite: false })); st.layers.set(NOINK); dhaba.add(st); steam.push(st); }
    for (let k = 0; k < 4; k++) { cyl(0.16, 0.16, 0.34, M.glass, -2.9 + k * 0.5, 1.2, -1.3, dhaba, 10); cyl(0.17, 0.17, 0.05, M.red, -2.9 + k * 0.5, 1.4, -1.3, dhaba, 10); cyl(0.13, 0.13, 0.2, k % 2 ? M.orange : M.yellow, -2.9 + k * 0.5, 1.13, -1.3, dhaba, 8); }   // biscuit jars
    for (let k = 0; k < 6; k++) cyl(0.045, 0.035, 0.11, M.glass, -0.9 + k * 0.16, 1.08, -1.0, dhaba, 8);
    const sg = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 0.7), new THREE.MeshStandardMaterial({ map: signTex("शंकर ढाबा  ·  चाय नाश्ता", "#FFD21E", "#C81E2E", 1024, 150) })); sg.position.set(0, 2.72, -2.75); sg.rotation.y = Math.PI; dhaba.add(sg);
    box(2.6, 0.1, 0.5, M.wood, -0.6, 0.48, -3.3, dhaba); for (const a of [-1.7, 0.5]) box(0.12, 0.48, 0.4, M.woodD, a, 0.24, -3.3, dhaba);
    charpai(4.4, 1.2, 0.3, dhaba); charpai(-5.6, 0.6, -0.2, dhaba); pot(3.6, 0, 1.6, M.clay, dhaba, 1.3); pot(-3.4, 1.0, -0.9, M.brass, dhaba, 0.7); }
  const setSteam = (t: number) => steam.forEach((m, k) => { const u = (t * 0.5 + k / 5) % 1; m.position.set(2.5 + Math.sin(k * 2 + t) * 0.12, 1.4 + u * 1.5, -1.2); m.scale.setScalar(0.6 + u * 1.6); (m.material as THREE.MeshBasicMaterial).opacity = 0.5 * (1 - u); });

  /* ===== RIVER + NARROW BRIDGE (S 452..488): the road climbs 0.5 m onto the deck ===== */
  const BR0 = 452, BR1 = 488, DECK = 0.5;
  const roadY = (sv: number) => { const a = Math.min(1, Math.max(0, (sv - (BR0 - 9)) / 9)), b = Math.min(1, Math.max(0, (BR1 + 9 - sv) / 9)); const k = Math.min(a, b); return DECK * k * k * (3 - 2 * k); };
  { const g = new THREE.Group(); g.position.set(X((BR0 + BR1) / 2), 0, 0); root.add(g);
    const wt = new THREE.Mesh(new THREE.PlaneGeometry(26, 900).rotateX(-Math.PI / 2), std("#22B6F0", { map: waterTex([3, 90]), roughness: 0.2, metalness: 0.15 })); wt.position.y = 0.05; wt.receiveShadow = true; g.add(wt);
    for (const sx of [-1, 1]) { const bk = new THREE.Mesh(new THREE.PlaneGeometry(4, 900).rotateX(-Math.PI / 2), M.earth); bk.position.set(sx * 14.6, 0.04, 0); bk.receiveShadow = true; g.add(bk); }
    box(BR1 - BR0 + 2, 0.34, 5.2, M.stone, 0, DECK - 0.15, 0, g); const dk = new THREE.Mesh(new THREE.PlaneGeometry(BR1 - BR0 + 2, 4.7).rotateX(-Math.PI / 2), M.road); dk.position.y = DECK + 0.03; dk.receiveShadow = true; g.add(dk);
    for (const sx of [-1, 1]) { const rp = sh(new THREE.Mesh(new THREE.BoxGeometry(9.2, 0.3, 8.4), M.earth)); rp.position.set(sx * ((BR1 - BR0) / 2 + 5.4), DECK / 2 - 0.18, 0); rp.rotation.z = -sx * 0.055; g.add(rp); }
    for (const x of [-9, 0, 9]) box(1.4, 1.2, 5.6, M.stone, x, -0.2, 0, g);
    for (const z of [-2.5, 2.5]) { for (let x = -18; x <= 18; x += 3) box(0.26, 1.0, 0.26, x % 2 ? M.white : M.red, x, DECK + 0.5, z, g); for (const y of [0.55, 0.98]) box(37, 0.1, 0.14, M.white, 0, DECK + y, z, g); }
    for (let i = 0; i < 40; i++) { const zz = (rnd() - 0.5) * 300, sx = rnd() < 0.5 ? -1 : 1; if (Math.abs(zz) < 5) continue; const st = sh(new THREE.Mesh(new THREE.IcosahedronGeometry(0.5 + rnd() * 0.8, 0), M.stone)); st.position.set(sx * (12.6 + rnd() * 2), 0.2, zz); st.scale.y = 0.6; g.add(st); if (i % 2) { const rd = sh(new THREE.Mesh(new THREE.ConeGeometry(0.12, 1.8, 4), M.leaf)); rd.position.set(sx * (13 + rnd()), 0.9, zz + 1); g.add(rd); } } }
  { const ph = new THREE.Mesh(new THREE.CircleGeometry(1.1, 18).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#3A3048", roughness: 1 })); ph.scale.set(1.4, 1, 0.8); ph.position.set(X(PLACE.pothole), 0.035, 0.6); root.add(ph); const pw = new THREE.Mesh(new THREE.CircleGeometry(0.7, 16).rotateX(-Math.PI / 2), M.water); pw.scale.set(1.3, 1, 0.7); pw.position.set(X(PLACE.pothole), 0.04, 0.6); root.add(pw); }

  /* ===== BULLOCK CART (driven by the story): bed, two big spoked wheels, hay load, yoke pole ===== */
  const cart = new THREE.Group(); root.add(cart); const cartWheels: THREE.Object3D[] = [];
  { box(3.0, 0.14, 1.7, M.wood, 0, 1.05, 0, cart); for (const z of [-0.85, 0.85]) box(3.0, 0.5, 0.08, M.woodD, 0, 1.36, z, cart); box(0.08, 0.5, 1.7, M.woodD, 1.5, 1.36, 0, cart);
    const hy = sh(new THREE.Mesh(new THREE.SphereGeometry(1.0, 10, 8), M.hay)); hy.scale.set(1.4, 0.8, 0.9); hy.position.set(0.3, 1.7, 0); cart.add(hy);
    for (const z of [-1.0, 1.0]) { const wg = new THREE.Group(); wg.position.set(0.2, 0.85, z); cart.add(wg); const rim = sh(new THREE.Mesh(new THREE.TorusGeometry(0.8, 0.07, 8, 22), M.woodD)); wg.add(rim); for (let k = 0; k < 6; k++) { const sp = sh(new THREE.Mesh(new THREE.BoxGeometry(1.56, 0.07, 0.06), M.wood)); sp.rotation.z = (k * Math.PI) / 6; wg.add(sp); } cyl(0.14, 0.14, 0.2, M.woodD, 0, 0, 0, wg, 10).rotation.x = Math.PI / 2; cartWheels.push(wg); }
    const pole = cyl(0.06, 0.06, 3.4, M.woodD, -3.0, 1.0, 0, cart, 6); pole.rotation.z = Math.PI / 2; box(0.12, 0.12, 2.0, M.woodD, -4.5, 1.12, 0, cart); }
  const setCart = (sv: number, on = true) => { cart.visible = on; cart.position.set(X(sv), 0, 0.5); for (const w of cartWheels) w.rotation.z = sv / 0.85; };

  /* ===== FALLEN BRANCH (S 960) and loose twigs ===== */
  const branch = new THREE.Group(); root.add(branch); const twigs: THREE.Group[] = [];
  { const tr = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.42, 8.4, 9).rotateX(Math.PI / 2), M.trunk)); tr.position.y = 0.42; branch.add(tr);
    for (const [z, a, l] of [[-2.6, 0.9, 2.6], [-0.8, -0.8, 2.2], [1.2, 1.0, 2.8], [3.0, -0.7, 2.4]]) { const b = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.16, l, 7), M.trunk)); b.position.set(Math.sin(a) * l * 0.4, 0.5 + Math.abs(Math.cos(a)) * l * 0.36, z); b.rotation.z = -a; branch.add(b); const lf = sh(new THREE.Mesh(new THREE.IcosahedronGeometry(1.0 + rnd() * 0.4, 1), rnd() < 0.5 ? M.leaf : M.leaf2)); lf.position.set(Math.sin(a) * l * 0.9, 0.7 + Math.abs(Math.cos(a)) * l * 0.7, z); lf.scale.y = 0.7; branch.add(lf); }
    for (let k = 0; k < 7; k++) { const tg = new THREE.Group(); const b = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.06, 1.5, 6).rotateZ(Math.PI / 2), M.trunk)); b.position.y = 0.1; tg.add(b); const lf = sh(new THREE.Mesh(new THREE.IcosahedronGeometry(0.36, 0), M.leaf2)); lf.position.set(0.6, 0.24, 0); lf.scale.y = 0.6; tg.add(lf); root.add(tg); twigs.push(tg); } }
  /** k: 0 = lying across the road, 1 = dragged clear to the far verge; tw[i]: the same for each loose twig */
  const setBranch = (k: number, tw: number[] = []) => { branch.position.set(X(PLACE.branch) - k * 1.5, 0, -k * 8.4); branch.rotation.y = 0.18 + k * 1.1; twigs.forEach((t, i) => { const u = tw[i] ?? k; t.position.set(X(PLACE.branch) + 2.4 + (i % 3) * 1.1, 0, -2.2 + i * 0.75 + u * (i % 2 ? 7 : -7)); t.rotation.y = i * 1.3 + u * 2; t.visible = u < 0.98; }); };
  // rain: streaks falling in a box that follows the camera
  const NR = 1100, rainIM = new THREE.InstancedMesh(new THREE.BoxGeometry(0.018, 0.7, 0.018), new THREE.MeshBasicMaterial({ color: "#DCEBFF", transparent: true, opacity: 0.55, depthWrite: false }), NR); rainIM.layers.set(NOINK); rainIM.frustumCulled = false; root.add(rainIM);
  const rseed = Array.from({ length: NR }, () => [rnd(), rnd(), rnd()]), rd = new THREE.Object3D();
  const setRain = (k: number, t: number, cam: THREE.Vector3) => { rainIM.visible = k > 0.01; if (k <= 0.01) return; rainIM.count = Math.round(NR * Math.min(1, k)); for (let i = 0; i < rainIM.count; i++) { const [a, b, c] = rseed[i]; rd.position.set(cam.x + (a - 0.5) * 30, cam.y - 3 + ((b * 13 - t * (15 + c * 5)) % 13 + 13) % 13, cam.z + (c - 0.5) * 30); rd.rotation.set(0, 0, 0.1); rd.updateMatrix(); rainIM.setMatrixAt(i, rd.matrix); } rainIM.instanceMatrix.needsUpdate = true; };

  /* ===== ROADSIDE MARKET (S 1120..1290): shops with awnings and Hindi boards, a temple, hand carts ===== */
  const shopNames: [string, string, string][] = [["किराना स्टोर", "#1FAE6A", "#FFF6C8"], ["मिठाई भंडार", "#E8283E", "#FFE46A"], ["सब्ज़ी मंडी", "#FF8A1E", "#FFFFFF"], ["साइकिल रिपेयर", "#2456C8", "#FFFFFF"], ["दर्जी की दुकान", "#8E4FD8", "#FFE46A"], ["चाय नाश्ता", "#C81E2E", "#FFF6C8"], ["फल भंडार", "#12784A", "#FFE46A"], ["जनरल स्टोर", "#1E6AE0", "#FFFFFF"]];
  const shop = (x: number, z: number, side: number, i: number, parent: THREE.Object3D = root) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = side > 0 ? Math.PI : 0; parent.add(g); const w = 5.2, walls = [M.cream, M.mudP, M.mudB, M.mudW, M.yellow];
    box(w, 3.4, 4.4, walls[i % walls.length], 0, 1.7, 0, g); box(w + 0.3, 0.3, 4.7, M.cream, 0, 3.55, 0, g); box(w - 1.2, 2.3, 0.2, std("#3A2E3A"), 0, 1.25, 2.16, g); box(w - 1.0, 0.9, 0.9, M.wood, 0, 0.45, 2.7, g);
    const [nm, bg, fg] = shopNames[i % shopNames.length]; const sg = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.4, 0.8), new THREE.MeshStandardMaterial({ map: signTex(nm, bg, fg, 768, 150) })); sg.position.set(0, 3.0, 2.24); g.add(sg);
    for (let k = 0; k < 5; k++) { const aw = box((w + 0.2) / 5, 0.06, 1.7, k % 2 ? M.white : [M.red, M.green, M.blue, M.orange][i % 4], -w / 2 - 0.1 + (k + 0.5) * ((w + 0.2) / 5), 2.45, 3.0, g); aw.rotation.x = 0.22; }
    for (let k = 0; k < 6; k++) { const v = sh(new THREE.Mesh(new THREE.SphereGeometry(0.2, 8, 6), [M.red, M.orange, M.green, M.yellow][(k + i) % 4])); v.position.set(-1.6 + k * 0.62, 1.02, 2.7 + (k % 2) * 0.2); g.add(v); } return g; };
  const market = new THREE.Group(); root.add(market);
  { let i = 0; for (let sv = 1126; sv <= 1288; sv += 7.2) for (const side of [-1, 1]) { if (side === 1 && sv > 1298) continue; shop(X(sv), side * (ROAD_W / 2 + 7.4), side, i++, market); }
    for (let sv = 1110; sv <= 1410; sv += 12) for (const side of [-1, 1]) house(X(sv + 4), side * (ROAD_W / 2 + 19 + rnd() * 6), side === 1 ? Math.PI : 0, [M.mudW, M.mudB, M.mudP, M.cream][(i++) % 4], "flat", 6, 5, 3.4 + (i % 3) * 2.2, market);
    // temple (far side, S 1104): white shikhara, steps, saffron flag, a bell
    const tx = X(1104), tz = -(ROAD_W / 2 + 11); box(6, 0.6, 6, M.stone, tx, 0.3, tz, market); box(4.4, 3.2, 4.4, M.white, tx, 2.2, tz, market); const shk = sh(new THREE.Mesh(new THREE.ConeGeometry(2.6, 5.4, 8), M.white)); shk.position.set(tx, 6.5, tz); market.add(shk); const kl = sh(new THREE.Mesh(new THREE.SphereGeometry(0.34, 10, 8), M.brass)); kl.position.set(tx, 9.4, tz); market.add(kl);
    cyl(0.04, 0.04, 2.2, M.brass, tx, 10.6, tz, market, 6); const fl = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.9), new THREE.MeshStandardMaterial({ color: "#FF7A1E", side: THREE.DoubleSide })); fl.position.set(tx - 0.8, 11.2, tz); market.add(fl); box(1.6, 2.2, 0.2, std("#3A2E3A"), tx, 1.7, tz + 2.22, market); const bell = sh(new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.36, 10), M.brass)); bell.position.set(tx, 3.3, tz + 2.6); market.add(bell);
    // hand carts with fruit and vegetables on the verge
    for (const [sv, side, m1, m2] of [[1140, 1, M.orange, M.yellow], [1168, -1, M.red, M.green], [1204, 1, M.green, M.red], [1236, -1, M.yellow, M.orange], [1262, 1, M.red, M.yellow]] as [number, number, THREE.Material, THREE.Material][]) { const g = new THREE.Group(); g.position.set(X(sv), 0, side * (ROAD_W / 2 + 2.4)); market.add(g); box(2.0, 0.12, 1.2, M.wood, 0, 0.9, 0, g); for (const a of [-0.7, 0.7]) { const w2 = sh(new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.05, 6, 16), M.tyre)); w2.position.set(a, 0.4, 0.62); g.add(w2); const w3 = w2.clone(); w3.position.z = -0.62; g.add(w3); } for (let k = 0; k < 14; k++) { const v = sh(new THREE.Mesh(new THREE.SphereGeometry(0.17, 8, 6), k % 2 ? m1 : m2)); v.position.set(-0.8 + (k % 5) * 0.4, 1.08 + Math.floor(k / 10) * 0.2, -0.4 + (Math.floor(k / 5) % 2) * 0.5 + (k > 9 ? 0.25 : 0)); g.add(v); } }
  }
  /* ===== SONPUR BUS STAND (S 1320, door side): yard, shelter with a board, parked buses, cycle rickshaws ===== */
  const stand = new THREE.Group(); stand.position.set(X(PLACE.stand), 0, 0); root.add(stand);
  { const yard = new THREE.Mesh(new THREE.PlaneGeometry(90, 46).rotateX(-Math.PI / 2), std("#C8BCA8", { map: paintTex([30, 16]), roughness: 0.95 })); yard.position.set(-6, 0.015, 14); yard.receiveShadow = true; stand.add(yard);
    for (const x of [-9, -3, 3, 9]) cyl(0.12, 0.12, 3.4, M.iron, x, 1.7, ROAD_W / 2 + 7.5, stand, 8); box(21, 0.2, 5, M.tile, 0, 3.5, ROAD_W / 2 + 8.6, stand).rotation.x = 0.1; box(20, 0.1, 0.5, M.wood, 0, 0.5, ROAD_W / 2 + 9.6, stand);
    const sg = new THREE.Mesh(new THREE.PlaneGeometry(9, 1.1), new THREE.MeshStandardMaterial({ map: signTex("सोनपुर बस स्टैंड", "#1E3E98", "#FFFFFF", 1024, 130) })); sg.position.set(0, 4.3, ROAD_W / 2 + 6.3); sg.rotation.y = Math.PI; stand.add(sg); box(9.3, 1.3, 0.12, M.white, 0, 4.3, ROAD_W / 2 + 6.38, stand);
    const pbus = (x: number, z: number, ry: number, c1: THREE.Material, c2: THREE.Material) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; stand.add(g); box(10, 1.3, 2.9, c1, 0, 1.5, 0, g); box(10, 1.2, 2.9, std("#2A3A5A", { roughness: 0.2, metalness: 0.4 }), 0, 2.75, 0, g); box(10.1, 0.5, 3.0, c2, 0, 3.55, 0, g); for (let k = 0; k < 9; k++) box(0.12, 1.2, 2.95, c2, -4.6 + k * 1.15, 2.75, 0, g); for (const a of [-3.2, 3.0]) for (const b of [-1.4, 1.4]) { const w2 = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.58, 0.58, 0.3, 16).rotateX(Math.PI / 2), M.tyre)); w2.position.set(a, 0.58, b); g.add(w2); } for (const b of [-1, 1]) { const hl = new THREE.Mesh(new THREE.SphereGeometry(0.18, 10, 8), M.lampOn); hl.position.set(-5.02, 1.3, b); g.add(hl); } };
    pbus(-22, ROAD_W / 2 + 13, 0.5, M.red, M.white); pbus(-30, ROAD_W / 2 + 24, 0.9, M.green, M.cream); pbus(17, ROAD_W / 2 + 22, -0.35, M.orange, M.white);
    const rick = (x: number, z: number, ry: number, c: THREE.Material) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; stand.add(g); box(1.2, 0.5, 1.1, c, 0.5, 0.75, 0, g); const hood = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 1.1, 12, 1, false, 0, Math.PI).rotateX(Math.PI / 2).rotateY(Math.PI / 2), c)); hood.position.set(0.7, 1.05, 0); g.add(hood); for (const [a, b] of [[0.6, -0.62], [0.6, 0.62], [-1.1, 0]]) { const w2 = sh(new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.04, 6, 18), M.tyre)); w2.position.set(a, 0.44, b); g.add(w2); } cyl(0.03, 0.03, 1.5, M.iron, -0.4, 0.7, 0, g, 6).rotation.z = 1.1; cyl(0.03, 0.03, 0.7, M.iron, -1.0, 1.05, 0, g, 6).rotation.x = Math.PI / 2; };
    rick(-21, ROAD_W / 2 + 4.4, 0.2, M.yellow); rick(-24.5, ROAD_W / 2 + 5.4, -0.1, M.green); rick(9, ROAD_W / 2 + 4.6, 2.9, M.pink);
    let i = 3; for (let x = -34; x <= 30; x += 7.2) shop(x, ROAD_W / 2 + 34, 1, i++, stand); for (let x = -34; x <= 30; x += 7.2) shop(x, -(ROAD_W / 2 + 7.4), -1, i++, stand);
  }
  // muddy paw prints on the bus floor by the back bench (story clue)
  const paws = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.8).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: canvasTex(384, 204, (g) => { g.clearRect(0, 0, 384, 204); g.fillStyle = "#E2BC84"; for (const [x, y, r] of [[60, 60, 0.3], [130, 140, -0.2], [200, 70, 0.4], [270, 150, 0], [330, 80, 0.3]]) { g.save(); g.translate(x, y); g.rotate(r); g.beginPath(); g.ellipse(0, 8, 17, 14, 0, 0, 7); g.fill(); for (const [dx, dy] of [[-17, -12], [-6, -22], [7, -22], [18, -12]]) { g.beginPath(); g.ellipse(dx, dy, 6.5, 8, 0, 0, 7); g.fill(); } g.restore(); } }) }));
  paws.position.set(3.2, BUS.floor + 0.012, -0.1); paws.layers.set(NOINK); paws.visible = false; busBody.add(paws);
  // dust puff behind the bus on the dry road
  const dust: THREE.Mesh[] = []; for (let k = 0; k < 8; k++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.7, 8, 6), new THREE.MeshBasicMaterial({ color: "#E8CFA0", transparent: true, opacity: 0.2, depthWrite: false })); d.layers.set(NOINK); root.add(d); dust.push(d); }
  const setDust = (sv: number, t: number, k: number) => dust.forEach((d, i) => { const u = (t * 0.9 + i / 8) % 1; d.visible = k > 0.02; d.position.set(X(sv) + 5.6 + u * 5, 0.5 + u * 1.6, (i % 2 ? 1 : -1) * (1.0 + u * 0.8)); d.scale.setScalar((0.5 + u * 2.2) * k); (d.material as THREE.MeshBasicMaterial).opacity = 0.2 * (1 - u) * Math.min(1, k); });

  /* ===== sky + lights ===== */
  const skyU = { storm: { value: 0 }, warm: { value: 0 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
    vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
    fragmentShader: `uniform float storm; uniform float warm; varying vec3 vP;
      vec3 day(float h){ return mix(mix(vec3(0.80,0.97,1.0), vec3(0.30,0.80,1.0), smoothstep(0.0,0.2,h)), vec3(0.05,0.36,0.95), smoothstep(0.2,0.8,h)); }
      vec3 golden(float h){ return mix(mix(vec3(1.0,0.86,0.50), vec3(1.0,0.66,0.62), smoothstep(0.0,0.22,h)), vec3(0.30,0.52,0.96), smoothstep(0.22,0.8,h)); }
      vec3 rain(float h){ return mix(vec3(0.72,0.78,0.86), vec3(0.36,0.44,0.62), smoothstep(0.0,0.6,h)); }
      void main(){ float h = max(vP.y, 0.0); vec3 col = mix(day(h), golden(h), warm); col = mix(col, rain(h), storm);
        gl_FragColor = vec4(pow(col, vec3(2.2)), 1.0); }` }));
  sky.layers.set(NOINK); sky.renderOrder = -1; root.add(sky);
  const sun = new THREE.DirectionalLight(C("#FFE2B8"), 3.0); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); const sc = sun.shadow.camera as THREE.OrthographicCamera; sc.left = -46; sc.right = 46; sc.top = 46; sc.bottom = -46; sc.near = 1; sc.far = 320; sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.04; sun.shadow.radius = 4; root.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight(C("#B8D4FF"), C("#C8A888"), 1.4); root.add(hemi); const fill = new THREE.DirectionalLight(C("#FFE8D0"), 1.2); root.add(fill, fill.target);
  const cabin = new THREE.PointLight(C("#FFE8C0"), 0, 9, 1.6); cabin.position.set(0, BUS.roof - 0.4, 0); busBody.add(cabin);        // soft fill inside the bus
  setBus(0); setDucks(0); setCart(0, false); setBranch(0); setRain(0, 0, new THREE.Vector3()); setSteam(0); setDust(0, 0, 0);
  return { root, M, std, box, cyl, bus, busBody, setBus, seatAt, setDucks, roadY, dhaba, setSteam, cart, setCart, branch, twigs, setBranch, setRain, market, stand, paws, setDust, village, stop, pond, sun, hemi, fill, cabin, sky, skyU, clouds, house, charpai, pot, tulsiPlant, inst, treeParts, mangoParts };
};

/* ===== light presets ===== */
export type Light = { sun: string; sunI: number; hemiS: string; hemiG: string; hemiI: number; fillI: number; fog: string; fogN: number; fogF: number; warm: number; storm: number; az: number; el: number; card: string; cabin: number };
export const LIGHTS: Record<string, Light> = {
  // sun azimuth is measured from +x toward +z; the home camera side is +z, so az near 1.0-2.0 lights the side we look at
  morning: { sun: "#FFE6B0", sunI: 3.3, hemiS: "#C0E4FF", hemiG: "#C8E0A0", hemiI: 1.5, fillI: 1.2, fog: "#E4F4E0", fogN: 90, fogF: 760, warm: 0.3, storm: 0, az: 2.2, el: 0.42, card: "#FFFAF0", cabin: 5 },
  day: { sun: "#FFF0C8", sunI: 3.4, hemiS: "#AEE0FF", hemiG: "#B8E08A", hemiI: 1.5, fillI: 1.2, fog: "#C4ECFF", fogN: 120, fogF: 900, warm: 0, storm: 0, az: 1.9, el: 0.8, card: "#FFFFFF", cabin: 2.4 },
  cloudy: { sun: "#E8ECFF", sunI: 2.3, hemiS: "#C8D4EC", hemiG: "#A8C898", hemiI: 1.8, fillI: 1.3, fog: "#C8D4E4", fogN: 70, fogF: 620, warm: 0, storm: 0.55, az: 1.9, el: 0.8, card: "#F0F2F8", cabin: 2.6 },
  rain: { sun: "#D4DCF4", sunI: 1.7, hemiS: "#B8C4E0", hemiG: "#90B090", hemiI: 2.0, fillI: 1.3, fog: "#AEBCD0", fogN: 40, fogF: 380, warm: 0, storm: 1, az: 1.9, el: 0.8, card: "#E4E8F4", cabin: 2.8 },
  golden: { sun: "#FFC070", sunI: 3.6, hemiS: "#D0D0FF", hemiG: "#E8C080", hemiI: 1.4, fillI: 1.3, fog: "#FFDDB0", fogN: 90, fogF: 760, warm: 1, storm: 0, az: 1.2, el: 0.36, card: "#FFF2E4", cabin: 2.2 },
};
const cA = new THREE.Color(), cB = new THREE.Color();
const mixHex = (a: string, b: string, k: number) => "#" + cA.set(a).lerp(cB.set(b), k).getHexString();
export const mixLight = (a: Light, b: Light, k: number): Light => { const o = { ...a } as Record<string, unknown>; for (const key of Object.keys(a) as (keyof Light)[]) { const va = a[key], vb = b[key]; o[key] = typeof va === "number" ? va + ((vb as number) - va) * k : mixHex(va as string, vb as string, k); } return o as Light; };
export const applyLight = (w: BWorld, l: Light, target: THREE.Vector3) => {
  w.sun.color.set(l.sun); w.sun.intensity = l.sunI; w.hemi.color.set(l.hemiS); w.hemi.groundColor.set(l.hemiG); w.hemi.intensity = l.hemiI; w.fill.intensity = l.fillI; w.cabin.intensity = l.cabin;
  const d = new THREE.Vector3(Math.cos(l.az) * Math.cos(l.el), Math.sin(l.el), Math.sin(l.az) * Math.cos(l.el)).multiplyScalar(140);
  w.sun.position.copy(target).add(d); w.sun.target.position.copy(target); w.sun.target.updateMatrixWorld();
  w.fill.position.copy(target).add(new THREE.Vector3(-d.x * 0.3, 20, -d.z * 0.3 + 40)); w.fill.target.position.copy(target); w.fill.target.updateMatrixWorld();
  for (const c of w.clouds) c.visible = true; w.skyU.warm.value = l.warm; w.skyU.storm.value = l.storm;
};
