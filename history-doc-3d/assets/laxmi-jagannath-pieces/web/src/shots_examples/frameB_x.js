// Helpers for frameB.js (the late present-day veranda shots, S405_2 .. S901_1). Own file: frame_props.js and frameA*.js are untouched.
import * as THREE from "three";
import { mesh, box, cyl, flat, pbr, gold, lamp, glow, particles, clamp, lerp, rnd } from "../world/kit.js";
import { LOOKS } from "../cast/looks.js";
import { walk, facing } from "./lib.js";

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const ease = (a, b, x) => { const u = clamp((x - a) / Math.max(b - a, 1e-4)); return u * u * (3 - 2 * u); };
export const seg = (x, a, b) => clamp((x - a) / Math.max(b - a, 1e-4));
const FLOOR = 0.5;

// a hinged book (frame_props bookGroup) turned so its pages face the lens, tilted back by `tilt` from flat
export function faceBook(c, g, x, y, z, tilt = 1.15, open = 0.85, roll = 0) {
  const cm = c.camera.position;
  g.rotation.order = "YXZ"; g.rotation.set(tilt, Math.atan2(cm.x - x, cm.z - z), roll);
  g.position.set(x, y, z); g.userData.open(open); g.updateMatrixWorld(true); return g;
}
// the book in an actor's hand
export function heldBook(c, g, actor, open, which = "N", d = [0.04, 0.12, 0.03], tilt = 1.3) {
  const h = actor.handPos(c.camera, which);
  return faceBook(c, g, h.x + d[0], h.y + d[1], h.z + d[2], tilt, open);
}

// ---------------------------------------------------------------- speech map: voiced stretches of the shot's own line, in shot-local seconds
export function phrases(c, gap = 0.22) {
  const id = c.shot.line, out = [];
  if (!id) return out;
  const step = 1 / 24; let cur = null, last = -9;
  for (let lt = 0; lt <= c.dur; lt += step) {
    const l = c.lip(id, c.shot.t0 + lt);
    if (l) { if (cur && lt - last <= gap) cur[1] = lt; else { cur = [lt, lt]; out.push(cur); } last = lt; }
  }
  return out;
}

// ---------------------------------------------------------------- make a hand meet a world point
// spec = { pose, face, flip, t }; arms = [[ "armN"|"armF", Vector3 world point, handKind, elbowBend ]]. Draws the actor.
// The shoulder offset is measured from a probe draw, so the hand lands on the point (inside arm reach).
export function setReach(actor, camera, spec, arms) {
  const probe = { ...spec.pose };
  for (const [key] of arms) probe[key] = [100, -100, "rest", 1];
  actor.set({ ...spec, pose: probe });
  const g = actor.group.position, u = actor.unit, a = Math.atan2(camera.position.x - g.x, camera.position.z - g.z), cs = Math.cos(a), sn = Math.sin(a), fl = spec.flip ?? actor.flip;
  const pose = { ...spec.pose };
  for (const [key, W, kind = "point", bend = 1] of arms) {
    // hands.N/F is the hand centre, 34 units past the wrist along the forearm; the probe pointed down-right (0.707, -0.707)
    const h = actor.hands[key === "armN" ? "N" : "F"], sx = h[0] - 34 * 0.707 - 100, sy = h[1] + 34 * 0.707 + 100;
    const xr = (W.x - g.x - sn * 0.05) * cs - (W.z - g.z - cs * 0.05) * sn;
    let hx = xr / (fl * u) - sx, hy = (W.y - g.y) / u - sy;                    // hand centre relative to the shoulder, in units
    const L = Math.hypot(hx, hy) || 1, reach = actor.look.armL * (spec.pose.short ?? 1) * 0.97, wx = hx - 34 * hx / L, wy = hy - 34 * hy / L, Lw = Math.hypot(wx, wy) || 1;
    const k = Lw > reach ? reach / Lw : 1;                                      // stay inside what the arm can reach
    pose[key] = [wx * k, wy * k, kind, bend];
  }
  actor.set({ ...spec, pose });
  return pose;
}
// top and mouth of an actor's head in the world (after a set)
export function headTop(actor, camera) { const b = actor.headBox(camera); return b ? b.centre.clone().add(V(0, b.halfH * 0.85, 0)) : actor.group.position.clone(); }
export function headSide(actor, camera, k = 1) { const b = actor.headBox(camera); return b ? b.centre.clone().addScaledVector(b.right, b.halfW * 0.95 * k).add(V(0, b.halfH * 0.25, 0)) : actor.group.position.clone(); }
export function headPoint(actor, camera, dy = 0, dr = 0) { const b = actor.headBox(camera); return b ? b.centre.clone().addScaledVector(b.right, b.halfW * dr).add(V(0, b.halfH * dy, 0)) : actor.group.position.clone(); }

