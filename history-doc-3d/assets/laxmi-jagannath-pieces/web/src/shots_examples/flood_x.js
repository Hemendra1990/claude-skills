// Helpers for the flood shots (pralaya_flood storm and milk ocean, scribe_veranda workshop). Named exports only.
import * as THREE from "three";
import { LOOKS } from "../cast/looks.js";
import { mesh, box, cyl, flat, pbr, glow, rnd, clamp, lerp, smooth } from "../world/kit.js";
import { lordUnit, lordHip, LORD_LOOK, swellAt } from "../sets/pralaya_flood.js";
export { swellAt };

const TAU = Math.PI * 2;

// lightning: strikes = [[time, strength], ...], each decays in about 0.45 s with a flicker. Pure function of lt.
export function lightning(lt, strikes) {
  let f = 0;
  for (const [t0, s] of strikes) {
    const d = lt - t0; if (d < 0) continue;
    f = Math.max(f, s * Math.exp(-d * 5.2) * (0.72 + 0.28 * Math.sin(d * 55)) * (d < 0.05 ? d / 0.05 : 1));
  }
  return clamp(f);
}

// a card actor whose tint is chosen by us each frame (the engine would give every card the scene tint)
export function tintBy(actor, fn) {
  const orig = actor.face.bind(actor);
  actor.face = (camera) => orig(camera, fn());
  return actor;
}
export const rgb = (r, g, b) => new THREE.Color().setRGB(r, g, b);

// a big open lotus seen from slightly above: nested petals around a seed pad; Lakshmi sits in it. Origin = pad centre. userData.glow(k)
export function lotusSeat(parent, R = 1) {
  const g = new THREE.Group(); parent.add(g);
  const petal = (len, wid, bend) => {
    const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.bezierCurveTo(wid * 0.9, len * 0.18, wid * 0.8, len * 0.7, 0, len); sh.bezierCurveTo(-wid * 0.8, len * 0.7, -wid * 0.9, len * 0.18, 0, 0);
    const geo = new THREE.ShapeGeometry(sh, 10), p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setZ(i, bend * y * y / len); }
    geo.computeVertexNormals(); return geo;
  };
  const mats = [0, 1, 2].map((i) => new THREE.MeshStandardMaterial({ color: ["#ff93bd", "#ffb2cf", "#ffd98a"][i], emissive: ["#ff3c86", "#ff6a9c", "#ffb030"][i], emissiveIntensity: 0.75, roughness: 0.5, side: THREE.DoubleSide }));
  const rings = [[11, 1.0 * R, 0.5 * R, 0.78, 0], [9, 0.92 * R, 0.45 * R, 0.5, 0.2], [7, 0.74 * R, 0.36 * R, 0.25, 0.5]];
  rings.forEach(([n, len, wid, tilt, shift], r) => {
    for (let i = 0; i < n; i++) {
      const a = (i / n + shift / n) * TAU, m = new THREE.Mesh(petal(len, wid, -0.35), mats[Math.min(r, 2)]);
      const pivot = new THREE.Group(); pivot.rotation.y = a; pivot.position.y = -0.62 * R + r * 0.05 * R; pivot.add(m);
      m.rotation.x = -tilt; m.position.z = 0.04 * R; g.add(pivot);
    }
  });
  // seed pad she sits on: a gold disc with a little ring of stamens
  const pad = mesh(new THREE.CylinderGeometry(0.58 * R, 0.5 * R, 0.1 * R, 28), new THREE.MeshStandardMaterial({ color: "#ffcf5e", emissive: "#ff9a1c", emissiveIntensity: 0.9, roughness: 0.4 }), 0, -0.05 * R, 0, g, { cast: false });
  void pad;
  const halo = glow(g, 0, 0.2 * R, -0.5, 4.2 * R, "#ffb860", 0.8);
  g.userData.glow = (k) => { halo.material.opacity = 0.85 * k; mats.forEach((m, i) => (m.emissiveIntensity = (0.55 + 0.4 * k) * (1 - i * 0.05))); };
  return g;
}

