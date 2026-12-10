// Act 3: where did it come from, and this is not the first time (S300-S309, S400-S408).
// Hands and objects in the inquiry room, symbolic forest pictures, the bench outside the ward door,
// the 231 lamps and the map. Anything the sets do not have is built here.
// Hand and arm colours are read from LOOKS so they follow the cast's drawing style.
import * as THREE from "three";
import { cam, talk, lookTo, k, V, sitAt, splitShots } from "./lib.js";
import { FACE, tableTop, diyas, lie, F, mix, clamp, lerp, smooth, rnd, mesh, box, cyl, flat, glow } from "./village_common.js";
import { LOOKS } from "../cast/looks.js";
import { terrain, glowTexture } from "../world/kit.js";
import { mist } from "../world/alive.js";
import { scatterTrees, shrubs } from "../sets/common.js";
import { goodsTruck, driveAlong, driveDust } from "../sets/truck.js";
import { curveOn, route, label, surface, PLACE } from "../sets/map.js";

const WORRY = { ...F.worried, sweat: false };

// ================================================================== small helpers
const group = (parent, x = 0, y = 0, z = 0, ry = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g); return g; };
const canvasTex = (w, h, draw) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h; draw(cv.getContext("2d"), w, h);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
};
const L3 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
// piecewise eased path over time: [[t, [x, y, z]], ...]
function way(t, pts) {
  if (t <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (t <= pts[i][0]) return L3(pts[i - 1][1], pts[i][1], smooth(pts[i - 1][0], pts[i][0], t));
  return pts[pts.length - 1][1];
}
const FONT = '"Noto Sans Oriya", "Oriya Sangam MN", "Noto Sans", sans-serif';
const INKED = new THREE.MeshBasicMaterial({ color: "#2a1a14", side: THREE.BackSide });
const additive = (color, opacity, map = null) => new THREE.MeshBasicMaterial({ color, map, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });

const PAPER = new THREE.MeshBasicMaterial({ color: "#ece7dc", toneMapped: false });   // ink-cast skin
// A close-up inked cartoon hand at life size (palm 9 cm wide, middle finger 8 cm), drawn like the cast: paper-white skin, thick ink outline,
// a slim forearm, a white cuff and a loose sleeve that runs on out of frame (no floating forearm).
// Wrist at the origin, fingers toward -z, palm down, forearm toward +z. userData.curl(k) closes the fingers, userData.thumb(k) presses the thumb.
const inkOf = (geo, mat, parent, grow = 0.0042) => {
  const m = new THREE.Mesh(geo, mat); m.castShadow = false; parent.add(m);
  geo.computeBoundingBox(); const sz = new THREE.Vector3(); geo.boundingBox.getSize(sz);
  const o = new THREE.Mesh(geo, INKED); o.scale.set(1 + (2 * grow) / Math.max(sz.x, 1e-3), 1 + (2 * grow) / Math.max(sz.y, 1e-3), 1 + (2 * grow) / Math.max(sz.z, 1e-3)); m.add(o);
  return m;
};
function arm(parent, { sleeve = "#46567a", mirror = false, s = 1, bangle = null, len = 1.5 } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const cloth = flat(sleeve, 0.85), cuff = flat("#f1ede2", 0.8);
  const palm = inkOf(new THREE.SphereGeometry(1, 22, 16).scale(0.043, 0.017, 0.05), PAPER, g); palm.position.set(0, 0, -0.05);
  const fingers = [[-0.0325, 0.073], [-0.0108, 0.082], [0.0108, 0.077], [0.0325, 0.062]].map(([x, L]) => {
    const root = new THREE.Group(); root.position.set(x, 0, -0.088); g.add(root);
    const a = L * 0.56, b = L * 0.44, r = 0.0104;
    const f1 = inkOf(new THREE.CapsuleGeometry(r, a - 2 * r, 4, 10).rotateX(Math.PI / 2), PAPER, root, 0.0036); f1.position.z = -a / 2;
    const knuckle = new THREE.Group(); knuckle.position.z = -a; root.add(knuckle);
    const f2 = inkOf(new THREE.CapsuleGeometry(r * 0.92, b - 2 * r * 0.92, 4, 10).rotateX(Math.PI / 2), PAPER, knuckle, 0.0036); f2.position.z = -b / 2;
    return { root, knuckle };
  });
  const th = new THREE.Group(); th.position.set(-0.04, -0.004, -0.032); th.rotation.y = 0.8; g.add(th);
  const t1 = inkOf(new THREE.CapsuleGeometry(0.0125, 0.03, 4, 10).rotateX(Math.PI / 2), PAPER, th, 0.0036); t1.position.z = -0.03;
  const tk = new THREE.Group(); tk.position.z = -0.058; th.add(tk);
  const t2 = inkOf(new THREE.CapsuleGeometry(0.0115, 0.02, 4, 10).rotateX(Math.PI / 2), PAPER, tk, 0.0036); t2.position.z = -0.02;
  // forearm, bangle, cuff, sleeve
  const fore = inkOf(new THREE.CylinderGeometry(0.03, 0.026, 0.16, 18).rotateX(Math.PI / 2), PAPER, g); fore.position.z = 0.08;
  if (bangle) for (const z of [0.04, 0.062]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.031, 0.006, 8, 24), flat(bangle, 0.3)); b.position.z = z; g.add(b); }
  const cf = inkOf(new THREE.CylinderGeometry(0.052, 0.05, 0.035, 20).rotateX(Math.PI / 2), cuff, g); cf.position.z = 0.172;
  const sl = inkOf(new THREE.CylinderGeometry(0.058, 0.05, len, 20).rotateX(Math.PI / 2), cloth, g, 0.0055); sl.position.z = 0.19 + len / 2;
  g.scale.set((mirror ? -1 : 1) * s, s, s);
  g.userData.curl = (k) => fingers.forEach((f, i) => { f.root.rotation.x = -k * (0.82 + i * 0.05); f.knuckle.rotation.x = -k * (0.95 + i * 0.05); });
  g.userData.thumb = (k) => { th.rotation.x = -0.6 * k; tk.rotation.x = -0.5 * k; };
  g.userData.curl(0.15);
  return g;
}
const put = (obj, p, ry = null, rx = null) => { obj.position.set(p[0], p[1], p[2]); if (ry !== null) obj.rotation.y = ry; if (rx !== null) obj.rotation.x = rx; };

// One staged action seen from several cameras on NON-adjacent shots of a scene (cutaways sit in between): list = [[shot number, cam], ...].
// The action runs on scene time, so it goes on while the cutaway is on screen. from/span shift and bound it (default: the whole scene).
// run(u, L, t) receives L = seconds since `from`; c.dur is the span.
function cuts(item, def, list, { from = 0, span = null } = {}) {
  const out = {};
  for (const [n, cm] of list) {
    out[`${item}_${n}`] = {
      ...def,
      build(c) {
        const W = c.item.t1 - c.item.t0, f0 = typeof from === "function" ? from(W) : from, T = typeof span === "function" ? span(W) : span ?? W - f0, sc = Object.create(c);
        sc.dur = T; sc.at = (f) => f * T;
        const b = def.build(sc);
        return { ...b, cam: typeof cm === "function" ? cm(sc) : cm, run(u, lt, t) { const L = t - c.item.t0 - f0; return b.run?.(L / T, L, t); } };
      },
    };
  }
  return out;
}

// paper with grey rules: nothing on it can be read
const ruled = (seed, { bar = null, edge = true } = {}) => canvasTex(256, 340, (q, w, h) => {
  q.fillStyle = "#fbf7ec"; q.fillRect(0, 0, w, h);
  if (bar) { q.fillStyle = bar; q.fillRect(22, 12, w - 44, 24); }
  q.fillStyle = "#8d877a"; for (let i = 0; i < 12; i++) q.fillRect(26, 62 + i * 21, 120 + rnd(i, seed) * 84, 6);
  if (edge) { q.strokeStyle = "#33261c"; q.lineWidth = 9; q.strokeRect(4, 4, w - 8, h - 8); }
});
// a flat sheet lying face up, top of the page toward -z
function sheet(parent, w, d, tex, x = 0, y = 0, z = 0, ry = 0) {
  const g = group(parent, x, y, z, ry);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.92, side: THREE.DoubleSide }));
  m.receiveShadow = true; m.castShadow = true; g.add(m);
  return g;
}
// a tied bundle of files; base at (x, y, z), userData.top = its height
function bundle(parent, x, y, z, seed, { w = 0.46, d = 0.34, n = null, cols = ["#d9c89a", "#e9ddb8", "#cfd8c0", "#e4cfa8"], tape = "#b3262e", dust = 0 } = {}) {
  const g = group(parent, x, y, z, (rnd(seed, 2) - 0.5) * 0.18);
  const count = n ?? 3 + Math.floor(rnd(seed, 1) * 3);
  for (let i = 0; i < count; i++) {
    box(w - rnd(seed, i + 3) * 0.04, 0.036, d, flat(cols[(seed + i) % cols.length], 0.95), (rnd(seed, i + 9) - 0.5) * 0.03, 0.02 + i * 0.043, 0, g);
    if (i < count - 1) box(w * 0.99 - rnd(seed, i + 3) * 0.04, 0.007, d * 0.99, flat("#4a3a28", 0.9), (rnd(seed, i + 9) - 0.5) * 0.03, 0.0415 + i * 0.043, 0, g);
  }
  const top = count * 0.043;
  if (dust) box(w * 0.94, 0.004, d * 0.94, flat("#a9a59b", 1), 0, top + 0.001, 0, g);
  box(0.035, 0.008, d + 0.012, flat(tape, 0.8), 0, top + 0.006, 0, g); box(0.035, top, 0.008, flat(tape, 0.8), 0, top / 2, d / 2 + 0.004, g);
  g.userData.top = top;
  return g;
}
// small specks drifting in a box of air; update(t)
function specks(c, n, { at, size, boxSize, color = "#ffe9c0", opacity = 0.8, seed = 1, drift = 1 }) {
  const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), additive(color, opacity, glowTexture()), n);
  im.frustumCulled = false; c.root.add(im);
  const M = new THREE.Matrix4(), p = new THREE.Vector3(), s = new THREE.Vector3(), fr = (v) => v - Math.floor(v);
  return (t) => {
    for (let i = 0; i < n; i++) {
      p.set(at[0] + (fr(rnd(i, seed) + drift * t * 0.035 * (0.5 + rnd(i, seed + 3))) - 0.5) * boxSize[0],
        at[1] + (fr(rnd(i, seed + 1) - drift * t * 0.045 * (0.4 + rnd(i, seed + 4))) - 0.5) * boxSize[1],
        at[2] + (rnd(i, seed + 2) - 0.5) * boxSize[2] + 0.03 * Math.sin(t * 0.7 + i));
      im.setMatrixAt(i, M.compose(p, c.camera.quaternion, s.setScalar(size * (0.5 + rnd(i, seed + 5)))));
    }
    im.instanceMatrix.needsUpdate = true;
  };
}
// a puff of grey dust thrown up at time t0 from a point; update(lt)
function puff(c, n, { at, t0, spread = 0.26, rise = 0.14, size = 0.03, seed = 5 }) {
  const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: glowTexture(), color: "#c9c2b4", transparent: true, opacity: 0.55, depthWrite: false }), n);
  im.frustumCulled = false; c.root.add(im);
  const M = new THREE.Matrix4(), p = new THREE.Vector3(), s = new THREE.Vector3();
  return (lt) => {
    const a = lt - t0;
    for (let i = 0; i < n; i++) {
      const ang = rnd(i, seed) * Math.PI * 2, r = spread * (0.4 + rnd(i, seed + 1)) * (1 - Math.exp(-Math.max(0, a) * 2.4));
      const up = rise * (0.3 + rnd(i, seed + 2)) * Math.max(0, Math.sin(Math.min(Math.PI, Math.max(0, a) * 1.5)));
      p.set(at[0] + Math.cos(ang) * r, at[1] + up + 0.008, at[2] + Math.sin(ang) * r * 0.7);
      const k2 = a <= 0 ? 0 : clamp(a * 6) * (1 - 0.55 * smooth(1.2, 2.6, a));
      im.setMatrixAt(i, M.compose(p, c.camera.quaternion, s.setScalar(size * (0.6 + rnd(i, seed + 3)) * k2)));
    }
    im.instanceMatrix.needsUpdate = true;
  };
}
// slow ceiling-fan shadow turning over a surface
function fanShadow(parent, x, y, z, R = 0.8) {
  const tex = canvasTex(256, 256, (q) => {
    q.translate(128, 128); q.filter = "blur(7px)"; q.fillStyle = "#1a0f08";
    for (let i = 0; i < 3; i++) { q.rotate((Math.PI * 2) / 3); q.beginPath(); q.roundRect(14, -17, 100, 34, 17); q.fill(); }
    q.beginPath(); q.arc(0, 0, 24, 0, 7); q.fill();
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(R * 2, R * 2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0.5, depthWrite: false }));
  m.position.set(x, y, z); parent.add(m);
  return (t) => { m.rotation.y = -t * 1.7; };
}
// wall calendar; pages[0] is in front. userData: flip(i, k) turns page i up (k 0 flat .. 1 gone)
function calendar(parent, x, y, z, { w = 0.8, h = 0.95, pages, step = 0 }) {
  const g = group(parent, x, y, z);
  box(w + 0.1, h + 0.1, 0.03, flat("#7a4a28", 0.7), 0, 0, -0.025, g);
  const leaf = (band) => canvasTex(512, 600, (q, W, H) => {
    q.fillStyle = "#fbf8ee"; q.fillRect(0, 0, W, H); q.fillStyle = "#c4312a"; q.fillRect(0, 0, W, H * 0.24);
    q.fillStyle = "#fff4e0"; q.textAlign = "center"; q.textBaseline = "middle"; q.font = `800 ${H * 0.12}px ${FONT}`; q.fillText(band, W / 2, H * 0.13);
    for (let r = 0; r < 5; r++) for (let n = 0; n < 7; n++) { q.fillStyle = n === 0 ? "#d9706a" : "#5a5248"; q.fillRect(36 + n * 66, H * 0.32 + r * 74, 38, 38); }
    q.strokeStyle = "#33261c"; q.lineWidth = 8; q.strokeRect(4, 4, W - 8, H - 8);
  });
  const leaves = pages.map((band, i) => {
    const pivot = group(g, 0, h / 2 - i * step, 0.01 + (pages.length - i) * 0.003);
    const geo = new THREE.PlaneGeometry(w, h).translate(0, -h / 2, 0);
    const front = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: leaf(band), roughness: 0.92, emissive: "#1c1a16" }));
    const back = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: "#e9e2d0", roughness: 0.95, side: THREE.BackSide }));
    pivot.add(front, back); front.castShadow = true;
    return pivot;
  });
  for (const dx of [-0.28, 0.28]) mesh(new THREE.TorusGeometry(0.035, 0.008, 8, 18), flat("#c9ced4", 0.3, { metalness: 0.6 }), dx * w, h / 2, 0.035, g, { ry: Math.PI / 2 });
  g.userData.flip = (i, q) => { leaves[i].rotation.x = -q * Math.PI * 0.92; leaves[i].visible = q < 0.985; };
  return g;
}
const MONTHS = ["ଡିସେମ୍ବର", "ଜାନୁଆରୀ", "ଫେବୃଆରୀ", "ମାର୍ଚ୍ଚ"];
// table close-ups: white paper and hands blow out under the full room light
const CLOSE = { sunI: 1.15, hemiI: 0.72, env: 0.16, exposure: 0.86 };

