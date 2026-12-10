// 3D world kit: assets, sky + light presets, splat terrain, water, vegetation, houses, tents, lamps, particles.
// Terrain splat material, GLB instancing and tree impostors are ported from Projects/luni-river/web/src/real.js (approved look).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { HDRLoader } from "three/addons/loaders/HDRLoader.js";
import { Water } from "three/addons/objects/Water.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

export const T = {}, GLB = {}, ANIM = {}, IMP = {};
export const ENV = {};
export const TIME = { value: 0 };
// shared "mood" uniforms, set by the engine every frame: wind strength, 0..1 night factor, drifting cloud-shadow strength
export const WIND = { value: 1 }, NIGHT = { value: 0 }, SHADE = { value: 0 };
// the visible sun or moon of this frame: water glitter follows it
export const SUN = { dir: { value: new THREE.Vector3(0.5, 0.7, 0.5).normalize() }, color: { value: new THREE.Color("#ffe6bf") } };

// ------------------------------------------------------------------ wind: vertices sway in world space, more toward the top
const SWAY = `
  vec4 mvPosition = vec4( transformed, 1.0 );
  #ifdef USE_INSTANCING
    mvPosition = instanceMatrix * mvPosition;
    mat4 swM = modelMatrix * instanceMatrix;
  #else
    mat4 swM = modelMatrix;
  #endif
  vec4 swW = modelMatrix * mvPosition;
  {
    float hh = clamp((position.y - uSway.x) / uSway.y, 0.0, 1.0);
    float wk = pow(hh, uSwayPow);
    float H = length(swM[1].xyz) * uSway.y;
    float ph = swM[3].x * 0.131 + swM[3].z * 0.173;
    float gu = sin(uSwayT * 1.25 + ph) * 0.62 + sin(uSwayT * 2.27 + ph * 2.1) * 0.28 + sin(uSwayT * 0.47 + ph * 0.4) * 0.45;
    swW.xz += vec2(1.0, 0.42) * (gu + 0.35) * uSway.z * H * wk * uWind;
    vec3 q = position / uSway.y * 38.0;
    swW.xyz += vec3(sin(uSwayT * 6.1 + q.x + ph), sin(uSwayT * 5.3 + q.x + q.z), cos(uSwayT * 5.7 + q.z)) * uSway.w * H * wk * uWind;
  }
  mvPosition = viewMatrix * swW;
  gl_Position = projectionMatrix * mvPosition;`;
// y0 / h in the geometry's own units (up = +y); amp and flutter as fractions of the plant's height
export function sway(mat, { y0 = 0, h = 1, amp = 0.025, flutter = 0.003, power = 2 } = {}) {
  const prev = Object.prototype.hasOwnProperty.call(mat, "onBeforeCompile") ? mat.onBeforeCompile : null;
  const key = Object.prototype.hasOwnProperty.call(mat, "customProgramCacheKey") ? mat.customProgramCacheKey() : "";
  const u = { uSway: { value: new THREE.Vector4(y0, h, amp, flutter) }, uSwayPow: { value: power }, uSwayT: TIME, uWind: WIND };
  mat.onBeforeCompile = (s, r) => {
    prev?.(s, r);
    Object.assign(s.uniforms, u);
    s.vertexShader = "uniform vec4 uSway; uniform float uSwayPow, uSwayT, uWind;\n" + s.vertexShader.replace("#include <project_vertex>", SWAY);
  };
  mat.customProgramCacheKey = () => "sway|" + key;
  return mat;
}
// shadow material that sways with its mesh
export function swayDepth(mat, o) {
  return sway(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: mat.map || null, alphaTest: mat.alphaTest || 0, side: THREE.DoubleSide }), o);
}
const PLANT = { palm: { amp: 0.02, flutter: 0.0035, power: 2.2 }, palmBent: { amp: 0.02, flutter: 0.0035, power: 2.2 }, grass: { amp: 0.13, flutter: 0.018, power: 1.6 }, shrub: { amp: 0.045, flutter: 0.008, power: 1.5 }, mango: { amp: 0.012, flutter: 0.0022, power: 2 }, peepal: { amp: 0.012, flutter: 0.003, power: 2 } };

// ------------------------------------------------------------------ maths
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };
export const rnd = (i, k = 0) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };
function h2(x, y) { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); }
export function noise(x, y) { const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy); return lerp(lerp(h2(ix, iy), h2(ix + 1, iy), u), lerp(h2(ix, iy + 1), h2(ix + 1, iy + 1), u), v); }
export const fbm = (x, y, o = 4) => { let s = 0, a = 0.5; for (let i = 0; i < o; i++) { s += a * noise(x, y); x = x * 2.03 + 11.3; y = y * 2.03 + 7.7; a *= 0.5; } return s; };
export const ridged = (x, y, o = 4) => { let s = 0, a = 0.55; for (let i = 0; i < o; i++) { const n = 1 - Math.abs(noise(x, y) * 2 - 1); s += a * n * n; x = x * 2.1 + 3.1; y = y * 2.1 + 9.2; a *= 0.5; } return s; };

