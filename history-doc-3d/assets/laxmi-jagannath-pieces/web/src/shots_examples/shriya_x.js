// Helpers for the Shriya / poem-brothers shots (no default export: this is not a story file).
import { prop as drawProp, CX, GY } from "../cast/draw.js";
import * as THREE from "three";
import { LOOKS } from "../cast/looks.js";
import { mesh, box, cyl, flat, pbr, glow, rnd, clamp, lerp, smooth, Inst, house, mixPreset, PRESETS } from "../world/kit.js";
import { scatterTrees, shrubs } from "../sets/common.js";
import { hay } from "../sets/road.js";
import { cloth } from "../world/alive.js";

export { mesh, box, cyl, flat, pbr, glow, rnd, clamp, lerp, smooth, house, mixPreset, PRESETS };

// ------------------------------------------------------------------ looks (variants of approved cast looks)
export const LK = {
  oldWoman: { ...LOOKS.lakshmi_oldwoman, trim: "#E9B73A", borderW: 11 },                 // plain white saree with a thin gold edge
  shriyaGold: { ...LOOKS.shriya, bangle: "#F4C02C" },                                    // the boon: a gold bangle closes on the wrist
  baby: { ...LOOKS.shandilya_son, hair: "curly", tilak: null, skin: "#B88358", top: "bare", lowerC: "#F6F0DE", trim: "#F4C02C", cheeks: true, height: 0.55, eyeR: 0.19 },
  child: { ...LOOKS.jagannath_boy, skin: "#B87A52", hairC: "#1E1512", hair: "short", tilak: false, beads: 0, sash: null, lowerC: "#2E7FC1", trim: "#FFD23B", earring: null, cheeks: true, height: 1.0 },
  vidura: { ...LOOKS.cook_old, hat: null, tilak: null, shawl: "#F4EEDC", lowerC: "#EDE3CB", trim: "#9A7A4A", skin: "#9A6440" },        // the humble host: a plain old man
  envoyJ: { ...LOOKS.jagannath_silk, top: "bare", sleeve: "none", garland: null, necklace: false, cape: "#7A4A7E", lowerC: "#E8D8B0", sash: "#7A4A7E", shawl: null },
};
// sandals on Balabhadra's feet: juti slip-ons read as sandals
export const BAL_SANDAL = { ...LOOKS.balabhadra_prince, feet: "juti", footC: "#8A5B2E" };

// ------------------------------------------------------------------ a woven reed mat lying on the ground (top at y + 0.022)
let matMat = null;
export function reedMat(c, x, y, z, { w = 1.0, d = 0.78, ry = 0, color = "#d8b26a", border = "#a8342a" } = {}) {
  if (!matMat || matMat.userData.k !== color + border) {
    const cv = document.createElement("canvas"); cv.width = 256; cv.height = 192; const g = cv.getContext("2d");
    g.fillStyle = color; g.fillRect(0, 0, 256, 192);
    for (let i = 0; i < 48; i++) { g.fillStyle = i % 2 ? "rgba(255,240,200,0.28)" : "rgba(120,80,30,0.2)"; g.fillRect(0, i * 4, 256, 2); }
    for (let i = 0; i < 64; i++) { g.fillStyle = i % 2 ? "rgba(120,80,30,0.14)" : "rgba(255,240,200,0.12)"; g.fillRect(i * 4, 0, 2, 192); }
    g.strokeStyle = border; g.lineWidth = 14; g.strokeRect(7, 7, 242, 178);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    matMat = new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 }); matMat.userData.k = color + border;
  }
  const m = box(w, 0.022, d, matMat, x, y + 0.011, z, c.root, { cast: false }); m.rotation.y = ry; return m;
}

// ------------------------------------------------------------------ speech segments of a line (seconds of film time), read from the lip track
// returns [[start, end], ...] split at silences of at least `gap` seconds
export function speechSegs(c, id, t0, t1, gap = 0.18) {
  const out = []; let cur = null, lastVoice = -9;
  for (let t = t0; t <= t1; t += 1 / 24) {
    const l = c.lip(id, t);
    if (l) { if (!cur) cur = [t, t]; cur[1] = t; lastVoice = t; }
    else if (cur && t - lastVoice > gap) { out.push(cur); cur = null; }
  }
  if (cur) out.push(cur);
  return out;
}

// a short golden flash at a world point: opacity 0..1 by the caller
export function flash(c, x, y, z, s = 1) {
  const g = glow(c.root, x, y, z, s, "#ffd36a", 0); g.visible = false; return g;
}

