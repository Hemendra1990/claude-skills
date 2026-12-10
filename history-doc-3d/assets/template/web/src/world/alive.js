// Things that make a set live: birds, animals, insects, grass, cloth, fire, smoke, rain, mist, ripples.
// Everything is a pure function of film time (TIME uniform or tick(t)): no state carried between frames.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { TIME, WIND, NIGHT, rnd, clamp, lerp, smooth, sway, glow, lamp } from "./kit.js";

// ------------------------------------------------------------------ small tools
const V = THREE.Vector3, M4 = THREE.Matrix4, Q = THREE.Quaternion, E = THREE.Euler;
const tmpM = new M4(), tmpQ = new Q(), tmpE = new E(0, 0, 0, "YXZ"), tmpP = new V(), tmpS = new V();
export function setPose(im, i, x, y, z, yaw = 0, pitch = 0, roll = 0, sx = 1, sy = sx, sz = sx) {
  tmpQ.setFromEuler(tmpE.set(pitch, yaw, roll));
  im.setMatrixAt(i, tmpM.compose(tmpP.set(x, y, z), tmpQ, tmpS.set(sx, sy, sz)));
}
// give a geometry one flat vertex colour so many parts can merge into one draw call
export function paint(geo, color) {
  const g = geo.index ? geo.toNonIndexed() : geo;
  const c = new THREE.Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3);
  g.setAttribute("color", new THREE.BufferAttribute(a, 3));
  if (!g.attributes.uv) g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(n * 2), 2));
  return g;
}
// part(geometry, colour, position, rotation, scale)
export function part(geo, color, pos = [0, 0, 0], rot = [0, 0, 0], scale = [1, 1, 1]) {
  geo.scale(scale[0], scale[1], scale[2]);
  geo.applyMatrix4(new M4().makeRotationFromEuler(new E(rot[0], rot[1], rot[2])));
  geo.translate(pos[0], pos[1], pos[2]);
  return paint(geo, color);
}
export const ball = (r, w = 12, h = 9) => new THREE.SphereGeometry(r, w, h);
export const rod = (r0, r1, h, s = 8) => new THREE.CylinderGeometry(r0, r1, h, s);
export const cone = (r, h, s = 8) => new THREE.ConeGeometry(r, h, s);
export const capsule = (r, len, s = 12) => new THREE.CapsuleGeometry(r, len, 5, s);
// a rod running from point a to point b
export function limb(a, b, r0, r1, color, seg = 7) {
  const A = new V(...a), B = new V(...b), d = B.clone().sub(A), len = d.length();
  const g = new THREE.CylinderGeometry(r1, r0, len, seg).translate(0, len / 2, 0);
  g.applyQuaternion(new Q().setFromUnitVectors(new V(0, 1, 0), d.normalize()));
  g.translate(A.x, A.y, A.z);
  return paint(g, color);
}
let VM = null;
export const vmat = () => (VM ||= new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.82, metalness: 0 }));
export function solid(parts, parent = null, { cast = true, mat = vmat() } = {}) {
  const m = new THREE.Mesh(mergeGeometries(parts), mat); m.castShadow = cast; m.receiveShadow = true; parent?.add(m); return m;
}
// call fn(t, camera) every frame the set or shot is shown
export function ticker(parent, fn) { const o = new THREE.Object3D(); o.userData.tick = fn; parent.add(o); return o; }
// control(): a set's own control ticker. The engine runs these before every other ticker, so a value pushed
// into fire / smoke / pigeons / rain here is used in the SAME frame (never the previous one).
export function control(parent, fn) { const o = ticker(parent, fn); o.userData.early = true; return o; }
// gentle pendulum for hanging things (garlands, lanterns, bells)
export function swing(parent, obj, amp = 0.05, speed = 1.7, phase = 0, axis = "z") {
  const base = obj.rotation[axis];
  return ticker(parent, (t) => { obj.rotation[axis] = base + (Math.sin(t * speed + phase) + 0.4 * Math.sin(t * speed * 2.3 + phase)) * amp * WIND.value; });
}

// ------------------------------------------------------------------ shared noise texture (tileable value noise, 4 flavours)
let NOISE = null;
export function noiseTex() {
  if (NOISE) return NOISE;
  const N = 256, data = new Uint8Array(N * N * 4);
  const hash = (x, y, s) => { const v = Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
  const vn = (x, y, p, s) => {
    const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
    const h = (a, b) => hash(((a % p) + p) % p, ((b % p) + p) % p, s);
    return lerp(lerp(h(ix, iy), h(ix + 1, iy), u), lerp(h(ix, iy + 1), h(ix + 1, iy + 1), u), v);
  };
  const fbm = (x, y, p, s) => (vn(x * p, y * p, p, s) * 8 + vn(x * p * 2, y * p * 2, p * 2, s) * 4 + vn(x * p * 4, y * p * 4, p * 4, s) * 2 + vn(x * p * 8, y * p * 8, p * 8, s)) / 15;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = (y * N + x) * 4, u = x / N, v = y / N;
    data[i] = fbm(u, v, 6, 1) * 255; data[i + 1] = fbm(u, v, 12, 2) * 255; data[i + 2] = fbm(u, v, 3, 3) * 255; data[i + 3] = hash(x, y, 4) * 255;
  }
  NOISE = new THREE.DataTexture(data, N, N);
  NOISE.wrapS = NOISE.wrapT = THREE.RepeatWrapping; NOISE.magFilter = THREE.LinearFilter; NOISE.minFilter = THREE.LinearMipmapLinearFilter; NOISE.generateMipmaps = true; NOISE.needsUpdate = true;
  return NOISE;
}

