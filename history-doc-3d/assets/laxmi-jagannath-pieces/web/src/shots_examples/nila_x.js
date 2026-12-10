// Helpers for the Part 1 hill shots (nila.js): crow, light-bird, sand kick, cloth, leaf, cotton, clay lamps, trays, rings, staff, mound.
// Every function is a pure function of time: nothing here keeps state between frames.
import * as THREE from "three";
import { mesh, box, cyl, flat, gold, pbr, glow, particles, rnd, clamp, lerp, smooth } from "../world/kit.js";
import { elephant, block as crowdBlock } from "./lib.js";
import { height, FLOOR, softPuff } from "../sets/nila_hill.js";

export const ON = (a, x, z, dy = 0) => a.at(x, height(x, z) + dy, z);
export const ease = (a, b, x) => smooth(a, b, x);
export const arc = (u) => Math.sin(clamp(u) * Math.PI);

// ---------------------------------------------------------------- crow: a scruffy black crow, body along +x
export function crow(c, { s = 1.7 } = {}) {
  const root = new THREE.Group(); c.add(root);
  const body = new THREE.Group(); root.add(body);
  const blk = new THREE.MeshStandardMaterial({ color: "#2a2833", roughness: 0.55, metalness: 0.15 }), sheen = new THREE.MeshStandardMaterial({ color: "#4a5aa8", roughness: 0.3, metalness: 0.45 });
  const beak = new THREE.MeshStandardMaterial({ color: "#8a8791", roughness: 0.4 });
  mesh(new THREE.SphereGeometry(1, 14, 10), blk, 0, 0, 0, body).scale.set(0.21, 0.1, 0.095);
  mesh(new THREE.SphereGeometry(1, 12, 8), sheen, 0.02, 0.045, 0, body).scale.set(0.12, 0.05, 0.08);
  const head = new THREE.Group(); head.position.set(0.19, 0.05, 0); body.add(head);
  mesh(new THREE.SphereGeometry(0.066, 12, 10), blk, 0, 0, 0, head);
  const bk = mesh(new THREE.ConeGeometry(0.034, 0.1, 8), beak, 0.09, -0.008, 0, head); bk.rotation.z = -Math.PI / 2;
  for (const z of [-1, 1]) { mesh(new THREE.SphereGeometry(0.017, 8, 6), flat("#f4efe0"), 0.045, 0.02, z * 0.05, head); mesh(new THREE.SphereGeometry(0.009, 6, 5), flat("#0a0a0a"), 0.056, 0.02, z * 0.055, head); }
  for (let i = 0; i < 4; i++) { const t = mesh(new THREE.ConeGeometry(0.014, 0.07, 5), blk, -0.03 - i * 0.012, 0.06, (i - 1.5) * 0.02, head); t.rotation.z = 0.5 + i * 0.15; }   // scruffy crest
  const tail = new THREE.Group(); tail.position.set(-0.2, -0.005, 0); body.add(tail);
  for (let i = 0; i < 5; i++) { const f = mesh(new THREE.BoxGeometry(0.2, 0.008, 0.026), i % 2 ? blk : sheen, -0.09, 0, (i - 2) * 0.026, tail); f.rotation.y = (i - 2) * 0.09; }
  const legs = new THREE.Group(); body.add(legs);
  for (const z of [-1, 1]) { cyl(0.007, 0.006, 0.1, beak, 0.02, -0.1, z * 0.03, legs, { seg: 5 }); box(0.05, 0.006, 0.02, beak, 0.035, -0.152, z * 0.03, legs); }
  const wingShape = new THREE.Shape(); [[-0.1, 0], [0.06, 0], [0.08, 0.1], [0.02, 0.26], [-0.04, 0.4], [-0.1, 0.37], [-0.12, 0.2], [-0.13, 0.08]].forEach(([x, y], i) => (i ? wingShape.lineTo(x, y) : wingShape.moveTo(x, y)));
  const wgeo = new THREE.ShapeGeometry(wingShape, 6).rotateX(Math.PI / 2);
  const wings = [-1, 1].map((sd) => { const w = new THREE.Group(); w.position.set(0.04, 0.04, sd * 0.06); const m = mesh(wgeo, new THREE.MeshStandardMaterial({ color: "#3a3f6e", roughness: 0.4, metalness: 0.35, side: THREE.DoubleSide }), 0, 0, 0, w, { cast: false }); m.scale.z = sd; body.add(w); return w; });
  root.scale.setScalar(s);
  return {
    root,
    // x y z world; yaw heading; flap 0..1 phase of the beat; spread 0 folded .. 1 open; headDip lowers the head; walk shows legs
    set({ x, y, z, yaw = 0, pitch = 0, roll = 0, flap = 0, spread = 1, headDip = 0, legs: lg = false, hop = 0 }) {
      root.position.set(x, y, z); root.rotation.set(0, yaw, 0); body.rotation.set(0, 0, 0); body.rotation.z = pitch; body.rotation.x = roll;
      const up = Math.sin(flap * Math.PI * 2) * 0.85 * spread;
      wings[0].rotation.x = up - 1.4 * (1 - spread); wings[1].rotation.x = -up + 1.4 * (1 - spread);
      wings.forEach((w) => w.scale.set(1, 1, lerp(0.3, 1, spread)));
      head.rotation.z = -headDip; head.position.y = 0.05 - headDip * 0.05;
      legs.visible = lg; tail.rotation.z = -0.15 + Math.sin(flap * Math.PI * 2) * 0.08 * spread + hop * 0.2;
    },
  };
}