// ------------------------------------------------------------------ people sitting on the ground (hips on the floor, soft shadow lifted to it)
export function sitG(a, x, z, floor = 0.1, ry = null) {
  a.at(x, floor - a.look.legL * 0.62 * a.unit + 0.02, z);
  if (a.shadow) a.shadow.position.y = floor - a.group.position.y + 0.012;
  return a;
}
// kneeling: knees on the floor, shadow stays at the floor
export function kneelG(a, x, z, floor = 0.1) { a.at(x, floor, z); if (a.shadow) a.shadow.position.y = 0.012; return a; }

// ------------------------------------------------------------------ road_march dressing
// a forest on both sides of the road around z = zc (real trees near the road, impostors beyond, undergrowth between)
export function forest(c, zc, { len = 90, seed = 7, gap = 6.2 } = {}) {
  const h = c.set.height, mango = new Inst("mango"), peepal = new Inst("peepal");
  for (let i = 0; i < 30; i++) {
    const side = i % 2 ? 1 : -1, x = side * (gap + 0.4 + rnd(i, seed + 1) * 7.5), z = zc - len / 2 + rnd(i, seed + 2) * len;
    (i % 4 === 3 ? peepal : mango).add(x, h(x, z) - 0.1, z, 8 + rnd(i, seed + 3) * 5, rnd(i, seed + 4) * 6.28);
  }
  mango.build(c.root); peepal.build(c.root);
  scatterTrees(c.root, 340, (i, r) => { const side = r(0) < 0.5 ? -1 : 1; return [side * (12 + r(1) * 34), zc - len / 2 - 25 + r(2) * (len + 50)]; }, h, ["mango", "peepal"], [8, 14], seed + 10);
  shrubs(c.root, 260, (i, r) => { const side = r(0) < 0.5 ? -1 : 1; return [side * (gap - 0.7 + r(1) * 5.5), zc - len / 2 + r(2) * len]; }, h, seed + 20, "shrub", [0.5, 1.2]);
}

// a spotted deer (procedural). local +x is its heading. pose(phase, air): phase 0..2pi runs the bound, air 0..1 the lift
export function deer(c) {
  const g = new THREE.Group(); c.add(g);
  const tan = flat("#b8743a", 0.85), pale = flat("#f4ecdc", 0.8), dark = flat("#3a2418", 0.8), horn = flat("#d8c9a6", 0.7);
  const body = new THREE.Group(); g.add(body);
  mesh(new THREE.CapsuleGeometry(0.19, 0.62, 6, 14), tan, 0, 0.86, 0, body, { rz: Math.PI / 2 });
  mesh(new THREE.SphereGeometry(0.2, 12, 10), tan, -0.4, 0.88, 0, body).scale.set(1, 1, 0.95);
  mesh(new THREE.SphereGeometry(0.17, 12, 10), pale, -0.18, 0.76, 0, body).scale.set(1.9, 0.5, 0.95);   // pale belly
  for (let i = 0; i < 22; i++) mesh(new THREE.SphereGeometry(0.022, 5, 4), pale, -0.45 + rnd(i, 1) * 0.9, 0.9 + rnd(i, 2) * 0.17, (rnd(i, 3) > 0.5 ? 1 : -1) * (0.15 + rnd(i, 4) * 0.04), body, { cast: false });
  const neck = new THREE.Group(); neck.position.set(0.4, 0.95, 0); body.add(neck);
  mesh(new THREE.CylinderGeometry(0.07, 0.12, 0.5, 10), tan, 0.1, 0.18, 0, neck, { rz: -0.55 });
  const head = new THREE.Group(); head.position.set(0.3, 0.42, 0); neck.add(head);
  mesh(new THREE.SphereGeometry(0.1, 12, 10), tan, 0, 0, 0, head).scale.set(1.25, 1, 0.9);
  mesh(new THREE.ConeGeometry(0.055, 0.18, 8), tan, 0.15, -0.03, 0, head, { rz: -Math.PI / 2 - 0.2 });
  mesh(new THREE.SphereGeometry(0.02, 6, 5), dark, 0.25, -0.04, 0, head);
  for (const s of [-1, 1]) {
    mesh(new THREE.SphereGeometry(0.075, 8, 6), tan, -0.04, 0.09, s * 0.08, head).scale.set(0.5, 1.4, 0.4);
    cyl(0.012, 0.016, 0.4, horn, -0.04, 0.3, s * 0.05, head, { rz: s * 0.1 - 0.1 });
    cyl(0.01, 0.012, 0.2, horn, 0.04, 0.38, s * 0.08, head, { rz: -0.6 });
  }
  const tail = mesh(new THREE.SphereGeometry(0.06, 8, 6), pale, -0.62, 0.95, 0, body); tail.scale.set(0.7, 1.3, 0.6);
  const legs = [];
  for (const [lx, lz, front] of [[0.3, 0.12, 1], [0.3, -0.12, 1], [-0.34, 0.12, 0], [-0.34, -0.12, 0]]) {
    const hip = new THREE.Group(); hip.position.set(lx, 0.82, lz); body.add(hip);
    cyl(0.04, 0.03, 0.42, tan, 0, -0.2, 0, hip);
    const knee = new THREE.Group(); knee.position.set(0, -0.4, 0); hip.add(knee);
    cyl(0.028, 0.02, 0.4, tan, 0, -0.2, 0, knee); cyl(0.024, 0.024, 0.05, dark, 0, -0.42, 0, knee);
    legs.push({ hip, knee, front });
  }
  g.userData.pose = (phase, air = 1) => {
    const s = Math.sin(phase), s2 = Math.sin(phase + 0.5);
    body.position.y = Math.max(0, Math.sin(phase + 0.9)) * 0.38 * air; body.rotation.z = 0.2 * Math.cos(phase + 0.9) * air;
    legs.forEach((l) => { const a = (l.front ? -s : s2) * 0.85 * air; l.hip.rotation.z = a; l.knee.rotation.z = Math.max(0, -a) * 0.9 + 0.1; });
    neck.rotation.z = -0.15 + 0.12 * Math.cos(phase + 0.9) * air;
  };
  g.userData.pose(0, 0);
  return g;
}