// ------------------------------------------------------------------ GPU sprites: one instanced quad cloud, motion written in GLSL
function sprites(parent, n, { body, frag, uniforms = {}, blending = THREE.NormalBlending, premultiplied = false, order = 3, seed = 1, fog = true, depthTest = true, at = null }) {
  const quad = new THREE.PlaneGeometry(1, 1);
  const geo = new THREE.InstancedBufferGeometry(); geo.index = quad.index; geo.attributes.position = quad.attributes.position; geo.attributes.uv = quad.attributes.uv;
  const s = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) s.set([rnd(i, seed), rnd(i, seed + 1), rnd(i, seed + 2), rnd(i, seed + 3)], i * 4);
  geo.setAttribute("seed", new THREE.InstancedBufferAttribute(s, 4)); geo.instanceCount = n;
  if (at) geo.setAttribute("aAt", new THREE.InstancedBufferAttribute(new Float32Array(at.flat()), 4));
  const u = THREE.UniformsUtils.merge([THREE.UniformsLib.fog]);
  Object.assign(u, { uT: TIME, uWind: WIND, uNight: NIGHT, uNoise: { value: noiseTex() } }, uniforms);
  const mat = new THREE.ShaderMaterial({
    uniforms: u, fog, transparent: true, depthWrite: false, depthTest, blending, side: THREE.DoubleSide,
    vertexShader: `attribute vec4 seed; ${at ? "attribute vec4 aAt;" : ""} uniform float uT, uWind, uNight;
      ${Object.entries(uniforms).map(([k, v]) => `uniform ${glType(v.value)} ${k};`).join("\n")}
      varying vec2 vUv; varying float vA; varying vec3 vC; varying vec4 vSeed;
      #include <fog_pars_vertex>
      void main(){
        vUv = uv; vSeed = seed; vA = 1.0; vC = vec3(1.0);
        vec4 mvPosition;
        ${body}
        gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: `uniform float uT, uNight; uniform sampler2D uNoise;
      ${Object.entries(uniforms).map(([k, v]) => `uniform ${glType(v.value)} ${k};`).join("\n")}
      varying vec2 vUv; varying float vA; varying vec3 vC; varying vec4 vSeed;
      #include <fog_pars_fragment>
      void main(){
        ${frag}
        ${fog ? "#include <fog_fragment>" : ""}
      }`,
  });
  if (premultiplied) { mat.blending = THREE.CustomBlending; mat.blendSrc = THREE.OneFactor; mat.blendDst = THREE.OneMinusSrcAlphaFactor; }
  const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; m.renderOrder = order; parent.add(m);
  return m;
}
const glType = (v) => (typeof v === "number" ? "float" : v.isVector2 ? "vec2" : v.isVector3 || v.isColor ? "vec3" : v.isVector4 ? "vec4" : v.isTexture ? "sampler2D" : "float");
const v3 = (a) => ({ value: new V(a[0], a[1], a[2]) });
const col = (c) => ({ value: new THREE.Color(c) });
const num = (x) => ({ value: x });
const FACE = "mvPosition = viewMatrix * vec4((modelMatrix * vec4(P, 1.0)).xyz, 1.0); mvPosition.xy += position.xy * S;";

// fireflies: blink and drift; appear only at night (or when k forces them)
export function fireflies(parent, n = 160, { at = [0, 1.4, 0], box = [30, 2.4, 20], size = 0.12, color = "#d8ff5a", seed = 41, always = false } = {}) {
  const m = sprites(parent, n, {
    seed, blending: THREE.AdditiveBlending, fog: false,
    uniforms: { uAt: v3(at), uBox: v3(box), uSize: num(size), uColor: col(color), uAlways: num(always ? 1 : 0) },
    body: `vec3 P = uAt + (seed.xyz - 0.5) * uBox;
      P += vec3(sin(uT * (0.3 + seed.w * 0.5) + seed.x * 40.0), sin(uT * (0.5 + seed.x * 0.4) + seed.y * 30.0) * 0.5, cos(uT * (0.27 + seed.y * 0.5) + seed.z * 20.0)) * 0.9;
      float blink = pow(0.5 + 0.5 * sin(uT * (1.3 + seed.w * 1.9) + seed.z * 60.0), 3.0);
      vA = (0.15 + 0.85 * blink) * max(uAlways, uNight);
      float S = uSize * step(0.01, vA) * (0.7 + 0.6 * seed.w);
      ${FACE}`,
    frag: `float r = length(vUv - 0.5) * 2.0; float core = smoothstep(0.36, 0.05, r), halo = pow(max(0.0, 1.0 - r), 2.2);
      gl_FragColor = vec4(uColor * (core * 3.0 + halo * 0.8), vA * clamp(core + halo, 0.0, 1.0));`,
  });
  return m;
}
// dust motes glinting in daylight
export function motes(parent, n = 90, { at = [0, 1.8, 0], box = [8, 3, 6], size = 0.025, color = "#ffe6a8", opacity = 0.75, seed = 51 } = {}) {
  return sprites(parent, n, {
    seed, blending: THREE.AdditiveBlending, fog: false,
    uniforms: { uAt: v3(at), uBox: v3(box), uSize: num(size), uColor: col(color), uOp: num(opacity) },
    body: `vec3 P = seed.xyz * uBox + vec3(uT * 0.09, uT * (0.03 + 0.04 * seed.w), uT * 0.02);
      P = mod(P, uBox) - uBox * 0.5 + uAt;
      P += vec3(sin(uT * 0.7 + seed.w * 30.0), sin(uT * 0.9 + seed.x * 30.0), cos(uT * 0.6 + seed.y * 30.0)) * 0.12;
      vA = uOp * (0.35 + 0.65 * pow(0.5 + 0.5 * sin(uT * (1.0 + seed.w) + seed.z * 50.0), 2.0)) * (1.0 - uNight * 0.8);
      float S = uSize * (0.6 + seed.w);
      ${FACE}`,
    frag: `float r = length(vUv - 0.5) * 2.0; gl_FragColor = vec4(uColor, vA * smoothstep(1.0, 0.2, r));`,
  });
}
// glowing sparks rising from a fire. set uniforms.uK 0..1
export function embers(parent, n = 90, { at = [0, 0.5, 0], radius = 0.8, height = 5, size = 0.05, color = "#ffa028", seed = 61, k = 1 } = {}) {
  return sprites(parent, n, {
    seed, blending: THREE.AdditiveBlending, order: 6, fog: false,
    uniforms: { uAt: v3(at), uR: num(radius), uH: num(height), uSize: num(size), uColor: col(color), uK: num(k) },
    body: `float life = fract(seed.x + uT * (0.22 + 0.3 * seed.y));
      float a = seed.z * 6.2831, r = sqrt(seed.w) * uR;
      vec3 P = uAt + vec3(cos(a) * r * (1.0 - life * 0.4), life * uH * (0.5 + seed.y), sin(a) * r * (1.0 - life * 0.4));
      P.x += sin(uT * 2.3 + seed.z * 40.0 + life * 9.0) * 0.35 * life + life * life * 1.2 * uWind;
      P.z += cos(uT * 1.9 + seed.w * 40.0 + life * 7.0) * 0.3 * life;
      vA = uK * smoothstep(0.0, 0.06, life) * (1.0 - life) * step(seed.w, uK + 0.1);
      float S = uSize * (0.6 + seed.y) * step(0.01, vA);
      ${FACE}`,
    frag: `float r = length(vUv - 0.5) * 2.0; gl_FragColor = vec4(uColor * 2.6, vA * smoothstep(1.0, 0.25, r));`,
  });
}
// soft rising puffs: smoke (dark), steam (white). glowColor tints the lowest part (fire light)
export function smoke(parent, n = 40, { at = [0, 1, 0], radius = 0.5, height = 8, size = 0.9, grow = 2.6, color = "#4a4248", glowColor = null, opacity = 0.55, rate = 0.1, drift = 3, seed = 71, k = 1 } = {}) {
  return sprites(parent, n, {
    seed, order: 5,
    uniforms: { uAt: v3(at), uR: num(radius), uH: num(height), uSize: num(size), uGrow: num(grow), uColor: col(color), uGlow: col(glowColor || color), uOp: num(opacity), uRate: num(rate), uDrift: num(drift), uK: num(k) },
    body: `float life = fract(seed.x + uT * uRate * (0.8 + 0.4 * seed.y));
      float a = seed.z * 6.2831, r = sqrt(seed.w) * uR;
      vec3 P = uAt + vec3(cos(a) * r, life * uH * (0.8 + 0.35 * seed.y), sin(a) * r);
      P.x += life * life * uDrift * uWind + sin(uT * 0.8 + seed.z * 30.0 + life * 5.0) * 0.5 * life;
      P.z += cos(uT * 0.6 + seed.w * 30.0 + life * 4.0) * 0.4 * life;
      vA = uOp * uK * smoothstep(0.0, 0.12, life) * pow(1.0 - life, 1.3);
      vC = mix(uGlow, uColor, smoothstep(0.02, 0.3, life)) * (0.85 + 0.3 * seed.y);
      float S = (uSize + uGrow * life) * (0.75 + 0.5 * seed.w) * step(0.003, vA);
      ${FACE}`,
    frag: `vec2 p = vUv - 0.5; float a = vSeed.x * 6.2831 + uT * 0.12 * (vSeed.y - 0.5);
      p = mat2(cos(a), -sin(a), sin(a), cos(a)) * p;
      float nz = texture2D(uNoise, p * 0.7 + vSeed.zw + vec2(0.0, -uT * 0.03)).r;
      float body = smoothstep(0.5, 0.12, length(p) + (nz - 0.5) * 0.45);
      float shade = 0.82 + 0.36 * smoothstep(-0.3, 0.3, vUv.y - 0.5 + (nz - 0.5));
      gl_FragColor = vec4(vC * shade, vA * body);`,
  });
}
// flames: camera-facing tongues of noise-driven fire plus embers, smoke, flickering light. Returns { group, set(k) }
export function fire(parent, [x, y, z], { radius = 0.8, height = 2.2, tongues = 16, light = 60, smokeH = 11, smokeOpacity = 0.5, seed = 81 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g);
  const flames = sprites(g, tongues, {
    seed, premultiplied: true, order: 4, fog: false,
    uniforms: { uR: num(radius), uH: num(height), uK: num(1) },
    body: `float a = seed.x * 6.2831, r = sqrt(seed.y) * uR * 0.75;
      vec3 base = (modelMatrix * vec4(cos(a) * r, (1.0 - r / uR) * 0.18 * uH, sin(a) * r, 1.0)).xyz;
      vec3 toCam = cameraPosition - base; toCam.y = 0.0; toCam = normalize(toCam);
      vec3 right = vec3(toCam.z, 0.0, -toCam.x);
      float grow = smoothstep(0.0, 0.7, uK) * 0.75 + 0.25;
      float H = uH * (0.55 + 0.75 * seed.z) * (1.0 - 0.45 * r / uR) * grow * (0.86 + 0.14 * sin(uT * (5.0 + seed.w * 4.0) + seed.x * 20.0));
      float W = uR * (0.75 + 0.55 * seed.w) * (0.45 + 0.55 * grow);
      vec3 P = base + right * position.x * W + vec3(sin(uT * 3.1 + seed.z * 30.0) * 0.07 * uv.y, (position.y + 0.5) * H, 0.0);
      vA = smoothstep(0.0, 0.08, uK) * step(seed.y * 0.85, uK + 0.15);
      mvPosition = viewMatrix * vec4(P * 1.0, 1.0);
      if (vA < 0.002) mvPosition = vec4(0.0, 0.0, 10.0, 1.0);`,
    frag: `float n1 = texture2D(uNoise, vec2(vUv.x * 0.9 + vSeed.x, vUv.y * 0.7 - uT * (0.85 + vSeed.w * 0.3) - vSeed.y)).r;
      float n2 = texture2D(uNoise, vec2(vUv.x * 1.8 - vSeed.z, vUv.y * 1.3 - uT * 1.7)).g;
      float x = (vUv.x - 0.5) * 2.0 + (n1 - 0.5) * 1.5 * vUv.y + (n2 - 0.5) * 0.5;
      float w = mix(0.9, 0.04, pow(vUv.y, 0.8)) * smoothstep(0.0, 0.16, vUv.y + 0.03);
      float d = (1.0 - smoothstep(w * 0.35, w, abs(x))) * (1.0 - smoothstep(0.3, 0.98, vUv.y + (n2 - 0.5) * 1.1 + (n1 - 0.5) * 0.5));
      d = smoothstep(0.06, 0.8, d);
      vec3 c = mix(vec3(0.34, 0.006, 0.0), vec3(0.95, 0.11, 0.002), smoothstep(0.02, 0.45, d));
      c = mix(c, vec3(1.25, 0.36, 0.006), smoothstep(0.5, 0.82, d));
      c = mix(c, vec3(1.7, 0.95, 0.12), smoothstep(0.86, 1.0, d) * (1.0 - vUv.y));
      float a = d * vA;
      gl_FragColor = vec4(c * a * 0.62, a * 0.74);`,
  });
  const sparks = embers(g, 110, { at: [0, height * 0.35, 0], radius: radius * 0.8, height: height * 2.4, size: 0.045, seed: seed + 7 });
  const fume = smoke(g, 46, { at: [0, height * 0.95, 0], radius: radius * 0.55, height: smokeH, size: radius * 1.1, grow: radius * 3.6, color: "#332c33", glowColor: "#a2461f", opacity: smokeOpacity, rate: 0.12, drift: 3.5, seed: seed + 9 });
  const halo = glow(g, 0, height * 0.42, 0, radius * 5.5, "#ff5a10", 0.3);
  const pl = light ? new THREE.PointLight("#ff8a2e", 0, 26, 1.7) : null; if (pl) { pl.position.set(0, height * 0.6, 0.2); g.add(pl); }
  let K = 0;
  const set = (k) => { K = clamp(k); };
  ticker(g, (t) => {
    const f = 0.82 + 0.1 * Math.sin(t * 11.3 + seed) + 0.08 * Math.sin(t * 23.7) + 0.06 * Math.sin(t * 4.1);
    flames.material.uniforms.uK.value = K; flames.visible = K > 0.001;
    sparks.material.uniforms.uK.value = K; sparks.visible = K > 0.001;
    fume.material.uniforms.uK.value = smooth(0, 0.4, K); fume.visible = K > 0.001;
    halo.visible = K > 0.001; halo.material.opacity = 0.24 * K * f; halo.scale.setScalar(radius * 5.5 * (0.55 + 0.45 * K) * (0.94 + 0.08 * f));
    if (pl) pl.intensity = light * K * f;
  });
  return { group: g, set, get k() { return K; }, light: pl };
}

// monsoon rain: lit streaks around the camera plus splash rings on the ground. set(k)
export function rain(parent, { n = 2600, y = 0, box = [34, 16, 34], seed = 91 } = {}) {
  const streaks = sprites(parent, n, {
    seed, order: 7, fog: false,
    uniforms: { uCenter: v3([0, 5, 0]), uBox: v3(box), uK: num(0), uLampA: v3([0, -99, 0]), uLampB: v3([0, -99, 0]), uColor: col("#b9cbe0") },
    body: `vec3 vel = vec3(-1.7 - uWind * 0.4, -11.5, -0.5);
      vec3 lo = uCenter - uBox * 0.5;
      vec3 P = mod(seed.xyz * uBox + vel * uT * (0.85 + 0.3 * seed.w) - lo, uBox) + lo;
      vec3 axis = normalize(vel);
      vec3 side = normalize(cross(axis, cameraPosition - P));
      float len = 0.32 + 0.34 * seed.w, dist = distance(cameraPosition, P);
      vec3 W = P + side * position.x * 0.011 + axis * position.y * len;
      float lampLit = exp(-dot(P - uLampA, P - uLampA) * 0.16) + exp(-dot(P - uLampB, P - uLampB) * 0.16);
      vC = uColor * mix(1.0, 0.55, uNight) + vec3(1.0, 0.58, 0.22) * lampLit * 1.2;
      vA = uK * (0.2 + 0.26 * seed.x + lampLit * 0.3) * smoothstep(1.2, 4.0, dist) * step(fract(seed.w * 7.31), uK) * step(${y.toFixed(2)}, P.y);
      mvPosition = viewMatrix * vec4(W, 1.0);`,
    frag: `float ax = 1.0 - abs(vUv.x - 0.5) * 2.0, ay = smoothstep(0.0, 0.3, vUv.y) * smoothstep(1.0, 0.55, vUv.y);
      gl_FragColor = vec4(vC, vA * ax * ay);`,
  });
  const splash = sprites(parent, 520, {
    seed: seed + 5, order: 3,
    uniforms: { uCenter: v3([0, 0, 0]), uK: num(0), uColor: col("#c6d6ea") },
    body: `float c = uT * (2.2 + seed.w) + seed.x * 10.0; float cyc = floor(c), life = fract(c);
      vec2 h = fract(sin(vec2(dot(vec2(cyc, seed.y * 97.0), vec2(12.9898, 78.233)), dot(vec2(cyc, seed.z * 53.0), vec2(39.346, 11.135)))) * 43758.5453);
      vec2 box = vec2(26.0), lo = uCenter.xz - box * 0.5;
      vec2 xz = mod(h * box - lo, box) + lo;
      float S = 0.04 + life * 0.2;
      vec3 W = vec3(xz.x + position.x * S, ${(y + 0.015).toFixed(3)}, xz.y - position.y * S);
      vA = uK * (1.0 - life) * 0.55 * step(fract(seed.w * 5.7), uK); vC = uColor * mix(1.0, 0.6, uNight);
      mvPosition = viewMatrix * vec4(W, 1.0);`,
    frag: `float r = length(vUv - 0.5) * 2.0; gl_FragColor = vec4(vC, vA * smoothstep(0.55, 0.8, r) * smoothstep(1.0, 0.82, r));`,
  });
  let K = 0;
  const fwd = new V();
  ticker(parent, (t, camera) => {
    streaks.visible = splash.visible = K > 0.001;
    streaks.material.uniforms.uK.value = splash.material.uniforms.uK.value = K;
    if (!camera) return;
    camera.getWorldDirection(fwd); fwd.y = 0; fwd.normalize();
    streaks.material.uniforms.uCenter.value.copy(camera.position).addScaledVector(fwd, 11);
    streaks.material.uniforms.uCenter.value.y = Math.max(camera.position.y + 2.5, y + box[1] * 0.45);
    splash.material.uniforms.uCenter.value.copy(camera.position).addScaledVector(fwd, 10);
  });
  return { set: (k) => { K = clamp(k); }, lamps: (a, b) => { streaks.material.uniforms.uLampA.value.set(...a); if (b) streaks.material.uniforms.uLampB.value.set(...b); }, get k() { return K; } };
}

// thin patches of mist lying on water, drifting
export function mist(parent, n = 26, { at = [0, 0, 0], box = [60, 0.6, 20], w = 9, h = 1.3, color = "#8fb0e0", opacity = 0.24, speed = 0.35, seed = 101 } = {}) {
  return sprites(parent, n, {
    seed, order: 4,
    uniforms: { uAt: v3(at), uBox: v3(box), uW: num(w), uH: num(h), uColor: col(color), uOp: num(opacity), uSpeed: num(speed), uK: num(1) },
    body: `float x = mod(seed.x * uBox.x + uT * uSpeed * (0.6 + seed.w), uBox.x) - uBox.x * 0.5;
      vec3 P = uAt + vec3(x, seed.y * uBox.y, (seed.z - 0.5) * uBox.z);
      float edge = smoothstep(uBox.x * 0.5, uBox.x * 0.36, abs(x));
      mvPosition = viewMatrix * vec4((modelMatrix * vec4(P, 1.0)).xyz, 1.0);
      mvPosition.x += position.x * uW * (0.6 + 0.8 * seed.w);
      mvPosition.y += (position.y + 0.5) * uH * (0.7 + 0.6 * seed.y);
      vA = uOp * uK * edge * smoothstep(2.0, 7.0, -mvPosition.z);`,
    frag: `float nz = texture2D(uNoise, vUv * vec2(1.4, 0.5) + vSeed.xy + vec2(uT * 0.012, 0.0)).r;
      float a = smoothstep(0.5, 0.0, abs(vUv.x - 0.5)) * smoothstep(0.0, 0.3, vUv.y) * smoothstep(1.0, 0.35, vUv.y) * smoothstep(0.25, 0.7, nz);
      gl_FragColor = vec4(uColor, vA * a * 1.6);`,
  });
}
// expanding rings on water (fish, rain, feet of water birds)
export function ripples(parent, n = 24, { at = [0, 0.02, 0], box = [20, 20], max = 0.9, color = "#cfe8f4", opacity = 0.45, rate = 0.35, seed = 111 } = {}) {
  return sprites(parent, n, {
    seed, order: 2,
    uniforms: { uAt: v3(at), uBox: { value: new THREE.Vector2(box[0], box[1]) }, uMax: num(max), uColor: col(color), uOp: num(opacity), uRate: num(rate) },
    body: `float c = uT * uRate * (0.7 + 0.6 * seed.w) + seed.x * 7.0; float cyc = floor(c), life = fract(c);
      vec2 h = fract(sin(vec2(dot(vec2(cyc, seed.y * 97.0), vec2(12.9898, 78.233)), dot(vec2(cyc, seed.z * 53.0), vec2(39.346, 11.135)))) * 43758.5453);
      float S = 0.08 + life * uMax * 2.0;
      vec3 P = uAt + vec3((h.x - 0.5) * uBox.x + position.x * S, 0.0, (h.y - 0.5) * uBox.y - position.y * S);
      vA = uOp * (1.0 - life) * smoothstep(0.0, 0.1, life);
      mvPosition = viewMatrix * vec4((modelMatrix * vec4(P, 1.0)).xyz, 1.0);`,
    frag: `float r = length(vUv - 0.5) * 2.0; float ring = smoothstep(0.68, 0.84, r) * smoothstep(1.0, 0.9, r) + 0.5 * smoothstep(0.36, 0.46, r) * smoothstep(0.56, 0.48, r);
      gl_FragColor = vec4(uColor, vA * ring);`,
  });
}

// ------------------------------------------------------------------ birds in the air (one draw call per flock, wings flap in the vertex shader)
function birdGeo() {
  const pos = [], wing = [];
  const tri = (a, b, c, wa = 0, wb = 0, wc = 0) => { pos.push(...a, ...b, ...c); wing.push(wa, wb, wc); };
  // body: slim diamond along +z
  const nose = [0, 0.02, 0.5], tail = [0, 0.01, -0.42], up = [0, 0.09, 0.05], dn = [0, -0.08, 0.05], l = [-0.08, 0, 0.05], r = [0.08, 0, 0.05];
  for (const [a, b] of [[up, r], [r, dn], [dn, l], [l, up]]) { tri(nose, a, b); tri(tail, b, a); }
  tri(tail, [-0.14, 0, -0.7], [0.14, 0, -0.7]);
  for (const s of [-1, 1]) { // two-segment wings
    const a = [s * 0.06, 0.02, 0.22], b = [s * 0.06, 0.02, -0.12], c = [s * 0.55, 0.02, 0.16], d = [s * 0.55, 0.02, -0.12], e = [s * 1.05, 0.02, -0.14];
    tri(a, c, b, 0, 0.45, 0); tri(b, c, d, 0, 0.45, 0.45); tri(c, e, d, 0.45, 1, 0.45);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("aWing", new THREE.Float32BufferAttribute(wing, 1));
  g.computeVertexNormals();
  return g;
}
function flapMat(color, emissive = 0.18) {
  const m = new THREE.MeshLambertMaterial({ color: "#ffffff", side: THREE.DoubleSide, emissive: new THREE.Color(color).multiplyScalar(emissive) });
  m.onBeforeCompile = (s) => {
    s.uniforms.uT = TIME;
    s.vertexShader = "attribute float aWing; attribute vec3 iFlap; uniform float uT;\n" + s.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
      float glide = smoothstep(-0.55, 0.15, sin(uT * 0.9 + iFlap.y * 1.7)) * (1.0 - iFlap.z) + iFlap.z;
      float flap = sin(uT * iFlap.x + iFlap.y) * glide;
      transformed.y += aWing * (flap * 0.55 + 0.1) + aWing * aWing * flap * 0.2;
      transformed.x *= 1.0 - aWing * 0.1 * abs(flap);`);
  };
  m.customProgramCacheKey = () => "flap";
  return m;
}
// flock circling (mode "circle") or crossing the sky in a loose V (mode "pass", along x)
export function flock(parent, { n = 14, at = [0, 14, -30], r = [14, 9], spread = 3, speed = 0.16, size = 0.5, color = "#2a2630", mode = "circle", span = 120, flapRate = 9, beat = 0, seed = 5 } = {}) {
  const geo = birdGeo();
  const f = new Float32Array(n * 3); for (let i = 0; i < n; i++) f.set([flapRate * (0.85 + rnd(i, seed) * 0.35), rnd(i, seed + 1) * 6.28, beat], i * 3);
  geo.setAttribute("iFlap", new THREE.InstancedBufferAttribute(f, 3));
  const im = new THREE.InstancedMesh(geo, flapMat(color), n); im.frustumCulled = false; parent.add(im);
  const cols = [].concat(color), c = new THREE.Color(); for (let i = 0; i < n; i++) im.setColorAt(i, c.set(cols[i % cols.length]));
  im.userData.tick = (t) => {
    for (let i = 0; i < n; i++) {
      const s = size * (0.8 + rnd(i, seed + 6) * 0.4);
      if (mode === "circle") {
        const dir = rnd(seed, 3) < 0.5 ? 1 : -1;
        const a = dir * t * speed * (0.8 + 0.4 * rnd(i, seed + 2)) + rnd(i, seed + 3) * 6.283;
        const rx = r[0] + (rnd(i, seed + 4) - 0.5) * spread * 2, rz = r[1] + (rnd(i, seed + 5) - 0.5) * spread * 2;
        const x = at[0] + Math.cos(a) * rx, z = at[2] + Math.sin(a) * rz, y = at[1] + (rnd(i, seed + 7) - 0.5) * spread + Math.sin(t * 0.7 + i) * 0.5;
        const yaw = Math.atan2(-Math.sin(a) * rx * dir, Math.cos(a) * rz * dir);
        setPose(im, i, x, y, z, yaw, Math.sin(t * 0.7 + i) * 0.08, dir * -0.28, s);
      } else {
        const row = Math.ceil(i / 2), side = i % 2 ? 1 : -1;
        const x = ((((t * speed * 10 + rnd(seed, 1) * span - row * spread * 0.55) % span) + span) % span) - span / 2;
        const y = at[1] + (rnd(i, seed + 7) - 0.5) * spread * 0.6 + Math.sin(t * 1.1 + i * 1.7) * 0.25;
        const z = at[2] + side * row * spread * 0.5 + (rnd(i, seed + 8) - 0.5) * spread * 0.5;
        setPose(im, i, at[0] + x, y, z, Math.PI / 2, 0, 0, s);
      }
    }
    im.instanceMatrix.needsUpdate = true;
  };
  im.userData.tick(0);
  return im;
}
// butterflies or dragonflies fluttering around a point
export function butterflies(parent, { n = 6, at = [0, 1, 0], r = 1.6, size = 0.07, color = ["#ffb31a", "#ff5a2a", "#7ad0ff", "#fff04a"], seed = 15 } = {}) {
  const geo = birdGeo();
  const f = new Float32Array(n * 3); for (let i = 0; i < n; i++) f.set([16 + rnd(i, seed) * 6, rnd(i, seed + 1) * 6.28, 1], i * 3);
  geo.setAttribute("iFlap", new THREE.InstancedBufferAttribute(f, 3));
  const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) * 0.9);
  const im = new THREE.InstancedMesh(geo, flapMat("#ffffff", 0.35), n); im.frustumCulled = false; parent.add(im);
  const c = new THREE.Color(); for (let i = 0; i < n; i++) im.setColorAt(i, c.set(color[i % color.length]));
  const at_ = (i, t) => [
    at[0] + Math.sin(t * (0.5 + rnd(i, seed + 2) * 0.5) + i * 2.1) * r + Math.sin(t * 1.9 + i) * r * 0.25,
    at[1] + Math.sin(t * (1.3 + rnd(i, seed + 3)) + i) * r * 0.22 + Math.sin(t * 5 + i) * 0.04,
    at[2] + Math.cos(t * (0.4 + rnd(i, seed + 4) * 0.5) + i * 1.3) * r * 0.8,
  ];
  im.userData.tick = (t) => {
    const night = NIGHT.value > 0.5;
    for (let i = 0; i < n; i++) { const a = at_(i, t), b = at_(i, t + 0.08); setPose(im, i, a[0], a[1], a[2], Math.atan2(b[0] - a[0], b[2] - a[2]), 0, 0, night ? 0 : size); }
    im.instanceMatrix.needsUpdate = true;
  };
  im.userData.tick(0);
  return im;
}

