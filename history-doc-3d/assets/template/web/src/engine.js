// Film engine: one renderer, lazy-built sets and shots, deterministic renderAt(t), 2D overlays composited on top.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { loadAll, makeSky, PRESETS, TIME, WIND, NIGHT, SHADE, SUN, ENV, clamp, smooth } from "./world/kit.js";
import { Actor, Crowd, LIPS, lipAt } from "./cast/actor.js";
import { overlay } from "./overlay.js";

// finishing grade (after tone mapping, in display space): warm or cool gain, vibrance, soft contrast, vignette, dither
const GRADE = {
  uniforms: { tDiffuse: { value: null }, uGain: { value: new THREE.Vector3(1, 1, 1) }, uSat: { value: 1.12 }, uVib: { value: 0.14 }, uCon: { value: 1.06 }, uVig: { value: 0.2 }, uGam: { value: 1 } },
  vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec3 uGain; uniform float uSat, uVib, uCon, uVig, uGam; varying vec2 vUv;
    void main(){ vec4 c = texture2D(tDiffuse, vUv); c.rgb = pow(max(c.rgb, 0.0), vec3(uGam)); c.rgb *= uGain; float l = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));
      float sat = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
      c.rgb = mix(vec3(l), c.rgb, uSat + uVib * (1.0 - clamp(sat * 1.6, 0.0, 1.0))); c.rgb = (c.rgb - 0.5) * uCon + 0.5; c.rgb = max(c.rgb - 0.012, 0.0) * 1.012;
      vec2 d = vUv - 0.5; c.rgb *= 1.0 - uVig * smoothstep(0.25, 0.75, dot(d, d) * 2.0);
      c.rgb += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0; gl_FragColor = c; }`,
};
// per-preset finish: [gain r, g, b], bloom strength, bloom threshold
const FINISH = {
  day: [[1.025, 1.005, 0.975], 0.16, 0.97], dawn: [[1.035, 1.0, 0.965], 0.2, 0.95], dusk: [[1.04, 0.995, 0.97], 0.26, 0.93],
  night: [[0.965, 0.99, 1.05], 0.38, 0.86], interior: [[1.025, 1.0, 0.975], 0.18, 0.95], map: [[1.01, 1.0, 0.99], 0.12, 0.97],
};

export async function createFilm({ width = 1920, height = 1080, setBuilders, shotDefs, timeline, lips }) {
  Object.assign(LIPS, lips);
  const gl = document.createElement("canvas");
  const renderer = new THREE.WebGLRenderer({ canvas: gl, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(1); renderer.setSize(width, height, false);
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  await loadAll(renderer);
  const sample = timeline.over.map((o) => o.text || "").join("").slice(0, 200) || "a";
  await Promise.all([document.fonts.load('600 40px "Noto Sans Oriya"', sample), document.fonts.load('600 40px "Noto Sans Devanagari"', sample), document.fonts.ready]);

  const out = document.createElement("canvas"); out.width = width; out.height = height; out.id = "out";
  const g2 = out.getContext("2d");

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, width / height, 0.1, 2500);
  camera.layers.enable(1);
  const sky = makeSky(); scene.add(sky);
  const sun = new THREE.DirectionalLight("#fff", 3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.04; scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight("#fff", "#444", 1); scene.add(hemi);
  const fill = new THREE.DirectionalLight("#fff", 0.8); scene.add(fill, fill.target);
  scene.fog = new THREE.Fog("#fff", 100, 800);
  scene.environment = ENV.map;

  const target = new THREE.WebGLRenderTarget(width, height, { samples: 4, type: THREE.HalfFloatType });
  const composer = new EffectComposer(renderer, target);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(width / 2, height / 2), 0.16, 0.4, 0.97); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const grade = new ShaderPass(GRADE); composer.addPass(grade);

  // ---------------------------------------------------------------- sets and shots
  const sets = new Map(), shots = new Map();
  const tickables = (root) => { const a = []; root.traverse((o) => { if (o.userData.tick) a.push(o); }); return a.sort((x, y) => (y.userData.early ? 1 : 0) - (x.userData.early ? 1 : 0)); };
  function getSet(name) {
    if (!sets.has(name)) {
      const b = setBuilders[name]; if (!b) throw new Error("no set " + name);
      const s = b(); s.name = name; s.root.visible = false; scene.add(s.root); s.ticks = tickables(s.root); sets.set(name, s);
    }
    return sets.get(name);
  }
  function getShot(sh) {
    if (shots.has(sh.id)) return shots.get(sh.id);
    const def = shotDefs[sh.id]; if (!def) throw new Error("no shot staging for " + sh.id);
    const set = getSet(def.set);
    const root = new THREE.Group(); scene.add(root); root.visible = false;
    const actors = [], crowds = [];
    const item = sh.id.split("_")[0], mates = timeline.shots.filter((x) => x.id.split("_")[0] === item);
    const ctx = {
      // time window of the whole scene item this shot belongs to (for motion that runs across its sub-shots)
      item: { t0: mates[0].t0, t1: mates[mates.length - 1].t1 },
      set, root, camera, dur: sh.t1 - sh.t0, shot: sh,
      actor(id, o) { const a = new Actor(id, o); root.add(a.group); actors.push(a); return a; },
      crowd(kind, members, o) { const c = new Crowd(kind, members, o); root.add(c.mesh); crowds.push(c); return c; },
      add(obj) { root.add(obj); return obj; },
      // lip-sync for a spoken line or narration beat id, at absolute film time t
      lip(lineId, t) { const l = timeline.audio.find((a) => a.id === lineId); return l ? lipAt(lineId, t - l.t) : null; },
      // time (shot-local seconds) at which fraction f of the shot has passed
      at: (f) => f * (sh.t1 - sh.t0),
    };
    const built = def.build(ctx);
    const o = { def, set, root, actors, crowds, ...built, ticks: tickables(root) };
    shots.set(sh.id, o);
    return o;
  }
  function prune(i) {
    const keep = new Set(timeline.shots.slice(Math.max(0, i - 1), i + 3).map((s) => s.id));
    for (const [id, o] of shots) {
      if (keep.has(id)) continue;
      scene.remove(o.root);
      o.root.traverse((m) => { if (m.isInstancedMesh) m.dispose(); });
      for (const a of o.actors) { a.tex.dispose(); a.mat.dispose(); a.card.geometry.dispose(); a.card.customDepthMaterial.dispose(); }
      for (const c of o.crowds) { c.mesh.geometry.dispose(); c.mat.dispose(); }
      shots.delete(id);
    }
  }

  // ---------------------------------------------------------------- camera: monotone-ish spline through keys [u, pos, target, fov]
  const v = (a) => new THREE.Vector3(a[0], a[1], a[2]);
  function cameraAt(keys, u) {
    const e = u + (u * u * (3 - 2 * u) - u) * 0.45; // gentle ease: still moving at both ends
    let i = 0; while (i < keys.length - 2 && e > keys[i + 1][0]) i++;
    const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
    const k = clamp((e - a[0]) / Math.max(1e-5, b[0] - a[0]));
    const p0 = keys[Math.max(0, i - 1)], p3 = keys[Math.min(keys.length - 1, i + 2)];
    const cr = (j, c) => { const x0 = p0[j][c], x1 = a[j][c], x2 = b[j][c], x3 = p3[j][c]; if (keys.length < 3) return x1 + (x2 - x1) * k; const m1 = (x2 - x0) / 2 * 0.8, m2 = (x3 - x1) / 2 * 0.8, k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * x1 + (k3 - 2 * k2 + k) * m1 + (-2 * k3 + 3 * k2) * x2 + (k3 - k2) * m2; };
    camera.position.set(cr(1, 0), cr(1, 1), cr(1, 2));
    camera.lookAt(cr(2, 0), cr(2, 1), cr(2, 2));
    const fov = (a[3] ?? 38) + ((b[3] ?? a[3] ?? 38) - (a[3] ?? 38)) * k;
    if (Math.abs(camera.fov - fov) > 1e-3) { camera.fov = fov; camera.updateProjectionMatrix(); }
    return v([cr(2, 0), cr(2, 1), cr(2, 2)]);
  }

  const presetOf = (name, def, set) => ({ ...PRESETS[name], ...(set.preset_override || {}), ...(def.light || {}) });
  function applyPreset(name, p, def, set, focus) {
    const U = sky.material.uniforms;
    U.uZen.value.set(p.zenith); U.uHor.value.set(p.horizon); U.uGnd.value.set(p.ground); U.uDisc.value.set(p.disc);
    const dir = new THREE.Vector3(...p.dir).normalize();
    U.uSun.value.set(...(def.sunSky || set.sunSkyNow || set.sunSky || p.dir)).normalize(); SUN.dir.value.copy(U.uSun.value); SUN.color.value.set(p.sun); U.uClouds.value = p.clouds; U.uStars.value = p.stars;
    sun.color.set(p.sun); sun.intensity = p.sunI; hemi.color.set(p.hemiS); hemi.groundColor.set(p.hemiG); hemi.intensity = p.hemiI;
    scene.fog.color.set(p.fog); scene.fog.near = def.fogNear ?? set.fogNear ?? p.near; scene.fog.far = def.fogFar ?? set.fogFar ?? p.far;
    scene.environmentIntensity = p.env; renderer.toneMappingExposure = p.exposure;
    const size = def.shadowSize ?? set.shadowSize ?? 30;
    const c = sun.shadow.camera; if (c.right !== size) { c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = size * 8; c.updateProjectionMatrix(); }
    sun.target.position.copy(focus); sun.position.copy(focus).addScaledVector(dir, size * 3);
    fill.color.set(p.fill || "#ffe9d2"); fill.intensity = def.fillI ?? set.fillI ?? p.fillI ?? 0.7; fill.target.position.copy(focus); fill.position.copy(camera.position); fill.position.y += camera.position.distanceTo(focus) * 0.45;
    const [gain, strength, threshold] = FINISH[p.finish || name] || FINISH.day;
    // night scenes are watched on phones: lift the shadows so figures and water stay readable
    grade.uniforms.uGam.value = 1 - 0.17 * Math.max(NIGHT.value, name === "night" ? 1 : name === "interior" ? 0.4 : 0);
    grade.uniforms.uGain.value.set(...gain); bloom.strength = def.bloom ?? set.bloom ?? strength; bloom.threshold = threshold;
  }

  function renderAt(t) {
    t = clamp(t, 0, timeline.dur - 1e-3);
    let i = timeline.shots.findIndex((s) => t < s.t1); if (i < 0) i = timeline.shots.length - 1;
    const sh = timeline.shots[i];
    const o = getShot(sh);
    for (const s of sets.values()) s.root.visible = s === o.set;
    for (const s of shots.values()) s.root.visible = s === o;
    const lt = t - sh.t0, u = clamp(lt / (sh.t1 - sh.t0));
    TIME.value = t;
    const keys = typeof o.cam === "function" ? o.cam(u, lt) : o.cam;
    const focus = cameraAt(keys, u);
    camera.updateMatrixWorld();
    sky.position.copy(camera.position);
    WIND.value = o.set.wind ?? 1;
    o.set.reset?.();
    o.set.tick?.(t, lt);
    for (const c of o.crowds) if (!c.hasMove) c.update(t);
    o.run?.(u, lt, t);
    // the light of this frame is known only after run() (a set control may have changed it); effects need it before they tick
    const name = o.def.preset || o.set.preset || "day", p = presetOf(name, o.def, o.set);
    NIGHT.value = smooth(0.2, 0.8, p.stars);
    SHADE.value = o.set.cloudShade ?? (p.clouds > 0 ? 0.24 * (1 - NIGHT.value) : 0);
    for (const m of o.set.ticks) m.userData.tick(t, camera);
    for (const m of o.ticks) m.userData.tick(t, camera);
    applyPreset(name, p, o.def, o.set, o.def.focus ? v(o.def.focus) : focus);
    scene.updateMatrixWorld();
    for (const a of o.actors) a.face(camera, o.def.tint || p.tint);
    for (const a of o.set.actors || []) a.face(camera, o.def.tint || p.tint);
    for (const c of [...o.crowds, ...(o.set.crowds || [])]) { const u2 = c.mat.uniforms.uTint.value.set(o.def.tint || p.tint); if (c.ink) u2.lerp(new THREE.Color("#ffffff"), 0.75); }
    composer.render();
    // a shot may return blur(u, lt) in pixels at 1920 wide: seeing through failing eyes
    const soft = o.blur ? (o.blur(u, lt) * width) / 1920 : 0;
    if (soft > 0.2) { g2.filter = `blur(${soft.toFixed(2)}px)`; g2.drawImage(gl, -2 * soft, -2 * soft, width + 4 * soft, height + 4 * soft); g2.filter = "none"; }
    else g2.drawImage(gl, 0, 0, width, height);
    overlay(g2, width, height, t, timeline);
    prune(i);
    return sh.id;
  }

  return { canvas: out, renderAt, dur: timeline.dur, camera, scene, getShot, ctx2d: g2 };
}