// ================================================================== the bench outside the ward door (same build as the morning shot S507)
const NIGHT_WARD = { sunI: 0.6, hemiI: 0.82, hemiS: "#b9c6ee", hemiG: "#4a3a3a", fill: "#cdd6ff", env: 0.2 };
const SEAT = 0.42, SITZ = 0.71;
function wardDoor(c) {
  const g = group(c.root), wall = flat("#cfe3d6", 0.94), dado = flat("#5f9a8c", 0.7), frame = flat("#8a5a34", 0.7), wood = flat("#a86a3a", 0.75);
  const L = -1.55, R = 0.05, H = 2.35;
  box(L + 8, 5, 0.2, wall, (L - 8) / 2, 2.5, -0.1, g); box(8 - R, 5, 0.2, wall, (R + 8) / 2, 2.5, -0.1, g); box(R - L, 5 - H, 0.2, wall, (L + R) / 2, (5 + H) / 2, -0.1, g);
  box(L + 8, 1.0, 0.02, dado, (L - 8) / 2, 0.5, 0.01, g); box(8 - R, 1.0, 0.02, dado, (R + 8) / 2, 0.5, 0.01, g);
  for (const x of [L, R]) box(0.1, H + 0.05, 0.28, frame, x, H / 2, -0.1, g);
  box(R - L + 0.1, 0.1, 0.28, frame, (L + R) / 2, H + 0.03, -0.1, g);
  const leaf = group(g, L, 0, 0.02); leaf.rotation.y = -1.95;
  box(R - L - 0.08, H - 0.05, 0.07, wood, (R - L) / 2, H / 2, 0, leaf);
  for (const y of [0.65, 1.7]) box(R - L - 0.45, 0.65, 0.09, frame, (R - L) / 2, y, 0, leaf);
  const wd = flat("#8a5528", 0.8);
  box(2.34, 0.07, 0.46, wd, 1.03, SEAT - 0.035, 0.45, g); box(2.34, 0.3, 0.06, wd, 1.03, 0.82, 0.16, g);
  for (const x of [-0.05, 2.1]) { box(0.08, SEAT - 0.07, 0.38, wd, x, (SEAT - 0.07) / 2, 0.45, g); box(0.06, 0.55, 0.05, wd, x, 0.68, 0.17, g); }
  // one tube light over the bench, a cooler one inside the ward
  box(0.9, 0.06, 0.07, new THREE.MeshStandardMaterial({ color: "#222", emissive: "#eef6ff", emissiveIntensity: 2.4 }), 1.2, 2.62, 0.05, g, { cast: false });
  const out = new THREE.PointLight("#ffe0b4", 3.6, 6, 1.6); out.position.set(1.5, 2.3, 1.4); g.add(out);
  const inside = new THREE.PointLight("#d4e8ff", 9, 6, 1.5); inside.position.set(-0.7, 2.3, -0.8); g.add(inside);
}
// the father asleep in the bed, as in the other ward shots
function blanket(c, x0, x1, top, z) {
  const m = flat("#7cbca6", 0.95), w = x1 - x0, xm = (x0 + x1) / 2;
  box(w, top - 0.62, 0.62, m, xm, (top + 0.62) / 2, z - 0.31, c.root);
  cyl((top - 0.62) / 2, (top - 0.62) / 2, w, m, xm, (top + 0.62) / 2, z - 0.02, c.root, { rz: Math.PI / 2 });
  box(0.16, 0.05, 0.66, flat("#f4f2ea", 0.95), x0 + 0.08, top + 0.01, z - 0.31, c.root);
}
function patient(c, x1 = 1.08, top = 0.99) {
  const bapa = c.actor("hm_bapa", { res: 1.0, shadow: false });
  blanket(c, -0.18, x1, top, -1.03);
  return (t) => { lie(bapa, 0, 0.84, -1.16); bapa.set({ pose: { armN: [-40, -232, "rest", 1] }, face: FACE.asleep, flip: 1, t }); return bapa; };
}
// the mother and the daughter asleep against her side
function motherAndChild(c) {
  const ma = c.actor("hm_ma", { res: 1.2 }), jhia = c.actor("hm_jhia", { res: 1.0 });
  return {
    ma,
    sleep(t) {
      sitAt(jhia, 0.52, SEAT, SITZ + 0.04);
      jhia.set({ pose: { legs: "sit", lean: -0.4, tilt: -0.3, armN: [112, -168, "rest", 1], armF: [100, -160, "rest", 1] }, face: FACE.asleep, flip: -1, t });
    },
  };
}
const CUP = { legs: "sit", armN: [150, -88, "hold", 1, "cup", 0], armF: [66, -100, "hold", 1], farFront: true };

// ================================================================== forest pictures: no people, no apparatus
function tyreMarks(parent, pts, { y = 0.022, gauge = 1.15, w = 0.32 } = {}) {
  const curve = new THREE.CatmullRomCurve3(pts.map(([x, z]) => V(x, 0, z)), false, "centripetal");
  const len = curve.getLength(), N = 160;
  const tex = canvasTex(64, 64, (q) => {
    q.fillStyle = "rgba(46,26,12,0.55)"; q.fillRect(5, 0, 54, 64); q.strokeStyle = "rgba(20,10,4,0.95)"; q.lineWidth = 10;
    for (const yy of [6, 38]) { q.beginPath(); q.moveTo(7, yy + 15); q.lineTo(32, yy); q.lineTo(57, yy + 15); q.stroke(); }
  });
  tex.wrapT = THREE.RepeatWrapping;
  const mat = new THREE.MeshStandardMaterial({ map: tex, transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -4, side: THREE.DoubleSide });
  for (const side of [-1, 1]) {
    const pos = [], uv = [], nor = [], idx = [];
    for (let i = 0; i <= N; i++) {
      const u = i / N, p = curve.getPointAt(u), d = curve.getTangentAt(u), nx = -d.z, nz = d.x;
      [-w / 2, w / 2].forEach((o, j) => { pos.push(p.x + nx * (side * gauge / 2 + o), y, p.z + nz * (side * gauge / 2 + o)); uv.push(j, (u * len) / 0.42); nor.push(0, 1, 0); });
      if (i < N) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    }
    const geo = new THREE.BufferGeometry(); geo.setIndex(idx);
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; parent.add(m);
  }
}
function trunk(parent, x, y, z, h = 6, r = 0.17, seed = 1) {
  const g = group(parent, x, y, z, rnd(seed, 1) * 6);
  const bark = flat("#7a5a3e", 0.95);
  cyl(r * 0.7, r * 1.15, h, bark, 0, h / 2, 0, g, { rz: (rnd(seed, 2) - 0.5) * 0.08 });
  cyl(r * 0.25, r * 0.42, h * 0.34, bark, r * 2.2, h * 0.62, 0, g, { rz: -0.75 });
  const leaf = flat("#2f5a34", 0.95);
  for (let i = 0; i < 5; i++) mesh(new THREE.IcosahedronGeometry(0.6 + rnd(seed, i + 3) * 0.5, 1), leaf, (rnd(seed, i + 9) - 0.5) * 1.6, h + (rnd(seed, i + 15) - 0.3) * 1.1, (rnd(seed, i + 21) - 0.5) * 1.6, g);
  return g;
}
// soft low mist puffs placed by hand; move(i, lt) -> [x, y, z, width, height, alpha]
function banks(c, n, move, color = "#b9c8e8") {
  const tex = canvasTex(128, 128, (q) => {
    for (let i = 0; i < 26; i++) { const x = 30 + rnd(i, 3) * 68, y = 44 + rnd(i, 5) * 40, r = 16 + rnd(i, 7) * 20, gr = q.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(255,255,255,0.22)"); gr.addColorStop(1, "rgba(255,255,255,0)"); q.fillStyle = gr; q.fillRect(0, 0, 128, 128); }
  });
  const geo = new THREE.PlaneGeometry(1, 1);
  const list = Array.from({ length: n }, () => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, color, transparent: true, depthWrite: false })); m.renderOrder = 5; c.root.add(m); return m; });
  return (lt) => list.forEach((m, i) => {
    const [x, y, z, w, h, a] = move(i, lt);
    m.position.set(x, y, z); m.scale.set(w, h, 1); m.material.opacity = a; m.quaternion.copy(c.camera.quaternion);
  });
}
// a hanging spray of leaves that sways in the night wind
function bough(parent, x, y, z, seed, s = 1) {
  const g = group(parent, x, y, z);
  const geo = new THREE.CircleGeometry(0.13 * s, 6).scale(0.55, 1, 1);
  const im = new THREE.InstancedMesh(geo, flat("#27482c", 0.9, { side: THREE.DoubleSide }), 90);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  for (let i = 0; i < 90; i++) {
    const u = rnd(i, seed), drop = rnd(i, seed + 1);
    p.set((u - 0.5) * 1.5 * s, -drop * drop * 0.75 * s - Math.abs(u - 0.5) * 0.3, (rnd(i, seed + 2) - 0.5) * 0.4 * s);
    q.setFromEuler(e.set(rnd(i, seed + 3) - 0.5, rnd(i, seed + 4) - 0.5, (rnd(i, seed + 5) - 0.5) * 2.4));
    im.setMatrixAt(i, M.compose(p, q, one));
  }
  g.add(im); cyl(0.02, 0.035, 1.7 * s, flat("#4a3424", 0.9), 0, 0.04, 0, g, { rz: Math.PI / 2 });
  return g;
}
// ================================================================== inquiry-room pieces
const SHELF = { x: 6.1, z: -3.26, top: 1.78, gap: 0.2 };
// dusty record shelf under the window light. full: the bundle added in S400 is already in its gap
function recordShelf(c, { full = false } = {}) {
  const g = group(c.root, SHELF.x, 0, SHELF.z), wood = flat("#6a3c20", 0.7);
  const dusty = { cols: ["#b9ad8e", "#a89e86", "#c2b8a0", "#9f9784"], tape: "#8e3a36", dust: 1 };
  box(2.45, 2.5, 0.04, flat("#b8ab8a", 0.95), 0, 1.25, -0.26, g);
  for (const y of [0.55, 1.15, 1.75]) box(2.34, 0.06, 0.48, wood, 0, y, 0, g);
  for (const dx of [-1.19, 1.19]) box(0.08, 1.95, 0.5, wood, dx, 0.98, 0, g);
  let seed = 41;
  for (const y of [0.58, 1.18]) for (let i = 0; i < 4; i++) bundle(g, -0.84 + i * 0.56, y, 0, seed++, dusty);
  for (const [dx, n] of [[-0.84, 4], [-0.32, 3], [0.74, 5]]) bundle(g, dx, SHELF.top, 0, seed++, { ...dusty, n });
  if (full) bundle(g, SHELF.gap, SHELF.top, 0, 91, { ...dusty, n: 3 });
  // window light slanting across the shelf
  const beam = canvasTex(64, 64, (q) => { const gr = q.createLinearGradient(0, 0, 64, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.5, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)"); q.fillStyle = gr; q.fillRect(0, 0, 64, 64); });
  mesh(new THREE.PlaneGeometry(0.75, 2.9), additive("#ffd99a", 0.12, beam), SHELF.x - 0.2, 1.85, SHELF.z + 0.36, c.root, { rz: 0.86, cast: false, receive: false });
  const sun = new THREE.PointLight("#ffd9a0", 3.5, 4, 1.5); sun.position.set(SHELF.x - 1.2, 2.7, SHELF.z + 0.9); c.root.add(sun);
}
// the hearing-room clerk: only ever seen from behind
const clerkLook = () => ({ ...LOOKS.hm_vm1, shawl: null, lower: "pants", feet: "shoe", footC: "#201a18", height: 1.68 });

// ================================================================== lamps
const clusterAt = (set, ll, n, R, lift = 0.35) => {
  const o = set.ll(ll);
  return Array.from({ length: n }, (_, i) => {
    const r = R * Math.sqrt((i + 0.4) / n), a = i * 2.39996, x = o.x + Math.cos(a) * r, z = o.z + Math.sin(a) * r;
    return [x, surface(set, x, z) + lift, z];
  });
};
// the single travelling lamp on the map
function carrier(c) {
  const g = group(c.root);
  const bowl = new THREE.LatheGeometry([[0, 0], [0.05, 0.004], [0.095, 0.05], [0.082, 0.056], [0, 0.034]].map(([a, b]) => new THREE.Vector2(a, b)), 20);
  mesh(bowl, flat("#c8602f", 0.6), 0, 0, 0, g).scale.setScalar(34);
  const flame = mesh(new THREE.ConeGeometry(1.0, 3.8, 12), new THREE.MeshBasicMaterial({ color: "#ffe27a" }), 0, 3.6, 0, g, { cast: false });
  const halo = glow(g, 0, 3.8, 0, 10, "#ffb050", 0.9);
  g.userData.burn = (t) => { const f = 1 + 0.15 * Math.sin(t * 12) + 0.08 * Math.sin(t * 29); flame.scale.set(1, f, 1); halo.scale.setScalar(9.5 * (0.9 + 0.14 * f)); };
  return g;
}
const CHIKITI_TEXT = "ଚିକିଟି (ଗଞ୍ଜାମ)";
// the relief stops at the map's west edge and the sea plane runs on past it, so Odisha looked like an island.
// Carry the land on by mirroring the westernmost strip (all inland), height and colour, so there is no seam.
function westLand(c) {
  const set = c.set, S = set.S, W = set.W, D = set.D, edge = -W / 2, wide = S * 5, strip = S * 0.55;
  const ground = set.root.children.find((o) => o.isMesh && o.material.map);
  const mirror = (x) => { const u = (edge - x) % (strip * 2); return edge + (u <= strip ? u : strip * 2 - u); };
  const south = (z) => (z <= D / 2 ? z : D - z), more = S * 1.4;
  const high = (x, z) => set.height(mirror(x) / S + set.cLon, set.cLat - south(z) / S);
  const geo = new THREE.PlaneGeometry(wide, D + more, 440, 460).rotateX(-Math.PI / 2).translate(edge - wide / 2, 0, more / 2);
  const pos = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i); pos.setY(i, high(x, z)); uv.setXY(i, (mirror(x) + W / 2) / W, 0.5 - south(z) / D); }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, ground.material); m.receiveShadow = true; c.root.add(m);
  const crown = new THREE.IcosahedronGeometry(0.42, 1).scale(1, 0.82, 1).translate(0, 0.42, 0);
  ["#2f7a34", "#4b9a37"].forEach((col, j) => {
    const im = new THREE.InstancedMesh(crown, new THREE.MeshStandardMaterial({ color: col, roughness: 0.95, flatShading: true }), 800);
    const M = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), v = new THREE.Vector3();
    for (let i = 0; i < 800; i++) {
      const x = edge - rnd(i, 21 + j) * S * 2.6, z = (rnd(i, 23 + j) - 0.5) * D, h = 0.8 + rnd(i, 25 + j) * 0.8;
      im.setMatrixAt(i, M.compose(p.set(x, high(x, z) - 0.15, z), q, v.setScalar(h)));
    }
    im.frustumCulled = false; c.root.add(im);
  });
}
function mapPieces(c) {
  const s = c.set;
  const at = (ll, dx, dy, dz) => s.ll(ll).clone().add(V(dx, dy, dz));
  label(c.root, "କଟକ", at(PLACE.cuttack, -18, 6, 0), { h: 7 });
  label(c.root, CHIKITI_TEXT, at(PLACE.chikiti, 20, 7, -5), { h: 7 });
  westLand(c);
  label(c.root, "ସିମୁଳିଆ", at(PLACE.simulia, -19, 6, -1), { h: 7 });
  // official counts: 134 at Cuttack, 5 at Chikiti; the Simulia cluster is the 38 of the 8 December bulletin
  const cuttack = diyas(c, clusterAt(s, PLACE.cuttack, 134, 10), { s: 7.5, halo: 0.2, lights: 0 });
  const lamps = (...args) => { const n = c.root.children.length, burn = diyas(...args), parts = c.root.children.slice(n); return (t, lit) => { for (const m of parts) m.visible = lit > 0.01; burn(t, lit); }; };
  const chikiti = lamps(c, Array.from({ length: 5 }, (_, i) => { const o = s.ll(PLACE.chikiti), a = (i / 5) * Math.PI * 2 + 0.3, x = o.x + Math.cos(a) * 4.2, z = o.z + Math.sin(a) * 4.2; return [x, surface(s, x, z) + 0.4, z]; }), { s: 14, halo: 0.26, lights: 0 });
  const simulia = lamps(c, clusterAt(s, PLACE.simulia, 38, 6.8), { s: 9.5, halo: 0.22, lights: 0 });
  const down = curveOn(s, [PLACE.cuttack, [85.83, 19.9], [85.45, 19.66], PLACE.ganjam, PLACE.chikiti], 0.5);
  const up = curveOn(s, [PLACE.chikiti, PLACE.ganjam, [85.55, 19.78], PLACE.cuttack, [86.2, 20.75], PLACE.bhadrak, PLACE.simulia], 0.7);
  const lineDown = route(s, c.root, down, { color: "#ff9a1f", width: 0.75, dashed: true });
  const lineUp = route(s, c.root, up, { color: "#e2231a", width: 0.75, dashed: true });
  const lampG = carrier(c);
  const ride = (curve, q, hop, t) => { const p = curve.getPointAt(clamp(q)); lampG.position.set(p.x, p.y + hop, p.z); lampG.userData.burn(t); };
  return { cuttack, chikiti, simulia, down, up, lineDown, lineUp, lampG, ride };
}
const mapView = (set, dist, shift = 0) => {
  const a = set.ll(PLACE.chikiti), b = set.ll(PLACE.simulia);
  const t = [(a.x + b.x) / 2 + 2, 0, (a.z + b.z) / 2 + 9 + shift];
  return [[t[0] + dist * 0.04, dist * 0.79, t[2] + dist * 0.61], t];
};

