// FRAME_PROPS READY
// Shared dressing of the present-day veranda (set veranda_today, floor top y = 0.5) for the whole film, keyed by scene id,
// so frameA.js and frameB.js show ONE continuous Wednesday evening: dusk -> lamp-lighting -> night.
//
//   jhoti(c, sceneId)  -> Group  Mili's rice-paste lotus on the floor. g.userData: centre [x,y,z], r, setStage(s) (s 0..3), stage
//   mana(c, sceneId)   -> Group  low measure on its stool beside Aja. g.userData: top [x,y,z] (rim centre), setFill(f) (f 0..1), fill
//   lamps(c, sceneId)  -> { main, tulsi, moth, ignite(k) }  evening lamp (lit from S306, ignite(k) lights it inside S215), tulsi lamp (lit from S324)
//   books(c, sceneId)  -> { translation, bundle, red, pot }  Groups, null before they exist (red from S326, pot from S214).
//                         translation / red have g.userData.open(k) (0 closed .. 1 open flat); every group is placed at a resting spot
//   light(sceneId)     -> light preset object for the shot def's `light:` field (blended dusk -> night by scene order)
//   fillI(sceneId)     -> number for the shot def's `fillI:`
//   tray(c)            -> Group  wicker tray of fresh paddy ears (not placed: set its position yourself)
//   dress(c, sceneId)  -> { jhoti, mana, lamps, books }  all of the above in one call
//   vshot(sceneId, o)  -> shot def: veranda() with this light and dressing. o = { camera, make?(c), run({aja, mili, c, u, lt, t, props, ...make()}) },
//                         props = dress(c, sceneId)
//   FP                 -> fixed positions (jhoti centre, stool, bench top, ajaX) and sceneNum(id). vshot seats Aja at FP.ajaX = -0.95
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { P, F, cam } from "./lib.js";
import { veranda } from "./common.js";
import { mesh, box, cyl, flat, pbr, gold, lamp, glow, PRESETS, mixPreset, clamp, lerp, rnd } from "../world/kit.js";

const FLOOR = 0.5, BENCH_TOP = 0.85;
export const FP = {
  floor: FLOOR,
  jhoti: { x: 0.3, z: -0.02, r: 0.62 },       // centre of the lotus, floor in front of Mili toward the lens
  stool: { x: -0.4, z: -0.66, top: 0.84 },     // mana stool, between Aja's bench end and Mili
  mana: { x: -0.52 },                         // mana centre x on the stool top
  lamp: { x: -0.22 },                         // evening lamp x on the stool top
  tulsi: [3.6, 1.04, 2.62],                   // the set's own lamp d1 on the tulsi chaura
  benchTop: BENCH_TOP,
  ajaX: -0.95,                                // Aja's seat on the bench in every vshot (veranda() default is -1.2)
};
export const sceneNum = (id) => parseInt(String(id).replace(/^S/i, ""), 10);
// piecewise linear table [[sceneNumber, value], ...]
const interp = (tab, n) => {
  if (n <= tab[0][0]) return tab[0][1];
  for (let i = 1; i < tab.length; i++) if (n <= tab[i][0]) return lerp(tab[i - 1][1], tab[i][1], (n - tab[i - 1][0]) / (tab[i][0] - tab[i - 1][0]));
  return tab[tab.length - 1][1];
};

// ---------------------------------------------------------------- light (copy of the LIGHT table in shots/common.js, blended)
const SET_OVERRIDE = { sun: "#ffd9a0", dir: [0.55, 0.5, 0.65], horizon: "#ffd9ae", fog: "#e9cdb0" };   // veranda_today preset_override
const EVENING = { ...PRESETS.day, ...SET_OVERRIDE, zenith: "#35508f", sun: "#ffbe86", dir: [0.7, 0.4, 0.6], horizon: "#ffb783", fog: "#b99aa8", clouds: 0.5, hemiS: "#c2cdf5", fill: "#fff0e4" };
const NIGHT = { ...PRESETS.day, ...SET_OVERRIDE, zenith: "#070d2a", horizon: "#27477a", ground: "#101626", sun: "#a9c0ff", sunI: 1.5, hemiS: "#6a86c0", hemiG: "#2c2430", fog: "#1f3358", stars: 1, clouds: 0.2, disc: "#eef4ff", env: 0.14, tint: "#c3d0f4", dir: [0.55, 0.6, 0.6] };
// how far the evening has gone: 0 dusk .. 1 night. Dusk before S214, lamp-lighting S214-S306, night from S306 (settled by S324).
const DEEPEN = [[0, 0], [119, 0.1], [123, 0.14], [206, 0.22], [213, 0.3], [214, 0.4], [215, 0.46], [305, 0.74], [306, 0.86], [324, 1], [10000, 1]];
export const nightness = (sceneId) => interp(DEEPEN, sceneNum(sceneId));
export function light(sceneId) { return mixPreset(EVENING, NIGHT, nightness(sceneId)); }
export const fillI = (sceneId) => lerp(1.0, 0.75, nightness(sceneId));

