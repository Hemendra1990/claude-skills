// Open country: Chilika shore, war plain with camp, hill fort, Manikapatna excavation.
import * as THREE from "three";
import { terrain, water, house, tent, flagPole, lamp, particles, palms, mesh, box, cyl, pbr, flat, gold, rnd, smooth, fbm, ridged, lerp } from "../world/kit.js";
import { scatterTrees, shrubs, boat, boulders, mountains } from "./common.js";

// lake lies at z < SHORE; the army road runs along x at z ~ 2; village to the left, hills across the water
const SHORE = -9;
export function shore_chilika() {
  const root = new THREE.Group();
  const height = (x, z) => {
    const edge = SHORE + Math.sin(x * 0.05) * 2.2 + fbm(x * 0.09, 3) * 2;
    if (z > edge) return Math.max(0, smooth(14, 60, z)) * fbm(x * 0.03, z * 0.03) * 4 + smooth(edge, edge + 3, z) * 0.25 - 0.05;
    const far = smooth(-200, -330, z); // hills across the lake
    return lerp(-2.2 * smooth(edge, edge - 6, z), ridged(x * 0.012, z * 0.012, 5) * 52, far);
  };
  const paint = (x, z, y) => (z < -190 ? { grass: 0.85, slopeRock: 1 } : z < SHORE + 4 ? { wet: smooth(SHORE + 3, SHORE - 1, z), dirt: 0.2 } : z < 6 ? { dirt: 0.3 * fbm(x * 0.2, z * 0.2) * 2 } : { grass: smooth(6, 14, z) * 0.9, dry: 0.1 });
  root.add(terrain({ w: 800, d: 800, sx: 240, sz: 240, cz: -120, height, paint }));
  const lake = water(800, 330, 0.02, { color: "#0b6478", cz: -170, size: 2, distortion: 1.6 }); root.add(lake);
  const boats = [boat(root, -14, 0.0, -17, 0.4, 1, "#f0e2c0"), boat(root, 19, 0.0, -34, -0.3, 1.1, "#d9552f"), boat(root, 4, 0.0, -62, 0.1, 1, "#f0e2c0"), boat(root, -40, 0, -85, 0.2, 1.2, "#e8a02f"), boat(root, 9, 0.0, -11.2, 0.15, 0.8)];
  [[-24, -3, 0.5], [-32, 4, 0.9], [-20, 10, 1.2], [-40, -4, 0.3], [27, 11, -1.1], [38, 3, -0.8]].forEach(([x, z, ry], i) => house(root, x, height(x, z), z, ry, { i: i + 1, w: 5.5, h: 2.7, d: 4, thatch: true }));
  const pl = []; for (let i = 0; i < 90; i++) { const x = -110 + rnd(i, 1) * 220, z = -5 + rnd(i, 2) * 50; if (Math.abs(x) < 16 && z < 8) continue; if (z > 6 && x > -52 && x < 40) continue; pl.push([x, height(x, z) - 0.1, z, 7 + rnd(i, 3) * 6]); }
  palms(root, pl);
  scatterTrees(root, 500, (i, r) => { const x = -200 + r(1) * 400, z = 10 + r(2) * 160; return Math.abs(x) < 42 && z < 26 ? null : [x, z]; }, height);
  scatterTrees(root, 700, (i, r) => [-350 + r(1) * 700, -230 - r(2) * 160], height, ["mango", "peepal"], [7, 11], 17);
  shrubs(root, 900, (i, r) => { const x = -45 + r(1) * 90, z = 5 + r(2) * 18; return Math.abs(x) < 18 && z < 15 ? null : [x, z]; }, height);
  shrubs(root, 260, (i, r) => [-40 + r(1) * 80, SHORE + 0.2 + r(2) * 1.6], height, 21, "grass", [0.5, 1.1]);
  boulders(root, [[13, 0, -8, 0.9], [-9, 0, -8.5, 0.6], [24, 0, -7, 1.4]]);
  const birds = new THREE.Group(); root.add(birds);
  const wing = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(0.9, 0.12), new THREE.Vector2(0.45, 0.28)]);
  const flock = []; for (let i = 0; i < 46; i++) { const b = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: i % 3 ? "#ffffff" : "#ff9db0", side: THREE.DoubleSide }); for (const s of [-1, 1]) { const w = mesh(new THREE.ShapeGeometry(wing), m, 0, 0, 0, b, { cast: false }); w.rotation.x = -Math.PI / 2; w.scale.x = s; } birds.add(b); flock.push(b); }
  return {
    root, preset: "dawn", preset_override: { dir: [-0.5, 0.55, 0.52], horizon: "#ffd2a0", fog: "#eac9b4", zenith: "#4a7fd0", sun: "#ffd199", sunI: 3.3, hemiS: "#cfdcff", hemiG: "#b08658", hemiI: 1.45, exposure: 1.02, tint: "#fff7ec" }, sunSky: [-0.65, 0.12, -0.75], fillI: 1.1, shadowSize: 22, fogNear: 140, fogFar: 900, boats, height,
    anchors: { road: 2, shore: SHORE },
    reset: ((base) => () => boats.forEach((b, i) => { b.position.x = base[i][0]; b.position.z = base[i][1]; }))(boats.map((b) => [b.position.x, b.position.z])),
    tick: (t) => {
      lake.userData.tick(t);
      boats.forEach((b, i) => { b.position.y = Math.sin(t * 1.3 + i * 2) * 0.05; b.rotation.z = Math.sin(t * 0.9 + i) * 0.025; });
      flock.forEach((b, i) => { const x = ((rnd(i, 1) * 90 + t * (2.2 + rnd(i, 4))) % 110) - 55; b.position.set(x, 4 + rnd(i, 2) * 9 + Math.sin(t + i) * 0.4, -22 - rnd(i, 3) * 40); b.children.forEach((w, k) => { w.rotation.y = (k ? 1 : -1) * Math.sin(t * 9 + i) * 0.6; }); b.scale.setScalar(0.65); });
    },
  };
}

