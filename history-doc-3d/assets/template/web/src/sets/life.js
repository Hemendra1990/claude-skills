// Life for the older sets: birds, wind-stirred cloth and grass, animals, motes, smoke, night fireflies.
// Everything here is a pure function of time and stays away from where the shots stage characters.
import * as THREE from "three";
import { flag, mesh, box, cyl, flat, gold, rnd, TIME } from "../world/kit.js";
import { part, solid, ball, flock, butterflies, motes, fireflies, smoke, fire, pennants, cloth, blades, pigeons, cow, ticker, swing, noiseTex } from "../world/alive.js";
import { boat } from "./common.js";

// highest point of a model (for a pennant on a temple spire)
function topOf(obj) {
  obj.updateMatrixWorld(true);
  const v = new THREE.Vector3(), top = new THREE.Vector3(0, -1e9, 0);
  obj.traverse((o) => {
    if (!o.isMesh) return;
    const p = o.geometry.attributes.position;
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); if (v.y > top.y) top.copy(v); }
  });
  return top;
}
function spireFlag(root, temple, size) {
  const t = topOf(temple);
  cyl(size * 0.035, size * 0.045, size * 1.5, flat("#5a3418"), t.x, t.y + size * 0.65, t.z, root);
  flag(root, t.x, t.y + size * 1.1, t.z, "#e8261c", size);
}
const findByHeight = (root, minY) => root.children.find((o) => { const b = new THREE.Box3().setFromObject(o); return b.max.y > minY && b.max.y - b.min.y > minY * 0.8 && b.max.x - b.min.x < 80; });
const SPARROW = { size: 0.55, body: "#9a6a3a", wing: "#6a4426", neck: "#e8d2a8", feet: "#c47a4a" };
function incense(root, x, y, z, seed) {
  cyl(0.05, 0.09, 0.14, gold(), x, y + 0.07, z, root);
  for (let k = 0; k < 3; k++) cyl(0.004, 0.004, 0.32, flat("#5a2a1a"), x + (k - 1) * 0.025, y + 0.28, z, root, { rz: (k - 1) * 0.12, cast: false });
  smoke(root, 16, { at: [x, y + 0.45, z], radius: 0.03, height: 2.2, size: 0.07, grow: 0.42, color: "#f2ece4", opacity: 0.42, rate: 0.16, drift: 0.6, seed });
}
function tufts(root, n, place, height, opt, seed) {
  const list = [];
  for (let i = 0; i < n; i++) { const p = place(i, (s) => rnd(i, seed + s)); if (p) list.push([p[0], height(p[0], p[1]) - 0.03, p[1], 0.6 + rnd(i, seed + 7) * 0.9]); }
  blades(root, list, opt);
}

// let the sun in under a veranda roof, and trade the pale sky for a rich one
function openRoof(set, roofY) {
  for (const o of set.root.children) if (o.isMesh && Math.abs(o.position.y - roofY) < 0.01 && o.geometry.parameters?.height < 0.3) o.castShadow = false;
  Object.assign(set.preset_override, { horizon: "#a8d6fa", fog: "#bcd9f2" });
}
function veranda_today(set) {
  const { root } = set;
  openRoof(set, 4.55); set.fillI = 0.8;
  const temple = findByHeight(root, 30); if (temple) spireFlag(root, temple, 2.4);
  flock(root, { n: 13, at: [16, 36, -78], r: [15, 12], speed: 0.24, size: 1.1, color: "#2a2630", seed: 3 });
  flock(root, { n: 9, at: [0, 10, -30], spread: 1.8, speed: 0.4, size: 0.45, color: "#35c44a", mode: "pass", span: 70, flapRate: 12, seed: 5 });
  pigeons(root, { n: 6, cx: 2.1, cz: 2.7, rx: 1.0, rz: 0.55, y: 0, sky: [4, 5, 2], seed: 71, ...SPARROW });
  pigeons(root, { n: 5, cx: -5.2, cz: 3.4, rx: 1.2, rz: 0.8, y: 0, sky: [-6, 5, 3], seed: 83, ...SPARROW });
  butterflies(root, { n: 4, at: [3.6, 1.55, 2.2], r: 0.75, size: 0.045 });
  motes(root, 60, { at: [-0.6, 2.0, -0.4], box: [7, 2.4, 2.6], color: "#ffe2a8" });
  // mango-leaf and marigold toran under the eave
  pennants(root, [-6.1, 3.92, 0.66], [4.1, 3.92, 0.66], { n: 36, sag: 0.22, size: 0.24, colors: ["#2f8a2a", "#4aa832", "#ffa11f", "#2f8a2a"], seed: 4 });
  cow(root, 7.6, 0, -1.2, -0.7, { color: "#f1e9da", patch: "#b9743a", seed: 6 });
  const wood = flat("#6a4020");
  for (const x of [-10.9, -8.1]) cyl(0.05, 0.06, 1.9, wood, x, 0.95, 0.6, root);
  cyl(0.01, 0.01, 2.8, flat("#c8a86a"), -9.5, 1.84, 0.6, root, { rz: Math.PI / 2 });
  ["#e0262e", "#f4c430", "#2a8fd0"].forEach((c, k) => cloth(root, -10.3 + k * 0.8, 1.82, 0.6, 0, 0.68, 1.05, c, { seed: k + 3, amp: 0.18 }));
  smoke(root, 16, { at: [-13, 4.8, -4], radius: 0.15, height: 5, size: 0.35, grow: 1.4, color: "#e4ded8", opacity: 0.3, rate: 0.12, drift: 2.4, seed: 181 });
  fireflies(root, 120, { at: [0, 1.2, 6], box: [22, 2.2, 9], seed: 41 });
}