// Balabhadra's plough banner: a pole with a waving green flag, a yellow plough drawn on it
let ploughMat = null;
export function ploughBanner(c, h = 3.0) {
  const g = new THREE.Group(); c.add(g);
  cyl(0.025, 0.03, h, flat("#6a3a1a", 0.8), 0, h / 2, 0, g);
  mesh(new THREE.SphereGeometry(0.05, 8, 6), flat("#e8b23a", 0.4), 0, h + 0.03, 0, g);
  if (!ploughMat) {
    const cv = document.createElement("canvas"); cv.width = 256; cv.height = 160; const q = cv.getContext("2d");
    q.fillStyle = "#1f8a4a"; q.fillRect(0, 0, 256, 160); q.strokeStyle = "#ffd23b"; q.lineWidth = 7; q.lineCap = "round"; q.lineJoin = "round";
    q.beginPath(); q.moveTo(40, 40); q.lineTo(60, 112); q.lineTo(168, 112); q.lineTo(206, 70); q.stroke();          // the beam and the share
    q.beginPath(); q.moveTo(60, 112); q.lineTo(36, 132); q.stroke(); q.beginPath(); q.moveTo(70, 40); q.lineTo(120, 40); q.stroke();
    q.fillStyle = "#ffd23b"; q.beginPath(); q.moveTo(168, 112); q.lineTo(206, 124); q.lineTo(196, 100); q.fill();
    q.lineWidth = 5; q.strokeStyle = "#fff4cf"; q.strokeRect(5, 5, 246, 150);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
    ploughMat = new THREE.MeshStandardMaterial({ map: tx, side: THREE.DoubleSide, roughness: 0.85 });
  }
  const geo = new THREE.PlaneGeometry(1.15, 0.72, 16, 6); geo.translate(0.575, 0, 0);
  const flag = new THREE.Mesh(geo, ploughMat); flag.position.set(0.03, h - 0.4, 0); flag.castShadow = true; g.add(flag);
  const p0 = geo.attributes.position.array.slice();
  g.userData.wave = (t, amp = 1) => {
    const a = flag.geometry.attributes.position;
    for (let i = 0; i < a.count; i++) { const x = p0[i * 3], y = p0[i * 3 + 1]; a.setZ(i, Math.sin(t * 6 + x * 5 + y * 2) * 0.08 * x * amp + Math.sin(t * 9.3 + x * 3) * 0.02 * x); }
    a.needsUpdate = true;
  };
  return g;
}