// ---------------------------------------------------------------- jhoti (rice-paste lotus on the floor)
// stage: 0 nothing .. 1 inner ring of 8 petals .. 2 second ring of 8 .. 3 centre, dots, footprints, bright
const JHOTI = [[0, 0.2], [3, 0.24], [4, 0.3], [110, 0.42], [118, 0.52], [123, 0.62], [206, 0.85], [214, 1.0], [324, 2.0], [600, 2.4], [601, 3.0], [10000, 3.0]];
export const jhotiStage = (sceneId) => interp(JHOTI, sceneNum(sceneId));
function petalGeo(L, W) {
  const s = new THREE.Shape(); s.moveTo(0, 0); s.quadraticCurveTo(W, L * 0.5, 0, L); s.quadraticCurveTo(-W, L * 0.5, 0, 0);
  return new THREE.ShapeGeometry(s, 10).rotateX(-Math.PI / 2);       // lies flat, tip toward local -z, faces up
}
export function jhoti(c, sceneId) {
  const g = new THREE.Group(), { x, z } = FP.jhoti, y = FLOOR + 0.004;
  g.position.set(x, y, z); c.add(g);
  const mat = new THREE.MeshStandardMaterial({ color: "#f6f0de", roughness: 0.95, emissive: "#fff2d0", emissiveIntensity: 0.05, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  const add = (geo, px, py, pz, ry = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(px, py, pz); m.rotation.y = ry; m.receiveShadow = true; g.add(m); return m; };
  const ring = (n, r0, L, W, off, lift) => {
    const geo = petalGeo(L, W), out = [];
    for (let i = 0; i < n; i++) { const a = off + (i / n) * Math.PI * 2; out.push(add(geo, -Math.sin(a) * r0, lift, -Math.cos(a) * r0, a)); }
    return out;
  };
  const inner = ring(8, 0.05, 0.26, 0.2, -Math.PI / 2, 0), outer = ring(8, 0.29, 0.31, 0.24, -Math.PI / 2 + Math.PI / 8, 0.0012);   // petal 0 points toward Mili (+x)
  const centre = add(new THREE.CircleGeometry(0.04, 18).rotateX(-Math.PI / 2), 0, 0.0006, 0);
  const dots = []; const dotGeo = new THREE.CircleGeometry(0.02, 8).rotateX(-Math.PI / 2);
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2, dx = -Math.sin(a) * 0.68, dz = -Math.cos(a) * 0.68, wx = x + dx, wz = z + dz;
    if (wx > FP.stool.x - 0.5 && wx < FP.stool.x + 0.5 && wz > FP.stool.z - 0.35 && wz < FP.stool.z + 0.35) continue;   // not under the stool legs
    dots.push(add(dotGeo, dx, 0.0008, dz));
  }
  // Lakshmi's two small footprints walking in from the lens side
  const foot = [];
  for (const sx of [-0.075, 0.075]) {
    foot.push(add(new THREE.CircleGeometry(0.036, 12).rotateX(-Math.PI / 2).scale(0.75, 1, 1.5), sx, 0.0008, 0.72));
    for (let k = 0; k < 5; k++) foot.push(add(new THREE.CircleGeometry(0.0095, 6).rotateX(-Math.PI / 2), sx + (k - 2) * 0.0145 * 0.9, 0.0008, 0.72 - 0.075 - Math.abs(k - 2) * 0.004));
  }
  // the bowl of white rice paste Mili draws with: clay bowl, white surface (stays beside the lotus until it is finished)
  const bowlG = new THREE.Group(); bowlG.position.set(0.62, 0.0, 0.5); g.add(bowlG);
  mesh(new THREE.LatheGeometry([[0, 0.002], [0.055, 0.002], [0.08, 0.045], [0.095, 0.075], [0.087, 0.078], [0.07, 0.05], [0.0, 0.016]].map(([a, b]) => new THREE.Vector2(a, b)), 20), flat("#b5552f", 0.7), 0, 0, 0, bowlG, { cast: false }).material.side = THREE.DoubleSide;
  mesh(new THREE.CircleGeometry(0.072, 18).rotateX(-Math.PI / 2), mat, 0, 0.058, 0, bowlG, { cast: false });
  g.userData = {
    centre: [x, y, z], r: FP.jhoti.r, stage: 0, bowl: bowlG,
    setStage(s) {
      g.userData.stage = s;
      inner.forEach((m, i) => { const k = clamp(s * 8 - i); m.visible = k > 0.02; m.scale.set(Math.pow(k, 0.6), 1, k); });
      outer.forEach((m, i) => { const k = clamp((s - 1) * 8 - i); m.visible = k > 0.02; m.scale.set(Math.pow(k, 0.6), 1, k); });
      const e = clamp(s - 2); centre.visible = s > 2.02; centre.scale.setScalar(clamp((s - 2.02) * 10));
      dots.forEach((m, i) => { m.visible = e > 0.1 && i < (e - 0.1) / 0.5 * dots.length; });
      foot.forEach((m) => { m.visible = s > 2.5; });
      mat.emissiveIntensity = 0.05 + 0.3 * e; mat.color.set(e > 0.5 ? "#fffaf0" : "#f6f0de");
      bowlG.visible = s < 2.2;
    },
  };
  g.userData.setStage(jhotiStage(sceneId));
  return g;
}

// ---------------------------------------------------------------- paddy ears
let earGeoCache = null;
function earGeometry() {
  if (earGeoCache) return earGeoCache;
  const parts = [], col = (geo, hex) => { const k = new THREE.Color(hex), n = geo.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) k.toArray(a, i * 3); geo.setAttribute("color", new THREE.BufferAttribute(a, 3)); return geo; };
  parts.push(col(new THREE.CylinderGeometry(0.0042, 0.0062, 0.27, 5).translate(0, 0.135, 0), "#a9a43c"));
  for (let i = 0; i < 11; i++) {          // the head: grains along a curve that droops to one side
    const t = i / 10, a = 1.35 * t;
    const px = 0.085 * (1 - Math.cos(a)) * 1.0, py = 0.27 + 0.09 * Math.sin(a);
    const gr = new THREE.SphereGeometry(0.0105, 6, 4).scale(0.6, 1.8, 0.6).rotateZ(-a * 0.8);
    parts.push(col(gr.translate(px + (i % 2 ? 0.007 : -0.002), py, i % 2 ? 0.006 : -0.006), i % 3 ? "#e3b53a" : "#d29d2c"));
  }
  earGeoCache = mergeGeometries(parts);
  return earGeoCache;
}
const earMat = () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7 });
function ear(parent, mat, x, y, z, lean, yaw, s = 1) {
  const m = new THREE.Mesh(earGeometry(), mat); m.position.set(x, y, z); m.rotation.set(0, yaw, 0); m.rotateZ(lean); m.scale.setScalar(s); m.castShadow = false; parent.add(m); return m;
}
const grainTex = (() => { let t = null; return () => {
  if (t) return t;
  const cv = document.createElement("canvas"); cv.width = cv.height = 256; const x = cv.getContext("2d"); x.fillStyle = "#c99a30"; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1400; i++) { x.fillStyle = ["#e8bd45", "#b98625", "#d9a93a", "#f0cf6a"][i % 4]; x.save(); x.translate(rnd(i, 1) * 256, rnd(i, 2) * 256); x.rotate(rnd(i, 3) * 6.28); x.beginPath(); x.ellipse(0, 0, 4.5, 2, 0, 0, 7); x.fill(); x.restore(); }
  t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}; })();

