// Helpers for the gold-palace and Lion Gate shots (gold.js). Named exports only.
import * as THREE from "three";
import { mesh, box, cyl, flat, pbr, glow, gold, rnd, smooth, clamp, lerp } from "../world/kit.js";
import { LOOKS } from "../cast/looks.js";
import { GP } from "../sets/gold_palace.js";

// ---------------------------------------------------------------- looks made from the library looks (a look may be handed to c.actor)
export const LK = {
  // Tulasi Brahmani in the purple-and-green saree the script gives her
  tulasi: { ...LOOKS.tulasi, topC: "#7A3FA6", lowerC: "#2F8F5A", trim: "#F2C14E" },
  // the poem's Brahmin and water boy are anonymous: not Shandilya or his son (they belong to the Skanda story)
  brahmin: { ...LOOKS.folkA, head: "square", hw: 304, hh: 336, hair: "bald", hairC: "#C9C4B8", browC: "#BDB8AE", browW: 17, mous: "trimmed", mousC: "#BDB8AE", beard: "trim", beardC: "#BDB8AE", hat: null, tilak: true, nose: "bulb", noseS: 1.1, skin: "#A8734F", top: "bare", sleeve: "none", lowerC: "#F4EBD2", shawl: "#E8761C", trim: "#8A2432", earring: "stud", belly: 20, sw: 156, hipW: 124, lid: 0.25, height: 1.7 },
  waterBoy: { ...LOOKS.folkA, head: "round", hw: 310, hh: 318, hair: "short", hairC: "#1E1512", mous: null, hat: null, tilak: null, nose: "button", noseS: 0.9, skin: "#B07A52", top: "kurta", topC: "#2E7FC1", lowerC: "#F2E8CF", shawl: null, sw: 134, hipW: 108, height: 1.3 }, labourer: { ...LOOKS.cook_young, maskCloth: null },
  // Lakshmi after she has given back necklace, bangles and anklets (the crown and earrings stay)
  lakshmiMid: { ...LOOKS.lakshmi, necklace: false, pendant: null, bangle: null, anklet: false, armlet: false, earring: null, beads: 0, trim: "#F6E7B8" }, // crown still on: the rest of the gold is already off
  lakshmiBare: { ...LOOKS.lakshmi, necklace: false, pendant: null, bangle: null, anklet: false, gems: null, armlet: false, earring: null, beads: 0, hat: null, trim: "#F6E7B8" },
  // the divine builder: a sturdy craftsman with a topknot, a blue shoulder cloth and gold armlets
  builder: { ...LOOKS.cook_old, hat: null, hair: "topknot", hairC: "#1A1210", browC: "#1A1210", mous: "thin", mousC: "#1A1210", beard: null, tilak: "sandal", skin: "#C58A60", age: 0, sw: 214, hipW: 150, belly: 18, armT: 32, legT: 31,
    top: "bare", sleeve: "none", lowerC: "#E8A317", trim: "#B2352A", shawl: "#2A5DB0", necklace: true, pendant: "#E4264F", armlet: true, bangle: "#F4C02C", beads: 2, height: 1.78, dhotiLen: 0.3, dhotiShort: 44 },
};
// sitting on the floor: hips close to the floor (the rig's sit pose with a low seat)
export const floorLook = (id, seat = 50) => ({ ...LOOKS[id], seat });
export const FS = 50;

// seated on an edge (a step, a plinth) with the feet on floorY below
export const perch = (a, x, floorY, z) => a.at(x, floorY + 0.02, z);

// a 3D thing in an actor's hand, a little toward the camera so the card never hides it
const _v = new THREE.Vector3();
export function inHand(c, a, obj, which = "N", dy = 0, forward = 0.07, dx = 0) {
  const h = a.handPos(c.camera, which, _v), p = a.position;
  const tx = c.camera.position.x - p.x, tz = c.camera.position.z - p.z, d = Math.hypot(tx, tz) || 1;
  obj.position.set(h.x + (tx / d) * forward + (tz / d) * dx, h.y + dy, h.z + (tz / d) * forward - (tx / d) * dx);
  obj.rotation.y = Math.atan2(tx, tz);
  return obj;
}