// ------------------------------------------------------------------ loading
const TEX = ["coast_sand_01", "grass_ground", "withered_grass", "dirt", "rock_face_03", "mud_cracked_dry_riverbed_002", "rough_wood", "bark_brown_02", "clay_plaster", "thatch_roof_angled", "large_sandstone_blocks"];
const MODELS = {
  temple: "/jg/jagannath_temple.glb", rathN: "/jg/rath_nandighosha.glb", rathT: "/jg/rath_taladhwaja.glb", rathD: "/jg/rath_darpadalana.glb",
  courtPuri: "/jg/court_puri.glb", courtKanchi: "/jg/court_kanchi.glb", shrine: "/jg/kanchi_ganesh_shrine.glb", bedi: "/jg/wedding_bedi.glb", palki: "/jg/palki.glb",
  broom: "/jg/broom_gold.glb", horse: "/jg/cavalry_horse.glb", elephantP: "/jg/elephant_war_puri.glb", elephantK: "/jg/elephant_war_kanchi.glb",
  palm: "/jg/coconut.glb", palmBent: "/jg/palm_bent.glb",
  mango: "/glb/mango_tree.glb", peepal: "/glb/peepal.glb", rock: "/glb/boulder_lo.glb",
  hut: "/glb/village_house.glb",
  island: "/ph/island_tree_02/island_tree_02_2k.gltf", shrub: "/ph/shrub_02/shrub_02_2k.gltf", grass: "/ph/grass_medium_02/grass_medium_02_2k.gltf",
};

export async function loadAll(renderer) {
  const tl = new THREE.TextureLoader();
  const one = async (file, key, srgb) => { const t = await tl.loadAsync(file); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; T[key] = t; };
  const jobs = [];
  for (const n of TEX) { jobs.push(one(`/tex/${n}_diff.jpg`, n + "_d", true)); jobs.push(one(`/tex/${n}_nor.jpg`, n + "_n", false)); }
  jobs.push(one("/tex/waternormals.jpg", "water_n", false));
  const gl = new GLTFLoader();
  for (const [k, f] of Object.entries(MODELS)) jobs.push(gl.loadAsync(f).then((g) => { GLB[k] = g.scene; ANIM[k] = g.animations; }));
  jobs.push(new HDRLoader().loadAsync("/hdri/clear.hdr").then((h) => { h.mapping = THREE.EquirectangularReflectionMapping; const pm = new THREE.PMREMGenerator(renderer); ENV.map = pm.fromEquirectangular(h).texture; pm.dispose(); }));
  await Promise.all(jobs);
  GLB.peepal.traverse((o) => { if (o.isMesh && /brick|soil|bamboo|twine/i.test([].concat(o.material)[0].name)) o.visible = false; });
  for (const k of ["mango", "peepal", "island", "shrub"]) IMP[k] = impostor(renderer, GLB[k]);
}

// clone a model, scaled so that its height is h metres (or by factor), feet on y = 0
export function model(name, { h = null, scale = null, ground = true, shadows = true } = {}) {
  const src = GLB[name];
  const o = SkeletonUtils.clone(src);
  src.updateMatrixWorld(true);
  const bb = new THREE.Box3().setFromObject(src);
  const s = scale ?? (h ? h / (bb.max.y - bb.min.y) : 1);
  o.scale.setScalar(s);
  o.position.y = ground ? -bb.min.y * s : 0;
  o.traverse((m) => {
    if (!m.isMesh) return;
    m.castShadow = m.receiveShadow = shadows;
    if (m.isSkinnedMesh) m.frustumCulled = false;
    for (const mat of [].concat(m.material)) { if (mat.transparent && mat.map) { mat.transparent = false; mat.alphaTest = 0.45; mat.depthWrite = true; } if (mat.map) mat.map.anisotropy = 8; }
  });
  const g = new THREE.Group(); g.add(o); g.userData.model = o; g.userData.scale = s;
  return g;
}
// animated animal: set(time) poses the clip deterministically
export function animal(name, h, clipRe = /walk/i) {
  const g = model(name, { h });
  const clips = ANIM[name] || [];
  const mixer = new THREE.AnimationMixer(g.userData.model);
  let action = null, current = null;
  g.userData.play = (re, t, speed = 1) => {
    const clip = clips.find((c) => re.test(c.name) && !/BaseAnimation/.test(c.name)) || clips.find((c) => re.test(c.name)) || clips[0];
    if (!clip) return;
    if (clip !== current) { mixer.stopAllAction(); action = mixer.clipAction(clip); action.play(); current = clip; }
    mixer.setTime((t * speed) % Math.max(clip.duration, 0.01));
  };
  g.userData.play(clipRe, 0);
  return g;
}