// ---------------------------------------------------------------- mana on its stool
const MANA = [[0, 0], [4, 0], [5, 0.12], [121, 0.5], [206, 0.62], [214, 0.7], [324, 0.82], [600, 0.9], [601, 1.0], [10000, 1.0]];
export const manaFill = (sceneId) => interp(MANA, sceneNum(sceneId));
const MH = 0.15, MR0 = 0.12, MR1 = 0.17, WALL = 0.012;       // height, bottom radius, rim radius
export function mana(c, sceneId) {
  const { x: sx, z: sz, top } = FP.stool, g = new THREE.Group(); g.position.set(sx, top, sz); c.add(g);
  const wood = pbr("rough_wood", 1, "#8f5a2e", 0.8, { boost: 1.25 });
  box(0.62, 0.05, 0.38, wood, 0, -0.025, 0, g);
  for (const [lx, lz] of [[-0.26, -0.15], [0.26, -0.15], [-0.26, 0.15], [0.26, 0.15]]) box(0.05, top - FLOOR - 0.05, 0.05, wood, lx, -0.05 - (top - FLOOR - 0.05) / 2, lz, g);
  box(0.5, 0.03, 0.03, wood, 0, -0.2, 0.15, g);
  // the mana: a flared bamboo-and-wood measure, mouth wide enough to see grain inside
  const m = new THREE.Group(); m.position.set(FP.mana.x - sx, 0.002, 0); g.add(m);
  const prof = [[0, 0], [MR0 - 0.004, 0], [MR0, 0.008], [MR1, MH], [MR1 - WALL, MH], [MR0 - WALL, 0.02], [0, 0.02]].map(([a, b]) => new THREE.Vector2(a, b));
  const wall = new THREE.MeshStandardMaterial({ color: "#c9984a", roughness: 0.75, side: THREE.DoubleSide });
  mesh(new THREE.LatheGeometry(prof, 28), wall, 0, 0, 0, m);
  const rAt = (y) => lerp(MR0, MR1, y / MH);
  for (const y of [0.035, 0.085]) mesh(new THREE.TorusGeometry(rAt(y) + 0.002, 0.0055, 6, 28).rotateX(Math.PI / 2), flat("#6d4720", 0.8), 0, y, 0, m, { cast: false });
  mesh(new THREE.TorusGeometry(MR1 + 0.002, 0.009, 6, 28).rotateX(Math.PI / 2), flat("#b3242c", 0.8), 0, MH - 0.004, 0, m, { cast: false });    // red cloth band at the rim
  for (let i = 0; i < 3; i++) { const a = i * 2.1 + 0.4; mesh(new THREE.CircleGeometry(0.011, 8), flat("#d22a22", 0.7), Math.sin(a) * (rAt(0.06) + 0.003), 0.06, Math.cos(a) * (rAt(0.06) + 0.003), m, { cast: false }).rotation.y = a; }   // vermilion dots
  const grain = new THREE.MeshStandardMaterial({ map: grainTex(), roughness: 0.8 }); grain.map.repeat.set(1, 1);
  const dome = mesh(new THREE.SphereGeometry(1, 20, 8, 0, Math.PI * 2, 0, Math.PI / 2), grain, 0, 0, 0, m, { cast: false });
  const ears = [], emat = earMat();
  for (let i = 0; i < 16; i++) { const a = rnd(i, 4) * 6.28, rr = Math.sqrt(rnd(i, 5)) * 0.55; ears.push(ear(m, emat, Math.sin(a) * rr * 0.1, 0, Math.cos(a) * rr * 0.1, 0.1 + rnd(i, 6) * 0.5, a, 0.9 + rnd(i, 7) * 0.2)); }
  g.userData = {
    top: [FP.mana.x, top + 0.002 + MH, sz], fill: 0, mana: m,
    setFill(f) {
      g.userData.fill = f; const lvl = 0.018 + 0.125 * clamp(f), mound = 0.02 + 0.045 * clamp(f), r = rAt(lvl) - WALL * 0.6;
      dome.visible = f > 0.01; dome.position.y = lvl - 0.004; dome.scale.set(r, mound, r);
      const n = Math.floor(clamp(f) * 16 + 0.3);
      ears.forEach((e, i) => { e.visible = i < n; const a = rnd(i, 4) * 6.28, rr = Math.sqrt(rnd(i, 5)) * r * 0.62; e.position.set(Math.sin(a) * rr, lvl + mound * (1 - (rr / r) ** 2) * 0.9 - 0.004, Math.cos(a) * rr); });
    },
  };
  g.userData.setFill(manaFill(sceneId));
  return g;
}

