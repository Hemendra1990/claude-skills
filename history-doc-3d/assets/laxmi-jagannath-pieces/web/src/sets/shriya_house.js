// shriya_house: the yard of Shriya the outcaste woman (poem of Balarama Dasa). Dark dung-washed mud yard with a white
// rice-paste lotus and footprints (chita), mango leaves and ripe paddy over the door, a small mud-walled thatched house with a
// veranda, tulsi, a low courtyard wall with an open gate, paddy fields and mango trees beyond.
// Camera side is +z, the house stands at the back (z < -2). Yard floor top y = 0.1, veranda floor top y = 0.5.
// Controls (call every frame from a shot's run(); reset() restores the defaults each frame):
//   set.chita(lotusK, washK)  lotus drawn 0..1 (1 = finished); washK 0..1 = how much of the yard is freshly washed (1 = all dark)
//   set.mist(k)               ground mist 0..1       set.gold(k)  gold light spreading from the lotus 0..1
//   set.glow(k)               lamp light 0..1        set.light(name, k) light state mixed from the preset: mist | gold | morning | evening | night
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { terrain, palms, lamp, mesh, box, cyl, pbr, flat, rnd, clamp, lerp, smooth, fbm, Inst, glow, mixPreset, PRESETS } from "../world/kit.js";
import { blades, bananas, hens, flock, motes, smoke, mist, cloth, ticker, control, swing, paint, part, solid, ball, rod, limb } from "../world/alive.js";
import { scatterTrees, shrubs, mountains } from "./common.js";
import { hay } from "./road.js";

export const FLOOR = 0.1, VER = 0.5;
export const LOTUS = [0.6, 0.6], GATE = [6.6, 2.25], DOOR = [-0.4, VER, -3.4];
// footprints from the gate to the lotus rim: [x, z]
export const TRAIL = [[6.1, 2.2], [5.6, 2.08], [5.1, 1.96], [4.6, 1.82], [4.1, 1.66], [3.6, 1.5], [3.1, 1.34], [2.65, 1.18], [2.2, 1.02], [1.8, 0.88]];

// yard patch (metres) and its canvas
const YW = 13.65, YH = 11.09, YZ = 0.5, CWID = 2048, CHEI = 1664, PXM = CWID / YW;
const px = (x) => (x + YW / 2) * PXM, pz = (z) => (z - (YZ - YH / 2)) * PXM;

// the worn base of the yard: dark dung wash with finger swirls, straw flecks and soft blotches (drawn once)
function baseYard() {
  const c = document.createElement("canvas"); c.width = CWID; c.height = CHEI; const g = c.getContext("2d");
  g.fillStyle = "#5f4730"; g.fillRect(0, 0, CWID, CHEI);
  for (let i = 0; i < 300; i++) {
    const x = rnd(i, 1) * CWID, y = rnd(i, 2) * CHEI, r = 50 + rnd(i, 3) * 190, dark = rnd(i, 4) < 0.5;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, dark ? "rgba(38,26,16,0.26)" : "rgba(150,112,72,0.18)"); gr.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  g.lineCap = "round";
  for (let i = 0; i < 520; i++) {
    const x = rnd(i, 11) * CWID, y = rnd(i, 12) * CHEI, r = 28 + rnd(i, 13) * 130, a0 = rnd(i, 14) * 6.28, sw = 1.0 + rnd(i, 15) * 1.9;
    g.strokeStyle = rnd(i, 16) < 0.55 ? "rgba(138,106,70,0.11)" : "rgba(36,24,14,0.11)"; g.lineWidth = 6 + rnd(i, 17) * 16;
    g.beginPath(); g.arc(x, y, r, a0, a0 + sw); g.stroke();
  }
  for (let i = 0; i < 2600; i++) {
    const x = rnd(i, 21) * CWID, y = rnd(i, 22) * CHEI, a = rnd(i, 23) * 6.28, l = 5 + rnd(i, 24) * 12;
    g.strokeStyle = rnd(i, 25) < 0.6 ? "rgba(190,150,90,0.5)" : "rgba(30,20,12,0.45)"; g.lineWidth = 1.6;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  // hairline cracks near the edges
  g.strokeStyle = "rgba(26,18,10,0.5)"; g.lineWidth = 2;
  for (let i = 0; i < 70; i++) {
    let x = rnd(i, 31) < 0.5 ? rnd(i, 32) * 140 : CWID - rnd(i, 32) * 140, y = rnd(i, 33) * CHEI;
    g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 5; k++) { x += (rnd(i * 7 + k, 34) - 0.5) * 50; y += (rnd(i * 7 + k, 35) - 0.3) * 60; g.lineTo(x, y); } g.stroke();
  }
  return c;
}