// ---------------------------------------------------------------- page turn: a cream page that swings over the spine of a frame_props book
export function pageFlip(book, w = 0.135, d = 0.2) {
  const piv = new THREE.Group(); piv.position.set(0, 0.046, 0); book.add(piv);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2).translate(w / 2, 0, 0), new THREE.MeshStandardMaterial({ color: "#efe4c6", roughness: 0.9, side: THREE.DoubleSide }));
  piv.add(m); piv.visible = false;
  return { set(k) { piv.visible = k > 0.01 && k < 0.99; piv.rotation.z = Math.PI * clamp(k) - 0.02; m.rotation.x = 0.35 * Math.sin(Math.PI * clamp(k)); } };
}

// ---------------------------------------------------------------- a pressed marigold (faces the lens)
export function flowerProp(c, s = 1) {
  const g = new THREE.Group(); g.visible = false; c.add(g);
  const pet = (n, r, col, y, rot) => { const geo = new THREE.CircleGeometry(0.0095 * s, 7); for (let i = 0; i < n; i++) { const a = rot + (i / n) * 6.283; const m = mesh(geo, flat(col, 0.7, { side: THREE.DoubleSide }), Math.sin(a) * r * s, Math.cos(a) * r * s, y, g, { cast: false }); m.scale.set(1, 1.5, 1); m.rotation.z = -a; } };
  pet(10, 0.02, "#ffb52e", 0, 0); pet(8, 0.012, "#ff9a1f", 0.0006, 0.3); mesh(new THREE.CircleGeometry(0.008 * s, 8), flat("#c25a10", 0.7), 0, 0, 0.001, g, { cast: false });
  g.userData.face = () => g.quaternion.copy(c.camera.quaternion);
  return g;
}

// ---------------------------------------------------------------- plantain leaf with dry Mahaprasad pinches (lies in the xz plane; place it, tilt it, then setPinches)
export function leafPlate(c, { w = 0.36, d = 0.24 } = {}) {
  const g = new THREE.Group(); g.visible = false; c.add(g);
  const sh = new THREE.Shape(); sh.moveTo(-w / 2, 0); sh.quadraticCurveTo(-w * 0.2, d * 0.75, w * 0.5, d * 0.1); sh.quadraticCurveTo(-w * 0.2, -d * 0.75, -w / 2, 0);
  const lf = new THREE.Mesh(new THREE.ShapeGeometry(sh, 12).rotateX(-Math.PI / 2), flat("#3f8a37", 0.7, { side: THREE.DoubleSide })); lf.position.y = 0.002; g.add(lf);
  mesh(new THREE.PlaneGeometry(w * 0.92, 0.006).rotateX(-Math.PI / 2), flat("#2f6f2b", 0.7, { side: THREE.DoubleSide }), 0.0, 0.0035, 0, g, { cast: false });
  const pin = []; const pg = new THREE.SphereGeometry(0.02, 8, 6).scale(1, 0.55, 1);
  const spots = [[-0.07, 0.04], [0.0, -0.045], [0.07, 0.035], [0.12, -0.03], [-0.12, -0.03], [0.03, 0.05]];
  spots.forEach(([x, z], i) => { const m = mesh(pg, flat(i % 3 === 1 ? "#e7d4a2" : "#f6efd9", 0.85), x, 0.012, z, g, { cast: false }); m.visible = false; pin.push(m); });
  g.userData.setPinches = (n) => pin.forEach((m, i) => { m.visible = i < n; });
  return g;
}

