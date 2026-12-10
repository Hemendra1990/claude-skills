// Helpers for the finale shots: the four wooden figures (bare, then painted), the mahavedi altar with its cloth canopy,
// parasols, drips, a golden palanquin, brass pitchers, the small Gaja-Lakshmi shrine, wet-ground sheen.
// Every function builds into a parent group and returns handles; nothing here depends on the previous frame.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { mesh, box, cyl, flat, pbr, gold, glow, lamp, rnd, clamp, lerp, smooth } from "../world/kit.js";

// ------------------------------------------------------------------ the four wooden figures
const WOOD = "#b27a42", WOOD_D = "#7c4f27";
export const PAINT = { blue: "#1d46a0", white: "#f6f1e4", saffron: "#f4a01a", red: "#c8231d" };

function faceTexture(kind) {
  const W = 512, H = 400, cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const c = cv.getContext("2d");
  const eye = (cx, cy, rx, ry, almond) => {
    c.save(); c.translate(cx, cy);
    c.fillStyle = "#d2141c"; c.beginPath();
    if (almond) { c.moveTo(-rx - 14, 0); c.quadraticCurveTo(0, -ry - 22, rx + 14, 0); c.quadraticCurveTo(0, ry + 22, -rx - 14, 0); } else c.ellipse(0, 0, rx + 13, ry + 13, 0, 0, Math.PI * 2);
    c.fill(); c.fillStyle = "#ffffff"; c.beginPath();
    if (almond) { c.moveTo(-rx, 0); c.quadraticCurveTo(0, -ry - 8, rx, 0); c.quadraticCurveTo(0, ry + 8, -rx, 0); } else c.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
    c.fill(); c.fillStyle = "#0b0b0b"; c.beginPath(); c.arc(0, 0, almond ? ry * 0.62 : rx * 0.46, 0, Math.PI * 2); c.fill(); c.restore();
  };
  if (kind === "blue") { eye(150, 175, 82, 82, false); eye(362, 175, 82, 82, false); }
  else if (kind === "white") { eye(150, 180, 78, 44, true); eye(362, 180, 78, 44, true); }
  else { eye(160, 180, 64, 64, false); eye(352, 180, 64, 64, false); }
  c.fillStyle = kind === "white" ? "#d2141c" : "#ffffff"; c.beginPath(); c.moveTo(232, 40); c.lineTo(280, 40); c.lineTo(256, 112); c.closePath(); c.fill();
  c.strokeStyle = "#d2141c"; c.lineCap = "round"; c.lineWidth = 26; c.beginPath(); c.arc(256, 250, 118, Math.PI * 0.18, Math.PI * 0.82); c.stroke();
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// kind: blue (Vishnu / Jagannath, large), white (Balarama, large), saffron (middle figure, small, holds a lotus), red (Sudarshana pillar)
// returns { group, h, paint(k) } where k 0 = bare wood, 1 = fully painted. Stands on y = 0, faces +z.
export function woodFigure(kind) {
  const g = new THREE.Group();
  const bodyM = flat(WOOD, 0.75).clone(), headM = flat(WOOD, 0.7).clone(), ringM = flat(WOOD_D, 0.85).clone();
  const faceM = new THREE.MeshBasicMaterial({ map: faceTexture(kind), transparent: true, depthWrite: false, opacity: 0, toneMapped: false });
  const wood = new THREE.Color(WOOD), woodD = new THREE.Color(WOOD_D), tgt = new THREE.Color(PAINT[kind]);
  const dims = { blue: { bh: 0.95, r0: 0.3, r1: 0.42, hw: 0.95, hh: 0.8, hd: 0.55, arms: true }, white: { bh: 1.02, r0: 0.3, r1: 0.44, hw: 1.0, hh: 0.88, hd: 0.58, arms: true }, saffron: { bh: 0.72, r0: 0.22, r1: 0.32, hw: 0.68, hh: 0.62, hd: 0.44, arms: false } }[kind];
  let h = 0;
  if (kind === "red") {
    cyl(0.17, 0.21, 1.5, bodyM, 0, 0.75, 0, g);
    for (const y of [0.25, 0.55, 0.85, 1.15]) mesh(new THREE.TorusGeometry(0.19 - y * 0.02, 0.022, 6, 22), ringM, 0, y, 0, g, { rx: Math.PI / 2 });
    cyl(0.3, 0.3, 0.14, headM, 0, 1.62, 0, g, { rx: Math.PI / 2, seg: 24 }); cyl(0.07, 0.07, 0.2, headM, 0, 1.86, 0, g);
    h = 1.95;
  } else {
    const d = dims;
    cyl(d.r0, d.r1, d.bh, bodyM, 0, d.bh / 2, 0, g, { seg: 22 });
    for (const f of [0.3, 0.6]) mesh(new THREE.TorusGeometry(lerp(d.r1, d.r0, f), 0.02, 6, 24), ringM, 0, d.bh * f, 0, g, { rx: Math.PI / 2 });
    const hy = d.bh + d.hh / 2 - 0.02;
    mesh(new RoundedBoxGeometry(d.hw, d.hh, d.hd, 4, 0.14), headM, 0, hy, 0, g);
    const face = new THREE.Mesh(new THREE.PlaneGeometry(d.hw * 0.94, d.hh * 0.74), faceM); face.position.set(0, hy - d.hh * 0.04, d.hd / 2 + 0.006); g.add(face);
    if (d.arms) for (const s of [-1, 1]) { cyl(0.075, 0.09, 0.6, headM, s * (d.r1 + 0.06), d.bh * 0.82, 0.3, g, { rx: Math.PI / 2 }); }
    h = d.bh + d.hh;
  }
  let lotus = null, halo = null;
  if (kind === "saffron") {
    lotus = new THREE.Group(); lotus.position.set(0.0, 0.58, 0.31); g.add(lotus);
    cyl(0.012, 0.012, 0.22, flat("#3e9b4f"), 0, -0.08, 0, lotus);
    for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2; const p = mesh(new THREE.SphereGeometry(0.07, 8, 6), flat(i % 2 ? "#f28bae" : "#ffc7db", 0.6), Math.cos(a) * 0.075, 0.05 + (i % 2) * 0.012, Math.sin(a) * 0.04, lotus, { cast: false }); p.scale.set(0.7, 1.5, 0.5); p.rotation.z = -Math.cos(a) * 0.5; }
    mesh(new THREE.SphereGeometry(0.04, 10, 8), flat("#f4c02c", 0.4), 0, 0.06, 0.02, lotus, { cast: false });
    halo = glow(g, 0, 0.64, 0.4, 1.1, "#ffd890", 0);
  }
  const paint = (k) => {
    k = clamp(k);
    // the body takes the colour first, the head follows, the eyes come last
    bodyM.color.copy(wood).lerp(tgt, smooth(0, 0.65, k)); headM.color.copy(wood).lerp(tgt, smooth(0.3, 1, k));
    ringM.color.copy(woodD).lerp(tgt.clone().multiplyScalar(0.6), smooth(0, 0.65, k));
    faceM.opacity = smooth(0.78, 1, k);
    if (lotus) lotus.visible = k > 0.55;
  };
  paint(0);
  return { group: g, h, paint, lotus, halo, hw: dims?.hw ?? 0.6 };
}