// ---------------------------------------------------------------- the bird-shaped light that leaves the crow
// a camera-facing glowing bird (three flap frames drawn on canvas), a halo and a short trail of glow
let BIRD_TEX = null;
function birdFrames() {
  if (BIRD_TEX) return BIRD_TEX;
  BIRD_TEX = [0, 1, 2].map((f) => {
    const cv = document.createElement("canvas"); cv.width = 256; cv.height = 192; const g = cv.getContext("2d");
    const grd = g.createRadialGradient(128, 100, 6, 128, 100, 110); grd.addColorStop(0, "rgba(255,246,200,0.55)"); grd.addColorStop(1, "rgba(255,230,150,0)");
    g.fillStyle = grd; g.fillRect(0, 0, 256, 192);
    const tipY = [34, 100, 160][f], midY = [58, 92, 128][f];
    g.fillStyle = "#fffbe6"; g.shadowColor = "#ffe08a"; g.shadowBlur = 22;
    for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(128, 100); g.bezierCurveTo(128 + sd * 30, midY - 10, 128 + sd * 70, midY - 6, 128 + sd * 112, tipY); g.bezierCurveTo(128 + sd * 80, midY + 26, 128 + sd * 44, midY + 32, 128, 118); g.closePath(); g.fill(); }
    g.beginPath(); g.ellipse(128, 112, 16, 30, 0, 0, 7); g.fill();            // body, head down-screen is the tail
    g.beginPath(); g.arc(128, 80, 12, 0, 7); g.fill();
    g.beginPath(); g.moveTo(122, 72); g.lineTo(128, 56); g.lineTo(134, 72); g.fill();
    g.beginPath(); g.moveTo(122, 134); g.lineTo(128, 168); g.lineTo(134, 134); g.fill();
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
  });
  return BIRD_TEX;
}
export function lightBird(c) {
  const fr = birdFrames();
  const mat = new THREE.SpriteMaterial({ map: fr[0], transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, fog: false, toneMapped: false });
  const sp = new THREE.Sprite(mat); sp.renderOrder = 9; c.add(sp);
  const halo = glow(c.root, 0, 0, 0, 2.0, "#ffe9a0", 0.6); halo.material.depthTest = false; halo.renderOrder = 8;
  const trail = Array.from({ length: 7 }, () => { const g = glow(c.root, 0, 0, 0, 0.5, "#ffe9a0", 0.5); g.material.depthTest = false; g.renderOrder = 7; return g; });
  return {
    sp,
    // k = brightness 0..1; flap phase in cycles; path(d) gives a position d seconds-of-path earlier (for the trail)
    set({ x, y, z, flap = 0, k = 1, size = 1, path = null, t = 0 }) {
      sp.visible = halo.visible = k > 0.01; sp.position.set(x, y, z);
      const ph = Math.sin(flap * Math.PI * 2); mat.map = fr[ph > 0.35 ? 0 : ph < -0.35 ? 2 : 1]; mat.opacity = Math.min(1, k);
      sp.scale.set(2.0 * size, 1.5 * size, 1);
      halo.position.set(x, y, z); halo.material.opacity = 0.4 * k; halo.scale.setScalar(1.25 * size * (0.92 + 0.08 * Math.sin(t * 9)));
      trail.forEach((g, i) => { const p = path ? path(-(i + 1) * 0.09) : null; g.visible = !!p && k > 0.02; if (p) { g.position.set(p[0], p[1], p[2]); g.scale.setScalar(size * (0.42 - i * 0.045)); g.material.opacity = k * 0.28 * (1 - i / 7); } });
    },
  };
}

// ---------------------------------------------------------------- dust: puffs kicked up and left to settle
// emit(te) -> [x, y, z] ground point at emission time te (shot seconds), or null when nothing is kicked
export function sandKick(c, { n = 46, color = "#ecc05a", life = 1.4, size = 0.5, spread = 1.0, opacity = 0.55 } = {}) {
  const mat = new THREE.MeshBasicMaterial({ map: softPuff(), color, transparent: true, depthWrite: false, opacity, fog: true });
  const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), mat, n); im.frustumCulled = false; im.renderOrder = 5; c.add(im);
  const M = new THREE.Matrix4(), P = new THREE.Vector3(), S = new THREE.Vector3(), Q = new THREE.Quaternion();
  return {
    update(lt, emit, t0, t1) {
      Q.copy(c.camera.quaternion);
      for (let i = 0; i < n; i++) {
        const te = lerp(t0, t1, i / (n - 1)), age = (lt - te) / life, p = age >= 0 && age < 1 ? emit(te) : null;
        if (!p) { im.setMatrixAt(i, M.compose(P.set(0, -50, 0), Q, S.setScalar(0))); continue; }
        const vx = (rnd(i, 1) - 0.5) * 1.6 * spread, vz = (rnd(i, 2) - 0.5) * 1.6 * spread, vy = 0.6 + rnd(i, 3) * 1.0, ag = Math.max(0, lt - te);
        const sz = size * (0.5 + rnd(i, 4)) * (0.5 + age * 1.5) * (1 - smooth(0.6, 1, age));
        im.setMatrixAt(i, M.compose(P.set(p[0] + vx * ag * 0.8, p[1] + 0.12 + vy * ag * (1 - ag * 0.5 / life) * 0.5, p[2] + vz * ag * 0.8), Q, S.setScalar(sz)));
      }
      im.instanceMatrix.needsUpdate = true;
    },
  };
}