// ---------------------------------------------------------------- brass plate with a mound of rice
export function brassPlate(c, s = 1) {
  const g = new THREE.Group(); g.visible = false; c.add(g);
  const prof = [[0, 0], [0.08, 0.002], [0.125, 0.012], [0.135, 0.02], [0.128, 0.022], [0.12, 0.014], [0.07, 0.006], [0, 0.006]].map(([a, b]) => new THREE.Vector2(a * s, b * s));
  const m = mesh(new THREE.LatheGeometry(prof, 24), gold(), 0, 0, 0, g); m.material = m.material.clone(); m.material.side = THREE.DoubleSide;
  mesh(new THREE.SphereGeometry(0.06 * s, 12, 8, 0, 6.283, 0, Math.PI / 2).scale(1, 0.45, 1), flat("#f6efd9", 0.85), 0, 0.007 * s, 0, g, { cast: false });
  return g;
}

// ---------------------------------------------------------------- the house door of veranda_today, opened: dark doorway in the wall, a sill, warm light spilling out
export const DOOR = { x: -4.2, sillZ: -2.9, inZ: -3.0 };
export function doorway(c, { power = 3.4 } = {}) {
  const dark = flat("#150b07", 1), wood = pbr("rough_wood", 1, "#7a4a28", 0.8);
  box(1.18, 2.22, 0.05, dark, DOOR.x, FLOOR + 1.11, -3.07, c.root, { cast: false });
  box(1.36, 0.07, 0.34, flat("#b7a487", 0.9), DOOR.x, FLOOR + 0.035, -2.95, c.root);                  // stone sill
  box(0.09, 2.3, 0.1, wood, DOOR.x - 0.64, FLOOR + 1.15, -3.08, c.root); box(0.09, 2.3, 0.1, wood, DOOR.x + 0.64, FLOOR + 1.15, -3.08, c.root);
  const spill = glow(c.root, DOOR.x, FLOOR + 1.0, -3.0, 2.3, "#ff9a3a", 0.42);
  const inner = new THREE.PointLight("#ffa44a", power, 8, 1.7); inner.position.set(DOOR.x + 0.1, FLOOR + 1.35, -2.6); c.root.add(inner);
  inner.userData.tick = (t) => { inner.intensity = power * (0.88 + 0.12 * Math.sin(t * 9 + 2) + 0.05 * Math.sin(t * 23)); };
  void spill;
  return { spill, inner };
}

// ---------------------------------------------------------------- looks only this file needs (built from the cast, cast files untouched)
export const dilVeil = LOOKS.daughter_in_law;                                    // saree end over the head
export const dilBare = { ...LOOKS.daughter_in_law, hat: null };                  // the same woman before she draws it
export const elderBro = { ...LOOKS.courtierB, hairC: "#9a9892", browC: "#9a9892", mousC: "#9a9892", top: "kurta", topC: "#EFE4C8", sleeve: "long", necklace: false, belly: 14,
  lowerC: "#F8F2E2", trim: "#8A2432", shawl: "#7C9A5A", height: 1.7 };

// ---------------------------------------------------------------- finishing touches on the mana: three betel nuts on the paddy
export function betel(c, props, { at = null, s = 1 } = {}) {
  const t = at ?? [props.mana.userData.top[0], props.mana.userData.top[1] + 0.052, props.mana.userData.top[2]], g = new THREE.Group(); c.add(g);
  const geo = new THREE.SphereGeometry(0.0125 * s, 8, 6).scale(1, 0.92, 1);
  [[-0.035, 0.012], [0.02, 0.03], [0.03, -0.025]].forEach(([dx, dz], i) => mesh(geo, flat(i === 1 ? "#6e3d22" : "#7d4a2a", 0.6), t[0] + dx * s, t[1], t[2] + dz * s, g, { cast: false }));
  return g;
}