// the storm picture: the Lord seated on his boulder with Lakshmi on her lotus at his chest. Returns a controller; call .update() in run().
export function stormFigures(c, { lordPose = {}, lakPose = {}, lordFace = null, lakFace = null, view = "q", flip = 1, lordScale = null } = {}) {
  const A = c.set.anchors.stormLord, s = lordScale ?? A.s, unit = lordUnit(s);
  const look = { ...LOOKS.nilamadhava, pedestal: null };
  const lord = c.actor("nilamadhava", { look, scale: s, res: 1.0, shadow: false });
  const LAKS = 2.1, lak = c.actor("lakshmi", { scale: LAKS, res: 0.9, shadow: false });
  const lotusR = 0.62 * LAKS, lotus = lotusSeat(c.root, lotusR);
  const glint = glow(c.root, 0, 0, 0, 0.1, "#dbe6ff", 0);
  const tmpA = new THREE.Vector3(), cloth = windCloth(c.root, { len: 1.3, wid: 0.3 });
  let FL = 0;
  tintBy(lord, () => { const b = 0.19 + 0.8 * Math.pow(FL, 0.8); return rgb(b * 0.85, b * 0.95, b * 1.15); });
  tintBy(lak, () => { const b = 1.05 + 0.35 * FL; return rgb(b, b * 0.93, b * 0.80); });
  const lakUnit = (look2) => (look2.height / (look2.legL + look2.torsoL + 26 + look2.hh * 0.95)) * LAKS;
  const lk = lakUnit(lak.look), lakHip = lak.look.legL * 0.62 * lk;
  const V = THREE.Vector3;
  return {
    lord, lak, lotus, A, unit,
    // point on the Lord's card: dx, dy in card units (forward of his centre line, up from his feet)
    point(cam, dx, dy, out = new V()) {
      const p = lord.group.position, a = Math.atan2(cam.position.x - p.x, cam.position.z - p.z);
      return out.set(p.x + Math.cos(a) * dx * unit * lord.flip, p.y + dy * unit, p.z - Math.sin(a) * dx * unit * lord.flip);
    },
    update(t, flash, lt = 0) {
      FL = flash;
      const cam = c.camera, p = lord.group.position;
      lord.at(A.x, A.feetY, A.z + 2.0);
      lord.set({ pose: { legs: "sit", armF: [170, -125, "palm", 1], view, ...lordPose }, face: lordFace || { mouth: "smile", lid: 0.4, raise: 0.2 }, flip, t });
      // lotus at his chest, a little toward the camera and to the side Lakshmi sits (his left)
      const a = Math.atan2(cam.position.x - p.x, cam.position.z - p.z), tx = Math.sin(a), tz = Math.cos(a), rx = Math.cos(a), rz = -Math.sin(a);
      // the far hand is held open at chest height; the lotus rests on that palm, a little toward the camera
      const hx = (LORD_LOOK.sw ?? 190) * 0.34 + 170, hy = LORD_LOOK.legL * 0.62 + LORD_LOOK.torsoL - 30 - 125;   // card units: forward of the centre line, up from the feet
      const lx = p.x + rx * flip * hx * unit + tx * 0.9, lz = p.z + rz * flip * hx * unit + tz * 0.9, ly = A.feetY + hy * unit + 0.62 * lotusR + 0.1;
      lotus.position.set(lx, ly, lz);
      lak.at(0, 0, 0); lak.at(lx + tx * 0.1, ly - lakHip + 0.02, lz + tz * 0.1);
      lak.set({ pose: { legs: "sit", ...lakPose }, face: lakFace || { mouth: "smile", lid: 0.1 }, flip: -flip, t });
      cloth.update(t, tmpA.set(lak.group.position.x - tx * 0.1, lak.group.position.y + (lak.look.legL * 0.62 + lak.look.torsoL * 0.92) * lk, lak.group.position.z - tz * 0.1), flash);
      lotus.userData.glow(0.8 + 0.2 * Math.sin(t * 2.1) + 0.15 * flash);
      c.set.lotusLight(lx - tx * 0.6, ly + 1.2, lz - tz * 0.6, 0.8 + 0.25 * flash);
      // glint on the discus in the Lord's far hand, bright in a flash
      this.point(cam, 215, 520, glint.position); glint.position.addScaledVector(tmpA.set(tx, 0, tz), 0.6); glint.scale.setScalar(0.4 + 3.2 * flash); glint.material.opacity = Math.pow(flash, 1.4) * 0.95;
    },
  };
}