// a horse that can rear: pitched about its hind hooves; the rider is seated from the horse's own matrix
export function riderHorse(c, rider, coat, { h = 2.3, Lh = 1.5, back = 0.64 } = {}) {
  const g = horseModel(coat, h); c.add(g); g.rotation.order = "YXZ";
  const sc = g.userData.scale, R = c.camera;
  const api = {
    group: g,
    // N = ground point under the neck origin, (dx, dz) heading, pitch = rear angle (radians, front up)
    place(x, y, z, dx, dz, t, gait = "idle", pitch = 0) {
      const d = Math.hypot(dx, dz) || 1, ux = dx / d, uz = dz / d, Ls = Lh * sc;
      const hx = x - ux * Ls, hz = z - uz * Ls;
      g.position.set(hx + ux * Ls * Math.cos(pitch), y + Ls * Math.sin(pitch), hz + uz * Ls * Math.cos(pitch));
      g.rotation.set(-pitch, Math.atan2(dx, dz), 0);
      g.userData.play(gait === "idle" ? /idle/i : gait === "walk" ? /walk/i : /trot/i, t + x * 0.21, 1.1);
      return api;
    },
    ride(pose, face, t, flip, lean = 0) {
      g.updateMatrixWorld(true);
      const p = g.localToWorld(new THREE.Vector3(0, h * back, -0.7 * sc));
      const dx = R.position.x - p.x, dz = R.position.z - p.z, d = Math.hypot(dx, dz) || 1;
      rider.at(p.x + (dx / d) * 0.34, p.y - rider.look.legL * rider.unit + 0.06, p.z + (dz / d) * 0.34);
      if (rider.shadow) rider.shadow.visible = false;
      rider.set({ pose: { ...P_REINS, ...pose, legs: "ride", lean: (pose.lean ?? 0) + lean }, face, flip, t });
    },
  };
  return api;
}
const P_REINS = { legs: "ride", armN: [186, -108, "fist", 1], armF: [150, -96, "fist", 1] };
import { horse as horseModel } from "../sets/common.js";

// a pair of leather sandals lying on the ground (top of the sole at y + 0.02)
export function sandals(c, x, y, z, ry = 0, s = 1) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; c.add(g);
  const sole = flat("#7a4a22", 0.8), strap = flat("#3a2010", 0.7);
  for (const [dx, dz, a] of [[-0.09, 0.0, 0.05], [0.1, 0.03, -0.12]]) {
    const f = new THREE.Group(); f.position.set(dx * s, 0, dz * s); f.rotation.y = a; g.add(f);
    const so = mesh(new THREE.CylinderGeometry(0.06 * s, 0.05 * s, 0.022 * s, 14), sole, 0, 0.011 * s, 0, f); so.scale.set(1, 1, 2.1);
    mesh(new THREE.TorusGeometry(0.045 * s, 0.006 * s, 5, 12, Math.PI), strap, 0, 0.02 * s, -0.03 * s, f, { rx: 0 });
    cyl(0.006 * s, 0.006 * s, 0.1 * s, strap, 0, 0.026 * s, 0.02 * s, f, { rx: Math.PI / 2 });
  }
  return g;
}

// a palm-leaf hand fan; wave(t) is the caller's job (set group.rotation.z)
export function fan(c, s = 1) {
  const g = new THREE.Group(); c.add(g);
  cyl(0.012 * s, 0.014 * s, 0.3 * s, flat("#6a4020", 0.8), 0, 0.15 * s, 0, g);
  const cv = document.createElement("canvas"); cv.width = 128; cv.height = 128; const q = cv.getContext("2d");
  q.fillStyle = "#e0bd62"; q.beginPath(); q.arc(64, 64, 62, 0, 6.3); q.fill();
  q.strokeStyle = "rgba(120,80,20,0.55)"; q.lineWidth = 2; for (let i = 0; i < 14; i++) { q.beginPath(); q.moveTo(64, 64); q.lineTo(64 + Math.cos(i * 0.4488) * 62, 64 + Math.sin(i * 0.4488) * 62); q.stroke(); }
  q.strokeStyle = "#a8342a"; q.lineWidth = 6; q.beginPath(); q.arc(64, 64, 58, 0, 6.3); q.stroke();
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
  mesh(new THREE.CircleGeometry(0.17 * s, 24), new THREE.MeshStandardMaterial({ map: tx, side: THREE.DoubleSide, roughness: 0.9, alphaTest: 0.4 }), 0, 0.46 * s, 0, g);
  return g;
}

// a clay bowl (rim at y + 0.11) with something white in it
export function clayBowl(c, x, y, z, s = 1, food = "#f4efe2") {
  const g = new THREE.Group(); g.position.set(x, y, z); c.add(g);
  const pts = [[0, 0], [0.09, 0], [0.17, 0.05], [0.23, 0.12], [0.225, 0.135], [0, 0.135]].map(([a, b]) => new THREE.Vector2(a * s, b * s));
  mesh(new THREE.LatheGeometry(pts, 24), new THREE.MeshStandardMaterial({ color: "#b4552e", roughness: 0.85, side: THREE.DoubleSide }), 0, 0, 0, g);
  mesh(new THREE.CircleGeometry(0.2 * s, 24), flat(food, 0.5), 0, 0.11 * s, 0, g, { rx: -Math.PI / 2, cast: false });
  return g;
}

