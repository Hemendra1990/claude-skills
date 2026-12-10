// road_march: a wide dirt road through paddy country, long enough for elephants and an army column.
// Road along z (|x| < 5.2), clear shoulders for onlookers (|x| 5.2 .. 9.5), fields and villages beyond |x| 10.
import * as THREE from "three";
import { terrain, palms, flag, lamp, mesh, box, cyl, pbr, flat, rnd, clamp, smooth, fbm, Inst, T, TIME } from "../world/kit.js";
import { blades, bananas, egrets, cow, hens, flock, butterflies, fireflies, motes, smoke, cloth, ticker, control, swing, pigeons, part, solid, ball, rod, limb } from "../world/alive.js";
import { scatterTrees, shrubs, boulders, mountains } from "./common.js";

const BANDS = [10, 23, 38, 55];
const VILLAGES = [[-25, -10, -36, -6], [10, 25, 6, 34], [10, 24, -66, -44], [-25, -10, 40, 62], [10, 20, -28, -16]];
const inVillage = (x, z) => VILLAGES.some(([x0, x1, z0, z1]) => x >= x0 && x <= x1 && z >= z0 && z <= z1);
const ROW = 11;
const mod = (a, n) => ((a % n) + n) % n;
// which kind of field: 0 green paddy, 1 golden paddy, 2 flooded with seedlings
const fieldKind = (x, z) => { const side = x < 0 ? 0 : 1, band = BANDS.findIndex((b, i) => Math.abs(x) >= b && Math.abs(x) < (BANDS[i + 1] ?? 1e9)), row = Math.floor(z / ROW); const r = rnd(row * 7 + band * 13 + side * 31, 5); return r < 0.5 ? 0 : r < 0.76 ? 1 : 2; };

export function hay(parent, x, y, z, s = 1) {
  const m = pbr("thatch_roof_angled", [3, 1], "#ffd36a", 1, { boost: 1.2 });
  cyl(1.1 * s, 0.95 * s, 1.3 * s, m, x, y + 0.65 * s, z, parent, { seg: 18 });
  mesh(new THREE.ConeGeometry(1.35 * s, 1.1 * s, 18), m, x, y + 1.82 * s, z, parent);
  cyl(0.05, 0.05, 0.5, pbr("rough_wood", 1, "#7a4a22"), x, y + 2.5 * s, z, parent);
}
export function bullockCart(parent, x, y, z, ry = 0) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g);
  const wood = pbr("rough_wood", 1, "#a86a34", 0.8, { boost: 1.3 }), dark = flat("#4a2a14");
  box(2.3, 0.14, 1.3, wood, 0, 0.85, 0, g);
  for (const s of [-1, 1]) {
    box(2.3, 0.36, 0.07, wood, 0, 1.08, s * 0.63, g);
    mesh(new THREE.TorusGeometry(0.62, 0.07, 8, 28), dark, -0.2, 0.69, s * 0.82, g);
    for (let k = 0; k < 6; k++) box(0.07, 1.2, 0.05, wood, -0.2, 0.69, s * 0.82, g, { rz: (k * Math.PI) / 6 });
    cyl(0.11, 0.11, 0.22, dark, -0.2, 0.69, s * 0.82, g, { rx: Math.PI / 2 });
  }
  box(2.2, 0.1, 0.1, wood, 2.0, 0.68, 0, g, { rz: -0.22 });
  box(0.12, 0.1, 1.4, wood, 3.0, 0.46, 0, g);
  return g;
}
export function well(parent, x, y, z) {
  const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g);
  const stone = pbr("large_sandstone_blocks", [3, 1], "#f2c090", 0.95, { boost: 1.9, side: THREE.DoubleSide }), wood = pbr("rough_wood", 1, "#8a5528");
  cyl(0.95, 1.0, 0.8, stone, 0, 0.4, 0, g, { seg: 24 });
  mesh(new THREE.TorusGeometry(0.95, 0.09, 8, 32), flat("#b3352a"), 0, 0.82, 0, g, { rx: Math.PI / 2 });
  mesh(new THREE.CircleGeometry(0.86, 24), new THREE.MeshStandardMaterial({ color: "#1a4a5a", roughness: 0.1, metalness: 0.5 }), 0, 0.72, 0, g, { rx: -Math.PI / 2 });
  for (const s of [-1, 1]) cyl(0.07, 0.09, 2.2, wood, s * 1.0, 1.1, 0, g);
  box(2.3, 0.12, 0.12, wood, 0, 2.2, 0, g);
  const hang = new THREE.Group(); hang.position.set(0.2, 2.15, 0); g.add(hang);
  cyl(0.012, 0.012, 0.9, flat("#c8a86a"), 0, -0.45, 0, hang);
  mesh(new THREE.SphereGeometry(0.17, 14, 10), flat("#c4663a", 0.7), 0, -1.02, 0, hang);
  swing(parent, hang, 0.05, 1.6, x);
  return g;
}