// ================================================================== the goods truck's drive (S303): scene time L, metres along the track
const TRUCK_ROUTE = new THREE.CatmullRomCurve3([[-18, -0.4], [-8, -0.35], [4, -0.05], [16, 0.35], [30, 0.25], [46, -0.25], [75, -0.1]].map(([x, z]) => V(x, 0, z)), false, "centripetal");
const driveS = (L) => 14 + 3.0 * L + 0.275 * L * L, driveV = (L) => 3.0 + 0.55 * L;      // already rolling at the start, gathering speed
const truckXZ = (L) => { const p = TRUCK_ROUTE.getPointAt(clamp(driveS(L) / TRUCK_ROUTE.getLength())); return [p.x, p.z]; };
const TRUCK_DRIVE = {
  set: "forest_track", preset: "night", fillI: 0.85,
  build(c) {
    const truck = goodsTruck(c.root);
    const moon = new THREE.PointLight("#9fb8ff", 6, 7, 1.5); moon.position.set(-1.8, 3.2, 1.6); truck.add(moon);
    let seed = 1;
    for (let x = -16; x < 74; x += 3.0) for (const s of [-1, 1]) trunk(c.root, x + (rnd(seed, 3) - 0.5) * 1.6, 0, s * (3.3 + rnd(seed, 4) * 1.5) + 0.4, 4.4 + rnd(seed, 5) * 2, 0.15 + rnd(seed, 6) * 0.08, seed++);
    tyreMarks(c.root, TRUCK_ROUTE.getSpacedPoints(60).map((p) => [p.x, p.z]), { gauge: 1.6, w: 0.3 });
    const dust = driveDust(c, { pos: truckXZ, speed: driveV, color: "#a89c8a", opacity: 0.3, size: 1.0 });
    return {
      run(u, L, t) {
        c.set.truck.visible = false; c.set.decor.forEach((o) => (o.visible = false));      // set's own drums and cloth would stand behind our truck
        driveAlong(truck, TRUCK_ROUTE, driveS(L), driveV(L), t);
        dust(L);
      },
    };
  },
};

// ================================================================== shots
// ================================================================== stagings reused from the old single shots, now seen from several cameras
const TABLE_MAP = {
  set: "inquiry_room", light: CLOSE, fillI: 0.5,
  build(c) {
    const Y = 0.9, cx = 0, cz = 1.72;
    tableTop(c, [cx, Y, cz], { w: 1.75, d: 1.15, color: "#6f4428" });
    // road map: roads, a river, fields; no names
    const mapTex = canvasTex(1024, 700, (q, w, h) => {
      q.fillStyle = "#ece3c4"; q.fillRect(0, 0, w, h);
      for (let i = 0; i < 26; i++) { q.fillStyle = i % 3 ? "rgba(150,184,118,0.45)" : "rgba(205,178,124,0.4)"; q.beginPath(); q.ellipse(rnd(i, 2) * w, rnd(i, 3) * h, 40 + rnd(i, 4) * 90, 26 + rnd(i, 5) * 60, rnd(i, 6) * 3, 0, 7); q.fill(); }
      const road = (pts, wd, col) => { q.strokeStyle = col; q.lineWidth = wd; q.lineJoin = q.lineCap = "round"; q.beginPath(); pts.forEach(([x, y], i) => (i ? q.lineTo(x * w, y * h) : q.moveTo(x * w, y * h))); q.stroke(); };
      road([[0, 0.7], [0.18, 0.62], [0.3, 0.72], [0.52, 0.66], [0.7, 0.78], [1, 0.7]], 26, "#7fb6d8");
      road([[0.05, 0.05], [0.2, 0.3], [0.2, 0.55], [0.45, 0.42], [0.55, 0.2], [0.8, 0.55], [0.97, 0.92]], 15, "#b8452f");
      road([[0, 0.42], [0.2, 0.3], [0.55, 0.2], [1, 0.14]], 9, "#6a5a48"); road([[0.45, 0.42], [0.4, 0.98]], 9, "#6a5a48"); road([[0.8, 0.55], [1, 0.38]], 9, "#6a5a48");
      q.strokeStyle = "rgba(90,70,50,0.3)"; q.lineWidth = 4; for (const x of [0.25, 0.75]) { q.beginPath(); q.moveTo(x * w, 0); q.lineTo(x * w, h); q.stroke(); }
      q.strokeStyle = "#3a2c1c"; q.lineWidth = 12; q.strokeRect(6, 6, w - 12, h - 12);
    });
    const W = 0.86, D = 0.58, part = (u0, u1, parent, shiftX) => {
      const geo = new THREE.PlaneGeometry((u1 - u0) * W, D).rotateX(-Math.PI / 2).translate(shiftX, 0, 0);
      const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, u0 + uv.getX(i) * (u1 - u0));
      const front = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: mapTex, roughness: 0.92 }));
      const back = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: "#cfc4a2", roughness: 0.95, side: THREE.BackSide }));
      front.receiveShadow = true; parent.add(front, back);
    };
    const mid = group(c.root, cx - 0.02, Y + 0.006, cz + 0.02); part(0.25, 0.75, mid, 0);
    const flapL = group(c.root, cx - 0.02 - W / 4, Y + 0.012, cz + 0.02); part(0, 0.25, flapL, -W / 8);
    const flapR = group(c.root, cx - 0.02 + W / 4, Y + 0.016, cz + 0.02); part(0.75, 1, flapR, W / 8);
    const right = arm(c.root, { sleeve: "#a08c5a" }), left = arm(c.root, { sleeve: "#a08c5a", mirror: true }), other = arm(c.root, { sleeve: "#46567a" });
    const PINS = [[cx - 0.23, cz - 0.1], [cx + 0.03, cz + 0.12], [cx + 0.26, cz - 0.08]];
    const pins = PINS.map(([x, z]) => {
      const g = group(c.root, x, Y + 0.012, z);
      cyl(0.004, 0.004, 0.05, flat("#c9ced4", 0.3, { metalness: 0.7 }), 0, 0.025, 0, g);
      mesh(new THREE.SphereGeometry(0.022, 16, 12), flat("#d9242e", 0.35), 0, 0.058, 0, g);
      return g;
    });
    const thread = [0, 1].map(() => cyl(0.0058, 0.0058, 1, flat("#14307a", 0.6), 0, 0, 0, c.root));
    const lay = (m, a, b) => { const d = V(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = d.length(); m.visible = n > 0.01; m.position.set(a[0] + d.x / 2, a[1] + d.y / 2, a[2] + d.z / 2); m.scale.set(1, Math.max(n, 0.001), 1); if (n > 0.001) m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); };
    // the file pile at the top corner and a dish of pins
    const pile = [cx + 0.63, cz - 0.17];
    bundle(c.root, pile[0], Y, pile[1], 11, { n: 3, w: 0.36, d: 0.27 });
    const file = bundle(c.root, 0, 0, 0, 14, { n: 1, w: 0.36, d: 0.27, cols: ["#eaf3ff"] });
    bundle(c.root, cx - 0.66, Y, cz - 0.28, 12, { n: 2 });
    cyl(0.07, 0.06, 0.025, flat("#c9ced4", 0.3, { metalness: 0.6 }), cx + 0.55, Y + 0.012, cz + 0.2, c.root);
    for (let i = 0; i < 6; i++) mesh(new THREE.SphereGeometry(0.014, 10, 8), flat("#d9242e", 0.35), cx + 0.55 + (rnd(i, 4) - 0.5) * 0.08, Y + 0.03, cz + 0.2 + (rnd(i, 5) - 0.5) * 0.08, c.root);
    const tipOf = (x, z, lift = 0) => [x + 0.04, Y + 0.075 + lift, z + 0.16];     // wrist position that puts the fingertips on (x, z)
    return {
      cam: cam([cx + 0.28, 2.62, cz + 0.78], [cx + 0.02, Y, cz - 0.0], [cx + 0.02, 2.32, cz + 0.58], [cx + 0.1, Y, cz - 0.02], 36),
      run(u, lt, t) {
        const open = k(lt, 0.1, 1.0);
        flapL.rotation.z = -Math.PI * (1 - open) * 0.985; flapR.rotation.z = Math.PI * (1 - open) * 0.985;
        const edge = (s) => { const a = Math.PI * (1 - open) * 0.985, hx = cx - 0.02 + s * W / 4; return [hx + s * Math.cos(a) * W / 4, Y + 0.03 + Math.sin(a) * W / 4, cz + 0.16]; };
        // spread the sheet with both hands, then smooth it
        const smoothOut = k(lt, 1.0, 1.4);
        const eL = edge(-1), eR = edge(1);
        const L = lt < 1.0 ? [eL[0], eL[1], eL[2] + 0.06] : way(lt, [[1.0, [eL[0], Y + 0.03, cz + 0.22]], [1.4, [cx - 0.5, Y + 0.035, cz + 0.2]], [1.9, [cx - 0.58, Y + 0.05, cz + 0.36]]]);
        put(left, L, -0.3 + 0.1 * smoothOut, 0.12);
        const set1 = 1.7, set2 = 2.3, set3 = 3.1;
        const [a, b, d] = PINS;
        const R = lt < 1.0 ? [eR[0], eR[1], eR[2] + 0.06] : way(lt, [
          [1.0, [eR[0], Y + 0.03, cz + 0.22]], [1.35, tipOf(a[0], a[1], 0.09)], [set1, tipOf(a[0], a[1])], [1.9, tipOf(a[0], a[1], 0.06)],
          [2.05, tipOf(b[0], b[1], 0.09)], [set2, tipOf(b[0], b[1])], [2.5, tipOf(b[0], b[1], 0.07)], [2.8, tipOf(d[0], d[1], 0.09)], [set3, tipOf(d[0], d[1])], [3.4, tipOf(d[0], d[1], 0.05)],
          // back to the first pin (during the cutaway) and draw the thread across
          [3.8, tipOf(a[0], a[1], 0.03)], [4.1, tipOf(a[0], a[1], 0.02)], [4.9, tipOf(b[0], b[1], 0.02)], [5.6, tipOf(d[0], d[1], 0.02)], [6.2, [cx + 0.52, Y + 0.09, cz + 0.36]],
        ]);
        put(right, R, 0.28, 0.14);
        right.userData.curl(lt > 1.3 ? 0.55 : 0.15);
        [set1, set2, set3].forEach((at, i) => { pins[i].visible = lt > at - 0.3; const down = k(lt, at - 0.2, at); if (lt < at) pins[i].position.set(R[0] - 0.04, lerp(R[1] - 0.06, Y + 0.012, down), R[2] - 0.16); else pins[i].position.set(PINS[i][0], Y + 0.012, PINS[i][1]); });
        const top = (p) => [p[0], Y + 0.062, p[1]], hand = [R[0] - 0.04, R[1] - 0.025, R[2] - 0.16];
        if (lt < 4.1) { thread[0].visible = thread[1].visible = false; }
        else if (lt < 4.9) { lay(thread[0], top(a), hand); thread[1].visible = false; }
        else { lay(thread[0], top(a), top(b)); lay(thread[1], top(b), lt < 5.6 ? hand : top(d)); }
        // a second person adds a file to the pile
        const F0 = [pile[0] + 0.42, Y + 0.3, pile[1] + 0.22], F1 = [pile[0], Y + 3 * 0.043 + 0.01, pile[1]];
        const fp = way(lt, [[4.5, F0], [5.7, [F1[0], F1[1] + 0.1, F1[2]]], [6.15, F1]]);
        file.position.set(fp[0], fp[1], fp[2]);
        file.visible = lt > 4.5;
        const off = k(lt, 6.3, 6.9);
        put(other, [fp[0] + 0.2 + 0.35 * off, fp[1] + 0.06 + 0.05 * off, fp[2] + 0.04], Math.PI / 2, 0.1);
        other.visible = lt > 4.5;
      },
    };
  },
};

