// Royal courts, Ganesha shrine, 1881 theatre stage, palm-leaf scribe veranda.
import * as THREE from "three";
import { model, terrain, lamp, particles, palms, mesh, box, cyl, pbr, flat, gold, rnd, flagPole, glow, house } from "../world/kit.js";
import { Crowd } from "../cast/actor.js";
import { scatterTrees, shrubs } from "./common.js";

function court(name, ground, extra) {
  const root = new THREE.Group();
  root.add(terrain({ w: 400, d: 400, sx: 60, sz: 60, height: () => -0.65, paint: () => ground }));
  const m = model(name, { scale: 1, ground: false }); root.add(m);
  m.traverse((o) => { if (o.isMesh && /sky|treeline|grass|front_/.test(o.name)) o.visible = false; });
  palms(root, [[-22, -0.6, -4, 12], [23, -0.6, 0, 11], [-26, -0.6, -20, 13], [27, -0.6, -22, 12], [-18, -0.6, 14, 10]]);
  scatterTrees(root, 130, (i, r) => { const x = -150 + r(1) * 300, z = -30 - r(2) * 140; return Math.abs(x) < 24 && z > -40 ? null : [x, z]; }, () => -0.6);
  const lamps = [[-3.4, -4.2], [3.4, -4.2], [-6.6, 1.5], [6.6, 1.5]].map(([x, z], i) => { cyl(0.07, 0.22, 1.3, gold(), x, 0.65, z, root); return lamp(root, x, 1.3, z, { s: 1.4, light: i < 2, power: 7, seed: i * 3 }); });
  extra?.(root);
  return { root, preset: "day", preset_override: { sun: "#ffdcae", dir: [0.4, 0.55, 0.75] }, fillI: 1.0, shadowSize: 14, lamps, anchors: { throne: [0, 0.7, -5.1], floor: 0.0 } };
}
export const puri_court = () => court("courtPuri", { grass: 0.7, dirt: 0.2 }, (root) => {
  const red = flat("#a8242c"), g = gold();
  box(1.7, 0.45, 1.2, red, 0, 0.95, -5.5, root); box(1.8, 2.4, 0.25, red, 0, 2.2, -6.05, root); box(2.0, 0.18, 0.3, g, 0, 3.45, -6.05, root);
  for (const s of [-1, 1]) { box(0.22, 0.75, 1.2, g, s * 0.95, 1.35, -5.5, root); mesh(new THREE.SphereGeometry(0.17, 12, 10), g, s * 0.95, 3.65, -6.05, root); }
});
export const kanchi_court = () => court("courtKanchi", { dirt: 0.8 }, (root) => {
  const green = flat("#1f6a52"), g = gold();
  box(2.0, 0.5, 1.25, green, 0, 0.95, -5.5, root); box(2.1, 2.6, 0.25, green, 0, 2.3, -6.05, root);
  mesh(new THREE.TorusGeometry(1.15, 0.14, 10, 28, Math.PI), g, 0, 3.55, -5.98, root);
  for (const s of [-1, 1]) { box(0.26, 0.8, 1.25, g, s * 1.1, 1.38, -5.5, root); }
});

