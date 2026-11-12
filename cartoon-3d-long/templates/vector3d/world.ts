// The Great Hedge short's one connected world (three.js, y up). The hedge runs along z = 0 for half a kilometre.
//   POST  x = 0     a customs post on the line: guard hut, watchtower, gate boom across the road, tally board, confiscated salt
//   side A z > 0    British-India side: a village (mud houses, thatch, peepal tree, well, stalls, bullock cart)
//   side B z < 0    the far side: smugglers' camp (tents, salt sacks, camels, scrub, dunes)
//   HUME  x = 22 (side B) the planting stretch: a young row that grows to full size; CAMEL x 30; BREACH x 34-38.5; POST2 x 44 with the tally board
//   era 1998: the hedge, post and camp vanish; crop fields, brick houses and one low bank of earth with a few thorn bushes remain.
//   mech: an x-ray "salt is water" view: water levels either side of the hedge, jets through its gaps, coin stacks.
// Look recipe = the house lit world: PBR + painted canvas textures, real sun shadows, hemisphere fill, N8AO, navy ink, bloom, grade.
import * as THREE from "three";
import { NOINK } from "./ink";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { person } from "./cast";
import { RigPose } from "./rig";

export type V3 = [number, number, number];
const C = (h: string) => new THREE.Color(h);
let seed = 11; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
export const POST = { x: 0, z: 0 }, HUME = { x: 17, z: -6.5 }, CAMEL = { x: 30, z: -2.8 }, BREACH = { x0: 34, x1: 38.5 }, POST2 = { x: 44, z: 0 }, BANK = { x: 40, z: 0 };
export const HEDGE_H = 3.6, HEDGE_T = 4.2; // 12 ft high, 14 ft thick
export const EZ = 3000, LON = { x: -152, z: EZ }, CON = { x: 160, z: EZ }; // the London-to-Constantinople travel set, far from India

/* ---------------- painted canvas textures ---------------- */
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t;
};
const grain = (g: CanvasRenderingContext2D, w: number, h: number, a = 0.06, n = 9000) => { for (let i = 0; i < n; i++) { const k = rnd() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${k},${k},${k},${a * rnd()})`; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 1.5, 1 + rnd() * 1.5); } };
const woodTex = (rep: [number, number] = [1, 1]) => canvasTex(256, 1024, (g) => {
  g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 1024);
  for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(90,50,20,${0.05 + rnd() * 0.12})`; g.lineWidth = 1 + rnd() * 2; g.beginPath(); const x = rnd() * 256; g.moveTo(x, 0); for (let y = 0; y <= 1024; y += 32) g.lineTo(x + Math.sin(y * 0.01 + i) * 6, y); g.stroke(); }
  grain(g, 256, 1024, 0.08, 14000);
}, rep);
const paintTex = (rep: [number, number] = [1, 1]) => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); grain(g, 256, 256, 0.07, 6000); for (let i = 0; i < 20; i++) { g.fillStyle = `rgba(120,100,80,${0.03 + rnd() * 0.04})`; g.fillRect(rnd() * 256, rnd() * 256, 30 + rnd() * 60, 4 + rnd() * 10); } }, rep);
/** dusty earth with grass tufts, pebbles and cart ruts */
const earthTex = () => canvasTex(512, 512, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(150,90,40,${0.04 + rnd() * 0.07})`; g.beginPath(); g.ellipse(rnd() * 512, rnd() * 512, 10 + rnd() * 40, 3 + rnd() * 10, rnd(), 0, 7); g.fill(); }
  for (let i = 0; i < 1600; i++) { const x = rnd() * 512, y = rnd() * 512; g.strokeStyle = `rgba(70,120,30,${0.12 + rnd() * 0.2})`; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 4, y - 4 - rnd() * 6); g.stroke(); }
  for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(90,70,50,${0.25 + rnd() * 0.3})`; g.beginPath(); g.arc(rnd() * 512, rnd() * 512, 1 + rnd() * 2.5, 0, 7); g.fill(); }
  grain(g, 512, 512, 0.08, 12000); }, [40, 40]);
/** hedge foliage: dense small leaves with dark thorn strokes */
const leafTex = () => canvasTex(512, 512, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) { const x = rnd() * 512, y = rnd() * 512; g.fillStyle = rnd() < 0.5 ? `rgba(20,70,20,${0.14 + rnd() * 0.2})` : `rgba(255,255,180,${0.1 + rnd() * 0.16})`; g.beginPath(); g.ellipse(x, y, 5 + rnd() * 5, 2.5 + rnd() * 2, rnd() * 3, 0, 7); g.fill(); }
  for (let i = 0; i < 600; i++) { const x = rnd() * 512, y = rnd() * 512, a = rnd() * 6.28; g.strokeStyle = `rgba(40,25,15,${0.4 + rnd() * 0.4})`; g.lineWidth = 1.6; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 9, y + Math.sin(a) * 9); g.stroke(); }
  for (let i = 0; i < 40; i++) { g.fillStyle = ["#FFE04A", "#FFFFFF"][i % 2]; g.beginPath(); g.arc(rnd() * 512, rnd() * 512, 2.5, 0, 7); g.fill(); } }, [2, 2]);
const thatchTex = () => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 900; i++) { const x = rnd() * 256, y = rnd() * 256; g.strokeStyle = `rgba(110,70,20,${0.15 + rnd() * 0.3})`; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 4, y + 14 + rnd() * 10); g.stroke(); } for (let r = 0; r < 6; r++) { g.fillStyle = "rgba(60,35,10,0.35)"; g.fillRect(0, r * 44 + 40, 256, 3); } }, [3, 3]);
const mudTex = () => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 120; i++) { g.fillStyle = `rgba(150,100,60,${0.05 + rnd() * 0.08})`; g.beginPath(); g.ellipse(rnd() * 256, rnd() * 256, 8 + rnd() * 24, 4 + rnd() * 10, rnd(), 0, 7); g.fill(); } for (let i = 0; i < 10; i++) { g.fillStyle = "rgba(255,255,255,0.5)"; g.beginPath(); g.ellipse(rnd() * 256, rnd() * 256, 10, 3, rnd(), 0, 7); g.fill(); } grain(g, 256, 256, 0.07, 5000); }, [2, 1]);
const tileTex = () => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) { const x = c * 32 + (r % 2) * 16, y = r * 32; g.fillStyle = `rgba(120,30,10,${0.1 + rnd() * 0.14})`; g.beginPath(); g.arc(x + 16, y + 26, 15, Math.PI, 0); g.fill(); g.strokeStyle = "rgba(60,15,5,0.5)"; g.lineWidth = 2; g.stroke(); } }, [3, 3]);
const brickTex = () => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); for (let r = 0; r < 16; r++) for (let c = 0; c < 8; c++) { const x = c * 32 + (r % 2) * 16, y = r * 16; g.fillStyle = `rgba(150,40,20,${0.08 + rnd() * 0.16})`; g.fillRect(x + 1, y + 1, 30, 14); g.strokeStyle = "rgba(240,230,210,0.7)"; g.lineWidth = 2; g.strokeRect(x + 1, y + 1, 30, 14); } }, [2, 2]);
const cropTex = () => canvasTex(512, 512, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 512, 512); for (let r = 0; r < 16; r++) { g.fillStyle = r % 2 ? "rgba(40,110,20,0.25)" : "rgba(120,80,30,0.18)"; g.fillRect(0, r * 32, 512, 32); for (let i = 0; i < 70; i++) { const x = rnd() * 512, y = r * 32 + 6 + rnd() * 20; if (r % 2) { g.strokeStyle = `rgba(20,80,10,${0.3 + rnd() * 0.3})`; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y + 8); g.lineTo(x + (rnd() - 0.5) * 6, y - 8); g.stroke(); } } } grain(g, 512, 512, 0.07, 9000); }, [12, 12]);
const stripeTex = (a: string, b: string, n = 10, vertical = true) => canvasTex(512, 512, (g) => { for (let i = 0; i < n; i++) { g.fillStyle = i % 2 ? a : b; if (vertical) g.fillRect((i * 512) / n, 0, 512 / n + 1, 512); else g.fillRect(0, (i * 512) / n, 512, 512 / n + 1); } grain(g, 512, 512, 0.08, 5000); });
const sandTex = () => canvasTex(512, 512, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(160,110,50,${0.04 + rnd() * 0.06})`; g.beginPath(); g.ellipse(rnd() * 512, rnd() * 512, 8 + rnd() * 30, 2 + rnd() * 5, 0, 0, 7); g.fill(); } grain(g, 512, 512, 0.08, 12000); }, [10, 10]);
/** the tally board: a chalk board with a big number (digits only, no words) */
export const tallyTex = (t: string) => canvasTex(640, 420, (g) => {
  g.fillStyle = "#24302A"; g.fillRect(0, 0, 640, 420); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,255,${0.02 + rnd() * 0.04})`; g.beginPath(); g.ellipse(rnd() * 640, rnd() * 420, 30 + rnd() * 80, 6 + rnd() * 20, rnd(), 0, 7); g.fill(); }
  g.strokeStyle = "#8A5A2A"; g.lineWidth = 26; g.strokeRect(13, 13, 614, 394);
  // tally marks across the top
  g.strokeStyle = "rgba(255,255,255,0.85)"; g.lineWidth = 6; g.lineCap = "round"; for (let k = 0; k < 4; k++) { const x0 = 70 + k * 130; for (let j = 0; j < 4; j++) { g.beginPath(); g.moveTo(x0 + j * 20, 60); g.lineTo(x0 + j * 20 + 4, 130); g.stroke(); } g.beginPath(); g.moveTo(x0 - 10, 120); g.lineTo(x0 + 76, 70); g.stroke(); }
  g.textAlign = "center"; g.textBaseline = "middle"; g.font = "900 170px 'Arial Black', Arial"; g.lineWidth = 10; g.strokeStyle = "rgba(255,255,255,0.25)"; g.strokeText(t, 320, 270); g.fillStyle = "#FFF8E8"; g.fillText(t, 320, 270);
  grain(g, 640, 420, 0.07, 4000);
});