// ------------------------------------------------------------------ the mahavedi: great altar platform with a cloth canopy that bellies in the sea wind
// top surface is at y0 + 0.78. c.set.height gives the ground height; w x d is the platform footprint.
export function mahavedi(parent, x, y0, z, { w = 9, d = 3.8 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y0, z); parent.add(g);
  const lime = flat("#e4d3b2", 0.9), red = flat("#b3352a", 0.8), step = flat("#d6c3a0", 0.9), post = flat("#6a3b1e", 0.8);
  box(w, 0.42, d, lime, 0, 0.21, 0, g); box(w + 0.1, 0.1, d + 0.1, red, 0, 0.06, 0, g);
  box(w - 0.7, 0.34, d - 0.6, lime, 0, 0.59, 0, g); box(w - 0.6, 0.06, d - 0.5, red, 0, 0.77, 0, g);
  for (let k = 0; k < 3; k++) box(3.6 - k * 0.2, 0.2, 0.55, step, 0, 0.1 + k * 0.2 - 0.05 + 0.05, d / 2 + 0.28 + (2 - k) * 0.5 - 0.5, g);
  // cloth canopy: four posts, a belly of cloth, a valance
  const px = w / 2 - 0.4, pz = d / 2 - 0.3, H = 3.7;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { cyl(0.07, 0.09, H, post, sx * px, H / 2 + 0.78, sz * pz, g); mesh(new THREE.SphereGeometry(0.11, 10, 8), gold(), sx * px, H + 0.82, sz * pz, g); }
  const geo = new THREE.PlaneGeometry(w + 0.9, d + 0.9, 28, 10).rotateX(-Math.PI / 2);
  const base = geo.attributes.position.array.slice();
  const cm = new THREE.MeshStandardMaterial({ color: "#f3e8cf", side: THREE.DoubleSide, roughness: 0.9 });
  const roof = new THREE.Mesh(geo, cm); roof.position.y = H + 0.78; roof.castShadow = true; roof.receiveShadow = true; g.add(roof);
  roof.userData.tick = (t) => {
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const X = base[i * 3], Z = base[i * 3 + 2], edge = 1 - smooth(0, 1, 1 - Math.hypot(X / (w / 2 + 0.45), Z / (d / 2 + 0.45)) * 0.9);
      p.setY(i, 0.16 * (1 - Math.min(1, Math.hypot(X / (w / 2), Z / (d / 2)))) + (Math.sin(X * 0.9 + t * 1.9) * 0.1 + Math.sin(Z * 1.7 + t * 2.7) * 0.06) * (0.4 + 0.6 * (1 - edge)) * 1.3);
    }
    p.needsUpdate = true; geo.computeVertexNormals();
  };
  // valance: hanging strips on the front and both ends, rocking in the wind
  const vals = [];
  for (let i = 0; i < 18; i++) {
    const xx = -w / 2 - 0.4 + (i + 0.5) * ((w + 0.8) / 18);
    const s = mesh(new THREE.PlaneGeometry((w + 0.8) / 18 * 0.92, 0.55).translate(0, -0.275, 0), new THREE.MeshStandardMaterial({ color: i % 2 ? "#c0392b" : "#f1b52a", side: THREE.DoubleSide, roughness: 0.85 }), xx, H + 0.78 - 0.02, d / 2 + 0.42, g, { cast: false });
    vals.push(s);
  }
  const v2 = new THREE.Group(); g.add(v2);
  v2.userData.tick = (t) => vals.forEach((s, i) => { s.rotation.x = 0.1 + Math.sin(t * 2.6 + i * 0.7) * 0.16; });
  return { group: g, top: y0 + 0.83, canopy: roof, tickRoot: v2 };
}