// rice paste: filled petals with fine inner lines; k in 0..1 builds the lotus (centre, inner ring, then the outer ring), the last outer petal grows last
function chitaLotus(g, k) {
  if (k <= 0) return;
  const cx = px(LOTUS[0]), cy = pz(LOTUS[1]), R = PXM;
  const paste = "#fbf4e2", shade = "rgba(176,150,112,0.55)";
  g.save(); g.translate(cx, cy);
  const petal = (a, r0, len, wid, grow = 1) => {
    g.save(); g.rotate(a); const L = len * grow;
    g.beginPath(); g.moveTo(r0, 0); g.bezierCurveTo(r0 + L * 0.3, -wid * grow, r0 + L * 0.8, -wid * 0.7 * grow, r0 + L, 0); g.bezierCurveTo(r0 + L * 0.8, wid * 0.7 * grow, r0 + L * 0.3, wid * grow, r0, 0); g.closePath();
    g.fillStyle = paste; g.fill(); g.lineWidth = 3; g.strokeStyle = shade; g.stroke();
    g.beginPath(); g.moveTo(r0 + L * 0.2, 0); g.lineTo(r0 + L * 0.82, 0); g.lineWidth = 2.2; g.stroke();
    g.restore();
  };
  const ring = (r, w, a = 1) => { g.beginPath(); g.arc(0, 0, r, 0, 6.2832); g.lineWidth = w; g.strokeStyle = paste; g.globalAlpha = a; g.stroke(); g.globalAlpha = 1; };
  const NI = 8, NO = 16;
  const phase = (n) => clamp(k * (1 + 0.02) * 26 - n, 0, 1);       // petal n is drawn while k*26 passes n .. n+1
  // centre disc and dotted heart
  const c0 = clamp(k * 26, 0, 1);
  if (c0 > 0) { g.beginPath(); g.arc(0, 0, 0.19 * R * c0, 0, 6.2832); g.fillStyle = paste; g.fill(); g.lineWidth = 3; g.strokeStyle = shade; g.stroke(); }
  for (let i = 0; i < NI; i++) { const p = phase(1 + i); if (p > 0) petal((i / NI) * 6.2832, 0.16 * R, 0.5 * R, 0.17 * R, smooth(0, 1, p)); }
  for (let i = 0; i < NO; i++) { const p = phase(1 + NI + ((i + 7) % NO)); if (p > 0) petal((i / NO) * 6.2832 + 0.2, 0.52 * R, 0.62 * R, 0.19 * R, smooth(0, 1, p)); }
  const done = k >= 0.999;
  if (k > 0.5) { ring(1.2 * R, 6, 1); ring(1.27 * R, 3, 0.85); }
  if (done || k > 0.9) for (let i = 0; i < 40; i++) { const a = (i / 40) * 6.2832; g.beginPath(); g.arc(Math.cos(a) * 1.42 * R, Math.sin(a) * 1.42 * R, 5.5, 0, 6.2832); g.fillStyle = paste; g.fill(); }
  // vine border with little loops
  if (k > 0.7) {
    g.lineWidth = 5; g.strokeStyle = paste; g.beginPath();
    for (let i = 0; i <= 160; i++) { const a = (i / 160) * 6.2832, r = 1.62 * R + Math.sin(a * 16) * 0.07 * R; const x = Math.cos(a) * r, y = Math.sin(a) * r; i ? g.lineTo(x, y) : g.moveTo(x, y); }
    g.closePath(); g.stroke();
    for (let i = 0; i < 16; i++) { const a = (i / 16) * 6.2832 + 0.2; g.save(); g.rotate(a); g.beginPath(); g.ellipse(1.82 * R, 0, 0.11 * R, 0.055 * R, 0, 0, 6.2832); g.fillStyle = paste; g.fill(); g.restore(); }
  }
  g.restore();
}
// small white footprints (sole, ball, five toes) laid along the trail, left and right feet alternating
function chitaFeet(g) {
  const paste = "rgba(251,244,226,0.96)";
  for (let i = 0; i < TRAIL.length; i++) {
    const [x, z] = TRAIL[i], nx = TRAIL[Math.min(TRAIL.length - 1, i + 1)], pv = TRAIL[Math.max(0, i - 1)];
    const dx = nx[0] - pv[0], dz = nx[1] - pv[1], ang = Math.atan2(-dz, -dx) + (rnd(i, 3) - 0.5) * 0.1, side = i % 2 ? 1 : -1;
    g.save(); g.translate(px(x) + Math.sin(ang) * side * 0.06 * PXM, pz(z) - Math.cos(ang) * side * 0.06 * PXM); g.rotate(ang);
    g.fillStyle = paste;
    g.beginPath(); g.ellipse(-0.05 * PXM, 0, 0.1 * PXM, 0.045 * PXM, 0, 0, 6.2832); g.fill();
    g.beginPath(); g.ellipse(0.07 * PXM, 0, 0.065 * PXM, 0.058 * PXM, 0, 0, 6.2832); g.fill();
    for (let t = 0; t < 5; t++) { g.beginPath(); g.arc(0.16 * PXM, (t - 2) * 0.026 * PXM, 0.014 * PXM + (t === 2 ? 0 : 0.002 * PXM), 0, 6.2832); g.fill(); }
    g.restore();
  }
  // a dotted step line along the veranda edge
  for (let i = 0; i < 46; i++) { g.beginPath(); g.arc(px(-3.5 + i * 0.145), pz(-2.06), 4.5, 0, 6.2832); g.fillStyle = paste; g.fill(); }
  // two small chita motifs by the veranda steps
  for (const x of [-3.15, 2.25]) { g.save(); g.translate(px(x), pz(-1.6)); for (let i = 0; i < 8; i++) { g.rotate(0.7854); g.beginPath(); g.ellipse(0.17 * PXM, 0, 0.12 * PXM, 0.05 * PXM, 0, 0, 6.2832); g.fill(); } g.restore(); }
}

