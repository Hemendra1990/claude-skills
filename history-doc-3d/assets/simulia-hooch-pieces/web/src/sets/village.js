// Present-day rural north Odisha: lane, family yard, wayside shed, district ward, forest track, inquiry room.
// No readable names of real places, shops or people anywhere on a set.
import * as THREE from "three";
import { POUCH, paintPouch } from "../cast/pouchart.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { terrain, palms, house, mesh, box, cyl, pbr, flat, rnd, clamp, fbm, glow, Inst } from "../world/kit.js";
import { blades, bananas, egrets, cow, hens, flock, butterflies, fireflies, motes, smoke, mist, cloth, ticker, control, swing } from "../world/alive.js";
import { scatterTrees, shrubs, mountains } from "./common.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const group = (parent, x = 0, y = 0, z = 0, ry = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g); return g; };
const emissive = (color, k = 1) => new THREE.MeshStandardMaterial({ color: "#222", emissive: color, emissiveIntensity: k, roughness: 0.6 });
const tube = (parent, pts, r, mat) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, r, 6), mat, 0, 0, 0, parent, { cast: false });

// painted canvas on a flat plane
function painted(parent, w, h, x, y, z, draw, { px = 256, ry = 0, rx = 0, basic = false } = {}) {
  const c = document.createElement("canvas"); c.width = px; c.height = Math.round((px * h) / w);
  const g = c.getContext("2d"), tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const redraw = (...a) => { g.clearRect(0, 0, c.width, c.height); draw(g, c.width, c.height, ...a); tex.needsUpdate = true; };
  redraw();
  const mat = basic ? new THREE.MeshBasicMaterial({ map: tex, transparent: true }) : new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, transparent: true });
  const m = mesh(new THREE.PlaneGeometry(w, h), mat, x, y, z, parent, { ry, rx, cast: false });
  m.userData.redraw = redraw;
  return m;
}
const FONT = '"Noto Sans Oriya", "Oriya Sangam MN", "Noto Sans", sans-serif';

