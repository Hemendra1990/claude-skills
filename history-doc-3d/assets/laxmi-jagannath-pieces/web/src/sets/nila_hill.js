// nila_hill: the blue hill above the sea (Skanda Purana ch. 1-9). A headland pointing EAST into the sea, plateau at y = 12 above
// sea level 0, real gold sand, dunes rolling away WEST toward the grey-green far country. On the plateau: the Rohini pool (west),
// the jewelled platform of the blue-stone Lord, the great banyan (east of the pool).
// Controls a shot calls from run() (the engine reads the set's light AFTER run, and calls reset() before every frame):
//   set.light(a, b, k)  light state "afternoon" | "dusk" | "amber" | "storm", blended a -> b by k
//   set.storm(k)        0..1 flying sand, gold haze, wind roaring in the banyan
//   set.wall(x, k)      a rolling wall of sand, its front at world x, opacity k
//   set.bury(b)         0..1 a clean golden heap rises over platform and pool; the pool fills with sand
//   set.stage(on)       platform, pool, banyan on/off (the building-site shot hides them)
// Stand every figure on set.height(x, z). Anchors: set.anchors.
import * as THREE from "three";
import { water, Inst, mesh, box, cyl, pbr, flat, gold, rnd, clamp, lerp, smooth, fbm, ridged, palms, WIND, PRESETS, mixPreset } from "../world/kit.js";
import { flock, motes, blades, lilies, butterflies, noiseTex, limb, solid } from "../world/alive.js";
import { scatterTrees } from "./common.js";

// ---------------------------------------------------------------- layout (x east, z south, y up)
export const SEA = 0, FLOOR = 18;                  // plateau height above the sea
export const POOL = { x: -4.8, z: -3.0, r: 3.0 };    // water radius; stone steps reach r 3.9
export const PLAT = { x: 2.8, z: -3.2, w: 5.4, d: 4.2, top: 0.86 };
export const BANYAN = { x: 9.5, z: -9.5 };
export const DUNE = { x: -23, z: 0 };
const TIP = 50;                                      // x of the east shoreline at z = 0

const smin = (a, b, k) => -k * Math.log(Math.exp(-a / k) + Math.exp(-b / k));
const halfW = (x) => 48 + 700 * smooth(-70, -330, x);
// metres inside the coast (land > 0)
function inside(x, z) {
  return smin(halfW(x) - Math.abs(z), TIP - x, 12) + (fbm(x * 0.03 + 3, z * 0.03) - 0.5) * 6;
}
const plat = (x) => FLOOR - 9 * smooth(-40, -330, x);
export function height(x, z) {
  const s = inside(x, z);
  if (s <= 0) { const q = -s; return -(0.085 * Math.min(q, 25) + 0.15 * Math.max(q - 25, 0)); }
  let h = 0.9 * smooth(0, 8, s) + (plat(x) - 0.9) * smooth(6, 30, s);
  // dunes, bigger toward the west; crest lines run north-south (wind from the west)
  const dA = 0.25 + 3.2 * smooth(-22, -120, x);
  h += dA * ((fbm(x * 0.045 + 5, z * 0.012) - 0.45) * 2.2 + (ridged(x * 0.03 + 9, z * 0.011, 3) - 0.5) * 0.9) * smooth(8, 20, s);
  // the great dune: gentle on the stage side, steep slip face on the far side
  const u = (x - DUNE.x) / (x > DUNE.x ? 8.5 : 6.5);
  h += 3.4 * Math.exp(-u * u) * Math.exp(-Math.pow((z - DUNE.z) / 20, 2));
  // flat stage
  const fl = 1 - smooth(14, 19, Math.hypot(x - 0.5, z + 3));
  h = lerp(h, FLOOR, fl);
  // pool basin: the stone steps cover the slope, the water sits inside
  const d = Math.hypot(x - POOL.x, z - POOL.z);
  h -= 1.4 * smooth(3.5, 2.6, d);
  return h;
}

