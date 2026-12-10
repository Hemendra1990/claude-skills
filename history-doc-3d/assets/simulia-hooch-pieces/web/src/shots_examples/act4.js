// Act 4: the four things to know (S500-S504, S506), the father who lived (S507-S510), what is real (S511),
// the ending (S512), the lead-in to the song (S513) and the two source cards (S900, S901).
import { cam, talk, keys, lookTo, stroll, sitAt, k } from "./lib.js";
import { THREE, F, Q, FACE, mix, clamp, lerp, smooth, rnd, mesh, box, cyl, flat, glow, lamp, YARD, cast, lie, yardLamp, keypadPhone, diyas, lampRows } from "./village_common.js";
import { ambulance, bicycle } from "../sets/village.js";
import { mist, flock, ticker } from "../world/alive.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const group = (parent, x = 0, y = 0, z = 0, ry = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g); return g; };

// ---------------------------------------------------------------- one acted beat, several cameras
// The action of a beat runs once, on beat time; each cut only changes the lens (lib.js splitShots, for part of a scene).
// shares = relative lengths of the beat's shots (the same numbers as in story.json). A camera is keys, a (u, lt) function,
// or { cam, hide: [who], extra(c, cast) -> post(L, t) }: hide leaves the named cast out of that angle (a reaction shot without
// the speaker), extra adds an insert prop that is drawn after the beat's own staging each frame.
function beatWindow(c, shares, j) {
  const d = c.shot.t1 - c.shot.t0, unit = d / shares[j], sum = shares.reduce((a, b) => a + b, 0);
  const t0 = c.shot.t0 - unit * shares.slice(0, j).reduce((a, b) => a + b, 0);
  return { t0, t1: t0 + unit * sum, T: unit * sum };
}
function angles(scene, first, def, cams, shares) {
  const out = {};
  cams.forEach((cm, j) => {
    const o = Array.isArray(cm) || typeof cm === "function" ? { cam: cm } : cm;
    out[`${scene}_${first + j}`] = {
      ...def,
      build(c) {
        const w = beatWindow(c, shares, j), sc = Object.create(c), made = [];
        sc.dur = w.T; sc.at = (f) => f * w.T; sc.beat = w; sc.item = w;
        sc.actor = (id, op) => { const a = c.actor(id, op); made.push(a); return a; };
        const b = def.build(sc), post = o.extra?.(sc, made);
        const gone = (o.hide || []).map((n) => (n.startsWith("hm_") ? n : "hm_" + n));
        return {
          ...b, cam: o.cam,
          run(u, lt, t) { const L = t - w.t0; b.run?.(L / w.T, L, t); post?.(L, t); for (const a of made) if (gone.includes(a.lookId)) a.group.visible = false; },
        };
      },
    };
  });
  return out;
}

// ---------------------------------------------------------------- people
// from standing on the ground to sitting on a seat (k 0..1); hips move smoothly, legs switch at the end
function sitDown(a, from, to, seatY, kk) {
  const L = a.look.legL, ys = seatY - L * 0.62 * a.unit + 0.02;
  a.at(lerp(from[0], to[0], kk), lerp(0, ys, kk) + (from[1] || 0) * (1 - kk), lerp(from[2], to[1], kk));
  return kk >= 1 ? { legs: "sit" } : { legs: "stand", drop: L * 0.38 * kk };
}
// seated villager on the veranda or cot: no floating blob shadow under the seat
const seated = (a, x, seatY, z) => { sitAt(a, x, seatY, z); if (a.shadow) a.shadow.visible = false; return a; };
const shade = (a, on) => { if (a.shadow) a.shadow.visible = on; };
const FIRM = { mouth: "set", brow: 0.25, lid: 0.18, curve: -0.1 };
const TENDER = { mouth: "set", brow: -0.5, lid: 0.18, curve: 0.25 };   // soft, closed mouth: never a laugh beside the sick
const CALM_SHUT = { mouth: "flat", brow: -0.15, lid: 0.15, curve: 0 };
const COT_Z = -0.56;   // seat on the front of the cot, clear of its rail
const SIT = { legs: "sit", armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1] };

// ---------------------------------------------------------------- props
// the low bulb by the tulsi hangs in mid-air by itself: give it a post
const tulsiPost = (c) => {
  cyl(0.018, 0.024, 0.92, flat("#6a4426", 0.85), -2.9, 0.46, -0.62, c.root);
};
const canvasTex = (w, h, draw) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h; draw(cv.getContext("2d"), w, h);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
};
const INK = new THREE.MeshBasicMaterial({ color: "#2a1a14", side: THREE.BackSide });
const PAPER = "#f3f0e8";   // the cast's paper-white ink skin
function inked(geo, mat, parent, grow = 0.004) {
  const m = new THREE.Mesh(geo, mat); m.castShadow = true; parent.add(m);
  geo.computeBoundingBox(); const s = new THREE.Vector3(); geo.boundingBox.getSize(s);
  const o = new THREE.Mesh(geo, INK); o.scale.set(1 + (2 * grow) / Math.max(s.x, 1e-3), 1 + (2 * grow) / Math.max(s.y, 1e-3), 1 + (2 * grow) / Math.max(s.z, 1e-3)); m.add(o);
  return m;
}
// the daughter's exercise book, open and lying flat; spine along z, top of the page toward -z.
// userData.lift(k) raises the top right-hand leaf in the breeze
function openBook(parent, x, y, z, ry = 0, s = 1) {
  const g = group(parent, x, y, z, ry); g.scale.setScalar(s);
  const ruled = (seed) => canvasTex(256, 340, (q, w, h) => {
    q.fillStyle = "#d9d2bc"; q.fillRect(0, 0, w, h);
    q.strokeStyle = "#9db4d8"; q.lineWidth = 2; for (let i = 0; i < 11; i++) { q.beginPath(); q.moveTo(0, 42 + i * 27); q.lineTo(w, 42 + i * 27); q.stroke(); }
    q.strokeStyle = "#d9706a"; q.beginPath(); q.moveTo(30, 0); q.lineTo(30, h); q.stroke();
    // a child's handwriting: rounded loops, deliberately not readable words
    q.strokeStyle = "#223a78"; q.lineWidth = 4; q.lineCap = "round";
    for (let i = 0; i < 8; i++) {
      let px = 42;
      const end = 150 + rnd(i, seed) * 90;
      while (px < end) { const r = 6 + rnd(px, seed + i) * 4; q.beginPath(); q.arc(px + r, 34 + i * 27, r, 0.4 + rnd(px, 3) * 2, 5.4 + rnd(px, 5)); q.stroke(); px += r * 2 + 5 + (rnd(px, 7) > 0.75 ? 10 : 0); }
    }
  });
  const cover = flat("#2f6fb0", 0.7);
  box(0.44, 0.008, 0.3, cover, 0, 0.004, 0, g);
  const page = (seed) => new THREE.MeshStandardMaterial({ map: ruled(seed), roughness: 0.92, side: THREE.DoubleSide });
  for (const [side, seed] of [[-1, 3], [1, 9]]) {
    box(0.205, 0.012, 0.28, flat("#c9c2ac", 0.95), side * 0.106, 0.014, 0, g);
    mesh(new THREE.PlaneGeometry(0.205, 0.28).rotateX(-Math.PI / 2), page(seed), side * 0.106, 0.0208, 0, g, { cast: false });
  }
  box(0.008, 0.006, 0.282, flat("#b9b09a", 0.9), 0, 0.019, 0, g);
  const hinge = group(g, 0, 0.023, 0);
  const geo = new THREE.PlaneGeometry(0.2, 0.275, 12, 1).rotateX(-Math.PI / 2).translate(0.102, 0, 0);
  const leaf = new THREE.Mesh(geo, page(21)); leaf.castShadow = true; hinge.add(leaf);
  const base = geo.attributes.position.array.slice();
  g.userData.lift = (kk) => {
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const px = base[i * 3], a = kk * (1.5 + 1.1 * (px / 0.2)); // the outer edge curls up first
      p.setXY(i, px * Math.cos(a * 0.75), px * Math.sin(a * 0.75));
    }
    p.needsUpdate = true; geo.computeVertexNormals();
  };
  g.userData.lift(0);
  return g;
}
// a lamp whose flame this shot controls: v = brightness 0 (unlit) .. 1, calm 0 (flickering) .. 1 (steady)
function shotLamp(c, at, { s = 0.62, power = 5, state = () => [1, 0] } = {}) {
  const g = lamp(c.root, at[0], at[1], at[2], { s, light: true, power, seed: 5 });
  const flame = g.children[1], halo = g.children[2], pl = g.children[3];
  ticker(c.root, (t) => {
    const [v, calm] = state(t - (c.beat ? c.beat.t0 : c.shot.t0));
    const f = 1 + (0.13 * Math.sin(t * 13 + 5) + 0.09 * Math.sin(t * 29 + 15)) * (1 - calm);
    flame.visible = halo.visible = v > 0.02;
    flame.scale.set(Math.min(1.25, v), f * v, Math.min(1.25, v)); flame.position.y = 0.11 * s + 0.11 * s * f * v;
    halo.scale.setScalar(1.1 * s * (0.92 + 0.12 * f) * v);
    pl.intensity = power * v * (0.8 + 0.25 * f);
  });
  return g;
}
function sickle3d(parent, x, y, z, ry = 0, s = 1) {
  const g = group(parent, x, y, z, ry); g.scale.setScalar(s);
  inked(new THREE.CylinderGeometry(0.026, 0.03, 0.2, 12).rotateZ(Math.PI / 2), flat("#7a4a28", 0.8), g).position.set(-0.1, 0.028, 0);
  const sh = new THREE.Shape();
  sh.moveTo(0, -0.02); sh.bezierCurveTo(0.2, -0.05, 0.34, 0.1, 0.25, 0.25); sh.bezierCurveTo(0.26, 0.11, 0.16, 0.03, 0, 0.02); sh.closePath();
  const blade = inked(new THREE.ExtrudeGeometry(sh, { depth: 0.014, bevelEnabled: false }).rotateX(-Math.PI / 2), flat("#c3ccd6", 0.3, { metalness: 0.5 }), g, 0.003);
  blade.position.set(0, 0.02, 0);
  return g;
}
function stool(parent, x, z, h = 0.4, w = 0.46) {
  const g = group(parent, x, 0, z), wood = flat("#8a5528", 0.8);
  box(w, 0.06, w * 0.8, wood, 0, h - 0.03, 0, g);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(0.028, 0.034, h - 0.05, wood, sx * (w / 2 - 0.05), (h - 0.05) / 2, sz * (w * 0.4 - 0.05), g);
  return g;
}
// blanket over a patient's lower body in the ward bed, front face at z
function blanket(c, x0, x1, top, z) {
  const m = flat("#7cbca6", 0.95), w = x1 - x0, xm = (x0 + x1) / 2;
  box(w, top - 0.62, 0.62, m, xm, (top + 0.62) / 2, z - 0.31, c.root);
  cyl((top - 0.62) / 2, (top - 0.62) / 2, w, m, xm, (top + 0.62) / 2, z - 0.02, c.root, { rz: Math.PI / 2 });
  box(0.16, 0.05, 0.66, flat("#f4f2ea", 0.95), x0 + 0.08, top + 0.01, z - 0.31, c.root);
}
// a bedside machine on wheels (no brand, no readable text)
function medCart(parent) {
  const g = group(parent), body = flat("#e9edf0", 0.45), steel = flat("#9aa6b2", 0.35, { metalness: 0.5 }), dark = flat("#26303c", 0.4);
  box(0.62, 0.07, 0.5, steel, 0, 0.14, 0, g);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) mesh(new THREE.TorusGeometry(0.045, 0.025, 8, 16), dark, sx * 0.26, 0.07, sz * 0.2, g);
  box(0.46, 0.62, 0.38, body, 0, 0.5, 0, g); box(0.38, 0.03, 0.01, steel, 0, 0.62, 0.196, g);
  for (let i = 0; i < 3; i++) cyl(0.035, 0.035, 0.03, flat(["#d9524a", "#3aa864", "#e3a91f"][i], 0.4), -0.12 + i * 0.12, 0.42, 0.2, g, { rx: Math.PI / 2 });
  box(0.07, 0.2, 0.07, steel, 0, 0.9, 0, g);
  box(0.5, 0.34, 0.12, dark, 0, 1.14, 0, g);
  const cv = document.createElement("canvas"); cv.width = 256; cv.height = 160; const q = cv.getContext("2d");
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
  mesh(new THREE.PlaneGeometry(0.43, 0.27), new THREE.MeshBasicMaterial({ map: tx, toneMapped: false }), 0, 1.14, 0.062, g, { cast: false });
  box(0.07, 0.07, 0.5, steel, 0.33, 0.86, 0, g); // push handle
  ticker(g, (t) => {
    q.fillStyle = "#08201a"; q.fillRect(0, 0, 256, 160); q.lineWidth = 6;
    ["#4dff9a", "#ffd25a"].forEach((col, r) => { q.strokeStyle = col; q.beginPath(); for (let x = 0; x <= 256; x += 6) { const y = 48 + r * 64 + Math.sin(x * 0.07 - t * (4 + r)) * 18; x ? q.lineTo(x, y) : q.moveTo(x, y); } q.stroke(); });
    tx.needsUpdate = true;
  });
  return g;
}
const tubeLine = (parent, pts, r, mat) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => V(...p))), 28, r, 6), mat, 0, 0, 0, parent, { cast: false });

