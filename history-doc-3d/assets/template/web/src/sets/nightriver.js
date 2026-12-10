// night_river: a moonlit forest river. Landing stage on the near bank at the origin (flat, y 0); river runs along x
// between z about -5 and -31 (water y -0.3). The small country boat is moved with boatAt(); mangroves line the far bank.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { terrain, water, palms, lamp, glow, mesh, cyl, pbr, flat, rnd, clamp, smooth, lerp, fbm, sway, swayDepth, TIME } from "../world/kit.js";
import { part, limb, setPose, blades, egrets, fish, flock, fireflies, ripples, mist, lilies, floaters, ticker, control, noiseTex } from "../world/alive.js";
import { scatterTrees, countryBoat, bob, boulders, shrubs } from "./common.js";

const WATER = -0.3;
const nearShore = (x) => -4.9 + Math.sin(x * 0.083) * 0.9 + (fbm(x * 0.09, 11) - 0.5) * 2.2;
const farShore = (x) => -31 + Math.sin(x * 0.047 + 2) * 3.2 + (fbm(x * 0.06, 23) - 0.5) * 4;

// one mangrove: stilt roots, short trunk, canopy made of many small leaves
function mangroveGeometry(seed) {
  const parts = [limb([0, 0.85, 0], [(rnd(seed, 1) - 0.5) * 0.5, 2.7, (rnd(seed, 2) - 0.5) * 0.5], 0.14, 0.07, "#5a3a2a", 7)];
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * 6.283 + rnd(i, seed) * 0.7, R = 0.55 + rnd(i, seed + 1) * 0.95, y0 = 0.85 + rnd(i, seed + 2) * 0.7;
    const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(0, y0, 0), new THREE.Vector3(Math.cos(a) * R * 0.85, y0 + 0.2, Math.sin(a) * R * 0.85), new THREE.Vector3(Math.cos(a) * R, -0.45, Math.sin(a) * R));
    parts.push(part(new THREE.TubeGeometry(curve, 9, 0.032 + rnd(i, seed + 3) * 0.022, 5), i % 2 ? "#6a4430" : "#4e3226"));
  }
  const greens = ["#0e3830", "#16503c", "#216844", "#388456"];
  [[0, 3.05, 0, 1.55, 0.85, 620], [0.95, 2.45, 0.35, 1.0, 0.65, 300], [-0.9, 2.6, -0.4, 1.05, 0.7, 320], [-0.2, 2.15, 0.8, 0.85, 0.5, 200]].forEach(([cx, cy, cz, rx, ry, n], c) => {
    for (let i = 0; i < n; i++) {
      const k = i + c * 1000 + seed * 5000, th = rnd(k, 1) * 6.283, v = rnd(k, 2) * 2 - 1, s = Math.sqrt(1 - v * v), r = 0.55 + 0.45 * Math.sqrt(rnd(k, 3));
      const g = new THREE.PlaneGeometry(1, 1), lp = g.attributes.position; // pointed leaf
      [[-0.13, 0], [0, 0.065], [0, -0.065], [0.13, 0]].forEach(([a, b], j) => lp.setXYZ(j, a, b, 0));
      const shade = Math.min(3, Math.max(0, Math.floor((v + 1) * 1.8 + rnd(k, 7) * 1.2)));
      parts.push(part(g, greens[shade], [cx + Math.cos(th) * s * rx * r, cy + v * ry * r, cz + Math.sin(th) * s * rx * r], [rnd(k, 4) * 2 - 1, rnd(k, 5) * 6.283, rnd(k, 6) * 2 - 1]));
    }
  });
  return mergeGeometries(parts);
}
function mangroves(parent, list) {
  const o = { y0: 1.6, h: 2.2, amp: 0.05, flutter: 0.022, power: 1.5 };
  const mat = sway(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, emissive: "#06140c" }), o);
  for (let v = 0; v < 3; v++) {
    const mine = list.filter((_, i) => i % 3 === v);
    const im = new THREE.InstancedMesh(mangroveGeometry(v + 1), mat, mine.length);
    mine.forEach(([x, y, z, s], i) => setPose(im, i, x, y, z, rnd(i, v + 5) * 6.283, 0, 0, s));
    im.castShadow = im.receiveShadow = true; im.customDepthMaterial = swayDepth(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), o);
    im.computeBoundingSphere(); parent.add(im);
  }
}
// foam streaks trailing a moving boat (bow toward +x)
function wakeMesh() {
  const geo = new THREE.PlaneGeometry(9, 3.6).rotateX(-Math.PI / 2).translate(-4.5, 0, 0);
  const mat = new THREE.ShaderMaterial({
    uniforms: { uT: TIME, uK: { value: 0 }, uNoise: { value: noiseTex() } }, transparent: true, depthWrite: false,
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `uniform float uT, uK; uniform sampler2D uNoise; varying vec2 vUv;
      void main(){
        float back = 1.0 - vUv.x; // 0 at the boat, 1 at the far end
        float y = abs(vUv.y - 0.5) * 2.0;
        // feathered V arms, broken foam and thin cross ripples: no solid streaks
        float edge = 0.16 + back * 0.74, d = y - edge;
        float arm = exp(-d * d / (0.004 + back * 0.022));
        float feather = 0.5 + 0.5 * sin((back * 11.0 - y * 4.0) * 6.2832 - uT * 5.0);
        float fine = texture2D(uNoise, vec2(vUv.x * 11.0 + uT * 1.5, vUv.y * 6.0)).r;
        float foam = smoothstep(0.42, 0.78, fine);
        float ripple = (1.0 - smoothstep(edge - 0.1, edge, y)) * pow(0.5 + 0.5 * sin(back * 40.0 - uT * 7.0 + y * y * 9.0), 8.0) * 0.3;
        float churn = (1.0 - smoothstep(0.05, 0.3, y)) * foam * (1.0 - smoothstep(0.0, 0.5, back));
        float a = (arm * feather * (0.25 + 0.75 * foam) * 0.8 + churn * 0.85 + ripple) * (1.0 - smoothstep(0.3, 1.0, back)) * smoothstep(0.0, 0.05, back) * uK;
        gl_FragColor = vec4(0.62, 0.74, 0.95, a * 0.7);
      }`,
  });
  const m = new THREE.Mesh(geo, mat); m.renderOrder = 3; m.frustumCulled = false;
  return m;
}

