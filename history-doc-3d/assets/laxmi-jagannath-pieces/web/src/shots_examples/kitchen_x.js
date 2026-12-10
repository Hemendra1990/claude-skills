// Helpers for the kitchen and courtyard shots of Part 3 (agent "kitchen"). Named exports only.
import * as THREE from "three";
import { P, F, walk, facing, rnd, clamp, lerp, smooth } from "./lib.js";
import { mesh, cyl, box, flat, pbr, gold, glow } from "../world/kit.js";
import { smoke, embers } from "../world/alive.js";
import { potGeo, potMat, lidGeo, KX, POT_H, stackTop, hearthPos } from "../sets/temple_kitchen.js";

export const shoulderY = (a) => (a.look.legL + a.look.torsoL) * a.unit;
// where a cook stands at a hearth: the side of the hearth that faces the middle, 0.78 m from the pot axis
export const cookSpot = (row, i, off = 0.78) => { const [hx, hz] = hearthPos(row, i); return [hx - Math.sign(hx) * off, 0, hz]; };
// a blend of two arms [x, y, kind, bend, prop, propAngle], prop angle included
export function armLerp(A, B, k) {
  const o = [lerp(A[0], B[0], k), lerp(A[1], B[1], k), k < 0.5 ? A[2] : B[2], A[3] ?? 1];
  if (A[4] || B[4]) { o[4] = A[4] || B[4]; o[5] = lerp(A[5] ?? 0, B[5] ?? 0, k); }
  return o;
}
export const ease = (a, b, x) => smooth(a, b, x);

// ------------------------------------------------------------ crowd of cooks at every hearth beyond the heroes
export function cookCrowd(c, { zNear = -4, zFar = -52, skip = [], keepOut = [] } = {}) {
  const A = [], B = [];
  for (let row = 0; row < 4; row++) for (let i = 0; i < KX.n; i++) {
    const [hx, hz] = hearthPos(row, i);
    if (hz > zNear || hz < zFar || skip.some(([r, j]) => r === row && j === i)) continue;
    const [x, , z] = cookSpot(row, i, 0.8), r = rnd(i * 5 + row, 17);
    if (keepOut.some(([kx, kz, kr]) => Math.hypot(x - kx, z - kz) < kr)) continue;
    (rnd(i + row * 3, 4) > 0.35 ? A : B).push({ x, y: 0, z: z + (rnd(i, row + 9) - 0.5) * 0.25, hx, mode: r < 0.5 ? "cheer" : r < 0.82 ? "stand" : "back" });
  }
  const mk = (kind, list) => c.crowd(kind, list, { height: 1.7 });
  const crowds = [mk("cook_young", A), mk("cook_old", B)];
  return {
    crowds,
    update(t) { for (const cr of crowds) cr.update(t, (m) => ({ flip: facing(c.camera, m.hx - m.x, 0) })); },
  };
}

// world direction the actor's card calls 'forward' (+x of the pose), given the camera
export function fwdVec(c, a, out = new THREE.Vector3()) { const p = a.position, ang = Math.atan2(c.camera.position.x - p.x, c.camera.position.z - p.z); return out.set(Math.cos(ang) * a.flip, 0, -Math.sin(ang) * a.flip); }
// arm poses for a cook at a 3-pot hearth (rim 1.31 m), standing 0.5 m from the pot axis; hand targets are units from the shoulder
export const STIR_ANG = Math.PI - 0.46;
export const stirArm = (w, y = 150) => [215 + 12 * Math.cos(w), y + 9 * Math.sin(w), "hold", 1, "ladle", STIR_ANG + 0.09 * Math.sin(w + 1)];