export function war_plain() {
  const root = new THREE.Group();
  const mt = mountains(120, 300, 70, 3);
  const height = (x, z) => mt(x, z) + (fbm(x * 0.025, z * 0.025) - 0.45) * 1.6 * smooth(6, 30, Math.abs(x));
  const paint = (x, z, y) => (y > 14 ? { grass: 0.55, slopeRock: 1 } : Math.abs(x) < 11 ? { dirt: 0.7 + fbm(x * 0.2, z * 0.2) * 0.3 } : { dry: 0.75, grass: fbm(x * 0.03, z * 0.03) * 0.5 });
  root.add(terrain({ w: 900, d: 900, sx: 220, sz: 220, height, paint }));
  const camp = new THREE.Group(); root.add(camp);
  [[-30, -22, 3.2], [-40, -6, 2.6], [-27, 8, 2.4], [-45, -34, 3.4], [-33, 24, 2.8], [31, -30, 2.8], [41, -12, 3.2], [29, 6, 2.2], [47, 18, 3]].forEach(([x, z, r], i) => tent(camp, x, height(x, z), z, r, ["#c8342c", "#e8a21f", "#2e7f5a", "#c8342c"][i % 4]));
  for (let i = 0; i < 10; i++) flagPole(camp, (i % 2 ? 1 : -1) * (19 + rnd(i, 1) * 6), height(20, -40 + i * 9), -44 + i * 9, 6.5, i % 3 ? "#f5731f" : "#d9342b", 1.4);
  const lamps = [[-22, -14], [23, -6], [-24, 17], [26, 22]].map(([x, z], i) => { cyl(0.12, 0.2, 1.1, pbr("rough_wood", 1, "#6a4020"), x, height(x, z) + 0.55, z, root); return lamp(root, x, height(x, z) + 1.1, z, { s: 3, light: i < 2, power: 30, seed: i }); });
  scatterTrees(root, 900, (i, r) => { const x = -300 + r(1) * 600, z = -300 + r(2) * 600; return Math.abs(x) < 55 && Math.abs(z) < 90 ? null : [x, z]; }, height);
  shrubs(root, 900, (i, r) => { const x = -60 + r(1) * 120, z = -60 + r(2) * 120; return Math.abs(x) < 12 ? null : [x, z]; }, height);
  boulders(root, Array.from({ length: 26 }, (_, i) => { const x = (rnd(i, 1) < 0.5 ? -1 : 1) * (22 + rnd(i, 2) * 70), z = -90 + rnd(i, 3) * 180; return [x, height(x, z) - 0.2, z, 0.8 + rnd(i, 4) * 3]; }));
  const dust = particles(root, 240, { box: [34, 5, 60], at: [0, 0, 0], speed: [1.2, 0.2, 0], size: 0.55, shape: "dust", opacity: 0.17, color: "#e8c79a", swirl: 0.8 });
  return { root, preset: "day", shadowSize: 40, camp, lamps, dust, height, reset: () => { camp.visible = true; dust.visible = true; } };
}