export function ganesha_shrine() {
  const root = new THREE.Group();
  root.add(terrain({ w: 200, d: 200, sx: 40, sz: 40, paint: () => ({ dirt: 0.5 }) }));
  const floor = pbr("large_sandstone_blocks", [6, 6], "#d8ac84", 0.95, { boost: 1.5 }), stone = pbr("large_sandstone_blocks", [4, 2], "#caa078", 0.95, { boost: 1.5 });
  box(20, 0.2, 16, floor, 0, 0.0, 0, root);
  box(22, 6.5, 0.8, stone, 0, 3.2, -5.2, root); for (let x = -10; x <= 10; x += 1.25) box(0.7, 0.55, 0.9, stone, x, 6.75, -5.2, root);
  const s = model("shrine", { h: 4.4 }); s.position.set(0, 0.1, -2.6); root.add(s);
  const lamps = [lamp(root, -1.25, 0.12, -0.6, { s: 1.3, light: true, power: 8, seed: 2 }), lamp(root, 1.25, 0.12, -0.6, { s: 1.3, light: true, power: 8, seed: 6 })];
  for (let x = -7; x <= 7; x += 2.2) if (Math.abs(x) > 3) lamp(root, x, 0.12, -4.4, { s: 1.1, seed: x });
  const temple = model("temple", { h: 34 }); temple.position.set(-9, 0, -42); root.add(temple);
  palms(root, [[10, 0, -9, 11], [-14, 0, -8, 10], [14, 0, -18, 12]]);
  particles(root, 120, { box: [5, 4, 3], at: [0, 0.2, -0.8], speed: [0, 0.18, 0], size: 0.03, shape: "ember", additive: true, color: "#ffc060", swirl: 0.25 });
  return { root, preset: "dusk", fillI: 0.9, shadowSize: 12, lamps, anchors: { idol: [0, 1.7, -2.6] } };
}

function backdropTexture() {
  const c = document.createElement("canvas"); c.width = 1600; c.height = 900; const g = c.getContext("2d");
  const sky = g.createLinearGradient(0, 0, 0, 700); sky.addColorStop(0, "#27408f"); sky.addColorStop(0.7, "#f29a58"); sky.addColorStop(1, "#ffd79a");
  g.fillStyle = sky; g.fillRect(0, 0, 1600, 900);
  g.fillStyle = "#ffe08a"; g.beginPath(); g.arc(1180, 430, 90, 0, 7); g.fill();
  const hill = (y, col, a) => { g.fillStyle = col; g.beginPath(); g.moveTo(0, 900); for (let x = 0; x <= 1600; x += 80) g.lineTo(x, y - Math.abs(Math.sin(x * 0.006 + a)) * 120); g.lineTo(1600, 900); g.fill(); };
  hill(640, "#6b4a86", 1); hill(720, "#3f6a58", 2.4); hill(800, "#2d4a34", 4);
  g.strokeStyle = "#2a1a14"; g.lineWidth = 6;
  for (const [x, w, h] of [[260, 220, 420], [470, 150, 300], [1000, 170, 330]]) { g.fillStyle = "#e9cfa0"; g.beginPath(); g.moveTo(x - w / 2, 780); g.quadraticCurveTo(x - w * 0.4, 780 - h * 0.7, x - w * 0.14, 780 - h); g.lineTo(x + w * 0.14, 780 - h); g.quadraticCurveTo(x + w * 0.4, 780 - h * 0.7, x + w / 2, 780); g.closePath(); g.fill(); g.stroke(); for (let y = 780 - h + 40; y < 780; y += 40) { g.beginPath(); g.moveTo(x - w * 0.36, y); g.lineTo(x + w * 0.36, y); g.stroke(); } g.fillStyle = "#d9342b"; g.fillRect(x - 4, 780 - h - 60, 8, 60); g.fillRect(x + 4, 780 - h - 60, 60, 30); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
export function theatre_cuttack() {
  const root = new THREE.Group();
  const wood = pbr("rough_wood", [6, 3], "#a8693a", 0.65, { boost: 1.5 }), dark = flat("#2a1611"), red = new THREE.MeshStandardMaterial({ color: "#9e1b26", roughness: 0.75, side: THREE.DoubleSide });
  box(60, 0.2, 60, flat("#3a241a"), 0, -1.35, 0, root);
  box(13, 1.2, 6.4, wood, 0, -0.6, -2, root); box(13.2, 0.18, 0.2, gold(), 0, -0.06, 1.2, root);
  mesh(new THREE.PlaneGeometry(12, 6.8), new THREE.MeshStandardMaterial({ map: backdropTexture(), roughness: 0.95 }), 0, 3.4, -4.9, root, { cast: false });
  const curtain = (x, w) => { const geo = new THREE.PlaneGeometry(w, 7.4, 60, 1); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 9) * 0.14); geo.computeVertexNormals(); mesh(geo, red, x, 3.5, 0.9, root); };
  curtain(-6.4, 2.6); curtain(6.4, 2.6);
  const v = new THREE.PlaneGeometry(15.6, 1.5, 90, 1); { const p = v.attributes.position; for (let i = 0; i < p.count; i++) { p.setZ(i, Math.sin(p.getX(i) * 8) * 0.12); if (p.getY(i) < 0) p.setY(i, -0.75 + Math.abs(Math.sin(p.getX(i) * 2.2)) * 0.4); } v.computeVertexNormals(); }
  mesh(v, red, 0, 6.7, 1.0, root);
  for (const s of [-1, 1]) { box(0.5, 8.4, 0.5, gold(), s * 7.8, 3.0, 1.0, root); box(3, 8.4, 0.4, dark, s * 9.4, 3.0, 0.6, root); }
  box(17, 1.1, 0.5, dark, 0, 7.7, 0.9, root);
  const lamps = []; for (let x = -5; x <= 5; x += 1.25) lamps.push(lamp(root, x, 0.0, 0.9, { s: 0.9, light: Math.abs(x) === 2.5, power: 8, seed: x * 2 }));
  const members = []; for (let r = 0; r < 6; r++) for (let x = -9; x <= 9; x += 0.92) members.push({ x: x + (r % 2) * 0.4 + (rnd(r * 31 + x * 7, 1) - 0.5) * 0.3, y: -2.15 - r * 0.05, z: 3.2 + r * 1.15, mode: "back" });
  const crowd = new Crowd("town", members, { height: 1.6 }); root.add(crowd.mesh);
  return { root, preset: "interior", preset_override: { dir: [0.2, 0.7, 0.7] }, fillI: 1.5, shadowSize: 10, lamps, crowds: [crowd], reset: () => { crowd.mesh.visible = true; }, tick: (t) => crowd.update(t), anchors: { stage: 0 } };
}