// ------------------------------------------------------------ props
export function potProp(c, s = 1) { const m = mesh(potGeo(), potMat(), 0, 0, 0, c.root); m.scale.setScalar(s); return m; }
export function lidProp(c) {
  const g = new THREE.Group(); c.add(g);
  mesh(lidGeo(), new THREE.MeshStandardMaterial({ color: "#e8a35c", roughness: 0.55, emissive: "#3a1a08", side: THREE.DoubleSide }), 0, 0, 0, g);
  mesh(new THREE.SphereGeometry(0.04, 10, 8), flat("#5a2a12"), 0, 0.045, 0, g);
  g.scale.setScalar(1.15);
  return g;
}
export function logProp(c, len = 0.7, r = 0.04) {
  const g = new THREE.Group(); c.add(g);
  mesh(new THREE.CylinderGeometry(r, r * 1.1, len, 8).rotateZ(Math.PI / 2), flat("#9a6a3a", 0.9), 0, 0, 0, g);
  return g;
}
export function woodBundle(c, n = 6, len = 0.62) {
  const g = new THREE.Group(); c.add(g);
  const wood = ["#9a6a3a", "#7a4a26", "#b27c44"].map((x) => flat(x, 0.9));
  for (let k = 0; k < n; k++) mesh(new THREE.CylinderGeometry(0.04, 0.045, len, 7).rotateZ(Math.PI / 2), wood[k % 3], (rnd(k, 1) - 0.5) * 0.05, ((k % 3) - 1) * 0.07 + Math.floor(k / 3) * 0.06, (rnd(k, 2) - 0.5) * 0.09, g);
  mesh(new THREE.TorusGeometry(0.1, 0.012, 6, 14), flat("#6a4a2a"), 0, 0.02, 0, g, { ry: Math.PI / 2 });
  return g;
}
// put a prop group on the hands of an actor (mid-point of the near and far hand), facing the lens
export function onHands(c, actor, group, lift = 0.0, tilt = 0) {
  const a = actor.handPos(c.camera, "N", new THREE.Vector3()), b = actor.handPos(c.camera, "F", new THREE.Vector3());
  group.position.copy(a).add(b).multiplyScalar(0.5); group.position.y += lift;
  const p = actor.position; group.rotation.set(0, Math.atan2(c.camera.position.x - p.x, c.camera.position.z - p.z), tilt);
}

// ------------------------------------------------------------ two cooks carry a pole with pots across the hall, side on to the lens
export function poleCarriers(c, { z = -2.05, x0 = -3.6, x1 = 4.0, pots = 2, ids = ["cook_young", "cook_old"], gap = 1.9, res = 0.8, covered = false, y = 0 } = {}) {
  const dir = Math.sign(x1 - x0), A = c.actor(ids[0], { res }), B = c.actor(ids[1], { res });   // A in front, B behind
  const g = new THREE.Group(); c.add(g);
  const pole = cyl(0.03, 0.03, 1, flat("#8a6a3a", 0.8), 0, 0, 0, g);
  const capM = flat("#f4ecd8", 0.9);
  const hung = Array.from({ length: pots }, () => ({ rope: cyl(0.008, 0.008, 1, flat("#6a4a2a"), 0, 0, 0, g), pot: mesh(potGeo(), potMat(), 0, 0, 0, g), cap: covered ? mesh(lidGeo(), capM, 0, 0, 0, g) : null }));
  hung.forEach((h) => h.pot.scale.setScalar(0.95));
  const Y = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3(), mid = new THREE.Vector3();
  return {
    actors: [A, B],
    // q 0..1 along the walk; returns true while on screen
    run(q, t, face = F.calm, lean = 0.04) {
      const moving = q > 0.001 && q < 0.999;
      const xf = lerp(x0, x1, q), xr = xf - dir * gap, flip = facing(c.camera, dir, 0), dist = Math.abs(xf - x0);
      const base = { armN: [60, 28, "fist", 1], armF: [-10, 24, "fist", -1], farFront: true, lean };
      for (const [a, x] of [[A, xf], [B, xr]]) { a.at(x, y, z); a.set({ pose: moving ? walk((dist / (a.look.height * 0.36)) * Math.PI + (a === B ? 0.9 : 0), base, 0.8) : base, face, flip, t }); }
      const ya = shoulderY(A) + 0.07 + y, yb = shoulderY(B) + 0.07 + y;
      const pf = new THREE.Vector3(xf + dir * 0.45, ya, z), pr = new THREE.Vector3(xr - dir * 0.45, yb, z);
      d.copy(pf).sub(pr); const len = d.length(); mid.copy(pf).add(pr).multiplyScalar(0.5);
      pole.position.copy(mid); pole.scale.y = len; pole.quaternion.setFromUnitVectors(Y, d.normalize());
      hung.forEach((h, n) => {
        const f = (n + 1) / (pots + 1), px = lerp(pr.x, pf.x, f), py = lerp(pr.y, pf.y, f), sw = Math.sin(t * 6.2 + n * 1.7) * 0.03;
        const rope = 0.26;
        h.rope.position.set(px, py - rope / 2, z); h.rope.scale.y = rope; h.rope.quaternion.identity();
        h.pot.position.set(px + sw, py - rope - POT_H * 0.95, z); h.pot.rotation.set(0, n * 2, sw * 1.5);
        if (h.cap) { h.cap.position.set(px + sw, py - rope + 0.005, z); h.cap.rotation.set(0, 0, sw * 1.5); h.cap.scale.setScalar(1.2); }
      });
    },
  };
}