const FOLDERS = {
  set: "inquiry_room", light: CLOSE, fillI: 0.5,
  build(c) {
    const Y = 0.9, X = -0.4, Z = 1.55, H = 0.03, W = 0.46, D = 0.33;
    tableTop(c, [X, Y, Z], { w: 1.5, d: 0.8, color: "#5e361f" });
    const folder = (i) => {
      const g = group(c.root), col = ["#d2a96a", "#e6cd96", "#bd8d55"][i % 3];
      box(W, H * 0.68, D, flat(col, 0.9), 0, H * 0.34, 0, g);
      box(W * 0.985, H * 0.2, D * 0.985, flat(i === 14 ? col : "#3a2a1a", 0.9), 0, H * 0.82, 0, g);
      box(0.05, H * 0.55, 0.012, flat("#f6f1e2", 0.9), -0.17 + (i % 5) * 0.085, H * 0.34, D / 2 + 0.006, g);
      return g;
    };
    const stack = Array.from({ length: 15 }, (_, i) => folder(i));
    const home = stack.map((_, i) => [X + (rnd(i, 5) - 0.5) * 0.028, Y + i * H, Z + (rnd(i, 6) - 0.5) * 0.024]);
    stack.forEach((g, i) => { put(g, home[i]); g.rotation.y = (rnd(i, 7) - 0.5) * 0.07; });
    const top = Y + 15 * H, tape = flat("#c4202c", 0.7);
    // two ends of tape lie on the table, come up the sides and meet on top
    const part = () => [box(1, 0.007, 0.045, tape, 0, 0, 0, c.root), box(0.007, 1, 0.045, tape, 0, 0, 0, c.root), box(1, 0.007, 0.045, tape, 0, 0, 0, c.root)];
    const ends = [part(), part()];
    const knot = group(c.root, X, top + 0.012, Z + 0.07);
    mesh(new THREE.SphereGeometry(0.024, 12, 10), tape, 0, 0, 0, knot);
    for (const s of [-1, 1]) {
      mesh(new THREE.TorusGeometry(0.036, 0.009, 8, 22), tape, s * 0.048, 0.012, 0, knot, { rx: -0.9, rz: s * 0.35 }).scale.set(1.35, 0.8, 1);
      box(0.014, 0.006, 0.12, tape, s * 0.04, -0.006, 0.07, knot, { ry: s * 0.45 });
    }
    const rh = arm(c.root, { sleeve: "#46567a" }), lh = arm(c.root, { sleeve: "#46567a", mirror: true });
    const zT = Z + 0.07;
    return {
      cam: cam([X - 1.05, Y + 0.7, Z + 1.28], [X - 0.0, Y + 0.17, Z], [X + 0.75, Y + 0.62, Z + 1.35], [X + 0.0, Y + 0.18, Z], 36),
      run(u, lt0, t) {
        const lt = lt0 * 1.06;
        // the 15th folder comes down from the right
        const f = way(lt, [[0, [X + 0.5, top + 0.2, Z + 0.1]], [0.5, [X + 0.3, top + 0.17, Z + 0.05]], [1.7, [home[14][0], top - H + 0.04, home[14][2]]], [2.05, home[14]]]);
        put(stack[14], f);
        const rise = k(lt, 2.75, 3.7), across = k(lt, 3.65, 4.6), tie = k(lt, 4.55, 5.5), leave = k(lt, 5.8, 6.8);
        [-1, 1].forEach((s, i) => {
          const [floor, side, over] = ends[i], sx = X + s * (W / 2 + 0.022), h = Math.max(0.001, rise * (top - Y));
          const loose = 0.24 * (1 - rise) + 0.012;
          floor.position.set(sx + s * loose / 2, Y + 0.006, zT); floor.scale.set(loose, 1, 1);
          side.position.set(sx, Y + h / 2, zT); side.scale.set(1, h, 1); side.visible = rise > 0.01;
          const len = Math.max(0.001, across * (W / 2 + 0.022));
          over.position.set(sx - s * len / 2, top + 0.006, zT); over.scale.set(len, 1, 1); over.visible = across > 0.01;
        });
        knot.visible = tie > 0.02; knot.scale.setScalar(0.35 + 0.85 * tie);
        const tipR = X + W / 2 + 0.022, tipL = X - W / 2 - 0.022;
        const R = way(lt, [[0, [f[0] + 0.3, f[1] + 0.03, f[2] + 0.06]], [2.05, [home[14][0] + 0.3, top + 0.0, home[14][2] + 0.06]], [2.3, [X + 0.43, top + 0.1, zT + 0.1]], [2.75, [tipR + 0.2, Y + 0.05, zT + 0.06]],
          [3.65, [tipR + 0.15, top + 0.03, zT + 0.06]], [4.6, [X + 0.17, top + 0.04, zT + 0.06]], [4.95, [X + 0.2, top + 0.09, zT + 0.05]], [5.4, [X + 0.15, top + 0.04, zT + 0.07]], [5.8, [X + 0.17, top + 0.05, zT + 0.08]], [6.8, [X + 0.56, top + 0.04, zT + 0.3]]]);
        // right hand holds from the right side, left from the left
        put(rh, R, lt < 2.1 ? Math.PI / 2 : lerp(Math.PI / 2, 0.9, k(lt, 2.1, 2.6)), 0.06);
        const L = way(lt, [[2.0, [X - 0.75, Y + 0.12, zT + 0.3]], [2.75, [tipL - 0.2, Y + 0.05, zT + 0.06]], [3.65, [tipL - 0.15, top + 0.03, zT + 0.06]], [4.6, [X - 0.17, top + 0.04, zT + 0.06]], [5.0, [X - 0.2, top + 0.09, zT + 0.05]], [5.45, [X - 0.15, top + 0.04, zT + 0.07]], [5.8, [X - 0.17, top + 0.05, zT + 0.08]], [6.8, [X - 0.58, top + 0.04, zT + 0.3]]]);
        put(lh, L, -0.9, 0.06);
        lh.visible = lt > 2.1;
        for (const hnd of [rh, lh]) hnd.userData.curl(lt > 2.6 && lt < 5.9 ? 0.75 : 0.3);
      },
    };
  },
};

const DESKS = {
  set: "inquiry_room", light: { hemiI: 0.9, exposure: 0.92 }, fillI: 0.85,
  build(c) {
    const XS = [-2.0, -1.0, 0.0, 1.0, 2.0], Z = 1.15, TOP = 0.76;
    const wood = flat("#b07a44", 0.6), dark = flat("#6a4024", 0.7), brass = flat("#d8a93c", 0.35, { metalness: 0.6 });
    const plates = XS.map((x, i) => {
      box(0.92, 0.06, 0.66, wood, x, TOP - 0.03, Z, c.root);
      box(0.84, 0.5, 0.04, dark, x, 0.45, Z - 0.28, c.root);
      for (const sx of [-0.41, 0.41]) box(0.06, TOP - 0.06, 0.6, dark, x + sx, (TOP - 0.06) / 2, Z, c.root);
      // empty chair behind
      box(0.5, 0.07, 0.46, wood, x, 0.46, Z - 0.65, c.root);
      for (const sx of [-0.21, 0.21]) { box(0.05, 0.46, 0.05, dark, x + sx, 0.23, Z - 0.46, c.root); box(0.05, 1.12, 0.05, dark, x + sx, 0.56, Z - 0.87, c.root); }
      box(0.5, 0.26, 0.04, wood, x, 0.98, Z - 0.87, c.root);
      bundle(c.root, x + (i % 2 ? -0.26 : 0.26), TOP, Z - 0.1, 50 + i, { n: 2, w: 0.3, d: 0.24 });
      const pivot = group(c.root, x, TOP + 0.004, Z + 0.2);
      box(0.44, 0.15, 0.024, brass, 0, 0.075, 0, pivot);
      box(0.39, 0.105, 0.004, flat("#fbf8ee", 0.7), 0, 0.077, 0.0135, pivot);
      return pivot;
    });
    const shadows = [0, 1, 2, 3, 4].map((i) => fanShadow(c.root, XS[i] - 0.05, TOP + 0.004, Z, 0.34));
    const hand = arm(c.root, { sleeve: "#a08c5a" });
    const AT = [0.2, 0.8, 1.4, 2.0, 2.6];
    return {
      cam: cam([-3.3, 1.66, 2.55], [-2.1, 0.66, 1.18], [2.0, 1.66, 2.55], [3.2, 0.66, 1.18], 36),
      run(u, lt, t) {
        shadows.forEach((s) => s(t));
        const turned = (i) => smooth(AT[i], AT[i] + 0.2, lt);
        plates.forEach((p, i) => (p.rotation.x = turned(i) * (Math.PI / 2)));
        let i = 0; while (i < XS.length - 1 && lt > AT[i] + 0.3) i++;
        const grip = (n, q) => { const a = q * Math.PI / 2; return [XS[n] + 0.05, TOP + 0.015 + 0.15 * Math.cos(a), Z + 0.2 + 0.15 * Math.sin(a) + 0.13]; };
        let pos;
        if (lt >= AT[i] - 0.06) pos = grip(i, turned(i));
        else if (i === 0) pos = way(lt, [[0, [XS[0] + 0.25, TOP + 0.36, Z + 0.75]], [AT[0] - 0.06, grip(0, 0)]]);
        else pos = way(lt, [[AT[i - 1] + 0.3, grip(i - 1, 1)], [AT[i - 1] + 0.42, [XS[i - 1] + 0.5, TOP + 0.3, Z + 0.5]], [AT[i] - 0.06, grip(i, 0)]]);
        put(hand, pos, -0.5, 0.2);
        hand.userData.curl(0.7);
      },
    };
  },
};

const TRAY = {
  set: "inquiry_room", light: CLOSE, fillI: 0.5,
  build(c) {
    const X = 3.1, Y = 0.9, Z = 1.6;
    tableTop(c, [X, Y, Z], { w: 1.7, d: 1.05, color: "#8f6236" });
    const rim = flat("#3a5a4a", 0.6);
    box(0.34, 0.014, 0.62, rim, X, Y + 0.007, Z, c.root);
    for (const s of [-1, 1]) { box(0.022, 0.055, 0.64, rim, X + s * 0.175, Y + 0.028, Z, c.root); box(0.37, 0.055, 0.022, rim, X, Y + 0.028, Z + s * 0.315, c.root); }
    const bars = ["#2f4f8a", "#8e2f3c"];
    const sheets = Array.from({ length: 11 }, (_, i) => sheet(c.root, 0.25, 0.31, ruled(i + 2, { bar: bars[i === 10 ? 1 : 0] })));
    const place = (i) => [X + (rnd(i, 4) - 0.5) * 0.01, Y + 0.019 + i * 0.0028, Z - 0.115 + i * 0.0235];
    const SRC = [X + 0.5, Y + 0.05, Z + 0.02];
    for (let i = 0; i < 9; i++) sheet(c.root, 0.25, 0.31, ruled(30 + i, { bar: bars[0] }), X + 0.62 + (rnd(i, 2) - 0.5) * 0.02, Y + 0.004 + i * 0.002, Z - 0.02, (rnd(i, 3) - 0.5) * 0.12);
    // rubber stamp and its ink pad
    const st = group(c.root, X - 0.38, Y, Z + 0.02, 0.3);
    box(0.15, 0.035, 0.09, flat("#1c1a22", 0.5), 0, 0.0175, 0, st); box(0.13, 0.045, 0.075, flat("#8a4a24", 0.5), 0, 0.058, 0, st);
    cyl(0.016, 0.022, 0.075, flat("#8a4a24", 0.5), 0, 0.115, 0, st); mesh(new THREE.SphereGeometry(0.036, 18, 14), flat("#6a3418", 0.4), 0, 0.175, 0, st);
    box(0.18, 0.025, 0.12, flat("#2b2f3a", 0.5), X - 0.4, Y + 0.012, Z - 0.2, c.root); box(0.15, 0.006, 0.09, flat("#5a2a8a", 0.8), X - 0.4, Y + 0.028, Z - 0.2, c.root);
    const shadow = fanShadow(c.root, X - 0.36, Y + 0.062, Z - 0.2, 0.9);
    const hand = arm(c.root, { sleeve: "#46567a" });
    const mark = mesh(new THREE.PlaneGeometry(0.1, 0.06).rotateX(-Math.PI / 2), flat("#5a2a8a", 0.8), 0.04, 0.003, 0.07, sheets[10], { cast: false });
const stampAt = [X - 0.38, Y, Z + 0.02], pressAt = [X + 0.03, Y + 0.052, Z + 0.1], off = [0.1, 0.215, 0.04];
const sG = (lift) => [stampAt[0] + off[0], stampAt[1] + off[1] + lift, stampAt[2] + off[2]], pG = (lift) => [pressAt[0] + off[0], pressAt[1] + off[1] + lift, pressAt[2] + off[2]];
const T = [...Array.from({ length: 10 }, (_, i) => 0.1 + i * 0.2), 2.3];     // ten quick, a breath, then the eleventh
    const DUR = (i) => (i === 10 ? 0.4 : 0.2);
    return {
      cam: cam([X + 0.34, Y + 1.14, Z + 1.08], [X + 0.05, Y, Z + 0.15], [X - 0.1, Y + 1.2, Z + 0.86], [X + 0.02, Y, Z + 0.13], 36),
      run(u, lt, t) {
        shadow(t);
        let cur = 0; while (cur < 10 && lt >= T[cur + 1]) cur++;
        sheets.forEach((s, i) => {
          const q = smooth(T[i], T[i] + DUR(i), lt);
          s.visible = lt >= T[i];
          const p = L3(SRC, place(i), q); p[1] += Math.sin(q * Math.PI) * 0.09;
          put(s, p, (1 - q) * 0.2);
        });
        const q = smooth(T[cur], T[cur] + DUR(cur), lt), end = place(cur), p = L3(SRC, end, q);
        const next = cur < 10 ? T[cur + 1] : T[cur] + 1.1, back = smooth(T[cur] + DUR(cur), next, lt);
        const grip = (v, lift) => [v[0] + 0.19, v[1] + 0.035 + lift, v[2] + 0.07];
        const pos = lt < T[cur] + DUR(cur) ? grip(p, Math.sin(q * Math.PI) * 0.09) : cur < 10 ? L3(grip(end, 0), grip(SRC, 0), back)
          : way(lt, [[T[10] + DUR(10), grip(end, 0)], [2.9, sG(0.1)], [3.0, sG(0)], [3.15, sG(0.14)], [3.4, pG(0.14)], [3.52, pG(0)], [3.62, pG(0)], [3.8, pG(0.14)], [3.97, [X - 0.1, Y + 0.36, Z + 0.1]]]);
        if (cur === 9 && lt >= T[9] + DUR(9)) { const w = smooth(2.0, 2.3, lt); pos[1] += 0.03 * Math.sin(w * Math.PI); }
        put(hand, pos, 1.2, 0.05);
        hand.userData.curl(lt >= 2.95 && lt < 3.9 ? 0.8 : 0.45);
        if (lt >= 3.0) st.position.set(pos[0] - off[0], pos[1] - off[1], pos[2] - off[2]); else st.position.set(stampAt[0], stampAt[1], stampAt[2]);
        mark.visible = lt > 3.52;
      },
    };
  },
};

