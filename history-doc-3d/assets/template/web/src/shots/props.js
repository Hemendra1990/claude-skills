// Real 3D story objects: Gopal idol, jewelled throne, bell, trumpet, hill fort, copper plates.
import * as THREE from "three";
import { mesh, box, cyl, flat, gold, pbr, rnd } from "../world/kit.js";

const gem = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.08, metalness: 0.3, emissive: c, emissiveIntensity: 0.25 });
const lathe = (pts, s = 1) => new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a * s, b * s)), 28);

// Gopal: small black-stone Krishna with a flute on a lotus, about 1 unit tall
export function gopalIdol(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g);
  const stone = new THREE.MeshStandardMaterial({ color: "#2b3350", roughness: 0.32, metalness: 0.2 }), yellow = flat("#f5b514", 0.6), au = gold();
  const body = new THREE.Group(); body.scale.setScalar(s); g.add(body);
  mesh(lathe([[0, 0], [0.3, 0], [0.33, 0.07], [0.22, 0.12], [0, 0.12]]), au, 0, 0, 0, body);
  for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; mesh(new THREE.SphereGeometry(0.06, 10, 8), flat("#e8567a"), Math.cos(a) * 0.27, 0.1, Math.sin(a) * 0.27, body).scale.set(0.8, 0.55, 1.2); }
  cyl(0.045, 0.04, 0.34, stone, -0.07, 0.29, 0, body); cyl(0.045, 0.04, 0.36, stone, 0.08, 0.29, 0.05, body).rotation.z = 0.28;
  cyl(0.085, 0.17, 0.24, yellow, 0, 0.5, 0, body);
  cyl(0.1, 0.075, 0.24, stone, 0, 0.7, 0, body);
  mesh(new THREE.TorusGeometry(0.085, 0.016, 8, 28), au, 0, 0.77, 0.02, body, { rx: Math.PI / 2 - 0.5 });
  mesh(new THREE.SphereGeometry(0.115, 24, 18), stone, 0, 0.93, 0, body);
  for (const x of [-0.04, 0.045]) { mesh(new THREE.SphereGeometry(0.022, 10, 8), flat("#fffdf4"), x, 0.945, 0.1, body); mesh(new THREE.SphereGeometry(0.01, 8, 6), flat("#140a05"), x, 0.945, 0.121, body); }
  mesh(new THREE.TorusGeometry(0.028, 0.006, 6, 14, Math.PI), flat("#c8342c"), 0, 0.9, 0.11, body, { rz: Math.PI });
  cyl(0.07, 0.1, 0.1, au, 0, 1.05, 0, body); mesh(new THREE.SphereGeometry(0.035, 10, 8), au, 0, 1.12, 0, body);
  const feather = mesh(new THREE.SphereGeometry(0.06, 12, 10), gem("#12a06a"), 0.09, 1.16, 0, body); feather.scale.set(0.55, 1.5, 0.2); feather.rotation.z = -0.5;
  mesh(new THREE.SphereGeometry(0.022, 8, 6), gem("#2440c8"), 0.105, 1.185, 0.016, body);
  const flute = cyl(0.016, 0.016, 0.46, flat("#d8a12c"), 0.07, 0.86, 0.14, body); flute.rotation.z = Math.PI / 2 - 0.22;
  for (const [x, y, rz] of [[-0.11, 0.76, 0.9], [0.15, 0.76, -0.55]]) cyl(0.026, 0.024, 0.22, stone, x, y, 0.07, body, { rx: 0 }).rotation.set(-0.6, 0, rz);
  return g;
}