export function fort_hill() {
  const root = new THREE.Group();
  const HZ = -95;
  const hill = (x, z) => { const d = Math.hypot(x * 0.82, z - HZ); const top = 34; return d < 28 ? top + fbm(x * 0.1, z * 0.1) * 0.8 : top * Math.pow(1 - smooth(28, 78, d), 1.25) + (d < 90 ? ridged(x * 0.05, z * 0.05) * 5 * smooth(28, 40, d) * (1 - smooth(60, 90, d)) : 0); };
  const mt = mountains(190, 380, 60, 8);
  const height = (x, z) => hill(x, z) + mt(x, z);
  root.add(terrain({ w: 900, d: 900, sx: 260, sz: 260, height, paint: (x, z, y) => (y > 3 ? { grass: 0.7, dry: 0.2, slopeRock: 1 } : { dry: 0.7, dirt: Math.abs(x) < 9 && z > -40 ? 1 : 0.15 }) }));
  const stone = pbr("large_sandstone_blocks", [2, 1], "#e0b890", 0.95, { boost: 1.5 }), dark = flat("#2a1a12");
  const fort = new THREE.Group(); fort.position.set(0, 34.2, HZ); root.add(fort);
  const N = 14, R = 26;
  for (let i = 0; i < N; i++) {
    const a = (i / N) * Math.PI * 2, b = ((i + 1) / N) * Math.PI * 2;
    const p = [Math.sin(a) * R * 1.2, Math.cos(a) * R], q = [Math.sin(b) * R * 1.2, Math.cos(b) * R];
    const mx = (p[0] + q[0]) / 2, mz = (p[1] + q[1]) / 2, len = Math.hypot(q[0] - p[0], q[1] - p[1]), ry = Math.atan2(-(q[1] - p[1]), q[0] - p[0]);
    box(len + 0.5, 5.4, 2.0, stone, mx, 1.7, mz, fort, { ry });
    for (let k = -len / 2 + 0.8; k < len / 2; k += 1.7) box(0.9, 0.9, 2.1, stone, mx + Math.cos(ry) * k, 4.85, mz - Math.sin(ry) * k, fort, { ry });
    cyl(2.2, 2.6, 8, stone, p[0], 2.6, p[1], fort, { seg: 12 }); cyl(2.5, 2.2, 1, stone, p[0], 7.0, p[1], fort, { seg: 12 });
    flagPole(fort, p[0], 7.4, p[1], 4, "#6d2b8f", 1.5);
  }
  box(7, 6.5, 2.6, stone, 0, 2.3, R, fort); box(3.2, 4.4, 2.7, dark, 0, 1.3, R + 0.05, fort);
  box(13, 8, 10, stone, 4, 3, -4, fort); box(7, 5, 6, stone, 4, 9.4, -4, fort); flagPole(fort, 4, 11.9, -4, 6, "#6d2b8f", 2.6);
  scatterTrees(root, 1200, (i, r) => { const x = -260 + r(1) * 520, z = -300 + r(2) * 380; const d = Math.hypot(x * 0.82, z - HZ); return d < 34 || (Math.abs(x) < 22 && z > -50) ? null : [x, z]; }, height, ["mango", "peepal"], [4, 7]);
  boulders(root, Array.from({ length: 60 }, (_, i) => { const a = rnd(i, 1) * 6.28, d = 30 + rnd(i, 2) * 40; const x = Math.sin(a) * d * 1.2, z = HZ + Math.cos(a) * d; return [x, height(x, z) - 0.8, z, 1 + rnd(i, 3) * 4]; }));
  return { root, preset: "day", preset_override: { dir: [0.55, 0.45, 0.7] }, shadowSize: 70, height, anchors: { gate: [0, 34, HZ + R], top: [4, 46, HZ - 4] }, fort };
}