// ------------------------------------------------------------ a boy runs across with firewood in his arms
export function woodBoy(c, { z = -8.95, x0 = 5, x1 = -5, id = "cook_young", res = 0.7, scale = 0.72 } = {}) {
  const a = c.actor(id, { res, scale }), bundle = woodBundle(c), dir = Math.sign(x1 - x0);
  return {
    actor: a,
    run(q, t, face = F.happy) {
      const x = lerp(x0, x1, q), dist = Math.abs(x - x0), flip = facing(c.camera, dir, 0);
      a.at(x, 0, z);
      a.set({ pose: walk((dist / (a.look.height * 0.27)) * Math.PI, { armN: [118, -92, "fist", 1], armF: [96, -98, "fist", -1], farFront: true, lean: 0.14 }, 1.3), face, flip, t });
      onHands(c, a, bundle, 0.04);
    },
  };
}

// ------------------------------------------------------------ steam burst from an opened pot
export function steamBurst(c, row, i, seed = 5) {
  const [hx, hz] = hearthPos(row, i), top = stackTop(row, i);
  const s = smoke(c.root, 34, { at: [hx, top - 0.02, hz], radius: 0.1, height: 2.2, size: 0.2, grow: 1.1, color: "#f4f6fa", opacity: 0.6, rate: 0.55, drift: 0.5, seed, k: 0 });
  return { set(k) { s.material.uniforms.uK.value = k; s.visible = k > 0.005; } };
}
// rice in an opened pot (a pale disc just below the rim)
export function riceTop(c, row, i) {
  const [hx, hz] = hearthPos(row, i), m = mesh(new THREE.CircleGeometry(0.15, 18), flat("#f6f0e0", 0.7), hx, stackTop(row, i) - 0.05, hz, c.root, { rx: -Math.PI / 2, cast: false });
  return m;
}

// ------------------------------------------------------------ shadowy long-armed spirits (the poem's vetalas, silent)
export function vetalaLook(LOOKS, i = 0) {
  return { ...LOOKS.cook_young, hair: "wild", hairC: "#0b0810", hat: null, maskCloth: undefined, tilak: null, skin: i % 2 ? "#221e3a" : "#1a1730", browC: "#0b0810", top: "bare", sleeve: "none",
    lowerC: "#0f0b1a", trim: "#241a32", sash: "#1a1426", dhotiLen: 0.34, armL: 460, armT: 24, legT: 24, sw: 150, hipW: 110, torsoL: 250, legL: 340, height: 1.95, eyeR: 0.17, nose: "point", beads: 0 };
}
export { P, F };

// ================================================================ puri_courtyard dressing and light states (Part 3, S302-S311)
import { pigeons, flock } from "../world/alive.js";
import { LOOKS } from "../cast/looks.js";
export { pigeons, flock, LOOKS };

