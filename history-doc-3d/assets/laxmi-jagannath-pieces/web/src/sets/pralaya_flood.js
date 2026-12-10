// pralaya_flood: ONE water world in two states.
//   state(0)  STORM: black flood water to every horizon under a bruised, lightning-lit sky, rain, a boat-shaped patch of land with
//             one banyan standing straight as a post, and a dark boulder seat for the Lord beside it (Skanda 3.12-16, the great dissolution).
//   state(1)  MILK OCEAN: flat shining milk-white water, silver sky, slow ripples, a low white rock with a wide ledge in the shallows,
//             and a pale stone stair that rises straight out of the water (the copper-plate verse: kshira-sagara, not the Puri surf).
// Controls (call from a shot's run(); reset() puts everything back to the storm each frame):
//   set.state(k, { warm, veil })   0 storm .. 1 milk; warm 0..1 turns the milk light to early gold; veil 0..1 = how milk-white the sea is (more = whiter, less colour)
//   set.flash(f, az)         lightning flash 0..1; az = azimuth of the main bolt (0 = straight ahead of a camera looking toward -z)
//   set.surge(zFront, amp, x, width)  a low milky wave running up the ledge (milk state)
//   set.wave(ph, { x, z, width, amp, foam }) a great wave rearing and breaking (storm state), ph 0..1; amp and foam scale its height and its white
//   set.lotusLight(x, y, z, k)  warm light of Lakshmi's lotus (storm state)
// anchors: land (boat shape), banyan, stormLord, rock, ledge, stair (see the bottom of the file).
import * as THREE from "three";
import { Water } from "three/addons/objects/Water.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { T, SUN, TIME, terrain, mesh, box, cyl, flat, pbr, glow, fbm, mixPreset, rnd, clamp, lerp, smooth } from "../world/kit.js";
import { part, limb, rain, ripples, mist, ticker, control } from "../world/alive.js";

const TAU = Math.PI * 2;

// ------------------------------------------------------------------ the Lord's measure (look nilamadhava), so seats can be built to fit his card
export const LORD_LOOK = { legL: 250, torsoL: 205, hh: 318, height: 1.9, sw: 190 };
export const lordUnit = (s) => (LORD_LOOK.height / (LORD_LOOK.legL + LORD_LOOK.torsoL + 26 + LORD_LOOK.hh * 0.95)) * s;   // metres per card unit
export const lordHip = (s) => LORD_LOOK.legL * 0.62 * lordUnit(s);                                                    // seated: hip above the feet

// ------------------------------------------------------------------ the boat-shaped land
const LX = 16.5, WZ = 6.8;
const hw = (x) => WZ * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(x) / LX, 2.05)), 0.72);
const rim = (x) => 0.52 + 1.5 * Math.pow(Math.abs(x) / LX, 2.6);                       // bow and stern rise like a hull
const landH = (x, z) => {
  if (Math.abs(x) > LX) return -2.4;
  const w = hw(x), d = w - Math.abs(z);
  const top = rim(x) - 0.18 * Math.pow(Math.abs(z) / Math.max(w, 0.6), 2);
  return lerp(-1.7, top, smooth(-0.35, 1.9, d));
};
// z of the waterline (height 0) for every x: where the foam rings the land
function waterline(x) {
  const w = hw(x); if (w < 0.05) return 0;
  let a = -0.35, b = 1.9;
  for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (landH(x, w - m) > 0) b = m; else a = m; }
  return Math.max(0.02, w - (a + b) / 2);
}

// ------------------------------------------------------------------ shared swell (water and foam use the same height)
const SW = { uWave: { value: new THREE.Vector4(99, 0, 3, 0) }, uWaveX: { value: 0 }, uWaveW: { value: 4 }, uAmp: { value: 0.5 }, uSwT: { value: 0 }, uSurge: { value: new THREE.Vector4(99, 0, 3, 0) }, uSurgeX: { value: 0 }, uFoam: { value: 1 }, uFoamLit: { value: 0.3 }, uMilk: { value: 0 }, uSatB: { value: 1 }, uMilkC: { value: new THREE.Color("#d4f2e8") } };
const SWELL = `
  uniform float uAmp, uSwT; uniform vec4 uSurge, uWave; uniform float uSurgeX, uWaveX, uWaveW;
  float swellH(vec2 p, out vec2 g) {
    vec2 d1 = vec2(0.92, 0.38), d2 = vec2(-0.55, 0.84), d3 = vec2(0.30, -0.95), d4 = vec2(0.95, -0.30);
    float k1 = 6.2832 / 19.0, k2 = 6.2832 / 11.0, k3 = 6.2832 / 6.3, k4 = 6.2832 / 3.1;
    float a1 = k1 * dot(d1, p) - uSwT * 1.25, a2 = k2 * dot(d2, p) - uSwT * 1.6, a3 = k3 * dot(d3, p) - uSwT * 2.1, a4 = k4 * dot(d4, p) - uSwT * 2.9;
    float far = 1.0 - smoothstep(110.0, 420.0, length(p));
    float h = (1.0 * sin(a1) + 0.6 * sin(a2) + 0.34 * sin(a3) + 0.16 * sin(a4)) * uAmp * far;
    g = (1.0 * k1 * cos(a1) * d1 + 0.6 * k2 * cos(a2) * d2 + 0.34 * k3 * cos(a3) * d3 + 0.16 * k4 * cos(a4) * d4) * uAmp * far;
    // a low wave running up the ledge toward -z: front at z = uSurge.x, amplitude uSurge.y, width uSurge.z; the tail behind it stays raised
    float sz = (p.y - uSurge.x) / uSurge.z, sx = (p.x - uSurgeX) / 5.5;
    h += uSurge.y * smoothstep(-1.0, 0.0, sz) * exp(-max(sz, 0.0) * 0.16) * exp(-sx * sx);
    // one great wave running toward -z: steep face in front, long back
    float wz = (p.y - uWave.x) / uWave.z, wl = (p.x - uWaveX) / uWaveW;
    h += uWave.y * (wz < 0.0 ? exp(-wz * wz * 2.6) : exp(-wz * wz * 0.32)) * exp(-wl * wl * wl * wl);
    return h;
  }`;

