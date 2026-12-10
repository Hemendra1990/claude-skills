// Helpers for the second half of Part 3 on the forecourt (agent "court3"): the rest-porch, mats, lamp, pots, light states.
// Named exports only (this is not a story file).
import * as THREE from "three";
import { P, F, facing, rnd, clamp, lerp, smooth } from "./lib.js";
import { mesh, box, cyl, flat, pbr, glow, mixPreset, PRESETS } from "../world/kit.js";
import { part, ball, limb, capsule, rod, cone, solid } from "../world/alive.js";
import { potGeo, potMat, lidGeo } from "../sets/temple_kitchen.js";
import { clothBundle } from "./props_extra.js";
import { LOOKS } from "../cast/looks.js";

export { P, F, rnd, clamp, lerp, smooth };

// ------------------------------------------------------------------ where things are (world metres, puri_courtyard)
// the rest-porch stands on the left of the forecourt, its open front facing the Lion Gate (toward -z)
export const PO = { x0: -9.4, x1: -3.4, cx: -6.4, zF: -2.4, zB: 2.2, top: 0.32, stepTop: 0.2, stepZ: -2.95, wallZ: 2.15, roofY: 3.7, pillarZ: -1.5 };
export const SPOT = { prayer: [-6.9, 0, -4.35], mid: [0, 0, -4.6] };      // the open paving where Shandilya prays; centre of the vision

// ------------------------------------------------------------------ the cast: the library looks, floor-seated copies keep the same colours
export const LK = {
  shandilya: LOOKS.shandilya,
  wife: { ...LOOKS.shandilya_wife, topC: "#C4262E", lowerC: "#2E5FB0", trim: "#E8C86A" },   // the red-and-blue saree of kitchen.js
  son: LOOKS.shandilya_son,
  attendant: LOOKS.folkA,
};
export const onFloor = (look, seat = 50) => ({ ...look, seat });

// ------------------------------------------------------------------ materials shared with the set (same stone, same reds)
const stone2 = () => pbr("large_sandstone_blocks", [1, 1], "#f2b684", 0.95, { boost: 2.1 });
const stone = () => pbr("large_sandstone_blocks", [8, 2], "#ffdfae", 0.95, { boost: 2.35 });
const red = () => flat("#b3352a"), white = () => flat("#fbf1dc");
const wood = () => pbr("rough_wood", [1, 2], "#8c3b22", 0.7, { boost: 1.3 });

// ------------------------------------------------------------------ the rest-porch: low plinth, step, four pillars, plastered back wall, hip roof
export function restPorch(c, { dim = 1 } = {}) {
  // same look as the rest-porch of kitchen.js (S309-S311): sandstone plinth with a red foot, cream back wall with a red band,
  // thick brown pillars on stone feet, red and brown roof slabs, gold mat, the family's bundles. Mine opens toward the Lion Gate.
  const g = new THREE.Group(); c.add(g);
  const W = PO.x1 - PO.x0, D = PO.zB - PO.zF, cz = (PO.zF + PO.zB) / 2, fy = PO.top;
  const kstone = pbr("large_sandstone_blocks", [2, 1], "#ffe6c0", 0.95, { boost: 1.6 }), kred = flat("#b3352a"), cream = flat(new THREE.Color("#f1e2c4").multiplyScalar(dim).getStyle(), 0.9), kwood = flat("#6a3a1c", 0.8);
  box(W + 0.6, fy, D + 0.4, kstone, PO.cx, fy / 2, cz, g); box(W + 0.7, 0.06, D + 0.5, kred, PO.cx, 0.1, cz, g);
  box(W + 0.4, PO.stepTop, 0.5, kstone, PO.cx, PO.stepTop / 2, PO.stepZ, g);
  box(W + 0.4, 0.05, 0.54, kred, PO.cx, 0.08, PO.stepZ, g);
  box(W, 3.9, 0.3, cream, PO.cx, 1.95 + fy, PO.wallZ + 0.12, g); box(W, 0.35, 0.34, kred, PO.cx, 0.9 + fy, PO.wallZ + 0.12, g);
  for (const px of [-9.1, -3.7]) {
    cyl(0.2, 0.24, PO.roofY - fy - 0.2, kwood, px, fy + (PO.roofY - fy - 0.2) / 2, PO.pillarZ, g); box(0.6, 0.25, 0.6, kstone, px, fy + 0.12, PO.pillarZ, g);
  }
  box(W + 0.6, 0.28, D + 0.8, kred, PO.cx, PO.roofY + 0.06, cz, g); box(W + 1, 0.2, D + 1.1, flat("#7a3a22", 0.9), PO.cx, PO.roofY + 0.3, cz, g);
  // the family's bundles and a water jar against the back wall
  const bundleX = [-8.7, -8.3, -4.2, -3.8];
  bundleX.forEach((x, i) => { const bd = clothBundle(g, 2.4 - (i % 2) * 0.3, ["#c4262e", "#e8c25a", "#2f58a8", "#c4262e"][i]); bd.position.set(x, fy, PO.wallZ - 0.32 - (i % 2) * 0.18); bd.rotation.y = i * 1.3; });
  cyl(0.2, 0.15, 0.5, flat("#b46a38", 0.7), -3.6, fy + 0.25, PO.wallZ - 0.5, g);
  return { group: g, eaveY: PO.roofY, eaveZ: cz - D / 2 - 0.4 };
}