// ------------------------------------------------------------------ vehicles (nose toward +x, wheels on y = 0)
function wheel(parent, x, y, z, r, width = 0.16) {
  const g = group(parent, x, y, z);
  mesh(new THREE.TorusGeometry(r - width / 2, width / 2, 10, 26), flat("#17151a", 0.7), 0, 0, 0, g);
  cyl(r * 0.42, r * 0.42, width * 0.8, flat("#b9bec6", 0.35), 0, 0, 0, g, { rx: Math.PI / 2 });
  for (let k = 0; k < 3; k++) box(r * 1.5, 0.03, 0.03, flat("#8d939c", 0.4), 0, 0, width * 0.3, g, { rz: (k * Math.PI) / 3 });
  return g;
}
// Odisha 108 ambulance (from the owner's photo): white high-roof van, green stripes and checker band, green panel
// with the number in Odia numerals, blue roof light, black bull bar. userData.roll(metres) turns the wheels.
const AMB_GREEN = "#0b8a64", AMB_DARK = "#0a6a4e";
function ambulanceSide(g, s) {
  const x0 = -2.15, x1 = 2.18, y0 = 0.55, y1 = 2.52;
  painted(g, x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2, s * 0.904, (q, w, h) => {
    const k = w / (x1 - x0), X = (v) => (s > 0 ? v - x0 : x1 - v) * k, Y = (v) => (y1 - v) * k;
    const rect = (a, b, c, d, col) => { q.fillStyle = col; q.fillRect(Math.min(X(a), X(c)), Y(Math.max(b, d)), Math.abs(X(c) - X(a)), Math.abs(b - d) * k); };
    const shape = (pts, col) => { q.fillStyle = col; q.beginPath(); pts.forEach(([a, b], i) => q[i ? "lineTo" : "moveTo"](X(a), Y(b))); q.closePath(); q.fill(); };
    const word = (t, a, b, size, col, weight = 800, maxW = 9) => { q.fillStyle = col; q.font = `${weight} ${size * k}px ${FONT}`; q.textAlign = "center"; q.textBaseline = "middle"; q.fillText(t, X(a), Y(b), maxW * k); };
    rect(-2.15, 2.22, 1.1, 2.31, AMB_GREEN);
    shape([[0.48, 1.52], [1.52, 1.52], [1.1, 2.16], [0.48, 2.16]], "#1f3348"); shape([[1.0, 1.52], [1.18, 1.52], [0.88, 2.16], [0.7, 2.16]], "#3d5a75");
    rect(-1.88, 1.64, -0.78, 2.14, "#1f3348"); rect(-1.7, 1.64, -1.52, 2.14, "#3d5a75");
    rect(-0.64, 1.3, 0.3, 2.17, AMB_GREEN);
    word("୧୦୮", -0.17, 1.82, 0.46, "#ffffff", 900, 0.86); word("ଆମ୍ବୁଲାନ୍ସ ସେବା", -0.17, 1.43, 0.13, "#ffffff", 800, 0.86);
    word("ଜାତୀୟ ଆମ୍ବୁଲାନ୍ସ ସେବା", -1.33, 1.48, 0.12, AMB_DARK, 800, 1.2);
    rect(-2.15, 1.06, 2.18, 1.28, AMB_GREEN);
    rect(0.55, 1.15, 1.35, 1.19, "#e8c21e"); rect(-2.05, 1.15, -1.5, 1.19, "#e8c21e");
    for (let i = 0; i < 29; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2 === 0) rect(-2.15 + i * 0.13, 0.8 + j * 0.13, -2.02 + i * 0.13, 0.93 + j * 0.13, AMB_GREEN);
    rect(-2.15, 0.68, 2.18, 0.76, AMB_GREEN);
    for (const sx of [-0.72, 0.38, 1.58]) rect(sx, 0.66, sx + 0.016, sx > 1 ? 1.5 : 2.2, "rgba(60,70,70,0.55)");
    rect(0.5, 1.38, 0.68, 1.42, "#222a30");
    q.fillStyle = "#c92f2f"; q.beginPath(); q.arc(X(1.05), Y(1.4), 0.085 * k, 0, 7); q.fill(); q.fillStyle = "#fff"; q.beginPath(); q.arc(X(1.05), Y(1.4), 0.045 * k, 0, 7); q.fill();
  }, { px: 1024, ry: s > 0 ? 0 : Math.PI });
}
export function ambulance(parent, x = 0, y = 0, z = 0, ry = 0) {
  const g = group(parent, x, y, z, ry), white = flat("#f4f5f2", 0.4), black = flat("#17181b", 0.55), glass = flat("#1f3348", 0.12, { metalness: 0.4 });
  const body = new THREE.Shape();
  [[-2.15, 0.55], [2.0, 0.55], [2.18, 0.72], [2.18, 1.06], [2.0, 1.32], [1.62, 1.46], [1.12, 2.26], [0.82, 2.52], [-2.06, 2.52], [-2.15, 2.4]].forEach(([a, b], i) => body[i ? "lineTo" : "moveTo"](a, b));
  const geo = new THREE.ExtrudeGeometry(body, { depth: 1.8, bevelEnabled: false }); geo.translate(0, 0, -0.9);
  mesh(geo, white, 0, 0, 0, g);
  ambulanceSide(g, 1); ambulanceSide(g, -1);
  box(0.02, 0.86, 1.62, glass, 1.388, 1.872, 0, g, { rz: 0.559 });                 // windscreen on the sloped face
  for (const wz of [-0.4, 0.4]) box(0.03, 0.5, 0.018, black, 1.5, 1.74, wz, g, { rz: 0.9 });
  box(0.16, 0.2, 1.86, black, 2.16, 0.62, 0, g);
  box(0.03, 0.2, 0.8, black, 2.19, 0.92, 0, g);
  box(0.02, 0.13, 0.4, flat("#e9c21a", 0.5), 2.25, 0.62, 0, g);                     // blank yellow plate: no real number
  for (const [by, len] of [[0.74, 1.6], [1.04, 1.2]]) cyl(0.035, 0.035, len, black, 2.36, by, 0, g, { rx: Math.PI / 2 });
  for (const bz of [-0.58, 0, 0.58]) cyl(0.032, 0.032, 0.52, black, 2.36, 0.82, bz, g);
  painted(g, 0.5, 0.2, 2.0, 1.42, 0, (q, w, h) => { q.fillStyle = AMB_GREEN; q.fillRect(0, 0, w, h); q.fillStyle = "#fff"; q.font = `900 ${h * 0.8}px ${FONT}`; q.textAlign = "center"; q.textBaseline = "middle"; q.fillText("୧୦୮", w / 2, h * 0.54); }, { ry: Math.PI / 2, px: 256 }).rotation.set(-1.2, Math.PI / 2, 0, "YXZ");
  painted(g, 1.78, 1.9, -2.156, 1.5, 0, (q, w, h) => {
    q.fillStyle = "#1f3348"; q.fillRect(w * 0.14, h * 0.14, w * 0.32, h * 0.22); q.fillRect(w * 0.54, h * 0.14, w * 0.32, h * 0.22);
    q.fillStyle = AMB_GREEN; q.fillRect(0, h * 0.62, w, h * 0.11); q.fillRect(0, h * 0.9, w, h * 0.04); q.fillRect(w * 0.18, h * 0.39, w * 0.64, h * 0.2);
    const s = w / 14; for (let i = 0; i < 14; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2 === 0) q.fillRect(i * s, h * 0.74 + j * s, s, s);
    q.fillStyle = "#fff"; q.font = `900 ${h * 0.16}px ${FONT}`; q.textAlign = "center"; q.textBaseline = "middle"; q.fillText("୧୦୮", w / 2, h * 0.495);
  }, { ry: -Math.PI / 2, px: 512 });
  for (const s of [-1, 1]) {
    box(0.05, 0.2, 0.26, emissive("#fff2c0", 1.4), 2.2, 0.92, s * 0.66, g, { cast: false });
    box(0.05, 0.26, 0.18, emissive("#ff3a2a", 0.8), -2.16, 1.0, s * 0.8, g, { cast: false });
    box(0.14, 0.09, 0.05, emissive("#ff8a1e", 0.8), 0.62, 2.4, s * 0.92, g, { cast: false });
    box(0.14, 0.09, 0.05, emissive("#e0332a", 0.8), -1.86, 2.4, s * 0.92, g, { cast: false });
    box(0.07, 0.22, 0.1, black, 1.56, 1.6, s * 0.99, g);                            // wing mirrors
  }
  const wheels = [];
  for (const wx of [-1.35, 1.4]) for (const s of [-1, 1]) wheels.push(wheel(g, wx, 0.38, s * 0.86, 0.38, 0.2));
  box(0.34, 0.07, 1.3, flat("#d8dbe0", 0.35), 0.62, 2.555, 0, g);
  const beacons = [-0.4, 0.4].map((bz) => {
    const mat = emissive("#2a63ff", 1);
    box(0.3, 0.14, 0.52, mat, 0.62, 2.65, bz, g, { cast: false });
    return { mat, halo: glow(g, 0.62, 2.67, bz, 0.8, "#2a63ff", 0.45) };
  });
  const light = new THREE.PointLight("#3a74ff", 0, 11, 1.8); light.position.set(0.6, 3.0, 0); g.add(light);
  let on = true;
  ticker(g, (t) => {
    const phase = Math.floor(t * 3.2) % 2;
    beacons.forEach((b, i) => { const lit = on && phase === i; b.mat.emissiveIntensity = lit ? 3 : 0.3; b.halo.visible = lit; });
    light.visible = on; light.position.z = phase ? 0.4 : -0.4; light.intensity = 9;
  });
  g.userData.roll = (d) => { for (const w of wheels) w.rotation.z = -d / 0.38; };
  g.userData.flash = (k) => { on = !!k; };
  return g;
}
export function motorbike(parent, x, y, z, ry = 0, color = "#a81f2a") {
  const g = group(parent, x, y, z, ry), paint = flat(color, 0.35, { metalness: 0.3 }), steel = flat("#b9bec6", 0.35), black = flat("#19171c", 0.6);
  const wheels = [wheel(g, -0.62, 0.32, 0, 0.32, 0.11), wheel(g, 0.66, 0.32, 0, 0.32, 0.11)];
  box(0.55, 0.28, 0.24, paint, 0.14, 0.78, 0, g, { rz: 0.1 }); box(0.62, 0.1, 0.22, black, -0.36, 0.78, 0, g);
  box(0.7, 0.24, 0.18, flat("#4a4d55", 0.5), 0, 0.46, 0, g);
  tube(g, [V(0.66, 0.32, 0), V(0.5, 0.82, 0), V(0.42, 1.02, 0)], 0.035, steel);
  cyl(0.022, 0.022, 0.66, black, 0.42, 1.03, 0, g, { rx: Math.PI / 2 });
  box(0.12, 0.16, 0.16, emissive("#fff2c0", 0.5), 0.58, 0.88, 0, g);
  box(0.4, 0.07, 0.16, paint, -0.72, 0.66, 0, g, { rz: 0.28 });
  g.userData.roll = (d) => { for (const w of wheels) w.rotation.z = -d / 0.32; };
  return g;
}
export function bicycle(parent, x, y, z, ry = 0, color = "#1f6a4a") {
  const g = group(parent, x, y, z, ry), paint = flat(color, 0.45, { metalness: 0.3 }), black = flat("#19171c", 0.6);
  const wheels = [wheel(g, -0.52, 0.33, 0, 0.33, 0.05), wheel(g, 0.56, 0.33, 0, 0.33, 0.05)];
  const P = { a: V(-0.52, 0.33, 0), b: V(0.02, 0.33, 0), s: V(-0.2, 0.8, 0), h: V(0.4, 0.82, 0), f: V(0.56, 0.33, 0) };
  const bar = (u, v) => { const d = v.clone().sub(u), m = cyl(0.018, 0.018, d.length(), paint, 0, 0, 0, g); m.position.copy(u).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); };
  bar(P.a, P.b); bar(P.a, P.s); bar(P.b, P.s); bar(P.b, P.h); bar(P.s, P.h); bar(P.h, P.f);
  bar(P.h, V(0.37, 1.0, 0)); cyl(0.016, 0.016, 0.5, black, 0.37, 1.0, 0, g, { rx: Math.PI / 2 });
  box(0.26, 0.06, 0.12, black, -0.22, 0.86, 0, g);
  g.userData.roll = (d) => { for (const w of wheels) w.rotation.z = -d / 0.33; };
  return g;
}
export function plasticDrum(parent, x, y, z, s = 1, color = "#2f6fb0") {
  const g = group(parent, x, y, z);
  const m = flat(color, 0.5);
  cyl(0.34 * s, 0.34 * s, 0.9 * s, m, 0, 0.45 * s, 0, g, { seg: 20 });
  for (const h of [0.22, 0.68]) mesh(new THREE.TorusGeometry(0.345 * s, 0.025 * s, 6, 24), m, 0, h * s, 0, g, { rx: Math.PI / 2 });
  cyl(0.28 * s, 0.28 * s, 0.05 * s, flat("#222a36", 0.6), 0, 0.915 * s, 0, g, { seg: 20 });
  return g;
}
// a plain unlabelled plastic pouch (no brand, no colour of any real product)
// a flat clear plastic pouch with crimped ends and no label: bulging in the middle, sealed edges
let pouchMats = null;
// shared materials for every 3D pouch (act1's crumpled one too)
export function pouchLook() {
  if (pouchMats) return pouchMats;
  const cv = document.createElement("canvas"); cv.width = 256; cv.height = 340;
  paintPouch(cv.getContext("2d"), 0, 0, 256, 340);
  const map = new THREE.CanvasTexture(cv); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
  pouchMats = {
    face: new THREE.MeshStandardMaterial({ map, roughness: 0.26, metalness: 0.08, emissive: "#ffffff", emissiveMap: map, emissiveIntensity: 0.14 }),
    seal: flat(POUCH.seal, 0.3), crimp: flat(POUCH.crimp, 0.4),
  };
  return pouchMats;
}
export function pouch(parent, x, y, z, s = 1, { rz = 0, ry = 0 } = {}) {
  const g = group(parent, x, y, z, ry); g.rotation.z = rz;
  const m = pouchLook(), w = 0.15, h = 0.2, t = 0.03;
  // front and back are the same puffed sheet, the back turned round, so the lettering reads from both sides
  const geo = new THREE.PlaneGeometry(w, h, 14, 14), p = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) p.setZ(i, t * Math.sin(Math.PI * uv.getX(i)) ** 0.5 * Math.sin(Math.PI * uv.getY(i)) ** 0.8);
  geo.computeVertexNormals();
  mesh(geo, m.face, 0, 0.088, 0, g, { cast: true });
  mesh(geo, m.face, 0, 0.088, 0, g, { cast: false }).rotation.y = Math.PI;
  for (const [yy, hh] of [[0.19, 0.022], [-0.012, 0.018]]) { box(0.15, hh, 0.006, m.seal, 0, yy, 0, g); for (let i = 0; i < 7; i++) box(0.004, hh * 0.9, 0.009, m.crimp, -0.063 + i * 0.021, yy, 0, g); }
  g.scale.setScalar(s);
  return g;
}
function pickup(parent, x, y, z, ry = 0) {
  const g = group(parent, x, y, z, ry), body = flat("#5a6b4a", 0.55), glass = flat("#1d2c40", 0.15, { metalness: 0.4 });
  box(1.3, 1.0, 1.7, body, 1.25, 1.05, 0, g); box(0.9, 0.62, 1.66, body, 1.1, 1.8, 0, g);
  box(0.06, 0.5, 1.5, glass, 1.58, 1.8, 0, g, { rz: 0.24 });
  box(2.4, 0.46, 1.72, body, -0.65, 0.78, 0, g);
  const tarp = mesh(new THREE.CylinderGeometry(0.84, 0.84, 2.3, 22, 1, false, 0, Math.PI), flat("#2f4f7a", 0.8), -0.65, 0.98, 0, g, { rz: Math.PI / 2, rx: 0 });
  tarp.rotation.set(0, 0, Math.PI / 2); tarp.scale.set(0.9, 1, 1);
  for (const k of [-0.7, 0, 0.7]) mesh(new THREE.TorusGeometry(0.8, 0.018, 6, 22, Math.PI), flat("#d9c9a0", 0.8), -0.65 + k, 0.98, 0, g, { ry: Math.PI / 2 });
  const wheels = [];
  for (const wx of [-1.15, 1.25]) for (const s of [-1, 1]) wheels.push(wheel(g, wx, 0.38, s * 0.84, 0.38, 0.2));
  const heads = [-1, 1].map((s) => { box(0.05, 0.18, 0.24, emissive("#fff2c0", 1.6), 1.92, 0.95, s * 0.6, g, { cast: false }); return glow(g, 2.0, 0.95, s * 0.6, 1.0, "#ffe9a8", 0.7); });
  g.userData.roll = (d) => { for (const w of wheels) w.rotation.z = -d / 0.38; };
  g.userData.heads = (k) => heads.forEach((h) => (h.visible = !!k));
  return g;
}