const FORK = {
  set: "forest_track", preset: "night", light: { sunI: 0.5, hemiI: 0.62 }, fillI: 0.15,
  build(c) {
    const Y = 70, FX = 0.5, SL = 0.6;                    // own ground, well above the set: a track that forks
    const onPath = (x, z, w) => (x < FX ? Math.abs(z) < w : Math.min(Math.abs(z - (x - FX) * SL), Math.abs(z + (x - FX) * SL)) < w);
    const ground = terrain({ w: 130, d: 130, sx: 260, sz: 260, paint: (x, z) => (onPath(x, z, 1.15) ? { dirt: 0.85, mud: 0.1, slopeRock: 0 } : { grass: 0.7, dry: 0.15, slopeRock: 0 }) });
    ground.position.y = Y; c.root.add(ground);
    shrubs(c.root, 900, (i, r) => { const x = -10 + r(1) * 36, z = -18 + r(2) * 36; return onPath(x, z, 1.6) ? null : [x, z]; }, () => Y, 83, "grass", [0.2, 0.55]);
    scatterTrees(c.root, 460, (i, r) => { const x = -14 + r(1) * 70, z = -34 + r(2) * 68; return onPath(x, z, 2.9) || (x < 4 && Math.abs(z) < 5) ? null : [x, z]; }, () => Y, ["mango", "peepal", "island"], [5, 10], 91);
    [[6.2, 0.1], [9, -1.4], [9.6, 1.6], [13, 0], [6.4, -5.9], [6.6, 6.0], [11, -9.2], [11.4, 9.4], [3.2, -4.2], [3.4, 4.4]].forEach(([x, z], i) => trunk(c.root, x, Y, z, 4.2 + rnd(i, 2) * 1.6, 0.17 + rnd(i, 3) * 0.1, i + 3));
    const tracks = group(c.root, 0, Y, 0);
    tyreMarks(tracks, [[-14, 0], [-2, 0.05], [1.5, -0.45], [5, -2.7], [12, -6.9]], { gauge: 0.9, w: 0.22 });
    tyreMarks(tracks, [[-14, 0], [-2, -0.05], [1.5, 0.45], [5, 2.7], [12, 6.9]], { gauge: 0.9, w: 0.22 });
    const torch = new THREE.SpotLight("#fff0c4", 420, 40, 0.215, 0.5, 1.35);
    torch.position.set(-8.4, Y + 2.2, 0.55); c.root.add(torch, torch.target);
    const beam = banks(c, 5, (i, lt) => { const q = 0.35 + i * 0.13, tg = torch.target.position; return [lerp(-8.4, tg.x, q), lerp(Y + 2.0, tg.y + 0.2, q), lerp(0.55, tg.z, q), 1.0 + q * 2.4, 0.6 + q, 0.07]; }, "#fff0c8");
    const LEFT = [5.6, Y + 0.2, -3.2], RIGHT = [5.6, Y + 0.2, 3.2], MID = [6.2, Y + 0.9, 0];
    return {
      cam: cam([-7.6, Y + 3.3, 0], [3.2, Y + 0.35, 0], [-5.6, Y + 2.85, 0], [4.6, Y + 0.45, 0], 42),
      run(u, lt, t) {
        c.set.truck.visible = false;
        const p = way(lt, [[0, [2.5, Y + 0.1, -0.2]], [0.9, LEFT], [1.5, LEFT], [2.4, RIGHT], [2.9, RIGHT], [3.9, [5.4, Y + 0.2, -2.6]], [4.8, MID]]);
        torch.target.position.set(p[0], p[1] + 0.025 * Math.sin(t * 5.1), p[2] + 0.04 * Math.sin(t * 3.3));
        torch.target.updateMatrixWorld();
        beam(lt);
      },
    };
  },
};

const CLERK_BUNDLES = {
  set: "inquiry_room", light: { hemiI: 0.9, exposure: 0.92 }, fillI: 0.85,
  build(c) {
    const clerk = c.actor("hm_vm1", { look: clerkLook(), res: 1.0 });
    const files = [0, 1, 2].map((i) => bundle(c.root, 0, 0, 0, 21 + i, { n: 2, w: 0.62, d: 0.3, cols: i === 1 ? ["#cfd8c0", "#e9ddb8"] : ["#d9c89a", "#e4cfa8"] }));
    const STACK = [0.66, 0.975, -1.5], A = [1.7, 0, 1.5], B = [1.4, 0, -0.78];
    return {
      cam: cam([-1.7, 2.15, 3.45], [0.7, 1.14, -1.5], [-1.0, 1.98, 2.7], [0.7, 1.24, -1.7], 39),
      run(u, lt, t) {
        c.set.date(8, "ଡିସେମ୍ବର");
        const q = clamp(lt / 1.55), x = lerp(A[0], B[0], q), z = lerp(A[2], B[2], q), moving = lt < 1.55;
        clerk.at(x, 0, z);
        const dist = Math.hypot(B[0] - A[0], B[2] - A[2]) * q;
        const T = [1.62, 2.18, 2.74];
        const placing = T.reduce((v, t0) => Math.max(v, Math.sin(clamp((lt - t0) / 0.52) * Math.PI)), 0);
        const carry = { view: "b", armN: [-8, -160, "hold", 1], armF: [-8, -160, "hold", -1] };
        const reach = { view: "b", armN: [150, -70, "hold", 1], armF: [-30, -140, "hold", -1], lean: -0.12 };
        clerk.set({ pose: moving ? { ...carry, legs: "walk", phase: (dist / 0.6) * Math.PI, stride: 0.32 } : mix(lt > 3.2 ? { view: "b" } : carry, reach, placing), face: {}, flip: 1, t });
        files.forEach((f, i) => {
          const order = 2 - i, go = smooth(T[order], T[order] + 0.42, lt);       // the top bundle goes first
          const away = V(x - c.camera.position.x, 0, z - c.camera.position.z).normalize();     // beyond him, seen from the camera
          const held = [x + away.x * 0.36, 0.8 + i * 0.092 + (moving ? 0.012 * Math.sin((dist / 0.6) * Math.PI * 2) : 0), z + away.z * 0.36];
          f.rotation.y = Math.atan2(-away.x, -away.z) * (1 - go);
          const down = [STACK[0], STACK[1] + order * 0.092, STACK[2]];
          const p = L3(held, down, go); p[1] += Math.sin(go * Math.PI) * 0.22;
          put(f, p);
        });
      },
    };
  },
};

const CAL_FILE = {
  set: "inquiry_room", light: { hemiI: 0.9, exposure: 0.92 }, fillI: 0.85,
  build(c) {
    const cal = calendar(c.root, 1.9, 2.5, -3.43, { w: 1.12, h: 1.32, pages: MONTHS });
    tableTop(c, [2.2, 1.28, -3.08], { w: 1.15, d: 0.52, color: "#6a3c20" });
    bundle(c.root, 1.86, 1.28, -3.12, 61, { n: 2, w: 0.38, d: 0.27 });
    const file = bundle(c.root, 0, 0, 0, 64, { n: 1, w: 0.5, d: 0.34, cols: ["#eaf3ff"] });
    const hand = arm(c.root, { sleeve: "#46567a" });
    return {
      cam: cam([0.35, 1.8, 1.85], [2.0, 1.72, -3.4], [1.25, 1.9, 1.15], [2.05, 1.72, -3.4], 34),
      run(u, lt0, t) {
        const lt = lt0 * 1.35;
        [0.3, 1.0, 1.7].forEach((t0, i) => cal.userData.flip(i, smooth(t0, t0 + 0.55, lt)));
        cal.userData.flip(3, 0);
        const p = way(lt, [[1.7, [3.5, 1.68, -2.75]], [2.6, [2.48, 1.45, -3.05]], [3.0, [2.48, 1.285, -3.05]]]);
        put(file, p);
        const leave = smooth(3.05, 3.5, lt);
        put(hand, [p[0] + 0.3 + leave * 0.35, p[1] + 0.06 + leave * 0.08, p[2] + 0.03 + leave * 0.15], 1.35, 0.1);
        file.visible = hand.visible = lt > 1.75;
      },
    };
  },
};

const REPLY = {
  set: "inquiry_room", light: { sunI: 1.35, hemiI: 0.95, env: 0.2 }, fillI: 0.8,
  build(c) {
    const X = 6.15, Y = 0.93, Z = -2.95;
    tableTop(c, [X, Y, Z], { w: 1.35, d: 0.74, color: "#8a5a34" });
    const YEARS = ["୧୯୯୨", "୧୯୯୬", "୨୦୦୩", "୨୦୧୧", "୨୦୧୯", "୨୦୨୪"];
    const cal = calendar(c.root, X + 0.12, 1.55, -3.44, { w: 0.58, h: 0.64, pages: YEARS });
    const old = bundle(c.root, X + 0.44, Y, Z - 0.02, 71, { n: 3, w: 0.36, d: 0.3, cols: ["#b9ad8e", "#a89e86"], dust: 1 });
    bundle(c.root, X - 0.46, Y, Z - 0.12, 73, { n: 5, w: 0.36, d: 0.28, cols: ["#c2b8a0", "#a89e86"], dust: 1 });
    bundle(c.root, X - 0.1, Y, Z - 0.22, 75, { n: 2, w: 0.34, d: 0.24, cols: ["#b9ad8e"], dust: 1 });
    const PW = 0.31, PD = 0.41;
    const reply = group(c.root);
    const pages = [0, 1, 2].map((i) => {                       // page 2 is on top; each hinges on its left edge
      const pivot = group(reply, -PW / 2, 0.004 + i * 0.0035, 0);
      const geo = new THREE.PlaneGeometry(PW, PD).rotateX(-Math.PI / 2).translate(PW / 2, 0, 0);
      const front = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: ruled(80 + i), roughness: 0.92 }));
      const back = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: ruled(85 + i), roughness: 0.92, side: THREE.BackSide }));
      front.castShadow = front.receiveShadow = true; pivot.add(front, back);
      return pivot;
    });
    cyl(0.006, 0.006, 0.07, flat("#c9ced4", 0.3, { metalness: 0.7 }), -PW / 2 + 0.012, 0.014, -0.1, reply, { rx: Math.PI / 2 });
    const hand = arm(c.root, { sleeve: "#46567a" });
    const home = [X + 0.0, Y + 0.004, Z + 0.13], rest = [X + 0.44, Y + 3 * 0.043 + 0.012, Z - 0.02];
    return {
      cam: cam([4.95, 2.22, -0.8], [6.16, 1.18, -2.95], [5.42, 2.1, -1.08], [6.2, 1.19, -2.95], 40),
      run(u, lt, t) {
        cal.userData.flip(5, 0);
        [4, 3, 2, 1, 0].forEach((i, n) => cal.userData.flip(i, 1 - smooth(0.35 + n * 0.66, 0.83 + n * 0.66, lt)));
        const turn = [smooth(0.4, 1.25, lt), smooth(1.45, 2.3, lt)];
        pages[2].rotation.z = turn[0] * (Math.PI - 0.04); pages[1].rotation.z = turn[1] * (Math.PI - 0.1);
        const move = smooth(2.85, 4.15, lt);
        const at = L3(home, rest, move); at[1] += Math.sin(move * Math.PI) * 0.17;
        // turned pages swing back under as the reply is picked up
        const shut = smooth(2.45, 2.9, lt);
        if (shut > 0) { pages[2].rotation.z = (Math.PI - 0.04) * (1 - shut); pages[1].rotation.z = (Math.PI - 0.1) * (1 - shut); }
        put(reply, at, move * 0.16);
        const pageEdge = (q) => { const a = q * Math.PI * 0.96; return [home[0] - PW / 2 + Math.cos(a) * PW + 0.09, home[1] + Math.sin(a) * PW + 0.04, home[2] + 0.11]; };
        const holdAt = [at[0] + PW / 2 + 0.09, at[1] + 0.045, at[2] + 0.09];
        let h;
        if (lt < 1.25) h = lt < 0.4 ? way(lt, [[0, [home[0] + 0.3, Y + 0.18, home[2] + 0.2]], [0.4, pageEdge(0)]]) : pageEdge(turn[0]);
        else if (lt < 1.45) h = L3(pageEdge(1), pageEdge(0), smooth(1.25, 1.45, lt));
        else if (lt < 2.3) h = pageEdge(turn[1]);
        else if (lt < 2.85) h = way(lt, [[2.3, pageEdge(1)], [2.85, holdAt]]);
        else h = lt < 4.25 ? holdAt : L3(holdAt, [rest[0] + 0.42, rest[1] + 0.2, rest[2] + 0.3], smooth(4.25, 4.95, lt));
        put(hand, h, 0.7, 0.1);
        hand.userData.curl(0.4);
      },
    };
  },
};

const LANE_LAMPS = {
  set: "village_lane", preset: "night", fillI: 1.0,
  build(c) {
    const ROWS = [[-1.85, 58], [-1.2, 58], [1.2, 58], [1.85, 57]];          // 231
    const X0 = -11, DX = 0.56, SPEED = 1.2;
    // five pairs of villagers, one each side, light their stretch lamp after lamp
    const SEG = Array.from({ length: 5 }, (_, i) => { const a = -11 + i * 6.48, b = a + 6.48; return { a, b, from: a + (i ? 0.5 : 2.2) }; });
    const lamps = [];
    ROWS.forEach(([z, n], r) => {
      for (let j = 0; j < n; j++) {
        const x = X0 + j * DX + (rnd(j, r + 7) - 0.5) * 0.04, seg = SEG.find((s) => x < s.b) || SEG[4];
        const when = x < seg.from ? -1 + rnd(j, r) * 0.5 : (x - seg.from) / SPEED + 0.2 + (r % 2) * 0.1;
        lamps.push({ p: [x, 0.008, z + (rnd(j, r + 9) - 0.5) * 0.05], when });
      }
    });
    lamps.sort((a, b) => a.when - b.when);
    const light = diyas(c, lamps.map((l) => l.p), { s: 1.35, halo: 0.42, lights: 5, power: 6 });
    const ids = ["hm_vw1", "hm_vm1", "hm_vm2", "hm_vw3", "hm_vm3", "hm_vw2", "hm_vm1", "hm_vw1", "hm_vw3", "hm_vm2"];
    const folk = ids.map((id, i) => ({ a: c.actor(id, { res: 0.8, phase: i }), side: i % 2 ? 1 : -1, seg: SEG[Math.floor(i / 2)] }));
    return {
      cam: cam([-14.6, 2.5, 0.35], [-5.5, 0.35, 0], [-21.5, 8.7, 1.4], [-5.4, 0.0, 0], 40),
      run(u, lt, t) {
        c.set.lights(1);
        let lit = 0;
        for (const l of lamps) { const q = clamp((lt - l.when) / 0.22); if (q <= 0) break; lit += q; }
        light(t, lit);
        folk.forEach(({ a, side, seg }, i) => {
          const go = clamp((lt - 0.15) * SPEED, 0, seg.b - seg.from - 0.2), x = seg.from + go - 0.1;
          const dip = 0.5 + 0.5 * Math.sin((lt + i * 0.23) * 8.2);
          a.at(x, 0, side * 2.38);
          a.set({ pose: { legs: "walk", phase: go * 5.4, stride: 0.34, drop: 70, lean: 0.62, armN: [214, -168 - 30 * dip, "palm", 1, "lamp", 0], armF: [60, -190, "rest", 1] }, face: F.down, flip: -side, t });
        });
      },
    };
  },
};

