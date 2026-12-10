// Act 2: the blank pouch, the delayed poisoning, the night of the 108 call, the district ward, the 38 lamps.
import * as THREE from "three";
import { P, F, cam, cam3, k, talk, keys, walk, mix, clamp, lerp, smooth, rnd, sitAt } from "./lib.js";
import { Q, FACE, YARD, cast, onCot, lie, upright, yardLamp, diyas, lampRows, lamp, pouch, glow, mesh, box, cyl, flat, reapPose, strawfall, ripePatch, cartoonHand } from "./village_common.js";
import { ambulance, bicycle } from "../sets/village.js";
import { Inst, pbr, mixPreset } from "../world/kit.js";
import { blades, smoke } from "../world/alive.js";

// ------------------------------------------------------------------ small helpers
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const group = (parent, x = 0, y = 0, z = 0, ry = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g); return g; };
const ramp = (lt, t0, t1) => k(lt, t0, t1);
const wave = (t, hz, ph = 0) => Math.sin(t * hz * Math.PI * 2 + ph);
// ---- one acted beat seen from several cameras: the action runs once on beat time, each cut only changes the lens.
// shares = the relative lengths of the beat's shots (the same numbers as in story.json). A camera is keys or { cam, hide: [who] }
// (hide leaves the named cast out of that angle: a reaction shot without the speaker).
function beatWindow(c, shares, j) {
  const d = c.shot.t1 - c.shot.t0, unit = d / shares[j], sum = shares.reduce((a, b) => a + b, 0);
  const t0 = c.shot.t0 - unit * shares.slice(0, j).reduce((a, b) => a + b, 0);
  return { t0, t1: t0 + unit * sum, T: unit * sum };
}
function angles(scene, first, def, cams, shares) {
  const out = {};
  cams.forEach((cm, j) => {
    const o = Array.isArray(cm) ? { cam: cm } : cm;
    out[`${scene}_${first + j}`] = {
      ...def,
      build(c) {
        const w = beatWindow(c, shares, j), sc = Object.create(c), made = [];
        sc.dur = w.T; sc.at = (f) => f * w.T; sc.beat = w; sc.item = w;
        sc.actor = (id, op) => { const a = c.actor(id, op); made.push(a); return a; };
        const b = def.build(sc);
        const gone = (o.hide || []).map((n) => (n.startsWith("hm_") ? n : "hm_" + n));
        return {
          ...b, cam: o.cam,
          run(u, lt, t) { const L = t - w.t0; b.run?.(L / w.T, L, t); for (const a of made) if (gone.includes(a.lookId)) a.group.visible = false; },
        };
      },
    };
  });
  return out;
}
// put a 3D object where an actor's hand is (call after actor.set)
function held(c, actor, obj, which = "N", dx = 0, dy = 0, dz = 0) {
  actor.handPos(c.camera, which, obj.position);
  obj.position.x += dx; obj.position.y += dy; obj.position.z += dz;
}
const canvasTex = (w, h, draw) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h; draw(cv.getContext("2d"), w, h);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
};

// coconut-rib village broom: tied end at the origin, ribs fanning down to y = -len
function jhadu(parent, len = 0.55) {
  const g = group(parent), rib = flat("#b8924a", 0.9), tie = flat("#8e2f3c", 0.8);
  for (let i = 0; i < 26; i++) {
    const a = (rnd(i, 3) - 0.5) * 0.36, b = (rnd(i, 5) - 0.5) * 0.2, d = V3(Math.sin(a), -Math.cos(a), Math.sin(b)).normalize();
    const l = len * (0.85 + rnd(i, 7) * 0.2), m = cyl(0.004, 0.005, l, rib, 0, 0, 0, g);
    m.position.copy(d).multiplyScalar(l / 2 - 0.05); m.quaternion.setFromUnitVectors(V3(0, 1, 0), d);
  }
  cyl(0.026, 0.026, 0.07, tie, 0, -0.01, 0, g);
  return g;
}
// the labelled pouch about its middle, so it can be turned over
function blankPouch(parent, s = 1) {
  const g = group(parent); pouch(g, 0, -0.085, 0, 1);
  g.scale.setScalar(s);
  return g;
}
// mud hearth with a pot and a small fire
function hearth(c, x, z) {
  const g = group(c.root, x, 0, z), mud = flat("#a8603a", 0.95), soot = flat("#2e221c", 1);
  box(0.16, 0.26, 0.5, mud, -0.22, 0.13, 0, g); box(0.16, 0.26, 0.5, mud, 0.22, 0.13, 0, g); box(0.6, 0.26, 0.14, mud, 0, 0.13, -0.24, g);
  box(0.28, 0.03, 0.36, soot, 0, 0.015, 0, g);
  const pot = new THREE.LatheGeometry([[0, 0], [0.16, 0.01], [0.24, 0.14], [0.2, 0.25], [0.13, 0.28], [0.16, 0.32]].map(([a, b]) => new THREE.Vector2(a, b)), 18);
  mesh(pot, flat("#4a3a34", 0.6, { metalness: 0.3 }), 0, 0.26, 0, g);
  const flames = [-0.09, 0, 0.09].map((fx, i) => mesh(new THREE.ConeGeometry(0.045, 0.17, 7), new THREE.MeshBasicMaterial({ color: i === 1 ? "#ffd25a" : "#ff8a2a" }), fx, 0.12, 0.2, g, { cast: false }));
  const halo = glow(g, 0, 0.14, 0.27, 0.7, "#ff9a3a", 0.8);
  const light = new THREE.PointLight("#ff8a3a", 2.5, 4, 1.8); light.position.set(0, 0.35, 0.45); g.add(light);
  for (const [dx, a] of [[-0.12, 0.35], [0.1, -0.3]]) cyl(0.025, 0.025, 0.46, flat("#5a3620", 1), dx, 0.05, 0.36, g, { rx: Math.PI / 2, rz: a });
  g.userData.burn = (t) => { flames.forEach((f, i) => f.scale.set(1, 0.8 + 0.35 * Math.abs(wave(t, 2.3, i * 2)), 1)); halo.scale.setScalar(0.65 + 0.08 * wave(t, 3.1)); light.intensity = 2.5 + 0.5 * wave(t, 2.7); };
  return g;
}
// woven rubbish basket, base at the origin
function basket(parent, x, z) {
  const g = group(parent, x, 0, z), cane = flat("#b07c3a", 0.95), dark = flat("#7a5024", 0.95);
  mesh(new THREE.CylinderGeometry(0.2, 0.14, 0.26, 20, 1, true), pbr(null, 1, "#b07c3a", 0.95, { side: THREE.DoubleSide }), 0, 0.13, 0, g);
  cyl(0.14, 0.14, 0.02, dark, 0, 0.012, 0, g);
  for (const [r, y] of [[0.2, 0.26], [0.18, 0.18], [0.16, 0.1]]) mesh(new THREE.TorusGeometry(r, 0.012, 6, 26), y > 0.25 ? cane : dark, 0, y, 0, g, { rx: Math.PI / 2 });
  for (let i = 0; i < 7; i++) mesh(new THREE.DodecahedronGeometry(0.035), flat(i % 2 ? "#8a9a3a" : "#c9b070", 1), (rnd(i, 2) - 0.5) * 0.2, 0.05 + rnd(i, 3) * 0.05, (rnd(i, 4) - 0.5) * 0.18, g);
  return g;
}
// soft dark strip lying on a surface, its near end at the origin, running toward +z
function shadowStrip(parent, width = 0.2) {
  const tex = canvasTex(64, 256, (q, w, h) => {
    const gx = q.createLinearGradient(0, 0, w, 0); gx.addColorStop(0, "rgba(40,22,12,0)"); gx.addColorStop(0.25, "rgba(40,22,12,1)"); gx.addColorStop(0.75, "rgba(40,22,12,1)"); gx.addColorStop(1, "rgba(40,22,12,0)");
    q.fillStyle = gx; q.fillRect(0, 0, w, h);
  });
  const geo = new THREE.PlaneGeometry(width, 1).rotateX(-Math.PI / 2).translate(0, 0, 0.5);
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0.62, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3 }));
  parent.add(m); return m;
}
// broom strokes left on the swept earth
function sweptMarks(parent, x, z, w = 4.2, d = 3.2) {
  const tex = canvasTex(1024, 780, (q, W, H) => {
    q.lineCap = "round";
    for (let i = 0; i < 90; i++) {
      const cx = rnd(i, 1) * W, cy = rnd(i, 2) * H, r = 70 + rnd(i, 3) * 90, a = -2.4 + rnd(i, 4) * 0.5;
      for (let j = 0; j < 5; j++) { q.beginPath(); q.arc(cx, cy + j * 9, r, a, a + 1.1); q.strokeStyle = j % 2 ? "rgba(255,226,180,0.35)" : "rgba(80,44,22,0.3)"; q.lineWidth = 2.5; q.stroke(); }
    }
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0.8, polygonOffset: true, polygonOffsetFactor: -1 }));
  m.position.set(x, 0.006, z); parent.add(m); return m;
}
// the paddy field beyond the lane (clear patch of the lane set: |x| < 5, 7 < z < 14), seen from the lane toward +z
function field(c, { front = 11.9 } = {}) {
  const ripe = [], cut = [];
  for (let i = 0; i < 520; i++) { const x = -7 + rnd(i, 11) * 14, z = front + rnd(i, 12) * 3.2; ripe.push([x, -0.03, z, 0.85 + rnd(i, 13) * 0.35]); }
  for (let i = 0; i < 520; i++) { const x = -6.5 + rnd(i, 21) * 13, z = 6.2 + rnd(i, 22) * (front - 6.5); cut.push([x, -0.02, z, 0.8 + rnd(i, 23) * 0.4]); }
  blades(c.root, ripe, { blades: 9, h: 0.6, w: 0.024, spread: 0.24, base: "#8a7a12", tip: "#ffd63a", amp: 0.16, seed: 3 });
  blades(c.root, cut, { blades: 7, h: 0.13, w: 0.018, spread: 0.16, base: "#8a6a24", tip: "#dcb862", amp: 0.04, seed: 4 });
  // cut sheaves lying in the stubble: tied bundles of stalks
  const straw = flat("#e6bd48", 1), pale = flat("#f2d878", 1), tie = flat("#7a5418", 1);
  for (const [x, z, a] of [[-3.1, 9.3, 0.4], [3.5, 8.7, -0.7], [4.4, 11.0, 0.2]]) {
    const sh = group(c.root, x, 0.09, z, a);
    for (let i = 0; i < 34; i++) { const dy = (rnd(i, 51) - 0.5) * 0.11, dz = (rnd(i, 52) - 0.5) * 0.14; mesh(new THREE.CylinderGeometry(0.006, 0.009, 0.8, 5), i % 3 ? straw : pale, (rnd(i, 53) - 0.5) * 0.1, dy, dz, sh, { rz: Math.PI / 2 + dy * 1.6, ry: -dz * 1.5 }); }
    mesh(new THREE.TorusGeometry(0.075, 0.016, 6, 14), tie, 0.08, 0, 0, sh, { ry: Math.PI / 2 });
  }
}
// a field bund: a low earth ridge along x, flat-topped, grass on the crown
function bund(c, zc, top = 0.32, half = 0.46) {
  const geo = new THREE.PlaneGeometry(14, half * 2, 180, 16).rotateX(-Math.PI / 2);
  const p = geo.attributes.position, col = new Float32Array(p.count * 3), a = new THREE.Color("#8a5a30"), b = new THREE.Color("#b98c50"), g = new THREE.Color("#7f8a2c"), tmp = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), q = clamp(1 - Math.abs(z) / half), h = top * clamp(q * 1.7);
    const n = rnd(Math.round(x * 17) + Math.round(z * 91), 61);
    p.setY(i, h + (q > 0.02 ? (n - 0.5) * 0.035 : 0));
    tmp.copy(a).lerp(b, n); if (h > top * 0.9 && rnd(Math.round(x * 5), 62) > 0.45) tmp.lerp(g, 0.7);
    col.set([tmp.r, tmp.g, tmp.b], i * 3);
  }
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals();
  mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true }), 0, 0.005, zc, c.root);
  const turf = []; for (let i = 0; i < 170; i++) turf.push([-7 + i * 0.082, top - 0.03, zc + (rnd(i, 63) - 0.25) * half * 0.55, 0.65 + 0.4 * rnd(i, 64)]);
  blades(c.root, turf, { blades: 6, h: 0.12, w: 0.018, spread: 0.1, base: "#5a6a1a", tip: "#c2cc58", amp: 0.08, seed: 9 });
}
// cartoon vomit: small opaque yellow-green blobs thrown from the mouth in arcs (a pure function of time), landing in a puddle that grows
function vomit(c, n = 15) {
  const mat = new THREE.MeshLambertMaterial({ color: "#b9c230" }), dark = new THREE.MeshLambertMaterial({ color: "#8f9a22" });
  const blobs = Array.from({ length: n }, (_, i) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.045 + 0.03 * rnd(i, 41), 9, 7), i % 3 ? mat : dark); m.castShadow = true; c.root.add(m); return m; });
  const pud = new THREE.Mesh(new THREE.CircleGeometry(1, 28), new THREE.MeshLambertMaterial({ color: "#a9b52a", polygonOffset: true, polygonOffsetFactor: -4 }));
  pud.rotation.x = -Math.PI / 2; pud.receiveShadow = true; c.root.add(pud);
  const G = 9.8, FLOOR = 0.06;
  return {
    // o = mouth (world), d = unit horizontal direction the face points, t0 first spurt, gap seconds between spurts
    update(lt, o, d, t0 = 0.5, gap = 0.1) {
      let landed = 0, cx = 0, cz = 0;
      blobs.forEach((m, i) => {
        const ts = t0 + i * gap + rnd(i, 43) * 0.03, vx = 1.0 + 0.6 * rnd(i, 44), vy = 0.05 + 0.4 * rnd(i, 45), sideV = (rnd(i, 46) - 0.5) * 0.18;
        const y0 = o.y, disc = vy * vy + 2 * G * (y0 - FLOOR), L = (vy + Math.sqrt(disc)) / G, tau = lt - ts;
        const lx = o.x + d.x * vx * L, lz = o.z + d.z * vx * L; cx += lx; cz += lz;
        if (tau < 0) { m.visible = false; return; }
        if (tau >= L) { m.visible = false; landed++; return; }
        m.visible = true;
        m.position.set(o.x + d.x * vx * tau - d.z * sideV * tau, y0 + vy * tau - 0.5 * G * tau * tau, o.z + d.z * vx * tau + d.x * sideV * tau);
        m.scale.set(1, 1 + 0.5 * clamp(Math.abs(vy - G * tau) / 3), 1);
      });
      pud.visible = landed > 0;
      pud.position.set(cx / n, FLOOR, cz / n);
      const r = 0.07 + 0.2 * Math.sqrt(landed / n);
      pud.scale.set(r * 1.4, r, 1);
    },
  };
}
// a labourer cutting paddy: bent over the stalks, the blade run through them at the bottom of each stroke (see reapPose)
const cutting = (lt, ph, hz = 0.95) => reapPose(lt, ph, hz);
// the yard lamp with a brightness control: set(k) 0 = unlit wick, 1 = full flame
function dimLamp(c, at = YARD.lamp, { s = 0.62, power = 5 } = {}) {
  const g = lamp(c.root, at[0], at[1], at[2], { s, light: true, power, seed: 5 });
  const [, flame, halo, light] = g.children, tick = g.userData.tick;
  let level = 1;
  g.userData.tick = (t) => { tick(t); light.intensity *= level; halo.material.opacity = 0.9 * clamp(level); halo.scale.multiplyScalar(0.55 + 0.45 * clamp(level)); flame.scale.multiplyScalar(0.4 + 0.6 * clamp(level)); flame.visible = level > 0.02; };
  g.userData.set = (v) => { level = v; };
  return g;
}