// ------------------------------------------------------------------ reed mat (top at y + 0.022); w along x, d along z
let matMat = null;
export function reedMat(parent, x, y, z, { w = 1.95, d = 0.82, ry = 0, color = "#d9b45a", border = "#c49a40" } = {}) {
  if (!matMat) {
    const cv = document.createElement("canvas"); cv.width = 256; cv.height = 192; const g = cv.getContext("2d");
    g.fillStyle = color; g.fillRect(0, 0, 256, 192);
    for (let i = 0; i < 48; i++) { g.fillStyle = i % 2 ? "rgba(255,240,200,0.28)" : "rgba(120,80,30,0.2)"; g.fillRect(0, i * 4, 256, 2); }
    for (let i = 0; i < 64; i++) { g.fillStyle = i % 2 ? "rgba(120,80,30,0.14)" : "rgba(255,240,200,0.12)"; g.fillRect(i * 4, 0, 2, 192); }
    g.strokeStyle = border; g.lineWidth = 14; g.strokeRect(7, 7, 242, 178);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    matMat = new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 });
  }
  const m = box(w, 0.022, d, matMat, x, y + 0.011, z, parent, { cast: false }); m.rotation.y = ry; return m;
}

// ------------------------------------------------------------------ bodies on the floor
// A card turns about its feet; to lie down (or sit up) about the hip, the feet are moved so the hip stays put.
// hip = world point under the hip, phi = roll of the card in its plane (0 upright, +PI/2 lying head to screen-left, -PI/2 head to screen-right).
const hipM = (a, legs = "stand") => (legs === "sit" ? a.look.seat ?? a.look.legL * 0.62 : legs === "kneel" ? a.look.legL * 0.56 : a.look.legL) * a.unit;
export function atHip(c, a, hx, hy, hz, phi, legs = "stand") {
  const hu = hipM(a, legs); let px = hx, pz = hz;
  for (let i = 0; i < 3; i++) { const ang = Math.atan2(c.camera.position.x - px, c.camera.position.z - pz); px = hx + Math.cos(ang) * hu * Math.sin(phi); pz = hz - Math.sin(ang) * hu * Math.sin(phi); }
  a.at(px, hy - hu * Math.cos(phi), pz); a.card.rotation.z = phi;
  if (a.shadow) a.shadow.visible = Math.abs(phi) < 0.2;
  return a;
}
// lying on the back along the screen-horizontal with the hip at (hx, surface y, hz); dir -1: head to screen-left (use flip +1), dir +1: head to screen-right (flip -1).
// The hip rides a little above the surface (about half the body's thickness). Returns the flip to hand to a.set().
export function lieDown(c, a, hx, y, hz, dir = -1, { b = 0.13, roll = Math.PI / 2, legs = "stand" } = {}) {
  atHip(c, a, hx, y + b * a.look.height, hz, -dir * roll, legs);
  return -dir;
}
export function standUp(a) { a.card.rotation.z = 0; if (a.shadow) a.shadow.visible = true; return a; }
// sitting on the floor (hips just above it); the look must carry seat: 50
export function sitFloor(a, x, y, z) { standUp(a); a.at(x, y, z); if (a.shadow) { a.shadow.position.y = 0.012; a.shadow.visible = true; } return a; }
export function kneelOn(a, x, y, z) { standUp(a); a.at(x, y, z); if (a.shadow) a.shadow.position.y = 0.012; return a; }