// ---------------------------------------------------------------- light states
const st = (base, o) => ({ fill: "#ffe9d2", ...PRESETS[base], ...o });
export const STATES = {
  afternoon: st("day", { zenith: "#2a6fd0", horizon: "#c4e0f4", ground: "#b8a060", sun: "#ffe6b8", sunI: 3.3, hemiS: "#d2e2ff", hemiG: "#bea256", hemiI: 1.1, fog: "#cfe0ec", near: 150, far: 1100, clouds: 0.5, dir: [0.38, 0.62, 0.52], env: 0.5, disc: "#ffd02a", exposure: 0.96, tint: "#fff6e6", fillI: 0.95, fill: "#fff2dc" }),
  late: st("day", { zenith: "#3f78c8", horizon: "#ffd9a0", ground: "#b89850", sun: "#ffd290", sunI: 3.1, hemiS: "#e8d0b0", hemiG: "#b08a48", hemiI: 1.15, fog: "#f4dcb4", near: 150, far: 1100, clouds: 0.55, dir: [0.45, 0.36, 0.82], env: 0.42, disc: "#ffcf30", exposure: 0.98, tint: "#ffefd6", fillI: 0.98, fill: "#ffe0b4" }),
  dusk: st("dusk", { zenith: "#33408f", horizon: "#ff9a46", ground: "#a05a30", sun: "#ff9a3a", sunI: 3.2, hemiS: "#e0b090", hemiG: "#a8602e", hemiI: 1.3, fog: "#f09a60", near: 120, far: 1000, clouds: 0.55, dir: [0.5, 0.26, 0.82], env: 0.32, disc: "#ffc02a", exposure: 0.99, tint: "#ffe0c0", fillI: 1.0, fill: "#ffcf9e" }),
  amber: st("dusk", { zenith: "#4a2f78", horizon: "#ff7424", ground: "#8a4a28", sun: "#ff7a2a", sunI: 2.7, hemiS: "#d89c78", hemiG: "#9a5428", hemiI: 1.2, fog: "#e08038", near: 100, far: 900, clouds: 0.6, dir: [0.55, 0.2, 0.8], env: 0.26, disc: "#ffb020", exposure: 1.0, tint: "#ffd2a0", fillI: 1.0, fill: "#ffc088" }),
  storm: st("dusk", { zenith: "#8a5426", horizon: "#e0a040", ground: "#a06a28", sun: "#ffb050", sunI: 1.3, hemiS: "#e8c080", hemiG: "#b07a30", hemiI: 1.3, fog: "#d9983a", near: 6, far: 80, clouds: 0, stars: 0, dir: [0.55, 0.16, 0.82], env: 0.25, disc: "#ffc060", exposure: 1.0, tint: "#ffd8a0", fillI: 1.0, fill: "#ffc890" }),
};
const FINISH_OF = { afternoon: "dawn", late: "dawn", dusk: "dusk", amber: "dusk", storm: "dusk" };

// ---------------------------------------------------------------- textures and small helpers
function sandTexture() {
  const N = 512, c = document.createElement("canvas"); c.width = c.height = N; const g = c.getContext("2d"), img = g.createImageData(N, N);
  const hash = (x, y, s) => { const v = Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
  const vn = (x, y, p, s) => { const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy), h = (a, b) => hash(((a % p) + p) % p, ((b % p) + p) % p, s); return lerp(lerp(h(ix, iy), h(ix + 1, iy), u), lerp(h(ix, iy + 1), h(ix + 1, iy + 1), u), v); };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const u = x / N, v = y / N;
    const warp = vn(u * 5, v * 5, 5, 1) * 3.4 + vn(u * 13, v * 13, 13, 2) * 1.0;
    const rip = 0.5 + 0.5 * Math.sin((u * 18 + v * 5 + warp) * Math.PI * 2) * (0.75 + 0.25 * Math.sin((v * 7 + warp * 0.5) * 6.28));
    const grain = 0.9 + 0.1 * hash(x, y, 7), blotch = 0.93 + 0.07 * vn(u * 9, v * 9, 9, 3);
    const val = (0.84 + 0.16 * rip) * grain * blotch;
    const i = (y * N + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = Math.min(255, val * 262); img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.colorSpace = THREE.SRGBColorSpace; return t;
}
let SOFT = null;
export function softPuff() {
  if (SOFT) return SOFT;
  const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d");
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, "rgba(255,255,255,0.95)"); r.addColorStop(0.5, "rgba(255,255,255,0.45)"); r.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  SOFT = new THREE.CanvasTexture(c); SOFT.colorSpace = THREE.SRGBColorSpace; return SOFT;
}
const lathe = (pts, seg = 28) => new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a, b)), seg);
// non-uniform grid line: dense near the stage, coarse far away
function gridLine(min, max, centre, base, grow, flatR) {
  const out = [min]; let x = min;
  while (x < max) { x += base + grow * Math.max(0, Math.abs(x - centre) - flatR); out.push(Math.min(x, max)); if (out[out.length - 1] >= max) break; }
  return out;
}

