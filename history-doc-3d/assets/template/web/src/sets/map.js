// Relief map of the east coast, built as a real 3D landscape: coastline data -> terrain, rivers, lake, sea,
// with moving armies, riders, palanquin and boats on the routes. Places are given as [lon, lat].
import * as THREE from "three";
import { model, animal, water, mesh, box, cyl, pbr, flat, gold, rnd, fbm, ridged, smooth, lerp, clamp, flag, Inst, farTrees } from "../world/kit.js";
import { Crowd } from "../cast/actor.js";
import { horse, boat } from "./common.js";

let LAND = null;
export async function loadMapData() { LAND = await (await fetch("/map/land.json")).json(); }

export const PLACE = {
  cuttack: [85.88, 20.46], puri: [85.83, 19.81], satyabadi: [85.83, 19.95], manika: [85.48, 19.67], ganjam: [85.05, 19.38],
  rajahmundry: [81.78, 17.0], kondavidu: [80.26, 16.26], potavaram: [79.95, 15.72], udayagiri: [79.31, 14.87], kanchi: [79.7, 12.83],
};
const RIVERS = [
  [[86.75, 20.28], [86.2, 20.42], [85.9, 20.47], [85.2, 20.35], [84.4, 20.75], [83.9, 21.0], [83.0, 21.35], [82.0, 21.2]],
  [[82.35, 16.55], [81.8, 16.98], [81.3, 17.55], [80.6, 18.2], [79.9, 18.85], [78.8, 19.0], [77.5, 19.05], [75.8, 19.4], [74.2, 19.9]],
  [[81.1, 15.8], [80.65, 16.5], [80.0, 16.65], [79.2, 16.3], [78.2, 16.05], [77.0, 16.35], [75.8, 16.3], [74.4, 16.9], [73.9, 17.6]],
  [[80.15, 14.58], [79.6, 14.55], [79.0, 14.7], [78.3, 14.85], [77.6, 14.4]],
  [[79.85, 11.4], [79.0, 10.95], [78.2, 11.35], [77.4, 11.6]],
];
// the 1:50m coastline misses the Chilika sand spit: fill the coast strip, then cut the lake out of it
const COAST_FIX = [[86.0, 19.86], [85.6, 19.665], [85.4, 19.56], [85.2, 19.43], [84.95, 19.24], [84.7, 19.15], [84.7, 19.8], [85.3, 20.1], [86.0, 20.05]];
const CHILIKA = [[85.1, 19.56], [85.14, 19.7], [85.28, 19.82], [85.45, 19.87], [85.58, 19.8], [85.54, 19.74], [85.4, 19.68], [85.26, 19.59], [85.17, 19.52]];
const GHATS = [ // [polyline, width in degrees, height in map degrees]
  [[[86.2, 22.0], [84.9, 20.4], [84.2, 19.3], [83.0, 18.4], [82.0, 17.8], [81.0, 17.2]], 0.9, 0.42],
  [[[80.0, 16.0], [79.0, 15.4], [78.95, 14.4], [79.1, 13.7], [78.5, 12.8]], 0.5, 0.3],
  [[[73.6, 20.5], [73.7, 18.2], [74.3, 15.8], [75.3, 13.8], [76.2, 11.8], [77.1, 9.6]], 0.75, 0.55],
];
const segDist = (px, py, line) => {
  let best = 1e9;
  for (let i = 0; i < line.length - 1; i++) {
    const [ax, ay] = line[i], [bx, by] = line[i + 1];
    const dx = bx - ax, dy = by - ay, k = clamp(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy));
    best = Math.min(best, Math.hypot(px - ax - dx * k, py - ay - dy * k));
  }
  return best;
};