// a circular grid: dense in the middle where the swell is seen, wide enough that the water has no visible edge
function radialPlane(R = 620, J = 240, A = 240) {
  const pos = [], idx = [];
  pos.push(0, 0, 0);
  for (let j = 1; j <= J; j++) { const r = R * Math.pow(j / J, 2.2); for (let a = 0; a < A; a++) pos.push(Math.cos((a / A) * TAU) * r, Math.sin((a / A) * TAU) * r, 0); }
  for (let a = 0; a < A; a++) idx.push(0, 1 + a, 1 + ((a + 1) % A));
  for (let j = 1; j < J; j++) for (let a = 0; a < A; a++) {
    const p = 1 + (j - 1) * A + a, q = 1 + (j - 1) * A + ((a + 1) % A), r = p + A, s = q + A;
    idx.push(p, r, q, q, r, s);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  const n = new Float32Array(pos.length); for (let i = 2; i < n.length; i += 3) n[i] = 1;
  g.setAttribute("normal", new THREE.BufferAttribute(n, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array((pos.length / 3) * 2), 2));
  g.setIndex(idx);
  return g;
}

function floodWater() {
  const n = T.water_n.clone(); n.wrapS = n.wrapT = THREE.RepeatWrapping; n.needsUpdate = true;
  const wm = new Water(radialPlane(), { textureWidth: 960, textureHeight: 540, waterNormals: n, sunDirection: SUN.dir.value, sunColor: 0xffffff, waterColor: 0x03060b, distortionScale: 3, fog: true, size: 1.5 });
  wm.rotation.x = -Math.PI / 2;
  const U = wm.material.uniforms;
  U.sunDirection = SUN.dir; U.sunColor = SUN.color;
  Object.assign(U, { uWave: SW.uWave, uWaveX: SW.uWaveX, uWaveW: SW.uWaveW, uAmp: SW.uAmp, uSwT: SW.uSwT, uSurge: SW.uSurge, uSurgeX: SW.uSurgeX, uFoam: SW.uFoam, uFoamLit: SW.uFoamLit, uMilk: SW.uMilk, uSatB: SW.uSatB, uMilkC: SW.uMilkC });
  let vs = wm.material.vertexShader, fs = wm.material.fragmentShader;
  vs = vs.replace("void main() {", `${SWELL}\n varying vec2 vSwG; varying float vSwH, vSgF, vWvF;\n void main() {\n vec4 w0 = modelMatrix * vec4( position, 1.0 ); vec2 sg; float sh = swellH(vec2(w0.x, w0.z), sg); vSwG = sg; vSwH = sh; { float zz = (w0.z - uSurge.x) / uSurge.z, xx = (w0.x - uSurgeX) / 5.5; vSgF = exp(-zz * zz * 1.6) * exp(-xx * xx) * clamp(uSurge.y * 2.2, 0.0, 1.0); float wz = (w0.z - uWave.x) / uWave.z, wl = (w0.x - uWaveX) / uWaveW; vWvF = exp(-wl * wl * wl * wl) * exp(-(wz + 0.45) * (wz + 0.45) * 1.1) * smoothstep(0.1, 0.8, uWave.y / 2.4) * uWave.w; } vec3 pp = position + vec3(0.0, 0.0, sh);`)
    .replace("mirrorCoord = modelMatrix * vec4( position, 1.0 );", "mirrorCoord = modelMatrix * vec4( pp, 1.0 );")
    .replace("vec4 mvPosition =  modelViewMatrix * vec4( position, 1.0 );", "vec4 mvPosition =  modelViewMatrix * vec4( pp, 1.0 );");
  fs = fs.replace("void main() {", "uniform float uFoam, uFoamLit, uAmp, uMilk, uSatB; uniform vec3 uMilkC; varying vec2 vSwG; varying float vSwH, vSgF, vWvF;\n void main() {")
    .replace("vec3 surfaceNormal = normalize( noise.xzy * vec3( 1.5, 1.0, 1.5 ) );", "vec3 surfaceNormal = normalize( noise.xzy * vec3( 1.5, 1.0, 1.5 ) ); surfaceNormal = normalize(surfaceNormal + vec3(-vSwG.x, 0.0, -vSwG.y) * 1.6);")
    .replace("vec3 outgoingLight = albedo;", `albedo = mix(albedo, uMilkC * (0.55 + 0.45 * dot(albedo, vec3(0.3333))), uMilk); albedo = max(mix(vec3(dot(albedo, vec3(0.299, 0.587, 0.114))), albedo, uSatB), 0.0);
          float crest = smoothstep(uAmp * 1.65, uAmp * 2.25, vSwH + uAmp * 0.5 * (noise.x + 0.55));
          vec3 outgoingLight = albedo + vec3(0.62, 0.66, 0.80) * vWvF * (0.35 + 0.65 * smoothstep(-0.7, 0.2, noise.x)) * (0.45 + 0.55 * uFoamLit) + vec3(1.25) * vSgF * (0.45 + 0.55 * smoothstep(-0.6, 0.2, noise.y)) + vec3(0.50, 0.55, 0.70) * crest * uFoam * uFoamLit * (0.35 + 0.65 * smoothstep(0.0, 0.7, noise.y + 0.45));`);
  wm.material.vertexShader = vs; wm.material.fragmentShader = fs;
  return wm;
}

// foam lapping the waterline of the boat-shaped land: a ribbon that rides the same swell
function foamRing() {
  const pts = [];
  for (let i = 0; i <= 120; i++) { const x = -LX + (2 * LX * i) / 120; pts.push([x, waterline(x)]); }
  const top = pts.map(([x, z]) => [x, z]), bot = pts.map(([x, z]) => [x, -z]);
  const loop = [...top, ...bot.reverse()];
  const pos = [], uv = [], idx = [];
  loop.forEach(([x, z], i) => {
    const px = loop[(i + 1) % loop.length], pv = loop[(i + loop.length - 1) % loop.length];
    let tx = px[0] - pv[0], tz = px[1] - pv[1]; const L = Math.hypot(tx, tz) || 1; tx /= L; tz /= L;
    const nx = tz, nz = -tx; // outward normal sign checked below
    const out = Math.sign(nx * x + nz * z) || 1;
    pos.push(x - out * nx * 0.55, 0, z - out * nz * 0.55, x + out * nx * 1.15, 0, z + out * nz * 1.15);
    uv.push(i / 8, 0, i / 8, 1);
    if (i < loop.length - 1) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: true, side: THREE.DoubleSide,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uT: TIME, uK: { value: 1 }, uAmp: SW.uAmp, uSwT: SW.uSwT, uSurge: SW.uSurge, uSurgeX: SW.uSurgeX }]),
    vertexShader: `${SWELL}\n varying vec2 vUv; varying vec3 vW;\n #include <fog_pars_vertex>\n void main(){ vUv = uv; vec4 w = modelMatrix * vec4(position, 1.0); vec2 g; float h = swellH(vec2(w.x, w.z), g); w.y += h + 0.10; vW = w.xyz; vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;\n #include <fog_vertex>\n }`,
    fragmentShader: `uniform float uT, uK; varying vec2 vUv; varying vec3 vW;\n #include <fog_pars_fragment>\n float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
      void main(){
        float across = abs(vUv.y - 0.5) * 2.0;
        float lap = 0.5 + 0.5 * sin(uT * 1.7 + vUv.x * 5.0);
        float f = n2(vec2(vUv.x * 5.0 + uT * 0.4, vUv.y * 6.0 - uT * 0.9)) * 0.65 + n2(vec2(vUv.x * 19.0, vUv.y * 13.0 + uT * 1.4)) * 0.35;
        float a = smoothstep(0.38, 0.78, f + (0.5 - vUv.y) * 0.5 * (0.6 + 0.4 * lap)) * (1.0 - smoothstep(0.55, 1.0, vUv.y)) * smoothstep(0.0, 0.18, vUv.y);
        gl_FragColor = vec4(vec3(0.62, 0.66, 0.78), a * 0.82 * uK);
        #include <fog_fragment>
      }`,
  });
  const m = new THREE.Mesh(geo, mat); m.renderOrder = 3; m.frustumCulled = false;
  return m;
}