function puri_danda(set) {
  const { root } = set;
  const temple = findByHeight(root, 40); if (temple) spireFlag(root, temple, 3.4);
  flock(root, { n: 24, at: [0, 50, -132], r: [26, 18], speed: 0.2, size: 1.8, color: "#23202c", seed: 2 });
  flock(root, { n: 14, at: [0, 19, -48], spread: 2.4, speed: 0.4, size: 0.7, color: "#f4f4ee", mode: "pass", span: 90, seed: 9 });
  flock(root, { n: 9, at: [-18, 15, -14], r: [10, 12], speed: 0.4, size: 0.45, color: "#35c44a", flapRate: 12, seed: 12 });
  for (const [z, y, k] of [[-36, 8.4, 0], [-14, 8.8, 1], [22, 8.6, 2]]) pennants(root, [-22.5, y, z], [22.5, y, z], { n: 46, sag: 1.5, size: 0.55, colors: ["#f5731f", "#f4c430", "#d9342b", "#2e8b57", "#2a6fd0"], seed: k + 2 });
  motes(root, 120, { at: [0, 3, 4], box: [22, 6, 20], color: "#ffe0a0" });
}

function temple_gate(set) {
  const { root, temple } = set;
  set.preset_override = { sun: "#ffe2b6", dir: [0.38, 0.55, 0.74], sunI: 3.1 }; set.fillI = 1.0;
  if (temple) spireFlag(root, temple, 1.8);
  pigeons(root, { n: 7, cx: -6.6, cz: 1.6, rx: 1.5, rz: 1.1, y: 0.15, sky: [-6, 7, -1], seed: 21 });
  pigeons(root, { n: 6, cx: 6.6, cz: 0.6, rx: 1.4, rz: 1.2, y: 0.15, sky: [6, 7, -1], seed: 33 });
  flock(root, { n: 14, at: [2, 33, -52], r: [14, 11], speed: 0.28, size: 1.0, color: "#26222e", seed: 4 });
  flock(root, { n: 7, at: [0, 13, -14], spread: 1.6, speed: 0.4, size: 0.45, color: "#35c44a", mode: "pass", span: 60, flapRate: 12, seed: 7 });
  motes(root, 70, { at: [0, 2.4, -2], box: [11, 4, 5], color: "#ffe4ac" });
  incense(root, -2.75, 0.65, -4.35, 191); incense(root, 2.75, 0.65, -4.35, 193);
  for (const s of [-1, 1]) pennants(root, [s * 3.4, 6.75, -4.86], [s * 11.4, 6.75, -4.86], { n: 22, sag: 0.55, size: 0.36, colors: ["#e0262e", "#f4c430", "#2e8b57"], seed: s + 5 });
  fireflies(root, 60, { at: [0, 1.4, 4], box: [20, 2.4, 6], seed: 45 });
}