// ------------------------------------------------------------------ shared village pieces
function tiledHouse(parent, x, y, z, ry, { w = 7, h = 2.9, d = 4.6, wall = "#e9d2a8", band = "#9a3a2c", veranda = true, door = true } = {}) {
  const g = group(parent, x, y, z, ry);
  const wallM = flat(wall, 0.9), bandM = flat(band), white = flat("#f3ead6"), wood = pbr("rough_wood", 1, "#7a4a28", 0.85, { boost: 1.2 });
  box(w, h, d, wallM, 0, h / 2, 0, g); box(w + 0.1, 0.55, d + 0.1, bandM, 0, 0.27, 0, g);
  // pitched roof of red tiles with a ridge
  const rise = 1.35, shape = new THREE.Shape(); shape.moveTo(-d / 2 - 0.55, 0); shape.lineTo(0, rise); shape.lineTo(d / 2 + 0.55, 0); shape.closePath();
  const eg = new THREE.ExtrudeGeometry(shape, { depth: w + 0.6, bevelEnabled: false }); eg.rotateY(Math.PI / 2); eg.translate(-(w + 0.6) / 2, 0, 0);
  mesh(eg, flat("#b04a2c", 0.8), 0, h, 0, g);
  const slope = Math.atan2(rise, d / 2 + 0.55), len = Math.hypot(rise, d / 2 + 0.55);
  for (const s of [-1, 1]) for (let k = 0; k < Math.floor((w + 0.6) / 0.3); k++) box(0.09, 0.06, len, flat(k % 3 ? "#c25a34" : "#a8402a", 0.75), -(w + 0.6) / 2 + 0.2 + k * 0.3, h + rise / 2 + 0.02, (s * (d / 2 + 0.55)) / 2, g, { rx: s * slope });
  cyl(0.09, 0.09, w + 0.7, flat("#8d2f22"), 0, h + rise + 0.03, 0, g, { rz: Math.PI / 2 });
  if (door) { box(1.2, 2.0, 0.1, wood, 0, 1.0, d / 2 + 0.03, g); box(1.5, 0.14, 0.14, white, 0, 2.08, d / 2 + 0.05, g); box(0.06, 1.9, 0.04, flat("#4a2a16"), 0, 1.0, d / 2 + 0.09, g); }
  for (const sx of [-w * 0.31, w * 0.31]) { box(0.95, 0.85, 0.08, flat("#2e221c"), sx, 1.55, d / 2 + 0.02, g); for (const k of [-0.25, 0, 0.25]) box(0.045, 0.85, 0.1, flat("#3f6a5a"), sx + k, 1.55, d / 2 + 0.05, g); box(1.15, 0.1, 0.16, white, sx, 1.08, d / 2 + 0.06, g); box(1.15, 0.1, 0.16, white, sx, 2.02, d / 2 + 0.06, g); }
  for (let k = 0; k < Math.floor(w / 0.55); k++) mesh(new THREE.CircleGeometry(0.075, 10), white, -w / 2 + 0.4 + k * 0.55, h - 0.28, d / 2 + 0.07, g, { cast: false });
  if (veranda) {
    box(w, 0.45, 1.5, pbr("clay_plaster", [4, 1], "#c9784a", 0.9, { boost: 1.3 }), 0, 0.22, d / 2 + 0.75, g);
    for (const sx of [-w / 2 + 0.25, -1.15, 1.15, w / 2 - 0.25]) cyl(0.09, 0.11, 2.05, wood, sx, 1.47, d / 2 + 1.38, g);
    box(w + 0.5, 0.12, 1.95, flat("#a8432b", 0.8), 0, 2.58, d / 2 + 0.85, g, { rx: 0.2 });
    for (let k = 0; k < Math.floor((w + 0.5) / 0.34); k++) box(0.09, 0.05, 1.95, flat("#c25a34", 0.75), -(w + 0.5) / 2 + 0.2 + k * 0.34, 2.66, d / 2 + 0.85, g, { rx: 0.2 });
  }
  return g;
}
// electricity poles with sagging wires along x
function powerLine(parent, z, x0, x1, step = 11) {
  const concrete = flat("#b9b3a6", 0.9), wire = flat("#2a2622", 0.6);
  const xs = []; for (let x = x0; x <= x1; x += step) xs.push(x);
  for (const x of xs) { cyl(0.09, 0.14, 6.4, concrete, x, 3.2, z, parent); box(0.1, 0.1, 1.2, concrete, x, 6.2, z, parent); }
  for (let i = 0; i < xs.length - 1; i++) for (const dz of [-0.5, 0.5]) tube(parent, [V(xs[i], 6.26, z + dz), V((xs[i] + xs[i + 1]) / 2, 5.85, z + dz), V(xs[i + 1], 6.26, z + dz)], 0.012, wire);
}
function sheaf(parent, x, y, z, s = 1, ry = 0) {
  const g = group(parent, x, y, z, ry), straw = flat("#e0b440", 1), tie = flat("#8a6420", 1);
  mesh(new THREE.ConeGeometry(0.26 * s, 0.62 * s, 10), straw, 0, 0.31 * s, 0, g);
  mesh(new THREE.ConeGeometry(0.2 * s, 0.3 * s, 10), straw, 0, 0.66 * s, 0, g, { rx: Math.PI });
  mesh(new THREE.TorusGeometry(0.07 * s, 0.025 * s, 6, 14), tie, 0, 0.52 * s, 0, g, { rx: Math.PI / 2 });
  return g;
}
// December: ripe and cut paddy, in the region given by pick(i, r) -> [x, z] or null
function paddy(parent, pick, n, seed = 1) {
  const ripe = [], stubble = [];
  for (let i = 0; i < n; i++) {
    const p = pick(i, (k) => rnd(i, seed + k)); if (!p) continue;
    const cut = fbm(p[0] * 0.09 + seed, p[1] * 0.09) > 0.52;
    (cut ? stubble : ripe).push([p[0], -0.03, p[1], 0.8 + rnd(i, seed + 7) * 0.45]);
  }
  blades(parent, ripe, { blades: 9, h: 0.6, w: 0.024, spread: 0.24, base: "#8a7a12", tip: "#ffd63a", amp: 0.16, seed: 3 });
  blades(parent, stubble, { blades: 7, h: 0.16, w: 0.02, spread: 0.18, base: "#8a6a24", tip: "#d9b45a", amp: 0.05, seed: 4 });
}
// warm bulbs that a shot switches on with set.lights(k)
function bulbs(root, list) {
  const items = list.map(([x, y, z, power = 6]) => {
    const mat = emissive("#ffd27a", 0);
    mat.color.set("#cfc8b4");                              // switched off it reads as a glass bulb, not a black ball
    mesh(new THREE.SphereGeometry(0.08, 12, 9), mat, x, y, z, root, { cast: false });
    if (y > 1.5) { mesh(new THREE.CylinderGeometry(0.035, 0.045, 0.07, 10), flat("#3a2a20", 0.7), x, y + 0.1, z, root, { cast: false }); mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.6, 6), flat("#2a2420", 0.8), x, y + 0.43, z, root, { cast: false }); }
    const halo = glow(root, x, y, z, 0.9, "#ffbe60", 0.8);
    const pl = power ? new THREE.PointLight("#ffb45a", 0, 12, 1.7) : null; if (pl) { pl.position.set(x, y - 0.1, z + 0.15); root.add(pl); }
    return { mat, halo, pl, power };
  });
  const set = (k) => items.forEach((b) => { b.mat.emissiveIntensity = 1.5 * k; b.halo.visible = k > 0.02; b.halo.material.opacity = 0.3 * k; if (b.pl) b.pl.intensity = b.power * 0.7 * k; });
  set(0);
  return set;
}
function farLand(root, flatR = 70) {
  const mt = mountains(260, 420, 34, 9);
  const farH = (x, z) => (Math.hypot(x, z) < flatR ? -1.2 : mt(x, z) - 0.05);
  root.add(terrain({ w: 900, d: 900, sx: 160, sz: 160, height: farH, paint: (x, z, y) => (y > 8 ? { grass: 0.7, slopeRock: 1 } : { grass: 0.75, dry: 0.2 }) }));
  scatterTrees(root, 700, (i, r) => { const a = r(0) * Math.PI * 2, d = flatR + 2 + r(1) * 150; return [Math.cos(a) * d, Math.sin(a) * d]; }, farH, ["mango", "peepal", "island"], [6, 12], 11);
}