// ------------------------------------------------------------------ creatures on the ground and water
// strolls between random spots: walks for the first `move` part of each cycle, then stays and does its thing
export function wander(i, t, { cx = 0, cz = 0, rx = 2, rz = 2, period = 5, move = 0.45, seed = 1 }) {
  const u = t / period + rnd(i, seed), k = Math.floor(u), f = u - k;
  const pt = (n) => [cx + (rnd(i * 17 + n, seed + 1) * 2 - 1) * rx, cz + (rnd(i * 17 + n, seed + 2) * 2 - 1) * rz];
  const P = pt(k - 1), A = pt(k), B = pt(k + 1);
  const w = clamp(f / move), e = w * w * (3 - 2 * w);
  const h0 = Math.atan2(A[0] - P[0], A[1] - P[1]), h1 = Math.atan2(B[0] - A[0], B[1] - A[1]);
  const d = Math.atan2(Math.sin(h1 - h0), Math.cos(h1 - h0));
  return { x: lerp(A[0], B[0], e), z: lerp(A[1], B[1], e), yaw: h0 + d * smooth(0, 0.14, f), walking: f < move, f, k, step: e * Math.hypot(B[0] - A[0], B[1] - A[1]) };
}

// pigeons / crows / sparrows: peck, walk, and take off when scatter(k) is raised
export function pigeons(parent, { n = 9, cx = 0, cz = 0, rx = 2, rz = 2, y = 0, size = 1, body = "#8f95a6", wing = "#5b6074", neck = "#3f7a6a", feet = "#d9603a", sky = null, seed = 25 } = {}) {
  const bg = mergeGeometries([
    part(ball(0.1), body, [0, 0.14, 0], [-0.18, 0, 0], [0.88, 0.82, 1.35]),
    part(ball(0.07), wing, [-0.065, 0.155, -0.035], [-0.2, 0, 0], [0.45, 0.75, 1.5]),
    part(ball(0.07), wing, [0.065, 0.155, -0.035], [-0.2, 0, 0], [0.45, 0.75, 1.5]),
    part(new THREE.BoxGeometry(0.09, 0.015, 0.13), wing, [0, 0.13, -0.17], [-0.2, 0, 0]),
    part(rod(0.008, 0.008, 0.08, 5), feet, [-0.035, 0.04, 0]), part(rod(0.008, 0.008, 0.08, 5), feet, [0.035, 0.04, 0]),
  ]);
  const hg = mergeGeometries([
    part(rod(0.036, 0.055, 0.09), neck, [0, 0.02, 0], [0.45, 0, 0]),
    part(ball(0.048), body, [0, 0.075, 0.03]),
    part(cone(0.016, 0.045, 6), "#3a3030", [0, 0.07, 0.092], [Math.PI / 2, 0, 0]),
    part(ball(0.009, 6, 5), "#ff7a1a", [-0.034, 0.088, 0.055]), part(ball(0.009, 6, 5), "#ff7a1a", [0.034, 0.088, 0.055]),
  ]);
  const wg = part(new THREE.BoxGeometry(0.26, 0.008, 0.11), wing, [0.13, 0, 0]);
  const list = Array.from({ length: n }, () => {
    const g = new THREE.Group(); parent.add(g);
    const b = new THREE.Mesh(bg, vmat()); b.castShadow = true; g.add(b);
    const head = new THREE.Mesh(hg, vmat()); head.position.set(0, 0.17, 0.1); head.castShadow = true; g.add(head);
    const wings = [-1, 1].map((s) => { const w = new THREE.Mesh(wg, vmat()); w.position.set(s * 0.06, 0.18, 0); w.scale.x = s; g.add(w); return w; });
    return { g, head, wings };
  });
  let K = 0;
  const tick = ticker(parent, (t) => {
    list.forEach((p, i) => {
      const w = wander(i, t, { cx, cz, rx, rz, period: 3.2 + rnd(i, seed) * 3, move: 0.34, seed });
      let x = w.x, z = w.z, yy = y, yaw = w.yaw;
      const fly = clamp(K * 1.7 - rnd(i, seed + 8) * 0.7);
      if (fly > 0) {
        const a = t * (0.9 + rnd(i, seed + 9) * 0.5) + i * 0.9, c = sky || [cx, y + 5.5, cz];
        const ox = c[0] + Math.cos(a) * (3 + rnd(i, seed + 10) * 3), oy = c[1] + (rnd(i, seed + 11) - 0.5) * 2.4, oz = c[2] + Math.sin(a) * (2 + rnd(i, seed + 12) * 2);
        const e = fly * fly * (3 - 2 * fly);
        x = lerp(x, ox, e); yy = lerp(yy, oy, e); z = lerp(z, oz, e);
        yaw = fly > 0.4 ? Math.atan2(-Math.sin(a), Math.cos(a)) : yaw;
      }
      p.g.position.set(x, yy + (w.walking && fly === 0 ? Math.abs(Math.sin(w.step * 38)) * 0.012 : 0), z);
      p.g.rotation.y = yaw; p.g.scale.setScalar(size);
      const peck = !w.walking && rnd(i + w.k, seed + 13) < 0.75 ? Math.max(0, Math.sin(w.f * 46)) : 0;
      p.head.rotation.x = fly > 0 ? 0.3 : peck * 1.5;
      p.head.position.set(0, 0.17 - peck * 0.05, 0.1 + peck * 0.035 + (w.walking ? Math.sin(w.step * 38) * 0.018 : 0));
      p.wings.forEach((wm, k) => { wm.visible = fly > 0.02; wm.rotation.z = (k ? 1 : -1) * Math.sin(t * 22 + i) * 0.9; });
    });
  });
  return { list, tick, scatter: (k) => { K = clamp(k); } };
}

