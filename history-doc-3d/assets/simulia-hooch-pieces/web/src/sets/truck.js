// A small Indian goods truck (mini-truck / pickup class), built for night shots: rounded white cab with windscreen,
// side windows, mirrors, headlamps that glow and throw a visible beam, red tail lamps, bumpers, mudguards, real rubber
// tyres with hubs, a flat bed with side boards, blue plastic drums under a rope-tied tarpaulin, and suspension that only
// follows the road. No badges, no number plate, no driver.
//
//   const truck = goodsTruck(c.root);                       // nose toward +x, wheels on y = 0, origin mid-wheelbase
//   truck.position.set(x, 0, z); truck.rotation.y = yaw;     // yaw = atan2(-dz, dx) of the heading
//   truck.userData.run(t, s, speed);                         // t film time, s metres driven so far, speed m/s
//   truck.userData.heads(k);                                 // headlamps 0..1
//   driveAlong(truck, curve, s, speed);                      // place it on a CatmullRom curve by distance
//   const dust = driveDust(c, { pos: (L) => [x, z], speed: (L) => m/s }); dust(L);   // kicked-up dust behind the wheels
import * as THREE from "three";
import { mesh, box, cyl, flat, glow, glowTexture, rnd, clamp, lerp, smooth } from "../world/kit.js";

const R = 0.335;                                      // tyre radius
const AXLE = { front: 1.2, rear: -1.0 }, TRACK = 0.8; // axle x, wheel centre |z|
const BED = { x0: -2.2, x1: 0.26, floor: 0.8, top: 1.12, half: 0.76 };

const canvasTex = (w, h, draw) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h; draw(cv.getContext("2d"), w, h);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
};
// rounded polygon outline (corner radius r) as a Shape
function roundPoly(pts, r = 0.04) {
  const sh = new THREE.Shape(), n = pts.length;
  for (let i = 0; i < n; i++) {
    const p = pts[(i + n - 1) % n], c = pts[i], q = pts[(i + 1) % n];
    const a = new THREE.Vector2(p[0] - c[0], p[1] - c[1]), b = new THREE.Vector2(q[0] - c[0], q[1] - c[1]);
    const ra = Math.min(r, a.length() / 2), rb = Math.min(r, b.length() / 2); a.normalize(); b.normalize();
    const s = [c[0] + a.x * ra, c[1] + a.y * ra], e = [c[0] + b.x * rb, c[1] + b.y * rb];
    if (i === 0) sh.moveTo(s[0], s[1]); else sh.lineTo(s[0], s[1]);
    sh.quadraticCurveTo(c[0], c[1], e[0], e[1]);
  }
  sh.closePath(); return sh;
}
// vertex colours top to bottom: a faint sky reflection in the glass
function skyShade(geo, top = "#33465e", bottom = "#0a1017") {
  geo.computeBoundingBox(); const { min, max } = geo.boundingBox, a = new THREE.Color(top), b = new THREE.Color(bottom), c = new THREE.Color(), pos = geo.attributes.position, col = [];
  for (let i = 0; i < pos.count; i++) { c.copy(b).lerp(a, Math.pow((pos.getY(i) - min.y) / Math.max(1e-3, max.y - min.y), 1.6)); col.push(c.r, c.g, c.b); }
  geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); return geo;
}
const additive = (color, opacity, map = null) => new THREE.MeshBasicMaterial({ color, map, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });

// the road: gentle bumps fixed to the ground, so the two axles meet each one at different moments
export const roadBump = (s) => 0.5 * (0.020 * Math.sin(s * 2.9 + 0.7) + 0.014 * Math.sin(s * 6.3 + 2.1) + 0.010 * Math.sin(s * 11.7 + 4.0) + 0.012 * Math.max(0, Math.sin(s * 1.3)) ** 3);