// ------------------------------------------------------------------ sky: one dome for both states (bruised storm ceiling / silver milk sky)
function skyDome() {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false,
    uniforms: { uT: TIME, uK: { value: 0 }, uWarm: { value: 0 }, uFlash: { value: 0 }, uBolt: { value: new THREE.Vector3(0, 0.3, -1) }, uFog: { value: new THREE.Color("#25183a") }, uSunD: { value: new THREE.Vector3(0.25, 0.5, -0.8) } },
    vertexShader: "varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `uniform float uT, uK, uWarm, uFlash; uniform vec3 uBolt, uFog, uSunD; varying vec3 vD;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
      float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a*n(p); p = p*2.03 + 7.1; a *= 0.5; } return s; }
      void main(){
        vec3 d = normalize(vD); float y = d.y; float az = atan(d.z, d.x);
        vec3 col = vec3(0.0);
        if (uK < 0.999) {
          vec2 p = d.xz / (max(y, 0.0) + 0.30) * 1.15, w = vec2(uT * 0.03, uT * 0.011);
          float f1 = fbm(p * 0.9 + w), f2 = fbm(p * 2.3 + vec2(f1 * 1.7) - w * 1.7), f3 = fbm(p * 5.0 + f2 * 1.3 + w * 3.0);
          float cl = clamp(f1 * 0.55 + f2 * 0.38 + f3 * 0.22, 0.0, 1.0);
          vec3 deep = vec3(0.002, 0.002, 0.010), bruise = vec3(0.050, 0.016, 0.085), lilac = vec3(0.13, 0.055, 0.17), sick = vec3(0.09, 0.10, 0.025);
          col = mix(deep, bruise, smoothstep(0.34, 0.78, cl));
          col = mix(col, lilac, smoothstep(0.55, 0.92, f2 * f1 * 2.0) * 0.5);
          float gap = smoothstep(0.35, 0.75, fbm(vec2(az * 1.7, 2.0) + uT * 0.01));
          float low = pow(1.0 - clamp(y, 0.0, 1.0), 4.0);
          col += sick * low * (0.25 + 0.9 * gap) + lilac * 0.35 * low;
          vec3 bd = normalize(uBolt); float s = max(dot(d, bd), 0.0);
          float lit = uFlash * (0.03 + 1.1 * pow(s, 4.0) + 0.9 * pow(s, 18.0)) * (0.08 + pow(cl, 1.5));
          col += vec3(0.42, 0.48, 0.9) * lit;
          col = mix(col, uFog * (1.0 + uFlash * 1.4), smoothstep(0.13, -0.01, y));
        }
        if (uK > 0.001) {
          // pearl dawn: peach on the horizon, rose-gold above it, pale turquoise, a soft blue ceiling, coloured cloud and a low golden sun
          vec3 sd = normalize(uSunD); float ss = max(dot(d, sd), 0.0), yy = clamp(y, 0.0, 1.0);
          vec3 cPeach = mix(vec3(1.0, 0.52, 0.30), vec3(1.0, 0.40, 0.16), uWarm), cRose = mix(vec3(0.95, 0.38, 0.38), vec3(1.0, 0.36, 0.24), uWarm);
          vec3 cTurq = vec3(0.40, 0.78, 0.82), cBlue = vec3(0.16, 0.34, 0.70);
          vec3 c2 = mix(cPeach, cRose, smoothstep(0.0, 0.08, yy));
          c2 = mix(c2, cTurq, smoothstep(0.06, 0.28, yy));
          c2 = mix(c2, cBlue, smoothstep(0.24, 0.9, yy));
          vec3 sunC = mix(vec3(1.0, 0.80, 0.42), vec3(1.0, 0.62, 0.26), uWarm);
          c2 = mix(c2, sunC, pow(ss, 3.0) * 0.5 * (1.0 - smoothstep(0.0, 0.55, yy)));
          vec2 q = d.xz / (max(y, 0.0) + 0.22) * 1.3 + vec2(uT * 0.005, 0.0);
          float b = smoothstep(0.40, 0.80, fbm(q * vec2(1.0, 2.4) + fbm(q * 2.7) * 0.7));
          vec3 cloudC = mix(vec3(1.0, 0.58, 0.46), vec3(0.98, 0.80, 0.80), smoothstep(0.04, 0.45, yy));
          cloudC = mix(cloudC, vec3(1.0, 0.82, 0.50), pow(ss, 4.0) * 0.8);
          c2 = mix(c2, cloudC, b * 0.7 * smoothstep(0.0, 0.1, y));
          c2 += sunC * (pow(ss, 60.0) * 0.4 + pow(ss, 6.0) * 0.06) + vec3(1.0, 0.85, 0.5) * pow(ss, 3500.0) * 1.4;
          c2 = mix(c2, uFog, smoothstep(0.07, -0.01, y));
          col = mix(col, c2, uK);
        }
        gl_FragColor = vec4(col, 1.0);
        #include <colorspace_fragment>
      }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 20), mat);
  m.frustumCulled = false; m.renderOrder = -0.5;
  return m;
}

