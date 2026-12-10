// Puri: grand road with the three raths, the present-day home veranda, and the temple's Jaya-Vijaya gate.
import * as THREE from "three";
import { model, terrain, water, house, flagPole, flag, lamp, particles, palms, mesh, box, cyl, pbr, flat, gold, rnd, smooth, fbm, glow } from "../world/kit.js";
import { Crowd } from "../cast/actor.js";
import { scatterTrees, shrubs } from "./common.js";
import { buildDeity, buildSudarshana } from "../world/idols.js";

export const RATH = { n: [0, 0, 0], t: [-17, 0, -26], d: [16, 0, -46], deck: 3.31 };

export function puri_danda() {
  const root = new THREE.Group();
  const height = (x, z) => (Math.abs(x) < 34 ? 0 : smooth(34, 70, Math.abs(x)) * (fbm(x * 0.04, z * 0.04) - 0.3) * 3);
  root.add(terrain({ w: 520, d: 520, sx: 130, sz: 130, height, paint: (x, z) => (Math.abs(x) < 21 ? { dirt: 0.35 + fbm(x * 0.1, z * 0.1) * 0.2 } : Math.abs(x) < 34 ? { dirt: 0.6 } : { grass: smooth(34, 60, Math.abs(x)) * 0.85, dry: 0.15 }) }));
  const temple = model("temple", { h: 52 }); temple.position.set(0, 0, -138); root.add(temple);
  const raths = {};
  for (const [k, name] of [["n", "rathN"], ["t", "rathT"], ["d", "rathD"]]) { const r = model(name, { scale: 1 }); r.position.set(...RATH[k]); root.add(r); raths[k] = r; }
  for (const [k, kind] of [["n", "jagannath"], ["t", "balabhadra"], ["d", "subhadra"]]) {
    const d = buildDeity(kind); d.position.set(RATH[k][0], RATH.deck + 0.05, RATH[k][2] + 0.25); d.scale.setScalar(1.05); root.add(d);
    if (kind === "subhadra") { const s = buildSudarshana(); s.position.set(RATH[k][0] + 1.2, RATH.deck, RATH[k][2] + 0.4); root.add(s); }
  }
  let i = 0;
  for (const side of [-1, 1]) {
    for (let z = -96; z <= 84; z += 9.4) house(root, side * (27 + rnd(i, 1) * 2), 0, z + rnd(i, 2) * 2, (-side * Math.PI) / 2, { w: 7 + rnd(i, 3) * 1.6, h: 3.2 + rnd(i, 4) * 2.2, i: i++ });
    for (let z = -90; z <= 80; z += 12) house(root, side * (40 + rnd(i, 1) * 4), height(side * 40, z), z, (-side * Math.PI) / 2, { w: 8, h: 4.4 + rnd(i, 4) * 3, i: i++ });
    for (let z = -80; z <= 76; z += 22) flagPole(root, side * 22.5, 0, z, 7.5, ["#f5731f", "#d9342b", "#f4c430", "#2e8b57"][(i++) % 4], 1.5);
  }
  // marigold torans across the road ends
  const toran = new THREE.Group(); root.add(toran);
  for (const z of [-60, 44]) for (let x = -23; x <= 23; x += 0.7) { const y = 8.4 - Math.cos((x / 23) * (Math.PI / 2)) * 1.4; mesh(new THREE.SphereGeometry(0.2, 8, 6), flat(Math.floor(x * 2) % 2 ? "#ff9a1f" : "#ffd23b", 0.7), x, y, z, toran, { cast: false }); }
  for (const z of [-60, 44]) for (const x of [-23.3, 23.3]) cyl(0.22, 0.26, 9, pbr("rough_wood", 1, "#8a5530"), x, 4.5, z, root);
  const pl = [];
  for (let j = 0; j < 150; j++) { const side = j % 2 ? 1 : -1; pl.push([side * (48 + rnd(j, 5) * 34), height(side * 55, 0), -150 + rnd(j, 6) * 300, 9 + rnd(j, 7) * 5]); }
  palms(root, pl);
  scatterTrees(root, 260, (j, r) => [(r(1) < 0.5 ? -1 : 1) * (60 + r(2) * 170), -230 + r(3) * 420], height, ["mango", "peepal", "island"], [7, 13]);
  const sea = water(500, 160, 0.4, { color: "#0d6f8e", cz: 300 }); root.add(sea);
  // crowd: dense on the road, clear around the raths and a strip in front of the hero rath
  const clear = (x, z) => Object.values(RATH).slice(0, 3).some((p) => Math.abs(x - p[0]) < 7.4 && z - p[2] > -7.2 && z - p[2] < 10);
  const members = [];
  for (let j = 0; j < 5200; j++) {
    const x = -22 + rnd(j, 11) * 44, z = -92 + rnd(j, 12) * 170;
    if (clear(x, z)) continue;
    members.push({ x, y: 0, z, mode: rnd(j, 13) < 0.3 ? "cheer" : rnd(j, 13) < 0.62 ? "back" : "stand" });
  }
  const crowd = new Crowd("town", members); root.add(crowd.mesh);
  const petals = particles(root, 700, { box: [30, 16, 34], at: [0, 1, 2], speed: [0.2, -1.1, 0.1], size: 0.09 }); petals.visible = true;
  const idols = root.children.filter((o) => /^Deity_/.test(o.name));
  // open a corridor in the crowd between two ground points (for a camera looking at someone)
  const hole = (ax, az, bx, bz, r, t) => {
    const dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1;
    crowd.update(t, (m) => { const k = Math.max(0, Math.min(1, ((m.x - ax) * dx + (m.z - az) * dz) / L)); return Math.hypot(m.x - ax - dx * k, m.z - az - dz * k) < r ? { s: 0.001 } : null; });
  };
  // rolling: every wheel gets a pivot at its hub; roll(d) moves raths and idols d metres toward +z
  root.updateMatrixWorld(true);
  const pivots = [], homes = [];
  for (const r of Object.values(raths)) {
    const wheels = []; r.traverse((o) => { if (/^wheel_[LR]/.test(o.name) && !/^wheel_[LR]/.test(o.parent.name)) wheels.push(o); });
    for (const w of wheels) { const pivot = new THREE.Group(); pivot.position.copy(r.worldToLocal(new THREE.Box3().setFromObject(w).getCenter(new THREE.Vector3()))); r.add(pivot); pivot.updateMatrixWorld(true); pivot.attach(w); pivots.push(pivot); }
    homes.push([r, r.position.z]);
  }
  for (const o of root.children) if (/^Deity_|Sudarshana/.test(o.name)) homes.push([o, o.position.z]);
  const roll = (d) => { for (const [o, z] of homes) o.position.z = z + d; for (const p of pivots) p.rotation.x = d / 1.15; };
  return { root, preset: "day", crowds: [crowd], crowd, hole, roll, shadowSize: 34, raths, idols, petals, anchors: RATH,
    reset: () => { crowd.mesh.visible = true; petals.visible = true; raths.n.visible = true; if (idols[0]) idols[0].visible = true; roll(0); },
    tick: (t) => { crowd.update(t); sea.userData.tick(t); } };
}