function buildMap({ lon0, lon1, lat0, lat1, S, texW, detail }) {
  const root = new THREE.Group();
  const cLon = (lon0 + lon1) / 2, cLat = (lat0 + lat1) / 2;
  const W = (lon1 - lon0) * S, D = (lat1 - lat0) * S;
  const texH = Math.round((texW * D) / W);
  const px = (lon) => ((lon - lon0) / (lon1 - lon0)) * texW, py = (lat) => ((lat1 - lat) / (lat1 - lat0)) * texH;
  const path = (g, ring) => { ring.forEach(([lo, la], i) => (i ? g.lineTo(px(lo), py(la)) : g.moveTo(px(lo), py(la)))); };

  const mk = () => { const c = document.createElement("canvas"); c.width = texW; c.height = texH; return c; };
  const maskC = mk(), mg = maskC.getContext("2d", { willReadFrequently: true });
  mg.fillStyle = "#000"; mg.fillRect(0, 0, texW, texH); mg.fillStyle = "#fff";
  for (const ring of [...LAND, COAST_FIX]) { mg.beginPath(); path(mg, ring); mg.closePath(); mg.fill(); }
  mg.fillStyle = "#000"; mg.beginPath(); path(mg, CHILIKA); mg.closePath(); mg.fill();
  const blurC = mk(), bg = blurC.getContext("2d", { willReadFrequently: true });
  bg.filter = `blur(${Math.round((texW / (lon1 - lon0)) * 0.09)}px)`; bg.drawImage(maskC, 0, 0);
  const M = mg.getImageData(0, 0, texW, texH).data, B = bg.getImageData(0, 0, texW, texH).data;
  const sample = (A, lon, lat) => { const x = clamp(Math.round(px(lon)), 0, texW - 1), y = clamp(Math.round(py(lat)), 0, texH - 1); return A[(y * texW + x) * 4] / 255; };

  const hills = (lon, lat) => {
    let h = 0, w = 0;
    for (const [line, wid, ht] of GHATS) { const d = segDist(lon, lat, line); if (d < wid * 1.6) { const k = 1 - smooth(0, wid * 1.6, d); if (k * ht > h) h = k * ht; w = Math.max(w, k); } }
    return [h, w];
  };
  // height in world units
  const height = (lon, lat) => {
    const m = sample(M, lon, lat);
    if (m < 0.5) return -0.05 * S;
    const inland = smooth(0.55, 0.98, sample(B, lon, lat));
    const [h] = hills(lon, lat);
    const r = ridged(lon * 2.3, lat * 2.3, 5), n = fbm(lon * 5, lat * 5);
    return S * (0.012 + inland * (0.02 + h * (0.25 + r * 0.95) + n * 0.028));
  };

  // painted colour
  const colC = mk(), g = colC.getContext("2d");
  const img = g.createImageData(texW, texH), o = img.data;
  const C = (hex) => { const c = new THREE.Color(hex).convertLinearToSRGB(); return [c.r * 255, c.g * 255, c.b * 255]; };
  const green = C("#5b9138"), deep = C("#2f6a2e"), tan = C("#cda760"), hill = C("#8d6a3c"), peak = C("#b9a483"), sand = C("#f0d79a"), bed = C("#14697e");
  const mix = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
  const step = 3; // colour computed on a coarse grid then drawn smooth
  const small = document.createElement("canvas"); small.width = Math.ceil(texW / step); small.height = Math.ceil(texH / step);
  const sg = small.getContext("2d"), si = sg.createImageData(small.width, small.height);
  for (let y = 0; y < small.height; y++) for (let x = 0; x < small.width; x++) {
    const lon = lon0 + ((x * step) / texW) * (lon1 - lon0), lat = lat1 - ((y * step) / texH) * (lat1 - lat0);
    const coast = sample(B, lon, lat), [h, hw] = hills(lon, lat);
    const n = fbm(lon * 3.1, lat * 3.1), n2 = fbm(lon * 11, lat * 11);
    const dry = smooth(80.2, 77.4, lon + (n - 0.5) * 2.2);
    let c = mix(green, tan, dry);
    c = mix(c, deep, smooth(0.52, 0.72, n2) * (1 - dry * 0.7));
    c = mix(c, hill, smooth(0.35, 0.85, hw) * 0.75);
    c = mix(c, peak, smooth(0.34, 0.55, h) * smooth(0.45, 0.75, ridged(lon * 2.3, lat * 2.3, 5)));
    c = mix(c, sand, smooth(0.86, 0.6, coast));
    const i = (y * small.width + x) * 4, k = 0.9 + n2 * 0.2;
    si.data[i] = c[0] * k; si.data[i + 1] = c[1] * k; si.data[i + 2] = c[2] * k; si.data[i + 3] = 255;
  }
  sg.putImageData(si, 0, 0);
  g.drawImage(small, 0, 0, small.width * step, small.height * step);
  // field patches and rivers
  const ppd = texW / (lon1 - lon0);
  for (let i = 0; i < 5200; i++) {
    const lon = lerp(lon0, lon1, rnd(i, 1)), lat = lerp(lat0, lat1, rnd(i, 2));
    if (sample(B, lon, lat) < 0.7 || hills(lon, lat)[1] > 0.3) continue;
    g.save(); g.translate(px(lon), py(lat)); g.rotate(rnd(i, 3) * 3);
    g.fillStyle = ["rgba(214,196,92,0.3)", "rgba(112,164,56,0.34)", "rgba(160,120,60,0.24)", "rgba(60,120,50,0.3)"][i % 4];
    g.fillRect(0, 0, ppd * (0.03 + rnd(i, 4) * 0.07), ppd * (0.02 + rnd(i, 5) * 0.05)); g.restore();
  }
  g.lineCap = g.lineJoin = "round";
  for (const r of RIVERS) { for (const [wid, col] of [[0.07, "rgba(240,220,160,0.8)"], [0.035, "#2487a6"]]) { g.strokeStyle = col; g.lineWidth = ppd * wid; g.beginPath(); path(g, r); g.stroke(); } }
  // sea floor under the water
  const cd = g.getImageData(0, 0, texW, texH);
  for (let i = 0; i < M.length; i += 4) if (M[i] < 128) { cd.data[i] = bed[0]; cd.data[i + 1] = bed[1]; cd.data[i + 2] = bed[2]; }
  g.putImageData(cd, 0, 0);
  const tex = new THREE.CanvasTexture(colC); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;

  const sx = detail ? 420 : 560, sz = Math.round((sx * D) / W);
  const geo = new THREE.PlaneGeometry(W, D, sx, sz); geo.rotateX(-Math.PI / 2);
  const P = geo.attributes.position;
  for (let i = 0; i < P.count; i++) { const lon = cLon + P.getX(i) / S, lat = cLat - P.getZ(i) / S; P.setY(i, height(lon, lat)); }
  geo.computeVertexNormals();
  const ground = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95 }));
  ground.receiveShadow = true; ground.castShadow = true; root.add(ground);
  const sea = water(W * 1.6, D * 1.6, 0.0, { color: "#0a617d", size: detail ? 1.2 : 2.5, distortion: 1.4 }); root.add(sea);

  const ll = ([lon, lat], lift = 0) => new THREE.Vector3((lon - cLon) * S, Math.max(0, height(lon, lat)) + lift, -(lat - cLat) * S);
  // forests: instanced tree clumps on the hills
  const trees = [];
  const treeH = detail ? 1.0 : 1.1;
  for (let i = 0; i < (detail ? 3800 : 5200); i++) {
    const lon = lerp(lon0, lon1, rnd(i, 21)), lat = lerp(lat0, lat1, rnd(i, 22));
    if (sample(B, lon, lat) < 0.8) continue;
    if (hills(lon, lat)[1] < 0.25 && rnd(i, 23) < 0.75) continue;
    const p = ll([lon, lat]); trees.push([p.x, p.y - treeH * 0.15, p.z, treeH * (0.7 + rnd(i, 24) * 0.7)]);
  }
  // rounded 3D crowns (flat tree cards read as crosses from above)
  const crownGeo = new THREE.IcosahedronGeometry(0.42, 1).scale(1, 0.82, 1).translate(0, 0.42, 0);
  ["#2f7a34", "#4b9a37"].forEach((col, j) => {
    const list = trees.filter((_, i) => i % 2 === j);
    const im = new THREE.InstancedMesh(crownGeo, new THREE.MeshStandardMaterial({ color: col, roughness: 0.95, flatShading: true }), list.length);
    list.forEach(([x, y, z, h], i) => im.setMatrixAt(i, new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), rnd(i, 4) * 3), new THREE.Vector3(h * 0.85, h * 0.85, h * 0.85))));
    im.castShadow = true; im.computeBoundingSphere(); root.add(im);
  });
  // soft clouds drifting high over the map
  const puff = document.createElement("canvas"); puff.width = 256; puff.height = 128; const pg = puff.getContext("2d");
  for (let i = 0; i < 26; i++) { const x = 40 + rnd(i, 31) * 176, y = 44 + rnd(i, 32) * 40, r = 16 + rnd(i, 33) * 26; const gr = pg.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(255,255,255,0.6)"); gr.addColorStop(1, "rgba(255,255,255,0)"); pg.fillStyle = gr; pg.fillRect(0, 0, 256, 128); }
  const puffT = new THREE.CanvasTexture(puff); puffT.colorSpace = THREE.SRGBColorSpace;
  const clouds = [];
  for (let i = 0; i < 16; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffT, transparent: true, depthWrite: false, opacity: 0.4 }));
    const sc = W * (0.05 + rnd(i, 41) * 0.05); s.scale.set(sc, sc * 0.5, 1);
    s.userData.base = [rnd(i, 42) * W - W / 2 + W * 0.2, S * (detail ? 0.45 : 1.1) + rnd(i, 43) * S * 0.2, rnd(i, 44) * D - D / 2];
    root.add(s); clouds.push(s);
  }

  if (detail) { // villages and palm groves along the coast
    const groves = [];
    for (let i = 0; i < 900; i++) { const lon = lerp(84.7, 86.3, rnd(i, 51)), lat = lerp(19.15, 20.1, rnd(i, 52)); const b = sample(B, lon, lat); if (sample(M, lon, lat) < 0.5 || b > 0.92) continue; const p = ll([lon, lat]); groves.push([p.x, p.y - 0.1, p.z, 1.1 + rnd(i, 53) * 0.8]); }
    const pa = new Inst("palm"); groves.forEach(([x, y, z, h], i) => pa.add(x, y, z, h, rnd(i, 54) * 6)); pa.build(root);
    const wallM = flat("#f2d3a0"), roofM = flat("#c4542f");
    for (const [clon, clat] of [[85.78, 19.85], [85.9, 20.5], [85.82, 20.44], [85.44, 19.665], [85.05, 19.42], [85.86, 19.98], [85.6, 20.2], [85.1, 19.95]]) for (let i = 0; i < 14; i++) {
      const lon = clon + (rnd(i, clon * 7) - 0.5) * 0.14, lat = clat + (rnd(i, clat * 9) - 0.5) * 0.09; if (sample(M, lon, lat) < 0.5) continue;
      const p = ll([lon, lat]), g_ = new THREE.Group(); g_.position.copy(p); g_.rotation.y = rnd(i, 61) * 3; root.add(g_);
      box(0.7, 0.42, 0.5, wallM, 0, 0.2, 0, g_); mesh(new THREE.ConeGeometry(0.56, 0.36, 4), roofM, 0, 0.58, 0, g_, { ry: Math.PI / 4 }).scale.set(1.1, 1, 0.82);
    }
  }
  const set = {
    root, preset: "map", shadowSize: W * 0.32, fogNear: W * 1.5, fogFar: W * 5, fillI: 0.35, S, W, D, ll, height,
    tick(t) { sea.userData.tick(t); for (const c of clouds) { const [x, y, z] = c.userData.base; c.position.set(x + Math.sin(t * 0.05 + z) * S * 0.1 + t * S * 0.004, y, z); } },
  };
  return set;
}