// hens and a rooster
export function hens(parent, { n = 6, cx = 0, cz = 0, rx = 2.5, rz = 2, y = 0, seed = 35 } = {}) {
  const make = (c, rooster) => {
    const g = new THREE.Group(); parent.add(g);
    const tailC = rooster ? "#12506a" : c;
    solid([
      part(ball(0.17), c, [0, 0.27, 0], [-0.12, 0, 0], [0.86, 0.92, 1.18]),
      part(ball(0.11), c, [-0.1, 0.29, -0.02], [0, 0, 0], [0.45, 0.8, 1.3]), part(ball(0.11), c, [0.1, 0.29, -0.02], [0, 0, 0], [0.45, 0.8, 1.3]),
      part(cone(0.1, rooster ? 0.3 : 0.18, 7), tailC, [0, rooster ? 0.47 : 0.4, -0.2], [-0.75, 0, 0], [0.55, 1, 1.2]),
      part(rod(0.014, 0.014, 0.14, 5), "#e8a81e", [-0.06, 0.07, 0.02]), part(rod(0.014, 0.014, 0.14, 5), "#e8a81e", [0.06, 0.07, 0.02]),
      part(new THREE.BoxGeometry(0.07, 0.012, 0.1), "#e8a81e", [-0.06, 0.008, 0.05]), part(new THREE.BoxGeometry(0.07, 0.012, 0.1), "#e8a81e", [0.06, 0.008, 0.05]),
    ], g);
    const head = new THREE.Group(); head.position.set(0, 0.34, 0.15); g.add(head);
    solid([
      part(rod(0.055, 0.085, 0.15), rooster ? "#e8861e" : c, [0, 0.05, 0.01], [0.3, 0, 0]),
      part(ball(0.066), rooster ? "#e8861e" : c, [0, 0.14, 0.05]),
      part(cone(0.024, 0.06, 6), "#f2b21e", [0, 0.13, 0.13], [Math.PI / 2, 0, 0]),
      part(ball(0.03, 8, 6), "#e0201e", [0, 0.21, 0.045], [0, 0, 0], [0.45, rooster ? 1.5 : 0.9, 1.5]),
      part(ball(0.022, 8, 6), "#e0201e", [0, 0.09, 0.09], [0, 0, 0], [0.6, 1.4, 0.8]),
      part(ball(0.011, 6, 5), "#161010", [-0.05, 0.16, 0.085]), part(ball(0.011, 6, 5), "#161010", [0.05, 0.16, 0.085]),
    ], head);
    return { g, head };
  };
  const cols = ["#f3ead8", "#b9642a", "#2c2422", "#d9a15a"];
  const list = Array.from({ length: n }, (_, i) => make(i === 0 ? "#b23a1a" : cols[i % 4], i === 0));
  ticker(parent, (t) => list.forEach((h, i) => {
    const w = wander(i, t, { cx, cz, rx, rz, period: 2.8 + rnd(i, seed) * 3, move: 0.38, seed });
    h.g.position.set(w.x, y + (w.walking ? Math.abs(Math.sin(w.step * 26)) * 0.02 : 0), w.z);
    h.g.rotation.y = w.yaw; h.g.scale.setScalar(i === 0 ? 1.18 : 0.92 + rnd(i, 9) * 0.14);
    const peck = !w.walking && rnd(i + w.k, seed + 3) < 0.8 ? Math.max(0, Math.sin(w.f * 40)) : 0;
    h.head.rotation.x = peck * 1.7 + (w.walking ? Math.sin(w.step * 26) * 0.1 : 0);
    h.head.position.set(0, 0.34 - peck * 0.09, 0.15 + peck * 0.04);
  }));
  return list;
}