// ------------------------------------------------------------------ the lane: runs along x, camera side is +z
export function village_lane() {
  const root = new THREE.Group();
  root.add(terrain({ w: 150, d: 150, sx: 150, sz: 150, paint: (x, z) => {
    const az = Math.abs(z);
    if (az < 2.5) { const rut = Math.max(0, 1 - Math.abs(az - 1.1) / 0.45); return { dirt: 0.75 - rut * 0.3, mud: rut * 0.15, slopeRock: 0 }; }
    if (z > -14 && z < 7) return { dirt: 0.42, grass: 0.4 + (fbm(x * 0.3, z * 0.3) - 0.5) * 0.6, slopeRock: 0 };
    return { grass: 0.5, dry: 0.35, dirt: 0.15, slopeRock: 0 };
  } }));
  farLand(root, 72);
  const walls = ["#f2dca4", "#8fd0bc", "#f0a96a", "#e9e4d2", "#e8949e", "#f2cf5a"];
  [[-19, -8.6], [-10.5, -8.2], [-1.5, -8.8], [7.6, -8.2], [16.5, -8.7], [25, -8.4]].forEach(([x, z], i) => {
    if (i % 3 === 1) house(root, x, 0, z, (rnd(i, 2) - 0.5) * 0.14, { i: i + 4, w: 6.6, h: 3.0, thatch: true });
    else tiledHouse(root, x, 0, z, (rnd(i, 2) - 0.5) * 0.14, { w: 6.4 + rnd(i, 3), wall: walls[i], band: i % 2 ? "#3a6a8a" : "#9a3a2c" });
  });
  const huts = new Inst("hut"); [[-26, -16, 3.8], [-13, -19, 4.0], [4, -20, 3.6], [18, -18, 4.1], [31, -15, 3.7]].forEach(([x, z, h], i) => huts.add(x, 0, z, h, (rnd(i, 4) - 0.5) * 0.5)); huts.build(root);
  powerLine(root, -3.7, -33, 33);
  motorbike(root, -7.4, 0, -3.1, 0.25); bicycle(root, 9.2, 0, -3.3, -0.2); bicycle(root, -15, 0, -3.0, 2.9, "#2a4a8a");
  const wood = pbr("rough_wood", 1, "#8a5528");
  for (const [x, z] of [[-14, -5], [12.5, -5.2]]) { for (const dx of [-1.4, 1.4]) cyl(0.045, 0.055, 1.7, wood, x + dx, 0.85, z, root); cyl(0.012, 0.012, 2.8, flat("#c8a86a"), x, 1.65, z, root, { rz: Math.PI / 2 }); ["#c4312a", "#f4c430", "#2a8fd0"].forEach((col, k) => cloth(root, x - 0.8 + k * 0.8, 1.65, z, 0, 0.62, 0.9, col, { seed: k + 2, amp: 0.18 })); }
  bananas(root, [[-5.6, 0, -5.6, 1], [3.2, 0, -6.0, 0.9], [12, 0, -9.5, 1.1], [-15, 0, -11, 1], [21.4, 0, -5.4, 1]]);
  palms(root, [[-24, 0, -5, 10], [-6.4, 0, -14, 11], [3, 0, -13, 9.5], [12.5, 0, -15, 12], [22, 0, -13, 10], [-17, 0, -22, 11], [29, 0, -4, 11], [-31, 0, 6, 10], [27, 0, 12, 12], [-22, 0, 18, 9.5]]);
  scatterTrees(root, 130, (i, r) => [-70 + r(1) * 140, -24 - r(2) * 45], () => 0, ["mango", "peepal"], [6, 11], 5);
  scatterTrees(root, 60, (i, r) => { const x = -70 + r(1) * 140, z = 28 + r(2) * 40; return [x, z]; }, () => 0, ["mango", "peepal"], [6, 10], 17);
  paddy(root, (i, r) => { const x = -34 + r(1) * 68, z = 8 + r(2) * 18; return Math.abs(x) < 5 && z < 14 ? null : [x, z]; }, 2600, 21);
  for (const [x, z, s] of [[-9, 9.5, 1], [-10, 10.6, 0.9], [11, 9.2, 1.1], [12.3, 10.4, 0.9], [-3.6, -4.05, 0.8]]) sheaf(root, x, 0, z, s, x);
  shrubs(root, 220, (i, r) => { const x = -34 + r(1) * 68, z = r(2) < 0.5 ? 3.3 + r(3) * 1.6 : -2.9 - r(3) * 0.7; return Math.abs(x) < 7 && z > 0 ? null : [x, z]; }, () => 0, 43, "grass", [0.2, 0.45]);
  cow(root, -12.6, 0, -4.7, 0.5, { color: "#efe7da", seed: 3 }); cow(root, 17.8, 0, -4.4, 2.5, { color: "#b9743a", lying: true, seed: 5 });
  hens(root, { n: 5, cx: 5.6, cz: -2.9, rx: 1.6, rz: 0.5 });   // clear of the veranda plinth (ends z -4.4)
  egrets(root, { n: 4, cx: 15, cz: 13, rx: 4, rz: 3 });
  flock(root, { n: 10, at: [0, 15, -40], r: [18, 12], speed: 0.22, size: 0.45, color: "#2a2630", seed: 8 });
  motes(root, 60, { at: [0, 2, 0], box: [14, 3.5, 8] });
  fireflies(root, 110, { at: [-8, 1.0, 12], box: [30, 2, 8], seed: 71 });
  for (const [x, z, i] of [[-10.5, -9, 0], [16.5, -9.4, 1]]) smoke(root, 14, { at: [x, 4.4, z], radius: 0.15, height: 5, size: 0.45, grow: 1.8, color: "#d4d0cc", opacity: 0.3, rate: 0.1, drift: 2.4, seed: 91 + i });
  const lights = bulbs(root, [[-1.5, 2.35, -4.95, 8], [7.6, 2.35, -4.35, 0], [-10.5, 2.35, -4.35, 0], [16.5, 2.35, -4.85, 5]]);
  let fog = 0;
  const veil = mist(root, 20, { at: [0, 0.5, -3], box: [46, 0.5, 14], opacity: 0.2, color: "#dfe6f2" });
  control(root, () => { veil.visible = fog > 0.01; });
  return { root, preset: "day", shadowSize: 22, lights, mist: (k) => { fog = k; }, reset() { lights(0); fog = 0; }, anchors: { stage: [0, 0, 0], lane: { x0: -30, x1: 30, z0: -2.3, z1: 2.3 }, door: [-1.5, 0.45, -5.9] } };
}