// ---------------------------------------------------------------- brass and food
const brass = () => pbr(null, 1, "#e0a62e", 0.28, { metalness: 0.85, envMapIntensity: 1.3 });
export function brassPot(parent, s = 1) { // lota: round belly, narrow neck, flared lip; origin at the base
  const g = new THREE.Group(); parent.add(g);
  const geo = new THREE.LatheGeometry([[0.001, 0], [0.09, 0], [0.13, 0.04], [0.15, 0.12], [0.12, 0.22], [0.06, 0.28], [0.065, 0.33], [0.1, 0.36]].map(([a, b]) => new THREE.Vector2(a * s, b * s)), 20);
  mesh(geo, brass(), 0, 0, 0, g); return g;
}
// banana-leaf plate on the floor with food. food 0..1 how full: rice mound, dal, two curries, sweets, a poda pitha when pitha = 1
export function leafPlate(parent, x, y, z, { food = 1, pitha = 0, s = 1, ry = 0 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; g.scale.setScalar(s); parent.add(g);
  const leaf = new THREE.LatheGeometry([[0.001, 0.004], [0.2, 0.006], [0.27, 0.02], [0.3, 0.035]].map(([a, b]) => new THREE.Vector2(a, b)), 22);
  mesh(leaf, new THREE.MeshStandardMaterial({ color: "#2f7a2a", roughness: 0.8, side: THREE.DoubleSide, envMapIntensity: 0.3 }), 0, 0, 0, g, { cast: false });
  mesh(new THREE.CircleGeometry(0.2, 22), new THREE.MeshStandardMaterial({ color: "#3f8f30", roughness: 0.8, envMapIntensity: 0.3 }), 0, 0.009, 0, g, { rx: -Math.PI / 2, cast: false });
  const items = [];
  const rice = mesh(new THREE.SphereGeometry(0.1, 14, 8), flat("#e6e1cc", 0.9), -0.03, 0.02, 0.0, g, { cast: false }); rice.scale.set(1.15, 0.5, 1);
  const dal = mesh(new THREE.CircleGeometry(0.06, 14), flat("#d9a21e", 0.4), 0.13, 0.014, 0.06, g, { rx: -Math.PI / 2, cast: false });
  const c1 = mesh(new THREE.CircleGeometry(0.05, 14), flat("#c4361a", 0.5), 0.1, 0.014, -0.11, g, { rx: -Math.PI / 2, cast: false });
  const c2 = mesh(new THREE.CircleGeometry(0.045, 14), flat("#2f8a3a", 0.5), -0.14, 0.014, -0.1, g, { rx: -Math.PI / 2, cast: false });
  const s1 = mesh(new THREE.SphereGeometry(0.035, 10, 8), flat("#e8a830", 0.5), -0.12, 0.03, 0.12, g, { cast: false });
  const s2 = mesh(new THREE.SphereGeometry(0.03, 10, 8), flat("#f2c84a", 0.5), -0.05, 0.028, 0.15, g, { cast: false });
  const cake = mesh(new THREE.CylinderGeometry(0.09, 0.1, 0.045, 14), flat("#4a2a18", 0.85), 0.0, 0.03, 0.0, g, { cast: false }); cake.scale.set(1.2, 1, 0.9);
  items.push([rice, 0.0], [dal, 0.15], [c1, 0.3], [c2, 0.45], [s1, 0.6], [s2, 0.75]);
  const set = (k, p = pitha) => { for (const [m, th] of items) m.visible = k > th || (k > 0.01 && th === 0); cake.visible = p > 0.5; rice.scale.set(1.15 * (0.4 + 0.6 * clamp(k * 1.6)), 0.5 * (0.4 + 0.6 * clamp(k * 1.6)), 1 * (0.4 + 0.6 * clamp(k * 1.6))); rice.visible = k > 0.02; };
  set(food, pitha); g.userData.set = set; g.userData.leaf = leaf; return g;
}
export function brassTumbler(parent, x, y, z) { // a little brass cup of water by a plate
  const m = mesh(new THREE.CylinderGeometry(0.05, 0.04, 0.09, 14), brass(), x, y + 0.045, z, parent); return m;
}

// ---------------------------------------------------------------- pale flames: tall teardrop tongues, cream and white, without heat
let flameTex = null;
function flameTexture() {
  if (flameTex) return flameTex;
  const cv = document.createElement("canvas"); cv.width = 128; cv.height = 256; const g = cv.getContext("2d");
  g.filter = "blur(3px)";
  const grad = g.createLinearGradient(0, 250, 0, 0); grad.addColorStop(0, "rgba(255,252,236,0.96)"); grad.addColorStop(0.5, "rgba(255,242,196,0.78)"); grad.addColorStop(1, "rgba(255,228,160,0)");
  g.fillStyle = grad; g.beginPath(); g.moveTo(64, 248); g.bezierCurveTo(6, 228, 16, 150, 50, 104); g.bezierCurveTo(60, 72, 64, 40, 74, 8); g.bezierCurveTo(84, 48, 94, 82, 102, 122); g.bezierCurveTo(124, 172, 118, 232, 64, 248); g.fill();
  g.fillStyle = "rgba(255,255,255,0.85)"; g.beginPath(); g.moveTo(64, 244); g.bezierCurveTo(30, 232, 36, 180, 56, 146); g.bezierCurveTo(62, 122, 66, 108, 68, 92); g.bezierCurveTo(78, 116, 90, 150, 94, 184); g.bezierCurveTo(100, 220, 88, 238, 64, 244); g.fill();
  flameTex = new THREE.CanvasTexture(cv); flameTex.colorSpace = THREE.SRGBColorSpace; return flameTex;
}
export function paleFlames(parent, list, { h = 0.95, w = 0.3, seed = 3 } = {}) { // list: [x, y, z]; group.userData.k scales the height (0 = out)
  const g = new THREE.Group(); parent.add(g);
  const tongues = list.map(([x, y, z], i) => {
    const mk = (op, sc) => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTexture(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, opacity: op, toneMapped: false })); sp.center.set(0.5, 0.04); sp.position.set(x, y, z); g.add(sp); return { sp, sc, op }; };
    return { a: mk(0.62, 1), b: mk(0.5, 0.62), i, hh: h * (0.78 + 0.34 * rnd(i, seed)) };
  });
  g.userData.k = 1;
  g.userData.tick = (tm) => {
    const K = g.userData.k ?? 1; g.visible = K > 0.02;
    tongues.forEach(({ a, b, i, hh }) => {
      const f = 1 + 0.12 * Math.sin(tm * 9 + i * 2.3 + seed) + 0.08 * Math.sin(tm * 17 + i * 1.3) + 0.05 * Math.sin(tm * 29 + i);
      for (const q of [a, b]) { q.sp.scale.set(w * q.sc * (0.92 + 0.08 * Math.sin(tm * 13 + i)), hh * q.sc * f * K, 1); q.sp.material.rotation = 0.1 * Math.sin(tm * 5.5 + i * 1.7) * q.sc; q.sp.material.opacity = q.op * Math.min(1, K * 1.5); }
    });
  };
  g.userData.tick(0);
  return g;
}