// a gold cloth end streaming from a point in the wind (blowing toward -x). Call .update(t, anchor Vector3, flash)
export function windCloth(parent, { len = 2.4, wid = 0.55, color = "#ffc933" } = {}) {
  const NX = 18, NY = 3, geo = new THREE.PlaneGeometry(len, wid, NX, NY).translate(len / 2, 0, 0);
  const mat = new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide, toneMapped: false });
  const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; parent.add(m);
  const base = geo.attributes.position.array.slice();
  return {
    mesh: m,
    update(t, at, flash = 0) {
      const p = geo.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const x = base[i * 3], y = base[i * 3 + 1], k = x / len;
        p.setXYZ(i, -x * 0.96, y + Math.sin(t * 7 - x * 3.2) * 0.17 * k - 0.1 * k, Math.sin(t * 6 - x * 2.5 + y * 3) * 0.2 * k);
      }
      p.needsUpdate = true; m.position.copy(at); mat.color.set(color).multiplyScalar(1 + 0.3 * flash);
    },
  };
}

// a banyan leaf (the size of a boat) with the glowing baby lying on it, toe to mouth. update(t, glowK) rocks it gently.
export function leafBaby(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g);
  const rock = new THREE.Group(); g.add(rock);
  const L = 4.2 * s, W = 2.3 * s;
  const sh = new THREE.Shape(); sh.moveTo(0, -L / 2); sh.bezierCurveTo(W * 0.62, -L * 0.36, W * 0.58, L * 0.18, 0, L / 2); sh.bezierCurveTo(-W * 0.58, L * 0.18, -W * 0.62, -L * 0.36, 0, -L / 2);
  const lg = new THREE.ShapeGeometry(sh, 14), lp = lg.attributes.position;
  for (let i = 0; i < lp.count; i++) { const x = lp.getX(i), y = lp.getY(i); lp.setZ(i, (x * x) / (W * 3) + 0.02 * Math.cos(y * 2) * 0.2); }
  lg.computeVertexNormals();
  const leafMat = new THREE.MeshStandardMaterial({ color: "#2f8a3a", emissive: "#0c3a14", emissiveIntensity: 0.7, roughness: 0.4, side: THREE.DoubleSide });
  const leaf = new THREE.Mesh(lg, leafMat); leaf.rotation.x = -Math.PI / 2; rock.add(leaf);
  const vein = new THREE.Mesh(new THREE.PlaneGeometry(0.06 * s, L * 0.95), new THREE.MeshBasicMaterial({ color: "#a8e07a", toneMapped: false })); vein.rotation.x = -Math.PI / 2; vein.position.y = 0.025; rock.add(vein);
  const skin = new THREE.MeshStandardMaterial({ color: "#ffc896", emissive: "#ff9a40", emissiveIntensity: 0.3, roughness: 0.6 });
  const b = new THREE.Group(); b.position.set(0, 0.28 * s, 0); b.rotation.y = 0.25; rock.add(b);
  const ball = (r, x, y, z, sx = 1, sy = 1, sz = 1) => { const m = mesh(new THREE.SphereGeometry(r * s, 18, 14), skin, x * s, y * s, z * s, b, { cast: false }); m.scale.set(sx, sy, sz); return m; };
  ball(0.46, 0, 0.18, 0.15, 1.15, 0.9, 1.5);         // body, lying on its back
  ball(0.38, 0, 0.3, -0.72);                           // head toward the lens-left end
  ball(0.17, 0.3, 0.2, -0.45, 1, 0.8, 1.2); ball(0.17, -0.3, 0.2, -0.45, 1, 0.8, 1.2);   // arms
  ball(0.2, 0.28, 0.2, 0.78, 1, 0.8, 1.7); ball(0.17, -0.18, 0.5, 0.45, 1, 1, 1.5);      // legs, one raised
  ball(0.09, -0.12, 0.38, -0.46);                      // toe at the mouth
  const ink = flat("#2a1208");
  for (const x of [-0.13, 0.13]) { const eye = mesh(new THREE.SphereGeometry(0.045 * s, 10, 8), ink, x * s, 0.665 * s, -0.8 * s, b, { cast: false }); eye.scale.set(1.3, 0.45, 0.8); }
  const mouth = mesh(new THREE.SphereGeometry(0.06 * s, 10, 8), flat("#b83a2a"), 0, 0.65 * s, -0.56 * s, b, { cast: false }); mouth.scale.set(1.5, 0.4, 0.7);
  for (const x of [-0.17, 0.17]) { const ch = mesh(new THREE.SphereGeometry(0.06 * s, 10, 8), flat("#ff8a70"), x * s, 0.635 * s, -0.64 * s, b, { cast: false }); ch.scale.set(1, 0.4, 1); }
  const halo = glow(g, 0, 0.9 * s, 0, 2.6 * s, "#ffcb6a", 0.6);
  g.userData.update = (t, k = 1) => { rock.rotation.z = Math.sin(t * 1.5) * 0.045; rock.rotation.x = Math.sin(t * 1.1 + 1) * 0.03; halo.material.opacity = Math.min(1, 0.45 * k + 0.08 * Math.sin(t * 3)); skin.emissiveIntensity = 0.28 * k; };
  return g;
}