// zebu cow: chews, grazes, flicks ears and swishes tail. lying = resting on the ground
export function cow(parent, x, y, z, ry = 0, { color = "#efe7da", patch = null, lying = false, s = 1, seed = 1 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; g.scale.setScalar(s); parent.add(g);
  const dark = "#2a2020", hoof = "#33261f", horn = "#cbb58c", pink = "#e5a79a";
  const lift = lying ? -0.5 : 0;
  const body = [
    part(capsule(0.4, 0.82, 16), color, [0, 0.98 + lift, 0], [Math.PI / 2, 0, 0], [0.95, 1, 1.02]),
    part(ball(0.4), color, [0, 1.0 + lift, -0.42], [0, 0, 0], [1.02, 1.03, 0.9]),
    part(ball(0.23), color, [0, 1.34 + lift, 0.34], [0.2, 0, 0], [0.85, 0.95, 1.1]),
    part(ball(0.2), color, [0, 0.72 + lift, 0.56], [0.5, 0, 0], [0.4, 1.15, 1]),
  ];
  if (patch) for (let i = 0; i < 4; i++) { const sd = i % 2 ? 1 : -1; body.push(part(ball(0.2), patch, [sd * 0.31, 1.02 + lift + (rnd(i, seed) - 0.5) * 0.25, -0.5 + i * 0.3], [0, 0, 0], [0.3, 1, 1.2])); }
  if (!lying) for (const [lx, lz] of [[-0.24, 0.46], [0.24, 0.46], [-0.24, -0.5], [0.24, -0.5]]) {
    body.push(limb([lx, 0.92, lz], [lx, 0.42, lz + (lz < 0 ? -0.07 : 0.02)], 0.13, 0.075, color), limb([lx, 0.42, lz + (lz < 0 ? -0.07 : 0.02)], [lx, 0.07, lz], 0.07, 0.058, color));
    body.push(part(rod(0.068, 0.082, 0.1), hoof, [lx, 0.05, lz]));
  } else {
    for (const sd of [-1, 1]) body.push(limb([sd * 0.3, 0.24, 0.4], [sd * 0.24, 0.1, 0.86], 0.12, 0.07, color), part(ball(0.2), color, [sd * 0.34, 0.28, -0.5], [0, 0, 0], [0.8, 0.9, 1.4]));
  }
  solid(body, g);
  const neck = new THREE.Group(); neck.position.set(0, 1.08 + lift, 0.66); g.add(neck);
  solid([limb([0, -0.06, -0.08], [0, 0.26, 0.3], 0.21, 0.13, color, 12)], neck);
  const head = new THREE.Group(); head.position.set(0, 0.3, 0.34); neck.add(head);
  solid([
    part(ball(0.15), color, [0, 0, 0.02], [0, 0, 0], [0.95, 1.02, 1.05]),
    limb([0, 0, 0.05], [0, -0.14, 0.27], 0.13, 0.095, color, 10),
    part(ball(0.1), pink, [0, -0.15, 0.28], [0.5, 0, 0], [1.05, 0.85, 0.9]),
    part(ball(0.018, 6, 5), dark, [-0.045, -0.14, 0.37]), part(ball(0.018, 6, 5), dark, [0.045, -0.14, 0.37]),
    part(ball(0.026, 8, 6), dark, [-0.118, 0.04, 0.12]), part(ball(0.026, 8, 6), dark, [0.118, 0.04, 0.12]),
    limb([-0.09, 0.1, -0.01], [-0.19, 0.24, -0.02], 0.038, 0.024, horn), limb([-0.19, 0.24, -0.02], [-0.17, 0.38, -0.01], 0.024, 0.006, horn),
    limb([0.09, 0.1, -0.01], [0.19, 0.24, -0.02], 0.038, 0.024, horn), limb([0.19, 0.24, -0.02], [0.17, 0.38, -0.01], 0.024, 0.006, horn),
  ], head);
  const ears = [-1, 1].map((sd) => { const e = new THREE.Group(); e.position.set(sd * 0.13, 0.05, -0.03); head.add(e); solid([part(ball(0.1), color, [sd * 0.09, -0.02, 0], [0, 0, sd * -0.35], [1.25, 0.42, 0.7]), part(ball(0.07), pink, [sd * 0.09, -0.015, 0.025], [0, 0, sd * -0.35], [1.1, 0.3, 0.55])], e); return e; });
  mergeAdd(head, part(new THREE.TorusGeometry(0.17, 0.02, 6, 18), "#c22a2a", [0, -0.05, -0.1], [0.35, 0, 0]));
  const bell = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.11, 10), new THREE.MeshStandardMaterial({ color: "#e8b23a", metalness: 0.8, roughness: 0.3 })); bell.position.set(0, -0.26, -0.06); head.add(bell);
  const tail = new THREE.Group(); tail.position.set(0, 1.18 + lift, -0.8); g.add(tail);
  solid([limb([0, 0, 0], [0, -0.35, -0.08], 0.036, 0.022, color), limb([0, -0.35, -0.08], [0, -0.66, -0.07], 0.022, 0.016, color), part(ball(0.06), dark, [0, -0.72, -0.07], [0, 0, 0], [0.8, 1.7, 0.8])], tail);
  const ph = rnd(seed, 5) * 10;
  ticker(g, (t) => {
    const graze = lying ? 0 : smooth(0.1, 0.55, Math.sin(t * 0.34 + ph));
    neck.rotation.x = graze * 1.12 + Math.sin(t * 0.9 + ph) * 0.05;
    neck.rotation.y = (1 - graze) * Math.sin(t * 0.23 + ph * 2) * 0.45;
    head.rotation.x = graze * 0.15 + Math.sin(t * 5.5 + ph) * 0.035 * (1 - graze);
    ears.forEach((e, i) => { e.rotation.z = Math.pow(Math.max(0, Math.sin(t * 1.9 + ph + i * 2)), 14) * (i ? 0.7 : -0.7); });
    tail.rotation.z = Math.sin(t * 2.1 + ph) * 0.42 * (0.35 + 0.65 * smooth(-0.2, 0.7, Math.sin(t * 0.55 + ph)));
    tail.rotation.x = lying ? 1.35 : 0.1;
    g.scale.y = s * (1 + Math.sin(t * 1.6 + ph) * 0.006);
  });
  return g;
}
const mergeAdd = (parent, geo) => { const m = new THREE.Mesh(geo, vmat()); m.castShadow = true; parent.add(m); return m; };

