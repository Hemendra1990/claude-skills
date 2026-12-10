// Cold open and act 1: S001-S007, then the evening before, S103-S106.
// Camera side is +z. Every run() is a pure function of time.
import * as THREE from "three";
import { P, F, V, cam, cam3, talk, mix, walk, clamp, lerp, smooth, rnd } from "./lib.js";
import { Q, FACE, YARD, inkHand, cartoonHand, keypadPhone, measureGlass, caseFolder, tableTop, diyas, mesh, box, cyl, flat, glow, reapPose, strawfall, ripePatch } from "./village_common.js";
import { ambulance, bicycle, pouchLook } from "../sets/village.js";
import { LOOKS } from "../cast/looks.js";
import { PLACE, curveOn, route, label } from "../sets/map.js";
import { smoke, blades } from "../world/alive.js";
import { gold, pbr } from "../world/kit.js";

// ---------------------------------------------------------------- small helpers
const seg = (lt, a, b) => smooth(a, b, lt);
const L3 = (A, B, q) => [lerp(A[0], B[0], q), lerp(A[1], B[1], q), lerp(A[2], B[2], q)];
const flatDist = (A, B) => Math.hypot(B[0] - A[0], B[2] - A[2]);
const stepping = (a, dist, base = {}) => walk((dist / (a.look.height * 0.36)) * Math.PI, base, 0.75);
const WARM = "#efe0d2";                      // lamp-lit faces at night
const COT_Y = 0.035;                         // seated on the rope cot: feet reach the ground
const STOOL = [0.9, 0, -1.0];                // the lamp stool beside the cot at dusk
const BUCKET = [-1.82, 0, -0.78];            // where the father washes his feet
const BLIND = { ...FACE.blind, wide: true, pupil: 0.55, lookX: 0, lookY: -0.25 };
// where a prop goes to sit in an actor's own drawn hand: just behind the card (back > 0) the drawn fingers wrap over it.
// dx is screen-right, dy up. Call after actor.set(). Returns the position and the card's yaw.
function inHand(a, camera, { which = "N", dx = 0, dy = 0, back = 0.045 } = {}) {
  const p = a.group.position, h = a.handPos(camera, which), yaw = Math.atan2(camera.position.x - p.x, camera.position.z - p.z), z = 0.05 + back;
  return { yaw, pos: V(h.x - Math.sin(yaw) * z + Math.cos(yaw) * dx, h.y + dy, h.z - Math.cos(yaw) * z - Math.sin(yaw) * dx) };
}
const inkMat = new THREE.MeshBasicMaterial({ color: "#2a1a14" });
const rod = (parent, a, b, r, mat) => {
  const d = V(...b).sub(V(...a)), m = cyl(r, r, d.length(), mat, 0, 0, 0, parent);
  m.position.set(...a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize());
  return m;
};
const canvasTex = (w, h, draw) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h; draw(cv.getContext("2d"), w, h);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
};

// ---------------------------------------------------------------- the pouch: clear, crumpled, torn corner, blank both sides
// a sachet with crimped seals; origin at its middle, about 17 x 24 cm at s = 1; userData.crush(k) squeezes it
function crumplePouch(parent, s = 1, { seed = 3 } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const shape = (u, v, side, k, fill = 1) => {
    const over = u + v - 1.52; if (u > 0 && v > 0 && over > 0) { u -= over * 0.5; v -= over * 0.5; }
    let x = u * 0.083 * (1 - 0.12 * Math.exp(-(((v + 0.05) / 0.26) ** 2))), y = v * 0.1;
    const au = Math.abs(u), av = Math.abs(v);
    const puff = Math.max(0, 1 - au ** 3) * Math.max(0, 1 - av ** 4) * (1 + 0.45 * Math.max(0, -v));
    const bend = Math.sin(u * 4.1 + v * 2.7 + seed) * Math.sin(v * 5.3 - u * 3.1 + seed * 2.3);
    const nick = Math.sin(u * 11 - v * 8 + seed) * Math.sin(v * 13 + u * 6);
    const inner = Math.max(0, 1 - au ** 6) * Math.max(0, 1 - av ** 6);
    let z = side * 0.027 * puff * fill + (bend * 0.011 + side * Math.abs(nick) * 0.0045) * inner;
    x += Math.sin(v * 10 + seed) * 0.0045 * au ** 4;
    if (k > 0) {
      const n = Math.sin(x * 190 + y * 77) * Math.sin(y * 160 - x * 130);
      x = x * (1 - 0.44 * k) + n * 0.012 * k; y *= 1 - 0.42 * k; z = z * (1 + 0.8 * k) + n * 0.026 * k;
    }
    return [x, y, z];
  };
  const grid = (nu, nv, v0, v1, ku, fill) => {
    const geo = new THREE.BufferGeometry(), uv = [], idx = [];
    for (const side of [1, -1]) {
      const start = uv.length;
      for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) uv.push([(-1 + (2 * i) / nu) * ku, v0 + ((v1 - v0) * j) / nv, side]);
      for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
        const a = start + j * (nu + 1) + i, b = a + 1, d = a + nu + 1, e = d + 1;
        if (side > 0) idx.push(a, b, e, a, e, d); else idx.push(a, e, b, a, d, e);
      }
    }
    geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(uv.length * 3), 3)); geo.setIndex(idx);
    // lettering coordinates: the back is mirrored so the label also reads from behind
    geo.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(uv.flatMap(([u, v, side]) => [side > 0 ? (u / ku + 1) / 2 : 1 - (u / ku + 1) / 2, (v + 1) / 2])), 2));
    geo.userData.set = (k) => {
      const A = geo.attributes.position; uv.forEach(([u, v, side], i) => A.setXYZ(i, ...shape(u, v, side, k, fill)));
      A.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere();
    };
    geo.userData.set(0);
    return geo;
  };
  const body = grid(26, 32, -1, 1, 1, 1), juice = grid(18, 14, -0.9, 0.02, 0.86, 0.72);
  const drink = mesh(juice, new THREE.MeshStandardMaterial({ color: "#c9dcb4", roughness: 0.05, metalness: 0.2, emissive: "#3a4630", emissiveIntensity: 0.5 }), 0, 0, 0, g, { cast: false });
  const skin = pouchLook().face;   // yellow and red, printed ଦେଶୀ ମଦ
  mesh(body, skin, 0, 0, 0, g).renderOrder = 3;
  const rim = [];
  for (let i = 0; i < 24; i++) rim.push([-1 + i / 12, 1]);
  for (let i = 0; i < 24; i++) rim.push([1, 1 - i / 12]);
  for (let i = 0; i < 24; i++) rim.push([1 - i / 12, -1]);
  for (let i = 0; i < 24; i++) rim.push([-1, -1 + i / 12]);
  const edge = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rim.map(([u, v]) => V(...shape(u, v, 1, 0))), true), 192, 0.0036, 6, true), inkMat, 0, 0, 0, g, { cast: false });
  const { seal, crimp } = pouchLook();
  const trims = [edge];
  for (const [y, w, x] of [[0.1115, 0.128, -0.022], [-0.1115, 0.171, 0]]) {
    trims.push(box(w + 0.007, 0.031, 0.002, inkMat, x, y, 0, g, { cast: false }));
    trims.push(box(w, 0.024, 0.006, seal, x, y, 0, g, { cast: false }));
    for (let i = 0; i < Math.floor(w / 0.012); i++) trims.push(box(0.0024, 0.018, 0.0075, crimp, x - w / 2 + 0.008 + i * 0.012, y, 0, g, { cast: false }));
  }
  // the torn corner: a ragged flap of plastic peeled back
  const tear = new THREE.Shape(); tear.moveTo(0, 0); tear.lineTo(0.012, 0.03); tear.lineTo(0.02, 0.012); tear.lineTo(0.04, 0.026); tear.lineTo(0.034, -0.01); tear.lineTo(0.014, -0.006); tear.closePath();
  const flap = mesh(new THREE.ShapeGeometry(tear), new THREE.MeshStandardMaterial({ color: "#E6B012", roughness: 0.3, side: THREE.DoubleSide, emissive: "#4a3a08", emissiveIntensity: 0.4 }), 0.049, 0.078, 0.003, g, { cast: false, rz: -0.55 });
  flap.scale.setScalar(0.62);
  const fl = new THREE.BufferGeometry().setFromPoints(tear.getPoints().map((p) => V(p.x, p.y, 0)));
  flap.add(new THREE.LineLoop(fl, new THREE.LineBasicMaterial({ color: "#2a1a14" })));
  const shine = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.32, depthWrite: false, side: THREE.DoubleSide });
  for (const z of [0.04, -0.04]) {
    const a = mesh(new THREE.CircleGeometry(0.012, 12).scale(0.34, 3.4, 1), shine, -0.047, 0.012, z, g, { cast: false, rz: -0.14 });
    const b = mesh(new THREE.CircleGeometry(0.008, 10).scale(0.42, 2.2, 1), shine, 0.04, -0.045, z, g, { cast: false, rz: 0.55 });
    a.renderOrder = b.renderOrder = 4; trims.push(a, b);
  }
  let now = 0;
  g.userData.crush = (k) => {
    const q = Math.round(k * 20) / 20;
    if (q !== now) { now = q; body.userData.set(q); juice.userData.set(q); }
    trims.forEach((m) => (m.visible = q < 0.25)); flap.visible = q < 0.25; drink.visible = q < 0.25;
  };
  g.scale.setScalar(s);
  return g;
}
// the same pouch dropped flat at the veranda edge
function droppedPouch(c) {
  const p = crumplePouch(c.root, 1.05);
  p.position.set(YARD.pouch[0], YARD.pouch[1] + 0.036, YARD.pouch[2] + 0.02); p.rotation.set(-Math.PI / 2 + 0.06, 0, 1.05);
  return p;
}