function puri_court(set) {
  const { root } = set;
  incense(root, -1.75, 0, -4.7, 195); incense(root, 1.75, 0, -4.7, 197);
  motes(root, 90, { at: [0, 2.4, -2.5], box: [10, 4, 7], color: "#ffdc9a" });
  // marigold strands that stir beside the throne
  for (const [x, k] of [[-2.5, 0], [-2.05, 1], [2.05, 2], [2.5, 3]]) {
    const g = new THREE.Group(); g.position.set(x, 4.25, -5.75); root.add(g);
    const parts = [];
    for (let i = 0; i < 15 - (k % 3); i++) parts.push(part(new THREE.IcosahedronGeometry(0.075, 1), i % 4 === 3 ? "#2f8a2a" : i % 2 ? "#ffb11f" : "#f5731f", [0, -i * 0.12, 0]));
    solid(parts, g, { cast: false });
    swing(root, g, 0.035 + 0.008 * k, 1.35 + 0.13 * k, k * 1.9);
  }
  flock(root, { n: 11, at: [0, 17, -46], spread: 2.2, speed: 0.36, size: 0.8, color: "#2a2630", mode: "pass", span: 90, seed: 11 });
  fireflies(root, 60, { at: [0, 1.6, 3], box: [20, 2.4, 6], seed: 49 });
}

function war_plain(set) {
  const { root, height } = set;
  set.fogNear = 190; set.fogFar = 950;
  flock(root, { n: 9, at: [0, 30, -48], r: [28, 20], speed: 0.13, size: 1.9, color: "#3a2418", beat: 0, flapRate: 3, seed: 5 });
  flock(root, { n: 16, at: [0, 17, -34], spread: 2.4, speed: 0.4, size: 0.6, color: "#1e1a24", mode: "pass", span: 100, seed: 13 });
  tufts(root, 2600, (i, r) => { const x = (r(1) < 0.5 ? -1 : 1) * (11.5 + r(2) * r(2) * 38); return [x, -55 + r(3) * 100]; }, height, { blades: 9, h: 0.48, w: 0.022, spread: 0.22, base: "#6a7a14", tip: "#e8c83a", amp: 0.24, seed: 5 }, 211);
  for (const [x, z, i] of [[-30, -16, 0], [-37, 15, 1], [33, -20, 2], [38, 11, 3]]) {
    const f = fire(root, [x, height(x, z) + 0.15, z], { radius: 0.42, height: 1.0, tongues: 9, light: 0, smokeH: 11, smokeOpacity: 0.34, seed: 601 + i * 13 });
    f.set(0.9);
  }
  motes(root, 60, { at: [0, 2.2, 0], box: [20, 4, 30], color: "#ffd89a" });
}

function fort_hill(set) {
  const { root, height } = set;
  set.fogNear = 220; set.fogFar = 1000;
  flock(root, { n: 17, at: [0, 54, -95], r: [34, 22], speed: 0.2, size: 1.7, color: "#26222e", seed: 6 });
  flock(root, { n: 11, at: [0, 22, -40], spread: 2.4, speed: 0.4, size: 0.8, color: "#f4f4ee", mode: "pass", span: 100, seed: 15 });
  tufts(root, 3200, (i, r) => [-44 + r(1) * 88, -34 + r(2) * 62], height, { blades: 9, h: 0.46, w: 0.022, spread: 0.22, base: "#4a7a14", tip: "#d8d23a", amp: 0.24, seed: 5 }, 223);
  butterflies(root, { n: 8, at: [3, 0.9, 6], r: 3.5, size: 0.07, seed: 25 });
  smoke(root, 22, { at: [-9, 42, -95], radius: 0.6, height: 14, size: 1.4, grow: 4, color: "#e0dad4", opacity: 0.32, rate: 0.08, drift: 8, seed: 185 });
  motes(root, 50, { at: [0, 2, 6], box: [18, 3.5, 14] });
}

function scribe_veranda(set) {
  const { root } = set;
  openRoof(set, 4.3); set.fillI = 0.8;
  motes(root, 60, { at: [0, 1.9, -0.8], box: [6, 2.4, 2.8], color: "#ffe2a8" });
  butterflies(root, { n: 5, at: [2.9, 0.95, 2.4], r: 1.1, size: 0.045, seed: 29 });
  pigeons(root, { n: 5, cx: -2.7, cz: 2.7, rx: 1.0, rz: 0.6, y: 0, sky: [-4, 5, 1], seed: 87, ...SPARROW });
  flock(root, { n: 9, at: [3, 9, -22], spread: 1.7, speed: 0.4, size: 0.45, color: "#35c44a", mode: "pass", span: 60, flapRate: 12, seed: 17 });
  pennants(root, [-4.15, 3.7, 0.84], [4.15, 3.7, 0.84], { n: 30, sag: 0.18, size: 0.22, colors: ["#2f8a2a", "#4aa832", "#ffa11f", "#2f8a2a"], seed: 8 });
  fireflies(root, 90, { at: [0, 1.2, 5], box: [20, 2.2, 8], seed: 51 });
}