// white egrets standing in shallows: neck stabs down, an occasional slow step
export function egrets(parent, { n = 4, cx = 0, cz = 0, rx = 3, rz = 2, y = 0, size = 1, color = "#f7f6f0", seed = 45 } = {}) {
  const bg = mergeGeometries([
    part(ball(0.16), color, [0, 0.55, 0], [-0.25, 0, 0], [0.7, 0.72, 1.45]),
    part(cone(0.07, 0.22, 6), color, [0, 0.5, -0.27], [-1.8, 0, 0], [1.2, 1, 0.4]),
    limb([-0.045, 0.5, 0], [-0.05, 0.26, -0.04], 0.012, 0.01, "#2c2a26"), limb([-0.05, 0.26, -0.04], [-0.05, 0, 0.01], 0.01, 0.01, "#2c2a26"),
    limb([0.045, 0.5, 0], [0.05, 0.26, -0.04], 0.012, 0.01, "#2c2a26"), limb([0.05, 0.26, -0.04], [0.05, 0, 0.01], 0.01, 0.01, "#2c2a26"),
  ]);
  const curve = new THREE.CatmullRomCurve3([new V(0, 0, 0), new V(0, 0.13, 0.08), new V(0, 0.22, 0.02), new V(0, 0.34, 0.07)]);
  const ng = mergeGeometries([
    paint(new THREE.TubeGeometry(curve, 16, 0.028, 7), color),
    part(ball(0.048), color, [0, 0.36, 0.09], [0, 0, 0], [0.85, 0.85, 1.25]),
    part(cone(0.018, 0.17, 6), "#f5a81e", [0, 0.35, 0.21], [Math.PI / 2, 0, 0]),
    part(ball(0.011, 6, 5), "#161010", [-0.036, 0.375, 0.12]), part(ball(0.011, 6, 5), "#161010", [0.036, 0.375, 0.12]),
  ]);
  const list = Array.from({ length: n }, () => {
    const g = new THREE.Group(); parent.add(g);
    const b = new THREE.Mesh(bg, vmat()); b.castShadow = true; g.add(b);
    const neck = new THREE.Mesh(ng, vmat()); neck.position.set(0, 0.6, 0.16); neck.castShadow = true; g.add(neck);
    return { g, neck };
  });
  ticker(parent, (t) => list.forEach((e, i) => {
    const w = wander(i, t, { cx, cz, rx, rz, period: 7 + rnd(i, seed) * 6, move: 0.28, seed });
    e.g.position.set(w.x, y, w.z); e.g.rotation.y = w.yaw; e.g.scale.setScalar(size * (0.9 + rnd(i, 3) * 0.2));
    const stab = !w.walking ? Math.pow(Math.max(0, Math.sin(t * (1.1 + rnd(i, 4) * 0.5) + i * 2)), 8) : 0;
    e.neck.rotation.x = stab * 2.1 + Math.sin(t * 1.4 + i) * 0.08;
  }));
  return list;
}
// ducks paddling on the water, with a faint wake
export function ducks(parent, { n = 5, cx = 0, cz = 0, rx = 4, rz = 3, y = 0, size = 1, seed = 55 } = {}) {
  const cols = [["#7a5a3c", "#2f6a4a"], ["#e9e2d2", "#e9e2d2"], ["#8a6a4a", "#7a5a3c"]];
  const wake = new THREE.MeshBasicMaterial({ color: "#d8eef8", transparent: true, opacity: 0.35, depthWrite: false });
  const wg = new THREE.PlaneGeometry(0.04, 0.7).rotateX(-Math.PI / 2).translate(0, 0, -0.35);
  const list = Array.from({ length: n }, (_, i) => {
    const [c, h] = cols[i % cols.length], g = new THREE.Group(); parent.add(g);
    solid([
      part(ball(0.16), c, [0, 0.07, 0], [0, 0, 0], [0.85, 0.65, 1.35]), part(cone(0.07, 0.15, 6), c, [0, 0.13, -0.22], [-1.1, 0, 0]),
      limb([0, 0.1, 0.13], [0, 0.24, 0.18], 0.055, 0.04, h), part(ball(0.062), h, [0, 0.27, 0.2]),
      part(ball(0.032), "#f29a1e", [0, 0.255, 0.275], [0, 0, 0], [0.9, 0.4, 1.5]),
      part(ball(0.01, 6, 5), "#161010", [-0.045, 0.29, 0.235]), part(ball(0.01, 6, 5), "#161010", [0.045, 0.29, 0.235]),
    ], g);
    const wakes = [-1, 1].map((s) => { const w = new THREE.Mesh(wg, wake); w.position.set(s * 0.1, 0.012, -0.08); w.rotation.y = s * -0.36; g.add(w); return w; });
    return { g, wakes };
  });
  ticker(parent, (t) => list.forEach((d, i) => {
    const w = wander(i, t, { cx, cz, rx, rz, period: 6 + rnd(i, seed) * 4, move: 0.8, seed });
    d.g.position.set(w.x, y + Math.sin(t * 2.1 + i) * 0.012, w.z); d.g.rotation.set(Math.sin(t * 2.7 + i * 3) * 0.05, w.yaw, 0, "YXZ"); d.g.scale.setScalar(size);
    d.wakes.forEach((k) => { k.visible = w.walking && w.f > 0.08 && w.f < 0.7; });
  }));
  return list;
}
// a fish leaping out of the water now and then
export function fish(parent, spots, { y = 0, period = 5, color = "#c8d4de", seed = 65 } = {}) {
  const geo = mergeGeometries([part(ball(0.09), color, [0, 0, 0], [0, 0, 0], [0.42, 0.8, 2]), part(cone(0.07, 0.11, 5), color, [0, 0, -0.21], [Math.PI / 2, 0, 0], [0.3, 1, 1])]);
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.25, metalness: 0.35 });
  const list = spots.map(() => { const m = new THREE.Mesh(geo, mat); parent.add(m); return m; });
  const splash = spots.map(([x, z], i) => ripples(parent, 3, { at: [x, y + 0.02, z], box: [0.5, 0.5], max: 0.55, rate: 0.9, opacity: 0.5, seed: seed + i }));
  ticker(parent, (t) => list.forEach((m, i) => {
    const per = period * (0.8 + rnd(i, seed) * 0.6), u = (t + rnd(i, seed + 1) * per) % per, d = 0.8;
    m.visible = u < d; splash[i].visible = u > 0.5 && u < 2.2;
    const f = u / d;
    m.position.set(spots[i][0] + (f - 0.5) * 0.9, y + Math.sin(f * Math.PI) * 0.55 - 0.08, spots[i][1]);
    m.rotation.set(-Math.cos(f * Math.PI) * 0.9, Math.PI / 2, 0, "YXZ");
  }));
  return list;
}

