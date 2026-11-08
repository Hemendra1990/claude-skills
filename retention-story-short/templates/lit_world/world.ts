// The loop short's one connected world (three.js, y up, the beach runs along x, the sea is toward -z):
//   LTL  x = 0    the 1901 Loop the Loop (oval) with the paid gallery, kiosk and barker
//   FF   x = +48  the 1895 circular loop; also hosts the force view and the circle -> teardrop morph
//   MOD  x = -55  today's steel teardrop loop with the switchback queue
// Look recipe (read off the reference): PBR + real sun shadows + sky fill, N8AO, thin navy ink, emissive bulbs that bloom,
// fog, fine grain, saturated colour; the 2D cast are cards (NOINK) that cast real shadows.
import * as THREE from "three";
import { NOINK } from "./ink";

export type V3 = [number, number, number];
const v = (p: V3) => new THREE.Vector3(...p);
const C = (h: string) => new THREE.Color(h);
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

/* ---------------- painted canvas textures ---------------- */
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t;
};
const grain = (g: CanvasRenderingContext2D, w: number, h: number, a = 0.06, n = 9000) => { for (let i = 0; i < n; i++) { const k = rnd() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${k},${k},${k},${a * rnd()})`; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 1.5, 1 + rnd() * 1.5); } };
const woodTex = () => canvasTex(256, 1024, (g) => {
  g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 1024);
  for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(90,50,20,${0.05 + rnd() * 0.12})`; g.lineWidth = 1 + rnd() * 2; g.beginPath(); const x = rnd() * 256; g.moveTo(x, 0); for (let y = 0; y <= 1024; y += 32) g.lineTo(x + Math.sin(y * 0.01 + i) * 6, y); g.stroke(); }
  for (let i = 0; i < 6; i++) { g.fillStyle = "rgba(70,40,15,0.25)"; g.beginPath(); g.ellipse(rnd() * 256, rnd() * 1024, 6, 12, 0, 0, 7); g.fill(); }
  g.fillStyle = "rgba(40,20,10,0.5)"; for (const y of [0, 512]) g.fillRect(0, y, 256, 3);
  grain(g, 256, 1024, 0.08, 14000);
});
const paintTex = () => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 256); grain(g, 256, 256, 0.07, 6000); for (let i = 0; i < 20; i++) { g.fillStyle = `rgba(120,100,80,${0.03 + rnd() * 0.04})`; g.fillRect(rnd() * 256, rnd() * 256, 30 + rnd() * 60, 4 + rnd() * 10); } });
const stripeTex = (a: string, b: string, n = 16) => canvasTex(512, 64, (g) => { for (let i = 0; i < n; i++) { g.fillStyle = i % 2 ? a : b; g.fillRect((i * 512) / n, 0, 512 / n + 1, 64); } grain(g, 512, 64, 0.06, 2000); });
/** a painted sign: lines of text, colours, frame */
export const signTex = (lines: string[], bg = "#24306E", fg = "#FFD24A", w = 1024, h = 220, size = 96) => canvasTex(w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = "#F2C230"; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28);
  g.textAlign = "center"; g.textBaseline = "middle"; const lh = (h - 40) / lines.length;
  lines.forEach((t, i) => { let fs = Math.min(size, lh * 0.92); g.font = `900 ${fs}px 'Arial Black', Arial`; const mw = g.measureText(t).width; if (mw > w - 90) { fs *= (w - 90) / mw; g.font = `900 ${fs}px 'Arial Black', Arial`; } const y = 20 + lh * (i + 0.5);
    g.lineWidth = fs * 0.14; g.strokeStyle = "#3A140C"; g.strokeText(t, w / 2, y); g.fillStyle = fg; g.fillText(t, w / 2, y); });
  grain(g, w, h, 0.05, 4000);
});
const windowsTex = (lit: number) => canvasTex(256, 512, (g) => {
  g.fillStyle = "#F4E2C6"; g.fillRect(0, 0, 256, 512); grain(g, 256, 512, 0.06, 3000);
  for (let r = 0; r < 7; r++) for (let c = 0; c < 3; c++) { const on = rnd() < lit; g.fillStyle = on ? "#FFD27A" : "#4A3A5A"; g.fillRect(30 + c * 76, 30 + r * 68, 46, 44); g.fillStyle = "#8A5A3A"; g.fillRect(30 + c * 76, 74 + r * 68, 46, 6); }
});