// jagged bolt standing in the far sky, facing the origin. userData.show(k)
function boltGroup(seed) {
  const g = new THREE.Group();
  const segs = [];
  const walk = (x0, y0, x1, y1, w, depth, s) => {
    const n = 11; let px = x0, py = y0;
    for (let i = 1; i <= n; i++) {
      const u = i / n, nx = lerp(x0, x1, u) + (rnd(i * 7 + s, seed) - 0.5) * 24 * (1 - u * 0.4), ny = lerp(y0, y1, u);
      segs.push([px, py, nx, ny, w]);
      if (depth > 0 && rnd(i * 13 + s, seed + 5) > 0.72) walk(nx, ny, nx + (rnd(i, seed + 9) - 0.5) * 110, ny - 60 - rnd(i, seed + 2) * 50, w * 0.55, depth - 1, s + i * 31);
      px = nx; py = ny;
    }
  };
  walk(0, 330, (rnd(1, seed) - 0.5) * 50, 6, 1.9, 2, 1);
  const pos = [], idx = [];
  segs.forEach(([x0, y0, x1, y1, w], i) => { const b = i * 4; pos.push(x0 - w, y0, 0, x0 + w, y0, 0, x1 - w, y1, 0, x1 + w, y1, 0); idx.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); });
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx);
  const mat = new THREE.MeshBasicMaterial({ color: "#dfe6ff", transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide, toneMapped: false });
  const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; m.renderOrder = 1; g.add(m);
  g.userData.show = (k) => { mat.opacity = clamp(k * 1.25); g.visible = k > 0.02; };
  g.visible = false;
  return g;
}

// ------------------------------------------------------------------ rocks: lumpy, flat-topped on request
function lump(parent, mat, x, y, z, sx, sy, sz, seed = 1, { flatTop = 9, segs = 4, rough = 0.34, ry = null } = {}) {
  const geo = new THREE.IcosahedronGeometry(1, segs), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const vx = p.getX(i), vy = p.getY(i), vz = p.getZ(i);
    const r = 0.8 + rough * fbm(vx * 1.8 + seed * 3.1, vz * 1.8 + vy * 1.4 + seed);
    p.setXYZ(i, vx * r, Math.min(vy * r, flatTop), vz * r);
  }
  geo.computeVertexNormals();
  const m = mesh(geo, mat, x, y, z, parent); m.scale.set(sx, sy, sz); m.rotation.y = ry ?? rnd(seed, 3) * TAU;
  return m;
}