// ---------------------------------------------------------------- terrain
const C = (h) => new THREE.Color(h);
const GOLD1 = C("#f3c232"), GOLD2 = C("#e0a216"), GOLD3 = C("#ffd24e"), WET = C("#a9701c"), SLATE = C("#4468b4"), SLATE2 = C("#2f4f9a"), SCRUB = C("#4f7d55"), SCRUB2 = C("#7b9a50"), FAR = C("#9aa56a"), FAR2 = C("#7d925e"), BED = C("#caa254");
function groundColor(x, z, h, out) {
  const s = inside(x, z);
  const dx = height(x + 1.5, z) - height(x - 1.5, z), dz = height(x, z + 1.5) - height(x, z - 1.5), slope = Math.hypot(dx, dz) / 3;
  out.copy(GOLD1).lerp(GOLD2, fbm(x * 0.04, z * 0.04 + 7)).lerp(GOLD3, smooth(0.55, 0.8, fbm(x * 0.09 + 2, z * 0.03)) * 0.7);
  const rk = smooth(0.1, 0.27, slope) * smooth(34, 24, s);
  out.lerp(SLATE, rk * (0.5 + 0.5 * fbm(x * 0.1, z * 0.1))).lerp(SLATE2, rk * smooth(0.5, 0.8, fbm(x * 0.2 + 5, z * 0.2)) * 0.6);
  const sc = smooth(0.06, 0.14, slope) * (1 - rk) * smooth(3, 12, s) * smooth(30, 18, s);
  out.lerp(fbm(x * 0.13, z * 0.13) > 0.5 ? SCRUB : SCRUB2, sc * smooth(0.42, 0.56, fbm(x * 0.06 + 4, z * 0.06)) * 0.9);
  out.lerp(WET, smooth(2.0, 0.1, h) * smooth(-6, 0, s) * 0.75);
  if (s < 0) out.copy(BED).lerp(WET, 0.3);
  const far = smooth(-100, -200, x);
  out.lerp(fbm(x * 0.03, z * 0.03) > 0.5 ? FAR : FAR2, far * 0.92);
  return out;
}
function buildTerrain(root) {
  const xs = gridLine(-1000, 170, 10, 0.9, 0.03, 30), zs = gridLine(-900, 900, -2, 0.9, 0.03, 30);
  const nx = xs.length, nz = zs.length, pos = new Float32Array(nx * nz * 3), col = new Float32Array(nx * nz * 3), uv = new Float32Array(nx * nz * 2), idx = [];
  const c = new THREE.Color();
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
    const k = j * nx + i, x = xs[i], z = zs[j], h = height(x, z);
    pos[k * 3] = x; pos[k * 3 + 1] = h; pos[k * 3 + 2] = z;
    groundColor(x, z, h, c); col[k * 3] = c.r; col[k * 3 + 1] = c.g; col[k * 3 + 2] = c.b;
    uv[k * 2] = x / 6; uv[k * 2 + 1] = z / 6;
  }
  for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx - 1; i++) { const a = j * nx + i, b = a + 1, d = a + nx, e = d + 1; idx.push(a, d, b, b, d, e); }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  geo.setIndex(idx); geo.computeVertexNormals();
  const tex = sandTexture();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, map: tex, bumpMap: tex, bumpScale: 1.6, roughness: 0.97, metalness: 0, envMapIntensity: 0.45 }));
  m.receiveShadow = true; root.add(m); return m;
}

// ---------------------------------------------------------------- sea: reflective water + surf foam from the depth of the seabed
function buildSea(root) {
  const BOXC = [20, 0], BOXS = 620, R = 400, data = new Uint16Array(R * R);
  for (let j = 0; j < R; j++) for (let i = 0; i < R; i++) {
    const x = BOXC[0] + (i / (R - 1) - 0.5) * BOXS, z = BOXC[1] + (j / (R - 1) - 0.5) * BOXS;
    data[j * R + i] = THREE.DataUtils.toHalfFloat(clamp(-height(x, z), -30, 60));
  }
  const dtex = new THREE.DataTexture(data, R, R, THREE.RedFormat, THREE.HalfFloatType); dtex.magFilter = dtex.minFilter = THREE.LinearFilter; dtex.wrapS = dtex.wrapT = THREE.ClampToEdgeWrapping; dtex.needsUpdate = true;
  const sea = water(3600, 3600, SEA, { color: "#06628a", size: 1.5, distortion: 2.4, speed: 0.7 });
  const u = sea.material.uniforms;
  u.uDepth = { value: dtex }; u.uBox = { value: new THREE.Vector3(BOXC[0], BOXC[1], BOXS) }; u.uNoise = { value: noiseTex() }; u.uT = { value: 0 };
  u.uShallow = { value: new THREE.Color("#25a8a2") }; u.uFoam = { value: new THREE.Color("#fffaf0") };
  let fs = sea.material.fragmentShader;
  fs = fs.replace("void main() {", `uniform sampler2D uDepth, uNoise; uniform vec3 uBox, uShallow, uFoam; uniform float uT;
    float depthAt(vec2 p){ vec2 q = (p - uBox.xy) / uBox.z + 0.5; if (q.x < 0.0 || q.x > 1.0 || q.y < 0.0 || q.y > 1.0) return 60.0; return texture2D(uDepth, q).r; }
    void main() {`);
  fs = fs.replace("vec3 scatter =", "vec3 wcol = mix(uShallow, waterColor, smoothstep(0.4, 20.0, depthAt(worldPosition.xz)));\n vec3 scatter =").replace("waterColor * (1.0 - 0.72 * uDark)", "wcol * (1.0 - 0.72 * uDark)");
  fs = fs.replace("gl_FragColor = vec4( outgoingLight, alpha );", `
    vec2 wp = worldPosition.xz;
    float dep = depthAt(wp);
    float n1 = texture2D(uNoise, wp * 0.011 + vec2(uT * 0.004, 0.0)).r;
    float n2 = texture2D(uNoise, wp * 0.06).g;
    float n3 = texture2D(uNoise, wp * 0.21 + vec2(0.0, uT * 0.01)).b;
    // swell crests walk toward the shore along the depth contours and break
    float ph = dep * 0.5 + uT * 0.14 + n1 * 1.4;
    float f = fract(ph);
    float lead = smoothstep(0.0, 0.025, f) * (1.0 - smoothstep(0.025, 0.55, f));
    float amp = smoothstep(14.0, 2.2, dep) + smoothstep(46.0, 10.0, dep) * 0.3;
    float foam = lead * amp * smoothstep(0.2, 0.7, n2 * 0.7 + n3 * 0.5);
    foam += smoothstep(1.3, 0.0, dep) * (0.55 + 0.45 * sin(uT * 0.8 + n1 * 7.0)) * smoothstep(0.35, 0.8, n3 + 0.2);
    // far swell and whitecaps all the way to the horizon
    float swell = 0.5 + 0.5 * sin(dot(wp, vec2(0.021, 0.008)) + uT * 0.55 + n1 * 5.0);
    float cap = smoothstep(0.7, 0.9, texture2D(uNoise, wp * 0.034 + vec2(uT * 0.012, uT * 0.004)).r) * smoothstep(0.45, 0.85, swell) * smoothstep(8.0, 30.0, dep);
    float streak = smoothstep(0.88, 0.99, swell) * smoothstep(0.4, 0.75, n2) * 0.45 * smoothstep(8.0, 40.0, dep);
    foam = clamp(foam + cap * 0.9 + streak, 0.0, 1.0);
    outgoingLight = mix(outgoingLight, uFoam * 0.92, foam * 0.92);
    gl_FragColor = vec4( outgoingLight, alpha );`);
  sea.material.fragmentShader = fs;
  const base = sea.userData.tick; sea.userData.tick = (t) => { base(t); u.uT.value = t; };
  root.add(sea); return sea;
}