// ---------------------------------------------------------------- cloth: a scarf or cloak hung from a shoulder, streaming east in the wind
export function cloth(c, { w = 0.34, len = 1.0, color = "#f0b020", trim = null, speed = 6 } = {}) {
  const NU = 6, NV = 14, geo = new THREE.PlaneGeometry(w, len, NU, NV);
  const base = geo.attributes.position.array.slice();
  const m = new THREE.MeshStandardMaterial({ color, side: THREE.DoubleSide, roughness: 0.6, metalness: trim ? 0.1 : 0 });
  const mm = new THREE.Mesh(geo, m); mm.castShadow = true; mm.frustumCulled = false; c.add(mm);
  if (trim) { const edge = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.02, 0.08, NU, 2), new THREE.MeshStandardMaterial({ color: trim, side: THREE.DoubleSide, roughness: 0.35, metalness: 0.6 })); edge.userData.edge = true; mm.add(edge); }
  return {
    mesh: mm,
    // anchor world point; wind 0..1 (0 hangs, 1 streams); flow +1 streams toward screen right, -1 left (use flowDir)
    set(anchor, wind, t, camera, { flow = 1, amp = 1 } = {}) {
      const p = geo.attributes.position, tt = t * speed;
      for (let i = 0; i <= NU; i++) for (let j = 0; j <= NV; j++) {
        const k = j * (NU + 1) + i, u = base[k * 3] / w, v = 1 - (base[k * 3 + 1] / len + 0.5);   // v 0 at the shoulder, 1 at the tip
        const dx = flow * wind * Math.pow(v, 1.25) * len * 0.95 * (1 + 0.14 * Math.sin(tt + v * 6 + u * 2)), lift = wind * v * v * len * 0.5;
        p.setXYZ(k, u * w * (1 - 0.35 * v) + dx, -v * len * (1 - 0.55 * wind) + lift + Math.sin(tt * 1.3 + v * 5) * 0.03 * wind, Math.sin(tt * 1.4 + v * 7 + u * 3) * 0.07 * (0.2 + wind) * v * amp);
      }
      p.needsUpdate = true; geo.computeVertexNormals();
      mm.position.copy(anchor); mm.rotation.y = Math.atan2(camera.position.x - anchor.x, camera.position.z - anchor.z);
      mm.children.forEach((e) => { if (e.userData.edge) { e.position.set(0, -len * (1 - 0.55 * wind) + lift_(len, wind), 0); e.visible = false; } });
    },
  };
}
const lift_ = (len, wind) => wind * len * 0.5;

// ---------------------------------------------------------------- small props
export function leaf(c, s = 1) {
  const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.bezierCurveTo(0.09, 0.03, 0.1, 0.16, 0.0, 0.2); sh.bezierCurveTo(-0.1, 0.16, -0.09, 0.03, 0, 0);
  const g = new THREE.Group(); c.add(g);
  mesh(new THREE.ShapeGeometry(sh, 8).translate(0, -0.1, 0), new THREE.MeshStandardMaterial({ color: "#4fa03c", side: THREE.DoubleSide, roughness: 0.6 }), 0, 0, 0, g, { cast: false });
  g.scale.setScalar(s * 1.5); return g;
}
export function cotton(c, s = 1) {
  const g = new THREE.Group(); c.add(g); const m = flat("#fffdf6", 1);
  for (let i = 0; i < 7; i++) mesh(new THREE.SphereGeometry(0.03 + rnd(i, 3) * 0.02, 8, 6), m, (rnd(i, 1) - 0.5) * 0.06, (rnd(i, 2) - 0.5) * 0.05, (rnd(i, 4) - 0.5) * 0.06, g, { cast: false });
  g.scale.setScalar(s); return g;
}
const lathe = (pts, seg = 20) => new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a, b)), seg);
// clay diya: bowl on the ground at (x, y, z); flame leans with bend (radians) and is lit by k 0..1
export function diya(c, x, y, z, { s = 1, seed = 1 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); c.add(g);
  mesh(lathe([[0.001, 0], [0.07, 0.005], [0.11, 0.03], [0.125, 0.06], [0.11, 0.07], [0.09, 0.05], [0.001, 0.04]]), flat("#b5522a", 0.8, { side: THREE.DoubleSide }), 0, 0, 0, g).scale.setScalar(s);
  const fl = new THREE.Mesh(new THREE.ConeGeometry(0.03 * s, 0.14 * s, 8), new THREE.MeshBasicMaterial({ color: "#ffd45a", toneMapped: false })); fl.position.y = 0.11 * s; g.add(fl);
  const hl = glow(g, 0, 0.13 * s, 0, 0.55 * s, "#ffb050", 0.85);
  return {
    g, set(t, { k = 1, bend = 0 } = {}) {
      const f = 1 + 0.14 * Math.sin(t * 13 + seed) + 0.09 * Math.sin(t * 29 + seed * 3);
      g.visible = true; fl.visible = k > 0.03; hl.visible = k > 0.03;
      fl.scale.set(1, f * k, 1); fl.rotation.z = -bend; fl.position.set(Math.sin(bend) * 0.04 * s, (0.05 + 0.06 * k) * s, 0);
      hl.scale.setScalar(0.55 * s * k * (0.92 + 0.12 * f)); hl.material.opacity = 0.85 * k;
    },
  };
}
// brass tray with marigolds, flat, about 0.5 m wide
export function tray(c) {
  const g = new THREE.Group(); c.add(g);
  mesh(lathe([[0.001, 0], [0.22, 0.008], [0.26, 0.04], [0.25, 0.045], [0.001, 0.015]]), gold(), 0, 0, 0, g, { cast: true }).material.side = THREE.DoubleSide;
  const col = [flat("#f58a14", 0.7), flat("#ffc61a", 0.7), flat("#fffaf0", 0.7)];
  for (let i = 0; i < 12; i++) { const a = rnd(i, 5) * 6.28, r = Math.sqrt(rnd(i, 6)) * 0.17; mesh(new THREE.SphereGeometry(0.04, 8, 6), col[i % 3], Math.cos(a) * r, 0.045, Math.sin(a) * r, g, { cast: false }); }
  return g;
}
// expanding rings on the pool; call set(age) every frame, age in seconds since the splash (negative: hidden)
export function rings(c, x, y, z, { n = 3, max = 1.4, speed = 1.1 } = {}) {
  const list = Array.from({ length: n }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 40), new THREE.MeshBasicMaterial({ color: "#e8f6ff", transparent: true, opacity: 0.6, depthWrite: false, side: THREE.DoubleSide })); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.renderOrder = 3; c.add(m); return m; });
  return (age) => list.forEach((m, i) => { const a = age - i * 0.28; m.visible = a > 0 && a < 1.6; if (m.visible) { m.scale.setScalar(0.06 + a * speed * max * 0.5); m.material.opacity = 0.55 * (1 - a / 1.6); } });
}
// Yama's dark staff with gold bands and a spiked gold crown (3D, lying or leaning)
export function staff3d(c, len = 2.9) {
  const g = new THREE.Group(); c.add(g);
  const dark = flat("#2c2540", 0.5), au = gold();
  cyl(0.045, 0.045, len, dark, 0, 0, 0, g, { rz: Math.PI / 2, seg: 10 });
  for (const q of [-0.4, -0.15, 0.2, 0.45]) cyl(0.05, 0.05, 0.06, au, q * len, 0, 0, g, { rz: Math.PI / 2, seg: 10 });
  for (let i = 0; i < 3; i++) { const sp = mesh(new THREE.ConeGeometry(0.035, 0.2, 6), au, len / 2 + 0.08, (i - 1) * 0.06, 0, g); sp.rotation.z = -Math.PI / 2; }
  return g;
}
// a sand hummock for a seated figure (stands behind the card)
export function mound(c, x, z, r = 1.2, h = 0.6) {
  const m = mesh(new THREE.SphereGeometry(1, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), pbr(null, 1, "#e9b82e", 0.97), x, height(x, z) - 0.05, z, c.root); m.scale.set(r, h + 0.05, r); return m;
}
export { FLOOR };