export function night_river() {
  const root = new THREE.Group();
  const height = (x, z) => {
    const a = nearShore(x), b = farShore(x);
    if (z >= a) return z > a + 1.6 ? smooth(10, 26, z) * (fbm(x * 0.06, z * 0.06) - 0.35) * 1.8 : lerp(WATER - 0.04, 0, smooth(a, a + 1.6, z));
    if (z <= b) return lerp(WATER - 0.04, 0.35, smooth(b, b - 3, z)) + smooth(b - 12, b - 55, z) * (fbm(x * 0.025, z * 0.025) * 7);
    return WATER - 0.05 - 1.4 * smooth(0, 4, Math.min(a - z, z - b));
  };
  const paint = (x, z) => {
    const a = nearShore(x), b = farShore(x);
    if (z < a + 2 && z > b - 2) return { dirt: 0.85, wet: z < a + 0.7 ? 0.75 : 0.25, slopeRock: 0 };
    if (z > a && Math.hypot(x, z * 1.1) < 4.6) return { dirt: 0.7, grass: 0.1, slopeRock: 0 };
    return { grass: 0.75, dirt: 0.2, slopeRock: 0 };
  };
  root.add(terrain({ w: 300, d: 150, sx: 260, sz: 210, cz: -22, height, paint }));
  const river = water(700, 40, WATER, { color: "#0c3a5c", size: 3.4, distortion: 1.7, cz: -17.5, flow: [0.45, 0.05], speed: 0.45 }); root.add(river);

  // far bank: a wall of mangroves at the water, taller forest behind
  const mg = [];
  for (let x = -120; x <= 120; x += 2.1) {
    for (let r = 0; r < 3; r++) {
      const i = Math.round(x * 10) + r * 7919, xx = x + (rnd(i, 1) - 0.5) * 2, z = farShore(xx) + 1.0 - r * 2.7 + (rnd(i, 2) - 0.5) * 2;
      if (r === 2 && Math.abs(x) > 70) continue;
      mg.push([xx, Math.max(WATER, height(xx, z)) - 0.05, z, 0.8 + rnd(i, 3) * 0.55 + r * 0.22]);
    }
  }
  // near bank: framing clumps well away from the landing
  for (const [cx, cz, n, rx] of [[-17, -4.2, 9, 5], [19, -4.4, 9, 5], [-33, -3, 14, 9], [36, -3, 14, 9], [-60, -2, 20, 14], [62, -2, 20, 14], [-17, 12, 8, 5], [18, 13, 8, 5], [0, 24, 14, 12]])
    for (let i = 0; i < n; i++) { const x = cx + (rnd(i, cx + 1) - 0.5) * rx * 2, z = cz + (rnd(i, cx + 2) - 0.3) * 4; mg.push([x, Math.max(WATER, height(x, z)) - 0.05, z, 0.75 + rnd(i, 4) * 0.7]); }
  mangroves(root, mg);
  scatterTrees(root, 900, (i, r) => { const x = -260 + r(1) * 520; return [x, farShore(x) - 8 - r(2) * 80]; }, height, ["mango", "peepal", "island"], [6, 11], 5);
  scatterTrees(root, 380, (i, r) => { const x = -200 + r(1) * 400, z = 8 + r(2) * 60; return Math.abs(x) < 16 && z < 30 ? null : [x, z]; }, height, ["mango", "peepal"], [5, 9], 17);
  palms(root, [[-12, 0, 6, 9], [-22, 0, 2, 11], [13.5, 0, 7.5, 10], [26, 0, 3, 12], [-40, 0.3, -37, 13], [-14, 0.3, -40, 11], [31, 0.3, -38, 14], [58, 0.3, -39, 11], [-70, 0.3, -36, 12], [8, 0.4, -44, 15]]);
  shrubs(root, 420, (i, r) => { const x = -70 + r(1) * 140, z = -3 + r(2) * 24; return Math.abs(x) < 8 && z < 12 ? null : [x, Math.max(z, nearShore(x) + 1.6)]; }, height, 51, "shrub", [0.5, 1.4]);

  // reeds and sedge at both edges; the landing stays open
  const reeds = [], sedge = [];
  for (let i = 0; i < 1500; i++) {
    const x = -75 + rnd(i, 61) * 150, near = i % 2 === 0;
    const z = near ? nearShore(x) + (rnd(i, 62) - 0.45) * 1.4 : farShore(x) + 1.6 + (rnd(i, 62) - 0.5) * 2.4;
    if (near && Math.abs(x) < 5.6) continue;
    (rnd(i, 63) < 0.55 ? reeds : sedge).push([x, Math.max(WATER, height(x, z)) - 0.12, z, 0.6 + rnd(i, 64) * 0.7]);
  }
  blades(root, reeds, { blades: 10, h: 1.25, w: 0.028, spread: 0.28, base: "#1e5a2a", tip: "#9ac86a", head: { n: 2, color: "#6a4a2a" }, amp: 0.12, seed: 3 });
  blades(root, sedge, { blades: 12, h: 0.7, w: 0.024, spread: 0.24, base: "#164a22", tip: "#78b858", amp: 0.17, seed: 11 });
  const turf = [];
  for (let i = 0; i < 1100; i++) { const x = -22 + rnd(i, 71) * 44, z = -3.2 + rnd(i, 72) * 16; if (Math.hypot(x, z * 1.1) < 4.4 || z < nearShore(x) + 1.2) continue; turf.push([x, height(x, z) - 0.03, z, 0.5 + rnd(i, 73) * 0.9]); }
  blades(root, turf, { blades: 9, h: 0.34, w: 0.02, spread: 0.2, base: "#1c5a1c", tip: "#8ac04a", amp: 0.2, seed: 5 });
  boulders(root, [[-7.4, -0.3, -5.2, 0.7], [8.2, -0.32, -5.6, 0.55], [-23, -0.35, -6, 0.9], [14, -0.4, -28, 0.8]]);

  // the landing: two mooring posts and a plank by the water
  const wood = pbr("rough_wood", [1, 2], "#8a5c34", 0.85, { boost: 1.2 });
  for (const [x, h] of [[-2.6, 1.0], [4.6, 0.85]]) { cyl(0.09, 0.12, h, wood, x, h / 2 - 0.25, nearShore(x) + 0.35, root); cyl(0.115, 0.115, 0.09, flat("#c8a86a"), x, h - 0.4, nearShore(x) + 0.35, root); }

  // ------------------------------------------------ the boat
  const boat = countryBoat(root, { L: 5.2, B: 1.55, stripe: "#c4402e", trim: "#f4c430" });
  const wake = wakeMesh(); root.add(wake);
  const lantern = new THREE.Group(); lantern.position.set(2.2, 0.72, 0); boat.add(lantern);
  mesh(new THREE.BoxGeometry(0.34, 0.05, 0.66), wood, 0, -0.06, 0, lantern); // bow plank the lamp sits on
  const flameL = lamp(lantern, 0, -0.035, 0, { s: 1.3, seed: 9 });
  // the light stays in the scene and is switched by intensity (a changing light count recompiles shaders)
  const lanternLight = new THREE.PointLight("#ffa44a", 0, 14, 1.8); lanternLight.position.set(2.2, 1.2, 0); boat.add(lanternLight);
  let lanternOn = false;
  const SEATS = [[1.43, 0.42, 0], [-1.43, 0.42, 0], [0.1, 0.1, 0], [-0.72, 0.1, 0], [0.82, 0.1, 0]];
  const seatsNow = SEATS.map(() => new THREE.Vector3());
  const HOME = [1.6, -6.8, 0];
  let placed = [...HOME], wk = 0;
  const place = (x, z, heading) => {
    boat.position.set(x, WATER, z);
    bob(boat, TIME.value, WATER, 0.9, 1);
    boat.rotation.y = heading;
    boat.updateMatrixWorld(true);
    SEATS.forEach((s, i) => seatsNow[i].set(...s).applyMatrix4(boat.matrixWorld));
    wake.position.set(x - Math.cos(heading) * 2.2, WATER + 0.02, z + Math.sin(heading) * 2.2); wake.rotation.y = heading;
    placed = [x, z, heading];
  };
  // moored boats and a far lamp: someone else is awake on the river
  const moored = countryBoat(root, { stripe: "#2a6fd0" }); moored.position.set(-12.5, WATER, nearShore(-12.5) - 1.1); moored.rotation.y = 0.2;
  const farBoat = countryBoat(root, { L: 6, canopy: true, stripe: "#2e8b57" }); farBoat.position.set(-52, WATER, -24); farBoat.rotation.y = 0.05;
  const farGlow = glow(root, -52, 0.75, -23.4, 1.7, "#ffb050", 0.9);

  // ------------------------------------------------ night life
  fish(root, [[-9, -12], [7, -19], [18, -10], [-22, -21], [2, -25]], { y: WATER, period: 6.5 });
  ripples(root, 34, { at: [0, WATER + 0.012, -15], box: [60, 18], max: 0.75, color: "#a8c8f0", opacity: 0.32 });
  const pads = [];
  for (const [cx, cz, n] of [[-9, -7.4, 16], [11, -8.2, 18], [-20, -25, 20], [23, -24, 22], [4, -28.5, 14]]) for (let i = 0; i < n; i++) { const a = rnd(i, cx) * 6.283, r = Math.sqrt(rnd(i, cz)) * 2.3; pads.push([cx + Math.cos(a) * r, cz + Math.sin(a) * r * 0.5, 0.6 + rnd(i, 3) * 0.7]); }
  lilies(root, pads, { y: WATER });
  floaters(root, 26, { at: [0, 0, -17], box: [90, 18], speed: 0.4, y: WATER, kind: "flower", seed: 29 });
  floaters(root, 6, { at: [0, 0, -19], box: [100, 16], speed: 0.55, y: WATER, kind: "wood", seed: 39 });
  egrets(root, { n: 2, cx: -9.5, cz: -6.2, rx: 1.2, rz: 0.4, y: WATER - 0.2 });
  egrets(root, { n: 3, cx: 15, cz: -27.5, rx: 3, rz: 0.6, y: WATER - 0.2, seed: 47 });
  fireflies(root, 260, { at: [0, 1.7, -30], box: [90, 3.2, 8], size: 0.19, seed: 43 });
  fireflies(root, 90, { at: [-14, 1.3, -3], box: [18, 2.2, 8], seed: 47 });
  fireflies(root, 90, { at: [15, 1.3, -3], box: [18, 2.2, 8], seed: 49 });
  fireflies(root, 40, { at: [0, 1.6, -14], box: [26, 2, 14], size: 0.09, seed: 53 });
  fireflies(root, 60, { at: [0, 1.5, 7], box: [22, 2.4, 8], seed: 59 });
  flock(root, { n: 11, at: [0, 15, -62], spread: 3, speed: 0.36, size: 1.5, color: "#0a0c1c", mode: "pass", span: 150, flapRate: 4, seed: 6 });
  const fogA = mist(root, 44, { at: [0, WATER - 0.06, -25], box: [150, 0.35, 12], w: 11, h: 1.5, color: "#6f90c8", opacity: 0.26 });
  const fogB = mist(root, 20, { at: [0, WATER - 0.08, -12], box: [90, 0.2, 10], w: 8, h: 0.75, color: "#7fa0d8", opacity: 0.16, speed: 0.55, seed: 107 });

  let mk = 1;
  control(root, (t) => {
    fogA.material.uniforms.uK.value = fogB.material.uniforms.uK.value = mk; fogA.visible = fogB.visible = mk > 0.001;
    wake.material.uniforms.uK.value = wk; wake.visible = wk > 0.001;
    bob(moored, t, WATER, 2.4);
    farBoat.position.x = ((t * 0.22 + 18) % 140) - 70; farGlow.position.x = farBoat.position.x; bob(farBoat, t, WATER, 4, 1.2);
    farGlow.material.opacity = 0.75 + 0.12 * Math.sin(t * 7.3) + 0.08 * Math.sin(t * 17);
  });
  const set = {
    root, preset: "night", shadowSize: 20, height, sunSky: [0.22, 0.27, -0.94], boat, moored,
    preset_override: { zenith: "#040a2a", horizon: "#23508c", ground: "#101830", sun: "#a8c4ff", sunI: 1.75, hemiS: "#6a8cc8", hemiG: "#242038", hemiI: 1.15, fog: "#183060", near: 55, far: 430, clouds: 0.22, dir: [0.34, 0.6, 0.55], env: 0.12, stars: 1, disc: "#eaf2ff", exposure: 1.04, tint: "#bccbf2", fill: "#b0c4f8", fillI: 0.8, finish: "night" },
    anchors: { stage: [0, 0, 0], stageR: 3.2, landing: [1.2, -0.05, -4.2], boatHome: [HOME[0], WATER, HOME[1]], water: WATER, riverZ: [-29, -6], farBank: [0, 0.2, -33] },
    // boatAt(x, z, heading, {wake}): place the boat (heading 0 = bow toward +x); returns the seat positions
    boatAt(x, z, heading = 0, { wake: w = 0 } = {}) { wk = clamp(w); place(x, z, heading); return seatsNow.map((v) => v.toArray()); },
    // seat(i): world position of a place in the boat as it is now: 0 bow thwart, 1 stern thwart, 2 middle floor, 3 floor aft, 4 floor fore
    seat(i) { return seatsNow[i].toArray(); },
    get boatPos() { return placed; },
    // lantern(on): small lamp on the bow
    lantern(on) { lanternOn = !!on; lantern.visible = lanternOn; lanternLight.intensity = lanternOn ? 6 * (1 + 0.04 * Math.sin(TIME.value * 13) + 0.03 * Math.sin(TIME.value * 29)) : 0; },
    // mist(k): low mist on the water
    mist(k) { mk = clamp(k, 0, 1.6); },
    reset() { mk = 1; wk = 0; lanternOn = false; lantern.visible = false; lanternLight.intensity = 0; place(...HOME); },
  };
  set.reset();
  return set;
}