let tyreTex = null;
const treadTexture = () => tyreTex ||= (() => {
  const tx = canvasTex(256, 64, (q, w, h) => {
    q.fillStyle = "#17161a"; q.fillRect(0, 0, w, h); q.strokeStyle = "#34323a"; q.lineWidth = 7; q.lineCap = "round";
    for (let i = 0; i < 16; i++) { const x = (i + 0.5) * (w / 16); q.beginPath(); q.moveTo(x - 10, h * 0.1); q.lineTo(x, h * 0.5); q.lineTo(x - 10, h * 0.9); q.stroke(); }
    q.strokeStyle = "#0c0b0e"; q.lineWidth = 3; q.beginPath(); q.moveTo(0, h * 0.5); q.lineTo(w, h * 0.5); q.stroke();
  });
  tx.wrapS = THREE.RepeatWrapping; return tx;
})();

function wheel(parent, side, x) {
  const g = new THREE.Group(); g.position.set(x, R, side * TRACK); parent.add(g);
  const spin = new THREE.Group(); g.add(spin);
  const rubber = flat("#1b1a1f", 0.86), steel = flat("#c9ced4", 0.38, { metalness: 0.55 }), dark = flat("#2b2e35", 0.6);
  const prof = [[0.19, -0.085], [0.27, -0.09], [0.315, -0.075], [0.335, -0.04], [0.337, 0], [0.335, 0.04], [0.315, 0.075], [0.27, 0.09], [0.19, 0.085]].map(([a, b]) => new THREE.Vector2(a, b));
  mesh(new THREE.LatheGeometry(prof, 36).rotateX(Math.PI / 2), rubber, 0, 0, 0, spin);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.3385, 0.3385, 0.12, 48, 1, true).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ map: treadTexture(), roughness: 0.95 }));
  band.castShadow = true; spin.add(band);
  const face = side;                                              // outward z direction
  mesh(new THREE.CylinderGeometry(0.205, 0.205, 0.17, 32).rotateX(Math.PI / 2), steel, 0, 0, 0, spin);
  mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.02, 32).rotateX(Math.PI / 2), dark, 0, 0, face * 0.083, spin);
  for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; mesh(new THREE.CircleGeometry(0.03, 14), flat("#0e0f12", 0.9), Math.cos(a) * 0.135, Math.sin(a) * 0.135, face * 0.094, spin, { ry: face > 0 ? 0 : Math.PI, cast: false }); }
  mesh(new THREE.CylinderGeometry(0.075, 0.085, 0.045, 24).rotateX(Math.PI / 2), steel, 0, 0, face * 0.1, spin);
  for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2 + 0.3; mesh(new THREE.CylinderGeometry(0.011, 0.011, 0.03, 6).rotateX(Math.PI / 2), flat("#7d838c", 0.4, { metalness: 0.6 }), Math.cos(a) * 0.105, Math.sin(a) * 0.105, face * 0.105, spin, { cast: false }); }
  return { g, spin };
}

// mudguard: a thick arch over the wheel, in body colour
function arch(parent, x, side, paint, w = 0.24, flare = 0.07) {
  const sh = new THREE.Shape(), r0 = R + 0.035, r1 = R + flare;
  const a0 = 0.25, a1 = Math.PI - 0.25;
  sh.moveTo(Math.cos(a0) * r1, Math.sin(a0) * r1); sh.absarc(0, 0, r1, a0, a1, false); sh.lineTo(Math.cos(a1) * r0, Math.sin(a1) * r0); sh.absarc(0, 0, r0, a1, a0, true); sh.closePath();
  const geo = new THREE.ExtrudeGeometry(sh, { depth: w, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 2, curveSegments: 18 });
  const m = mesh(geo, paint, x, R, side * TRACK - w / 2, parent); m.castShadow = true; return m;
}

