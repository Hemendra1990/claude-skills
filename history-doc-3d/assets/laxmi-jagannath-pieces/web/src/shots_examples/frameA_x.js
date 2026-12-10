// Helpers for frameA.js: held books facing the lens, falling paddy, a match.
import * as THREE from "three";
import { mesh, flat, glow, clamp, lerp } from "../world/kit.js";

// turn a book group (hinged, spine along z) so its pages face the camera, tilted back by `tilt` rad from flat
export function faceBook(c, g, x, y, z, tilt = 1.15, open = 0.85, roll = 0) {
  const cm = c.camera.position;
  g.rotation.order = "YXZ"; g.rotation.set(tilt, Math.atan2(cm.x - x, cm.z - z), roll);
  g.position.set(x, y, z); g.userData.open(open); return g;
}

// handful of paddy grains falling from `from` to `to` (Vector3s). show(k): k 0..1 stream strength, 0 hides it
export function grainStream(c, n = 18) {
  const grp = new THREE.Group(); c.add(grp);
  const gm = flat("#e3b53a", 0.6), geo = new THREE.SphereGeometry(0.0075, 5, 4).scale(0.6, 1.6, 0.6), ms = [];
  for (let i = 0; i < n; i++) ms.push(mesh(geo, gm, 0, 0, 0, grp, { cast: false }));
  return {
    group: grp,
    update(from, to, t, k = 1) {
      grp.visible = k > 0.01;
      ms.forEach((m, i) => {
        const s = (t * 1.6 + i / n) % 1, a = s * s;
        m.visible = i < n * k;
        m.position.set(lerp(from.x, to.x, s) + Math.sin(i * 7.1) * 0.012 * s, lerp(from.y, to.y, a), lerp(from.z, to.z, s) + Math.cos(i * 3.7) * 0.012 * s);
      });
    },
  };
}

// a wooden match with a flame; place with .position, lit by flame(k)
export function matchStick(c) {
  const g = new THREE.Group(); c.add(g);
  mesh(new THREE.CylinderGeometry(0.0022, 0.0022, 0.05, 5), flat("#d9bd86", 0.8), 0, 0, 0, g, { cast: false });
  mesh(new THREE.SphereGeometry(0.0045, 6, 5), flat("#b3201c", 0.7), 0, 0.027, 0, g, { cast: false });
  const fl = mesh(new THREE.ConeGeometry(0.007, 0.03, 6), new THREE.MeshBasicMaterial({ color: "#ffd25a" }), 0, 0.045, 0, g, { cast: false });
  const hl = glow(g, 0, 0.045, 0, 0.12, "#ffb050", 0.9);
  g.userData.flame = (k, t) => { fl.visible = hl.visible = k > 0.02; fl.scale.set(k, k * (1 + 0.2 * Math.sin(t * 30)), k); hl.scale.setScalar(0.12 * k); };
  g.userData.flame(0, 0);
  return g;
}

export const ease = (a, b, x) => { const u = clamp((x - a) / Math.max(b - a, 1e-4)); return u * u * (3 - 2 * u); };
export const seg = (x, a, b) => clamp((x - a) / Math.max(b - a, 1e-4));

// a cloth-wrapped, tied palm-leaf bundle, about 36 x 8 x 8 cm, lying on its long side with a cord knot on top. Origin: bottom centre.
export function clothBundle(c) {
  const g = new THREE.Group(); c.add(g);
  const cloth = flat("#c97a2a", 0.9), cloth2 = flat("#b5651f", 0.9), red = flat("#b3242c", 0.8), leaf = flat("#d9bb78", 0.9), edge = flat("#8a6a34", 0.9), cord = flat("#efe0b4", 0.8);
  mesh(new THREE.BoxGeometry(0.27, 0.074, 0.08), cloth, 0, 0.037, 0, g);                       // the wrapping cloth
  mesh(new THREE.BoxGeometry(0.255, 0.082, 0.07), cloth2, 0, 0.041, 0, g);                     // a fold of cloth on top
  for (const s of [-1, 1]) {                                                                  // the leaf stack showing at both ends
    mesh(new THREE.BoxGeometry(0.045, 0.062, 0.074), leaf, s * 0.157, 0.035, 0, g);
    for (let i = 0; i < 4; i++) mesh(new THREE.BoxGeometry(0.0462, 0.004, 0.0752), edge, s * 0.157, 0.012 + i * 0.015, 0, g, { cast: false });
  }
  for (const x of [-0.075, 0.075]) mesh(new THREE.BoxGeometry(0.018, 0.088, 0.088), red, x, 0.04, 0, g);   // two cord bands
  mesh(new THREE.SphereGeometry(0.022, 10, 8), cord, 0, 0.092, 0, g);                                       // the knot
  mesh(new THREE.BoxGeometry(0.05, 0.006, 0.01), cord, 0.03, 0.082, 0.012, g, { rz: -0.4, cast: false });  // loose cord ends
  mesh(new THREE.BoxGeometry(0.045, 0.006, 0.01), cord, -0.028, 0.083, -0.01, g, { rz: 0.5, cast: false });
  return g;
}