// ---------------------------------------------------------------- tray of fresh paddy ears
export function tray(c) {
  const g = new THREE.Group(); c.add(g);
  const cane = new THREE.MeshStandardMaterial({ color: "#c79a50", roughness: 0.8, side: THREE.DoubleSide });
  mesh(new THREE.LatheGeometry([[0, 0], [0.24, 0], [0.3, 0.05], [0.292, 0.052], [0.236, 0.012], [0, 0.012]].map(([a, b]) => new THREE.Vector2(a, b)), 28), cane, 0, 0, 0, g);
  mesh(new THREE.TorusGeometry(0.3, 0.007, 5, 28).rotateX(Math.PI / 2), flat("#6d4720", 0.8), 0, 0.05, 0, g, { cast: false });
  const emat = earMat();
  for (let i = 0; i < 26; i++) {      // ears lying across each other, heads out toward the rim
    const a = rnd(i, 11) * 6.28, e = ear(g, emat, Math.sin(a) * 0.08 * rnd(i, 12), 0.02 + (i % 5) * 0.006, Math.cos(a) * 0.08 * rnd(i, 12), 0, a, 0.95);
    e.rotation.set(0, 0, 0); e.rotateY(a); e.rotateZ(Math.PI / 2 - 0.1);   // stalk lies flat, pointing along the heading
  }
  return g;
}

