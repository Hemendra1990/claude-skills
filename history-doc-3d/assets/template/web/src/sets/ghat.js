// ganga_ghat: a sandy bank of the very wide Ganga, an army camp, and a pyre of dry wood whose fire is controllable.
// River flows toward +x along the far side (water for z < about -9, level y -0.45). Evening by default; night(k) turns it to night.
import * as THREE from "three";
import { terrain, water, tent, flag, lamp, animal, mesh, box, cyl, pbr, flat, gold, rnd, clamp, smooth, fbm, ridged, lerp, glow, mixPreset, palms, Inst, T, TIME } from "../world/kit.js";
import { fire, smoke, embers, blades, egrets, ducks, fish, flock, floaters, fireflies, motes, ripples, mist, diyas, pennants, cloth, ticker, control, swing, noiseTex } from "../world/alive.js";
import { scatterTrees, shrubs, countryBoat, bob, boulders, horse } from "./common.js";

const WATER = -0.45;
const PYRE = [-5.8, 0, -2.6];
const shoreAt = (x) => -8.8 + Math.sin(x * 0.07) * 1.1 + (fbm(x * 0.11, 4) - 0.5) * 1.6;

// wood that can char and glow: returns { material, set(char, glow) }
function emberWood(color) {
  const m = new THREE.MeshStandardMaterial({ map: T.bark_brown_02_d.clone(), normalMap: T.bark_brown_02_n.clone(), color, roughness: 0.95, emissive: "#ff4408", emissiveIntensity: 0, emissiveMap: noiseTex() });
  m.map.repeat.set(1, 2); m.normalMap.repeat.set(1, 2); m.map.needsUpdate = m.normalMap.needsUpdate = true;
  m.onBeforeCompile = (s) => {
    s.uniforms.uT = TIME;
    s.fragmentShader = "uniform float uT;\n" + s.fragmentShader.replace("#include <emissivemap_fragment>", "totalEmissiveRadiance *= smoothstep(0.5, 0.74, texture2D(emissiveMap, vEmissiveMapUv * vec2(1.4, 2.2) + vec2(uT * 0.013, uT * 0.021)).r) * 1.9 + 0.6 * smoothstep(0.55, 0.8, texture2D(emissiveMap, vEmissiveMapUv * 3.0 - vec2(uT * 0.05, 0.0)).g);");
  };
  m.customProgramCacheKey = () => "emberwood";
  return m;
}