// ------------------------------------------------------------------ small things
export function colourBowl(parent, x, y, z, color, s = 1) {
  const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g);
  cyl(0.17 * s, 0.11 * s, 0.12 * s, flat("#a8512c", 0.8), 0, 0.06 * s, 0, g);
  cyl(0.15 * s, 0.15 * s, 0.012 * s, flat(color, 0.4), 0, 0.118 * s, 0, g);
  return g;
}
export function parasol(parent, { r = 0.8, color = "#c4231c", trim = "#f2c230", pole = 1.5 } = {}) {
  const g = new THREE.Group(); parent.add(g);
  cyl(0.018, 0.018, pole, flat("#6a4020", 0.7), 0, pole / 2, 0, g);
  const dome = mesh(new THREE.ConeGeometry(r, r * 0.34, 14, 1, true), new THREE.MeshStandardMaterial({ color, side: THREE.DoubleSide, roughness: 0.75 }), 0, pole + 0.05, 0, g);
  dome.castShadow = false;
  mesh(new THREE.TorusGeometry(r, 0.014, 6, 24), flat(trim, 0.5), 0, pole + 0.05 - r * 0.17, 0, g, { rx: Math.PI / 2, cast: false });
  mesh(new THREE.SphereGeometry(0.035, 8, 6), gold(), 0, pole + 0.05 + r * 0.17, 0, g);
  g.userData.rim = { r, y: pole + 0.05 - r * 0.17 };
  return g;
}
// water running off a rim: n streaks per parasol falling and wrapping, deterministic in t
export function drips(parent, at, r, n = 26, fall = 0.9, seed = 3) {
  const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.012, 0.16), new THREE.MeshBasicMaterial({ color: "#dfeaf4", transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide }), n);
  im.frustumCulled = false; parent.add(im);
  const M = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(1, 1, 1);
  im.userData.tick = (t) => {
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + rnd(i, seed) * 0.4, f = (((t * (0.9 + rnd(i, seed + 1) * 0.6) + rnd(i, seed + 2) * 3) % 1) + 1) % 1;
      p.set(at[0] + Math.cos(a) * r, at[1] - f * fall, at[2] + Math.sin(a) * r); im.setMatrixAt(i, M.compose(p, q, s));
    }
    im.instanceMatrix.needsUpdate = true;
  };
  return im;
}
// wet sheen: a glossy transparent sheet laid on the ground
export function wetSheen(parent, w, d, x, y, z, opacity = 0.32) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#2c241f", roughness: 0.05, metalness: 0.55, transparent: true, opacity, depthWrite: false, envMapIntensity: 1.4 }));
  m.position.set(x, y, z); m.receiveShadow = true; parent.add(m); return m;
}

// ------------------------------------------------------------------ umbrellas over a standing crowd (the set's own crowd is rebuilt by the same formula)
export function crowdUmbrellas(parent, clear, every = 7, y = 1.95) {
  const pts = [];
  for (let j = 0; j < 5200; j++) {
    const x = -22 + rnd(j, 11) * 44, z = -92 + rnd(j, 12) * 170;
    if (clear(x, z) || rnd(j, 13) < 0.3 || j % every) continue;
    pts.push([x, z, j]);
  }
  const im = new THREE.InstancedMesh(new THREE.ConeGeometry(0.62, 0.24, 10, 1, true), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.8 }), pts.length);
  const M = new THREE.Matrix4(), col = new THREE.Color(), cols = ["#26222e", "#c4231c", "#f0b020", "#2a5db0", "#2e8b57", "#26222e", "#7a2a8c"];
  pts.forEach(([x, z, j], i) => { im.setMatrixAt(i, M.makeTranslation(x, y + rnd(j, 5) * 0.12, z)); im.setColorAt(i, col.set(cols[j % cols.length])); });
  im.frustumCulled = false; parent.add(im);
  return im;
}

// ------------------------------------------------------------------ golden palanquin (litter): travels along local +z; shafts along z on both sides
export function palanquin(parent, { Y = 0.78, sx = 0.95 } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const au = gold(), curtain = flat("#a8182a", 0.85, { side: THREE.DoubleSide }), band = flat("#f4c02c", 0.5), wood = flat("#c99a3a", 0.5, { metalness: 0.55 });
  // shafts rest on the bearers' shoulders (Y = shoulder height of a card figure, about 0.95 m)
  // shafts stop at the near bearers' hands (local +z is the end the camera sees)
  for (const s of [-1, 1]) cyl(0.04, 0.04, 4.15, wood, s * sx, Y, -0.225, g, { rx: Math.PI / 2 });
  for (const z of [-0.8, 0.8]) cyl(0.035, 0.035, 2 * sx + 0.1, wood, 0, Y + 0.02, z, g, { rz: Math.PI / 2 });
  box(1.3, 0.12, 1.7, au, 0, Y + 0.22, 0, g);                                     // floor
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(0.04, 0.04, 1.1, au, sx * 0.58, Y + 0.82, sz * 0.78, g);
  const sides = [[0, 0.8, 1.2, 0], [0, -0.8, 1.2, 0], [0.6, 0, 1.4, Math.PI / 2], [-0.6, 0, 1.4, Math.PI / 2]];
  for (const [x, z, w, ry] of sides) {                                           // curtains drawn on all four sides
    mesh(new THREE.PlaneGeometry(w, 0.95), curtain, x, Y + 0.78, z, g, { ry, cast: false });
    mesh(new THREE.PlaneGeometry(w, 0.1), band, x, Y + 1.2, z + (ry ? 0 : 0.002), g, { ry, cast: false });
    mesh(new THREE.PlaneGeometry(w, 0.08), band, x, Y + 0.4, z + (ry ? 0 : 0.002), g, { ry, cast: false });
  }
  const roof = mesh(new THREE.CylinderGeometry(0.66, 0.66, 1.7, 20, 1, false, 0, Math.PI), au, 0, Y + 1.3, 0, g, { rx: Math.PI / 2, rz: 0 });
  roof.rotation.set(0, 0, 0); roof.rotation.z = 0; roof.rotation.x = Math.PI / 2; roof.rotation.y = 0;
  roof.rotation.set(Math.PI / 2, 0, Math.PI / 2);
  roof.scale.set(1, 1, 0.55);
  mesh(new THREE.SphereGeometry(0.1, 12, 10), au, 0, Y + 1.78, 0, g);
  cyl(0.02, 0.02, 0.14, au, 0, Y + 1.88, 0, g);
  return g;
}