// ---------------------------------------------------------------- things that go on a map (added per shot)
export function curveOn(set, pts, lift = 0) {
  const base = new THREE.CatmullRomCurve3(pts.map((p) => set.ll(p)), false, "centripetal");
  const out = [];
  for (let i = 0; i <= 160; i++) out.push(base.getPoint(i / 160));
  for (const p of out) p.y = Math.max(0.02 * set.S, surface(set, p.x, p.z)) + lift;
  return new THREE.CatmullRomCurve3(out);
}
// terrain height under a world position
export function surface(set, x, z) { return Math.max(0, set.height(x / set.S + set.cLon, set.cLat - z / set.S)); }

export function route(set, parent, curve, { color = "#e2231a", width = 0.35, dashed = false } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const mat = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.35, roughness: 0.6 });
  if (dashed) {
    const n = Math.max(6, Math.round(curve.getLength() / (width * 4.5)));
    const parts = [];
    for (let i = 0; i < n; i++) { const p = curve.getPointAt((i + 0.5) / n), t = curve.getTangentAt((i + 0.5) / n); const m = box(width * 1.1, width * 0.5, width * 2.4, mat, p.x, p.y + width * 0.2, p.z, g); m.rotation.y = Math.atan2(t.x, t.z); parts.push(m); }
    g.userData.reveal = (k) => parts.forEach((m, i) => (m.visible = (i + 0.5) / n <= k));
  } else {
    const geo = new THREE.TubeGeometry(curve, 400, width / 2, 8, false);
    const m = new THREE.Mesh(geo, mat); m.castShadow = true; g.add(m);
    const head = mesh(new THREE.ConeGeometry(width * 1.5, width * 3.2, 12), mat, 0, 0, 0, g);
    g.userData.reveal = (k) => {
      const q = clamp(k); geo.setDrawRange(0, Math.floor(q * 400) * 8 * 6);
      head.visible = q > 0.01;
      const p = curve.getPointAt(q), t = curve.getTangentAt(q); head.position.copy(p); head.position.y += width * 0.2;
      head.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), t.clone().normalize());
    };
  }
  g.userData.reveal(0);
  return g;
}