/* ---------------- geometry helpers ---------------- */
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const sh = <T extends THREE.Object3D>(o: T) => { o.castShadow = o.receiveShadow = true; return o; };
const tube = (pts: THREE.Vector3[], r: number, mat: THREE.Material, radial = 8) => sh(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), Math.max(16, pts.length * 6), r, radial, false), mat));
const groundMesh = (w: number, d: number, cx: number, cz: number, mat: THREE.Material, h: (x: number, z: number) => number, seg = 160) => {
  const g = new THREE.PlaneGeometry(w, d, seg, seg); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) + cx, z = p.getZ(i) + cz; p.setY(i, h(x, z)); }
  g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.position.set(cx, 0, cz); m.receiveShadow = true; return m;
};
const noise2 = (x: number, z: number) => Math.sin(x * 0.17 + Math.sin(z * 0.11) * 2) * 0.5 + Math.sin(z * 0.23 + x * 0.05) * 0.35 + Math.sin(x * 0.53 + z * 0.41) * 0.15;
/** ground height: flat near the line and the village, gentle dunes far on side B, low hills far away */
export const groundH = (x: number, z: number) => { const far = Math.max(0, -z - 40) * 0.05 + Math.max(0, Math.abs(z) - 90) * 0.06; return Math.max(0, noise2(x * 0.5, z * 0.5)) * 0.15 * Math.min(1, Math.abs(z) / 10) + far * (0.6 + 0.4 * noise2(x * 0.1, z * 0.1)); };

