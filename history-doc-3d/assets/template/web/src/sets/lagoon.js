// chilika_isle: a small reed-ringed island in the Chilika lagoon, used as a secret hiding place.
// Stage at the origin (flat, y 0). Water at y -0.35. The reeds open toward +z (the landing).
import * as THREE from "three";
import { terrain, water, palms, lamp, mesh, box, cyl, pbr, flat, rnd, clamp, smooth, fbm, ridged, lerp, Inst, farTrees } from "../world/kit.js";
import { blades, bananas, lilies, egrets, ducks, fish, flock, butterflies, fireflies, motes, ripples, floaters, mist, ticker, control, swing, pigeons } from "../world/alive.js";
import { scatterTrees, shrubs, countryBoat, bob, boulders } from "./common.js";

const WATER = -0.35;
const radius = (x, z) => { const a = Math.atan2(z, x); return 12.5 + (fbm(Math.cos(a) * 1.9 + 3, Math.sin(a) * 1.9 + 7) - 0.47) * 7; };
const edgeAt = (x, z) => Math.hypot(x, z * 1.12) - radius(x, z);

export function chilika_isle() {
  const root = new THREE.Group();
  const height = (x, z) => {
    const e = edgeAt(x, z);
    const mound = 0.75 * smooth(6, 10, Math.hypot(x, z)) * smooth(-1, -7, z) * (1 - smooth(-3.5, -0.5, e));
    return -0.35 * smooth(-4, 0, e) - 1.1 * smooth(0, 3.5, e) + mound;
  };
  const paint = (x, z, y) => {
    const e = edgeAt(x, z), r = Math.hypot(x, z);
    return e > -1.8 ? { wet: smooth(-1.2, 0.2, e), dirt: 0.15, slopeRock: 0 } : r < 4.2 ? { dirt: 0.45 * fbm(x * 0.5, z * 0.5) + 0.15, grass: 0.1, slopeRock: 0 } : { grass: smooth(4, 6.5, r) * 0.85, dry: 0.12, slopeRock: 0 };
  };
  root.add(terrain({ w: 52, d: 52, sx: 150, sz: 150, height, paint }));
  const lake = water(900, 900, WATER, { color: "#0c7a80", size: 3.2, distortion: 1.5 }); root.add(lake);
  // far shores and the hills behind Chilika
  const hills = (x, z) => { const d = Math.hypot(x, z * 1.15); const k = smooth(150, 230, d); return -3 + k * (4.5 + ridged(x * 0.0075 + 2, z * 0.0075, 5) * 40 * smooth(-40, -150, z) + fbm(x * 0.02, z * 0.02) * 6); };
  root.add(terrain({ w: 1000, d: 1000, sx: 170, sz: 170, height: hills, paint: (x, z, y) => (y > 1 ? { grass: 0.85, slopeRock: 1 } : { grass: 0.2 }) }));
  scatterTrees(root, 900, (i, r) => { const a = r(1) * 6.283, d = 178 + r(2) * 90; return [Math.cos(a) * d, (Math.sin(a) * d) / 1.15]; }, hills, ["mango", "peepal"], [7, 12], 7);

  // reed belt round the rim, open at the landing (+z) ; loose reed islets farther out
  const reeds = [], rushes = [];
  for (let i = 0; i < 900; i++) {
    const a = rnd(i, 1) * 6.283, off = -1.1 + rnd(i, 2) * 2.4;
    const R = radius(Math.cos(a), Math.sin(a)) + off, x = Math.cos(a) * R, z = (Math.sin(a) * R) / 1.12;
    const landing = z > 0 && Math.abs(x) < 6.5, boatGap = Math.hypot(x - 8.6, z - 5.2) < 4.2 || Math.hypot(x + 13, z - 6) < 4.5;
    if (landing || boatGap) continue;
    (rnd(i, 3) < 0.72 ? reeds : rushes).push([x, height(x, z) - 0.05, z, 0.7 + rnd(i, 4) * 0.55]);
  }
  for (const [cx, cz, n] of [[-19, -9, 60], [21, -3, 70], [-24, 14, 45], [26, 20, 40], [9, -24, 55], [-8, -30, 50], [38, -26, 60], [-42, -14, 50]])
    for (let i = 0; i < n; i++) { const a = rnd(i, cx) * 6.283, r = Math.sqrt(rnd(i, cz)) * 3.4; reeds.push([cx + Math.cos(a) * r, WATER - 0.15, cz + Math.sin(a) * r, 0.7 + rnd(i, 9) * 0.5]); }
  blades(root, reeds, { blades: 11, h: 1.55, w: 0.03, spread: 0.3, base: "#3a7a1e", tip: "#c9d94a", head: { n: 3, color: "#8a4a1e" }, amp: 0.11, seed: 3 });
  blades(root, rushes, { blades: 14, h: 0.95, w: 0.025, spread: 0.24, base: "#2f6a14", tip: "#8fd23a", amp: 0.16, seed: 11 });
  const tufts = [];
  for (let i = 0; i < 2600; i++) {
    const x = -16 + rnd(i, 21) * 32, z = -15 + rnd(i, 22) * 28, r = Math.hypot(x, z);
    if (r < 4.4 || edgeAt(x, z) > -2.4 || Math.hypot(x + 6.2, z + 3.8) < 2.8 || (z > 2 && Math.abs(x) < 3.5)) continue;
    tufts.push([x, height(x, z) - 0.03, z, 0.55 + rnd(i, 23) * 0.9]);
  }
  blades(root, tufts, { blades: 10, h: 0.36, w: 0.022, spread: 0.2, base: "#2c6e12", tip: "#a8dc34", amp: 0.2, seed: 5, tints: ["#ffffff", "#e8ffd0", "#fff2c0"] });
  shrubs(root, 90, (i, r) => { const x = -14 + r(1) * 28, z = -14 + r(2) * 12; return Math.hypot(x, z) < 6.5 || edgeAt(x, z) > -3 || Math.hypot(x + 6.2, z + 3.8) < 3 ? null : [x, z]; }, height, 31, "shrub", [0.5, 1.1]);

  // trees on the back of the island
  palms(root, [[-9.5, 0.2, -6.4, 9.5], [-3.5, 0.6, -9.2, 11], [5.4, 0.6, -8.6, 10], [8.8, 0.3, -5.8, 8], [10.6, 0, -2.4, 11], [-11.4, 0, -0.8, 8.5]]);
  const big = new Inst("mango"); big.add(1.6, height(1.6, -9.5) - 0.2, -9.5, 7.5, 1.3); big.add(-8, height(-8, -7.5) - 0.2, -7.8, 5.2, 4); big.build(root);
  bananas(root, [[-9.2, 0, -2.4, 1], [-8.6, 0.2, -5, 1.15], [4.4, 0.3, -7, 1], [7.2, 0.1, -5.4, 0.85]]);
  boulders(root, [[9.8, -0.45, -6.4, 0.9], [-11.6, -0.5, 3.4, 0.7], [11.8, -0.55, 0.8, 0.6], [-6, -0.55, 11.4, 0.5]]);

  // thatched shelter facing the stage: raised bamboo floor, mat wall, hanging lamp
  const hut = new THREE.Group(); hut.position.set(-6.2, 0, -3.8); hut.rotation.y = Math.atan2(6.2, 3.8); root.add(hut);
  const wood = pbr("rough_wood", [1, 2], "#b07a40", 0.8, { boost: 1.3 }), mat = pbr("thatch_roof_angled", [3, 2], "#c9a05a", 1, { boost: 1.2 }), roof = pbr("thatch_roof_angled", [4, 2], "#efc46a", 1, { boost: 1.25, side: THREE.DoubleSide });
  box(3.5, 0.16, 2.4, wood, 0, 0.36, 0, hut);
  for (const [x, z] of [[-1.65, -1.1], [1.65, -1.1], [-1.65, 1.1], [1.65, 1.1], [0, -1.1]]) { cyl(0.075, 0.09, 2.5, wood, x, 1.25, z, hut); cyl(0.11, 0.11, 0.1, flat("#6a3a18"), x, 2.35, z, hut); }
  box(3.3, 1.55, 0.07, mat, 0, 1.22, -1.12, hut); for (let x = -1.5; x <= 1.5; x += 0.5) cyl(0.025, 0.025, 1.55, wood, x, 1.22, -1.07, hut);
  for (const s of [-1, 1]) box(4.3, 0.2, 1.85, roof, 0, 2.82, s * 0.78, hut, { rx: s * 0.5 });
  cyl(0.11, 0.11, 4.4, flat("#8a5a22"), 0, 3.25, 0, hut, { rz: Math.PI / 2 });
  for (let x = -2.05; x <= 2.1; x += 0.14) box(0.05, 0.36 + rnd(Math.round(x * 20), 3) * 0.16, 0.04, roof, x, 2.28, 1.62, hut, { rx: 0.5, cast: false });
  const pot = new THREE.LatheGeometry([[0, 0], [0.18, 0.02], [0.28, 0.2], [0.23, 0.4], [0.11, 0.48], [0.16, 0.55]].map(([a, b]) => new THREE.Vector2(a, b)), 16);
  for (const [x, z, k] of [[-1.3, -0.6, 1], [-0.85, -0.75, 0.8], [1.35, -0.7, 0.9]]) mesh(pot, flat("#c4663a", 0.75), x, 0.44, z, hut).scale.setScalar(k);
  const hang = new THREE.Group(); hang.position.set(0.9, 2.5, 0.7); hut.add(hang);
  cyl(0.008, 0.008, 0.5, flat("#3a2410"), 0, -0.25, 0, hang);
  const lm = lamp(hang, 0, -0.68, 0, { s: 1.1, seed: 4 });
  // switched by intensity, never hidden: a changing light count recompiles shaders
  const lmLight = new THREE.PointLight("#ffa44a", 5, 14, 1.8); lmLight.position.set(0, -0.13, 0); hang.add(lmLight);
  swing(root, hang, 0.09, 1.9, 1);

  // boats: one drawn up on the beach, one moored off the landing with a pole
  const beached = countryBoat(root); beached.position.set(8.7, -0.2, 5.2); beached.rotation.set(0.05, -0.75, 0.02);
  const moored = countryBoat(root, { canopy: true, stripe: "#2a6fd0" }); moored.position.set(-12.8, WATER, 6.2); moored.rotation.y = 0.5;
  cyl(0.07, 0.09, 2.4, wood, -10.4, WATER + 0.7, 4.6, root);
  const rope = new THREE.CatmullRomCurve3([[-10.4, 0.55, 4.6], [-10.5, -0.12, 4.75], [-10.55, 0.3, 4.95]].map((p) => new THREE.Vector3(...p)));
  mesh(new THREE.TubeGeometry(rope, 14, 0.018, 5), flat("#c8a86a"), 0, 0, 0, root);
  const far = countryBoat(root, { L: 6, canopy: true, stripe: "#2e8b57" }); far.position.set(30, WATER, -34); far.rotation.y = 0.25;
  const far2 = countryBoat(root, { stripe: "#f5731f" }); far2.position.set(-34, WATER, -46); far2.rotation.y = -0.4;
  ticker(root, (t) => {
    bob(moored, t, WATER, 1.2); bob(far, t, WATER, 3, 1.4); bob(far2, t, WATER, 5, 1.4);
    far.position.x = 30 - ((t * 0.35) % 60); far2.position.x = -34 + ((t * 0.28) % 60);
  });

  // water life
  const pads = [];
  for (const [cx, cz, n] of [[-8, 13, 26], [11.5, 10.5, 22], [-17, 1, 20], [17, 7, 16]]) for (let i = 0; i < n; i++) { const a = rnd(i, cx) * 6.283, r = Math.sqrt(rnd(i, cz)) * 2.6; pads.push([cx + Math.cos(a) * r, cz + Math.sin(a) * r, 0.7 + rnd(i, 3) * 0.7]); }
  lilies(root, pads, { y: WATER });
  egrets(root, { n: 4, cx: 3.2, cz: 12.2, rx: 2.4, rz: 0.7, y: WATER - 0.22 });
  egrets(root, { n: 3, cx: -14.2, cz: -4, rx: 0.8, rz: 2, y: WATER - 0.22, seed: 48 });
  egrets(root, { n: 3, cx: 14.5, cz: -4.5, rx: 0.8, rz: 2, y: WATER - 0.22, seed: 49 });
  ducks(root, { n: 6, cx: -5, cz: 16, rx: 4.5, rz: 2, y: WATER });
  ducks(root, { n: 4, cx: 18, cz: 2, rx: 3, rz: 4, y: WATER, seed: 58 });
  fish(root, [[6, 17], [-13, 12], [19, -10], [-20, 6], [1, 23]], { y: WATER });
  ripples(root, 30, { at: [0, WATER + 0.012, 18], box: [34, 8], max: 0.7 });
  floaters(root, 18, { at: [0, 0, 24], box: [60, 14], speed: 0.12, y: WATER, kind: "flower" });
  flock(root, { n: 13, at: [0, 11, -60], spread: 2.4, speed: 0.34, size: 1.1, color: ["#ffffff", "#ff9db0"], mode: "pass", span: 150, flapRate: 6 });
  flock(root, { n: 9, at: [18, 9, -18], r: [16, 11], speed: 0.24, size: 0.5, color: "#f4f4ee", seed: 8 });
  flock(root, { n: 11, at: [-34, 16, -75], r: [22, 12], speed: 0.2, size: 0.8, color: "#2a2630", seed: 21 });
  butterflies(root, { n: 5, at: [-3.5, 0.9, -6], r: 1.6 });
  butterflies(root, { n: 7, at: [9, 0.4, 7.5], r: 2.2, size: 0.055, color: ["#2ac0ff", "#24d0a0"], seed: 19 });
  motes(root, 70, { at: [0, 1.6, -1], box: [14, 3, 12] });
  fireflies(root, 150, { at: [0, 1.0, -1], box: [30, 2.4, 26], seed: 43 });
  const fog = mist(root, 36, { at: [0, WATER - 0.1, -28], box: [110, 0.5, 26], w: 12, h: 1.6, color: "#dcebf4", opacity: 0.18 });
  let mistK = 0;
  control(root, () => { fog.visible = mistK > 0.001; fog.material.uniforms.uK.value = mistK; });
  const set = {
    root, preset: "day", shadowSize: 18, height, boats: { beached, moored }, lamps: [lm],
    anchors: { stage: [0, 0, 0], stageR: 4, shelter: [-5.5, 0.44, -3.35], shelterFront: [-4.1, 0, -2.5], landing: [0, -0.25, 9.5], beachedBoat: [8.7, -0.2, 5.2], mooredBoat: [-12.8, WATER, 6.2], water: WATER },
    // mist(k): thin mist on the far water (dawn)
    mist(k) { mistK = clamp(k); },
    // lamp(on): the hanging lamp in the shelter
    lamp(on) { lm.visible = !!on; lmLight.intensity = on ? 5 : 0; },
    reset() { mistK = 0; lm.visible = true; lmLight.intensity = 5; },
  };
  return set;
}