// present day: aja and mili on the raised veranda of a Puri house, temple flag beyond the roofs
export function veranda_today() {
  const root = new THREE.Group();
  root.add(terrain({ w: 400, d: 400, sx: 80, sz: 80, paint: (x, z) => (Math.hypot(x, z) < 9 ? { dirt: 0.5 } : { grass: 0.55, dirt: 0.2 }) }));
  const floor = pbr("clay_plaster", [5, 2], "#e08a62", 0.9, { boost: 1.5 }), wall = pbr("clay_plaster", 3, "#ffe6b4", 0.92, { boost: 2.3 }), wood = pbr("rough_wood", 1, "#7a4a28", 0.8), red = flat("#a8342a"), white = flat("#e2d4ba");
  box(11, 0.5, 4.2, floor, -1, 0.25, -1.2, root);
  box(6.4, 4.2, 0.4, wall, -3.3, 2.6, -3.4, root);
  box(6.5, 0.5, 0.45, red, -3.3, 0.75, -3.38, root);
  box(4.6, 0.9, 0.35, wall, 2.2, 0.95, -3.4, root); box(4.7, 0.16, 0.5, white, 2.2, 1.45, -3.4, root);
  // door, window and painted chita patterns
  box(1.5, 2.6, 0.12, wood, -4.2, 1.8, -3.16, root); box(1.9, 0.22, 0.16, red, -4.2, 3.2, -3.15, root);
  box(1.3, 1.2, 0.1, flat("#31221c"), -1.6, 2.4, -3.18, root); for (let k = -2; k <= 2; k++) box(0.07, 1.2, 0.14, wood, -1.6 + k * 0.26, 2.4, -3.14, root); box(1.6, 0.16, 0.24, white, -1.6, 1.74, -3.12, root);
  for (let k = 0; k < 13; k++) mesh(new THREE.CircleGeometry(0.09, 10), white, -6.1 + k * 0.48, 4.1, -3.17, root, { cast: false });
  for (const x of [-6.2, 4.2]) { cyl(0.16, 0.2, 3.4, wood, x, 2.2, 0.55, root); box(0.55, 0.18, 0.55, red, x, 3.85, 0.55, root); }
  box(12, 0.24, 5.2, pbr("thatch_roof_angled", [5, 2], "#d9a95e", 1), -1, 4.55, -1.1, root, { rx: 0.1 });
  // bench for aja
  box(1.9, 0.12, 0.8, wood, -1.2, 0.79, -1.5, root); for (const [x, z] of [[-2.05, -1.8], [-0.35, -1.8], [-2.05, -1.2], [-0.35, -1.2]]) box(0.1, 0.24, 0.1, wood, x, 0.62, z, root);
  // tulsi chaura
  box(0.8, 0.9, 0.8, flat("#d9534a"), 3.6, 0.45, 2.2, root); box(0.95, 0.14, 0.95, white, 3.6, 0.97, 2.2, root);
  for (let k = 0; k < 26; k++) mesh(new THREE.SphereGeometry(0.11, 7, 6), flat("#3f8a37"), 3.6 + (rnd(k, 1) - 0.5) * 0.6, 1.15 + rnd(k, 2) * 0.55, 2.2 + (rnd(k, 3) - 0.5) * 0.6, root);
  const d1 = lamp(root, 3.6, 1.04, 2.62, { s: 0.8, seed: 3 }); void d1;
  // pots
  const pot = new THREE.LatheGeometry([[0, 0], [0.22, 0.02], [0.34, 0.25], [0.28, 0.48], [0.14, 0.56], [0.19, 0.64]].map(([a, b]) => new THREE.Vector2(a, b)), 18);
  mesh(pot, flat("#b5552f", 0.7), 3.2, 0.5, -2.6, root); mesh(pot, flat("#c4663a", 0.7), 3.9, 0.5, -2.2, root, {});
  // neighbourhood and the great temple far behind
  const temple = model("temple", { h: 40 }); temple.position.set(16, 0, -78); root.add(temple);
  let i = 0;
  for (let x = -34; x <= 40; x += 10) house(root, x + rnd(i, 1) * 2, 0, -24 - rnd(i, 2) * 8, 0, { i: i++ + 2, h: 2.6 + rnd(i, 4) * 1.0 });
  house(root, -13, 0, -4, Math.PI / 2, { i: 3 }); house(root, 17, 0, -9, -Math.PI / 2, { i: 5 });
  palms(root, [[-9, 0, -9, 10], [9.5, 0, -13, 11], [-17, 0, -16, 11], [19, 0, -20, 9], [24, 0, -34, 12], [-26, 0, -30, 12]]);
  scatterTrees(root, 160, (j, r) => { const x = -140 + r(1) * 280, z = -40 - r(2) * 130; return Math.hypot(x - 16, z + 78) < 40 ? null : [x, z]; }, () => 0, ["mango", "peepal"], [6, 11]);
  shrubs(root, 500, (j, r) => { const x = -14 + r(1) * 28, z = 1.6 + r(2) * 12; return Math.abs(x) < 4.5 ? null : [x, z]; });
  return { root, preset: "day", preset_override: { sun: "#ffd9a0", dir: [0.55, 0.5, 0.65], horizon: "#ffd9ae", fog: "#e9cdb0" }, fillI: 0.85, shadowSize: 14, anchors: { bench: [-1.2, 0.5, -1.45], floor: 0.5 } };
}

