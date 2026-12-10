// puri_courtyard: the forecourt of the Srimandir before the Lion Gate (singhadwara), deul tower behind,
// pennants, pigeons, oil lamps, and a controllable dusk alarm with smoke on the horizon.
// 1568: no Aruna stambha here (it came from Konark much later).
import * as THREE from "three";
import { model, terrain, house, flag, lamp, palms, mesh, box, cyl, pbr, flat, gold, rnd, clamp, smooth, fbm, glow, mixPreset, Inst } from "../world/kit.js";
import { part, solid, ball, rod, cone, capsule, limb, ticker, control, diyas, pennants, cloth, pigeons, flock, smoke, embers, motes, fireflies, swing } from "../world/alive.js";
import { scatterTrees, shrubs } from "./common.js";

const WALL_Z = -9.5;

// a seated guardian lion in the painted Odisha manner, about 2.3 m to the top of the mane, facing +z
export function stoneLion(parent, x, y, z, ry = 0, s = 1) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; g.scale.setScalar(s); parent.add(g);
  const body = "#f0c25c", mane = "#d9621e", cream = "#f7e6c0", red = "#c4231c", dark = "#2a160e", white = "#fffaf0", green = "#2e7f5a";
  const parts = [
    part(ball(0.52, 20, 14), body, [0, 0.52, -0.34], [0, 0, 0], [1.05, 1, 1.15]),
    part(capsule(0.37, 0.62, 18), body, [0, 0.98, 0.04], [0.5, 0, 0]),
    part(ball(0.36, 18, 12), cream, [0, 1.0, 0.27], [0.35, 0, 0], [0.82, 1.15, 0.66]),
  ];
  for (const sd of [-1, 1]) {
    parts.push(limb([sd * 0.25, 1.02, 0.3], [sd * 0.27, 0.12, 0.5], 0.17, 0.11, body, 12), part(ball(0.15), body, [sd * 0.27, 0.1, 0.58], [0, 0, 0], [1, 0.72, 1.35]));
    parts.push(part(ball(0.36), body, [sd * 0.4, 0.38, -0.28], [0, 0, 0], [0.62, 0.95, 1.2]), part(ball(0.16), body, [sd * 0.44, 0.11, 0.08], [0, 0, 0], [0.85, 0.65, 1.5]));
    for (let k = -1; k <= 1; k++) parts.push(part(ball(0.035, 8, 6), cream, [sd * 0.27 + k * 0.08, 0.06, 0.76]));
    parts.push(part(new THREE.TorusGeometry(0.13, 0.026, 8, 18), red, [sd * 0.265, 0.44, 0.43], [1.35, 0, 0]));
  }
  // tail curled up the back
  const curve = new THREE.CatmullRomCurve3([[0.35, 0.2, -0.75], [0.1, 0.5, -1.0], [-0.05, 1.05, -0.8], [0.02, 1.35, -0.55], [0.12, 1.2, -0.45]].map((p) => new THREE.Vector3(...p)));
  parts.push(part(new THREE.TubeGeometry(curve, 24, 0.06, 8), body), part(ball(0.12), mane, [0.12, 1.2, -0.45]));
  // head
  const HY = 1.72, HZ = 0.34;
  parts.push(part(ball(0.34, 20, 14), body, [0, HY, HZ], [0, 0, 0], [1.06, 1, 0.96]));
  for (let i = 0; i < 18; i++) { const a = (i / 18) * 6.283; parts.push(part(ball(0.12, 10, 8), i % 2 ? mane : "#e8861e", [Math.cos(a) * 0.37, HY + Math.sin(a) * 0.36, HZ - 0.08])); }
  for (let i = 0; i < 13; i++) { const a = -0.4 + (i / 12) * 3.9; parts.push(part(ball(0.12, 10, 8), mane, [Math.cos(a) * 0.3, HY + Math.sin(a) * 0.28 - 0.02, HZ - 0.26])); }
  parts.push(part(ball(0.2), cream, [0, HY - 0.06, HZ + 0.27], [0, 0, 0], [1.25, 0.7, 0.9]));
  parts.push(part(ball(0.07), dark, [0, HY + 0.02, HZ + 0.45], [0, 0, 0], [1.2, 0.8, 0.8]));
  parts.push(part(ball(0.17), red, [0, HY - 0.2, HZ + 0.24], [0, 0, 0], [1.15, 0.6, 0.95]));
  parts.push(part(ball(0.18), body, [0, HY - 0.29, HZ + 0.2], [0, 0, 0], [1.1, 0.42, 0.9]));
  for (const sd of [-1, 1]) {
    parts.push(part(ball(0.105, 14, 10), white, [sd * 0.15, HY + 0.12, HZ + 0.27]), part(ball(0.05, 10, 8), dark, [sd * 0.15, HY + 0.115, HZ + 0.37]));
    parts.push(part(new THREE.TorusGeometry(0.115, 0.028, 8, 16, Math.PI), red, [sd * 0.15, HY + 0.15, HZ + 0.31], [0, 0, 0]));
    parts.push(part(cone(0.1, 0.19, 8), mane, [sd * 0.3, HY + 0.34, HZ - 0.02], [0, 0, sd * -0.45]));
    parts.push(part(cone(0.026, 0.09, 6), white, [sd * 0.07, HY - 0.15, HZ + 0.4], [Math.PI, 0, 0]), part(cone(0.022, 0.07, 6), white, [sd * 0.09, HY - 0.25, HZ + 0.36]));
  }
  // collar and crest
  parts.push(part(new THREE.TorusGeometry(0.33, 0.045, 8, 28), green, [0, 1.38, 0.25], [1.2, 0, 0]), part(new THREE.TorusGeometry(0.36, 0.028, 8, 28), red, [0, 1.31, 0.23], [1.2, 0, 0]));
  parts.push(part(cone(0.1, 0.22, 8), red, [0, HY + 0.46, HZ - 0.04]), part(ball(0.06), "#ffd23b", [0, HY + 0.6, HZ - 0.04]), part(ball(0.075), "#ffd23b", [0, 1.12, 0.52]));
  solid(parts, g);
  return g;
}