// ---------------------------------------------------------------- the great banyan
// where the crown really is, from its own vertices: 1.6 m cells with the height of the crown's underside, edge cells dropped
function canopyCells(g, n0, by) {
  const cell = 1.6, cells = new Map(), v = new THREE.Vector3(), m4 = new THREE.Matrix4();
  g.updateMatrixWorld(true);
  g.children.slice(n0).forEach((ch) => ch.traverse((o) => {
    if (!o.geometry?.attributes?.position) return;
    const pos = o.geometry.attributes.position, n = o.isInstancedMesh ? o.count : 1;
    for (let k = 0; k < n; k++) {
      if (o.isInstancedMesh) { o.getMatrixAt(k, m4); m4.premultiply(o.matrixWorld); } else m4.copy(o.matrixWorld);
      for (let i = 0; i < pos.count; i += 3) {
        v.fromBufferAttribute(pos, i).applyMatrix4(m4);
        if (v.y - by < 6) continue;
        const cx = Math.round(v.x / cell), cz = Math.round(v.z / cell), key = cx + "," + cz;
        let e = cells.get(key); if (!e) cells.set(key, e = { x: cx * cell, z: cz * cell, cx, cz, ys: [] });
        e.ys.push(v.y);
      }
    }
  }));
  const dense = new Map([...cells].filter(([, e]) => e.ys.length > 60));
  return [...dense.values()]
    .filter((e) => [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([dx, dz]) => dense.has((e.cx + dx) + "," + (e.cz + dz))))
    .map((e) => { e.ys.sort((a, b) => a - b); return { x: e.x, z: e.z, y: e.ys[Math.floor(e.ys.length * 0.08)] }; });
}

// ---------------------------------------------------------------- the great banyan
function buildBanyan(root) {
  const g = new THREE.Group(); root.add(g);
  const bx = BANYAN.x, bz = BANYAN.z, by = FLOOR;
  // the giant peepal of the model library is the banyan: trunk, limbs and a broad crown (its two small neighbours are dropped)
  const n0 = g.children.length;
  const crown = new Inst("peepal");
  crown.parts = crown.parts.filter((p) => { p.geo.computeBoundingBox(); return p.geo.boundingBox.clone().applyMatrix4(p.local).max.y > 10; });
  crown.add(bx - 0.1, by, bz, crown.h * 1.35, 0.6); crown.build(g);
  // aerial roots hang only from under the crown (the crown sits east and south of the trunk, so none in open sky): slim, slightly crooked strands, some reaching the ground (never on the stage side)
  const cells = canopyCells(g, n0, by).filter((c) => Math.hypot(c.x - bx, c.z - bz) > 2.4);
  const strands = [];
  if (cells.length) for (let i = 0, made = 0; i < 160 && made < 40; i++) {
    const c = cells[Math.floor(rnd(i, 21) * cells.length)], x = c.x + (rnd(i, 22) - 0.5) * 1.0, z = c.z + (rnd(i, 28) - 0.5) * 1.0, gy = height(x, z);
    if (Math.hypot(x - PLAT.x, z - PLAT.z) < 6.4 || Math.hypot(x - POOL.x, z - POOL.z) < 5.4) continue;
    const top = c.y + 0.5, ground = rnd(i, 24) < 0.4 && top - gy < 15, bot = ground ? gy - 0.05 : top - (1.6 + rnd(i, 25) * 3.6);
    const px = [x], pz = [z], py = [top];
    for (let q = 1; q <= 3; q++) { px.push(x + (rnd(i * 7 + q, 26) - 0.5) * 0.7 * q * 0.5); pz.push(z + (rnd(i * 7 + q, 27) - 0.5) * 0.7 * q * 0.5); py.push(lerp(top, bot, q / 3)); }
    for (let q = 0; q < 3; q++) strands.push(limb([px[q], py[q], pz[q]], [px[q + 1], py[q + 1], pz[q + 1]], 0.07 - q * 0.012, 0.06 - q * 0.012 - 0.004, "#5f4631", 5));
    made++;
  }
  solid(strands, g);
  return g;
}