// a banana leaf laid flat with a little food or fruit on it
export function leafPlate(c, x, y, z, { ry = 0, s = 1, heap = "#f3ecd8", fruit = null } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; c.add(g);
  const lf = new THREE.Shape(); lf.moveTo(-0.3 * s, 0); lf.bezierCurveTo(-0.2 * s, 0.17 * s, 0.2 * s, 0.17 * s, 0.3 * s, 0); lf.bezierCurveTo(0.2 * s, -0.17 * s, -0.2 * s, -0.17 * s, -0.3 * s, 0);
  mesh(new THREE.ShapeGeometry(lf, 8), new THREE.MeshStandardMaterial({ color: "#3c9a3a", roughness: 0.7, side: THREE.DoubleSide }), 0, 0.012, 0, g, { rx: -Math.PI / 2, cast: false });
  if (fruit) fruit.forEach(([fx, fz, col], i) => mesh(new THREE.SphereGeometry(0.032 * s, 8, 6), flat(col, 0.5), fx * s, 0.04 * s, fz * s, g));
  else mesh(new THREE.SphereGeometry(0.1 * s, 12, 8), flat(heap, 0.6), 0, 0.03 * s, 0, g).scale.set(1, 0.5, 0.8);
  return g;
}

// far palace towers of a great city: tapering tiers with domes, pale stone against the haze
export function skyline(c, cx, cz, { spread = 60, n = 9, seed = 5, far = 1 } = {}) {
  const stone = flat("#f0dfb4", 0.9), dome = flat("#d8a62e", 0.4, { metalness: 0.7 }), red = flat("#b1492f", 0.8);
  for (let i = 0; i < n; i++) {
    const x = cx + (rnd(i, seed) - 0.5) * spread, z = cz - rnd(i, seed + 1) * 18, w = 5 + rnd(i, seed + 2) * 5, hh = (14 + rnd(i, seed + 3) * 20) * far;
    const g = new THREE.Group(); g.position.set(x, 0, z); c.root.add(g);
    box(w, hh * 0.45, w, stone, 0, hh * 0.225, 0, g); box(w * 0.78, hh * 0.28, w * 0.78, stone, 0, hh * 0.59, 0, g); box(w * 0.58, hh * 0.18, w * 0.58, stone, 0, hh * 0.82, 0, g);
    mesh(new THREE.SphereGeometry(w * 0.34, 14, 10), dome, 0, hh * 0.91 + w * 0.1, 0, g); cyl(0.05, 0.08, w * 0.6, dome, 0, hh * 0.91 + w * 0.5, 0, g);
    for (let k = 0; k < 4; k++) box(w * 0.2, hh * 0.09, 0.2, red, (k - 1.5) * w * 0.2, hh * 0.36, w / 2 + 0.05, g);
  }
  for (let i = 0; i < 14; i++) { const x = cx + (rnd(i, seed + 9) - 0.5) * spread * 1.4, z = cz + 4 - rnd(i, seed + 10) * 8; limeHouse(c.root, x, z, { w: 6, h: 3.2, d: 5, wall: ["#f6ecd2", "#f0c9a0", "#d9e4cc", "#efe0b8", "#f3d6c8"][i % 5] }); }
}

// horse grazing: bend the neck bones down over the clip pose (k 0..1). axis is tuned for this model
const GRAZE_STATE = new WeakMap();
const FREE_HEAD = /^DEF-(ear[LR]|jaw|eye[LR]|nose[LR]|skull[LR]?)$/;
const _m1 = new THREE.Matrix4(), _m2 = new THREE.Matrix4(), _m3 = new THREE.Matrix4();
// lower a horse's head to the ground. The skull, jaw, eye and mane-base bones hang off the rig root, not the neck chain,
// so they are moved by the world delta of the head / neck bone they belong with. Idempotent: restores the mixer pose first.
export function graze(g, k, axis = "x", sign = 1, headK = 1.1) {
  const m = g.userData.model; if (!m) return;
  const rig = m.getObjectByName("rig"); if (!rig) return;
  let st = GRAZE_STATE.get(g);
  if (!st) {
    const neck = ["DEF-neck001", "DEF-neck002", "DEF-neck003", "DEF-neck004"].map((n) => m.getObjectByName(n)), head = m.getObjectByName("DEF-head");
    const free = [];
    rig.children.forEach((o) => { if (FREE_HEAD.test(o.name)) free.push([o, head]); const mm = /^DEF-mane_base0([1-6])$/.exec(o.name); if (mm) free.push([o, +mm[1] <= 4 ? neck[+mm[1] - 1] : head]); });
    st = { neck, head, free, saved: new Map() };
    GRAZE_STATE.set(g, st);
  }
  const all = [...st.neck, st.head, ...st.free.map((f) => f[0])];
  // restore the base pose when the mixer did not rewrite a bone since our last write
  for (const b of all) {
    const s = st.saved.get(b);
    if (s && b.quaternion.equals(s.aq) && b.position.equals(s.ap)) { b.quaternion.copy(s.bq); b.position.copy(s.bp); }
  }
  rig.updateMatrixWorld(true);
  for (const b of all) st.saved.set(b, { bq: b.quaternion.clone(), bp: b.position.clone(), aq: null, ap: null });
  const old = new Map(); for (const d of new Set(st.free.map((f) => f[1]))) old.set(d, d.matrixWorld.clone());
  const fac = [0.7, 0.18, 0.0, 0.0];
  st.neck.forEach((b, i) => { if (b) b.rotation[axis] += sign * fac[i] * k; });
  st.head.rotation[axis] += sign * headK * k;
  rig.updateMatrixWorld(true);
  const rigInv = _m3.copy(rig.matrixWorld).invert();
  for (const [b, d] of st.free) {
    _m1.copy(d.matrixWorld).multiply(_m2.copy(old.get(d)).invert());                       // world delta of the driver
    _m2.copy(_m1).multiply(b.matrixWorld);                                                 // new world of the free bone
    _m2.premultiply(rigInv);                                                               // back to rig space
    _m2.decompose(b.position, b.quaternion, b.scale);
  }
  for (const b of all) { const s = st.saved.get(b); s.aq = b.quaternion.clone(); s.ap = b.position.clone(); }
}