// ---------------------------------------------------------------- small tulsi pot and the water jar beside it (veranda right side)
export function waterCorner(c, x = 1.75, z = -0.15) {
  const g = new THREE.Group(); g.position.set(x, FLOOR, z); c.add(g);
  const clay = new THREE.MeshStandardMaterial({ color: "#b5552f", roughness: 0.75, side: THREE.DoubleSide });
  // planter and tulsi
  const pl = new THREE.Group(); pl.position.set(0.34, 0, 0.02); g.add(pl);
  mesh(new THREE.LatheGeometry([[0, 0.002], [0.09, 0.002], [0.13, 0.12], [0.145, 0.2], [0.125, 0.205], [0, 0.18]].map(([a, b]) => new THREE.Vector2(a, b)), 18), clay, 0, 0, 0, pl);
  for (let i = 0; i < 26; i++) { const a = rnd(i, 1) * 6.28, r = rnd(i, 2) * 0.1, h = 0.2 + rnd(i, 3) * 0.2; mesh(new THREE.SphereGeometry(0.045 + rnd(i, 4) * 0.02, 6, 5).scale(1, 0.7, 1), flat(rnd(i, 5) < 0.5 ? "#3f8a37" : "#4aa832", 0.7), Math.sin(a) * r, h, Math.cos(a) * r, pl, { cast: false }); }
  mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.3, 5), flat("#4f7a2a", 0.7), 0, 0.3, 0, pl, { cast: false });
  // water jar with a brass lota upside down on the mouth
  const jar = new THREE.Group(); jar.position.set(-0.08, 0, 0); g.add(jar);
  mesh(new THREE.LatheGeometry([[0, 0.002], [0.08, 0.002], [0.16, 0.08], [0.2, 0.2], [0.17, 0.32], [0.09, 0.38], [0.1, 0.42], [0.085, 0.42], [0.075, 0.38]].map(([a, b]) => new THREE.Vector2(a, b)), 22), clay, 0, 0, 0, jar);
  mesh(new THREE.LatheGeometry([[0.0, 0.07], [0.06, 0.06], [0.085, 0.02], [0.095, 0.0], [0.0, 0.0]].map(([a, b]) => new THREE.Vector2(a, b)), 18), gold(), 0, 0.42, 0, jar, { cast: false }).material.side = THREE.DoubleSide;
  mesh(new THREE.TorusGeometry(0.19, 0.006, 5, 22).rotateX(Math.PI / 2), flat("#efe0b4", 0.8), 0, 0.17, 0, jar, { cast: false });
  g.userData.jarTop = [x - 0.08, FLOOR + 0.5, z];
  return g;
}

