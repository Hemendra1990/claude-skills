// kujang_garh: a laterite-walled fort village in the Mahanadi delta. Stage = the village square at the origin (flat).
// Grain store (open front) on the left, shrine on the right, pond front-right, gate at the back (-z).
// night(k) and rain(k) change the light; drum(show, glow) shows the hidden mridanga in the store.
import * as THREE from "three";
import { terrain, water, palms, lamp, flag, glow, mesh, box, cyl, pbr, flat, gold, rnd, clamp, smooth, lerp, fbm, mixPreset, Inst, WIND } from "../world/kit.js";
import { part, setPose, blades, bananas, lilies, ducks, egrets, hens, cow, fish, flock, butterflies, fireflies, motes, smoke, ripples, rain as makeRain, diyas, pennants, cloth, ticker, control, swing } from "../world/alive.js";
import { scatterTrees, shrubs, boulders } from "./common.js";
import { hay, bullockCart, well } from "./road.js";

const WATER = -0.32;
const POND = [14.5, 6.5, 5.6];
const STORE = { x: -10.6, z: -3.4, ry: 1.22 };

// hand-made surfaces drawn on a canvas, so clay, mud and burlap never read as smooth plastic
function grainMat(base, { weave = false, repeat = [1, 1], rough = 1 } = {}) {
  const S = 256, c = document.createElement("canvas"); c.width = c.height = S;
  const g = c.getContext("2d"); g.fillStyle = base; g.fillRect(0, 0, S, S);
  for (let i = 0; i < 1400; i++) { g.fillStyle = rnd(i, 3) < 0.55 ? `rgba(60,25,5,${weave ? 0.13 : 0.065})` : `rgba(255,230,190,${weave ? 0.13 : 0.065})`; g.beginPath(); g.arc(rnd(i, 1) * S, rnd(i, 2) * S, 1 + rnd(i, 4) * (weave ? 2.5 : 5), 0, 7); g.fill(); }
  if (weave) for (let x = 0; x < S; x += 7) { g.fillStyle = "rgba(70,35,8,0.34)"; g.fillRect(x, 0, 2.4, S); g.fillRect(0, x, S, 2.4); g.fillStyle = "rgba(255,236,196,0.22)"; g.fillRect(x + 3, 0, 1.4, S); g.fillRect(0, x + 3, S, 1.4); }
  else for (let i = 0; i < 260; i++) { g.strokeStyle = "rgba(250,215,140,0.28)"; g.lineWidth = 1; g.beginPath(); const x = rnd(i, 7) * S, y = rnd(i, 8) * S, a = rnd(i, 9) * 6.28; g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 9, y + Math.sin(a) * 9); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); t.anisotropy = 8;
  const o = { map: t, roughness: rough, bumpMap: t, bumpScale: weave ? 2.5 : 1.2 };
  // sacking gets a cloth sheen on its rim so it reads as fabric
  return weave ? new THREE.MeshPhysicalMaterial({ ...o, sheen: 0.7, sheenColor: new THREE.Color("#ffdca0"), sheenRoughness: 0.65 }) : new THREE.MeshStandardMaterial(o);
}
// soft-edged round alpha for puddles
function puddleAlpha() {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const g = c.getContext("2d"), q = g.createRadialGradient(64, 64, 8, 64, 64, 63);
  q.addColorStop(0, "#fff"); q.addColorStop(0.55, "#ddd"); q.addColorStop(1, "#000"); g.fillStyle = q; g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}