// ------------------------------------------------------------------ the family's yard
export function home_yard() {
  const root = new THREE.Group();
  root.add(terrain({ w: 150, d: 150, sx: 150, sz: 150, paint: (x, z) => (Math.abs(x) < 8.4 && z > -8 && z < 6 ? { dirt: 0.72, grass: 0.05, slopeRock: 0 } : { grass: 0.55, dry: 0.3, slopeRock: 0 }) }));
  farLand(root, 66);
  tiledHouse(root, 0, 0, -5.4, 0, { w: 8.6, h: 2.95, d: 3.6, wall: "#f2d38c", band: "#a8342a" });
  const mud = pbr("clay_plaster", [4, 1], "#c98a58", 0.95, { boost: 1.2 }), wood = pbr("rough_wood", 1, "#8a5528", 0.85, { boost: 1.2 }), white = flat("#f3ead6"), red = flat("#c4403a");
  for (const s of [-1, 1]) { box(0.35, 0.95, 10.7, mud, s * 8.3, 0.47, -1.6, root); box(0.46, 0.1, 10.8, flat("#8d3326"), s * 8.3, 0.99, -1.6, root); }
  box(3.6, 0.95, 0.35, mud, -6.5, 0.47, -6.8, root); box(3.6, 0.95, 0.35, mud, 6.5, 0.47, -6.8, root);
  // rope cot
  const cot = group(root, 2.4, 0, -1.15);
  box(2.0, 0.07, 0.09, wood, 0, 0.44, -0.46, cot); box(2.0, 0.07, 0.09, wood, 0, 0.44, 0.46, cot); box(0.09, 0.07, 1.0, wood, -0.96, 0.44, 0, cot); box(0.09, 0.07, 1.0, wood, 0.96, 0.44, 0, cot);
  for (let k = 0; k < 11; k++) box(0.05, 0.018, 0.9, flat("#e0c48a", 0.95), -0.86 + k * 0.172, 0.45, 0, cot);
  for (const [x, z] of [[-0.94, -0.44], [0.94, -0.44], [-0.94, 0.44], [0.94, 0.44]]) cyl(0.05, 0.04, 0.48, wood, x, 0.24, z, cot);
  mesh(new RoundedBoxGeometry(0.44, 0.12, 0.64, 3, 0.055), flat("#c9503c", 0.95), -0.7, 0.53, 0, cot);   // soft cloth pillow
  for (const bz of [-0.2, 0.2]) box(0.446, 0.126, 0.045, flat("#e9b83a", 0.9), -0.7, 0.53, bz, cot);
  // tulsi chaura with its lamp
  box(0.62, 0.72, 0.62, red, -3.4, 0.36, -0.9, root); box(0.76, 0.12, 0.76, white, -3.4, 0.78, -0.9, root);
  for (let k = 0; k < 22; k++) mesh(new THREE.SphereGeometry(0.09, 7, 6), flat("#3f8a37"), -3.4 + (rnd(k, 1) - 0.5) * 0.46, 0.94 + rnd(k, 2) * 0.46, -0.9 + (rnd(k, 3) - 0.5) * 0.46, root);
  // hand pump
  const steel = flat("#5a7a8a", 0.5, { metalness: 0.5 });
  box(1.1, 0.12, 1.1, flat("#a8a296", 0.9), -5.6, 0.06, -2.4, root);
  cyl(0.1, 0.12, 1.05, steel, -5.6, 0.62, -2.4, root); cyl(0.14, 0.14, 0.22, steel, -5.6, 1.2, -2.4, root);
  box(0.9, 0.05, 0.06, steel, -5.2, 1.3, -2.4, root, { rz: 0.3 }); box(0.34, 0.07, 0.09, steel, -5.86, 0.98, -2.4, root);
  const pot = new THREE.LatheGeometry([[0, 0], [0.2, 0.02], [0.31, 0.22], [0.26, 0.42], [0.12, 0.5], [0.17, 0.57]].map(([a, b]) => new THREE.Vector2(a, b)), 18);
  mesh(pot, flat("#b5552f", 0.7), -6.4, 0, -2.2, root); mesh(pot, flat("#c4663a", 0.7), -3.9, 0.45, -3.25, root); mesh(pot, flat("#a84a28", 0.7), 4.0, 0.45, -3.2, root).scale.setScalar(0.8);
  bicycle(root, -3.0, 0.45, -2.75, 0.08);   // stands ON the veranda floor (top at 0.45)
  for (const z of [-4.4, -1.8]) cyl(0.05, 0.06, 1.7, wood, 6.4, 0.85, z, root);
  cyl(0.012, 0.012, 2.6, flat("#c8a86a"), 6.4, 1.65, -3.1, root, { rx: Math.PI / 2 });
  ["#2f6f73", "#c4312a", "#e3a91f"].forEach((col, k) => cloth(root, 6.4, 1.65, -3.9 + k * 0.8, Math.PI / 2, 0.62, 0.9, col, { seed: k + 5, amp: 0.16 }));
  bananas(root, [[-7.4, 0, -5.6, 1.1], [7.2, 0, -6.0, 1], [-10.5, 0, -2.6, 0.9], [10.4, 0, -1.2, 1]]);
  palms(root, [[-10, 0, -9, 11], [9.8, 0, -10.5, 10], [-3.5, 0, -13, 12], [4.5, 0, -14, 9.5], [-15, 0, 3, 10], [14, 0, 5, 11]]);
  tiledHouse(root, -16.5, 0, -9, 0.5, { w: 6, wall: "#8fd0bc", band: "#3a6a8a" }); tiledHouse(root, 16.5, 0, -8, -0.5, { w: 6.2, wall: "#f0a96a" });
  const huts = new Inst("hut"); [[-24, -18, 3.8], [-8, -21, 3.6], [10, -22, 4.0], [25, -16, 3.7]].forEach(([x, z, h], i) => huts.add(x, 0, z, h, (rnd(i, 4) - 0.5) * 0.5)); huts.build(root);
  scatterTrees(root, 150, (i, r) => [-62 + r(1) * 124, -25 - r(2) * 38], () => 0, ["mango", "peepal"], [6, 11], 6);
  paddy(root, (i, r) => { const x = -36 + r(1) * 72, z = -4 + r(2) * 30; return Math.abs(x) < 11.5 && z < 10 ? null : [x, z]; }, 2400, 31);
  for (const [x, z, s] of [[7.2, 1.6, 0.9], [6.6, 2.5, 0.8], [-7.3, 1.2, 1]]) sheaf(root, x, 0, z, s, x);
  hens(root, { n: 4, cx: -5.4, cz: 0.8, rx: 1.4, rz: 1.1, seed: 36 });
  flock(root, { n: 8, at: [0, 13, -34], r: [14, 10], speed: 0.24, size: 0.4, color: "#2a2630", seed: 18 });
  butterflies(root, { n: 4, at: [-3.4, 1.4, -0.9], r: 0.9 });
  motes(root, 60, { at: [0, 1.8, -1], box: [9, 3, 6] });
  fireflies(root, 80, { at: [-11, 1.1, -2], box: [5, 2, 14], seed: 73 }); fireflies(root, 80, { at: [11, 1.1, -2], box: [5, 2, 14], seed: 74 });
  smoke(root, 14, { at: [3.2, 4.3, -5.8], radius: 0.12, height: 4.5, size: 0.4, grow: 1.9, color: "#d4d0cc", opacity: 0.3, rate: 0.11, drift: 2, seed: 95 });
  const lights = bulbs(root, [[0, 2.25, -2.95, 3.2], [-2.9, 0.98, -0.62, 2.5]]);
  // front gate, left of the usual lens: two mud posts, low wall to the side wall, one hinged wooden leaf
  for (const x of [-5.5, -3.6]) { box(0.36, 1.25, 0.36, mud, x, 0.62, 3.4, root); box(0.46, 0.1, 0.46, flat("#8d3326"), x, 1.3, 3.4, root); }
  box(2.6, 0.75, 0.3, mud, -6.97, 0.37, 3.4, root); box(2.7, 0.08, 0.4, flat("#8d3326"), -6.97, 0.79, 3.4, root);
  box(11.9, 0.75, 0.3, mud, 2.52, 0.37, 3.4, root); box(12.0, 0.08, 0.4, flat("#8d3326"), 2.52, 0.79, 3.4, root);   // front wall: gate post to the right side wall
  const leaf = group(root, -5.32, 0, 3.4);
  for (const y of [0.32, 0.9]) box(1.54, 0.09, 0.06, wood, 0.77, y, 0, leaf);
  for (let k = 0; k < 8; k++) box(0.08, 0.92, 0.04, wood, 0.08 + k * 0.2, 0.6, 0, leaf);
  const gate = (k) => { leaf.rotation.y = 1.9 * k; };   // 1 open, 0 shut
  gate(1);
  let fog = 0;
  const veil = mist(root, 16, { at: [-4, 0.5, 7], box: [22, 0.6, 8], opacity: 0.22, color: "#dfe6f2" });
  control(root, () => { veil.visible = fog > 0.01; });
  return { root, preset: "day", shadowSize: 13, lights, gate, mist: (k) => { fog = k; }, reset() { lights(0); gate(1); fog = 0; }, anchors: { yard: [0, 0, 0], door: [0, 0.45, -3.2], step: [0.9, 0.45, -2.75], cot: [2.4, 0.46, -1.15], pump: [-5.6, 0, -2.4], tulsi: [-3.4, 0.84, -0.9], gate: [-4.55, 0, 3.4], outside: [-5.2, 0, 7.5], edge: [0, 0.45, -2.15] } };
}