// ---------------------------------------------------------------- the row of new clay pots on the court hearth that burst one after another
export const POTX = [-2.0, -1.3, -0.6, 0.1, 0.8];
export function hearthPots(c, { burst = [9, 9, 9, 9, 9] } = {}) { // burst[i] = film-shot seconds at which pot i bursts (>= 9 = intact; negative = long ago)
  const { z } = GP.hearth, top = GP.COURT + GP.hearth.h + 0.06, g = new THREE.Group(); c.add(g);
  const clay = new THREE.MeshStandardMaterial({ color: "#d4683a", roughness: 0.65, side: THREE.DoubleSide, envMapIntensity: 0.5 });
  const shardMat = new THREE.MeshStandardMaterial({ color: "#c85a30", roughness: 0.7, side: THREE.DoubleSide });
  const profile = [[0.001, 0], [0.12, 0], [0.2, 0.05], [0.25, 0.17], [0.235, 0.29], [0.17, 0.38], [0.19, 0.41], [0.17, 0.42]].map(([a, b]) => new THREE.Vector2(a, b));
  const water = new THREE.MeshStandardMaterial({ color: "#8fd2ff", roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.6, depthWrite: false });
  const pots = POTX.map((px, i) => {
    const p = mesh(new THREE.LatheGeometry(profile, 22), clay, px, top, z, g);
    const lip = mesh(new THREE.TorusGeometry(0.18, 0.02, 6, 20), clay, 0, 0.42, 0, p, { rx: Math.PI / 2 });
    const shards = Array.from({ length: 10 }, (_, k) => {
      const m = mesh(new THREE.BoxGeometry(0.1 + rnd(k, i) * 0.1, 0.012, 0.07 + rnd(k, i + 5) * 0.08), shardMat, px, top, z, g); m.visible = false;
      const a = rnd(k, i + 1) * 6.283, hh = 0.04 + rnd(k, i + 2) * 0.34, sp = 0.9 + rnd(k, i + 3) * 1.7;
      return { m, a, hh, sp, up: 1.2 + rnd(k, i + 4) * 2.0, spin: [rnd(k, 7 + i) * 9, rnd(k, 8 + i) * 9, rnd(k, 9 + i) * 9] };
    });
    const stream = mesh(new THREE.BoxGeometry(0.16, 1, 0.03), water, px, top, z + GP.hearth.d / 2 + 0.03, g, { cast: false }); stream.visible = false;
    return { p, shards, stream, px };
  });
  const puddle = mesh(new THREE.CircleGeometry(1, 40), water, -0.6, GP.COURT + 0.01, z + 1.4, g, { rx: -Math.PI / 2, cast: false }); puddle.visible = false;
  const pools = POTX.map((px) => { const m = mesh(new THREE.CircleGeometry(0.3, 20), water, px, top + 0.008, z, g, { rx: -Math.PI / 2, cast: false }); m.visible = false; return m; });
  const inHearth = (x, zz) => x > GP.hearth.x - GP.hearth.w / 2 && x < GP.hearth.x + GP.hearth.w / 2 && zz > z - GP.hearth.d / 2 && zz < z + GP.hearth.d / 2;
  const tFirst = Math.min(...burst), tLast = Math.max(...burst);
  const api = {
    group: g, tFirst, tLast,
    update(lt) { // lt in shot seconds
      pots.forEach((P, i) => {
        const tau = lt - burst[i], gone = tau >= 0;
        P.p.visible = !gone;
        for (const s of P.shards) {
          s.m.visible = gone;
          if (!gone) continue;
          const h0 = top + s.hh, vx = Math.cos(s.a) * s.sp, vz = Math.sin(s.a) * s.sp * 0.9 + 0.2;
          // time to land on the floor (court) or hearth top
          const fl = (xx, zz) => (inHearth(xx, zz) ? top : GP.COURT) + 0.012;
          const tl = Math.max(0.05, (s.up + Math.sqrt(s.up * s.up + 2 * 9 * (h0 - fl(P.px + vx * 0.6, z + vz * 0.6)))) / 9);
          const q = Math.min(tau, tl), x = P.px + vx * q, zz = z + vz * q, yy = h0 + s.up * q - 4.5 * q * q;
          s.m.position.set(x, Math.max(yy, fl(x, zz)), zz);
          const land = tau >= tl ? 1 : 0;
          s.m.rotation.set(land ? s.spin[0] * 0.1 : s.spin[0] * q, s.spin[1] * q, land ? s.spin[2] * 0.02 : s.spin[2] * q);
        }
        const wq = clamp(tau / 0.45);
        P.stream.visible = gone && tau < 5; P.stream.scale.y = Math.max(0.001, (top - GP.COURT - 0.05) * smooth(0, 0.45, tau)); P.stream.position.y = top - P.stream.scale.y / 2;
      });
      const e = smooth(tFirst, tLast + 1.2, lt);
      puddle.visible = lt > tFirst + 0.1; puddle.scale.set(0.2 + 1.9 * e, 0.12 + 0.95 * e, 1);
      pools.forEach((m, i) => { const q = smooth(burst[i], burst[i] + 0.7, lt); m.visible = lt >= burst[i]; m.scale.set(0.3 + 0.9 * q, 0.3 + 0.7 * q, 1); });
    },
  };
  api.update(-1);
  return api;
}