function historian_study(set) {
  const { root } = set;
  const fillL = new THREE.PointLight("#ffe6c4", 13, 16, 1.5); fillL.position.set(-0.6, 3.9, 1.6); root.add(fillL);
  const winL = new THREE.PointLight("#8ab4ff", 7, 7, 1.5); winL.position.set(3.2, 2.8, -2.6); root.add(winL);
  const wood = flat("#4a2814", 0.55);
  // the window now shows a living evening sky: drifting cloud, swaying palm, birds
  const sky = new THREE.ShaderMaterial({
    uniforms: { uT: TIME, uNoise: { value: noiseTex() } },
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `uniform float uT; uniform sampler2D uNoise; varying vec2 vUv;
      float bird(vec2 p, float s, float flap){ p /= s; return (1.0 - smoothstep(0.05, 0.11, abs(p.y - abs(p.x) * flap + 0.0))) * step(abs(p.x), 0.9); }
      void main(){
        vec3 c = mix(vec3(0.95, 0.42, 0.16), vec3(0.12, 0.2, 0.55), smoothstep(0.1, 0.9, vUv.y));
        float n = texture2D(uNoise, vUv * vec2(0.7, 1.5) + vec2(uT * 0.012, 0.3)).r;
        c = mix(c, vec3(1.0, 0.68, 0.5), smoothstep(0.55, 0.78, n) * 0.85);
        for (int i = 0; i < 3; i++) { float f = float(i); vec2 at = vec2(fract(uT * 0.035 + f * 0.09), 0.72 - f * 0.055 + 0.02 * sin(uT * 1.3 + f * 2.0));
          c = mix(c, vec3(0.08, 0.04, 0.08), bird(vUv - at, 0.032, 0.35 + 0.35 * sin(uT * 9.0 + f * 2.0))); }
        // palm silhouette at the left edge, fronds stirring
        float s = sin(uT * 1.1) * 0.012;
        vec2 q = vUv - vec2(0.2 + s, 0.52); q.y += q.x * q.x * 2.6; // fronds droop
        float trunk = (1.0 - smoothstep(0.012, 0.02, abs(vUv.x - 0.17 - s * vUv.y * 1.8))) * step(vUv.y, 0.52);
        float a = atan(q.y, q.x), r = length(q);
        float fronds = 1.0 - smoothstep(0.0, 0.02, r - (0.07 + 0.15 * pow(abs(cos(a * 3.5 + sin(uT * 1.6) * 0.12)), 5.0)));
        float hill = step(vUv.y, 0.13 + 0.05 * texture2D(uNoise, vec2(vUv.x * 0.8, 0.5)).r);
        c = mix(c, vec3(0.05, 0.08, 0.09), max(max(trunk, fronds), hill));
        gl_FragColor = vec4(c, 1.0);
        #include <colorspace_fragment>
      }`,
  });
  mesh(new THREE.PlaneGeometry(2.4, 2.2), sky, 3.4, 2.9, -3.372, root, { cast: false });
  for (const [x, k] of [[2.02, 1], [4.78, 2]]) cloth(root, x, 4.22, -3.26, 0, 0.55, 2.55, "#a8323a", { seed: k, amp: 0.055 });
  cyl(0.025, 0.025, 3.3, gold(), 3.4, 4.24, -3.24, root, { rz: Math.PI / 2 });
  // pendulum clock
  const clock = new THREE.Group(); clock.position.set(0.55, 3.55, -3.4); root.add(clock);
  box(0.52, 1.05, 0.14, wood, 0, -0.18, 0, clock);
  mesh(new THREE.CircleGeometry(0.19, 28), flat("#f6ecd0"), 0, 0.08, 0.075, clock, { cast: false });
  mesh(new THREE.TorusGeometry(0.19, 0.022, 8, 32), gold(), 0, 0.08, 0.08, clock, { cast: false });
  const hand = (len, w) => { const g = new THREE.Group(); g.position.set(0, 0.08, 0.09); clock.add(g); box(w, len, 0.006, flat("#1c120c"), 0, len / 2 - 0.015, 0, g, { cast: false }); return g; };
  const hh = hand(0.09, 0.018), mm = hand(0.15, 0.011);
  hh.rotation.z = -1.9;
  const pend = new THREE.Group(); pend.position.set(0, -0.2, 0.082); clock.add(pend);
  box(0.016, 0.34, 0.006, gold(), 0, -0.17, 0, pend, { cast: false });
  mesh(new THREE.CircleGeometry(0.075, 20), gold(), 0, -0.37, 0.008, pend, { cast: false });
  ticker(root, (t) => { pend.rotation.z = Math.sin(t * Math.PI) * 0.17; mm.rotation.z = -0.8 - t * (Math.PI / 1800); });
  // a cup of tea, still steaming
  cyl(0.075, 0.055, 0.1, flat("#f2e8d4", 0.35), 1.72, 1.01, 0.0, root);
  mesh(new THREE.TorusGeometry(0.035, 0.009, 6, 18), flat("#f2e8d4", 0.35), 1.8, 1.015, 0.0, root);
  smoke(root, 12, { at: [1.72, 1.08, 0], radius: 0.02, height: 0.55, size: 0.045, grow: 0.16, color: "#fbf6ee", opacity: 0.36, rate: 0.3, drift: 0.1, seed: 199 });
  // loose page edges lifting in the draught
  for (const [x, z, k] of [[-1.2, -0.12, 0], [0.9, -0.02, 1]]) {
    const g = new THREE.Group(); g.position.set(x, 0.975, z); root.add(g);
    mesh(new THREE.PlaneGeometry(0.34, 0.22).rotateX(-Math.PI / 2).translate(0.17, 0, 0), flat("#efe4c6"), 0, 0, 0, g, { cast: false }).material.side = THREE.DoubleSide;
    ticker(root, (t) => (g.rotation.z = 0.03 + Math.max(0, Math.sin(t * 1.7 + k * 2.4)) * 0.22 * (0.6 + 0.4 * Math.sin(t * 9 + k))));
  }
  motes(root, 80, { at: [0.2, 2.0, -1.2], box: [6, 2.6, 3.4], color: "#ffd890" });
}