function banner(color, h) {
  const g = new THREE.Group();
  cyl(h * 0.02, h * 0.025, h, flat("#5a3a20"), 0, h / 2, 0, g);
  flag(g, 0, h * 0.82, 0, color, h * 0.36);
  mesh(new THREE.SphereGeometry(h * 0.045, 10, 8), gold(), 0, h * 1.02, 0, g);
  return g;
}
function mounted(coat, cloth, s) {
  const g = new THREE.Group();
  const h = horse(coat, 1.9 * s); g.add(h);
  const r = new THREE.Group(); r.position.y = 1.26 * s; g.add(r);
  cyl(0.17 * s, 0.24 * s, 0.62 * s, flat(cloth), 0, 0.32 * s, 0, r);
  mesh(new THREE.SphereGeometry(0.19 * s, 14, 10), flat("#b97c50"), 0, 0.82 * s, 0, r);
  mesh(new THREE.ConeGeometry(0.2 * s, 0.24 * s, 12), gold(), 0, 1.04 * s, 0, r);
  for (const x of [-0.26, 0.26]) cyl(0.07 * s, 0.07 * s, 0.55 * s, flat("#f1e3c4"), x * s, 0.04 * s, 0.1 * s, r, {}).rotation.z = x * 1.2;
  g.userData.play = (t) => h.userData.play(/walk|trot/i, t, 1.3);
  return g;
}
export { banner, mounted };