// ------------------------------------------------------------------ sky dome + light presets
export const PRESETS = {
  day: { fillI: 0.55, zenith: "#1f6fd0", horizon: "#b9dcf2", ground: "#c9b68e", sun: "#ffe2b4", sunI: 3.0, hemiS: "#bcd6ff", hemiG: "#8a6a44", hemiI: 1.0, fog: "#b4d2ea", near: 120, far: 900, clouds: 0.55, dir: [0.45, 0.72, 0.52], env: 0.45, stars: 0, disc: "#ffcc12", exposure: 0.92, tint: "#ffffff" },
  dawn: { fillI: 1.15, zenith: "#3d5fb5", horizon: "#ffc98a", ground: "#b98a62", sun: "#ffb463", sunI: 3.1, hemiS: "#b7c4ff", hemiG: "#9a6640", hemiI: 1.0, fog: "#f2bd93", near: 100, far: 800, clouds: 0.5, dir: [0.75, 0.30, 0.45], env: 0.35, stars: 0, disc: "#ffd35c", exposure: 0.95, tint: "#fff1df" },
  dusk: { fillI: 1.0, fill: "#ffc9a8", zenith: "#2b2a6e", horizon: "#ff8a4c", ground: "#7a4a3c", sun: "#ff8a3d", sunI: 2.6, hemiS: "#8f86d8", hemiG: "#6a3a2c", hemiI: 1.05, fog: "#c9706a", near: 90, far: 750, clouds: 0.5, dir: [-0.7, 0.22, 0.35], env: 0.28, stars: 0.15, disc: "#ffc42a", exposure: 0.98, tint: "#ffdcc4" },
  night: { fillI: 0.6, fill: "#9fb6ee", zenith: "#050a24", horizon: "#24406e", ground: "#101626", sun: "#9db8ff", sunI: 1.25, hemiS: "#54729f", hemiG: "#1c1a24", hemiI: 0.95, fog: "#1d2f52", near: 60, far: 520, clouds: 0.25, dir: [-0.4, 0.6, 0.55], env: 0.12, stars: 1, disc: "#eef4ff", exposure: 1.0, tint: "#a9bcec" },
  interior: { fillI: 1.4, zenith: "#2a1a14", horizon: "#6b4228", ground: "#24160f", sun: "#ffd0a0", sunI: 1.7, hemiS: "#ffe3c4", hemiG: "#6a4a34", hemiI: 1.15, fog: "#3a251a", near: 60, far: 400, clouds: 0, dir: [0.35, 0.65, 0.65], env: 0.3, stars: 0, disc: "#000000", exposure: 0.98, tint: "#fff0dc" },
  map: { fillI: 0.3, zenith: "#0b1730", horizon: "#2d4a74", ground: "#0b1730", sun: "#fff0d2", sunI: 3.0, hemiS: "#cfe0ff", hemiG: "#6a553a", hemiI: 1.0, fog: "#22395e", near: 400, far: 1600, clouds: 0, dir: [-0.5, 0.75, 0.4], env: 0.35, stars: 0, disc: "#000000", exposure: 0.95, tint: "#ffffff" },
};

// blend two light presets (names or objects) by k: for set controls such as night(k) or alarm(k)
export function mixPreset(a, b, k) {
  const A = { fill: "#ffe9d2", ...(typeof a === "string" ? PRESETS[a] : a) }, B = { fill: "#ffe9d2", ...(typeof b === "string" ? PRESETS[b] : b) }, o = {};
  for (const key of new Set([...Object.keys(A), ...Object.keys(B)])) {
    const x = A[key] ?? B[key], y = B[key] ?? x;
    if (typeof x === "number") o[key] = lerp(x, y, k);
    else if (Array.isArray(x)) o[key] = x.map((v, i) => lerp(v, y[i], k));
    else o[key] = "#" + new THREE.Color(x).lerp(new THREE.Color(y), k).getHexString();
  }
  return o;
}