// ---------------------------------------------------------------- devotees: kneeling and standing worshippers with brass trays and clay lamps
// each one is a card; the tray and the 3D flame follow the near hand
export function devotees(c, specs) {
  const hv = new THREE.Vector3();
  const list = specs.map((sp, i) => {
    const a = c.actor(sp.look, { res: 0.75, shadow: true, scale: sp.s ?? 1 });
    const tr = tray(c), di = diya(c, 0, 0, 0, { s: 1.15, seed: i * 3 + 1 });
    return { a, tr, di, sp };
  });
  return {
    list,
    // st: x z pose face flip, lamp: 0 hidden, 1 lit, k flame, bend, dx dy dz hand offset, spin
    put(i, t, st) {
      const { a, tr, di } = list[i], x = st.x ?? list[i].sp.x, z = st.z ?? list[i].sp.z, y = st.y ?? height(x, z);
      a.at(x, y, z); a.set({ pose: st.pose ?? {}, face: st.face ?? { mouth: "smile" }, flip: st.flip ?? 1, t });
      const show = st.tray !== false;
      tr.visible = show; di.g.visible = show && (st.k ?? 1) >= 0;
      if (show) {
        a.handPos(c.camera, "N", hv);
        const o = st.off ?? [0, 0.02, 0];
        tr.position.set(st.tx ?? hv.x + o[0], st.ty ?? hv.y + o[1], st.tz ?? hv.z + o[2]); tr.rotation.set(st.rx ?? 0, st.ry ?? 0, st.rz ?? 0);
        di.g.position.set(tr.position.x, tr.position.y + 0.045, tr.position.z); di.g.rotation.copy(tr.rotation);
        di.set(t, { k: st.k ?? 1, bend: st.bend ?? 0 });
      }
    },
  };
}
export const rimY = FLOOR + 0.16;

// a short white-gold flash at a point (cotton touching a flame); k 0..1
export function flash(c, size = 1.4) {
  const g = glow(c.root, 0, 0, 0, size, "#fff2b0", 1); g.material.depthTest = false; g.renderOrder = 8; g.visible = false;
  return (x, y, z, k) => { g.visible = k > 0.01; g.position.set(x, y, z); g.scale.setScalar(size * (0.4 + k)); g.material.opacity = Math.min(1, k * 1.4); };
}


// ================================================================ building site (S205_2)
// A half-risen stone tower with bamboo scaffolds, an earth ramp, a great block on rollers hauled by two elephants,
// hundreds of builders. Everything is a pure function of (u, t).
export const SITE = { tx: 15, tz: -9, w0: 9.6, ht: 34, built: 11.0, rx0: -8, rz: -9, rw: 7.4, rise: 4.6 };
const wAt = (y) => SITE.w0 * Math.pow(Math.max(0.05, 1 - y / SITE.ht), 0.6);

// a bundle of straight bamboo poles as one instanced mesh
function poleSet(c, segs, color = "#cdb560", segsRound = 5) {
  const im = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, segsRound, 1), new THREE.MeshStandardMaterial({ color, roughness: 0.65 }), Math.max(1, segs.length));
  im.castShadow = true; im.frustumCulled = false; c.add(im);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), S3 = new THREE.Vector3();
  segs.forEach(([x0, y0, z0, x1, y1, z1, r = 0.07], i) => {
    A.set(x0, y0, z0); B.set(x1, y1, z1); D.subVectors(B, A); const L = D.length() || 1e-3;
    Q.setFromUnitVectors(UP, D.multiplyScalar(1 / L));
    im.setMatrixAt(i, M.compose(A.add(B).multiplyScalar(0.5), Q, S3.set(r, L, r)));
  });
  return im;
}