// blue plastic drum, plain
function drum(parent, x, z, s = 0.98) {
  const g = new THREE.Group(); g.position.set(x, BED.floor + 0.03, z); parent.add(g);
  const m = flat("#2e72bd", 0.5);
  cyl(0.32 * s, 0.32 * s, 0.9 * s, m, 0, 0.45 * s, 0, g, { seg: 22 });
  for (const h of [0.22, 0.68]) mesh(new THREE.TorusGeometry(0.325 * s, 0.022 * s, 6, 24), m, 0, h * s, 0, g, { rx: Math.PI / 2 });
  cyl(0.26 * s, 0.26 * s, 0.05 * s, flat("#1c2430", 0.6), 0, 0.915 * s, 0, g, { seg: 22 });
  mesh(new THREE.CylinderGeometry(0.05 * s, 0.05 * s, 0.03 * s, 12), flat("#3a4656", 0.5), 0.12 * s, 0.95 * s, 0.06 * s, g);
  return g;
}

// tarpaulin over the two rear rows of drums, tied down with rope; its tail flaps with the wind of the drive
function tarpaulin(parent, color) {
  const mid = [[0, 1.725], [0.17, 1.752], [0.34, 1.768], [0.52, 1.74], [0.65, 1.63], [0.73, 1.42], [0.79, 1.18], [0.82, 1.02], [0.83, 0.94]];
  const cum = [0]; for (let i = 1; i < mid.length; i++) cum.push(cum[i - 1] + Math.hypot(mid[i][0] - mid[i - 1][0], mid[i][1] - mid[i - 1][1]));
  const total = cum[cum.length - 1];
  const section = (f) => {                                          // f 0..1 by arc length from the centre line outward
    const a = f * total; let i = 1; while (i < cum.length - 1 && a > cum[i]) i++;
    const k = clamp((a - cum[i - 1]) / (cum[i] - cum[i - 1])); return [lerp(mid[i - 1][0], mid[i][0], k), lerp(mid[i - 1][1], mid[i][1], k)];
  };
  const X0 = -2.24, X1 = -0.5, NX = 44, NZ = 30;
  const geo = new THREE.PlaneGeometry(1, 1, NX, NZ);
  const base = geo.attributes.position.array.slice();
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.82, side: THREE.DoubleSide });
  const tarp = new THREE.Mesh(geo, mat); tarp.castShadow = true; tarp.receiveShadow = true; tarp.frustumCulled = false; parent.add(tarp);
  const fold = (x, f, side) => {                                    // surface point: x along the truck, f across, side +-1
    const [az, y0] = section(f);
    const rows = [-1.56, -0.88], ridge = Math.max(...rows.map((r) => Math.max(0, Math.cos(((x - r) / 0.68) * Math.PI * 2)))) * 0.028 * (1 - smooth(0.36, 0.66, az));
    const crease = 0.011 * Math.sin(x * 17 + az * 11) * (1 - smooth(0.65, 0.8, az));
    return [x, y0 + ridge + crease, side * az];
  };
  const set = (t, speed) => {
    const p = geo.attributes.position, flap = 0.2 + 0.8 * clamp(speed / 6);
    for (let i = 0; i < p.count; i++) {
      const u = base[i * 3] + 0.5, v = base[i * 3 + 1] * 2;           // u 0 tail .. 1 front, v -1 .. 1
      const x = lerp(X0, X1, u), side = Math.sign(v) || 1, f = Math.abs(v);
      let [px, py, pz] = fold(x, f, side);
      const tail = 1 - smooth(0.0, 0.1, u);                           // the last 17 cm hang over the tailgate
      if (tail > 0) {
        const w = 0.5 + 0.5 * Math.sin(t * 13 + f * 4 + u * 20);
        py -= tail * (0.16 + 0.08 * w * flap); px -= tail * (0.05 + 0.1 * flap * (0.4 + 0.6 * w));
      }
      const edge = smooth(0.62, 1.0, f);                              // loose side skirts shiver
      pz *= 1 + 0.03 * smooth(0.55, 0.8, f); pz += side * edge * 0.015 * flap * Math.sin(t * 17 + x * 6);
      py += edge * 0.01 * flap * Math.sin(t * 11 + x * 8 + side);
      p.setXYZ(i, px, py, pz);
    }
    p.needsUpdate = true; geo.computeVertexNormals();
  };
  // ropes over the tarp: crossing at three places and along each side, with knots at the hooks
  const rope = flat("#d2bf8e", 0.85);
  const tube = (pts, r = 0.011) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([a, b, c]) => new THREE.Vector3(a, b, c))), 40, r, 5), rope, 0, 0, 0, parent, { cast: false });
  for (const x of [-1.95, -1.22, -0.62]) {
    const pts = []; for (let i = 0; i <= 14; i++) { const f = i / 14, [, y, z] = fold(x, Math.abs(f * 2 - 1), f < 0.5 ? -1 : 1); pts.push([x, y + 0.016, z * 1.012]); }
    tube(pts);
    for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.026, 8, 6), rope, x, 0.97, s * 0.84, parent, { cast: false });
  }
  for (const s of [-1, 1]) { const pts = []; for (let i = 0; i <= 10; i++) { const x = lerp(-2.1, -0.55, i / 10), [, y, z] = fold(x, 0.7, s); pts.push([x, y + 0.012, z * 1.01]); } tube(pts, 0.009); }
  // rolled front edge of the tarp, tied
  const roll = mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.34, 10).rotateX(Math.PI / 2), mat, X1, 1.7, 0, parent, { cast: false });
  set(0, 0);
  return { run: set, roll };
}