const SHELF_FILE = {
  set: "inquiry_room", light: CLOSE, fillI: 0.5,
  build(c) {
    recordShelf(c, { full: true });
    const base = SHELF.top + 3 * 0.043 + 0.012;
    const X = SHELF.x + SHELF.gap, Z = SHELF.z;
    const file = bundle(c.root, 0, 0, 0, 97, { n: 1, w: 0.44, d: 0.32, cols: ["#eaf3ff"], tape: "#d9242e" });
    sheet(file, 0.17, 0.2, ruled(9, { bar: "#2f4f8a" }), -0.1, 0.053, 0.0, 0.04);
    const dust = specks(c, 70, { at: [X - 0.3, 2.2, Z + 0.4], boxSize: [1.3, 0.8, 0.5], size: 0.013, seed: 23, opacity: 0.7 });
    const poof = puff(c, 60, { at: [X, base - 0.01, Z + 0.04], t0: 1.45, spread: 0.4, rise: 0.22, size: 0.065, seed: 31 });
    // dust that settles back onto the new file
    const grains = Array.from({ length: 46 }, (_, i) => ({ m: mesh(new THREE.CircleGeometry(0.0035 + rnd(i, 3) * 0.004, 8), flat("#8e877a", 1), X - 0.21 + rnd(i, 4) * 0.42, 0, Z - 0.14 + rnd(i, 5) * 0.28, c.root, { rx: -Math.PI / 2, cast: false }), at: 1.9 + rnd(i, 6) * 2.0 }));
    const hand = arm(c.root, { sleeve: "#a08c5a", len: 1.9 });
    return {
      cam: cam([7.35, 2.9, -1.75], [6.14, 1.9, -3.22], [6.92, 2.66, -2.05], [6.24, 1.93, -3.24], 40),
      run(u, lt, t) {
        dust(t); poof(lt);
        const p = way(lt, [[0, [X + 0.2, base + 0.26, Z + 0.55]], [0.85, [X + 0.04, base + 0.14, Z + 0.1]], [1.45, [X, base, Z]]]);
        put(file, p, 0.06);
        const leave = k(lt, 1.7, 2.6);
        put(hand, [p[0] + 0.16 + leave * 0.3, p[1] + 0.075 + leave * 0.5, p[2] + 0.2 + leave * 0.05], 0.55, 0.28);
        hand.userData.curl(0.25);
        for (const g of grains) { const q = clamp((lt - g.at) / 0.6); g.m.visible = q > 0; g.m.position.y = base + 0.058 + (1 - q) * 0.12; }
      },
    };
  },
};

const CLERK_FILE = {
  set: "inquiry_room", light: { hemiI: 0.9, exposure: 0.92 }, fillI: 0.85,
  build(c) {
    const clerk = c.actor("hm_vm1", { look: clerkLook(), res: 1.0 });
    const file = bundle(c.root, 0, 0, 0, 99, { n: 1, w: 0.56, d: 0.4, cols: ["#f4f7fb"], tape: "#d9242e" });
    const LAY = [0.06, 0.976, -1.95];
    return {
      cam: cam([-1.35, 1.9, 3.3], [0.2, 1.78, -2.3], [-0.75, 2.0, 1.55], [0.15, 1.32, -2.2], 42),
      run(u, lt, t) {
        const lay = k(lt, 0.45, 1.55), up = k(lt, 1.75, 2.2), back = k(lt, 2.15, 3.5);
        const x = lerp(0.78, 1.2, back), z = lerp(-0.86, -0.5, back);
        clerk.at(x, 0, z);
        const hold = { view: "b", armN: [80, -120, "hold", 1], armF: [40, -215, "rest", -1] };
        const out = { view: "b", armN: [215, -62, "hold", 1], armF: [20, -200, "rest", -1], lean: -0.16 };
        const free = { view: "b" };
        const pose = lt < 1.75 ? mix(hold, out, lay) : mix(out, free, up);
        const stepping = lt > 2.15 && lt < 3.5;
        clerk.set({ pose: stepping ? { ...pose, legs: "walk", phase: -back * 7.5, stride: 0.22 } : pose, face: {}, flip: 1, t });
        const held = clerk.handPos(c.camera, "N");
        const q = smooth(0.6, 1.65, lt);
        const p = L3([held.x - 0.12, held.y - 0.02, held.z - 0.14], LAY, q); p[1] += Math.sin(q * Math.PI) * 0.16;
        if (lt >= 1.65) put(file, LAY); else put(file, p);
        file.rotation.y = 0.3 * (1 - q);
      },
    };
  },
};

const WARD_DAY = {
  set: "district_ward", preset: "interior",
  build(c) {
    const dad = patient(c, 0.6, 0.92);
    const ma = c.actor("hm_ma", { res: 1.25 }), jhia = c.actor("hm_jhia", { res: 1.0 });
    // stool and footrest for the mother, a low stool for the child
    const wd = flat("#8a5528", 0.8);
    const stool = (x, h, z, w = 0.4) => { box(w, 0.05, 0.28, wd, x, h - 0.025, z, c.root); for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(0.022, 0.028, h - 0.04, wd, x + sx * (w / 2 - 0.04), (h - 0.04) / 2, z + sz * 0.1, c.root); };
    stool(0.63, 0.68, -0.98); stool(0.35, 0.33, -0.7, 0.3); stool(1.5, 0.36, -0.74);
    // the mattress runs on past the set's foot rail so the child's head has the bed under it
    box(0.78, 0.14, 0.92, flat("#f4f2ea", 0.9), 1.42, 0.56, -1.35, c.root); box(0.78, 0.035, 0.95, flat("#8fc9b4", 0.9), 1.42, 0.645, -1.35, c.root);
    box(0.78, 0.08, 0.98, flat("#e6ebee", 0.35, { metalness: 0.4 }), 1.42, 0.46, -1.35, c.root);
    for (const z of [-1.8, -0.9]) cyl(0.035, 0.035, 0.55, flat("#e6ebee", 0.35, { metalness: 0.4 }), 1.76, 0.28, z, c.root);
    // his forearm and hand lying on the blanket
    const skin = LOOKS.hm_bapa.skin, sleeve = LOOKS.hm_bapa.topC;
    const ink = (geo, col, x, y, z, rz = 0) => { const m = mesh(geo, col === skin ? PAPER : flat(col, 0.8), x, y, z, c.root, { rz }); const o = new THREE.Mesh(geo, INKED); o.scale.set(1.07, 1.12, 1.12); m.add(o); return m; };
    ink(new THREE.CapsuleGeometry(0.05, 0.2, 6, 14).rotateZ(Math.PI / 2), sleeve, -0.08, 0.975, -1.0, -0.02);
    ink(new THREE.CapsuleGeometry(0.037, 0.18, 6, 14).rotateZ(Math.PI / 2), skin, 0.16, 0.964, -0.95);
    ink(new THREE.SphereGeometry(0.056, 16, 12).scale(1.3, 0.55, 0.9), skin, 0.31, 0.96, -0.93);
    box(0.06, 0.012, 0.085, flat("#f6f1e2", 0.8), 0.13, 1.004, -0.95, c.root);
    const HIS = V(0.32, 0.99, -0.92), MZ = -0.72;
    return {
      cam: cam([-0.4, 2.2, 3.65], [0.27, 1.13, -1.0], [0.28, 2.02, 2.9], [0.38, 1.14, -0.98], 31),
      run(u, lt, t) {
        dad(t);
        // his hand, seen from where the camera is, so hers rests on it
        const cp = c.camera.position, f = (cp.z - MZ) / (cp.z - HIS.z);
        const goal = V(lerp(cp.x, HIS.x, f), lerp(cp.y, HIS.y, f), MZ);
        sitAt(ma, 0.63, 0.68, MZ);
        const un = ma.unit, L = ma.look, stroke = Math.sin(lt * 2.5);
        const fx = -(goal.x - ma.position.x) / un, fy = (goal.y - ma.position.y) / un;       // she faces screen-left
        const tx = fx + 0.3 * L.sw - 30 + 20 * stroke, ty = fy - (L.legL * 0.62 + L.torsoL - 34) + 6;
        ma.set({ pose: { legs: "sit", lean: 0.07, tilt: 0.13, headY: -8, armN: [tx, ty, "palm", 1], armF: [tx - 70, ty - 34, "rest", 1] }, face: talk(c, t, { mouth: "frown", brow: -1.0, lid: 0.52, lookY: 0.9, curve: -0.6 }), flip: -1, t });
        sitAt(jhia, 1.47, 0.36, -0.62);
        jhia.set({ pose: { legs: "sit", lean: 1.02, tilt: 0.55, headY: -24, armN: [205, -24, "rest", 1], armF: [180, -8, "rest", 1] }, face: FACE.asleep, flip: -1, t });
      },
    };
  },
};

const LANE_HOME = {
  set: "village_lane", preset: "night", fillI: 1.05,
  build(c) {
    // warm light behind the shutters of the houses along the lane
    const pane = new THREE.MeshBasicMaterial({ color: "#ffc766", toneMapped: false }), bar = flat("#4a2a16", 0.8);
    const lit = (g, x, y, z, w = 0.9, h = 0.8) => { mesh(new THREE.PlaneGeometry(w, h), pane, x, y, z, g, { cast: false }); for (const dx of [-0.22, 0, 0.22]) box(0.04, h, 0.02, bar, x + dx, y, z + 0.012, g); box(w, 0.04, 0.02, bar, x, y, z + 0.012, g); glow(g, x, y, z + 0.2, 1.7, "#ffb050", 0.4); };
    for (const [i, x, z] of [[2, -1.5, -8.8], [3, 7.6, -8.2]]) {
      const w = 6.4 + rnd(i, 3), g = group(c.root, x, 0, z, (rnd(i, 2) - 0.5) * 0.14);
      for (const s of [-1, 1]) lit(g, s * w * 0.31, 1.55, 2.42);
    }
    // a nearer cottage wall with a window, and his own door ahead
    const wall = flat("#c98f62", 0.95), thatch = flat("#9a7434", 1), wood = flat("#7a4a28", 0.8);
    const side = group(c.root, 0.4, 0, -3.5, -0.2);
    box(2.6, 2.2, 0.3, wall, 0, 1.1, -0.17, side); box(3.0, 0.2, 0.9, thatch, 0, 2.32, 0.1, side, { rx: 0.25 });
    lit(side, 0.2, 1.25, 0.0, 0.8, 0.7);
    const home = group(c.root, 5.2, 0, -1.75, -0.92);
    const DW = 1.0, DH = 1.85;
    box(1.0, 2.5, 0.22, wall, -DW / 2 - 0.5, 1.25, 0, home); box(1.1, 2.5, 0.22, wall, DW / 2 + 0.55, 1.25, 0, home); box(DW, 2.5 - DH, 0.22, wall, 0, (2.5 + DH) / 2, 0, home);
    box(3.5, 0.22, 1.1, thatch, 0.03, 2.62, 0.2, home, { rx: 0.22 });
    for (const s of [-1, 1]) box(0.09, DH, 0.28, wood, s * (DW / 2 + 0.02), DH / 2, 0, home);
    const warm = mesh(new THREE.PlaneGeometry(DW + 0.1, DH), new THREE.MeshBasicMaterial({ color: "#f0a84e", toneMapped: false }), 0, DH / 2, -0.34, home, { cast: false });
    const hinge = group(home, DW / 2, 0, -0.05);
    box(DW - 0.02, DH - 0.04, 0.07, wood, -DW / 2, DH / 2, 0, hinge);
    for (const y of [0.45, 1.35]) box(DW - 0.12, 0.07, 0.09, flat("#4a2a16", 0.8), -DW / 2, y, 0, hinge);
    lit(home, DW / 2 + 0.55, 1.3, 0.12, 0.6, 0.6);
    const spill = new THREE.PointLight("#ffbc62", 0, 7, 1.5); spill.position.set(0, 1.3, 0.55); home.add(spill);
    const man = c.actor("hm_vm1", { look: { ...LOOKS.hm_vm1, shawl: null, lower: "dhoti", height: 1.68 }, res: 1.0 });
    const child = c.actor("hm_jhia", { look: { ...LOOKS.hm_jhia, hair: "short", lash: false, bangle: null, lower: "shorts", height: 1.12 }, res: 1.0, phase: 3 });
    const door = V(0, 0, 0);
    const A = [-2.6, 0, 1.3], B = [2.7, 0, 0.35];
    return {
      cam: cam([-6.9, 2.1, 2.85], [-0.4, 1.0, -0.2], [-6.0, 1.98, 2.6], [2.6, 1.02, -0.85], 36),
      run(u, lt, t) {
        c.set.lights(1);
        const q = clamp(lt / c.dur), x = lerp(A[0], B[0], q), z = lerp(A[2], B[2], q);
        const dist = Math.hypot(B[0] - A[0], B[2] - A[2]) * q, ph = (dist / 0.62) * Math.PI;
        man.at(x, 0.055 * Math.abs(Math.sin(ph)), z);
        man.set({ pose: { view: "b", legs: "walk", phase: ph, stride: 0.34, tilt: 0.05 * Math.sin(ph), armN: [78 + 14 * Math.sin(ph), -188, "hold", 1, "pouch", 0.25 + 0.12 * Math.sin(ph)], armF: [44 + 16 * Math.sin(ph + 3.1), -222, "rest", -1] }, face: {}, flip: 1, t });
        const open = k(lt, 1.3, 2.35);
        hinge.rotation.y = -1.75 * open;
        spill.intensity = 7 * open;
        warm.visible = open > 0.02;
        const peek = k(lt, 2.0, 2.9);
        home.updateMatrixWorld();
        door.set(lerp(0.2, -0.08, peek), 0, lerp(-0.22, 0.12, peek)); home.localToWorld(door);
        child.at(door.x, 0, door.z);
        child.group.visible = open > 0.35;
        child.set({ pose: { lean: 0.2 * peek, tilt: 0.14 * peek, armN: [108, -96, "palm", 1] }, face: lt < 3.0 ? F.curious : { mouth: "smile", raise: 0.5, curve: 0.5 }, flip: lookTo(c, child, man.position), t });
      },
    };
  },
};