// ------------------------------------------------------------------ wayside shed beside a village road, at night
export function wayside_shed() {
  const root = new THREE.Group();
  root.add(terrain({ w: 150, d: 150, sx: 140, sz: 140, paint: (x, z) => (z > 1.6 && z < 6.8 ? { dirt: 0.7, mud: 0.1, slopeRock: 0 } : Math.abs(x) < 7 && z > -6 && z <= 1.6 ? { dirt: 0.65, grass: 0.1, slopeRock: 0 } : { grass: 0.55, dry: 0.3, slopeRock: 0 }) }));
  farLand(root, 66);
  const wood = pbr("rough_wood", 1, "#8a5a34", 0.85, { boost: 1.25 }), mat = pbr("thatch_roof_angled", [6, 2], "#b08a4a", 1);
  for (const x of [-3.7, 3.7]) for (const z of [-0.2, -3.9]) cyl(0.09, 0.11, z > -1 ? 2.75 : 2.5, wood, x, z > -1 ? 1.37 : 1.25, z, root);
  box(8.4, 0.12, 4.9, pbr("thatch_roof_angled", [4, 2], "#c89a54", 1), 0, 2.76, -2.05, root, { rx: -0.07 });
  box(8.5, 0.14, 0.14, wood, 0, 2.78, 0.34, root);
  box(7.6, 1.9, 0.1, mat, 0, 0.95, -4.05, root);
  for (let k = 0; k < 20; k++) box(0.06, 1.95, 0.05, wood, -3.7 + k * 0.39, 0.98, -3.97, root);
  const bench = (x, z) => { box(1.9, 0.09, 0.44, wood, x, 0.43, z, root); for (const dx of [-0.82, 0.82]) box(0.09, 0.4, 0.36, wood, x + dx, 0.2, z, root); };
  bench(-1.9, -1.35); bench(1.9, -1.35);
  box(1.35, 0.09, 0.8, wood, 0, 0.74, -1.9, root); for (const [dx, dz] of [[-0.58, -0.32], [0.58, -0.32], [-0.58, 0.32], [0.58, 0.32]]) box(0.08, 0.72, 0.08, wood, dx, 0.36, -1.9 + dz, root);
  for (const [x, z] of [[-0.35, -1.7], [0.3, -2.05]]) cyl(0.055, 0.045, 0.13, flat("#cfe4ea", 0.1, { transparent: true, opacity: 0.6 }), x, 0.85, z, root);
  cyl(0.28, 0.24, 0.04, flat("#c9ced4", 0.3, { metalness: 0.7 }), 0.02, 0.81, -1.84, root);
  // clay stove and kettle
  box(0.75, 0.55, 0.65, pbr("clay_plaster", 1, "#a85a34", 0.95), 2.95, 0.27, -3.1, root);
  const ember = emissive("#ff7a1f", 2.4); box(0.3, 0.16, 0.04, ember, 2.95, 0.2, -2.76, root, { cast: false });
  mesh(new THREE.SphereGeometry(0.2, 16, 12), flat("#3a3d44", 0.35, { metalness: 0.7 }), 2.95, 0.72, -3.1, root).scale.set(1, 0.85, 1);
  smoke(root, 14, { at: [2.95, 0.9, -3.1], radius: 0.06, height: 1.5, size: 0.14, grow: 1.9, color: "#8c8680", opacity: 0.22, rate: 0.24, drift: 0.5, seed: 99 });
  // shelf with plain jars
  box(1.8, 0.07, 0.3, wood, -2.6, 1.35, -3.82, root);
  for (let k = 0; k < 5; k++) cyl(0.12, 0.12, 0.26 + rnd(k, 3) * 0.1, flat(["#c9a24a", "#8a5a34", "#cfe0e4", "#b5552f", "#d9c28a"][k], 0.35), -3.3 + k * 0.36, 1.53, -3.82, root);
  // hanging bulb that sways
  const hang = group(root, 0, 2.7, -1.5);
  cyl(0.008, 0.008, 0.42, flat("#222"), 0, -0.21, 0, hang);
  const bulbMat = emissive("#ffd27a", 3); mesh(new THREE.SphereGeometry(0.08, 12, 9), bulbMat, 0, -0.46, 0, hang, { cast: false });
  glow(hang, 0, -0.46, 0, 1.1, "#ffbe60", 0.85);
  const pl = new THREE.PointLight("#ffb45a", 13, 12, 1.7); pl.position.set(0, -0.55, 0.1); hang.add(pl);
  swing(root, hang, 0.045, 1.35, 2);
  const stoveLight = new THREE.PointLight("#ff7a2a", 3, 5, 1.8); stoveLight.position.set(2.95, 0.5, -2.5); root.add(stoveLight);
  bicycle(root, -5.0, 0, -0.6, 0.5); motorbike(root, 5.2, 0, 0.1, -2.7, "#22252c");
  powerLine(root, 7.8, -33, 33, 13);
  palms(root, [[-8, 0, -7, 11], [7.5, 0, -8.5, 10], [-13, 0, -2, 9], [13, 0, -4, 12], [1, 0, -14, 11]]);
  scatterTrees(root, 170, (i, r) => [-62 + r(1) * 124, -11 - r(2) * 52], () => 0, ["mango", "peepal"], [6, 11], 8);
  scatterTrees(root, 70, (i, r) => [-62 + r(1) * 124, 20 + r(2) * 44], () => 0, ["mango", "peepal"], [6, 10], 19);
  paddy(root, (i, r) => { const x = -34 + r(1) * 68, z = 9 + r(2) * 12; return [x, z]; }, 1200, 41);
  shrubs(root, 200, (i, r) => { const x = -30 + r(1) * 60, z = -5 - r(2) * 6; return [x, z]; }, () => 0, 47, "grass", [0.3, 0.7]);
  fireflies(root, 160, { at: [0, 1.2, -9], box: [30, 2.2, 8], seed: 75 }); fireflies(root, 60, { at: [-9, 1.0, 0], box: [4, 2, 8], seed: 76 });
  motes(root, 40, { at: [0, 1.9, -1.6], box: [4, 1.6, 2.5] });
  return { root, preset: "night", shadowSize: 12, bulbMat, anchors: { benchL: [-1.9, 0.48, -1.3], benchR: [1.9, 0.48, -1.3], table: [0, 0.8, -1.9], stove: [2.95, 0.9, -3.1], road: [0, 0, 3.6] } };
}