// excavation trench on the Chilika coast: pit with visible soil layers, finds, grid strings, sunshade
export function dig_site() {
  const root = new THREE.Group();
  const PW = 5.2, PD = 3.4;
  const height = (x, z) => { if (Math.abs(x) < PW && Math.abs(z) < PD) return -2.6; if (z < -30) return -0.8; return (fbm(x * 0.06, z * 0.06) - 0.5) * 0.5 * smooth(10, 20, Math.hypot(x, z)); };
  root.add(terrain({ w: 300, d: 300, sx: 600, sz: 600, height, paint: (x, z) => (Math.abs(x) < PW + 0.4 && Math.abs(z) < PD + 0.4 ? { dirt: 1, slopeRock: 0 } : Math.hypot(x, z) < 14 ? { slopeRock: 0 } : { grass: smooth(14, 24, Math.hypot(x, z)) * 0.6, slopeRock: 0 }) }));
  const layers = [["#d8b47a", -0.28, 0.56], ["#9a6a44", -0.95, 0.78], ["#5d4636", -1.62, 0.56], ["#b0603f", -2.25, 0.7]];
  for (const [c, y, h] of layers) {
    const m = pbr("dirt", [5, 0.5], c, 1, { boost: 1.5 });
    box(PW * 2 + 0.5, h, 0.34, m, 0, y, -PD, root); box(0.34, h, PD * 2, m, -PW, y, 0, root); box(0.34, h, PD * 2, m, PW, y, 0, root);
  }
  for (let i = 0; i < 70; i++) box(0.12 + rnd(i, 1) * 0.22, 0.05, 0.05, flat(i % 3 ? "#c4663a" : "#e8dcc4"), -PW + 0.2 + rnd(i, 2) * (PW * 2 - 0.4), -0.7 - rnd(i, 3) * 1.8, -PD + 0.2, root, { rz: rnd(i, 4) * 3 });
  // finds: Roman rouletted ware jar and a Chinese celadon bowl on the pit floor
  const lathe = (pts) => new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a, b)), 30);
  const jar = new THREE.Group(); jar.position.set(-1.5, -2.52, 0.2); root.add(jar);
  mesh(lathe([[0, 0], [0.18, 0.02], [0.42, 0.35], [0.46, 0.7], [0.28, 1.0], [0.13, 1.14], [0.17, 1.3], [0.2, 1.34]]), flat("#b85c34", 0.65, { side: THREE.DoubleSide }), 0, 0, 0, jar);
  for (const y of [0.45, 0.55, 0.65]) mesh(new THREE.TorusGeometry(0.455, 0.012, 6, 40), flat("#6e2f18"), 0, y, 0, jar, { rx: Math.PI / 2 });
  for (const s of [-1, 1]) mesh(new THREE.TorusGeometry(0.17, 0.045, 8, 16, Math.PI), flat("#a24e2b"), s * 0.25, 1.1, 0, jar, { rz: -s * Math.PI / 2 });
  const bowl = new THREE.Group(); bowl.position.set(1.4, -2.52, 0.5); root.add(bowl);
  mesh(lathe([[0, 0.05], [0.2, 0], [0.24, 0.07], [0.52, 0.26], [0.62, 0.42], [0.58, 0.43], [0.45, 0.26], [0, 0.14]]), new THREE.MeshStandardMaterial({ color: "#8fc9a6", roughness: 0.18, metalness: 0.05, side: THREE.DoubleSide }), 0, 0, 0, bowl);
  for (let i = 0; i < 16; i++) mesh(new THREE.CircleGeometry(0.1 + rnd(i, 5) * 0.1, 5), new THREE.MeshStandardMaterial({ color: i % 2 ? "#c4663a" : "#8fc9a6", side: THREE.DoubleSide }), -3.6 + rnd(i, 6) * 7.2, -2.52, -1.6 + rnd(i, 7) * 3.6, root, { rx: -Math.PI / 2 + (rnd(i, 8) - 0.5) * 0.4 });
  const string = flat("#f4efe0"), post = pbr("rough_wood", 1, "#8a5530");
  for (let x = -PW; x <= PW; x += PW / 2) for (const z of [-PD - 0.1, PD + 0.1]) cyl(0.05, 0.05, 0.5, post, x, 0.25, z, root);
  for (const z of [-PD - 0.1, PD + 0.1]) box(PW * 2, 0.015, 0.015, string, 0, 0.46, z, root);
  const canvasM = new THREE.MeshStandardMaterial({ color: "#2f7fb5", roughness: 0.9, side: THREE.DoubleSide });
  for (const [x, z] of [[7, -4], [11, -4], [7, 0], [11, 0]]) cyl(0.07, 0.07, 2.4, post, x, 1.2, z, root);
  mesh(new THREE.PlaneGeometry(5, 5), canvasM, 9, 2.5, -2, root, { rx: -Math.PI / 2 + 0.12 });
  for (let i = 0; i < 6; i++) box(0.6, 0.32, 0.45, pbr("rough_wood", 1, "#c48a52"), 8 + (i % 3) * 0.75, 0.16 + Math.floor(i / 3) * 0.34, -2.4, root);
  const sea = water(600, 240, -0.35, { color: "#0b6478", cz: -152 }); root.add(sea);
  palms(root, [[-12, 0, -9, 10], [-17, 0, -2, 12], [14, 0, -12, 11], [19, 0, -3, 9], [-9, 0, -20, 11], [4, 0, -24, 9]]);
  scatterTrees(root, 300, (i, r) => { const x = -140 + r(1) * 280, z = -24 + r(2) * 160; return Math.hypot(x, z) < 22 ? null : [x, z]; });
  shrubs(root, 500, (i, r) => { const x = -26 + r(1) * 52, z = -22 + r(2) * 40; return Math.abs(x) < 12 && Math.abs(z) < 9 ? null : [x, z]; });
  return { root, preset: "day", preset_override: { dir: [0.25, 0.85, 0.45] }, fillI: 1.0, shadowSize: 12, jar, bowl, anchors: { floor: -2.52 }, reset: () => { jar.visible = true; bowl.visible = true; }, tick: (t) => sea.userData.tick(t) };
}
