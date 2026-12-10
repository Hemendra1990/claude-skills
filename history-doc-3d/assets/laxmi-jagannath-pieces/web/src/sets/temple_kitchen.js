// temple_kitchen: the Puri temple kitchen. A long timber-roofed hall for thousands: four rows of brick hearths, a stack of earthen
// pots on each (never a countable number: 3 to 7, varied), wood fires, steam, smoke gathering under a dark roof.
//   x: hall |x| < 11.6, aisle down the middle, hearth rows at x = -7.6, -3.4, 3.4, 7.6; z: near end +9 (two doorways: store-room x -5.5..-2.5,
//   sleeping room x 2.5..5.5, both lead out to +z), far end -72 (haze hides it)
//   fires(k)    0..1 flames, glow and firelight (0 = every fire out, cold ashes)
//   steam(k)    0..1 steam on the top pots
//   smashed(k)  0..1 the pots leave the hearths (nearest to the heap first) and lie smashed in one heap on the open floor before the doorways (anchors.heap)
//   hide([i])   hide single pots by index (potIndex(row, i, j)) while a shot carries them; call every frame
//   hideLids([i])  hide the lid of a top pot (index of that pot) while a cook holds it
//   light(name) "fire" (default) | "dawn" | "noon" | "night"
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { box, cyl, mesh, pbr, flat, rnd, clamp, lerp, smooth, glowTexture } from "../world/kit.js";
import { fire, smoke, motes, mist, control, ticker, paint } from "../world/alive.js";

export const KX = { rows: [-7.6, -3.4, 3.4, 7.6], z0: 1.4, dz: 2.3, n: 28, wall: 11.6, hearthH: 0.3, pitch: 0.31, heap: [1.0, 0, 5.2], doorStore: [-4, 0, 9], doorRoom: [4, 0, 9] };
export const hearthPos = (row, i) => [KX.rows[row], KX.z0 - i * KX.dz];
// pots on one hearth: 3 or 4 near the camera end, 3 to 6 further down; never the same all along a row
export const potCount = (row, i) => (i < 5 ? 3 + Math.floor(rnd(i * 7 + row, 9) * 2) : 3 + Math.floor(rnd(i * 7 + row, 9) * 4));
const POT_S = 0.8, PROF = [[0.001, 0], [0.13, 0], [0.22, 0.04], [0.285, 0.14], [0.3, 0.24], [0.26, 0.34], [0.2, 0.4], [0.215, 0.43], [0.19, 0.435]].map(([r, y]) => [r * POT_S, y * POT_S]);
export const POT_H = 0.435 * POT_S, BASE_Y = KX.hearthH + 0.04;
export const stackTop = (row, i) => BASE_Y + (potCount(row, i) - 1) * KX.pitch + POT_H;   // rim height of the top pot

// the earthen pot (sooty below, terracotta above); shots reuse it for pots in hands
export function potGeo() {
  const g = new THREE.LatheGeometry(PROF.map(([r, y]) => new THREE.Vector2(r, y)), 22), p = g.attributes.position, col = new Float32Array(p.count * 3), c = new THREE.Color(), hi = new THREE.Color("#d2642f"), lo = new THREE.Color("#33231d");
  for (let i = 0; i < p.count; i++) { c.copy(lo).lerp(hi, smooth(0.04, 0.2, p.getY(i) / POT_S)); col.set([c.r, c.g, c.b], i * 3); }
  g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  return g;
}
export const potMat = () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6, side: THREE.DoubleSide, envMapIntensity: 0.5 });
export const lidGeo = () => new THREE.LatheGeometry([[0.001, 0.05], [0.1, 0.045], [0.19, 0.02], [0.215, 0], [0.215, -0.012]].map(([r, y]) => new THREE.Vector2(r * POT_S, y * POT_S)), 18);