// ---------------------------------------------------------------- the jewelled platform
function buildPlatform(root) {
  const g = new THREE.Group(); g.position.set(PLAT.x, FLOOR, PLAT.z); root.add(g);
  const blue = new THREE.MeshStandardMaterial({ color: "#2b4d9a", roughness: 0.3, metalness: 0.18 }), blue2 = new THREE.MeshStandardMaterial({ color: "#3a62b4", roughness: 0.28, metalness: 0.2 });
  const au = gold(), red = flat("#b3202c", 0.8), saf = flat("#f08a1c", 0.85);
  const gem = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.08, metalness: 0.3, emissive: c, emissiveIntensity: 0.32 });
  const W = PLAT.w, D = PLAT.d;
  box(W, 0.3, D, blue, 0, 0.15, 0, g); box(W + 0.16, 0.06, D + 0.16, au, 0, 0.33, 0, g);
  box(W - 0.6, 0.3, D - 0.6, blue2, 0, 0.51, 0, g); box(W - 0.44, 0.06, D - 0.44, au, 0, 0.69, 0, g);
  box(W - 0.9, 0.1, D - 0.9, red, 0, 0.78, 0, g); box(W - 1.1, 0.04, D - 1.1, saf, 0, 0.84, 0, g);
  const cols = ["#e01c3a", "#12a86a", "#2a6fe0", "#f8f6ee"];
  // jewels along every edge of both tiers
  const row = (len, y, off, axis, k0) => { for (let i = 0; i <= len; i++) { const p = -len * 0.25 * 0 + (i / len - 0.5) * (axis === "x" ? W - 0.4 : D - 0.4); const m = mesh(new THREE.SphereGeometry(0.075, 10, 8), gem(cols[(i + k0) % 4]), axis === "x" ? p : off, y, axis === "x" ? off : p, g); m.scale.set(1, 0.8, 1); } };
  row(11, 0.15, D / 2 + 0.02, "x", 0); row(11, 0.15, -D / 2 - 0.02, "x", 1); row(9, 0.15, W / 2 + 0.02, "z", 2); row(9, 0.15, -W / 2 - 0.02, "z", 3);
  row(10, 0.51, (D - 0.6) / 2 + 0.02, "x", 1); row(10, 0.51, -(D - 0.6) / 2 - 0.02, "x", 2); row(8, 0.51, (W - 0.6) / 2 + 0.02, "z", 0); row(8, 0.51, -(W - 0.6) / 2 - 0.02, "z", 1);
  // gold corner finials
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const m = mesh(lathe([[0.01, 0], [0.14, 0.02], [0.1, 0.12], [0.16, 0.2], [0.08, 0.3], [0.01, 0.4]], 14), au, sx * (W / 2 - 0.1), 0.32, sz * (D / 2 - 0.1), g); m.scale.setScalar(1.2); mesh(new THREE.SphereGeometry(0.06, 10, 8), gem("#e01c3a"), sx * (W / 2 - 0.1), 0.78, sz * (D / 2 - 0.1), g); }
  // marigold garland along the front
  const mari = [flat("#f58a14", 0.7), flat("#ffc61a", 0.7)];
  for (let i = 0; i < 36; i++) { const p = (i / 35 - 0.5) * (W - 0.3); mesh(new THREE.SphereGeometry(0.065, 8, 6), mari[i % 2], p, 0.42 - Math.sin((i / 35) * Math.PI) * 0.1 * 0 + 0.08, D / 2 + 0.07, g); }
  // a low jewelled seat for Lakshmi at the Lord's left (screen right): set behind her card
  const seat = new THREE.Group(); seat.position.set(1.55, 0.86, -0.66); g.add(seat);
  cyl(0.46, 0.52, 0.3, au, 0, 0.15, 0, seat, { seg: 20 }); cyl(0.42, 0.42, 0.08, red, 0, 0.32, 0, seat, { seg: 20 });
  for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.283; mesh(new THREE.SphereGeometry(0.05, 8, 6), gem(cols[i % 4]), Math.cos(a) * 0.5, 0.12, Math.sin(a) * 0.5, seat); }
  return g;
}

// ---------------------------------------------------------------- the Rohini pool
function buildPool(root) {
  const g = new THREE.Group(); g.position.set(POOL.x, FLOOR, POOL.z); root.add(g);
  const stone = pbr("large_sandstone_blocks", [8, 1], "#cfdcee", 0.9, { boost: 1.35, side: THREE.DoubleSide });
  mesh(lathe([[4.0, -0.4], [4.0, 0.1], [3.6, 0.1], [3.6, 0.2], [3.1, 0.2], [3.1, -1.4], [0.01, -1.4]], 48), stone, 0, 0, 0, g);
  mesh(new THREE.TorusGeometry(3.1, 0.07, 8, 56), gold(), 0, 0.22, 0, g, { rx: Math.PI / 2 });
  const wat = mesh(new THREE.CircleGeometry(3.08, 48), new THREE.MeshStandardMaterial({ color: "#1d86a6", roughness: 0.03, metalness: 0.15, envMapIntensity: 1.6 }), 0, -0.3, 0, g, { rx: -Math.PI / 2, cast: false });
  const sand = mesh(new THREE.CircleGeometry(3.05, 40), flat("#e6a418", 0.95), 0, -1.35, 0, g, { rx: -Math.PI / 2, cast: false }); sand.visible = false;
  g.userData.wat = wat; g.userData.sand = sand;
  return g;
}