// ---------------------------------------------------------------- Lion Gate dressing (shots in puri_courtyard)
export function gateDais(c, { y = 0.45 } = {}) { // stone seat across the doorway, two steps in front; brothers sit on its front edge, feet on the paving
  const stone = pbr("large_sandstone_blocks", [2, 1], "#ffdfae", 0.95, { boost: 2.2 }), red = flat("#b3352a"), g = new THREE.Group(); c.add(g);
  box(3.7, y, 1.3, stone, 0, y / 2, -9.0, g); box(3.9, 0.07, 1.5, red, 0, y + 0.02, -9.0, g); box(3.9, 0.1, 1.5, flat("#fbf1dc"), 0, 0.05, -9.0, g);
  box(2.8, 0.22, 0.55, stone, 0, 0.11, -7.6, g); box(3.0, 0.05, 0.62, red, 0, 0.23, -7.6, g);
  return g;
}
export function ornamentHeap(parent, x, y, z, s = 1) { // necklace, bangles and anklets in a heap
  const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); parent.add(g);
  const au = pbr(null, 1, "#ffc83a", 0.22, { metalness: 0.9, envMapIntensity: 1.4, emissive: "#6a4208", emissiveIntensity: 0.3 });
  for (let i = 0; i < 7; i++) mesh(new THREE.TorusGeometry(0.075 + rnd(i, 1) * 0.015, 0.014, 8, 22), au, (rnd(i, 2) - 0.5) * 0.22, 0.02 + (i % 3) * 0.022, (rnd(i, 3) - 0.5) * 0.14, g, { rx: Math.PI / 2 + (rnd(i, 4) - 0.5) * 0.5, rz: (rnd(i, 5) - 0.5) * 0.6 });
  const chain = new THREE.CatmullRomCurve3([[-0.24, 0.02, 0.1], [-0.12, 0.05, 0.2], [0.04, 0.03, 0.16], [0.16, 0.06, 0.06], [0.1, 0.04, -0.08], [-0.06, 0.05, -0.04]].map((p) => new THREE.Vector3(...p)));
  mesh(new THREE.TubeGeometry(chain, 40, 0.012, 6), au, 0, 0, 0, g);
  mesh(new THREE.OctahedronGeometry(0.035).scale(1, 1.3, 0.8), new THREE.MeshStandardMaterial({ color: "#e01c3a", roughness: 0.1, emissive: "#7a0010", emissiveIntensity: 0.6 }), 0.04, 0.05, 0.16, g);
  for (let i = 0; i < 6; i++) mesh(new THREE.SphereGeometry(0.014, 8, 6), au, 0.2 + (i % 3) * 0.03, 0.02, 0.1 - i * 0.025, g);
  return g;
}
export function cowrie(parent, x, y, z, s = 1, ry = 0) {
  const m = mesh(new THREE.SphereGeometry(0.03 * s, 10, 8), flat("#f6ecd6", 0.35), x, y, z, parent, { ry }); m.scale.set(1, 0.6, 0.72);
  const slit = mesh(new THREE.BoxGeometry(0.03 * s, 0.003, 0.004), flat("#7a5a3a"), 0, 0.017 * s, 0, m); void slit; return m;
}
export function stickProp(parent, len = 1.1) { // a stout wooden stick, origin at the grip end, along +y
  const g = new THREE.Group(); parent.add(g);
  mesh(new THREE.CylinderGeometry(0.03, 0.04, len, 8).translate(0, len / 2 - 0.15, 0), pbr("rough_wood", 1, "#8a5530", 0.8, { boost: 1.3 }), 0, 0, 0, g);
  return g;
}
export function mallet(parent) { // wooden mallet: long handle, heavy head, origin at the grip
  const g = new THREE.Group(); parent.add(g);
  const wood = pbr("rough_wood", 1, "#8a5530", 0.8, { boost: 1.3 });
  mesh(new THREE.CylinderGeometry(0.025, 0.03, 0.62, 8).translate(0, 0.2, 0), wood, 0, 0, 0, g);
  mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.26, 12), wood, 0, 0.55, 0, g, { rz: Math.PI / 2 });
  for (const s of [-1, 1]) mesh(new THREE.TorusGeometry(0.09, 0.012, 6, 14), flat("#3a2a1a", 0.6), s * 0.1, 0.55, 0, g, { ry: Math.PI / 2 });
  return g;
}
export function steamAt(c, smokeFn, at) { return smokeFn(c.root, 22, { at, radius: 0.2, height: 1.4, size: 0.2, grow: 0.7, color: "#fff4e0", opacity: 0.22, rate: 0.3, drift: 0.7, seed: 11 }); }
// ---------------------------------------------------------------- brass plate (thali) with food, held in two hands; origin at its centre
export function thali(parent, { food = 1 } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const br = brass();
  const dish = new THREE.LatheGeometry([[0.001, 0], [0.17, 0.0], [0.2, 0.02], [0.215, 0.045], [0.2, 0.05], [0.17, 0.025], [0.001, 0.02]].map(([a, b]) => new THREE.Vector2(a, b)), 22);
  mesh(dish, br, 0, 0, 0, g);
  const rice = mesh(new THREE.SphereGeometry(0.075, 14, 8), flat("#fffdf4", 0.7), -0.02, 0.05, 0, g, { cast: false }); rice.scale.set(1.2, 0.55, 1);
  mesh(new THREE.CircleGeometry(0.04, 12), flat("#d9a21e", 0.4), 0.1, 0.03, 0.06, g, { rx: -Math.PI / 2, cast: false });
  mesh(new THREE.CircleGeometry(0.035, 12), flat("#c4361a", 0.5), 0.07, 0.03, -0.1, g, { rx: -Math.PI / 2, cast: false });
  mesh(new THREE.CircleGeometry(0.032, 12), flat("#2f8a3a", 0.5), -0.12, 0.03, -0.08, g, { rx: -Math.PI / 2, cast: false });
  mesh(new THREE.SphereGeometry(0.025, 10, 8), flat("#e8a830", 0.5), -0.1, 0.045, 0.1, g, { cast: false });
  g.userData.food = (k) => { rice.visible = k > 0; g.children.forEach((m, i) => { if (i > 1) m.visible = k > 0.5; }); };
  g.userData.food(food);
  return g;
}