// white yak-tail fan (chamara) on a golden handle; origin at the hand
export function chamara(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g);
  cyl(0.02 * s, 0.02 * s, 0.7 * s, gold(), 0, 0.2 * s, 0, g);
  const tuft = mesh(new THREE.ConeGeometry(0.2 * s, 0.55 * s, 10), new THREE.MeshStandardMaterial({ color: "#f6f2ea", roughness: 0.9 }), 0, 0.82 * s, 0, g, { cast: false });
  tuft.rotation.x = Math.PI; g.userData.tuft = tuft;
  return g;
}
// brass pitcher (kalasha): origin at the base
export function pitcherGeo() {
  return new THREE.LatheGeometry([[0, 0], [0.07, 0.01], [0.12, 0.1], [0.14, 0.2], [0.1, 0.3], [0.06, 0.36], [0.085, 0.4], [0.08, 0.42]].map(([a, b]) => new THREE.Vector2(a, b)), 14);
}
// instanced brass pitchers that follow a Crowd's members: call follow(members, side) each frame after crowd.update
export function pitcherSet(parent, n) {
  const im = new THREE.InstancedMesh(pitcherGeo(), gold(), n); im.frustumCulled = false; im.castShadow = false; parent.add(im);
  const M = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(1, 1, 1);
  return {
    mesh: im,
    follow(list, camera) {
      for (let i = 0; i < n; i++) {
        const m = list[i];
        if (!m) { im.setMatrixAt(i, M.makeScale(0, 0, 0)); continue; }
        const dx = camera.position.x - m.x, dz = camera.position.z - m.z, d = Math.hypot(dx, dz) || 1, rx = dz / d, rz = -dx / d;
        p.set(m.x + rx * 0.22 * (m.side || 1) + (dx / d) * 0.08, m.y + 0.78 + (m.bob || 0), m.z + rz * 0.22 * (m.side || 1) + (dz / d) * 0.08);
        s.setScalar((m.s || 1) * 1.15); im.setMatrixAt(i, M.compose(p, q, s));
      }
      im.instanceMatrix.needsUpdate = true;
    },
  };
}