// army column: banner riders, elephants with howdah, cavalry and foot, following a curve.
// update(head, t): head = arc fraction reached by the leader.
export function column(set, parent, curve, { scale = 1, color = "#f5731f", cloth = "#c4312a", elephants = 3, horses = 8, foot = 90, kind = "puri", lanes = 1 } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const len = curve.getLength(), units = [];
  const side = (i) => ((i % 3) - 1) * 0.9 * scale * lanes;
  let back = 0;
  for (let i = 0; i < 2; i++) { const m = mounted("bay", cloth, scale); const b = banner(color, 4.2 * scale); b.position.y = 0.8 * scale; m.add(b); units.push({ o: m, back, side: (i ? 1 : -1) * 1.0 * scale, horse: true }); g.add(m); }
  back += 3.2 * scale;
  for (let i = 0; i < elephants; i++) {
    const e = new THREE.Group(); const a = animal("elephantP", 2.9 * scale, /walk/i); e.add(a);
    g.add(e); units.push({ o: e, back, side: 0, elephant: a }); back += 4.4 * scale;
  }
  for (let i = 0; i < horses; i++) { const m = mounted(i % 4 === 1 ? "black" : "bay", cloth, scale * 0.95); g.add(m); units.push({ o: m, back: back + Math.floor(i / 2) * 2.4 * scale, side: (i % 2 ? 1 : -1) * 0.9 * scale, horse: true }); if (i % 4 === 0) { const b = banner(color, 3.6 * scale); b.position.y = 0.7 * scale; m.add(b); } }
  back += Math.ceil(horses / 2) * 2.4 * scale + 1.2 * scale;
  const members = Array.from({ length: foot }, (_, i) => ({ x: 0, y: 0, z: 0, mode: "walk", back: back + Math.floor(i / 4) * 0.95 * scale, side: ((i % 4) - 1.5) * 0.72 * scale + (rnd(i, 3) - 0.5) * 0.2 * scale }));
  const crowd = foot ? new Crowd(kind, members, { height: 1.55 * scale }) : null;
  if (crowd) g.add(crowd.mesh);
  const place = (back_, side_) => {
    const k = headNow - back_ / len;
    const q = clamp(k);
    const p = curve.getPointAt(q), t = curve.getTangentAt(q);
    const nx = -t.z, nz = t.x, n = Math.hypot(nx, nz) || 1;
    return { x: p.x + (nx / n) * side_, y: p.y - 0.1 * scale, z: p.z + (nz / n) * side_, t, shown: k >= 0 };
  };
  let headNow = 0;
  g.userData.update = (head, t, camera) => {
    headNow = head;
    for (const u of units) {
      const p = place(u.back, u.side); u.o.visible = p.shown; u.o.position.set(p.x, p.y, p.z);
      if (u.elephant) { u.o.rotation.y = Math.atan2(-p.t.z, p.t.x); u.elephant.userData.play(/walk/i, t + u.back, 1.0); }
      else { u.o.rotation.y = Math.atan2(p.t.x, p.t.z); u.o.children[0] && u.o.userData.play(t + u.back * 0.37); }
    }
    if (crowd) {
      const right = camera ? new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0) : new THREE.Vector3(1, 0, 0);
      crowd.update(t, (m) => { const p = place(m.back, m.side); return { x: p.x, y: p.y, z: p.z, s: p.shown ? 1 : 0.001, flip: p.t.x * right.x + p.t.z * right.z >= 0 ? 1 : -1 }; });
    }
  };
  g.userData.crowd = crowd;
  return g;
}