export function makeSky() {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uZen: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uGnd: { value: new THREE.Color() }, uDisc: { value: new THREE.Color() }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uClouds: { value: 0.5 }, uStars: { value: 0 }, uTime: TIME },
    vertexShader: "varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_Position.z = gl_Position.w; }",
    fragmentShader: `
      uniform vec3 uZen, uHor, uGnd, uDisc, uSun; uniform float uClouds, uStars, uTime; varying vec3 vD;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
      float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a*n(p); p = p*2.03 + 7.1; a *= 0.5; } return s; }
      void main(){
        vec3 d = normalize(vD);
        float y = d.y;
        vec3 col = mix(uHor, uZen, pow(clamp(y, 0.0, 1.0), 0.55));
        col = mix(col, uGnd, smoothstep(0.0, -0.08, y));
        vec3 sd = normalize(uSun);
        float s = max(dot(d, sd), 0.0);
        float ang = acos(clamp(dot(d, sd), -1.0, 1.0));
        float hasDisc = step(0.001, uDisc.r + uDisc.g + uDisc.b);
        float night = step(0.55, uStars);
        vec3 sx = normalize(cross(vec3(0.0, 1.0, 0.0), sd)), sy = cross(sd, sx);
        vec2 sq = vec2(dot(d, sx), dot(d, sy));
        col += uDisc * (pow(s, 40.0) * 0.18 + pow(s, 600.0) * 0.5 * (1.0 - night));
        if (uClouds > 0.0 && y > 0.0) {
          vec2 p = d.xz / (y + 0.12) * 1.3 + vec2(uTime * 0.014, uTime * 0.004);
          float c = smoothstep(1.0 - uClouds * 0.75, 1.02 - uClouds * 0.35, fbm(p) + 0.35 * fbm(p * 3.1 + vec2(uTime * 0.021, 0.0)) - 0.1);
          float lit = fbm(p + sd.xz * 0.18);
          vec3 cc = mix(mix(uHor, vec3(1.0), 0.75), uHor * 0.8, clamp((lit - 0.35) * 1.6, 0.0, 1.0)) + uDisc * pow(s, 8.0) * 0.25;
          if (night > 0.5) cc = mix(uHor * 1.25, uZen * 2.2, clamp((lit - 0.35) * 1.6, 0.0, 1.0)) + vec3(0.2, 0.25, 0.4) * pow(s, 14.0);
          col = mix(col, cc, c * smoothstep(0.0, 0.16, y) * 0.92 * mix(1.0, smoothstep(0.035, 0.11, ang), hasDisc));
        }
        if (hasDisc > 0.5) {
          if (night < 0.5) { // sun: crisp hot disc, glow and slowly turning rays
            float R = 0.030, phi = atan(sq.y, sq.x);
            float rays = (pow(0.5 + 0.5 * sin(phi * 14.0 + uTime * 0.35), 5.0) + 0.7 * pow(0.5 + 0.5 * sin(phi * 9.0 - uTime * 0.22), 7.0)) * smoothstep(R * 5.5, R * 1.2, ang) * smoothstep(R, R * 1.35, ang);
            col += uDisc * (exp(-ang * 22.0) * 0.55 + rays * 0.34);
            col = mix(col, uDisc * 1.75 + vec3(0.25, 0.14, 0.0) * smoothstep(R, 0.0, ang), smoothstep(R + 0.0016, R - 0.0016, ang));
          } else { // moon: pale cratered disc with a cool halo
            float R = 0.024;
            vec2 mq = sq / R;
            float crater = smoothstep(0.42, 0.72, fbm(mq * 2.3 + 4.0)) * 0.34 + smoothstep(0.6, 0.8, fbm(mq * 5.0)) * 0.16;
            col += vec3(0.16, 0.24, 0.45) * exp(-ang * 15.0);
            col = mix(col, vec3(1.0, 0.99, 0.93) * (1.12 - crater) * (1.0 - 0.18 * dot(mq, mq)), smoothstep(R + 0.001, R - 0.001, ang));
          }
        }
        if (uStars > 0.0 && y > 0.05) { vec2 q = d.xz / (y + 0.35) * 190.0; vec2 i = floor(q); float st = step(0.985, h(i)) * smoothstep(0.35, 0.0, length(fract(q) - 0.5)); col += st * uStars * (0.6 + 0.4 * sin(uTime * 2.0 + h(i + 3.0) * 6.0)) * vec3(0.9, 0.95, 1.0); }
        gl_FragColor = vec4(col, 1.0);
        #include <colorspace_fragment>
      }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(1000, 32, 20), mat);
  m.frustumCulled = false; m.renderOrder = -1;
  return m;
}

// ------------------------------------------------------------------ materials
const matCache = new Map();
export function pbr(tex, repeat = 1, color = "#ffffff", rough = 0.9, extra = {}) {
  const { boost = 1, ...rest } = extra; extra = rest;
  const key = [tex, repeat, color, rough, boost, JSON.stringify(extra)].join("|");
  if (matCache.has(key)) return matCache.get(key);
  const m = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0, ...extra });
  m.color.multiplyScalar(boost);
  if (tex) { m.map = T[tex + "_d"].clone(); m.normalMap = T[tex + "_n"].clone(); const r = [].concat(repeat); m.map.repeat.set(r[0], r[1] ?? r[0]); m.normalMap.repeat.set(r[0], r[1] ?? r[0]); m.map.needsUpdate = m.normalMap.needsUpdate = true; }
  matCache.set(key, m);
  return m;
}
export const flat = (color, rough = 0.8, extra = {}) => pbr(null, 1, color, rough, extra);
export const gold = () => pbr(null, 1, "#e8b23a", 0.32, { metalness: 0.85, envMapIntensity: 1.2 });

export function mesh(geo, mat, x = 0, y = 0, z = 0, parent = null, { ry = 0, rx = 0, rz = 0, cast = true, receive = true } = {}) {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.castShadow = cast; m.receiveShadow = receive; parent?.add(m); return m;
}
export const box = (w, h, d, mat, x, y, z, parent, o) => mesh(new THREE.BoxGeometry(w, h, d), mat, x, y, z, parent, o);
export const cyl = (r0, r1, h, mat, x, y, z, parent, o = {}) => mesh(new THREE.CylinderGeometry(r0, r1, h, o.seg ?? 14), mat, x, y, z, parent, o);

// ------------------------------------------------------------------ terrain (splat: sand base + grass, dry, dirt, rock, mud, salt, wet)
function terrainMat() {
  const m = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 1, metalness: 0 });
  const names = { Sand: "coast_sand_01", Grass: "grass_ground", Dry: "withered_grass", Dirt: "dirt", Rock: "rock_face_03", Mud: "mud_cracked_dry_riverbed_002" };
  const u = {}; for (const [k, n] of Object.entries(names)) { u["t" + k] = { value: T[n + "_d"] }; u["n" + k] = { value: T[n + "_n"] }; }
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u, { uCT: TIME, uShade: SHADE });
    s.vertexShader = "attribute vec4 s1; attribute vec4 s2; varying vec4 vS1; varying vec4 vS2; varying vec3 vWt; varying vec3 vNt;\n" + s.vertexShader
      .replace("#include <fog_vertex>", "#include <fog_vertex>\n vS1 = s1; vS2 = s2; vWt = (modelMatrix * vec4(transformed, 1.0)).xyz; vNt = normalize(mat3(modelMatrix) * objectNormal);");
    s.fragmentShader = `varying vec4 vS1; varying vec4 vS2; varying vec3 vWt; varying vec3 vNt;
      uniform float uCT, uShade;
      uniform sampler2D tSand, nSand, tGrass, nGrass, tDry, nDry, tDirt, nDirt, tRock, nRock, tMud, nMud;
      float th21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float tvn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(th21(i), th21(i+vec2(1,0)), f.x), mix(th21(i+vec2(0,1)), th21(i+vec2(1,1)), f.x), f.y); }
      vec3 tdec(vec4 c){ return c.xyz*2.0-1.0; }
      vec3 two(sampler2D t, vec2 p, float k){ return mix(texture2D(t, p).rgb, texture2D(t, p*0.29+0.17).rgb, k); }
      \n` + s.fragmentShader
      .replace("#include <map_fragment>", `
        vec3 Nw = normalize(vNt); vec2 P = vec2(vWt.x, -vWt.z); float camD = length(vViewPosition);
        float macro = tvn(P*0.03)*0.6 + tvn(P*0.11)*0.4;
        float wR = clamp(vS1.w + smoothstep(0.93, 0.72, Nw.y)*vS2.w, 0.0, 1.0);
        float wG = vS1.x*(1.0-wR), wD = vS1.y*(1.0-wR), wT = vS1.z*(1.0-wR), wM = vS2.x*(1.0-wR), wS = vS2.y*(1.0-wR);
        float nz = tvn(P*0.35) - 0.5;
        wG = clamp(wG + nz*0.5*wG*(1.0-wG)*4.0, 0.0, 1.0);
        float wSa = max(0.0, 1.0 - wG - wD - wT - wR - wM - wS);
        float tot = wG+wD+wT+wR+wM+wS+wSa; wG/=tot; wD/=tot; wT/=tot; wR/=tot; wM/=tot; wS/=tot; wSa/=tot;
        float k2 = 0.35 + 0.3*macro;
        vec3 bw = pow(abs(Nw), vec3(4.0)); bw /= (bw.x+bw.y+bw.z); float rs = 0.07;
        vec3 rAlb = texture2D(tRock, vWt.zy*rs).rgb*bw.x + texture2D(tRock, vec2(vWt.x,-vWt.z)*rs).rgb*bw.y + texture2D(tRock, vWt.xy*rs).rgb*bw.z;
        vec3 alb = wSa * two(tSand, P*0.28, k2) * vec3(1.36, 1.08, 0.74);
        vec3 gA = two(tGrass, P*0.36, k2); gA = mix(vec3(dot(gA, vec3(0.3,0.59,0.11))), gA, 1.6) * vec3(0.80, 1.18, 0.50);
        alb += wG*gA + wD*two(tDry, P*0.3, k2)*vec3(1.0, 0.94, 0.66) + wT*two(tDirt, P*0.34, k2)*vec3(1.15, 0.92, 0.74) + wR*rAlb*vec3(1.0, 0.86, 0.74);
        alb += wM*two(tMud, P*0.22, 0.25) + wS*vec3(0.78);
        alb *= 0.82 + 0.36*macro;
        alb *= 1.0 - 0.45*vS2.z;
        alb *= 1.0 - uShade * smoothstep(0.5, 0.72, tvn(P*0.022 + vec2(uCT*0.075, uCT*0.028))*0.72 + tvn(P*0.07 + vec2(uCT*0.2, 0.0))*0.28);
        diffuseColor.rgb = alb;
        vec3 Tw = normalize(vec3(1.0,0.0,0.0) - Nw*Nw.x); vec3 Bw = normalize(cross(Nw, Tw));
        vec3 tn = wSa*tdec(texture2D(nSand, P*0.28)) + wG*tdec(texture2D(nGrass, P*0.36)) + wD*tdec(texture2D(nDry, P*0.3)) + wT*tdec(texture2D(nDirt, P*0.34)) + (wM+wS)*tdec(texture2D(nMud, P*0.22)) + wR*vec3(0.0,0.0,1.0);
        float nk = 1.0 - smoothstep(30.0, 140.0, camD); tn.xy *= 1.1*nk;
        vec3 splatN = normalize(Tw*tn.x + Bw*tn.y + Nw*max(tn.z, 0.2));
      `)
      .replace("#include <normal_fragment_maps>", "normal = normalize((viewMatrix * vec4(splatN, 0.0)).xyz);");
  };
  m.customProgramCacheKey = () => "terrain";
  return m;
}
// terrain({w, d, sx, sz, cx, cz, height(x,z), paint(x,z,y) -> {grass,dry,dirt,rock,mud,salt,wet,slopeRock}})
export function terrain({ w = 400, d = 400, sx = 200, sz = 200, cx = 0, cz = 0, height = () => 0, paint = () => ({}) }) {
  const geo = new THREE.PlaneGeometry(w, d, sx, sz).rotateX(-Math.PI / 2).translate(cx, 0, cz);
  const p = geo.attributes.position, s1 = new Float32Array(p.count * 4), s2 = new Float32Array(p.count * 4);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), y = height(x, z); p.setY(i, y);
    const c = paint(x, z, y);
    s1.set([c.grass || 0, c.dry || 0, c.dirt || 0, c.rock || 0], i * 4); s2.set([c.mud || 0, c.salt || 0, c.wet || 0, c.slopeRock ?? 1], i * 4);
  }
  geo.setAttribute("s1", new THREE.BufferAttribute(s1, 4)); geo.setAttribute("s2", new THREE.BufferAttribute(s2, 4));
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, terrainMat()); m.receiveShadow = true; m.userData.height = height;
  return m;
}

// ------------------------------------------------------------------ water (reflective)
export function water(w, d, y = 0, { color = "#0b5a74", size = 3, distortion = 2.2, cx = 0, cz = 0, sun = null, flow = null, sunColor = 0xffe6bf, speed = 0.45 } = {}) {
  const n = T.water_n.clone(); n.wrapS = n.wrapT = THREE.RepeatWrapping; n.needsUpdate = true;
  const wm = new Water(new THREE.PlaneGeometry(w, d), { textureWidth: 960, textureHeight: 540, waterNormals: n, sunDirection: sun ?? new THREE.Vector3(0.5, 0.7, 0.5).normalize(), sunColor, waterColor: new THREE.Color(color).getHex(), distortionScale: distortion, fog: true });
  wm.rotation.x = -Math.PI / 2; wm.position.set(cx, y, cz);
  wm.material.uniforms.size.value = size;
  const uFlow = { value: new THREE.Vector2() };
  if (flow) { // slide the ripple pattern downstream
    wm.material.uniforms.uFlow = uFlow;
    wm.material.fragmentShader = "uniform vec2 uFlow;\n" + wm.material.fragmentShader.replace("getNoise( worldPosition.xz * size )", "getNoise( ( worldPosition.xz - uFlow ) * size )");
  }
  if (!sun) { wm.material.uniforms.sunDirection = SUN.dir; wm.material.uniforms.sunColor = SUN.color; }
  wm.material.uniforms.uDark = NIGHT; // the scatter colour is unlit in the stock shader: darken it at night
  wm.material.fragmentShader = "uniform float uDark;\n" + wm.material.fragmentShader.replace("* waterColor;", "* waterColor * (1.0 - 0.72 * uDark);");
  wm.userData.tick = (t) => { wm.material.uniforms.time.value = t * speed; if (flow) uFlow.value.set(flow[0] * t, flow[1] * t); };
  return wm;
}

// ------------------------------------------------------------------ instanced GLB props and impostors
const baked = new Map();
export class Inst {
  constructor(name, { tint = null } = {}) {
    this.parts = []; this.list = [];
    const root = GLB[name]; root.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(root); this.h = bb.max.y - bb.min.y; this.y0 = bb.min.y;
    root.traverse((m) => {
      if (!m.isMesh || !m.visible) return;
      const mats = [].concat(m.material).map((src) => { const mat = src.clone(); if (mat.transparent || mat.alphaTest > 0) { mat.transparent = false; mat.alphaTest = 0.4; mat.depthWrite = true; } mat.side = THREE.DoubleSide; if (tint) mat.color.multiply(new THREE.Color(tint)); mat.metalness = 0; mat.roughness = Math.max(mat.roughness ?? 0.8, 0.75); return mat; });
      let geo = m.geometry, local = m.matrixWorld.clone(), depth = null;
      if (PLANT[name]) {
        if (!baked.has(m.geometry.uuid)) baked.set(m.geometry.uuid, m.geometry.clone().applyMatrix4(m.matrixWorld));
        geo = baked.get(m.geometry.uuid); local = new THREE.Matrix4();
        const o = { y0: bb.min.y, h: this.h, ...PLANT[name] };
        mats.forEach((mat) => sway(mat, o));
        depth = swayDepth(mats[0], o);
      }
      this.parts.push({ geo, mat: mats.length > 1 ? mats : mats[0], local, depth });
    });
  }
  // add at (x,y,z) with target height h metres
  add(x, y, z, h = 6, ry = 0) { const s = h / this.h; this.list.push(new THREE.Matrix4().compose(new THREE.Vector3(x, y - this.y0 * s, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), ry), new THREE.Vector3(s, s, s))); return this; }
  build(parent) {
    if (!this.list.length) return this;
    for (const p of this.parts) { const im = new THREE.InstancedMesh(p.geo, p.mat, this.list.length); this.list.forEach((M, i) => im.setMatrixAt(i, new THREE.Matrix4().multiplyMatrices(M, p.local))); im.castShadow = im.receiveShadow = true; if (p.depth) im.customDepthMaterial = p.depth; im.computeBoundingSphere(); parent.add(im); }
    return this;
  }
}
function impostor(renderer, root) {
  root.updateMatrixWorld(true);
  const bb = new THREE.Box3(); root.traverse((o) => { if (o.isMesh && o.visible) bb.expandByObject(o); });
  const sz = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
  const w = Math.max(sz.x, sz.z) * 1.02, h = sz.y * 1.02, RW = 512, RH = Math.round(512 * h / w / 4) * 4;
  const sc = new THREE.Scene(), clone = root.clone(true);
  clone.traverse((o) => { if (!o.isMesh) return; const a = [].concat(o.material).map((m) => new THREE.MeshLambertMaterial({ map: m.map, color: m.color, alphaTest: m.map ? 0.4 : 0, side: THREE.DoubleSide })); o.material = a.length === 1 ? a[0] : a; });
  sc.add(clone); sc.add(new THREE.HemisphereLight(0xffffff, 0x4a4a3a, 1.9));
  const dl = new THREE.DirectionalLight(0xffffff, 1.6); dl.position.set(0.3, 1, 0.6); sc.add(dl);
  const cam = new THREE.OrthographicCamera(-w / 2, w / 2, h / 2, -h / 2, -100, 100); cam.position.set(c.x, c.y, c.z + 50); cam.lookAt(c);
  const rt = new THREE.WebGLRenderTarget(RW, RH, { samples: 4, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  renderer.setRenderTarget(rt); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(sc, cam); renderer.setRenderTarget(null);
  const g = mergeGeometries([new THREE.PlaneGeometry(w, h).translate(0, h / 2, 0), new THREE.PlaneGeometry(w, h).translate(0, h / 2, 0).rotateY(Math.PI / 2)]);
  const nn = g.attributes.normal; for (let i = 0; i < nn.count; i++) nn.setXYZ(i, 0, 1, 0);
  const mat = new THREE.MeshStandardMaterial({ map: rt.texture, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.92, metalness: 0 });
  mat.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <normal_fragment_begin>", "#include <normal_fragment_begin>\n normal = normalize(vNormal);"); };
  mat.customProgramCacheKey = () => "card";
  sway(mat, { y0: 0, h, amp: 0.014, flutter: 0.0028, power: 2 });
  return { geo: g, mat, h: sz.y };
}
// many far trees: scatter(parent, "mango", [[x,y,z,h]...])
export function farTrees(parent, name, list, tint = null) {
  if (!list.length) return;
  const imp = IMP[name]; let mat = imp.mat; if (tint) { mat = imp.mat.clone(); mat.color.set(tint); mat.onBeforeCompile = imp.mat.onBeforeCompile; mat.customProgramCacheKey = imp.mat.customProgramCacheKey; }
  const im = new THREE.InstancedMesh(imp.geo, mat, list.length);
  list.forEach(([x, y, z, h], i) => { const s = h / imp.h; im.setMatrixAt(i, new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), rnd(i, 4) * 3), new THREE.Vector3(s, s, s))); });
  im.computeBoundingSphere(); parent.add(im);
}
export function palms(parent, list) { const a = new Inst("palm"), b = new Inst("palmBent"); list.forEach(([x, y, z, h], i) => (i % 3 === 2 ? b : a).add(x, y, z, h ?? 9 + rnd(i, 2) * 4, rnd(i, 3) * 6.28)); a.build(parent); b.build(parent); }

// ------------------------------------------------------------------ buildings
const WALLS = ["#f4e3c2", "#e9b98a", "#d98c6a", "#f2d27a", "#a8c8b8", "#e7ddd0", "#c9a2c4"];
export function house(parent, x, y, z, ry, { w = 7, h = 3.4, d = 5, i = 0, thatch = rnd(i, 7) < 0.45 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g);
  const wall = pbr("clay_plaster", 2, WALLS[i % WALLS.length], 0.92), trim = flat("#8d2b22"), white = flat("#fbf4e4"), wood = pbr("rough_wood", 1, "#8a5a34", 0.85);
  box(w, h, d, wall, 0, h / 2, 0, g);
  box(w + 0.3, 0.45, d + 0.3, trim, 0, 0.22, 0, g);
  box(w + 0.2, 0.18, d + 0.2, white, 0, h - 0.1, 0, g);
  if (thatch) {
    const roof = pbr("thatch_roof_angled", [3, 2], "#e0b86a", 1);
    const shape = new THREE.Shape(); shape.moveTo(-d / 2 - 0.8, 0); shape.lineTo(0, 2.1); shape.lineTo(d / 2 + 0.8, 0); shape.closePath();
    const eg = new THREE.ExtrudeGeometry(shape, { depth: w + 0.9, bevelEnabled: false }); eg.rotateY(Math.PI / 2); eg.translate(-(w + 0.9) / 2, 0, 0);
    mesh(eg, roof, 0, h, 0, g);
  } else { box(w + 0.7, 0.3, d + 0.7, flat("#b1492f"), 0, h + 0.15, 0, g); box(w + 0.5, 0.55, 0.25, wall, 0, h + 0.55, d / 2 + 0.2, g); for (let k = -3; k <= 3; k++) box(0.35, 0.28, 0.3, white, (k * w) / 7.4, h + 0.95, d / 2 + 0.2, g); }
  box(1.3, 2.2, 0.12, wood, 0, 1.1, d / 2 + 0.03, g);
  box(1.7, 0.18, 0.16, white, 0, 2.32, d / 2 + 0.05, g);
  for (const sx of [-w * 0.3, w * 0.3]) { box(1.0, 0.9, 0.1, flat("#3b2a22"), sx, 1.8, d / 2 + 0.02, g); box(1.2, 0.12, 0.18, trim, sx, 1.3, d / 2 + 0.06, g); box(0.07, 0.9, 0.12, wood, sx, 1.8, d / 2 + 0.07, g); }
  // veranda
  box(w, 0.35, 1.5, flat("#b9744a"), 0, 0.17, d / 2 + 0.75, g);
  for (const sx of [-w / 2 + 0.3, -w / 6, w / 6, w / 2 - 0.3]) cyl(0.11, 0.14, 2.4, wood, sx, 1.55, d / 2 + 1.35, g);
  box(w + 0.4, 0.14, 1.9, pbr("thatch_roof_angled", [4, 1], thatch ? "#d8a95c" : "#b86a45", 1), 0, 2.85, d / 2 + 0.85, g, { rx: 0.16 });
  return g;
}
export function tent(parent, x, y, z, r = 3, color = "#c8342c") {
  const c = document.createElement("canvas"); c.width = 512; c.height = 64; const q = c.getContext("2d");
  const canvas_ = new THREE.Color(color).lerp(new THREE.Color("#a88a5c"), 0.72);
  for (let i = 0; i < 16; i++) { q.fillStyle = (i % 2 ? canvas_ : canvas_.clone().multiplyScalar(0.86)).getStyle(); q.fillRect(i * 32, 0, 32, 64); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.95, side: THREE.DoubleSide });
  const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g);
  mesh(new THREE.CylinderGeometry(r, r * 1.05, r * 0.7, 16, 1, true, 0.5, Math.PI * 2 - 1), m, 0, r * 0.35, 0, g);
  mesh(new THREE.ConeGeometry(r * 1.18, r * 0.95, 16, 1, true), m, 0, r * 0.7 + r * 0.47, 0, g);
  cyl(0.06, 0.06, r * 0.7, pbr("rough_wood", 1, "#6a4020"), 0, r * 1.65 + r * 0.3, 0, g);
  flag(g, 0, r * 2.2, 0, color, r * 0.5);
  return g;
}
const flags = [];
export function flag(parent, x, y, z, color = "#f5731f", size = 1.2) {
  const geo = new THREE.PlaneGeometry(size * 1.7, size, 12, 4).translate(size * 0.85, 0, 0);
  const m = new THREE.MeshStandardMaterial({ color, side: THREE.DoubleSide, roughness: 0.8 });
  m.onBeforeCompile = (s) => { s.uniforms.uTime = TIME; s.uniforms.uWind = WIND; s.vertexShader = "uniform float uTime, uWind;\n" + s.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
    float k = position.x / ${(size * 1.7).toFixed(2)}; transformed.y *= 1.0 - k * 0.75; float fp = modelMatrix[3].x * 0.7 + modelMatrix[3].z * 0.9;\n    transformed.z += (sin(position.x * 3.0 - uTime * 6.0 + fp) * ${(size * 0.16).toFixed(3)} + sin(position.x * 7.0 - uTime * 9.5 + fp * 2.0) * ${(size * 0.05).toFixed(3)}) * k * uWind;\n    transformed.y += sin(position.x * 2.2 - uTime * 3.4 + fp) * ${(size * 0.07).toFixed(3)} * k * uWind;`); };
  m.customProgramCacheKey = () => "flag" + size.toFixed(2);
  const f = mesh(geo, m, x, y, z, parent); flags.push(f);
  return f;
}
export function flagPole(parent, x, y, z, h = 6, color = "#f5731f", size = 1.2) { cyl(0.07, 0.09, h, pbr("rough_wood", 1, "#7a4b26"), x, y + h / 2, z, parent); flag(parent, x, y + h - size / 2, z, color, size); }