// a cowherd's yard on the road set: dung-washed floor, stake fence, a thatched hut, hay, pots
export function cowYard(c, z) {
  const floor = mesh(new THREE.CircleGeometry(6.2, 48), flat("#6a4a30", 0.95), 0, 0.016, z, c.root, { rx: -Math.PI / 2, cast: false });
  void floor;
  const wood = pbr("rough_wood", 1, "#8a5a30", 0.85);
  for (const [a0, a1, n] of [[1.0, 1.32, 12], [1.68, 2.0, 12]]) {                                                    // two fence arcs, left and right of the hut
    const pts = Array.from({ length: n + 1 }, (_, i) => { const a = Math.PI * (a0 + (i / n) * (a1 - a0)); return [Math.cos(a) * 5.9, z + Math.sin(a) * 4.6]; });
    pts.forEach(([px, pz], i) => cyl(0.045, 0.05, 1.0 + rnd(i, 3) * 0.15, wood, px, 0.5, pz, c.root));
    for (const y of [0.4, 0.8]) for (let i = 0; i < n; i++) { const [x0, z0] = pts[i], [x1, z1] = pts[i + 1], len = Math.hypot(x1 - x0, z1 - z0); box(len, 0.05, 0.05, wood, (x0 + x1) / 2, y, (z0 + z1) / 2, c.root, { ry: -Math.atan2(z1 - z0, x1 - x0) }); }
  }
  house(c.root, 0.2, 0, z - 6.4, 0, { w: 6.2, h: 2.9, d: 4.2, i: 4, thatch: true });
  hay(c.root, 5.6, 0, z - 3.4, 0.95);
  for (const [px, pz, s] of [[-2.4, z - 3.6, 1.0], [-2.9, z - 3.2, 0.8], [3.6, z - 3.9, 0.9]]) {
    const lathe = new THREE.LatheGeometry([[0, 0], [0.2, 0.02], [0.32, 0.22], [0.26, 0.44], [0.12, 0.52], [0.17, 0.6]].map(([a, b]) => new THREE.Vector2(a, b)), 16);
    mesh(lathe, flat("#a84a28", 0.7), px, 0, pz, c.root).scale.setScalar(s);
  }
}

// cracked drought ground laid over the road (canvas), covering w x d metres centred at (x, z)
export function crackedGround(c, x, z, w = 14, d = 20) {
  const cv = document.createElement("canvas"); cv.width = 1024; cv.height = Math.round(1024 * d / w); const q = cv.getContext("2d");
  q.fillStyle = "#c4a070"; q.fillRect(0, 0, cv.width, cv.height);
  for (let i = 0; i < 160; i++) { const gx = rnd(i, 1) * cv.width, gy = rnd(i, 2) * cv.height, r = 40 + rnd(i, 3) * 120, gr = q.createRadialGradient(gx, gy, 0, gx, gy, r); gr.addColorStop(0, rnd(i, 4) > 0.5 ? "rgba(230,205,160,0.35)" : "rgba(120,86,50,0.25)"); gr.addColorStop(1, "rgba(0,0,0,0)"); q.fillStyle = gr; q.fillRect(gx - r, gy - r, 2 * r, 2 * r); }
  q.strokeStyle = "rgba(60,38,20,0.85)"; q.lineCap = "round";
  for (let i = 0; i < 90; i++) { let px = rnd(i, 11) * cv.width, py = rnd(i, 12) * cv.height, a = rnd(i, 13) * 6.28; q.lineWidth = 1.5 + rnd(i, 14) * 3; q.beginPath(); q.moveTo(px, py); for (let k = 0; k < 8; k++) { a += (rnd(i * 9 + k, 15) - 0.5) * 1.3; px += Math.cos(a) * (22 + rnd(i * 9 + k, 16) * 40); py += Math.sin(a) * (22 + rnd(i * 9 + k, 17) * 40); q.lineTo(px, py); if (rnd(i * 9 + k, 18) < 0.25) { q.moveTo(px, py); q.lineTo(px + Math.cos(a + 1.2) * 40, py + Math.sin(a + 1.2) * 40); q.moveTo(px, py); } } q.stroke(); }
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  return mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.98 }), x, 0.014, z, c.root, { rx: -Math.PI / 2, cast: false });
}