// light states per FACTS: cool blue dawn, a warmer morning, white noon (merged over the shot's preset)
export const BLUE_DAWN = { zenith: "#1f3585", horizon: "#7499e0", ground: "#5a6a92", sun: "#6f8cff", sunI: 1.5, hemiS: "#7f98e8", hemiG: "#3e486c", hemiI: 1.6, fog: "#7f9cd8", near: 90, far: 800, dir: [0.8, 0.22, 0.5], fill: "#9db6ff", fillI: 1.15, tint: "#c6d6ff", disc: "#dfe8ff", exposure: 0.88, clouds: 0.4, env: 0.3 };
export const MORNING = { sun: "#fff0d0", sunI: 2.7, dir: [0.55, 0.6, 0.5], tint: "#fff4e6", fillI: 0.9, hemiI: 1.1 };
export const NOON = { zenith: "#2373d2", horizon: "#c4e0f4", sun: "#fffaf0", sunI: 3.1, dir: [0.15, 0.92, 0.35], hemiI: 1.05, tint: "#ffffff", fillI: 0.95, exposure: 0.95 };

// the inner doorway beyond the Lion Gate: dark (interior unlit) or gold-lit (the Lord's chamber)
export function innerHall(c, { lit = false } = {}) {
  const g = new THREE.Group(); c.add(g);
  const dark = new THREE.MeshBasicMaterial({ color: "#0c0605" }), warm = new THREE.MeshStandardMaterial({ color: "#7a4a24", roughness: 0.85, emissive: "#2e1606" }), wall = lit ? warm : dark;
  const W = (w, h, d, x, y, z, m = wall) => { const o = box(w, h, d, m, x, y, z, g, { cast: false, receive: false }); return o; };
  W(0.5, 7, 10.4, -2.2, 3.5, -15.4); W(0.5, 7, 10.4, 2.2, 3.5, -15.4);          // side walls of the passage
  W(5.0, 0.5, 10.4, 0, 6.9, -15.4); W(5.0, 7, 0.4, 0, 3.5, -20.5);               // roof and back wall
  if (!lit) W(3.8, 4.4, 0.3, 0, 2.2, -10.3);                                      // the black mouth of the doorway
  return g;
}
// the Lord's chamber: landing above the steps, low seat, leaf plates with food, gold light and glow
export function chamber(c, { seatY = 0.38 } = {}) {
  const g = new THREE.Group(); c.add(g);
  const floor = new THREE.MeshStandardMaterial({ color: "#9a7440", roughness: 0.75, emissive: "#2a1606" }), gold_ = new THREE.MeshStandardMaterial({ color: "#e8b23a", roughness: 0.35, metalness: 0.8, emissive: "#5a3a08" });
  box(4.0, 0.2, 5.4, floor, 0, 1.7, -17.8, g, { cast: false });
  box(1.5, seatY, 0.9, new THREE.MeshStandardMaterial({ color: "#8a5a2a", roughness: 0.7, emissive: "#3a1c06" }), 0, 1.8 + seatY / 2, -17.9, g);
  box(1.2, 0.05, 0.9, new THREE.MeshBasicMaterial({ color: "#d63a2a" }), 0, 1.8 + seatY + 0.03, -17.9, g, { cast: false });
  // leaf plates on the floor before him: green discs with rice and small bowls
  const leafM = new THREE.MeshBasicMaterial({ color: "#3f9a3a" }), rice = new THREE.MeshBasicMaterial({ color: "#fff6dc" }), dal = new THREE.MeshBasicMaterial({ color: "#f0b02c" });
  box(2.6, 0.27, 0.7, new THREE.MeshStandardMaterial({ color: "#7a4a22", roughness: 0.7, emissive: "#3a1c06" }), 0, 1.935, -16.85, g);
  [[-0.7, -16.85], [0, -16.85], [0.7, -16.85]].forEach(([x, z], i) => { mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.015, 20), leafM, x, 2.077, z, g, { cast: false }); mesh(new THREE.SphereGeometry(0.11, 12, 8), rice, x, 2.1, z, g, { cast: false }).scale.y = 0.55; mesh(new THREE.SphereGeometry(0.06, 10, 8), i % 2 ? dal : new THREE.MeshBasicMaterial({ color: "#d8452a" }), x + 0.14, 2.1, z - 0.06, g, { cast: false }).scale.y = 0.5; });
  // the bowl Lakshmi serves from: a gold pot with rice
  mesh(potGeo(), gold_, -1.55, 1.8, -17.0, g); mesh(new THREE.CircleGeometry(0.15, 16), rice, -1.55, 1.8 + 0.33, -17.0, g, { rx: -Math.PI / 2, cast: false });
  const light = new THREE.PointLight("#ffc060", 22, 16, 1.6); light.position.set(0, 3.4, -16); g.add(light);
  const lamps = []; for (const sx of [-1.7, 1.7]) for (const lz of [-11.4, -13.4]) lamps.push(glow(g, sx, 2.9, lz, 0.9, "#ffcf6a", 0.5));
  const halo = glow(g, 0, 3.0, -19.6, 9, "#ffb43a", 0.8), halo2 = glow(g, 0, 2.4, -19.4, 5, "#ffd27a", 0.4);
  return { g, light, halo, halo2, setK(k) { g.visible = k > 0.001; light.intensity = 22 * k; lamps.forEach((l) => { l.material.opacity = 0.5 * k; }); halo.material.opacity = 0.8 * k; halo2.material.opacity = 0.4 * k; } };
}
// warm light spilling over the threshold onto the paving (additive plane that grows toward the camera)
export function spill(c, { z0 = -9.0 } = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: spillTex(), color: "#ffc660", transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(0, 0.22, z0); c.add(m);
  return { set(k) { m.visible = k > 0.001; m.material.opacity = 0.75 * k; m.scale.set(3.4 + 2.4 * k, 1 + 6.5 * k, 1); m.position.z = z0 + 0.5 * (1 + 6.5 * k) * 0.5; } };
}
let _spill;
function spillTex() {
  if (_spill) return _spill;
  const cv = document.createElement("canvas"); cv.width = 128; cv.height = 128; const g = cv.getContext("2d"), gr = g.createRadialGradient(64, 8, 4, 64, 8, 120);
  gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.5, "rgba(255,255,255,0.35)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  _spill = new THREE.CanvasTexture(cv); return _spill;
}