// ------------------------------------------------------------------ district hospital: a ward (origin) and its entrance (x = 40)
function hospitalBed(parent, x, z, { sheet = "#8fc9b4" } = {}) {
  const g = group(parent, x, 0, z), frame = flat("#e6ebee", 0.35, { metalness: 0.4 });
  for (const dx of [-1.05, 1.05]) for (const dz of [-0.45, 0.45]) cyl(0.035, 0.035, 0.55, frame, dx, 0.28, dz, g);
  box(2.2, 0.08, 0.98, frame, 0, 0.46, 0, g);
  box(2.1, 0.14, 0.92, flat("#f4f2ea", 0.9), 0, 0.56, 0, g);
  box(1.25, 0.035, 0.95, flat(sheet, 0.9), 0.43, 0.645, 0, g);
  for (const [dx, h] of [[-1.1, 0.85], [1.1, 0.4]]) { for (const dz of [-0.45, 0.45]) cyl(0.03, 0.03, h, frame, dx, 0.5 + h / 2, dz, g); cyl(0.028, 0.028, 0.9, frame, dx, 0.5 + h, 0, g, { rx: Math.PI / 2 }); }
  box(0.4, 0.17, 0.7, flat("#ffffff", 0.95), -0.8, 0.71, 0, g, { rz: 0.12 });
  return g;
}
function saline(parent, x, z, to) {
  const g = group(parent, x, 0, z), steel = flat("#c9ced4", 0.3, { metalness: 0.7 });
  cyl(0.02, 0.02, 1.9, steel, 0, 0.95, 0, g); cyl(0.26, 0.28, 0.05, steel, 0, 0.03, 0, g); box(0.36, 0.025, 0.025, steel, 0.1, 1.9, 0, g);
  const bag = mesh(new THREE.CapsuleGeometry(0.09, 0.17, 6, 14), flat("#d6eef6", 0.08, { transparent: true, opacity: 0.7 }), 0.25, 1.68, 0, g); bag.scale.set(1, 1, 0.5);
  const drop = mesh(new THREE.SphereGeometry(0.014, 8, 6), flat("#8fd4ff", 0.1), 0.25, 1.47, 0, g, { cast: false });
  cyl(0.026, 0.026, 0.1, flat("#e8f4f8", 0.1, { transparent: true, opacity: 0.55 }), 0.25, 1.44, 0, g);
  if (to) tube(parent, [V(x + 0.25, 1.39, z), V(x + 0.35, 0.85, z + 0.2), V(...to)], 0.008, flat("#e8f4f8", 0.2));
  ticker(g, (t) => { const k = (t * 0.9) % 1; drop.position.y = 1.485 - k * 0.07; drop.visible = k < 0.8; });
  return g;
}
export function district_ward() {
  const root = new THREE.Group();
  const tiles = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const q = c.getContext("2d"); q.fillStyle = "#cfc9ba"; q.fillRect(0, 0, 128, 128); q.fillStyle = "#b8b2a2"; q.fillRect(0, 0, 64, 64); q.fillRect(64, 64, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(9, 7); return t; })();
  box(16, 0.2, 11, new THREE.MeshStandardMaterial({ map: tiles, roughness: 0.45 }), 0, -0.1, 0.5, root);
  const wall = flat("#bcd8cc", 0.92), dado = flat("#5f9a8c", 0.7), frame = flat("#e8e2d2", 0.7);
  box(16, 5, 0.3, wall, 0, 2.5, -3.7, root); box(16, 1.15, 0.05, dado, 0, 0.6, -3.52, root);
  box(0.3, 5, 11, wall, -7.9, 2.5, 0.5, root); box(0.3, 5, 11, wall, 7.9, 2.5, 0.5, root);
  const panes = [];
  for (const x of [-3.9, 3.9]) {
    const sky = new THREE.MeshBasicMaterial({ color: "#a8d4f2" }); panes.push(sky);
    box(1.7, 1.5, 0.05, sky, x, 2.45, -3.53, root, { cast: false });
    for (const dx of [-0.86, 0, 0.86]) box(0.07, 1.56, 0.09, frame, x + dx, 2.45, -3.5, root);
    for (const dy of [-0.76, 0, 0.76]) box(1.8, 0.07, 0.09, frame, x, 2.45 + dy, -3.5, root);
    box(1.9, 0.09, 0.18, frame, x, 1.65, -3.46, root);
  }
  const tubeMat = emissive("#eaf6ff", 2.2);
  for (const x of [-2.2, 2.2]) { box(1.6, 0.07, 0.14, tubeMat, x, 3.62, -3.46, root, { cast: false }); }
  hospitalBed(root, 0, -1.35); hospitalBed(root, -4.7, -2.2, { sheet: "#9ec0e0" }); hospitalBed(root, 4.7, -2.2);
  saline(root, -1.35, -2.0, [-0.2, 0.9, -1.2]); saline(root, 3.2, -2.9);
  // bedside locker with a steel tumbler
  box(0.55, 0.75, 0.5, flat("#d9d4c6", 0.7), 1.55, 0.37, -2.3, root); cyl(0.06, 0.05, 0.13, flat("#c9ced4", 0.3, { metalness: 0.7 }), 1.42, 0.82, -2.25, root);
  // monitor with a moving trace
  const mon = group(root, 1.75, 0.76, -2.35);
  box(0.62, 0.46, 0.16, flat("#2a2f38", 0.5), 0, 0.24, 0, mon);
  let trace = 0;
  const screen = painted(mon, 0.54, 0.37, 0, 0.24, 0.085, (q, w, h, t = 0) => {
    q.fillStyle = "#07140f"; q.fillRect(0, 0, w, h); q.strokeStyle = "#4dff9a"; q.lineWidth = 5; q.beginPath();
    for (let x = 0; x <= w; x += 4) { const u = ((x / w) * 2.2 + t * 0.9) % 1, y = h * 0.6 - (u > 0.4 && u < 0.46 ? h * 0.34 : u >= 0.46 && u < 0.52 ? -h * 0.14 : Math.sin(u * 12) * h * 0.015); x ? q.lineTo(x, y) : q.moveTo(x, y); }
    q.stroke();
  }, { basic: true });
  ticker(mon, (t) => { const f = Math.floor(t * 24); if (f !== trace) { trace = f; screen.userData.redraw(f / 24); } });
  // wall clock; set.clock(hours) moves the hands
  const clock = group(root, -1.9, 2.85, -3.5);
  cyl(0.42, 0.42, 0.07, flat("#2a2f38", 0.5), 0, 0, 0, clock, { rx: Math.PI / 2, seg: 32 });
  mesh(new THREE.CircleGeometry(0.37, 32), flat("#fbf8ee", 0.6), 0, 0, 0.04, clock, { cast: false });
  for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; box(0.025, 0.06, 0.01, flat("#2a2f38"), Math.sin(a) * 0.31, Math.cos(a) * 0.31, 0.047, clock, { rz: -a }); }
  const hand = (w, len, z) => { const p = group(clock, 0, 0, z); box(w, len, 0.012, flat("#17151a"), 0, len / 2 - 0.03, 0, p); return p; };
  const hh = hand(0.035, 0.2, 0.055), mm = hand(0.022, 0.3, 0.066);
  const setClock = (h) => { hh.rotation.z = -((h % 12) / 12) * Math.PI * 2; mm.rotation.z = -(h % 1) * Math.PI * 2; };
  setClock(9);
  // curtain on a rail
  cyl(0.02, 0.02, 3.2, flat("#c9ced4", 0.3, { metalness: 0.7 }), -6.2, 2.5, -1.7, root, { rz: Math.PI / 2 });
  for (let k = 0; k < 7; k++) cloth(root, -6.75 + k * 0.2, 2.48, -1.72 - (k % 2) * 0.05, 0, 0.24, 1.9, k % 2 ? "#5f9a8c" : "#6aa898", { seed: k, amp: 0.03 });
  motes(root, 30, { at: [0, 2.2, -1], box: [7, 2, 3] });

  // entrance outside, at x = 40
  const E = group(root, 40, 0, 0);
  E.add(terrain({ w: 60, d: 60, sx: 40, sz: 40, paint: (x, z) => (z > -4 && z < 7 && Math.abs(x) < 16 ? { dirt: 0.35, slopeRock: 0 } : { grass: 0.6, dry: 0.2, slopeRock: 0 }) }));
  const stucco = flat("#ead9a6", 0.9), band = flat("#a8453a");
  box(17, 5.4, 3, stucco, 0, 2.7, -6.6, E); box(17.2, 0.3, 3.2, band, 0, 5.5, -6.6, E); box(17.1, 0.5, 3.1, band, 0, 0.25, -6.6, E);
  for (const x of [-6.6, -4.4, 4.4, 6.6]) for (const y of [1.7, 3.9]) { box(1.25, 1.15, 0.08, flat("#274462", 0.2, { metalness: 0.4 }), x, y, -5.08, E); box(1.45, 0.1, 0.16, flat("#f6f0e0"), x, y - 0.65, -5.05, E); }
  box(2.6, 2.6, 0.1, flat("#23313f", 0.3), 0, 1.3, -5.08, E); box(0.08, 2.6, 0.14, flat("#c9ced4"), 0, 1.3, -5.04, E);
  box(5.4, 0.28, 2.6, stucco, 0, 3.05, -4.0, E); for (const x of [-2.45, 2.45]) cyl(0.14, 0.16, 2.95, stucco, x, 1.47, -2.9, E);
  painted(E, 4.2, 0.72, 0, 3.62, -2.68, (q, w, h) => { q.fillStyle = "#1f5f52"; q.fillRect(0, 0, w, h); q.fillStyle = "#fff8e4"; q.font = `800 ${h * 0.6}px ${FONT}`; q.textAlign = "center"; q.textBaseline = "middle"; q.fillText("ଡାକ୍ତରଖାନା", w / 2, h * 0.54); }, { px: 512 });
  const entryLights = bulbs(E, [[-1.4, 2.8, -3.2, 9], [1.4, 2.8, -3.2, 9]]);
  entryLights(1);
  palms(E, [[-12, 0, -4, 10], [12, 0, -5, 11], [-15, 0, 6, 9]]);
  bicycle(E, -6.5, 0, -3.8, 0.1); motorbike(E, 6.8, 0, -3.9, -0.15);
  scatterTrees(E, 90, (i, r) => [-30 + r(1) * 60, -10 - r(2) * 22], () => 0, ["mango", "peepal"], [6, 11], 13);

  return {
    root, preset: "interior", fillI: 1.45, shadowSize: 11,
    clock: setClock,
    windows: (color) => panes.forEach((p) => p.color.set(color)),
    reset() { setClock(9); panes.forEach((p) => p.color.set("#a8d4f2")); },
    anchors: { bed: [-0.15, 0.66, -1.35], bedside: [1.25, 0, -0.7], door: [-4.5, 0, 0], clock: [-1.9, 2.85, -3.5], entrance: [40, 0, -1], entryDoor: [40, 0, -4.4] },
  };
}