// white rice-paste patterns (jhoti) painted on a mud wall
function jhotiTexture(w, h, base = "#d9945a") {
  const c = document.createElement("canvas"); c.width = Math.round(w * 160); c.height = Math.round(h * 160);
  const g = c.getContext("2d"); g.fillStyle = base; g.fillRect(0, 0, c.width, c.height);
  for (let i = 0; i < 700; i++) { g.fillStyle = rnd(i, 3) < 0.5 ? "rgba(90,40,10,0.10)" : "rgba(255,220,170,0.10)"; g.beginPath(); g.arc(rnd(i, 1) * c.width, rnd(i, 2) * c.height, 2 + rnd(i, 4) * 7, 0, 7); g.fill(); }
  g.fillStyle = "#a8472a"; g.fillRect(0, c.height - 34, c.width, 34);
  g.strokeStyle = g.fillStyle = "#fbf1dc"; g.lineWidth = 3.5;
  g.fillRect(0, 22, c.width, 5);
  for (let x = 14; x < c.width; x += 30) { g.beginPath(); g.moveTo(x - 11, 28); g.lineTo(x, 50); g.lineTo(x + 11, 28); g.stroke(); g.beginPath(); g.arc(x, 60, 3.5, 0, 7); g.fill(); }
  for (let cx = 70; cx < c.width - 40; cx += 150) {
    const cy = c.height * 0.55;
    for (let k = 0; k < 8; k++) { g.save(); g.translate(cx, cy); g.rotate((k / 8) * 6.283); g.beginPath(); g.ellipse(0, -24, 8, 19, 0, 0, 7); g.stroke(); g.restore(); g.beginPath(); g.arc(cx + Math.cos((k / 8) * 6.283 + 0.39) * 50, cy + Math.sin((k / 8) * 6.283 + 0.39) * 50, 4, 0, 7); g.fill(); }
    g.beginPath(); g.arc(cx, cy, 8, 0, 7); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return new THREE.MeshStandardMaterial({ map: t, roughness: 1 });
}

// a mridanga: two-headed barrel drum with rope lacing, lying on its side along x
export function drumProp() {
  const g = new THREE.Group();
  const prof = new THREE.SplineCurve([[0.135, -0.34], [0.19, -0.2], [0.215, -0.03], [0.205, 0.14], [0.17, 0.34]].map(([r, y]) => new THREE.Vector2(r, y))).getPoints(24);
  const clay = new THREE.MeshStandardMaterial({ color: "#8a3e1e", roughness: 0.62, emissive: "#ff9a2a", emissiveIntensity: 0 });
  mesh(new THREE.LatheGeometry(prof, 32), clay, 0, 0, 0, g, { rz: -Math.PI / 2 });
  const hide = flat("#f2dcae", 0.85), black = flat("#1d120d", 0.6), rope = flat("#e8c084", 0.9);
  for (const [x, r, s, ink] of [[-0.34, 0.135, -1, true], [0.34, 0.17, 1, false]]) {
    mesh(new THREE.CircleGeometry(r, 28), hide, x + s * 0.004, 0, 0, g, { ry: (s * Math.PI) / 2 });
    mesh(new THREE.TorusGeometry(r, 0.016, 8, 32), flat("#a8743e"), x, 0, 0, g, { ry: Math.PI / 2 });
    if (ink) mesh(new THREE.CircleGeometry(r * 0.46, 22), black, x + s * 0.007, 0, 0, g, { ry: (s * Math.PI) / 2 });
  }
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * 6.283, b = a + (i % 2 ? 0.42 : -0.42);
    const pts = [new THREE.Vector3(-0.34, Math.cos(a) * 0.14, Math.sin(a) * 0.14), new THREE.Vector3(0, Math.cos((a + b) / 2) * 0.222, Math.sin((a + b) / 2) * 0.222), new THREE.Vector3(0.34, Math.cos(b) * 0.176, Math.sin(b) * 0.176)];
    mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 12, 0.006, 4), rope, 0, 0, 0, g, { cast: false });
  }
  return { group: g, clay };
}