export function puri_courtyard() {
  const root = new THREE.Group();
  root.add(terrain({ w: 500, d: 500, sx: 100, sz: 100, height: () => -0.06, paint: (x, z) => (Math.hypot(x, z) < 30 ? { dirt: 0.6 } : { grass: smooth(30, 60, Math.hypot(x, z)) * 0.8, dirt: 0.2 }) }));
  const paving = pbr("large_sandstone_blocks", [7, 5], "#ffdcae", 0.95, { boost: 2.3 });
  const stone = pbr("large_sandstone_blocks", [8, 2], "#ffdfae", 0.95, { boost: 2.35 }), stone2 = pbr("large_sandstone_blocks", [1, 1], "#f2b684", 0.95, { boost: 2.1 });
  const red = flat("#b3352a"), white = flat("#fbf1dc"), wood = pbr("rough_wood", [1, 2], "#8c3b22", 0.7, { boost: 1.3 }), teal = flat("#1f8a7a"), ochre = flat("#e8a21f");
  box(46, 0.2, 34, paving, 0, -0.1, 3, root);

  // compound wall (Meghanada pacheri) with merlons
  for (const s of [-1, 1]) {
    box(24, 4.6, 1.2, stone, s * 15.2, 2.3, WALL_Z - 0.2, root);
    box(24.1, 0.55, 1.35, red, s * 15.2, 0.28, WALL_Z - 0.2, root);
    box(24.1, 0.22, 1.45, white, s * 15.2, 4.62, WALL_Z - 0.2, root);
    box(24.1, 0.16, 1.32, stone2, s * 15.2, 3.35, WALL_Z - 0.2, root);
    for (let x = 3.9; x < 27; x += 1.05) { box(0.62, 0.5, 0.7, stone2, s * x, 4.98, WALL_Z - 0.2, root); mesh(new THREE.SphereGeometry(0.31, 12, 8, 0, 6.29, 0, Math.PI / 2), stone2, s * x, 5.22, WALL_Z - 0.2, root).scale.z = 1.1; }
    for (let x = 6.4; x < 26; x += 3.2) { box(0.9, 1.5, 0.12, stone2, s * x, 1.95, WALL_Z + 0.43, root); mesh(new THREE.CircleGeometry(0.45, 16, 0, Math.PI), stone2, s * x, 2.7, WALL_Z + 0.5, root); box(0.46, 0.9, 0.1, flat("#5a2a1c"), s * x, 1.85, WALL_Z + 0.5, root); }
  }
  // Lion Gate: piers, lintel with painted niches, tiered pyramid roof
  const gate = new THREE.Group(); gate.position.set(0, 0, WALL_Z); root.add(gate);
  for (const s of [-1, 1]) {
    box(1.55, 6.0, 2.3, stone, s * 2.72, 3.0, 0, gate);
    for (const [y, h, m] of [[0.35, 0.7, red], [1.05, 0.16, white], [4.5, 0.18, ochre], [5.8, 0.32, stone2]]) box(1.75, h, 2.5, m, s * 2.72, y, 0, gate);
    cyl(0.16, 0.2, 4.4, teal, s * 1.98, 2.4, 1.12, gate); cyl(0.24, 0.24, 0.18, gold(), s * 1.98, 4.7, 1.12, gate); cyl(0.26, 0.3, 0.35, red, s * 1.98, 0.18, 1.12, gate);
  }
  box(7.4, 1.15, 2.5, stone2, 0, 6.45, 0, gate);
  box(7.5, 0.16, 2.65, white, 0, 5.88, 0, gate); box(7.5, 0.2, 2.65, red, 0, 7.1, 0, gate);
  for (let i = -4; i <= 4; i++) { box(0.56, 0.7, 0.1, i % 2 ? red : teal, i * 0.74, 6.47, 1.28, gate); mesh(new THREE.SphereGeometry(0.16, 10, 8), gold(), i * 0.74, 6.47, 1.31, gate).scale.set(1, 1.35, 0.5); }
  mesh(new THREE.TorusGeometry(1.8, 0.13, 10, 32, Math.PI), gold(), 0, 4.1, 1.18, gate).scale.y = 0.78;
  for (let k = 0; k < 7; k++) { const w = 6.6 - k * 0.8; box(w, 0.34, 2.7 - k * 0.26, k % 2 ? stone2 : stone, 0, 7.36 + k * 0.46, 0, gate); box(w - 0.5, 0.14, 2.35 - k * 0.26, red, 0, 7.58 + k * 0.46, 0, gate); }
  mesh(new THREE.SphereGeometry(0.85, 24, 12), stone2, 0, 10.65, 0, gate).scale.y = 0.45;
  for (let i = 0; i < 20; i++) { const a = (i / 20) * 6.283; mesh(new THREE.SphereGeometry(0.13, 8, 6), stone2, Math.cos(a) * 0.82, 10.65, Math.sin(a) * 0.82, gate); }
  mesh(new THREE.LatheGeometry([[0, 0], [0.34, 0.03], [0.22, 0.2], [0.36, 0.42], [0.18, 0.6], [0.06, 0.82], [0, 0.95]].map(([a, b]) => new THREE.Vector2(a, b)), 20), gold(), 0, 10.98, 0, gate);
  cyl(0.05, 0.05, 2.0, wood, 0, 12.7, 0, gate); flag(gate, 0, 13.3, 0, "#e0261e", 1.5);
  // threshold, steps going up into the compound, inner wall of lamps seen through the doors
  box(3.9, 0.16, 1.4, stone2, 0, 0.08, 0.7, gate);
  for (let k = 0; k < 9; k++) box(4.6, 0.2, 0.5, k % 2 ? stone2 : stone, 0, 0.1 + k * 0.2, -1.3 - k * 0.5, gate);
  // doors, hinged at the jambs; gate(k): 1 open, 0 shut
  const doors = [-1, 1].map((s) => {
    const hinge = new THREE.Group(); hinge.position.set(s * 1.95, 0, 0.25); gate.add(hinge);
    box(1.94, 4.9, 0.16, wood, -s * 0.97, 2.55, 0, hinge);
    for (let r = 0; r < 6; r++) { box(1.9, 0.1, 0.06, flat("#4a2414"), -s * 0.97, 0.55 + r * 0.82, 0.1, hinge); for (let c = 0; c < 4; c++) mesh(new THREE.SphereGeometry(0.055, 8, 6), gold(), -s * (0.3 + c * 0.44), 0.55 + r * 0.82, 0.14, hinge); }
    mesh(new THREE.TorusGeometry(0.14, 0.03, 8, 20), gold(), -s * 1.72, 2.2, 0.15, hinge);
    return hinge;
  });
  // marigold toran over the door, swinging
  const toran = new THREE.Group(); toran.position.set(0, 5.35, 1.35); gate.add(toran);
  for (let x = -2; x <= 2.01; x += 0.19) mesh(new THREE.SphereGeometry(0.1, 8, 6), flat(Math.round(x * 5) % 2 ? "#ff9a1f" : "#ffd23b"), x, -Math.cos((x / 2) * 1.5708) * 0.38, 0, toran, { cast: false });
  for (let x = -1.8; x <= 1.81; x += 0.6) for (let k = 1; k < 4; k++) mesh(new THREE.SphereGeometry(0.075, 8, 6), flat(k % 2 ? "#ff9a1f" : "#e0262e"), x, -Math.cos((x / 2) * 1.5708) * 0.38 - k * 0.14, 0, toran, { cast: false });
  swing(root, toran, 0.035, 1.5, 0.3, "x");

  // the two lions on plinths
  for (const s of [-1, 1]) {
    box(1.7, 0.95, 2.0, stone2, s * 4.35, 0.48, -7.4, root); box(1.85, 0.18, 2.15, red, s * 4.35, 1.0, -7.4, root); box(1.8, 0.14, 2.1, white, s * 4.35, 0.12, -7.4, root);
    for (let i = -2; i <= 2; i++) mesh(new THREE.CircleGeometry(0.1, 10), ochre, s * 4.35 + i * 0.3, 0.55, -6.39, root, { cast: false });
    stoneLion(root, s * 4.35, 1.09, -7.35, -s * 0.2, 0.98);
  }

  // brass lamp towers and rows of oil lamps
  const flames = [];
  const towers = [-1, 1].map((s) => {
    const x = s * 7.1, z = -6.6;
    cyl(0.4, 0.55, 0.24, stone2, x, 0.12, z, root); cyl(0.07, 0.12, 2.9, gold(), x, 1.55, z, root);
    [[0.58, 0.7, 10], [0.46, 1.35, 9], [0.36, 2.0, 8], [0.27, 2.62, 7]].forEach(([r, y, n]) => { cyl(r, r * 0.55, 0.09, gold(), x, y, z, root); for (let i = 0; i < n; i++) { const a = (i / n) * 6.283; flames.push([x + Math.cos(a) * r * 0.85, y + 0.045, z + Math.sin(a) * r * 0.85, 0.75]); } });
    return lamp(root, x, 2.98, z, { s: 1.5, light: true, power: 7, seed: s + 3 });
  });
  for (let x = -1.7; x <= 1.71; x += 0.34) flames.push([x, 0.16, WALL_Z + 1.28, 0.8]);
  for (let x = 6.4; x < 22; x += 0.8) for (const s of [-1, 1]) flames.push([s * x, 3.44, WALL_Z + 0.52, 0.85]);
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) flames.push([s * (3.45 + i * 0.45), 1.1, -6.38, 0.8]);
  const oil = diyas(root, flames);

  // tall banners and pennant strings
  for (const [x, z, h, c] of [[-12.5, -5, 8.6, "#e0261e"], [12.5, -5, 8.6, "#f5731f"], [-19, 3, 7.5, "#f4c430"], [19, 3, 7.5, "#2e8b57"]]) {
    cyl(0.09, 0.13, h, wood, x, h / 2, z, root); mesh(new THREE.SphereGeometry(0.16, 12, 10), gold(), x, h + 0.1, z, root); flag(root, x, h - 0.7, z, c, 1.6);
  }
  for (const s of [-1, 1]) { pennants(root, [s * 3.5, 7.1, WALL_Z + 1.2], [s * 12.5, 7.9, -5], { n: 20, seed: s + 2 }); pennants(root, [s * 12.5, 7.4, -5], [s * 19, 6.8, 3], { n: 16, seed: s + 7 }); }

  // flower sellers' stalls with fluttering awnings, baskets of marigolds, brass pots
  const basket = (x, z, s = 1) => {
    cyl(0.36 * s, 0.24 * s, 0.28 * s, pbr("thatch_roof_angled", 1, "#c8913f"), x, 0.14 * s, z, root);
    for (let i = 0; i < 26; i++) { const a = rnd(i, x * 3 + z) * 6.283, r = Math.sqrt(rnd(i, z)) * 0.28 * s; mesh(new THREE.SphereGeometry(0.085 * s, 8, 6), flat(["#ff9a1f", "#ffd23b", "#e0262e", "#fbf1dc"][Math.floor(rnd(i, 4) * (x > 0 ? 3 : 2))]), x + Math.cos(a) * r, 0.29 * s + (0.3 - r) * 0.3, z + Math.sin(a) * r, root); }
  };
  for (const s of [-1, 1]) {
    const x = s * 11.2, z = -0.5;
    for (const [dx, dz] of [[-1.2, -0.8], [1.2, -0.8], [-1.2, 0.8], [1.2, 0.8]]) cyl(0.055, 0.07, 2.3, wood, x + dx, 1.15, z + dz, root);
    box(2.7, 0.08, 1.9, flat(s > 0 ? "#2a6fd0" : "#d9342b"), x, 2.32, z, root, { rz: 0 });
    cloth(root, x, 2.3, z + 0.96, 0, 2.7, 0.42, s > 0 ? "#f4c430" : "#2e8b57", { seed: s + 3, amp: 0.1 });
    box(2.3, 0.5, 0.8, wood, x, 0.25, z + 0.1, root);
    basket(x - 0.7, z + 1.25); basket(x + 0.3, z + 1.45, 0.85); basket(x + 1.15, z + 1.15, 0.7);
  }
  const pot = new THREE.LatheGeometry([[0, 0], [0.2, 0.02], [0.32, 0.24], [0.27, 0.46], [0.13, 0.55], [0.19, 0.63]].map(([a, b]) => new THREE.Vector2(a, b)), 18);
  for (const [x, z, k] of [[-5.9, -8.2, 1.1], [5.9, -8.3, 1], [-6.5, -8.0, 0.8], [13.4, 1.2, 1]]) mesh(pot, gold(), x, 0, z, root).scale.setScalar(k);

  // the deul beyond the wall, with the great flag on its summit
  const temple = model("temple", { h: 44 }); temple.position.set(0, 0.6, -56); root.add(temple);
  temple.updateMatrixWorld(true);
  const top = new THREE.Vector3(0, -1, 0), q = new THREE.Vector3();
  temple.traverse((m) => { if (!m.isMesh) return; const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i += 1) { q.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); if (q.y > top.y) top.copy(q); } });
  cyl(0.12, 0.12, 3.6, wood, top.x, top.y + 1.0, top.z, root);
  flag(root, top.x, top.y + 1.9, top.z, "#e0261e", 3.4); flag(root, top.x, top.y - 0.3, top.z, "#ffcf2a", 2.0);

  // trees, houses and palms around
  const big = new Inst("peepal"); big.add(-24, 0, -3, 11, 0.7).add(26, 0, -4, 10, 2.1); big.build(root);
  let i = 0;
  for (const s of [-1, 1]) for (let z = -6; z <= 30; z += 9) house(root, s * (27 + rnd(i, 1) * 3), 0, z, (-s * Math.PI) / 2, { i: i++ + 1, w: 7, h: 3.4 + rnd(i, 4) * 1.6 });
  palms(root, [[-30, 0, -16, 13], [31, 0, -15, 12], [-38, 0, -30, 14], [36, 0, -38, 13], [-23, 0, -24, 11], [24, 0, -27, 12], [-33, 0, 8, 12], [34, 0, 14, 11], [-44, 0, -8, 13], [45, 0, -20, 12]]);
  scatterTrees(root, 520, (j, r) => { const x = -190 + r(1) * 380, z = -190 + r(2) * 300; return Math.abs(x) < 34 && z > -85 && z < 45 ? null : [x, z]; });
  shrubs(root, 260, (j, r) => { const x = -45 + r(1) * 90, z = -25 + r(2) * 55; return Math.abs(x) < 23 && z > -14 ? null : [x, z]; });

  // life: pigeons on the paving, on the wall and over the tower
  const doves = [
    pigeons(root, { n: 9, cx: 7.6, cz: -1.2, rx: 1.8, rz: 1.8, sky: [3, 8, -5], seed: 25 }),
    pigeons(root, { n: 7, cx: -7.8, cz: 0.8, rx: 1.7, rz: 1.5, sky: [-4, 9, -6], seed: 29 }),
    pigeons(root, { n: 6, cx: 11, cz: WALL_Z - 0.2, rx: 4.5, rz: 0.2, y: 5.55, sky: [8, 11, -8], seed: 33 }),
    pigeons(root, { n: 5, cx: -13, cz: WALL_Z - 0.2, rx: 4, rz: 0.2, y: 5.55, sky: [-9, 10, -9], seed: 37 }),
  ];
  flock(root, { n: 16, at: [top.x, top.y - 9, top.z], r: [13, 11], speed: 0.34, size: 0.65, color: ["#8f95a6", "#c8ccd8", "#6a7084"], seed: 6 });
  flock(root, { n: 7, at: [-6, 17, -28], r: [18, 9], speed: 0.22, size: 0.55, color: "#2a2630", seed: 12 });
  motes(root, 80, { at: [0, 2.2, -3], box: [18, 4, 12] });
  fireflies(root, 70, { at: [-20, 1.8, -2], box: [10, 2.5, 14], seed: 43 });
  fireflies(root, 70, { at: [21, 1.8, -2], box: [10, 2.5, 14], seed: 47 });

  // alarm: smoke columns beyond the town, glow on their feet, ash in the air
  const columns = [[-52, -72, 1], [40, -98, 1.15], [-16, -128, 1.35], [70, -48, 0.8], [-76, -30, 0.7]].map(([x, z, k], j) => {
    const s = smoke(root, 55, { at: [x, 3, z], radius: 2.2 * k, height: 46 * k, size: 5 * k, grow: 15 * k, color: "#2c2026", glowColor: "#ff6a1e", opacity: 0.82, rate: 0.045, drift: 16, seed: 201 + j * 7, k: 0 });
    const g = glow(root, x, 7, z, 22 * k, "#ff6a1e", 0); s.material.fog = false; s.material.needsUpdate = true;
    return { s, g };
  });
  const ash = embers(root, 130, { at: [0, 0.5, -8], radius: 18, height: 9, size: 0.045, seed: 261, k: 0 });
  let alarmK = 0, base = "day", open = 1;
  const DUSK_ALARM = { zenith: "#31246a", horizon: "#ff6d28", ground: "#7a3c2c", sun: "#ff8434", sunI: 2.5, hemiS: "#a08ad8", hemiG: "#7a3a26", hemiI: 1.1, fog: "#c05a44", near: 110, far: 700, clouds: 0.62, dir: [-0.62, 0.3, 0.55], env: 0.3, stars: 0, disc: "#ff7a14", exposure: 0.98, tint: "#ffd6bc", fill: "#ffcfae", fillI: 1.05 };
  control(root, (t) => {
    columns.forEach(({ s, g }, j) => { s.visible = alarmK > 0.001; s.material.uniforms.uK.value = smooth(j * 0.1, j * 0.1 + 0.55, alarmK); g.visible = alarmK > 0.001; g.material.opacity = 0.55 * alarmK * (0.8 + 0.14 * Math.sin(t * 5 + j) + 0.1 * Math.sin(t * 13 + j * 3)); });
    ash.visible = alarmK > 0.05; ash.material.uniforms.uK.value = alarmK;
    doves.forEach((d) => d.scatter(smooth(0.15, 0.8, alarmK)));
    doors.forEach((d, j) => { d.rotation.y = (j ? -1 : 1) * 1.75 * open; });
  });
  const set = {
    root, preset: "day", preset_override: null, shadowSize: 24, temple,
    anchors: {
      stage: [0, 0, 0], stageR: 4.5, gate: [0, 0, WALL_Z + 1.4], doorway: [0, 0, WALL_Z], steps: [0, 1.0, WALL_Z - 3.5],
      lionL: [-4.35, 1.09, -7.35], lionR: [4.35, 1.09, -7.35], stallL: [-11.2, 0, 1.4], stallR: [11.2, 0, 1.4], deulTop: [top.x, top.y, top.z],
    },
    // alarm(k): 0 calm day, 1 dusk with smoke beyond the town and pigeons up. from: preset to blend from
    alarm(k, from = "day") { alarmK = clamp(k); base = from; set.preset_override = alarmK > 0 ? mixPreset(base, DUSK_ALARM, alarmK) : null; oil.set(1); },
    // gate(k): 1 doors open (default), 0 shut
    gate(k) { open = clamp(k); },
    reset() { alarmK = 0; open = 1; set.preset_override = null; },
  };
  return set;
}
