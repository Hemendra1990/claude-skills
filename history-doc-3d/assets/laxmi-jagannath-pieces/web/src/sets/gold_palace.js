// gold_palace: Lakshmi's golden palace (poem v.221-296): walls of gold set with coloured stones and pearls at the joints, red coral pillars.
// Everything is built along one axis. Camera usually looks toward -z. Floors: ground y=0, plinth (gate, hearth court, verandas) y=0.6, hall / kitchen / chamber y=0.9.
//   x: palace |x| < 10.     z:  +5.7 steps up from the forecourt, +3.4 gate wall (arch |x| < 1.9, 1.0 thick), court +2.9 .. -5.6,
//   hall -5.6 .. -12.4 (one step up from the court), back wall -12.7 with: carved screen x -7..-2.4, kitchen door x -1.9..-0.3, chamber door x 4.2..6.2,
//   kitchen x -10..-0.2 and chamber x 0.2..10, both z -13 .. -20.3.
//   shine(k)  0..1 a band of light runs up every gold wall (-1 off).   hearth: clay hearth in the court, pots are put on it by the shot.
//   anchors.floor = court floor; height(x, z) = floor top at that spot.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { terrain, mesh, cyl, pbr, flat, lamp, glow, palms, rnd, smooth, clamp } from "../world/kit.js";
import { control, cloth, motes, swing, diyas, pennants } from "../world/alive.js";
import { scatterTrees } from "./common.js";

export const GP = { COURT: 0.6, HALL: 0.9, W: 10, ZG: 3.4, ZH: -5.6, ZB: -12.7, ZE: -20.3, roof: 4.6, hearth: { x: -0.6, z: -2.4, w: 3.6, d: 0.9, h: 0.32 }, screen: { x0: -7.0, x1: -2.4, y0: 0.5, y1: 3.4 }, kitchenDoor: [-1.9, -0.3], chamberDoor: [4.2, 6.2] };
const { COURT, HALL, W, ZG, ZH, ZB, ZE } = GP;

export const floorAt = (x, z) => {
  if (Math.abs(x) > W + 0.6 || z > 5.8 || z < ZE) return 0;
  if (z > 5.3) return 0.2; if (z > 4.7) return 0.4;
  return z < ZH ? HALL : COURT;
};