// the ward door seen from the corridor: partition wall, open leaf, morning light behind, a bench beside it
function wardDoor(c) {
  const g = group(c.root, 0, 0, 0), wall = flat("#cfe3d6", 0.94), dado = flat("#5f9a8c", 0.7), frame = flat("#8a5a34", 0.7), wood = flat("#a86a3a", 0.75);
  const L = -1.55, R = 0.05, H = 2.35;
  box(L + 8, 5, 0.2, wall, (L - 8) / 2, 2.5, -0.1, g); box(8 - R, 5, 0.2, wall, (R + 8) / 2, 2.5, -0.1, g); box(R - L, 5 - H, 0.2, wall, (L + R) / 2, (5 + H) / 2, -0.1, g);
  box(L + 8, 1.0, 0.02, dado, (L - 8) / 2, 0.5, 0.01, g); box(8 - R, 1.0, 0.02, dado, (R + 8) / 2, 0.5, 0.01, g);
  for (const x of [L, R]) box(0.1, H + 0.05, 0.28, frame, x, H / 2, -0.1, g);
  box(R - L + 0.1, 0.1, 0.28, frame, (L + R) / 2, H + 0.03, -0.1, g);
  // light beyond the door
  const sky = canvasTex(64, 256, (q, w, h) => { const gr = q.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#fff6da"); gr.addColorStop(0.6, "#ffe6ae"); gr.addColorStop(1, "#f2c987"); q.fillStyle = gr; q.fillRect(0, 0, w, h); });
  mesh(new THREE.PlaneGeometry(3.2, 3.4), new THREE.MeshBasicMaterial({ map: sky, toneMapped: false }), (L + R) / 2, 1.5, -1.45, g, { cast: false });
  glow(g, (L + R) / 2, 1.5, -0.9, 2.0, "#ffe9b0", 0.18);
  const spill = new THREE.PointLight("#ffe1a0", 4, 6, 1.6); spill.position.set((L + R) / 2, 1.9, 0.35); g.add(spill);
  const leaf = group(g, L, 0, 0.02); leaf.rotation.y = -1.95;
  box(R - L - 0.08, H - 0.05, 0.07, wood, (R - L) / 2, H / 2, 0, leaf);
  for (const y of [0.65, 1.7]) box(R - L - 0.45, 0.65, 0.09, frame, (R - L) / 2, y, 0, leaf);
  // bench
  const seatY = 0.42, wd = flat("#8a5528", 0.8);
  box(2.34, 0.07, 0.46, wd, 1.03, seatY - 0.035, 0.45, g); box(2.34, 0.3, 0.06, wd, 1.03, 0.82, 0.16, g);
  for (const x of [-0.05, 2.1]) { box(0.08, seatY - 0.07, 0.38, wd, x, (seatY - 0.07) / 2, 0.45, g); box(0.06, 0.55, 0.05, wd, x, 0.68, 0.17, g); }
  return seatY;
}

// ---------------------------------------------------------------- a hand holding the keypad phone, thumb pressing keys
// built in the phone's own space (screen +y, top of phone -z). userData.thumb(x, z, press)
export function phoneHand(phone, { skin = PAPER, sleeve = PAPER } = {}) {
  const g = group(phone), sk = new THREE.MeshBasicMaterial({ color: skin, toneMapped: false }), sl = sk.clone(); sl.color.set(sleeve);
  const palm = inked(new THREE.SphereGeometry(0.06, 20, 14).scale(1.0, 0.42, 1.15), sk, g); palm.position.set(0.008, -0.026, 0.07);
  // fingers wrap round the left edge
  for (let i = 0; i < 4; i++) {
    const z = 0.006 + i * 0.027;
    inked(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(-0.01, -0.03, z + 0.02), V(-0.056, -0.018, z + 0.008), V(-0.062, 0.016, z), V(-0.046, 0.03, z - 0.004)]), 16, 0.0105, 8), sk, g, 0.002);
    const tip = inked(new THREE.SphereGeometry(0.0105, 10, 8), sk, g, 0.002); tip.position.set(-0.046, 0.03, z - 0.004);
  }
  const wrist = inked(new THREE.CapsuleGeometry(0.033, 0.07, 6, 14).rotateX(Math.PI / 2), sk, g); wrist.position.set(0.04, -0.034, 0.15); wrist.rotation.y = 0.42;
  const cuff = inked(new THREE.CylinderGeometry(0.045, 0.06, 0.4, 18).rotateX(Math.PI / 2), sl, g); cuff.position.set(0.138, -0.038, 0.345); cuff.rotation.y = 0.44;
  // thumb: from the heel of the hand to the key
  const root = V(0.07, 0.0, 0.1);
  const bone = (r) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.88, r, 1, 12), sk); m.castShadow = true; const o = new THREE.Mesh(m.geometry, INK); o.scale.set(1.17, 1, 1.17); m.add(o); g.add(m); return m; };
  const b1 = bone(0.02), b2 = bone(0.016);
  const j = inked(new THREE.SphereGeometry(0.0175, 12, 9), sk, g, 0.002), tip = inked(new THREE.SphereGeometry(0.0142, 12, 9), sk, g, 0.002), base = inked(new THREE.SphereGeometry(0.022, 12, 9), sk, g, 0.002);
  const lay = (m, a, b) => { const d = b.clone().sub(a); m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, d.length(), 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); };
  g.userData.thumb = (x, z, press) => {
    const end = V(x + 0.006, 0.062 - 0.02 * press, z + 0.006), mid = root.clone().lerp(end, 0.52).add(V(0.026, 0.016, 0.012));
    lay(b1, root, mid); lay(b2, mid, end); j.position.copy(mid); tip.position.copy(end); base.position.copy(root);
  };
  g.userData.thumb(0, 0.04, 0);
  return g;
}

// an inked cartoon hand (paper skin, ink outline: phoneHand's style): wrist at the origin, fingers toward -z, palm down,
// the sleeve runs on toward +z and out of frame. userData.curl(k) closes the fingers, userData.point() sticks out the index finger.
export function inkHand(parent, { sleeve = "#f7f5ee", s = 1, len = 1.2 } = {}) {
  const g = group(parent), sk = new THREE.MeshBasicMaterial({ color: PAPER, toneMapped: false }), sl = new THREE.MeshBasicMaterial({ color: sleeve, toneMapped: false });
  inked(new THREE.SphereGeometry(0.05, 20, 14).scale(0.94, 0.42, 1.12), sk, g).position.set(0, 0, -0.045);
  const fingers = [-0.033, -0.011, 0.011, 0.033].map((x, i) => {
    const root = group(g, x, 0, -0.085), l = [0.048, 0.062, 0.064, 0.052][i];
    inked(new THREE.CapsuleGeometry(0.0105, l, 4, 10).rotateX(Math.PI / 2), sk, root, 0.0035).position.z = -l / 2;
    return root;
  });
  const th = group(g, -0.04, -0.006, -0.03); th.rotation.y = 0.75;
  inked(new THREE.CapsuleGeometry(0.013, 0.044, 4, 10).rotateX(Math.PI / 2), sk, th, 0.0035).position.z = -0.03;
  inked(new THREE.CylinderGeometry(0.028, 0.038, 0.14, 16).rotateX(Math.PI / 2), sk, g).position.z = 0.075;
  inked(new THREE.CylinderGeometry(0.036, 0.075, len, 18).rotateX(Math.PI / 2), sl, g, 0.005).position.z = 0.145 + len / 2;
  g.scale.setScalar(s);
  g.userData.curl = (kk) => fingers.forEach((f, i) => (f.rotation.x = -kk * (0.9 + i * 0.06)));
  g.userData.point = () => fingers.forEach((f, i) => (f.rotation.x = i ? -1.5 : 0));
  return g;
}