/* ---------------- the world ---------------- */
export type World = ReturnType<typeof buildWorld>;
export const buildWorld = () => {
  const root = new THREE.Group();
  const std = (col: string, o: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: col, roughness: 0.75, ...o });
  const wood = woodTex(), paint = paintTex(), leaf = leafTex();
  const M = {
    earth: std("#D8B07A", { map: earthTex(), roughness: 0.95 }), road: std("#C89A62", { map: sandTex(), roughness: 0.95 }), sand: std("#E8C488", { map: sandTex(), roughness: 0.95 }),
    hedge: std("#FFFFFF", { map: leaf, roughness: 0.85, flatShading: true }), trunk: std("#7A5232", { map: wood, roughness: 0.9 }), cactus: std("#5AA03A", { map: paint, roughness: 0.7 }),
    mud: std("#E4C08E", { map: mudTex(), roughness: 0.95 }), mudW: std("#F4E6CC", { map: mudTex(), roughness: 0.95 }), thatch: std("#D8A850", { map: thatchTex(), roughness: 1 }), tile: std("#C8582E", { map: tileTex(), roughness: 0.8 }),
    wood: std("#A8743E", { map: wood }), woodD: std("#6A4426", { map: wood }), dark: std("#2A2026"), brass: std("#E8B83A", { roughness: 0.3, metalness: 0.8 }),
    boom: std("#FFFFFF", { map: stripeTex("#E8283E", "#FFF4DC", 10, true), roughness: 0.6 }), salt: std("#FFFFFF", { roughness: 0.5, emissive: C("#FFFFFF"), emissiveIntensity: 0.12 }),
    jute: std("#D8B070", { map: paint, roughness: 0.9 }), brick: std("#C8643E", { map: brickTex(), roughness: 0.9 }), crop: std("#8AC850", { map: cropTex(), roughness: 0.95 }),
    tree: std("#4EA040", { map: leaf, roughness: 0.85, flatShading: true }), hill: std("#C89A62", { map: paint, flatShading: true, roughness: 1 }), whiteW: std("#FFF8EE", { map: paint }),
    awn: [stripeTex("#E8283E", "#FFE08A"), stripeTex("#2A9AD8", "#FFF4DC"), stripeTex("#1FAE4E", "#FFE08A"), stripeTex("#8A3AC8", "#FFC414")].map((t) => std("#FFFFFF", { map: t, side: THREE.DoubleSide })),
    cloth: ["#E8283E", "#2EA8E8", "#FFC414", "#8A3AC8", "#1FAE4E", "#F08A24"].map((c) => std(c, { map: paint, roughness: 0.8 })),
    pot: std("#B8582E", { map: paint, roughness: 0.6 }), lamp: new THREE.MeshStandardMaterial({ color: "#FFD27A", emissive: C("#FFAA44"), emissiveIntensity: 5 }),
    water: new THREE.MeshStandardMaterial({ color: "#3AA8FF", emissive: C("#1A78E8"), emissiveIntensity: 0.9, transparent: true, opacity: 0.55, roughness: 0.2, depthWrite: false }),
    jet: new THREE.MeshStandardMaterial({ color: "#8ADCFF", emissive: C("#3AB8FF"), emissiveIntensity: 2.4, transparent: true, opacity: 0.85 }),
    coin: std("#F2C230", { roughness: 0.3, metalness: 0.85, emissive: C("#8A6A10"), emissiveIntensity: 0.3 }),
  };

  /* ===== ground ===== */
  root.add(groundMesh(900, 700, 0, 0, M.earth, groundH, 220));
  const road = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 220), M.road); road.rotation.x = -Math.PI / 2; road.position.set(POST.x, 0.03, 0); road.receiveShadow = true; root.add(road);

  /* ===== the hedge: instanced leafy lumps on a 14 ft x 12 ft profile, with babool tops and prickly pear at the foot ===== */
  const hedge = new THREE.Group(); root.add(hedge);
  const lump = new THREE.IcosahedronGeometry(1, 1);
  const mk = (list: { p: V3; s: V3; c: string }[], mat: THREE.Material) => { const m = new THREE.InstancedMesh(lump, mat, list.length); const o = new THREE.Object3D(), col = new THREE.Color(); list.forEach((it, i) => { o.position.set(...it.p); o.scale.set(...it.s); o.rotation.set((rnd() - 0.5) * 0.3, rnd() * 6, (rnd() - 0.5) * 0.3); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, col.set(it.c)); }); m.castShadow = m.receiveShadow = true; return m; };
  const greens = ["#3E9A3A", "#4AAA3E", "#2E8A34", "#5AB244", "#3A8E2E", "#6AB84A"];
  const hedgeAt = (x0: number, x1: number, gap: (x: number) => boolean) => { const L: { p: V3; s: V3; c: string }[] = []; for (let x = x0; x < x1; x += 0.85) { if (gap(x)) continue; for (const zz of [-1.3, 0, 1.3]) for (const y of [0.9, 2.2, 3.1]) { if (y > 3 && Math.abs(zz) > 1) continue; const s = 0.95 + rnd() * 0.5; L.push({ p: [x + (rnd() - 0.5) * 0.6, y + (rnd() - 0.5) * 0.3, zz + (rnd() - 0.5) * 0.4], s: [s, s * (0.85 + rnd() * 0.3), s], c: greens[Math.floor(rnd() * greens.length)] }); } } return L; };
  const isGate = (x: number) => Math.abs(x - POST.x) < 2.6;
  const isBreach = (x: number) => x > BREACH.x0 && x < BREACH.x1;
  // the wall: a continuous rounded profile (14 ft thick, 12 ft high) with a lumpy, leafy, organic surface
  const wallMat = std("#4E9A3A", { map: leafTex(), roughness: 0.85 });
  const wn = (x: number, y: number, z: number) => Math.sin(x * 1.3 + Math.sin(z * 2.1) * 1.5) * 0.5 + Math.sin(y * 2.3 + x * 0.7) * 0.35 + Math.sin(x * 3.7 + y * 2.9 + z * 1.9) * 0.2;
  const wallSeg = (x0: number, x1: number) => {
    const nx = Math.max(2, Math.ceil((x1 - x0) / 0.35)), nt = 26, pos: number[] = [], uv: number[] = [], idx: number[] = [];
    for (let i = 0; i <= nx; i++) { const x = x0 + ((x1 - x0) * i) / nx; for (let j = 0; j <= nt; j++) { const t = (j / nt) * Math.PI; const c = Math.cos(t), sn = Math.sin(t);
      let z = 2.1 * Math.sign(c) * Math.pow(Math.abs(c), 0.55), y = 3.6 * Math.pow(sn, 0.45); const d = 0.28 * wn(x, y, z) + 0.12 * Math.sin(x * 9.1 + j * 1.7);
      const nz = Math.sign(c) * Math.abs(c) ** 0.5, ny = sn ** 0.5; const L = Math.hypot(nz, ny) || 1; z += (nz / L) * d; y = Math.max(0, y + (ny / L) * d);
      if (j === 0 || j === nt) y = 0; pos.push(x, y, z); uv.push(x / 2.2, (j / nt) * 3.2); } }
    for (let i = 0; i < nx; i++) for (let j = 0; j < nt; j++) { const a = i * (nt + 1) + j, b = a + nt + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, wallMat); m.castShadow = m.receiveShadow = true; return m; };
  for (const [a, b] of [[-260, -2.6], [2.6, BREACH.x0], [BREACH.x1, 260]] as const) for (let x = a; x < b; x += 26) hedge.add(wallSeg(x, Math.min(b, x + 26)));
  const breach = new THREE.Group(); breach.add(wallSeg(BREACH.x0, BREACH.x1)); hedge.add(breach);
  // babool crowns poking out of the top, with yellow flower dots
  const bab: { p: V3; s: V3; c: string }[] = []; for (let x = -250; x < 250; x += 7 + rnd() * 6) { if (isGate(x)) continue; bab.push({ p: [x, 4.0 + rnd() * 0.6, (rnd() - 0.5) * 1.5], s: [1.6 + rnd(), 0.6, 1.4 + rnd()], c: "#7AB840" }); }
  void bab;
  // prickly pear paddles at the foot on side A
  const pad = new THREE.SphereGeometry(1, 10, 8); for (let i = 0; i < 0; i++) { const x = -60 + rnd() * 120; if (isGate(x)) continue; const g = new THREE.Group(); g.position.set(x, 0, 2.3 + rnd() * 0.5); for (let k = 0; k < 3; k++) { const m = sh(new THREE.Mesh(pad, M.cactus)); m.scale.set(0.32, 0.42, 0.08); m.position.set((k - 1) * 0.28, 0.4 + (k % 2) * 0.35, 0); m.rotation.set(0, rnd() * 0.6, (k - 1) * 0.5); g.add(m); } hedge.add(g); }
  // thorn spikes catching the light along the near face of the line close to the post
  { const sp = new THREE.ConeGeometry(0.03, 0.34, 4); const n = 700; const m = new THREE.InstancedMesh(sp, M.trunk, n); const o = new THREE.Object3D(); for (let i = 0; i < n; i++) { let x = -30 + rnd() * 60; if (isGate(x)) x += 6; o.position.set(x, 0.4 + rnd() * 3, 2.0 + rnd() * 0.5); o.rotation.set(Math.PI / 2 + (rnd() - 0.5), 0, (rnd() - 0.5) * 2); o.updateMatrix(); m.setMatrixAt(i, o.matrix); } hedge.add(m); }
  // Hume's new row on side B: a full-profile hedge the story scales up from knee height; saplings, dug soil and baskets around it
  const young = new THREE.Group(); young.position.set(HUME.x, 0, HUME.z); root.add(young);
  const youngRow = new THREE.Group(); young.add(youngRow); youngRow.add(wallSeg(-8, 8));
  const sapl = new THREE.Group(); young.add(sapl);
  for (let k = 0; k < 9; k++) { sapl.add(tube([V(-7 + k * 1.75, 0, -2.4), V(-7 + k * 1.75, 0.9, -2.42)], 0.04, M.trunk, 5)); const m = sh(new THREE.Mesh(lump, M.tree)); m.scale.setScalar(0.32); m.position.set(-7 + k * 1.75, 1.0, -2.42); sapl.add(m); }
  for (let k = 0; k < 7; k++) { const m = sh(new THREE.Mesh(new THREE.SphereGeometry(0.5, 10, 6), M.road)); m.scale.set(1.2, 0.3, 0.8); m.position.set(-7 + k * 2.3, 0.05, -3.4); sapl.add(m); }
  for (let k = 0; k < 4; k++) { const b2 = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.28, 0.35, 14, 1, true), M.thatch)); b2.position.set(-5 + k * 3.5, 0.18, -4.6); sapl.add(b2); }
  const growYoung = (k: number) => { youngRow.scale.set(1, Math.max(0.05, k), Math.max(0.05, 0.2 + 0.8 * k)); sapl.visible = k < 0.6; };
  growYoung(0.15);
  // breach: lumps that burst outward when the camels drive through (positions set by the story)
  const burst: THREE.Mesh[] = []; for (let k = 0; k < 18; k++) { const m = sh(new THREE.Mesh(lump, M.tree)); m.scale.setScalar(0.35 + rnd() * 0.35); m.visible = false; root.add(m); burst.push(m); }
  // flying salt sacks (thrown over the top; positions set by the story)
  const flyGeo = new THREE.SphereGeometry(0.36, 12, 10);
  const flySacks: THREE.Group[] = []; for (let k = 0; k < 16; k++) { const g = new THREE.Group(); const m = sh(new THREE.Mesh(flyGeo, M.jute)); m.scale.set(1, 1.15, 0.85); g.add(m); const n = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.17, 0.2, 10), M.jute)); n.position.y = 0.44; g.add(n); g.visible = false; root.add(g); flySacks.push(g); }
  // guard posts every "mile": a watchtower and a little hut repeated along the line
  const towerAt = (x: number) => { const t = new THREE.Group(); t.position.set(x, 0, 5.2); for (const [a2, b2] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) t.add(tube([V(a2 * 0.9, 0, b2 * 0.9), V(a2 * 0.75, 4.2, b2 * 0.75)], 0.09, M.wood, 6)); const fl = sh(new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.15, 2.0), M.wood)); fl.position.y = 4.2; t.add(fl); const rf = sh(new THREE.Mesh(new THREE.ConeGeometry(1.7, 1.0, 4), M.thatch)); rf.position.y = 6.0; rf.rotation.y = Math.PI / 4; t.add(rf); for (const [a2, b2] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) t.add(tube([V(a2 * 0.75, 4.2, b2 * 0.75), V(a2 * 0.75, 5.6, b2 * 0.75)], 0.05, M.wood, 5)); return t; };
  const towers = new THREE.Group(); hedge.add(towers); for (let k = -6; k <= 6; k++) { if (k === 0 || k === 1) continue; towers.add(towerAt(POST.x + k * 40 - 4)); }
  /* ===== POST: guard hut, watchtower, gate boom, tally board, confiscated salt ===== */
  const post = new THREE.Group(); root.add(post);
  const hut = (x: number, z: number, w: number, d: number, h: number, roof: THREE.Material, wall = M.mudW, rot = 0) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rot;
    const b = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), wall)); b.position.y = h / 2; g.add(b);
    const r = sh(new THREE.Mesh(new THREE.ConeGeometry(Math.hypot(w, d) * 0.62, h * 0.7, 4), roof)); r.rotation.y = Math.PI / 4; r.scale.set(w / Math.hypot(w, d) * 1.45, 1, d / Math.hypot(w, d) * 1.45); r.position.y = h + h * 0.33; g.add(r);
    const door = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.7), M.woodD); door.position.set(0, 0.85, d / 2 + 0.01); g.add(door);
    const plinth = sh(new THREE.Mesh(new THREE.BoxGeometry(w + 0.4, 0.25, d + 0.4), M.mud)); plinth.position.y = 0.12; g.add(plinth); return g; };
  post.add(hut(POST.x + 10.5, 8.0, 4.5, 3.6, 2.6, M.tile, M.mudW, -0.15));
  post.add(hut(POST2.x + 4.2, 7.2, 3.8, 3.2, 2.5, M.thatch, M.mudW, 0.1));
  // watchtower on four poles with a little roof
  { const t = new THREE.Group(); t.position.set(POST.x - 5.5, 0, 5.2); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) t.add(tube([V(a * 0.9, 0, b * 0.9), V(a * 0.75, 4.2, b * 0.75)], 0.09, M.wood, 6));
    const fl = sh(new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.15, 2.0), M.wood)); fl.position.y = 4.2; t.add(fl); for (const s of [-1, 1]) { const r = sh(new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.6, 0.08), M.woodD)); r.position.set(0, 4.55, s * 1.0); t.add(r); }
    const rf = sh(new THREE.Mesh(new THREE.ConeGeometry(1.7, 1.0, 4), M.thatch)); rf.position.y = 6.3; rf.rotation.y = Math.PI / 4; t.add(rf); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) t.add(tube([V(a * 0.75, 4.2, b * 0.75), V(a * 0.75, 5.8, b * 0.75)], 0.05, M.wood, 5));
    post.add(t); }
  // gate posts + the striped boom (pivot so the story can lift it)
  const boomPivot = new THREE.Group(); boomPivot.position.set(POST.x - 2.6, 1.15, 2.6); post.add(boomPivot);
  { const bm = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 5.4, 10), M.boom)); bm.rotation.z = Math.PI / 2; bm.position.x = 2.7; boomPivot.add(bm);
    for (const x of [POST.x - 2.6, POST.x + 2.6]) { const p = sh(new THREE.Mesh(new THREE.BoxGeometry(0.4, 1.5, 0.4), M.woodD)); p.position.set(x, 0.75, 2.6); post.add(p); const c = sh(new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.12, 0.5), M.whiteW)); c.position.set(x, 1.55, 2.6); post.add(c); } }
  // tally board on two legs beside the hut
  const tallyMats: Record<string, THREE.MeshBasicMaterial> = {}; for (const t of ["2,000", "3,000", "6,000"]) tallyMats[t] = new THREE.MeshBasicMaterial({ map: tallyTex(t), toneMapped: false });
  const tally = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.45), tallyMats["2,000"]); tally.position.set(POST2.x, 2.15, 4.4); tally.rotation.y = 0.12; post.add(tally);
  for (const s2 of [-1, 1]) post.add(tube([V(POST2.x + s2 * 1.0, 0, 4.38 + s2 * 0.12), V(POST2.x + s2 * 1.0, 2.9, 4.38 + s2 * 0.12)], 0.06, M.woodD, 5));
  // confiscated salt: sacks and a white heap, a charpoy, clay pots, a lantern post
  const sackGeo = new THREE.SphereGeometry(0.42, 12, 10);
  const neckGeo = new THREE.CylinderGeometry(0.1, 0.2, 0.22, 10), tieGeo = new THREE.TorusGeometry(0.11, 0.03, 6, 14);
  const sackMesh = (x: number, y: number, z: number, parent: THREE.Object3D, s = 1) => { const g = new THREE.Group(); const m = sh(new THREE.Mesh(sackGeo, M.jute)); m.scale.set(1, 1.15, 0.85); g.add(m); const n = sh(new THREE.Mesh(neckGeo, M.jute)); n.position.y = 0.52; g.add(n); const t = new THREE.Mesh(tieGeo, M.woodD); t.rotation.x = Math.PI / 2; t.position.y = 0.5; g.add(t); const c = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.14, 8), M.salt); c.position.y = 0.68; g.add(c); g.scale.setScalar(s); g.position.set(x, y + 0.42 * s, z); g.rotation.set((rnd() - 0.5) * 0.3, rnd() * 3, (rnd() - 0.5) * 0.3); parent.add(g); return g; };
  for (let k = 0; k < 9; k++) sackMesh(POST.x + 9.6 + (k % 4) * 0.75, Math.floor(k / 4) * 0.7, 9.4 + (k % 2) * 0.4, post);
  { const heap = sh(new THREE.Mesh(new THREE.ConeGeometry(1.1, 0.9, 16), M.salt)); heap.position.set(POST.x + 9.2, 0.45, 11.2); post.add(heap); }
  { const cot = new THREE.Group(); cot.position.set(POST.x - 4.5, 0, 8.4); cot.rotation.y = 0.3; const top = sh(new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.08, 0.9), M.thatch)); top.position.y = 0.5; cot.add(top); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const l = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.5, 6), M.woodD)); l.position.set(a * 0.92, 0.25, b * 0.4); cot.add(l); } post.add(cot); }
  for (let k = 0; k < 5; k++) { const p = sh(new THREE.Mesh(new THREE.SphereGeometry(0.28, 12, 10), M.pot)); p.scale.set(1, 0.9, 1); p.position.set(POST.x + 8.8 + (k % 3) * 0.6, 0.26 + Math.floor(k / 3) * 0.45, 5.2 - k * 0.2); post.add(p); }
  const lamps: THREE.Mesh[] = []; for (const [x, z] of [[POST.x - 3.2, 3.2], [POST.x + 3.2, 3.2], [POST.x + 9, 8.6]] as const) { post.add(tube([V(x, 0, z), V(x, 2.4, z)], 0.05, M.woodD, 5)); const l = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.3, 0.22), M.lamp); l.position.set(x, 2.5, z); post.add(l); lamps.push(l); }

  /* ===== side A village ===== */
  const village = new THREE.Group(); root.add(village);
  const vh = [[-14, 16, 0.2], [-22, 22, -0.3], [-9, 26, 0.1], [12, 18, -0.2], [20, 24, 0.25], [28, 15, 0.4], [-30, 14, 0.1], [5, 30, 0], [-18, 34, 0.3], [24, 36, -0.1], [38, 26, 0.2], [-40, 24, -0.2], [46, 18, 0.1], [-48, 34, 0.2], [14, 42, 0.1], [-6, 44, -0.1]] as const;
  vh.forEach(([x, z, r], i) => village.add(hut(x, z, 3.6 + (i % 3) * 0.8, 3.0 + (i % 2) * 0.6, 2.4 + (i % 2) * 0.4, i % 3 === 0 ? M.tile : M.thatch, i % 2 ? M.mud : M.mudW, r)));
  // peepal tree: thick trunk, spreading crown of lumps
  const tree = (x: number, z: number, s = 1, mat = M.tree) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.add(tube([V(0, 0, 0), V(0.3 * s, 2.5 * s, 0), V(-0.2 * s, 4 * s, 0.2)], 0.45 * s, M.trunk, 8)); for (let k = 0; k < 9; k++) { const m = sh(new THREE.Mesh(lump, mat)); const r = (1.6 + rnd()) * s; m.scale.set(r, r * 0.8, r); m.position.set((rnd() - 0.5) * 4 * s, (4.2 + rnd() * 1.8) * s, (rnd() - 0.5) * 4 * s); g.add(m); } return g; };
  village.add(tree(-12, 24, 1.3)); village.add(tree(18, 30, 1.1)); village.add(tree(-34, 30, 1.2)); village.add(tree(54, 17, 1.0)); village.add(tree(-55, 16, 1.1));
  // well with a pulley frame
  { const w = sh(new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 0.8, 20), M.mud)); w.position.set(-3.5, 0.4, 14); village.add(w); village.add(tube([V(-4.5, 0, 14), V(-4.5, 2.2, 14), V(-2.5, 2.2, 14), V(-2.5, 0, 14)], 0.07, M.woodD, 5)); }
  // market stalls with striped awnings, pots and baskets
  for (let k = 0; k < 5; k++) { const x = 6 + k * 3.6, z = 12 + (k % 2) * 1.2; const st = new THREE.Group(); st.position.set(x, 0, z); const tb = sh(new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.8, 1.2), M.wood)); tb.position.y = 0.4; st.add(tb); for (const sx of [-1.2, 1.2]) for (const sz of [-0.5, 0.5]) st.add(tube([V(sx, 0, sz), V(sx, 2.3, sz)], 0.04, M.woodD, 5)); const aw = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 1.6), M.awn[k % 4]); aw.rotation.x = -Math.PI / 2 + 0.25; aw.position.y = 2.35; aw.castShadow = true; st.add(aw); for (let j = 0; j < 4; j++) { const p = sh(new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), j % 2 ? M.pot : M.cloth[(k + j) % 6])); p.position.set(-0.9 + j * 0.6, 0.98, 0); st.add(p); } village.add(st); }
  // bullock cart (no bullocks; parked, shafts down) and haystacks
  { const ct = new THREE.Group(); ct.position.set(-9, 0, 13.5); ct.rotation.y = 1.4; const bed = sh(new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.15, 1.4), M.wood)); bed.position.y = 1.0; ct.add(bed); for (const s of [-1, 1]) { const wh = sh(new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.07, 6, 18), M.woodD)); wh.position.set(0, 0.66, s * 0.8); ct.add(wh); for (let k = 0; k < 4; k++) { const sp = sh(new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.05, 0.05), M.woodD)); sp.position.set(0, 0.66, s * 0.8); sp.rotation.z = (k * Math.PI) / 4; ct.add(sp); } } ct.add(tube([V(1.2, 1.0, -0.4), V(2.8, 0.1, -0.2)], 0.05, M.woodD, 5)); ct.add(tube([V(1.2, 1.0, 0.4), V(2.8, 0.1, 0.2)], 0.05, M.woodD, 5)); for (let k = 0; k < 4; k++) sackMesh(-0.6 + k * 0.4, 1.05, (k % 2) * 0.4 - 0.2, ct, 0.7); village.add(ct); }
  for (const [x, z] of [[-20, 9], [30, 9], [-44, 12], [52, 28]] as const) { const h = sh(new THREE.Mesh(new THREE.ConeGeometry(1.6, 2.6, 12), M.thatch)); h.position.set(x, 1.3, z); village.add(h); }
  // a small white shrine with a saffron pennant
  { const s = sh(new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.6, 1.6), M.whiteW)); s.position.set(-26, 0.8, 8); village.add(s); const d = sh(new THREE.Mesh(new THREE.ConeGeometry(0.9, 1.6, 8), M.whiteW)); d.position.set(-26, 2.4, 8); village.add(d); village.add(tube([V(-26, 3.2, 8), V(-26, 4.4, 8)], 0.03, M.woodD, 4)); const fl = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.35), M.cloth[5]); fl.position.set(-25.7, 4.25, 8); village.add(fl); }

  /* ===== side B smugglers' camp ===== */
  const camp = new THREE.Group(); root.add(camp);
  for (const [x, z, c] of [[-10, -12, 0], [3, -17, 3], [10, -19, 1], [-22, -16, 2], [-4, -22, 5], [-34, -12, 4], [26, -24, 1], [38, -22, 3]] as const) { const t = sh(new THREE.Mesh(new THREE.ConeGeometry(2.0, 2.6, 6, 1, true), new THREE.MeshStandardMaterial({ color: ["#E8283E", "#2EA8E8", "#FFC414", "#8A3AC8", "#1FAE4E", "#F08A24"][c], map: paint, side: THREE.DoubleSide, roughness: 0.85 }))); t.position.set(x, 1.3, z); camp.add(t); camp.add(tube([V(x, 0, z), V(x, 3.0, z)], 0.04, M.woodD, 4)); }
  for (let k = 0; k < 26; k++) sackMesh(-16 + rnd() * 26, 0, -9 - rnd() * 7, camp, 0.8 + rnd() * 0.3);
  for (let k = 0; k < 6; k++) { const hp = sh(new THREE.Mesh(new THREE.ConeGeometry(0.8 + rnd() * 0.5, 0.7, 14), M.salt)); hp.position.set(-30 + k * 11 + rnd() * 3, 0.35, -9 - rnd() * 4); if (hp.position.x > -2 && hp.position.x < 16) continue; camp.add(hp); }
  // scrub + khejri trees
  for (let i = 0; i < 70; i++) { const m = sh(new THREE.Mesh(lump, M.tree)); const s = 0.4 + rnd() * 0.6; m.scale.set(s * 1.3, s * 0.7, s); m.position.set(-90 + rnd() * 180, s * 0.3, -6 - rnd() * 50); if (m.position.x > -2 && m.position.x < 46 && m.position.z > -16) continue; camp.add(m); }
  for (let i = 0; i < 9; i++) camp.add(tree(-70 + i * 17 + rnd() * 5, -24 - rnd() * 22, 0.75));
  for (let i = 0; i < 9; i++) village.add(tree(-80 + i * 20 + rnd() * 5, 50 + rnd() * 20, 0.9));
  // fires (side B camp) - emissive, used at night
  const fires: THREE.Mesh[] = []; for (const [x, z] of [[-4, -10], [14, -12], [26, -15]] as const) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.35, 0.9, 8), M.lamp); f.position.set(x, 0.45, z); camp.add(f); fires.push(f); }

  /* ===== far hills ===== */
  for (let i = 0; i < 18; i++) { const h = 14 + rnd() * 20, r = 40 + rnd() * 30; const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7, 2), M.hill); m.position.set(-320 + i * 38, h / 2 - 3, -200 - rnd() * 60); m.rotation.y = rnd() * 3; m.receiveShadow = true; root.add(m); }
  for (let i = 0; i < 14; i++) { const h = 10 + rnd() * 14, r = 40 + rnd() * 30; const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7, 2), M.hill); m.position.set(-300 + i * 46, h / 2 - 3, 200 + rnd() * 60); m.rotation.y = rnd() * 3; m.receiveShadow = true; root.add(m); }

  /* ===== era 1998: crops, brick houses, the last bank of earth ===== */
  const y1998 = new THREE.Group(); y1998.visible = false; root.add(y1998);
  for (const [x, z, w, d] of [[-40, -22, 60, 30], [30, -24, 50, 34], [-30, 6.5, 40, 6], [34, 7, 30, 7], [0, -60, 120, 30]] as const) { const f = new THREE.Mesh(new THREE.PlaneGeometry(w, d), M.crop); f.rotation.x = -Math.PI / 2; f.position.set(x, 0.04, z); f.receiveShadow = true; y1998.add(f); }
  const bank = sh(new THREE.Mesh(new THREE.SphereGeometry(1, 40, 16), std("#9A6A3A", { map: earthTex(), roughness: 1 }))); bank.scale.set(8, 0.9, 2.4); bank.position.set(BANK.x, -0.15, 0); y1998.add(bank);
  for (let k = 0; k < 9; k++) { const m = sh(new THREE.Mesh(lump, M.tree)); const s = 0.45 + rnd() * 0.35; m.scale.set(s, s * 0.9, s); m.position.set(BANK.x - 7 + k * 1.5 + (rnd() - 0.5), 0.45 + s * 0.4, (rnd() - 0.5) * 1.6); if (k < 6) y1998.add(m); }
  const lastBush = sh(new THREE.Mesh(lump, M.tree)); lastBush.scale.setScalar(0.5); lastBush.position.set(BANK.x + 2.2, 0.85, -0.4); y1998.add(lastBush);
  for (const [x, z, r] of [[-14, 16, 0.2], [12, 18, -0.2], [20, 24, 0.25], [-22, 22, -0.3], [5, 30, 0]] as const) { const b = sh(new THREE.Mesh(new THREE.BoxGeometry(4.2, 2.8, 3.6), M.brick)); b.position.set(x, 1.4, z + 0.01); b.rotation.y = r; y1998.add(b); }
  // a hand pump by the old road
  { const p = tube([V(-2.8, 0, 3), V(-2.8, 1.1, 3)], 0.07, M.dark, 6); y1998.add(p); y1998.add(tube([V(-2.8, 1.05, 3), V(-2.2, 1.25, 3)], 0.04, M.dark, 5)); }
  const era = (e: number) => { const old = e < 1998; hedge.visible = old; post.visible = old; camp.visible = old; young.visible = old; y1998.visible = !old; };

  /* ===== mech: salt is water ===== */
  const mech = new THREE.Group(); mech.visible = false; root.add(mech);
  const waterA = new THREE.Mesh(new THREE.BoxGeometry(40, 1, 24), M.water); waterA.position.set(32, 0, 14.5); mech.add(waterA);
  const waterB = new THREE.Mesh(new THREE.BoxGeometry(40, 1, 24), M.water); waterB.position.set(32, 0, -14.5); mech.add(waterB);
  const jets: THREE.Mesh[] = []; for (const x of [24, 36.2, 46]) { const j = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(x, 3, -3), V(x, 2.4, 0), V(x, 1.2, 3), V(x, 0.2, 5)]), 24, 0.35, 10, false), M.jet); j.layers.set(NOINK); mech.add(j); jets.push(j); }
  const coins = (x: number, z: number, n: number) => { const g = new THREE.Group(); g.position.set(x, 0, z); for (let k = 0; k < n; k++) { const c = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.16, 24), M.coin)); c.position.set((rnd() - 0.5) * 0.06, 0.08 + k * 0.17, (rnd() - 0.5) * 0.06); g.add(c); } mech.add(g); return g; };
  const coinsA = coins(41, 6.5, 12), coinsB = coins(41, -6.5, 2);
  const setWater = (hA: number, hB: number, flow: number) => { waterA.scale.y = Math.max(0.01, hA); waterA.position.y = hA / 2; waterB.scale.y = Math.max(0.01, hB); waterB.position.y = hB / 2; jets.forEach((j) => { j.visible = flow > 0.02; j.scale.set(1, Math.max(0.05, flow), 1); }); };


  /* ===== the giant thorn layer: overlapping woody arches on both faces, ribs over the top, a thorny tunnel at the gate, heart leaves ===== */
  const thorns = new THREE.Group(); hedge.add(thorns);
  { const branchMat = std("#8A5E36", { map: wood, roughness: 0.8 }), spikeMat = std("#E2C89A", { roughness: 0.5 });
    const leafTexH = canvasTex(128, 128, (g) => { g.fillStyle = "#fff"; g.beginPath(); g.moveTo(64, 120); g.bezierCurveTo(8, 80, 0, 30, 34, 14); g.bezierCurveTo(52, 6, 62, 20, 64, 30); g.bezierCurveTo(66, 20, 76, 6, 94, 14); g.bezierCurveTo(128, 30, 120, 80, 64, 120); g.fill();
      g.strokeStyle = "rgba(0,0,0,0.35)"; g.lineWidth = 4; g.beginPath(); g.moveTo(64, 116); g.lineTo(64, 34); g.stroke(); });
    const leafMat = new THREE.MeshStandardMaterial({ color: "#7CC24A", map: leafTexH, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.7 });
    const geos: THREE.BufferGeometry[] = []; const spikeM: THREE.Matrix4[] = [], leafM: THREE.Matrix4[] = []; const o3 = new THREE.Object3D(), up = new THREE.Vector3(0, 1, 0);
    const addArch = (pts: THREE.Vector3[], r: number, nSpike: number, side: number) => {
      const curve = new THREE.CatmullRomCurve3(pts); geos.push(new THREE.TubeGeometry(curve, 30, r, 6, false));
      for (let k = 0; k < nSpike; k++) { const t = 0.06 + (k + rnd() * 0.6) / nSpike * 0.9, p0 = curve.getPointAt(Math.min(0.97, t)), tg = curve.getTangentAt(Math.min(0.97, t));
        const out = new THREE.Vector3(0, 0, side).add(new THREE.Vector3().crossVectors(tg, new THREE.Vector3(0, 0, 1)).multiplyScalar(k % 2 ? 1.2 : -1.2)).add(new THREE.Vector3(0, 0.3, 0)).normalize();
        o3.position.copy(p0).addScaledVector(out, r + 0.16); o3.quaternion.setFromUnitVectors(up, out); const sc = 0.8 + rnd() * 1.0; o3.scale.set(sc, sc, sc); o3.updateMatrix(); spikeM.push(o3.matrix.clone()); }
      for (let k = 0; k < 3; k++) { const p0 = curve.getPointAt(0.1 + rnd() * 0.8); o3.position.copy(p0).add(new THREE.Vector3((rnd() - 0.5) * 0.3, (rnd() - 0.5) * 0.3, side * (0.12 + rnd() * 0.1))); o3.rotation.set((rnd() - 0.5) * 0.8, side > 0 ? rnd() - 0.5 : Math.PI + rnd() - 0.5, rnd() * 6.28); o3.scale.setScalar(0.32 + rnd() * 0.22); o3.updateMatrix(); leafM.push(o3.matrix.clone()); } };
    const zf = (side: number) => side * (2.0 + rnd() * 0.35);
    for (const side of [1, -1]) {
      for (let x = -120; x < 120; x += Math.abs(x) < 70 ? 0.75 : 1.8) {
        if (isGate(x) || isGate(x + 2) || (x > BREACH.x0 - 2 && x < BREACH.x1)) continue;
        const w = 1.4 + rnd() * 2.2, h = 2.0 + rnd() * 2.3, x0 = x + (rnd() - 0.5) * 0.5, z0 = zf(side);
        addArch([V(x0, 0.05, z0 - side * 0.3), V(x0 + w * 0.12, h * 0.72, z0 + side * 0.2), V(x0 + w * 0.5, h, z0 + side * 0.35), V(x0 + w * 0.88, h * 0.72, z0 + side * 0.2), V(x0 + w, 0.2 + rnd() * 1.4, z0 - side * 0.15)], 0.06 + rnd() * 0.06, Math.abs(x) < 70 ? 9 : 5, side);
      }
    }
    // ribs over the top, face to face
    for (let x = -100; x < 100; x += 1.4) { if (isGate(x) || (x > BREACH.x0 - 1 && x < BREACH.x1)) continue; const xx = x + (rnd() - 0.5) * 0.6, top = 3.9 + rnd() * 0.7;
      addArch([V(xx, 0.6, 2.4), V(xx + 0.2, 3.2, 1.9), V(xx + 0.4, top, 0), V(xx + 0.2, 3.2, -1.9), V(xx, 0.6, -2.4)], 0.07 + rnd() * 0.05, 8, rnd() < 0.5 ? 1 : -1); }
    // the gate tunnel: thorny ribs arching over the road
    for (let z = -2.4; z <= 2.4; z += 0.6) addArch([V(POST.x - 2.6, 0, z), V(POST.x - 2.4, 3.2, z + 0.1), V(POST.x, 4.6, z), V(POST.x + 2.4, 3.2, z - 0.1), V(POST.x + 2.6, 0, z)], 0.09, 10, z >= 0 ? 1 : -1);
    const br = new THREE.Mesh(mergeGeometries(geos), branchMat); br.castShadow = br.receiveShadow = true; thorns.add(br);
    const sp = new THREE.InstancedMesh(new THREE.ConeGeometry(0.07, 0.62, 5), spikeMat, spikeM.length); spikeM.forEach((m, i) => sp.setMatrixAt(i, m)); sp.castShadow = true; thorns.add(sp);
    const lf = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), leafMat, leafM.length); leafM.forEach((m, i) => lf.setMatrixAt(i, m)); const col = new THREE.Color(); leafM.forEach((_, i) => lf.setColorAt(i, col.setHSL(0.24 + rnd() * 0.08, 0.6, 0.38 + rnd() * 0.18))); thorns.add(lf);
  }

  /* ===== the 14,000: a billboard crowd of saluting guards along the line (three painted variants) ===== */
  const crowd = (() => {
    const s = 0.34, cw = Math.round(1100 * s), chh = Math.round(1350 * s), V3N = 3;
    const cv = document.createElement("canvas"); cv.width = cw * V3N; cv.height = chh; const g = cv.getContext("2d")!;
    const SAL: RigPose = { front: true, R: { sh: 0, el: 0, hand: "open", wr: -70, at: [150, -540] }, L: { sh: 8, el: -10, hand: "grip" }, propL: "lathi", expr: "fierce", blink: 0 };
    ["guard", "guard2", "guard3"].forEach((who, k) => { g.setTransform(s, 0, 0, s, k * cw + 250 * s, 350 * s); person(g, who, SAL); });
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const mat = new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide });
    const mpu = 1.85 / 885; const pos: [number, number][] = [];
    for (let x = -240; x < 240; x += 1.05) { if (isGate(x)) continue; if (!(x > -12 && x < 4)) pos.push([x + (rnd() - 0.5) * 0.3, 3.1]); pos.push([x + 0.5, -3.2]); }
    for (let x = -240; x < 240; x += 1.6) { if (isGate(x) || (x > -24 && x < 12)) continue; pos.push([x, 4.6]); }
    const meshes = [0, 1, 2].map((k) => { const geo = new THREE.PlaneGeometry(1100 * mpu, 1350 * mpu); geo.translate(0, 650 * mpu, 0); const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, (k + uv.getX(i)) / V3N);
      const list = pos.filter((_, i) => i % 3 === k); const m = new THREE.InstancedMesh(geo, mat, list.length); m.layers.set(NOINK); m.frustumCulled = false; root.add(m); return { m, list }; });
    const o = new THREE.Object3D();
    const update = (cam: THREE.Vector3, vis: boolean) => { for (const { m, list } of meshes) { m.visible = vis; if (!vis) continue; list.forEach(([x, z], i) => { o.position.set(x, 0, z); o.rotation.set(0, Math.atan2(cam.x - x, cam.z - z), 0); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }); m.instanceMatrix.needsUpdate = true; } };
    return { mat, update, count: pos.length };
  })();

  /* ===== sun and moon discs (positioned along the light each frame) ===== */
  const sunDisc = new THREE.Mesh(new THREE.SphereGeometry(30, 24, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(3.0, 2.6, 1.8), fog: false, toneMapped: true }));
  const moonDisc = new THREE.Mesh(new THREE.SphereGeometry(22, 24, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.7, 1.9), fog: false }));
  for (const d of [sunDisc, moonDisc]) { d.layers.set(NOINK); root.add(d); }

  /* ===== salt pour at the gate: a sack on the ground, a sparkling stream, a growing heap ===== */
  const saltPour = new THREE.Group(); root.add(saltPour);
  const saltSack = sackMesh(-0.5, 0, 3.7, saltPour, 1.0); saltSack.rotation.set(0, 0.4, -0.25);
  const saltMat = new THREE.MeshStandardMaterial({ color: "#FFFFFF", emissive: C("#FFFFFF"), emissiveIntensity: 0.6, roughness: 0.3 });
  const grains = new THREE.InstancedMesh(new THREE.BoxGeometry(0.035, 0.035, 0.035), saltMat, 320); grains.frustumCulled = false; saltPour.add(grains);
  const saltHeap = sh(new THREE.Mesh(new THREE.ConeGeometry(0.5, 0.35, 18), saltMat)); saltHeap.position.set(0.05, 0, 4.1); saltPour.add(saltHeap);
  const setSalt = (t: number) => { const o = new THREE.Object3D(); const k = Math.max(0, t);
    for (let i = 0; i < 320; i++) { const born = (i / 320) * 1.6, age = ((k - born) % 0.55 + 0.55) % 0.55; const live = k > born;
      const sx = -0.22 + Math.sin(i * 7.1) * 0.03, sy = 0.48, sz = 3.95 + Math.cos(i * 3.3) * 0.03, vx = 0.5 + Math.sin(i * 1.7) * 0.15;
      o.position.set(sx + vx * age, sy + 0.4 * age - 4.9 * age * age, sz + Math.sin(i) * 0.08 * age); if (!live || o.position.y < 0) o.position.y = -5; o.rotation.set(i + k * 9, i * 2 + k * 7, 0); o.updateMatrix(); grains.setMatrixAt(i, o.matrix); }
    grains.instanceMatrix.needsUpdate = true; const hs = Math.min(1, k / 1.4); saltHeap.scale.set(0.2 + hs, 0.05 + hs, 0.2 + hs); saltHeap.position.y = 0.175 * saltHeap.scale.y; saltMat.emissiveIntensity = 0.5 + 0.35 * Math.sin(k * 23) ** 2; };
  setSalt(0);

  /* ===== London to Constantinople: a hedge across Europe, far from India (z = EZ) ===== */
  const europe = new THREE.Group(); root.add(europe);
  { const grass = std("#8CBF5A", { map: earthTex(), roughness: 0.95 }), water = std("#3C78B8", { roughness: 0.25, metalness: 0.05 }), stone = std("#D8C08A", { map: stripeTex("#B89A62", "#E2CC98", 24, true), roughness: 0.85 });
    const gold = std("#F2C230", { metalness: 0.7, roughness: 0.3 }), green = std("#3E8A5A", { map: paint }), pinkStone = std("#E8A882", { map: paint }), domeLead = std("#7A8AA0", { roughness: 0.5, metalness: 0.3 }), roof = std("#C8582E", { map: tileTex() });
    const eg = new THREE.Mesh(new THREE.PlaneGeometry(520, 300), grass); eg.rotation.x = -Math.PI / 2; eg.position.set(0, 0, EZ); eg.receiveShadow = true; europe.add(eg);
    for (let x = LON.x; x < CON.x - 10; x += 30) { const eh = wallSeg(x, Math.min(CON.x - 10, x + 30)); eh.position.z = EZ; europe.add(eh); }
    // LONDON: the Thames behind, Westminster Bridge, the clock tower at the hedge's start, Parliament
    const thames = new THREE.Mesh(new THREE.PlaneGeometry(200, 26), water); thames.rotation.x = -Math.PI / 2; thames.position.set(LON.x - 30, 0.05, EZ + 30); europe.add(thames);
    const bridge = new THREE.Group(); bridge.position.set(LON.x + 14, 0, EZ + 30); europe.add(bridge);
    { const deck = sh(new THREE.Mesh(new THREE.BoxGeometry(6, 0.8, 34), green)); deck.position.y = 4.4; bridge.add(deck); for (let k = 0; k < 5; k++) { const a = sh(new THREE.Mesh(new THREE.TorusGeometry(2.6, 0.5, 8, 18, Math.PI), green)); a.rotation.y = Math.PI / 2; a.position.set(0, 1.4, -12 + k * 6); bridge.add(a); const pier = sh(new THREE.Mesh(new THREE.BoxGeometry(6, 4.2, 1.2), stone)); pier.position.set(0, 2.1, -15 + k * 6); bridge.add(pier); }
      for (const sx of [-2.9, 2.9]) for (let k = 0; k < 9; k++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 2.0, 6), M.dark); l.position.set(sx, 5.8, -16 + k * 4); bridge.add(l); const b = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), M.lamp); b.position.set(sx, 6.9, -16 + k * 4); bridge.add(b); } }
    const clockTex = canvasTex(256, 256, (g) => { g.fillStyle = "#F8F2DC"; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill(); g.strokeStyle = "#2A2020"; g.lineWidth = 10; g.stroke(); for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2; g.lineWidth = 8; g.beginPath(); g.moveTo(128 + Math.sin(a) * 96, 128 - Math.cos(a) * 96); g.lineTo(128 + Math.sin(a) * 112, 128 - Math.cos(a) * 112); g.stroke(); } g.lineWidth = 10; g.beginPath(); g.moveTo(128, 128); g.lineTo(128, 52); g.stroke(); g.beginPath(); g.moveTo(128, 128); g.lineTo(176, 140); g.stroke(); });
    const tower = new THREE.Group(); tower.position.set(LON.x, 0, EZ + 6); europe.add(tower);
    { const sh2 = sh(new THREE.Mesh(new THREE.BoxGeometry(7, 40, 7), stone)); sh2.position.y = 20; tower.add(sh2); const top = sh(new THREE.Mesh(new THREE.BoxGeometry(8.4, 9, 8.4), stone)); top.position.y = 44.5; tower.add(top);
      for (const [rx, rz, ry] of [[0, 4.25, 0], [0, -4.25, Math.PI], [4.25, 0, Math.PI / 2], [-4.25, 0, -Math.PI / 2]] as const) { const c = new THREE.Mesh(new THREE.CircleGeometry(3.2, 32), new THREE.MeshBasicMaterial({ map: clockTex, toneMapped: false })); c.position.set(rx, 45, rz); c.rotation.y = ry; tower.add(c); }
      const bel = sh(new THREE.Mesh(new THREE.BoxGeometry(7.4, 6, 7.4), stone)); bel.position.y = 52; tower.add(bel); const sp = sh(new THREE.Mesh(new THREE.ConeGeometry(5.6, 14, 4), domeLead)); sp.rotation.y = Math.PI / 4; sp.position.y = 62; tower.add(sp);
      const fin = sh(new THREE.Mesh(new THREE.ConeGeometry(0.5, 4, 6), gold)); fin.position.y = 71; tower.add(fin); for (const [px, pz] of [[-3.8, -3.8], [3.8, -3.8], [-3.8, 3.8], [3.8, 3.8]] as const) { const pin = sh(new THREE.Mesh(new THREE.ConeGeometry(0.6, 5, 6), stone)); pin.position.set(px, 51, pz); tower.add(pin); } }
    { const par = sh(new THREE.Mesh(new THREE.BoxGeometry(48, 16, 12), stone)); par.position.set(LON.x - 30, 8, EZ + 10); europe.add(par); for (let k = 0; k < 16; k++) { const sp2 = sh(new THREE.Mesh(new THREE.ConeGeometry(0.7, 5, 6), stone)); sp2.position.set(LON.x - 53 + k * 3, 18, EZ + 4.2); europe.add(sp2); }
      const vic = sh(new THREE.Mesh(new THREE.BoxGeometry(11, 46, 11), stone)); vic.position.set(LON.x - 58, 23, EZ + 10); europe.add(vic); }
    for (let k = 0; k < 10; k++) { const t = sh(new THREE.Mesh(lump, M.tree)); t.scale.set(2.2, 2.6, 2.2); t.position.set(LON.x + 8 + k * 5, 3, EZ - 9 - (k % 3) * 3); europe.add(t); }
    // the route: rolling hills, snowy mountains, a sea strait the hedge crosses on a causeway
    for (let i = 0; i < 26; i++) { const h = 20 + rnd() * 40, r = 22 + rnd() * 24; const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7, 2), M.hill); m.position.set(-90 + i * 9 + rnd() * 6, h / 2 - 2, EZ + (i % 2 ? 60 + rnd() * 40 : -60 - rnd() * 40)); m.rotation.y = rnd() * 3; europe.add(m); const cap = new THREE.Mesh(new THREE.ConeGeometry(r * 0.32, h * 0.32, 7), M.whiteW); cap.position.set(m.position.x, h - h * 0.16 - 2, m.position.z); cap.rotation.y = m.rotation.y; europe.add(cap); }
    const sea = new THREE.Mesh(new THREE.PlaneGeometry(40, 300), water); sea.rotation.x = -Math.PI / 2; sea.position.set(40, 0.06, EZ); europe.add(sea);
    for (let k = 0; k < 20; k++) { const vh = sh(new THREE.Mesh(new THREE.BoxGeometry(5, 4, 5), M.mudW)); vh.position.set(-100 + k * 11, 2, EZ + (k % 2 ? 14 : -14)); europe.add(vh); const rf = sh(new THREE.Mesh(new THREE.ConeGeometry(4, 2.4, 4), roof)); rf.rotation.y = Math.PI / 4; rf.position.set(vh.position.x, 5.2, vh.position.z); europe.add(rf); }
    // CONSTANTINOPLE: a great dome with half domes and four minarets, a second mosque, the city, the Bosporus with sails
    const mosque = (x: number, z: number, s: number, mins: number) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); europe.add(g);
      const base = sh(new THREE.Mesh(new THREE.BoxGeometry(30, 16, 30), pinkStone)); base.position.y = 8; g.add(base);
      const drum = sh(new THREE.Mesh(new THREE.CylinderGeometry(12, 12.5, 4, 32), pinkStone)); drum.position.y = 18; g.add(drum);
      const dome = sh(new THREE.Mesh(new THREE.SphereGeometry(12.5, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), domeLead)); dome.position.y = 20; g.add(dome);
      for (const [hx, hz] of [[15, 0], [-15, 0], [0, 15], [0, -15]] as const) { const hd = sh(new THREE.Mesh(new THREE.SphereGeometry(7, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), domeLead)); hd.position.set(hx * 0.8, 16, hz * 0.8); g.add(hd); }
      const fin = sh(new THREE.Mesh(new THREE.ConeGeometry(0.6, 4, 8), gold)); fin.position.y = 34; g.add(fin);
      for (let k = 0; k < mins; k++) { const a = (k / mins) * Math.PI * 2 + Math.PI / 4, mx = Math.cos(a) * 21, mz = Math.sin(a) * 21; const mn = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.1, 40, 12), M.whiteW)); mn.position.set(mx, 20, mz); g.add(mn);
        for (const by of [26, 34]) { const bal = sh(new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.2, 0.8, 14), M.whiteW)); bal.position.set(mx, by, mz); g.add(bal); }
        const cap = sh(new THREE.Mesh(new THREE.ConeGeometry(1.0, 6, 12), domeLead)); cap.position.set(mx, 43, mz); g.add(cap); } };
    mosque(CON.x + 12, EZ + 22, 0.9, 4); mosque(CON.x + 52, EZ - 26, 0.75, 6);
    for (let k = 0; k < 40; k++) { const hx = CON.x - 20 + rnd() * 80, hz = EZ - 50 + rnd() * 100; if (Math.abs(hz - EZ) < 6 || (Math.abs(hx - CON.x - 12) < 20 && Math.abs(hz - EZ - 22) < 20)) continue; const b = sh(new THREE.Mesh(new THREE.BoxGeometry(4 + rnd() * 3, 3 + rnd() * 4, 4 + rnd() * 3), k % 3 ? M.whiteW : M.mudW)); b.position.set(hx, b.geometry.parameters.height / 2, hz); europe.add(b); const rf = sh(new THREE.Mesh(new THREE.ConeGeometry(3.4, 1.6, 4), roof)); rf.rotation.y = Math.PI / 4; rf.position.set(hx, b.geometry.parameters.height + 0.8, hz); europe.add(rf); }
    const bos = new THREE.Mesh(new THREE.PlaneGeometry(120, 300), water); bos.rotation.x = -Math.PI / 2; bos.position.set(CON.x + 120, 0.06, EZ); europe.add(bos);
    for (let k = 0; k < 7; k++) { const b = new THREE.Group(); b.position.set(CON.x + 75 + k * 9, 0, EZ - 40 + k * 13); const hull = sh(new THREE.Mesh(new THREE.BoxGeometry(6, 1.2, 2), M.woodD)); hull.position.y = 0.5; b.add(hull); const mast = sh(new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 7, 6), M.wood)); mast.position.y = 4; b.add(mast); const sail = new THREE.Mesh(new THREE.ConeGeometry(2.6, 5.5, 3), M.whiteW); sail.position.set(0.8, 4.4, 0); sail.scale.z = 0.08; b.add(sail); europe.add(b); }
  }

  /* ===== sky + lights ===== */
  const skyU = { pal: { value: 0 }, storm: { value: 0 }, warm: { value: 0 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1400, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
    vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
    fragmentShader: `uniform float pal; uniform float storm; uniform float warm; varying vec3 vP;
      vec3 day(float h){ return mix(mix(vec3(1.0,0.93,0.80), vec3(0.62,0.82,0.98), smoothstep(0.0,0.16,h)), vec3(0.20,0.50,0.92), smoothstep(0.16,0.7,h)); }
      vec3 golden(float h){ return mix(mix(vec3(1.0,0.78,0.50), vec3(0.98,0.72,0.62), smoothstep(0.0,0.2,h)), vec3(0.36,0.42,0.80), smoothstep(0.2,0.75,h)); }
      vec3 night(float h){ return mix(vec3(0.18,0.20,0.36), vec3(0.04,0.05,0.14), smoothstep(0.0,0.6,h)); }
      void main(){ float h = max(vP.y, 0.0); float cl = 0.5 + 0.5*sin(vP.x*9.0 + sin(vP.z*7.0)*2.0) * sin(vP.z*5.0 + vP.x*3.0); float band = smoothstep(0.05,0.25,h)*(1.0-smoothstep(0.3,0.55,h));
        vec3 col = mix(day(h), golden(h), warm); col = mix(col, vec3(1.0), band * smoothstep(0.55,0.9,cl) * 0.5 * (1.0 - storm)); col = mix(col, night(h), storm);
        float st = step(0.995, fract(sin(dot(floor(vP.xz*300.0), vec2(12.9898,78.233)))*43758.5453)) * storm * smoothstep(0.1,0.4,h); col += vec3(st);
        gl_FragColor = vec4(pow(col, vec3(2.2)), 1.0); }` }));
  sky.layers.set(NOINK); sky.renderOrder = -1; root.add(sky);
  const sun = new THREE.DirectionalLight(C("#FFE2B8"), 3.0);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); const sc = sun.shadow.camera as THREE.OrthographicCamera; sc.left = -34; sc.right = 34; sc.top = 34; sc.bottom = -34; sc.near = 1; sc.far = 160; sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
  root.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight(C("#B8D4FF"), C("#C8A888"), 1.4); root.add(hemi);
  const fill = new THREE.DirectionalLight(C("#FFE8D0"), 1.2); root.add(fill, fill.target);
  return { root, M, sky, lastBush, thorns, crowd, sunDisc, moonDisc, saltPour, setSalt, europe, hedge, breach, young, growYoung, burst, flySacks, towers, post, boomPivot, tally, tallyMats, village, camp, y1998, mech, lamps, fires, era, setWater, coinsA, coinsB, sun, hemi, fill, skyU };
};