// ------------------------------------------------------------------ a small brass diya: flame, halo and a flickering point light; set(k) 0..1 dims it, 0 puts it out
export function diya(c, x, y, z, { s = 0.5, power = 6, seed = 3 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); c.add(g);
  const brass = pbr(null, 1, "#e0a62e", 0.3, { metalness: 0.85, envMapIntensity: 1.2 });
  cyl(0.15 * s, 0.1 * s, 0.07 * s, brass, 0, 0.035 * s, 0, g);
  cyl(0.1 * s, 0.14 * s, 0.045 * s, brass, 0, 0.09 * s, 0, g);
  mesh(new THREE.SphereGeometry(0.075 * s, 10, 8), flat("#4a2a14", 0.5), 0, 0.1 * s, 0, g, { cast: false }).scale.y = 0.35;
  const fy = 0.2 * s, flame = mesh(new THREE.ConeGeometry(0.05 * s, 0.2 * s, 8), new THREE.MeshBasicMaterial({ color: "#ffd25a" }), 0, fy, 0, g, { cast: false });
  const core = mesh(new THREE.ConeGeometry(0.026 * s, 0.12 * s, 8), new THREE.MeshBasicMaterial({ color: "#fff3b0" }), 0, fy - 0.02 * s, 0, g, { cast: false });
  const halo = glow(g, 0, fy, 0, 1.2 * s, "#ffb050", 0.9);
  const pl = new THREE.PointLight("#ffa44a", power, 13, 1.7); pl.position.set(0, 0.5 * s + 0.12, 0); g.add(pl);
  let k = 1;
  const flick = (t) => 1 + 0.13 * Math.sin(t * 13 + seed) + 0.09 * Math.sin(t * 29 + seed * 3);
  const tick = (t) => {
    const f = flick(t), kk = k <= 0.001 ? 0 : k;
    flame.visible = core.visible = halo.visible = kk > 0; pl.visible = kk > 0;
    flame.scale.set(kk, kk * f, kk); core.scale.set(kk, kk * f, kk); halo.scale.setScalar(1.2 * s * kk * (0.92 + 0.12 * f)); pl.intensity = power * kk * (0.8 + 0.25 * f);
  };
  g.userData.tick = tick; tick(0);
  return { group: g, set(v) { k = clamp(v); tick(0); }, flame: new THREE.Vector3(x, y + fy, z), pos: g.position, light: pl };
}

// ------------------------------------------------------------------ the covered earthen pots of the prasad
export function lidPot(c, { s = 1, lid = true, steam = false } = {}) {
  const g = new THREE.Group(); c.add(g); g.scale.setScalar(s);
  mesh(potGeo(), potMat(), 0, 0, 0, g);
  const cover = new THREE.Group(); cover.position.y = 0.435 * 0.8; g.add(cover);
  mesh(lidGeo(), new THREE.MeshStandardMaterial({ color: "#c46a3a", roughness: 0.6 }), 0, 0, 0, cover);
  mesh(new THREE.SphereGeometry(0.035, 10, 8), flat("#8a4222"), 0, 0.045, 0, cover);
  cover.visible = lid;
  const aura = glow(g, 0, 0.35, 0, 2.2, "#ff5a2c", 0); aura.visible = false;
  return { group: g, lid: cover, lidTop: 0.435 * 0.8 * s + 0.05 * s, setGlow(k) { aura.visible = k > 0.01; aura.material.opacity = 0.9 * k; aura.scale.setScalar(2.3 * s * (0.9 + 0.1 * k)); }, aura };
}
export const POT_TOP = 0.435 * 0.8;

// banana-leaf plate with a mound of rice; origin on the surface under it
export function leafPlate(parent, x, y, z, { rice = 1, s = 1 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); parent.add(g);
  mesh(new THREE.LatheGeometry([[0.001, 0.004], [0.2, 0.006], [0.27, 0.02], [0.3, 0.035]].map(([a, b]) => new THREE.Vector2(a, b)), 22), new THREE.MeshStandardMaterial({ color: "#4f9f3c", roughness: 0.6, side: THREE.DoubleSide }), 0, 0, 0, g, { cast: false });
  const mound = mesh(new THREE.SphereGeometry(0.1, 14, 8), flat("#fffdf4", 0.7), -0.02, 0.018, 0, g, { cast: false });
  mound.scale.set(1.2 * rice, 0.5 * rice, 1 * rice); mound.visible = rice > 0.02;
  g.userData.rice = mound;
  return g;
}