// ---------------------------------------------------------------- lamps
// the family's brass diya: the flame wavers
function diya(parent, [x, y, z], { s = 0.62, halo = 0.4, power = 3.5, seed = 5 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g);
  const turn = (pts, mat, o) => mesh(new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a * s, b * s)), 28), mat, 0, 0, 0, g, o);
  turn([[0, 0], [0.085, 0], [0.07, 0.018], [0.045, 0.028], [0.12, 0.05], [0.165, 0.098], [0.15, 0.108], [0.11, 0.082], [0, 0.074]], flat("#c8912c", 0.32, { metalness: 0.55, emissive: "#5a3406", emissiveIntensity: 0.55 }));
  mesh(new THREE.TorusGeometry(0.158 * s, 0.01 * s, 8, 36), flat("#f0c25a", 0.25, { metalness: 0.6, emissive: "#7a4c0c", emissiveIntensity: 0.6 }), 0, 0.102 * s, 0, g, { rx: Math.PI / 2 });
  const flame = new THREE.Group(); flame.position.y = 0.1 * s; g.add(flame);
  const drop = (w, h, col, o, y) => mesh(new THREE.LatheGeometry([[0, 0], [0.62, 0.07], [1, 0.25], [0.84, 0.46], [0.46, 0.68], [0.17, 0.86], [0, 1]].map(([a, b]) => new THREE.Vector2(a * w * s, b * h * s)), 20), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: o, depthWrite: false }), 0, y * s, 0, flame, { cast: false });
  drop(0.054, 0.25, "#ff9a24", 0.82, 0).renderOrder = 1; drop(0.031, 0.17, "#ffe27a", 0.95, 0.008).renderOrder = 2; drop(0.014, 0.085, "#fffbe8", 1, 0.016).renderOrder = 3;
  const h = glow(g, 0, 0.22 * s, 0, halo, "#ffb050", 0.7);
  const pl = power ? new THREE.PointLight("#ffa44a", power, 10, 1.8) : null; if (pl) { pl.position.set(0, 0.55 * s, 0.05); g.add(pl); }
  g.userData.tick = (t) => {
    const f = 1 + 0.16 * Math.sin(t * 13 + seed) + 0.1 * Math.sin(t * 29 + seed * 3), sw = 0.16 * Math.sin(t * 7.3 + seed) + 0.08 * Math.sin(t * 17);
    flame.scale.set(1, f, 1); flame.rotation.z = sw; h.scale.setScalar(halo * (0.9 + 0.12 * f)); if (pl) pl.intensity = power * (0.8 + 0.24 * f);
  };
  return g;
}
function lampStool(c) {
  const wood = pbr("rough_wood", 1, "#8a5528", 0.8, { boost: 1.2 }), [x, , z] = STOOL;
  box(0.4, 0.05, 0.4, wood, x, 0.44, z, c.root);
  for (const [dx, dz] of [[-0.16, -0.16], [0.16, -0.16], [-0.16, 0.16], [0.16, 0.16]]) cyl(0.025, 0.02, 0.43, wood, x + dx, 0.215, z + dz, c.root);
  return diya(c.root, [x, 0.465, z], { s: 0.8, halo: 0.62, power: 5 });
}
// one clay lamp that can be carried
function clayLamp(parent, seed) {
  const g = new THREE.Group(); parent.add(g);
  const bowl = new THREE.LatheGeometry([[0, 0], [0.05, 0.004], [0.095, 0.05], [0.082, 0.056], [0, 0.034]].map(([a, b]) => new THREE.Vector2(a, b)), 16);
  mesh(bowl, flat("#b5552f", 0.75), 0, 0, 0, g);
  const flame = mesh(new THREE.ConeGeometry(0.026, 0.1, 8), new THREE.MeshBasicMaterial({ color: "#ffd25a" }), 0, 0.095, 0, g, { cast: false });
  const h = glow(g, 0, 0.1, 0, 0.42, "#ffb050", 0.75);
  g.userData.tick = (t) => { const f = 1 + 0.16 * Math.sin(t * 11 + seed * 2.3); flame.scale.set(1, f, 1); h.scale.setScalar(0.4 * (0.9 + 0.12 * f)); };
  return g;
}

// ---------------------------------------------------------------- household and street things
function bucket(c, [x, y, z]) {
  const tin = flat("#7d93a6", 0.35, { metalness: 0.5 });
  mesh(new THREE.CylinderGeometry(0.19, 0.145, 0.32, 24, 1, true), new THREE.MeshStandardMaterial({ color: "#8aa1b4", roughness: 0.35, metalness: 0.45, side: THREE.DoubleSide }), x, y + 0.16, z, c.root);
  cyl(0.145, 0.145, 0.02, tin, x, y + 0.01, z, c.root);
  mesh(new THREE.TorusGeometry(0.19, 0.012, 8, 32), flat("#c9d2dc", 0.3, { metalness: 0.6 }), x, y + 0.32, z, c.root, { rx: Math.PI / 2 });
  mesh(new THREE.CircleGeometry(0.175, 24), flat("#7fb8cc", 0.05, { metalness: 0.3 }), x, y + 0.27, z, c.root, { rx: -Math.PI / 2, cast: false });
}
function schoolBag(c, [x, y, z]) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = -0.2; c.root.add(g);
  box(0.34, 0.3, 0.15, flat("#24577d", 0.85), 0, 0.15, 0, g);
  box(0.36, 0.17, 0.02, flat("#1b4260", 0.85), 0, 0.225, 0.085, g);
  box(0.24, 0.11, 0.03, flat("#2d6a96", 0.85), 0, 0.075, 0.085, g);
  for (const dx of [-0.09, 0.09]) { box(0.03, 0.16, 0.015, flat("#d9c9a0", 0.9), dx, 0.2, 0.098, g); box(0.045, 0.03, 0.02, flat("#c9ced4", 0.3, { metalness: 0.7 }), dx, 0.13, 0.102, g); }
  mesh(new THREE.TorusGeometry(0.07, 0.014, 8, 20, Math.PI), flat("#1b4260", 0.85), 0, 0.3, 0, g);
}
function slippers(parent, [x, y, z], ry, color) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g);
  const sole = new THREE.Shape(); sole.absellipse(0, 0.055, 0.056, 0.085, 0, Math.PI, false); sole.lineTo(-0.042, -0.055); sole.absellipse(0, -0.065, 0.043, 0.06, Math.PI, Math.PI * 2, false); sole.closePath();
  const eg = new THREE.ExtrudeGeometry(sole, { depth: 0.022, bevelEnabled: true, bevelSize: 0.005, bevelThickness: 0.005, bevelSegments: 1 }); eg.rotateX(-Math.PI / 2);
  const m = flat(color, 0.8), strap = flat("#2a2420", 0.7);
  [-0.068, 0.068].forEach((dx, i) => {
    const f = new THREE.Group(); f.position.set(dx, 0.006, i ? -0.025 : 0.02); f.rotation.y = (i ? -1 : 1) * 0.07; g.add(f);
    mesh(eg, m, 0, 0, 0, f);
    rod(f, [0, 0.034, -0.07], [-0.043, 0.03, 0.005], 0.008, strap); rod(f, [0, 0.034, -0.07], [0.043, 0.03, 0.005], 0.008, strap);
  });
  return g;
}
function salineStand(parent) {
  const g = new THREE.Group(); parent.add(g);
  const steel = flat("#cfd5dc", 0.28, { metalness: 0.7 });
  cyl(0.018, 0.018, 1.72, steel, 0, 0.94, 0, g);
  for (let i = 0; i < 4; i++) { const a = (i / 4) * Math.PI * 2 + 0.4, x = Math.cos(a) * 0.22, z = Math.sin(a) * 0.22; rod(g, [0, 0.12, 0], [x, 0.06, z], 0.016, steel); mesh(new THREE.SphereGeometry(0.035, 10, 8), flat("#222428", 0.6), x, 0.035, z, g); }
  box(0.3, 0.022, 0.022, steel, 0.08, 1.8, 0, g);
  const bag = mesh(new THREE.CapsuleGeometry(0.075, 0.14, 6, 14), flat("#d6eef6", 0.08, { transparent: true, opacity: 0.75, emissive: "#34505c" }), 0.2, 1.6, 0, g); bag.scale.z = 0.5;
  rod(g, [0.2, 1.46, 0], [0.06, 1.0, 0.04], 0.006, flat("#e8f4f8", 0.2));
  return g;
}
function strawLoad(parent) {
  const g = new THREE.Group(); parent.add(g);
  const straw = flat("#d9ab3c", 1), tie = flat("#8a6420", 1);
  cyl(0.15, 0.15, 0.66, straw, 0, 0, 0, g, { rz: Math.PI / 2, seg: 12 });
  for (const x of [-0.18, 0.18]) mesh(new THREE.TorusGeometry(0.155, 0.018, 6, 18), tie, x, 0, 0, g, { ry: Math.PI / 2 });
  for (let i = 0; i < 26; i++) { const side = i % 2 ? 1 : -1, a = rnd(i, 3) * 6.28, r = rnd(i, 5) * 0.12; rod(g, [side * 0.31, Math.cos(a) * r, Math.sin(a) * r], [side * (0.46 + rnd(i, 7) * 0.08), Math.cos(a) * (r + 0.09), Math.sin(a) * (r + 0.09)], 0.008, straw); }
  return g;
}
function sheafStack(parent, x, z, s = 1) {
  const straw = flat("#d9ab3c", 1), tie = flat("#8a6420", 1);
  [[-0.34, 0, 1], [0.3, 0.06, 0.94], [0, -0.28, 1.12], [0.02, 0.26, 0.86]].forEach(([dx, dz, k], i) => {
    const g = new THREE.Group(); g.position.set(x + dx * s, 0, z + dz * s); g.rotation.z = (i % 2 ? 1 : -1) * 0.08; parent.add(g);
    const h = s * k;
    mesh(new THREE.ConeGeometry(0.26 * h, 0.66 * h, 10), straw, 0, 0.33 * h, 0, g); mesh(new THREE.ConeGeometry(0.2 * h, 0.32 * h, 10), straw, 0, 0.7 * h, 0, g, { rx: Math.PI });
    mesh(new THREE.TorusGeometry(0.07 * h, 0.025 * h, 6, 14), tie, 0, 0.55 * h, 0, g, { rx: Math.PI / 2 });
  });
}
// a small thatched shed beside the lane: posts, bench, one bare bulb; no sign, no counter
function laneShed(c, [x, y, z]) {
  const g = new THREE.Group(); g.position.set(x, y, z); c.root.add(g);
  const wood = pbr("rough_wood", 1, "#8a5a34", 0.85, { boost: 1.2 });
  for (const dx of [-1.15, 1.15]) for (const dz of [-0.7, 0.7]) cyl(0.06, 0.075, dz > 0 ? 2.2 : 2.0, wood, dx, dz > 0 ? 1.1 : 1.0, dz, g);
  box(2.8, 0.14, 1.9, pbr("thatch_roof_angled", [3, 2], "#c89a54", 1), 0, 2.2, 0, g, { rx: 0.13 });
  box(2.3, 1.4, 0.08, pbr("thatch_roof_angled", [3, 1], "#a8823f", 1), 0, 0.7, -0.74, g);
  box(1.5, 0.08, 0.36, wood, -0.2, 0.43, -0.25, g); for (const dx of [-0.85, 0.45]) box(0.08, 0.4, 0.3, wood, dx, 0.2, -0.25, g);
  mesh(new THREE.SphereGeometry(0.07, 12, 9), new THREE.MeshBasicMaterial({ color: "#ffe6a8" }), 0, 1.72, 0.3, g, { cast: false });
  rod(g, [0, 2.12, 0.3], [0, 1.78, 0.3], 0.007, flat("#222"));
  glow(g, 0, 1.72, 0.3, 1.3, "#ffbe60", 0.85);
  const pl = new THREE.PointLight("#ffb45a", 9, 7, 1.7); pl.position.set(0, 1.65, 0.4); g.add(pl);
}
function deskLamp(c, [x, y, z], aim, h = 0.36) {
  const g = new THREE.Group(); c.root.add(g);
  const green = flat("#1f5a4a", 0.35, { metalness: 0.4 }), brass = gold();
  cyl(0.085, 0.1, 0.03, green, x, y + 0.015, z, g);
  const elbow = [x - 0.02, y + h * 0.78, z - 0.04], head = [lerp(x, aim[0], 0.4), y + h, lerp(z, aim[2], 0.4)];
  rod(g, [x, y + 0.02, z], elbow, 0.011, brass); rod(g, elbow, head, 0.011, brass);
  const dir = V(aim[0] - head[0], aim[1] - head[1], aim[2] - head[2]).normalize();
  const shade = mesh(new THREE.CylinderGeometry(0.035, 0.095, 0.11, 24, 1, true), new THREE.MeshStandardMaterial({ color: "#1f5a4a", roughness: 0.3, metalness: 0.4, side: THREE.DoubleSide }), ...head, g);
  shade.quaternion.setFromUnitVectors(V(0, -1, 0), dir);
  const bulb = V(...head).addScaledVector(dir, 0.045);
  mesh(new THREE.SphereGeometry(0.026, 12, 9), new THREE.MeshBasicMaterial({ color: "#fff0c0" }), bulb.x, bulb.y, bulb.z, g, { cast: false });
  glow(g, bulb.x, bulb.y, bulb.z, 0.22, "#ffd48a", 0.7);
  const pl = new THREE.PointLight("#ffd09a", 0.9, 3, 1.6); pl.position.copy(bulb).addScaledVector(dir, 0.05); g.add(pl);
  return g;
}
// water thrown on the feet
function splash(c) {
  const mat = new THREE.MeshBasicMaterial({ color: "#d8f2ff", transparent: true, opacity: 0.85 });
  const drops = Array.from({ length: 26 }, (_, i) => mesh(new THREE.SphereGeometry(0.014 + rnd(i, 2) * 0.01, 6, 5), mat, 0, 0, 0, c.root, { cast: false }));
  return (t, [x, y, z], on) => drops.forEach((d, i) => {
    const p = (t * 2.1 + rnd(i, 4)) % 1, a = rnd(i, 6) * 6.28, v = 0.12 + rnd(i, 8) * 0.26;
    d.visible = on; d.position.set(x + Math.cos(a) * v * p, y + 0.04 + (0.5 * p - 0.62 * p * p), z + Math.sin(a) * v * p * 0.5 + 0.05);
  });
}
// amber glow with a soft ring on the map
function mapRing(parent, p, R) {
  const tex = canvasTex(256, 256, (q) => {
    const g = q.createRadialGradient(128, 128, 0, 128, 128, 128);
    g.addColorStop(0, "rgba(255,170,70,0.20)"); g.addColorStop(0.62, "rgba(255,160,60,0.16)"); g.addColorStop(0.76, "rgba(255,196,90,0.95)"); g.addColorStop(0.84, "rgba(255,140,50,0.45)"); g.addColorStop(1, "rgba(255,120,30,0)");
    q.fillStyle = g; q.fillRect(0, 0, 256, 256);
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(R * 2.5, R * 2.5).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false, fog: false, toneMapped: false }));
  m.position.set(p.x, p.y + 0.2, p.z); m.renderOrder = 4; parent.add(m);
  return (t) => { const w = 0.5 + 0.5 * Math.sin(t * 4.4); m.scale.setScalar(0.94 + 0.1 * w); m.material.opacity = 0.72 + 0.28 * w; };
}
const MAP_NIGHT = { zenith: "#030612", horizon: "#101d38", sun: "#8ea6e8", sunI: 0.8, hemiS: "#53699f", hemiG: "#12141f", hemiI: 0.6, fog: "#0b1428", env: 0.1, exposure: 0.9, fill: "#8ea4dc", finish: "night" };
const ROAD = [PLACE.simulia, [86.543, 21.16], [86.522, 21.11], PLACE.bhadrak];
// the Simulia ring, its houses lighting up, the road to Bhadrak and the three names
function mapScene(c) {
  const S = c.set, sim = S.ll(PLACE.simulia), bh = S.ll(PLACE.bhadrak);
  const curve = curveOn(S, ROAD, 0.16);
  route(S, c.root, curve, { color: "#f1dfae", width: 0.2 }).userData.reveal(1);
  const ring = mapRing(c.root, sim, 2.3);
  // the same fourteen map houses the set draws at Simulia: each gets a lit window
  const houses = Array.from({ length: 14 }, (_, i) => {
    const lon = 86.52 + (rnd(i, 86.52 * 7) - 0.5) * 0.14, lat = 21.2 + (rnd(i, 21.2 * 9) - 0.5) * 0.09, p = S.ll([lon, lat]);
    return { w: glow(c.root, p.x, p.y + 0.42, p.z + 0.3, 1.0, "#ffd27a", 0.95), order: rnd(i, 41) };
  }).sort((a, b) => a.order - b.order);
  const dot = (p) => { cyl(0.34, 0.34, 0.12, flat("#fff2d0", 0.4, { emissive: "#c8963a" }), p.x, p.y + 0.12, p.z, c.root); cyl(0.18, 0.18, 0.16, flat("#7a2418"), p.x, p.y + 0.14, p.z, c.root); };
  dot(bh);
  return { sim, bh, curve, ring, houses };
}
// a 108 icon for the map: its roof light would wash the whole district, so only the beacons flash
function mapVan(c) { const a = ambulance(c.root, 0, 0, 0); a.children.filter((o) => o.isLight).forEach((l) => a.remove(l)); return a; }
// a 108 van on the road at fraction q of the curve
function onRoad(a, curve, q, s) {
  a.visible = q > 0.005;
  const k = clamp(q, 0, 1), p = curve.getPointAt(k), tg = curve.getTangentAt(k);
  a.position.copy(p); a.rotation.y = Math.atan2(-tg.z, tg.x); a.scale.setScalar(s); a.userData.roll(k * curve.getLength() / s);
}