export function gold_palace() {
  const root = new THREE.Group();
  const batches = new Map();
  const B = (mat, geo, x, y, z, ry = 0, rx = 0, rz = 0) => {
    if (ry) geo.rotateY(ry); if (rx) geo.rotateX(rx); if (rz) geo.rotateZ(rz); geo.translate(x, y, z);
    if (!batches.has(mat)) batches.set(mat, []); batches.get(mat).push(geo);
  };
  const bx = (mat, w, h, d, x, y, z, ry, rx, rz) => B(mat, new THREE.BoxGeometry(w, h, d), x, y, z, ry, rx, rz);
  const cy = (mat, r0, r1, h, x, y, z, seg = 14) => B(mat, new THREE.CylinderGeometry(r0, r1, h, seg), x, y, z);

  // ------------------------------------------------------------ materials: gold that glows, coral that shines
  const wallMat = new THREE.MeshStandardMaterial({ color: "#f8d156", metalness: 0.55, roughness: 0.4, emissive: "#6a4c12", emissiveIntensity: 0.38, envMapIntensity: 1.0 });
  const shine = { value: -1 };
  wallMat.onBeforeCompile = (s) => {
    s.uniforms.uShine = shine;
    s.vertexShader = "varying float vSY; varying vec3 vWP; varying vec3 vWN;\n" + s.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\n vec4 wpp = modelMatrix * vec4(transformed, 1.0); vSY = wpp.y; vWP = wpp.xyz; vWN = normalize(mat3(modelMatrix) * objectNormal);");
    s.fragmentShader = "varying float vSY; varying vec3 vWP; varying vec3 vWN; uniform float uShine;\n" + s.fragmentShader
      .replace("#include <color_fragment>", `#include <color_fragment>
      { vec2 q = abs(vWN.z) > 0.5 ? vWP.xy : vWP.zy; q *= 3.2; vec2 f = fract(q) - 0.5; float d = abs(f.x) + abs(f.y);
        float br = smoothstep(0.50, 0.44, d) * 0.1 + smoothstep(0.16, 0.0, abs(d - 0.34)) * 0.12 - smoothstep(0.1, 0.0, d) * 0.08;
        diffuseColor.rgb *= 0.9 + br; }`)
      .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
      { float bd = (vSY - (uShine * 11.0 - 1.5)) / 0.95; totalEmissiveRadiance += step(-0.5, uShine) * vec3(1.0, 0.8, 0.34) * exp(-bd * bd) * 1.5; }`);
  };
  wallMat.customProgramCacheKey = () => "goldwall2";
  const trim = pbr(null, 1, "#ffd860", 0.28, { metalness: 0.78, emissive: "#5a4210", emissiveIntensity: 0.28, envMapIntensity: 1.1 });
  const coral = pbr(null, 1, "#e0343a", 0.33, { metalness: 0.08, emissive: "#5a0810", emissiveIntensity: 0.3, envMapIntensity: 0.9 });
  const blue = pbr(null, 1, "#1f4cb0", 0.35, { emissive: "#081c52", emissiveIntensity: 0.32, envMapIntensity: 0.9 });
  const deep = pbr(null, 1, "#8c1a2a", 0.55, { emissive: "#34040a", emissiveIntensity: 0.25 });

  // floor tile texture: warm gold stone, ivory and deep gold, red grout
  const tileTex = (() => {
    const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d");
    for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) { g.fillStyle = (x + y) % 2 ? "#e6c06a" : "#f7e4b0"; g.fillRect(x * 128, y * 128, 128, 128); }
    for (let i = 0; i < 2200; i++) { g.fillStyle = `rgba(120,60,10,${rnd(i, 1) * 0.07})`; g.fillRect(rnd(i, 2) * 256, rnd(i, 3) * 256, 2 + rnd(i, 4) * 3, 2); }
    g.strokeStyle = "#a8481e"; g.lineWidth = 3; g.strokeRect(1.5, 1.5, 253, 253); g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 256); g.moveTo(0, 128); g.lineTo(256, 128); g.stroke();
    for (const [cx, cy_] of [[64, 64], [192, 192]]) { g.strokeStyle = "rgba(190,50,40,0.55)"; g.lineWidth = 3; g.beginPath(); g.arc(cx, cy_, 34, 0, 7); g.stroke(); g.beginPath(); g.arc(cx, cy_, 20, 0, 7); g.stroke(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
  })();
  const floorMat = (w, d) => { const t = tileTex.clone(); t.needsUpdate = true; t.repeat.set(w / 2, d / 2); return new THREE.MeshStandardMaterial({ map: t, roughness: 0.34, metalness: 0.2, emissive: "#3a2a10", emissiveIntensity: 0.22, envMapIntensity: 0.9 }); };

  // gems and pearls (instanced)
  const gems = { ruby: [], sapphire: [], emerald: [], pearl: [] };
  const gem = (kind, x, y, z, s = 1) => gems[kind].push([x, y, z, s]);

  // ------------------------------------------------------------ ground, forecourt, plinth
  root.add(terrain({ w: 500, d: 500, sx: 90, sz: 90, height: (x, z) => -0.12, paint: (x, z) => ({ grass: smooth(14, 40, Math.hypot(x, z - 8)) * 0.85, dirt: 0.25 }) }));
  mesh(new THREE.BoxGeometry(46, 0.2, 30), pbr("large_sandstone_blocks", [8, 5], "#ffdcae", 0.95, { boost: 2.2 }), 0, -0.1, 19.0, root, { cast: false });
  // plinth (front edge z 4.7) and the two steps up to it
  const plinth = pbr("large_sandstone_blocks", [10, 1], "#ffdcae", 0.9, { boost: 2.1 });
  mesh(new THREE.BoxGeometry(2 * W + 1.2, COURT - 0.12, 25.6), plinth, 0, (COURT - 0.12) / 2, -8.1, root);
  bx(coral, 2 * W + 1.3, 0.14, 0.12, 0, 0.3, 4.72); bx(trim, 2 * W + 1.3, 0.05, 0.14, 0, 0.5, 4.72);
  const steps = pbr("large_sandstone_blocks", [2, 1], "#ffdcae", 0.9, { boost: 2.1 });
  mesh(new THREE.BoxGeometry(6.4, 0.4, 0.6), steps, 0, 0.2, 5.0, root); mesh(new THREE.BoxGeometry(6.8, 0.2, 0.6), steps, 0, 0.1, 5.5, root);
  for (const [w, y, z] of [[6.4, 0.4, 5.3], [6.8, 0.2, 5.8]]) bx(trim, w, 0.04, 0.05, 0, y + 0.01, z);

  // ------------------------------------------------------------ floors (court floor top y 0.6, hall floor top y 0.9 with a 0.3 riser)
  const slab = (w, d, x, top, z, t = 0.2) => mesh(new THREE.BoxGeometry(w, t, d), floorMat(w, d), x, top - t / 2, z, root, { cast: false });
  slab(2 * W + 1.2, 4.7 - ZH, 0, COURT, (4.7 + ZH) / 2);
  slab(2 * W + 1.2, ZH - ZE, 0, HALL, (ZH + ZE) / 2, 0.5);
  bx(trim, 2 * W, 0.05, 0.08, 0, HALL + 0.005, ZH + 0.04);
  // medallion in the middle of the court
  const med = (() => {
    const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d"); g.translate(256, 256);
    const ring = (n, r0, r1, col) => { for (let i = 0; i < n; i++) { g.save(); g.rotate((i / n) * 6.2832); g.fillStyle = col(i); g.beginPath(); g.moveTo(0, -r0); g.quadraticCurveTo(r1 * 0.34, -(r0 + r1) / 2, 0, -r1); g.quadraticCurveTo(-r1 * 0.34, -(r0 + r1) / 2, 0, -r0); g.fill(); g.strokeStyle = "#5a1a08"; g.lineWidth = 3; g.stroke(); g.restore(); } };
    g.fillStyle = "#fff0c8"; g.beginPath(); g.arc(0, 0, 250, 0, 7); g.fill(); g.strokeStyle = "#9c1f1a"; g.lineWidth = 10; g.stroke();
    ring(16, 120, 240, (i) => (i % 2 ? "#e2402c" : "#ffb52e")); ring(12, 60, 170, (i) => (i % 2 ? "#fff6dc" : "#2f9a62")); ring(8, 10, 90, (i) => (i % 2 ? "#ff6f9a" : "#ffd23b"));
    g.fillStyle = "#9c1f1a"; g.beginPath(); g.arc(0, 0, 22, 0, 7); g.fill();
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
  })();
  mesh(new THREE.CircleGeometry(1.9, 48), new THREE.MeshStandardMaterial({ map: med, transparent: true, alphaTest: 0.2, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 0, COURT + 0.006, 0.6, root, { rx: -Math.PI / 2, cast: false });

  // ------------------------------------------------------------ gold walls with panels, stones and pearls
  // a gold-plated wall: face(axis) panels on one or both faces. long = extent along the wall, c = wall centre on that axis
  function goldWall({ axis, a0, a1, c, thick, y0, y1, faces = [1, -1], dado = 0.5, cornice = 0.55, gap = 1.7 }) {
    const L = a1 - a0, a = (a0 + a1) / 2, h = y1 - y0;
    if (axis === "z") bx(wallMat, L, h, thick, a, y0 + h / 2, c); else bx(wallMat, thick, h, L, c, y0 + h / 2, a);
    for (const sgn of faces) {
      const fc = c + sgn * (thick / 2 + 0.025);
      const put = (mat, along, hh, dd, aa, yy) => (axis === "z" ? bx(mat, along, hh, dd, aa, yy, fc) : bx(mat, dd, hh, along, fc, yy, aa));
      put(blue, L, dado, 0.07, a, y0 + dado / 2); put(trim, L, 0.07, 0.1, a, y0 + dado + 0.03);
      put(trim, L, 0.1, 0.1, a, y1 - cornice - 0.04); put(deep, L, cornice - 0.12, 0.08, a, y1 - cornice / 2 - 0.02); put(trim, L, 0.1, 0.14, a, y1 - 0.05);
      const n = Math.max(1, Math.round(L / gap)), pw = L / n, ya = y0 + dado + 0.18, yb = y1 - cornice - 0.2, ph = yb - ya;
      for (let i = 0; i < n; i++) {
        const ca = a0 + (i + 0.5) * pw, fw = pw - 0.34;
        put(coral, fw, 0.07, 0.06, ca, ya); put(coral, fw, 0.07, 0.06, ca, yb); put(coral, 0.07, ph, 0.06, ca - fw / 2, (ya + yb) / 2); put(coral, 0.07, ph, 0.06, ca + fw / 2, (ya + yb) / 2);
        const g3 = (aa, yy, k, s = 1) => { const [gx, gz] = axis === "z" ? [aa, fc + sgn * 0.05] : [fc + sgn * 0.05, aa]; gem(k, gx, yy, gz, s); };
        g3(ca, (ya + yb) / 2, ["ruby", "sapphire", "emerald"][(i + (axis === "z" ? 0 : 1)) % 3], 1.5);
        for (const [dx, dy, k] of [[-fw / 2, ph / 2, "pearl"], [fw / 2, ph / 2, "pearl"], [-fw / 2, -ph / 2, "pearl"], [fw / 2, -ph / 2, "pearl"], [0, ph / 2, "pearl"], [0, -ph / 2, "pearl"]]) g3(ca + dx, (ya + yb) / 2 + dy, k, 1);
        g3(ca - fw / 4, (ya + yb) / 2, "emerald", 0.7); g3(ca + fw / 4, (ya + yb) / 2, "sapphire", 0.7);
        if (i < n - 1) for (let q = 0; q < 4; q++) g3(a0 + (i + 1) * pw, ya + (q + 0.5) * (ph / 4), "pearl", 1);
      }
    }
  }
  const wallTop = (floor) => floor + 5.5;
  // front wall with the arch
  goldWall({ axis: "z", a0: -W, a1: -1.9, c: ZG, thick: 1.0, y0: COURT, y1: wallTop(COURT) });
  goldWall({ axis: "z", a0: 1.9, a1: W, c: ZG, thick: 1.0, y0: COURT, y1: wallTop(COURT) });
  goldWall({ axis: "z", a0: -1.9, a1: 1.9, c: ZG, thick: 1.0, y0: COURT + 3.9, y1: wallTop(COURT) + 0.0, dado: 0.2, cornice: 0.2, gap: 3.9 });
  // side walls, whole length
  for (const s of [-1, 1]) goldWall({ axis: "x", a0: ZE, a1: ZG + 0.5, c: s * (W + 0.3), thick: 0.6, y0: COURT, y1: wallTop(COURT) + 0.3, gap: 2.0 });
  // rear wall
  goldWall({ axis: "z", a0: -W, a1: W, c: ZE - 0.3, thick: 0.6, y0: HALL, y1: HALL + 5.0, faces: [1], gap: 2.0 });
  // hall back wall, with the openings
  const BW = (a0, a1, y0 = HALL, y1 = HALL + 5.0) => goldWall({ axis: "z", a0, a1, c: ZB, thick: 0.6, y0, y1, gap: 1.5 });
  BW(-W, GP.screen.x0); BW(GP.screen.x1, GP.kitchenDoor[0]); BW(GP.kitchenDoor[1], GP.chamberDoor[0]); BW(GP.chamberDoor[1], W);
  BW(GP.kitchenDoor[0], GP.kitchenDoor[1], HALL + 3.1); BW(GP.chamberDoor[0], GP.chamberDoor[1], HALL + 3.3);
  BW(GP.screen.x0, GP.screen.x1, HALL + GP.screen.y1, HALL + 5.0);
  bx(wallMat, GP.screen.x1 - GP.screen.x0, GP.screen.y0, 0.6, (GP.screen.x0 + GP.screen.x1) / 2, HALL + GP.screen.y0 / 2, ZB);
  bx(coral, GP.screen.x1 - GP.screen.x0, GP.screen.y0 - 0.1, 0.07, (GP.screen.x0 + GP.screen.x1) / 2, HALL + (GP.screen.y0 - 0.1) / 2, ZB + 0.33);
  bx(coral, GP.screen.x1 - GP.screen.x0, GP.screen.y0 - 0.1, 0.07, (GP.screen.x0 + GP.screen.x1) / 2, HALL + (GP.screen.y0 - 0.1) / 2, ZB - 0.33);
  // kitchen / chamber divider and the inner walls of the hall sides
  goldWall({ axis: "x", a0: ZE, a1: ZB - 0.3, c: -0.0, thick: 0.4, y0: HALL, y1: HALL + 5.0, gap: 2.0 });
  // door frames: gold posts, coral lintel, curtain tie
  const doorFrame = (x0, x1, h) => {
    for (const x of [x0, x1]) { bx(trim, 0.16, h, 0.76, x, HALL + h / 2, ZB); }
    bx(coral, x1 - x0 + 0.3, 0.2, 0.8, (x0 + x1) / 2, HALL + h + 0.1, ZB); bx(trim, x1 - x0 + 0.4, 0.08, 0.86, (x0 + x1) / 2, HALL + h + 0.24, ZB);
  };
  doorFrame(...GP.kitchenDoor, 2.9); doorFrame(...GP.chamberDoor, 3.1);

  // ------------------------------------------------------------ coral pillars (a shot may build its own with makePillar(parent, ...))
  const pillars = [];
  function makePillar(parent, x, y0, z, h, r = 0.27, withBracket = true) {
    const g = new THREE.Group(); g.position.set(x, y0, z); parent.add(g);
    const add = (geo, mat) => { const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
    const lathe = (pts, mat) => add(new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a, b)), 20), mat);
    lathe([[0.001, 0], [r * 2.0, 0], [r * 2.1, 0.07], [r * 1.5, 0.2], [r * 1.25, 0.3], [0.001, 0.3]], trim);
    lathe([[r * 1.3, 0.28], [r * 1.02, 0.5], [r * 0.95, h * 0.35], [r * 1.0, h * 0.62], [r * 0.9, h - 0.62], [r * 1.12, h - 0.34], [r * 1.3, h - 0.3]], coral);
    for (const y of [0.52, h * 0.5, h - 0.62]) add(new THREE.TorusGeometry(r * 1.02, 0.04, 6, 18).rotateX(Math.PI / 2), trim).position.y = y;
    lathe([[r * 1.3, h - 0.3], [r * 1.7, h - 0.16], [r * 1.55, h - 0.04], [r * 1.9, h], [0.001, h]], trim);
    if (withBracket) { add(new THREE.BoxGeometry(r * 7, 0.22, r * 2.4), trim).position.y = h + 0.1; add(new THREE.BoxGeometry(r * 2.4, 0.22, r * 7), trim).position.y = h + 0.1; }
    const st = add(new THREE.OctahedronGeometry(0.1).scale(1, 1.35, 0.7), new THREE.MeshStandardMaterial({ color: "#e01c3a", roughness: 0.12, metalness: 0.25, emissive: "#7a0010", emissiveIntensity: 0.55 }));
    st.position.set(0, h * 0.5, r * 1.0); st.castShadow = false;
    return g;
  }
  const pillar = (...a) => { const g = makePillar(root, ...a); pillars.push(g); return g; };
  const PV = 4.6, PH = 4.75;
  const gatePillars = [pillar(-2.35, COURT, 4.3, 4.4), pillar(2.35, COURT, 4.3, 4.4)];
  for (const s of [-1, 1]) for (const z of [1.6, -1.2, -4.0]) pillar(s * 6.2, COURT, z, PV);
  for (const x of [-9, -5.4, -1.8, 1.8, 5.4, 9]) pillar(x, HALL, ZH - 0.3, PH);
  for (const s of [-1, 1]) for (const z of [-8.6, -11.4]) pillar(s * 4.2, HALL, z, PH);
  pillar(8.4, HALL, -15.2, PH, 0.25); pillar(8.4, HALL, -19.2, PH, 0.25);

  // ------------------------------------------------------------ roofs: verandas, hall, kitchen, chamber (ceiling red with gold beams)
  const roofSlab = (x0, x1, z0, z1, y, edges = true) => {
    const w = x1 - x0, d = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    bx(deep, w, 0.22, d, cx, y, cz);
    for (let x = x0 + 1; x < x1; x += 2.4) bx(trim, 0.16, 0.18, d, x, y - 0.18, cz);
    for (let z = z0 + 1; z < z1; z += 2.4) bx(trim, w, 0.14, 0.14, cx, y - 0.16, z);
    if (edges) { for (const zz of [z0, z1]) { bx(trim, w + 0.2, 0.34, 0.14, cx, y + 0.02, zz); } for (const xx of [x0, x1]) bx(trim, 0.14, 0.34, d, xx, y + 0.02, cz); }
    for (let x = x0 + 0.4; x < x1; x += 0.7) B(wallMat, new THREE.SphereGeometry(0.2, 8, 6, 0, 6.29, 0, Math.PI / 2), x, y + 0.2, z1);
  };
  const vy = COURT + 4.9, hy = HALL + 5.0;
  roofSlab(-W - 0.3, -6.2 + 0.9, ZH, ZG + 0.5, vy); roofSlab(6.2 - 0.9, W + 0.3, ZH, ZG + 0.5, vy);
  roofSlab(-W - 0.3, W + 0.3, ZE - 0.6, ZH - 0.0, hy);
  // fascia valance (scalloped red-and-gold) along the hall's front beam
  for (let x = -W + 0.5; x < W; x += 1.0) { B(coral, new THREE.CircleGeometry(0.5, 14, Math.PI, Math.PI), x, hy - 0.45, ZH + 0.1); B(trim, new THREE.SphereGeometry(0.06, 6, 5), x, hy - 0.95, ZH + 0.14); }

  // ------------------------------------------------------------ gate tower, merlons, kalasha
  const tierY = wallTop(COURT);
  [[8.4, 0.75, coral], [7.0, 0.7, wallMat], [5.6, 0.7, coral], [4.2, 0.65, wallMat], [3.0, 0.6, coral], [2.0, 0.55, wallMat]].reduce((y, [w, h, m], i) => { bx(m, w, h, 2.4 - i * 0.28, 0, y + h / 2, ZG); bx(trim, w + 0.2, 0.1, 2.6 - i * 0.28, 0, y + h, ZG); return y + h + 0.1; }, tierY);
  const topY = tierY + 4.0;
  B(trim, new THREE.SphereGeometry(0.55, 14, 10), 0, topY + 0.3, ZG); B(trim, new THREE.ConeGeometry(0.2, 0.9, 10), 0, topY + 1.2, ZG);
  for (const sgn of [-1, 1]) for (let x = 2.4; x < W; x += 1.1) B(wallMat, new THREE.SphereGeometry(0.3, 10, 7, 0, 6.29, 0, Math.PI / 2), sgn * x, tierY + 0.02, ZG + 0.3);
  // arch on the gate face
  B(trim, new THREE.TorusGeometry(1.95, 0.14, 8, 28, Math.PI), 0, COURT + 3.2, ZG + 0.62);
  B(coral, new THREE.TorusGeometry(1.7, 0.09, 8, 28, Math.PI), 0, COURT + 3.2, ZG + 0.62);
  for (const sgn of [-1, 1]) bx(trim, 0.2, 3.3, 0.1, sgn * 1.97, COURT + 1.65, ZG + 0.53);

  // ------------------------------------------------------------ the carved screen (jali): gold lattice, Lakshmi stays behind it
  {
    const { x0, x1, y0, y1 } = GP.screen, cx = (x0 + x1) / 2, w = x1 - x0, h = y1 - y0;
    for (const s of [x0, x1]) bx(coral, 0.26, h + 0.1, 0.5, s, HALL + y0 + h / 2, ZB);
    bx(trim, w, 0.16, 0.5, cx, HALL + y0 + 0.02, ZB); bx(trim, w, 0.16, 0.5, cx, HALL + y1 - 0.02, ZB);
    for (let x = x0 + 0.2; x < x1 - 0.1; x += 0.3) bx(trim, 0.05, h - 0.3, 0.08, x, HALL + y0 + h / 2, ZB + 0.12);
    for (let y = y0 + 0.35; y < y1 - 0.1; y += 0.55) bx(trim, w - 0.2, 0.045, 0.07, cx, HALL + y, ZB + 0.12);
    for (let x = x0 + 0.5; x < x1 - 0.3; x += 0.76) for (let y = y0 + 0.45; y < y1 - 0.2; y += 0.6) B(trim, new THREE.TorusGeometry(0.15, 0.025, 6, 14), x, HALL + y, ZB + 0.15);
    for (let x = x0 + 0.38; x < x1 - 0.2; x += 0.76) B(coral, new THREE.TorusGeometry(0.33, 0.04, 6, 14, Math.PI), x, HALL + y1 - 0.12, ZB + 0.16);
    for (let x = x0 + 0.4; x < x1 - 0.2; x += 0.5) gem(x % 1 > 0.5 ? "ruby" : "emerald", x, HALL + y1 + 0.2, ZB + 0.34, 0.8);
  }

  // ------------------------------------------------------------ furniture: lamp stands with real light, hearth, kitchen, chamber
  const lamps = [];
  const stand = (x, y, z, h, { light = true, power = 7, seed = 1, s = 1.3 } = {}) => {
    cy(trim, 0.2, 0.26, 0.12, x, y + 0.06, z); cy(trim, 0.04, 0.07, h, x, y + h / 2, z); cy(trim, 0.2, 0.09, 0.07, x, y + h, z);
    lamps.push(lamp(root, x, y + h + 0.03, z, { s, light, power, seed })); return lamps[lamps.length - 1];
  };
  stand(-5.2, 0, 7.4, 1.5, { power: 5, seed: 3 }); stand(5.2, 0, 7.4, 1.5, { power: 5, seed: 5 });
  stand(-4.6, COURT, -3.4, 1.4, { power: 6, seed: 7 }); stand(4.9, COURT, -3.2, 1.4, { power: 6, seed: 11, light: false });
  stand(-2.8, HALL, -8.2, 1.4, { power: 6, seed: 13 }); stand(2.8, HALL, -8.2, 1.4, { power: 6, seed: 17, light: false });
  stand(-5.4, HALL, -14.4, 1.2, { power: 5, seed: 19 }); stand(7.2, HALL, -14.2, 1.4, { power: 6, seed: 23 }); stand(2.6, HALL, -19.4, 1.4, { power: 5, seed: 29, light: false });
  // hanging lamps in the hall (brass bowl on a chain)
  [[-1.2, -9.4], [1.8, -9.6]].forEach(([x, z], i) => {
    const g = new THREE.Group(); g.position.set(x, hy - 0.2, z); root.add(g);
    const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.2, 4), trim); ch.position.y = -0.6; g.add(ch);
    lamps.push(lamp(g, 0, -1.25, 0, { s: 1.3, light: i === 0, power: 6, seed: 31 + i })); swing(root, g, 0.03, 1.1, i, "z");
  });
  // clay hearth in the court (the pots are put on it by the shot): a long terracotta platform, five hollows ringed with soot, a mouth under each
  { const { x, z, w, d, h } = GP.hearth, clay = pbr("clay_plaster", 2, "#d98a5a", 0.95, { boost: 1.25 }), top = COURT + h + 0.06;
    mesh(new THREE.BoxGeometry(w, h, d), clay, x, COURT + h / 2, z, root); mesh(new THREE.BoxGeometry(w + 0.14, 0.06, d + 0.14), flat("#b4623a", 0.9), x, COURT + h + 0.03, z, root);
    mesh(new THREE.BoxGeometry(w + 0.1, 0.1, d + 0.1), flat("#c47244", 0.9), x, COURT + 0.05, z, root);
    for (let i = 0; i < 5; i++) {
      mesh(new THREE.BoxGeometry(0.34, 0.2, 0.06), flat("#1c0e08", 1), x - 1.4 + i * 0.7, COURT + 0.2, z + d / 2 + 0.035, root, { cast: false });
      mesh(new THREE.CircleGeometry(0.27, 24), flat("#2a1a14", 1), x - 1.4 + i * 0.7, top + 0.004, z, root, { rx: -Math.PI / 2, cast: false });
      mesh(new THREE.TorusGeometry(0.265, 0.03, 6, 24), flat("#8a4a2a", 0.9), x - 1.4 + i * 0.7, top + 0.025, z, root, { rx: Math.PI / 2, cast: false });
    } }
  // dining hall: a woven red runner (diamond pattern, gold border) under the seats
  { const cv = document.createElement("canvas"); cv.width = cv.height = 128; const g = cv.getContext("2d");
    g.fillStyle = "#8a1626"; g.fillRect(0, 0, 128, 128); g.strokeStyle = "#e0a824"; g.lineWidth = 5; g.beginPath(); g.moveTo(64, 6); g.lineTo(122, 64); g.lineTo(64, 122); g.lineTo(6, 64); g.closePath(); g.stroke();
    g.fillStyle = "#e0a824"; g.beginPath(); g.arc(64, 64, 9, 0, 7); g.fill(); g.fillStyle = "#2f9a62"; for (const [a, b] of [[0, 0], [128, 0], [0, 128], [128, 128]]) { g.beginPath(); g.arc(a, b, 12, 0, 7); g.fill(); }
    const tx = new THREE.CanvasTexture(cv); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(7, 3.4); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
    const rx = -0.8, rz = -8.5;
    mesh(new THREE.BoxGeometry(7.0, 0.03, 3.4), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.9, envMapIntensity: 0.4 }), rx, HALL + 0.015, rz, root, { cast: false });
    mesh(new THREE.BoxGeometry(7.3, 0.034, 3.7), flat("#ffc94a", 0.6, { metalness: 0.4 }), rx, HALL + 0.008, rz, root, { cast: false }); }
  // kitchen: counter with brass vessels, rack of leaf bowls, a clay stove
  { const kx = -6.4, kz = -19.6;
    mesh(new THREE.BoxGeometry(5.6, 0.9, 1.1), pbr("clay_plaster", 2, "#c9a070", 0.9, { boost: 1.2 }), kx, HALL + 0.45, kz, root); mesh(new THREE.BoxGeometry(5.8, 0.08, 1.2), flat("#8a5a30"), kx, HALL + 0.94, kz, root);
    const brass = pbr(null, 1, "#d8a02a", 0.3, { metalness: 0.8 });
    for (let i = 0; i < 6; i++) { const pot = mesh(new THREE.LatheGeometry([[0, 0], [0.16, 0], [0.22, 0.12], [0.2, 0.26], [0.12, 0.3], [0.14, 0.34]].map(([a, b]) => new THREE.Vector2(a, b)), 16), i % 2 ? brass : flat("#b5552f", 0.7), kx - 2.3 + i * 0.9, HALL + 0.98, kz - 0.2, root); pot.scale.setScalar(0.9 + (i % 3) * 0.12); }
    stand(-2.0, HALL, -19.4, 1.2, { power: 5, seed: 41, light: false }); }
  // chamber: carpet, gold couch against the far wall, drapes, a kalasha
  { const cx = 5.2, cz = -18.0;
    mesh(new THREE.BoxGeometry(6.4, 0.03, 5.0), flat("#8c1a24", 0.95), cx, HALL + 0.015, cz + 0.2, root, { cast: false }); mesh(new THREE.BoxGeometry(6.6, 0.032, 5.2), flat("#ffc94a", 0.6, { metalness: 0.4 }), cx, HALL + 0.008, cz + 0.2, root, { cast: false });
    mesh(new THREE.BoxGeometry(3.4, 0.5, 1.2), pbr(null, 1, "#ffc94a", 0.3, { metalness: 0.7 }), cx, HALL + 0.25, ZE + 0.9, root); mesh(new THREE.BoxGeometry(3.2, 0.2, 1.0), flat("#c4231c", 0.85), cx, HALL + 0.6, ZE + 0.9, root);
    for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.8, 12), flat("#2f9a62", 0.8), cx + s * 1.2, HALL + 0.85, ZE + 0.8, root, { rz: Math.PI / 2 });
    for (let i = 0; i < 4; i++) cloth(root, cx - 2.7 + i * 1.8, HALL + 4.3, ZE + 0.15, 0, 1.2, 3.4, ["#c4231c", "#2f9a62", "#ff9a1f", "#7a2a8a"][i], { seed: i + 1, amp: 0.05 });
    for (let i = -2; i <= 2; i++) gem(i % 2 ? "ruby" : "sapphire", cx + i * 0.55, HALL + 3.2, ZE + 0.03, 1.6);
    cy(trim, 0.2, 0.28, 0.9, cx + 3.4, HALL + 0.45, -15.6);
    // curtains tied back at the chamber door
    cloth(root, 3.75, HALL + 3.4, ZB - 0.45, 0, 0.8, 3.0, "#c4231c", { seed: 3, amp: 0.04 }); cloth(root, 6.65, HALL + 3.4, ZB - 0.45, 0, 0.8, 3.0, "#2f9a62", { seed: 4, amp: 0.04 });
    for (const x of [3.95, 6.45]) mesh(new THREE.TorusGeometry(0.12, 0.025, 6, 14), trim, x, HALL + 1.2, ZB - 0.44, root); }
  // marigold toran over the gate and hanging cloth in the hall
  { const tor = new THREE.Group(); tor.position.set(0, COURT + 3.5, ZG + 0.72); root.add(tor);
    for (let x = -1.8; x <= 1.81; x += 0.17) mesh(new THREE.SphereGeometry(0.09, 8, 6), flat(Math.round(x * 6) % 2 ? "#ff9a1f" : "#ffd23b"), x, -Math.cos((x / 1.9) * 1.5708) * 0.3, 0, tor, { cast: false });
    swing(root, tor, 0.03, 1.4, 0.2, "x"); }

  // ------------------------------------------------------------ flush merged geometry, gems, pearls
  for (const [mat, geos] of batches) { const m = new THREE.Mesh(mergeGeometries(geos), mat); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; root.add(m); }
  const gemMat = (c, e) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.12, metalness: 0.25, emissive: e, emissiveIntensity: 0.55, envMapIntensity: 1.6 });
  const GM = { ruby: gemMat("#e01c3a", "#7a0010"), sapphire: gemMat("#1c6af0", "#082a7a"), emerald: gemMat("#12b86a", "#04502a"), pearl: new THREE.MeshStandardMaterial({ color: "#fff6ea", roughness: 0.2, emissive: "#a89880", emissiveIntensity: 0.35 }) };
  const mM = new THREE.Matrix4();
  for (const [kind, list] of Object.entries(gems)) {
    const geo = kind === "pearl" ? new THREE.SphereGeometry(0.05, 10, 8) : new THREE.OctahedronGeometry(0.085).scale(1, 1.35, 0.7);
    const im = new THREE.InstancedMesh(geo, GM[kind], list.length);
    list.forEach(([x, y, z, s], i) => im.setMatrixAt(i, mM.makeScale(s, s, s).setPosition(x, y, z)));
    im.castShadow = false; im.frustumCulled = false; root.add(im);
  }

  // ------------------------------------------------------------ beyond the walls: palms, trees, pennants on the tower, motes of gold light
  palms(root, [[-16, 0, 8, 12], [17, 0, 6, 11], [-20, 0, -4, 13], [21, 0, -8, 12], [-14, 0, -26, 12], [15, 0, -27, 13], [-26, 0, 16, 12], [27, 0, 14, 11]]);
  scatterTrees(root, 240, (j, r) => { const x = -140 + r(1) * 280, z = -90 + r(2) * 150; return Math.abs(x) < 24 && z > -34 && z < 36 ? null : [x, z]; }, () => -0.1);
  pennants(root, [-W + 0.5, COURT + 5.9, ZG + 0.9], [W - 0.5, COURT + 5.9, ZG + 0.9], { n: 22, seed: 4, sag: 0.5 });
  motes(root, 90, { at: [0, 2.4, -2], box: [16, 4.4, 9], color: "#ffd88a", size: 0.03 });
  motes(root, 60, { at: [0, 2.6, 8], box: [12, 4.4, 8], color: "#ffd88a", size: 0.03, seed: 77 });
  void glow; void diyas; void clamp;

  // gold shine (light running up the walls): shine(k); the shot calls it every frame, reset() clears it
  const state = { shine: -1 };
  control(root, () => { shine.value = state.shine; });
  const set = {
    root, preset: "interior",
    preset_override: { zenith: "#2c2562", horizon: "#ff9a56", ground: "#6a3a24", fog: "#e08a5a", near: 70, far: 450, clouds: 0.3, stars: 0, env: 0.55, hemiS: "#ffe1b8", hemiG: "#8a5430", hemiI: 1.2,
      sun: "#ffcf94", sunI: 2.1, dir: [0.3, 0.55, 0.78], exposure: 0.98, tint: "#fff0dc", disc: "#ffb02a", fill: "#ffe2c0" },
    fillI: 1.0, shadowSize: 22, lamps, pillars, gatePillars, makePillar,
    height: floorAt,
    anchors: {
      floor: COURT, ground: 0, court: COURT, hall: HALL, gate: [0, COURT, ZG], arch: [0, COURT, ZG], hearth: [GP.hearth.x, COURT + GP.hearth.h + 0.06, GP.hearth.z], hallEdge: [0, HALL, ZH],
      screen: [(GP.screen.x0 + GP.screen.x1) / 2, HALL, ZB - 0.5], kitchenDoor: [(GP.kitchenDoor[0] + GP.kitchenDoor[1]) / 2, HALL, ZB], chamberDoor: [(GP.chamberDoor[0] + GP.chamberDoor[1]) / 2, HALL, ZB],
      kitchen: [-5.4, HALL, -16.6], chamber: [5.2, HALL, -17.2], dining: [0, HALL, -9.6],
    },
    shine(k) { state.shine = k; },
    reset() { state.shine = -1; gatePillars.forEach((p) => { p.visible = true; p.rotation.set(0, 0, 0); }); },
  };
  return set;
}
