// Shared 3D story objects of this film. Every animated part is a pure function of time.
//   mridanga3d(parent, s)      two-headed drum, about 0.62 m long x 0.34 m, lying along X; .userData.explode(k 0..1)
//   wrappedLoad(parent, i, s)  a tall shape completely wrapped in cloth and roped (never a figure or face)
//   loadElephant(E, h, i)      puts a wrapped load on an elephant() from lib.js
//   clothBundle(parent, s)     small tied cloth bundle
//   softGlow(parent, s)        warm pulsing glow: the only way the Brahma is ever shown
//   torch(parent, s, seed)     burning torch, origin at the grip; move it to actor.handPos(c.camera, "N")
import * as THREE from "three";
import { mesh, flat, glow, rnd } from "../world/kit.js";

const V2 = (a, b) => new THREE.Vector2(a, b);

function headTexture(black) {
  const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d");
  const ring = (r, fill) => { g.beginPath(); g.arc(128, 128, r, 0, 7); g.fillStyle = fill; g.fill(); };
  ring(128, "#8a5a32"); ring(112, "#e3c795"); ring(100, "#caa56e"); ring(94, "#ead3a6");
  if (black) { ring(52, "#4a3426"); ring(45, "#14100e"); } else { ring(40, "#efe3c6"); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// drum profile: [position along the axis, radius]; the two heads differ in size
const PROFILE = [[-0.31, 0.128], [-0.22, 0.156], [-0.09, 0.172], [0.03, 0.17], [0.15, 0.148], [0.24, 0.124], [0.31, 0.104]];
const radiusAt = (y) => { let i = 0; while (i < PROFILE.length - 2 && y > PROFILE[i + 1][0]) i++; const [a, ra] = PROFILE[i], [b, rb] = PROFILE[i + 1]; return ra + ((y - a) / (b - a)) * (rb - ra); };

export function mridanga3d(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g);
  const axis = new THREE.Group(); axis.rotation.z = Math.PI / 2; axis.scale.setScalar(s); g.add(axis); // local Y is the drum's axis
  const pts = PROFILE.map(([y, r]) => V2(r, y));
  const wood = new THREE.MeshStandardMaterial({ color: "#7A3A20", roughness: 0.5, metalness: 0.02 });
  const inside = new THREE.MeshStandardMaterial({ color: "#2a160c", roughness: 0.95, side: THREE.BackSide });
  const body = new THREE.Group(); axis.add(body);
  mesh(new THREE.LatheGeometry(pts, 40), wood, 0, 0, 0, body);
  mesh(new THREE.LatheGeometry(pts.map((p) => V2(p.x * 0.95, p.y)), 40), inside, 0, 0, 0, body);
  const leather = new THREE.MeshStandardMaterial({ color: "#4a2b18", roughness: 0.7 });
  const heads = [-1, 1].map((side) => {
    const r = side < 0 ? 0.128 : 0.104, h = new THREE.Group(); axis.add(h);
    const face = mesh(new THREE.CircleGeometry(r, 40), new THREE.MeshStandardMaterial({ map: headTexture(side > 0), roughness: 0.75, side: THREE.DoubleSide }), 0, side * 0.318, 0, h);
    face.rotation.x = -side * Math.PI / 2;
    mesh(new THREE.TorusGeometry(r, 0.013, 10, 40), leather, 0, side * 0.31, 0, h, { rx: Math.PI / 2 });
    return h;
  });
  const lace = new THREE.Group(); axis.add(lace);
  const strapMat = flat("#e8c084", 0.65), TEETH = 4, STEP = 0.6 / TEETH, SWING = 1.15;
  for (const face of [0, Math.PI]) { // one zig-zag cord on each long side
    const knots = [];
    for (let i = 0; i <= TEETH; i++) {
      knots.push([-0.3 + i * STEP, face - SWING]);
      if (i < TEETH) knots.push([-0.3 + (i + 0.5) * STEP, face + SWING]);
    }
    for (let i = 0; i < knots.length - 1; i++) {
      const [y0, a0] = knots[i], [y1, a1] = knots[i + 1];
      const curve = new THREE.CatmullRomCurve3(Array.from({ length: 12 }, (_, k) => {
        const u = k / 11, y = y0 + (y1 - y0) * u, a = a0 + (a1 - a0) * u, r = radiusAt(y) + 0.008;
        return new THREE.Vector3(Math.sin(a) * r, y, Math.cos(a) * r);
      }));
      mesh(new THREE.TubeGeometry(curve, 20, 0.0095, 7), strapMat, 0, 0, 0, lace);
    }
  }
  for (const y of [-0.296, 0.296]) mesh(new THREE.TorusGeometry(radiusAt(y) + 0.006, 0.01, 8, 40), strapMat, 0, y, 0, lace, { rx: Math.PI / 2 });
  const pegs = new THREE.Group(); axis.add(pegs);
  const dark = flat("#3e1c0e", 0.7);
  for (const face of [0, Math.PI]) for (let i = 0; i < TEETH; i++) for (const half of [0.25, 0.75]) {
    const y = -0.3 + (i + half) * STEP, r = radiusAt(y) + 0.008;
    const peg = mesh(new THREE.SphereGeometry(0.017, 10, 8), dark, Math.sin(face) * r, y, Math.cos(face) * r, pegs);
    peg.scale.set(1, 1.35, 0.55);
  }
  const cloth = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0.13, -0.27, 0.02], [0.2, -0.15, 0.04], [0.215, 0.01, 0.06], [0.19, 0.17, 0.04], [0.11, 0.28, 0.02]].map((p) => new THREE.Vector3(...p))), 40, 0.014, 8), flat("#b3261e", 0.8), 0, 0, 0, axis);
  g.userData.explode = (k) => {
    heads[0].position.y = -0.24 * k; heads[1].position.y = 0.24 * k;
    lace.scale.set(1 + 0.85 * k, 1, 1 + 0.85 * k); pegs.scale.set(1 + 1.5 * k, 1, 1 + 1.5 * k);
    cloth.position.x = 0.2 * k;
  };
  g.userData.parts = { body, heads, lace, pegs, strap: cloth };
  return g;
}