// ------------------------------------------------------------------ plants
function clumpGeo({ blades = 9, h = 0.6, w = 0.035, spread = 0.12, base, tip, head = null, seed = 3 }) {
  const pos = [], colr = [], nor = [], c0 = new THREE.Color(base), c1 = new THREE.Color(tip), c = new THREE.Color();
  const push = (p, k) => { pos.push(...p); c.copy(c0).lerp(c1, k); colr.push(c.r, c.g, c.b); nor.push(0, 1, 0); };
  for (let i = 0; i < blades; i++) {
    const a = rnd(i, seed) * 6.283, r = rnd(i, seed + 1) * spread, bx = Math.cos(a) * r, bz = Math.sin(a) * r;
    const bh = h * (0.6 + rnd(i, seed + 2) * 0.55), lean = (0.12 + rnd(i, seed + 3) * 0.42) * bh, la = a + (rnd(i, seed + 4) - 0.5);
    const sx = -Math.sin(la) * w, sz = Math.cos(la) * w;
    const at = (k) => [bx + Math.cos(la) * lean * k * k, bh * (k - 0.18 * k * k) / 0.82, bz + Math.sin(la) * lean * k * k];
    const m = at(0.55), tp = at(1), b = [bx, 0, bz];
    const quad = [[b[0] - sx, 0, b[2] - sz, 0], [b[0] + sx, 0, b[2] + sz, 0], [m[0] - sx * 0.75, m[1], m[2] - sz * 0.75, 0.55], [m[0] + sx * 0.75, m[1], m[2] + sz * 0.75, 0.55]];
    for (const j of [0, 1, 2, 2, 1, 3]) push(quad[j].slice(0, 3), quad[j][3]);
    push(quad[2].slice(0, 3), 0.55); push(quad[3].slice(0, 3), 0.55); push(tp, 1);
  }
  let g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(colr, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array((pos.length / 3) * 2), 2));
  if (head) {
    const extra = [];
    for (let i = 0; i < head.n; i++) {
      const a = rnd(i, seed + 20) * 6.283, r = rnd(i, seed + 21) * spread, x = Math.cos(a) * r, z = Math.sin(a) * r, top = h * (0.9 + rnd(i, seed + 22) * 0.3);
      extra.push(limb([x, 0, z], [x, top, z], 0.009, 0.006, tip, 4), part(capsule(0.025, 0.14, 6), head.color, [x, top - 0.02, z]));
    }
    g = mergeGeometries([g, ...extra]);
  }
  return g;
}
const keepNormal = (mat) => { mat.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <normal_fragment_begin>", "#include <normal_fragment_begin>\n normal = normalize(vNormal);"); }; mat.customProgramCacheKey = () => "keepN"; return mat; };
// instanced grass / paddy / reed clumps that ripple in the wind. list: [x, y, z, scale]
export function blades(parent, list, { blades: nb = 9, h = 0.6, w = 0.03, spread = 0.13, base = "#2e6a16", tip = "#a6d93a", head = null, amp = 0.16, seed = 3, cast = false, tints = null } = {}) {
  if (!list.length) return null;
  const geo = clumpGeo({ blades: nb, h, w, spread, base, tip, head, seed });
  const o = { y0: 0, h, amp, flutter: 0.02, power: 1.7 };
  const mat = sway(keepNormal(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })), o);
  const im = new THREE.InstancedMesh(geo, mat, list.length);
  const c = new THREE.Color();
  list.forEach(([x, y, z, s = 1], i) => { setPose(im, i, x, y, z, rnd(i, 4) * 6.28, 0, 0, s, s * (0.85 + rnd(i, 5) * 0.3), s); if (tints) im.setColorAt(i, c.set(tints[Math.floor(rnd(i, 6) * tints.length)])); });
  im.receiveShadow = true; im.castShadow = cast; if (cast) im.customDepthMaterial = sway(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), o);
  im.computeBoundingSphere(); parent.add(im);
  return im;
}
// banana plants: broad paddle leaves on short stalks that nod
export function bananas(parent, list, seed = 13) {
  const parts = [limb([0, 0, 0], [0, 1.35, 0], 0.13, 0.08, "#8aa83e")];
  for (let i = 0; i < 8; i++) {
    const a = i * 2.4 + rnd(i, seed) * 0.4, len = 1.25 + rnd(i, seed + 1) * 0.55, y0 = 1.05 + (i / 8) * 0.55, rise = 0.55 + (i / 8) * 0.9;
    const g = new THREE.PlaneGeometry(0.72, len, 4, 10); const p = g.attributes.position;
    for (let k = 0; k < p.count; k++) {
      const u = p.getY(k) / len + 0.5, x = p.getX(k), wk = Math.pow(Math.sin(Math.min(1, u * 0.86 + 0.07) * Math.PI), 0.55);
      p.setXYZ(k, x * wk, y0 + rise * Math.sin(u * 2.1) - u * u * 0.35 + Math.abs(x * wk) * 0.28, 0.1 + u * len * (0.72 - (i / 8) * 0.35));
    }
    g.rotateY(a); g.computeVertexNormals();
    parts.push(paint(g, i % 3 ? "#46a12c" : "#79c238"));
    const mid = [0.1, 0.4, 0.7, 0.95].map((u) => [0, y0 + rise * Math.sin(u * 2.1) - u * u * 0.35 + 0.012, 0.1 + u * len * (0.72 - (i / 8) * 0.35)]);
    for (let k = 0; k < mid.length - 1; k++) { const g2 = limb(mid[k], mid[k + 1], 0.016, 0.01, "#b9d95a", 5); g2.rotateY(a); parts.push(g2); }
  }
  const geo = mergeGeometries(parts);
  const o = { y0: 0.8, h: 1.8, amp: 0.045, flutter: 0.016, power: 1.4 };
  const mat = sway(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, emissive: "#0c2a04" }), o);
  const im = new THREE.InstancedMesh(geo, mat, list.length);
  list.forEach(([x, y, z, s = 1], i) => setPose(im, i, x, y, z, rnd(i, 7) * 6.28, 0, 0, s));
  im.castShadow = im.receiveShadow = true; im.customDepthMaterial = sway(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), o);
  im.computeBoundingSphere(); parent.add(im);
  return im;
}
// lily pads and lotus flowers riding the water
export function lilies(parent, list, { y = 0, seed = 17 } = {}) {
  const pad = [part(new THREE.CircleGeometry(0.22, 14, 0.25, 5.9), "#2f8a3a", [0, 0.012, 0], [-Math.PI / 2, 0, 0])];
  const flower = [...pad];
  for (let i = 0; i < 8; i++) { const a = (i / 8) * 6.283; flower.push(part(cone(0.045, 0.16, 5), i % 2 ? "#ff6fa8" : "#ff9cc4", [Math.cos(a) * 0.07, 0.07, Math.sin(a) * 0.07], [Math.sin(a) * 0.8, 0, -Math.cos(a) * 0.8])); }
  flower.push(part(ball(0.04, 8, 6), "#ffd21e", [0, 0.08, 0]));
  const a = mergeGeometries(pad), b = mergeGeometries(flower);
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7, side: THREE.DoubleSide });
  const lists = [list.filter((_, i) => i % 4), list.filter((_, i) => !(i % 4))];
  const ims = [a, b].map((g, j) => { const im = new THREE.InstancedMesh(g, mat, Math.max(1, lists[j].length)); im.frustumCulled = false; im.receiveShadow = true; parent.add(im); return im; });
  ticker(parent, (t) => ims.forEach((im, j) => {
    lists[j].forEach(([x, z, s = 1], i) => setPose(im, i, x + Math.sin(t * 0.4 + i) * 0.05, y + Math.sin(t * 1.3 + x * 2 + z) * 0.012, z + Math.cos(t * 0.33 + i * 2) * 0.05, rnd(i, seed) * 6.28 + Math.sin(t * 0.2 + i) * 0.2, Math.sin(t * 1.1 + i) * 0.03, 0, s));
    im.instanceMatrix.needsUpdate = true;
  }));
}
// small things carried by a river: leaf diyas, flowers, driftwood. flows along x, wraps
export function floaters(parent, n, { at = [0, 0, 0], box = [60, 14], speed = 0.5, y = 0, kind = "diya", seed = 19 } = {}) {
  const geo = kind === "diya"
    ? mergeGeometries([part(new THREE.CylinderGeometry(0.17, 0.09, 0.07, 9), "#6a8a2a", [0, 0.02, 0]), part(ball(0.07, 8, 6), "#ff8a14", [0.06, 0.07, 0.02], [0, 0, 0], [1, 0.5, 1]), part(ball(0.07, 8, 6), "#ffd21e", [-0.06, 0.07, -0.03], [0, 0, 0], [1, 0.5, 1]), part(cone(0.025, 0.11, 6), "#fff0a0", [0, 0.13, 0])])
    : kind === "flower" ? mergeGeometries([part(ball(0.08, 8, 6), "#ff8a14", [0, 0.02, 0], [0, 0, 0], [1, 0.4, 1])])
    : mergeGeometries([part(rod(0.07, 0.09, 1.2, 7), "#6a4626", [0, 0.01, 0], [0, 0, Math.PI / 2]), limb([0.2, 0, 0], [0.45, 0.22, 0.15], 0.04, 0.02, "#6a4626")]);
  const mat = kind === "diya" ? new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6, emissive: "#ff7a10", emissiveIntensity: 0.25 }) : vmat();
  const im = new THREE.InstancedMesh(geo, mat, n); im.frustumCulled = false; parent.add(im);
  im.userData.tick = (t) => {
    for (let i = 0; i < n; i++) {
      const x = (((rnd(i, seed) * box[0] + t * speed * (0.8 + rnd(i, seed + 1) * 0.4)) % box[0]) + box[0]) % box[0] - box[0] / 2;
      setPose(im, i, at[0] + x, y + Math.sin(t * 1.5 + i * 2) * 0.018, at[2] + (rnd(i, seed + 2) - 0.5) * box[1] + Math.sin(t * 0.3 + i) * 0.2, rnd(i, seed + 3) * 6 + t * 0.1 * (i % 2 ? 1 : -1), Math.sin(t * 1.1 + i) * 0.04, 0, 0.8 + rnd(i, seed + 4) * 0.4);
    }
    im.instanceMatrix.needsUpdate = true;
  };
  im.userData.tick(0);
  return im;
}