// ------------------------------------------------------------------ the banyan: a straight trunk like a post, buttress roots, a high compact crown. It never moves.
function banyan(parent, x, y, z, Hh = 12.5) {
  const H = 12.5, g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(Hh / H); parent.add(g);
  const bark = pbr("bark_brown_02", [2, 7], "#9a8878", 0.95, { boost: 0.95 });
  const tg = new THREE.CylinderGeometry(0.60, 0.92, H, 22, 26, true), p = tg.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const px = p.getX(i), py = p.getY(i), pz = p.getZ(i), a = Math.atan2(pz, px), hh = py + H / 2;
    const k = (1 + 0.09 * Math.sin(a * 7 + py * 0.33) + 0.05 * Math.sin(a * 13 - py * 0.8)) * (1 + 0.55 * Math.pow(Math.max(0, 1 - hh / 2.4), 2));
    p.setXYZ(i, px * k, py, pz * k);
  }
  tg.computeVertexNormals();
  mesh(tg, bark, 0, H / 2, 0, g);
  const roots = [], bk = ["#3a2d25", "#463529", "#2f241e"];
  for (let i = 0; i < 7; i++) {   // buttress roots
    const a = (i / 7) * TAU + rnd(i, 3) * 0.5, R = 1.5 + rnd(i, 4) * 1.1, C = Math.cos(a), S = Math.sin(a);
    const pts = [[C * 0.55, 2.9, S * 0.55], [C * 0.95, 1.5, S * 0.95], [C * R * 0.75, 0.45, S * R * 0.75], [C * R * 1.1, -0.35, S * R * 1.1]];
    for (let j = 0; j < 3; j++) roots.push(limb(pts[j], pts[j + 1], 0.26 - j * 0.07, 0.19 - j * 0.07, bk[i % 3], 8));
  }
  for (let i = 0; i < 30; i++) {  // aerial roots hanging from the crown, some reaching the ground like posts
    const a = rnd(i, 21) * TAU, R = 0.7 + rnd(i, 22) * 2.9, y0 = 8.6 + rnd(i, 23) * 1.4, reach = rnd(i, 24) < 0.28;
    const y1 = reach ? -0.3 : 1.2 + rnd(i, 25) * 5.2, sx = Math.cos(a) * R, sz = Math.sin(a) * R, wob = (rnd(i, 26) - 0.5) * 0.5, th = reach ? 0.13 : 0.045 + rnd(i, 27) * 0.04;
    let prev = [sx, y0, sz];
    for (let j = 1; j <= 4; j++) { const u = j / 4, nxt = [sx + wob * Math.sin(u * 3), lerp(y0, y1, u), sz + wob * Math.cos(u * 2.4)]; roots.push(limb(prev, nxt, th * (1 - (j - 1) * 0.12), th * (1 - j * 0.12), bk[i % 3], 6)); prev = nxt; }
  }
  mesh(mergeGeometries(roots), new THREE.MeshLambertMaterial({ vertexColors: true }), 0, 0, 0, g);
  // crown: many small pointed leaves
  const greens = ["#06160d", "#0b2314", "#123016", "#1c4020"], leaves = [];
  [[0, 11.4, 0, 3.4, 1.9, 1000], [2.5, 10.3, 0.6, 2.2, 1.4, 460], [-2.6, 10.6, -0.5, 2.3, 1.5, 470], [0.2, 9.5, 1.9, 2.0, 1.1, 340], [-0.6, 9.4, -1.9, 1.9, 1.0, 300]].forEach(([cx, cy, cz, rx, ry, cnt], c) => {
    for (let i = 0; i < cnt; i++) {
      const k = i + c * 2000, th = rnd(k, 1) * TAU, v = rnd(k, 2) * 2 - 1, s = Math.sqrt(1 - v * v), r = 0.5 + 0.5 * Math.sqrt(rnd(k, 3));
      const lg = new THREE.PlaneGeometry(1, 1), lp = lg.attributes.position;
      [[-0.30, 0], [0, 0.15], [0, -0.15], [0.30, 0]].forEach(([a, b], j) => lp.setXYZ(j, a, b, 0));
      const shade = Math.min(3, Math.max(0, Math.floor((v + 1) * 1.7 + rnd(k, 7) * 1.1)));
      leaves.push(part(lg, greens[shade], [cx + Math.cos(th) * s * rx * r, cy + v * ry * r, cz + Math.sin(th) * s * rx * r], [rnd(k, 4) * 2 - 1, rnd(k, 5) * TAU, rnd(k, 6) * 2 - 1]));
    }
  });
  const crown = mesh(mergeGeometries(leaves), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, emissive: "#040d08" }), 0, 0, 0, g);
  crown.castShadow = true;
  return g;
}