// ---------------------------------------------------------------- a thin stream of water between two points (a pour); set(a, b, k) with k 0..1 opacity
export function pourStream(parent, w = 1) {
  const m = mesh(new THREE.CylinderGeometry(0.014, 0.01, 1, 6, 1, true), new THREE.MeshStandardMaterial({ color: "#a8dcff", roughness: 0.05, transparent: true, opacity: 0.0, depthWrite: false, emissive: "#3a6a9a", emissiveIntensity: 0.4 }), 0, 0, 0, parent, { cast: false, receive: false });
  const up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3();
  m.userData.set = (a, b, k) => {
    d.subVectors(b, a); const len = d.length();
    m.visible = k > 0.01 && len > 0.01; if (!m.visible) return;
    m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(w, len, w); m.quaternion.setFromUnitVectors(up, d.normalize()); m.material.opacity = 0.75 * k;
  };
  return m;
}

// ---------------------------------------------------------------- the maids: the library maid (green and yellow) and her sisters in other sarees
const MAIDS = [{ topC: "#C8342C", lowerC: "#F8E6B8", trim: "#2E8B57", skin: "#B87A52" }, { topC: "#1F9D8F", lowerC: "#F28C1C", trim: "#C8342C", skin: "#9C6240" }, { topC: "#B83A8A", lowerC: "#2E8B57", trim: "#F5B71F", skin: "#C4825A" }, { topC: "#2A5DB0", lowerC: "#F5B71F", trim: "#C8342C", skin: "#A96B45" }];
export const maidLook = (i) => ({ ...LOOKS.manika, ...MAIDS[i % MAIDS.length] });
export const fl = (id, seat = FS, extra = {}) => ({ ...(typeof id === "string" ? LOOKS[id] : id), seat, ...extra });
// a low wooden table with a row of brass dishes of food (kitchen), centred at (x, y, z), 2 m long along x
export function dishTable(c, x, y, z) {
  const g = new THREE.Group(); g.position.set(x, y, z); c.add(g);
  mesh(new THREE.BoxGeometry(2.1, 0.07, 0.7), pbr("rough_wood", 1, "#9a6038", 0.8, { boost: 1.3 }), 0, 0.72, 0, g);
  for (const sx of [-0.95, 0.95]) for (const sz of [-0.28, 0.28]) mesh(new THREE.BoxGeometry(0.08, 0.72, 0.08), flat("#6a3a1c", 0.8), sx, 0.36, sz, g);
  const br = brass(), foods = ["#fffdf4", "#d9a21e", "#c4361a", "#2f8a3a", "#e8a830", "#fffdf4"];
  for (let i = 0; i < 6; i++) {
    const dx = -0.85 + i * 0.34;
    mesh(new THREE.LatheGeometry([[0.001, 0], [0.09, 0], [0.13, 0.05], [0.14, 0.09], [0.12, 0.09], [0.001, 0.05]].map(([a, b]) => new THREE.Vector2(a, b)), 16), br, dx, 0.755, 0, g);
    mesh(new THREE.SphereGeometry(0.1, 12, 6), flat(foods[i], 0.6), dx, 0.81, 0, g, { cast: false }).scale.set(1, 0.4, 1);
  }
  return g;
}
export const fitU = (lt, c, a, b) => smooth(a, b, lt / c.dur);
export { lerp, clamp, smooth, rnd };