// a ring of ripples round a body in the water, riding the swell
export function wakeRing(parent, r = 1.3) {
  const m = new THREE.Mesh(new THREE.RingGeometry(r * 0.8, r * 1.5, 40), new THREE.MeshBasicMaterial({ color: "#aab4d8", transparent: true, opacity: 0.4, side: THREE.DoubleSide, depthWrite: false, toneMapped: false }));
  m.rotation.x = -Math.PI / 2; m.renderOrder = 4; parent.add(m);
  return { mesh: m, update(t, x, y, z, flash = 0) { m.position.set(x, y + 0.05, z); const k = 1 + 0.12 * Math.sin(t * 3); m.scale.setScalar(k); m.material.opacity = 0.32 + 0.4 * flash; } };
}

// ================================================================= the copper-plate workshop (scribe_veranda)
export const FLOOR = 0.45;
const strokeTex = (w, h, rows, seed, bg, ink, gap = 5) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h; const g = cv.getContext("2d");
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  g.strokeStyle = ink; g.lineCap = "round";
  for (let r = 0; r < rows; r++) {
    const y = (r + 0.7) * (h / (rows + 0.4)); let x = 14 + rnd(r, seed) * 10;
    while (x < w - 18) {
      const len = 4 + rnd(r * 91 + x, seed + 1) * 14; g.lineWidth = 1.4 + rnd(x, r + seed) * 1.6;
      g.beginPath(); g.moveTo(x, y + (rnd(x, seed + 3) - 0.5) * 3); g.lineTo(x + len, y + (rnd(x + 7, seed + 4) - 0.5) * 3); g.stroke();
      x += len + gap + rnd(x * 3, seed + 5) * gap * 1.4;
    }
  }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