// ---------------------------------------------------------------- footprints of small bare feet in rice paste on the floor, along a path of [x, z]; the last pair can be dabbed in
export function footTrail(c, pts, { toesLast = 1, scale = 1 } = {}) {
  const g = new THREE.Group(); c.add(g);
  const mat = new THREE.MeshStandardMaterial({ color: "#fffaf0", roughness: 0.95, emissive: "#fff2d0", emissiveIntensity: 0.3, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  const sole = new THREE.CircleGeometry(0.034, 12).rotateX(-Math.PI / 2).scale(0.78, 1, 1.45), toe = new THREE.CircleGeometry(0.0095, 6).rotateX(-Math.PI / 2);
  const prints = [];
  pts.forEach(([x, z], i) => {
    const nx = pts[Math.min(pts.length - 1, i + 1)], pv = pts[Math.max(0, i - 1)];
    let dx = nx[0] - pv[0], dz = nx[1] - pv[1]; const L = Math.hypot(dx, dz) || 1; dx /= L; dz /= L;
    const side = i % 2 ? 1 : -1, px = x - dz * 0.05 * side, pz = z + dx * 0.05 * side;
    const f = new THREE.Group(); f.position.set(px, FLOOR + 0.004, pz); f.rotation.y = Math.atan2(dx, dz) + Math.PI; f.scale.setScalar(scale); g.add(f);   // the sole's long axis (local z) runs along the path
    mesh(sole, mat, 0, 0, 0, f, { cast: false, receive: true });
    const toes = new THREE.Group(); f.add(toes);
    for (let k = 0; k < 5; k++) mesh(toe, mat, (k - 2) * 0.0145 * 0.9, 0.0002, -(0.075 + 0.0 - Math.abs(k - 2) * 0.004), toes, { cast: false });
    prints.push({ f, toes });
  });
  g.userData = { prints, setToes(k) { prints[prints.length - 1].toes.visible = k > 0.5; }, last: prints[prints.length - 1].f.position };
  return g;
}

// ---------------------------------------------------------------- stars that drift over the roof (additive sparkles, deterministic in t)
export function driftStars(c, { at = [-1, 6.2, -6], box = [22, 5, 8], n = 70, size = 0.1 } = {}) {
  const p = particles(c.root, n, { color: ["#ffffff", "#cfe0ff", "#fff2cf"], size, box, at, speed: [0.12, 0, 0], swirl: 0.25, shape: "ember", opacity: 0.85, additive: true });
  return p;
}

// ---------------------------------------------------------------- a small pidha (low wooden stool)
export function pidha(c, x, z, h = 0.2) {
  const wood = pbr("rough_wood", 1, "#8f5a2e", 0.8, { boost: 1.2 });
  box(0.36, 0.05, 0.36, wood, x, FLOOR + h, z, c.root);
  for (const [dx, dz] of [[-0.14, -0.14], [0.14, -0.14], [-0.14, 0.14], [0.14, 0.14]]) box(0.05, h - 0.025, 0.05, wood, x + dx, FLOOR + (h - 0.025) / 2, z + dz, c.root);
}

// ---------------------------------------------------------------- walk an actor along a polyline of [x, y, z] between shot times t0 and t1 (walk cycle by distance); returns true while moving
export function walkPath(c, actor, pts, lt, t0, t1, { pose = {}, face = {}, t = 0, flip = null, stride = 1 } = {}) {
  const Ls = [], tot = pts.slice(1).reduce((n, p, i) => { const l = Math.hypot(p[0] - pts[i][0], p[2] - pts[i][2]); Ls.push(l); return n + l; }, 0);
  const q = clamp((lt - t0) / Math.max(t1 - t0, 1e-3)); let d = q * tot, i = 0;
  while (i < Ls.length - 1 && d > Ls[i]) { d -= Ls[i]; i++; }
  const k = Ls[i] ? clamp(d / Ls[i]) : 0, A = pts[i], B = pts[i + 1] ?? pts[i];
  actor.at(lerp(A[0], B[0], k), lerp(A[1], B[1], k), lerp(A[2], B[2], k));
  const moving = lt > t0 && lt < t1, dist = q * tot;
  const fl = flip ?? facing(c.camera, B[0] - A[0], B[2] - A[2]);
  actor.set({ pose: moving ? walk((dist / (actor.look.height * 0.36)) * Math.PI, pose, 0.75 * stride) : pose, face, flip: fl, t });
  return moving;
}

// ---------------------------------------------------------------- a moth that flutters round a flame (billboard; call .userData.at(centre, t, radius))
export function moth(c, s = 1) {
  const g = new THREE.Group(); g.visible = false; c.add(g); g.scale.setScalar(s);
  const body = mesh(new THREE.SphereGeometry(0.012, 8, 6).scale(0.8, 1.7, 0.8), flat("#6a5a48", 0.9), 0, 0, 0, g, { cast: false });
  const wm = new THREE.MeshStandardMaterial({ color: "#e6d8b4", roughness: 0.9, side: THREE.DoubleSide, emissive: "#6a5535", emissiveIntensity: 0.5 });
  const wings = [-1, 1].map((sd) => { const piv = new THREE.Group(); g.add(piv); const m = mesh(new THREE.CircleGeometry(0.026, 10).scale(1, 0.75, 1).translate(sd * 0.026, 0.004, 0), wm, 0, 0, 0, piv, { cast: false }); void m; return piv; });
  g.userData.at = (centre, t, rad = 0.12) => {
    g.visible = true;
    const a = t * 2.1, b = t * 3.3 + 1;
    g.position.set(centre.x + rad * Math.cos(a) + 0.03 * Math.sin(b * 2), centre.y + rad * 0.55 * Math.sin(a * 1.3) + 0.04 * Math.sin(b), centre.z + 0.05 * Math.sin(a));
    g.quaternion.copy(c.camera.quaternion);
    wings.forEach((w, i) => { w.rotation.y = (i ? -1 : 1) * (0.2 + 0.9 * Math.abs(Math.sin(t * 24))); });
    body.rotation.z = 0.5 * Math.sin(a);
  };
  return g;
}

// the point on the actor's own card plane (the billboard through its feet, facing the lens) that lands on the same pixel as world point W: reach there and the hand shows on W
export function toPlane(actor, camera, W) {
  const g = actor.group.position, cp = camera.position;
  const n = V(cp.x - g.x, 0, cp.z - g.z).normalize(), d = W.clone().sub(cp), den = d.dot(n) || 1e-4, k = g.clone().sub(cp).dot(n) / den;
  return cp.clone().addScaledVector(d, k);
}