export function road_march() {
  const root = new THREE.Group();
  const height = (x, z) => {
    const ax = Math.abs(x);
    if (ax < 9.4 || inVillage(x, z)) return 0;
    if (ax > 57) return -0.18 * (1 - smooth(57, 62, ax)) + smooth(60, 90, ax) * (fbm(x * 0.03, z * 0.03) - 0.35) * 2.5;
    let h = -0.18;
    for (const b of BANDS) if (Math.abs(ax - b) < 0.7) h = 0.06;
    if (mod(z, ROW) < 0.7 || mod(z, ROW) > ROW - 0.35) h = 0.06;
    return h * smooth(9.4, 10, ax);
  };
  const paint = (x, z, y) => {
    const ax = Math.abs(x);
    if (ax < 5.2) { const rut = Math.max(0, 1 - Math.abs(ax - 1.5) / 0.55); return { dirt: clamp(0.55 + fbm(x * 0.6, z * 0.09) * 0.4 - rut * 0.5), mud: rut * 0.12, wet: rut * 0.18, slopeRock: 0 }; }
    if (ax < 9.4) return { grass: smooth(5.2, 7.5, ax + (fbm(x * 0.4, z * 0.4) - 0.5) * 2.4) * 0.85, dirt: 0.25, slopeRock: 0 };
    if (inVillage(x, z)) return { dirt: 0.55, grass: 0.15, slopeRock: 0 };
    if (ax > 57) return { grass: 0.85, slopeRock: 0 };
    return y > -0.05 ? { grass: 0.5, dirt: 0.35, slopeRock: 0 } : { mud: 0.35, grass: 0.45, wet: 0.35, slopeRock: 0 };
  };
  root.add(terrain({ w: 150, d: 260, sx: 250, sz: 400, cz: -20, height, paint }));
  const mt = mountains(230, 390, 48, 5);
  const farH = (x, z) => (Math.abs(x) < 70 && z > -145 && z < 105 ? -1.2 : mt(x, z) - 0.05);
  root.add(terrain({ w: 900, d: 900, sx: 180, sz: 180, height: farH, paint: (x, z, y) => (y > 8 ? { grass: 0.7, slopeRock: 1 } : { grass: 0.8, dry: 0.15 }) }));

  // paddy: instanced clumps in chunks (so off-screen ones are culled); flooded plots get a reflective sheet
  const chunks = new Map();
  const push = (kind, x, z, s) => { const key = `${kind}|${x < 0 ? 0 : 1}|${Math.floor(z / 45)}`; (chunks.get(key) || chunks.set(key, []).get(key)).push([x, -0.19, z, s]); };
  let n = 0;
  for (const side of [-1, 1]) for (let ax = 10.9; ax < 54; ) {
    const near = ax < 24, step = near ? 0.62 : 1.15;
    for (let z = -140; z < 100; ) {
      const zz = z + (rnd(n, 1) - 0.5) * 0.3, x = side * (ax + (rnd(n, 2) - 0.5) * 0.3); n++;
      const close = zz > -55 && zz < 45;
      z += close ? step : Math.max(step, 1.25);
      if (inVillage(x, zz) || height(x, zz) > -0.1 || mod(zz, ROW) < 1.0 || mod(zz, ROW) > ROW - 0.6 || BANDS.some((b) => Math.abs(ax - b) < 0.95)) continue;
      const kind = fieldKind(x, zz);
      if (kind === 2 && rnd(n, 3) < 0.65) continue;
      push(kind, x, zz, (kind === 2 ? 0.55 : 0.85 + rnd(n, 4) * 0.35) * (near && close ? 1 : 1.3));
    }
    ax += near ? step : 1.15;
  }
  const LOOK = [{ base: "#2c7a10", tip: "#b9ee2a" }, { base: "#7a8a14", tip: "#ffd428" }, { base: "#2c7a10", tip: "#a8e83a" }];
  let c = 0;
  for (const [key, list] of chunks) { const k = +key[0]; blades(root, list, { blades: 9, h: 0.62, w: 0.024, spread: 0.24, ...LOOK[k], amp: 0.2, seed: 3 + (c++ % 3) }); }
  const waterN = T.water_n.clone(); waterN.wrapS = waterN.wrapT = THREE.RepeatWrapping; waterN.repeat.set(3, 3); waterN.needsUpdate = true;
  const flooded = new THREE.MeshStandardMaterial({ color: "#3f8ca6", roughness: 0.06, metalness: 0.65, normalMap: waterN, normalScale: new THREE.Vector2(0.22, 0.22), envMapIntensity: 1 });
  for (const side of [-1, 1]) for (let b = 0; b < BANDS.length - 1; b++) for (let row = -13; row < 9; row++) {
    const x0 = BANDS[b] + 0.7, x1 = BANDS[b + 1] - 0.7, z0 = row * ROW + 0.7, z1 = (row + 1) * ROW - 0.35, cx = (side * (x0 + x1)) / 2, cz = (z0 + z1) / 2;
    if (fieldKind(cx, cz) !== 2 || inVillage(cx, cz) || inVillage(side * x0, z0) || inVillage(side * x1, z1)) continue;
    mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), flooded, cx, -0.085, cz, root, { rx: -Math.PI / 2, cast: false });
  }
  ticker(root, (t) => waterN.offset.set(t * 0.012, t * 0.021));

  // road-edge grass and flowers (never on the road or in the onlooker lane's inner half)
  const verge = [], flowers = [];
  for (let i = 0; i < 2200; i++) {
    const side = rnd(i, 61) < 0.5 ? -1 : 1, x = side * (8.3 + rnd(i, 62) * 2.2), z = -110 + rnd(i, 63) * 180;
    (i % 9 ? verge : flowers).push([x, height(x, z) - 0.03, z, 0.6 + rnd(i, 64) * 0.9]);
  }
  blades(root, verge, { blades: 9, h: 0.34, w: 0.02, spread: 0.18, base: "#3a7a10", tip: "#c4e63a", amp: 0.2, seed: 7 });
  blades(root, flowers, { blades: 6, h: 0.3, w: 0.02, spread: 0.16, base: "#3a7a10", tip: "#8ac42a", head: { n: 5, color: "#ffb11f" }, amp: 0.16, seed: 9 });
  boulders(root, Array.from({ length: 24 }, (_, i) => { const side = i % 2 ? 1 : -1, x = side * (8.8 + rnd(i, 71) * 1.4), z = -100 + rnd(i, 72) * 165; return [x, -0.12, z, 0.25 + rnd(i, 73) * 0.4]; }));

  // villages: thatched mud houses facing the road, yards with pots, hay, washing, banana plants
  const huts = [new Inst("hut"), new Inst("hut", { tint: "#ffc9a0" }), new Inst("hut", { tint: "#f4ffd8" })];
  const HUTS = [
    [-15.5, -30, 4.0], [-19.5, -21, 3.6], [-15, -12.5, 3.7], [-22, -33, 3.4],
    [15.5, 11, 3.8], [20, 20, 4.2], [14.8, 29, 3.6], [16, -52, 3.9], [19.5, -61, 3.5], [-15, 47, 3.8], [-19, 56, 3.6],
  ];
  HUTS.forEach(([x, z, h], i) => huts[i % 3].add(x, 0, z, h, (x < 0 ? Math.PI / 2 : -Math.PI / 2) + (rnd(i, 81) - 0.5) * 0.35));
  huts.forEach((h) => h.build(root));
  hay(root, -22, 0, -14, 1); hay(root, -23, 0, -9.4, 0.75); hay(root, 22, 0, 11, 1.1); hay(root, 21, 0, -47, 0.9);
  bullockCart(root, 12.4, 0, 18.5, 1.9); bullockCart(root, -13, 0, -22.5, 0.5);
  well(root, -12.6, 0, -17.5);
  const pot = new THREE.LatheGeometry([[0, 0], [0.18, 0.02], [0.28, 0.2], [0.23, 0.4], [0.11, 0.48], [0.16, 0.55]].map(([a, b]) => new THREE.Vector2(a, b)), 16);
  HUTS.forEach(([x, z], i) => { const dx = x < 0 ? 2.9 : -2.9; for (let k = 0; k < 2 + (i % 2); k++) mesh(pot, flat(k % 2 ? "#c4663a" : "#a84a28", 0.75), x + dx, 0, z + 1.7 + k * 0.55 + rnd(i + k, 3) * 0.2, root).scale.setScalar(0.8 + rnd(i * 5 + k, 4) * 0.4); });
  const wood = pbr("rough_wood", 1, "#8a5528");
  [[-12.2, -27, 0], [12.4, 24, 0], [-12, 52, 0]].forEach(([x, z], i) => {
    for (const dz of [-1.7, 1.7]) cyl(0.05, 0.06, 1.8, wood, x, 0.9, z + dz, root);
    cyl(0.012, 0.012, 3.4, flat("#c8a86a"), x, 1.72, z, root, { rx: Math.PI / 2 });
    ["#e0262e", "#f4c430", "#2a8fd0", "#fbf1dc"].forEach((col, k) => cloth(root, x, 1.72, z - 1.2 + k * 0.8, Math.PI / 2, 0.66, 0.95 + rnd(k, i) * 0.3, col, { seed: k + i * 4, amp: 0.2 }));
  });
  bananas(root, [[-11.6, 0, -32.5, 1], [-24, 0, -26, 1.2], [-23.6, 0, -18, 1], [11.5, 0, 7.8, 1.1], [23.4, 0, 27, 1.2], [11.2, 0, 33, 0.9], [22, 0, -55, 1.1], [-23, 0, 44, 1.1]]);
  // the big peepal with a stone seat, and a wayside shrine with its flag and lamp
  const stone = pbr("large_sandstone_blocks", [3, 1], "#f2c090", 0.95, { boost: 1.8 });
  const tree = new Inst("peepal"); tree.add(15, 0.3, -22, 10.5, 0.4); tree.build(root);
  cyl(2.2, 2.35, 0.55, stone, 15, 0.27, -22, root, { seg: 24 });
  const shrine = new THREE.Group(); shrine.position.set(-12.2, 0, 4.5); shrine.rotation.y = Math.PI / 2; root.add(shrine);
  box(1.8, 0.4, 1.8, stone, 0, 0.2, 0, shrine); box(1.25, 1.25, 1.25, flat("#e8742a"), 0, 1.02, 0, shrine); box(0.6, 0.8, 0.1, flat("#3a1a0e"), 0, 0.85, 0.62, shrine);
  for (let k = 0; k < 4; k++) box(1.45 - k * 0.32, 0.18, 1.45 - k * 0.32, k % 2 ? flat("#fbf1dc") : flat("#c4312a"), 0, 1.74 + k * 0.18, 0, shrine);
  flag(shrine, 0, 2.9, 0, "#f5731f", 0.7); cyl(0.025, 0.025, 1.0, wood, 0, 2.75, 0, shrine);
  const shrineLamp = lamp(shrine, 0, 0.42, 0.8, { s: 1, light: true, power: 3, seed: 2 });

  // palms on the bunds and in the villages, shade trees farther off
  const pl = [];
  for (let i = 0; i < 170; i++) {
    const side = i % 2 ? 1 : -1;
    const x = side * (i < 46 ? BANDS[1] + (rnd(i, 91) - 0.5) * 0.8 : i < 76 ? 10.4 + (rnd(i, 91) - 0.5) * 0.3 : 38 + rnd(i, 91) * 40);
    const z = -135 + rnd(i, 92) * 225;
    if (i >= 46 && i < 76 && (Math.abs(z) < 22 || rnd(i, 93) < 0.4)) continue;
    pl.push([x, Math.max(0, height(x, z)) - 0.05, z, 7 + rnd(i, 94) * 5]);
  }
  pl.push([-24, 0, -30, 11], [-23.5, 0, -11, 9.5], [23.5, 0, 31, 11], [24, 0, 8, 10], [-11, 0, -7.5, 8.5], [11.2, 0, -46, 10]);
  palms(root, pl);
  scatterTrees(root, 900, (i, r) => { const side = r(0) < 0.5 ? -1 : 1, x = side * (58 + r(1) * 170), z = -300 + r(2) * 520; return [x, z]; }, (x, z) => (Math.abs(x) < 70 && z > -145 && z < 105 ? height(x, z) : farH(x, z)), ["mango", "peepal", "island"], [6, 12]);
  scatterTrees(root, 260, (i, r) => [-55 + r(1) * 110, -300 + r(2) * 155], farH, ["mango", "peepal"], [6, 11], 31);
  scatterTrees(root, 160, (i, r) => [-55 + r(1) * 110, 108 + r(2) * 120], farH, ["mango", "peepal"], [6, 11], 37);
  shrubs(root, 340, (i, r) => { const side = r(0) < 0.5 ? -1 : 1, x = side * (9.9 + r(1) * 0.8), z = -100 + r(2) * 165; return inVillage(x, z) ? null : [x, z]; }, height, 41, "shrub", [0.45, 0.9]);

  // scarecrow
  const crow = new THREE.Group(); crow.position.set(-17, -0.18, 12); crow.rotation.y = 1.2; root.add(crow);
  cyl(0.05, 0.06, 1.9, wood, 0, 0.95, 0, crow); box(1.5, 0.08, 0.08, wood, 0, 1.45, 0, crow);
  mesh(new THREE.SphereGeometry(0.24, 14, 10), flat("#2c1c14"), 0, 2.05, 0, crow); mesh(new THREE.SphereGeometry(0.06, 8, 6), flat("#fbf4e4"), -0.08, 2.1, 0.22, crow); mesh(new THREE.SphereGeometry(0.06, 8, 6), flat("#fbf4e4"), 0.08, 2.1, 0.22, crow);
  mesh(new THREE.ConeGeometry(0.36, 0.2, 14), flat("#e8a21f"), 0, 2.3, 0, crow);
  cloth(crow, 0, 1.5, 0.06, 0, 0.9, 0.85, "#c4312a", { seed: 9, amp: 0.18 });

  // animals and air
  cow(root, -12.4, 0, -8.8, 2.3, { color: "#f1e9da", seed: 1 });
  cow(root, -21, 0, -27.5, 0.4, { color: "#b9743a", patch: "#f1e9da", seed: 2 });
  cow(root, 12.2, 0, -19.5, -1.9, { color: "#d9c4a0", lying: true, seed: 3 });
  cow(root, 13.5, 0, 13.5, -2.2, { color: "#5a3c2c", seed: 4 });
  hens(root, { n: 6, cx: -12.4, cz: -33, rx: 1.4, rz: 2 });
  hens(root, { n: 5, cx: 12, cz: 31.5, rx: 1.2, rz: 1.8, seed: 38 });
  egrets(root, { n: 4, cx: -15, cz: 5, rx: 3, rz: 2.5, y: -0.19 });
  egrets(root, { n: 3, cx: 17, cz: -8, rx: 3, rz: 2.5, y: -0.19, seed: 47 });
  egrets(root, { n: 3, cx: 30, cz: 16, rx: 4, rz: 3, y: -0.19, seed: 48 });
  flock(root, { n: 15, at: [0, 13, -45], spread: 2.2, speed: 0.4, size: 0.5, color: "#35c44a", mode: "pass", span: 130, flapRate: 12 });
  flock(root, { n: 6, at: [-20, 30, -60], r: [22, 18], speed: 0.14, size: 1.3, color: "#4a2a1a", beat: 0, flapRate: 3.5, seed: 14 });
  flock(root, { n: 8, at: [30, 9, -25], r: [10, 8], speed: 0.4, size: 0.4, color: "#26222a", seed: 17 });
  butterflies(root, { n: 7, at: [-9, 0.8, 2], r: 1.2 });
  butterflies(root, { n: 7, at: [9, 0.8, -6], r: 1.2, seed: 27 });
  motes(root, 90, { at: [0, 2, 0], box: [16, 4, 24] });
  fireflies(root, 140, { at: [-14, 1.0, -4], box: [10, 2, 44], seed: 43 });
  fireflies(root, 140, { at: [14, 1.0, -4], box: [10, 2, 44], seed: 47 });
  for (const [x, z, i] of [[-15.5, -30, 0], [20, 20, 1], [16, -52, 2]]) smoke(root, 18, { at: [x, 3.4, z], radius: 0.2, height: 6, size: 0.5, grow: 1.8, color: "#d8d4d0", opacity: 0.35, rate: 0.12, drift: 3, seed: 171 + i });

  // road dust kicked up by a column
  const dust = smoke(root, 150, { at: [0, 0.1, 0], radius: 1, height: 2.2, size: 1.0, grow: 2.2, color: "#e8c48c", opacity: 0.34, rate: 0.22, drift: 1.6, seed: 301, k: 0 });
  // spread the puffs along the road instead of in one disc
  dust.material.vertexShader = dust.material.vertexShader.replace("vec3 P = uAt + vec3(cos(a) * r, life * uH * (0.8 + 0.35 * seed.y), sin(a) * r);", "vec3 P = uAt + vec3((seed.z - 0.5) * 8.5, life * uH * (0.8 + 0.35 * seed.y), (seed.w - 0.5) * uR);");
  dust.material.vertexShader = dust.material.vertexShader.replace("mvPosition = viewMatrix", "P.y = max(P.y, S * 0.5); mvPosition = viewMatrix");
  let dk = 0, dz = 0, len = 30;
  control(root, () => { dust.visible = dk > 0.001; const u = dust.material.uniforms; u.uK.value = dk; u.uAt.value.set(0, 0.1, dz); u.uR.value = len; });
  const set = {
    root, preset: "day", shadowSize: 30, height, lamps: [shrineLamp],
    anchors: { stage: [0, 0, 0], stageR: 5, road: { x0: -5.2, x1: 5.2, z0: -125, z1: 85 }, onlookersL: [-7.4, 0, 0], onlookersR: [7.4, 0, 0], shrine: [-12.2, 0, 4.5], banyan: [15, 0.55, -22], villageL: [-12, 0, -20], villageR: [12, 0, 20] },
    // dust(k, z, length): dust over the road, centred at z, stretched `length` metres along it
    dust(k, z = 0, length = 30) { dk = clamp(k); dz = z; len = length; },
    reset() { dk = 0; dz = 0; len = 30; },
  };
  return set;
}