// a pillared rest-porch at the side of the forecourt (open on +z), faces the camera. Returns floor height.
export function restPorch(c, { x = -3.5, z = -3.6, w = 7.4, d = 3.4, fy = 0.32 } = {}) {
  const g = new THREE.Group(); g.position.set(x, 0, z); c.add(g);
  const stone = pbr("large_sandstone_blocks", [2, 1], "#ffe6c0", 0.95, { boost: 1.6 }), red = flat("#b3352a"), cream = flat("#f1e2c4", 0.9), wood = flat("#6a3a1c", 0.8), mat = flat("#d9b45a", 0.9);
  box(w + 0.6, fy, d + 0.4, stone, 0, fy / 2, 0, g); box(w + 0.7, 0.06, d + 0.5, red, 0, 0.1, 0, g);
  box(w, 3.9, 0.3, cream, 0, 1.95 + fy, -d / 2 - 0.1, g); box(w, 0.35, 0.34, red, 0, 0.9 + fy, -d / 2 - 0.1, g);            // back wall with a painted band
  for (const px of [-w / 2 + 0.2, -w / 6, w / 6, w / 2 - 0.2]) { cyl(0.2, 0.24, 3.4, wood, px, 1.7 + fy, d / 2 - 0.2, g); box(0.6, 0.25, 0.6, stone, px, fy + 0.12, d / 2 - 0.2, g); }
  box(w + 0.6, 0.28, d + 0.8, red, 0, 3.6 + fy, 0, g); box(w + 1, 0.2, d + 1.1, flat("#7a3a22", 0.9), 0, 3.85 + fy, 0, g);
  box(3.2, 0.03, 1.8, mat, 0.0, fy + 0.02, 0.1, g, { cast: false });                                                       // the mat they sit on
  // the family's bundles against the wall
  [[-3.1, 0.45, "#c4262e"], [-2.5, 0.35, "#e8c25a"], [3.0, 0.4, "#2f58a8"]].forEach(([bx, s, col], i) => mesh(new THREE.SphereGeometry(s, 12, 9), flat(col, 0.85), bx, fy + s * 0.7, -d / 2 + 0.4 + i * 0.05, g).scale.set(1, 0.8, 0.9));
  cyl(0.2, 0.15, 0.5, flat("#b46a38", 0.7), 3.4, fy + 0.25, -d / 2 + 0.5, g);                                              // water jar
  return { g, fy, x, z, w, d };
}