// ------------------------------------------------------------------ small living things
// a crow perched at a roof edge, head turning to watch: base at the origin, facing +x
export function crowAt(parent, x, y, z, { s = 1, ry = 0 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; g.scale.setScalar(s); parent.add(g);
  const k = "#1a1820";
  const body = [part(ball(0.12), k, [0, 0.2, 0], [0, 0, 0.5], [1.5, 0.95, 0.9]), part(ball(0.07), k, [-0.2, 0.15, 0], [0, 0, 0.7], [1.6, 0.6, 0.8]), part(rod(0.012, 0.016, 0.16), "#2a2630", [-0.03, 0.06, 0.04]), part(rod(0.012, 0.016, 0.16), "#2a2630", [-0.03, 0.06, -0.04])];
  solid(body, g);
  const head = new THREE.Group(); head.position.set(0.12, 0.3, 0); g.add(head);
  solid([part(ball(0.075), k, [0.02, 0.02, 0], [0, 0, 0], [1, 1, 0.95]), part(cone(0.03, 0.14, 7), "#3a342c", [0.12, 0.0, 0], [0, 0, -Math.PI / 2]), part(ball(0.014, 6, 5), "#f4f0e6", [0.07, 0.05, 0.05]), part(ball(0.014, 6, 5), "#f4f0e6", [0.07, 0.05, -0.05])], head);
  g.userData.look = (t) => { head.rotation.y = 0.5 * Math.sin(t * 0.9) + 0.3 * Math.sin(t * 2.3); head.rotation.z = -0.12 + 0.1 * Math.sin(t * 1.7); };
  return g;
}

// a moth walking over a lid: p(t) is returned for the caller to drive
export function mothAt(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g); g.scale.setScalar(s);
  mesh(new THREE.SphereGeometry(0.012, 8, 6), flat("#6a5a48", 0.9), 0, 0.01, 0, g, { cast: false }).scale.set(1.8, 0.8, 0.8);
  const wings = [-1, 1].map((sd) => mesh(new THREE.CircleGeometry(0.02, 8), new THREE.MeshStandardMaterial({ color: "#d8c9a8", roughness: 0.9, side: THREE.DoubleSide }), 0, 0.012, sd * 0.012, g, { cast: false }));
  g.userData.flap = (t) => wings.forEach((w, i) => { w.rotation.x = Math.PI / 2 + (i ? -1 : 1) * (0.25 + 0.2 * Math.sin(t * 22)); });
  return g;
}