// ---------------------------------------------------------------- a free-standing carved screen (a gold lattice between coral posts); things behind it are seen through the gaps
export function carvedScreen(parent, x, y, z, ry = 0, w = 2.3, h = 2.4) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g);
  const coral = flat("#c4231c", 0.5), au = gold();
  for (const sx of [-1, 1]) { mesh(new THREE.CylinderGeometry(0.1, 0.12, h, 12), coral, (sx * w) / 2, h / 2, 0, g); mesh(new THREE.SphereGeometry(0.13, 12, 10), au, (sx * w) / 2, h + 0.06, 0, g); }
  box(w + 0.1, 0.12, 0.14, au, 0, h - 0.06, 0, g); box(w, 0.5, 0.12, coral, 0, 0.25, 0, g); box(w, 0.06, 0.14, au, 0, 0.52, 0, g);
  for (let i = 1; i < 9; i++) box(0.035, h - 0.7, 0.05, au, -w / 2 + (w * i) / 9, 0.52 + (h - 0.7) / 2 + 0.05, 0, g);
  for (let j = 0; j < 3; j++) box(w - 0.1, 0.035, 0.05, au, 0, 0.9 + j * 0.5, 0, g);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) mesh(new THREE.TorusGeometry(0.13, 0.02, 6, 14), au, -w * 0.375 + i * w * 0.25, 1.15 + j * 0.5, 0.01, g);
  return g;
}
// ---------------------------------------------------------------- a low round wooden stool (top at hip height of a seat-149 figure) placed BEHIND the card as the camera sees it
export function stool(parent) {
  const g = new THREE.Group(); parent.add(g);
  const wood = pbr("rough_wood", 1, "#8a5530", 0.8, { boost: 1.3 });
  mesh(new THREE.CylinderGeometry(0.27, 0.27, 0.05, 20), wood, 0, 0.265, 0, g);
  for (let i = 0; i < 3; i++) { const a = (i / 3) * 6.283 + 0.5; mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.25, 8), wood, Math.cos(a) * 0.19, 0.125, Math.sin(a) * 0.19, g); }
  return g;
}
export function stoolBehind(c, st, a, floorY, back = 0.3) {
  const dx = a.position.x - c.camera.position.x, dz = a.position.z - c.camera.position.z, l = Math.hypot(dx, dz) || 1;
  st.position.set(a.position.x + (dx / l) * back, floorY, a.position.z + (dz / l) * back);
}
// ---------------------------------------------------------------- dal, curries and sweets round a leaf plate (origin = the leaf centre; the bowls sit behind it, away from the diner)
export function feast(parent, x, y, z, s = 1.2) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); parent.add(g);
  const br = brass();
  const bowl = new THREE.LatheGeometry([[0.001, 0], [0.06, 0], [0.085, 0.04], [0.09, 0.06], [0.075, 0.06], [0.001, 0.03]].map(([a, b]) => new THREE.Vector2(a, b)), 14);
  [["#e8b830", -0.5, -0.34], ["#b83a1a", -0.18, -0.44], ["#3f8f30", 0.18, -0.44], ["#e8a830", 0.5, -0.34]].forEach(([col, dx, dz]) => { mesh(bowl, br, dx, 0, dz, g); mesh(new THREE.SphereGeometry(0.07, 10, 6), flat(col, 0.5), dx, 0.045, dz, g, { cast: false }).scale.set(1, 0.35, 1); });
  [[-0.42, 0.2], [-0.33, 0.33], [0.44, 0.26]].forEach(([dx, dz], i) => mesh(new THREE.SphereGeometry(0.045, 10, 8), flat(i < 2 ? "#e8861c" : "#f5d28a", 0.5), dx, 0.03, dz, g));
  return g;
}