// ---------------------------------------------------------------- lamps
export function lamps(c, sceneId) {
  const n = sceneNum(sceneId), { x: sx, z: sz, top } = FP.stool;
  const main = lamp(c.root, FP.lamp.x, top + 0.002, sz, { s: 0.8, light: true, power: 4.5, seed: 7 });
  const pl = main.children.find((o) => o.isPointLight), flame = main.children[1], halo = main.children[2], base = main.userData.tick;
  main.userData.lit = n >= 306 ? 1 : 0;
  main.userData.tick = (t) => { base(t); const k = main.userData.lit; flame.visible = halo.visible = k > 0.02; flame.scale.multiplyScalar(k); halo.scale.multiplyScalar(k); if (pl) pl.intensity *= k; };
  main.userData.tick(0);
  // the set's own unlit tulsi lamp (d1): flame and halo only when lit, plus a real light on the chaura
  let d1 = null; c.set.root.traverse((o) => { if (!d1 && o.userData.tick && Math.abs(o.position.x - FP.tulsi[0]) < 0.01 && Math.abs(o.position.z - FP.tulsi[2]) < 0.01) d1 = o; });
  const tul = new THREE.Group(); tul.position.set(FP.tulsi[0], FP.tulsi[1] + 0.2, FP.tulsi[2]); c.add(tul);
  const tpl = new THREE.PointLight("#ffa44a", 0, 9, 1.8); tul.add(tpl);
  tul.userData.lit = n >= 324 ? 1 : 0;
  tul.userData.tick = (t) => {
    const k = tul.userData.lit; tpl.intensity = 3.2 * k * (0.82 + 0.2 * Math.sin(t * 13 + 3) + 0.08 * Math.sin(t * 29));
    if (d1) { d1.children[1].visible = d1.children[2].visible = k > 0.02; }
  };
  tul.userData.tick(0);
  // a moth circling the evening flame
  const moth = new THREE.Group(); c.add(moth);
  const wm = new THREE.MeshBasicMaterial({ color: "#efe6cf", side: THREE.DoubleSide });
  const wing = (sgn) => { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.022, 0.014).translate(sgn * 0.011, 0, 0), wm); moth.add(w); return w; };
  const wl = wing(-1), wr = wing(1);
  moth.userData.tick = (t) => {
    const k = main.userData.lit; moth.visible = k > 0.5;
    const a = t * 2.3 + 1, fl = Math.sin(t * 46) * 0.9;
    moth.position.set(main.position.x + Math.cos(a) * 0.15, main.position.y + 0.3 + 0.06 * Math.sin(t * 3.1) + 0.03 * Math.sin(a * 2), main.position.z + Math.sin(a) * 0.1);
    moth.rotation.set(0.3, -a, 0); wl.rotation.z = fl; wr.rotation.z = -fl;
  };
  moth.userData.tick(0);
  return { main, tulsi: tul, moth, ignite(k) { main.userData.lit = k; } };
}