// ================================================================ the shots
export default {
  // ---------------------------------------------------------------- S001: dawn, the pouch; dusk, through his eyes
  S001_1: {
    set: "home_yard", preset: "dawn", shadowSize: 9,
    build(c) {
      const ma = c.actor("hm_ma", { res: 2 }), bapa = c.actor("hm_bapa", { res: 1.5 });
      diya(c.root, YARD.lamp, { s: 0.7, halo: 0.3, power: 2 });
      const p = crumplePouch(c.root, 1.1);
      p.position.set(0.12, 0.45 + 0.133, -2.18); p.rotation.set(0.16, 0.42, 0.09);
      const kiss = new THREE.PointLight("#fff0d8", 0.55, 3, 1.8); kiss.position.set(0.55, 0.95, -2.5); c.root.add(kiss);
      const G0 = [-4.42, 0, 2.8], G1 = [-5.85, 0, 4.65];
      return {
        cam: cam([0.5, 0.67, -3.0], [-0.783, 0.682, -1.466], [0.45, 0.68, -2.94], [-0.84, 0.69, -1.41], 34),
        run(u, lt, t) {
          c.set.mist(1); c.set.gate(1);
          // father: a raised hand, "I am fine", then out through the gate
          const q = clamp((lt - 0.95) / (c.dur - 0.95)), at = L3(G0, G1, q);
          bapa.at(...at);
          const sickleF = [104, -178, "hold", 1, "sickle", 1.1];
          if (q <= 0) {
            const nod = 24 * Math.sin(Math.max(0, lt - 0.15) * 7.5);
            bapa.set({ pose: { armN: [-112 + nod, 212, "open", -1], armF: sickleF }, face: { mouth: "smile", brow: -0.1, raise: 0.5, curve: 0.8 }, flip: 1, t });
          } else bapa.set({ pose: stepping(bapa, flatDist(G0, G1) * q, { armN: [18, -48, "hold", 1, "sickle", -1.75] }), face: F.calm, flip: -1, t });
          // mother kneels beyond the veranda edge: eyes after him, then down to the pouch
          const down = seg(lt, 1.6, 2.05);
          ma.at(-1.35, 0, -1.55);
          ma.set({
            pose: { legs: "kneel", lean: 0.03 + 0.05 * down, headY: lerp(-16, -42, down), tilt: 0.13 * down, ...P.clutch },
            face: { mouth: "wobble", brow: -1.15, raise: 0.55, wide: down < 0.5, lid: 0.28 * down, pupil: 0.95, lookX: lerp(0.95, 0.8, down), lookY: lerp(-0.1, 1, down), curve: -0.6 },
            flip: -1, t,
          });
        },
      };
    },
  },
  S001_2: {
    set: "home_yard", preset: "dusk", shadowSize: 6,
    build(c) {
      const jhia = c.actor("hm_jhia", { res: 2.2, shadow: false });
      lampStool(c);
      const his = [0, 1].map((k) => inkHand(c.root, 0.46, { sleeve: LOOKS.hm_bapa.topC, cloth: "#dfe8f2", plaid: true, curl: k * 0.85 }));
      const hers = inkHand(c.root, 0.42, { sleeve: "#f6ede2", bangle: LOOKS.hm_jhia.bangle });   // short sleeves: bare forearm
      return {
        blur: (u) => lerp(6, 13.5, smooth(0.05, 0.95, u)),
        cam: cam([2.62, 1.3, -0.72], [1.4, 0.97, -0.62], [2.5, 1.26, -0.71], [1.36, 0.95, -0.62], 40),
        run(u, lt, t) {
          jhia.at(lerp(1.12, 1.5, smooth(0, 1, u)), 0, -0.5);
          jhia.set({
            pose: { view: "f", legs: "kneel", tilt: 0.07 * u },
            face: { mouth: "ooh", brow: -0.95, raise: 0.8, wide: true, pupil: 1.1, lookX: 0, curve: -0.4 }, flip: 1, t,
          });
          // her palm passes slowly across his eyes; his own hand goes for the lamp glow and misses it
          const eye = c.camera.position;
          const fwd = c.camera.getWorldDirection(V(0, 0, 0)), right = fwd.clone().cross(V(0, 1, 0)).normalize(), up = right.clone().cross(fwd);
          const place = (m, f, x, y, roll) => { m.position.copy(eye).addScaledVector(fwd, f).addScaledVector(right, x).addScaledVector(up, y); m.quaternion.copy(c.camera.quaternion); m.rotateZ(roll); };
          const q = seg(lt, 0.15, 2.3);
          place(hers, 0.66, lerp(-0.26, 0.09, q), -0.025 + 0.03 * Math.sin(q * Math.PI), 0.3 - 0.52 * q);
          const r = seg(lt, 0.7, 2.0), shut = lt > 2.05 ? 1 : 0;
          his.forEach((m, k) => { m.visible = k === shut && r > 0; place(m, lerp(0.56, 0.82, r), lerp(0.1, 0.33, r), lerp(-0.24, -0.095, r), lerp(-0.3, -0.62, r)); });
        },
      };
    },
  },

  // ---------------------------------------------------------------- S002: "Father, I am here"
  S002_1: {
    set: "home_yard", preset: "dusk", shadowSize: 8,
    build(c) {
      const jhia = c.actor("hm_jhia", { res: 1.6 }), bapa = c.actor("hm_bapa", { res: 1.5 });
      lampStool(c);
      box(0.76, 0.12, 0.34, pbr("rough_wood", 1, "#8a5528", 0.8, { boost: 1.2 }), 2.02, 0.06, -0.58, c.root); // low wooden pidha
      return {
        cam: cam([1.25, 1.28, 2.7], [2.0, 0.93, -0.65], [1.75, 1.2, 2.25], [2.14, 0.95, -0.65], 34),
        run(u, lt, t) {
          const find = seg(lt, 1.85, 2.45);
          const gx = 196 + 40 * Math.sin(lt * 3.3), gy = 4 + 62 * Math.sin(lt * 2.4 + 0.6);
          bapa.at(2.64, COT_Y, -0.4);
          bapa.set({
            pose: { legs: "sit", lean: lerp(0.07, 0.22, find), headX: -42, headY: 8, tilt: -0.07, short: lerp(1, 1.16, find), armN: [lerp(gx, 224, find), lerp(gy, -94, find), find > 0.75 ? "palm" : "open", 1], armF: [130, -150, "rest", 1] },
            face: { ...BLIND, mouth: lt > 2.5 ? "wobble" : "flat" }, flip: -1, t,
          });
          const wave = 1 - seg(lt, 2.2, 2.55);
          jhia.at(2.0, 0.12, -0.6);
          jhia.set({
            pose: { legs: "kneel", short: 1.16, armN: [lerp(120, 236 + 28 * Math.sin(lt * 7.2), wave), lerp(-110, 150 - 24 * Math.sin(lt * 7.2), wave), "open", 1] },
            face: talk(c, t, { mouth: "flat", brow: -0.85, raise: 0.75, wide: true, pupil: 0.9, lookX: 0.8, lookY: -0.6, curve: -0.35 }), flip: 1, t,
          });
        },
      };
    },
  },

  // ---------------------------------------------------------------- S003: map, ward door, 38 lamps, the report
  S003_1: {
    set: "map_odisha", light: MAP_NIGHT, fillI: 0.42,
    build(c) {
      const m = mapScene(c);
      label(c.root, "ସିମୁଳିଆ", V(m.sim.x - 6.3, m.sim.y + 1.4, m.sim.z - 0.6), { h: 1.75 });
      label(c.root, "ଭଦ୍ରକ", V(m.bh.x + 4.3, m.bh.y + 1.0, m.bh.z + 0.6), { h: 1.75 });
      label(c.root, "ବାଲେଶ୍ୱର", V(m.sim.x + 6.0, m.sim.y + 1.0, m.sim.z - 8.0), { h: 2.0, color: "#ffd98a", bg: "rgba(14,24,48,0.86)" });
      const van = mapVan(c);
      const T0 = [36.2, m.sim.y - 1.2, -27.3], T1 = [35.7, m.sim.y - 1.2, -27.5];
      return {
        cam: cam([T0[0] + 0.2, T0[1] + 24, T0[2] + 20.5], T0, [T1[0] + 0.1, T1[1] + 20.5, T1[2] + 17.5], T1, 36),
        run(u, lt, t) {
          m.ring(t);
          m.houses.forEach((h, i) => (h.w.visible = lt > 0.15 + i * 0.13));
          onRoad(van, m.curve, lt < 1.05 ? 0 : 0.1 + (lt - 1.05) * 0.3, 0.6);
        },
      };
    },
  },
  S003_2: {
    set: "map_odisha", light: MAP_NIGHT, fillI: 0.45,
    build(c) {
      const m = mapScene(c);
      label(c.root, "ସିମୁଳିଆ", V(m.sim.x - 1.2, m.sim.y + 2.5, m.sim.z - 0.8), { h: 1.15 });
      label(c.root, "ଭଦ୍ରକ", V(m.bh.x, m.bh.y + 2.2, m.bh.z + 0.2), { h: 1.15 });
      const vans = Array.from({ length: 4 }, () => mapVan(c));
      const y = (m.sim.y + m.bh.y) / 2;
      return {
        cam: cam([48.0, y + 11, -29.0], [35.0, y + 0.4, -26.8], [46.2, y + 9.4, -22.2], [34.4, y + 0.2, -25.6], 34),
        run(u, lt, t) {
          m.ring(t);
          m.houses.forEach((h) => (h.w.visible = true));
          vans.forEach((a, i) => { const q = 0.5 + lt * 0.2 - i * 0.235; onRoad(a, m.curve, Math.min(q, 0.97), 0.31); });
        },
      };
    },
  },
  S003_3: {
    set: "district_ward", preset: "night", fillI: 1.15, tint: "#d3d2e8", shadowSize: 9, focus: [40, 0.5, -3],
    build(c) {
      const stone = flat("#b9ad94", 0.9);
      box(7.4, 0.36, 1.25, stone, 40, 0.18, -4.45, c.root);
      box(7.46, 0.05, 1.29, flat("#8f846e", 0.9), 40, 0.345, -4.45, c.root);
      box(1.4, 0.19, 0.24, stone, 40.0, 0.095, -3.69, c.root);                  // the step up to the door
      // an open, lit doorway
      box(1.7, 2.1, 0.06, new THREE.MeshBasicMaterial({ color: "#d9c58c" }), 40, 1.41, -5.0, c.root, { cast: false });
      for (const s of [-1, 1]) box(0.08, 2.1, 0.7, flat("#33566a", 0.6), 40 + s * 0.92, 1.41, -4.75, c.root, { ry: s * 0.35 });
      const colors = ["#5a4434", "#3a322e", "#6e5c4a", "#46505c", "#704838", "#857c6e", "#39423a", "#5c4c34"];
      for (let i = 0; i < 40; i++) {
        const x = 34.6 + i * 0.3;
        if (x > 38.05 && x < 38.75) continue;   // the two places the arriving relatives fill
        if (x > 41.3 && x < 42.0) continue;
        if (rnd(i, 11) < 0.12) continue;
        slippers(c.root, [x + (rnd(i, 5) - 0.5) * 0.14, 0.005, -2.5 + (rnd(i, 7) - 0.5) * 0.36], (rnd(i, 9) - 0.5) * 1.3, colors[Math.floor(rnd(i, 13) * colors.length)]);
      }
      const place = (x, color) => slippers(c.root, [x, 0.005, -2.16], 0.3, color);
      const pair1 = place(38.4, "#704838"), pair2 = place(41.65, "#46505c");
      const wait = [["hm_vw2", 38.0, 1, { ...F.down, mouth: "frown" }], ["hm_vm2", 40.92, 1, F.worried], ["hm_vw3", 41.78, -1, { ...F.sad }]].map(([id, x, flip, face]) => ({ a: c.actor(id, { res: 1 }), x, flip, face }));
      const shod = (id) => ({ ...LOOKS[id], feet: "juti", footC: LOOKS[id].ink ? "#151515" : "#6a3a24" });
      const come = [["hm_vm1", [37.95, 0, -1.2], 38.4, 1, 0.0, 1.05, "#a8423a", pair1], ["hm_vw1", [43.9, 0, -1.7], 41.65, -1, 0.25, 1.55, "#3a62a8", pair2]].map(([id, from, x, flip, t0, t1, color, pair]) => ({
        on: c.actor(id, { res: 1, look: shod(id) }), off: c.actor(id, { res: 1 }), from, x, flip, t0, t1, pair,
      }));
      const nurse = c.actor("hm_attendant", { res: 1 }), stand = salineStand(c.root);
      const H = [[39.8, 0, -3.15], [39.95, 0, -3.55], [40.0, 0, -3.85], [40.05, 0, -4.92]];
      return {
        cam: cam([36.9, 1.55, 1.9], [39.8, 0.24, -3.0], [37.8, 1.5, 1.2], [40.1, 0.44, -3.1], 39),
        run(u, lt, t) {
          for (const w of wait) {
            w.a.at(w.x, 0.02, -3.7);
            w.a.set({ pose: { legs: "sit", armN: [120, -120, "rest", 1], armF: [128, -126, "rest", 1], tilt: 0.08 }, face: w.face, flip: w.flip, t });
          }
          for (const r of come) {
            const stop = [r.x, 0, -1.98], q = clamp((lt - r.t0) / (r.t1 - r.t0)), out = seg(lt, r.t1 + 0.35, r.t1 + 1.05);
            const left = lt > r.t1 + 0.28;
            r.pair.visible = left; r.on.group.visible = !left; r.off.group.visible = left;
            const a = left ? r.off : r.on, at = left ? L3(stop, r.flip > 0 ? [r.x + 0.18, 0, -2.95] : [r.x + 0.32, 0, -2.75], out) : L3(r.from, stop, q);
            a.at(...at);
            const bend = seg(lt, r.t1, r.t1 + 0.2) * (1 - seg(lt, r.t1 + 0.35, r.t1 + 0.6));
            const pose = !left && q < 1 ? stepping(a, flatDist(r.from, stop) * q) : left && out > 0 && out < 1 ? stepping(a, out * 0.8) : { lean: 0.2 * bend, drop: 20 * bend };
            a.set({ pose, face: F.worried, flip: r.flip, t });
          }
          // the attendant wheels the saline stand in through the door
          const d = clamp(lt / c.dur) * 3.0, i = Math.min(2, Math.floor(d)), at = L3(H[i], H[i + 1], clamp(d - i));
          const y = at[2] < -3.81 ? 0.37 : at[2] < -3.57 ? 0.19 : 0;
          at[1] = y;
          nurse.at(...at);
          nurse.set({ pose: { ...stepping(nurse, lt * 1.1), armN: [252, -96, "fist", 1] }, face: F.firm, flip: -1, t });
          stand.position.set(at[0] - 0.6, at[1], at[2] + 0.04);
        },
      };
    },
  },
  S003_4: {
    set: "village_lane", preset: "night", fillI: 0.95, shadowSize: 8,
    build(c) {
      const all = [];
      for (let i = 0; i < 38; i++) all.push([-2.8 + Math.floor(i / 4) * 0.62 + (rnd(i, 7) - 0.5) * 0.04, 0.012, -0.75 + (i % 4) * 0.55 + (rnd(i, 9) - 0.5) * 0.04]);
      const brought = [4, 16, 28, 36];                                       // back row: set down during the shot
      const burning = diyas(c, all.filter((_, i) => !brought.includes(i)), { halo: 0.38, lights: 3, power: 4.5 });
      const folk = [["hm_vw1", 0.5], ["hm_vm2", 1.1], ["hm_vw3", 1.72], ["hm_vm1", 2.3]].map(([id, at], j) => ({ a: c.actor(id, { res: 0.95 }), lamp: clayLamp(c.root, j), slot: all[brought[j]], at }));
      return {
        cam: cam([-4.0, 1.75, 3.7], [-1.35, 0.35, -0.5], [1.05, 3.0, 5.3], [0.05, -0.08, -0.05], 38, 39),
        run(u, lt, t) {
          c.set.lights(0.55); c.set.mist(0.5);
          burning(t, 34);
          for (const f of folk) {
            const spot = [f.slot[0] - 0.47, 0, f.slot[2] - 0.12], from = [spot[0] - 0.55, 0, spot[2] - 1.75];
            const q = clamp((lt - (f.at - 1.1)) / 0.65), kneel = lt > f.at - 0.45, down = seg(lt, f.at - 0.42, f.at);
            const back = seg(lt, f.at + 0.12, f.at + 0.4);
            const here = L3(from, spot, q); here[1] += 0.12 * seg(lt, f.at - 0.45, f.at - 0.3);
            f.a.at(...here);
            const reach = { legs: "kneel", lean: lerp(0.25, 0.78, down * (1 - back * 0.65)), tilt: 0.12, armN: [lerp(180, 104, down), lerp(-110, -236, down * (1 - back)), "palm", 1], armF: [lerp(160, 90, down), -190, "palm", 1], farFront: true };
            const carry = stepping(f.a, flatDist(from, spot) * q, { armN: [190, -96, "palm", 1] });
            f.a.set({ pose: kneel ? reach : carry, face: { ...F.sad, lookY: 0.8 }, flip: 1, t });
            const hand = f.a.handPos(c.camera, "N"), set = seg(lt, f.at - 0.2, f.at);
            f.lamp.position.set(lerp(hand.x + 0.05, f.slot[0], set), lerp(hand.y + 0.02, f.slot[1], set), lerp(hand.z + 0.04, f.slot[2], set));
          }
        },
      };
    },
  },
  S003_5: {
    set: "inquiry_room", preset: "interior", fillI: 0.7, light: { sunI: 0.9, hemiI: 0.75 },
    build(c) {
      tableTop(c, [0, 1.05, 0.6], { w: 2.1, d: 1.7, color: "#6e4428" });
      deskLamp(c, [0.4, 1.05, 0.56], [0.1, 1.05, 0.92], 0.24);
      const folder = caseFolder(c.root, { s: 1 }); folder.position.set(-0.02, 1.052, 0.9); folder.rotation.y = 0.06;
      const hand = cartoonHand(c.root, 0.32, { sleeve: LOOKS.hm_officer.topC, curls: [0.12, 0.45, 0.8] });   // an inked hand, 0.19 m wrist to fingertip: the sleeve runs out of frame
      return {
        cam: cam([0.14, 1.76, 1.76], [-0.05, 1.03, 0.94], [0.12, 1.66, 1.6], [-0.03, 1.03, 0.93], 36),
        run(u, lt, t) {
          const brk = seg(lt, 0.35, 0.7), lift = seg(lt, 0.95, 1.85), slide = seg(lt, 1.75, 2.45);
          const k = 0.25 * brk + 0.45 * lift + 0.3 * slide;
          folder.userData.open(k);
          const th = 2.7 * smooth(0.25, 0.7, k), edge = [-0.23 + 0.41 * Math.cos(Math.min(th, 1.35)), 1.085 + 0.41 * Math.sin(Math.min(th, 1.35)), 0.98];
          const away = seg(lt, 1.55, 2.05);
          let tip = L3([0.28, 1.2, 1.08], [0.01, 1.1, 0.91], seg(lt, 0, 0.35));
          tip = L3(tip, edge, seg(lt, 0.7, 0.95));
          tip = L3(tip, [0.4, 1.17, 1.16], away);
          hand.userData.curl(0.12 + 0.68 * seg(lt, 0.3, 0.45) * (1 - away));
          hand.userData.faceCam(c.camera, 0.7);
          hand.userData.tipTo(V(tip[0], tip[1] + 0.012, tip[2]));
        },
      };
    },
  },

  // ---------------------------------------------------------------- S004: nothing shows what is inside; the measure
  S004_1: {
    set: "home_yard", preset: "dawn", shadowSize: 7,
    build(c) {
      const ma = c.actor("hm_ma", { res: 3 });
      diya(c.root, YARD.lamp, { s: 0.62, halo: 0.3, power: 3 });
      const p = crumplePouch(c.root, 1.36);
      const kiss = new THREE.PointLight("#ffd9a0", 0.6, 3, 1.8); kiss.position.set(-0.5, 1.4, 0.55); c.root.add(kiss);
      return {
        cam: cam([0.1, 1.2, 1.02], [0.17, 1.17, -0.9], [0.12, 1.2, 0.9], [0.17, 1.17, -0.9], 31),
        run(u, lt, t) {
          c.set.mist(0.5);
          const a = seg(lt, 0.3, 0.8), b = seg(lt, 1.05, 1.55), corner = seg(lt, 1.7, 2.05);
          const twist = Math.sin(a * Math.PI) + Math.sin(b * Math.PI);
          const shake = seg(lt, 2.05, 2.2), wag = Math.sin(Math.max(0, lt - 2.05) * 12.5) * shake;
          ma.at(0.55, 0, -0.9);
          ma.set({
            pose: { headX: 30 * wag, tilt: 0.1 * corner * (1 - shake) + 0.075 * wag, short: 1.12, armN: [250 - 8 * twist, -22 + 24 * twist + 14 * corner, "hold", 1], armF: [40, -230, "rest", -1] },
            face: { mouth: shake > 0.5 ? "press" : "wobble", brow: -1, raise: 0.4, lid: 0.24 * corner, pupil: 0.95, lookX: 0.9 - 0.5 * wag, lookY: lerp(0.35, 0.85, corner), curve: -0.5 },
            flip: -1, t,
          });
          const h = inHand(ma, c.camera, { dx: -0.045, dy: 0.12, back: 0.065 });
          p.position.copy(h.pos); p.rotation.set(0, h.yaw + Math.PI * (a + b), -0.3 * corner);
        },
      };
    },
  },
  S004_2: {
    set: "inquiry_room", preset: "interior", fillI: 0.75, light: { sunI: 0.8, hemiI: 0.7 },
    build(c) {
      tableTop(c, [0, 1.05, 0.2], { w: 2.4, d: 2.2, color: "#6e4428" });
      deskLamp(c, [-0.34, 1.05, 0.52], [-0.02, 1.07, 0.9], 0.24);
      const glass = measureGlass(c.root, 1.35);
      // water-clear, filled right up to the line: a bright meniscus and two glints show the liquid
      const water = new THREE.MeshStandardMaterial({ color: "#a9dcf4", transparent: true, opacity: 0.3, roughness: 0.02, metalness: 0.2, depthWrite: false });
      glass.children[3].material = water; glass.children[2].material = water;
      mesh(new THREE.CylinderGeometry(0.0515, 0.05, 0.011, 36), water, 0, 0.0805, 0, glass, { cast: false });
      mesh(new THREE.CircleGeometry(0.0515, 48), new THREE.MeshBasicMaterial({ color: "#d4efff", transparent: true, opacity: 0.22, depthWrite: false }), 0, 0.0862, 0, glass, { rx: -Math.PI / 2, cast: false });
      mesh(new THREE.TorusGeometry(0.0518, 0.0007, 6, 48), new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.55 }), 0, 0.0862, 0, glass, { rx: Math.PI / 2, cast: false });
      const glint = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.3, depthWrite: false });
      for (const [a, w] of [[-0.95, 0.14], [1.02, 0.06]]) mesh(new THREE.CylinderGeometry(0.0562, 0.047, 0.1, 6, 1, true, a, w), glint, 0, 0.062, 0, glass, { cast: false });
      const hand = cartoonHand(c.root, 0.27, { sleeve: LOOKS.hm_officer.topC, curls: [0.55, 0.8] });   // fingers wrap the cup from the right, thumb on the front wall
      return {
        cam: cam([0.03, 1.69, 1.86], [0.0, 1.09, 0.9], [0.0, 1.45, 1.95], [0.0, 1.11, 0.9], 24, 6.1),
        run(u, lt, t) {
          const land = seg(lt, 0.05, 0.85), open = seg(lt, 0.9, 1.1), away = seg(lt, 1.05, 1.7);
          const y = 1.052 + 0.1 * (1 - land);
          glass.position.set(0, y, 0.9);
          const hx = 0.115 + 0.012 * open + 0.45 * away, hy = y + 0.075 + 0.03 * away;
          hand.position.set(hx, hy, 0.98);
          hand.userData.faceCam(c.camera, 0, Math.PI / 2 - 0.12);
          hand.userData.curl(0.8 - 0.25 * away);
          hand.visible = away < 0.99;
        },
      };
    },
  },

  // ---------------------------------------------------------------- S005: call 108
  S005_1: {
    set: "home_yard", preset: "night", fillI: 1.15, tint: WARM, shadowSize: 7,
    build(c) {
      const ma = c.actor("hm_ma", { res: 3 });
      diya(c.root, YARD.lamp, { s: 0.7, halo: 0.42, power: 5 });
      const phone = keypadPhone(c.root, { s: 1.08, text: "108" });
      const kiss = new THREE.PointLight("#ffb86a", 1.1, 3.5, 1.8); kiss.position.set(-0.45, 1.25, 0.5); c.root.add(kiss);
      return {
        cam: cam3([[0.27, 1.22, 0.58], [0.3, 1.22, -0.85], 34], [[0.27, 1.23, 0.5], [0.31, 1.22, -0.85], 34], [[0.12, 1.34, 0.98], [0.34, 1.19, -0.85], 36], 0.45),
        run(u, lt, t) {
          const press = seg(lt, 0.45, 0.65) * (1 - seg(lt, 0.9, 1.08));
          phone.userData.press(0, press);
          const lift = seg(lt, 1.15, 1.95), atEar = lt >= 1.95, back = seg(lt, 1.1, 1.45);
          ma.at(0.46, 0, -0.85);
          const q1 = (1 - lift) * (1 - lift), q2 = 2 * lift * (1 - lift), q3 = lift * lift;   // under the chin, then up to the ear
          const near = [196 * q1 + 30 * q2 + 52 * q3, 30 * q1 - 52 * q2 + 92 * q3, "hold", 1];
          const far = [lerp(112 - 16 * press, 48, back), lerp(14 + 15 * press, -226, back), back < 0.5 ? "point" : "rest", 1];
          ma.set({
            pose: atEar ? { ...Q.phone, tilt: 0.06 } : { armN: near, armF: far, farFront: back < 0.5, tilt: 0.06 * lift },
            face: { mouth: "wobble", brow: -1.2, raise: 0.6, wide: lt > 1.7, pupil: 0.85, lookX: lerp(0.8, 0.25, lift), lookY: lerp(0.75, -0.1, lift), curve: -0.6 },
            flip: -1, t,
          });
          const h = inHand(ma, c.camera, { dy: lerp(0.075, 0.05, lift), back: lerp(0.062, -0.05, seg(lift, 0.05, 0.3)) });
          phone.position.copy(h.pos); phone.rotation.set(Math.PI / 2 - 0.08, h.yaw, lerp(0.06, -0.3, lift), "YXZ");
          phone.scale.setScalar(1.08 * lerp(1, 0.66, lift));
          phone.visible = !atEar;
        },
      };
    },
  },
  S005_2: {
    set: "village_lane", preset: "night", fillI: 1.0, shadowSize: 16,
    build(c) {
      const van = ambulance(c.root, 0, 0, 0.35);
      const heads = [-0.66, 0.66].map((z) => glow(c.root, 0, 0.92, z, 0.42, "#fff0c0", 0.55));
      van.children.filter((o) => o.isLight).forEach((l) => (l.distance = 5));
      const beam = new THREE.PointLight("#fff0cc", 2.2, 8, 1.5); c.root.add(beam);
      const soften = canvasTex(256, 256, (q) => { const g = q.createRadialGradient(128, 128, 6, 128, 128, 128); g.addColorStop(0, "rgba(255,240,192,1)"); g.addColorStop(0.45, "rgba(255,240,192,0.45)"); g.addColorStop(1, "rgba(255,240,192,0)"); q.fillStyle = g; q.fillRect(0, 0, 256, 256); });
      const pool = mesh(new THREE.PlaneGeometry(7.2, 3.4), new THREE.MeshBasicMaterial({ map: soften, transparent: true, opacity: 0.2, depthWrite: false, blending: THREE.AdditiveBlending }), 0, 0.03, 0, c.root, { rx: -Math.PI / 2, cast: false });
      const folk = [["hm_vm2", -2.15, -1.2, 0.1], ["hm_vw1", -1.1, -1.25, 0.2], ["hm_vm3", 0.25, -1.15, 0.32], ["hm_vw2", 1.55, -1.3, 0.45]].map(([id, x, z, at]) => ({ a: c.actor(id, { res: 1 }), x, z, at }));
      return {
        cam: cam([4.7, 1.35, 4.3], [-2.5, 1.15, -0.7], [5.3, 1.55, 4.6], [-1.8, 1.1, -0.75], 36),
        run(u, lt, t) {
          c.set.lights(1); c.set.mist(0.45);
          const x = lerp(-11.8, -1.8, clamp(lt / c.dur));
          van.position.x = x; van.userData.roll(x + 11.8); van.userData.flash(1);
          heads.forEach((h, i) => h.position.set(x + 2.27, 0.92, 0.35 + (i ? 0.66 : -0.66)));
          beam.position.set(x + 4.6, 0.7, 0.5); pool.position.set(x + 4.6, 0.03, 0.35);
          for (const f of folk) {
            const q = seg(lt, f.at, f.at + 1.15), A = [f.x, 0, f.z], B = [f.x + 0.2, 0, -3.45];
            f.a.at(...L3(A, B, q));
            const moving = q > 0.02 && q < 0.98;
            f.a.set({ pose: moving ? stepping(f.a, flatDist(A, B) * (1 - q)) : q >= 0.98 ? { lean: -0.05, armN: [96, -80, "palm", 1] } : {}, face: F.worried, flip: -1, t });
          }
        },
      };
    },
  },
  S005_3: {
    set: "home_yard", preset: "night", fillI: 1.2, tint: WARM, shadowSize: 12,
    build(c) {
      const jhia = c.actor("hm_jhia", { res: 1.4 }), ma = c.actor("hm_ma", { res: 1.2 }), bapa = c.actor("hm_bapa", { res: 1.2 });
      diya(c.root, YARD.lamp, { s: 0.7, halo: 0.5, power: 5 });
      const lights = ["#ff2a2a", "#2a63ff"].map((col, i) => { const l = new THREE.PointLight(col, 0, 15, 1.2); l.position.set(-5.9 + i * 1.5, 2.1, 5.4); c.root.add(l); return l; });
      const halo = ["#ff3a30", "#3a70ff"].map((col, i) => glow(c.root, -4.95 + i * 0.2, 2.5, 3.9, 1.5, col, 0.5));
      const porch = new THREE.PointLight("#ffbe70", 5, 8, 1.6); porch.position.set(1.4, 2.0, -0.2); c.root.add(porch);
      const shot = this;
      box(0.4, 0.34, 0.34, pbr("rough_wood", 1, "#8a5528", 0.8, { boost: 1.2 }), -0.07, 0.17, 1.76, c.root);   // low stool he rises from
      return {
        cam: cam([-6.25, 2.5, 6.85], [-2.85, 0.8, 1.6], [-5.85, 2.3, 6.15], [-2.75, 0.8, 1.5], 33),
        run(u, lt, t) {
          c.set.lights(1); c.set.gate(1);
          const phase = Math.floor(t * 3.2) % 2;
          lights.forEach((l, i) => (l.intensity = phase === i ? 16 : 0));
          halo.forEach((h, i) => (h.visible = phase === i));
          shot.tint = phase ? "#d6daf6" : "#f6d6d2";
          // daughter at the gate waves both arms at the lights
          const w = Math.sin(lt * 9);
          jhia.at(-4.35, 0, 2.85);
          jhia.set({ pose: { view: "f", short: 1.12, armN: [188 + 44 * w, 196 - 20 * w, "open", -1], armF: [188 - 44 * w, 196 + 20 * w, "open", 1] }, face: { mouth: "plead", brow: -1.2, raise: 0.9, wide: true, pupil: 1.2, lookX: 0, curve: -0.4 }, flip: 1, t });
          // behind her: mother gets his arm over her shoulder and they start for the gate
          const up = seg(lt, 0.55, 1.5), go = clamp((lt - 1.6) / (c.dur - 1.6));
          const A = [-0.2, 0, 2.0], B = [-0.42, 0, 2.12], C = [-1.0, 0, 2.55];
          const b = go > 0 ? L3(B, C, go) : L3(A, B, up);
          bapa.at(...b);
          const arm = [lerp(150, 232, up), lerp(-120, 18, up), up > 0.6 ? "open" : "rest", 1];
          const lower = up <= 0.02 ? { legs: "sit", lean: 0.16 } : go > 0 ? stepping(bapa, flatDist(B, C) * go) : { drop: 125 * (1 - up), lean: 0.3 - 0.12 * up };
          bapa.set({ pose: { ...lower, lean: lower.lean ?? 0.18, tilt: 0.14, armN: arm, armF: [60, -215, "rest", -1] }, face: FACE.ill, flip: -1, t });
          const m = [b[0] - 0.55, 0, b[2] - 0.5];
          ma.at(...m);
          ma.set({ pose: go > 0 ? { ...stepping(ma, flatDist(B, C) * go, { armN: [-130, -90, "palm", 1] }), tilt: -0.05 } : { lean: 0.2 * (1 - up), armN: [lerp(210, 150, up), lerp(-150, -90, up), "palm", 1] }, face: F.worried, flip: go > 0 ? -1 : 1, t });
        },
      };
    },
  },

  // ---------------------------------------------------------------- S006: "I am fine"
  S006_1: {
    set: "home_yard", preset: "dawn", shadowSize: 11,
    build(c) {
      const bapa = c.actor("hm_bapa", { res: 1.5 }), ma = c.actor("hm_ma", { res: 1.3 });
      diya(c.root, YARD.lamp, { s: 0.7, halo: 0.42, power: 3.5 });
      droppedPouch(c);
      return {
        cam: cam([-5.2, 1.5, 4.8], [-2.78, 1.18, -0.65], [-5.02, 1.47, 4.4], [-2.62, 1.18, -1.0], 36),
        run(u, lt, t) {
          c.set.mist(0.8); c.set.gate(1);
          ma.at(-0.86, 0.45, -2.14);
          ma.set({ pose: { ...P.clutch, headX: 8 }, face: { mouth: "press", brow: -0.95, raise: 0.4, pupil: 0.95, lookX: 0.9, curve: -0.45 }, flip: -1, t });
          const turned = lt > 0.16, off = seg(lt, 0.3, 0.55) * (1 - seg(lt, 2.2, 2.5)), sw = Math.sin(lt * 8.5);
          bapa.at(-3.74, 0, 1.2);
          bapa.set({
            pose: { tilt: turned ? -0.04 : 0, armN: [lerp(50, 205 + 34 * sw, off), lerp(-228, -10 + 26 * sw, off), "open", 1], armF: [104, -178, "hold", 1, "sickle", 1.1] },
            face: talk(c, t, { mouth: "smile", brow: -0.15, raise: 0.55, squint: 0.25, curve: 0.85 }), flip: turned ? 1 : -1, t,
          });
        },
      };
    },
  },

  // ---------------------------------------------------------------- S007: like any other day
  S007_1: {
    set: "village_lane", preset: "dawn", shadowSize: 12,
    build(c) {
      const bapa = c.actor("hm_bapa", { res: 1.4 }), rider = c.actor("hm_vm2", { res: 1.1, shadow: false });
      const bike = bicycle(c.root, 0, 0, -1.15, Math.PI, "#1f6a4a");
      const bell = new THREE.Group(); c.root.add(bell);
      mesh(new THREE.SphereGeometry(0.045, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2), gold(), 0, 0, 0, bell);
      const ripple = [0.12, 0.2].map((r) => mesh(new THREE.TorusGeometry(r, 0.011, 6, 20, 1.5), new THREE.MeshBasicMaterial({ color: "#fff8e0", transparent: true, opacity: 0.9 }), 0, 0, 0, bell, { rz: Math.PI / 2 - 0.2, cast: false }));
      return {
        cam: cam([-2.2, 1.45, 4.9], [-1.95, 1.08, 0], [-0.35, 1.42, 4.4], [-0.2, 1.08, 0], 35),
        run(u, lt, t) {
          c.set.mist(1); c.set.lights(0.2);
          const x = lerp(-2.7, -0.35, clamp(lt / c.dur));
          const hi = seg(lt, 0.75, 1.05) * (1 - seg(lt, 2.0, 2.35));
          bapa.at(x, 0, 0.45);
          bapa.set({
            pose: { ...stepping(bapa, x + 2.7, { armN: [18, -48, "hold", 1, "sickle", -1.75] }), armF: [lerp(48, 215, hi), lerp(-226, 135, hi), hi > 0.5 ? "open" : "rest", 1], farFront: hi > 0.3 },
            face: { mouth: hi > 0.3 ? "grin" : "smile", raise: 0.5 * hi, squint: 0.3 * hi, curve: 0.8, lookX: 0.8 }, flip: 1, t,
          });
          const bx = 3.2 - lt * 2.5;
          bike.position.x = bx; bike.userData.roll(lt * 2.5);
          rider.at(bx + 0.18, 0.24, -1.1);
          rider.set({ pose: { legs: "ride", lean: 0.2, armN: [236, -118, "fist", 1], armF: [214, -112, "fist", 1] }, face: F.happy, flip: -1, t });
          bell.position.set(bx - 0.4, 1.05, -1.0);
          const ring = (lt > 0.85 && lt < 1.2) || (lt > 1.35 && lt < 1.7);
          ripple.forEach((r, i) => (r.visible = ring && ((lt * 9 + i) % 2) < 1.5));
        },
      };
    },
  },
  S007_2: {
    set: "village_lane", preset: "dawn", shadowSize: 8,
    build(c) {
      const bapa = c.actor("hm_bapa", { res: 2 }), v1 = c.actor("hm_vm1", { res: 1 }), v2 = c.actor("hm_vm3", { res: 1 });
      // the first row, within his reach
      blades(c.root, Array.from({ length: 22 }, (_, i) => [7.45 + (i % 11) * 0.16 + (rnd(i, 3) - 0.5) * 0.05, -0.03, 8.28 + Math.floor(i / 11) * 0.2, 0.9 + rnd(i, 4) * 0.3]), { blades: 9, h: 0.6, w: 0.024, spread: 0.2, base: "#8a7a12", tip: "#ffd63a", amp: 0.12, seed: 13 });
      // the two cutters each work a bay of standing stalks, the blade running through them at the bottom of the stroke
      ripePatch(c, 6.3, 7.25, 0.8, 0.7, 36, 5); ripePatch(c, 8.65, 7.1, 0.8, 0.7, 36, 6);
      const fall1 = strawfall(c, 9), fall2 = strawfall(c, 9);
      // the gamucha round his head: the band lies over his forehead, knot and tails sit behind it under his fists
      const cloth = LOOKS.hm_bapa.shawl;
      const layer = (draw, mat = {}) => {
        const tex = canvasTex(640, 220, (q) => { q.lineJoin = "round"; q.strokeStyle = "#1a1412"; q.lineWidth = 11; draw(q); });
        const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.3, toneMapped: false, color: "#fff1df", ...mat }));
        m.userData.actorCard = true; c.root.add(m); return m;
      };
      const band = layer((q) => {
        const body = () => { q.beginPath(); q.moveTo(104, 56); q.quadraticCurveTo(360, 6, 616, 60); q.quadraticCurveTo(628, 94, 608, 122); q.quadraticCurveTo(360, 78, 112, 134); q.quadraticCurveTo(94, 96, 104, 56); q.closePath(); };
        body(); q.fillStyle = cloth; q.fill(); q.save(); body(); q.clip();
        q.strokeStyle = "rgba(26,20,18,0.55)"; q.lineWidth = 7; for (let x = 150; x < 640; x += 52) { q.beginPath(); q.moveTo(x, 0); q.lineTo(x - 26, 200); q.stroke(); }
        q.beginPath(); q.moveTo(80, 92); q.quadraticCurveTo(360, 40, 640, 90); q.stroke(); q.restore();
        q.strokeStyle = "#1a1412"; q.lineWidth = 11; body(); q.stroke();
        q.beginPath(); q.ellipse(128, 94, 34, 40, 0.2, 0, 7); q.fillStyle = cloth; q.fill(); q.stroke();
        q.beginPath(); q.moveTo(108, 80); q.quadraticCurveTo(130, 100, 152, 92); q.stroke();
      });
      const tails = layer((q) => {
        for (const [a, b, d, e] of [[104, 96, 24, 196], [128, 108, 90, 214]]) { q.beginPath(); q.moveTo(a - 16, b - 10); q.lineTo(d - 16, e - 10); q.lineTo(d + 30, e); q.lineTo(a + 22, b + 6); q.closePath(); q.fillStyle = cloth; q.fill(); q.stroke(); }
      });
      return {
        cam: cam([7.12, 1.46, 10.9], [6.92, 1.38, 8.0], [7.85, 1.62, 11.7], [7.25, 0.98, 8.0], 28, 36),
        run(u, lt, t) {
          c.set.mist(0.7);
          const rest = seg(lt, 1.05, 1.35), raise = seg(lt, 1.25, 1.6), bend = seg(lt, 1.75, 2.3);
          bapa.at(6.8, 0, 8.3);
          const pull = Math.sin(clamp((lt - 0.1) / 0.9) * Math.PI * 4);          // two tugs on the knot
          const tie = { armN: [-118 - 26 * pull, 246 - 8 * pull, "fist", 1], armF: [-150 + 22 * pull, 214, "fist", 1], short: 1.12 };
          const held = { armN: [180, -70, "hold", 1, "sickle", 0.4], armF: [48, -226, "rest", -1] };
          let pose = mix(tie, { armN: [70, -190, "rest", 1], armF: [48, -226, "rest", -1] }, rest);
          if (raise > 0) pose = mix({ armN: [70, -190, "hold", 1, "sickle", 1.0], armF: [48, -226, "rest", -1] }, held, raise);
          if (bend > 0) {
            const R = reapPose(lt - 1.75 + 0.18, 0, 0.9);
            pose = mix(held, R, bend);
            pose.armN = [pose.armN[0], pose.armN[1], "hold", 1, "sickle", lerp(0.4, R.armN[5], bend)];
          }
          bapa.set({ pose, face: { mouth: "smile", brow: 0.15, raise: 0.35, wide: lt < 1.2, pupil: 1.05, lookX: 0.5, lookY: bend * 0.9, curve: 0.5 }, flip: 1, t });
          const hb = bapa.headBox(c.camera);
          const yaw = Math.atan2(c.camera.position.x - 6.8, c.camera.position.z - 8.3);
          for (const [m, off] of [[band, 0.035], [tails, -0.015]]) {
            m.position.set(hb.centre.x - 0.012 * Math.cos(yaw) + off * Math.sin(yaw), hb.centre.y + 0.165 + 0.006 * Math.abs(pull) * (1 - rest), hb.centre.z + off * Math.cos(yaw));
            m.rotation.y = yaw; m.scale.set(0.62, 0.213, 1);
          }
          [[v1, 5.55, 7.55, 1, 0.1, fall1], [v2, 9.35, 7.4, -1, 0.55, fall2]].forEach(([a, x, z, flip, ph, fall]) => {
            a.at(x, 0, z);
            a.set({ pose: reapPose(lt, ph, 0.9), face: { ...F.calm, lookY: 0.8 }, flip, t });
            fall.update(lt, [x, z], flip, ph, 0.9);
          });
        },
      };
    },
  },

  // ---------------------------------------------------------------- S103: the evening before
  S103_1: {
    set: "village_lane", preset: "dusk", shadowSize: 18,
    build(c) {
      const bapa = c.actor("hm_bapa", { res: 1.2 });
      const crew = [["hm_vw1", -3.9, 0.95, true], ["hm_vm1", -2.9, 0.15, false], ["hm_vw3", -2.0, 0.9, true], ["hm_vm2", -5.2, 0.2, false]].map(([id, x, z, load]) => ({ a: c.actor(id, { res: 1 }), x, z, load: load ? strawLoad(c.root) : null }));
      const rider = c.actor("hm_vm3", { res: 1, shadow: false }), bike = bicycle(c.root, 0, 0, -1.4, 0, "#2a4a8a");
      laneShed(c, [3.15, 0, -4.4]);
      // the cut field beside the lane
      blades(c.root, Array.from({ length: 700 }, (_, i) => [-9 + rnd(i, 61) * 19, -0.03, 3.1 + rnd(i, 62) * 6, 0.8 + rnd(i, 63) * 0.5]), { blades: 7, h: 0.17, w: 0.022, spread: 0.18, base: "#8a6a24", tip: "#e0bc62", amp: 0.04, seed: 24 });
      for (const [x, z, s] of [[-3.9, 4.0, 1.1], [-0.4, 4.8, 0.95], [3.6, 3.7, 1.15], [6.2, 4.6, 1]]) sheafStack(c.root, x, z, s);
      for (const [x, z, i] of [[-3.2, -8.8, 0], [5.8, -8.2, 1], [9.4, -8.6, 2]]) smoke(c.root, 16, { at: [x, 4.2, z], radius: 0.16, height: 3.6, size: 0.5, grow: 1.9, color: "#cfc6c0", opacity: 0.4, rate: 0.13, drift: 1.6, seed: 131 + i });
      return {
        cam: cam([-2.6, 2.7, 9.2], [0.0, 1.05, -1.3], [0.2, 2.3, 7.6], [1.55, 0.95, -1.9], 34),
        run(u, lt, t) {
          c.set.lights(0.7);
          const v = 1.05;
          for (const m of crew) {
            m.a.at(m.x + v * lt, 0, m.z);
            const base = m.load ? { armF: [70, 175, "hold", -1], armN: [60, -215, "rest", 1] } : { armN: [18, -48, "hold", 1, "sickle", -1.75] };
            m.a.set({ pose: stepping(m.a, v * lt, base), face: m.load ? { mouth: "smile", raise: 0.3, curve: 0.6, lookX: 0.8 } : { mouth: "flat", lid: 0.35, brow: -0.2, lookX: 0.7, lookY: 0.3 }, flip: 1, t });
            if (m.load) { const hb = m.a.headBox(c.camera); m.load.position.set(hb.centre.x, hb.centre.y + hb.halfH + 0.13, hb.centre.z - 0.02); }
          }
          // father leaves the line of walkers and heads for the shed
          const turn = 1.45, off = clamp((lt - turn) / (c.dur - turn)), A = [0.9 + v * turn, 0, 1.65], B = [3.25, 0, -2.2];
          const at = lt < turn ? [0.9 + v * lt, 0, 1.65] : L3(A, B, off);
          bapa.at(...at);
          const dist = lt < turn ? v * lt : v * turn + flatDist(A, B) * off;
          bapa.set({ pose: stepping(bapa, dist, { armN: [18, -48, "hold", 1, "sickle", -1.75] }), face: { ...F.calm, lookX: 0.8 }, flip: 1, t });
          const bx = -5.6 + lt * 3.4;
          bike.position.x = bx; bike.userData.roll(lt * 3.4);
          rider.at(bx - 0.18, 0.24, -1.35);
          rider.set({ pose: { legs: "ride", lean: 0.2, armN: [236, -118, "fist", 1], armF: [214, -112, "fist", 1] }, face: { mouth: "smile", curve: 0.6, lookX: 0.9 }, flip: 1, t });
        },
      };
    },
  },
  S103_2: {
    set: "wayside_shed", preset: "night", fillI: 1.15, tint: WARM, shadowSize: 7,
    build(c) {
      const bapa = c.actor("hm_bapa", { res: 2.4 });
      const p = crumplePouch(c.root, 1.1, { seed: 3 });
      const key = new THREE.PointLight("#ffc880", 1.5, 3.5, 1.8); key.position.set(0.9, 1.55, 0.2); c.root.add(key);
      return {
        cam: cam3([[1.55, 1.15, 0.52], [1.8, 1.06, -0.9], 36], [[1.52, 1.2, 0.72], [1.9, 1.1, -1.0], 36], [[1.35, 1.38, 2.1], [2.05, 1.0, -1.1], 37], 0.58),
        run(u, lt, t) {
          const turn = seg(lt, 0.15, 0.8), drink = seg(lt, 0.9, 1.4), lower = seg(lt, 1.9, 2.25), fist = seg(lt, 2.05, 2.5), rise = seg(lt, 2.5, 3.05);
          const walkOn = clamp((lt - 3.05) / (c.dur - 3.05));
          const sitting = rise <= 0.02;
          const B = [2.15, 0.04, -1.08], at = walkOn > 0 ? L3([2.2, 0, -0.95], [2.65, 0, -0.55], walkOn) : L3(B, [2.2, 0, -0.95], rise);
          bapa.at(...at);
          const tip = drink * (1 - lower);
          const legs = sitting ? { legs: "sit" } : walkOn > 0 ? stepping(bapa, walkOn * 0.65) : { drop: 125 * (1 - rise), lean: 0.3 * Math.sin(rise * Math.PI) };
          const hold = [lerp(214, 206, tip), lerp(10, 58, tip)], low = seg(lt, 1.9, 2.25), carry = [lerp(hold[0], 190, low), lerp(hold[1], -44, low)];
          const arm = [lerp(carry[0], 96, rise), lerp(carry[1], -170, rise), fist > 0.4 ? "fist" : "hold", 1];
          bapa.set({
            pose: { ...legs, tilt: -0.2 * tip, armN: arm, armF: [120, -150, "rest", 1] },
            face: tip > 0.7 ? { mouth: "flat", lid: 1, eyeArc: "soft", raise: 0.3 } : { mouth: lower > 0.5 ? "press" : "flat", brow: -0.35, lid: 0.4, lookX: 0.85, lookY: lerp(0.8, 0.2, rise), curve: -0.3 },
            flip: walkOn > 0 ? 1 : -1, t,
          });
          // the pouch in his hand: turned over, tipped to his mouth, crushed in the fist and carried off
          const flatHold = inHand(bapa, c.camera, { dy: 0.115, back: 0.06 }), drinking = inHand(bapa, c.camera, { dx: 0.08, dy: 0.0, back: 0.06 }), inFist = inHand(bapa, c.camera, { dy: 0.012, back: -0.03 });
          p.position.copy(flatHold.pos).lerp(drinking.pos, tip);
          if (fist > 0) p.position.lerp(inFist.pos, Math.min(1, fist * 2));
          p.rotation.set(0, flatHold.yaw + Math.PI * 2 * turn, -1.2 * tip);
          p.userData.crush(fist);
        },
      };
    },
  },

  // ---------------------------------------------------------------- S104-S106: that night at home
  S104_1: {
    set: "home_yard", preset: "night", fillI: 1.15, tint: WARM, shadowSize: 9,
    build(c) {
      const ma = c.actor("hm_ma", { res: 1.4 }), bapa = c.actor("hm_bapa", { res: 1.3 });
      bucket(c, BUCKET);
      const pouch = droppedPouch(c);
      const flame = new THREE.PointLight("#ffa44a", 5, 8, 1.7); c.root.add(flame);
      const halo = glow(c.root, 0, 0, 0, 0.55, "#ffb050", 0.6);
      const water = splash(c);
      const A = [-3.05, 0, 0.55], B = [-0.38, 0, -1.62], C = [-1.3, 0, -0.95];
      return {
        cam: cam([0.25, 1.72, 3.9], [-0.55, 0.82, -1.4], [-0.1, 1.52, 2.75], [-0.45, 0.82, -1.45], 36),
        run(u, lt, t) {
          c.set.lights(0.55); c.set.gate(1);
          const point = seg(lt, 2.25, 2.6) * (1 - seg(lt, 4.35, 4.65));
          ma.at(0.72, 0.45, -2.16);
          ma.set({
            pose: { armF: [140, -128, "palm", 1, "lamp", 0], farFront: true, armN: [lerp(60, 238, point), lerp(-215, 108, point), point > 0.5 ? "point" : "rest", 1] },
            face: talk(c, t, { mouth: "frown", brow: -0.95, lid: 0.34, slant: -0.55, pupil: 0.95, lookX: 0.9, lookY: 0.25, curve: -0.75 }), flip: -1, t,
          });
          const h = ma.handPos(c.camera, "F"); flame.position.set(h.x, h.y + 0.18, h.z + 0.3); halo.position.set(h.x, h.y + 0.13, h.z + 0.04);
          halo.scale.setScalar(0.52 + 0.04 * Math.sin(t * 13));
          // he comes in, drops the empty pouch at the edge, washes his feet
          const q = clamp(lt / 1.7), drop = seg(lt, 1.72, 2.05), q2 = clamp((lt - 2.4) / 0.75), wash = seg(lt, 3.15, 3.5);
          const at = q2 > 0 ? L3(B, C, q2) : L3(A, B, q);
          bapa.at(...at);
          pouch.visible = lt >= 2.0;
          let pose, flip = 1;
          if (q < 1) pose = stepping(bapa, flatDist(A, B) * q, { armN: [96, -170, "hold", 1, "pouch", 0.5] });
          else if (q2 <= 0) pose = lt < 2.0 ? { lean: 0.52 * drop, armN: [lerp(96, 214, drop), lerp(-170, -150, drop), "hold", 1, "pouch", 0.5] } : { lean: 0.52 * (1 - seg(lt, 2.1, 2.4)), armN: [lerp(214, 40, seg(lt, 2.1, 2.4)), lerp(-150, -228, seg(lt, 2.1, 2.4)), "open", 1] };
          else if (q2 < 1) { pose = stepping(bapa, flatDist(B, C) * q2); flip = -1; }
          else { pose = { lean: 0.9 * wash, tilt: 0.1, armN: [lerp(40, 148, wash), lerp(-228, -178, wash), "hold", 1, "cup", 1.9 * wash], armF: [lerp(48, 96, wash), lerp(-226, -232, wash), "palm", 1], farFront: true }; flip = -1; }
          bapa.set({ pose, face: { mouth: "flat", brow: -0.3, lid: 0.45, lookX: 0.6, lookY: q2 >= 1 ? 0.9 : 0.1, curve: -0.2 }, flip, t });
          water(t, [C[0] - 0.12, 0.02, C[2] + 0.06], lt > 3.4);
        },
      };
    },
  },
  S105_1: {
    set: "home_yard", preset: "night", fillI: 1.2, tint: WARM, shadowSize: 8,
    build(c) {
      const jhia = c.actor("hm_jhia", { res: 1.6 }), bapa = c.actor("hm_bapa", { res: 1.4 });
      diya(c.root, YARD.lamp, { s: 0.7, halo: 0.46, power: 5.5 });
      droppedPouch(c); bucket(c, BUCKET); schoolBag(c, [1.56, 0.45, -2.2]);
      const water = splash(c);
      return {
        cam: cam([2.15, 1.42, 1.8], [-0.12, 0.98, -1.7], [1.85, 1.32, 1.4], [-0.02, 1.0, -1.72], 36),
        run(u, lt, t) {
          c.set.lights(0.55);
          const lift = seg(lt, 0.1, 0.65);
          sitAtEdge(jhia, 1.0);
          jhia.set({
            pose: { ...mix(Q.book, Q.bookUp, lift), legs: "sit" },
            face: talk(c, t, { mouth: "smile", brow: -0.35, raise: 0.9, wide: true, pupil: 1.3, shine: true, lookX: 0.9, curve: 0.8 }), flip: -1, t,
          });
          const turn = seg(lt, 0.4, 0.95), turned = turn > 0.55;
          bapa.at(-1.3, 0, -0.95);
          bapa.set({
            pose: turned ? { lean: 0.25 * (1 - turn), armN: [60, -224, "rest", 1] } : { lean: 0.9 * (1 - turn * 0.7), tilt: 0.1, armN: [148, -178, "hold", 1, "cup", 1.9], armF: [96, -232, "palm", 1], farFront: true },
            face: turned ? { mouth: "smile", brow: -0.3, raise: 0.4, squint: 0.3, lookX: 0.9, curve: 0.8 } : { mouth: "flat", lid: 0.45, lookY: 0.9 }, flip: turned ? 1 : -1, t,
          });
          water(t, [-1.42, 0.02, -0.89], lt < 0.45);
        },
      };
    },
  },
  S106_1: {
    set: "home_yard", preset: "night", fillI: 1.2, tint: WARM, shadowSize: 8,
    build(c) {
      const jhia = c.actor("hm_jhia", { res: 1.4 }), bapa = c.actor("hm_bapa", { res: 1.5 }), ma = c.actor("hm_ma", { res: 1.1 });
      diya(c.root, YARD.lamp, { s: 0.7, halo: 0.46, power: 5.5 });
      droppedPouch(c); schoolBag(c, [1.7, 0.45, -2.45]);
      const door = new THREE.PointLight("#ffb060", 1.1, 4, 1.6); door.position.set(0.15, 1.9, -2.7); c.root.add(door);
      const A = [0.52, 0, -1.8], B = [0.92, 0, -0.5], D = [2.3, 0, -0.46], C = [2.34, COT_Y, -0.56];
      return {
        cam: cam([0.7, 1.58, 2.8], [0.6, 1.18, -1.9], [1.3, 1.48, 2.45], [1.25, 1.04, -1.7], 36),
        run(u, lt, t) {
          c.set.lights(0.55);
          ma.at(-0.44, 0.45, -3.38);
          ma.set({ pose: { armN: [150, -92, "fist", 1], armF: [-120, -104, "fist", -1], farFront: true, lean: -0.04, tilt: -0.07 }, face: { mouth: "press", brow: -0.7, lid: 0.35, lookX: 0.8, curve: -0.15 }, flip: 1, t });
          sitAtEdge(jhia, 1.2);
          const warm = seg(lt, 0.3, 0.8), go = clamp((lt - 0.95) / 1.2), sit = seg(lt, 2.15, 2.5);
          jhia.set({ pose: { ...Q.book, armN: [150, -120, "hold", 1, "book", -0.05], legs: "sit" }, face: { mouth: warm > 0.5 ? "grin" : "smile", raise: 0.7, squint: 0.35 * warm, lookX: 0.8, lookY: -0.5, curve: 1 }, flip: go > 0.6 ? 1 : -1, t });
          // two pats on her head, then down off the veranda and onto the cot
          
          const l1 = flatDist(A, B), l2 = flatDist(B, D), d = go * (l1 + l2);
          const at = sit > 0 ? L3(D, C, sit) : d < l1 ? L3(A, B, d / l1) : L3(B, D, (d - l1) / l2);
          bapa.at(...at);
          const pat = Math.abs(Math.sin(lt * 6.8)) * (1 - seg(lt, 0.85, 0.95));
          const face = talk(c, t, { mouth: "smile", brow: -0.35, raise: 0.55, squint: 0.25, lookX: 0.6, lookY: 0.55 * (1 - seg(lt, 0.9, 1.2)), curve: 0.85 });
          let pose;
          if (go <= 0) pose = { lean: 0.05, short: 1.3, armN: [270, 112 + 48 * pat, "palm", 1] };
          else if (go < 1) pose = stepping(bapa, d);
          else pose = sit < 0.93 ? { drop: 125 * sit, lean: 0.28 * Math.sin(sit * Math.PI) } : { legs: "sit", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1] };
          bapa.set({ pose, face, flip: go < 1 ? 1 : -1, t });
        },
      };
    },
  },
};

// a child on the veranda edge, feet hanging
function sitAtEdge(a, x) { a.at(x, YARD.sitY - a.look.legL * 0.62 * a.unit + 0.02, YARD.sitZ); }