// ---------------------------------------------------------------- a small gold crown (origin at its base), a thin puddle, and the bare-gold look steps
export function crownProp(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g); g.scale.setScalar(s);
  const au = pbr(null, 1, "#ffc83a", 0.22, { metalness: 0.9, envMapIntensity: 1.4, emissive: "#6a4208", emissiveIntensity: 0.3 });
  mesh(new THREE.CylinderGeometry(0.14, 0.12, 0.08, 20, 1, true), au, 0, 0.04, 0, g, { cast: false });
  for (let i = 0; i < 5; i++) { const a = (i / 5) * 6.283; mesh(new THREE.ConeGeometry(0.035, 0.17, 6), au, Math.cos(a) * 0.12, 0.16, Math.sin(a) * 0.12, g, { cast: false }); }
  mesh(new THREE.SphereGeometry(0.025, 8, 6), new THREE.MeshStandardMaterial({ color: "#e01c3a", roughness: 0.1, emissive: "#7a0010", emissiveIntensity: 0.6 }), 0, 0.045, 0.125, g, { cast: false });
  return g;
}
export function puddle(parent, x, y, z, r = 0.5) {
  const m = mesh(new THREE.CircleGeometry(r, 28), new THREE.MeshStandardMaterial({ color: "#8fc8f0", roughness: 0.04, metalness: 0.2, transparent: true, opacity: 0, depthWrite: false }), x, y, z, parent, { rx: -Math.PI / 2, cast: false });
  m.scale.set(1.3, 0.8, 1);
  return m;
}