// a street dog, about 0.55 m at the shoulder, facing +x; head at the origin side. returns {g, set(runK, t)} with the leaf in its mouth when carrying
export function streetDog(parent, { s = 1, color = "#b98a4e", belly = "#f0dfc0" } = {}) {
  const g = new THREE.Group(); parent.add(g); g.scale.setScalar(s);
  const body = [part(capsule(0.12, 0.34, 12), color, [0, 0.42, 0], [0, 0, Math.PI / 2]), part(ball(0.13), belly, [0.18, 0.38, 0], [0, 0, 0], [0.9, 0.9, 0.9])];
  solid(body, g);
  const neck = new THREE.Group(); neck.position.set(0.3, 0.5, 0); g.add(neck);
  solid([limb([0, 0, 0], [0.1, 0.1, 0], 0.09, 0.07, color)], neck);
  const head = new THREE.Group(); head.position.set(0.12, 0.12, 0); neck.add(head);
  solid([part(ball(0.095), color, [0, 0, 0], [0, 0, 0], [1.05, 0.95, 0.9]), part(ball(0.06), belly, [0.1, -0.03, 0], [0, 0, 0], [1.3, 0.75, 0.8]), part(ball(0.022, 6, 5), "#1a1210", [0.17, -0.01, 0]),
    part(ball(0.014, 6, 5), "#1a1210", [0.07, 0.04, 0.06]), part(ball(0.014, 6, 5), "#1a1210", [0.07, 0.04, -0.06]), part(cone(0.04, 0.1, 6), "#6a4220", [-0.02, 0.1, 0.07], [0.3, 0, -0.5]), part(cone(0.04, 0.1, 6), "#6a4220", [-0.02, 0.1, -0.07], [-0.3, 0, -0.5])], head);
  const tail = new THREE.Group(); tail.position.set(-0.32, 0.5, 0); g.add(tail);
  solid([limb([0, 0, 0], [-0.14, 0.14, 0], 0.035, 0.018, color)], tail);
  const legs = [[0.2, 0.07], [0.2, -0.07], [-0.2, 0.07], [-0.2, -0.07]].map(([lx, lz]) => { const l = new THREE.Group(); l.position.set(lx, 0.36, lz); g.add(l); solid([limb([0, 0, 0], [0, -0.36, 0], 0.045, 0.03, color), part(ball(0.04), belly, [0.02, -0.36, 0], [0, 0, 0], [1.3, 0.6, 0.9])], l); return l; });
  const leaf = new THREE.Group(); head.add(leaf); leaf.position.set(0.17, -0.03, 0);
  mesh(new THREE.PlaneGeometry(0.34, 0.22), new THREE.MeshStandardMaterial({ color: "#4f9f3c", roughness: 0.6, side: THREE.DoubleSide }), 0, -0.04, 0, leaf, { rx: -Math.PI / 2, rz: 0.3 });
  mesh(new THREE.SphereGeometry(0.05, 8, 6), flat("#fffdf4", 0.7), 0, -0.02, 0, leaf, { cast: false }).scale.set(1.3, 0.5, 1);
  return {
    g, leaf,
    // gait 0..1 (0 standing, 1 running), phase in radians, carry shows the leaf
    pose(gait, phase, carry = true, look = 0) {
      legs.forEach((l, i) => { const ph = phase + (i === 1 || i === 2 ? Math.PI : 0); l.rotation.z = Math.sin(ph) * 0.7 * gait; });
      g.position.y = Math.abs(Math.sin(phase)) * 0.025 * gait;
      neck.rotation.z = -0.1 - 0.25 * gait * 0.3; head.rotation.y = look; tail.rotation.z = 0.4 * Math.sin(phase * 0.5) * (1 - gait) + 0.3 * gait; leaf.visible = carry;
    },
  };
}

// ------------------------------------------------------------------ grains: bright specks thrown from a point, landing on given spots; deterministic in u 0..1
export function grainStream(parent, n = 30) {
  const geo = new THREE.SphereGeometry(0.018, 6, 5), mat = new THREE.MeshBasicMaterial({ color: "#fffbe8", toneMapped: false });
  const im = new THREE.InstancedMesh(geo, mat, n); im.frustumCulled = false; parent.add(im);
  const halo = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.16, 0.16), new THREE.MeshBasicMaterial({ map: glowTex(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, color: "#ffd98a", toneMapped: false }), n); halo.frustumCulled = false; parent.add(halo);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), sc = new THREE.Vector3(), E = new THREE.Euler();
  return {
    // from: Vector3, spots: fn(i) -> Vector3 of where grain i lands; u: 0..1 flight; camera for the glints
    set(u, from, spots, camera, { arc = 0.35, spread = 0.25, stuck = 1 } = {}) {
      for (let i = 0; i < n; i++) {
        const to = spots(i), d = clamp((u - rnd(i, 11) * 0.22) / 0.62), e = d * d * (3 - 2 * d);
        p.lerpVectors(from, to, e); p.y += Math.sin(d * Math.PI) * arc * (0.6 + rnd(i, 3)); p.x += (rnd(i, 5) - 0.5) * spread * Math.sin(d * Math.PI); p.z += (rnd(i, 7) - 0.5) * spread * Math.sin(d * Math.PI);
        const live = d > 0 && (d < 1 || stuck > 0), sca = live ? 1 : 0;
        q.setFromEuler(E.set(i, i * 2, i * 3)); M.compose(p, q, sc.setScalar(sca * (0.8 + 0.6 * rnd(i, 9)))); im.setMatrixAt(i, M);
        const tw = 0.5 + 0.5 * Math.sin(u * 30 + i * 2.1);
        if (camera) q.copy(camera.quaternion);
        M.compose(p, q, sc.setScalar(sca * (d < 1 ? 0.5 + 0.5 * tw : 0.12 + 0.1 * tw))); halo.setMatrixAt(i, M);
      }
      im.instanceMatrix.needsUpdate = true; halo.instanceMatrix.needsUpdate = true;
    },
  };
}
let _glowTex = null;
function glowTex() {
  if (_glowTex) return _glowTex;
  const cv = document.createElement("canvas"); cv.width = cv.height = 64; const g = cv.getContext("2d");
  const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, "rgba(255,244,200,1)"); r.addColorStop(0.35, "rgba(255,210,120,0.5)"); r.addColorStop(1, "rgba(255,180,60,0)");
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  _glowTex = new THREE.CanvasTexture(cv); _glowTex.colorSpace = THREE.SRGBColorSpace; return _glowTex;
}