// ------------------------------------------------------------------ cloth: pennant strings and washing
// small triangular pennants strung from a to b with a sag, fluttering
export function pennants(parent, a, b, { n = 18, sag = 0.8, size = 0.42, colors = ["#f5731f", "#d9342b", "#f4c430", "#2e8b57", "#2a6fd0"], seed = 23 } = {}) {
  const A = new V(...a), B = new V(...b), pos = [], colr = [], w = [], c = new THREE.Color(), pts = [];
  const along = B.clone().sub(A); along.y = 0; along.normalize();
  const at = (u) => new V().lerpVectors(A, B, u).add(new V(0, -Math.sin(u * Math.PI) * sag, 0));
  for (let i = 0; i <= 24; i++) pts.push(at(i / 24));
  for (let i = 0; i < n; i++) {
    const p = at((i + 0.5) / n), h = size * 0.45;
    const v = [p.clone().addScaledVector(along, -h), p.clone().addScaledVector(along, h), p.clone().add(new V(0, -size, 0))];
    c.set(colors[i % colors.length]);
    v.forEach((q, k) => { pos.push(q.x, q.y, q.z); colr.push(c.r, c.g, c.b); w.push(k === 2 ? 1 : 0, i * 1.7 + seed); });
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(colr, 3)); g.setAttribute("aW", new THREE.Float32BufferAttribute(w, 2));
  g.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.8 });
  const side = new V(-along.z, 0, along.x);
  m.onBeforeCompile = (s) => {
    s.uniforms.uT = TIME; s.uniforms.uWind = WIND; s.uniforms.uSide = { value: side };
    s.vertexShader = "attribute vec2 aW; uniform float uT, uWind; uniform vec3 uSide;\n" + s.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\n transformed += uSide * (sin(uT * 5.2 + aW.y) * 0.6 + sin(uT * 8.7 + aW.y * 2.3) * 0.25) * aW.x * " + (size * 0.55).toFixed(3) + " * uWind; transformed.y += abs(sin(uT * 3.1 + aW.y)) * aW.x * " + (size * 0.2).toFixed(3) + " * uWind;");
  };
  m.customProgramCacheKey = () => "pennant" + size.toFixed(2) + seed + a.join() + b.join();
  const mesh_ = new THREE.Mesh(g, m); mesh_.castShadow = true; parent.add(mesh_);
  const cord = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.012, 5), new THREE.MeshStandardMaterial({ color: "#5a3a22" })); parent.add(cord);
  return mesh_;
}
// a hanging cloth fixed along its top edge, billowing at the bottom
export function cloth(parent, x, y, z, ry, w, h, color, { seed = 1, amp = 0.12 } = {}) {
  const g = new THREE.PlaneGeometry(w, h, 14, 8).translate(0, -h / 2, 0);
  const m = new THREE.MeshStandardMaterial({ color, side: THREE.DoubleSide, roughness: 0.85 });
  m.onBeforeCompile = (s) => {
    s.uniforms.uT = TIME; s.uniforms.uWind = WIND;
    s.vertexShader = "uniform float uT, uWind;\n" + s.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
      float ck = clamp(-position.y / ${h.toFixed(3)}, 0.0, 1.0);
      transformed.z += (sin(uT * 2.4 + position.x * 4.0 + ${(seed * 1.3).toFixed(2)}) * 0.7 + sin(uT * 4.1 + position.y * 5.0 + position.x * 2.0) * 0.3 + 0.4) * ck * ${amp.toFixed(3)} * uWind;`);
  };
  m.customProgramCacheKey = () => "cloth" + h + amp + seed;
  const mesh_ = new THREE.Mesh(g, m); mesh_.position.set(x, y, z); mesh_.rotation.y = ry; mesh_.castShadow = mesh_.receiveShadow = true; parent.add(mesh_);
  return mesh_;
}
// rows of small clay oil lamps: instanced bowls plus flickering flame sprites (no lights). list: [x, y, z, scale]
export function diyas(parent, list, { seed = 131 } = {}) {
  const at = list.map(([x, y, z, s = 1]) => [x, y, z, s]);
  const bowl = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.09, 0.05, 0.055, 10), new THREE.MeshStandardMaterial({ color: "#b5552f", roughness: 0.7 }), list.length);
  at.forEach(([x, y, z, s], i) => setPose(bowl, i, x, y + 0.028 * s, z, 0, 0, 0, s)); bowl.computeBoundingSphere(); parent.add(bowl);
  const flame = sprites(parent, list.length, {
    seed, at, blending: THREE.AdditiveBlending, fog: false, uniforms: { uK: num(1) },
    body: `float fl = 1.0 + 0.16 * sin(uT * 12.0 + seed.x * 40.0) + 0.1 * sin(uT * 27.0 + seed.y * 30.0) + 0.06 * sin(uT * 5.0 + seed.z * 20.0);
      vec3 P = aAt.xyz + vec3(0.0, (0.055 + 0.07 * fl) * aAt.w, 0.0);
      mvPosition = viewMatrix * vec4((modelMatrix * vec4(P, 1.0)).xyz, 1.0);
      mvPosition.x += position.x * 0.4 * aAt.w + sin(uT * 7.0 + seed.w * 30.0) * 0.008 * uv.y * aAt.w;
      mvPosition.y += position.y * 0.4 * aAt.w;
      mvPosition.z += 0.06;
      vA = uK; vC = vec3(fl);`,
    frag: `vec2 p = (vUv - 0.5) * vec2(2.0, 2.0);
      float w = 0.2 * (1.0 - smoothstep(-0.2, 0.55 * vC.x, p.y)) + 0.01;
      float core = smoothstep(w, w * 0.25, abs(p.x)) * smoothstep(-0.42, -0.18, p.y) * (1.0 - smoothstep(0.1, 0.6 * vC.x, p.y));
      float halo = pow(max(0.0, 1.0 - length(p - vec2(0.0, -0.05))), 2.4);
      gl_FragColor = vec4(vec3(3.2, 1.9, 0.5) * core + vec3(1.0, 0.45, 0.08) * halo * 0.75, vA);`,
  });
  return { bowl, flame, set: (k) => { flame.material.uniforms.uK.value = k; } };
}
export { lamp };