function leafGeo() {
  const s = new THREE.Shape(); s.moveTo(0, 0); s.bezierCurveTo(0.05, -0.05, 0.075, -0.15, 0, -0.34); s.bezierCurveTo(-0.075, -0.15, -0.05, -0.05, 0, 0);
  return new THREE.ShapeGeometry(s, 4);
}
// mango-leaf toran with ripe paddy bunches: a string from (x0,y,z) to (x1,y,z). Returns the hanging group
function toran(parent, x0, x1, y, z) {
  const g = new THREE.Group(); g.position.set((x0 + x1) / 2, y, z); parent.add(g);
  const W = x1 - x0, parts = [];
  const sag = (u) => -Math.sin(u * Math.PI) * 0.1;
  const pieces = [];
  for (let i = 0; i <= 17; i++) {
    const u = i / 17, lx = (u - 0.5) * W, ly = sag(u) - 0.03, geo = leafGeo();
    const sc = 1 + rnd(i, 3) * 0.35; geo.scale(sc, sc * 1.05, sc);
    geo.rotateZ((rnd(i, 4) - 0.5) * 0.35); geo.rotateY((rnd(i, 5) - 0.5) * 0.9); geo.translate(lx, ly, 0);
    pieces.push(paint(geo, i % 3 === 1 ? "#4ea03a" : i % 3 === 2 ? "#2c7a2a" : "#3a8e32"));
    if (i % 3 === 1) { const m = new THREE.SphereGeometry(0.035, 6, 5); m.translate(lx, ly - 0.02, 0.02); pieces.push(paint(m, "#ff9a1f")); }
  }
  parts.push(...pieces);
  const stringGeo = limb([-W / 2, sag(0), 0], [0, sag(0.5) - 0.01, 0], 0.012, 0.012, "#7a5a2a", 4); parts.push(stringGeo);
  parts.push(limb([0, sag(0.5) - 0.01, 0], [W / 2, sag(1), 0], 0.012, 0.012, "#7a5a2a", 4));
  const lm = new THREE.Mesh(mergeGeometries(parts), new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.7 })); lm.castShadow = true; g.add(lm);
  // ripe paddy bunches: stalks bending down from one tie, grain heads golden
  const bunch = (bx, by, n, len, seed) => {
    const b = [];
    b.push(limb([bx - 0.03, by, 0], [bx + 0.03, by - 0.05, 0], 0.03, 0.03, "#8a5a2a", 6));
    for (let i = 0; i < n; i++) {
      const a = rnd(i, seed) * 6.28, spread = 0.03 + rnd(i, seed + 1) * 0.1, L = len * (0.8 + rnd(i, seed + 2) * 0.35);
      const p0 = [bx, by - 0.02, 0], p1 = [bx + Math.cos(a) * spread, by - L * 0.45, Math.sin(a) * spread * 0.7], p2 = [bx + Math.cos(a) * spread * 2.0, by - L * 0.9, Math.sin(a) * spread * 1.4];
      b.push(limb(p0, p1, 0.007, 0.006, "#c8a238", 4), limb(p1, p2, 0.006, 0.005, "#d8b440", 4));
      const head = new THREE.SphereGeometry(0.02, 6, 5).scale(0.8, 3.2, 0.8); head.translate(p2[0], p2[1] - 0.04, p2[2]);
      b.push(paint(head, i % 2 ? "#f0c030" : "#dca81e"));
      const head2 = new THREE.SphereGeometry(0.018, 6, 5).scale(0.8, 2.6, 0.8); head2.translate(p1[0] * 0.5 + p2[0] * 0.5, p2[1] + 0.07, p2[2]);
      b.push(paint(head2, "#f4cc3a"));
    }
    return b;
  };
  const bunches = [].concat(bunch(-W / 2 + 0.05, sag(0) - 0.02, 34, 0.5, 11), bunch(0, sag(0.5) - 0.03, 44, 0.62, 21), bunch(W / 2 - 0.05, sag(1) - 0.02, 34, 0.5, 31), bunch(-W / 4, sag(0.25) - 0.02, 20, 0.34, 41), bunch(W / 4, sag(0.75) - 0.02, 20, 0.34, 51));
  const pm = new THREE.Mesh(mergeGeometries(bunches), new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.6 })); pm.castShadow = true; g.add(pm);
  return g;
}

function tulsiChaura(parent, x, z) {
  const g = new THREE.Group(); g.position.set(x, FLOOR, z); parent.add(g);
  const mud = pbr("clay_plaster", 1, "#d6a070", 0.95, { boost: 1.35 }), red = flat("#b5472a"), white = flat("#f6eed8");
  box(0.84, 0.16, 0.84, mud, 0, 0.08, 0, g); box(0.62, 0.62, 0.62, mud, 0, 0.47, 0, g);
  box(0.66, 0.06, 0.66, red, 0, 0.5, 0, g, { cast: false }); box(0.78, 0.1, 0.78, white, 0, 0.83, 0, g);
  const leaves = [];
  for (let i = 0; i < 90; i++) {
    const h = rnd(i, 2), r = (1 - h * 0.6) * 0.3, an = rnd(i, 1) * 6.28, m = new THREE.SphereGeometry(0.045 + rnd(i, 4) * 0.025, 6, 5).scale(1, 0.55, 1.4);
    m.rotateY(rnd(i, 6) * 3); m.translate(Math.cos(an) * r * rnd(i, 7), 0.98 + h * 0.5, Math.sin(an) * r * rnd(i, 8)); leaves.push(paint(m, i % 3 === 0 ? "#2a7a28" : i % 3 === 1 ? "#3f9a30" : "#68b43a"));
  }
  for (let i = 0; i < 6; i++) { const an = i * 1.05; leaves.push(limb([0, 0.88, 0], [Math.cos(an) * 0.18, 1.25 + (i % 2) * 0.12, Math.sin(an) * 0.18], 0.012, 0.008, "#4a7a2a", 4)); }
  leaves.push(limb([0, 0.88, 0], [0, 1.35, 0], 0.03, 0.02, "#5a7a30"));
  solid(leaves, g);
  lamp(g, 0, 0.16, 0.36, { s: 0.55, seed: 9 });
  return g;
}