// ------------------------------------------------------------------ the small stone shrine of Gaja-Lakshmi (black chlorite, four arms, lotuses in the upper hands)
export function lakshmiShrine(parent, x, y, z, { ry = 0, s = 1 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; g.scale.setScalar(s); parent.add(g);
  const stone = pbr("large_sandstone_blocks", [1.5, 1.5], "#f0c898", 0.95, { boost: 2.0 }), stone2 = pbr("large_sandstone_blocks", [1, 1], "#e2a674", 0.95, { boost: 1.9 }), red = flat("#b3352a", 0.8), dark = flat("#150d0a", 0.9);
  box(3.4, 0.4, 3.0, stone2, 0, 0.2, 0, g);
  for (const k of [0, 1]) box(3.0 - k * 0.2, 0.18, 2.6 - k * 0.2, k ? stone : stone2, 0, 0.5 + k * 0.18, 0, g);
  // walls with a door on +z, the sanctum dark and warm inside
  box(0.4, 2.6, 2.3, stone, -1.15, 1.9, 0, g); box(0.4, 2.6, 2.3, stone, 1.15, 1.9, 0, g); box(2.7, 2.6, 0.4, stone, 0, 1.9, -1.05, g);
  box(2.7, 0.5, 0.4, stone, 0, 3.0, 1.05, g);
  box(1.9, 0.07, 1.6, red, 0, 0.64, 0, g);
  // tiered curved roof, a small deul with a gold finial
  for (let k = 0; k < 6; k++) { const w = 3.0 - k * 0.38; box(w, 0.34, w * 0.85, k % 2 ? stone2 : stone, 0, 3.45 + k * 0.36, 0, g); box(w - 0.2, 0.1, w * 0.85 - 0.2, red, 0, 3.64 + k * 0.36, 0, g); }
  mesh(new THREE.SphereGeometry(0.46, 18, 10), stone2, 0, 5.75, 0, g).scale.y = 0.55;
  mesh(new THREE.LatheGeometry([[0, 0], [0.18, 0.03], [0.12, 0.14], [0.17, 0.28], [0.06, 0.4], [0, 0.55]].map(([a, b]) => new THREE.Vector2(a, b)), 14), gold(), 0, 5.95, 0, g);
  for (const sx of [-1, 1]) { cyl(0.12, 0.14, 2.9, stone, sx * 1.0, 1.95, 1.18, g); box(0.34, 0.2, 0.34, red, sx * 1.0, 3.45, 1.18, g); }
  // the deity: seated four-armed Gaja-Lakshmi in black stone on a lotus seat, a gold halo behind her, two small elephants on pillars beside her
  const blackM = new THREE.MeshStandardMaterial({ color: "#0c0e14", roughness: 0.32, metalness: 0.08 });
  const au = flat("#d9a21c", 0.3, { metalness: 0.8 }), pink = flat("#f28bae", 0.6), pink2 = flat("#ffc7db", 0.6);
  const fig = new THREE.Group(); fig.position.set(0, 0.7, 0.2); fig.scale.setScalar(1.15); g.add(fig);
  const limb = (a, b, r) => {
    const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Ln = d.length();
    const m = cyl(r, r * 0.85, Ln, blackM, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, fig, { seg: 10 });
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return m;
  };
  const lotus = (x, y, z, sc) => {
    const l = new THREE.Group(); l.position.set(x, y, z); fig.add(l);
    cyl(0.012, 0.012, 0.22 * sc, flat("#3e9b4f"), 0, -0.08 * sc, 0, l, { cast: false });
    for (let i = 0; i < 9; i++) { const a = (i / 9) * Math.PI * 2; const p = mesh(new THREE.SphereGeometry(0.06 * sc, 8, 6), i % 2 ? pink : pink2, Math.cos(a) * 0.07 * sc, 0.06 * sc, Math.sin(a) * 0.07 * sc, l, { cast: false }); p.scale.set(0.55, 1.5, 0.55); p.rotation.z = -Math.cos(a) * 0.5; p.rotation.x = Math.sin(a) * 0.5; }
    mesh(new THREE.SphereGeometry(0.035 * sc, 8, 6), flat("#f4c02c"), 0, 0.07 * sc, 0, l, { cast: false });
    return l;
  };
  cyl(0.5, 0.56, 0.12, pink, 0, 0.06, 0, fig);
  for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; const p = mesh(new THREE.SphereGeometry(0.1, 8, 6), i % 2 ? pink : pink2, Math.cos(a) * 0.5, 0.14, Math.sin(a) * 0.5, fig, { cast: false }); p.scale.set(0.8, 0.5, 1.4); p.rotation.y = -a; }
  mesh(new THREE.SphereGeometry(0.42, 16, 12), blackM, 0, 0.42, 0, fig).scale.set(1.1, 0.72, 0.9);       // folded legs
  cyl(0.24, 0.32, 0.62, blackM, 0, 0.95, 0, fig);                                                          // torso
  cyl(0.07, 0.09, 0.16, blackM, 0, 1.3, 0, fig);                                                           // neck
  mesh(new THREE.SphereGeometry(0.2, 16, 12), blackM, 0, 1.46, 0, fig);                                    // head
  cyl(0.15, 0.2, 0.3, au, 0, 1.72, 0, fig); mesh(new THREE.SphereGeometry(0.05, 8, 6), gold(), 0, 1.9, 0, fig);   // crown
  for (const sx of [-1, 1]) mesh(new THREE.SphereGeometry(0.04, 8, 6), au, sx * 0.21, 1.4, 0.04, fig);    // earrings
  mesh(new THREE.TorusGeometry(0.2, 0.03, 8, 22), au, 0, 1.22, 0.04, fig, { rx: Math.PI / 2 }); mesh(new THREE.TorusGeometry(0.26, 0.025, 8, 22), au, 0, 1.06, 0.06, fig, { rx: Math.PI / 2 });   // necklaces
  mesh(new THREE.TorusGeometry(0.3, 0.035, 8, 22), au, 0, 0.7, 0.02, fig, { rx: Math.PI / 2 });          // girdle
  // a carved face: soft cream eyes, brows, nose, lips, a red mark
  const cv = document.createElement("canvas"); cv.width = 128; cv.height = 128; const q = cv.getContext("2d");
  q.strokeStyle = "#b99a62"; q.lineWidth = 4; q.fillStyle = "#d9cbb0";
  for (const ex of [40, 88]) { q.beginPath(); q.ellipse(ex, 60, 15, 7, 0, 0, Math.PI * 2); q.fill(); q.stroke(); q.fillStyle = "#16100c"; q.beginPath(); q.arc(ex, 60, 5, 0, Math.PI * 2); q.fill(); q.fillStyle = "#d9cbb0"; q.beginPath(); q.moveTo(ex - 20, 42); q.quadraticCurveTo(ex, 34, ex + 20, 42); q.stroke(); }
  q.strokeStyle = "#8a7448"; q.lineWidth = 3; q.beginPath(); q.moveTo(64, 62); q.lineTo(60, 84); q.quadraticCurveTo(64, 88, 70, 84); q.stroke();
  q.fillStyle = "#7a3a30"; q.beginPath(); q.moveTo(46, 100); q.quadraticCurveTo(64, 112, 82, 100); q.quadraticCurveTo(64, 104, 46, 100); q.fill();
  q.fillStyle = "#c8231d"; q.beginPath(); q.arc(64, 32, 5, 0, Math.PI * 2); q.fill();
  const ft = new THREE.CanvasTexture(cv); ft.colorSpace = THREE.SRGBColorSpace;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.34), new THREE.MeshStandardMaterial({ map: ft, transparent: true, roughness: 0.5, depthWrite: false })); face.position.set(0, 1.46, 0.196); fig.add(face);
  // four arms with elbows; the upper hands hold lotuses, the lower right a pot of plenty, the lower left an open palm
  for (const sx of [-1, 1]) {
    limb([sx * 0.27, 1.2, 0.02], [sx * 0.52, 1.08, 0.14], 0.055); limb([sx * 0.52, 1.08, 0.14], [sx * 0.5, 1.46, 0.2], 0.045);
    mesh(new THREE.SphereGeometry(0.05, 8, 6), blackM, sx * 0.5, 1.5, 0.2, fig); lotus(sx * 0.5, 1.56, 0.2, 1.15);
    mesh(new THREE.TorusGeometry(0.05, 0.015, 6, 14), au, sx * 0.5, 1.4, 0.2, fig, { rx: Math.PI / 2 });                 // bangle
    limb([sx * 0.26, 1.0, 0.04], [sx * 0.42, 0.82, 0.2], 0.05); limb([sx * 0.42, 0.82, 0.2], [sx * 0.34, 0.66, 0.36], 0.042);
    mesh(new THREE.SphereGeometry(0.05, 8, 6), blackM, sx * 0.34, 0.64, 0.38, fig);
  }
  mesh(new THREE.SphereGeometry(0.08, 10, 8), au, 0.34, 0.74, 0.4, fig).scale.set(1, 1.1, 1);                            // the pot in the lower right hand
  // gold halo behind the head and shoulders
  mesh(new THREE.CircleGeometry(0.62, 32), flat("#4a3412", 0.5, { metalness: 0.6 }), 0, 1.45, -0.28, fig, { cast: false });
  mesh(new THREE.TorusGeometry(0.62, 0.035, 8, 40), au, 0, 1.45, -0.27, fig, { cast: false });
  for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; mesh(new THREE.SphereGeometry(0.035, 6, 5), au, Math.cos(a) * 0.62, 1.45 + Math.sin(a) * 0.62, -0.25, fig, { cast: false }); }
  // two small elephants on stone pillars beside her, trunks raised over her head
  const grey = new THREE.MeshStandardMaterial({ color: "#767882", roughness: 0.9, metalness: 0 }), pil = flat("#d6a46c", 0.9);
  for (const sx of [-1, 1]) {
    cyl(0.15, 0.17, 1.12, pil, sx * 0.74, 0.5, 0.05, fig); box(0.42, 0.06, 0.42, pil, sx * 0.74, 1.08, 0.05, fig);
    const e = new THREE.Group(); e.position.set(sx * 0.74, 1.11, 0.05); e.rotation.y = -sx * 1.17; e.scale.setScalar(0.42); fig.add(e);   // faces toward her, turned to camera
    mesh(new THREE.SphereGeometry(0.5, 12, 10), grey, 0, 0.78, 0, e).scale.set(1.0, 0.8, 1.45);                         // body
    mesh(new THREE.SphereGeometry(0.34, 12, 10), grey, 0, 1.0, 0.8, e);                                                // head
    for (const lx of [-0.26, 0.26]) for (const lz of [-0.5, 0.5]) cyl(0.12, 0.1, 0.5, grey, lx, 0.25, lz, e, { seg: 8 });  // legs
    for (const ex of [-1, 1]) { const ear = mesh(new THREE.CircleGeometry(0.27, 12), grey, ex * 0.34, 1.02, 0.7, e, { cast: false }); ear.rotation.y = ex * 1.1; ear.material = grey.clone(); ear.material.side = THREE.DoubleSide; }
    for (const ex of [-1, 1]) { const tk = cyl(0.03, 0.02, 0.3, flat("#efe6d0", 0.5), ex * 0.14, 0.86, 1.08, e, { seg: 6 }); tk.rotation.x = 1.0; }  // tusks
    let ty = 0.95, tz = 1.02, ang = 0.2; for (let k = 0; k < 6; k++) { const L = 0.2; const seg = cyl(0.1 - k * 0.012, 0.1 - (k + 1) * 0.012, L, grey, 0, ty + (L / 2) * Math.cos(ang), tz + (L / 2) * Math.sin(ang), e, { seg: 8 }); seg.rotation.x = Math.PI / 2 - ang + Math.PI / 2 * 0; seg.rotation.x = -ang; ty += L * Math.cos(ang); tz += L * Math.sin(ang); ang -= 0.32; }
    mesh(new THREE.SphereGeometry(0.1, 8, 6), au, 0, ty + 0.1, tz - 0.18, e, { cast: false });                          // the golden pot at the trunk tip
  }
  g.userData.lotus = lotus;
  // the dark doorway frame
  for (const sx of [-1, 1]) box(0.14, 2.7, 0.2, red, sx * 0.98, 1.95, 1.08, g);
  box(2.1, 0.16, 0.2, red, 0, 3.35, 1.08, g);
  // lamp light of the sanctum
  const lamp = new THREE.PointLight("#ff9a3c", 14, 9, 1.7); lamp.position.set(0.0, 2.3, 1.6); g.add(lamp);
  const aura = glow(g, 0, 1.9, -0.7, 3.2, "#ffb050", 0.55);
  g.userData.fig = fig; g.userData.lamp = lamp; g.userData.aura = aura;
  g.userData.flicker = (t) => { const f = 0.85 + 0.12 * Math.sin(t * 11) + 0.07 * Math.sin(t * 23 + 1); lamp.intensity = 14 * f; aura.material.opacity = 0.55 * f; };
  return g;
}