// ------------------------------------------------------------------ light states
const STORM = { fillI: 0.45, fill: "#9a8ad0", zenith: "#0a0618", horizon: "#1e1432", ground: "#05040a", sun: "#9aaaf0", sunI: 0.7, hemiS: "#5a5aa8", hemiG: "#14121e", hemiI: 0.7, fog: "#1e1432", near: 20, far: 260, clouds: 0, dir: [0.25, 0.45, -0.85], env: 0.05, stars: 0, disc: "#000000", exposure: 1.1, tint: "#a8b4e8", finish: "night" };
const FLASH = { fillI: 1.0, fill: "#cfdcff", sun: "#e4eaff", sunI: 5, hemiS: "#b4c2ff", hemiG: "#3a3a58", hemiI: 1.8, fog: "#33305c", tint: "#f2f5ff", exposure: 1.12, env: 0.2, near: 28, far: 300 };
const MILK = { fillI: 0.55, fill: "#ffe2c4", zenith: "#5a82b8", horizon: "#f6c8aa", ground: "#e4c4a8", sun: "#ffc880", sunI: 3.0, hemiS: "#bfe4e4", hemiG: "#f0bf9c", hemiI: 1.25, fog: "#f2c9b0", near: 40, far: 330, clouds: 0, dir: [0.5, 0.32, -0.8], env: 0.5, stars: 0, disc: "#000000", exposure: 0.94, tint: "#fff3e4", finish: "dawn" };
const GOLD = { fillI: 0.7, fill: "#ffd0a0", sun: "#ffaa5a", sunI: 3.2, hemiS: "#f4d0b8", hemiG: "#d9a888", fog: "#f0bf98", tint: "#ffe2c4", exposure: 0.95, finish: "dawn", dir: [0.4, 0.22, -0.85] };

// the same swell in JavaScript: world y of the water at (x, z) now, so cards in the water ride it
const SWV = [[0.92, 0.38, 19, 1.0, 1.25], [-0.55, 0.84, 11, 0.6, 1.6], [0.30, -0.95, 6.3, 0.34, 2.1], [0.95, -0.30, 3.1, 0.16, 2.9]];
export function swellAt(x, z, t = TIME.value, amp = SW.uAmp.value) {
  let h = 0; for (const [dx, dz, L, a, w] of SWV) h += a * Math.sin((TAU / L) * (dx * x + dz * z) - t * w);
  h *= amp * (1 - smooth(110, 420, Math.hypot(x, z)));
  const U = SW.uSurge.value, sz = (z - U.x) / U.z, sx = (x - SW.uSurgeX.value) / 5.5;
  const Wv = SW.uWave.value, wz = (z - Wv.x) / Wv.z, wl = (x - SW.uWaveX.value) / SW.uWaveW.value;
  return h + U.y * smooth(-1, 0, sz) * Math.exp(-Math.max(sz, 0) * 0.16) * Math.exp(-sx * sx) + Wv.y * (wz < 0 ? Math.exp(-wz * wz * 2.6) : Math.exp(-wz * wz * 0.32)) * Math.exp(-wl * wl * wl * wl);
}