export function wrappedLoad(parent, i = 0, s = 1) {
  const g = new THREE.Group(); parent.add(g); g.scale.setScalar(s);
  // a draped cover: wide loose skirt, narrowing to a gathered knot; never hoops, which read as a barrel
  const pts = [V2(0.02, 0), V2(0.6, 0.01), V2(0.5, 0.22), V2(0.43, 0.6), V2(0.39, 0.95), V2(0.31, 1.25), V2(0.17, 1.45), V2(0.07, 1.53), V2(0.01, 1.55)];
  const radius = (y) => { let k = 1; while (k < pts.length - 2 && y > pts[k + 1].y) k++; const p0 = pts[k], p1 = pts[k + 1]; return p0.x + ((y - p0.y) / (p1.y - p0.y)) * (p1.x - p0.x); };
  const fold = (a, y) => 1 + (0.15 * Math.sin(a * 7 + i * 2.1 + y * 1.6) + 0.06 * Math.sin(a * 13 - y * 4 + i)) * Math.max(0.15, 1 - y / 1.45);
  const geo = new THREE.LatheGeometry(new THREE.SplineCurve(pts).getPoints(40), 56);
  const p = geo.attributes.position;
  for (let k = 0; k < p.count; k++) {
    const x = p.getX(k), y = p.getY(k), z = p.getZ(k), a = Math.atan2(x, z), f = fold(a, y);
    p.setXYZ(k, x * f, y, z * f * 0.84);
  }
  geo.computeVertexNormals();
  const color = ["#b9562f", "#d99a3c", "#8e3342"][i % 3];
  const cloth = new THREE.MeshStandardMaterial({ color, roughness: 0.97, side: THREE.DoubleSide });
  mesh(geo, cloth, 0, 0, 0, g);
  const rope = flat("#e2c78d", 1);
  const strand = (a0, turn, y0, y1) => {
    const curve = new THREE.CatmullRomCurve3(Array.from({ length: 24 }, (_, k) => {
      const u = k / 23, y = y0 + (y1 - y0) * u, a = a0 + turn * u, r = radius(Math.max(0.03, y)) * fold(a, y) + 0.018;
      return new THREE.Vector3(Math.sin(a) * r, y, Math.cos(a) * r * 0.84);
    }));
    mesh(new THREE.TubeGeometry(curve, 48, 0.016, 6), rope, 0, 0, 0, g);
  };
  for (const a0 of [0, Math.PI]) { strand(a0 + rnd(i, 3), 3.4, 0.3, 1.38); strand(a0 + rnd(i, 3), -3.4, 0.3, 1.38); }
  mesh(new THREE.TorusGeometry(0.08, 0.025, 8, 22), rope, 0, 1.52, 0, g, { rx: Math.PI / 2 });
  for (const side of [-1, 1]) mesh(new THREE.ConeGeometry(0.065, 0.26, 10), cloth, side * 0.07, 1.65, 0, g, { rz: -side * 0.45 });
  return g;
}