// slit of lamplight between shut doors with a maid's eye and half a grin; k 0..1 = how much of her shows
export function peepSlit(parent, x, y, z) {
  const cv = document.createElement("canvas"); cv.width = 128; cv.height = 256; const c = cv.getContext("2d");
  const gr = c.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#ffcf7a"); gr.addColorStop(1, "#ff9a3c"); c.fillStyle = gr; c.fillRect(0, 0, 128, 256);
  c.fillStyle = "#c98558"; c.beginPath(); c.ellipse(70, 130, 62, 98, 0, 0, Math.PI * 2); c.fill();                      // lit cheek and brow
  c.fillStyle = "#2a1a12"; c.beginPath(); c.moveTo(14, 78); c.quadraticCurveTo(60, 50, 116, 74); c.lineTo(112, 88); c.quadraticCurveTo(60, 70, 18, 96); c.fill();   // brow
  c.fillStyle = "#fff8ea"; c.beginPath(); c.ellipse(64, 112, 30, 17, 0, 0, Math.PI * 2); c.fill();                       // eye white
  c.fillStyle = "#1a0f0a"; c.beginPath(); c.arc(70, 112, 11, 0, Math.PI * 2); c.fill(); c.fillStyle = "#fff"; c.beginPath(); c.arc(74, 108, 3.5, 0, Math.PI * 2); c.fill();
  c.fillStyle = "#6a1c24"; c.beginPath(); c.moveTo(18, 180); c.quadraticCurveTo(70, 232, 124, 168); c.quadraticCurveTo(70, 198, 18, 180); c.fill();      // grin
  c.fillStyle = "#fff8ea"; c.fillRect(34, 188, 70, 9);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.78), new THREE.MeshBasicMaterial({ map: tx, transparent: true, toneMapped: false, depthWrite: false }));
  m.position.set(x, y, z); parent.add(m);
  const edge = new THREE.Mesh(new THREE.PlaneGeometry(0.46, 0.86), new THREE.MeshBasicMaterial({ color: "#2a140a" })); edge.position.set(x, y, z - 0.004); parent.add(edge);
  m.userData.show = (k) => { m.visible = edge.visible = k > 0.01; m.material.opacity = clamp(k * 2); m.scale.set(1, 0.3 + 0.7 * clamp(k * 1.4), 1); };
  return m;
}

