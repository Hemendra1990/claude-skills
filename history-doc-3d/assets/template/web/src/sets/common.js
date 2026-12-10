// Shared bits for sets: horses (black / white / bay), riders, boats, boulders, base ground.
import * as THREE from "three";
import { animal, model, terrain, fbm, ridged, rnd, smooth, mesh, box, cyl, pbr, flat, gold, Inst, farTrees } from "../world/kit.js";

export function horse(color = "bay", h = 2.2) {
  const g = animal("horse", h, /idle/i);
  if (color !== "bay") g.traverse((m) => {
    if (!m.isMesh) return;
    const swap = [].concat(m.material).map((src) => {
      const x = src.clone();
      if (x.name === "horse_body") { x.map = null; x.color.set(color === "white" ? "#d9d2c6" : "#24201f"); x.roughness = 0.8; }
      else if (x.name === "horse_hair_dark") x.color.set(color === "white" ? "#cfc6b4" : "#0e0b0a");
      else if (x.name === "tackle_crimson") x.color.set(color === "white" ? "#c8262f" : "#2a6a4a");
      return x;
    });
    m.material = swap.length > 1 ? swap : swap[0];
  });
  return g;
}
// put a rider card astride a horse group. back = saddle height as fraction of the horse model height
export function seat(rider, h, camera, horseHeight = 2.2, back = 0.66) {
  const hip = rider.look.legL * rider.unit;
  // the horse model's origin is at its neck: the saddle is 0.70 model units behind it, along the heading
  const back_ = -0.7 * (h.userData.scale ?? horseHeight / 1.82);
  const p = { x: h.position.x + Math.sin(h.rotation.y) * back_, y: h.position.y, z: h.position.z + Math.cos(h.rotation.y) * back_ };
  const dx = camera.position.x - p.x, dz = camera.position.z - p.z, d = Math.hypot(dx, dz) || 1;
  rider.at(p.x + (dx / d) * 0.34, p.y + horseHeight * back - hip + 0.06, p.z + (dz / d) * 0.34);
  if (rider.shadow) rider.shadow.visible = false;
}
// which way a card should face so that it looks toward world direction (dx, dz) as seen by the camera
export function facing(camera, dx, dz) {
  const e = camera.matrixWorld.elements; // camera right vector
  return e[0] * dx + e[2] * dz >= 0 ? 1 : -1;
}

export function boat(parent, x, y, z, ry = 0, s = 1, sail = null) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; g.scale.setScalar(s); parent.add(g);
  const shape = new THREE.Shape();
  shape.moveTo(-3, 0); shape.quadraticCurveTo(-2.2, -0.8, 0, -0.85); shape.quadraticCurveTo(2.4, -0.8, 3.4, 0.35); shape.lineTo(2.6, 0.1); shape.lineTo(-2.5, 0.1); shape.closePath();
  const hull = new THREE.ExtrudeGeometry(shape, { depth: 1.4, bevelEnabled: true, bevelSize: 0.18, bevelThickness: 0.2, bevelSegments: 2 }); hull.translate(0, 0.55, -0.7);
  mesh(hull, pbr("rough_wood", 0.5, "#8a5530", 0.8), 0, 0, 0, g);
  box(4.6, 0.12, 1.62, flat("#c8432f"), 0, 0.66, 0, g);
  if (sail) {
    cyl(0.07, 0.09, 4.6, pbr("rough_wood", 1, "#6a4020"), 0, 2.7, 0, g);
    const sg = new THREE.PlaneGeometry(2.6, 3, 8, 8); const p = sg.attributes.position;
    for (let i = 0; i < p.count; i++) p.setZ(i, Math.cos((p.getX(i) / 2.6) * Math.PI) * 0.55);
    sg.computeVertexNormals();
    mesh(sg, new THREE.MeshStandardMaterial({ color: sail, side: THREE.DoubleSide, roughness: 0.9 }), 0, 3.2, 0, g, { ry: Math.PI / 2 });
  }
  return g;
}
export function boulders(parent, list) { const a = new Inst("rock"); list.forEach(([x, y, z, h], i) => a.add(x, y, z, h, rnd(i, 8) * 6)); a.build(parent); }

// ring of ridged mountains starting beyond radius r0
export const mountains = (r0, r1, hmax, seed = 0) => (x, z) => {
  const d = Math.hypot(x, z);
  return smooth(r0, r1, d) * (ridged(x * 0.011 + seed, z * 0.011, 5) * hmax + fbm(x * 0.05, z * 0.05) * hmax * 0.12);
};
export { terrain, farTrees };

export function scatterTrees(parent, n, region, height = () => 0, kinds = ["mango", "peepal", "island"], h = [5, 9], seed = 1) {
  const per = {};
  for (let i = 0; i < n; i++) {
    const p = region(i, (k) => rnd(i, seed + k)); if (!p) continue;
    const kind = kinds[Math.floor(rnd(i, seed + 9) * kinds.length)];
    (per[kind] ||= []).push([p[0], height(p[0], p[1]) - 0.15, p[1], h[0] + rnd(i, seed + 5) * (h[1] - h[0])]);
  }
  for (const [k, list] of Object.entries(per)) farTrees(parent, k, list);
}
export function shrubs(parent, n, region, height = () => 0, seed = 3, name = "grass", size = [0.35, 0.8]) {
  const a = new Inst(name);
  for (let i = 0; i < n; i++) { const p = region(i, (k) => rnd(i, seed + k)); if (!p) continue; a.add(p[0], height(p[0], p[1]) - 0.02, p[1], size[0] + rnd(i, seed + 4) * (size[1] - size[0]), rnd(i, seed + 6) * 6); }
  a.build(parent);
}