// a lime-washed house front facing +x on a lane: wall along z with a carved door at zd. Returns { door(angle), root }
export function doorFront(c, { x = -2.4, zd = 0, z0 = -14, z1 = 12, h = 3.1 } = {}) {
  const g = new THREE.Group(); g.position.x = x; c.root.add(g);
  const lime = flat("#f7f0dc", 0.92), band = flat("#a8372a", 0.85), wood = pbr("rough_wood", 1, "#6a3a1a", 0.8, { boost: 1.2 }), dark = flat("#0e0a08", 1), roof = flat("#b1492f", 0.85);
  const W = 1.0;                                                                                                    // door width
  const seg = (a, b) => { if (b - a > 0.01) { box(0.5, h, b - a, lime, 0, h / 2, (a + b) / 2, g); box(0.56, 0.5, b - a, band, 0.02, 0.25, (a + b) / 2, g); } };
  seg(z0, zd - W / 2 - 0.25); seg(zd + W / 2 + 0.25, z1);
  box(0.5, h - 2.35, W + 0.5, lime, 0, 2.35 + (h - 2.35) / 2, zd, g);                                                // lintel wall above the door
  box(0.6, 0.12, W + 0.6, wood, 0.05, 2.35, zd, g);                                                                 // carved lintel beam
  box(0.2, 2.3, W - 0.1, dark, -0.12, 1.15, zd, g);                                                                 // the dark room behind the door
  for (const s of [-1, 1]) box(0.14, 2.35, 0.14, wood, 0.28, 1.17, zd + s * (W / 2 + 0.06), g);                      // door posts
  box(1.0, 0.18, W + 1.4, flat("#d8caa8", 0.9), 0.52, 0.09, zd, g);                                                  // threshold step
  box(0.9, 0.26, z1 - z0, roof, 0.28, h + 0.14, (z0 + z1) / 2, g);                                                   // tiled eave
  // door leaf: hinged at the posts on the zd - W/2 side, swings outward (toward +x). angle 0 = closed.
  const hinge = new THREE.Group(); hinge.position.set(0.3, 0, zd - W / 2); g.add(hinge);
  const leaf = new THREE.Group(); hinge.add(leaf);
  box(0.07, 2.3, W, wood, 0, 1.15, W / 2, leaf);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) box(0.03, 0.62, 0.32, flat("#3a1f0e", 0.7), 0.05, 0.55 + i * 0.68, 0.27 + j * 0.46, leaf);
  mesh(new THREE.SphereGeometry(0.035, 8, 6), flat("#e8b23a", 0.3, { metalness: 0.8 }), 0.06, 1.1, W - 0.12, leaf);
  const api = { root: g, door(angle) { hinge.rotation.y = angle; } };   // positive angle opens outward (toward +x)
  api.door(0);
  return api;
}

// a plain flat-colour city house front (+z), walls in one colour, red plinth band, tiled eave, veranda with four posts
export function limeHouse(parent, x, z, { w = 6, h = 3, d = 5, wall = "#f6ecd2" } = {}) {
  const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g);
  const W = flat(wall, 0.92), band = flat("#a8372a", 0.85), wood = flat("#6a3e1e", 0.8), roof = flat("#b1492f", 0.85), dark = flat("#2a1c16", 1), ver = flat("#d8b68c", 0.9), white = flat("#fbf5e6", 0.9);
  box(w, h, d, W, 0, h / 2, 0, g); box(w + 0.2, 0.5, d + 0.2, band, 0, 0.25, 0, g);
  box(w + 0.7, 0.3, d + 0.7, roof, 0, h + 0.15, 0, g); box(w + 0.4, 0.55, 0.25, W, 0, h + 0.55, d / 2 + 0.2, g);
  for (let k = -3; k <= 3; k++) box(0.35, 0.28, 0.3, white, (k * w) / 7.4, h + 0.95, d / 2 + 0.2, g);
  box(1.3, 2.2, 0.12, wood, 0, 1.1, d / 2 + 0.03, g); box(1.7, 0.18, 0.16, white, 0, 2.32, d / 2 + 0.05, g);
  for (const sx of [-w * 0.3, w * 0.3]) { box(1.0, 0.9, 0.1, dark, sx, 1.8, d / 2 + 0.02, g); box(1.2, 0.12, 0.18, band, sx, 1.3, d / 2 + 0.06, g); }
  box(w, 0.35, 1.5, ver, 0, 0.17, d / 2 + 0.75, g);
  for (const sx of [-w / 2 + 0.3, w / 2 - 0.3]) cyl(0.11, 0.14, 2.4, wood, sx, 1.55, d / 2 + 1.35, g);                 // two end posts only: the middle bay stays open for the people
  box(w + 0.4, 0.14, 1.9, flat("#b86a45", 0.9), 0, 2.85, d / 2 + 0.85, g, { rx: 0.16 });
  return g;
}