const PRES = {};
PRES.fire = { zenith: "#1a100c", horizon: "#4a2a18", ground: "#1a100c", sun: "#ff9a4a", sunI: 0.95, hemiS: "#8a9ab8", hemiG: "#6a4030", hemiI: 1.0, fog: "#2c1810", near: 10, far: 110, clouds: 0, dir: [0.25, 0.55, 0.8], env: 0.22, stars: 0, disc: "#000000", exposure: 1.0, tint: "#fff0dc", fill: "#ffb070", fillI: 0.4, finish: "interior" };
PRES.dawn = { ...PRES.fire, zenith: "#2a3a7a", horizon: "#8a9ad0", sun: "#a8bcff", sunI: 1.5, hemiS: "#8aa0e0", hemiG: "#4a3a4a", hemiI: 1.0, fog: "#2a3050", fill: "#b0c0ff", fillI: 0.7, dir: [0.5, 0.55, 0.4], tint: "#e8f0ff", finish: "dawn" };
PRES.noon = { ...PRES.fire, sun: "#fff2d8", sunI: 3.4, hemiS: "#ffeedd", hemiG: "#7a5a44", hemiI: 1.15, fog: "#4a3a2c", fill: "#ffe8d0", fillI: 0.8, dir: [0.18, 0.95, 0.2], tint: "#ffffff" };
PRES.night = { ...PRES.fire, zenith: "#050a24", horizon: "#24406e", ground: "#101626", sun: "#9db8ff", sunI: 0.7, hemiS: "#4a68a8", hemiG: "#201a2c", hemiI: 0.85, fog: "#0e1626", near: 8, far: 90, dir: [-0.4, 0.6, 0.55], env: 0.12, stars: 1, tint: "#b0c4f4", fill: "#7a94d8", fillI: 0.45, finish: "night" };
const WINDOW = { fire: "#241a14", dawn: "#a8c0ff", noon: "#fff4d8", night: "#2a3a6a" };