// an open country boat (bow toward +x, group origin at the waterline): floor 0.1 m, two thwarts 0.42 m above water.
export function countryBoat(parent, { L = 5.4, B = 1.6, canopy = false, stripe = "#c4312a", trim = "#f4c430" } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const NU = 36, NV = 12, WL = 0.16;
  const half = (u) => (B / 2) * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2.4)), 0.75) + 0.025;
  const top = (u) => 0.62 + 0.42 * Math.pow(Math.abs(u), 3.2) - WL;
  const bot = (u) => 0.34 * Math.pow(Math.abs(u), 4) - WL;
  const shell = (inset) => {
    const pos = [], uv = [], idx = [];
    for (let i = 0; i <= NU; i++) {
      const u = (i / NU) * 2 - 1;
      for (let j = 0; j <= NV; j++) {
        const th = (j / NV) * Math.PI - Math.PI / 2, c = Math.pow(Math.max(0, Math.cos(th)), 0.55);
        pos.push((u * L) / 2 * (1 - inset * 0.03), top(u) - (top(u) - bot(u) - inset) * c, Math.max(0, half(u) - inset) * Math.sin(th));
        uv.push((i / NU) * 3, j / NV);
        if (i < NU && j < NV) { const a = i * (NV + 1) + j, b = a + NV + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
    return geo;
  };
  const outer = pbr("rough_wood", [1, 1], "#a8683a", 0.75, { boost: 1.25, side: THREE.DoubleSide });
  const inner = pbr("rough_wood", [1, 2], "#c08a52", 0.8, { boost: 1.3, side: THREE.DoubleSide });
  mesh(shell(0), outer, 0, 0, 0, g); mesh(shell(0.065), inner, 0, 0, 0, g);
  const rail = (side, drop, r, color) => {
    const pts = []; for (let i = 0; i <= 30; i++) { const u = (i / 30) * 2 - 1; pts.push(new THREE.Vector3((u * L) / 2, top(u) - drop, side * (half(u) + (drop ? 0.012 : -0.02)))); }
    mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, r, 7), flat(color, 0.6), 0, 0, 0, g);
  };
  for (const s of [-1, 1]) { rail(s, 0, 0.055, "#6a3418"); rail(s, 0.1, 0.034, stripe); rail(s, 0.18, 0.018, trim); }
  // floor boards just above the waterline (they also hide the lake inside the hull)
  const floorY = 0.1, shape = new THREE.Shape();
  const wAt = (u) => half(u) * 0.94 * Math.sin(Math.acos(Math.pow(Math.min(1, Math.max(0, (top(u) - floorY) / (top(u) - bot(u)))), 1 / 0.55))) - 0.02;
  const us = []; for (let i = 0; i <= 24; i++) us.push((i / 24) * 1.84 - 0.92);
  us.forEach((u, i) => (i ? shape.lineTo((u * L) / 2, wAt(u)) : shape.moveTo((u * L) / 2, wAt(u))));
  [...us].reverse().forEach((u) => shape.lineTo((u * L) / 2, -wAt(u)));
  mesh(new THREE.ShapeGeometry(shape), pbr("rough_wood", [0.5, 0.9], "#b07a46", 0.85, { boost: 1.3, side: THREE.DoubleSide }), 0, floorY, 0, g, { rx: Math.PI / 2 });
  for (const u of [-0.55, 0.55]) box(0.34, 0.06, half(u) * 2 - 0.1, inner, (u * L) / 2, 0.39, 0, g);
  // painted eyes on the bow
  for (const s of [-1, 1]) { const u = 0.78, z = s * (half(u) * 0.97); mesh(new THREE.SphereGeometry(0.085, 12, 8), flat("#fbf4e4"), (u * L) / 2, top(u) - 0.3, z, g).scale.set(1.5, 0.9, 0.35); mesh(new THREE.SphereGeometry(0.04, 10, 8), flat("#161010"), (u * L) / 2 + 0.02, top(u) - 0.3, z + s * 0.03, g); }
  if (canopy) {
    const mat = pbr("thatch_roof_angled", [2, 1], "#d9a95e", 1, { side: THREE.DoubleSide });
    const arc = new THREE.CylinderGeometry(B * 0.5, B * 0.5, L * 0.27, 18, 1, true, 0, Math.PI);
    mesh(arc, mat, -L * 0.2, 0.75, 0, g, { rz: Math.PI / 2 });
    for (const dx of [-L * 0.33, -L * 0.07]) for (const s of [-1, 1]) cyl(0.03, 0.03, 0.55, outer, dx, 0.6, s * B * 0.46, g);
  }
  return g;
}
// bob(boat, t): rock it on the water around its own rest height
export function bob(b, t, y = 0, phase = 0, k = 1) {
  b.position.y = y + Math.sin(t * 1.35 + phase) * 0.028 * k;
  b.rotation.x = Math.sin(t * 0.93 + phase * 1.7) * 0.022 * k;
  b.rotation.z = Math.sin(t * 1.12 + phase * 0.6) * 0.012 * k;
}