export function label(parent, text, pos, { h = 3, color = "#fff6e0", bg = "rgba(60,16,8,0.9)" } = {}) {
  const c = document.createElement("canvas"); const g = c.getContext("2d");
  const font = '800 96px "Noto Sans Oriya", "Noto Sans Devanagari", "Noto Sans", "Oriya Sangam MN", sans-serif';
  g.font = font; const tw = Math.ceil(g.measureText(text).width);
  c.width = tw + 90; c.height = 168; const q = c.getContext("2d");
  q.fillStyle = bg; q.beginPath(); q.roundRect(4, 6, c.width - 8, 140, 30); q.fill();
  q.strokeStyle = "#ffc24a"; q.lineWidth = 6; q.stroke();
  q.font = font; q.fillStyle = color; q.textAlign = "center"; q.textBaseline = "middle"; q.fillText(text, c.width / 2, 80);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthTest: false, depthWrite: false, fog: false, toneMapped: false }));
  s.scale.set((h * c.width) / c.height, h, 1); s.position.copy(pos); s.renderOrder = 50; s.layers.set(1); parent.add(s); // layer 1: main camera only, not mirrored in the sea
  return s;
}
export function templeMarker(set, parent, ll_, h) {
  const g = new THREE.Group(); g.position.copy(set.ll(ll_)); parent.add(g);
  const m = model("temple", { h }); g.add(m);
  const ring = mesh(new THREE.TorusGeometry(h * 0.75, h * 0.035, 8, 48), new THREE.MeshBasicMaterial({ color: "#ffd23b" }), 0, h * 0.06, 0, g, { rx: Math.PI / 2, cast: false });
  g.userData.glow = (k, t) => { ring.visible = k > 0.02; ring.scale.setScalar(0.8 + 0.25 * k + Math.sin(t * 4) * 0.04 * k); };
  g.userData.glow(0, 0);
  return g;
}
export function fortMarker(set, parent, ll_, h, color = "#6d2b8f") {
  const g = new THREE.Group(); g.position.copy(set.ll(ll_)); parent.add(g);
  const stone = pbr("large_sandstone_blocks", [1, 1], "#e0b890", 0.95, { boost: 1.5 });
  box(h * 1.3, h * 0.55, h * 1.0, stone, 0, h * 0.2, 0, g);
  for (const x of [-0.65, 0.65]) for (const z of [-0.5, 0.5]) { cyl(h * 0.2, h * 0.24, h * 0.85, stone, x * h, h * 0.35, z * h, g, { seg: 10 }); mesh(new THREE.ConeGeometry(h * 0.24, h * 0.22, 10), flat("#7a3a24"), x * h, h * 0.88, z * h, g); }
  const a = banner(color, h * 2.0), b = banner("#f5731f", h * 2.0); a.position.y = b.position.y = h * 0.45; g.add(a, b);
  // k = 0 old banner, 1 Gajapati banner; the old one sinks, the new one rises
  g.userData.flip = (k) => { a.visible = k < 0.5; b.visible = k >= 0.5; a.position.y = h * 0.45 - clamp(k * 2) * h * 1.4; b.position.y = h * 0.45 - (1 - clamp(k * 2 - 1)) * h * 1.4; };
  g.userData.flip(0);
  g.userData.bare = () => { a.visible = b.visible = false; };
  return g;
}
export function mapBoats(set, parent, list, s) { return list.map(([ll_, ry], i) => { const p = set.ll(ll_); return boat(parent, p.x, 0.05, p.z, ry, s, i % 2 ? "#f0e2c0" : "#d9552f"); }); }

const withCenter = (cfg) => { const s = buildMap(cfg); s.cLon = (cfg.lon0 + cfg.lon1) / 2; s.cLat = (cfg.lat0 + cfg.lat1) / 2; return s; };
export const map3d = () => withCenter({ lon0: 70.5, lon1: 93.5, lat0: 7.5, lat1: 27, S: 10, texW: 3072, detail: false });
export const map_odisha = () => withCenter({ lon0: 83.6, lon1: 87.4, lat0: 18.5, lat1: 21.3, S: 40, texW: 2560, detail: true });