// ---------------------------------------------------------------- a keypad phone in the inked hand, keyed digit by digit
// pivot turns to face the lens, so the same close-up works from any angle. home/ear are offsets from the person (x, y, z toward the lens).
// update(lt, [x, z]) with lt = beat time; .lifted = 0..1 how far the phone has gone to the ear (if lift is given).
function dialRig(c, { sleeve, number, T0 = 0.35, STEP = 0.34, home = [0.01, 0.9, 0.5], ear = [0.17, 1.34, 0.14], lift = null }) {
  const pivot = group(c.root), phone = keypadPhone(pivot, { s: 1 });
  const cv = document.createElement("canvas"); cv.width = 512; cv.height = 400; const q = cv.getContext("2d");
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  mesh(new THREE.PlaneGeometry(0.078, 0.061).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: tx, toneMapped: false }), 0, 0.0285, -0.052, phone, { cast: false });
  const hand = phoneHand(phone, { sleeve });
  let shown = null;
  const draw = (str) => {
    if (str === shown) return; shown = str;
    q.fillStyle = "#d6f3f8"; q.fillRect(0, 0, 512, 400); q.fillStyle = "#0f3446"; q.textAlign = "center"; q.textBaseline = "middle";
    q.font = "800 116px sans-serif";
    const a = str.slice(0, 8), b = str.slice(8);
    q.fillText(a, 256, b ? 130 : 200); if (b) q.fillText(b, 256, 270);
    tx.needsUpdate = true;
  };
  const digits = number.replace(/-/g, ""), keyOf = (d) => (d === "0" ? 10 : +d - 1);
  const api = { pivot, phone, hand, lifted: 0 };
  api.update = (lt, at) => {
    pivot.position.set(at[0], 0, at[1]); pivot.rotation.y = Math.atan2(c.camera.position.x - at[0], c.camera.position.z - at[1]);
    const i = Math.floor((lt - T0) / STEP), n = clamp(i + 1, 0, digits.length);
    let count = 0, str = "";
    for (const ch of number) { if (ch !== "-") { if (count >= n) break; count++; } str += ch; }
    draw(str);
    const active = i >= 0 && i < digits.length;
    const key = keyOf(digits[clamp(i, 0, digits.length - 1)]), prev = keyOf(digits[clamp(i - 1, 0, digits.length - 1)]);
    const ph = clamp((lt - T0) / STEP - i, 0, 1), dip = active ? Math.max(0, Math.sin(clamp((ph - 0.25) / 0.6) * Math.PI)) : 0;
    const kx = (n_) => -0.027 + (n_ % 3) * 0.027, kz = (n_) => Math.floor(n_ / 3) * 0.025;
    const glide = active ? smooth(0, 0.35, ph) : 1, done = k(lt, T0 + STEP * digits.length, T0 + STEP * digits.length + 0.3);
    hand.userData.thumb(lerp(lerp(kx(prev), kx(key), glide), 0.05, done), lerp(lerp(kz(prev), kz(key), glide), 0.075, done), dip);
    phone.userData.press(active ? key : -1, dip);
    const lf = lift ? k(lt, lift[0], lift[1]) : 0; api.lifted = lf;
    phone.position.set(lerp(home[0], ear[0], lf), lerp(home[1], ear[1], lf), lerp(home[2], ear[2], lf));
    phone.rotation.set(lerp(1.12, 1.45, lf), 0, lerp(0.08, -0.35, lf));
    phone.scale.setScalar(lerp(1, 0.75, lf));
    pivot.visible = lf < 0.98;
  };
  return api;
}

// ---------------------------------------------------------------- the thirty-eight lamps, same rows every time
const LAMPS38 = lampRows(38, { x0: -4.7, dx: 0.52, z0: -1.25, dz: 0.72, rows: 2 });

// a villager on a bicycle (nose toward +x for dir 1). returns update(x, z, dir)
function cyclist(c, id, color = "#1f6a4a") {
  const bike = bicycle(c.root, 0, 0, 0, 0, color);
  const a = c.actor(id, { res: 0.9, shadow: false });
  return (x, z, dist, t, dir) => {
    bike.position.set(x, 0, z); bike.rotation.y = dir > 0 ? 0 : Math.PI; bike.userData.roll(dist);
    a.at(x - dir * 0.2, 0.9 - a.look.legL * a.unit, z + 0.07);
    const ph = (dist / 0.33) * 0.55;
    a.set({ pose: { legs: "ride", lean: 0.2 + 0.015 * Math.sin(ph * 2), armN: [178, -92, "fist", 1], armF: [164, -86, "fist", 1] }, face: CALM_SHUT, flip: lookTo(c, a, [x + dir * 5, 0, z]), t });
  };
}