// the Srimandir gate with the king's stone inscription beside it
function slabTexture() {
  const c = document.createElement("canvas"); c.width = 1024; c.height = 1280; const g = c.getContext("2d");
  g.fillStyle = "#7d746a"; g.fillRect(0, 0, 1024, 1280);
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${rnd(i, 1) < 0.5 ? 0 : 255},${rnd(i, 1) < 0.5 ? 0 : 240},${rnd(i, 1) < 0.5 ? 0 : 220},${rnd(i, 2) * 0.12})`; g.fillRect(rnd(i, 3) * 1024, rnd(i, 4) * 1280, 3 + rnd(i, 5) * 5, 3); }
  g.strokeStyle = "#4a423a"; g.lineWidth = 18; g.strokeRect(40, 40, 944, 1200);
  // worn chisel strokes only: no readable words, so no wrong king is ever named
  for (let row = 0; row < 9; row++) for (let i = 0, x = 90; x < 910; i++) {
    const y = 150 + row * 122, w = 26 + rnd(i, row + 11) * 54;
    for (const [dx, col] of [[3, "#a99f90"], [0, "#453d35"]]) {
      g.strokeStyle = col; g.lineWidth = 9; g.lineCap = "round"; g.beginPath();
      g.moveTo(x + dx, y + rnd(i, row + 23) * 20 + dx);
      g.bezierCurveTo(x + w * 0.2 + dx, y - 34 + dx, x + w * 0.8 + dx, y - 30 + dx, x + w + dx, y + rnd(i, row + 37) * 24 - 6 + dx);
      g.stroke();
    }
    x += w + 16;
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export function temple_gate() {
  const root = new THREE.Group();
  root.add(terrain({ w: 300, d: 300, sx: 60, sz: 60, paint: () => ({ dirt: 0.4 }) }));
  const stone = pbr("large_sandstone_blocks", [2, 3], "#ffdfae", 0.95, { boost: 2.35 }), stone2 = pbr("large_sandstone_blocks", [1, 1], "#f2b684", 0.95, { boost: 2.0 }), dark = flat("#1b100b"), red = flat("#b3352a"), wood = pbr("rough_wood", [1, 2], "#8c3b22", 0.7);
  const paving = pbr("large_sandstone_blocks", [8, 8], "#e8c8a0", 0.95, { boost: 1.6 }); box(26, 0.3, 18, paving, 0, 0.0, 2, root);
  for (let k = 0; k < 3; k++) box(7 - k * 0.5, 0.18, 1.0, stone2, 0, 0.22 + k * 0.18, -3.2 - k * 0.55, root);
  // wall with doorway
  box(9, 7, 1.2, stone, -7, 3.5, -5.6, root); box(9, 7, 1.2, stone, 7, 3.5, -5.6, root);
  box(5.2, 1.5, 1.4, stone2, 0, 6.2, -5.5, root);
  box(4.9, 5.2, 0.2, dark, 0, 3.1, -6.15, root);
  for (const s of [-1, 1]) {
    box(1.15, 4.9, 0.16, wood, s * 1.9, 3.0, -5.6, root, { ry: s * 0.9 });
    for (const [w, y] of [[0.9, 0.4], [0.55, 3.0], [0.9, 5.4]]) box(w, y === 3.0 ? 5 : 0.5, w, stone2, s * 2.75, y === 3.0 ? 3.0 : y, -5.0, root);
    // guardian pillars with brass lamps
    const post = new THREE.Group(); post.position.set(s * 4.1, 0, -3.8); root.add(post);
    box(1.2, 0.5, 1.2, stone2, 0, 0.25, 0, post); cyl(0.3, 0.36, 3.2, stone, 0, 2.1, 0, post, { seg: 16 });
    for (const y of [0.8, 1.9, 3.3]) cyl(0.42, 0.42, 0.18, y === 1.9 ? red : stone2, 0, y, 0, post, { seg: 16 });
    box(0.9, 0.24, 0.9, stone2, 0, 3.82, 0, post); mesh(new THREE.SphereGeometry(0.26, 16, 12), gold(), 0, 4.2, 0, post);
  }
  // stepped Kalinga roof over the gate
  for (let k = 0; k < 7; k++) box(6.6 - k * 0.72, 0.32, 2.0 - k * 0.16, k % 2 ? stone2 : stone, 0, 7.15 + k * 0.42, -5.6, root);
  mesh(new THREE.SphereGeometry(0.55, 18, 12), gold(), 0, 10.35, -5.6, root).scale.y = 0.65;
  flagPole(root, 0, 10.5, -5.6, 2.2, "#d9342b", 1.0);
  for (let x = -11.4; x <= 11.4; x += 0.95) if (Math.abs(x) > 2.6) { box(0.5, 0.5, 0.2, stone2, x, 5.9, -4.98, root, { rz: Math.PI / 4 }); box(0.34, 1.2, 0.14, stone2, x, 4.5, -5.0, root); }
  // inscription slab on the left of the door
  const slabMat = new THREE.MeshStandardMaterial({ map: slabTexture(), roughness: 0.92 });
  box(2.2, 2.8, 0.18, stone2, -5.9, 2.35, -4.95, root);
  const slab = mesh(new THREE.PlaneGeometry(1.95, 2.45), slabMat, -5.9, 2.35, -4.85, root);
  const lamps = [lamp(root, -7.3, 0.9, -4.2, { s: 1.5, light: true, power: 9, seed: 1 }), lamp(root, -4.5, 0.9, -4.2, { s: 1.5, light: true, power: 9, seed: 5 }), lamp(root, 4.9, 0.9, -4.4, { s: 1.5, seed: 8 })];
  for (const x of [-7.3, -4.5, 4.9]) cyl(0.08, 0.2, 0.9, gold(), x, 0.45, x > 0 ? -4.4 : -4.2, root);
  for (let x = -2.3; x <= 2.3; x += 0.23) mesh(new THREE.SphereGeometry(0.11, 8, 6), flat(Math.floor(x * 9) % 2 ? "#ff9a1f" : "#ffd23b"), x, 5.45 - Math.cos((x / 2.3) * 1.57) * 0.35, -4.9, root, { cast: false });
  const temple = model("temple", { h: 40 }); temple.position.set(2, 0, -52); root.add(temple);
  palms(root, [[-14, 0, -9, 11], [14.5, 0, -8, 12], [-19, 0, -3, 10], [20, 0, -16, 11], [-24, 0, -30, 13]]);
  scatterTrees(root, 90, (j, r) => { const x = -120 + r(1) * 240, z = -20 - r(2) * 120; return Math.abs(x - 2) < 30 ? null : [x, z]; });
  return { root, preset: "day", shadowSize: 15, lamps, slab, temple, reset: () => { temple.visible = true; lamps.forEach((l) => (l.visible = true)); }, anchors: { door: [0, 0.75, -4.4], slab: [-5.9, 2.35, -4.8] } };
}