/* ---------------- light presets ---------------- */
export type Light = { sun: string; sunI: number; hemiS: string; hemiG: string; hemiI: number; fillI: number; fog: string; fogN: number; fogF: number; warm: number; storm: number; az: number; el: number; card: string; lamp: number };
export const LIGHTS: Record<string, Light> = {
  day: { sun: "#FFE8C0", sunI: 3.2, hemiS: "#BFD8FF", hemiG: "#D8B888", hemiI: 1.45, fillI: 1.2, fog: "#F2E4CC", fogN: 60, fogF: 380, warm: 0, storm: 0, az: 0.7, el: 0.62, card: "#FFFFFF", lamp: 0 },
  golden: { sun: "#FFB870", sunI: 3.4, hemiS: "#C8C0F0", hemiG: "#E8A878", hemiI: 1.4, fillI: 1.3, fog: "#FFD8A8", fogN: 50, fogF: 340, warm: 1, storm: 0, az: -0.5, el: 0.32, card: "#FFF4E8", lamp: 0.4 },
  night: { sun: "#8AA0E0", sunI: 1.2, hemiS: "#4A5A90", hemiG: "#2A2440", hemiI: 1.0, fillI: 0.75, fog: "#1E2440", fogN: 25, fogF: 170, warm: 0, storm: 1, az: 0.3, el: 0.7, card: "#A8B0D0", lamp: 1 },
  tlDusk: { sun: "#FF9A60", sunI: 3.0, hemiS: "#C8A8E0", hemiG: "#E89870", hemiI: 1.3, fillI: 1.2, fog: "#FFC890", fogN: 50, fogF: 340, warm: 1, storm: 0, az: 2.9, el: 0.1, card: "#FFE8D8", lamp: 0.6 },
  tlNight: { sun: "#9AB0F0", sunI: 1.3, hemiS: "#4A5A90", hemiG: "#2A2440", hemiI: 1.05, fillI: 0.8, fog: "#1E2440", fogN: 25, fogF: 200, warm: 0, storm: 0.85, az: 3.4, el: 0.3, card: "#A8B0D0", lamp: 1 },
  dawn: { sun: "#FFB89A", sunI: 2.6, hemiS: "#C8B8E8", hemiG: "#C89878", hemiI: 1.3, fillI: 1.1, fog: "#F8CCB4", fogN: 50, fogF: 340, warm: 1, storm: 0.3, az: 0.3, el: 0.14, card: "#FFF0E8", lamp: 0.6 },
  xray: { sun: "#C8D8FF", sunI: 1.2, hemiS: "#3A4A80", hemiG: "#1A2040", hemiI: 0.9, fillI: 0.6, fog: "#141C38", fogN: 40, fogF: 240, warm: 0, storm: 0.9, az: 0.5, el: 0.8, card: "#9AA8D8", lamp: 0.3 },
  haze: { sun: "#FFE0B0", sunI: 3.0, hemiS: "#C8D8F0", hemiG: "#D8C098", hemiI: 1.5, fillI: 1.25, fog: "#F4E2C8", fogN: 40, fogF: 300, warm: 0.45, storm: 0, az: -0.3, el: 0.5, card: "#FFFFFF", lamp: 0 },
};
const cA = new THREE.Color(), cB = new THREE.Color();
const mixHex = (a: string, b: string, k: number) => "#" + cA.set(a).lerp(cB.set(b), k).getHexString();
export const mixLight = (a: Light, b: Light, k: number): Light => { const o = { ...a } as Record<string, unknown>; for (const key of Object.keys(a) as (keyof Light)[]) { const va = a[key], vb = b[key]; o[key] = typeof va === "number" ? va + ((vb as number) - va) * k : mixHex(va as string, vb as string, k); } return o as Light; };
export const applyLight = (w: World, l: Light, target: THREE.Vector3) => {
  w.sun.color.set(l.sun); w.sun.intensity = l.sunI; w.hemi.color.set(l.hemiS); w.hemi.groundColor.set(l.hemiG); w.hemi.intensity = l.hemiI; w.fill.intensity = l.fillI;
  const d = new THREE.Vector3(Math.cos(l.az) * Math.cos(l.el), Math.sin(l.el), Math.sin(l.az) * Math.cos(l.el)).multiplyScalar(70);
  w.sun.position.copy(target).add(d); w.sun.target.position.copy(target); w.sun.target.updateMatrixWorld();
  w.fill.position.copy(target).add(new THREE.Vector3(-d.x * 0.3, 20, 60)); w.fill.target.position.copy(target); w.fill.target.updateMatrixWorld();
  w.skyU.warm.value = l.warm; w.skyU.storm.value = l.storm;
  (w.M.lamp as THREE.MeshStandardMaterial).emissiveIntensity = 1 + l.lamp * 6;
};