export function pralaya_flood() {
  const root = new THREE.Group();
  const storm = new THREE.Group(), milk = new THREE.Group(); root.add(storm, milk);

  // ---- sky and water (both states)
  const sky = skyDome(); root.add(sky);
  const sea = floodWater(); root.add(sea);
  const SU = sea.material.uniforms;
  const bolts = [boltGroup(3), boltGroup(8), boltGroup(14)]; bolts.forEach((b) => root.add(b));
  ticker(root, (t, camera) => { if (camera) sky.position.copy(camera.position); SW.uSwT.value = t; SU.time.value = t * (K > 0.5 ? 0.12 : 0.7); });

  // ---- STORM: land, banyan, seat, foam, rain, mist
  const land = terrain({ w: 38, d: 22, sx: 152, sz: 88, height: landH, paint: (x, z, y) => (y > 0.25 ? { grass: 0.9, mud: 0.1, wet: 1.0, slopeRock: 0.5 } : { mud: 0.7, grass: 0.3, wet: 1.0, slopeRock: 0.8 }) });
  storm.add(land);
  const BANYAN = [6.2, landH(6.2, -0.6) - 0.2, -0.6];
  banyan(storm, BANYAN[0], BANYAN[1], BANYAN[2], 16);
  const foam = foamRing(); storm.add(foam);
  // the Lord's seat: a dark boulder behind his card (scale 3.6 -> hip 1.4 m above his feet)
  const LS = { s: 5.0, x: -6.0, z: -0.5 }, LG = landH(LS.x, LS.z + 1.2);
  const darkRock = pbr("rock_face_03", [3, 2], "#4a4c58", 0.7, { boost: 1.0 });
  lump(storm, darkRock, LS.x, LG + 0.1, LS.z - 2.4, 6.2, lordHip(LS.s) / 0.52, 3.0, 7, { flatTop: 0.52, ry: 0 });
  lump(storm, darkRock, LS.x + 5.4, LG + 0.05, LS.z - 2.6, 2.4, 1.2, 1.5, 11, { flatTop: 0.6 });
  lump(storm, darkRock, LS.x - 5.6, LG - 0.1, LS.z - 1.6, 2.0, 1.0, 1.4, 13, { flatTop: 0.6 });
  const R = rain(storm, { n: 7000, y: 0.25, box: [70, 26, 70] }); R.set(1);
  const mistA = mist(storm, 34, { at: [0, 0.4, -14], box: [130, 2.4, 70], w: 16, h: 3.4, color: "#5a4a7a", opacity: 0.22, speed: 0.5, seed: 311 });
  const lotusL = new THREE.PointLight("#ffb55a", 0, 26, 1.7); storm.add(lotusL);

  // ---- MILK: low white rock with a wide ledge, a pale stone stair, slow white ripples
  const white = new THREE.MeshStandardMaterial({ color: "#c2a48c", roughness: 0.82 });
  const MR = { s: 2.0, x: 0, z: -2.2 }, rockTop = lordHip(MR.s);                        // hip above the ledge
  const LEDGE = 0.07;                                                                    // ledge top just above the water
  lump(milk, white, MR.x, LEDGE, MR.z - 1.1, 3.9, rockTop / 0.74, 2.0, 5, { flatTop: 0.74, ry: 0 });   // seat rock, flat top at LEDGE + rockTop
  lump(milk, white, MR.x - 4.6, LEDGE - 0.06, MR.z - 1.6, 1.8, 0.7, 1.2, 9, { flatTop: 0.55 });
  lump(milk, white, MR.x + 4.4, LEDGE - 0.1, MR.z - 1.9, 1.4, 0.55, 1.1, 12, { flatTop: 0.5 });
  const ledge = mesh(new THREE.CylinderGeometry(1, 1, 0.3, 40), new THREE.MeshStandardMaterial({ color: "#b99b84", roughness: 0.85 }), MR.x, LEDGE - 0.15, MR.z + 0.5, milk); ledge.scale.set(5.8, 1, 2.9);
  // stair: tread 1.0, rise 0.34, 9 steps from the shallows to a platform, cheek walls, plinth wall, two squat pillars
  const blockTex = (() => { const cv = document.createElement("canvas"); cv.width = cv.height = 256; const g = cv.getContext("2d"); g.fillStyle = "#e9e5db"; g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 1800; i++) { g.fillStyle = `rgba(${150 + (rnd(i, 3) * 60) | 0},${140 + (rnd(i, 4) * 60) | 0},${125 + (rnd(i, 5) * 50) | 0},${0.05 + rnd(i, 6) * 0.1})`; g.fillRect(rnd(i, 1) * 256, rnd(i, 2) * 256, 2 + rnd(i, 7) * 6, 1 + rnd(i, 8) * 3); }
    g.strokeStyle = "rgba(96,84,70,0.55)"; g.lineWidth = 3; for (let r = 0; r < 4; r++) { const y = r * 64 + 1; g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); const off = r % 2 ? 64 : 0; for (let x = off; x < 256; x += 128) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 64); g.stroke(); } }
    const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; })();
  const stoneMap = (c, rep) => { const t = blockTex.clone(); t.needsUpdate = true; t.repeat.set(rep[0], rep[1]); return new THREE.MeshStandardMaterial({ color: c, map: t, roughness: 0.85 }); };
  const stone = stoneMap("#f6dcbc", [3, 1]), stone2 = stoneMap("#ecc9a6", [2, 1]);
  const ST = { x: 15, z: -2, n: 9, tread: 1.0, rise: 0.34, w: 6.0, y0: 0.1 };
  const stair = new THREE.Group(); stair.position.set(ST.x, 0, ST.z); milk.add(stair);
  mesh(new THREE.BoxGeometry(ST.w + 6, 0.5, 5), stone2, 0, -0.42, 3.0, stair);                       // the submerged floor in front, ankle deep
  for (let i = 0; i < ST.n; i++) {
    const top = ST.y0 + i * ST.rise, zc = -i * ST.tread - ST.tread / 2;
    box(ST.w, top + 0.6, ST.tread, i % 2 ? stone : stone2, 0, (top - 0.6) / 2 + 0.0, zc, stair);
    for (const sx of [-1, 1]) box(0.55, top + 0.9, ST.tread, stone2, sx * (ST.w / 2 + 0.28), (top + 0.9) / 2 - 0.6, zc, stair);   // cheek walls rise with the stair
  }
  const topY = ST.y0 + (ST.n - 1) * ST.rise, platZ = -ST.n * ST.tread - 2.6;
  box(ST.w + 6, topY + 0.6, 5.2, stone, 0, (topY - 0.6) / 2, platZ, stair);                             // the platform
  box(ST.w + 6, 3.2, 0.6, stone2, 0, topY + 1.6, platZ - 2.6, stair);                                 // plinth wall of the temple
  // the temple doorway: a stone frame round a lamp-lit amber inside, with a worn step (never a black hole)
  box(1.5, 2.2, 0.1, new THREE.MeshBasicMaterial({ color: "#d9923f" }), 0, topY + 1.1, platZ - 2.26, stair);
  for (const sx of [-1, 1]) box(0.38, 2.5, 0.72, stone2, sx * 0.94, topY + 1.25, platZ - 2.22, stair);
  box(2.5, 0.36, 0.72, stone2, 0, topY + 2.42, platZ - 2.22, stair); box(2.9, 0.2, 0.8, stone, 0, topY + 2.68, platZ - 2.2, stair);
  box(2.4, 0.12, 0.6, stone, 0, topY + 0.06, platZ - 1.95, stair);
  glow(stair, 0, topY + 1.0, platZ - 2.12, 2.4, "#ffb45a", 0.55);
  for (const sx of [-1, 1]) { cyl(0.42, 0.5, 2.6, stone, sx * (ST.w / 2 - 0.2), topY + 1.3, platZ - 2.0, stair); box(1.1, 0.3, 1.1, stone2, sx * (ST.w / 2 - 0.2), topY + 2.75, platZ - 2.0, stair); }
  box(5.6, 0.75, 1.0, stone2, 0, topY + 0.375, platZ + 0.4, stair);                                   // the Lord's bench on the platform
  const rip = ripples(milk, 16, { at: [0, 0.05, 2], box: [26, 16], max: 1.5, color: "#ffffff", opacity: 0.42, rate: 0.1, seed: 211 });
  const milkSun = glow(milk, 8, 18, -60, 22, "#fff6e4", 0.0);

  // ---- state
  let K = 0, Wm = 0, FL = 0, AZ = 0, Vl = 0.28, stairOn = true;
  const light = () => {
    let p = mixPreset(STORM, FLASH, FL);
    p = mixPreset(p, Wm > 0 ? mixPreset(MILK, { ...MILK, ...GOLD }, Wm) : MILK, K);
    set.preset_override = p;
    const U2 = sky.material.uniforms;
    U2.uK.value = K; U2.uWarm.value = Wm; U2.uFlash.value = FL * (1 - K);
    U2.uBolt.value.set(Math.sin(AZ), 0.26, -Math.cos(AZ)).normalize();
    U2.uFog.value.set(p.fog);
    set.sunSkyNow = K > 0.5 ? [0.55, 0.13 - Wm * 0.05, -0.8] : [Math.sin(AZ), 0.24, -Math.cos(AZ)];
    U2.uSunD.value.set(...set.sunSkyNow);
    bolts.forEach((b, i) => { const a = AZ + (i === 0 ? 0 : i === 1 ? 0.62 : -0.85); b.position.set(Math.sin(a) * 270, 0, -Math.cos(a) * 270); b.rotation.y = a; b.userData.show(K > 0.5 ? 0 : FL * (i === 0 ? 1 : 0.4)); });
    // water: colour, glitter, ripple size, swell
    const storm_ = 1 - K;
    SU.waterColor.value.set(K < 0.5 ? "#03060b" : Wm > 0.01 ? "#f0d0b4" : "#c4e0da");
    SU.distortionScale.value = lerp(3.2, 0.35, K); SU.size.value = lerp(1.7, 0.14, K);
    SW.uAmp.value = lerp(0.38, 0.026, K); SW.uFoam.value = storm_; SW.uFoamLit.value = 0.22 + 0.9 * FL;
    foam.material.uniforms.uK.value = storm_;
    R.set(storm_); mistA.visible = K < 0.5; mistA.material.uniforms.uK.value = storm_;
    storm.visible = K < 0.5; milk.visible = K >= 0.5; stair.visible = stairOn;
    SW.uMilk.value = K > 0.5 ? Vl : 0; SW.uSatB.value = K > 0.5 ? 1.76 : 1; SW.uMilkC.value.set(Wm > 0.01 ? "#f6d8c0" : "#e4f1ea");
    set.bloom = K > 0.5 ? 0.1 : undefined;
    SU.alpha.value = 1;
    milkSun.material.opacity = K > 0.5 ? 0.0 : 0;
  };
  const set = {
    root, preset: "night", shadowSize: 26, sunSkyNow: [0, 0.24, -1], wind: 1.4, fillI: undefined,
    state(k, { warm = 0, veil = 0.28 } = {}) { K = clamp(k); Wm = clamp(warm); Vl = clamp(veil); light(); },
    flash(f, az = 0) { FL = clamp(f); AZ = az; light(); },
    surge(zFront, amp, x = 0, width = 1.4) { SW.uSurge.value.set(zFront, amp, width, 0); SW.uSurgeX.value = x; },
    // ph 0..1: the wave rears (0..0.55) and breaks into foam (0.55..1); x, z where it is now (it runs toward -z), width = half width in x
    wave(ph, { x = 0, z = 8, width = 4, amp = 1, foam = 1 } = {}) {
      const rear = smooth(0, 0.55, ph), fall = smooth(0.55, 1, ph);
      SW.uWave.value.set(z, 2.5 * amp * rear * (1 - fall * 0.8) + 0.001, 1.9 + 1.4 * fall, ph > 0.001 ? (0.5 + 0.5 * smooth(0.3, 0.75, ph)) * foam : 0);
      SW.uWaveX.value = x; SW.uWaveW.value = width;
    },
    lotusLight(x, y, z, k) { lotusL.position.set(x, y, z); lotusL.intensity = 9 * k; },
    stairShow(v) { stairOn = !!v; stair.visible = stairOn; },
    reset() { stairOn = true; K = 0; Wm = 0; FL = 0; AZ = 0; SW.uSurge.value.set(99, 0, 3, 0); SW.uWave.value.set(99, 0, 3, 0); lotusL.intensity = 0; light(); },
    swellAt, height: (x, z) => (K > 0.5 ? 0 : Math.max(0, landH(x, z))),
    anchors: {
      land: { hw, rim, h: landH, LX, WZ }, banyan: BANYAN,
      stormLord: { x: LS.x, z: LS.z, s: LS.s, feetY: LG + 0.1, seatTop: LG + 0.1 + lordHip(LS.s) },
      rock: { x: MR.x, z: MR.z, s: MR.s, ledgeY: LEDGE, seatTop: LEDGE + rockTop, ledgeZ: MR.z + 0.5, ledgeR: [5.8, 2.9] },
      stair: { x: ST.x, z: ST.z, n: ST.n, tread: ST.tread, rise: ST.rise, w: ST.w, y0: ST.y0, topY, platZ, benchTop: topY + 0.75, benchZ: platZ + 0.4, benchFront: platZ + 0.9, waterY: -0.17 },
    },
  };
  void rip; void box; void cyl; void flat; void control; void SW;
  set.reset();
  return set;
}