export function kujang_garh() {
  const root = new THREE.Group();
  const pondD = (x, z) => Math.hypot(x - POND[0], (z - POND[1]) * 1.15);
  const height = (x, z) => {
    const d = pondD(x, z);
    if (d < POND[2] + 0.9) return -1.15 * smooth(POND[2] + 0.9, POND[2] - 1.6, d);
    const out = Math.max(Math.abs(x), Math.abs(z));
    return out > 42 ? smooth(42, 90, out) * (fbm(x * 0.03, z * 0.03) - 0.4) * 5 : 0;
  };
  const paint = (x, z) => {
    const d = pondD(x, z), r = Math.hypot(x, z * 1.1), path = Math.abs(x + Math.sin(z * 0.12) * 1.2) < 2.6 && z < 2 && z > -48;
    if (d < POND[2] + 1.2) return { mud: 0.35, wet: 0.65, slopeRock: 0 };
    if (r < 9 + fbm(x * 0.3, z * 0.3) * 3 || path) return { dirt: 0.9, slopeRock: 0 };
    return { grass: 0.35 + smooth(0.35, 0.7, fbm(x * 0.13, z * 0.13)) * 0.55, dirt: 0.35, slopeRock: 0 };
  };
  root.add(terrain({ w: 300, d: 300, sx: 300, sz: 300, height, paint }));
  const pond = water(14, 12.5, WATER, { color: "#12685c", size: 9, distortion: 0.8, cx: POND[0], cz: POND[1], speed: 0.45 }); root.add(pond);

  // ------------------------------------------------ the garh wall and gate
  const laterite = (len, h) => pbr("large_sandstone_blocks", [len / 3.2, h / 3], "#ef7a46", 0.95, { boost: 1.9 });
  const cap = flat("#b8502c", 0.95);
  const merlons = [];
  const wall = (x0, z0, x1, z1, h = 3.6) => {
    const len = Math.hypot(x1 - x0, z1 - z0), ry = -Math.atan2(z1 - z0, x1 - x0), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    box(len, h, 1.3, laterite(len, h), cx, h / 2 - 0.1, cz, root, { ry });
    box(len, 0.24, 1.55, cap, cx, h, cz, root, { ry });
    for (let d = 0.8; d < len - 0.5; d += 1.5) merlons.push([x0 + ((x1 - x0) * d) / len, h + 0.45, z0 + ((z1 - z0) * d) / len, ry]);
  };
  const GZ = -31;
  wall(-34, GZ, -4.2, GZ); wall(4.2, GZ, 34, GZ); wall(-34, GZ, -34, 36); wall(34, GZ, 34, 36); wall(-34, 36, 34, 36);
  const mer = new THREE.InstancedMesh(new THREE.BoxGeometry(0.8, 0.7, 1.3), laterite(1.6, 0.7), merlons.length);
  merlons.forEach(([x, y, z, ry], i) => setPose(mer, i, x, y, z, ry, 0, 0, 1)); mer.castShadow = mer.receiveShadow = true; mer.computeBoundingSphere(); root.add(mer);
  const thatch = pbr("thatch_roof_angled", [5, 2], "#f0c46a", 1, { boost: 1.25 });
  const wood = pbr("rough_wood", [1, 2], "#9a6230", 0.8, { boost: 1.25 });
  for (const x of [-34, -5.4, 5.4, 34]) {
    const big = Math.abs(x) < 10, h = big ? 6 : 5;
    cyl(big ? 2.1 : 2.4, big ? 2.5 : 2.8, h, laterite(14, h), x, h / 2 - 0.1, GZ, root, { seg: 24 });
    mesh(new THREE.TorusGeometry(big ? 2.15 : 2.45, 0.16, 8, 32), cap, x, h - 0.1, GZ, root, { rx: Math.PI / 2 });
    mesh(new THREE.ConeGeometry(big ? 2.7 : 3.1, 2.4, 20), thatch, x, h + 1.8, GZ, root);
    for (let k = 0; k < 4; k++) { const a = (k / 4) * 6.283 + 0.78; cyl(0.1, 0.1, 1.0, wood, x + Math.cos(a) * 1.7, h + 0.45, GZ + Math.sin(a) * 1.7, root); }
    cyl(0.05, 0.05, 1.6, wood, x, h + 3.6, GZ, root); flag(root, x, h + 4.0, GZ, "#f5731f", 1.1);
    box(0.45, 0.8, 0.2, flat("#2a1208"), x, h * 0.55, GZ + (big ? 2.32 : 2.62), root);
  }
  box(7, 0.6, 1.7, wood, 0, 4.3, GZ, root); box(7.6, 0.22, 2.2, cap, 0, 4.72, GZ, root);
  for (const s of [-1, 1]) box(4.4, 0.22, 1.5, thatch, 0, 5.35, GZ + s * 0.66, root, { rx: s * 0.52 });
  for (let i = 0; i < 9; i++) mesh(new THREE.SphereGeometry(0.1, 10, 8), gold(), -2.4 + i * 0.6, 4.3, GZ + 0.88, root);
  const doors = [-1, 1].map((s) => {
    const g = new THREE.Group(); g.position.set(s * 3.25, 0, GZ); root.add(g);
    box(3.2, 3.95, 0.18, wood, -s * 1.6, 1.98, 0, g);
    for (let y = 0.5; y < 3.8; y += 0.8) for (let i = 0; i < 5; i++) mesh(new THREE.SphereGeometry(0.06, 8, 6), flat("#3a2416", 0.5), -s * (0.4 + i * 0.6), y, 0.11, g);
    return { g, s };
  });
  const setGate = (k) => doors.forEach(({ g, s }) => (g.rotation.y = s * 1.55 * clamp(k)));
  pennants(root, [-5.4, 6.2, GZ + 2.4], [5.4, 6.2, GZ + 2.4], { n: 18, colors: ["#f5731f", "#f4c430", "#c4312a"] });

  // ------------------------------------------------ houses round the square
  const huts = [new Inst("hut"), new Inst("hut", { tint: "#ffc9a0" }), new Inst("hut", { tint: "#fff0c8" })];
  const HUTS = [[-13.5, -14, 3.9], [-5.8, -19, 3.7], [7, -18.5, 3.9], [15.5, -12.5, 3.6], [-19, 5.5, 3.8], [-15.5, 15.5, 3.6], [-23.5, -6, 3.5], [22, -3, 3.8], [-24, -21, 4], [23.5, -21, 3.7], [24.5, 17, 3.6], [-7, 25, 3.5], [10, 24, 3.7], [-25, 24, 3.8], [16, -24.5, 3.4], [-14, -25, 3.4]];
  HUTS.forEach(([x, z, h], i) => huts[i % 3].add(x, 0, z, h, Math.atan2(-x, -z) + (rnd(i, 81) - 0.5) * 0.25));
  huts.forEach((h) => h.build(root));
  const potClay = [grainMat("#c4663a", { repeat: [3, 2], rough: 0.85 }), grainMat("#a84a28", { repeat: [3, 2], rough: 0.85 })];
  const pot = new THREE.LatheGeometry(new THREE.SplineCurve([[0, 0], [0.18, 0.02], [0.28, 0.2], [0.24, 0.39], [0.11, 0.48], [0.12, 0.5], [0.17, 0.55]].map(([a, b]) => new THREE.Vector2(a, b))).getPoints(26), 24);
  const clay = potClay;
  const doorLamps = [];
  HUTS.slice(0, 10).forEach(([x, z], i) => {
    const d = Math.hypot(x, z), ux = -x / d, uz = -z / d;
    const px = x + ux * 2.7 - uz * 1.4, pz = z + uz * 2.7 + ux * 1.4;
    for (let k = 0; k < 2 + (i % 2); k++) mesh(pot, clay[k % 2], px + uz * k * 0.5, 0, pz - ux * k * 0.5, root).scale.setScalar(0.75 + rnd(i * 5 + k, 4) * 0.45);
    if (i < 6) { const lx = x + ux * 2.6 + uz * 1.2, lz = z + uz * 2.6 - ux * 1.2; cyl(0.1, 0.16, 0.7, laterite(1, 0.7), lx, 0.35, lz, root); doorLamps.push(lamp(root, lx, 0.7, lz, { s: 1.3, light: false, seed: i + 11 })); }
  });
  hay(root, -17.5, 0, -2.5, 1); hay(root, -19.5, 0, -11, 0.8); hay(root, 19.5, 0, -17, 0.9);
  bullockCart(root, -13.8, 0, 6.8, 0.7); bullockCart(root, 11, 0, -24, 2.6);
  well(root, -9.2, 0, 9.5);
  bananas(root, [[-17.5, 0, -16, 1.1], [-10, 0, -21, 1], [11.5, 0, -17, 1.2], [20, 0, -9, 1], [-22, 0, 11, 1.1], [-13, 0, 19, 0.9], [20, 0, 14, 1.15], [3.5, 0, -22, 0.95], [-14.8, 0, -7.4, 1]]);
  const wl = [[-12.5, 3.4, 1.5], [10.5, -13.8, -0.4]];
  wl.forEach(([x, z, ry], i) => {
    const c = Math.cos(ry), s = Math.sin(ry);
    for (const d of [-1.8, 1.8]) cyl(0.05, 0.06, 1.85, wood, x + c * d, 0.92, z - s * d, root);
    cyl(0.012, 0.012, 3.6, flat("#c8a86a"), x, 1.78, z, root, { rz: Math.PI / 2, ry });
    ["#e0262e", "#f4c430", "#2a8fd0", "#fbf1dc"].forEach((col, k) => cloth(root, x + c * (-1.2 + k * 0.8), 1.76, z - s * (-1.2 + k * 0.8), ry, 0.66, 0.9 + rnd(k, i) * 0.35, col, { seed: k + i * 4, amp: 0.2 }));
  });
  // old tree with a stone seat
  const tree = new Inst("peepal"); tree.add(-16.5, 0.3, -22.5, 9.5, 0.6); tree.add(19, -0.1, 25, 9, 2); tree.build(root);
  cyl(2.0, 2.15, 0.5, laterite(12, 0.5), -16.5, 0.25, -22.5, root, { seg: 24 });

  // ------------------------------------------------ grain store (open front toward the square)
  const store = new THREE.Group(); store.position.set(STORE.x, 0, STORE.z); store.rotation.y = STORE.ry; root.add(store);
  const FL = 0.22, W = 4.6, D = 3.2, H = 2.55;
  box(W + 0.5, FL, D + 0.7, laterite(5, 0.3), 0, FL / 2, 0.05, store);
  box(W, 0.02, D, grainMat("#9a5c30", { repeat: [3, 2] }), 0, FL + 0.01, 0, store, { cast: false });
  const mud = grainMat("#b9733e");
  box(W, H, 0.22, mud, 0, FL + H / 2, -D / 2 - 0.11, store);
  for (const s of [-1, 1]) { box(0.22, H, D, mud, s * (W / 2 + 0.11), FL + H / 2, 0, store); mesh(new THREE.PlaneGeometry(D, H), jhotiTexture(D, H), s * (W / 2 + 0.225), FL + H / 2, 0, store, { ry: (s * Math.PI) / 2, cast: false }); box(0.34, H, 0.34, wood, s * (W / 2 + 0.06), FL + H / 2, D / 2 + 0.06, store); }
  box(W + 0.7, 0.2, 0.24, wood, 0, FL + H + 0.02, D / 2 + 0.06, store);
  for (const s of [-1, 1]) box(W + 1.5, 0.24, 2.35, thatch, 0, FL + H + 0.56, s * 0.98, store, { rx: s * 0.44 });
  cyl(0.14, 0.14, W + 1.6, flat("#a8742c"), 0, FL + H + 1.08, 0, store, { rz: Math.PI / 2 });
  for (let x = -2.9; x <= 2.95; x += 0.15) box(0.06, 0.22 + rnd(Math.round(x * 20), 3) * 0.14, 0.04, thatch, x, FL + H + 0.02, D / 2 + 0.52, store, { rx: 0.44, cast: false });
  // sacks, jars, bins and a heap of paddy
  const burlap = [grainMat("#c9a060", { weave: true, repeat: [4, 2] }), grainMat("#a87c40", { weave: true, repeat: [4, 2] }), grainMat("#d4b070", { weave: true, repeat: [4, 2] })], tie = flat("#6a3a18", 0.9);
  const sackGeo = new THREE.LatheGeometry(new THREE.SplineCurve([[0, 0], [0.25, 0.02], [0.34, 0.16], [0.34, 0.42], [0.25, 0.62], [0.09, 0.7], [0.12, 0.8], [0.02, 0.82]].map(([a, b]) => new THREE.Vector2(a, b))).getPoints(28), 28);
  const lumpy = [0, 1, 2].map((v) => {
    const geo = sackGeo.clone(), p = geo.attributes.position;
    for (let k = 0; k < p.count; k++) {
      const x = p.getX(k), y = p.getY(k), z = p.getZ(k), a = Math.atan2(z, x);
      const w = 1 + (fbm(Math.cos(a) * 2.2 + v * 7, y * 5 + Math.sin(a) * 2.2) - 0.47) * 0.42 * smooth(0, 0.12, y) + Math.max(0, Math.sin(a * 9 + v)) * 0.09 * smooth(0.45, 0.68, y);
      p.setXYZ(k, x * w, y * (1 - 0.06 * Math.cos(a * 2 + v)), z * w);
    }
    geo.computeVertexNormals(); return geo;
  });
  const sack = (x, y, z, s, i, lean = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.set(0, rnd(i, 7) * 6.28, lean); store.add(g); mesh(lumpy[i % 3], burlap[i % 3], 0, 0, 0, g).scale.set(s, s, s * 0.82); mesh(new THREE.TorusGeometry(0.095 * s, 0.022 * s, 6, 16), tie, 0, 0.7 * s, 0, g, { rx: Math.PI / 2 }); };
  [[-1.9, -1.15, 1.15], [-1.25, -1.2, 1.05], [-0.6, -1.15, 0.95], [-1.95, -0.45, 1.0], [-1.55, -1.18, 0.8, 0.68], [-0.95, -1.2, 0.75, 0.62], [-1.9, 0.3, 0.85], [0.35, -1.2, 1.1]].forEach(([x, z, s, y = 0], i) => sack(x, FL + y, z, s, i, y ? 0.12 : 0));
  for (const [x, z, k] of [[1.25, -1.05, 1.75], [1.95, -0.9, 1.45], [1.9, -0.15, 1.05]]) mesh(pot, clay[k > 1.5 ? 1 : 0], x, FL, z, store).scale.setScalar(k);
  const bin = pbr("thatch_roof_angled", [4, 2], "#e2a94e", 1, { boost: 1.15 });
  cyl(0.42, 0.36, 0.75, bin, -1.78, FL + 0.38, 0.95, store, { seg: 20 }); mesh(new THREE.ConeGeometry(0.4, 0.26, 20), flat("#e8b830", 1), -1.78, FL + 0.86, 0.95, store);
  mesh(new THREE.ConeGeometry(0.55, 0.36, 24), flat("#e8b830", 1), 1.7, FL + 0.18, 0.75, store);
  for (let i = 0; i < 5; i++) { cyl(0.012, 0.012, 0.55, tie, -0.2 + i * 0.28, FL + H - 0.28, -D / 2 + 0.05, store); mesh(new THREE.SphereGeometry(0.09, 8, 6), flat(i % 2 ? "#e8501c" : "#f4b62a"), -0.2 + i * 0.28, FL + H - 0.6, -D / 2 + 0.07, store).scale.y = 1.6; }
  // the drum's hiding nook: straw bed between the sacks
  const straw = flat("#e6bc4a", 1);
  for (let i = 0; i < 46; i++) cyl(0.008, 0.008, 0.34 + rnd(i, 3) * 0.2, straw, -0.12 + (rnd(i, 1) - 0.5) * 0.7, FL + 0.025 + rnd(i, 4) * 0.04, -0.62 + (rnd(i, 2) - 0.5) * 0.4, store, { rz: Math.PI / 2, ry: rnd(i, 5) * 3.1, cast: false });
  const drum = drumProp(); drum.group.position.set(-0.12, FL + 0.255, -0.66); drum.group.rotation.y = -0.24; store.add(drum.group); drum.group.visible = false;
  const holy = glow(store, -0.12, FL + 0.3, -0.5, 1.25, "#ffe48a", 0);
  const holyL = new THREE.PointLight("#ffdc70", 0, 4.5, 1.6); holyL.position.set(-0.12, FL + 0.6, -0.35); store.add(holyL);
  const hang = new THREE.Group(); hang.position.set(0.95, FL + H, 0.35); store.add(hang);
  cyl(0.008, 0.008, 0.5, tie, 0, -0.25, 0, hang);
  lamp(hang, 0, -0.66, 0, { s: 1.1, light: false, seed: 3 });
  swing(root, hang, 0.05, 1.7, 2);
  const storeL = new THREE.PointLight("#ffb866", 2, 6.5, 1.5); storeL.position.set(0.6, FL + 1.7, 0.7); store.add(storeL);
  store.updateMatrixWorld(true);
  const toWorld = (x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(store.matrixWorld).toArray().map((v) => +v.toFixed(2));

  // ------------------------------------------------ shrine, tulsi and lamps
  const shrine = new THREE.Group(); shrine.position.set(10.2, 0, -6.4); shrine.rotation.y = -0.85; root.add(shrine);
  box(2.9, 0.36, 2.9, laterite(3, 0.4), 0, 0.18, 0, shrine); box(2.4, 0.18, 2.4, cap, 0, 0.45, 0, shrine);
  box(1.8, 1.55, 1.6, flat("#f2a23c", 0.85), 0, 1.3, -0.15, shrine);
  box(0.82, 1.1, 0.1, flat("#3a1608"), 0, 1.09, 0.67, shrine);
  for (const s of [-1, 1]) box(0.17, 1.3, 0.17, flat("#c4312a"), s * 0.55, 1.19, 0.72, shrine);
  box(1.5, 0.16, 0.2, flat("#c4312a"), 0, 1.84, 0.72, shrine); box(2.15, 0.18, 1.95, flat("#fbf1dc"), 0, 2.16, -0.15, shrine);
  const spire = new THREE.LatheGeometry([[0.85, 0], [0.8, 0.28], [0.7, 0.56], [0.55, 0.82], [0.38, 1.02], [0.24, 1.14], [0, 1.15]].map(([r, y]) => new THREE.Vector2(r, y)), 16);
  mesh(spire, flat("#e0562a", 0.85), 0, 2.24, -0.15, shrine);
  for (let k = 1; k < 4; k++) mesh(new THREE.TorusGeometry(0.84 - k * k * 0.045, 0.045, 6, 24), flat("#fbf1dc"), 0, 2.24 + k * 0.28, -0.15, shrine, { rx: Math.PI / 2 });
  mesh(new THREE.SphereGeometry(0.36, 16, 10), flat("#fbf1dc"), 0, 3.42, -0.15, shrine).scale.y = 0.4;
  mesh(new THREE.SphereGeometry(0.15, 12, 10), gold(), 0, 3.65, -0.15, shrine);
  cyl(0.018, 0.018, 1.0, wood, 0, 4.1, -0.15, shrine); flag(shrine, 0, 4.4, -0.15, "#e8301c", 0.65);
  for (let i = 0; i < 17; i++) { const u = i / 16; mesh(new THREE.SphereGeometry(0.07, 10, 8), flat(i % 2 ? "#ffb11f" : "#f5731f"), -0.7 + u * 1.4, 1.92 - Math.sin(u * Math.PI) * 0.16, 0.84, shrine, { cast: false }); }
  const shrineGlow = lamp(shrine, 0, 0.56, 0.82, { s: 1.2, light: true, power: 5, seed: 5 });
  diyas(shrine, [[-1.0, 0.37, 1.3, 1], [-0.55, 0.37, 1.34, 1], [0.55, 0.37, 1.34, 1], [1.0, 0.37, 1.3, 1], [-0.9, 0.55, 0.95, 0.8], [0.9, 0.55, 0.95, 0.8]], { seed: 133 });
  const tulsi = new THREE.Group(); tulsi.position.set(7.2, 0, -8.6); tulsi.rotation.y = -0.7; root.add(tulsi);
  box(0.75, 0.7, 0.75, flat("#e8742a"), 0, 0.35, 0, tulsi); box(0.92, 0.14, 0.92, flat("#fbf1dc"), 0, 0.77, 0, tulsi); box(0.86, 0.12, 0.86, flat("#c4312a"), 0, 0.06, 0, tulsi);
  blades(tulsi, [[0, 0.82, 0, 1], [0.12, 0.82, 0.08, 0.8], [-0.12, 0.82, -0.06, 0.85]], { blades: 16, h: 0.45, w: 0.035, spread: 0.18, base: "#2a6a1a", tip: "#6ac436", head: { n: 6, color: "#7a3a8a" }, amp: 0.1, seed: 21 });
  diyas(tulsi, [[0, 0.84, 0.36, 0.8]], { seed: 137 });

  // ------------------------------------------------ pond
  const ring = [];
  for (let i = 0; i < 46; i++) { const a = (i / 46) * 6.283, x = POND[0] + Math.cos(a) * (POND[2] + 0.4), z = POND[1] + (Math.sin(a) * (POND[2] + 0.4)) / 1.15; if (Math.cos(a) < -0.86) continue; ring.push([x, -0.28, z, 0.18 + rnd(i, 5) * 0.2]); }
  boulders(root, ring);
  for (let k = 0; k < 4; k++) box(0.62, 0.2, 3.4 - k * 0.2, laterite(3, 0.4), POND[0] - POND[2] - 0.5 + k * 0.55, -0.1 - k * 0.19, POND[1], root);
  const sedge = [];
  for (let i = 0; i < 240; i++) { const a = rnd(i, 61) * 6.283, d = POND[2] - 0.4 + rnd(i, 62) * 1.7, x = POND[0] + Math.cos(a) * d, z = POND[1] + (Math.sin(a) * d) / 1.15; if (Math.cos(a) < -0.6) continue; sedge.push([x, height(x, z) - 0.05, z, 0.6 + rnd(i, 63) * 0.8]); }
  blades(root, sedge, { blades: 11, h: 0.75, w: 0.024, spread: 0.22, base: "#2f6a14", tip: "#a8d83a", amp: 0.16, seed: 11 });
  const pads = [];
  for (let i = 0; i < 34; i++) { const a = rnd(i, 71) * 6.283, d = 1.6 + rnd(i, 72) * 2.9; pads.push([POND[0] + Math.cos(a) * d, POND[1] + (Math.sin(a) * d) / 1.15, 0.5 + rnd(i, 73) * 0.55]); }
  lilies(root, pads, { y: WATER });
  ducks(root, { n: 5, cx: POND[0] - 0.5, cz: POND[1], rx: 2.8, rz: 2.2, y: WATER });
  fish(root, [[POND[0] + 2, POND[1] - 1.5], [POND[0] - 2, POND[1] + 2]], { y: WATER, period: 7 });
  ripples(root, 10, { at: [POND[0], WATER + 0.012, POND[1]], box: [7, 5.5], max: 0.55 });
  egrets(root, { n: 2, cx: POND[0] + 3.6, cz: POND[1] + 1, rx: 0.5, rz: 1.4, y: WATER - 0.22 });

  // ------------------------------------------------ planting
  palms(root, [[-18, 0, -9, 10], [-12.5, 0, -20, 11.5], [12, 0, -22, 10.5], [19.5, 0, -7.5, 9], [21.5, 0, 10, 11], [18, 0, 0.5, 8], [-25, 0, 2, 12], [-21, 0, 19, 10], [4, 0, -26, 9], [-28, 0, -14, 11], [28, 0, -12, 12], [27, 0, 27, 10], [-29, 0, 30, 11], [14, 0, 16, 9.5], [-1.5, 0, 30, 10], [30, 0, -27, 9], [-30, 0, -27, 10]]);
  const outPalms = [];
  for (let i = 0; i < 70; i++) { const x = -95 + rnd(i, 91) * 190, z = -40 - rnd(i, 92) * 55; outPalms.push([x, height(x, z) - 0.1, z, 8 + rnd(i, 93) * 6]); }
  palms(root, outPalms);
  scatterTrees(root, 900, (i, r) => { const x = -170 + r(1) * 340, z = -170 + r(2) * 340; return Math.abs(x) < 38 && z > -36 && z < 40 ? null : [x, z]; }, height, ["mango", "peepal", "island"], [5, 11], 9);
  shrubs(root, 260, (i, r) => { const x = -32 + r(1) * 64, z = -29 + r(2) * 63; return Math.hypot(x, z) < 20 || pondD(x, z) < 8 ? null : [x, z]; }, height, 41, "shrub", [0.45, 1.1]);
  const tufts = [], flowers = [];
  for (let i = 0; i < 2600; i++) {
    const x = -28 + rnd(i, 101) * 56, z = -26 + rnd(i, 102) * 52, r = Math.hypot(x, z * 1.1);
    if (r < 10.5 || pondD(x, z) < POND[2] + 1.4 || (Math.abs(x) < 3.2 && z < 0) || Math.hypot(x - STORE.x, z - STORE.z) < 3.8 || Math.hypot(x - 10.2, z + 6.4) < 2.6) continue;
    (i % 11 ? tufts : flowers).push([x, -0.03, z, 0.5 + rnd(i, 103) * 0.9]);
  }
  blades(root, tufts, { blades: 9, h: 0.32, w: 0.02, spread: 0.18, base: "#357a10", tip: "#b4e234", amp: 0.2, seed: 5 });
  blades(root, flowers, { blades: 6, h: 0.3, w: 0.02, spread: 0.16, base: "#357a10", tip: "#8ac42a", head: { n: 5, color: "#ff5a3a" }, amp: 0.16, seed: 9 });

  // ------------------------------------------------ animals, smoke, air
  cow(root, -13.5, 0, 10.5, 2.4, { color: "#f1e9da", seed: 1 });
  cow(root, 8.8, 0, -13.5, -0.9, { color: "#b9743a", patch: "#f1e9da", seed: 2 });
  cow(root, -17, 0, -5.8, 1.0, { color: "#d9c4a0", lying: true, seed: 3 });
  hens(root, { n: 5, cx: -7.5, cz: 5.5, rx: 1.4, rz: 1.5 });
  hens(root, { n: 6, cx: 5, cz: -13.5, rx: 2, rz: 1.4, seed: 38 });
  const smokes = [[-13.5, -14, 0], [7, -18.5, 1], [-19, 5.5, 2]].map(([x, z, i]) => smoke(root, 18, { at: [x, 3.3, z], radius: 0.2, height: 6, size: 0.5, grow: 1.8, color: "#d8d4d0", opacity: 0.34, rate: 0.12, drift: 3, seed: 171 + i }));
  const birds = [
    flock(root, { n: 13, at: [0, 13, -40], spread: 2.2, speed: 0.4, size: 0.5, color: "#35c44a", mode: "pass", span: 110, flapRate: 12 }),
    flock(root, { n: 7, at: [14, 12, -26], r: [13, 9], speed: 0.3, size: 0.45, color: "#26222a", seed: 17 }),
    flock(root, { n: 9, at: [-18, 22, -50], r: [20, 14], speed: 0.18, size: 1.0, color: "#f4f4ee", seed: 23 }),
  ];
  const flies = [
    butterflies(root, { n: 5, at: [7.4, 1.1, -8.4], r: 1.1 }),
    butterflies(root, { n: 6, at: [8.6, 0.6, 5], r: 1.6, color: ["#2ac0ff", "#ffd21f"], seed: 27 }),
  ];
  motes(root, 80, { at: [0, 1.8, -1], box: [16, 3.5, 14] });
  motes(root, 40, { at: [STORE.x, 1.4, STORE.z], box: [3, 2, 3], color: "#ffd890", seed: 77 });
  fireflies(root, 150, { at: [14, 1.1, 8], box: [18, 2.2, 16], seed: 43 });
  fireflies(root, 120, { at: [-17, 1.2, 10], box: [14, 2.4, 22], seed: 47 });
  fireflies(root, 80, { at: [0, 1.4, -23], box: [30, 2.4, 8], seed: 53 });

  // ------------------------------------------------ rain and puddles
  const rain = makeRain(root, { n: 3000, y: 0 });
  rain.lamps([9.7, 0.9, -5.8], toWorld(0.95, 1.7, 0.6));
  const puddleMat = new THREE.MeshStandardMaterial({ color: "#6a6a66", roughness: 0.05, metalness: 0.75, transparent: true, opacity: 0, depthWrite: false, alphaMap: puddleAlpha() });
  const PUD = [[-3.8, 2.6, 1.3], [3.4, 3.4, 0.9], [5.6, -1.8, 1.5], [-5.2, -6.2, 1.1], [1.2, -9.5, 1.8], [-1.5, 7.5, 1.4], [7.5, 2.2, 0.8], [-8.5, 3.2, 0.9]];
  const puddles = PUD.map(([x, z, r], i) => {
    const g = new THREE.CircleGeometry(r, 40), p = g.attributes.position;
    for (let k = 1; k < p.count; k++) { const a = Math.atan2(p.getY(k), p.getX(k)), w = 0.72 + 0.5 * fbm(Math.cos(a) * 2 + i * 3, Math.sin(a) * 2); p.setXY(k, p.getX(k) * w, p.getY(k) * w * 0.7); }
    return mesh(g, puddleMat, x, 0.012, z, root, { rx: -Math.PI / 2, cast: false });
  });
  const drops = PUD.map(([x, z, r], i) => ripples(root, 6, { at: [x, 0.022, z], box: [r * 1.2, r * 0.8], max: 0.22, rate: 1.5, color: "#e4f0ff", opacity: 0.6, seed: 200 + i }));

  // ------------------------------------------------ controls
  let N = 0, R = 0, DK = 0, shown = false;
  const NIGHTP = { zenith: "#060c2e", horizon: "#2a4a86", ground: "#1c1a30", sun: "#a4c0ff", sunI: 1.55, hemiS: "#6a86c4", hemiG: "#3a282c", hemiI: 1.15, fog: "#1c3058", near: 70, far: 480, clouds: 0.25, dir: [0.34, 0.6, 0.55], env: 0.12, stars: 1, disc: "#eaf2ff", exposure: 1.03, tint: "#bccbf2", fill: "#b0c4f8", fillI: 0.75 };
  const RAINDAY = { zenith: "#1f4668", horizon: "#6c9cb4", ground: "#5a5040", sun: "#cfe0f0", sunI: 1.25, hemiS: "#a8c8e8", hemiG: "#6a5034", hemiI: 1.5, fog: "#5f8aa4", near: 45, far: 300, clouds: 1, stars: 0, env: 0.35, exposure: 1.0, tint: "#d4e2f0", fill: "#d8e6f4", fillI: 0.9 };
  const RAINNIGHT = { zenith: "#08122a", horizon: "#223c60", ground: "#161824", sun: "#8aa8e0", sunI: 1.05, hemiS: "#54709c", hemiG: "#302428", hemiI: 1.2, fog: "#182c48", near: 35, far: 260, clouds: 1, stars: 0.5, env: 0.18, exposure: 1.04, tint: "#aebfe4", fill: "#9cb4e0", fillI: 0.8 };
  const apply = () => {
    if (N <= 0 && R <= 0) { set.preset_override = null; set.sunSkyNow = null; return; }
    let p = mixPreset("day", NIGHTP, N);
    if (R > 0) p = mixPreset(p, mixPreset(RAINDAY, RAINNIGHT, N), R);
    p.finish = N > 0.5 ? "night" : "day";
    set.preset_override = p;
    set.sunSkyNow = p.stars >= 0.55 ? [-0.3, 0.34, -0.89] : null;
  };
  control(root, (t) => {
    rain.set(R);
    WIND.value = 1 + 1.4 * R;
    puddleMat.opacity = 0.8 * smooth(0.05, 0.7, R);
    puddles.forEach((p) => (p.visible = R > 0.05));
    drops.forEach((d) => (d.visible = R > 0.05));
    const dry = R < 0.35;
    birds.forEach((b) => (b.visible = dry && N < 0.7));
    flies.forEach((b) => (b.visible = dry && N < 0.5));
    smokes.forEach((s) => (s.visible = R < 0.8));
    const pulse = 0.88 + 0.12 * Math.sin(t * 2.1);
    holy.visible = DK > 0.001; holy.material.opacity = 0.32 * DK * pulse; holy.scale.setScalar(1.25 * (0.8 + 0.2 * DK) * pulse);
    drum.clay.emissiveIntensity = 0.22 * DK * pulse; holyL.intensity = 2.4 * DK * pulse;
    storeL.intensity = lerp(1.6, 5.5, N) * (0.9 + 0.06 * Math.sin(t * 9.7) + 0.04 * Math.sin(t * 21));
  });
  const set = {
    root, preset: "day", preset_override: null, shadowSize: 24, height, drum: drum.group, lamps: [shrineGlow, ...doorLamps],
    anchors: {
      stage: [0, 0, 0], stageR: 4.2, store: toWorld(0.55, FL, 0.45), storeFront: toWorld(0.2, 0, 3.0), drumSpot: toWorld(-0.12, FL + 0.26, -0.66),
      shrine: [10.2, 0, -6.4], shrineFront: [7.8, 0, -4.2], pondEdge: [7.8, 0, 6.5], gate: [0, 0, -28.5], gateOutside: [0, 0, -36], water: WATER,
    },
    // night(k): 0 day .. 1 moonlit night with lamps and fireflies
    night(k) { N = clamp(k); apply(); },
    // rain(k): monsoon rain, overcast sky, stronger wind, puddles
    rain(k) { R = clamp(k); apply(); },
    // drum(show, glow): the hidden mridanga in the grain store, with an optional soft glow inside it
    drum(show = true, glowK = 0) { shown = !!show; DK = shown ? clamp(glowK) : 0; drum.group.visible = shown; },
    // gate(k): 1 open, 0 shut
    gate(k) { setGate(k); },
    reset() { N = R = DK = 0; shown = false; drum.group.visible = false; setGate(1); apply(); },
  };
  set.reset();
  return set;
}