// ------------------------------------------------------------------ light sprites
let softTex = null;
function softTexture() { // neutral puff for dust and smoke: colour comes from the particle colour
  if (softTex) return softTex;
  const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d");
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, "rgba(255,255,255,0.9)"); r.addColorStop(0.55, "rgba(255,255,255,0.35)"); r.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  softTex = new THREE.CanvasTexture(c); softTex.colorSpace = THREE.SRGBColorSpace; return softTex;
}
let glowTex = null;
export function glowTexture() {
  if (glowTex) return glowTex;
  const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d");
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.2, "rgba(255,230,170,0.85)"); r.addColorStop(0.55, "rgba(255,170,60,0.22)"); r.addColorStop(1, "rgba(255,150,40,0)");
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  glowTex = new THREE.CanvasTexture(c); glowTex.colorSpace = THREE.SRGBColorSpace; return glowTex;
}
export function glow(parent, x, y, z, s = 1, color = "#ffffff", opacity = 1) {
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), color, blending: THREE.AdditiveBlending, depthWrite: false, opacity, fog: false }));
  sp.position.set(x, y, z); sp.scale.setScalar(s); parent.add(sp); return sp;
}
// diya / torch: returns update(t)
export function lamp(parent, x, y, z, { s = 1, light = false, power = 14, seed = 1 } = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g);
  cyl(0.16 * s, 0.08 * s, 0.1 * s, gold(), 0, 0.05 * s, 0, g);
  const flame = mesh(new THREE.ConeGeometry(0.055 * s, 0.22 * s, 8), new THREE.MeshBasicMaterial({ color: "#ffd25a" }), 0, 0.22 * s, 0, g, { cast: false });
  const halo = glow(g, 0, 0.22 * s, 0, 1.1 * s, "#ffb050", 0.9);
  const pl = light ? new THREE.PointLight("#ffa44a", power, 14, 1.8) : null; if (pl) { pl.position.set(0, 0.5 * s, 0); g.add(pl); }
  g.userData.tick = (t) => { const f = 1 + 0.13 * Math.sin(t * 13 + seed) + 0.09 * Math.sin(t * 29 + seed * 3); flame.scale.set(1, f, 1); halo.scale.setScalar(1.1 * s * (0.92 + 0.12 * f)); if (pl) pl.intensity = power * (0.8 + 0.25 * f); };
  g.userData.tick(0);
  return g;
}