// ---------------------------------------------------------------- the clean golden heap
function buildHeap(root) {
  const RX = 9.6, RZ = 6.4, H = 2.9, n = 40, pos = [], idx = [];
  const cx = (POOL.x + PLAT.x) / 2 - 0.2, cz = (POOL.z + PLAT.z) / 2;
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) {
    const u = (i / n - 0.5) * 2, v = (j / n - 0.5) * 2, r = Math.hypot(u, v), k = Math.max(0, 1 - r * r);
    const rip = 0.04 * Math.sin((u * RX) * 2.6 + v * 2) * k;
    pos.push(u * RX, Math.pow(k, 1.5) * H * (1 + 0.1 * Math.cos(u * 3)) + rip - 0.05 * (1 - k), v * RZ);
  }
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + 1, d = a + n + 1, e = d + 1; idx.push(a, d, b, b, d, e); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  const uv = []; for (let k = 0; k < pos.length; k += 3) uv.push(pos[k] / 5, pos[k + 2] / 5);
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  const tex = sandTexture();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: "#f0b02a", map: tex, bumpMap: tex, bumpScale: 1.6, roughness: 0.96 }));
  m.castShadow = m.receiveShadow = true; m.position.set(cx, FLOOR, cz); m.visible = false; root.add(m); return m;
}

// ---------------------------------------------------------------- flying sand, haze and the rolling wall (all deterministic in t)
function buildStorm(root, state) {
  const puffMat = (op, col) => new THREE.MeshBasicMaterial({ map: softPuff(), color: col, transparent: true, depthWrite: false, opacity: op, fog: false });
  const quad = new THREE.PlaneGeometry(1, 1);
  // specks and haze follow the camera
  const NS = 900, specks = new THREE.InstancedMesh(quad, puffMat(0.8, "#ffd37a"), NS); specks.frustumCulled = false; specks.renderOrder = 6; root.add(specks);
  const NH = 70, haze = new THREE.InstancedMesh(quad, puffMat(0.2, "#e8a640"), NH); haze.frustumCulled = false; haze.renderOrder = 5; root.add(haze);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3();
  const wrap = (v, s) => ((v % s) + s) % s;
  const ticks = (t, cam) => {
    const k = state.storm; specks.visible = haze.visible = k > 0.02;
    if (k > 0.02 && cam) {
      Q.copy(cam.quaternion);
      specks.count = Math.floor(NS * clamp(k * 1.1)); haze.count = Math.floor(NH * clamp(k * 1.2));
      for (let i = 0; i < specks.count; i++) {
        const bx = 70, by = 14, bz = 70;
        const x = wrap(rnd(i, 1) * bx + t * (24 + 10 * rnd(i, 4)) - cam.position.x, bx) - bx / 2, y = wrap(rnd(i, 2) * by + Math.sin(t * 2 + i) * 0.4 - cam.position.y + 6, by) - by / 2 + 1 * 0, z = wrap(rnd(i, 3) * bz + t * 3 - cam.position.z, bz) - bz / 2;
        const sz = 0.07 + 0.2 * rnd(i, 6);
        specks.setMatrixAt(i, M.compose(P.set(cam.position.x + x, cam.position.y + y, cam.position.z + z), Q, S.set(sz * 2.6, sz, 1)));
      }
      for (let i = 0; i < haze.count; i++) {
        const bx = 60, by = 16, bz = 60;
        const x = wrap(rnd(i, 11) * bx + t * 9 - cam.position.x, bx) - bx / 2, y = (rnd(i, 12) - 0.3) * by * 0.7, z = wrap(rnd(i, 13) * bz + t * 1.5 - cam.position.z, bz) - bz / 2;
        const d = Math.hypot(x, z), sz = 5 + 6 * rnd(i, 14);
        haze.setMatrixAt(i, M.compose(P.set(cam.position.x + x, cam.position.y + y, cam.position.z + z), Q, S.setScalar(d < 3.5 ? 0 : sz)));
      }
      specks.instanceMatrix.needsUpdate = haze.instanceMatrix.needsUpdate = true;
      specks.material.opacity = 0.75 * clamp(k * 1.5); haze.material.opacity = 0.12 + 0.16 * k;
    }
    WIND.value = state.wind + 3.2 * k;
  };
  root.add(Object.assign(new THREE.Object3D(), { userData: { tick: ticks, early: true } }));
  // the wall: big puffs along a travelling front, heavier toward the ground
  const NW = 220, wall = new THREE.InstancedMesh(quad, puffMat(0.5, "#ffffff"), NW); wall.frustumCulled = false; wall.renderOrder = 4; wall.visible = false; root.add(wall);
  const c0 = new THREE.Color("#a9681c"), c1 = new THREE.Color("#ffd27c"), cc = new THREE.Color();
  for (let i = 0; i < NW; i++) wall.setColorAt(i, cc.copy(c0).lerp(c1, Math.pow(rnd(i, 52), 1.3)));
  wall.userData.tick = (t, cam) => {
    wall.visible = state.wallK > 0.01 && !!cam; if (!wall.visible) return;
    Q.copy(cam.quaternion);
    for (let i = 0; i < NW; i++) {
      const hgt = Math.pow(rnd(i, 51), 1.3) * 26, off = rnd(i, 53) * 16 - 4 - hgt * 0.22 + Math.sin(t * 1.3 + i) * 0.8;
      const x = state.wallX + off, z = (rnd(i, 54) - 0.5) * 110 + Math.sin(t * 0.8 + i * 2) * 1.2, y = FLOOR - 1 + hgt + Math.sin(t * 1.9 + i) * 0.6;
      const sz = 8 + 11 * rnd(i, 55), d = P.set(x, y, z).distanceTo(cam.position);
      wall.setMatrixAt(i, M.compose(P, Q, S.setScalar(d < 5 ? 0 : sz)));
    }
    wall.instanceMatrix.needsUpdate = true; wall.material.opacity = 0.72 * state.wallK;
  };
  // sand combed off the dune crests by the first wind
  const NG = 160, ground = new THREE.InstancedMesh(quad, puffMat(0.3, "#f0c060"), NG); ground.frustumCulled = false; ground.renderOrder = 3; root.add(ground);
  ground.userData.tick = (t, cam) => {
    ground.visible = state.streams > 0.01 && !!cam; if (!ground.visible) return;
    Q.copy(cam.quaternion);
    for (let i = 0; i < NG; i++) {
      const x = DUNE.x - 22 + wrap(rnd(i, 61) * 70 + t * (7 + 5 * rnd(i, 62)), 70), z = DUNE.z + (rnd(i, 63) - 0.5) * 40;
      const y = height(x, z) + 0.12 + 0.5 * rnd(i, 64);
      ground.setMatrixAt(i, M.compose(P.set(x, y, z), Q, S.set(1.6 + 2 * rnd(i, 65), 0.45 + 0.4 * rnd(i, 66), 1)));
    }
    ground.instanceMatrix.needsUpdate = true; ground.material.opacity = 0.34 * state.streams;
  };
  return { specks, haze, wall, ground };
}