// small props
export function bundleProp(c, col = "#c4262e") {
  const g = new THREE.Group(); c.add(g); mesh(new THREE.SphereGeometry(0.2, 12, 9), flat(col, 0.85), 0, 0, 0, g).scale.set(1.15, 0.85, 0.9); mesh(new THREE.TorusGeometry(0.17, 0.012, 6, 16), flat("#4a2a14"), 0, 0, 0, g, { rx: Math.PI / 2 }); return g;
}
export function censer(c) {
  const g = new THREE.Group(); c.add(g); const brass = pbr(null, 1, "#d9a23a", 0.3, { metalness: 0.85 });
  mesh(new THREE.SphereGeometry(0.075, 12, 8, 0, 6.29, 0, 2.1), brass, 0, 0, 0, g); mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.28, 5), brass, 0, 0.2, 0, g);
  const s = smoke(c.root, 26, { at: [0, 0, 0], radius: 0.03, height: 1.3, size: 0.07, grow: 0.5, color: "#e8e4dc", opacity: 0.4, rate: 0.35, drift: 0.8, seed: 93 });
  return { g, move(p) { g.position.copy(p); s.material.uniforms.uAt.value.set(p.x, p.y + 0.07, p.z); } };
}
export function leafPlates(c, n = 5) {
  const g = new THREE.Group(); c.add(g); for (let i = 0; i < n; i++) mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.012, 18), new THREE.MeshStandardMaterial({ color: "#3f9a3a", roughness: 0.6 }), 0, 0.012 * i, 0, g, { cast: false }); return g;
}
export function flowerBits(c, n = 3) { // marigolds held in joined hands
  const g = new THREE.Group(); c.add(g); for (let i = 0; i < n; i++) mesh(new THREE.SphereGeometry(0.03, 8, 6), flat(i % 2 ? "#ff9a1f" : "#ffd23b", 0.7), (i - 1) * 0.035, (i % 2) * 0.02, 0, g, { cast: false }); return g;
}
// put a prop on the near hand of an actor
export function onHand(c, actor, group, { side = "N", up = 0, fwd = 0, toCam = 0.07 } = {}) {
  const p = actor.handPos(c.camera, side, new THREE.Vector3()), f = fwdVec(c, actor, new THREE.Vector3()), t = new THREE.Vector3(c.camera.position.x - actor.position.x, 0, c.camera.position.z - actor.position.z).normalize();
  group.position.copy(p).addScaledVector(f, fwd).addScaledVector(t, toCam); group.position.y += up; return group;
}

// steam over a pot on the floor: set(k, x, y, z) moves and fades it
export function steamPot(c) {
  const s = smoke(c.root, 28, { at: [0, 0, 0], radius: 0.07, height: 1.4, size: 0.16, grow: 0.7, color: "#f4f6fa", opacity: 0.5, rate: 0.5, drift: 0.4, seed: 7, k: 0 });
  return { set(k, x = 0, y = 0, z = 0) { s.material.uniforms.uK.value = k; s.material.uniforms.uAt.value.set(x, y, z); s.visible = k > 0.005; } };
}
