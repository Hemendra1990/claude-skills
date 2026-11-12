// Modelled assets in the three.js world (2026-11-12, "surpass the reference" round 2: the blind reviewers called the sphere-clump trees
// and cylinder trunks placeholder geometry). Models come from BlenderKit (free plan, royalty free), prepared in Blender by
// blender/langur/steps/export.py: leaf cards thinned for instancing, every material rebuilt as one plain Principled with the leaf
// mask in the colour texture's alpha. Files: public/langur/assets/kit/*.glb.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { DWorld, D } from "./dworld";
import { NOINK } from "./ink";

type Part = { geo: THREE.BufferGeometry; mat: THREE.MeshStandardMaterial; leaf: boolean };
type Pt = [number, number, number, number?, number?];
const hs = (i: number, k = 1) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

/** leaf cards: alpha test, both sides lit alike, normals blown out from the crown centre (one soft volume instead of noisy cards),
 *  darker toward the inside and the underside, a little light through the leaf */
const leafMat = (src: THREE.MeshStandardMaterial, glow = 0.2) => { const m = src.clone(); m.transparent = false; m.alphaTest = 0.42; m.depthWrite = true; m.side = THREE.DoubleSide; m.vertexColors = true; m.roughness = 0.82; m.metalness = 0; m.normalMap = null; m.envMapIntensity = 0.55;
  m.emissive = new THREE.Color("#FFFFFF"); m.emissiveMap = m.map; m.emissiveIntensity = glow;
  // the leaf texture is read one mip level softer: thousands of small sharp cards against the sky read as noise next to the clean cast
  m.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace("#include <normal_fragment_begin>", THREE.ShaderChunk.normal_fragment_begin.replace("normal *= faceDirection;", "")).replace("#include <map_fragment>", "#ifdef USE_MAP\n\tvec4 sampledDiffuseColor = texture2D(map, vMapUv, 0.5);\n\tdiffuseColor *= sampledDiffuseColor;\n#endif").replace("#include <emissivemap_fragment>", "#ifdef USE_EMISSIVEMAP\n\ttotalEmissiveRadiance *= texture2D(emissiveMap, vEmissiveMapUv, 0.5).rgb;\n#endif"); }; m.customProgramCacheKey = () => "leafcard3"; return m; };
const leafGeo = (g: THREE.BufferGeometry, up = 0.3) => { g.computeBoundingBox(); const bb = g.boundingBox!, c = bb.getCenter(new THREE.Vector3()), r = bb.getSize(new THREE.Vector3()).multiplyScalar(0.5), pos = g.attributes.position, n = new Float32Array(pos.count * 3), col = new Float32Array(pos.count * 3), v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) { v.set((pos.getX(i) - c.x) / r.x, (pos.getY(i) - c.y) / r.y, (pos.getZ(i) - c.z) / r.z); const d = Math.min(1, v.length()), h = v.y; v.normalize(); v.y += up; v.normalize(); n[i * 3] = v.x; n[i * 3 + 1] = v.y; n[i * 3 + 2] = v.z; const k = (0.6 + 0.4 * d) * (0.82 + 0.18 * Math.min(1, Math.max(-1, h))); col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = k; }
  g.setAttribute("normal", new THREE.BufferAttribute(n, 3)); g.setAttribute("color", new THREE.BufferAttribute(col, 3)); return g; };