// ------------------------------------------------------------------ yard, lane and ward pieces
const AFTERNOON = { sun: "#ffbf70", sunI: 2.9, dir: [0.75, 0.42, 0.5], horizon: "#f4d4a8", tint: "#fff0dc" };
// small burning wick or match flame
const flameAt = (parent, s = 1) => { const g = group(parent); mesh(new THREE.ConeGeometry(0.012 * s, 0.045 * s, 7), new THREE.MeshBasicMaterial({ color: "#ffd25a" }), 0, 0.022 * s, 0, g, { cast: false }); glow(g, 0, 0.02 * s, 0, 0.2 * s, "#ffae4a", 0.9); return g; };
// a thin stick from point a to point b
function stick(parent, color = "#c9a468", r = 0.006) {
  const m = cyl(r, r, 1, flat(color, 0.9), 0, 0, 0, parent);
  m.userData.span = (a, b) => { const d = b.clone().sub(a), L = Math.max(d.length(), 1e-3); m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, L, 1); m.quaternion.setFromUnitVectors(V3(0, 1, 0), d.divideScalar(L)); };
  return m;
}
// hurricane lantern, handle at the origin
function lantern(parent) {
  const g = group(parent), tin = flat("#3a4a52", 0.4, { metalness: 0.6 });
  mesh(new THREE.TorusGeometry(0.07, 0.008, 6, 18, Math.PI), tin, 0, -0.07, 0, g);
  cyl(0.045, 0.075, 0.05, tin, 0, -0.1, 0, g); cyl(0.085, 0.085, 0.045, tin, 0, -0.29, 0, g);
  mesh(new THREE.CylinderGeometry(0.058, 0.066, 0.15, 14, 1, true), new THREE.MeshBasicMaterial({ color: "#ffd98a", transparent: true, opacity: 0.85, side: THREE.DoubleSide }), 0, -0.195, 0, g, { cast: false });
  glow(g, 0, -0.19, 0.02, 0.75, "#ffb050", 0.85);
  return g;
}
// the family's courtyard gate as seen from the lane (the same gate in the evening run and when the 108 arrives)
function laneGate(c, x = 0.2, z = -3.35) {
  const g = group(c.root, x, 0, z), mud = pbr("clay_plaster", [2, 1], "#c98a58", 0.95, { boost: 1.2 }), cap = flat("#8d3326"), wood = pbr("rough_wood", 1, "#8a5528", 0.85, { boost: 1.2 });
  for (const sx of [-0.72, 0.72]) { box(0.3, 1.3, 0.34, mud, sx, 0.65, 0, g); box(0.4, 0.1, 0.44, cap, sx, 1.35, 0, g); }
  for (const sx of [-1.75, 1.75]) { box(1.8, 0.8, 0.26, mud, sx, 0.4, 0, g); box(1.85, 0.08, 0.36, cap, sx, 0.84, 0, g); }
  const leaf = group(g, -0.56, 0, 0); leaf.rotation.y = 2.0;
  for (const y of [0.34, 0.92]) box(1.1, 0.08, 0.05, wood, 0.55, y, 0, leaf);
  for (let i = 0; i < 6; i++) box(0.07, 0.9, 0.035, wood, 0.07 + i * 0.195, 0.62, 0, leaf);
  return g;
}
// patient on the cot, breathing: hard 0..1 sets how deep, hz how fast
function propped(a, lt, t, { x = 2.22, hard = 0, hz = 1.25, face = FACE.ill, still = false, flip = -1 } = {}) {
  const b = wave(lt, hz) * 0.5 + 0.5;
  upright(a); onCot(a, x); a.position.z = -0.62;
  a.set({ pose: { legs: "sit", lean: -0.2 + 0.15 * hard * b, headY: 9 * hard * b, tilt: 0.06, armN: [74 + 26 * hard * b, -108 + 22 * hard * b, "palm", 1], armF: [130, -148, "rest", 1] }, face: hard > 0 ? { ...face, mouth: b > 0.5 ? "o" : "wobble" } : face, flip, t: still ? 0 : t });
}
function breathing(a, lt, t, { hard = 0, hz = 0.4, face = FACE.ill, still = false } = {}) {
  const b = wave(lt, hz) * 0.5 + 0.5;
  lie(a);
  a.set({ pose: { lean: 0.015 + 0.13 * hard * b, headX: -6 * hard * b, armN: [64 + 62 * hard * b, -118, "palm", 1], armF: [18, -226, "rest", 1] }, face: hard > 0 ? { ...face, mouth: b > 0.5 ? "o" : "wobble" } : face, flip: 1, t: still ? 0 : t });
}
// the ward at night, the patient under his sheet with the drip
function ward(c) {
  const bapa = c.actor("hm_bapa", { res: 1.25 });
  const mound = mesh(new THREE.CylinderGeometry(0.24, 0.24, 1.02, 22, 1, false, 0, Math.PI), flat("#7fbfa8", 0.9), 0.43, 0.665, -1.05, c.root);
  mound.rotation.z = Math.PI / 2; mound.scale.set(0.72, 1, 1);
  box(0.06, 0.035, 0.46, flat("#f4f2ea", 0.9), -0.1, 0.84, -1.05, c.root);
  return {
    bapa,
    run(face, t, { still = false } = {}) {
      c.set.windows("#1b2a4e"); c.set.clock(21.4);
      const b = wave(t, 0.45) * 0.5 + 0.5;
      lie(bapa, -0.2, 0.85, -0.98);
      bapa.set({ pose: { lean: 0.012 + 0.018 * b, armN: [34, -214, "rest", 1], armF: [18, -226, "rest", 1] }, face, flip: 1, t: still ? 0 : t });
    },
  };
}
const NIGHTWARD = { sun: "#cfe0ff", sunI: 1.2, hemiS: "#e6eeff", hemiI: 1.05, tint: "#efece4", exposure: 0.88 };