// a rope as n small cylinders along a sagging line; set(a, b, sag)
function rope(c, n = 10, r = 0.045, color = "#7a5630") {
  const im = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 5, 1), new THREE.MeshStandardMaterial({ color, roughness: 0.9 }), n); im.frustumCulled = false; im.castShadow = true; c.add(im);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), S3 = new THREE.Vector3(), P = new THREE.Vector3();
  return {
    set(a, b, sag = 0, wob = 0, t = 0) {
      const pt = (k, out) => out.set(lerp(a[0], b[0], k), lerp(a[1], b[1], k) - sag * 4 * k * (1 - k) + wob * Math.sin(k * Math.PI) * Math.sin(t * 9 + k * 3), lerp(a[2], b[2], k));
      for (let i = 0; i < n; i++) {
        pt(i / n, A); pt((i + 1) / n, B); D.subVectors(B, A); const L = D.length() || 1e-3;
        Q.setFromUnitVectors(UP, D.multiplyScalar(1 / L));
        im.setMatrixAt(i, M.compose(P.addVectors(A, B).multiplyScalar(0.5), Q, S3.set(r, L * 1.04, r)));
      }
      im.instanceMatrix.needsUpdate = true;
    },
  };
}

export function parasol(c, { r = 1.15, color = "#c4231c", trim = "#f2c230" } = {}) {
  const g = new THREE.Group(); c.add(g);
  const dome = mesh(new THREE.SphereGeometry(r, 20, 8, 0, Math.PI * 2, 0, Math.PI * 0.42), new THREE.MeshStandardMaterial({ color, roughness: 0.55, side: THREE.DoubleSide }), 0, 0, 0, g); dome.scale.y = 0.55;
  mesh(new THREE.TorusGeometry(r * 0.95, 0.045, 6, 28), new THREE.MeshStandardMaterial({ color: trim, roughness: 0.35, metalness: 0.5 }), 0, 0.0, 0, g, { rx: Math.PI / 2 });
  mesh(new THREE.SphereGeometry(0.1, 8, 6), new THREE.MeshStandardMaterial({ color: trim, roughness: 0.3, metalness: 0.7 }), 0, r * 0.55 * 0.97 + 0.05, 0, g);
  for (let i = 0; i < 28; i++) { const a = (i / 28) * Math.PI * 2; mesh(new THREE.BoxGeometry(0.05, 0.16, 0.012), new THREE.MeshStandardMaterial({ color: i % 2 ? trim : color, roughness: 0.5 }), Math.cos(a) * r * 0.97, -0.08, Math.sin(a) * r * 0.97, g, { ry: -a + Math.PI / 2 }); }
  return g;
}