function mana(parent, x, z, s = 1) {
  const g = new THREE.Group(); g.position.set(x, FLOOR, z); g.scale.setScalar(s); parent.add(g);
  const cane = new THREE.MeshStandardMaterial({ color: "#c79a4a", roughness: 0.9 });
  const wall = new THREE.CylinderGeometry(0.17, 0.14, 0.24, 18, 1, true); wall.translate(0, 0.12, 0);
  const m = new THREE.Mesh(wall, new THREE.MeshStandardMaterial({ color: "#c79a4a", roughness: 0.9, side: THREE.DoubleSide })); m.castShadow = true; g.add(m);
  for (const yy of [0.04, 0.12, 0.2]) mesh(new THREE.TorusGeometry(yy < 0.1 ? 0.145 : 0.17, 0.008, 6, 20), flat("#7a4a22"), 0, yy, 0, g, { rx: Math.PI / 2 }).scale.setScalar(1 + (0.12 - Math.abs(yy - 0.12)) * 0.1);
  cyl(0.14, 0.14, 0.01, cane, 0, 0.01, 0, g);
  // heaped ripe paddy
  const grain = new THREE.ConeGeometry(0.17, 0.14, 18).translate(0, 0.3, 0);
  mesh(grain, flat("#e0aa2a", 0.55), 0, 0, 0, g);
  for (let i = 0; i < 90; i++) { const a = rnd(i, 1) * 6.28, r = Math.sqrt(rnd(i, 2)) * 0.13, y = 0.3 + (1 - r / 0.17) * 0.07; mesh(new THREE.SphereGeometry(0.014, 5, 4).scale(0.7, 1.7, 0.7), flat(i % 3 ? "#f2c43c" : "#c98e1e", 0.5), Math.cos(a) * r, y, Math.sin(a) * r, g, { cast: false }).rotation.set(rnd(i, 3) * 3, rnd(i, 4) * 6, 0); }
  // three betel nuts on top, and a small brass bowl of turmeric water beside it
  for (const [bx, bz] of [[-0.03, 0.01], [0.04, 0.03], [0.0, -0.04]]) mesh(new THREE.SphereGeometry(0.03, 8, 6), flat("#5a3a22", 0.5), bx, 0.42, bz, g);
  return g;
}
function brassBowl(parent, x, z) {
  const g = new THREE.Group(); g.position.set(x, FLOOR, z); parent.add(g);
  const pts = [[0, 0], [0.07, 0.0], [0.11, 0.05], [0.14, 0.1], [0.135, 0.11], [0.0, 0.11]].map(([a, b]) => new THREE.Vector2(a, b));
  mesh(new THREE.LatheGeometry(pts, 20), new THREE.MeshStandardMaterial({ color: "#d8a62e", metalness: 0.8, roughness: 0.32, side: THREE.DoubleSide, envMapIntensity: 1.1 }), 0, 0, 0, g);
  mesh(new THREE.CircleGeometry(0.128, 20), flat("#f0b818", 0.25), 0, 0.092, 0, g, { rx: -Math.PI / 2, cast: false });          // turmeric water
  for (const [bx, bz] of [[-0.03, 0.0], [0.03, 0.02], [0.0, -0.035]]) mesh(new THREE.SphereGeometry(0.026, 8, 6), flat("#5a3a22", 0.5), bx, 0.1, bz, g);
  return g;
}
// the clay bowl of white rice paste the lotus is drawn from
function pasteBowl(parent, x, z) {
  const g = new THREE.Group(); g.position.set(x, FLOOR, z); parent.add(g);
  const pts = [[0, 0], [0.08, 0.0], [0.15, 0.06], [0.19, 0.13], [0.185, 0.145], [0.0, 0.145]].map(([a, b]) => new THREE.Vector2(a, b));
  mesh(new THREE.LatheGeometry(pts, 22), new THREE.MeshStandardMaterial({ color: "#b4552e", roughness: 0.85, side: THREE.DoubleSide }), 0, 0, 0, g);
  mesh(new THREE.CircleGeometry(0.17, 22), flat("#fbf4e2", 0.5), 0, 0.12, 0, g, { rx: -Math.PI / 2, cast: false });
  return g;
}
function pots(parent, list) {
  const lathe = new THREE.LatheGeometry([[0, 0], [0.2, 0.02], [0.32, 0.22], [0.26, 0.44], [0.12, 0.52], [0.17, 0.6]].map(([a, b]) => new THREE.Vector2(a, b)), 18);
  list.forEach(([x, y, z, s, c], i) => mesh(lathe, flat(c || (i % 2 ? "#c4663a" : "#a84a28"), 0.7), x, y, z, parent).scale.setScalar(s));
}