export const loadKit = async (w: DWorld) => {
  const loader = new GLTFLoader();
  const load = async (name: string, glow?: number): Promise<Part[]> => { const g = await loader.loadAsync(staticFile(`langur/assets/kit/${name}.glb`)); g.scene.updateMatrixWorld(true); const parts: Part[] = [];
    g.scene.traverse((o) => { const me = o as THREE.Mesh; if (!me.isMesh) return; const src = me.material as THREE.MeshStandardMaterial, leaf = !!src.map && (src.transparent || src.alphaTest > 0), geo = me.geometry.clone().applyMatrix4(me.matrixWorld); if (src.map) src.map.anisotropy = 8;
      parts.push({ geo: leaf ? leafGeo(geo) : geo, mat: leaf ? leafMat(src, glow) : src, leaf }); });
    return parts; };
  const d = new THREE.Object3D(), c = new THREE.Color();
  /** instanced placement: pts = [x, z, scale, ry?, y?]; tint(i) colours the leaves of instance i */
  const put = (parts: Part[], pts: Pt[], parent: THREE.Object3D = w.root, tint?: (i: number) => string | THREE.Color, leavesOnly = false, opts: { noInk?: boolean } | null = { noInk: true }) => { const out: THREE.InstancedMesh[] = []; if (!pts.length) return out;
    for (const p of parts) { if (leavesOnly && !p.leaf) continue; const im = new THREE.InstancedMesh(p.geo, p.mat, pts.length);
      pts.forEach(([x, z, s, ry, y], i) => { d.position.set(x, y ?? 0, z); d.scale.setScalar(s); d.rotation.set(0, ry ?? i * 2.4, 0); d.updateMatrix(); im.setMatrixAt(i, d.matrix); if (p.leaf && tint) im.setColorAt(i, c.set(tint(i))); });
      im.castShadow = true; im.receiveShadow = !p.leaf; im.frustumCulled = false; if (opts?.noInk) im.layers.set(NOINK);
      if (p.leaf) { im.layers.set(NOINK); im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: p.mat.map, alphaTest: 0.42, side: THREE.DoubleSide }); }
      parent.add(im); out.push(im); }
    return out; };

  /** a whole model as one group (props, vehicles): shadows on, glass as a plain dark mirror (no transmission pass) */
  const model = async (name: string) => { const g = (await loader.loadAsync(staticFile(`langur/assets/kit/${name}.glb`))).scene; g.traverse((o) => { const me = o as THREE.Mesh; if (!me.isMesh) return; me.castShadow = true; me.receiveShadow = true; const m = me.material as THREE.MeshStandardMaterial;
    if (/glass|vidro/i.test(m.name) && !/light|red|white/i.test(m.name)) me.material = GLASS; else if (m.map) m.map.anisotropy = 8; }); return g; };
  const GLASS = new THREE.MeshStandardMaterial({ color: "#26344E", roughness: 0.08, metalness: 0.9, envMapIntensity: 1.2 });
  /** a clone whose paint materials (matched by name) get their own colour */
  const painted = (src: THREE.Object3D, re: RegExp, col: string, rough = 0.32, metal = 0.35) => { const o = src.clone(true); const made = new Map<THREE.Material, THREE.Material>(); o.traverse((q) => { const me = q as THREE.Mesh; if (!me.isMesh) return; const m = me.material as THREE.MeshStandardMaterial; if (!re.test(m.name)) return; if (!made.has(m)) { const n = m.clone(); n.color.set(col); n.roughness = rough; n.metalness = metal; made.set(m, n); } me.material = made.get(m)!; }); return o; };
  const [ta, tb, tc, taF, tbF, banyan] = await Promise.all([load("tree_a"), load("tree_b"), load("tree_c"), load("tree_a_far"), load("tree_b_far"), load("banyan_base")]);
  for (const o of w.proc) o.visible = false;
  // tints multiply the painted yellow-blossom leaf texture: amaltas (as painted), gulmohar, bougainvillea, and three plain greens
  const GREEN = ["#86D45C", "#6CC050", "#5AAE4C", "#9ADA62"], BLOOM = ["#FFF2B0", "#FF8A62", "#FFF2B0", "#FF9ABE"];
  const tintOf = (i: number, bloom: number) => (hs(i, 3) < bloom ? BLOOM[Math.floor(hs(i, 5) * BLOOM.length)] : GREEN[Math.floor(hs(i, 7) * GREEN.length)]);
  const K = 1.45;   // model height 7.5 m against the old 11.5 m primitive at scale 1
  const split = (pts: Pt[], n: number) => { const g: Pt[][] = Array.from({ length: n }, () => []); pts.forEach((p, i) => g[Math.floor(hs(i, 11) * n) % n].push([p[0], p[1], p[2] * K, hs(i, 13) * 6.28, p[4]])); return g; };
  { const near = [...w.kitPts.trees, ...(w.kitPts.garden ?? [])], [a, b, cc] = split(near, 3); put(ta, a, w.root, (i) => tintOf(i, 0.34)); put(tb, b, w.root, (i) => tintOf(i + 50, 0.34)); put(tc, cc, w.root, () => "#FFFFFF"); }
  { const mid = w.kitPts.trees2.filter((p) => Math.abs(p[1]) < 70), far = w.kitPts.trees2.filter((p) => Math.abs(p[1]) >= 70);   // the far model shows bare branches at 30 m
    { const [a, b] = split(mid, 2); put(ta, a, w.root, (i) => tintOf(i + 9, 0.22)); put(tb, b, w.root, (i) => tintOf(i + 70, 0.22)); }
    { const [a, b] = split(far, 2); put(taF, a, w.root, (i) => tintOf(i + 9, 0.2)); put(tbF, b, w.root, (i) => tintOf(i + 70, 0.2)); } }
  // the banyan: the scanned root flare at the foot of the trunk, a crown of eleven leaf masses
  { const F = w.feed; put(banyan, [[0, 0, 2.5, 0.6, 0.45]], F);
    const crown: Pt[] = [[0, 0, 2.3, 0, 6.2]]; for (let i = 0; i < 10; i++) { const a = i * 0.63 + 0.2, r = i < 6 ? 6.4 : 3.6; crown.push([Math.cos(a) * r * 1.15, Math.sin(a) * r, 1.5 + hs(i, 2) * 0.5, i * 1.7, i < 6 ? 2.6 + hs(i, 4) * 1.2 : 5.2]); }
    for (let i = 0; i < 9; i++) { const a3 = i * 0.7 + 0.35; crown.push([Math.cos(a3) * 4.4 * 1.1, Math.sin(a3) * 4.4, 1.25 + hs(i, 12) * 0.35, i * 2.3, 0.2 + hs(i, 14) * 1.2]); } for (let i = 0; i < 5; i++) { const a3 = i * 1.26; crown.push([Math.cos(a3) * 2.0, Math.sin(a3) * 2.0, 1.3, i * 1.1, 1.0]); }   /* a low inner ring: the trunks' branches sit inside leaves from every angle */
    put(ta, crown, F, (i) => ["#5FB04C", "#6CBE52", "#58A848"][i % 3], true);
    // a banyan stands on many fused trunks: six branching trunks round a core in place of one cylinder
    const tr: Pt[] = []; for (let i = 0; i < 6; i++) { const a2 = i * 1.047 + 0.3; tr.push([Math.cos(a2) * (0.4 + hs(i, 8) * 0.35), Math.sin(a2) * (0.4 + hs(i, 9) * 0.35), 1.7 + hs(i, 6) * 0.3, i * 2.1, 0.3]); }
    for (const p of ta) if (!p.leaf) { const im = new THREE.InstancedMesh(p.geo, p.mat, tr.length); tr.forEach(([x, z, s2, ry, y], i) => { d.position.set(x, y ?? 0, z); d.scale.set(s2 * 1.5, s2 * 0.82, s2 * 1.5); /* short and thick: every branch stays inside the crown (a longer trunk left a bare branch against the sky) */ d.rotation.set(0, ry ?? 0, 0); d.updateMatrix(); im.setMatrixAt(i, d.matrix); }); im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; F.add(im); } }
  // the scanned root flare takes the bark's brown; lamp posts; shrubs bushing out of the clipped hedge cores
  for (const p of banyan) p.mat.color.set("#C89468");
  { const lamp = await load("lamp_post"); for (const o of w.procLamps) o.visible = false; for (const p of lamp) if (/glass/i.test(p.mat.name)) { p.mat = new THREE.MeshStandardMaterial({ color: "#FFF4C8", emissive: new THREE.Color("#FFD880"), emissiveIntensity: 1.6 }); } else { p.mat.color.set("#2A2C3A"); p.mat.roughness = 0.45; p.mat.metalness = 0.6; }
    put(lamp, w.kitPts.lamps.map(([x, z]) => [x, z, 1.42, 0] as Pt)); }
  { const [sa, sb] = await Promise.all([load("shrub_a", 0.14), load("shrub_b", 0.14)]); const A: Pt[] = [], B: Pt[] = []; let n = 0;
    for (const [cx, cz, len] of w.hedgeRuns) for (let x = -len / 2 + 0.5; x < len / 2; x += 1.05) { n++; (n % 2 ? A : B).push([cx + x + (hs(n, 2) - 0.5) * 0.3, cz + (hs(n, 3) - 0.5) * 0.5, 1.25 + hs(n, 4) * 0.4, hs(n, 5) * 6.28, 0.42 + hs(n, 6) * 0.12]); }
    const tint = (i: number) => ["#B8F08A", "#A0E078", "#C8F890"][i % 3]; put(sa, A, w.root, tint); put(sb, B, w.root, tint); }
  // traffic and the motorcade: modelled cars in place of the box cars
  { const [toon, sedan, bus, jeep] = await Promise.all([model("car_toon"), model("car_sedan"), model("bus"), model("jeep")]);
    const fit = (o: THREE.Object3D, k: number, ry: number) => { const g = new THREE.Group(); o.scale.setScalar(k); o.rotation.y = ry; g.add(o); return g; };
    const TOON = ["#F4F0E4", "#FFD21E", "#2E6ACA", "#E8483A", "#F4F0E4", "#1FAE8A"];
    w.cars.forEach((g, i) => { const kind = i % 4; g.clear();
      g.add(kind === 3 ? fit(painted(bus, /paint/i, "#D8342A", 0.4, 0.2), 0.62, Math.PI / 2) : kind === 2 ? fit(jeep.clone(true), 0.8, Math.PI / 2) : fit(painted(toon, /^X_Color/, TOON[i % TOON.length]), 1.0, Math.PI / 2)); });
    w.convoy.children.forEach((g) => { g.children.slice(0, 7).forEach((c) => { c.visible = false; }); g.add(fit(painted(sedan, /Material_004/, "#16161E", 0.22, 0.6), 0.86, Math.PI / 2)); }); }
  // the government office: modelled ceiling fans on the spinning hubs, filing cabinets along the walls, paper and telephones on the desks
  { const [fan, cab, paper, phone] = await Promise.all([model("ceiling_fan"), model("file_cabinet"), model("paper_stack"), model("telephone")]); const hide = new THREE.MeshBasicMaterial({ visible: false });
    for (const f of w.fans) { f.material = hide; f.castShadow = false; const o = fan.clone(true); o.scale.setScalar(2.7); o.position.y = -0.2; f.add(o); }
    const place = (src: THREE.Object3D, x: number, y: number, z: number, k: number, ry = 0) => { const o = src.clone(true); o.position.set(x, y, z); o.scale.setScalar(k); o.rotation.y = ry; w.off.add(o); return o; };
    for (const s of [-1, 1]) for (let q = 0; q < 5; q++) place(cab, s * 22.0, 0.4, 4.2 + q * 1.15, 1.35, s > 0 ? -Math.PI / 2 : Math.PI / 2);
    for (const x of [-11, 0, 11]) for (const dx of [-1.9, 1.9]) place(cab, x + dx, 0.4, 13.7, 1.35, Math.PI);
    // pendant lamps under the room lights: glowing bulbs in green enamel shades (pools of warm light instead of an even wash)
    { const shade = new THREE.MeshStandardMaterial({ color: "#1F6A54", roughness: 0.35, metalness: 0.3, side: THREE.DoubleSide }), bulb = new THREE.MeshStandardMaterial({ color: "#FFF2CC", emissive: new THREE.Color("#FFD27A"), emissiveIntensity: 2.6 }), cord = new THREE.MeshStandardMaterial({ color: "#2A2630" });
      for (const x of [-15, -5, 5, 15]) for (const z of [3.6, 9.4]) { const g2 = new THREE.Group(); g2.position.set(x, 3.75, z); const sh2 = new THREE.Mesh(new THREE.ConeGeometry(0.62, 0.42, 20, 1, true), shade); sh2.castShadow = true; const b = new THREE.Mesh(new THREE.SphereGeometry(0.17, 12, 10), bulb); b.position.y = -0.16; b.layers.set(NOINK); const c2 = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 1.0, 5), cord); c2.position.y = 0.7; g2.add(sh2, b, c2); w.off.add(g2); } }
    for (let k = 0; k < 4; k++) { const dx = -16.5 + k * 11, dz = 6.2 + (k % 2) * 2.4; place(paper, dx + 0.2, 1.27, dz - 0.25, 2.6, k); place(paper, dx + 0.75, 1.27, dz + 0.1, 2.2, k * 2.1); place(phone, dx - 0.2, 1.27, dz + 0.3, 1.5, 2.6); } }
};