export function goodsTruck(parent, { body = "#ebe8dd", stripe = "#2b6cb0", tarp = "#8b8350", drums = true, lights = true } = {}) {
  const root = new THREE.Group(); parent.add(root);
  const paint = new THREE.MeshStandardMaterial({ color: body, roughness: 0.4, metalness: 0.12 });
  const blue = flat(stripe, 0.45), black = flat("#17181c", 0.7), steel = flat("#8d939c", 0.4, { metalness: 0.6 });
  const glass = new THREE.MeshStandardMaterial({ color: "#ffffff", vertexColors: true, roughness: 0.1, metalness: 0.4, side: THREE.DoubleSide, envMapIntensity: 1.5 });
  const chassis = new THREE.Group(); root.add(chassis);
  const bodyG = new THREE.Group(); root.add(bodyG);                  // everything that rides on the springs

  // ---------------------------------------------------------- cab: one rounded extrusion
  const prof = new THREE.Shape();
  prof.moveTo(0.36, 0.64); prof.lineTo(0.36, 1.66); prof.quadraticCurveTo(0.36, 1.78, 0.48, 1.78); prof.lineTo(1.02, 1.78);
  prof.quadraticCurveTo(1.12, 1.78, 1.17, 1.71); prof.lineTo(1.5, 1.22); prof.quadraticCurveTo(1.54, 1.16, 1.6, 1.15); prof.lineTo(1.7, 1.11);
  prof.quadraticCurveTo(1.74, 1.09, 1.74, 1.03); prof.lineTo(1.74, 0.72); prof.quadraticCurveTo(1.74, 0.64, 1.66, 0.64); prof.closePath();
  const cabGeo = new THREE.ExtrudeGeometry(prof, { depth: 1.34, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.06, bevelSegments: 5, curveSegments: 12 }).translate(0, 0, -0.67);
  const cab = mesh(cabGeo, paint, 0, 0, 0, bodyG);
  const W = 0.753;                                                    // z of the cab's side surface
  const deco = (geo, mat, side) => { const m = new THREE.Mesh(geo, mat); m.position.z = side * W; if (side < 0) m.scale.z = -1; m.castShadow = false; bodyG.add(m); return m; };
  for (const side of [-1, 1]) {
    deco(skyShade(new THREE.ShapeGeometry(roundPoly([[0.54, 1.27], [1.43, 1.27], [1.13, 1.7], [0.54, 1.7]], 0.045), 8)), glass, side);
    const stripeGeo = new THREE.ShapeGeometry(roundPoly([[0.42, 0.95], [1.78, 0.95], [1.78, 1.03], [0.42, 1.03]], 0.01), 4);
    const st = deco(stripeGeo, blue, side); st.position.z += side * 0.0015;
    box(0.012, 1.0, 0.012, black, 0.5, 1.15, side * (W + 0.002), bodyG, { cast: false });                  // door seams
    box(0.012, 0.52, 0.012, black, 1.43, 0.9, side * (W + 0.002), bodyG, { cast: false });
    box(0.9, 0.012, 0.012, black, 0.97, 0.66, side * (W + 0.002), bodyG, { cast: false });
    box(0.11, 0.022, 0.03, black, 0.62, 1.06, side * (W + 0.012), bodyG);                                  // door handle
    // mirror: stalk and a dark rounded head
    box(0.025, 0.025, 0.16, black, 1.36, 1.42, side * (W + 0.07), bodyG);
    box(0.045, 0.2, 0.12, black, 1.35, 1.38, side * (W + 0.17), bodyG);
    mesh(new THREE.PlaneGeometry(0.115, 0.17), glass, 1.372, 1.38, side * (W + 0.17), bodyG, { ry: Math.PI / 2, cast: false });
    // amber side indicator
    mesh(new THREE.CircleGeometry(0.022, 10), new THREE.MeshStandardMaterial({ color: "#2a1a05", emissive: "#ff9a1a", emissiveIntensity: 0.9 }), 1.7, 1.0, side * (W + 0.003), bodyG, { cast: false, ry: side > 0 ? 0 : Math.PI });
  }
  // windscreen on the sloped face: normal (0.81, 0.585)
  const ws = skyShade(new THREE.ShapeGeometry(roundPoly([[-0.64, -0.24], [0.64, -0.24], [0.64, 0.24], [-0.64, 0.24]], 0.07), 8).rotateY(Math.PI / 2).rotateZ(0.6));
  mesh(ws, glass, 1.3875, 1.5, 0, bodyG, { cast: false });
  // rear cab window
  mesh(skyShade(new THREE.ShapeGeometry(roundPoly([[-0.34, -0.14], [0.34, -0.14], [0.34, 0.14], [-0.34, 0.14]], 0.04), 6).rotateY(-Math.PI / 2)), glass, 0.296, 1.5, 0, bodyG, { cast: false });
  // front: grille, headlamps, indicators, bumper
  box(0.014, 0.16, 0.74, flat("#15171b", 0.6), 1.804, 0.82, 0, bodyG, { cast: false });
  for (let i = 0; i < 4; i++) box(0.02, 0.012, 0.7, flat("#3b3f47", 0.4, { metalness: 0.5 }), 1.808, 0.76 + i * 0.04, 0, bodyG, { cast: false });
  box(0.012, 0.025, 0.12, flat("#15171b", 0.5), 1.805, 1.0, 0, bodyG, { cast: false });
  const lamps = [], lampMat = new THREE.MeshStandardMaterial({ color: "#ece6cf", emissive: "#fff1c0", emissiveIntensity: 2.4, roughness: 0.2 });
  for (const s of [-1, 1]) {
    mesh(new THREE.CylinderGeometry(0.085, 0.09, 0.05, 24).rotateZ(Math.PI / 2), lampMat, 1.81, 0.92, s * 0.52, bodyG, { cast: false });
    mesh(new THREE.TorusGeometry(0.095, 0.012, 8, 28).rotateY(Math.PI / 2), steel, 1.822, 0.92, s * 0.52, bodyG, { cast: false });
    mesh(new THREE.SphereGeometry(0.02, 8, 6), new THREE.MeshStandardMaterial({ color: "#2a1a05", emissive: "#ff9a1a", emissiveIntensity: 1.2 }), 1.81, 0.92, s * 0.67, bodyG, { cast: false });
    lamps.push(glow(bodyG, 1.9, 0.92, s * 0.52, 0.95, "#fff0c0", 0.85));
  }
  mesh(new THREE.CapsuleGeometry(0.06, 1.42, 6, 14).rotateX(Math.PI / 2), flat("#3a3d44", 0.5, { metalness: 0.4 }), 1.86, 0.46, 0, bodyG);
  for (const s of [-1, 1]) box(0.1, 0.16, 0.05, black, 1.83, 0.5, s * 0.68, bodyG);

  // ---------------------------------------------------------- bed
  const bedLen = BED.x1 - BED.x0, bedC = (BED.x0 + BED.x1) / 2;
  box(bedLen, 0.07, 1.56, flat("#5a4a3a", 0.8), bedC, BED.floor - 0.035, 0, bodyG);                           // wooden floor
  box(bedLen + 0.04, 0.06, 1.62, flat("#25272d", 0.7), bedC, BED.floor - 0.1, 0, bodyG);                       // frame under it
  for (const s of [-1, 1]) {
    box(bedLen, BED.top - BED.floor - 0.03, 0.04, paint, bedC, (BED.top + BED.floor) / 2 - 0.005, s * BED.half, bodyG);
    box(bedLen + 0.02, 0.04, 0.075, paint, bedC, BED.top, s * BED.half, bodyG);
    box(bedLen, 0.05, 0.043, blue, bedC, BED.floor + 0.06, s * (BED.half + 0.001), bodyG, { cast: false });   // stripe along the board foot
    for (let i = 0; i < 6; i++) box(0.035, BED.top - BED.floor - 0.05, 0.012, flat("#d6d2c4", 0.5), BED.x0 + 0.16 + i * 0.43, (BED.top + BED.floor) / 2, s * (BED.half + 0.02), bodyG, { cast: false });
    box(0.06, BED.top - BED.floor + 0.02, 0.1, paint, BED.x0 + 0.02, (BED.top + BED.floor) / 2, s * BED.half, bodyG);   // corner posts
  }
  box(0.04, BED.top - BED.floor - 0.03, 1.5, paint, BED.x0 + 0.02, (BED.top + BED.floor) / 2 - 0.005, 0, bodyG);   // tailgate
  box(0.075, 0.04, 1.58, paint, BED.x0 + 0.02, BED.top, 0, bodyG);
  box(0.044, 0.05, 1.5, blue, BED.x0 - 0.001, BED.floor + 0.06, 0, bodyG, { cast: false });
  for (const s of [-1, 1]) box(0.03, 0.05, 0.05, steel, BED.x0 - 0.03, BED.top - 0.05, s * 0.45, bodyG);   // latches
  // drums: front pair visible, the rest under the tarp
  if (drums) for (const x of [-1.56, -0.88, -0.2]) for (const z of [-0.36, 0.36]) drum(bodyG, x, z);
  const tp = tarpaulin(bodyG, tarp);
  // ---------------------------------------------------------- rear: tail lamps, bumper, mudflaps
  const tailMat = new THREE.MeshStandardMaterial({ color: "#3a0a08", emissive: "#ff2418", emissiveIntensity: 2.6, roughness: 0.3 });
  const tails = [];
  for (const s of [-1, 1]) {
    mesh(new THREE.BoxGeometry(0.05, 0.2, 0.1), tailMat, BED.x0 - 0.03, 0.96, s * 0.7, bodyG, { cast: false });
    box(0.03, 0.05, 0.06, flat("#e8e2cc", 0.3), BED.x0 - 0.03, 0.78, s * 0.7, bodyG, { cast: false });
    tails.push(glow(bodyG, BED.x0 - 0.12, 0.96, s * 0.7, 0.62, "#ff3a2a", 0.8));
  }
  box(0.14, 0.13, 1.6, flat("#2f3238", 0.6), BED.x0 - 0.04, 0.55, 0, bodyG);
  for (const s of [-1, 1]) box(0.02, 0.3, 0.34, black, AXLE.rear - 0.42, 0.34, s * (TRACK + 0.02), chassis);   // mudflaps
  // ---------------------------------------------------------- chassis: rails, axles, springs, exhaust, tyres
  for (const s of [-1, 1]) {
    box(3.95, 0.11, 0.09, black, -0.15, 0.56, s * 0.42, chassis);
    box(0.95, 0.025, 0.07, flat("#2a2c31", 0.5, { metalness: 0.5 }), AXLE.rear, 0.47, s * 0.6, chassis);          // leaf spring
    cyl(0.012, 0.012, 0.3, steel, AXLE.rear + 0.2, 0.4, s * 0.72, chassis, { rz: 0.15 });                         // shocker
  }
  box(3.9, 0.07, 1.2, flat("#141519", 0.8), -0.15, 0.5, 0, chassis, { cast: false });                             // dark underside: no daylight under the bed
  cyl(0.04, 0.04, TRACK * 2, flat("#202228", 0.5), AXLE.rear, R, 0, chassis, { rx: Math.PI / 2 });
  cyl(0.04, 0.04, TRACK * 2, flat("#202228", 0.5), AXLE.front, R, 0, chassis, { rx: Math.PI / 2 });
  mesh(new THREE.SphereGeometry(0.12, 12, 10), flat("#202228", 0.5), AXLE.rear, R, 0, chassis);
  cyl(0.032, 0.032, 2.6, flat("#4a4d55", 0.45, { metalness: 0.6 }), -0.9, 0.46, 0.34, chassis, { rz: Math.PI / 2 });   // exhaust
  const wheels = [];
  for (const [x, label] of [[AXLE.front, "f"], [AXLE.rear, "r"]]) for (const s of [-1, 1]) { const w = wheel(chassis, s, x); wheels.push({ ...w, x, label }); arch(bodyG, x, s, paint); }

  // ---------------------------------------------------------- lights
  const spots = [];
  if (lights) {
    for (const s of [-1, 1]) {
      const spot = new THREE.SpotLight("#fff0c0", 150, 30, 0.4, 0.55, 1.4); spot.position.set(1.85, 0.92, s * 0.5);
      spot.target.position.set(12, 0.35, s * 1.1); root.add(spot, spot.target); spots.push(spot);
    }
    const red = new THREE.PointLight("#ff3a22", 0.9, 5, 1.8); red.position.set(BED.x0 - 0.5, 0.9, 0); root.add(red); root.userData.tailLight = red;
    // visible beams: nested soft cones from each lamp, and a pool of light on the road
    const grad = canvasTex(8, 128, (q, w, h) => { const gr = q.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#000"); gr.addColorStop(0.6, "#262014"); gr.addColorStop(1, "#bfae80"); q.fillStyle = gr; q.fillRect(0, 0, w, h); });
    for (const s of [-1, 1]) for (const [k, op] of [[0.5, 0.15], [1.0, 0.075]]) {
      const cone = new THREE.Mesh(new THREE.CylinderGeometry(1.5 * k, 0.04, 11, 22, 1, true).translate(0, 5.5, 0).rotateZ(-Math.PI / 2).rotateZ(-0.045), additive("#ffffff", op, grad));
      cone.position.set(1.84, 0.92, s * 0.5); cone.renderOrder = 6; cone.userData.beam = true; root.add(cone);
    }
    const pool = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), additive("#ffe6a8", 0.22, glowTexture()));
    pool.scale.set(11, 1, 3.4); pool.position.set(7.3, 0.04, 0); pool.renderOrder = 5; pool.userData.beam = true; root.add(pool);
  }
  const heads = (k) => {
    lampMat.emissiveIntensity = 2.4 * k; lamps.forEach((l) => (l.material.opacity = 0.85 * k)); spots.forEach((s) => (s.intensity = 150 * k));
    root.traverse((o) => { if (o.userData.beam) o.visible = k > 0.02; });
  };
  heads(1);

  // ---------------------------------------------------------- motion: spin, springs, road
  root.userData.run = (t, s, speed = 0) => {
    const fh = roadBump(s + AXLE.front), rh = roadBump(s + AXLE.rear);
    for (const w of wheels) { w.spin.rotation.z = -s / R; w.g.position.y = R + (w.label === "f" ? fh : rh); }
    // the body floats on the springs: it follows the average and the slope of the road, softened and a little late
    const sm = (a) => roadBump(s - 0.35 + a);
    const hB = (sm(AXLE.front) + sm(AXLE.rear)) / 2 * 0.55, pitch = (sm(AXLE.front) - sm(AXLE.rear)) / 2.2 * 0.5;
    const roll = 0.006 * Math.sin(s * 1.7 + 0.4) + 0.004 * Math.sin(s * 4.3), v = clamp(speed / 6);
    bodyG.position.y = hB + 0.006 * Math.sin(s * 9.1) * v; bodyG.rotation.z = pitch; bodyG.rotation.x = roll * (0.4 + v);
    tp.run(t, speed);
    tails.forEach((tl, i) => (tl.material.opacity = 0.78 + 0.05 * Math.sin(s * 5 + i)));
  };
  root.userData.parts = { body: bodyG, chassis, wheels, tarp: tp, lamps, tails };
  root.userData.run(0, 0, 0);
  return root;
}