// the dressing: reed mat, wooden block with an engraved copper sheet, a pile of sheets, the open ring, mallet and chisel, a palm-leaf draft.
// Nothing carries readable text: the strokes are dashes.
export function workshop(c, { mat = [0, 0.2], block = [-0.28, 0.2] } = {}) {
  const g = new THREE.Group(); c.add(g);
  const reed = new THREE.MeshStandardMaterial({ map: strokeTex(512, 256, 18, 21, "#c6a56a", "#8a6a3a", 14), roughness: 0.95 });
  box(3.6, 0.025, 1.7, reed, mat[0], FLOOR + 0.0125, mat[1], g, { receive: true });
  box(3.6, 0.03, 0.06, flat("#7a3a22"), mat[0], FLOOR + 0.03, mat[1] - 0.85, g); box(3.6, 0.03, 0.06, flat("#7a3a22"), mat[0], FLOOR + 0.03, mat[1] + 0.85, g);
  const wood = pbr("bark_brown_02", 1, "#8a5a36", 0.8, { boost: 1.2 });
  const BT = FLOOR + 0.025 + 0.2;                                    // top of the block
  const blk = box(0.96, 0.4, 0.62, wood, block[0], FLOOR + 0.025 + 0.1, block[1], g);   // squat block (top 0.2 above the mat)
  blk.scale.y = 0.5;
  const cop = (tex) => new THREE.MeshStandardMaterial({ color: "#f0a060", map: tex || null, metalness: 0.45, roughness: 0.4, emissive: "#7a3410", emissiveIntensity: 0.7 });
  const plate = (x, y, z, ry, s = 1, seed = 1, engraved = true, parent = g) => {
    const m = cop(engraved ? strokeTex(512, 128, 7, seed + 40, "#d98a46", "#6a3112", 7) : null);
    const p = box(0.7 * s, 0.014, 0.28 * s, m, x, y, z, parent, { ry }); return p;
  };
  const main = plate(block[0], BT + 0.008, block[1], 0.05, 1, 3);
  const pile = new THREE.Group(); pile.position.set(block[0] + 1.15, FLOOR + 0.03, block[1] - 0.45); const pileHome = pile.position.clone(); g.add(pile);
  for (let i = 0; i < 4; i++) plate(0, i * 0.017, 0, 0.12 - i * 0.07, 1, 7 + i, i % 2 === 0, pile);
  // the open ring: a copper hoop with a gap, lying on the mat
  const ring = new THREE.Group(); ring.position.set(block[0] + 1.25, FLOOR + 0.2, block[1] + 0.5); const ringHome = ring.position.clone(); g.add(ring);
  const hoop = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.014, 10, 36, Math.PI * 2 * 0.9), cop(null)); hoop.rotation.x = Math.PI / 2; hoop.rotation.z = 0.5; ring.add(hoop);
  const hoopC = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.014, 10, 36), cop(null)); hoopC.rotation.x = Math.PI / 2; hoopC.visible = false; ring.add(hoopC);
  const shadow = mesh(new THREE.CircleGeometry(0.18, 20), new THREE.MeshBasicMaterial({ color: "#2a1608", transparent: true, opacity: 0.25 }), 0, -0.168, 0, ring, { rx: -Math.PI / 2, cast: false }); void shadow;
  // mallet and chisel are placed each frame at the master's hands
  const steel = new THREE.MeshStandardMaterial({ color: "#c9ced6", metalness: 0.7, roughness: 0.3, emissive: "#2a2e36", emissiveIntensity: 0.4 });
  const mallet = new THREE.Group(); g.add(mallet);
  cyl(0.016, 0.016, 0.3, flat("#7a4a2a"), 0, 0.12, 0, mallet); const head = cyl(0.05, 0.05, 0.14, flat("#6a3e22"), 0, 0.28, 0, mallet); head.rotation.z = Math.PI / 2;
  const chisel = new THREE.Group(); g.add(chisel);
  cyl(0.012, 0.012, 0.22, steel, 0, 0.1, 0, chisel); mesh(new THREE.ConeGeometry(0.012, 0.05, 8), steel, 0, -0.03, 0, chisel).rotation.x = Math.PI; cyl(0.02, 0.014, 0.05, flat("#7a4a2a"), 0, 0.23, 0, chisel);
  mallet.visible = chisel.visible = false;
  // the palm-leaf draft: leaves with abstract strokes, bound by two cords
  const draft = new THREE.Group(); g.add(draft); draft.visible = false;
  const leafMat = new THREE.MeshStandardMaterial({ map: strokeTex(512, 96, 2, 60, "#e3c680", "#4a3416", 5), roughness: 0.85 });
  for (let i = 0; i < 6; i++) box(0.62, 0.008, 0.11, i === 5 ? leafMat : flat("#dcbb74"), 0, i * 0.009, 0, draft, { ry: (i - 2.5) * 0.012 });
  for (const x of [-0.15, 0.15]) box(0.012, 0.07, 0.115, flat("#b8242c"), x, 0.025, 0, draft);
  const faceCam = (o, ang) => { o.quaternion.copy(c.camera.quaternion); o.rotateZ(ang); };
  return {
    g, main, pile, ring, mallet, chisel, draft, blockTop: BT, pileHome, ringHome, block,
    // put the mallet at hand A (swing angle a) and the chisel at hand B pointing at the copper
    tools(handA, handB, swing = 0, chiselTilt = 0.12) {
      mallet.visible = chisel.visible = true;
      mallet.position.copy(handA); faceCam(mallet, swing);
      chisel.position.copy(handB); faceCam(chisel, chiselTilt);
    },
    hideTools() { mallet.visible = chisel.visible = false; },
    // lay the draft between points (hand positions), tilted toward the light
    hold(a, b, tilt = 0) { draft.visible = true; draft.position.copy(a).add(b).multiplyScalar(0.5); draft.quaternion.copy(c.camera.quaternion); draft.rotateX(-1.1 + tilt); },
    lay(x, y, z, ry = 0) { draft.visible = true; draft.position.set(x, y, z); draft.rotation.set(0, ry, 0); },
    hideDraft() { draft.visible = false; },
    closeRing(on) { hoop.visible = !on; hoopC.visible = on; },
  };
}