// ------------------------------------------------------------------ a shaft of light through cloud: nested open cones, soft at the edge; set(k, narrow) k 0..1 brightness, narrow 0..1 radius shrink
export function lightShaft(parent, x, z, { top = 16, bottom = 0.8, r = 2.4 } = {}) {
  const cv = document.createElement("canvas"); cv.width = 4; cv.height = 128; const q = cv.getContext("2d");
  const gr = q.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, "rgba(255,238,196,0)"); gr.addColorStop(0.3, "rgba(255,238,196,0.5)"); gr.addColorStop(1, "rgba(255,228,170,0.95)");
  q.fillStyle = gr; q.fillRect(0, 0, 4, 128);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
  const g = new THREE.Group(); g.position.set(x, bottom, z); parent.add(g);
  const mats = [];
  for (const [f, o] of [[1, 0.025], [0.88, 0.025], [0.76, 0.03], [0.64, 0.03], [0.52, 0.035], [0.4, 0.04], [0.28, 0.045], [0.16, 0.05]]) {
    const m = new THREE.MeshBasicMaterial({ map: tx, color: "#ffe6b0", transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false });
    const cone = new THREE.Mesh(new THREE.CylinderGeometry(r * f * 1.5, r * f, top - bottom, 28, 1, true), m); cone.position.y = (top - bottom) / 2; cone.renderOrder = 3; cone.userData.o = o; g.add(cone); mats.push([m, o, cone]);
  }
  const spot = new THREE.SpotLight("#ffe2b0", 0, 60, 0.32, 0.7, 1); spot.position.set(x + 1.5, top, z + 2.5); spot.target.position.set(x, bottom, z); g.parent.add(spot, spot.target);
  g.userData.set = (k, narrow = 0, lightK = k) => {
    for (const [m, o, cone] of mats) { m.opacity = o * k; cone.scale.set(1 - 0.7 * narrow, 1, 1 - 0.7 * narrow); }
    spot.intensity = 26 * lightK; spot.angle = lerp(0.34, 0.1, narrow);
    g.visible = k > 0.01;
  };
  g.userData.set(0);
  return g;
}