export function loadElephant(E, h = 3.4, i = 0) {
  const g = wrappedLoad(E.group, i, h / 3.6);
  g.position.set(-0.05 * h, h * 0.8, 0);
  return g;
}

export function clothBundle(parent, s = 1, color = "#d8641e") {
  const g = new THREE.Group(); parent.add(g); g.scale.setScalar(s);
  const geo = new THREE.SphereGeometry(0.11, 24, 18), p = geo.attributes.position;
  for (let k = 0; k < p.count; k++) {
    const x = p.getX(k), y = p.getY(k), z = p.getZ(k), a = Math.atan2(x, z), f = 1 + 0.08 * Math.sin(a * 7 + y * 40);
    p.setXYZ(k, x * f, y * 0.72, z * f);
  }
  geo.computeVertexNormals();
  const cloth = new THREE.MeshStandardMaterial({ color, roughness: 0.9 });
  mesh(geo, cloth, 0, 0.08, 0, g);
  mesh(new THREE.ConeGeometry(0.035, 0.08, 10), cloth, 0.01, 0.18, 0, g, { rz: -0.25 });
  mesh(new THREE.TorusGeometry(0.024, 0.008, 8, 18), flat("#f1d58a", 0.9), 0.005, 0.155, 0, g, { rx: Math.PI / 2 });
  return g;
}

export function softGlow(parent, s = 1) {
  const g = new THREE.Group(); parent.add(g);
  const core = glow(g, 0, 0, 0, 0.35 * s, "#fff1c4", 0.95), halo = glow(g, 0, 0, 0, 1.1 * s, "#ffb83a", 0.55);
  g.userData.tick = (t, camera) => {
    const b = 1 + 0.09 * Math.sin(t * 2.1) + 0.04 * Math.sin(t * 5.3);
    core.scale.setScalar(0.35 * s * b); halo.scale.setScalar(1.1 * s * b);
    if (camera) { // pull the light a little toward the lens, so the cloth or drum around it does not swallow it
      g.updateWorldMatrix(true, false);
      const d = g.worldToLocal(camera.position.clone()).setLength(0.3 * Math.max(s, 0.6));
      core.position.copy(d); halo.position.copy(d);
    }
  };
  g.userData.tick(0);
  return g;
}

export function torch(parent, s = 1, seed = 1) {
  const g = new THREE.Group(); parent.add(g); g.scale.setScalar(s);
  mesh(new THREE.CylinderGeometry(0.022, 0.028, 0.62, 8), flat("#5d3a1e", 0.9), 0, 0.12, 0, g);
  mesh(new THREE.CylinderGeometry(0.05, 0.034, 0.12, 10), flat("#33241a", 1), 0, 0.45, 0, g);
  const fire = (c, r, h, y) => mesh(new THREE.ConeGeometry(r, h, 10), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.92, depthWrite: false }), 0, y, 0, g, { cast: false, receive: false });
  const outer = fire("#ff7a14", 0.075, 0.28, 0.63), inner = fire("#ffe27a", 0.042, 0.18, 0.59);
  const halo = glow(g, 0, 0.62, 0, 0.9, "#ff9a2e", 0.75);
  g.userData.tick = (t) => {
    const f = 1 + 0.17 * Math.sin(t * 13 + seed * 7) + 0.11 * Math.sin(t * 23.7 + seed * 3);
    outer.scale.set(1, f, 1); inner.scale.set(1, 2 - f, 1);
    outer.rotation.z = 0.12 * Math.sin(t * 7.3 + seed); halo.scale.setScalar(0.9 * (0.85 + 0.17 * f));
  };
  g.userData.tick(0);
  return g;
}