// jewel-studded throne, about 1.9 units tall; origin at floor centre
export function jewelThrone(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g);
  const b = new THREE.Group(); b.scale.setScalar(s); g.add(b);
  const au = gold(), red = flat("#b01828", 0.7);
  box(1.3, 0.22, 0.95, au, 0, 0.56, 0, b); box(1.1, 0.14, 0.8, red, 0, 0.73, 0.02, b);
  for (const x of [-0.56, 0.56]) for (const z of [-0.38, 0.38]) { cyl(0.07, 0.11, 0.46, au, x, 0.23, z, b); mesh(new THREE.SphereGeometry(0.12, 12, 10), au, x, 0.06, z, b).scale.y = 0.6; }
  const shape = new THREE.Shape(); shape.moveTo(-0.66, 0); shape.lineTo(-0.66, 0.78); shape.quadraticCurveTo(-0.62, 1.2, 0, 1.38); shape.quadraticCurveTo(0.62, 1.2, 0.66, 0.78); shape.lineTo(0.66, 0); shape.closePath();
  mesh(new THREE.ExtrudeGeometry(shape, { depth: 0.1, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03 }), au, 0, 0.62, -0.5, b);
  mesh(new THREE.PlaneGeometry(0.92, 0.82), red, 0, 1.15, -0.36, b);
  for (const x of [-0.66, 0.66]) { box(0.14, 0.16, 0.9, au, x, 0.98, 0, b); cyl(0.045, 0.045, 0.3, au, x, 0.8, 0.36, b); mesh(new THREE.SphereGeometry(0.11, 14, 12), au, x, 1.12, 0.42, b); }
  const cols = ["#e01c3a", "#1666d8", "#12a86a", "#f4f4ff"];
  for (let i = 0; i < 9; i++) { const a = (i / 8) * Math.PI; mesh(new THREE.OctahedronGeometry(0.062), gem(cols[i % 4]), -Math.cos(a) * 0.55, 1.55 + Math.sin(a) * 0.34, -0.34, b); }
  for (let i = 0; i < 6; i++) mesh(new THREE.OctahedronGeometry(0.055), gem(cols[(i + 1) % 4]), -0.5 + i * 0.2, 0.56, 0.5, b);
  mesh(new THREE.SphereGeometry(0.11, 14, 12), gem("#e01c3a"), 0, 2.08, -0.44, b);
  return g;
}

export function bell(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g);
  const swing = new THREE.Group(); g.add(swing);
  const brass = new THREE.MeshStandardMaterial({ color: "#c9932e", metalness: 0.9, roughness: 0.28 });
  mesh(lathe([[0.2, -0.42], [0.17, -0.36], [0.13, -0.22], [0.11, -0.08], [0.06, -0.01], [0, 0]], s), brass, 0, -0.14 * s, 0, swing);
  cyl(0.012 * s, 0.012 * s, 0.16 * s, brass, 0, -0.07 * s, 0, swing); mesh(new THREE.SphereGeometry(0.045 * s, 10, 8), brass, 0, -0.55 * s, 0, swing);
  g.userData.swing = (a) => (swing.rotation.z = a);
  return g;
}

// long temple trumpet pointing +x from its mouthpiece
export function trumpet(parent, len = 1.5) {
  const g = new THREE.Group(); parent.add(g);
  const brass = new THREE.MeshStandardMaterial({ color: "#e0a934", metalness: 0.9, roughness: 0.22 });
  cyl(0.03, 0.025, len, brass, len / 2, 0, 0, g).rotation.z = -Math.PI / 2;
  const flare = mesh(lathe([[0.03, 0], [0.05, 0.12], [0.1, 0.22], [0.2, 0.28]]), brass, len, 0, 0, g); flare.rotation.z = -Math.PI / 2; flare.material.side = THREE.DoubleSide;
  for (const x of [0.35, 0.7, 1.05]) mesh(new THREE.TorusGeometry(0.04, 0.012, 8, 18), brass, x, 0, 0, g, { ry: Math.PI / 2 });
  return g;
}

// distant hill with a walled fort on top
export function hillFort(parent, x, z, { r = 28, h = 22, color = "#6d2b8f" } = {}) {
  const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g);
  const geo = new THREE.SphereGeometry(1, 56, 28, 0, Math.PI * 2, 0, Math.PI / 2);
  const P_ = geo.attributes.position;
  const bump = (x, y, z) => 1 + (Math.sin(x * 9 + z * 4) * Math.sin(z * 11 - y * 6) * 0.11 + Math.sin(x * 23 - z * 19) * 0.04) * (1 - y * y);
  for (let i = 0; i < P_.count; i++) { const x = P_.getX(i), y = P_.getY(i), z = P_.getZ(i), k = bump(x, y, z); P_.setXYZ(i, x * k, y, z * k); }
  geo.computeVertexNormals();
  const mound = mesh(geo, pbr("clay_plaster", 10, "#b89260", 1, { boost: 1.3 }), 0, -1, 0, g); mound.scale.set(r, h + 1, r);
  const crown = new THREE.IcosahedronGeometry(1, 1), leaf = [flat("#3f7a30", 0.95), flat("#5c9436", 0.95)], rock = flat("#9a8672", 0.95);
  for (let i = 0; i < 260; i++) {
    const a = rnd(i, 1) * 6.283, v = 0.04 + rnd(i, 2) * 0.82, rad = Math.sqrt(1 - v * v), k = bump(Math.sin(a) * rad, v, Math.cos(a) * rad);
    const s = 0.7 + rnd(i, 3) * 1.4;
    mesh(crown, i % 7 === 0 ? rock : leaf[i % 2], Math.sin(a) * rad * k * r, v * (h + 1) - 1 + s * 0.4, Math.cos(a) * rad * k * r, g).scale.set(s, s * 0.8, s);
  }
  const stone = pbr("large_sandstone_blocks", [2, 1], "#e0b890", 0.95, { boost: 1.5 });
  const R = r * 0.36, y = h * 0.9;
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * Math.PI * 2, px = Math.sin(a) * R, pz = Math.cos(a) * R;
    cyl(R * 0.11, R * 0.13, h * 0.3, stone, px, y + h * 0.08, pz, g, { seg: 10 });
    box(R * 0.66, h * 0.2, R * 0.14, stone, Math.sin(a + Math.PI / 10) * R * 0.96, y + h * 0.05, Math.cos(a + Math.PI / 10) * R * 0.96, g, { ry: a + Math.PI / 10 });
  }
  box(R * 0.8, h * 0.34, R * 0.7, stone, 0, y + h * 0.2, 0, g);
  cyl(0.18, 0.22, h * 0.4, flat("#4a2a14"), 0, y + h * 0.55, 0, g);
  const cloth = mesh(new THREE.PlaneGeometry(h * 0.28, h * 0.15, 8, 2), new THREE.MeshStandardMaterial({ color, side: THREE.DoubleSide, roughness: 0.8 }), h * 0.14, y + h * 0.66, 0, g);
  g.userData = { top: y + h * 0.4, flag: cloth };
  return g;
}