// ---- extra painting on an actor's card, redone whenever the card was redrawn (so per-shot looks need no change to the shared cast files)
export function overlay(a, fn) {
  if (a._ov === a.key) return;
  a._ov = a.key;
  const g = a.g; g.save(); g.setTransform(a.res, 0, 0, a.res, 0, 0);
  fn(g, a.hands, a.look); g.restore(); a.tex.needsUpdate = true;
}
const INKC = "#1a0f0a";
const leafAt = (g, x, y, ang, len, wid, fill, vein) => {
  g.save(); g.translate(x, y); g.rotate(ang);
  g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(len * 0.45, -wid, len, 0); g.quadraticCurveTo(len * 0.45, wid, 0, 0); g.closePath();
  g.lineWidth = 6; g.strokeStyle = INKC; g.lineJoin = "round"; g.stroke(); g.fillStyle = fill; g.fill();
  g.beginPath(); g.moveTo(len * 0.08, 0); g.lineTo(len * 0.86, 0); g.lineWidth = 3; g.strokeStyle = vein; g.stroke(); g.restore();
};
// Jara's forest crown: a cord round the head with a ring of leaves and red berries (no feathers)
export function leafCrown(a) {
  overlay(a, (g, hands, look) => {
    if (!hands.head) return;
    const hx = CX + hands.head[0], hy = GY - hands.head[1], w = look.hw, h = look.hh;
    // cord round the brow
    g.beginPath(); g.moveTo(hx - w * 0.46, hy - h * 0.20); g.quadraticCurveTo(hx, hy - h * 0.40, hx + w * 0.44, hy - h * 0.25); g.lineWidth = 17; g.strokeStyle = INKC; g.lineCap = "round"; g.stroke();
    g.lineWidth = 9; g.strokeStyle = "#8A4B22"; g.stroke();
    const N = 9;
    for (let i = 0; i < N; i++) {
      const t = i / (N - 1), x = hx + w * (-0.42 + 0.84 * t), y = hy - h * (0.30 + 0.09 * Math.sin(t * Math.PI)) + 4;
      const ang = -Math.PI / 2 + (t - 0.5) * 1.9 + (i % 2 ? 0.15 : -0.15);
      leafAt(g, x, y, ang, w * (0.24 + 0.05 * (i % 3)), h * 0.05, i % 2 ? "#3E9B4F" : "#2F8143", "#1F6A31");
    }
    for (const t of [0.22, 0.5, 0.78]) { g.beginPath(); g.arc(hx + w * (-0.42 + 0.84 * t), hy - h * (0.27 + 0.05 * Math.sin(t * Math.PI)), 9, 0, 6.3); g.fillStyle = "#D8321E"; g.fill(); g.lineWidth = 4; g.strokeStyle = INKC; g.stroke(); }
  });
}
// a big readable broken umbrella held at the actor's far hand (handle in the fist), canopy up and tilted
export function heldUmbrella(a, hand = "F", { s = 1.9, ang = -0.25 } = {}) {
  overlay(a, (g, hands) => {
    const h = hands[hand]; if (!h) return;
    g.save(); g.translate(CX + h[0], GY - h[1]); g.scale(s, s); drawProp(g, "umbrellaBroken", [0, 0], ang, 0); g.restore();
  });
}

// marigold and jasmine heaped round the fruit on a leaf plate (offerings)
export function addFlowers(plate, s = 1.5) {
  const cols = ["#ff9a1f", "#ffd23b", "#fbf6e8", "#ff9a1f", "#ffd23b"];
  for (let i = 0; i < 11; i++) {
    const a = i * 2.4, r = (0.13 + 0.06 * ((i * 7) % 4) / 3) * s;
    mesh(new THREE.SphereGeometry(0.034 * s, 8, 6), flat(cols[i % 5], 0.6), Math.cos(a) * r, 0.034 * s, Math.sin(a) * r * 0.7, plate).scale.set(1, 0.55, 1);
  }
  return plate;
}