export function scribe_veranda() {
  const root = new THREE.Group();
  root.add(terrain({ w: 300, d: 300, sx: 60, sz: 60, paint: (x, z) => (Math.hypot(x, z) < 8 ? { dirt: 0.6 } : { grass: 0.8 }) }));
  const wall = pbr("clay_plaster", 3, "#ffe2b0", 0.92, { boost: 2.2 }), floor = pbr("clay_plaster", [4, 2], "#bb9472", 0.9, { boost: 1.3 }), wood = pbr("rough_wood", 1, "#8a5530", 0.75, { boost: 1.4 }), white = flat("#e2d4ba"), red = flat("#a8342a"), leaf = flat("#dcb774", 0.85);
  box(9, 0.45, 4.6, floor, 0, 0.22, -1.2, root);
  box(5.2, 3.8, 0.35, wall, -2.4, 2.3, -3.45, root); box(5.3, 0.45, 0.4, red, -2.4, 0.68, -3.43, root);
  box(3.8, 1.0, 0.3, wall, 2.5, 0.9, -3.45, root); box(3.9, 0.14, 0.45, white, 2.5, 1.45, -3.45, root);
  for (let k = 0; k < 9; k++) { // chalk jhoti flowers along the top of the wall
    for (let i = 0; i < 7; i++) {
      const a = (i / 6) * Math.PI * 2, r = i === 6 ? 0 : 0.095;
      const dot = mesh(new THREE.SphereGeometry(i === 6 ? 0.04 : 0.034, 8, 6), white, -4.6 + k * 0.55 + Math.cos(a) * r, 3.55 + Math.sin(a) * r, -3.27, root, { cast: false });
      dot.scale.z = 0.25;
    }
  }
  for (const x of [-4.2, 4.2]) { cyl(0.14, 0.18, 3.2, wood, x, 2.0, 0.7, root); box(0.5, 0.16, 0.5, wood, x, 3.66, 0.7, root); }
  box(10, 0.24, 5.6, pbr("thatch_roof_angled", [5, 2], "#d9a95e", 1), 0, 4.3, -1.0, root, { rx: 0.12 });
  // low writing desk with a palm-leaf bundle, ink pot and lamp
  box(1.5, 0.1, 0.7, wood, 0.55, 0.92, -0.9, root); for (const [x, z] of [[-0.1, -1.18], [1.2, -1.18], [-0.1, -0.62], [1.2, -0.62]]) box(0.09, 0.42, 0.09, wood, x, 0.66, z, root);
  const stack = new THREE.Group(); stack.position.set(0.5, 0.99, -0.92); root.add(stack);
  for (let k = 0; k < 7; k++) box(0.72, 0.016, 0.14, leaf, rnd(k, 2) * 0.03, k * 0.018, 0, stack, { ry: rnd(k, 3) * 0.05 });
  cyl(0.07, 0.1, 0.14, flat("#2c2020"), 1.1, 1.04, -0.75, root);
  const d = lamp(root, -0.05, 0.97, -1.05, { s: 0.65, light: true, power: 1.6, seed: 4 });
  // shelves of stored pothi bundles
  for (let r = 0; r < 3; r++) { box(2.4, 0.08, 0.42, wood, -3.2, 1.6 + r * 0.62, -3.1, root); for (let k = 0; k < 5; k++) { const x = -4.15 + k * 0.48; box(0.4, 0.2 + rnd(r * 7 + k, 1) * 0.14, 0.3, leaf, x, 1.77 + r * 0.62, -3.08, root); box(0.05, 0.36, 0.32, red, x, 1.8 + r * 0.62, -3.07, root); } }
  const pot = new THREE.LatheGeometry([[0, 0], [0.22, 0.02], [0.34, 0.25], [0.28, 0.48], [0.14, 0.56], [0.19, 0.64]].map(([a, b]) => new THREE.Vector2(a, b)), 18);
  mesh(pot, flat("#b5552f", 0.7), 3.6, 0.45, -2.4, root);
  palms(root, [[6.5, 0, -9, 11], [11, 0, -6, 9], [-10, 0, -9, 12], [4, 0, -17, 12], [15, 0, -18, 10]]);
  scatterTrees(root, 170, (j, r) => { const x = -110 + r(1) * 220, z = -14 - r(2) * 110; return [x, z]; });
  house(root, 11, 0, -22, -0.2, { i: 4 }); house(root, -14, 0, -26, 0.2, { i: 6 });
  shrubs(root, 450, (j, r) => { const x = -14 + r(1) * 28, z = 1.6 + r(2) * 11; return Math.abs(x) < 4 ? null : [x, z]; });
  return { root, preset: "day", preset_override: { sun: "#ffe6c2", dir: [0.5, 0.55, 0.65], horizon: "#ffe0bc", hemiS: "#d4e2ff", hemiG: "#9a7a58", sunI: 2.6 }, reset: () => { d.visible = true; stack.visible = true; }, fillI: 0.85, shadowSize: 12, lamps: [d], leaves: stack, anchors: { floor: 0.45, desk: [0.55, 0.97, -0.9] } };
}