export function buildSite(c) {
  const { tx, tz, rx0, rz, rw, rise, built } = SITE;
  let tb = 1e9; for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) tb = Math.min(tb, height(tx + i * 1.2, tz + j * 1.2));
  const y0 = height(rx0, rz), faceX = tx - wAt(rise) / 2, topY = tb + rise;
  const rampY = (x) => x <= rx0 ? height(x, rz) : x >= faceX ? topY : y0 + (topY - y0) * (x - rx0) / (faceX - rx0);
  const slope = Math.atan2(topY - y0, faceX - rx0);
  const stone = ["#a85c32", "#98502a", "#b4683a", "#a05830"], plank = "#a8794a";
  const rootG = new THREE.Group(); c.add(rootG);

  // ---- tower: dark core, courses of dressed stone, four ribs per course, the last course half laid
  const pitch = 0.85, nC = Math.floor(built / pitch);
  const core = mesh(new THREE.CylinderGeometry((wAt(built) / 2 - 0.05) * Math.SQRT2, (wAt(0) / 2 - 0.05) * Math.SQRT2, built, 4, 1).rotateY(Math.PI / 4), new THREE.MeshStandardMaterial({ color: "#3d2a1c", roughness: 1 }), tx, tb + built / 2, tz, rootG);
  mesh(new THREE.BoxGeometry(wAt(0) + 1.4, 1.4, wAt(0) + 1.4), new THREE.MeshStandardMaterial({ color: "#b48a58", roughness: 0.9 }), tx, tb + 0.1, tz, rootG);   // plinth
  const cs = [];
  for (let i = 0; i < nC - 1; i++) {
    const y = tb + 0.7 + (i + 0.5) * pitch, w = wAt(y - tb);
    cs.push([tx, y, tz, w, 0.8, w, i]);
    for (const [dx, dz, ax] of [[1, 0, 0], [-1, 0, 0], [0, 1, 1], [0, -1, 1]]) cs.push([tx + dx * (w / 2 + 0.1), y, tz + dz * (w / 2 + 0.1), ax ? w * 0.4 : 0.26, 0.8, ax ? 0.26 : w * 0.4, i + 3]);
    if (i % 4 === 3) cs.push([tx, y + 0.34, tz, w * 1.1, 0.2, w * 1.1, i]);          // projecting cornice every fourth course
  }
  { const i = nC - 1, y = tb + 0.7 + (i + 0.5) * pitch, w = wAt(y - tb), N = 4, cell = w / N;
    for (let a = 0; a < N; a++) for (let b = 0; b < N; b++) { if (rnd(a * 7 + b, 77) < 0.3 && a > 0 && a < N - 1) continue; cs.push([tx - w / 2 + (a + 0.5) * cell, y, tz - w / 2 + (b + 0.5) * cell, cell - 0.05, 0.8, cell - 0.05, a + b]); } }
  const courses = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.92 }), cs.length);
  courses.castShadow = courses.receiveShadow = true; courses.frustumCulled = false; rootG.add(courses);
  { const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), col = new THREE.Color();
    cs.forEach(([x, y, z, w, h, d, k], i) => { courses.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), Q, new THREE.Vector3(w, h, d))); courses.setColorAt(i, col.set(stone[Math.floor(rnd(i, 5) * 4)])); }); }

  // ---- scaffolds of bamboo around the upper tower
  const segs = [], decks = [], hs = 5.3, levels = [7.2, 9.5, 11.8];
  const topPole = tb + 14.2;
  const ring = []; for (let k = -3; k <= 3; k++) { const o = k * hs / 3; ring.push([tx + o, tz - hs, "n"], [tx + o, tz + hs, "s"]); if (Math.abs(k) < 3) ring.push([tx - hs, tz + o, "w"], [tx + hs, tz + o, "e"]); }
  for (const [x, z, side] of ring) {
    const onRamp = side === "w" && Math.abs(z - rz) < rw / 2 + 0.3;
    const yb = side === "w" ? (onRamp ? rampY(x) : height(x, z)) : height(x, z);
    segs.push([x, yb - 0.1, z, x + (rnd(x * 3 + z, 9) - 0.5) * 0.06, topPole - (side === "n" || side === "e" ? 1.4 : 0), z, 0.075]);
  }
  for (const L of levels) {
    const y = tb + L, w = wAt(L), g = hs - w / 2;
    decks.push([tx, y, tz - (hs + w / 2) / 2, hs * 2 + 0.2, 0.1, g], [tx, y, tz + (hs + w / 2) / 2, hs * 2 + 0.2, 0.1, g], [tx - (hs + w / 2) / 2, y, tz, g, 0.1, w], [tx + (hs + w / 2) / 2, y, tz, g, 0.1, w]);
    for (const hh of [0.0, 1.0]) {
      const yy = y + 0.12 + hh * 1.0 + (hh ? 0 : 0.15);
      if (hh) { segs.push([tx - hs, yy, tz - hs, tx + hs, yy, tz - hs, 0.05], [tx - hs, yy, tz + hs, tx + hs, yy, tz + hs, 0.05], [tx - hs, yy, tz - hs, tx - hs, yy, tz + hs, 0.05], [tx + hs, yy, tz - hs, tx + hs, yy, tz + hs, 0.05]); }
    }
    segs.push([tx - hs, y - 0.35, tz - hs, tx + hs, y - 0.35, tz - hs, 0.06], [tx - hs, y - 0.35, tz + hs, tx + hs, y - 0.35, tz + hs, 0.06], [tx - hs, y - 0.35, tz - hs, tx - hs, y - 0.35, tz + hs, 0.06], [tx + hs, y - 0.35, tz - hs, tx + hs, y - 0.35, tz + hs, 0.06]);
  }
  for (let i = -3; i < 3; i++) {                                    // diagonal braces on the south and west faces
    const a = tx + i * hs / 3, b = tx + (i + 1) * hs / 3;
    segs.push([a, tb + levels[0] - 0.35, tz + hs, b, tb + levels[1] - 0.35, tz + hs, 0.05], [b, tb + levels[1] - 0.35, tz + hs, a, tb + levels[2] - 0.35, tz + hs, 0.05]);
  }
  for (let i = -3; i < 3; i++) { const a = tz + i * hs / 3, b = tz + (i + 1) * hs / 3; segs.push([tx - hs, tb + levels[0] - 0.35, a, tx - hs, tb + levels[1] - 0.35, b, 0.05], [tx - hs, tb + levels[1] - 0.35, b, tx - hs, tb + levels[2] - 0.35, a, 0.05]); }
  poleSet(c, segs);
  const dk = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: plank, roughness: 0.85 }), decks.length); dk.castShadow = dk.receiveShadow = true; dk.frustumCulled = false; c.add(dk);
  { const M = new THREE.Matrix4(), Q = new THREE.Quaternion(); decks.forEach(([x, y, z, w, h, d], i) => dk.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), Q, new THREE.Vector3(w, h, d)))); }

  // ---- ramp of packed earth with two timber rails and cross sleepers
  { const zt = rw / 2, zb = rw / 2 + 3.4, yb0 = y0 - 2.5, yb1 = tb - 2.5, x1 = faceX + 0.3;
    const sec = (x, yt, yb) => [[x, yt, rz - zt], [x, yt, rz + zt], [x, yb, rz + zb], [x, yb, rz - zb]];
    const A = sec(rx0, y0 - 0.02, yb0), B = sec(x1, topY, yb1), pos = [];
    const quad = (a, b, c2, d) => pos.push(...a, ...b, ...c2, ...a, ...c2, ...d);
    quad(A[0], A[1], B[1], B[0]); quad(A[1], A[2], B[2], B[1]); quad(A[3], A[0], B[0], B[3]); quad(B[0], B[1], B[2], B[3]);
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: "#e0a63e", roughness: 1, side: THREE.DoubleSide })); m.receiveShadow = true; m.castShadow = true; m.frustumCulled = false; rootG.add(m);
    const sl = [], rails = [];
    for (let x = rx0 + 0.6; x < faceX - 0.2; x += 2.3) sl.push([x, rampY(x) + 0.04, rz, 0.24, 0.07, rw * 0.7]);
    const sm = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: "#a47840", roughness: 0.95 }), sl.length); sm.receiveShadow = true; sm.frustumCulled = false; c.add(sm);
    { const M = new THREE.Matrix4(), Q = new THREE.Quaternion(); Q.setFromEuler(new THREE.Euler(0, 0, 0)); sl.forEach(([x, y, z, w, h, d], i) => { const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, slope)); sm.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), q, new THREE.Vector3(w, h, d))); }); }
    for (const sd of [-1, 1]) rails.push([rx0, y0 + 0.16, rz + sd * 1.0, faceX - 0.1, topY + 0.16, rz + sd * 1.0, 0.1]);
    poleSet(c, rails, "#8a6238", 6);
  }

  // ---- stone piles and dressed blocks about the foot of the ramp and the tower
  const piles = [];
  // the stone yard over the old pool basin hides the dip left in the ground
  mesh(new THREE.CircleGeometry(3.95, 28).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#e0a238", roughness: 1 }), -4.8, FLOOR + 0.03, -3, c.root);
  for (let a = 0; a < 4; a++) for (let d = 0; d < 6; d++) {
    const x = -7.3 + a * 1.7 + (rnd(a * 9 + d, 21) - 0.5) * 0.12, z = -5.6 + d * 1.1;
    if (Math.hypot(x + 4.8, z + 3) > 4.1) continue;
    for (let b = 0; b < 2; b++) { if (b && rnd(a * 5 + d, 22) < 0.7) continue; piles.push([x, FLOOR + 0.35 + b * 0.68, z, 1.55, 0.64, 0.98]); }
  }
  for (const [px, pz, nx, ny, nz] of [[-14.5, -15.6, 3, 2, 3], [-5.0, -15.2, 3, 2, 2], [4.4, -17.0, 2, 2, 2], [7.0, -0.2, 2, 1, 2]]) {
    for (let a = 0; a < nx; a++) for (let b = 0; b < ny; b++) for (let d = 0; d < nz; d++) {
      const x = px + a * 1.7 + (rnd(a * 9 + d, 21) - 0.5) * 0.15, z = pz + d * 1.15, y = height(x, z);
      if (b > 0 && rnd(a * 5 + b * 3 + d, 22) < 0.3) continue;
      piles.push([x, y + 0.35 + b * 0.7, z, 1.55, 0.66, 1.05]);
    }
  }
  const pm = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.92 }), piles.length); pm.castShadow = pm.receiveShadow = true; pm.frustumCulled = false; c.add(pm);
  { const M = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color(); piles.forEach(([x, y, z, w, h, d], i) => { pm.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), q, new THREE.Vector3(w, h, d))); pm.setColorAt(i, col.set(stone[Math.floor(rnd(i, 8) * 4)])); }); }

  // ---- the great block on its sledge and rollers, two elephants, ropes
  const BL = { w: 2.7, h: 1.3, d: 1.7 };
  const blockG = new THREE.Group(); c.add(blockG);
  mesh(new THREE.BoxGeometry(BL.w, BL.h, BL.d), new THREE.MeshStandardMaterial({ color: "#bf7f50", roughness: 0.9 }), 0, 0.2 + BL.h / 2, 0, blockG);
  mesh(new THREE.BoxGeometry(BL.w + 0.2, 0.05, BL.d - 0.4), new THREE.MeshStandardMaterial({ color: "#d49a68", roughness: 0.8 }), 0, 0.2 + BL.h + 0.02, 0, blockG);   // dressed top
  for (const z of [-0.62, 0.62]) mesh(new THREE.BoxGeometry(BL.w + 0.9, 0.16, 0.22), new THREE.MeshStandardMaterial({ color: "#6d4a2a", roughness: 0.9 }), 0, 0.1, z, blockG);   // sledge runners
  for (const x of [-1.05, 1.05]) mesh(new THREE.BoxGeometry(0.2, 0.2, BL.d + 0.2), new THREE.MeshStandardMaterial({ color: "#6d4a2a", roughness: 0.9 }), x, 0.26, 0, blockG);
  const logs = [-1, 0, 1].map((k) => { const l = mesh(new THREE.CylinderGeometry(0.13, 0.13, rw * 0.5, 8), new THREE.MeshStandardMaterial({ color: "#7a5632", roughness: 0.9 }), 0, 0, 0, c.root, { rx: Math.PI / 2 }); l.castShadow = true; l.userData.k = k; return l; });
  const elephs = [-1, 1].map((sd) => {
    const E = elephant(c, { name: "elephantP", h: 3.2 }); E.model.traverse((o) => { if (/howdah|saddle/i.test(o.name)) o.visible = false; }); E.sd = sd; return E;
  });
  const ropes = [-1, 1].map(() => rope(c, 12));
  const ropes2 = [-1, 1].map(() => rope(c, 12, 0.035));
  const xb = (u) => lerp(-2.6, 3.4, smooth(0.0, 1.0, u) * 0.4 + u * 0.6);
  const hullAt = (u) => { const x = xb(u); return { x, y: rampY(x), z: rz }; };

  // ---- crowds
  const T = (n, o) => c.crowd("town", n, { height: 1.7, ...o });
  const faceR = 1;                                   // everyone works toward the tower: screen right from the camera's side
  const mk = (arr, mode = "stand", f = faceR) => arr.map(([x, y, z]) => ({ x, y, z, mode, flip: f }));
  // haulers pushing at the sledge, both flanks (positions follow the block)
  const nPush = 6, pushers = T(Array.from({ length: nPush * 2 }, (_, i) => ({ x: 0, y: 0, z: 0, mode: "walk", flip: 1 })));
  // masons on the decks and the crown of the tower
  const mas = [];
  for (const L of levels) {
    const y = tb + L + 0.06;
    for (let i = 0; i < 4; i++) { mas.push([tx - hs + 1.0 + i * (2 * hs - 2) / 3 + (rnd(i + L, 2) - 0.5) * 0.5, y, tz + hs - 0.6 - rnd(i, L) * 0.3]); }
    for (let i = 0; i < 3; i++) { mas.push([tx - hs + 0.6 + (rnd(i, L + 1) - 0.5) * 0.3, y, tz - hs + 1.4 + i * (2 * hs - 2.8) / 2]); }
  }
  const masons = T(mas.map(([x, y, z], i) => ({ x, y, z, mode: rnd(i, 31) < 0.28 ? "cheer" : "stand", flip: rnd(i, 32) < 0.5 ? 1 : -1 })));
  const topY2 = tb + 0.7 + (nC - 1) * pitch + 0.8;
  const crown = T(Array.from({ length: 9 }, (_, i) => ({ x: tx - 2 + (i % 3) * 2, y: topY2, z: tz - 2 + Math.floor(i / 3) * 2, mode: i % 4 === 0 ? "cheer" : "stand", flip: i % 2 ? 1 : -1 })));
  // masons waving the block in at the head of the ramp, watchers along both flanks
  const wave = T(Array.from({ length: 12 }, (_, i) => ({ x: faceX - 1.2 - (i % 4) * 0.9, y: topY, z: rz + (i < 6 ? -1 : 1) * (rw / 2 - 1.0 - (i % 3) * 0.3) + (rnd(i, 4) - 0.5) * 0.3, mode: i % 3 === 0 ? "stand" : "cheer", flip: 1 })));
  const flank = [];
  for (let i = 0; i < 14; i++) { const x = rx0 + 3 + i * 1.3, sd = -1, z = rz + sd * (rw / 2 - 0.2 + rnd(i, 6) * 0.15); flank.push({ x, y: rampY(x), z, mode: rnd(i, 7) < 0.4 ? "cheer" : "stand", flip: 1 }); }
  const watchers = T(flank);
  // carriers walking up both sides with loads, long enough paths that nothing wraps in 5 s
  const nCar = 20, carriers = T(Array.from({ length: nCar }, () => ({ x: 0, y: 0, z: 0, mode: "walk", flip: 1 })));
  const cStart = Array.from({ length: nCar }, (_, i) => rx0 - 4 + (i >> 1) * 0.7 + (rnd(i, 41) - 0.5) * 0.4);
  // chiselling cluster and distant crowd
  const chisel = T(mk([[9.5, 0, 1.0], [11.0, 0, 0.2], [10.2, 0, 2.0], [12.0, 0, 1.6], [4.4, 0, -3.8], [5.6, 0, -4.6], [3.2, 0, -4.9], [3.0, 0, -13.2], [4.6, 0, -14.0], [2.2, 0, -14.6], [-10.4, 0, -13.4], [-9.4, 0, -14.3]].map(([x, y, z]) => [x, height(x, z), z]), "stand"));
  const far = crowdBlock(c, "town", { x: 6, z: -22, cols: 16, rows: 4, dx: 1.2, dz: 1.5, jitter: 0.8, height });
  const crowds = { pushers, masons, crown, wave, watchers, carriers, chisel, far };
  const f1 = (m, i) => ({ flip: m.flip });

  // ---- dust behind the elephants and the sledge, sea spray across everything
  const kick = sandKick(c, { n: 60, size: 1.3, life: 1.5, spread: 1.1, opacity: 0.4, color: "#ecc980" });
  const dust = particles(c.root, 90, { box: [44, 7, 30], at: [14, FLOOR + 3.4, -6], speed: [-1.2, 0.1, 0.5], size: 1.3, shape: "dust", opacity: 0.14, color: "#e8c878", swirl: 0.9 });
  const spray = particles(c.root, 120, { box: [60, 3.5, 40], at: [20, FLOOR + 1.6, -6], speed: [-5.5, 0.3, 1.8], size: 0.07, shape: "dust", opacity: 0.3, color: "#ffffff", swirl: 0.5 });

  const V3 = new THREE.Vector3();
  return {
    tb, rampY, faceX, topY, slope, hullAt, hs, levels, BL, tower: { x: tx, z: tz },
    update(u, t, lt, dur = 4.7) {
      const b = hullAt(u), pitchA = slope, tens = smooth(0.0, 0.18, u);
      blockG.position.set(b.x, b.y + 0.08, b.z); blockG.rotation.set(0, 0, pitchA); blockG.rotation.x = Math.sin(t * 5.1) * 0.012 * tens;
      logs.forEach((l) => { const lx = b.x + l.userData.k * 0.85 - ((b.x * 2.2) % 0.85) * 0 ; l.position.set(lx, rampY(lx) + 0.12, rz); l.rotation.set(Math.PI / 2, 0, 0); l.rotation.y = (b.x - 10) * 3; });
      elephs.forEach((E, i) => {
        const sd = E.sd, ex = b.x + BL.w / 2 + 4.9 + (i ? 0.35 : 0), ez = rz + sd * 1.15, ey = rampY(ex);
        E.place(ex, ey, ez, 1, 0, lt * 1.05 + i * 0.37, true); E.group.rotation.z = pitchA;
        const hx = ex - 1.25, hy = rampY(hx) + 1.55 * Math.cos(pitchA);
        const front = [b.x + BL.w / 2 + 0.28, b.y + 0.55 + (b.y - rampY(b.x)), rz + sd * 0.55];
        ropes[i].set(front, [hx, hy, ez - sd * 0.05], 0.05 * (1 - tens) + 0.015, 0.03 * tens, t);
        ropes2[i].set([front[0] - 0.1, front[1] - 0.18, front[2]], [hx - 0.2, hy - 0.4, ez], 0.06 * (1 - tens) + 0.015, 0.02 * tens, t);
      });
      // pushers
      pushers.update(lt, (m, i) => { const k = i % nPush, sd = i < nPush ? -1 : 1, x = b.x - BL.w / 2 - 0.3 - (sd < 0 ? k * 0.55 : k * 1.3), z = rz + sd * (BL.d / 2 + 0.7 + (k % 2) * 0.45) + (sd > 0 ? 0.35 : 0), px = x; return { x: px, y: rampY(px), z, mode: i < nPush || k < 2 ? "walk" : "walk", flip: 1 }; });
      carriers.update(lt, (m, i) => {
        const x = cStart[i] + lt * 1.05 + (i % 3) * 0.1, z = rz - (2.6 + (i % 3) * 0.35);
        return { x, y: rampY(x), z, mode: "walk", flip: 1 };
      });
      for (const k of ["masons", "crown", "wave", "watchers", "chisel", "far"]) crowds[k].update(lt, f1);
      kick.update(lt, (te) => { const bb = hullAt(clamp(te / dur)); return [bb.x - BL.w / 2 - 0.4, bb.y, rz + (rnd(Math.round(te * 60), 3) - 0.5) * 2.2]; }, 0, dur);
    },
  };
}