// ================================================================== cutaways on the ward bench: nobody speaks, the narration plays over them
const LISTEN = { mouth: "flat", brow: -0.9, raise: 0.5, pupil: 0.8, curve: -0.5 };      // mouth closed, listening
const LISTEN_DOWN = { mouth: "flat", brow: -0.8, lookY: 1, lid: 0.45, curve: -0.4 };
const NEIGH = { armN: [100, -190, "rest", 1], armF: [74, -92, "hold", 1, "cup", 0], farFront: true, tilt: 0.16 };      // the neighbour with one cup left in his far hand
function wardCut(cm, act) {
  return {
    set: "district_ward", preset: "interior", light: NIGHT_WARD, fillI: 0.95, tint: "#e6e4f4",
    build(c) {
      wardDoor(c);
      const dad = patient(c), { ma, sleep } = motherAndChild(c), pa = c.actor("hm_padosi", { res: 1.1 });
      return {
        cam: cm,
        run(u, lt, t) {
          c.set.windows("#101c3a"); dad(t); sleep(t);
          sitAt(ma, 1.02, SEAT, SITZ); pa.at(1.76, 0, 0.92);
          act({ ma, pa, lt, t });
        },
      };
    },
  };
}
// W1: both listen; the mother's eyes go to her sleeping husband's door
const W1 = wardCut(cam([3.4, 1.0, 4.3], [1.5, 1.12, 0.7], [2.9, 1.05, 3.9], [1.4, 1.15, 0.7], 30), ({ ma, pa, lt, t }) => {
  const look = k(lt, 0.6, 0.95);
  ma.set({ pose: { ...CUP, headY: 6 - 10 * look, tilt: -0.04 + 0.06 * look }, face: { ...LISTEN, lookY: -0.3 + 0.4 * look }, flip: look > 0.5 ? -1 : 1, t });
  pa.set({ pose: NEIGH, face: LISTEN, flip: -1, t });
});
// W2: close on the mother as she hears the number; her face drops
const W2 = wardCut(cam([2.4, 1.4, 3.5], [1.2, 1.3, 0.7], [1.95, 1.4, 3.1], [1.25, 1.32, 0.7], 32), ({ ma, pa, lt, t }) => {
  const hit = k(lt, 0.45, 0.85);
  ma.set({ pose: { ...CUP, tilt: 0.02 + 0.1 * hit, headY: 2 - 6 * hit, lean: 0.04 * hit }, face: hit > 0.5 ? { mouth: "flat", brow: -1.3, raise: 1.0, wide: true, pupil: 0.55, curve: -0.7 } : LISTEN, flip: 1, t });
  pa.set({ pose: NEIGH, face: LISTEN, flip: -1, t });
});
// W3: the neighbour shakes his head slowly: arrested is not proven
const W3 = wardCut(cam([3.1, 1.45, 3.3], [1.8, 1.3, 0.9], [2.7, 1.45, 3.0], [1.8, 1.32, 0.9], 28), ({ ma, pa, lt, t }) => {
  const sh = lt > 0.4 && lt < 1.4 ? Math.sin(clamp((lt - 0.4) / 1.0) * Math.PI * 2) : 0;
  pa.set({ pose: { ...NEIGH, tilt: 0.04 + 0.13 * sh }, face: { ...LISTEN, brow: -1 }, flip: -1, t });
  ma.set({ pose: CUP, face: LISTEN_DOWN, flip: 1, t });
});
// W4: low, along the bench: the mother looks down at her sleeping daughter, then up toward the door
const W4 = wardCut(cam([0.4, 1.1, 3.6], [1.0, 1.2, 0.7], [0.75, 1.15, 3.3], [1.05, 1.22, 0.7], 34), ({ ma, pa, lt, t }) => {
  const down = k(lt, 0.15, 0.5) * (1 - k(lt, 0.85, 1.2));
  ma.set({ pose: { ...CUP, tilt: 0.14 * down, headY: -12 * down, lean: 0.05 * down }, face: down > 0.4 ? LISTEN_DOWN : { ...LISTEN, lookX: -0.6 }, flip: lt > 0.9 ? -1 : 1, t });
  pa.set({ pose: NEIGH, face: LISTEN, flip: -1, t });
});
// W5: the neighbour spreads his hand, no answer; the mother looks down at the cup she has not touched
const W5 = wardCut(cam([1.0, 1.25, 4.2], [1.4, 1.15, 0.7], [1.6, 1.3, 3.7], [1.4, 1.15, 0.7], 32), ({ ma, pa, lt, t }) => {
  const sh = k(lt, 0.3, 0.7), dn = k(lt, 0.7, 1.1);
  pa.set({ pose: mix(NEIGH, { ...NEIGH, armN: [190, -70, "palm", 1], tilt: 0.0 }, sh), face: { ...LISTEN, brow: -1.1 }, flip: -1, t });
  ma.set({ pose: { ...CUP, tilt: 0.12 * dn, headY: -10 * dn }, face: dn > 0.4 ? LISTEN_DOWN : LISTEN, flip: 1, t });
});
// W6: the neighbour looks away; her hand tightens on the sleeping child
const W6 = wardCut(cam([2.8, 1.4, 4.4], [1.3, 1.2, 0.7], [2.3, 1.45, 4.0], [1.3, 1.22, 0.7], 30), ({ ma, pa, lt, t }) => {
  const away = k(lt, 0.3, 0.7);
  pa.set({ pose: { ...NEIGH, tilt: 0.16 - 0.3 * away }, face: LISTEN_DOWN, flip: away > 0.5 ? 1 : -1, t });
  ma.set({ pose: { ...CUP, lean: 0.05 * away, tilt: 0.1 * away }, face: LISTEN, flip: 1, t });
});
// W7: through the door: the mother looks at the bed where her husband sleeps
const W7 = wardCut(cam([2.4, 1.3, 3.8], [0.3, 1.05, -0.8], [1.9, 1.3, 3.3], [0.35, 1.05, -0.9], 32), ({ ma, pa, lt, t }) => {
  const turn = k(lt, 0.2, 0.55);
  ma.set({ pose: { ...CUP, headY: -4 * turn, tilt: 0.06 * turn }, face: { ...LISTEN, lookY: 0.2 }, flip: turn > 0.5 ? -1 : 1, t });
  pa.set({ pose: NEIGH, face: LISTEN_DOWN, flip: -1, t });
});

// ================================================================== the three places on the map (S402): lamps light, the single lamp travels the coast
const orbit = (t, d) => [[t[0] + d * 0.04, d * 0.79, t[2] + d * 0.61], t];
const MAPS = {
  set: "map_odisha",
  build(c) {
    const m = mapPieces(c);
    return {
      run(u, lt, t) {
        m.cuttack(t, 134 * smooth(0.2, 2.9, lt)); m.chikiti(t, 5 * smooth(6.6, 7.4, lt)); m.simulia(t, 38 * smooth(11.2, 12.2, lt));
        const qd = smooth(4.1, 6.9, lt), qu = smooth(8.9, 11.3, lt);
        m.lampG.visible = lt > 3.55;
        if (lt < 8.6) m.ride(m.down, qd, 1.2 + 4 * Math.sin(qd * Math.PI) + 3 * (1 - smooth(3.6, 4.2, lt)), t);
        else m.ride(m.up, qu, 1.2 + 6 * Math.sin(qu * Math.PI) + 5 * smooth(11.3, 11.8, lt), t);
        m.lineDown.userData.reveal(qd); m.lineUp.userData.reveal(qu);
      },
    };
  },
};
const mapCam = (f) => (c) => { const s = c.set, C = s.ll(PLACE.cuttack), K = s.ll(PLACE.chikiti), S = s.ll(PLACE.simulia); return f({ s, C, K, S }); };
const MAP_CAMS = [
  [1, mapCam(({ s }) => { const a = mapView(s, 172, 1), b = mapView(s, 156, 3); return cam(a[0], a[1], b[0], b[1], 36); })],
  [3, mapCam(({ C, K }) => { const a = orbit([C.x + 2, 0, C.z + 2], 80), b = orbit([K.x + 9, 0, K.z - 8], 72); return cam(a[0], a[1], b[0], b[1], 36); })],
  [5, mapCam(({ C, K, S }) => { const a = orbit([K.x + 14, 0, K.z - 14], 120), b = orbit([S.x - 6, 0, S.z + 8], 100); return cam(a[0], a[1], b[0], b[1], 36); })],
  [6, mapCam(({ S }) => { const a = orbit([S.x - 1, 0, S.z - 2.5], 82), b = orbit([S.x - 1, 0, S.z - 2.8], 66); return cam(a[0], a[1], b[0], b[1], 36); })],
];