// 1950s scholar's study: big desk, inscription rubbings, lamp, shelves of books
function rubbingTexture(seed) {
  const c = document.createElement("canvas"); c.width = 512; c.height = 360; const g = c.getContext("2d");
  g.fillStyle = "#e9dfc6"; g.fillRect(0, 0, 512, 360);
  g.fillStyle = "#33302b"; g.fillRect(24, 22, 464, 316);
  const words = ["ଶ୍ରୀ", "ଗଜପତି", "ପୁରୁଷୋତ୍ତମ", "ଦେବ", "ବିଜୟ", "ଉଦୟଗିରି", "ସମ୍ବତ", "ରାଜା", "ଆଜ୍ଞା", "ଭୂମି", "ଦାନ"];
  g.font = '600 26px "Noto Sans Oriya"'; g.fillStyle = "#e6dcc2";
  for (let y = 56; y < 336; y += 34) { let x = 40; let i = Math.floor(y + seed * 7); while (x < 430) { const w = words[(i = (i * 5 + 3) % words.length)]; g.fillText(w, x, y); x += g.measureText(w).width + 16; } }
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(230,220,196,${rnd(i, seed) * 0.35})`; g.fillRect(24 + rnd(i, seed + 1) * 464, 22 + rnd(i, seed + 2) * 316, 3, 3); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export function historian_study() {
  const root = new THREE.Group();
  const floor = pbr("rough_wood", [5, 5], "#8a5a36", 0.7, { boost: 1.4 }), wall = pbr("clay_plaster", 3, "#c4ecd8", 0.92, { boost: 2.1 }), wood = pbr("rough_wood", [2, 1], "#6e3f22", 0.6, { boost: 1.35 });
  box(16, 0.2, 12, floor, 0, -0.1, 0, root);
  box(16, 6, 0.3, wall, 0, 3, -3.6, root);
  // window with evening sky
  box(2.4, 2.2, 0.1, new THREE.MeshBasicMaterial({ color: "#7fa6d8" }), 3.4, 2.9, -3.43, root);
  for (const x of [-1.2, 0, 1.2]) box(0.1, 2.3, 0.16, wood, 3.4 + x, 2.9, -3.4, root); for (const y of [-1.1, 0, 1.1]) box(2.5, 0.1, 0.16, wood, 3.4, 2.9 + y, -3.4, root);
  // book shelves
  const cols = ["#8a2432", "#1f5f4a", "#27407a", "#a8741f", "#5a3a28"];
  for (let r = 0; r < 4; r++) {
    box(4.2, 0.08, 0.5, wood, -3.3, 1.0 + r * 0.75, -3.2, root);
    let x = -5.3, i = 0;
    while (x < -1.4) { const w = 0.09 + rnd(r * 40 + i, 1) * 0.12, h = 0.4 + rnd(r * 40 + i, 2) * 0.22; box(w, h, 0.34, flat(cols[Math.floor(rnd(r * 40 + i, 3) * cols.length)]), x + w / 2, 1.04 + r * 0.75 + h / 2, -3.2, root); x += w + 0.02; i++; }
  }
  // desk, rubbings, lamp, ink, framed map
  box(3.6, 0.12, 1.5, wood, 0.2, 0.9, -0.6, root);
  for (const [x, z] of [[-1.5, -1.25], [1.9, -1.25], [-1.5, 0.05], [1.9, 0.05]]) box(0.12, 0.9, 0.12, wood, x, 0.45, z, root);
  const sheets = [];
  for (const [x, z, ry, s] of [[-0.75, -0.45, 0.12, 1], [0.25, -0.35, -0.06, 2], [1.15, -0.7, 0.18, 3], [-0.2, -0.95, -0.2, 4]]) {
    const m = mesh(new THREE.PlaneGeometry(1.0, 0.7), new THREE.MeshStandardMaterial({ map: rubbingTexture(s), roughness: 0.95 }), x, 0.97 + s * 0.003, z, root, { rx: -Math.PI / 2 });
    m.rotation.z = ry; sheets.push(m);
  }
  cyl(0.2, 0.26, 0.08, gold(), -1.35, 1.0, -0.95, root); cyl(0.03, 0.03, 0.55, gold(), -1.35, 1.3, -0.95, root);
  mesh(new THREE.ConeGeometry(0.32, 0.3, 20, 1, true), new THREE.MeshStandardMaterial({ color: "#2f6a45", side: THREE.DoubleSide, roughness: 0.4 }), -1.35, 1.66, -0.95, root);
  const l = lamp(root, -1.35, 1.38, -0.95, { s: 0.7, light: true, power: 7, seed: 2 });
  cyl(0.08, 0.1, 0.14, flat("#1c2a52"), 1.6, 1.04, -0.25, root);
  for (let i = 0; i < 3; i++) box(0.55 - i * 0.05, 0.09, 0.4, flat(cols[i]), 1.45, 1.0 + i * 0.095, -1.05, root, { ry: i * 0.12 });
  return { root, preset: "interior", fillI: 1.5, shadowSize: 8, lamps: [l], sheets, anchors: { desk: [0.2, 0.96, -0.6] } };
}