// ------------------------------------------------------------------ light states (merged over the day / dawn / night presets)
export const LT = {
  // white noon on the forecourt, sun behind the lens (the lens looks toward +z)
  noon: { sun: "#fff6e4", sunI: 3.3, dir: [0.22, 0.86, -0.46], tint: "#ffffff", hemiI: 1.15, fillI: 0.6, clouds: 0.3 },
  morning: { sun: "#ffe3b8", sunI: 3.1, dir: [0.5, 0.45, -0.7], tint: "#fff4e4", clouds: 0.35 },
  evening: { zenith: "#3a3a86", horizon: "#ffb25a", ground: "#8a5a3a", sun: "#ffa23a", sunI: 2.9, dir: [-0.7, 0.2, -0.5], tint: "#ffd9a8", fog: "#e0905a", hemiS: "#9a90d8", hemiI: 1.0, clouds: 0.5 },
  // the fever night: deep blue, one small warm lamp does the rest; cards are unlit, so the tint carries their light
  fever: { zenith: "#040820", horizon: "#1c2f5c", ground: "#0c1220", sun: "#8fa8ee", sunI: 1.1, dir: [0.35, 0.6, -0.6], hemiS: "#4a68a8", hemiG: "#1a1824", hemiI: 0.95, fog: "#14213f", near: 30, far: 330, clouds: 0.15, env: 0.1, tint: "#c3b6c6", fill: "#8a9ee0", fillI: 0.55, stars: 1, exposure: 1.0 },
  // the vision: a black dream-space. Sky, ground and fog are near black; the Lord's mane (a glow sprite and a red-gold point light) is the only light
  vision: { zenith: "#030103", horizon: "#12040a", ground: "#050102", sun: "#ff5a2c", sunI: 0.35, dir: [0.1, 0.35, 0.9], hemiS: "#7a1c14", hemiG: "#0c0204", hemiI: 0.22, fog: "#12040a", near: 8, far: 30, clouds: 0, env: 0.03, tint: "#ff9266", fill: "#ff5a38", fillI: 0.3, stars: 0, disc: "#000000", exposure: 1.0 },
  // grey dawn after the night
  greyDawn: { zenith: "#566690", horizon: "#c8bcc0", ground: "#6e6a6a", sun: "#cfd6ee", sunI: 1.6, dir: [0.4, 0.4, -0.7], hemiS: "#a8b6d8", hemiG: "#5a4a48", hemiI: 1.05, fog: "#a8a8b8", near: 40, far: 520, clouds: 0.5, env: 0.25, tint: "#e8e6ee", fill: "#c8d0ee", fillI: 0.7, stars: 0.05, exposure: 0.97 },
  dawn: { sun: "#ffc890", sunI: 2.5, dir: [0.55, 0.28, -0.7], tint: "#fff0dc", clouds: 0.4 },
};
// a complete preset (base preset name + overrides) and blends of two, set through c.set.preset_override inside run()
export const full = (base, over = {}) => ({ fill: "#ffe9d2", ...PRESETS[base], ...over });
export const blendLight = (a, b, k) => mixPreset(a, b, clamp(k));
export { mixPreset };