export function shriya_house() {
  const root = new THREE.Group();
  // ---- ground: dirt in and around the yard, the beaten path out of the gate, grass and stubble beyond
  const inYard = (x, z) => Math.abs(x) < 7.4 && z > -5.6 && z < 6.6;
  const onPath = (x, z) => x > 6 && Math.abs(z - (GATE[1] + Math.sin((x - 6) * 0.12) * 1.1)) < 1.0;
  const height = (x, z) => (Math.abs(x + 0.2) < 3.4 && z > -6.9 && z < -2.1 ? VER : Math.abs(x) < 6.7 && z > -5.0 && z < 6.0 ? FLOOR : 0);
  root.add(terrain({ w: 300, d: 300, sx: 150, sz: 150, height: () => 0, paint: (x, z) => (inYard(x, z) ? { dirt: 0.95 } : onPath(x, z) ? { dirt: 0.8, grass: 0.12 } : { grass: smooth(8, 22, Math.hypot(x, z)) * 0.55, dry: smooth(8, 24, Math.hypot(x, z)) * 0.3, dirt: 0.3 }) }));
  const mt = mountains(230, 390, 40, 6);
  root.add(terrain({ w: 900, d: 900, sx: 160, sz: 160, height: (x, z) => (Math.abs(x) < 150 && Math.abs(z) < 150 ? -1.2 : mt(x, z) - 0.05), paint: (x, z, y) => (y > 8 ? { grass: 0.5, slopeRock: 1 } : { grass: 0.8, dry: 0.2 }) }));

  // ---- the yard slab with its painted floor
  const base = baseYard();
  const canvas = document.createElement("canvas"); canvas.width = CWID; canvas.height = CHEI; const g2 = canvas.getContext("2d");
  const tex = new THREE.CanvasTexture(canvas); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  let lotusK = 1, washK = 1, lastKey = "";
  const redraw = () => {
    const key = `${Math.round(lotusK * 60)}|${Math.round(washK * 24)}`;
    if (key === lastKey) return; lastKey = key;
    g2.globalCompositeOperation = "source-over"; g2.drawImage(base, 0, 0);
    if (washK < 0.999) {   // the part not yet washed lies pale and dusty; the washed part grows round the woman working
      const dust = document.createElement("canvas"); dust.width = CWID; dust.height = CHEI; const d = dust.getContext("2d");
      d.fillStyle = "rgba(168,138,96,0.58)"; d.fillRect(0, 0, CWID, CHEI);
      for (let i = 0; i < 260; i++) { d.strokeStyle = "rgba(200,170,120,0.35)"; d.lineWidth = 3; d.beginPath(); const x = rnd(i, 3) * CWID, y = rnd(i, 4) * CHEI; d.moveTo(x, y); d.lineTo(x + 20 + rnd(i, 5) * 30, y + (rnd(i, 6) - 0.5) * 20); d.stroke(); }
      d.globalCompositeOperation = "destination-out";
      const cx = px(-0.2), cy = pz(1.6), rx = lerp(1.1, 4.4, washK) * PXM, ry = lerp(0.8, 2.9, washK) * PXM;
      d.save(); d.translate(cx, cy); d.scale(1, ry / rx);
      const gr = d.createRadialGradient(0, 0, rx * 0.55, 0, 0, rx); gr.addColorStop(0, "rgba(0,0,0,1)"); gr.addColorStop(1, "rgba(0,0,0,0)"); d.fillStyle = gr; d.beginPath(); d.arc(0, 0, rx, 0, 6.2832); d.fill(); d.restore();
      d.lineCap = "round"; d.lineWidth = 0.36 * PXM;   // the broad palm strokes
      for (let i = 0; i < 9; i++) { d.strokeStyle = `rgba(0,0,0,${i < washK * 11 ? 0.9 : 0})`; d.beginPath(); d.arc(cx + (i % 3 - 1) * 0.5 * PXM, cy + 0.2 * PXM, (0.9 + i * 0.28) * PXM, 3.4 + i * 0.1, 5.9 - i * 0.05); d.stroke(); }
      g2.drawImage(dust, 0, 0);
    }
    chitaLotus(g2, lotusK);
    if (lotusK > 0) chitaFeet(g2);
    tex.needsUpdate = true;
  };
  redraw();
  const slabMat = pbr("clay_plaster", [6, 5], "#caa07a", 0.95, { boost: 1.1 });
  box(13.7, FLOOR, 11.1, slabMat, 0, FLOOR / 2, YZ, root);
  const floorMesh = mesh(new THREE.PlaneGeometry(YW, YH), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.92, metalness: 0 }), 0, FLOOR + 0.004, YZ, root, { rx: -Math.PI / 2, cast: false });
  void floorMesh;

  // ---- the house: mud walls, red-oxide plinth band, thatch roof, veranda with posts
  const wallMud = pbr("clay_plaster", [3, 1], "#f4c890", 0.95, { boost: 1.5 }), oxide = pbr("clay_plaster", [3, 1], "#cc5230", 0.95, { boost: 1.35 }), lime = flat("#f3e9d2"), wood = pbr("rough_wood", 1, "#8a5528", 0.85, { boost: 1.25 }), dark = flat("#1d120b");
  const plinthMat = pbr("clay_plaster", [4, 1], "#d09064", 0.95, { boost: 1.3 });
  box(7.0, VER - FLOOR, 4.7, plinthMat, -0.2, (VER + FLOOR) / 2, -4.55, root);           // raised plinth (pindi) x -3.7 .. 3.3? keep inside
  box(7.1, 0.08, 4.8, oxide, -0.2, VER - 0.04, -4.55, root, { cast: false });
  const HX = -0.2, hw = 5.6, hz0 = -6.7, hz1 = -3.4, wallH = 2.15, top = VER + wallH;
  // walls with a door opening x -0.9 .. 0.1 and a window
  box(hw, wallH, 0.35, wallMud, HX, VER + wallH / 2, hz0 + 0.17, root);                    // back
  for (const s of [-1, 1]) box(0.35, wallH, hz1 - hz0, wallMud, HX + s * (hw / 2 - 0.17), VER + wallH / 2, (hz0 + hz1) / 2, root);
  const fz = hz1 - 0.17;
  box(2.1, wallH, 0.35, wallMud, -1.95, VER + wallH / 2, fz, root); box(2.5, wallH, 0.35, wallMud, 1.35, VER + wallH / 2, fz, root);
  box(1.0, wallH - 1.95, 0.35, wallMud, -0.4, VER + 1.95 + (wallH - 1.95) / 2, fz, root);   // above the door
  box(hw + 0.02, 0.62, 0.38, oxide, HX, VER + 0.31, fz + 0.01, root, { cast: false });       // red-oxide band along the front foot
  box(0.9, 0.04, 0.4, lime, -0.4, VER + 0.02, fz + 0.01, root, { cast: false });
  box(hw + 0.02, 0.06, 0.38, lime, HX, VER + 0.64, fz + 0.01, root, { cast: false });
  // dark doorway: wooden frame, one open leaf, black room behind
  box(0.12, 2.0, 0.42, wood, -0.92, VER + 1.0, fz, root); box(0.12, 2.0, 0.42, wood, 0.12, VER + 1.0, fz, root); box(1.16, 0.14, 0.44, wood, -0.4, VER + 2.0, fz, root);
  box(1.0, 1.94, 0.1, dark, -0.4, VER + 0.97, hz1 - 0.9, root, { cast: false });
  box(1.0, 0.02, 0.8, flat("#3a2616"), -0.4, VER + 0.01, hz1 - 0.5, root, { cast: false });
  const leaf = new THREE.Group(); leaf.position.set(0.1, VER, fz + 0.2); leaf.rotation.y = -1.9; root.add(leaf);
  box(0.5, 1.9, 0.07, wood, -0.25, 0.95, 0, leaf);
  // window with bars
  box(0.7, 0.62, 0.4, dark, 1.5, VER + 1.35, fz, root); for (let k = -2; k <= 2; k++) box(0.045, 0.64, 0.05, wood, 1.5 + k * 0.14, VER + 1.35, fz + 0.2, root);
  box(0.9, 0.08, 0.5, lime, 1.5, VER + 1.02, fz + 0.02, root, { cast: false }); box(0.9, 0.08, 0.5, lime, 1.5, VER + 1.7, fz + 0.02, root, { cast: false });
  // thatch roof (gable over the room and the veranda), pale ridge cap
  const rz0 = hz0 - 0.5, rz1 = -1.9, rzm = (rz0 + rz1) / 2, ridge = top + 1.95, roofL = hw + 1.3;
  const thatch = pbr("thatch_roof_angled", [5, 2], "#ffd88a", 1, { boost: 1.65 });
  for (const s of [-1, 1]) {   // two thatch slopes, tilted from the eaves up to the ridge
    const ez = s < 0 ? rz0 : rz1, dz = rzm - ez, dy = ridge - (top - 0.2), Ls = Math.hypot(dz, dy) + 0.25, ang = Math.atan2(dy, Math.abs(dz));
    const m = box(roofL, 0.3, Ls, thatch, HX, (top - 0.2 + ridge) / 2 + 0.06, (ez + rzm) / 2 + (s < 0 ? -0.02 : 0.02), root);
    m.rotation.x = s < 0 ? ang : -ang;
    m.castShadow = true;
  }
  // gable ends closed with wattle
  for (const s of [-1, 1]) { const ge = new THREE.Shape(); ge.moveTo(rz0 + 0.3, top - 0.2); ge.lineTo(rzm, ridge - 0.35); ge.lineTo(rz1 - 0.3, top - 0.2); ge.closePath(); mesh(new THREE.ShapeGeometry(ge), flat("#9a6a3a", 0.95, { side: THREE.DoubleSide }), HX + s * (hw / 2 - 0.55), 0, 0, root, { ry: -Math.PI / 2, cast: false }); }
  cyl(0.17, 0.17, roofL + 0.2, pbr("thatch_roof_angled", 1, "#c89a4a", 1, { boost: 1.05 }), HX, ridge - 0.12, rzm, root, { rz: Math.PI / 2, seg: 10 });
  // veranda posts under the front eave
  for (const x of [-3.0, -1.3, 0.5, 2.5]) cyl(0.075, 0.09, top - VER + 0.1, wood, x, (top + VER) / 2, -2.3, root, { seg: 10 });
  box(5.9, 0.12, 0.14, wood, HX - 0.1, top - 0.05, -2.3, root);
  // mango leaves and ripe paddy over the door
  const tor = toran(root, -1.3, 0.5, top - 0.12, -2.28);
  swing(root, tor, 0.025, 1.3, 2);
  // chita on the house front: a small white painted lotus beside the door
  const wcv = document.createElement("canvas"); wcv.width = 256; wcv.height = 256; const wg = wcv.getContext("2d"); wg.translate(128, 128); wg.fillStyle = "#fbf4e2"; wg.strokeStyle = "#fbf4e2";
  for (let i = 0; i < 8; i++) { wg.rotate(0.7854); wg.beginPath(); wg.ellipse(60, 0, 40, 17, 0, 0, 6.28); wg.fill(); } wg.beginPath(); wg.arc(0, 0, 22, 0, 6.28); wg.fill();
  const wt = new THREE.CanvasTexture(wcv); wt.colorSpace = THREE.SRGBColorSpace;
  mesh(new THREE.PlaneGeometry(0.62, 0.62), new THREE.MeshStandardMaterial({ map: wt, transparent: true, roughness: 0.9 }), -2.2, VER + 1.3, fz + 0.2, root, { cast: false });
  mesh(new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshStandardMaterial({ map: wt, transparent: true, roughness: 0.9 }), 2.5, VER + 1.35, fz + 0.2, root, { cast: false }).scale.setScalar(0.8);

  // ---- courtyard wall (low, mud with a thatch cap), the gate, pots, tulsi, mana, lamp
  const wallM = pbr("clay_plaster", [5, 1], "#d9a070", 0.95, { boost: 1.4 }), cap = pbr("thatch_roof_angled", [6, 1], "#d8a850", 1, { boost: 1.1 });
  const wallSeg = (x0, z0, x1, z1, h = 1.15) => { const L = Math.hypot(x1 - x0, z1 - z0), a = Math.atan2(x1 - x0, z1 - z0); const g = new THREE.Group(); g.position.set((x0 + x1) / 2, FLOOR, (z0 + z1) / 2); g.rotation.y = a; root.add(g); box(0.4, h, L, wallM, 0, h / 2, 0, g); box(0.55, 0.12, L + 0.1, cap, 0, h + 0.05, 0, g); box(0.42, 0.18, L, oxide, 0, 0.09, 0, g, { cast: false }); };
  wallSeg(-6.6, -5.0, -6.6, 5.9); wallSeg(6.6, -5.0, 6.6, 1.4); wallSeg(6.6, 3.1, 6.6, 5.9);
  wallSeg(-6.6, -5.0, -3.5, -5.0); wallSeg(3.4, -5.0, 6.6, -5.0);
  for (const z of [1.4, 3.1]) { box(0.55, 1.55, 0.55, wallM, 6.6, FLOOR + 0.78, z, root); box(0.7, 0.14, 0.7, oxide, 6.6, FLOOR + 1.62, z, root); }
  const gateLeaf = new THREE.Group(); gateLeaf.position.set(6.4, FLOOR, 3.1); gateLeaf.rotation.y = 1.45; root.add(gateLeaf);   // swung open inside, against the wall
  for (const y of [0.3, 0.75, 1.15]) box(0.07, 0.07, 1.5, wood, 0, y, -0.75, gateLeaf);
  for (let k = 0; k < 7; k++) box(0.05, 1.2, 0.07, wood, 0, 0.62, -0.1 - k * 0.22, gateLeaf);
  pots(root, [[-6.0, FLOOR, -4.3, 0.9], [-5.5, FLOOR, -4.1, 0.75, "#b5552f"], [-5.15, FLOOR, -4.45, 0.82], [5.9, FLOOR, -4.2, 0.85], [5.45, FLOOR, -4.5, 0.7, "#c4663a"]]);
  pots(root, [[3.0, VER, -2.75, 0.8, "#b5552f"], [-3.4, VER, -3.0, 0.7]]);
  tulsiChaura(root, -3.9, -0.9);
  mana(root, 2.55, -0.3);
  brassBowl(root, 3.0, 0.1);
  pasteBowl(root, -1.5, 1.05);
  const lampA = lamp(root, 1.35, FLOOR, -0.8, { s: 0.95, light: true, power: 3.2, seed: 3 });   // the lamp by the lotus
  const flame = lampA.children[1];
  // a mat of drying paddy and sheaves leaned on the wall
  mesh(new THREE.CircleGeometry(0.85, 24), flat("#d8a428", 0.6), -5.1, FLOOR + 0.006, -3.0, root, { rx: -Math.PI / 2, cast: false });
  const sheaves = []; for (let i = 0; i < 90; i++) { const a = rnd(i, 1) * 6.28, r = Math.sqrt(rnd(i, 2)) * 0.8; const m = new THREE.SphereGeometry(0.03, 5, 4).scale(0.7, 1.8, 0.7); m.translate(-5.1 + Math.cos(a) * r, FLOOR + 0.02, -3.0 + Math.sin(a) * r); sheaves.push(paint(m, i % 3 ? "#f2c43c" : "#c98e1e")); }
  solid(sheaves, root);
  for (let i = 0; i < 5; i++) cyl(0.04, 0.12, 1.0, flat(i % 2 ? "#e2b030" : "#d09a22", 0.7), -6.2 + i * 0.11, FLOOR + 0.5, 4.6 + i * 0.04, root, { rz: 0.07 });
  // firewood stack against the back wall
  for (let r = 0; r < 4; r++) for (let k = 0; k < 6 - r; k++) cyl(0.07, 0.07, 1.0, pbr("rough_wood", 1, "#6a3a1a", 0.8), 4.2 + (k + r * 0.5) * 0.16 - 0.3, FLOOR + 0.07 + r * 0.13, -4.5, root, { rz: Math.PI / 2, seg: 8 });

  // ---- hens and the rooster, life around the yard
  hens(root, { n: 5, cx: 4.2, cz: -1.5, rx: 1.6, rz: 1.2, y: FLOOR, seed: 35 });
  // ---- beyond the wall: golden paddy, mango trees, palms, banana, neighbours' roofs, far hills
  const fields = [];
  for (const side of [-1, 1]) for (let ax = 8.6; ax < 42; ax += 0.78) for (let z = -34; z < 20; z += 0.78) {
    const x = side * (ax + (rnd(ax * 7 + z, 2) - 0.5) * 0.3), zz = z + (rnd(ax + z * 5, 3) - 0.5) * 0.3;
    if (onPath(x, zz) || (Math.abs(x) < 10.2 && Math.abs(zz - 2.2) < 1.8) || (side > 0 && ax < 10 && zz > 0 && zz < 5)) continue;
    if (rnd(ax * 3 + z, 9) < 0.14) continue;
    fields.push([x, -0.02, zz, 0.9 + rnd(ax + z, 4) * 0.4]);
  }
  blades(root, fields, { blades: 9, h: 0.66, w: 0.026, spread: 0.24, base: "#8a8a16", tip: "#ffd22a", amp: 0.2, seed: 5 });
  blades(root, Array.from({ length: 700 }, (_, i) => { const side = i % 2 ? 1 : -1, x = side * (7.2 + rnd(i, 61) * 1.4), z = -4.5 + rnd(i, 62) * 10.4; return Math.abs(z - 2.25) < 1.1 && side > 0 ? null : [x, -0.01, z, 0.5 + rnd(i, 63) * 0.6]; }).filter(Boolean), { blades: 9, h: 0.36, w: 0.02, spread: 0.18, base: "#3a7a10", tip: "#c4e63a", amp: 0.2, seed: 7 });
  const mango = new Inst("mango");
  [[-9.6, -0.3, -6.5, 11], [-11.5, -0.2, 3.2, 10], [10.2, -0.2, -7.8, 12], [12.5, -0.2, 7.5, 10.5], [-8.5, -0.2, -13, 12], [8.0, -0.2, -15, 11], [-15, -0.2, -2, 11.5], [16, -0.2, -2, 11], [-5.5, -0.2, -9.5, 10], [4.5, -0.2, -10, 9.5]].forEach(([x, y, z, h], i) => mango.add(x, y, z, h, rnd(i, 5) * 6));
  mango.build(root);
  const peepal = new Inst("peepal"); peepal.add(-12.5, -0.2, -9.5, 11, 0.4); peepal.add(17.5, -0.2, 12, 10, 1.2); peepal.build(root);
  palms(root, [[-8.2, -0.1, -2.0, 10], [8.6, -0.1, -4.6, 11], [-9.4, -0.1, 7.5, 9.5], [10.8, -0.1, 4.2, 10], [-13, -0.1, 8, 11], [14, -0.1, -9, 10.5]]);
  bananas(root, [[-7.6, -0.05, -4.2, 1.05], [-7.9, -0.05, -3.4, 0.9], [7.5, -0.05, -3.8, 1], [7.9, -0.05, 6.2, 0.95]]);
  const huts = new Inst("hut"); [[-18, -12, 3.8], [19.5, -14, 3.6], [-24, 6, 3.7], [26, 8, 3.9]].forEach(([x, z, h], i) => huts.add(x, 0, z, h, (rnd(i, 4) - 0.5) * 0.6 + (x < 0 ? Math.PI / 2 : -Math.PI / 2))); huts.build(root);
  hay(root, -20, 0, -4, 0.8); hay(root, 22.5, 0, -6, 0.9);
  scatterTrees(root, 520, (i, r) => { const side = r(0) < 0.5 ? -1 : 1, x = side * (46 + r(1) * 200), z = -300 + r(2) * 500; return [x, z]; }, () => 0, ["mango", "peepal", "island"], [6, 12]);
  scatterTrees(root, 200, (i, r) => [-60 + r(1) * 120, -300 + r(2) * 250], () => 0, ["mango", "peepal"], [7, 12], 13);
  scatterTrees(root, 120, (i, r) => [-60 + r(1) * 120, 30 + r(2) * 100], () => 0, ["mango", "peepal"], [7, 12], 19);
  shrubs(root, 160, (i, r) => { const side = r(0) < 0.5 ? -1 : 1, x = side * (7.0 + r(1) * 1.2), z = -4.8 + r(2) * 10.8; return Math.abs(z - 2.25) < 1.2 && side > 0 ? null : [x, z]; }, () => 0, 41, "shrub", [0.5, 0.9]);
  for (const [x, z, i] of [[-18, -12, 0], [19.5, -14, 1], [-24, 6, 2]]) smoke(root, 16, { at: [x, 3.6, z], radius: 0.2, height: 6, size: 0.5, grow: 1.8, color: "#e6e0d8", opacity: 0.2, rate: 0.1, drift: 2, seed: 171 + i });
  flock(root, { n: 9, at: [-4, 14, -30], r: [18, 12], speed: 0.2, size: 0.42, color: "#2a2630", seed: 17 });
  motes(root, 70, { at: [0, 1.6, 0], box: [14, 3, 12] });

  // ---- mist (ground level and far), gold light from the lotus, lamp light
  const mistNear = mist(root, 22, { at: [0, 0.2, 0.5], box: [30, 0.9, 16], w: 9, h: 2.4, color: "#f1e6d6", opacity: 0.4, speed: 0.22, seed: 105 });
  const mistFar = mist(root, 20, { at: [0, 0.4, -14], box: [90, 1.2, 40], w: 18, h: 4.2, color: "#e8e2da", opacity: 0.5, speed: 0.16, seed: 113 });
  const goldTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 256; const q = c.getContext("2d"); const r = q.createRadialGradient(128, 128, 0, 128, 128, 128); r.addColorStop(0, "rgba(255,236,160,1)"); r.addColorStop(0.35, "rgba(255,200,90,0.62)"); r.addColorStop(0.7, "rgba(255,170,50,0.2)"); r.addColorStop(1, "rgba(255,150,30,0)"); q.fillStyle = r; q.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const goldDisc = mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ map: goldTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false }), LOTUS[0], FLOOR + 0.012, LOTUS[1], root, { rx: -Math.PI / 2, cast: false });
  goldDisc.renderOrder = 3; goldDisc.visible = false;
  const goldHalo = glow(root, LOTUS[0], FLOOR + 0.95, LOTUS[1] - 0.55, 3, "#ffc65a", 0); goldHalo.visible = false;
  const goldLight = new THREE.PointLight("#ffbe5a", 0, 16, 1.6); goldLight.position.set(LOTUS[0], 1.4, LOTUS[1] + 0.2); root.add(goldLight);
  let mistK = 0.5, goldK = 0, lampK = 1;
  const set = { root, preset: "dawn", shadowSize: 18, height, lamp: lampA, anchors: { floor: FLOOR, veranda: VER, lotus: [LOTUS[0], FLOOR, LOTUS[1]], gate: [GATE[0], FLOOR, GATE[1]], door: DOOR, tulsi: [-3.9, FLOOR, -0.9], mana: [2.55, FLOOR, -0.3], lamp: [1.35, FLOOR, -0.8], paste: [-1.5, FLOOR, 1.05], trail: TRAIL, step: [-0.4, VER, -2.1] } };
  control(root, () => {
    redraw();
    mistNear.material.uniforms.uK.value = mistK; mistNear.visible = mistK > 0.01;
    mistFar.material.uniforms.uK.value = mistK * 0.9; mistFar.visible = mistK > 0.01;
    goldDisc.visible = goldK > 0.01; goldDisc.scale.setScalar(0.5 + goldK * 5.2); goldDisc.material.opacity = Math.min(1, goldK * 1.4) * (1 - 0.45 * smooth(0.6, 1, goldK));
    goldHalo.visible = goldK > 0.01; goldHalo.material.opacity = Math.min(1, goldK * 1.6) * 0.7; goldHalo.scale.setScalar(2.4 + goldK * 2.2);
    goldLight.intensity = goldK * 16;
    lampA.visible = lampK > 0.01;
  });
  set.chita = (l = 1, w = 1) => { lotusK = clamp(l); washK = clamp(w); };
  set.mist = (k) => { mistK = clamp(k); };
  set.gold = (k) => { goldK = clamp(k); };
  set.glow = (k) => { lampK = clamp(k); };
  set.flame = flame;
  // light states, mixed from the day presets: name = mist | gold | morning | evening | night, k 0..1 blends from the shot's own preset
  const STATE = {
    mist: { zenith: "#7088b8", horizon: "#f1d8bc", sun: "#ffc47a", sunI: 2.6, hemiS: "#d8e0f4", hemiG: "#a07a58", hemiI: 1.55, fog: "#ddd4c8", near: 7, far: 85, clouds: 0.55, dir: [0.8, 0.26, 0.42], env: 0.3, exposure: 0.98, tint: "#fff4e6", fillI: 1.25 },
    gold: { zenith: "#4a6cc0", horizon: "#ffd08a", sun: "#ffb24a", sunI: 3.4, hemiS: "#f0e0c4", hemiG: "#b07a44", hemiI: 1.5, fog: "#f2d0a0", near: 20, far: 220, clouds: 0.45, dir: [0.7, 0.3, 0.5], env: 0.34, exposure: 0.98, tint: "#fff0d0", fillI: 1.0 },
    morning: { zenith: "#2f78d6", horizon: "#cfe6f4", sun: "#ffe0a0", sunI: 3.1, hemiS: "#c4dcff", hemiG: "#9a7a50", hemiI: 1.0, fog: "#d6e2ea", near: 30, far: 380, clouds: 0.5, dir: [0.6, 0.55, 0.5], env: 0.42, exposure: 0.95, tint: "#fffaf0", fillI: 0.8 },
    evening: PRESETS.dusk, night: PRESETS.night,
  };
  set.states = STATE;
  set.light = (name, k = 1, from = "mist") => { set.preset_override = mixPreset(STATE[from], STATE[name], clamp(k)); };
  set.reset = () => { lotusK = 1; washK = 1; mistK = 0.5; goldK = 0; lampK = 1; set.preset_override = undefined; flame.rotation.z = 0; };
  return set;
}