// ---------------------------------------------------------------- books and the prasad pot (all cloth-wrapped or blank: no readable text)
const pageTex = (() => { let t = null; return () => {
  if (t) return t;
  const cv = document.createElement("canvas"); cv.width = 256; cv.height = 360; const x = cv.getContext("2d"); x.fillStyle = "#efe4c6"; x.fillRect(0, 0, 256, 360);
  x.strokeStyle = "rgba(120,96,60,0.28)"; x.lineWidth = 3; for (let i = 0; i < 17; i++) { x.beginPath(); x.moveTo(26 + rnd(i, 9) * 8, 40 + i * 17); x.lineTo(210 - rnd(i, 10) * 70, 40 + i * 17 + rnd(i, 3) * 3); x.stroke(); }   // worn marks, no letters
  t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}; })();
// a hinged book lying flat, spine along z at x = 0. userData.open(k): 0 closed (left half folded over) .. 1 flat open
function bookGroup({ w = 0.155, d = 0.215, thick = 0.032, cover = "#b88a3e", cord = "#b3242c", bandW = 0.03 } = {}) {
  const root = new THREE.Group(), hinge = thick + 0.012;
  const cm = flat(cover, 0.85), edge = flat("#b8a77f", 0.95), pm = new THREE.MeshStandardMaterial({ map: pageTex(), color: "#b9a77f", roughness: 0.95 });
  const half = (sgn) => {
    const h = new THREE.Group();
    box(w, 0.008, d, cm, sgn * w / 2, 0.004, 0, h);
    const pages = new THREE.Mesh(new THREE.BoxGeometry(w - 0.01, thick, d - 0.012), [edge, edge, pm, edge, edge, edge]); pages.position.set(sgn * (w / 2 - 0.002), 0.008 + thick / 2, 0); pages.castShadow = true; h.add(pages);
    return h;
  };
  const right = half(1); root.add(right);
  const leftPivot = new THREE.Group(); leftPivot.position.set(0, hinge, 0); root.add(leftPivot);
  const left = half(-1); left.position.y = -hinge; leftPivot.add(left);
  box(0.02, hinge, d, cm, 0, hinge / 2, 0, root);                                 // spine
  const band = new THREE.Group(); root.add(band);                                  // cloth tie around the closed book
  box(bandW, hinge * 2 + 0.014, 0.008, flat(cord, 0.8), 0, hinge, d / 2 + 0.002, band); box(bandW, hinge * 2 + 0.014, 0.008, flat(cord, 0.8), 0, hinge, -d / 2 - 0.002, band);
  root.userData.open = (k) => { leftPivot.rotation.z = -Math.PI * (1 - clamp(k)) * 0.999 + 0.0; band.visible = k < 0.05; };
  root.userData.open(0);
  return root;
}
function bundleGroup() {
  const g = new THREE.Group(), leaf = flat("#d9bb78", 0.9), wood = pbr("rough_wood", 1, "#7a4a28", 0.8, { boost: 1.2 }), cloth = flat("#c24a2a", 0.85);
  for (let i = 0; i < 7; i++) box(0.5, 0.006, 0.05, leaf, 0, 0.022 + i * 0.0072, (i % 2) * 0.002, g);
  box(0.53, 0.016, 0.058, wood, 0, 0.008, 0, g); box(0.53, 0.016, 0.058, wood, 0, 0.022 + 7 * 0.0072 + 0.004, 0, g);
  box(0.2, 0.082, 0.07, cloth, 0, 0.044, 0, g);                                    // the wrapping cloth
  box(0.2, 0.012, 0.074, flat("#e8d8a8", 0.8), 0, 0.044, 0, g);                    // pale cord band
  mesh(new THREE.SphereGeometry(0.014, 8, 6), flat("#e8d8a8", 0.8), 0.04, 0.09, 0.0, g);   // the knot
  box(0.05, 0.005, 0.008, flat("#e8d8a8", 0.8), 0.07, 0.09, 0.012, g).rotation.y = 0.5;
  return g;
}
function potGroup() {
  const g = new THREE.Group(), clay = new THREE.MeshStandardMaterial({ color: "#b5552f", roughness: 0.75, side: THREE.DoubleSide });
  mesh(new THREE.LatheGeometry([[0, 0.002], [0.07, 0.002], [0.105, 0.04], [0.125, 0.11], [0.108, 0.19], [0.078, 0.225], [0.082, 0.245], [0.07, 0.245]].map(([a, b]) => new THREE.Vector2(a, b)), 22), clay, 0, 0, 0, g);
  mesh(new THREE.LatheGeometry([[0, 0.292], [0.05, 0.285], [0.1, 0.262], [0.125, 0.232], [0.122, 0.222], [0.095, 0.246], [0, 0.262]].map(([a, b]) => new THREE.Vector2(a, b)), 20), flat("#3f8a37", 0.7, { side: THREE.DoubleSide }), 0, 0, 0, g, { cast: false });     // plantain leaf draped over the mouth
  mesh(new THREE.TorusGeometry(0.083, 0.004, 5, 20).rotateX(Math.PI / 2), flat("#efe0b4", 0.8), 0, 0.236, 0, g, { cast: false });                  // thread round the neck
  return g;
}
function flowerOn(parent, x, y, z) {   // a marigold pressed in the pages, one edge showing
  const f = new THREE.Group(); f.position.set(x, y, z); parent.add(f);
  for (let i = 0; i < 8; i++) { const a = (i / 8) * 6.28; mesh(new THREE.CircleGeometry(0.011, 6), flat(i % 2 ? "#ff9a1f" : "#ffb52e", 0.7, { side: THREE.DoubleSide }), Math.sin(a) * 0.012, 0, Math.cos(a) * 0.012, f, { cast: false }).rotation.x = -Math.PI / 2; }
  mesh(new THREE.CircleGeometry(0.008, 8), flat("#c25a10", 0.7), 0, 0.001, 0, f, { cast: false }).rotation.x = -Math.PI / 2;
  return f;
}
export function books(c, sceneId) {
  const n = sceneNum(sceneId), out = { translation: null, bundle: null, red: null, pot: null };
  out.translation = c.add(bookGroup({ cover: "#b88a3e" })); out.translation.userData.open(0);
  out.translation.position.set(-1.9, BENCH_TOP + 0.002, -1.5); out.translation.rotation.y = -0.25;
  out.bundle = c.add(bundleGroup()); out.bundle.position.set(-0.5, BENCH_TOP + 0.002, -1.3); out.bundle.rotation.y = 0.45;
  if (n >= 326) {
    out.red = c.add(bookGroup({ w: 0.13, d: 0.19, thick: 0.014, cover: "#a31d1d", cord: "#e8c24a" })); out.red.userData.open(0);
    flowerOn(out.red, 0.07, 0.04, 0.0);
    out.red.position.set(-1.5, BENCH_TOP + 0.002, -1.2); out.red.rotation.y = -0.2;
  }
  if (n >= 214) { out.pot = c.add(potGroup()); out.pot.position.set(-0.5, FLOOR + 0.002, -0.12); }
  return out;
}

export function dress(c, sceneId) { return { jhoti: jhoti(c, sceneId), mana: mana(c, sceneId), lamps: lamps(c, sceneId), books: books(c, sceneId) }; }

// veranda() with this film's light and dressing. run gets props = dress(c, sceneId)
export function vshot(sceneId, o) {
  // Aja sits at x = AJA_X on the bench (veranda() seats him at -1.2): the mana on the stool is then within his reach
  const run = (a) => { a.aja.position.x = FP.ajaX; o.run(a); };
  const d = veranda({ time: "evening", camera: o.camera, make: (c) => ({ props: dress(c, sceneId), ...(o.make?.(c) || {}) }), run });
  return { ...d, light: light(sceneId), fillI: fillI(sceneId) };
}