/* ---------------- geometry helpers ---------------- */
const beamsMesh = (list: [V3, V3, number][], mat: THREE.Material) => {
  const geo = new THREE.BoxGeometry(1, 1, 1); const m = new THREE.InstancedMesh(geo, mat, list.length); const o = new THREE.Object3D(), up = new THREE.Vector3(0, 1, 0);
  list.forEach(([a, b, w], i) => { const A = v(a), B = v(b), d = B.clone().sub(A); o.position.copy(A).add(B).multiplyScalar(0.5); o.quaternion.setFromUnitVectors(up, d.clone().normalize()); o.scale.set(w, d.length(), w); o.updateMatrix(); m.setMatrixAt(i, o.matrix); });
  m.castShadow = m.receiveShadow = true; return m;
};
const tubeGeo = (pts: THREE.Vector3[], r: number, radial = 8) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), Math.max(16, pts.length * 2), r, radial, false);
const tube = (pts: THREE.Vector3[], r: number, mat: THREE.Material, radial = 8) => { const m = new THREE.Mesh(tubeGeo(pts, r, radial), mat); m.castShadow = m.receiveShadow = true; return m; };

/* ---------------- loop shapes (2D, height 1, base at 0) ---------------- */
/** circle (k = 0) or clothoid teardrop (k = 1), N points along the loop only (no lead-in), from the bottom, counter-clockwise */
export const loopShape = (k: number, N = 240): [number, number][] => {
  if (k === 0) { const r = 0.5; return Array.from({ length: N + 1 }, (_, i) => { const t = -Math.PI / 2 + (i / N) * Math.PI * 2; return [Math.cos(t) * r, r + Math.sin(t) * r] as [number, number]; }); }
  const S = Math.sqrt(2 * Math.PI), M = 400, half: [number, number][] = []; let x = 0, y = 0;
  for (let i = 0; i <= M; i++) { const s0 = (i / M) * S, th = (s0 * s0) / 2; half.push([x, y]); x += (Math.cos(th) * S) / M; y += (Math.sin(th) * S) / M; }
  const top = half[M], hg = top[1];
  const up = half.map(([px, py]) => [(px - top[0]) / hg, py / hg] as [number, number]);
  const down = up.slice().reverse().map(([px, py]) => [-px, py] as [number, number]);
  const all = [...up, ...down.slice(1)];
  // resample by arc length to N + 1 points
  const L = [0]; for (let i = 1; i < all.length; i++) L.push(L[i - 1] + Math.hypot(all[i][0] - all[i - 1][0], all[i][1] - all[i - 1][1]));
  const out: [number, number][] = []; let j = 0;
  for (let i = 0; i <= N; i++) { const s = (i / N) * L[L.length - 1]; while (j < L.length - 2 && L[j + 1] < s) j++; const t = (s - L[j]) / (L[j + 1] - L[j] || 1); out.push([all[j][0] + (all[j + 1][0] - all[j][0]) * t, all[j][1] + (all[j + 1][1] - all[j][1]) * t]); }
  return out;
};
export const morphShape = (m: number, N = 240) => { const a = loopShape(0, N), b = loopShape(1, N); return a.map(([x, y], i) => [x + (b[i][0] - x) * m, y + (b[i][1] - y) * m] as [number, number]); };

/** a full track centre line: lead-in, loop (shape scaled to height H, x squeezed by sx), lead-out; the two directions sit apart in depth */
export type Track = { pts: THREE.Vector3[]; at: (u: number) => { p: THREE.Vector3; ang: number }; len: number };
export const makeTrack = (shape: [number, number][], cx: number, z0: number, H: number, sx: number, base: number, lead: number): Track => {
  const raw: V3[] = [[cx - lead, base, 0]];
  shape.forEach(([x, y]) => raw.push([cx + x * H * sx, base + y * H, 0]));
  raw.push([cx + lead, base, 0]);
  const n = raw.length; raw.forEach((p, i) => (p[2] = z0 + 0.9 - (1.8 * i) / (n - 1)));
  const pts = raw.map(v);
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + pts[i].distanceTo(pts[i - 1]));
  const len = L[L.length - 1];
  const at = (u: number) => {
    const s = Math.min(1, Math.max(0, u)) * len; let j = 0; while (j < L.length - 2 && L[j + 1] < s) j++;
    const t = (s - L[j]) / (L[j + 1] - L[j] || 1), p = pts[j].clone().lerp(pts[j + 1], t), d = pts[j + 1].clone().sub(pts[j]);
    return { p, ang: Math.atan2(d.y, d.x) };
  };
  return { pts, at, len };
};

/* ---------------- cards ---------------- */
export type Sprites = Record<string, THREE.Texture>;
export type Card = { mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; dmat: THREE.MeshDepthMaterial; key: string; h: number; set: (key: string) => void };
export const makeCard = (sp: Sprites, key: string, h: number, shadow = true, anchor: "feet" | "center" | "wheels" = "feet"): Card => {
  const t = sp[key]; const img = t.image as HTMLImageElement; const w = (h * img.width) / img.height;
  const g = new THREE.PlaneGeometry(w, h); if (anchor === "feet") g.translate(0, h / 2, 0); else if (anchor === "wheels") g.translate(0, h / 2 - h * 0.035, 0);
  const mat = new THREE.MeshBasicMaterial({ map: t, alphaTest: 0.5, side: THREE.DoubleSide });
  const dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: t, alphaTest: 0.5 });
  const mesh = new THREE.Mesh(g, mat); mesh.customDepthMaterial = dmat; mesh.castShadow = shadow; mesh.layers.set(NOINK);
  const c: Card = { mesh, mat, dmat, key, h, set: (k: string) => { if (k === c.key || !sp[k]) return; c.key = k; mat.map = sp[k]; dmat.map = sp[k]; mat.needsUpdate = dmat.needsUpdate = true; } };
  return c;
};