export function ganga_ghat() {
  const root = new THREE.Group();
  const height = (x, z) => {
    const s = shoreAt(x);
    if (z > s + 3.2) return smooth(22, 45, z) * (fbm(x * 0.05, z * 0.05) - 0.4) * 1.8;
    return z > s ? lerp(WATER, 0, smooth(s, s + 3.2, z)) : WATER - 1.8 * smooth(s, s - 5, z);
  };
  const paint = (x, z) => {
    const s = shoreAt(x);
    if (z < s + 3.5) return { wet: smooth(s + 2.6, s + 0.4, z), mud: 0.1, slopeRock: 0 };
    if (z > 24 || Math.abs(x) > 42) return { grass: smooth(20, 34, Math.max(z, Math.abs(x) - 18)) * 0.8, dry: 0.2, slopeRock: 0 };
    return { dirt: smooth(6, 14, z) * 0.35 + (fbm(x * 0.25, z * 0.25) - 0.4) * 0.25, slopeRock: 0 };
  };
  root.add(terrain({ w: 260, d: 130, sx: 260, sz: 130, cz: 45, height, paint }));
  const farH = (x, z) => -3.2 + smooth(-178, -196, z) * (3.6 + fbm(x * 0.03, z * 0.03) * 2) + smooth(-245, -330, z) * ridged(x * 0.009, z * 0.009, 5) * 26;
  root.add(terrain({ w: 1100, d: 520, sx: 200, sz: 120, cz: -279, height: farH, paint: (x, z, y) => (y < 1.2 ? { wet: 0.2 } : { grass: 0.8, slopeRock: 0 }) }));
  const river = water(1100, 640, WATER, { color: "#12697a", size: 2.0, distortion: 2.0, cz: -326, flow: [1.1, 0.12], speed: 0.6 }); root.add(river);

  // far bank: trees, ghat steps, little spires and their lamps
  scatterTrees(root, 1100, (i, r) => [-480 + r(1) * 960, -194 - r(2) * 90], farH, ["mango", "peepal", "island"], [7, 13], 3);
  const cream = flat("#e9b878"), terra = flat("#c4542f"), dark = flat("#5a2a1a");
  const farLamps = [];
  // curved Odia / North Indian shikhara: lathe profile, amalaka disc, gold kalash
  const spire = new THREE.LatheGeometry([[1, 0], [0.97, 0.14], [0.92, 0.3], [0.84, 0.46], [0.74, 0.6], [0.62, 0.72], [0.48, 0.82], [0.34, 0.9], [0.27, 0.94], [0, 0.95]].map(([r, y]) => new THREE.Vector2(r, y)), 16);
  const shikhara = (x, y, z, w, h, m) => {
    box(w * 2.2, h * 0.34, w * 2.2, cream, x, y + h * 0.17, z, root);
    box(w * 0.7, h * 0.22, 0.2, dark, x, y + h * 0.12, z + w * 1.12, root);
    mesh(spire, m, x, y + h * 0.34, z, root).scale.set(w, h * 0.66, w);
    for (let k = 1; k < 5; k++) mesh(new THREE.TorusGeometry(w * (1 - k * k * 0.022), 0.14, 6, 20), cream, x, y + h * (0.34 + k * 0.115), z, root, { rx: Math.PI / 2 });
    mesh(new THREE.SphereGeometry(w * 0.46, 14, 8), cream, x, y + h * 0.99, z, root).scale.y = 0.4;
    mesh(new THREE.SphereGeometry(w * 0.18, 10, 8), gold(), x, y + h * 1.06, z, root);
    cyl(0.05, 0.05, 1.8, dark, x, y + h * 1.12, z, root); flag(root, x, y + h * 1.12 + 0.7, z, "#e8501c", 1.3);
  };
  for (const [x, s] of [[-150, 1], [-62, 0.85], [14, 1.1], [96, 0.9], [176, 1]]) {
    const y = farH(x, -190);
    for (let k = 0; k < 5; k++) box(28 - k * 1.6, 0.6, 3, k % 2 ? cream : flat("#d89a62"), x, y - 1.5 + k * 0.6, -183 - k * 1.8, root);
    shikhara(x, y + 1, -194, 3.1 * s, 17 * s, terra);
    shikhara(x - 9, y + 1, -193, 1.9 * s, 9.5 * s, flat("#e8a24a"));
    for (const dx of [7.5, 11.5]) { box(3.4, 3 + (dx % 2), 3, cream, x + dx, y + 2.2, -195, root); mesh(new THREE.ConeGeometry(2.8, 1.4, 4), dark, x + dx, y + 4.5 + (dx % 2) / 2, -195, root, { ry: Math.PI / 4 }); }
    for (let i = 0; i < 12; i++) farLamps.push(glow(root, x - 12 + i * 2.2, y - 0.4 + (i % 3) * 0.6, -182, 1.8, "#ffb050", 0));
  }

  // ------------------------------------------------ the pyre of dry wood
  const pyre = new THREE.Group(); pyre.position.set(...PYRE); root.add(pyre);
  const woods = [emberWood("#e9b877"), emberWood("#c78f52")];
  const cut = flat("#e8bd7a", 0.9), cutM = cut.clone();
  const log = (x, y, z, len, r, ry, rz, i) => {
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.set(0, ry, rz, "YZX"); pyre.add(g);
    mesh(new THREE.CylinderGeometry(r * 0.92, r, len, 11, 1, true), woods[i % 2], 0, 0, 0, g, { rz: Math.PI / 2 });
    for (const s of [-1, 1]) mesh(new THREE.CircleGeometry(r * 0.96, 11), cutM, (s * len) / 2, 0, 0, g, { ry: (s * Math.PI) / 2 });
  };
  let li = 0;
  [[0.13, 5, 2.1, Math.PI / 2], [0.37, 4, 2.4, 0], [0.61, 4, 1.8, Math.PI / 2], [0.85, 3, 2.0, 0], [1.07, 2, 1.4, Math.PI / 2]].forEach(([y, n, len, ry]) => {
    for (let i = 0; i < n; i++) {
      const off = (i - (n - 1) / 2) * (y > 0.8 ? 0.4 : 0.42) + (rnd(li, 3) - 0.5) * 0.06;
      log(ry ? off : (rnd(li, 4) - 0.5) * 0.14, y, ry ? (rnd(li, 5) - 0.5) * 0.14 : off, len * (0.9 + rnd(li, 6) * 0.15), 0.115 + rnd(li, 7) * 0.03, ry + (rnd(li, 8) - 0.5) * 0.14, 0, li++);
    }
  });
  for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.283 + 0.2; log(Math.cos(a) * 1.28, 0.45, Math.sin(a) * 1.0, 1.15, 0.05, -a, -0.85, i); }
  const coals = new THREE.Mesh(new THREE.CircleGeometry(1.5, 28).rotateX(-Math.PI / 2), emberWood("#2a201c")); coals.position.set(0, 0.025, 0); coals.receiveShadow = true; pyre.add(coals);
  for (let i = 0; i < 22; i++) { const a = rnd(i, 11) * 6.283, d = 1.5 + rnd(i, 12) * 0.5; mesh(new THREE.DodecahedronGeometry(0.1 + rnd(i, 13) * 0.07), flat("#6a5a52", 1), Math.cos(a) * d, 0.04, Math.sin(a) * d * 0.8, pyre); }
  const blaze = fire(root, [PYRE[0], 0.55, PYRE[2]], { radius: 1.15, height: 2.7, tongues: 22, light: 75, smokeH: 15, smokeOpacity: 0.55 });
  const steamA = smoke(root, 60, { at: [PYRE[0], 0.8, PYRE[2]], radius: 0.85, height: 5.5, size: 0.55, grow: 2.6, color: "#e8edf4", opacity: 0.62, rate: 0.2, drift: 2.2, seed: 401, k: 0 });
  const steamB = smoke(root, 36, { at: [PYRE[0], 0.4, PYRE[2]], radius: 1.1, height: 2.2, size: 0.35, grow: 1.1, color: "#cfd6e0", opacity: 0.55, rate: 0.48, drift: 0.8, seed: 411, k: 0 });
  const holyG = glow(root, PYRE[0], 0.95, PYRE[2], 2.2, "#fff0b0", 0);
  const holyCore = glow(root, PYRE[0], 0.95, PYRE[2], 0.75, "#fffbe8", 0);
  const holyL = new THREE.PointLight("#ffe08a", 0, 7, 1.6); holyL.position.set(PYRE[0], 1.4, PYRE[2] + 0.4); root.add(holyL);
  const holyMotes = embers(root, 46, { at: [PYRE[0], 0.9, PYRE[2]], radius: 0.4, height: 1.1, size: 0.028, color: "#fff2a8", seed: 421, k: 0 });
  // water pots for dousing, and spare wood
  const pot = new THREE.LatheGeometry(new THREE.SplineCurve([[0, 0], [0.2, 0.02], [0.31, 0.22], [0.27, 0.42], [0.12, 0.52], [0.13, 0.55], [0.19, 0.6]].map(([a, b]) => new THREE.Vector2(a, b))).getPoints(30), 28);
  for (const [x, z, k] of [[-7.7, 0.3, 1], [-8.45, 0.75, 0.82], [-7.95, -3.9, 0.9]]) mesh(pot, flat("#c4663a", 0.65), x, 0, z, root).scale.setScalar(k);
  const spare = pbr("rough_wood", 1, "#b9824a"); // its own material: the spare stack must not burn with the pyre
  for (let i = 0; i < 11; i++) { const row = i < 5 ? 0 : i < 9 ? 1 : 2, k = i - [0, 5, 9][row]; cyl(0.1, 0.11, 1.5, spare, -9.4 + k * 0.24 + row * 0.12, 0.11 + row * 0.2, -1.2, root, { rx: Math.PI / 2 }); }

  // ------------------------------------------------ army camp
  const camp = new THREE.Group(); root.add(camp);
  [[15, 5, 3.4, "#9e1b30"], [10.5, 13, 2.6, "#1f6a52"], [21, 14, 2.8, "#c8342c"], [25, 3, 2.7, "#1f6a52"], [31, 11, 3, "#9e1b30"], [33, -2, 2.4, "#e8a21f"], [-17, 9, 3.0, "#1f6a52"], [-25, 3, 2.6, "#9e1b30"], [-14, 18, 2.4, "#c8342c"], [-28, 15, 2.9, "#e8a21f"], [4, 22, 2.8, "#c8342c"], [-5, 26, 2.5, "#1f6a52"]]
    .forEach(([x, z, r, c]) => tent(camp, x, height(x, z), z, r, c));
  for (let i = 0; i < 9; i++) { const x = [9, 12.5, 19, 28, -12, -20, -31, 38, -9][i], z = [-3.6, 0.6, -3.8, -3.4, -2.8, -3.6, -2, 3, 13][i]; cyl(0.07, 0.09, 4.6, pbr("rough_wood", 1, "#6a4020"), x, 2.3, z, camp); flag(camp, x, 4.2, z, i % 2 ? "#1f7a52" : "#b01e34", 1.15); mesh(new THREE.SphereGeometry(0.1, 8, 6), gold(), x, 4.68, z, camp); }
  const wood = pbr("rough_wood", 1, "#7a4a24"), steel = new THREE.MeshStandardMaterial({ color: "#c9ced8", metalness: 0.9, roughness: 0.25 });
  for (const [x, z, ry] of [[9.6, 3.2, 0.4], [-11.4, 6.5, -0.6], [18.5, -0.8, 1.2]]) {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; camp.add(g);
    cyl(0.05, 0.05, 2.0, wood, 0, 1.0, 0, g, { rz: Math.PI / 2 }); for (const s of [-1, 1]) cyl(0.05, 0.06, 1.0, wood, s * 0.95, 0.5, 0, g);
    for (let i = 0; i < 5; i++) { const sx = -0.7 + i * 0.35; cyl(0.025, 0.025, 2.2, wood, sx, 1.1, 0.2, g, { rx: -0.2 }); mesh(new THREE.ConeGeometry(0.06, 0.28, 8), steel, sx, 2.3, -0.02, g, { rx: -0.2 }); }
    mesh(new THREE.SphereGeometry(0.36, 18, 10, 0, 6.29, 0, 0.9), flat("#8a2a1a"), 0.75, 0.3, 0.42, g, { rx: 1.2 });
  }
  const horses = [["bay", 12.5, -3.4, 1.9], ["black", 14.8, -3.9, 1.3], ["white", 17.2, -3.2, 2.2], ["bay", -21, -0.5, 0.7]].map(([c, x, z, ry], i) => { const h = horse(c, 2.1); h.position.set(x, 0, z); h.rotation.y = ry; camp.add(h); return { h, i }; });
  cyl(0.06, 0.06, 6.2, wood, 14.8, 1.0, -2.3, camp, { rz: Math.PI / 2 }); for (const x of [11.8, 17.8]) cyl(0.07, 0.09, 1.0, wood, x, 0.5, -2.3, camp);
  const elephants = [["elephantP", 36, 2, -2.4, 3.5], ["elephantK", -37, -1, 0.5, 3.2]].map(([name, x, z, ry, h], i) => { const e = animal(name, h, /idle/i); e.position.set(x, 0, z); e.rotation.y = ry; camp.add(e); return { e, i }; });
  ticker(root, (t) => { horses.forEach(({ h, i }) => h.userData.play(/idle/i, t + i * 1.7, 0.9)); elephants.forEach(({ e, i }) => e.userData.play(/idle1/i, t + i * 3.1, 0.8)); });
  const cooks = [[11.4, 8.4], [-14.5, 3.6]].map(([x, z], i) => {
    const f = fire(camp, [x, 0.12, z], { radius: 0.3, height: 0.75, tongues: 7, light: 0, smokeH: 6, smokeOpacity: 0.3, seed: 501 + i * 17 });
    for (let k = 0; k < 5; k++) cyl(0.05, 0.06, 0.8, woods[1], x, 0.08, z, camp, { rz: Math.PI / 2, ry: (k * Math.PI) / 5 });
    mesh(pot, flat("#3a2620", 0.5), x, 0.6, z, camp).scale.setScalar(0.75);
    return f;
  });
  const torches = [[8.2, 2.4], [-9.8, 3.4], [22, -1], [-22, 7]].map(([x, z], i) => { cyl(0.07, 0.11, 1.9, wood, x, 0.95, z, camp); return lamp(camp, x, 1.9, z, { s: 2.2, light: i < 2, power: 12, seed: i + 2 }); });
  pennants(camp, [12.5, 4.5, 0.6], [19, 4.5, -3.8], { n: 14, colors: ["#b01e34", "#f4c430", "#1f7a52"] });
  cloth(camp, 10.4, 2.1, 9.8, 0.4, 2.2, 1.5, "#e8a21f", { seed: 2, amp: 0.22 }); for (const dx of [-1.1, 1.1]) cyl(0.05, 0.06, 2.2, wood, 10.4 + dx * Math.cos(0.4), 1.1, 9.8 - dx * Math.sin(0.4), camp);

  // ------------------------------------------------ shore and river life
  const boats = [countryBoat(root, { canopy: true, stripe: "#b01e34" }), countryBoat(root, { stripe: "#1f7a52" }), countryBoat(root, { L: 6, canopy: true, stripe: "#f5731f" }), countryBoat(root, { L: 6.4, stripe: "#2a6fd0" })];
  boats[0].position.set(10.5, WATER, shoreAt(10.5) - 2); boats[0].rotation.y = 0.18;
  boats[1].position.set(-17.5, WATER, shoreAt(-17.5) - 1.8); boats[1].rotation.y = -0.14;
  ticker(root, (t) => {
    bob(boats[0], t, WATER, 0.7); bob(boats[1], t, WATER, 2.6);
    boats[2].position.set(((t * 0.75 + 20) % 130) - 65, WATER, -38); bob(boats[2], t, WATER, 4, 1.3);
    boats[3].position.set(((t * 0.4 + 95) % 170) - 85, WATER, -82); bob(boats[3], t, WATER, 1, 1.3);
  });
  floaters(root, 34, { at: [0, 0, -18], box: [90, 14], speed: 0.85, y: WATER, kind: "diya" });
  floaters(root, 60, { at: [0, 0, -14], box: [80, 9], speed: 0.65, y: WATER, kind: "flower", seed: 29 });
  floaters(root, 7, { at: [0, 0, -30], box: [120, 22], speed: 1.05, y: WATER, kind: "wood", seed: 39 });
  const reeds = [];
  for (const [cx, n] of [[-31, 90], [27, 80], [-48, 70], [46, 70]]) for (let i = 0; i < n; i++) { const x = cx + (rnd(i, cx) - 0.5) * 11, z = shoreAt(x) + (rnd(i, cx + 1) - 0.4) * 2.6; reeds.push([x, height(x, z) - 0.06, z, 0.7 + rnd(i, 3) * 0.6]); }
  blades(root, reeds, { blades: 11, h: 1.4, w: 0.03, spread: 0.3, base: "#4a7a1e", tip: "#d8cf4a", head: { n: 3, color: "#a85a24" }, amp: 0.14, seed: 3 });
  const tufts = [];
  for (let i = 0; i < 900; i++) { const x = -60 + rnd(i, 41) * 120, z = 19 + rnd(i, 42) * 34; tufts.push([x, height(x, z) - 0.03, z, 0.6 + rnd(i, 43)]); }
  blades(root, tufts, { blades: 9, h: 0.5, w: 0.022, spread: 0.22, base: "#4a6a14", tip: "#d4c23a", amp: 0.22, seed: 5 });
  boulders(root, [[-12, -0.25, -6, 0.7], [7.4, -0.3, -6.6, 0.55], [23, -0.3, -7, 0.9], [-27, -0.35, -6.4, 1.1], [2.4, -0.32, -7.4, 0.3]]);
  for (let i = 0; i < 90; i++) { const x = -20 + rnd(i, 51) * 40, z = shoreAt(x) + 0.8 + rnd(i, 52) * 4; if (Math.hypot(x, z) < 4) continue; mesh(new THREE.DodecahedronGeometry(0.03 + rnd(i, 53) * 0.07), flat(i % 3 ? "#b8a088" : "#8a7462", 1), x, height(x, z) + 0.02, z, root, { cast: false }); }
  palms(root, [[-34, 0, 22, 11], [-41, 0, 8, 12], [38, 0, 22, 11], [45, 0, 7, 13], [-20, 0, 33, 10], [17, 0, 34, 12], [-52, 0, -1, 11], [56, 0, 0, 10]]);
  scatterTrees(root, 520, (i, r) => { const x = -200 + r(1) * 400, z = -4 + r(2) * 170; return Math.abs(x) < 42 && z < 36 ? null : [x, z]; }, (x, z) => (z > -18 ? height(x, z) : 0), ["mango", "peepal", "island"], [6, 11], 11);
  egrets(root, { n: 4, cx: -10.5, cz: -9.6, rx: 2.6, rz: 0.5, y: WATER - 0.2 });
  egrets(root, { n: 3, cx: 18, cz: -9.4, rx: 3, rz: 0.6, y: WATER - 0.2, seed: 47 });
  ducks(root, { n: 5, cx: 1, cz: -15, rx: 7, rz: 3, y: WATER });
  fish(root, [[-3, -17], [14, -22], [-19, -26], [6, -40]], { y: WATER });
  ripples(root, 26, { at: [0, WATER + 0.012, -15], box: [44, 9], max: 0.8, opacity: 0.3 });
  const homing = flock(root, { n: 21, at: [0, 17, -90], spread: 2.6, speed: 0.5, size: 1.2, color: "#2a2230", mode: "pass", span: 200, flapRate: 6 });
  flock(root, { n: 9, at: [-24, 14, -48], r: [18, 10], speed: 0.22, size: 0.7, color: "#f0e8e0", seed: 8 });
  motes(root, 60, { at: [0, 1.6, -2], box: [16, 3, 10], color: "#ffc880" });
  fireflies(root, 100, { at: [-31, 1.1, -5], box: [22, 2.2, 8], seed: 43 });
  fireflies(root, 100, { at: [28, 1.1, -5], box: [22, 2.2, 8], seed: 47 });
  const fog = mist(root, 34, { at: [0, WATER - 0.05, -36], box: [160, 0.4, 24], w: 13, h: 1.4, color: "#6c86b8", opacity: 0.22 });

  // ------------------------------------------------ controls
  let F = 0, S = 0, C = 0, N = 0, H = 0;
  const EVENING = { zenith: "#33308a", horizon: "#ff8e3c", ground: "#8a523a", sun: "#ff9a44", sunI: 2.7, hemiS: "#a496e0", hemiG: "#8a4a2c", hemiI: 1.2, fog: "#d4765c", near: 140, far: 900, clouds: 0.5, dir: [-0.66, 0.3, 0.48], env: 0.3, stars: 0.12, disc: "#ffc61e", exposure: 1.0, tint: "#ffdfc6", fill: "#ffcca8", fillI: 1.05 };
  const NIGHTP = { zenith: "#060c2e", horizon: "#27487e", ground: "#141a2e", sun: "#9fbcff", sunI: 1.4, hemiS: "#5f80b8", hemiG: "#2a2230", hemiI: 1.05, fog: "#1c3058", near: 90, far: 700, clouds: 0.28, dir: [0.32, 0.55, 0.6], env: 0.12, stars: 1, disc: "#e8f0ff", exposure: 1.02, tint: "#b4c4ee", fill: "#a8bcf0", fillI: 0.7 };
  const SUNSET = [-0.36, 0.13, -0.92], MOON = [0.3, 0.24, -0.92];
  const char = new THREE.Color(), DRY = [new THREE.Color("#e9b877"), new THREE.Color("#c78f52")], BURNT = new THREE.Color("#2c2220"), CUT = new THREE.Color("#e8bd7a");
  const apply = () => {
    const p = mixPreset(EVENING, NIGHTP, N);
    if (F > 0) p.tint = "#" + new THREE.Color(p.tint).lerp(char.set("#ffcc9c"), F * 0.55 * (0.35 + 0.65 * N)).getHexString();
    p.finish = N > 0.5 ? "night" : "dusk";
    set.preset_override = p;
    set.sunSkyNow = p.stars >= 0.55 ? MOON : [SUNSET[0], SUNSET[1] - N * 0.2, SUNSET[2]];
  };
  control(root, (t) => {
    blaze.set(F);
    cooks.forEach((c) => c.set(0.9));
    const burnt = Math.max(C, F * 0.75);
    woods.forEach((m, i) => { m.color.copy(DRY[i]).lerp(BURNT, burnt); m.emissiveIntensity = Math.max(F, C * (0.04 + 0.14 * (1 - S))) * (0.85 + 0.15 * Math.sin(t * 7 + i * 2)); });
    cutM.color.copy(CUT).lerp(BURNT, burnt);
    coals.visible = burnt > 0.02; coals.material.color.set("#241a16"); coals.material.emissiveIntensity = Math.max(F, C * 0.22 * (1 - S)) * (0.9 + 0.1 * Math.sin(t * 5));
    steamA.visible = steamB.visible = S > 0.001; steamA.material.uniforms.uK.value = S; steamB.material.uniforms.uK.value = S;
    const pulse = 0.88 + 0.12 * Math.sin(t * 2.1);
    holyG.visible = holyCore.visible = holyMotes.visible = H > 0.001;
    holyG.material.opacity = 0.75 * H * pulse; holyCore.material.opacity = H; holyG.scale.setScalar(2.2 * (0.8 + 0.2 * H) * pulse);
    holyMotes.material.uniforms.uK.value = H; holyL.intensity = 9 * H * pulse;
    const dusk = smooth(0.0, 0.6, N);
    farLamps.forEach((g, i) => { g.material.opacity = (0.25 + 0.75 * dusk) * (0.8 + 0.2 * Math.sin(t * 6 + i * 2.3)); });
    homing.visible = N < 0.7;
    fog.visible = N > 0.15; fog.material.uniforms.uK.value = smooth(0.15, 0.8, N);
  });
  const set = {
    root, preset: "dusk", preset_override: null, sunSkyNow: SUNSET, shadowSize: 24, height, torches, boats, camp,
    anchors: { stage: [0, 0, 0], stageR: 3.6, pyre: PYRE, pyreFront: [-5.8, 0, -0.1], pyreSide: [-3.5, 0, -2.2], pots: [-7.7, 0, 0.3], tentDoor: [13, 0, 8], shore: [0, -0.2, -6.5], water: WATER },
    // fire(k): flames, embers, smoke and light on the pyre, 0..1 (logs char as it burns)
    fire(k) { F = clamp(k); apply(); },
    // steam(k): white steam and hiss after water is thrown on it
    steam(k) { S = clamp(k); },
    // charred(k): how burnt the wood stays (use after the fire is put out)
    charred(k) { C = clamp(k); },
    // holy(k): a soft golden light among the logs (never draw an object there)
    holy(k) { H = clamp(k); },
    // night(k): 0 evening sunset, 1 moonlit night
    night(k) { N = clamp(k); apply(); },
    reset() { F = S = C = N = H = 0; apply(); },
  };
  apply();
  return set;
}