// ------------------------------------------------------------------ forest edge track: a covered pickup and plain drums, nothing else
export function forest_track() {
  const root = new THREE.Group();
  root.add(terrain({ w: 150, d: 150, sx: 150, sz: 150, paint: (x, z) => { const az = Math.abs(z); return az < 2.3 ? { dirt: 0.7, mud: 0.12, slopeRock: 0 } : { grass: 0.45, dry: 0.35, dirt: 0.2, slopeRock: 0 }; } }));
  farLand(root, 66);
  const kinds = ["mango", "peepal", "island"];
  scatterTrees(root, 520, (i, r) => { const x = -64 + r(1) * 128, z = -6.5 - r(2) * 50; return Math.hypot(x + 5, z + 6) < 3.5 ? null : [x, z]; }, () => 0, kinds, [6, 12], 23);
  scatterTrees(root, 180, (i, r) => { const x = -60 + r(1) * 120, z = 10 + r(2) * 40; return [x, z]; }, () => 0, kinds, [6, 11], 29);
  for (const side of [-1, 1]) scatterTrees(root, 14, (i, r) => [side * (11 + r(1) * 12), 3.5 + r(2) * 5], () => 0, kinds, [6, 10], 33 + side);
  shrubs(root, 460, (i, r) => { const x = -34 + r(1) * 68, z = r(2) < 0.78 ? -2.7 - r(3) * 6 : 3.0 + r(3) * 3; return z > 0 && Math.abs(x) < 7 ? null : [x, z]; }, () => 0, 53, "grass", [0.35, 1.0]);
  const truck = pickup(root, 0, 0, -0.6);
  const decor = [plasticDrum(root, -5.4, 0, -3.5), plasticDrum(root, -4.6, 0, -3.9, 0.95), plasticDrum(root, -5.0, 0, -4.4, 1.05, "#2a5a8a"),
    cloth(root, -5.0, 1.45, -3.1, 0, 2.2, 0.75, "#3a5a48", { seed: 4, amp: 0.06 })];     // a shot may hide these (decor.forEach(o => o.visible = false)); reset() shows them again
  fireflies(root, 200, { at: [0, 1.2, -6], box: [34, 2.4, 6], seed: 77 });
  mist(root, 22, { at: [0, 0.45, -4], box: [48, 0.5, 14], opacity: 0.18, color: "#a8b8d8" });
  flock(root, { n: 7, at: [-10, 13, -26], r: [12, 9], speed: 0.3, size: 0.45, color: "#1c1a22", seed: 28 });
  motes(root, 60, { at: [0, 1.8, 0], box: [14, 3, 6] });
  return { root, preset: "dusk", shadowSize: 18, truck, decor, reset() { truck.position.set(0, 0, -0.6); truck.rotation.y = 0; truck.visible = true; truck.userData.heads(1); decor.forEach((o) => (o.visible = true)); }, anchors: { truck: [0, 0, -0.6], drums: [-5, 0, -3.8], track: [0, 0, 0.9] } };
}

// ------------------------------------------------------------------ inquiry room: files, a long table, a fan, a calendar
function fileBundle(parent, x, y, z, seed = 1, s = 1) {
  const g = group(parent, x, y, z, (rnd(seed, 2) - 0.5) * 0.25);
  const n = 3 + Math.floor(rnd(seed, 1) * 3);
  for (let k = 0; k < n; k++) box((0.5 - rnd(seed, k + 3) * 0.05) * s, 0.045 * s, 0.34 * s, flat(["#e9ddb8", "#d9c89a", "#cfd8c0", "#e4cfa8"][(seed + k) % 4], 0.95), (rnd(seed, k + 9) - 0.5) * 0.04, (0.023 + k * 0.047) * s, 0, g);
  const top = n * 0.047 * s;
  box(0.045 * s, 0.012, 0.36 * s, flat("#b3262e", 0.8), 0, top + 0.004, 0, g); box(0.045 * s, top, 0.012, flat("#b3262e", 0.8), 0, top / 2, 0.172 * s, g);
  return g;
}
export function inquiry_room() {
  const root = new THREE.Group();
  const floor = pbr("rough_wood", [5, 5], "#8a5a36", 0.6, { boost: 1.35 }), wall = flat("#d9ccaa", 0.92), wood = pbr("rough_wood", [2, 1], "#6a3c20", 0.55, { boost: 1.3 });
  box(16, 0.2, 11, floor, 0, -0.1, 0.5, root);
  box(16, 5, 0.3, wall, 0, 2.5, -3.7, root); box(16, 1.2, 0.06, wood, 0, 0.6, -3.52, root);
  box(0.3, 5, 11, wall, -7.9, 2.5, 0.5, root); box(0.3, 5, 11, wall, 7.9, 2.5, 0.5, root);
  // shelves of old tied files
  let seed = 1;
  for (let row = 0; row < 4; row++) { const y = 0.75 + row * 0.62; box(4.4, 0.07, 0.5, wood, -4.2, y, -3.27, root); for (let k = 0; k < 7; k++) fileBundle(root, -6.0 + k * 0.6, y + 0.035, -3.27, seed++); }
  for (const x of [-6.45, -1.95]) box(0.09, 2.5, 0.5, wood, x, 1.9, -3.27, root);
  // window
  box(1.9, 1.7, 0.05, new THREE.MeshBasicMaterial({ color: "#bfe0f4" }), 3.9, 2.4, -3.53, root, { cast: false });
  for (const dx of [-0.96, -0.32, 0.32, 0.96]) box(0.07, 1.76, 0.1, wood, 3.9 + dx, 2.4, -3.49, root);
  for (const dy of [-0.86, 0, 0.86]) box(2.0, 0.07, 0.1, wood, 3.9, 2.4 + dy, -3.49, root);
  // long table and chair
  box(3.8, 0.1, 1.25, wood, 0, 0.92, -1.7, root); box(3.7, 0.7, 0.08, wood, 0, 0.55, -1.14, root);
  for (const x of [-1.75, 1.75]) box(0.12, 0.9, 1.1, wood, x, 0.45, -1.7, root);
  box(0.8, 1.5, 0.12, wood, 0, 1.15, -2.95, root); box(0.8, 0.1, 0.6, wood, 0, 0.55, -2.7, root);
  const deskFiles = [fileBundle(root, -1.3, 0.975, -1.7, 31), fileBundle(root, 1.15, 0.975, -1.85, 32), fileBundle(root, 1.5, 0.975, -1.45, 33, 0.85)];
  cyl(0.1, 0.12, 0.16, flat("#1c2a52", 0.3), -0.65, 1.05, -1.5, root);
  box(0.5, 0.012, 0.36, flat("#fbf8ee", 0.95), 0.1, 0.985, -1.45, root, { ry: 0.12 });
  // ceiling fan
  const fan = group(root, 0, 3.55, -1.6);
  cyl(0.02, 0.02, 0.5, flat("#4a3a2a"), 0, 0.27, 0, fan); cyl(0.16, 0.16, 0.09, flat("#e8e2d2", 0.5), 0, 0, 0, fan);
  const blades3 = group(fan);
  for (let k = 0; k < 3; k++) { const a = group(blades3); a.rotation.y = (k / 3) * Math.PI * 2; box(0.85, 0.015, 0.17, flat("#e8e2d2", 0.5), 0.56, -0.01, 0, a); }
  ticker(fan, (t) => { blades3.rotation.y = t * 6.5; });
  // calendar leaf; set.date(number, "month") redraws it
  const cal = painted(root, 1.0, 1.15, 1.9, 2.55, -3.5, (q, w, h, day = 9, month = "ଡିସେମ୍ବର") => {
    q.fillStyle = "#fbf8ee"; q.fillRect(0, 0, w, h); q.fillStyle = "#c4312a"; q.fillRect(0, 0, w, h * 0.26);
    q.textAlign = "center"; q.textBaseline = "middle";
    q.fillStyle = "#fff4e0"; q.font = `800 ${h * 0.13}px ${FONT}`; q.fillText(String(month), w / 2, h * 0.14);
    q.fillStyle = "#23191a"; q.font = `800 ${h * 0.46}px ${FONT}`; q.fillText(String(day).replace(/\d/g, (d) => "୦୧୨୩୪୫୬୭୮୯"[+d]), w / 2, h * 0.63);
  });
  motes(root, 40, { at: [1.5, 2.2, -1.5], box: [6, 2.4, 3] });
  return {
    root, preset: "interior", fillI: 1.4, shadowSize: 10, deskFiles,
    date: (day, month) => cal.userData.redraw(day, month),
    reset() { cal.userData.redraw(); },
    anchors: { table: [0, 0.97, -1.7], chair: [0, 0.6, -2.7], shelf: [-4.2, 1.4, -3.2], calendar: [1.9, 2.55, -3.5] },
  };
}