// ------------------------------------------------------------------ the black dream-space of the vision: the courtyard set is hidden, a dark glossy floor and rising embers remain
// Call hide() inside run() every frame (the engine shows the set again at the start of the next frame). set(t) moves the embers.
let _poolTex = null;
function poolTex() {
  if (_poolTex) return _poolTex;
  const cv = document.createElement("canvas"); cv.width = cv.height = 128; const g = cv.getContext("2d");
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, "rgba(255,120,50,0.55)"); r.addColorStop(0.45, "rgba(200,50,24,0.22)"); r.addColorStop(1, "rgba(120,20,10,0)");
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  _poolTex = new THREE.CanvasTexture(cv); _poolTex.colorSpace = THREE.SRGBColorSpace; return _poolTex;
}
export function darkSpace(c, { x = 0, z = -5, r = 22, poolR = 6, embers = 70 } = {}) {
  const floor = mesh(new THREE.CircleGeometry(r, 56), new THREE.MeshStandardMaterial({ color: "#240a0c", roughness: 0.45, metalness: 0.1 }), x, 0, z, c.root, { rx: -Math.PI / 2, cast: false });
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(poolR * 2, poolR * 2), new THREE.MeshBasicMaterial({ map: poolTex(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  pool.rotation.x = -Math.PI / 2; pool.position.set(x, 0.012, z); c.root.add(pool);
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(embers * 3), 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ map: glowTex(), color: "#ff8a3a", size: 0.2, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, sizeAttenuation: true }));
  pts.frustumCulled = false; c.root.add(pts);
  const pos = geo.attributes.position;
  return {
    floor, pool,
    hide() { c.set.root.visible = false; },
    set(t) {
      for (let i = 0; i < embers; i++) {
        const sp = 0.12 + 0.2 * rnd(i, 31), ph = rnd(i, 33) * 8 + t * sp, lift = ph % 8;
        pos.setXYZ(i, x + (rnd(i, 35) - 0.5) * 14 + 0.5 * Math.sin(t * 0.7 + i), 0.2 + lift * 0.6, z + (rnd(i, 37) - 0.5) * 12 + 0.4 * Math.cos(t * 0.5 + i));
      }
      pos.needsUpdate = true;
    },
  };
}

// ------------------------------------------------------------------ hands that go where the story says
// Moves one hand ("N" or "F") of a card to a world point by a few Newton steps on its two arm parameters (x, y of the arm array).
// setWith(arm) must call actor.set() with the pose built from that arm array (face, flip, t included); the last call leaves the actor posed.
// Returns the arm array. Pure function of its inputs, so it is safe inside run().
const _h = new THREE.Vector3(), _R = new THREE.Vector3();
export function reachHand(a, camera, side, to, arm0, setWith, iters = 2) {
  const p = a.position, ang = Math.atan2(camera.position.x - p.x, camera.position.z - p.z);
  _R.set(Math.cos(ang), 0, -Math.sin(ang));
  const read = (arm) => { setWith(arm); a.handPos(camera, side, _h); return [(_h.x - to.x) * _R.x + (_h.z - to.z) * _R.z, _h.y - to.y]; };
  let arm = arm0.slice();
  const d = 14;
  for (let i = 0; i < iters; i++) {
    const e0 = read(arm), ex = read([arm[0] + d, arm[1], ...arm.slice(2)]), ey = read([arm[0], arm[1] + d, ...arm.slice(2)]);
    const j00 = (ex[0] - e0[0]) / d, j10 = (ex[1] - e0[1]) / d, j01 = (ey[0] - e0[0]) / d, j11 = (ey[1] - e0[1]) / d, det = j00 * j11 - j01 * j10;
    if (Math.abs(det) < 1e-9) break;
    const dx = -(j11 * e0[0] - j01 * e0[1]) / det, dy = -(-j10 * e0[0] + j00 * e0[1]) / det;
    arm = [arm[0] + clamp(dx, -260, 260), arm[1] + clamp(dy, -260, 260), ...arm.slice(2)];
  }
  setWith(arm);
  return arm;
}
// a brass water pot (the family's lota)
export function brassPot(parent, x, y, z, { s = 1 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); parent.add(g);
  const brass = new THREE.MeshStandardMaterial({ color: "#e2ac3a", roughness: 0.32, metalness: 0.75, emissive: "#3a2208", emissiveIntensity: 0.5 });
  mesh(potGeo(), brass, 0, 0, 0, g);
  mesh(new THREE.TorusGeometry(0.2, 0.025, 8, 24), brass, 0, 0.43 * 0.8 + 0.01, 0, g, { rx: Math.PI / 2, cast: false });
  return g;
}