// a far tree line around the veranda, with an optional clearing at azimuth az (radians, from +x toward +z)
export function treeline(c, { gap = null, R = 85, n = 90 } = {}) {
  const g = new THREE.Group(); c.add(g);
  const trunk = flat("#2a1e14"), leaves = [flat("#243c24"), flat("#2e4a2a"), flat("#1c3020")];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU + (rnd(i, 3) - 0.5) * 0.05;
    if (gap !== null) { let d = Math.abs(a - gap) % TAU; d = Math.min(d, TAU - d); if (d < 0.22) continue; }
    const r = R + (rnd(i, 4) - 0.5) * 22, h = 8.5 + rnd(i, 5) * 5, x = Math.cos(a) * r, z = Math.sin(a) * r;
    cyl(0.4, 0.55, h * 0.6, trunk, x, h * 0.3, z, g, { cast: false });
    for (let k = 0; k < 3; k++) { const m = mesh(new THREE.SphereGeometry(h * (0.3 - k * 0.04), 10, 8), leaves[(i + k) % 3], x + (rnd(i + k, 6) - 0.5) * 3, h * (0.62 + k * 0.14), z + (rnd(i + k, 7) - 0.5) * 3, g, { cast: false }); m.scale.y = 0.75; }
  }
  return g;
}

// white spray thrown up where a wave breaks on something: a pure function of k (0..1 strength) and the point; update(k, cx, cy, cz, spread)
export function splash(parent, n = 44) {
  const g = new THREE.Group(); g.visible = false; parent.add(g);
  const m = new THREE.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0.92, toneMapped: false, depthWrite: false });
  const bits = [];
  for (let i = 0; i < n; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), m); b.userData = { a: rnd(i, 1), bx: (rnd(i, 2) - 0.5) * 2, bz: rnd(i, 3), ph: rnd(i, 4), sz: 0.05 + 0.09 * rnd(i, 5) }; g.add(b); bits.push(b); }
  return {
    group: g,
    update(k, cx, cy, cz, spread = 1.4, tt = 0) {
      g.visible = k > 0.02;
      for (const b of bits) {
        const d = b.userData, life = (k * 1.4 + d.ph + tt * 0.2) % 1, lift = Math.sin(Math.PI * life) * (0.45 + 1.0 * d.a) * k;
        b.position.set(cx + d.bx * spread, cy + lift, cz + d.bz * 0.7 + life * 0.25);
        b.scale.set(d.sz * (1.2 - 0.4 * life), d.sz * (0.8 + 0.5 * lift), d.sz * (1.2 - 0.4 * life));
      }
    },
  };
}

// a low white wave bore: a lumpy foam crest with a blue-grey front face and a back slope; ends taper away. place(zFront, k, x, y): front at z, height k (0..1) x H. It runs toward -z.
export function bore(parent, { W = 6.4, H = 0.6, len = 1.7, nx = 44 } = {}) {
  const prof = [[0, 0], [-0.04, H * 0.3], [0, H * 0.62], [0.06, H * 0.92], [0.22, H], [0.5, H * 0.86], [0.95, H * 0.42], [len, 0.02], [len, 0]];
  const np = prof.length, pos = [], col = [], idx = [], lo = new THREE.Color("#b4c6da"), hi = new THREE.Color("#ffffff"), c = new THREE.Color();
  for (let i = 0; i <= nx; i++) {
    const x = (i / nx - 0.5) * W, e = Math.max(0, 1 - Math.pow(Math.abs(x) / (W / 2), 3)), n = 0.78 + 0.22 * Math.sin(x * 3.1 + 1) * Math.cos(x * 1.7), wob = 0.14 * Math.sin(x * 2.3 + 0.5);
    for (let j = 0; j < np; j++) {
      const [sv, yv] = prof[j]; pos.push(x, yv * e * n, sv + wob * (yv > 0 ? 1 : 0.4) * e);
      c.copy(lo).lerp(hi, Math.pow(Math.min(1, yv / H), 1.4) * (0.55 + 0.45 * e)); col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < nx; i++) for (let j = 0; j < np - 1; j++) { const a = i * np + j, b = a + np; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); geo.setIndex(idx);
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, fog: false, side: THREE.DoubleSide }));
  m.visible = false; m.frustumCulled = false; parent.add(m);
  return { mesh: m, place(zFront, k, x = 0, y = 0) { m.visible = k > 0.02; m.position.set(x, y, zFront); m.scale.set(1, Math.max(0.02, k), 0.3 + 0.9 * k); } };
}