// ---------------------------------------------------------------- the set
export function nila_hill() {
  const root = new THREE.Group();
  buildTerrain(root);
  const sea = buildSea(root);
  const banyan = buildBanyan(root), platform = buildPlatform(root), pool = buildPool(root), heap = buildHeap(root);
  const state = { storm: 0, streams: 0, wallK: 0, wallX: -200, wind: 1 };
  const fx = buildStorm(root, state);
  lilies(root, [[-5.6, -2.3, 1], [-4.3, -3.9, 0.9], [-3.9, -2.6, 1.1], [-6, -4.1, 0.8], [-5.0, -3.0, 1.0]].map(([x, z, s]) => [x, z, s]), { y: FLOOR - 0.28 });

  // rock outcrops and boulders in hill-slate blue; palms and trees on the flanks
  const slate = new Inst("rock", { tint: "#6a8ce8" });
  for (let i = 0; i < 70; i++) { const a = rnd(i, 71) * 6.283, d = 24 + rnd(i, 72) * 26, x = Math.cos(a) * d * 1.35 + 8, z = Math.sin(a) * d - 3; const s = inside(x, z); if (s < 7 || s > 26 || Math.hypot(x - 2, z + 3) < 18) continue; slate.add(x, height(x, z) - 0.25, z, 1.2 + rnd(i, 73) * 3.4, rnd(i, 74) * 6); }
  [[-9, -19, 2.4], [-3, -22, 3.2], [3, -20.5, 2.2], [10, -22, 3.4], [17, -19, 2.8], [-15, -17, 2.0], [22, -16, 2.6], [19, -23, 3.8], [27, -19, 3.6], [14, -26, 4.2], [-20, -15, 2.2], [-12, 19, 2.4], [8, 21, 3.0], [18, 18, 2.6], [-3, 24, 3.4]].forEach(([x, z, h], i) => slate.add(x, height(x, z) - 0.4, z, h, rnd(i, 75) * 6));
  slate.build(root);
  const pl = [];
  for (let i = 0; i < 90; i++) { const x = -30 + rnd(i, 81) * 120, z = -75 + rnd(i, 82) * 150, s = inside(x, z); if (s < 1 || s > 26) continue; pl.push([x, height(x, z) - 0.15, z, 8 + rnd(i, 83) * 5]); }
  palms(root, pl);
  scatterTrees(root, 420, (i, r) => { const x = -60 + r(1) * 150, z = -80 + r(2) * 160, s = inside(x, z); return Math.hypot(x - 0.5, z + 3) < 26 || (x > -48 && (s < 6 || s > 24)) ? null : [x, z]; }, height, ["mango", "peepal", "island"], [5, 9], 21);
  scatterTrees(root, 900, (i, r) => { const x = -230 - r(1) * 700, z = -450 + r(2) * 900; return [x, z]; }, height, ["mango", "peepal"], [7, 12], 27);
  // far country trees muted toward grey-green
  // dune grass tufts in the wind
  const tufts = [];
  for (let i = 0; i < 700; i++) { const x = -105 + rnd(i, 91) * 80, z = -12 + rnd(i, 92) * 24; if (inside(x, z) < 14 || x > -27 || Math.abs(z) > 10) continue; tufts.push([x, height(x, z) - 0.03, z, 0.7 + rnd(i, 93) * 0.9]); }
  blades(root, tufts, { blades: 9, h: 0.5, w: 0.022, spread: 0.18, base: "#7a8a2a", tip: "#e6d46a", amp: 0.22, seed: 7, tints: ["#ffffff", "#fff0c0", "#f2e8a0"] });

  // life: gulls over the sea, a pass of egrets, dust motes glinting in the light
  flock(root, { n: 11, at: [48, 22, -6], r: [30, 22], speed: 0.2, size: 0.55, color: "#fbf9f0", seed: 5 });
  flock(root, { n: 7, at: [-4, 28, -12], r: [16, 11], speed: 0.26, size: 0.5, color: ["#fbf9f0", "#e8e4d8"], seed: 12 });
  flock(root, { n: 9, at: [20, 20, -38], spread: 2.4, speed: 0.3, size: 0.6, color: "#ffffff", mode: "pass", span: 170, flapRate: 7, seed: 18 });
  motes(root, 80, { at: [0, 3.4, -3], box: [34, 6, 26], color: "#ffe2a0" }).position.y = FLOOR - 0;
  butterflies(root, { n: 3, at: [-2, FLOOR + 1.1, -1], r: 4, seed: 9 });

  // the banyan's long shadow as a soft dark band lying on the stage floor (grows from the trunk)
  const shadeTex = (() => { const cv = document.createElement("canvas"); cv.width = 256; cv.height = 128; const g = cv.getContext("2d"); const im = g.createImageData(256, 128);
    for (let y = 0; y < 128; y++) for (let x = 0; x < 256; x++) { const u = x / 255, v = y / 127, a = smooth(0, 0.08, u) * smooth(1, 0.55, u) * smooth(0, 0.3, v) * smooth(1, 0.7, v); const i = (y * 256 + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = Math.round(255 * a); }
    g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const shadeMesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2).translate(0.5, 0, 0), new THREE.MeshBasicMaterial({ map: shadeTex, color: "#2a1030", transparent: true, opacity: 0.4, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -3 }));
  shadeMesh.position.set(BANYAN.x, FLOOR + 0.05, BANYAN.z); shadeMesh.renderOrder = 2; shadeMesh.visible = false; root.add(shadeMesh);

  // ---- state and controls
  const set = {
    root, preset: "dawn", shadowSize: 28, fillI: 1, height, sea, banyan, platform, pool, heap, fx,
    anchors: {
      floor: FLOOR, height, sea: SEA,
      platform: [PLAT.x, FLOOR + PLAT.top, PLAT.z], lord: [PLAT.x - 0.15, FLOOR + PLAT.top, PLAT.z + 0.25], seat: [PLAT.x + 1.55, FLOOR + PLAT.top + 0.36, PLAT.z - 0.04],
      pool: [POOL.x, FLOOR, POOL.z], poolR: POOL.r, banyan: [BANYAN.x, FLOOR, BANYAN.z], dune: [DUNE.x, height(DUNE.x, DUNE.z), DUNE.z],
      heap: [(POOL.x + PLAT.x) / 2 - 0.2, FLOOR, (POOL.z + PLAT.z) / 2],
    },
    light(a = "afternoon", b = a, k = 0) {
      const p = k <= 0 || a === b ? STATES[a] : k >= 1 ? STATES[b] : mixPreset(STATES[a], STATES[b], k);
      set.preset_override = p; set.preset = FINISH_OF[k > 0.5 ? b : a]; set.sunSkyNow = p.dir;
    },
    storm(k) { state.storm = clamp(k); },
    wind(w) { state.wind = w; },
    sun(dir) { set.preset_override = { ...set.preset_override, dir }; set.sunSkyNow = dir; },
    streams(k) { state.streams = clamp(k); },
    wall(x, k = 1) { state.wallX = x; state.wallK = clamp(k); },
    bury(b) {
      b = clamp(b); heap.visible = b > 0.001;
      const e = smooth(0, 1, b); heap.scale.set(lerp(0.55, 1, e), Math.max(0.001, e), lerp(0.55, 1, e));
      const fill = smooth(0.25, 0.7, b); pool.userData.sand.visible = fill > 0.001; pool.userData.sand.position.y = lerp(-1.35, 0.18, fill);
    },
    // the banyan's shadow: a soft band from the trunk toward heading ang (radians, 0 = west, positive swings south), length len metres, strength k 0..1
    shade(len, k, ang = 0.55) {
      shadeMesh.visible = k > 0.01 && len > 1; shadeMesh.rotation.y = -Math.PI - ang * 0 + (ang); shadeMesh.rotation.y = Math.PI + ang;
      shadeMesh.scale.set(Math.max(1, len), 1, 20); shadeMesh.material.opacity = 0.86 * k;
      const p = set.preset_override, kk = clamp(k) * 0.5;
      if (p) set.preset_override = { ...p, sunI: p.sunI * (1 - 0.35 * kk), tint: "#" + new THREE.Color(p.tint || "#ffffff").lerp(new THREE.Color("#bfa0b8"), kk).getHexString() };
    },
    stage(on) { banyan.visible = platform.visible = pool.visible = !!on; },
    reset() {
      set.light("afternoon"); state.storm = 0; state.streams = 0; state.wallK = 0; state.wind = 1;
      heap.visible = false; shadeMesh.visible = false; pool.userData.sand.visible = false; banyan.visible = platform.visible = pool.visible = true;
    },
  };
  set.light("afternoon");
  return set;
}