/* ---------------- the world ---------------- */
export const LTL = { x: 0, z: -14, H: 13, sx: 0.74, base: 1.2 };
export const FF = { x: 48, z: -10, H: 8, sx: 1, base: 1.4 };
export const MOD = { x: -55, z: -16, H: 17, sx: 0.62, base: 1.0 };

export type World = ReturnType<typeof buildWorld>;
export const buildWorld = (sp: Sprites) => {
  const root = new THREE.Group();
  const std = (col: string, o: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: col, roughness: 0.6, ...o });
  const wood = woodTex(), paint = paintTex();
  const bulbs = [new THREE.MeshStandardMaterial({ color: "#FFE2A8", emissive: C("#FFC870"), emissiveIntensity: 7 }), new THREE.MeshStandardMaterial({ color: "#FF8A7A", emissive: C("#FF5040"), emissiveIntensity: 6 })];
  const M = {
    plank: std("#D8A468", { map: wood, roughness: 0.75 }), joist: std("#7A5634", { map: wood }),
    white: std("#FFFFFF", { map: paint, roughness: 0.5, emissive: C("#FFE8D0"), emissiveIntensity: 0.22 }), track: std("#C8462A", { map: paint, roughness: 0.45 }), rail: std("#3A3438", { roughness: 0.3, metalness: 0.7 }),
    navy: std("#24408E", { map: paint }), gold: std("#E8B23A", { roughness: 0.3, metalness: 0.8 }), cream: std("#FFF2D6", { map: paint }), red: std("#E8283E", { map: paint }),
    bulb: bulbs[0], bulbR: bulbs[1], sand: std("#EBC98E", { map: paint, roughness: 0.95 }), sea: std("#2E86C8", { roughness: 0.15, metalness: 0.1 }),
    steel: std("#1EA8E8", { roughness: 0.25, metalness: 0.35 }), steelD: std("#F2F4F8", { roughness: 0.35, metalness: 0.4 }), concrete: std("#C8C4BC", { map: paint, roughness: 0.9 }),
    queueRail: std("#C8CCD8", { roughness: 0.25, metalness: 0.8 }), ffWood: std("#B8783A", { map: wood, roughness: 0.6 }),
  };
  // ---- ground: one long boardwalk, sand, sea
  { const n = 520, geo = new THREE.BoxGeometry(0.24, 0.08, 40); const m = new THREE.InstancedMesh(geo, M.plank, n); const o = new THREE.Object3D();
    for (let i = 0; i < n; i++) { o.position.set(-80 + i * 0.26, -0.04, -8 + (rnd() - 0.5) * 0.6); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, C("#ffffff").multiplyScalar(0.82 + rnd() * 0.3)); }
    m.receiveShadow = m.castShadow = true; root.add(m); }
  const sand = new THREE.Mesh(new THREE.PlaneGeometry(800, 300), M.sand); sand.rotation.x = -Math.PI / 2; sand.position.set(0, -0.4, -170); sand.receiveShadow = true; root.add(sand);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(2000, 800), M.sea); sea.rotation.x = -Math.PI / 2; sea.position.set(0, -0.3, -520); root.add(sea);
  const beams: [V3, V3, number][] = [], white: [V3, V3, number][] = [], navyB: [V3, V3, number][] = [], steelB: [V3, V3, number][] = [], qr: [V3, V3, number][] = [], ffw: [V3, V3, number][] = [];
  const bulbPos: [V3, number][] = [];

  /* ======== LTL: 1901 oval with lattice ring, masts, sign ======== */
  const ltl = makeTrack(loopShape(0), LTL.x, LTL.z, LTL.H, LTL.sx, LTL.base, 12);
  const cenL = new THREE.Vector3(LTL.x, LTL.base + LTL.H / 2, LTL.z);
  for (const off of [-0.42, 0.42]) {
    root.add(tube(ltl.pts.map((p) => new THREE.Vector3(p.x, p.y, p.z + off)), 0.06, M.rail));
    root.add(tube(ltl.pts.map((p) => new THREE.Vector3(p.x, p.y - 0.12 * Math.sign(p.y - cenL.y || -1), p.z + off)), 0.18, M.track, 4));
  }
  ltl.pts.forEach((p, k) => { if (k % 3 === 0) beams.push([[p.x, p.y, p.z - 0.7], [p.x, p.y, p.z + 0.7], 0.14]); });
  const ring: { k: number; x: number; y: number }[] = [];
  ltl.pts.forEach((p, k) => { if (Math.abs(p.x - LTL.x) < LTL.H * 0.6 && p.y > LTL.base + 0.3) { const r = new THREE.Vector2(p.x - LTL.x, p.y - cenL.y).normalize(); ring.push({ k, x: p.x + r.x * 1.15, y: p.y + r.y * 1.15 }); } });
  for (const f of [-1, 1]) root.add(tube(ring.map((r) => new THREE.Vector3(r.x, r.y, LTL.z + f * 1.25)), 0.11, M.white, 6));
  for (let q = 0; q < ring.length; q += 6) {
    const { k, x: rx, y: ry } = ring[q]; const p = ltl.pts[k];
    for (const f of [-1, 1]) white.push([[p.x, p.y, LTL.z + f * 0.9], [rx, ry, LTL.z + f * 1.25], 0.09]);
    white.push([[rx, ry, LTL.z - 1.25], [rx, ry, LTL.z + 1.25], 0.09]);
    if (q + 6 < ring.length) { const r2 = ring[q + 6]; white.push([[rx, ry, LTL.z - 1.25], [r2.x, r2.y, LTL.z + 1.25], 0.06], [[rx, ry, LTL.z + 1.25], [r2.x, r2.y, LTL.z - 1.25], 0.06]); }
    if (q % 24 === 0) for (const f of [-1, 1]) bulbPos.push([[rx, ry, LTL.z + f * 1.38], (q / 24) % 3 === 2 ? 1 : 0]);
  }
  ring.forEach((r, i) => { if (i % 4 === 0) for (const f of [-1, 1]) bulbPos.push([[r.x, r.y, LTL.z + f * 1.38], i % 12 === 0 ? 1 : 0]); });
  ltl.pts.forEach((p, k) => { if (k % 10 || p.y < 1.6 || (p.y > cenL.y && Math.abs(p.x - LTL.x) < LTL.H * 0.42)) return; for (const s of [-1, 1]) white.push([[p.x, 0, p.z + s * 1.1], [p.x, p.y - 0.25, p.z + s * 0.8], 0.2]); white.push([[p.x, 0.3, p.z - 1.1], [p.x, p.y - 0.4, p.z + 0.8], 0.08]); });
  const MW = (LTL.sx * LTL.H) / 2 + 2.6, MH = LTL.H + 3.4;
  for (const sx of [-1, 1]) { for (const t of [0, 1]) white.push([[LTL.x + sx * MW, 0, LTL.z - 2.2 - t * 1.2], [LTL.x + sx * MW, MH, LTL.z - 2.2 - t * 1.2], 0.3]); for (let h = 1; h < 9; h++) { const yy = (h * MH) / 9; white.push([[LTL.x + sx * MW, yy, LTL.z - 2.2], [LTL.x + sx * MW, yy, LTL.z - 3.4], 0.1], [[LTL.x + sx * MW, yy - MH / 9, LTL.z - 2.2], [LTL.x + sx * MW, yy, LTL.z - 3.4], 0.07]); } }
  root.add(beamsMesh([[[LTL.x - MW, MH - 0.1, LTL.z - 2.2], [LTL.x + MW, MH - 0.1, LTL.z - 2.2], 0.32], [[LTL.x - MW, MH - 0.1, LTL.z - 3.4], [LTL.x + MW, MH - 0.1, LTL.z - 3.4], 0.32]], M.track));
  for (let k = 0; k <= 12; k++) bulbPos.push([[LTL.x - MW + (k * 2 * MW) / 12, MH - 0.35, LTL.z - 2.0], k % 3 === 1 ? 1 : 0]);
  const signMat = new THREE.MeshStandardMaterial({ map: signTex(["LOOP THE LOOP"]), emissive: C("#FFFFFF"), emissiveMap: signTex(["LOOP THE LOOP"]), emissiveIntensity: 0.35, roughness: 0.5 });
  const sign = new THREE.Mesh(new THREE.BoxGeometry(7.6, 1.6, 0.25), [M.navy, M.navy, M.navy, M.navy, signMat, M.navy]); sign.position.set(LTL.x, LTL.H + 4.9, LTL.z + 1.7); sign.castShadow = true; root.add(sign);
  white.push([[LTL.x - 3.2, LTL.H + 4.1, LTL.z + 1.7], [LTL.x - 3.2, LTL.base + LTL.H + 1.1, LTL.z + 1.3], 0.12], [[LTL.x + 3.2, LTL.H + 4.1, LTL.z + 1.7], [LTL.x + 3.2, LTL.base + LTL.H + 1.1, LTL.z + 1.3], 0.12], [[LTL.x, LTL.H + 5.7, LTL.z + 1.5], [LTL.x, LTL.H + 7.6, LTL.z + 1.5], 0.07]);
  const flag = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.9, 0.04), M.red); flag.position.set(LTL.x + 0.85, LTL.H + 7.1, LTL.z + 1.5); root.add(flag);
  // CLOSED plank nailed across the sign (1910), hidden until then
  const closed = new THREE.Mesh(new THREE.BoxGeometry(8.4, 1.0, 0.12), new THREE.MeshStandardMaterial({ map: signTex(["CLOSED"], "#7A4A28", "#FFF2D6", 1024, 140, 110), roughness: 0.8 }));
  closed.position.set(LTL.x, LTL.H + 4.9, LTL.z + 1.9); closed.rotation.z = -0.12; closed.visible = false; root.add(closed);
  // station platform at the exit of the LTL with the inspector
  const plat = new THREE.Mesh(new THREE.BoxGeometry(8, 1.2, 4), M.cream); plat.position.set(LTL.x + 15, 0.6, LTL.z + 1); plat.castShadow = plat.receiveShadow = true; root.add(plat);
  // the paid gallery: rail behind the cast, a GALLERY sign on posts, kiosk with ticket window and price board
  for (let i = -8; i <= 8; i++) white.push([[i * 0.6, 0, 0.7], [i * 0.6, 1.05, 0.7], 0.09]);
  white.push([[-5, 1.08, 0.7], [5, 1.08, 0.7], 0.13], [[-5, 0.55, 0.7], [5, 0.55, 0.7], 0.06], [[4.6, 0, 1.0], [4.6, 3.6, 1.0], 0.14], [[7.6, 0, 1.0], [7.6, 3.6, 1.0], 0.14]);
  const galSign = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1.1, 0.12), new THREE.MeshStandardMaterial({ map: signTex(["GALLERY", "WATCH THE LOOP!"], "#E8283E", "#FFF4DC", 1024, 330), roughness: 0.5, emissive: C("#ffffff"), emissiveIntensity: 0.1 }));
  galSign.position.set(6.1, 3.4, 1.0); galSign.castShadow = true; root.add(galSign);
  const kiosk = new THREE.Mesh(new THREE.BoxGeometry(2, 2.4, 1.6), M.cream); kiosk.position.set(-3.6, 1.2, -4.2); kiosk.castShadow = kiosk.receiveShadow = true; root.add(kiosk);
  const band = new THREE.Mesh(new THREE.BoxGeometry(2.06, 0.3, 1.66), M.red); band.position.set(-3.6, 1.9, -4.2); root.add(band);
  const price = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.75), new THREE.MeshStandardMaterial({ map: signTex(["RIDE 10¢"], "#FFF4DC", "#E8283E", 1024, 512, 210), roughness: 0.6 }));
  price.position.set(-3.6, 1.35, -3.39); root.add(price);
  const awn = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.06, 1.4), new THREE.MeshStandardMaterial({ map: stripeTex("#E8283E", "#FFF4DC", 10), roughness: 0.6 })); awn.position.set(-3.6, 2.5, -3.1); awn.rotation.x = 0.42; awn.castShadow = true; root.add(awn);
  const roof = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.45, 0.18, 32), M.navy); roof.position.set(-3.6, 2.5, -4.2); roof.castShadow = true; root.add(roof);

  /* ======== FF: 1895 circular loop (rebuilt when it morphs), small wooden station ======== */
  const ffGroup = new THREE.Group(); root.add(ffGroup);
  const ffMats = { rail: M.rail, track: std("#B8783A", { map: wood, roughness: 0.55 }) };
  const ffGlowMat = new THREE.MeshBasicMaterial({ color: C("#7CF0FF"), toneMapped: false, transparent: true, opacity: 0 });
  const ffHotMat = new THREE.MeshBasicMaterial({ color: C("#FF3A3A"), toneMapped: false, transparent: true, opacity: 0 });
  const ffColdMat = new THREE.MeshBasicMaterial({ color: C("#4AFF8A"), toneMapped: false, transparent: true, opacity: 0 });
  let ffMorph = -1; let ff = makeTrack(loopShape(0), FF.x, FF.z, FF.H, FF.sx, FF.base, 8);
  const ffRebuild = (m: number) => {
    if (Math.abs(m - ffMorph) < 0.004) return; ffMorph = m;
    ffGroup.children.forEach((c) => (c as THREE.Mesh).geometry?.dispose()); ffGroup.clear();
    ff = makeTrack(morphShape(m), FF.x, FF.z, FF.H, FF.sx, FF.base, 8);
    for (const off of [-0.36, 0.36]) { ffGroup.add(tube(ff.pts.map((p) => new THREE.Vector3(p.x, p.y, p.z + off)), 0.05, ffMats.rail)); ffGroup.add(tube(ff.pts.map((p) => new THREE.Vector3(p.x, p.y - 0.1, p.z + off)), 0.15, ffMats.track, 4)); }
    const glow = new THREE.Mesh(tubeGeo(ff.pts.map((p) => new THREE.Vector3(p.x, p.y, p.z + 0.5)), 0.12, 6), ffGlowMat); glow.layers.set(NOINK); ffGroup.add(glow);
    // the bottom bend of the loop itself (not the flat lead track): hot = circle, cold = teardrop, shown by colour
    const n = ff.pts.length, runs: THREE.Vector3[][] = []; let run: THREE.Vector3[] = [];
    for (let i = 2; i < n - 2; i++) { const p = ff.pts[i]; const ok = p.y < FF.base + FF.H * 0.34 && Math.abs(p.x - FF.x) < FF.H * 0.55; if (ok) run.push(p); else if (run.length) { runs.push(run); run = []; } }
    if (run.length) runs.push(run);
    for (const seg of runs) if (seg.length > 3) { const hm = new THREE.Mesh(tubeGeo(seg.map((p) => new THREE.Vector3(p.x, p.y, p.z + 0.55)), 0.2, 6), ffHotMat); hm.layers.set(NOINK); ffGroup.add(hm);
      const cm = new THREE.Mesh(tubeGeo(seg.map((p) => new THREE.Vector3(p.x, p.y, p.z + 0.56)), 0.2, 6), ffColdMat); cm.layers.set(NOINK); ffGroup.add(cm); }
    const sup: [V3, V3, number][] = [];
    ff.pts.forEach((p, k) => { if (k % 8 || p.y < 1.8 || p.y > FF.base + FF.H * 0.45) return; for (const s2 of [-1, 1]) sup.push([[p.x, 0, p.z + s2 * 0.9], [p.x, p.y - 0.2, p.z + s2 * 0.6], 0.16]); });
    // an arch frame BEHIND the loop holds its crown: two posts outside the loop and a beam over the top
    const AW = FF.H * 0.5 * FF.sx + 2.2;
    for (const s2 of [-1, 1]) { sup.push([[FF.x + s2 * AW, 0, FF.z - 1.8], [FF.x + s2 * AW, FF.base + FF.H + 1.0, FF.z - 1.8], 0.26]); for (let h = 1; h < 6; h++) sup.push([[FF.x + s2 * AW, (h * (FF.base + FF.H)) / 6, FF.z - 1.8], [FF.x + s2 * (AW - 0.9), (h * (FF.base + FF.H)) / 6 + 0.8, FF.z - 1.8], 0.1]); }
    sup.push([[FF.x - AW, FF.base + FF.H + 0.9, FF.z - 1.8], [FF.x + AW, FF.base + FF.H + 0.9, FF.z - 1.8], 0.26]);
    sup.push([[FF.x, FF.base + FF.H + 0.9, FF.z - 1.8], [FF.x, FF.base + FF.H + 0.25, FF.z - 0.3], 0.14]);
    const sm = beamsMesh(sup, ffMats.track); ffGroup.add(sm);
  };
  ffRebuild(0);
  const ffSign = new THREE.Mesh(new THREE.BoxGeometry(6.6, 1.3, 0.2), new THREE.MeshStandardMaterial({ map: signTex(["FLIP FLAP RAILWAY"], "#7A2A1A", "#FFE6A8"), roughness: 0.6 }));
  ffSign.position.set(FF.x, FF.base + FF.H + 2.2, FF.z - 1.6); ffSign.castShadow = true; root.add(ffSign);
  ffw.push([[FF.x - 2.6, FF.base + FF.H + 1.6, FF.z - 1.6], [FF.x - 2.6, FF.base + FF.H + 0.9, FF.z - 1.6], 0.12], [[FF.x + 2.6, FF.base + FF.H + 1.6, FF.z - 1.6], [FF.x + 2.6, FF.base + FF.H + 0.9, FF.z - 1.6], 0.12]);
  const ffPlat = new THREE.Mesh(new THREE.BoxGeometry(6, 1.0, 3.4), M.cream); ffPlat.position.set(FF.x + 11.5, 0.5, FF.z + 0.6); ffPlat.castShadow = ffPlat.receiveShadow = true; root.add(ffPlat);
  // force arrows for the force view (emissive, hidden until then)
  const arrowMat = new THREE.MeshBasicMaterial({ color: C("#FFE04A"), toneMapped: false, transparent: true, opacity: 0 });
  const arrow = (len: number) => { const g = new THREE.Group(); const sh = new THREE.Mesh(new THREE.BoxGeometry(0.28, len, 0.05), arrowMat); sh.position.y = len / 2; const hd = new THREE.Mesh(new THREE.ConeGeometry(0.42, 0.8, 3), arrowMat); hd.position.y = len + 0.4; g.add(sh, hd); g.traverse((o) => o.layers.set(NOINK)); return g; };
  const arrows = { speed: arrow(2.2), push: arrow(2.0) }; root.add(arrows.speed, arrows.push);

  /* ======== MOD: today's steel teardrop + switchback queue ======== */
  const mod = makeTrack(loopShape(1), MOD.x, MOD.z, MOD.H, MOD.sx, MOD.base, 16);
  for (const off of [-0.45, 0.45]) root.add(tube(mod.pts.map((p) => new THREE.Vector3(p.x, p.y, p.z + off)), 0.16, M.steel, 12));
  root.add(tube(mod.pts.map((p) => new THREE.Vector3(p.x, p.y - 0.35 * Math.sign(p.y - (MOD.base + MOD.H / 2) || -1), p.z)), 0.32, M.steelD, 12));
  mod.pts.forEach((p, k) => { if (k % 6 === 0) steelB.push([[p.x, p.y, p.z - 0.5], [p.x, p.y, p.z + 0.5], 0.1]); });
  for (const t of [0.2, 0.32, 0.68, 0.8]) { const { p } = mod.at(t); steelB.push([[p.x, 0, p.z - 1.5], [p.x, p.y - 0.3, p.z], 0.7]); }
  { const AW = MOD.H * 0.5 * MOD.sx + 2.5; for (const s2 of [-1, 1]) steelB.push([[MOD.x + s2 * AW, 0, MOD.z - 2.4], [MOD.x + s2 * AW * 0.6, MOD.base + MOD.H + 0.6, MOD.z - 2.4], 0.7]);
    steelB.push([[MOD.x - AW * 0.6, MOD.base + MOD.H + 0.6, MOD.z - 2.4], [MOD.x + AW * 0.6, MOD.base + MOD.H + 0.6, MOD.z - 2.4], 0.6], [[MOD.x, MOD.base + MOD.H + 0.6, MOD.z - 2.4], [MOD.x, MOD.base + MOD.H + 0.3, MOD.z - 0.4], 0.4]); }
  // queue switchbacks in front of the loop (z 0..6), with a WAIT sign
  for (let r = 0; r < 5; r++) { const z = 0.5 + r * 1.3; qr.push([[MOD.x - 7, 1.0, z], [MOD.x + 7, 1.0, z], 0.08]); for (let i = 0; i <= 7; i++) qr.push([[MOD.x - 7 + i * 2, 0, z], [MOD.x - 7 + i * 2, 1.0, z], 0.08]); }
  const wait = new THREE.Mesh(new THREE.BoxGeometry(3.0, 1.6, 0.1), new THREE.MeshStandardMaterial({ map: signTex(["WAIT TIME", "60 MIN"], "#1A1A22", "#FF4A3A", 1024, 540, 200), emissive: C("#ffffff"), emissiveIntensity: 0.25, roughness: 0.4 }));
  wait.position.set(MOD.x + 0.4, 4.6, -2.6); wait.scale.setScalar(0.85); wait.castShadow = true; root.add(wait); qr.push([[MOD.x - 0.6, 0, -2.65], [MOD.x - 0.6, 4.0, -2.65], 0.12], [[MOD.x + 1.4, 0, -2.65], [MOD.x + 1.4, 4.0, -2.65], 0.12]);
  const pad = new THREE.Mesh(new THREE.BoxGeometry(40, 0.1, 30), M.concrete); pad.position.set(MOD.x, 0.03, -6); pad.receiveShadow = true; root.add(pad);

  /* ======== shared scenery: tents, lamps, skyline, wheel ======== */
  const tent = (x: number, z: number, r: number, h: number, a: string, b: string) => {
    const cone = new THREE.Mesh(new THREE.ConeGeometry(r, h * 0.55, 16, 1, true), new THREE.MeshStandardMaterial({ map: stripeTex(a, b, 16), side: THREE.DoubleSide, roughness: 0.6 })); cone.position.set(x, h * 0.725, z); cone.castShadow = true; root.add(cone);
    const wall = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.92, r * 0.92, h * 0.45, 16), M.cream); wall.position.set(x, h * 0.225, z); wall.castShadow = wall.receiveShadow = true; root.add(wall);
  };
  for (const [x, z, r, h, a, b] of [[-13, -26, 3.4, 5, "#E8283E", "#FFF4DC"], [12, -30, 3, 4.6, "#14A8B8", "#FFF4DC"], [-22, -40, 4, 5.6, "#FFC21E", "#E8283E"], [20, -44, 3.6, 5.2, "#E8283E", "#FFC21E"], [36, -28, 3.2, 4.8, "#FFC21E", "#FFF4DC"], [62, -30, 3.8, 5.4, "#14A8B8", "#E8283E"], [-36, -30, 3.4, 5, "#E8283E", "#FFF4DC"], [-75, -34, 4, 5.6, "#FFC21E", "#14A8B8"]] as [number, number, number, number, string, string][]) tent(x, z, r, h, a, b);
  for (let x = -78; x <= 74; x += 13) for (const z of [-5]) { if (Math.abs(x - 48) < 14 || Math.abs(x + 55) < 10) continue; navyB.push([[x, 0, z], [x, 4.2, z], 0.12]); bulbPos.push([[x, 4.4, z], 0]); }
  for (let i = 0; i < 26; i++) {
    const x = -110 + i * 9 + (rnd() - 0.5) * 4, z = -70 - rnd() * 30, h = 6 + rnd() * 10, w = 4 + rnd() * 3;
    const wt = windowsTex(0.55); wt.repeat.set(1, h / 9);
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 5), [M.cream, M.cream, M.cream, M.cream, new THREE.MeshStandardMaterial({ map: wt, emissive: C("#FFFFFF"), emissiveMap: wt, emissiveIntensity: 0.6 }), M.cream]);
    b.position.set(x, h / 2, z); root.add(b);
    if (i % 3 === 0) { const t = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, h * 0.8, 16), M.cream); t.position.set(x, h * 1.4, z + 2); root.add(t); const d = new THREE.Mesh(new THREE.SphereGeometry(1.4, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), std("#D8503A", { roughness: 0.4 })); d.position.set(x, h * 1.8, z + 2); root.add(d); }
  }
  const wx = 36, wz = -95, wr = 15;
  for (let k = 0; k < 24; k++) { const a = (k / 24) * Math.PI * 2, a2 = ((k + 1) / 24) * Math.PI * 2; white.push([[wx + Math.cos(a) * wr, wr + 2 + Math.sin(a) * wr, wz], [wx + Math.cos(a2) * wr, wr + 2 + Math.sin(a2) * wr, wz], 0.4], [[wx, wr + 2, wz], [wx + Math.cos(a) * wr, wr + 2 + Math.sin(a) * wr, wz], 0.14]); bulbPos.push([[wx + Math.cos(a) * wr, wr + 2 + Math.sin(a) * wr, wz + 0.5], 0]); }
  root.add(beamsMesh(beams, M.joist), beamsMesh(white, M.white), beamsMesh(navyB, M.navy), beamsMesh(steelB, M.steelD), beamsMesh(qr, M.queueRail), beamsMesh(ffw, ffMats.track));
  const bgeo = new THREE.SphereGeometry(0.11, 10, 8);
  for (const k of [0, 1]) { const list = bulbPos.filter((b) => b[1] === k); const im = new THREE.InstancedMesh(bgeo, bulbs[k], list.length); const o = new THREE.Object3D(); list.forEach(([p], i) => { o.position.set(...p); o.scale.setScalar(p[1] > 4 && Math.abs(p[2]) < 6 && Math.abs(p[0] % 13) < 0.1 ? 2.6 : 1); o.updateMatrix(); im.setMatrixAt(i, o.matrix); }); root.add(im); }

  /* ======== sky + lights ======== */
  const skyU = { day: { value: 0 }, night: { value: 0 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
    vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
    fragmentShader: `uniform float day; uniform float night; varying vec3 vP;
      vec3 dusk(float h){ vec3 a=vec3(1.0,0.71,0.42), b=vec3(1.0,0.56,0.43), d=vec3(0.75,0.38,0.62), e=vec3(0.29,0.29,0.69), f=vec3(0.10,0.15,0.44);
        if(h<0.07) return mix(a,b,h/0.07); if(h<0.2) return mix(b,d,(h-0.07)/0.13); if(h<0.42) return mix(d,e,(h-0.2)/0.22); return mix(e,f,clamp((h-0.42)/0.58,0.0,1.0)); }
      vec3 dayc(float h){ return mix(vec3(0.80,0.92,1.0), vec3(0.20,0.50,0.92), smoothstep(0.0,0.6,h)); }
      vec3 nightc(float h){ return mix(vec3(0.30,0.22,0.48), vec3(0.03,0.05,0.16), smoothstep(0.0,0.5,h)); }
      void main(){ float h = max(vP.y, 0.0); vec3 col = mix(mix(dusk(h), dayc(h), day), nightc(h), night); gl_FragColor = vec4(pow(col, vec3(2.2)), 1.0); }` }));
  sky.layers.set(NOINK); sky.renderOrder = -1; root.add(sky);
  const sun = new THREE.DirectionalLight(C("#FFB46E"), 3.2);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); const sc = sun.shadow.camera as THREE.OrthographicCamera; sc.left = -32; sc.right = 32; sc.top = 32; sc.bottom = -32; sc.near = 1; sc.far = 140; sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
  root.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight(C("#A8B4FF"), C("#D89A6A"), 1.5); root.add(hemi);
  const fill = new THREE.DirectionalLight(C("#FFD8B0"), 1.3); root.add(fill, fill.target);

  /* ======== cast cards (positions are set per frame by the story) ======== */
  const cards: Record<string, Card> = {};
  const addCard = (id: string, key: string, h: number, anchor: "feet" | "center" | "wheels" = "feet", shadow = true) => { const c = makeCard(sp, key, h, shadow, anchor); cards[id] = c; c.mesh.visible = false; root.add(c.mesh); return c; };
  return { root, M, bulbs, ltl, get ff() { return ff; }, ffRebuild, ffGlowMat, ffHotMat, ffColdMat, arrows, arrowMat, mod, closed, sun, hemi, fill, skyU, cards, addCard, signMat };
};