export default {
  // ---------------------------------------------------------------- part 2 card: tyre marks into the forest
  S300_1: {
    set: "forest_track", preset: "dusk",
    build(c) {
      scatterTrees(c.root, 170, (i, r) => { const x = 16 + r(1) * 24, z = -9 + r(2) * 20; return x < 24 && Math.abs(z) < 2.0 ? null : [x, z]; }, () => 0, ["mango", "peepal", "island"], [5, 10], 61);
      tyreMarks(c.root, [[-10, 0.1], [-2, 0.25], [6, -0.15], [13, 0.2], [24, -0.1]]);
      const n = 60, geo = new THREE.CircleGeometry(0.11, 5).scale(1, 0.6, 1);
      const im = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.8, emissive: "#3a1c08" }), n);
      const col = new THREE.Color();
      for (let i = 0; i < n; i++) im.setColorAt(i, col.set(["#c8782a", "#e0a63a", "#9a5424"][i % 3]));
      im.frustumCulled = false; c.root.add(im);
      const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
      const wrap = group(c.root, 7, 0, 0, Math.PI / 2);                          // mist crosses the track
      mist(wrap, 14, { at: [0, 0.15, 0], box: [15, 0.4, 11], w: 3.6, h: 0.85, color: "#ffdcc0", opacity: 0.34, speed: 1.5, seed: 131 });
      return {
        cam: cam([-6.4, 3.5, 1.8], [3.5, 0.1, -0.1], [-4.4, 2.9, 1.3], [5.8, 0.25, -0.1], 38),
        run(u, lt, t) {
          c.set.truck.visible = false;
          for (let i = 0; i < n; i++) {
            const sp = 1.5 + rnd(i, 7) * 1.8, x = -4 + ((rnd(i, 8) * 17 + t * sp) % 17);
            const z = (i % 2 ? 0.58 : -0.58) + (rnd(i, 9) - 0.5) * 0.75 + 0.16 * Math.sin(t * 2.2 + i);
            p.set(x, 0.07 + Math.abs(Math.sin(t * (3 + rnd(i, 10) * 3) + i)) * (0.04 + rnd(i, 11) * 0.34), z);
            q.setFromEuler(e.set(-1.3 + Math.sin(t * sp * 3 + i) * 0.9, i + t * sp * 1.7, t * sp * 2.4 + i));
            im.setMatrixAt(i, M.compose(p, q, one));
          }
          im.instanceMatrix.needsUpdate = true;
        },
      };
    },
  },

  // ---------------------------------------------------------------- "how did this poison reach our village?"
  S301_1: {
    set: "district_ward", preset: "interior", light: NIGHT_WARD, fillI: 0.95, tint: "#e6e4f4",
    build(c) {
      wardDoor(c);
      const dad = patient(c), { ma, sleep } = motherAndChild(c), pa = c.actor("hm_padosi", { res: 1.1 });
      return {
        cam: cam([0.05, 1.55, 5.45], [0.7, 1.14, 0.5], [0.5, 1.4, 4.65], [0.98, 1.13, 0.6], 31),
        run(u, lt, t) {
          c.set.windows("#101c3a"); dad(t); sleep(t);
          const reach = k(lt, 1.9, 2.55), got = lt >= 2.58, draw = k(lt, 2.65, 3.35);
          const ask = { legs: "sit", headY: 8, tilt: -0.08, armN: [124, -150, "rest", 1], armF: [130, -142, "rest", 1] };
          const out = { legs: "sit", headY: 6, armN: [232, 14, "open", 1], armF: [130, -142, "rest", 1] };
          const hold = { ...out, armN: [232, 14, "hold", 1, "cup", 0] };
          sitAt(ma, 1.02, SEAT, SITZ);
          ma.set({ pose: got ? mix(hold, CUP, draw) : mix(ask, out, reach), face: talk(c, t, lt < 3.0 ? { mouth: "flat", brow: -0.9, raise: 0.8, lookY: -0.7, curve: -0.4 } : F.sad), flip: 1, t });
          const two = { armN: [158, -96, "hold", 1, "cup", 0], armF: [74, -92, "hold", 1, "cup", 0], farFront: true };
          const give = { armN: [222, -84, "hold", 1, "cup", 0], armF: [74, -92, "hold", 1, "cup", 0], farFront: true, lean: 0.05, tilt: 0.06 };
          const after = { armN: [100, -190, "rest", 1], armF: [74, -92, "hold", 1, "cup", 0], farFront: true, tilt: 0.16 };
          pa.at(1.76, 0, 0.92);
          pa.set({ pose: got ? mix({ ...give, armN: [222, -84, "open", 1] }, after, draw) : mix(two, give, reach), face: lt < 2.7 ? WORRY : F.down, flip: -1, t });
        },
      };
    },
  },

  // ---------------------------------------------------------------- the investigation table: map, pins, thread, a file added (the ward bench between)
  ...cuts("S302", TABLE_MAP, [
    [1, cam([-0.55, 2.2, 2.77], [0.05, 0.9, 1.7], [-0.25, 2.0, 2.57], [0.1, 0.9, 1.7], 36)],
    [3, cam([0.5, 1.5, 2.34], [0.0, 0.9, 1.7], [0.25, 1.4, 2.2], [0.0, 0.92, 1.7], 34)],
  ]),
  S302_2: W1,

  // ---------------------------------------------------------------- symbolic: a covered goods truck drives away into the night (front to back)
  ...cuts("S303", TRUCK_DRIVE, [
    [1, cam([-10, 1.9, 3.3], [-4.0, 1.0, -0.4], [-5.5, 1.6, 2.6], [8.0, 1.1, -0.1], 36)],
    [3, cam([7.5, 1.35, 2.7], [21, 1.1, -0.1], [11.5, 1.3, 2.2], [38, 1.2, 0.1], 36)],
  ]),
  S303_2: W2,

  // ---------------------------------------------------------------- symbolic: mist closes over the tracks, then the fifteenth folder and the tape
  S304_1: {
    set: "forest_track", preset: "night", fillI: 0.9,
    build(c) {
      tyreMarks(c.root, [[7.5, 9], [7.7, 3], [8.3, -1], [9.2, -5], [9.0, -10], [8.0, -17]], { w: 0.36 });
      trunk(c.root, 6.3, 0, -5.4, 6.5, 0.24, 7); trunk(c.root, 11.5, 0, -6.2, 6, 0.26, 8); trunk(c.root, 10.6, 0, -11, 7, 0.22, 9); trunk(c.root, 6.4, 0, -12, 7, 0.2, 10);
      const boughs = [bough(c.root, 5.9, 3.55, 0.2, 11, 1.15), bough(c.root, 10.7, 3.45, 0.0, 23, 1.2), bough(c.root, 7.2, 4.0, -3.6, 31, 1.3)];
      const roll = banks(c, 34, (i, lt) => {
        const side = i % 2 ? 1 : -1, z = 2.6 - (i / 34) * 13 + (rnd(i, 3) - 0.5) * 1.4;
        const cx = z > -1 ? 7.9 : 8.9, come = smooth(rnd(i, 5) * 1.1, 3.2 + rnd(i, 6) * 1.6, lt);
        const x = lerp(cx + side * (4.2 + rnd(i, 7) * 2.4), cx + side * rnd(i, 8) * 1.7, come);
        return [x + side * -0.12 * lt, 0.22 + rnd(i, 9) * 0.22, z, 3.0 + rnd(i, 10) * 1.6, 0.8 + rnd(i, 11) * 0.5, 0.08 + 0.16 * come];
      });
      const moon = new THREE.PointLight("#a8c4ff", 9, 9, 1.4); moon.position.set(8.5, 3.6, 0.5); c.root.add(moon);
      return {
        cam: cam([7.8, 2.65, 6.6], [8.4, 0.65, -1.6], [8.1, 2.05, 4.4], [8.7, 0.8, -3.6], 40),
        run(u, lt, t) {
          c.set.truck.visible = false;
          roll(lt * 1.5);
          boughs.forEach((b, i) => { b.rotation.z = 0.1 * Math.sin(t * 1.5 + i * 2.1) + 0.04 * Math.sin(t * 3.7 + i); b.rotation.x = 0.07 * Math.sin(t * 1.1 + i); });
        },
      };
    },
  },
  S304_2: W3,
  ...cuts("S304", FOLDERS, [
    [3, cam([-1.45, 1.6, 2.83], [-0.4, 1.07, 1.55], [-1.0, 1.55, 2.8], [-0.4, 1.08, 1.55], 36)],
    [4, cam([0.2, 1.75, 2.3], [-0.4, 1.35, 1.62], [0.0, 1.62, 2.1], [-0.4, 1.37, 1.62], 34)],
  ], { from: (T) => T * 0.41 }),

  // ---------------------------------------------------------------- "so much liquor came: did no one see?"
  S305_1: {
    set: "district_ward", preset: "interior", light: NIGHT_WARD, fillI: 0.95, tint: "#e6e4f4",
    build(c) {
      wardDoor(c);
      const dad = patient(c), { ma, sleep } = motherAndChild(c), pa = c.actor("hm_padosi", { res: 1.1 });
      return {
        cam: cam([-0.5, 2.15, 4.95], [0.55, 1.03, 0.4], [0.3, 1.95, 4.25], [0.68, 1.04, 0.45], 29),
        run(u, lt, t) {
          c.set.windows("#101c3a"); dad(t); sleep(t);
          const down = k(lt, 2.7, 3.4);
          const up = { ...CUP, headY: 4, tilt: -0.04 }, low = { ...CUP, armN: [150, -104, "hold", 1, "cup", 0], armF: [66, -116, "hold", 1], tilt: 0.2, headY: -14, lean: 0.07 };
          sitAt(ma, 1.02, SEAT, SITZ);
          ma.set({ pose: mix(up, low, down), face: talk(c, t, lt < 2.9 ? { ...F.sad, lookY: -0.2, lid: 0.25 } : F.down), flip: 1, t });
          const lift = k(lt, 0.9, 1.6), rub = lt > 1.6 ? Math.sin((lt - 1.6) * 5.5) : 0;
          const rest = { armN: [90, -170, "rest", 1], armF: [100, -110, "hold", 1, "cup", 0], farFront: false };
          const brow = { armN: [104 + 24 * rub, 204 + 4 * rub, "palm", 1], armF: [100, -110, "hold", 1, "cup", 0], farFront: false, tilt: 0.12 };
          pa.at(1.78, 0, 0.92);
          pa.set({ pose: mix(rest, brow, lift), face: lt < 1.4 ? WORRY : { ...F.down, brow: -0.8 }, flip: -1, t });
        },
      };
    },
  },

  // ---------------------------------------------------------------- suspensions: desk plates turned down, the ward bench, eleven order sheets and the stamp
  ...cuts("S306", DESKS, [[1, cam([-2.9, 1.6, 2.5], [-1.9, 0.66, 1.18], [1.6, 1.6, 2.5], [2.6, 0.66, 1.18], 36)]]),
  S306_2: W4,
  ...cuts("S306", TRAY, [[3, cam([3.44, 2.04, 2.68], [3.15, 0.9, 1.75], [3.0, 2.1, 2.46], [3.12, 0.9, 1.73], 36)]], { from: (T) => T * 0.52 }),

  // ---------------------------------------------------------------- where the methanol went in: not yet known
  ...cuts("S307", FORK, [
    [1, cam([-8.2, 73.0, -0.5], [3.0, 70.35, 0], [-7.2, 72.8, -0.3], [3.6, 70.4, 0], 42)],
    [3, cam([-5.6, 71.0, 3.8], [3.8, 70.3, 0], [-4.6, 71.0, 3.0], [4.5, 70.45, 0], 40)],
  ]),
  S307_2: W5,

  // ---------------------------------------------------------------- the commission: bundles carried to the empty chair, then three months on the wall
  ...cuts("S308", CLERK_BUNDLES, [
    [1, cam([-1.7, 2.15, 3.45], [0.7, 1.14, -1.5], [-1.4, 2.05, 3.1], [0.7, 1.18, -1.5], 39)],
    [2, cam([-0.4, 1.75, 1.4], [0.66, 1.15, -1.5], [0.0, 1.6, 1.1], [0.66, 1.2, -1.55], 40)],
  ]),
  S308_3: CAL_FILE,

  // ---------------------------------------------------------------- "how many lives have gone?"
  S309_1: {
    set: "district_ward", preset: "interior", light: NIGHT_WARD, fillI: 0.95, tint: "#e6e4f4",
    build(c) {
      wardDoor(c);
      const dad = patient(c), { ma, sleep } = motherAndChild(c), pa = c.actor("hm_padosi", { res: 1.3 });
      return {
        cam: cam([2.9, 1.5, 5.05], [1.3, 1.0, 0.6], [2.45, 1.38, 4.3], [1.45, 1.02, 0.7], 29),
        run(u, lt, t) {
          c.set.windows("#101c3a"); dad(t); sleep(t);
          // he taps the folded newspaper on his knee as he asks
          const tapAt = [0.45, 0.95, 2.75, 3.2];
          const tap = tapAt.reduce((v, t0) => Math.max(v, Math.sin(clamp((lt - t0) / 0.34) * Math.PI)), 0);
          const paper = [162, -168, "hold", 1, "paper", 1.35];
          const own = k(lt, 2.2, 2.7) * (1 - k(lt, 3.6, 4.1));
          sitAt(pa, 1.95, SEAT, SITZ);
          pa.set({ pose: { legs: "sit", armN: [196, -142 + 58 * (1 - tap), "point", 1], armF: paper, farFront: true, tilt: 0.04 + 0.1 * own, lean: 0.05 },
            face: talk(c, t, own > 0.5 ? { mouth: "flat", brow: -0.8, lookY: 0.8, lid: 0.35, curve: -0.4 } : { mouth: "flat", brow: -0.5, asym: -1.0, raise: 0.5, curve: -0.3 }), flip: -1, t });
          sitAt(ma, 1.02, SEAT, SITZ);
          ma.set({ pose: { ...CUP, tilt: 0.14 * k(lt, 3.4, 4.0), headY: -10 * k(lt, 3.4, 4.0) }, face: lt < 3.4 ? F.sad : F.down, flip: 1, t });
        },
      };
    },
  },

  // ---------------------------------------------------------------- part 3 card: a clerk slides one more bundle onto the old shelf
  S400_1: {
    set: "inquiry_room", light: CLOSE, fillI: 0.5,
    build(c) {
      recordShelf(c);
      const dust = specks(c, 130, { at: [SHELF.x - 0.2, 1.95, SHELF.z + 0.5], boxSize: [1.9, 1.3, 0.55], size: 0.019, seed: 11, opacity: 0.85 });
      const add = bundle(c.root, 0, 0, 0, 91, { n: 3, cols: ["#b9ad8e", "#a89e86", "#c2b8a0"], tape: "#8e3a36", dust: 1 });
      const poof = puff(c, 30, { at: [SHELF.x + SHELF.gap, SHELF.top + 0.01, SHELF.z + 0.15], t0: 1.85, spread: 0.3, size: 0.07 });
      const clerk = c.actor("hm_vm1", { look: clerkLook(), res: 1.0 });
      const GAP = [SHELF.x + SHELF.gap, SHELF.top, SHELF.z];
      return {
        cam: cam([7.35, 2.0, 0.7], [6.0, 1.62, -3.1], [6.95, 1.95, 0.25], [6.1, 1.64, -3.1], 38),
        run(u, lt, t) {
          dust(t); poof(lt);
          clerk.at(5.88, 0, -2.7);                                  // beside the gap, facing the shelf, back to the camera
          const up = k(lt, 0.35, 1.45), away = k(lt, 2.3, 3.0);
          const carry = { view: "b", armN: [80, -120, "hold", 1], armF: [40, -215, "rest", -1] }, reach = { view: "b", armN: [95, 205, "hold", 1], armF: [20, -200, "rest", -1], lean: 0.02 };
          clerk.set({ pose: mix(mix(carry, reach, up), carry, away), face: {}, flip: -1, t });
          const held = clerk.handPos(c.camera, "N");
          const q = smooth(0.35, 2.25, lt);
          const p = L3([held.x - 0.1, held.y - 0.02, held.z - 0.12], GAP, q);
          put(add, lt < 2.25 ? p : GAP);
        },
      };
    },
  },

  // ---------------------------------------------------------------- the written reply; the years run backward; then the 231 lamps
  ...cuts("S401", REPLY, [
    [1, cam([4.95, 2.22, -0.8], [6.16, 1.18, -2.95], [5.42, 2.1, -1.08], [6.2, 1.19, -2.95], 40)],
    [2, cam([5.7, 1.65, -2.1], [6.45, 1.05, -2.97], [6.0, 1.55, -2.25], [6.55, 1.07, -2.97], 36)],
  ]),
  ...cuts("S401", LANE_LAMPS, [
    [3, cam([-14.6, 2.2, 0.35], [-5.5, 0.35, 0], [-16.8, 3.4, 0.6], [-5.5, 0.2, 0], 40)],
    [4, cam([-10.2, 0.9, 0.2], [0, 0.35, 0], [-6.6, 0.85, 0.15], [4, 0.3, 0], 38)],
  ], { from: (T) => T * 0.5 }),

  // ---------------------------------------------------------------- the three places on the map, the ward bench listening between
  ...cuts("S402", MAPS, MAP_CAMS),
  S402_2: W6,
  S402_4: W7,

  // ---------------------------------------------------------------- "why does this liquor not stop?"
  S403_1: {
    set: "village_lane", preset: "day",
    build(c) {
      const X = -2.2;
      const pa = c.actor("hm_padosi", { res: 1.3 });
      const folk = [["hm_vm1", -1.7, 0.1], ["hm_vw1", -1.0, -0.62], ["hm_vm2", 0.72, -0.72], ["hm_vw3", 1.38, 0.05], ["hm_vm3", 2.12, -0.55]]
        .map(([id, dx, z], i) => ({ a: c.actor(id, { res: 0.95 }), x: X + dx, z, i }));
      // who each one turns to when they look at one another
      const PAIR = [1, 0, 3, 2, 3];
      return {
        cam: cam([X - 1.55, 1.85, 6.25], [X + 0.12, 1.12, 0.15], [X + 1.15, 1.7, 5.55], [X + 0.1, 1.15, 0.15], 32),
        run(u, lt, t) {
          const open = k(lt, 0.25, 0.9);
          const paper = [150, -128, "hold", 1, "paper", 0.12];
          pa.at(X - 0.02, 0, 0.72);
          pa.set({ pose: mix({ armF: paper, armN: [60, -190, "rest", 1], farFront: true }, { armF: paper, armN: [208, -26, "open", 1], farFront: true, tilt: -0.06 }, open),
            face: talk(c, t, { mouth: "flat", brow: -0.6, asym: -1.1, raise: 0.7, curve: -0.3 }), flip: lt < 1.9 ? -1 : 1, t });
          folk.forEach(({ a, x, z, i }) => {
            a.at(x, 0, z);
            const look = lt > 1.7 + (i % 3) * 0.18, down = lt > 2.95 + (i % 2) * 0.28;
            const other = folk[PAIR[i]];
            const toSpeaker = lookTo(c, a, pa.position), toOther = lookTo(c, a, [other.x, 0, other.z]);
            const dk = k(lt, 2.95 + (i % 2) * 0.28, 3.4 + (i % 2) * 0.28);
            a.set({ pose: mix(i === 1 ? { armN: [100, -50, "palm", 1] } : i === 3 ? { armN: [128, 20, "fist", 1] } : {}, { tilt: 0.17, headY: -16, lean: 0.06 }, dk), face: down ? F.down : look ? WORRY : { mouth: "flat", brow: -0.8, raise: 0.4, curve: -0.3 }, flip: look && !down ? toOther : toSpeaker, t });
          });
        },
      };
    },
  },

  // ---------------------------------------------------------------- one new file on the dusty stack, a fresh file before the empty chair
  ...cuts("S407", SHELF_FILE, [
    [1, cam([7.35, 2.9, -1.75], [6.14, 1.9, -3.22], [6.92, 2.66, -2.05], [6.24, 1.93, -3.24], 40)],
    [2, cam([7.1, 2.75, -2.05], [6.22, 1.93, -3.22], [6.85, 2.55, -2.35], [6.28, 1.95, -3.24], 32)],
  ], { span: (T) => T * 0.5 }),
  ...cuts("S407", CLERK_FILE, [
    [3, cam([-1.35, 1.9, 3.3], [0.2, 1.6, -2.3], [-1.0, 1.95, 2.4], [0.2, 1.45, -2.25], 42)],
    [4, cam([0.3, 1.55, 1.0], [0.3, 1.3, -2.1], [0.6, 1.5, 0.7], [0.8, 1.25, -1.7], 40)],
  ], { from: (T) => T * 0.5, span: (T) => T * 0.5 }),

  // ---------------------------------------------------------------- "the report may come; he is on the bed today" (two angles of one take)
  ...splitShots("S406", WARD_DAY, [
    cam([-0.4, 2.2, 3.65], [0.27, 1.13, -1.0], [-0.1, 2.1, 3.3], [0.32, 1.13, -1.0], 31),
    cam([0.9, 1.65, 2.6], [0.5, 1.1, -0.9], [0.75, 1.5, 2.2], [0.45, 1.1, -0.9], 30),
  ]),

  // ---------------------------------------------------------------- three months of leaves still to turn
  S408_1: {
    set: "inquiry_room", light: { sunI: 1.0, hemiI: 0.85, sun: "#ffc48a" }, fillI: 0.85,
    build(c) {
      const cal = calendar(c.root, 1.9, 2.5, -3.43, { w: 1.12, h: 1.32, pages: MONTHS, step: -0.001 });
      // the unturned months show as a wad of leaves below the top one
      for (let i = 1; i < 4; i++) box(1.12 - i * 0.012, 0.022, 0.008, flat(i % 2 ? "#f4efe0" : "#d9d0ba", 0.95), 1.9, 2.5 - 0.66 - i * 0.026, -3.4 - i * 0.002, c.root);
      const air = specks(c, 60, { at: [2.3, 2.3, -2.9], boxSize: [2.2, 1.4, 0.7], size: 0.016, seed: 51, drift: 4, opacity: 0.6 });
      return {
        cam: cam([3.95, 2.25, -1.05], [1.98, 2.36, -3.42], [3.35, 2.15, -1.2], [1.9, 2.34, -3.42], 36),
        run(u, lt, t) {
          air(t);
          // the fan's breeze lifts the loose edges; nothing turns over
          const gust = Math.pow(Math.max(0, Math.sin(lt * 3.4 + 0.7)), 1.4), ripple = 0.5 + 0.5 * Math.sin(lt * 11);
          [0.17, 0.095, 0.038].forEach((a, i) => cal.userData.flip(i, a * gust + (3 - i) * 0.004 * ripple));
          cal.userData.flip(3, 0);
        },
      };
    },
  },

  // ---------------------------------------------------------------- tonight, in any village
  ...cuts("S408", LANE_HOME, [
    [2, cam([-6.9, 2.1, 2.85], [-1.0, 1.0, 0.0], [-6.2, 2.0, 2.7], [0.6, 1.02, -0.3], 36)],
    [3, cam([-1.2, 1.5, 2.4], [2.8, 1.05, -0.6], [0.6, 1.4, 2.0], [3.3, 1.05, -1.0], 34)],
  ], { from: (T) => T * 0.34 }),
};