// copper-plate grant: three engraved plates on a ring with a royal seal. userData.draw(k) engraves 0..1
export function copperPlates(c) {
  const g = new THREE.Group(); c.add(g);
  const cu = new THREE.MeshStandardMaterial({ color: "#c8703c", metalness: 0.85, roughness: 0.34 });
  const cv = document.createElement("canvas"); cv.width = 1024; cv.height = 440; const q = cv.getContext("2d");
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  const face = new THREE.MeshStandardMaterial({ map: tx, metalness: 0.6, roughness: 0.45 });
  const LINES = ["ଶ୍ରୀ ଜଗନ୍ନାଥ ଶରଣଂ", "ବୀର ଶ୍ରୀ ଗଜପତି ଗଉଡେଶ୍ୱର", "ନବକୋଟି କର୍ଣ୍ଣାଟ କଳବର୍ଗେଶ୍ୱର", "ପୁରୁଷୋତ୍ତମ ଦେବ ମହାରାଜା", "ଭୂମି ଦାନ ତାମ୍ରଶାସନ"];
  const total = LINES.reduce((n, l) => n + [...l].length, 0);
  const draw = (k = 1) => {
    q.fillStyle = "#c07440"; q.fillRect(0, 0, 1024, 440); q.strokeStyle = "#5c2a10"; q.lineWidth = 8; q.strokeRect(18, 18, 988, 404);
    q.fillStyle = "#3c1806"; q.font = '700 48px "Noto Sans Oriya"';
    let left = Math.round(k * total);
    LINES.forEach((s, i) => { const ch = [...s]; const n = Math.max(0, Math.min(ch.length, left)); if (n) q.fillText(ch.slice(0, n).join(""), 100, 92 + i * 74); left -= ch.length; });
    tx.needsUpdate = true;
  };
  draw(1);
  const plates = [0, 1, 2].map((i) => { const p = new THREE.Mesh(new THREE.BoxGeometry(0.86, 0.016, 0.37), [cu, cu, face, cu, cu, cu]); p.position.set(i * 0.03, i * 0.024, -i * 0.02); p.rotation.y = -0.07 + i * 0.05; p.castShadow = true; g.add(p); return p; });
  const ring = mesh(new THREE.TorusGeometry(0.13, 0.016, 12, 40), cu, -0.46, 0.09, -0.02, g, { rx: Math.PI / 2 - 0.5, ry: 0.4 });
  const seal = new THREE.Group(); seal.position.set(-0.49, 0.04, 0.14); g.add(seal);
  cyl(0.085, 0.095, 0.04, cu, 0, 0, 0, seal, { seg: 30 }); mesh(new THREE.TorusGeometry(0.062, 0.008, 8, 30), gold(), 0, 0.024, 0, seal, { rx: Math.PI / 2 }); mesh(new THREE.SphereGeometry(0.03, 14, 10), gold(), 0, 0.024, 0, seal).scale.set(1, 0.5, 1.2);
  g.userData = { draw, plates, ring, seal };
  return g;
}

export { lathe, gem };