const LIGHT_S202 = {}, LIGHT_S202c = {};
// shots that look out over the paddy (toward +z): keep the midday sun on the lens side
const FIELDSUN = { dir: [0.35, 0.85, -0.45], sunI: 3.2 };

export default {
  // ---------------------------------------------------------------- the pouch has no writing on it
  S201_1: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const A = cast(c, ["jhia", "ma"]);
      const stove = hearth(c, -2.2, -1.45);
      const broom = jhadu(c.root, 0.52);
      sweptMarks(c.root, -0.4, -0.2);
      return {
        cam: cam([0.7, 1.42, 3.35], [-0.55, 0.98, -1.3], [0.2, 1.28, 2.4], [-0.45, 1.0, -1.3], 34),
        run(u, lt, t) {
          c.set.mist(1); c.set.lights(0.14); stove.userData.burn(t);
          const turn = ramp(lt, 1.3, 1.95) - ramp(lt, 2.75, 3.4);
          A.jhia.at(-0.25, 0, -1.05);
          // the pouch is drawn in her own hand: the fist closes over its top seal and the whole pouch turns front to back
          A.jhia.set({ pose: { armF: [188 + 8 * turn, -6 + 14 * turn, "hold", 1, "pouch", 0, Math.PI * turn], armN: [-170, -118, "hold", -1], farFront: true, tilt: 0.05 - 0.1 * turn }, face: talk(c, t, { ...F.curious, lookX: 0.8, lookY: lt < 1.1 ? 0.1 : -0.1 }), flip: 1, t });
          held(c, A.jhia, broom, "N", -0.03, 0.02, 0.0); broom.rotation.z = -0.22;
          const round = lt > 1.5;
          A.ma.at(-1.55, 0, -1.5);
          A.ma.set({ pose: keys(lt, [[0, { legs: "kneel", lean: 0.2, armN: [196, -110, "hold", 1], armF: [80, -150, "rest", 1] }], [1.5, { legs: "kneel", lean: 0.02, tilt: -0.08, armN: [150, -170, "rest", 1], armF: [60, -170, "rest", 1] }]]).pose, face: round ? F.curious : F.calm, flip: round ? 1 : -1, t });
        },
      };
    },
  },
  S202_1: {
    set: "home_yard", preset: "dawn",
    build(c) {
      const jhia = c.actor("hm_jhia", { res: 2.2 });
      const pch = blankPouch(c.root, 1.25), broom = jhadu(c.root, 0.55);
      basket(c.root, 0.36, -0.98);
      sweptMarks(c.root, -0.4, -0.2);
      const up = { armF: [214, -84, "hold", 1], armN: [-170, -118, "hold", -1], farFront: true, tilt: 0.05 };
      const over = { lean: 0.18, tilt: 0.14, armF: [232, -104, "hold", 1], armN: [-170, -118, "hold", -1], farFront: true };
      return {
        cam: cam3([[0.25, 0.86, 0.5], [0.1, 0.8, -1.03], 34], [[0.42, 1.12, 1.3], [-0.08, 0.7, -1.03], 37], [[0.46, 1.36, 1.85], [-0.2, 0.7, -1.05], 37], 0.42),
        run(u, lt, t) {
          c.set.mist(0.8);
          const turn = ramp(lt, 0.2, 0.75) - ramp(lt, 0.85, 1.3);
          const sweeping = lt > 2.15;
          const s = wave(lt - 2.15, 1.15);
          const pose = { ...(sweeping
            ? { lean: 0.34, tilt: 0.06, armN: [150 + 52 * s, -128, "hold", 1], armF: [90 + 40 * s, -90, "hold", 1], farFront: true }
            : mix(up, over, ramp(lt, 1.3, 1.75))) };
          const drop = clamp((lt - 1.82) / 0.3);
          // in her hand the pouch is part of the drawn arm (fist over the top seal); once let go it is a 3D pouch falling into the basket
          if (!sweeping && drop <= 0) pose.armF = [pose.armF[0], pose.armF[1], "hold", 1, "pouch", 0, Math.PI * turn];
          jhia.at(-0.3, 0, -1.05);
          jhia.set({ pose, face: sweeping ? { ...F.calm, mouth: "flat", lookY: 0.9 } : { ...F.curious, lookX: 0.8, lookY: lt > 1.4 ? 0.9 : 0.1 }, flip: sweeping ? -1 : 1, t });
          pch.visible = drop > 0;
          if (drop > 0) {
            const h0 = jhia.handPos(c.camera, "F"), hx = h0.x, hy = h0.y - 0.1;
            pch.position.set(lerp(hx, 0.36, drop), lerp(hy, 0.1, drop * drop), lerp(h0.z, -0.98, drop)); pch.rotation.set(0.4 * drop, 0.6 * drop, 1.3 * drop);
          }
          if (sweeping) { held(c, jhia, broom, "N", -0.02, 0, 0.03); broom.rotation.z = -0.62 - 0.24 * s; broom.scale.setScalar(Math.max(0.6, Math.min(1.1, broom.position.y / 0.45))); }
          else { held(c, jhia, broom, "N", -0.03, 0.02, 0.0); broom.rotation.z = -0.22; broom.scale.setScalar(1); }
        },
      };
    },
  },
  S202_2: {
    set: "village_lane", preset: "day", light: LIGHT_S202,
    build(c) {
      field(c, { front: 11.2 });
      // the cutters work a line across the paddy, all facing the standing crop (screen right); a bay of stalks stands where each blade goes
      const men = [["hm_vm1", 2.3, 10.5, 0.3], ["hm_bapa", 0.95, 10.05, 0.0], ["hm_vm2", -0.45, 10.55, 0.55], ["hm_vm3", -1.85, 10.1, 0.8]].map(([id, x, z, ph], i) => ({ a: c.actor(id, { res: 1.0 }), x, z, ph, flip: 1, fall: strawfall(c, 9), id }));
      for (const m of men) { m.shade = shadowStrip(c.root, 0.5); m.shade.material.opacity = 0.5; ripePatch(c, m.x - 0.7, m.z + 0.42, 0.72, 0.9, 40, 3 + men.indexOf(m)); }
      const disc = glow(c.root, 0, 0, 0, 1, "#ffd21f", 1), halo = glow(c.root, 0, 0, 0, 1, "#ffab2a", 0.65);
      const core = mesh(new THREE.CircleGeometry(1, 40), new THREE.MeshBasicMaterial({ color: "#ffe14a", fog: false }), 0, 0, 0, c.root, { cast: false, receive: false });
      return {
        cam: cam([-0.2, 2.15, 5.5], [0.25, 0.6, 10.4], [0.7, 2.0, 6.2], [0.15, 0.62, 10.4], 40),
        run(u, lt, t) {
          const h = ramp(lt, 0.2, c.dur - 0.2);
          // light from beyond the men: long shadows toward the lens that draw in as the sun climbs
          Object.assign(LIGHT_S202, mixPreset("dawn", "day", h), { dir: [lerp(0.5, 0.28, h), lerp(0.24, 1.15, h), lerp(0.75, 0.5, h)], fillI: 1.0 });
          const sx = lerp(15, 9, h), sy = lerp(4.5, 12.4, h), sz = 60;
          core.position.set(sx, sy, sz); core.scale.setScalar(1.9); core.lookAt(c.camera.position);
          disc.position.set(sx, sy, sz - 0.5); disc.scale.setScalar(9); halo.position.set(sx, sy, sz - 1); halo.scale.setScalar(20 + wave(t, 0.4));
          for (const m of men) {
            const mx = m.x - 0.07 * lt * m.flip;
            m.shade.position.set(mx, 0.03, m.z); m.shade.rotation.y = lerp(-2.55, -2.65, h); m.shade.scale.set(1 + 0.2 * (1 - h), 1, lerp(3.4, 0.55, h));
            m.a.at(mx, 0, m.z); m.a.set({ pose: cutting(lt, m.ph), face: m.id === "hm_bapa" ? { ...F.calm, lookY: 0.9 } : { mouth: "flat", lookY: 0.9 }, flip: m.flip, t });
            m.fall.update(lt, [mx, m.z], m.flip, m.ph, 0.95);
          }
        },
      };
    },
  },
  S202_3: {
    set: "home_yard", preset: "day", light: LIGHT_S202c,
    build(c) {
      sweptMarks(c.root, -0.5, -0.2, 5, 3.8);
      const ground = shadowStrip(c.root, 0.24); ground.position.set(-1.15, 0.012, -2.095);
      const face = shadowStrip(c.root, 0.2); face.rotation.x = Math.PI / 2; face.position.set(-1.15, 0.452, -2.09); face.scale.z = 0.45;
      const top = shadowStrip(c.root, 0.2); top.position.set(-1.15, 0.456, -2.2); top.scale.z = 0.11;
      return {
        cam: cam([0.95, 2.75, 2.35], [-0.35, 0.15, -0.95], [0.45, 2.55, 2.0], [-0.55, 0.15, -1.1], 40),
        run(u, lt, t) {
          const h = ramp(lt, 0, c.dur);
          Object.assign(LIGHT_S202c, mixPreset("dawn", "day", 0.15 + 0.85 * h), { dir: [lerp(-0.8, -0.1, h), lerp(0.4, 1.1, h), 0.55], fillI: 0.7 });
          const a = lerp(1.15, 0.22, h), len = lerp(3.5, 1.25, h);
          ground.rotation.y = a; ground.scale.set(1 + 0.25 * (1 - h), 1, len);
        },
      };
    },
  },
  // ---------------------------------------------------------------- midday in the field
  S203_1: {
    set: "village_lane", preset: "day", light: FIELDSUN,
    build(c) {
      field(c);
      const bapa = c.actor("hm_bapa", { res: 1.1 }), other = c.actor("hm_vm2", { res: 0.8 });
      bund(c, 9.18);
      ripePatch(c, 3.3, 11.6, 0.8, 0.8, 36, 8);   // the stalks the far cutter's blade runs through
      const patch = []; for (let i = 0; i < 46; i++) patch.push([1.35 + rnd(i, 81) * 0.75, -0.03, 8.35 + rnd(i, 82) * 0.35, 0.75 + rnd(i, 83) * 0.3]);
      blades(c.root, patch, { blades: 9, h: 0.46, w: 0.022, spread: 0.18, base: "#8a7a12", tip: "#ffd63a", amp: 0.14, seed: 7 });
      const hang = [-30, -214, "hold", 1, "sickle", 2.75];
      const straight = { armN: hang, armF: [-6, -122, "palm", -1], farFront: true, lean: 0.12, tilt: 0.1 };
      return {
        cam: cam([0.9, 1.85, 4.6], [0.1, 0.95, 10], [-0.5, 1.6, 5.2], [-0.85, 0.82, 9.3], 35),
        run(u, lt, t) {
          other.at(2.6, 0, 11.2); other.set({ pose: cutting(t, 2.4), face: { mouth: "flat", lookY: 0.7 }, flip: -1, t });
          const A = [0.7, 0, 8.55], B = [-0.95, 0, 8.64];
          const walkT = clamp((lt - 1.15) / 1.25);
          const sit = ramp(lt, 2.45, 3.0);
          let pose;
          if (walkT <= 0) {
            pose = mix(cutting(0.2, 1.4), straight, ramp(lt, 0.3, 1.1));
            bapa.at(A[0], 0, A[2]);
          } else if (walkT < 1) {
            const dist = Math.hypot(B[0] - A[0], B[2] - A[2]) * walkT;
            const sway = wave(lt, 1.1);
            pose = walk((dist / (bapa.look.height * 0.3)) * Math.PI, { ...straight, lean: 0.2 + 0.07 * sway, tilt: 0.14 * sway }, 0.5);
            bapa.at(lerp(A[0], B[0], walkT) + 0.09 * sway, 0, lerp(A[2], B[2], walkT));
          } else if (sit < 0.4) {
            pose = { ...straight, lean: 0.12 + 0.6 * sit };
            bapa.at(B[0], -0.35 * sit, B[2]);
          } else {
            pose = { ...straight, legs: "sit", lean: 0.2, tilt: 0.14, armN: [60, -190, "hold", 1, "sickle", 2.5] };
            sitAt(bapa, B[0], 0.34, B[2]); bapa.position.y += 0.08 * (1 - (sit - 0.4) / 0.6);
          }
          bapa.set({ pose, face: lt < 0.45 ? { mouth: "flat", lookY: 0.6 } : FACE.ill, flip: -1, t });
        },
      };
    },
  },
  S203_2: {
    set: "village_lane", preset: "day", light: { ...FIELDSUN, hemiG: "#c2d27c", hemiI: 1.5 },
    build(c) {
      field(c);
      const bapa = c.actor("hm_bapa", { res: 1.25 }), help = c.actor("hm_vm1", { res: 1.1 }), vom = vomit(c);
      const bark = pbr("bark_brown_02", [1, 3], "#8a6a4a", 1, { boost: 1.3 });
      cyl(0.15, 0.22, 3.2, bark, 2.66, 1.6, 10.75, c.root, { seg: 18 });
      const planted = c.root.children.length;
      new Inst("mango").add(3.7, 0.75, 11.8, 5.4, 0.8).build(c.root);
      // seen from below against the sun: let the leaves keep some of their own green
      c.root.children.slice(planted).forEach((o) => o.traverse((m) => { if (!m.isMesh || !m.material.map) return; m.material = m.material.clone(); m.material.emissive = new THREE.Color("#ffffff"); m.material.emissiveMap = m.material.map; m.material.emissiveIntensity = 0.22; }));
      return {
        // front three-quarter on the father at the tree, so his face and the heaving show
        cam: cam([0.5, 1.25, 6.9], [1.85, 0.75, 10.5], [1.0, 1.2, 7.1], [1.85, 0.75, 10.5], 38),
        run(u, lt, t) {
          const heave = Math.max(0, wave(lt, 1.7, -1.2)) * ramp(lt, 0.15, 0.5);   // each retch: the body folds, then straightens a little
          bapa.at(1.98, 0, 10.55);
          const retch = heave > 0.35 || lt < 0.45;
          bapa.set({
            pose: { lean: 0.85 + 0.18 * heave, drop: 70 + 28 * heave, headX: 10 + 14 * heave, headY: -8 - 22 * heave, tilt: 0.04, armF: [214, -118, "palm", 1], armN: [-60, -215, "hold", -1], farFront: true },
            face: { ...FACE.ill, mouth: "retch", brow: -1, lid: 0.55, sweat: true, curve: -0.7, open: 1 }, flip: -1, t,
          });
          const hb = bapa.headBox(c.camera);
          if (hb) {
            const fwd = new THREE.Vector3(hb.right.x * -1, 0, hb.right.z * -1).normalize();   // flip -1 faces along -right
            const mouth = hb.centre.clone().addScaledVector(fwd, 0.13).add(new THREE.Vector3(0, -0.5 * hb.halfH, 0));
            vom.update(lt, mouth, fwd, 0.4, 0.13);
          }
          const arrive = clamp((lt - 0.2) / 1.5), x = lerp(-0.9, 1.15, arrive);
          const offer = ramp(lt, 1.7, 2.3);
          const carry = { armN: [150, -96, "hold", 1, "pot", 0], armF: [24, -100, "hold", -1], farFront: true };
          const give = { lean: 0.14, armN: [232, -46, "hold", 1, "pot", 0], armF: [170, -60, "hold", 1], farFront: true };
          help.at(x, arrive < 1 ? 0.045 * Math.abs(wave(lt, 2.6)) : 0, 10.95);
          help.set({ pose: arrive < 1 ? walk(lt * 11, { ...carry, lean: 0.2 }, 1.1) : mix(carry, give, offer), face: F.worried, flip: -1, t });
        },
      };
    },
  },
  // ---------------------------------------------------------------- "a little sleep and I will be fine"
  S204_1: {
    set: "home_yard", preset: "day", light: AFTERNOON,
    build(c) {
      const A = cast(c, ["bapa", "ma"]);
      return {
        cam: cam([1.55, 1.6, 3.15], [2.55, 0.9, -0.8], [2.2, 1.45, 2.55], [2.45, 0.88, -0.8], 34),
        run(u, lt, t) {
          const down = ramp(lt, 0.05, 0.75), back = ramp(lt, 3.66, 4.04);
          const wav = ramp(lt, 1.45, 1.8) - ramp(lt, 2.75, 3.2);
          const seatY = 0.47 - A.bapa.look.legL * 0.62 * A.bapa.unit + 0.02;
          upright(A.bapa);
          if (down < 0.55) A.bapa.at(2.5, -0.17 * (down / 0.55), -0.55);
          else A.bapa.at(2.45, seatY + 0.06 * (1 - (down - 0.55) / 0.45), -0.62);
          const limp = { armN: [96, -176, "rest", 1], armF: [118, -150, "rest", 1] };
          const shoo = { armN: [188 + 26 * wave(lt, 1.5), -34 + 10 * wave(lt, 1.5, 1.6), "open", 1], armF: [118, -150, "rest", 1] };
          let pose = mix(limp, shoo, wav);
          pose = { ...pose, legs: down < 0.55 ? "stand" : "sit", lean: down < 0.55 ? 0.3 * (down / 0.55) : 0.2 - 0.08 * wav - 0.66 * back, tilt: 0.1 - 0.05 * back };
          A.bapa.set({ pose, face: talk(c, t, back > 0.6 ? { ...FACE.ill, lid: 0.85 } : FACE.ill), flip: 1, t });
          A.ma.at(3.38, 0, -0.5);
          const offer = ramp(lt, 0.2, 1.0) - 0.7 * ramp(lt, 1.7, 2.4);
          A.ma.set({ pose: { armN: [120 + 78 * offer, -120 + 52 * offer, "hold", 1, "cup", 0], armF: [30, -150, "rest", -1], lean: 0.05 + 0.06 * offer, tilt: 0.09 }, face: F.worried, flip: -1, t });
        },
      };
    },
  },
  // ---------------------------------------------------------------- dusk: the breathing quickens, the sight goes
  S205_1: {
    set: "home_yard", preset: "dusk",
    build(c) {
      const A = cast(c, ["bapa", "ma", "jhia"]);
      const wick = dimLamp(c);
      const match = stick(c.root), fire = flameAt(c.root);
      return {
        cam: cam([1.15, 1.9, 3.35], [1.4, 0.72, -1.5], [1.5, 1.7, 2.65], [1.35, 0.72, -1.5], 36),
        run(u, lt, t) {
          c.set.lights(0.25);
          propped(A.bapa, lt, t, { hard: 1, hz: 1.25 });
          A.ma.at(3.4, 0, -1.82);
          const fanT = lt + 0.16 * lt * lt;
          A.ma.set({ pose: { ...Q.fan(fanT), armF: [60, -130, "rest", 1], lean: 0.16 }, face: F.worried, flip: -1, t });
          // strike, carry to the wick, the lamp catches
          const strike = ramp(lt, 0.85, 1.08), reach = ramp(lt, 1.35, 2.0), drawBack = ramp(lt, 2.55, 3.1);
          const hold = { armN: [128 + 40 * strike, -118 + 12 * strike, "hold", 1], armF: [150, -128, "hold", 1], farFront: true, lean: 0.12 };
          const light = { armN: [236, -84, "hold", 1], armF: [120, -140, "rest", 1], farFront: true, lean: 0.34, tilt: 0.08 };
          const rest = { armN: [140, -110, "hold", 1], armF: [100, -150, "rest", 1], farFront: true, lean: 0.14 };
          A.jhia.at(-0.04, 0, -1.93);
          A.jhia.set({ pose: mix(mix(hold, light, reach), rest, drawBack), face: { ...F.worried, sweat: false, lookY: 0.4 }, flip: -1, t });
          const hand = A.jhia.handPos(c.camera, "N");
          const tip = hand.clone().add(V3(-0.1, 0.035, 0));
          if (reach > 0 && drawBack <= 0) tip.lerp(V3(YARD.lamp[0] + 0.02, YARD.lamp[1] + 0.13, YARD.lamp[2] + 0.02), reach);
          match.visible = lt < 2.9; match.userData.span(hand, tip);
          fire.visible = lt > 1.06 && lt < 2.75; fire.position.copy(tip);
          wick.userData.set(ramp(lt, 1.98, 2.5));
        },
      };
    },
  },
  S205_2: {
    set: "home_yard", preset: "dusk", light: { fog: "#8d7f8a", near: 1.2, far: 17, tint: "#d9c8cc" },
    build(c) {
      const jhia = c.actor("hm_jhia", { res: 0.9 });
      const wick = dimLamp(c, YARD.lamp, { s: 0.7, power: 7 });
      const haze = glow(c.root, YARD.lamp[0], YARD.lamp[1] + 0.16, YARD.lamp[2] + 0.06, 1.2, "#ffc87a", 0.9);
      smoke(c.root, 26, { at: [0.2, 0.15, -1.7], radius: 1.1, height: 1.6, size: 0.55, grow: 0.9, color: "#b8aeb4", opacity: 0.26, rate: 0.09, drift: 0.5, seed: 61 });
      return {
        cam: (u, lt) => {
          const sx = 0.05 * wave(lt, 0.42), sy = 0.035 * wave(lt, 0.55, 1.3);
          return [[0, [1.9 + sx, 1.08 + sy, -0.55], [-0.35 - sx, 0.66 - sy, -2.0], 40], [1, [1.72 + sx, 1.0 + sy, -0.62], [-0.4 - sx, 0.66 - sy, -2.05], 38]];
        },
        blur: (u, lt) => 9 + 3.5 * Math.max(0, wave(lt, 0.5)) + 1.5 * u,
        run(u, lt, t) {
          c.set.lights(0);
          const dim = clamp(1 - 0.55 * ramp(lt, 0.6, 3.3) + 0.14 * wave(lt, 1.1));
          wick.userData.set(dim); haze.material.opacity = 0.95 * dim; haze.position.x = YARD.lamp[0] + 0.09 * wave(lt, 0.7); haze.scale.setScalar(0.5 + 0.75 * dim);
          const come = clamp((lt - 0.35) / 2.9);
          jhia.at(lerp(-1.65, -0.55, come), 0, lerp(-1.7, -1.3, come));
          jhia.set({ pose: come > 0 && come < 1 ? walk(come * 8.5, {}, 0.55) : { lean: 0.14 }, face: F.worried, flip: 1, t });
        },
      };
    },
  },
  S206_1: {
    set: "home_yard", preset: "dusk",
    build(c) {
      const A = cast(c, ["bapa", "ma", "jhia"], { res: 1.3 });
      const flameGlow = glow(c.root, 0, 0, 0, 0.55, "#ffb050", 0.75);
      const light = new THREE.PointLight("#ffa44a", 4, 4, 1.8); c.root.add(light);
      return {
        cam: cam([1.05, 1.35, 2.45], [1.85, 0.98, -0.7], [1.35, 1.3, 1.85], [1.8, 1.05, -0.7], 34),
        run(u, lt, t) {
          c.set.lights(0.2);
          const lift = ramp(lt, 0.25, 1.7);
          A.jhia.at(1.12, 0, -0.62);
          const low = { armN: [165, -96, "palm", 1, "lamp", 0], armF: [60, -170, "rest", 1] };
          const high = { armN: [262, 70, "palm", 1, "lamp", 0], armF: [60, -170, "rest", 1], lean: 0.1, tilt: -0.06 };
          A.jhia.set({ pose: mix(low, high, lift), face: talk(c, t, { ...F.curious, lookX: 0.9, lookY: -0.4 }), flip: 1, t });
          held(c, A.jhia, flameGlow, "N", 0, 0.14, 0.03); light.position.copy(flameGlow.position); light.position.z += 0.15;
          flameGlow.scale.setScalar(0.52 + 0.05 * wave(t, 3.3));
          upright(A.bapa); onCot(A.bapa, 2.22); A.bapa.position.z = -0.62;
          A.bapa.set({ pose: { legs: "sit", lean: -0.08, armN: [110, -168, "rest", 1], armF: [130, -148, "rest", 1] }, face: { ...FACE.blind, lookX: -0.15, lookY: -0.5 }, flip: -1, t: 0 });
          const stop = ramp(lt, 1.7, 2.25);
          A.ma.at(3.36, 0, -1.8);
          A.ma.set({ pose: mix({ ...Q.fan(lt * 1.1), lean: 0.12 }, { armN: [100, -170, "hold", 1, "fan", 1.6], lean: 0.1, tilt: 0.06 }, stop), face: F.worried, flip: -1, t });
        },
      };
    },
  },
  S207_1: {
    set: "home_yard", preset: "dusk",
    build(c) {
      const A = cast(c, ["bapa", "jhia"], { res: 1.6 });
      return {
        cam: cam([1.88, 1.2, 1.95], [1.84, 1.08, -0.65], [1.78, 1.17, 1.55], [1.83, 1.09, -0.65], 31),
        run(u, lt, t) {
          c.set.lights(0.2);
          upright(A.bapa); onCot(A.bapa, 2.22); A.bapa.position.z = -0.62;
          const reachPose = (x, y) => ({ legs: "sit", lean: 0.02, armN: [x, y, "open", 1], armF: [130, -148, "rest", 1] });
          const found = { legs: "sit", lean: 0.04, tilt: 0.05, armN: [222, -2, "palm", 1], armF: [130, -148, "rest", 1] };
          const hand = keys(lt, [[0, reachPose(150, -90)], [0.2, reachPose(170, 40)], [0.75, reachPose(200, -70)], [1.4, found]], 0.55).pose;
          A.bapa.set({ pose: hand, face: talk(c, t, FACE.blindWorry), flip: -1, t });
          A.jhia.at(1.53, 0.06, -0.7);
          const wet = lt > 2.1;
          A.jhia.set({ pose: { view: "f", tilt: 0.02 + 0.07 * ramp(lt, 1.6, 2.2), armN: [34, -222, "rest", 1], armF: [34, -222, "rest", -1] }, face: wet ? { ...F.sad, tear: true, lookX: 0.9 } : { ...F.worried, sweat: false, lookX: 0.9 }, flip: 1, t });
        },
      };
    },
  },

  // ---------------------------------------------------------------- she runs next door
  S208_1: {
    set: "village_lane", preset: "dusk",
    build(c) {
      const A = cast(c, ["jhia", "padosi"]);
      laneGate(c);
      bicycle(c.root, 4.35, 0, -2.85, 0.04, "#2a4a8a");
      const can = group(c.root);
      cyl(0.045, 0.055, 0.11, flat("#b9bec6", 0.35, { metalness: 0.6 }), 0, 0, 0, can); cyl(0.006, 0.012, 0.13, flat("#c9ced4", 0.3, { metalness: 0.6 }), 0.065, 0.075, 0, can, { rz: -0.75 });
      return {
        cam: cam([0.7, 1.5, 2.35], [0.95, 0.92, -2.9], [2.9, 1.35, 1.8], [3.2, 0.95, -2.8], 34),
        run(u, lt, t) {
          c.set.lights(0.55);
          const run = clamp(lt / 1.75);
          // through the gate, then along the front of the houses
          const x = run < 0.35 ? lerp(0.15, 0.4, run / 0.35) : lerp(0.4, 2.82, (run - 0.35) / 0.65);
          const z = run < 0.35 ? lerp(-3.95, -2.75, run / 0.35) : lerp(-2.75, -2.55, (run - 0.35) / 0.65);
          const tug = ramp(lt, 1.75, 2.05) * (0.5 + 0.5 * wave(lt, 2.2));
          const pull = { lean: 0.06 - 0.2 * tug, armN: [216 - 40 * tug, -18 - 14 * tug, "fist", 1], armF: [180 - 30 * tug, -60, "fist", 1], farFront: true };
          A.jhia.at(x, run < 1 ? 0.05 * Math.abs(wave(lt, 2.7)) : 0, z);
          A.jhia.set({ pose: run < 1 ? walk(lt * 13, { lean: 0.22, armN: [60 + 90 * wave(lt, 2.1), -150, "fist", 1], armF: [60 - 90 * wave(lt, 2.1), -150, "fist", 1] }, 1.2) : pull, face: talk(c, t, F.fear), flip: 1, t });
          const up = ramp(lt, 1.85, 2.35);
          const nx = 3.5 + 0.05 * up;
          A.padosi.at(nx, 0, -2.66);
          const oil = { legs: "kneel", lean: 0.22, armN: [196 + 16 * wave(lt, 1.6), -128, "hold", 1], armF: [150, -140, "rest", 1], farFront: true };
          const stand = { armN: [150, -120, "open", 1], armF: [60, -190, "rest", -1], lean: 0.08 };
          A.padosi.set({ pose: up < 0.4 ? { ...oil, lean: 0.22 - 0.2 * up } : mix({ ...stand, lean: 0.3 }, stand, (up - 0.4) / 0.6), face: up > 0.2 ? F.surprised : { mouth: "flat", lookY: 0.7 }, flip: lt > 1.78 ? -1 : 1, t });
          const fall = clamp((lt - 1.85) / 0.35);
          if (fall <= 0) { held(c, A.padosi, can, "N", 0.02, 0, 0.02); can.rotation.z = -0.15; }
          else { can.position.set(lerp(3.95, 4.0, fall), lerp(0.45, 0.06, fall * fall), -2.55); can.rotation.z = -1.55 * fall; }
        },
      };
    },
  },
  S209_1: {
    set: "home_yard", preset: "dusk",
    build(c) {
      const A = cast(c, ["bapa", "padosi", "ma", "jhia"], { res: 1.25 });
      yardLamp(c);
      return {
        cam: cam([1.35, 1.6, 3.35], [2.05, 0.98, -1.1], [2.35, 1.52, 2.7], [2.2, 1.05, -1.1], 34),
        run(u, lt, t) {
          c.set.lights(0.45);
          propped(A.bapa, lt, t, { hard: 0.55, hz: 1.0, face: { ...FACE.blind, wide: true, lid: 0.05, pupil: 0.8 }, still: true });
          const rise = ramp(lt, 1.15, 1.65), ear = ramp(lt, 2.5, 2.95);
          const peer = { lean: 0.58, drop: 34, headX: 30, armN: [170, -140, "palm", 1], armF: [100, -190, "rest", 1] };
          const urge = { lean: 0.1, armN: [178, -52, "hold", 1, "phone", 0.1], armF: [190 + 14 * wave(lt, 1.4), -60, "open", 1], farFront: true };
          const call = { lean: 0.06, armN: [52, 92, "hold", 1, "phone", -0.3], armF: [150, -120, "open", 1], farFront: true };
          A.padosi.at(1.14, 0, -0.8);
          A.padosi.set({ pose: mix(mix(peer, urge, rise), call, ear), face: talk(c, t, rise < 0.5 ? { ...F.worried, lookY: 0.7 } : { ...F.firm, brow: -0.8 }), flip: 1, t });
          A.ma.at(3.36, 0, -1.8);
          A.ma.set({ pose: { ...P.clutch, tilt: 0.07 }, face: lt > 2.2 ? F.fear : F.worried, flip: -1, t });
          A.jhia.at(0.36, 0, -1.05);
          A.jhia.set({ pose: { armN: [90, -70, "fist", 1] }, face: { ...F.worried, lookY: -0.4 }, flip: 1, t });
        },
      };
    },
  },
  // ---------------------------------------------------------------- 108
  S210_1: {
    set: "village_lane", preset: "night", fillI: 1.05,
    build(c) {
      laneGate(c);
      const van = ambulance(c.root, -11, 0, -0.75);
      const sweepLight = new THREE.SpotLight("#ff3a30", 160, 18, 0.42, 0.55, 1.4); c.root.add(sweepLight, sweepLight.target);
      const door = group(van, 1.56, 0, 0.93);
      box(0.86, 1.05, 0.05, flat("#f4f4ee", 0.45), -0.43, 1.12, 0, door); box(0.86, 0.22, 0.06, flat("#0b8a64", 0.5), -0.43, 1.17, 0, door); for (let i = 0; i < 12; i++) box(0.0716, 0.13, 0.062, flat("#0b8a64", 0.5), -0.824 + i * 0.0716, i % 2 ? 0.865 : 0.995, 0, door); box(0.62, 0.36, 0.065, flat("#1d2c40", 0.15, { metalness: 0.4 }), -0.46, 1.4, 0, door);
      box(0.76, 0.96, 0.02, flat("#10141c", 0.9), 1.1, 1.11, 0.915, van, { cast: false });
      const folk = [["hm_vm1", 1.75, -2.5, 1], ["hm_vw1", 2.9, -2.1, -1], ["hm_vm2", 3.7, -0.5, -1], ["hm_vw3", -3.3, -2.75, 1], ["hm_vm3", -5.2, -2.6, 1]].map(([id, x, z, flip]) => ({ a: c.actor(id, { res: 0.8 }), x, z, flip, l: lantern(c.root) }));
      const att = c.actor("hm_attendant", { res: 1.0 });
      return {
        cam: cam([3.1, 2.05, 7.7], [-1.35, 1.25, -1.2], [1.8, 1.75, 6.5], [-0.65, 1.15, -1.2], 40),
        run(u, lt, t) {
          c.set.lights(1);
          const q = clamp(lt / 1.7), e = 1 - Math.pow(1 - q, 2.4);
          const x = lerp(-10.5, -2.35, e);
          van.position.x = x; van.userData.roll(x + 10.5);
          const phase = Math.floor(t * 3.2) % 2;
          sweepLight.color.set(phase ? "#3a6aff" : "#ff3a30");
          sweepLight.position.set(x, 2.5, -0.75); sweepLight.target.position.set(x + 6.5 * Math.sin(t * 4.2), 1.6, -7);
          sweepLight.target.updateMatrixWorld();
          for (const [i, m] of folk.entries()) {
            const aside = ramp(lt, 0.2 + i * 0.08, 1.0 + i * 0.08);
            const z = m.z + (m.z > -1 ? 0.55 : -0.35) * aside;
            m.a.at(m.x + (m.z > -1 ? 0.25 * aside : 0), 0, z);
            m.a.set({ pose: aside > 0 && aside < 1 ? walk(aside * 5, { armN: [168, -92, "hold", 1] }, 0.4) : { armN: [168, -92, "hold", 1] }, face: F.worried, flip: m.x > x ? -1 : 1, t });
            held(c, m.a, m.l, "N", 0, 0.03, 0.03);
          }
          // the door swings out; the attendant stands in the doorway, steps down in front of it and makes for the gate
          door.rotation.y = 1.3 * ramp(lt, 1.42, 1.72);
          const down = ramp(lt, 1.82, 2.22), go = clamp((lt - 2.24) / 0.76);
          att.group.visible = lt >= 1.62;
          const stepX = lerp(x + 1.06, x + 1.2, down), stepZ = lerp(0.24, 1.2, down);
          const goX = lerp(x + 1.2, 0.5, go), goZ = lerp(1.2, 0.45, go * go);
          att.at(go > 0 ? goX : stepX, go > 0 ? 0 : lerp(0.46, 0, down * down) + 0.12 * Math.sin(down * Math.PI), go > 0 ? goZ : stepZ);
          const hop = { drop: 56 * (1 - down) + 26 * Math.sin(down * Math.PI), lean: 0.1, armN: [120, -60 + 40 * Math.sin(down * Math.PI), "open", 1], armF: [-80, -90, "open", -1] };
          att.set({ pose: go > 0 ? walk(go * 7.5, {}, 0.9) : hop, face: { mouth: "flat", brow: -0.15 }, flip: 1, t });
        },
      };
    },
  },
  S211_1: {
    set: "home_yard", preset: "night", fillI: 1.15,
    build(c) {
      const A = cast(c, ["bapa", "attendant", "padosi", "ma", "jhia"], { res: 1.2 });
      const van = ambulance(c.root, -6.0, 0, 6.1, 2.214);
      yardLamp(c);
      const dir = V3(-0.84, 0, 0.53), right = V3(-0.53, 0, -0.84);       // toward the gate; screen right
      return {
        cam: cam([5.75, 2.2, -2.3], [1.3, 0.82, 0.42], [5.55, 2.12, -2.1], [0.5, 0.82, 0.9], 42),
        run(u, lt, t) {
          c.set.lights(1); c.set.gate(1); van.userData.flash(1);
          const stand = ramp(lt, 1.6, 2.2), go = clamp((lt - 2.15) / 1.31);
          const d = 2.0 * go;
          const seat = V3(2.35, 0, -0.62), base = seat.clone().addScaledVector(dir, d);
          const place = (a, depth, side, from = base) => { const p = from.clone().addScaledVector(dir, depth).addScaledVector(right, side); a.at(p.x, 0, p.z); };
          const stepping = (extra, ph, s = 0.6) => (go > 0 && go < 1 ? walk(d * 7 + ph, extra, s) : extra);
          const point = (from, depth, side) => from.clone().addScaledVector(dir, depth).addScaledVector(right, side);
          // rising: stay on bent legs until the hips are up, then straighten (hip height is continuous)
          const rise = (a, hipFrac, y0, lift) => {
            if (stand < 0.4) return { y: y0 + lift * (stand / 0.4), drop: null };
            const d0 = a.look.legL * (1 - hipFrac) - (y0 + lift) / a.unit;
            return { y: 0, drop: d0 * (1 - (stand - 0.4) / 0.6) };
          };
          // patient between the two helpers
          upright(A.bapa);
          const sitY = 0.49 - A.bapa.look.legL * 0.62 * A.bapa.unit;
          const rb = rise(A.bapa, 0.62, sitY, 0.05);
          A.bapa.at(base.x, rb.y, base.z);
          const seated = { lean: 0.1, tilt: 0.14, armN: [120, -160, "rest", 1], armF: [130, -148, "rest", 1] };
          const slump = { lean: 0.14, tilt: 0.14, armN: [-150, 36, "rest", -1], armF: [196, 30, "rest", 1] };
          const bp = mix(seated, slump, stand);
          A.bapa.set({ pose: rb.drop === null ? { ...bp, legs: "sit", lean: 0.1 + 0.4 * stand } : stepping({ ...bp, drop: rb.drop }, 0, 0.45), face: { ...FACE.ill, lid: 0.7 }, flip: -1, t });
          // attendant: kneels and checks, speaks to her, then takes the arm over his shoulder
          const checking = lt < 0.4;
          const kneel = { lean: 0.08, armN: checking ? [196, -96, "palm", 1] : [150, -92, "open", 1], armF: [110, -140, "rest", 1] };
          const carry = { lean: 0.08, armN: [120, -90, "palm", 1], armF: [-130, -80, "palm", -1] };
          const ra = rise(A.attendant, 0.56, 0, 0.06);
          const ap = point(seat, -0.08, -0.78).lerp(point(base, 0.06, -0.64), stand);
          A.attendant.at(ap.x, ra.y, ap.z);
          const kp = mix(kneel, carry, stand);
          A.attendant.set({ pose: ra.drop === null ? { ...kp, legs: "kneel" } : stepping({ ...kp, drop: ra.drop }, 1.4), face: talk(c, t, { mouth: "flat", brow: -0.15 }), flip: checking ? 1 : -1, t });
          // neighbour on the other side
          const np = point(seat, 0.55, 0.78).lerp(point(base, 0.08, 0.66), stand);
          A.padosi.at(np.x, 0, np.z);
          A.padosi.set({ pose: stepping({ armN: [190, -70, "palm", 1], lean: 0.14 }, 2.8), face: F.worried, flip: -1, t });
          place(A.ma, 1.25 + 0.55 * d, -1.55, seat);
          A.ma.set({ pose: stepping({ ...P.clutch }, 0.7, 0.5), face: F.worried, flip: 1, t });
          place(A.jhia, 0.0 + 0.6 * d, -1.72, seat);
          A.jhia.set({ pose: stepping({ armN: [90, -80, "fist", 1] }, 2.1, 0.5), face: F.worried, flip: lt < 1.8 ? 1 : -1, t });
        },
      };
    },
  },
  // ---------------------------------------------------------------- the district ward
  S212_1: {
    set: "district_ward", light: NIGHTWARD,
    build(c) {
      const A = cast(c, ["ma", "doctor", "jhia"], { res: 1.2 });
      const w = ward(c);
      return {
        cam: cam([0.0, 1.85, 4.25], [0.15, 1.08, -1.0], [-0.3, 1.68, 3.35], [0.05, 1.1, -1.0], 36),
        run(u, lt, t) {
          w.run(FACE.asleep, t);
          A.ma.at(-1.6, 0, -0.6);
          const beg = ramp(lt, 0.1, 0.7);
          A.ma.set({ pose: mix(P.clutch, { ...P.namaste, lean: 0.1, tilt: 0.08 }, beg), face: talk(c, t, { ...F.sad, lookY: 0, lookX: 0.8 }), flip: 1, t });
          const look = ramp(lt, 0.9, 1.45);
          A.doctor.at(2.34, 0, -0.9);
          A.doctor.set({ pose: mix({ ...Q.paper, tilt: 0.16 }, { ...Q.paper, armN: [150, -110, "hold", 1, "paper", 0.2], armF: [58, -118, "hold", 1], tilt: -0.02 }, look), face: look > 0.5 ? { ...F.calm, mouth: "flat", lookX: 0.8 } : F.down, flip: -1, t });
          A.jhia.at(1.3, 0, -0.66);
          A.jhia.set({ pose: { armN: [150, 24, "hold", 1], lean: 0.04 }, face: { ...F.worried, sweat: false, lookY: -0.4 }, flip: -1, t });
        },
      };
    },
  },
  ...angles("S213", 1, {
    set: "district_ward", light: NIGHTWARD,
    build(c) {
      const A = cast(c, ["ma", "doctor", "jhia"], { res: 1.4 });
      const w = ward(c);
      return {
        cam: cam([-0.15, 1.52, 2.55], [-0.5, 1.12, -0.8], [0.05, 1.46, 1.85], [-0.32, 1.17, -0.8], 36),
        run(u, lt, t) {
          w.run(FACE.asleep, t);
          const open = { armN: [196, -62, "open", 1], armF: [60, -190, "rest", -1] };
          const liver = { armN: [34, -150, "palm", 1], armF: [-96, -214, "rest", -1], tilt: 0.13 };
          const acid = { armN: [168, -44, "palm", -1], armF: [150, -100, "open", 1], farFront: true };
          const pose = keys(lt, [[0, { armN: [-30, -226, "rest", 1], armF: [48, -226, "rest", -1] }], [0.25, open], [1.75, liver], [3.6, acid]], 0.45).pose;
          A.doctor.at(0.18, 0, -0.74);
          A.doctor.set({ pose, face: talk(c, t, { ...F.calm, mouth: "flat", lookX: 0.8, lookY: lt > 2 && lt < 3.6 ? 0.5 : 0, brow: -0.25 }), flip: -1, t });
          A.ma.at(-1.72, 0, -0.82);
          A.ma.set({ pose: { ...P.clutch, tilt: lt > 4.3 ? 0.12 : 0.02 }, face: { ...F.worried, sweat: false, lookY: lt > 2.1 && lt < 3.9 ? 0.55 : 0 }, flip: 1, t });
          A.jhia.at(1.85, 0, -0.86);
          A.jhia.set({ pose: {}, face: { ...F.worried, sweat: false, lookY: -0.6 }, flip: -1, t });
        },
      };
    },
  }, [
    cam([-0.15, 1.52, 2.55], [-0.5, 1.12, -0.8], [0.05, 1.46, 1.85], [-0.32, 1.17, -0.8], 36),
    cam([0.62, 1.5, 1.55], [0.2, 1.34, -0.74], [0.42, 1.49, 1.28], [0.2, 1.33, -0.74], 32),
    { cam: cam([-0.85, 1.36, 1.35], [-1.72, 1.24, -0.82], [-1.0, 1.36, 1.05], [-1.72, 1.24, -0.82], 32), hide: ["doctor"] },
  ], [0.34, 0.38, 0.28]),
  ...angles("S214", 1, {
    set: "district_ward", light: NIGHTWARD,
    build(c) {
      const A = cast(c, ["ma", "doctor", "jhia"], { res: 1.4 });
      const w = ward(c);
      return {
        cam: cam([-1.9, 1.62, 2.5], [0.12, 1.14, -0.75], [-1.58, 1.55, 2.0], [0.2, 1.16, -0.75], 36),
        run(u, lt, t) {
          w.run(FACE.asleep, t);
          const no = ramp(lt, 2.45, 2.7) - ramp(lt, 3.75, 4.1);
          const palm = { armN: [172, -20, "open", -1] };
          const pose = mix({ armN: [196, -76, "open", 1], armF: [60, -190, "rest", -1] }, palm, ramp(lt, 2.35, 2.75));
          A.doctor.at(0.4, 0, -0.55);
          A.doctor.set({ pose: { ...pose, headX: 22 * no * wave(lt, 1.55), tilt: 0.08 * no * wave(lt, 1.55) }, face: talk(c, t, { ...F.calm, mouth: "flat", lookX: 0.8 * (1 - no) + 0.8 * no * wave(lt, 1.55), brow: -0.35 }), flip: -1, t });
          const cover = ramp(lt, 2.85, 3.35);
          A.ma.at(-1.65, 0, 0.2);
          A.ma.set({ pose: mix({ armN: [96, -170, "rest", 1], armF: [48, -226, "rest", -1] }, { armN: [112, 106, "palm", 1], armF: [96, -110, "rest", 1], farFront: false, tilt: 0.1 }, cover), face: cover > 0.5 ? { ...F.grief, tear: false } : { ...F.worried, sweat: false }, flip: 1, t });
          A.jhia.at(0.98, 0, -0.45);
          A.jhia.set({ pose: { tilt: -0.08 }, face: { ...F.worried, sweat: false, lookY: -0.85, lookX: 0.7 }, flip: -1, t });
        },
      };
    },
  }, [
    cam([-1.9, 1.62, 2.5], [0.12, 1.14, -0.75], [-1.58, 1.55, 2.0], [0.2, 1.16, -0.75], 36),
    cam([0.9, 1.5, 1.5], [0.4, 1.32, -0.55], [0.7, 1.49, 1.25], [0.4, 1.32, -0.55], 32),
    { cam: cam([-0.85, 1.38, 2.05], [-1.65, 1.2, 0.2], [-1.02, 1.37, 1.7], [-1.65, 1.2, 0.2], 34), hide: ["doctor"] },
  ], [0.34, 0.36, 0.3]),
  S215_1: {
    set: "district_ward", light: NIGHTWARD,
    build(c) {
      const A = cast(c, ["doctor", "jhia"], { res: 1.4 });
      const w = ward(c);
      const spot = glow(c.root, 0, 0, 0, 0.17, "#fff6c8", 0.5), beam = mesh(new THREE.CylinderGeometry(0.012, 0.09, 1, 18, 1, true), new THREE.MeshBasicMaterial({ color: "#fff2b0", transparent: true, opacity: 0.28, depthWrite: false, side: THREE.DoubleSide }), 0, 0, 0, c.root, { cast: false, receive: false });
      return {
        cam: cam([-0.15, 1.52, 1.6], [-0.35, 1.06, -1.1], [-0.62, 1.34, 0.62], [-0.56, 1.1, -0.98], 31),
        run(u, lt, t) {
          w.run({ mouth: "flat", brow: -0.7, curve: -0.3, wide: true, pupil: 1.3, lookX: 0.35, lookY: 0, noBlink: true }, t, { still: true });
          const q = ramp(lt, 0.45, 2.75), lower = ramp(lt, 3.05, 3.55);
          const shine = { lean: 0.44, tilt: 0.08, armN: [lerp(238, 166, q), lerp(46, 64, q), "hold", 1, "penlight", 2.2], armF: [70, -150, "rest", 1] };
          const write = { armN: [150, -16, "hold", 1, "paper", 0.1], armF: [112 + 18 * wave(lt, 2.4), -18 + 8 * wave(lt, 4.8), "hold", 1, "stylus", 0], farFront: true, lean: 0.1, tilt: 0.14 };
          A.doctor.at(-0.08, 0, -1.93);
          A.doctor.set({ pose: mix(shine, write, lower), face: lower > 0.5 ? F.down : { ...F.firm, lookY: 0.8 }, flip: -1, t });
          const eye = V3(lerp(-0.765, -0.58, q), 0.955, -0.93);
          const on = lt > 0.15 && lower < 0.4;
          spot.visible = beam.visible = on;
          if (on) {
            spot.position.copy(eye);
            const from = A.doctor.handPos(c.camera, "N"); from.y += 0.02;
            const d = eye.clone().sub(from), L = d.length();
            beam.position.copy(from).addScaledVector(d, 0.5); beam.scale.set(1, L, 1); beam.quaternion.setFromUnitVectors(V3(0, -1, 0), d.divideScalar(L));
          }
          A.jhia.at(0.45, 0, -0.86);
          A.jhia.set({ pose: { armN: [100, -80, "fist", 1] }, face: { ...F.worried, sweat: false, lookX: 0.8, lookY: -0.1 }, flip: -1, t });
        },
      };
    },
  },
  S216_1: {
    set: "district_ward", light: NIGHTWARD,
    build(c) {
      const A = cast(c, ["doctor", "jhia"], { res: 1.4 });
      const w = ward(c);
      return {
        cam: cam([2.45, 0.9, 1.9], [1.62, 1.04, -0.62], [2.1, 0.86, 1.55], [1.66, 1.06, -0.62], 36),
        run(u, lt, t) {
          w.run(FACE.asleep, t);
          const tug = (ramp(lt, 0.05, 0.3) - ramp(lt, 1.7, 2.0)) * Math.max(0, wave(lt, 1.7));
          A.jhia.at(1.93, 0, -0.54);
          A.jhia.set({ pose: { lean: 0.03 - 0.1 * tug, tilt: -0.1, armN: [214 - 50 * tug, -62 - 6 * tug, "fist", 1], armF: [48, -200, "rest", -1] }, face: talk(c, t, { ...F.pleading, lookY: -0.8, lookX: 0.7 }), flip: -1, t });
          const turned = lt > 1.15;
          const note = { armN: [158, -92, "hold", 1, "paper", 0.1], armF: [112, -86, "hold", 1, "stylus", 0], farFront: true, tilt: 0.14 };
          const toHer = { armN: [-10, -212, "hold", 1, "paper", 0.5], armF: [60, -200, "rest", -1], lean: 0.1, tilt: 0.16 };
          A.doctor.at(1.22 + 0.025 * tug, 0, -0.66);
          A.doctor.set({ pose: mix(note, toHer, ramp(lt, 1.15, 1.7)), face: turned ? { ...F.calm, mouth: "flat", lookY: 0.8, brow: -0.4 } : F.down, flip: turned ? 1 : -1, t });
        },
      };
    },
  },
  ...angles("S217", 1, {
    set: "district_ward", light: NIGHTWARD,
    build(c) {
      const A = cast(c, ["doctor", "jhia", "ma"], { res: 1.4 });
      const w = ward(c);
      const wood = pbr("rough_wood", 1, "#8a5528", 0.85, { boost: 1.2 });
      cyl(0.17, 0.17, 0.05, wood, 0.34, 0.47, -0.78, c.root, { seg: 20 });
      for (const [dx, dz] of [[-0.11, -0.11], [0.11, -0.11], [-0.11, 0.11], [0.11, 0.11]]) cyl(0.018, 0.022, 0.46, wood, 0.34 + dx, 0.23, -0.78 + dz, c.root);
      return {
        cam: cam([2.4, 1.38, 2.7], [0.98, 0.98, -0.85], [2.08, 1.22, 1.72], [1.2, 0.98, -0.8], 36),
        run(u, lt, t) {
          w.run(FACE.asleep, t);
          const down = ramp(lt, 0.05, 1.0), back = ramp(lt, 6.7, 7.5);
          A.doctor.at(1.38, 0, -0.46);
          const reach = { armN: [250, -22, "palm", 1], armF: [90, -170, "rest", 1], lean: 0.2 };
          const away = { lean: 0.05, tilt: -0.09, headX: -22, armN: [250, -22, "palm", 1], armF: [60, -180, "rest", 1] };
          const sink = clamp(down / 0.75);
          const pose = sink < 1 ? { ...mix({}, reach, sink), drop: A.doctor.look.legL * 0.44 * sink } : { ...mix(reach, away, back), legs: "kneel" };
          const grave = talk(c, t, { mouth: "flat", brow: -1.0, curve: -0.85, lid: 0.18, lookX: lerp(0.8, -1.1, back) });
          // the wide E/I visemes show teeth and read as a smile: keep her mouth narrow
          if (grave.vis === "E" || grave.vis === "I") { grave.vis = "A"; grave.open *= 0.35; } else if (grave.vis) grave.open *= 0.6;
          A.doctor.set({ pose, face: grave, flip: 1, t });
          A.jhia.at(2.17, 0, -0.54);
          A.jhia.set({ pose: { armN: [20, -220, "rest", 1], armF: [48, -200, "rest", -1], tilt: lt > 5.4 ? 0.12 : 0 }, face: lt > 5.4 ? { ...F.sad, mouth: "flat" } : { ...F.worried, sweat: false, mouth: "flat", lookX: 0.8 }, flip: -1, t });
          sitAt(A.ma, 0.36, 0.5, -0.74);
          A.ma.set({ pose: { legs: "sit", lean: 0.2, tilt: 0.12, armN: [212, -66, "palm", 1], armF: [180, -80, "palm", 1], farFront: true }, face: { ...F.sad, lookY: 0.7 }, flip: -1, t });
        },
      };
    },
  }, [
    cam([2.4, 1.38, 2.7], [0.98, 0.98, -0.85], [2.08, 1.22, 1.72], [1.2, 0.98, -0.8], 36),
    cam([2.0, 1.12, 1.85], [1.6, 0.95, -0.5], [1.78, 1.04, 1.55], [1.55, 0.95, -0.5], 34),
    { cam: cam([2.9, 0.98, 1.2], [2.17, 1.0, -0.54], [2.65, 1.0, 1.0], [2.17, 1.0, -0.54], 30), hide: ["doctor"] },
    cam([1.2, 1.35, 2.3], [0.5, 0.95, -0.78], [0.85, 1.28, 1.95], [0.42, 0.95, -0.78], 34),
  ], [0.2, 0.28, 0.24, 0.28]),
  // ---------------------------------------------------------------- thirty-eight lamps; a register left blank
  ...angles("S108", 1, {
    set: "village_lane", preset: "night", fillI: 0.95, tint: "#c79c84",
    build(c) {
      const at = lampRows(38, { x0: -3.4, dx: 0.38, z0: 0.15, dz: 0.62, rows: 2, y: 0.01 });
      const glowAll = diyas(c, at, { s: 1.1, halo: 0.42, lights: 4, power: 3.2 });
      const woman = c.actor("hm_vm2", { res: 1.4 });       // the villager who lights them (dhoti: knee and foot stay visible)
      const shade = mesh(new THREE.CircleGeometry(0.46, 28).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: "#000000", transparent: true, opacity: 0.42, depthWrite: false }), 4.05, 0.012, 0.22, c.root, { cast: false, receive: false });
      shade.scale.set(1.15, 1, 0.55);
      const taper = stick(c.root, "#8a5a30", 0.008), fire = flameAt(c.root, 1.2);
      return {
        cam: cam3([[-1.2, 3.75, 6.45], [0.05, 0.0, 0.3], 38], [[0.55, 2.5, 4.6], [1.45, 0.15, 0.2], 37], [[2.1, 1.68, 3.5], [3.05, 0.47, 0.2], 36], 0.5),
        run(u, lt, t) {
          c.set.lights(0.3);
          // the last three of the thirty-eight, one after another
          const lit = 35 + ramp(lt, 1.35, 1.7) + ramp(lt, 3.0, 3.35) + ramp(lt, 4.65, 5.0);
          glowAll(t, lit);
          const aim = (i) => V3(at[i][0], at[i][1] + 0.12, at[i][2]);
          const tip = aim(35).lerp(aim(36), ramp(lt, 1.95, 2.85)).lerp(aim(37), ramp(lt, 3.6, 4.5));
          tip.y += 0.12 * Math.sin(Math.PI * clamp((lt - 1.95) / 0.9)) + 0.12 * Math.sin(Math.PI * clamp((lt - 3.6) / 0.9)) + 0.3 * ramp(lt, 5.15, 5.9);
          const lean = clamp((3.55 - tip.x) / 0.6);
          woman.at(4.05, 0, 0.22);
          woman.set({ pose: { legs: "kneel", lean: 0.3 + 0.12 * lean - 0.2 * ramp(lt, 5.15, 5.9), tilt: 0.14, armN: [186 + 40 * lean, -150 + 60 * ramp(lt, 5.15, 5.9), "hold", 1], armF: [70, -170, "rest", 1] }, face: { ...F.down, mouth: "flat", brow: -0.8 }, flip: -1, t });
          const hand = woman.handPos(c.camera, "N");
          taper.userData.span(hand, tip); fire.position.copy(tip);
        },
      };
    },
  }, [
    cam([-1.2, 3.75, 6.45], [0.05, 0.0, 0.3], [0.55, 2.5, 4.6], [1.45, 0.15, 0.2], 38),
    cam([2.9, 1.95, 5.6], [3.6, 0.78, 0.2], [3.5, 1.5, 4.6], [3.85, 0.62, 0.2], 36),
  ], [1, 1]),
  ...angles("S108", 3, {
    set: "inquiry_room",
    build(c) {
      const book = group(c.root, 0.36, 0.996, -1.76, -0.04);
      box(1.0, 0.004, 0.74, flat("#33251a", 0.95), 0.28, 0.992, -1.6, c.root);          // desk blotter: leaves only the one register on the table
      const ruled = canvasTex(512, 640, (q, W, H) => { q.fillStyle = "#fbf6e6"; q.fillRect(0, 0, W, H); q.strokeStyle = "#a8c0d8"; q.lineWidth = 3; for (let y = 90; y < H - 30; y += 42) { q.beginPath(); q.moveTo(24, y); q.lineTo(W - 24, y); q.stroke(); } q.strokeStyle = "#d9908a"; q.beginPath(); q.moveTo(80, 20); q.lineTo(80, H - 20); q.stroke(); });
      const paper = new THREE.MeshStandardMaterial({ map: ruled, color: "#b6b2a6", roughness: 0.95, side: THREE.DoubleSide });
      box(0.7, 0.012, 0.45, flat("#1f5a4a", 0.7), 0, 0, 0, book);
      for (const s of [-1, 1]) { box(0.325, 0.014, 0.42, flat("#bdb49a", 0.95), s * 0.167, 0.012, 0, book); mesh(new THREE.PlaneGeometry(0.325, 0.42).rotateX(-Math.PI / 2), paper, s * 0.167, 0.0205, 0, book, { cast: false }); }
      box(0.01, 0.018, 0.43, flat("#b9ac8a", 0.9), 0, 0.014, 0, book);
      const leafPivot = group(book, 0, 0.026, 0);
      const pg = new THREE.PlaneGeometry(0.322, 0.418, 16, 1).rotateX(-Math.PI / 2).translate(0.161, 0, 0);
      const turning = paper.clone(); turning.emissive.set("#5a5244");      // the leaf in the air stays readable from below
      const page = mesh(pg, turning, 0, 0, 0, leafPivot), base = pg.attributes.position.array.slice();
      // an inked hand (0.18 m wrist to fingertip against a 0.32 m page); the sleeve runs out of the frame, an official shows only as a hand and a sleeve
      const hand = cartoonHand(c.root, 0.3, { sleeve: "#a8925f", curls: [0.5, 0.8] });
      const pen = stick(c.root, "#1c2a52", 0.0085), nib = stick(c.root, "#c9ced4", 0.0045);
      for (const m of [pen, nib]) { m.material = m.material.clone(); m.material.depthTest = false; m.renderOrder = 21; }   // the pen lies over the drawn fingers
      // calendar leaf that lifts in the draught of the fan
      const calLeaf = group(c.root, 1.9, 2.832, -3.478);
      const calTex = canvasTex(512, 436, (q, W, H) => { q.fillStyle = "#fbf8ee"; q.fillRect(0, 0, W, H); q.fillStyle = "#23191a"; q.textAlign = "center"; q.textBaseline = "middle"; q.font = '800 270px "Noto Sans Oriya", sans-serif'; q.fillText("୮", W / 2, H * 0.52); q.strokeStyle = "#c9bfa4"; q.lineWidth = 8; q.strokeRect(4, 4, W - 8, H - 8); });
      mesh(new THREE.PlaneGeometry(1.0, 0.852).translate(0, -0.426, 0), new THREE.MeshStandardMaterial({ map: calTex, color: "#bcb6a8", roughness: 0.95, side: THREE.DoubleSide }), 0, 0, 0, calLeaf);
      return {
        cam: cam3([[0.08, 1.8, -0.55], [0.36, 1.0, -1.74], 36], [[-0.1, 1.85, 0.95], [0.92, 1.46, -2.45], 45], [[-0.22, 1.9, 1.45], [0.95, 1.5, -2.5], 42], 0.48),
        run(u, lt, t) {
          c.set.date(8, "ଡିସେମ୍ବର");
          const turn = ramp(lt, 0.55, 1.95);
          const a = Math.PI * turn, curl = Math.sin(a);
          leafPivot.rotation.z = a;
          leafPivot.position.y = 0.026 - 0.002 * turn;
          const pos = pg.attributes.position;
          for (let i = 0; i < pos.count; i++) { const x = base[i * 3]; pos.setY(i, -0.05 * curl * Math.pow(x / 0.322, 2)); }
          pos.needsUpdate = true; pg.computeVertexNormals();
          // the hand carries the page over, then comes back and waits with the pen above the fresh sheet
          const r = 0.31;
          const edge = V3(0.36 + r * Math.cos(a), 1.03 + r * Math.sin(a) * 0.8, -1.65);
          const wait = V3(0.53, 1.115, -1.64);
          const grab = ramp(lt, 0.15, 0.55), ret = ramp(lt, 2.05, 2.75);
          const p = wait.clone().lerp(edge, grab).lerp(wait, ret);
          p.y += 0.08 * Math.sin(Math.PI * ret);
          hand.userData.curl(0.8 - 0.3 * grab * (1 - ret));
          hand.userData.faceCam(c.camera, 0.55, -0.2);
          hand.userData.tipTo(V3(p.x, p.y + 0.02, p.z + 0.03));
          const tipAt = V3(p.x, p.y + 0.02, p.z + 0.03);
          pen.userData.span(tipAt.clone().add(V3(0.05, 0.1, 0.06)), tipAt.clone().add(V3(0.004, 0.008, 0.005)));
          nib.userData.span(tipAt.clone().add(V3(0.004, 0.008, 0.005)), tipAt);
          const lift = ramp(lt, 2.9, 3.5);
          calLeaf.rotation.x = -lift * (0.55 + 0.34 * wave(lt, 0.85) + 0.07 * wave(lt, 3.1));
          calLeaf.rotation.y = 0.04 * lift * wave(lt, 1.3);
        },
      };
    },
  }, [
    cam([0.08, 1.8, -0.55], [0.36, 1.0, -1.74], [0.2, 1.6, -0.1], [0.42, 1.04, -1.74], 36),
    cam([-0.1, 1.85, 0.95], [0.92, 1.46, -2.45], [-0.22, 1.9, 1.45], [0.95, 1.5, -2.5], 45),
  ], [1, 1]),
};