// =====================================================================================================
export default {
  // ---------------------------------------------------------------- part title: the daughter trims the wick
  S500_1: {
    set: "home_yard", preset: "night", fillI: 0.95,
    build(c) {
      tulsiPost(c);
      const { ma, bapa, jhia } = cast(c, ["ma", "bapa", "jhia"]);
      const bright = (lt) => k(lt, 1.25, 1.9);
      shotLamp(c, YARD.lamp, { s: 0.8, power: 7, state: (lt) => [0.55 + 0.75 * bright(lt), 0.4] });
      const spread = new THREE.PointLight("#ffae52", 0, 11, 1.4); spread.position.set(-0.3, 2.0, -0.4); c.root.add(spread);
      const stick = cyl(0.009, 0.009, 0.26, flat("#c8a86a", 0.8), 0, 0, 0, c.root);
      return {
        cam: cam([1.65, 1.75, 4.1], [0.95, 0.42, -1.5], [1.15, 1.62, 3.55], [0.85, 0.42, -1.6], 36),
        run(u, lt, t) {
          c.set.lights(0.12 + 0.38 * bright(lt));
          spread.intensity = 1.5 + 7 * bright(lt);
          // daughter at the lamp: reaches in, works the wick, draws her hand back
          const work = k(lt, 0.2, 0.75) * (1 - k(lt, 1.9, 2.4)), twist = lt > 0.8 && lt < 1.8 ? Math.sin(lt * 13) : 0;
          jhia.at(-1.05, 0, -1.9);
          jhia.set({ pose: { lean: 0.12 + 0.1 * work, armN: [lerp(120, 232, work) + 10 * twist, lerp(-130, -52, work) + 8 * twist, "hold", 1] }, face: lt > 2.0 ? TENDER : F.firm, flip: lookTo(c, jhia, YARD.lamp), t });
          const h = jhia.handPos(c.camera, "N");
          const tip = V(YARD.lamp[0], YARD.lamp[1] + 0.12, YARD.lamp[2] + 0.04), d = tip.clone().sub(h);
          stick.visible = work > 0.5 && d.length() < 0.6;
          stick.position.copy(h).addScaledVector(d, 0.5); stick.scale.y = d.length() / 0.26; stick.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize());
          seated(bapa, 1.85, YARD.cot[1] + 0.03, COT_Z);
          bapa.set({ pose: { legs: "sit", lean: 0.12, tilt: lt > 1.6 ? -0.02 : 0.14, armN: [96, -170, "palm", 1] }, face: lt > 1.6 ? FACE.blind : FACE.ill, flip: -1, t });
          seated(ma, 2.66, YARD.cot[1] + 0.03, COT_Z + 0.02);
          ma.set({ pose: { legs: "sit", lean: 0.1, armN: [228, 4, "palm", 1], armF: [130, -140, "rest", 1] }, face: lt > 1.6 ? TENDER : F.worried, flip: lookTo(c, ma, bapa.position), t });
        },
      };
    },
  },

  // ---------------------------------------------------------------- sign 1: stomach, then chest
  ...angles("S501", 1, {
    set: "home_yard", preset: "night", fillI: 1.15,
    build(c) {
      tulsiPost(c);
      const { ma, bapa } = cast(c, ["ma", "bapa"]);
      yardLamp(c, { power: 7 });
      const key = new THREE.PointLight("#ffc07a", 6, 8, 1.5); key.position.set(0.2, 2.2, 1.6); c.root.add(key);
      const bent = { lean: 0.55, tilt: 0.2, armN: [92, -150, "palm", 1], armF: [-2, -142, "palm", -1], farFront: true };
      const chest = { lean: -0.1, tilt: -0.16, armN: [104, -52, "palm", 1], armF: [-14, -62, "palm", -1], farFront: true };
      return {
        cam: cam([-0.75, 1.5, 4.5], [0.1, 0.92, 0], [-0.2, 1.4, 3.7], [0.1, 0.95, 0], 36),
        run(u, lt, t) {
          c.set.lights(0.55);
          const a = k(lt, 0.15, 0.7), b = k(lt, 2.3, 2.85), d = k(lt, 3.0, 3.45);
          const pose = lt < 2.3 ? mix({}, bent, a) : lt < 3.0 ? mix(bent, { lean: 0, tilt: 0 }, b) : mix({ lean: 0, tilt: 0 }, chest, d);
          bapa.at(0.25, 0, 0.1);
          bapa.set({ pose, face: lt < 0.4 ? F.worried : lt < 2.5 ? { ...FACE.ill, mouth: "grimace", lid: 0.75 } : lt < 3.1 ? FACE.ill : { ...FACE.ill, mouth: "gasp", lid: 0.35, brow: -1.3 }, flip: 1, t });
          // the mother comes to his side and holds his back and arm
          const walking = stroll(c, ma, [-1.9, 0, -0.3], [-0.55, 0, 0.17], lt, 0.5, 1.5, { t, face: F.worried });
          if (!walking && lt >= 1.5) ma.set({ pose: mix({}, { lean: 0.08, armN: [288, -66, "palm", 1], armF: [262, -128, "palm", 1] }, k(lt, 1.5, 1.95)), face: lt > 3.1 ? F.pleading : F.worried, flip: 1, t });
          else if (lt < 0.5) ma.set({ pose: {}, face: F.worried, flip: 1, t });
        },
      };
    },
  }, [
    cam([-0.85, 1.35, 3.7], [-0.1, 0.95, 0.05], [-0.5, 1.3, 3.4], [-0.02, 0.95, 0.05], 36),
    cam([1.5, 1.3, 2.6], [0.05, 1.15, 0.1], [1.15, 1.35, 2.3], [0.05, 1.2, 0.1], 30),
  ], [0.21, 0.29]),

  // ---------------------------------------------------------------- sign 2: breathing, groping, drowsiness; the daughter runs
  ...angles("S501", 3, {
    set: "home_yard", preset: "night", fillI: 1.15,
    build(c) {
      tulsiPost(c);
      const { bapa, jhia } = cast(c, ["bapa", "jhia"]);
      yardLamp(c, { power: 5 });
      stool(c.root, 0.92, -0.58, 0.55, 0.4);
      shotLamp(c, [0.92, 0.55, -0.58], { s: 0.85, power: 6 });
      const phone = keypadPhone(c.root, { s: 1.5 }); phone.position.set(-0.55 + 0.55, 0.456, -2.22);
      return {
        cam: cam([2.75, 1.55, 3.0], [0.9, 0.82, -1.0], [2.15, 1.42, 2.4], [0.95, 0.82, -0.95], 36),
        run(u, lt, t) {
          c.set.lights(0.4);
          // chest heaving, fast
          const heave = lt < 1.6 ? Math.sin(lt * Math.PI * 2 * 1.9) : 0;
          const grope = k(lt, 1.5, 2.0) * (1 - k(lt, 3.1, 3.6)), miss = lt > 2.0 && lt < 3.1 ? Math.sin((lt - 2.0) * 8) : 0;
          const droop = k(lt, 3.0, 3.4) - 0.65 * k(lt, 3.55, 3.8) + 0.65 * k(lt, 3.95, 4.4);
          seated(bapa, 1.98, YARD.cot[1] + 0.03, COT_Z);
          const rest = { legs: "sit", lean: 0.05 - 0.09 * heave, headY: 9 * heave, armN: [92, -56 + 10 * heave, "palm", 1], armF: [130, -140, "rest", 1] };
          const reach = { legs: "sit", lean: 0.12, tilt: -0.1, armN: [258 + 14 * miss, 18 + 46 * miss, "open", 1], armF: [130, -140, "rest", 1] };
          const sleepy = { legs: "sit", lean: 0.5, tilt: 0.42, headY: -105 * droop, armN: [104, -170, "rest", 1], armF: [130, -150, "rest", 1] };
          const pose = droop > 0 ? mix(mix(rest, reach, grope), sleepy, droop) : mix(rest, reach, grope);
          bapa.set({ pose, face: lt < 1.5 ? { ...FACE.ill, mouth: heave > 0 ? "gasp" : "o" } : lt < 3.0 ? FACE.blindWorry : droop < 0.8 ? { ...FACE.ill, lid: 0.7 } : FACE.asleep, flip: -1, t });
          // daughter: sees it, turns, runs to the phone on the veranda, snatches it up and dials
          const start = [0.05, 0, 0.35], at = [-0.45, 0, -1.65];
          const running = stroll(c, jhia, start, at, lt, 1.9, 3.0, { t, pose: { lean: 0.24 }, face: F.fear });
          const got = lt >= 3.05;
          if (lt < 1.9) jhia.set({ pose: { lean: 0.05, armN: [96, -56, "palm", 1] }, face: lt > 0.8 ? F.fear : F.worried, flip: lookTo(c, jhia, bapa.position), t });
          else if (!running) jhia.set({ pose: lt < 3.05 ? { lean: 0.42, armN: [236, -128, "open", 1] } : lt < 3.7 ? Q.holdPhone : Q.dial, face: FIRM, flip: lt < 3.7 ? lookTo(c, jhia, phone.position) : -lookTo(c, jhia, phone.position), t });
          phone.visible = !got;
        },
      };
    },
  }, [
    cam([2.75, 1.55, 3.0], [0.9, 0.82, -1.0], [2.15, 1.42, 2.4], [0.95, 0.82, -0.95], 36),
    cam([0.8, 1.2, 2.2], [1.5, 1.0, -0.58], [1.15, 1.2, 2.0], [1.5, 1.0, -0.58], 34),
    cam([-1.9, 1.2, 0.5], [-0.3, 0.95, -2.0], [-1.6, 1.18, 0.2], [-0.3, 0.95, -2.0], 34),
  ], [0.17, 0.16, 0.17]),

  // ---------------------------------------------------------------- the morning replayed: "I am fine"
  ...angles("S502", 1, {
    set: "home_yard", preset: "dawn",
    build(c) {
      tulsiPost(c);
      const { ma, bapa } = cast(c, ["ma", "bapa"]);
      const sickle = sickle3d(c.root, 0, 0, 0, 0, 1.0); sickle.rotation.set(-Math.PI / 2, -0.35, 0);   // same curve as the one drawn in his hand
      const block = cyl(0.08, 0.1, 1, flat("#8a5528", 0.8), 0, 0, 0, c.root);   // a chopping stump, set back so it never covers his hand
      return {
        cam: cam([-1.7, 1.05, 2.15], [0.0, 0.95, -1.5], [-0.9, 1.15, 2.35], [0.2, 0.85, -1.55], 38),
        run(u, lt, t) {
          c.set.lights(0.16);
          const turn = lt > 1.9, grab = k(lt, 2.1, 2.75), up = k(lt, 3.0, 3.6);
          const wag = lt > 0.35 && lt < 1.75 ? Math.sin((lt - 0.35) * 11) : 0;
          const wave = { armN: [210 + 44 * wag, 40 + 14 * Math.abs(wag), "open", -1], tilt: -0.05 };
          const bend = { lean: 0.62, tilt: 0.1, armN: [236, -176, "open", 1] };
          bapa.at(-0.12, 0, -1.55);
          const pose = !turn ? mix({}, wave, k(lt, 0.1, 0.4)) : up > 0 ? mix({ ...bend, armN: [236, -176, "hold", 1, "sickle", 1.2] }, Q.sickleShoulder, up) : mix(wave, grab >= 1 ? { ...bend, armN: [236, -176, "hold", 1, "sickle", 1.2] } : bend, grab);
          bapa.set({ pose: bend, face: F.calm, flip: 1, t });
          const hp = bapa.handPos(c.camera, "N");
          sickle.position.set(hp.x + 0.07, hp.y, hp.z - 0.12); block.scale.y = hp.y - 0.04; block.position.set(hp.x - 0.04, (hp.y - 0.04) / 2, hp.z - 0.22);
          bapa.set({ pose, face: !turn ? F.happy : F.calm, flip: turn ? 1 : -1, t });
          sickle.visible = grab < 1;
          // the mother, on the veranda, has seen it; her hand goes to the phone
          ma.at(-1.85, 0.45, -2.75);
          ma.set({ pose: lt < 2.4 ? { armN: [96, -56, "palm", 1] } : mix({ armN: [96, -56, "palm", 1] }, Q.holdPhone, k(lt, 2.4, 3.0)), face: lt < 2.2 ? F.worried : FIRM, flip: lookTo(c, ma, bapa.position), t });
        },
      };
    },
  }, [
    cam([-1.7, 1.05, 2.15], [0.0, 0.95, -1.5], [-1.4, 1.1, 2.3], [0.05, 0.92, -1.5], 38),
    cam([2.2, 0.95, 1.0], [-0.1, 1.05, -1.55], [1.7, 1.0, 0.75], [-0.1, 1.0, -1.55], 34),
  ], [0.225, 0.225]),

  // ---------------------------------------------------------------- this time: she steps into his path, the gate shuts
  ...angles("S502", 3, {
    set: "home_yard", preset: "dawn",
    build(c) {
      tulsiPost(c);
      const { ma, bapa, jhia } = cast(c, ["ma", "bapa", "jhia"]);
      const end = (g) => [-5.32 + 1.54 * Math.cos(1.9 * g), 3.4 - 1.54 * Math.sin(1.9 * g)];
      return {
        cam: cam([1.4, 2.4, -0.6], [-3.45, 0.85, 2.2], [0.35, 1.75, -0.3], [-3.5, 0.9, 2.25], 46),
        run(u, lt, t) {
          const shut = k(lt, 0.9, 2.7), g = 1 - shut, th = 1.9 * g;
          c.set.gate(g);
          // father: walking toward the gate with the sickle, pulls up short
          const walking = stroll(c, bapa, [-1.65, 0, -0.43], [-2.32, 0, 0.34], lt, 0, 1.35, { t, pose: Q.sickleShoulder, face: F.calm });
          if (!walking) bapa.set({ pose: { ...Q.sickleShoulder, lean: -0.1 * k(lt, 1.35, 1.7) }, face: lt < 2.8 ? F.surprised : F.down, flip: lookTo(c, bapa, [-3.6, 0, 1.6]), t });
          const m = stroll(c, ma, [-3.05, 0, 2.45], [-3.1, 0, 1.4], lt, 0.15, 1.45, { t, pose: Q.holdPhone, face: FIRM });
          if (!m) ma.set({ pose: lt < 1.45 ? Q.holdPhone : mix(Q.holdPhone, { ...Q.dial, armF: [lt > 2.2 ? 128 + 14 * Math.max(0, Math.sin((lt - 2.2) * 11)) : 128, -66, "point", 1] }, k(lt, 1.5, 1.95)), face: FIRM, flip: lookTo(c, ma, bapa.position), t });
          // daughter pushes the leaf round, then sets her back against it
          const e = end(g), lean = k(lt, 2.75, 3.3);
          const along = 0.45 * g, back = lerp(0.55, 0.35, g);   // open: just past the free end, in clear view
          const px = e[0] + along * Math.cos(th) - back * Math.sin(th), pz = e[1] - along * Math.sin(th) - back * Math.cos(th);
          jhia.at(lerp(px, -4.22, lean), 0, lerp(pz, 2.82, lean));
          const pushing = shut > 0.001 && shut < 0.999;
          const push = { lean: 0.28, armN: [236, -20, "palm", 1], armF: [214, -44, "palm", 1] };
          const held = { lean: -0.12, armN: [-120, -150, "palm", -1], armF: [-60, -160, "palm", -1] };
          jhia.set({ pose: lean > 0 ? mix(push, held, lean) : pushing ? { ...push, legs: "walk", phase: shut * 14, stride: 0.5 } : push, face: FIRM, flip: lean < 0.5 ? lookTo(c, jhia, [e[0] + Math.sin(th), 0, e[1] + Math.cos(th)]) : lookTo(c, jhia, bapa.position), t });
        },
      };
    },
  }, [
    cam([1.4, 2.4, -0.6], [-3.45, 0.85, 2.2], [0.9, 2.2, -0.45], [-3.45, 0.87, 2.2], 46),
    // insert: her thumb keys 1-0-8
    { cam: cam([-1.3, 1.3, 2.6], [-3.1, 1.1, 1.4], [-1.5, 1.3, 2.5], [-3.1, 1.12, 1.4], 30),
      extra(c, made) {
        const ma = made.find((a) => a.lookId === "hm_ma");
        const dial = dialRig(c, { sleeve: ma.look.topC, number: "108", T0: 1.58, STEP: 0.3, home: [0.02, 1.0, 0.45] });
        return (L, t) => {
          dial.update(L, [ma.position.x, ma.position.z]);
          ma.set({ pose: { lean: 0.04, armN: [50, -140, "none", 1], armF: [30, -140, "none", -1] }, face: FIRM, flip: ma.flip, t });
        };
      } },
    cam([-7.2, 1.25, 0.9], [-3.7, 0.9, 2.7], [-6.6, 1.2, 0.8], [-3.7, 0.9, 2.7], 40),
  ], [0.2, 0.15, 0.2]),

  // ---------------------------------------------------------------- "go on saying you are fine, I am calling 108"
  ...angles("S503", 1, {
    set: "home_yard", preset: "dawn",
    build(c) {
      tulsiPost(c);
      const { ma, bapa, jhia } = cast(c, ["ma", "bapa", "jhia"]);
      return {
        cam: cam([5.65, 1.58, 0.75], [0.7, 1.0, 0.45], [4.85, 1.5, 0.8], [0.7, 1.03, 0.4], 34),
        run(u, lt, t) {
          c.set.gate(0);
          ma.at(1.1, 0, 0.55);
          const point = k(lt, 2.1, 2.45) * (1 - k(lt, 3.9, 4.4));
          ma.set({ pose: mix({ ...Q.phone, armF: [130, -150, "fist", 1], lean: 0.02 }, { ...Q.phone, armF: [228, -34, "point", 1], lean: 0.1 }, point), face: talk(c, t, FIRM), flip: lookTo(c, ma, bapa.position), t });
          // lowers the sickle, then sits back down on the cot (creak at 2.2 s)
          const low = k(lt, 0.7, 1.45), sit = k(lt, 1.75, 2.3);
          const arms = mix(Q.sickleShoulder, Q.sickle, low);
          const legs = sitDown(bapa, [2.2, 0, -0.34], [2.2, COT_Z], YARD.cot[1] + 0.03, sit);
          shade(bapa, sit < 0.5);
          const down = k(lt, 2.2, 2.8);
          const rest = mix(Q.sickle, { armN: [176, -138, "hold", 1, "sickle", 1.75], armF: [130, -140, "rest", 1] }, down);
          bapa.set({ pose: { ...(lt < 2.2 ? arms : rest), ...legs, lean: 0.12 * down, tilt: 0.1 * low + 0.04 * down }, face: lt < 0.7 ? F.surprised : F.down, flip: lookTo(c, bapa, ma.position), t });
          jhia.at(-4.2, 0, 2.85);
          jhia.set({ pose: { lean: -0.1, armN: [-120, -150, "palm", -1], armF: [-60, -160, "palm", -1] }, face: F.worried, flip: lookTo(c, jhia, ma.position), t });
        },
      };
    },
  }, [
    cam([3.5, 1.5, 2.3], [0.9, 1.4, 0.55], [3.2, 1.5, 2.1], [0.95, 1.4, 0.55], 28),
    cam([2.2, 1.15, 3.0], [1.6, 1.1, 0.0], [1.9, 1.2, 2.6], [1.6, 1.1, 0.0], 34),
  ], [0.47, 0.53]),

  // ---------------------------------------------------------------- sign 3: treatment only in the hospital
  ...angles("S504", 1, {
    set: "district_ward",
    build(c) {
      const { ma, bapa, doctor, nurse } = cast(c, ["ma", "bapa", "doctor", "nurse"]);
      blanket(c, -0.18, 1.08, 0.99, -1.03);
      // his forearm lies on the blanket; the new line runs from the bag to the tape on it
      const arm = group(c.root, 0, 0, 0);
      const skin = flat(PAPER, 0.85), sleeve = flat(bapa.look.topC, 0.9);
      inked(new THREE.CapsuleGeometry(0.052, 0.2, 6, 14).rotateZ(Math.PI / 2), sleeve, arm).position.set(-0.07, 1.03, -1.07);
      inked(new THREE.CapsuleGeometry(0.04, 0.2, 6, 14).rotateZ(Math.PI / 2), skin, arm).position.set(0.19, 1.025, -1.05);
      inked(new THREE.SphereGeometry(0.058, 16, 12).scale(1.2, 0.55, 0.9), skin, arm).position.set(0.35, 1.02, -1.045);
      const tape = box(0.07, 0.012, 0.09, flat("#f6f1e2", 0.8), 0.18, 1.067, -1.05, c.root);
      const lineMat = flat("#9fd8f4", 0.15);
      const line = tubeLine(c.root, [[-1.1, 1.39, -2.0], [-0.8, 1.0, -1.75], [-0.3, 1.22, -1.3], [0.18, 1.075, -1.05]], 0.011, lineMat);
      stool(c.root, -1.5, -0.55, 0.4);
      const cart = medCart(c.root);
      return {
        cam: cam([-0.95, 1.9, 3.9], [0.1, 0.84, -1.2], [0.35, 1.68, 3.35], [0.2, 0.86, -1.2], 34),
        run(u, lt, t) {
          lie(bapa, -0.22, 0.84, -1.16);
          bapa.set({ pose: { armN: [-40, -232, "rest", 1] }, face: FACE.asleep, flip: 1, t });
          // doctor: up to the bag, down to the arm to fix the line, then back up to check the drip
          const down = k(lt, 1.6, 2.3), back = k(lt, 3.7, 4.4);
          const flick = lt > 4.9 && lt < 6.4 ? Math.max(0, Math.sin((lt - 4.9) * 13)) : 0;
          const high = { armN: [226, 58 + 22 * flick, "hold", 1], armF: [60, -150, "rest", 1], tilt: -0.08 };
          const low = { lean: 0.36, tilt: 0.14, armN: [232, -150 + 12 * Math.sin(Math.max(0, lt - 2.3) * 7) * (lt < 3.5 ? 1 : 0), "hold", 1], armF: [190, -168, "palm", 1], farFront: true };
          doctor.at(-0.55, 0, -1.88);
          const atBag = lt < 1.95 || lt > 4.05;
          doctor.set({ pose: mix(mix(high, low, down), high, back), face: F.firm, flip: atBag ? lookTo(c, doctor, [-1.4, 0, -2.0]) : 1, t });
          line.visible = lt > 2.9; tape.visible = lt > 3.25;
          // nurse wheels the machine in to the foot of the bed
          const roll = k(lt, 0.2, 3.4), cx = lerp(2.9, 1.42, roll);
          cart.position.set(cx, 0, -0.62);
          const moving = roll > 0.001 && roll < 0.999;
          nurse.at(cx + 0.5, 0, -0.8);
          const push = { lean: 0.14, armN: [198, -108, "fist", 1], armF: [178, -100, "fist", 1] };
          nurse.set({ pose: moving ? { ...push, legs: "walk", phase: (2.9 - cx) * 6.5, stride: 0.6 } : lt > 3.4 && lt < 6.6 ? { lean: 0.16, armN: [206, -44 + 10 * Math.sin(lt * 9), "point", 1] } : push, face: F.firm, flip: lookTo(c, nurse, cart.position), t });
          seated(ma, -1.5, 0.4, -0.52);
          ma.set({ pose: { legs: "sit", lean: lt > 2.5 ? 0.16 : 0.07, armN: [112, -66, "palm", 1], armF: [-6, -68, "palm", -1], farFront: true }, face: lt < 5.0 ? F.worried : F.pleading, flip: lookTo(c, ma, [-0.3, 0, -1.2]), t });
        },
      };
    },
  }, [
    cam([-0.95, 1.9, 3.9], [0.1, 0.84, -1.2], [-0.3, 1.85, 3.6], [0.15, 0.86, -1.2], 34),
    // insert: the doctor's hand fixes the line to his forearm (the doctor's card is left out of this angle)
    { cam: cam([0.65, 1.5, 0.35], [0.15, 1.02, -1.1], [0.45, 1.42, 0.25], [0.15, 1.02, -1.1], 30), hide: ["doctor"],
      extra(c) {
        const hand = inkHand(c.root, { sleeve: "#f7f5ee", len: 1.6 }); hand.rotation.order = "YXZ"; hand.rotation.set(-0.35, Math.PI, 0);
        hand.userData.curl(0.3);
        return (L) => {
          const reach = k(L, 2.0, 2.8), press = k(L, 3.0, 3.25) * (1 - k(L, 3.45, 3.95)), away = k(L, 3.45, 3.95);
          const hover = 0.16 * (1 - press) * (1 - reach * 0.5), back = 0.30 * (1 - reach) + 0.35 * away + 0.04 * (1 - press);
          hand.position.set(0.18 + 0.05 * Math.sin(L * 5) * (reach > 0.9 && press < 0.1 ? 1 : 0), 1.075 + 0.048 + hover, -1.05 - 0.131 - back);
          hand.visible = L > 1.9 && away < 0.98;
        };
      } },
    cam([2.7, 1.35, 1.6], [1.35, 1.1, -0.62], [2.4, 1.4, 1.4], [1.4, 1.1, -0.62], 30),
    cam([-1.0, 1.7, 1.9], [-0.85, 0.95, -1.15], [-1.25, 1.6, 1.6], [-0.85, 0.95, -1.15], 32),
  ], [0.27, 0.23, 0.18, 0.32]),

  // ---------------------------------------------------------------- the fourth thing: report it
  ...angles("S506", 1, {
    set: "village_lane", preset: "dusk",
    build(c) {
      const { padosi } = cast(c, ["padosi"]);
      const woman = c.actor("hm_vw1", { res: 1.1 });
      bicycle(c.root, -0.55, 0, -0.35, 0.12, "#7a2f28");
      return {
        cam: cam([2.35, 1.55, 4.6], [0.5, 0.98, -0.4], [1.35, 1.5, 3.6], [0.5, 1.02, -0.4], 36),
        run(u, lt, t) {
          c.set.lights(0.35);
          const one = (a, x, z, delay) => {
            const q = lt - delay;
            a.at(x, 0, z);
            const pose = q < 1.5 ? { lean: 0.08, tilt: -0.05, headX: -14 * k(q, 0.1, 0.7) }
              : q < 2.15 ? mix({}, Q.chest, k(q, 1.9, 2.15))
              : q < 2.9 ? Q.chest
              : mix(Q.chest, { ...Q.holdPhone, tilt: 0.14 }, k(q, 2.9, 3.4));
            const nod = q > 1.4 && q < 1.9 ? 0.12 * Math.sin(k(q, 1.4, 1.9) * Math.PI) : 0;
            a.set({ pose: { ...pose, tilt: (pose.tilt || 0) + nod }, face: q < 1.5 ? F.worried : { mouth: "set", brow: -0.2, lid: 0.15 }, flip: q < 1.55 ? lookTo(c, a, [-12, 0, z]) : -lookTo(c, a, [-12, 0, z]), t });
          };
          one(padosi, 0.35, -0.08, 0);
          one(woman, 1.95, -1.05, 0.45);
        },
      };
    },
  }, [
    cam([2.35, 1.55, 4.6], [0.5, 0.98, -0.4], [1.95, 1.5, 4.2], [0.5, 1.0, -0.4], 36),
    cam([2.6, 1.4, 2.8], [1.1, 1.25, -0.5], [2.25, 1.4, 2.5], [1.1, 1.25, -0.5], 34),
  ], [0.15, 0.15]),

  // the helpline number keyed in, then the phone goes to his ear. Three angles on one dial: close, side, pull back.
  ...angles("S506", 3, {
    set: "village_lane", preset: "dusk",
    build(c) {
      const { padosi } = cast(c, ["padosi"]);
      bicycle(c.root, -0.55, 0, -0.35, 0.12, "#7a2f28");
      const dial = dialRig(c, { sleeve: padosi.look.topC, number: "1800-345-6713", T0: 0.35, STEP: 0.34, home: [0.01, 0.9, 0.5], lift: [4.35, 5.05] });
      return {
        run(u, lt, t) {
          c.set.lights(0.4);
          dial.update(lt, [0.35, -0.08]);
          padosi.at(0.35, 0, -0.08);
          padosi.set({ pose: dial.lifted < 0.98 ? { lean: 0.04, armN: [50, -140, "none", 1], armF: [30, -140, "none", -1] } : Q.phone,
            // no card hands behind the close-up hand
            face: dial.lifted < 0.98 ? F.down : F.firm, flip: 1, t });
        },
      };
    },
  }, [
    cam([0.37, 1.28, 1.04], [0.372, 0.86, 0.4], [0.365, 1.24, 0.98], [0.372, 0.86, 0.4], 34),
    cam([-0.95, 1.35, 1.9], [0.35, 1.15, 0.2], [-0.6, 1.4, 1.85], [0.38, 1.15, 0.2], 34),
    cam([0.45, 1.4, 1.8], [0.38, 1.2, 0.3], [0.55, 1.5, 2.5], [0.4, 1.28, -0.08], 36),
  ], [0.13, 0.14, 0.13]),

  ...angles("S506", 6, {
    set: "village_lane", preset: "dusk", fillI: 0.35,
    build(c) {
      const { padosi } = cast(c, ["padosi"]);
      const lit = padosi.face.bind(padosi);
      padosi.face = (camera, tint) => { lit(camera, tint); padosi.mat.color.set("#171219"); };
      const screen = mesh(new THREE.PlaneGeometry(0.06, 0.11), new THREE.MeshBasicMaterial({ color: "#c8f2ff", toneMapped: false }), 0, 0, 0, c.root, { cast: false });
      const shine = glow(c.root, 0, 0, 0, 0.34, "#9fdcff", 0.5);
      bicycle(c.root, -0.2, 0, -0.5, 0.12, "#7a2f28");
      // lane lamps behind him that come on one after another
      const posts = [[2.55, -2.6], [-1.5, -2.9], [4.9, -3.0], [-3.9, -3.1]].map(([x, z]) => {
        cyl(0.05, 0.07, 2.7, flat("#4a3a30", 0.9), x, 1.35, z, c.root);
        box(0.4, 0.05, 0.05, flat("#4a3a30"), x + 0.18, 2.68, z, c.root);
        const bulb = new THREE.MeshStandardMaterial({ color: "#9a948a", emissive: "#ffd27a", emissiveIntensity: 0 });
        mesh(new THREE.SphereGeometry(0.11, 14, 10), bulb, x + 0.36, 2.56, z, c.root, { cast: false });
        const halo = glow(c.root, x + 0.36, 2.56, z, 1.7, "#ffbe60", 0);
        const pl = new THREE.PointLight("#ffb45a", 0, 9, 1.6); pl.position.set(x + 0.36, 2.4, z + 0.2); c.root.add(pl);
        return { bulb, halo, pl };
      });
      return {
        cam: cam([-0.45, 1.35, 2.9], [1.4, 1.4, -0.8], [0.7, 1.38, 2.75], [1.45, 1.42, -0.8], 38),
        run(u, lt, t) {
          c.set.lights(k(lt, 0.8, 2.6));
          posts.forEach((p, i) => { const on = k(lt, 0.45 + i * 0.6, 0.75 + i * 0.6); p.bulb.emissiveIntensity = 3.4 * on; p.halo.material.opacity = 0.85 * on; p.pl.intensity = 7 * on; });
          const turn = k(lt, 0.3, 0.9);
          const say = lt > 1.0 ? Math.sin((lt - 1.0) * 3.6) : 0;
          padosi.at(1.0 - 0.12 * turn, 0, 0.05);
          padosi.set({ pose: { ...Q.phone, lean: 0.05 + 0.1 * turn, tilt: 0.1 * turn + 0.05 * say, armF: [lerp(48, 120, k(lt, 1.2, 1.7)) + 22 * say, lerp(-226, -78, k(lt, 1.2, 1.7)), "palm", 1], farFront: true }, face: F.down, flip: turn < 0.5 ? 1 : -1, t });
          const hp = padosi.handPos(c.camera, "N");
          screen.position.set(hp.x, hp.y + 0.05, hp.z + 0.04); screen.lookAt(c.camera.position); shine.position.copy(screen.position);
        },
      };
    },
  }, [
    cam([-0.45, 1.35, 2.9], [1.4, 1.4, -0.8], [0.0, 1.35, 2.8], [1.45, 1.4, -0.8], 38),
    cam([1.3, 1.45, 2.6], [0.9, 1.4, 0.05], [1.1, 1.5, 2.35], [0.9, 1.4, 0.05], 30),
  ], [0.15, 0.15]),

  // ---------------------------------------------------------------- "and that father?"
  S507_1: {
    set: "district_ward", preset: "interior", fillI: 1.25,
    build(c) {
      const { ma, jhia, doctor } = cast(c, ["ma", "jhia", "doctor"]);
      const seatY = wardDoor(c);
      return {
        cam: cam([0.65, 1.6, 4.9], [0.0, 1.1, 0.2], [0.2, 1.5, 4.2], [-0.1, 1.15, 0.2], 36),
        run(u, lt, t) {
          const out = k(lt, 0.05, 1.5);
          const A = [-0.95, 0, -0.85], B = [-0.7, 0, 0.62];
          doctor.at(lerp(A[0], B[0], out), 0, lerp(A[2], B[2], out));
          const file = { armN: [128, -112, "hold", 1, "paper", 0] };
          const walking = out > 0.001 && out < 0.999;
          doctor.set({ pose: walking ? { ...file, legs: "walk", phase: out * 8, stride: 0.7 } : file, face: F.calm, flip: 1, t });
          const rise = (a, x, z, delay, face) => {   // z: seated just in front of the plank, hands included
            const up = k(lt, delay, delay + 0.75), L = a.look.legL, ys = seatY - L * 0.62 * a.unit + 0.02;
            a.at(x - 0.08 * up, lerp(ys, 0, up), lerp(z, 0.98, up));
            shade(a, up > 0.5);
            const pose = up <= 0 ? { legs: "sit", lean: lt > 0.45 ? 0 : 0.2, tilt: lt > 0.45 ? 0 : 0.22, armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1] }
              : { legs: "stand", drop: L * 0.38 * (1 - up), lean: 0.22 * Math.sin(up * Math.PI), armN: [lerp(120, 100, up), lerp(-150, -62, up), "palm", 1] };
            a.set({ pose, face: lt < 0.45 ? F.down : face, flip: lookTo(c, a, doctor.position), t });
          };
          rise(ma, 0.62, 0.74, 1.05, F.pleading);
          rise(jhia, 1.34, 0.83, 1.25, F.worried);
        },
      };
    },
  },

  // ---------------------------------------------------------------- "he has survived"
  ...angles("S508", 1, {
    set: "district_ward", preset: "interior",
    build(c) {
      const { ma, bapa, jhia, doctor } = cast(c, ["ma", "bapa", "jhia", "doctor"]);
      blanket(c, -0.4, 1.08, 0.9, -1.0);
      box(0.3, 0.62, 0.66, flat("#c8d2d8", 0.97), -1.0, 0.98, -1.42, c.root, { rz: 0.2 });
      return {
        cam: cam([1.9, 1.55, 4.2], [1.18, 1.1, -0.85], [1.22, 1.46, 3.65], [1.14, 1.12, -0.85], 31),
        run(u, lt, t) {
          // father sits up against the pillow; his hand searches, then finds hers
          const search = k(lt, 2.4, 3.0), found = k(lt, 3.9, 4.3);
          const sweep = search * (1 - found);
          seated(bapa, -0.6, 0.7, -1.18);
          bapa.set({ pose: mix({ legs: "sit", lean: -0.08, armN: [120, -160, "rest", 1], armF: [90, -150, "rest", 1] }, { legs: "sit", lean: 0.02, armN: [244 + 16 * Math.sin(lt * 4.2) * sweep, -112 + 55 * Math.sin(lt * 6.1) * sweep, "open", 1], armF: [90, -150, "rest", 1] }, search), face: { ...FACE.blind, lookY: -0.35, curve: found > 0.5 ? 0.15 : -0.3, mouth: found > 0.5 ? "smile" : "flat" }, flip: 1, t });
          const hb = bapa.handPos(c.camera, "N");
          // daughter takes the hand
          jhia.at(0.62, 0, -0.74);
          const take = k(lt, 3.5, 4.2);
          const reach = { lean: 0.14, armN: [228, 62, "palm", 1], armF: [176, 30, "palm", 1] };
          jhia.set({ pose: mix({ armN: [96, -62, "palm", 1] }, reach, take), face: lt < 1.2 ? F.worried : lt < 3.3 ? F.curious : F.sad, flip: -1, t });
          if (take > 0) { const hj = jhia.handPos(c.camera, "N"); jhia.position.x += clamp(hb.x + 0.03 - hj.x, -0.4, 0.4) * take; }
          // mother: shoulders drop in relief, then stiffen
          const tense = { armN: [104, -40, "fist", 1], armF: [-20, -52, "fist", -1], farFront: true, lean: 0.04 };
          const eased = { armN: [-30, -222, "rest", 1], armF: [40, -220, "rest", -1], lean: 0.16, tilt: 0.12, drop: 14 };
          const stiff = { armN: [96, -52, "palm", 1], lean: -0.06, tilt: -0.04 };
          const m = keys(lt, [[0, tense, F.fear], [1.0, eased, F.relief], [2.7, stiff, F.worried], [4.4, stiff, F.sad]], 0.5);
          ma.at(2.22, 0, -0.85);
          ma.set({ pose: m.pose, face: m.face, flip: lt < 4.4 ? lookTo(c, ma, [1.4, 0, -0.55]) : lookTo(c, ma, bapa.position), t });
          // the doctor, gently
          const file = [60, -150, "hold", 1, "paper", 0];
          const d = keys(lt, [[0, { armN: [150, -120, "rest", 1], armF: file }], [0.35, { armN: [198, -46, "open", 1], armF: file }], [1.7, { armN: [168, -20, "palm", -1], armF: file, tilt: 0.08 }], [4.0, { armN: [120, -150, "rest", 1], armF: file, tilt: 0.12 }]], 0.5);
          doctor.at(1.4, 0, -0.55);
          doctor.set({ pose: d.pose, face: talk(c, t, lt < 1.45 ? F.calm : { ...F.sad, lid: 0.25, curve: -0.3 }), flip: lookTo(c, doctor, ma.position), t });
        },
      };
    },
  }, [
    cam([2.0, 1.5, 2.7], [1.45, 1.35, -0.6], [1.75, 1.5, 2.5], [1.45, 1.35, -0.6], 30),
    { cam: cam([3.0, 1.4, 1.4], [2.0, 1.3, -0.8], [2.8, 1.45, 1.3], [2.0, 1.3, -0.8], 30), hide: ["doctor"] },
    { cam: cam([1.2, 1.35, 2.0], [0.0, 1.15, -1.0], [0.9, 1.3, 1.8], [0.0, 1.15, -1.0], 34), hide: ["doctor"] },
  ], [0.36, 0.28, 0.36]),

  // ---------------------------------------------------------------- home again: she will read for him
  ...angles("S509", 1, {
    set: "home_yard", preset: "dawn",
    build(c) {
      tulsiPost(c);
      const { bapa, jhia } = cast(c, ["bapa", "jhia"]);
      yardLamp(c);
      const closed = group(c.root, 0, 0, 0);
      box(0.3, 0.05, 0.22, flat("#2f6fb0", 0.7), 0, 0, 0, closed); box(0.28, 0.03, 0.226, flat("#fbf6e6", 0.9), 0.015, 0, 0, closed); box(0.17, 0.006, 0.07, flat("#f6f1e2", 0.9), 0, 0.028, 0, closed);
      return {
        cam: cam([-0.55, 1.28, 2.0], [0.4, 0.95, -2.0], [-0.05, 1.22, 1.45], [0.38, 0.98, -2.0], 32),
        run(u, lt, t) {
          c.set.lights(0.16);
          const open = k(lt, 0.35, 0.8);
          const hold = [150, -150, "hold", 1, "book", -0.12];
          const line = lt > 1.0 ? clamp((lt - 1.0) / 2.3) : 0;
          seated(jhia, 0.04, YARD.sitY, YARD.sitZ + 0.02);
          const reading = { legs: "sit", lean: 0.08, tilt: lt > 2.6 ? -0.04 : 0.1, armF: hold, armN: [lerp(150, 236, line), -118 + 5 * Math.sin(line * 20), "point", 1], farFront: true };
          const shut = { legs: "sit", lean: 0.1, tilt: 0.1, armF: [120, -150, "palm", 1], armN: [lerp(150, 230, open), lerp(-120, -60, open), "hold", 1], farFront: true };
          jhia.set({ pose: open < 1 ? shut : reading, face: talk(c, t, { ...F.calm, lookY: lt > 2.5 ? -0.2 : 0.7 }), flip: 1, t });
          closed.visible = open < 1;
          const hp = jhia.handPos(c.camera, "F"); closed.position.set(hp.x + 0.03, hp.y + 0.03, hp.z + 0.04); closed.rotation.set(0.9, 0, open * 0.5);
          // he turns his face to her voice
          const turn = k(lt, 1.35, 1.9);
          seated(bapa, 0.8, YARD.sitY, YARD.sitZ - 0.03);
          bapa.set({ pose: { legs: "sit", lean: 0.02 + 0.1 * turn, tilt: lt < 1.6 ? -0.12 : 0.12 * turn, armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1] }, face: lt < 2.2 ? FACE.blind : { ...FACE.blind, mouth: "smile", curve: 0.4, brow: -0.9 }, flip: lt < 1.6 ? 1 : -1, t });
        },
      };
    },
  }, [
    cam([-0.55, 1.28, 2.0], [0.4, 0.95, -2.0], [-0.05, 1.22, 1.45], [0.38, 0.98, -2.0], 32),
    cam([1.9, 1.15, 1.1], [0.6, 1.1, -2.0], [1.6, 1.2, 0.9], [0.55, 1.1, -2.0], 30),
  ], [1, 1]),

  // ---------------------------------------------------------------- "that was the wrong thing"
  ...angles("S510", 1, {
    set: "home_yard", preset: "dawn",
    build(c) {
      tulsiPost(c);
      const { ma, bapa, jhia } = cast(c, ["ma", "bapa", "jhia"]);
      yardLamp(c);
      return {
        cam: cam([1.15, 1.4, 1.75], [0.46, 1.03, -2.0], [0.75, 1.32, 1.05], [0.52, 1.02, -2.0], 33),
        run(u, lt, t) {
          c.set.lights(0.16);
          const rest = k(lt, 2.2, 3.6);
          seated(jhia, 0.02, YARD.sitY, YARD.sitZ - 0.02);
          jhia.set({ pose: { legs: "sit", lean: 0.08 + 0.14 * rest, tilt: 0.1 + 0.28 * rest, headY: -38 * rest, armN: [150, -138, "rest", 1], armF: [130, -150, "rest", 1] }, face: rest > 0.8 ? FACE.asleep : { ...F.sad, lookY: 0.6 }, flip: 1, t });
          // fingers travel over the page he cannot read
          const trace = Math.sin(lt * 1.9);
          seated(bapa, 0.86, YARD.sitY, YARD.sitZ + 0.05);
          bapa.set({ pose: { legs: "sit", lean: 0.07, tilt: lt > 4.4 ? 0.2 : 0.05, armF: [52, -146, "hold", 1, "book", -0.12], armN: [214 + 24 * trace, -124 + 5 * Math.sin(lt * 5.5), "palm", 1], farFront: true }, face: talk(c, t, { ...FACE.blind, mouth: "frown", brow: -1.05, lid: 0.28, curve: -0.6 }), flip: -1, t });
          // the mother at the door, listening
          ma.at(-0.82, 0.45, -3.12);
          ma.set({ pose: mix({ armN: [-30, -222, "rest", 1] }, { armN: [92, -52, "palm", 1], tilt: 0.12 }, k(lt, 2.9, 3.7)), face: F.sad, flip: lookTo(c, ma, bapa.position), t });
        },
      };
    },
  }, [
    cam([1.15, 1.4, 1.75], [0.46, 1.03, -2.0], [0.95, 1.36, 1.45], [0.5, 1.03, -2.0], 33),
    cam([2.0, 1.25, 0.7], [0.65, 1.2, -2.0], [1.7, 1.3, 0.5], [0.65, 1.2, -2.0], 32),
    cam([-0.4, 1.5, 3.6], [-0.1, 1.0, -2.2], [0.0, 1.5, 3.3], [-0.1, 1.0, -2.2], 36),
  ], [0.36, 0.3, 0.34]),

  // ---------------------------------------------------------------- he lived because we wrote it
  ...angles("S511", 1, {
    set: "home_yard", preset: "dawn",
    build(c) {
      tulsiPost(c);
      const { ma, bapa, jhia } = cast(c, ["ma", "bapa", "jhia"]);
      yardLamp(c);
      mist(c.root, 20, { at: [0, 0.05, 0.9], box: [18, 0.35, 3.5], w: 5, h: 0.9, opacity: 0.42, color: "#ffe9d8", speed: 1.5, seed: 44 });
      return {
        cam: cam([0.5, 2.15, 5.4], [0.0, 1.05, -2.1], [0.9, 3.1, 7.6], [0.0, 1.05, -2.2], 36),
        run(u, lt, t) {
          c.set.lights(0.16);
          c.set.mist(1);
          seated(jhia, 0.08, YARD.sitY, YARD.sitZ);
          jhia.set({ pose: { legs: "sit", lean: 0.1, tilt: 0.16, armF: [150, -150, "hold", 1, "book", -0.12], armN: [190, -118, "point", 1], farFront: true }, face: F.down, flip: 1, t });
          seated(bapa, 0.8, YARD.sitY, YARD.sitZ);
          bapa.set({ pose: { legs: "sit", lean: 0.08, tilt: 0.08, armN: [120, -150, "rest", 1] }, face: FACE.blind, flip: -1, t });
          const from = [-0.7, 0.45, -3.05], mid = [-1.0, 0.45, -2.35];
          const walking = lt < 1.5;
          if (walking) { stroll(c, ma, from, mid, lt, 0.2, 1.5, { t, face: F.down }); shade(ma, true); }
          else {
            const sit = k(lt, 1.5, 2.6), ys = YARD.sitY - ma.look.legL * 0.62 * ma.unit + 0.02;
            ma.at(-1.0 + 0.1 * sit, lerp(0.45, ys, sit), lerp(-2.35, YARD.sitZ + 0.02, sit));
            shade(ma, false);
            ma.set({ pose: sit >= 1 ? { ...SIT, armN: [lerp(120, 200, k(lt, 3.0, 3.6)), lerp(-150, -110, k(lt, 3.0, 3.6)), "palm", 1] } : { legs: "stand", drop: ma.look.legL * 0.38 * sit, lean: 0.2 * Math.sin(sit * Math.PI) }, face: F.down, flip: 1, t });
          }
        },
      };
    },
  }, [
    cam([0.5, 2.15, 5.4], [0.0, 1.05, -2.1], [0.7, 2.5, 6.3], [0.0, 1.05, -2.15], 36),
    cam([-0.2, 1.1, 1.3], [0.0, 0.85, -2.0], [0.2, 1.2, 1.5], [0.0, 0.9, -2.0], 34),
  ], [0.22, 0.23]),

  // ---------------------------------------------------------------- thirty-eight did not
  ...angles("S511", 3, {
    set: "village_lane", preset: "dawn", fillI: 0.9,
    build(c) {
      const update = diyas(c, LAMPS38, { s: 1.25, halo: 0.42, lights: 4, power: 3.5 });
      const folk = [["hm_vm1", -3.9, -2.05], ["hm_vw1", -2.5, -2.2], ["hm_vm2", 0.95, -2.0], ["hm_vw2", 1.7, -2.15], ["hm_vm3", 3.1, -2.0], ["hm_vw3", 4.5, -2.2]]
        .map(([id, x, z]) => ({ a: c.actor(id, { res: 0.9 }), x, z }));
      const kp = c.actor("hm_padosi", { res: 1.1 });
      mist(c.root, 18, { at: [0, 0.02, -1.2], box: [18, 0.25, 4], w: 5, h: 0.75, opacity: 0.2, color: "#ffeadb", speed: 0.55, seed: 52 });
      const target = LAMPS38[2 * 7 + 1];   // a lamp of the front row
      return {
        cam: cam([-3.5, 1.05, 2.5], [-1.0, 0.45, -0.7], [0.1, 3.5, 6.6], [0.05, 0.45, -0.9], 38),
        run(u, lt, t) {
          c.set.mist(1); c.set.lights(0.25);
          update(t);
          for (const f of folk) { f.a.at(f.x, 0, f.z); f.a.set({ pose: f.x > 0 ? { tilt: 0.16, armN: [112, -62, "palm", 1], armF: [-8, -64, "palm", -1], farFront: true } : { tilt: 0.18 }, face: F.down, flip: f.x < 0 ? 1 : -1, t }); }
          // an old man kneels and closes both hands round one flame against the breeze
          const cup = k(lt, 0.2, 1.3);
          const kneel = { legs: "kneel", lean: 0.12, tilt: 0.14, armN: [110, -130, "rest", 1], armF: [100, -130, "rest", 1] };
          const shield = { legs: "kneel", lean: 0.7, tilt: 0.14, armN: [108, -228, "palm", 1], armF: [118, -226, "palm", -1], farFront: true };
          kp.at(target[0] - 0.6, 0, target[2] - 0.05);
          kp.set({ pose: mix(kneel, shield, cup), face: F.down, flip: 1, t });
          const hn = kp.handPos(c.camera, "N"), hf = kp.handPos(c.camera, "F");
          kp.position.x += (target[0] - (hn.x + hf.x) / 2) * cup;
          kp.position.z += (target[2] - 0.05 - (hn.z + hf.z) / 2) * cup;
        },
      };
    },
  }, [
    cam([-0.6, 0.95, 2.0], [-1.35, 0.7, -0.55], [-0.9, 0.9, 1.8], [-1.3, 0.62, -0.55], 34),
    cam([0.0, 0.75, 1.7], [2.0, 1.0, -1.5], [3.4, 0.75, 1.7], [2.4, 1.05, -1.5], 36),
    cam([0.6, 2.4, 6.6], [0.05, 0.5, -0.9], [0.1, 3.5, 6.6], [0.05, 0.45, -0.9], 38),
  ], [0.17, 0.19, 0.19]),

  // ---------------------------------------------------------------- she leads him; the lamp is lit
  ...angles("S512", 1, {
    set: "home_yard", preset: "dawn",
    build(c) {
      tulsiPost(c);
      const { ma, bapa, jhia } = cast(c, ["ma", "bapa", "jhia"]);
      const lit = (lt) => k(lt, 2.15, 2.8);
      shotLamp(c, YARD.lamp, { power: 6, state: (lt) => [lit(lt), 0.5] });
      const match = group(c.root);
      const stick = cyl(0.007, 0.007, 1, flat("#d9b45a", 0.8), 0, 0, 0, match);
      const flame = mesh(new THREE.ConeGeometry(0.028, 0.085, 8), new THREE.MeshBasicMaterial({ color: "#ffd25a" }), 0, 0, 0, match, { cast: false });
      const mg = glow(match, 0, 0, 0, 0.42, "#ffb050", 0.9);
      return {
        cam: cam([-0.5, 1.85, 5.3], [0.3, 0.85, -1.0], [0.2, 1.7, 4.7], [0.25, 0.85, -1.0], 36),
        run(u, lt, t) {
          c.set.lights(0.16);
          // the mother strikes a match and carries it to the wick
          const strike = k(lt, 0.7, 0.95), reach = k(lt, 1.25, 2.1), away = k(lt, 3.1, 3.7);
          ma.at(-1.12, 0, -1.9);
          const ready = { lean: 0.1, armN: [120, -90, "hold", 1], armF: [170, -108, "hold", 1], farFront: true };
          const struck = { lean: 0.12, armN: [196, -62, "hold", 1], armF: [120, -110, "hold", 1], farFront: true };
          const give = { lean: 0.26, tilt: 0.06, armN: [250, -74, "hold", 1], armF: [120, -140, "rest", 1] };
          const done = { lean: 0.06, armN: [112, -62, "palm", 1], armF: [-8, -64, "palm", -1], farFront: true };
          ma.set({ pose: mix(mix(mix(ready, struck, strike), give, reach), done, away), face: lt < 2.3 ? FIRM : F.relief, flip: 1, t });
          const h = ma.handPos(c.camera, "N");
          const wick = V(YARD.lamp[0], YARD.lamp[1] + 0.13, YARD.lamp[2] + 0.04);
          const toward = wick.clone().sub(h).normalize().lerp(V(0.55, 0.75, 0.1).normalize(), 1 - reach).normalize();
          const len = lerp(0.16, clamp(h.distanceTo(wick), 0.14, 0.34), reach);
          const tip = h.clone().addScaledVector(toward, len);
          stick.position.copy(h).addScaledVector(toward, len / 2); stick.scale.y = len; stick.quaternion.setFromUnitVectors(V(0, 1, 0), toward);
          flame.position.copy(tip).add(V(0, 0.04, 0)); mg.position.copy(flame.position);
          flame.visible = mg.visible = lt > 0.85;
          flame.scale.setScalar(0.85 + 0.15 * Math.sin(t * 23));
          match.visible = away < 0.5;
          // daughter walks ahead, her hand behind her holding his, step by slow step
          const q = clamp(lt / c.dur), x = lerp(1.7, 0.3, q);
          const dist = 1.7 - x, step = dist * 7.2;
          jhia.at(x, 0, 0.4);
          jhia.set({ pose: { legs: "walk", phase: step, stride: 0.45, armN: [-176, -24, "fist", -1], armF: [48 + 20 * Math.sin(step), -222, "rest", -1] }, face: { ...F.happy, lookX: -0.4 }, flip: lt % 3.2 > 1.9 && lt % 3.2 < 2.8 ? 1 : -1, t });
          // keep the near arm trailing behind even while she looks back at him
          if (jhia.flip === 1) jhia.set({ pose: { legs: "walk", phase: step, stride: 0.45, armN: [196, -24, "fist", 1] }, face: F.happy, flip: 1, t });
          bapa.at(x + 0.9, 0, 0.36);
          bapa.set({ pose: { legs: "walk", phase: step * 0.82, stride: 0.4, lean: 0.07, tilt: 0.06, armN: [172, -178, "fist", 1], armF: [150, -110, "open", 1] }, face: { ...FACE.blind, mouth: "smile", curve: 0.4, brow: -0.6 }, flip: -1, t });
          const hj = jhia.handPos(c.camera, "N"), hb = bapa.handPos(c.camera, "N");
          bapa.position.x += hj.x - hb.x;
        },
      };
    },
  }, [
    cam([-0.5, 1.85, 5.3], [0.3, 0.85, -1.0], [0.2, 1.7, 4.7], [0.25, 0.85, -1.0], 36),
    cam([-2.7, 1.1, 0.5], [-0.85, 0.95, -2.0], [-2.4, 1.15, 0.4], [-0.8, 0.95, -2.0], 40),
  ], [0.28, 0.22]),

  // ---------------------------------------------------------------- the ending picture: the same spot, no pouch
  S512_3: {
    set: "home_yard", preset: "dawn", fillI: 1.0,
    build(c) {
      tulsiPost(c);
      shotLamp(c, YARD.lamp, { s: 0.7, power: 2.2, state: (lt) => [1, k(lt, 0.4, 3.2)] });
      const book = openBook(c.root, YARD.book[0], YARD.book[1] - 0.018, YARD.book[2] - 0.08, 2.46, 0.95);
      // a bund road far out in the fields beyond the yard's left side, square to the lens
      const along = [0.775, 0.63], mid = [-20.4, 22.9];
      box(80, 1.25, 3.2, flat("#b98a58", 0.95), mid[0], 0.62, mid[1], c.root, { ry: -0.683 });
      const amb = ambulance(c.root, mid[0], 1.25, mid[1], -0.683);
      return {
        cam: cam([0.95, 1.04, -3.52], [-0.4, 0.56, -1.74], [0.66, 0.9, -3.4], [-0.48, 0.5, -1.7], 39, 37),
        run(u, lt, t) {
          c.set.lights(0.16); c.set.mist(1);
          const m = -3 + lt * 5.4;
          amb.position.set(mid[0] + along[0] * m, 1.25, mid[1] + along[1] * m); amb.userData.roll(lt * 5.4);
          const breeze = k(lt, 0.7, 1.7) * (1 - k(lt, 2.4, 3.6));
          book.userData.lift(breeze * (0.85 + 0.12 * Math.sin(lt * 9)));
        },
      };
    },
  },

  // ---------------------------------------------------------------- the village comes in for the song
  ...angles("S513", 1, {
    set: "home_yard", preset: "dawn",
    build(c) {
      tulsiPost(c);
      const { ma, bapa, jhia, padosi } = cast(c, ["ma", "bapa", "jhia", "padosi"]);
      yardLamp(c);
      stool(c.root, -1.95, -0.6, 0.4);
      const A = Object.fromEntries(["vm1", "vw1", "vw3", "vm3"].map((n) => [n, c.actor(`hm_${n}`, { res: 0.9 })]));
      // [actor, from, to (stand), seat or null, seat spot, walk start, walk end]
      const plan = [
        { a: padosi, from: [-2.5, 0, 1.3], to: [2.0, 0, -0.3], seat: YARD.cot[1] + 0.03, at: [2.0, COT_Z], t0: 0, t1: 2.9 },
        { a: A.vm3, from: [-3.7, 0, 2.0], to: [2.95, 0, -0.2], seat: YARD.cot[1] + 0.03, at: [2.95, COT_Z], t0: 0.1, t1: 3.15 },
        { a: A.vw1, from: [-2.9, 0, 0.5], to: [-1.8, 0, -1.7], seat: YARD.sitY, at: [-1.8, YARD.sitZ], t0: 0, t1: 2.1 },
        { a: A.vm1, from: [-3.9, 0, 1.6], to: [-1.95, 0, -0.2], seat: 0.4, at: [-1.95, -0.4], t0: 0.1, t1: 2.7 },
        { a: A.vw3, from: [-4.4, 0, 1.95], to: [-3.0, 0, -0.35], t0: 0, t1: 3.0 },   // starts clear of the front wall: from the lens its top would hide her shins
      ];
      return {
        cam: cam([3.2, 2.55, 6.7], [-1.5, 0.8, -0.3], [0.9, 1.95, 5.3], [-0.05, 0.85, -1.4], 40, 36),
        run(u, lt, t) {
          c.set.lights(0.16);
          const closer = k(lt, 1.7, 2.5), hand = k(lt, 2.5, 3.1);
          seated(ma, -0.95, YARD.sitY, YARD.sitZ);
          ma.set({ pose: { ...SIT, armN: [96, -56, "palm", 1] }, face: lt < 1.0 ? F.calm : F.relief, flip: lt < 2.8 ? -1 : 1, t });
          seated(jhia, lerp(0.0, 0.16, closer), YARD.sitY, YARD.sitZ + 0.03);
          jhia.set({ pose: { legs: "sit", lean: 0.08 * closer, tilt: 0.03 * hand, armN: [lerp(130, 218, hand), lerp(-140, -92, hand), "palm", 1], armF: [130, -140, "rest", 1] }, face: lt < 1.7 ? F.happy : F.calm, flip: lt < 1.5 ? -1 : 1, t });
          seated(bapa, 0.98, YARD.sitY, YARD.sitZ);
          bapa.set({ pose: { legs: "sit", lean: 0.04, tilt: 0.02 * hand, armN: [lerp(120, 218, hand), lerp(-150, -138, hand), "palm", 1] }, face: { ...FACE.blind, mouth: "smile", curve: 0.5, brow: -0.7 }, flip: -1, t });
          for (const p of plan) {
            const walking = lt < p.t1;
            if (walking) {
              shade(p.a, true);
              const moving = stroll(c, p.a, p.from, p.to, lt, p.t0, p.t1, { t, face: F.calm });
              if (!moving) p.a.set({ pose: {}, face: F.calm, flip: lookTo(c, p.a, [0, 0, -2]), t });
              continue;
            }
            const s = k(lt, p.t1, p.t1 + 0.7), flip = lookTo(c, p.a, [0.2, 0, -2.0]);
            if (p.seat != null) {
              const legs = sitDown(p.a, p.to, p.at, p.seat, s);
              shade(p.a, s < 0.5);
              p.a.set({ pose: { ...legs, armN: [120, -150, "rest", 1], armF: [130, -140, "rest", 1] }, face: F.calm, flip, t });
            } else {
              p.a.at(...p.to);
              p.a.set({ pose: mix({}, { armN: [112, -62, "palm", 1], armF: [-8, -64, "palm", -1], farFront: true }, s), face: F.calm, flip, t });
            }
          }
        },
      };
    },
  }, [
    cam([3.2, 2.55, 6.7], [-1.5, 0.8, -0.3], [0.9, 1.95, 5.3], [-0.05, 0.85, -1.4], 40, 36),
    cam([-0.95, 1.05, -0.2], [0.3, 1.0, -2.0], [-0.7, 1.1, -0.3], [0.3, 1.0, -2.0], 36),
  ], [1, 1]),

  // ---------------------------------------------------------------- sources: a quiet dawn lane behind the list
  // The card covers all but a band at each side, so riders and birds are spread to keep those bands moving.
  S900_1: {
    set: "village_lane", preset: "dawn", fillI: 0.95,
    build(c) {
      const update = diyas(c, LAMPS38, { s: 1.35, halo: 0.45, lights: 4, power: 3.5 });
      const near = cyclist(c, "hm_vm1"), far = cyclist(c, "hm_vm3", "#7a2f28");
      flock(c.root, { n: 21, at: [0, 7.4, -22], mode: "pass", span: 46, speed: 0.3, spread: 3.0, size: 0.6, color: "#2a2630", seed: 61 });
      mist(c.root, 22, { at: [0, 0.02, -2.0], box: [30, 0.35, 7], w: 6, h: 0.85, opacity: 0.32, color: "#ffeadb", speed: 0.9, seed: 63 });
      return {
        cam: cam([-0.8, 2.45, 7.4], [-0.35, 1.95, -1.0], [0.7, 2.35, 6.9], [0.25, 1.9, -1.0], 40),
        run(u, lt, t) {
          c.set.mist(1); c.set.lights(0.3);
          update(t);
          near(-4.5 + lt * 0.68, 0.42, lt * 0.68, t, 1);
          far(5.4 - lt * 0.74, -2.15, lt * 0.74, t, -1);
        },
      };
    },
  },
  S901_1: {
    set: "village_lane", preset: "dawn", fillI: 0.95,
    build(c) {
      const update = diyas(c, LAMPS38, { s: 1.35, halo: 0.45, lights: 4, power: 3.5 });
      const near = cyclist(c, "hm_vm3", "#2a4a8a"), far = cyclist(c, "hm_vm1", "#1f6a4a");
      flock(c.root, { n: 17, at: [1, 6.6, -21], mode: "pass", span: 44, speed: 0.27, spread: 3.0, size: 0.6, color: "#2a2630", seed: 67 });
      mist(c.root, 22, { at: [0, 0.02, -1.2], box: [30, 0.35, 7], w: 6, h: 0.85, opacity: 0.32, color: "#ffeadb", speed: 0.8, seed: 69 });
      return {
        cam: cam([2.1, 1.75, 6.5], [1.35, 1.6, -1.0], [0.3, 2.15, 7.7], [0.05, 1.7, -1.0], 42),
        run(u, lt, t) {
          c.set.mist(1); c.set.lights(0.2);
          update(t);
          near(5.6 - lt * 0.66, 0.42, lt * 0.66, t, -1);
          far(-5.2 + lt * 0.7, -2.15, lt * 0.7, t, 1);
        },
      };
    },
  },
};