// ------------------------------------------------------------------ particles: petals, dust, embers (deterministic in t)
export function particles(parent, n, { color = ["#ffb11f", "#ff7a1f", "#ffd84a"], size = 0.07, box: b = [6, 3, 6], at = [0, 0, 0], speed = [0, -0.5, 0], swirl = 0.4, shape = "petal", opacity = 1, additive = false } = {}) {
  const geo = shape === "petal" ? new THREE.CircleGeometry(size, 5) : new THREE.PlaneGeometry(size * 2, size * 2);
  const mat = shape === "dust" || shape === "ember"
    ? new THREE.MeshBasicMaterial({ map: shape === "dust" ? softTexture() : glowTexture(), transparent: true, depthWrite: false, opacity, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending })
    : new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.7, transparent: opacity < 1, opacity });
  const im = new THREE.InstancedMesh(geo, mat, n); im.frustumCulled = false; parent.add(im);
  const col = new THREE.Color(), cols = [].concat(color);
  for (let i = 0; i < n; i++) im.setColorAt(i, col.set(cols[i % cols.length]));
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3();
  const wrap = (v, size2) => ((v % size2) + size2) % size2;
  im.userData.tick = (t, camera) => {
    for (let i = 0; i < n; i++) {
      const x = wrap(rnd(i, 1) * b[0] + speed[0] * t + Math.sin(t * 1.7 + i) * swirl, b[0]) - b[0] / 2;
      const y = wrap(rnd(i, 2) * b[1] + speed[1] * t * (0.7 + 0.6 * rnd(i, 5)), b[1]);
      const z = wrap(rnd(i, 3) * b[2] + speed[2] * t + Math.cos(t * 1.3 + i * 2) * swirl, b[2]) - b[2] / 2;
      p.set(at[0] + x, at[1] + y, at[2] + z);
      if ((shape === "dust" || shape === "ember") && camera) q.copy(camera.quaternion); else q.setFromEuler(e.set(t * 2 + i, i * 1.3 + t, i));
      let k = shape === "dust" ? 1 + rnd(i, 6) * 2 : 0.7 + 0.6 * rnd(i, 6);
      // petals right in front of the lens read as big flat blocks: shrink them away
      if (shape === "petal" && camera) k *= Math.max(0, Math.min(1, (camera.position.distanceTo(p) - size * 24) / (size * 30)));
      im.setMatrixAt(i, M.compose(p, q, s.setScalar(k)));
    }
    im.instanceMatrix.needsUpdate = true;
  };
  im.userData.tick(0);
  return im;
}