// place the truck on a CatmullRom curve by distance driven s (metres); heading follows the curve
export function driveAlong(truck, curve, s, speed = 0, t = 0) {
  const len = curve.getLength(), u = clamp(s / len), p = curve.getPointAt(u), d = curve.getTangentAt(u);
  truck.position.set(p.x, 0, p.z); truck.rotation.y = Math.atan2(-d.z, d.x);
  truck.userData.run(t, s, speed);
  return p;
}

// dust thrown up behind the wheels while driving. pos(L) -> [x, z]; speed(L) -> m/s; both are pure functions of time L.
export function driveDust(c, { pos, speed, n = 70, life = 2.6, size = 0.9, color = "#a79a86", opacity = 0.34, behind = 1.4, side = 0.8, seed = 3 }) {
  const tx = canvasTex(64, 64, (q) => { const r = q.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, "rgba(255,255,255,0.8)"); r.addColorStop(0.5, "rgba(255,255,255,0.3)"); r.addColorStop(1, "rgba(255,255,255,0)"); q.fillStyle = r; q.fillRect(0, 0, 64, 64); });
  const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tx, color, transparent: true, opacity, depthWrite: false }), n);
  im.frustumCulled = false; im.renderOrder = 7; c.root.add(im);
  const M = new THREE.Matrix4(), p = new THREE.Vector3(), sc = new THREE.Vector3(), zero = new THREE.Matrix4().makeScale(0, 0, 0);
  const col = new THREE.Color(), base = new THREE.Color(color);
  for (let i = 0; i < n; i++) im.setColorAt(i, base);
  return (L) => {
    for (let i = 0; i < n; i++) {
      const ph = i / n + L / life, cyc = Math.floor(ph), age = (ph - cyc) * life, born = L - age;
      const [bx, bz] = pos(born), [ax, az] = pos(born + 0.05), dx = ax - bx, dz = az - bz, d = Math.hypot(dx, dz) || 1, hx = dx / d, hz = dz / d;
      const v = speed(born), push = clamp((v - 0.8) / 2.5);
      if (push <= 0.02) { im.setMatrixAt(i, zero); continue; }
      const wheelSide = rnd(i + cyc * 31, seed) < 0.5 ? -1 : 1, jit = (rnd(i + cyc * 31, seed + 1) - 0.5);
      const w = 0.3 + age * 0.45, rise = 0.12 + age * 0.34 * (0.6 + rnd(i, seed + 2)), spread = age * (0.15 + 0.2 * rnd(i + cyc, seed + 3));
      p.set(bx - hx * behind + (-hz) * wheelSide * side * 0.9 + (-hz) * jit * spread * 2 + hx * -age * 0.2, rise, bz - hz * behind + hx * wheelSide * side * 0.9 + hx * jit * spread * 2 + hz * -age * 0.2);
      const k = Math.sin(clamp(age / life) * Math.PI) ** 0.8 * push;
      im.setMatrixAt(i, M.compose(p, c.camera.quaternion, sc.setScalar(size * (0.5 + age * 0.8) * (0.7 + 0.5 * rnd(i, seed + 4)) * clamp(k * 1.4))));
      im.setColorAt(i, col.copy(base).multiplyScalar(0.8 + 0.4 * rnd(i, seed + 5)));
    }
    im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true;
  };
}