// birds over the land and boats working the sea (S = world units per degree)
function mapLife(set, sea, birds, boatScale) {
  const { root, S } = set;
  for (const o of root.children) if (o.material?.uniforms?.waterColor) o.material.uniforms.waterColor.value.set("#1496d2");
  for (const [lon, lat, n, rDeg, h, seed] of birds) {
    const p = set.ll([lon, lat]);
    flock(root, { n, at: [p.x, p.y + h * S, p.z], r: [rDeg * S, rDeg * S * 0.7], speed: 0.16, size: boatScale * 2.4, color: "#fbf6ea", seed });
  }
  sea.forEach(([lon, lat, ry], i) => {
    const p = set.ll([lon, lat]);
    const g = new THREE.Group(); root.add(g);
    boat(g, 0, 0, 0, 0, boatScale, i % 2 ? "#f6ead0" : "#e2602c");
    const dx = Math.cos(ry), dz = -Math.sin(ry);
    ticker(root, (t) => {
      const a = t * 0.16 + i * 2.1, s = Math.sin(a) * S * 0.16;
      g.position.set(p.x + dx * s, 0.05 + Math.sin(t * 1.5 + i * 2) * 0.06 * boatScale * 2, p.z + dz * s);
      g.rotation.set(Math.sin(t * 1.1 + i) * 0.05, Math.cos(a) >= 0 ? ry : ry + Math.PI, Math.sin(t * 1.4 + i * 3) * 0.045, "YXZ");
    });
  });
}
const map3d = (set) => mapLife(set,
  [[88.4, 17.4, 0.4], [87.4, 14.6, 1.9], [83.0, 11.4, 1.1], [72.6, 16.0, 1.7], [90.6, 19.6, 0.2], [86.8, 19.0, 2.6]],
  [[85.6, 20.6, 9, 1.4, 0.9, 3], [81.0, 17.0, 7, 2.2, 1.1, 5], [87.6, 18.2, 8, 1.2, 0.5, 7]], 0.36);
const map_odisha = (set) => mapLife(set,
  [[86.55, 19.55, 0.7], [87.0, 20.25, 1.2], [86.05, 19.2, 0.5], [85.4, 18.9, 0.9], [87.15, 19.7, 2.4], [85.36, 19.7, 0.3]],
  [[85.4, 19.75, 11, 0.28, 0.16, 3], [85.9, 20.45, 8, 0.4, 0.22, 5], [86.5, 19.7, 9, 0.45, 0.14, 7]], 0.3);

export const LIFE = { veranda_today, puri_danda, temple_gate, puri_court, war_plain, fort_hill, scribe_veranda, historian_study, map3d, map_odisha };
export function addLife(SETS) {
  for (const [name, add] of Object.entries(LIFE)) {
    const build = SETS[name]; if (!build) continue;
    SETS[name] = () => { const set = build(); add(set); return set; };
  }
  return SETS;
}