export function temple_kitchen() {
  const root = new THREE.Group();
  const W = KX.wall, ZF = 9, ZB = -72, L = ZF - ZB, ZC = (ZF + ZB) / 2;

  // ------------------------------------------------------------ floor: packed, wet clay with a few shining puddles
  box(30, 0.2, L + 10, pbr("clay_plaster", [12, 30], "#8a5a3c", 0.6, { boost: 1.35 }), 0, -0.1, ZC, root);
  const wet = new THREE.MeshStandardMaterial({ color: "#1c100b", roughness: 0.1, metalness: 0, transparent: true, opacity: 0.5 });
  for (const [x, z, w, d] of [[0.5, -3, 2.2, 5], [-1, -13, 1.8, 6], [1.2, -24, 2.4, 7], [-0.4, -37, 2, 8], [-5.2, -6, 1.2, 4], [5.4, -14, 1.3, 5]]) mesh(new THREE.PlaneGeometry(w, d), wet, x, 0.004, z, root, { rx: -Math.PI / 2, cast: false });

  // ------------------------------------------------------------ walls: brick below, smoky lime above, a soot band under the eaves
  const brick = pbr("clay_plaster", [40, 1.5], "#a64b2e", 0.95, { boost: 1.2 }), lime = pbr("clay_plaster", [40, 1.5], "#c8a878", 0.95, { boost: 1.25 }), soot = flat("#2e2420", 0.95), wood = pbr("rough_wood", 1, "#5a3620", 0.8, { boost: 1.1 }), darkWood = flat("#4a2c1a", 0.9);
  const winMat = new THREE.MeshBasicMaterial({ color: WINDOW.fire });
  for (const s of [-1, 1]) {
    box(0.5, 2.3, L, brick, s * (W + 0.25), 1.15, ZC, root); box(0.5, 2.3, L, lime, s * (W + 0.25), 3.45, ZC, root); box(0.5, 1.2, L, soot, s * (W + 0.25), 5.4, ZC, root);
    for (let z = 3; z > ZB + 4; z -= 6.9) box(0.16, 0.55, 1.5, winMat, s * (W - 0.02), 4.35, z, root, { cast: false });
  }
  // far end wall; near end wall with two doorways (a store-room on the left, a small sleeping room on the right) leading out of the hall
  box(2 * W + 1.0, 6, 0.5, brick, 0, 3, ZB, root);
  const ends = [[-W - 0.5, -5.5], [-2.5, 2.5], [5.5, W + 0.5]];
  for (const [xa, xb] of ends) { const len = xb - xa, xc = (xa + xb) / 2; box(len, 2.3, 0.5, brick, xc, 1.15, ZF, root); box(len, 2.3, 0.5, lime, xc, 3.45, ZF, root); box(len, 1.2, 0.5, soot, xc, 5.4, ZF, root); }
  for (const [xa, xb] of [[-5.5, -2.5], [2.5, 5.5]]) {
    box(xb - xa, 2.7, 0.5, soot, (xa + xb) / 2, 4.65, ZF, root);
    for (const x of [xa, xb]) box(0.36, 3.3, 0.4, wood, x, 1.65, ZF - 0.05, root);
    box(xb - xa + 0.4, 0.3, 0.44, wood, (xa + xb) / 2, 3.3, ZF - 0.05, root);
    box(xb - xa, 0.12, 1.2, flat("#9a8a76"), (xa + xb) / 2, 0.06, ZF + 0.3, root); // threshold stone
  }
  for (const zEnd of [ZB, ZF]) {
    const tri = new THREE.Shape(); tri.moveTo(-W - 0.5, 0); tri.lineTo(W + 0.5, 0); tri.lineTo(0, 4.4); tri.closePath();
    mesh(new THREE.ShapeGeometry(tri), soot, 0, 6, zEnd + (zEnd === ZF ? -0.26 : 0.26), root, { cast: false, ry: zEnd === ZF ? Math.PI : 0 });
  }

  // ------------------------------------------------------------ roof: dark timber under a ridge vent (smoke leaves there; noon sun comes in there)
  const tile = new THREE.MeshStandardMaterial({ color: "#6a4228", roughness: 0.9, side: THREE.DoubleSide });
  const ang = Math.atan2(4.2, 11.9), RL = Math.hypot(11.9, 4.2), roofY = (x) => 10 - (Math.abs(x) - 0.7) * (4.2 / 11.9);
  for (const s of [-1, 1]) {
    box(RL, 0.18, L + 4, tile, s * 6.65, 7.9, ZC, root, { rz: -s * ang });
    for (let z = ZF - 1; z > ZB; z -= 2.4) box(RL, 0.2, 0.22, darkWood, s * 6.65, 7.68, z, root, { rz: -s * ang, cast: false });
    for (const x of [3.2, 6.2, 9.2, 11.8]) box(0.2, 0.24, L + 2, darkWood, s * x, roofY(x) - 0.3, ZC, root, { cast: false });
    for (let z = ZF - 2; z > ZB + 2; z -= 6.9) {
      const px = 5.5, h = roofY(px) - 0.3;
      cyl(0.2, 0.25, h, wood, s * px, h / 2, z, root, { seg: 10 }); box(0.62, 0.22, 0.62, flat("#7a6a5a"), s * px, 0.11, z, root);
    }
    box(0.3, 0.3, L + 2, darkWood, s * 5.5, roofY(5.5) - 0.45, ZC, root, { cast: false });
  }

  // ------------------------------------------------------------ hearths (instanced): brick block with a dark mouth on both ends
  const body = (w, h, d, x, y, z, c) => paint(new THREE.BoxGeometry(w, h, d).translate(x, y, z), c);
  const hearthGeo = mergeGeometries([body(0.78, 0.28, 0.9, 0, 0.14, 0, "#a3472c"), body(0.82, 0.05, 0.94, 0, 0.305, 0, "#4a2c20"), body(0.44, 0.045, 0.44, 0, 0.34, 0, "#241512"),
    ...[-1, 1].flatMap((s) => [body(0.06, 0.19, 0.34, s * 0.38, 0.115, 0, "#120a08"), body(0.08, 0.04, 0.46, s * 0.39, 0.225, 0, "#5a3626")])]);
  const hearthMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9 });
  const NH = 4 * KX.n, hearths = new THREE.InstancedMesh(hearthGeo, hearthMat, NH);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), E = new THREE.Euler(), ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
  const potList = [], lidList = [], potBase = {};
  let hi = 0;
  for (let row = 0; row < 4; row++) for (let i = 0; i < KX.n; i++) {
    const [hx, hz] = hearthPos(row, i), n = potCount(row, i);
    hearths.setMatrixAt(hi++, M.compose(P.set(hx, 0, hz), Q.identity(), S.set(1, 1, 1)));
    potBase[row * 100 + i] = potList.length;
    for (let j = 0; j < n; j++) {
      const y = BASE_Y + j * KX.pitch, d = Math.hypot(hx - KX.heap[0], hz - KX.heap[2]);
      potList.push({ row, i, j, x: hx, y, z: hz, top: j === n - 1, order: clamp(d / 66) * 0.78 + rnd(potList.length, 5) * 0.18 + (n - 1 - j) * 0.012, M: new THREE.Matrix4().compose(P.set(hx + (rnd(i + j, row) - 0.5) * 0.02, y, hz + (rnd(j, i + row) - 0.5) * 0.02), Q.setFromEuler(E.set(0, rnd(j * 3 + i, row + 4) * 6.28, 0)), S.set(1, 1, 1)) });
    }
    lidList.push(potList.length - 1);
  }
  hearths.receiveShadow = hearths.castShadow = true; hearths.frustumCulled = false; root.add(hearths);
  const pots = new THREE.InstancedMesh(potGeo(), potMat(), potList.length), lids = new THREE.InstancedMesh(lidGeo(), new THREE.MeshStandardMaterial({ color: "#c46a3a", roughness: 0.6 }), lidList.length);
  const cc = new THREE.Color();
  potList.forEach((p, k) => pots.setColorAt(k, cc.setScalar(p.j === 0 ? 0.55 : 0.82 + rnd(k, 3) * 0.3)));
  for (const m of [pots, lids]) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; root.add(m); }

  // the heap of smashed pots (hidden until smashed(k) > 0): curved shards on a mound
  const NS = 280, shard = new THREE.SphereGeometry(1, 8, 6, 0, 2.3, 0.35, 1.5), heap = new THREE.InstancedMesh(shard, new THREE.MeshStandardMaterial({ color: "#c0552a", roughness: 0.75, side: THREE.DoubleSide }), NS);
  const shardM = [];
  for (let k = 0; k < NS; k++) {
    const a = rnd(k, 1) * 6.283, d = Math.sqrt(rnd(k, 2)) * 1.35, h = Math.pow(Math.max(0, 1 - d / 1.45), 0.9) * 0.62 + rnd(k, 3) * 0.05, sc = 0.07 + rnd(k, 4) * 0.13;
    shardM.push(new THREE.Matrix4().compose(P.set(KX.heap[0] + Math.cos(a) * d, h + sc * 0.3, KX.heap[2] + Math.sin(a) * d), Q.setFromEuler(E.set(rnd(k, 5) * 6, rnd(k, 6) * 6, rnd(k, 7) * 6)), S.set(sc * (0.8 + rnd(k, 8)), sc * (0.5 + rnd(k, 9) * 0.5), sc * (0.8 + rnd(k, 10)))));
    heap.setColorAt(k, cc.set("#c0552a").multiplyScalar(k % 5 === 0 ? 0.4 : 0.7 + rnd(k, 11) * 0.5));
  }
  heap.castShadow = heap.receiveShadow = true; heap.frustumCulled = false; root.add(heap);

  // ------------------------------------------------------------ dressing: firewood, water jars, rice sacks along the walls
  const logs = [], logGeo = new THREE.CylinderGeometry(0.075, 0.085, 1.05, 8).rotateX(Math.PI / 2);
  for (const s of [-1, 1]) for (const z0 of [-2, -16, -30, -46, -60]) for (let layer = 0; layer < 5; layer++) for (let q = 0; q < 8 - layer; q++) logs.push([s * (W - 0.9 - layer * 0.04), 0.09 + layer * 0.15, z0 + (q - (7 - layer) / 2) * 0.17, rnd(logs.length, 2) * 0.12]);
  const wood2 = new THREE.InstancedMesh(logGeo, new THREE.MeshStandardMaterial({ color: "#9a6a3a", roughness: 0.9 }), logs.length);
  logs.forEach(([x, y, z, r], k) => { wood2.setMatrixAt(k, M.compose(P.set(x, y, z), Q.setFromEuler(E.set(0, r - 0.06, 0)), S.set(1, 1, 1))); wood2.setColorAt(k, cc.set("#9a6a3a").multiplyScalar(0.7 + rnd(k, 4) * 0.6)); });
  wood2.castShadow = wood2.receiveShadow = true; wood2.frustumCulled = false; root.add(wood2);
  const jarList = [];
  for (const s of [-1, 1]) for (const z of [-5, -9, -20, -26, -40, -52]) for (let q = 0; q < 2; q++) jarList.push([s * (W - 0.7 - q * 0.9), z + q * 0.4, 1.7 + rnd(z, q) * 0.5]);
  const jars = new THREE.InstancedMesh(potGeo(), potMat(), jarList.length);
  jarList.forEach(([x, z, sc], k) => { jars.setMatrixAt(k, M.compose(P.set(x, 0, z), Q.identity(), S.set(sc, sc, sc))); jars.setColorAt(k, cc.setScalar(0.9 + rnd(k, 6) * 0.3)); });
  jars.castShadow = jars.receiveShadow = true; jars.frustumCulled = false; root.add(jars);
  const sack = flat("#cbb78a", 0.95);
  for (const [x, z] of [[-W + 1.4, -64], [W - 1.4, -66], [-W + 3, -67], [W - 3, -63]]) for (let k = 0; k < 6; k++) mesh(new THREE.SphereGeometry(0.5, 12, 8), sack, x + (k % 3) * 0.9 - 0.9, 0.3 + Math.floor(k / 3) * 0.45, z + (k % 2) * 0.4, root).scale.set(1.05, 0.55, 0.7);

  // ------------------------------------------------------------ fire: real flames near the camera end, glow elsewhere
  const fires = [], nearFire = (row, i) => (row === 1 || row === 2 ? i <= 6 : i <= 3);
  for (let row = 0; row < 4; row++) for (let i = 0; i < KX.n; i++) if (nearFire(row, i)) {
    const [hx, hz] = hearthPos(row, i), side = -Math.sign(KX.rows[row]);
    fires.push(fire(root, [hx + side * 0.46, 0.08, hz], { radius: 0.26, height: 0.62, tongues: 8, light: 0, smokeH: 5, smokeOpacity: 0.22, seed: 700 + row * 40 + i }));
  }
  const glows = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: glowTexture(), color: "#ff9a40", transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, opacity: 0.75 }), NH);
  glows.frustumCulled = false; glows.renderOrder = 3; root.add(glows);
  const glowAt = [];
  for (let row = 0; row < 4; row++) for (let i = 0; i < KX.n; i++) { const [hx, hz] = hearthPos(row, i); glowAt.push([hx - Math.sign(KX.rows[row]) * 0.42, 0.22, hz]); }
  // firelight on the aisle (no shadows)
  const lights = [[-1.6, 1.2, -1.5], [1.6, 1.2, -6], [-1.6, 1.2, -11.5], [1.6, 1.2, -17], [-1.6, 1.2, -24], [1.6, 1.2, -32], [0, 1.4, 4]].map(([x, y, z]) => { const l = new THREE.PointLight("#ff8a30", 18, 14, 1.7); l.position.set(x, y, z); root.add(l); return l; });

  // ------------------------------------------------------------ steam, smoke and haze
  const steams = [], columns = [];
  for (let row = 0; row < 4; row++) for (let i = 0; i < KX.n; i++) {
    const [hx, hz] = hearthPos(row, i);
    if (i <= 7) steams.push(smoke(root, 14, { at: [hx, stackTop(row, i) + 0.02, hz], radius: 0.1, height: 1.5, size: 0.12, grow: 0.5, color: "#eef2f6", opacity: 0.3, rate: 0.28, drift: 0.5, seed: 800 + row * 31 + i }));
    if (i % 3 === 1) columns.push(smoke(root, 26, { at: [hx, 2.2, hz], radius: 0.45, height: 5.2, size: 0.55, grow: 2.3, color: "#2b2426", glowColor: "#7a3a1a", opacity: 0.3, rate: 0.07, drift: 0.4, seed: 900 + row * 29 + i }));
  }
  const roofHaze = mist(root, 28, { at: [0, 7.1, -30], box: [22, 1.2, 70], w: 13, h: 2.4, color: "#3a2a28", opacity: 0.34, speed: 0.1, seed: 310 });
  const lowHaze = mist(root, 20, { at: [0, 1.3, -20], box: [20, 1.6, 60], w: 9, h: 2, color: "#7a4424", opacity: 0.1, speed: 0.08, seed: 330 });
  motes(root, 110, { at: [0, 3, -22], box: [20, 6, 56], color: "#ffb870", size: 0.03 });

  // ------------------------------------------------------------ controls
  let mode = "fire", fireK = 1, steamK = 1, smashK = 0, key = "";
  const hidden = new Set(), hiddenLids = new Set();
  const applyState = () => {
    const k2 = smashK.toFixed(3) + "|" + [...hidden].sort().join(",") + "|" + [...hiddenLids].sort().join(",");
    if (k2 === key) return; key = k2;
    potList.forEach((p, k) => pots.setMatrixAt(k, smashK > p.order || hidden.has(k) ? ZERO : p.M));
    lidList.forEach((k, q) => lids.setMatrixAt(q, smashK > potList[k].order || hidden.has(k) || hiddenLids.has(k) ? ZERO : M.compose(P.set(potList[k].x, potList[k].y + POT_H, potList[k].z), Q.identity(), S.set(1, 1, 1))));
    shardM.forEach((m, k) => heap.setMatrixAt(k, smashK > (k / NS) * 0.92 + 0.02 ? m : ZERO));
    for (const m of [pots, lids, heap]) m.instanceMatrix.needsUpdate = true;
  };
  const camQ = new THREE.Quaternion();
  control(root, (t) => {
    const f = fireK * (0.92 + 0.08 * Math.sin(t * 9.1)), live = fireK > 0.02;
    fires.forEach((x) => x.set(fireK));
    lights.forEach((l, i) => { l.intensity = 18 * fireK * (0.82 + 0.12 * Math.sin(t * 7.3 + i * 2.1) + 0.08 * Math.sin(t * 17 + i)); });
    for (const s of steams) { s.material.uniforms.uK.value = steamK * smooth(0.02, 0.5, fireK + 0.25); s.visible = steamK > 0.01; }
    for (const s of columns) { s.material.uniforms.uK.value = smooth(0.0, 0.6, fireK) * 0.9; s.visible = live; }
    roofHaze.material.uniforms.uK.value = 0.35 + 0.65 * smooth(0, 0.7, fireK); lowHaze.visible = live;
    winMat.color.set(WINDOW[mode]);
    applyState();
    void f;
  });
  ticker(root, (t, camera) => {
    if (camera) camQ.copy(camera.quaternion);
    glowAt.forEach(([x, y, z], k) => { const fl = (0.85 + 0.15 * Math.sin(t * 8.7 + k * 1.9) + 0.08 * Math.sin(t * 21 + k)) * smooth(0.02, 0.5, fireK) * 1.25; glows.setMatrixAt(k, fl > 0.01 ? M.compose(P.set(x, y, z), camQ, S.set(fl, fl, fl)) : ZERO); });
    glows.instanceMatrix.needsUpdate = true;
  });

  const set = {
    root, preset: "interior", preset_override: PRES.fire, shadowSize: 28, KX, potList, potBase,
    height: () => 0,
    anchors: { floor: 0, aisle: [0, 0, -5], heap: KX.heap, doorStore: KX.doorStore, doorRoom: KX.doorRoom },
    hearthPos, potCount, stackTop,
    potIndex: (row, i, j) => potBase[row * 100 + i] + j,
    fires(k) { fireK = clamp(k); },
    steam(k) { steamK = clamp(k); },
    smashed(k) { smashK = clamp(k); },
    hide(list) { for (const k of list) hidden.add(k); },
    hideLids(list) { for (const k of list) hiddenLids.add(k); },
    light(name) { mode = PRES[name] ? name : "fire"; set.preset_override = PRES[mode]; },
    reset() { mode = "fire"; fireK = 1; steamK = 1; smashK = 0; hidden.clear(); hiddenLids.clear(); set.preset_override = PRES.fire; },
  };
  return set;
}