// ------------------------------------------------------------------ the inner sanctum seen through the Lion Gate: the three figures in lamp glow on a plinth beyond the steps
// (puri_courtyard has steps going up behind the doors and open ground beyond: this builds the room the steps lead to)
export function innerSanctum(parent, { tiny = false, dz = 0, dx = 0 } = {}) {
  const g = new THREE.Group(); g.position.set(dx, 0, dz); parent.add(g);
  const gz = -17.4, py = 2.0;
  const stone = pbr("large_sandstone_blocks", [3, 1], "#f2b684", 0.95, { boost: 2.0 }), maroon = flat("#44140f", 0.9), trim = flat("#e0a21f", 0.5, { metalness: 0.4 });
  box(8.4, 2.2, 3.0, stone, 0, 0.9, gz, g);                                    // plinth, top at y = 2.0
  box(8.6, 0.12, 3.2, flat("#b3352a", 0.8), 0, py + 0.01, gz, g);
  box(11, 7.2, 0.4, maroon, 0, 3.6 + 0.0, gz - 1.7, g);                         // dark back wall
  box(11, 0.16, 0.5, trim, 0, 3.6, gz - 1.42, g); box(11, 0.16, 0.5, trim, 0, 0.9, gz - 1.42, g);
  for (const sx of [-1, 1]) { box(0.5, 7.2, 0.5, flat("#7a2a1c", 0.85), sx * 5.0, 3.6, gz - 1.2, g); box(0.5, 7.2, 3.4, stone, sx * 5.4, 3.6, gz, g); }
  box(11.2, 0.5, 3.4, stone, 0, 7.3, gz, g);                                    // a roof slab so the lamps stay under cover
  const figs = {};
  for (const [kind, x, s] of [["white", -2.3, 1.1], ["saffron", 0, 1.1], ["blue", 2.3, 1.1]]) {
    const f = woodFigure(kind); f.paint(1); f.group.position.set(x, py + 0.06, gz - 0.2); f.group.scale.setScalar(s); g.add(f.group); figs[kind] = f;
    glow(g, x, py + 1.3, gz - 1.1, 4.2, "#ffb86a", 0.22);
  }
  figs.saffron.halo.material.opacity = 0.35;
  for (let i = -4; i <= 4; i++) lamp(g, i * 0.9, py + 0.06, gz + 1.15, { s: 0.7, seed: i + 5 });
  for (const [x, y, z, p] of [[0, py + 2.6, gz + 1.0, 11], [-3.3, py + 2.0, gz + 1.1, 6], [3.3, py + 2.0, gz + 1.1, 6]]) { const l = new THREE.PointLight("#ffa850", p, 15, 1.5); l.position.set(x, y, z); g.add(l); }
  glow(g, 0, py + 2.0, gz + 1.4, 8, "#ffb050", 0.1);
  let tinyG = null;
  if (tiny) {
    tinyG = new THREE.Group(); tinyG.position.set(2.3, py + 0.06 + 0.88, gz - 0.2 + 0.44 * 1.1 + 0.08); g.add(tinyG);
    const disc = new THREE.Mesh(new THREE.CircleGeometry(0.26, 28), new THREE.MeshBasicMaterial({ color: "#fff0c0", transparent: true, opacity: 0.95, toneMapped: false, depthWrite: false })); tinyG.add(disc);
    const rim = new THREE.Mesh(new THREE.RingGeometry(0.26, 0.3, 28), new THREE.MeshBasicMaterial({ color: "#f4c02c", toneMapped: false, depthWrite: false })); rim.position.z = 0.001; tinyG.add(rim);
    const au = flat("#e0a21f", 0.3, { metalness: 0.7 });
    mesh(new THREE.SphereGeometry(0.05, 10, 8), au, 0, -0.07, 0.02, tinyG, { cast: false }).scale.set(1.4, 0.8, 0.8);     // seated body
    mesh(new THREE.CylinderGeometry(0.03, 0.045, 0.1, 8), au, 0, -0.01, 0.02, tinyG, { cast: false });                    // torso
    mesh(new THREE.SphereGeometry(0.03, 10, 8), au, 0, 0.07, 0.02, tinyG, { cast: false });                              // head
    mesh(new THREE.CylinderGeometry(0.018, 0.026, 0.04, 8), au, 0, 0.115, 0.02, tinyG, { cast: false });                 // crown
    for (let i = 0; i < 7; i++) { const a = (i / 6) * Math.PI - Math.PI; const p = mesh(new THREE.SphereGeometry(0.035, 8, 6), flat(i % 2 ? "#f28bae" : "#ffc7db", 0.6), Math.cos(a) * 0.1, -0.13 + Math.sin(a + Math.PI) * 0.015, 0.03, tinyG, { cast: false }); p.scale.set(0.7, 0.45, 0.5); }
    const lot = mesh(new THREE.SphereGeometry(0.018, 8, 6), flat("#f28bae", 0.5), 0.065, 0.02, 0.04, tinyG, { cast: false }); lot.scale.set(0.8, 1.3, 0.6);   // a lotus in the raised hand
    glow(tinyG, 0, 0, 0.03, 1.4, "#ffe6a0", 0.5);
  }
  return { group: g, figs, py, gz, tiny: tinyG };
}

// ------------------------------------------------------------------ a carrying litter for a wooden figure: two poles along z, a low platform, the figure on top.
// bearer slots (local x, z) are where the four servitors' shoulders go. Origin on the ground under the middle.
export function litter(parent, kind, { s = 0.8, Y = 0.72, L = 1.2 } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const wood = flat("#8a5a2c", 0.7), red = flat("#b3352a", 0.8);
  // the poles stop at the near bearers' hands (cameras are always on the +z side), so no pole end ever pokes across a face
  for (const sx of [-1, 1]) cyl(0.045, 0.045, 2 * L + 0.35, wood, sx * 0.62, Y, -0.125, g, { rx: Math.PI / 2 });
  for (const z of [-0.45, 0.45]) cyl(0.04, 0.04, 1.4, wood, 0, Y + 0.02, z, g, { rz: Math.PI / 2 });
  box(1.2, 0.1, 1.15, red, 0, Y + 0.1, 0, g); box(1.0, 0.06, 0.95, gold(), 0, Y + 0.18, 0, g);
  const f = woodFigure(kind); f.paint(1); f.group.scale.setScalar(s); f.group.position.set(0, Y + 0.21, 0); g.add(f.group);
  return { group: g, fig: f, slots: [[-0.62, L], [0.62, L], [-0.62, -L], [0.62, -L]], top: Y + 0.21 + f.h * s };
}
