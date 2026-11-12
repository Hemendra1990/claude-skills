// Real assets in the three.js world (2026-11-12, user: "he has used assets using threejs, can you try that too").
// All files are CC0 from Poly Haven (public/langur/assets, manifest.json lists them):
//  - photographic PBR sets (detail colour that our palette tints, normal map, roughness map) laid on the existing materials,
//  - a sky HDRI as scene.environment for image-based light,
//  - GLTF models placed in the world (benches, picnic tables, planters, potted plants, crates, bananas).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { staticFile } from "remotion";
import { DWorld, D, V3 } from "./dworld";
import { NOINK } from "./ink";
import { loadKit } from "./bk";

const A = (p: string) => staticFile("langur/assets/" + p);
/** 0 dry, 1 raining: puddles darken the paving and turn it glossy */
export const WET = { value: 0 };
export const loadAssets = async (w: DWorld, scene: THREE.Scene, gl: THREE.WebGLRenderer) => {
  const tl = new THREE.TextureLoader(), gltf = new GLTFLoader();
  const imgs = new Map<string, Promise<THREE.Texture>>();
  const T = async (name: string, kind: "det" | "col" | "nor" | "rough", rep: [number, number]) => { const key = `tex/${name}_${kind}.jpg`; if (!imgs.has(key)) imgs.set(key, tl.loadAsync(A(key))); const t = (await imgs.get(key)!).clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; t.colorSpace = kind === "det" || kind === "col" ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.repeat.set(rep[0], rep[1]); t.needsUpdate = true; return t; };
  /** photographic detail under our colour: map = neutral detail tinted by `tint`, plus the real normal and roughness maps */
  const pbr = async (m: THREE.Material, name: string, tint: string, rep: [number, number] = [1, 1], ns = 1) => { const s = m as THREE.MeshStandardMaterial; const [d, n, r] = await Promise.all([T(name, "det", rep), T(name, "nor", rep), T(name, "rough", rep)]);
    s.map = d; s.normalMap = n; s.normalScale.set(ns, ns); s.roughnessMap = r; s.roughness = 1; s.bumpMap = null; s.color.set(tint); s.needsUpdate = true; };
  /** the stone's own photographed colour (block tone calmed offline, `_col`), lightly tinted: natural materials read as one coherent place */
  const real = async (m: THREE.Material, name: string, tint: string, rep: [number, number] = [1, 1], ns = 1) => { const s = m as THREE.MeshStandardMaterial; const [d, n, r] = await Promise.all([T(name, "col", rep), T(name, "nor", rep), T(name, "rough", rep)]);
    s.map = d; s.normalMap = n; s.normalScale.set(ns, ns); s.roughnessMap = r; s.roughness = 1; s.bumpMap = null; s.color.set(tint); s.needsUpdate = true; };
  /** breaks the repeat of a tiled surface (blind review: "stone visibly tiles"): two offset samples of the map mixed by world-space noise, broad
   *  light and dark patches a few metres across, and (walls) grime rising from the ground */
  const macro = (m: THREE.Material, sc: number, foot = 0, amp = 0.26, slab: [number, number] | null = null) => { const s2 = m as THREE.MeshStandardMaterial; s2.onBeforeCompile = (sh) => {
    sh.uniforms.uWet = WET; sh.vertexShader = sh.vertexShader.replace("void main() {", "varying vec3 vWp;\nvoid main() {").replace("#include <project_vertex>", "#include <project_vertex>\n\tvec4 wp4 = vec4(transformed, 1.0);\n\t#ifdef USE_INSTANCING\n\twp4 = instanceMatrix * wp4;\n\t#endif\n\tvWp = (modelMatrix * wp4).xyz;");
    sh.fragmentShader = sh.fragmentShader.replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\n\troughnessFactor = mix(roughnessFactor, 0.05, gPud);").replace("void main() {", `varying vec3 vWp;
uniform float uWet;
float gPud = 0.0;
float h31(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vn(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void main() {`).replace("#include <map_fragment>", `#ifdef USE_MAP
	float mN = vn(vWp * ${sc.toFixed(3)}) * 0.65 + vn(vWp * ${(sc * 2.7).toFixed(3)}) * 0.35;
	vec4 sampledDiffuseColor = mix(texture2D(map, vMapUv), texture2D(map, vMapUv + vec2(0.37, 0.61)), smoothstep(0.46, 0.56, mN));
	sampledDiffuseColor = mix(sampledDiffuseColor, texture2D(map, vMapUv, 5.0), 0.42 * smoothstep(28.0, 110.0, distance(vWp, cameraPosition)));   // far away the repeat is all the eye sees: fade to the stone's mean tone
	sampledDiffuseColor.rgb *= 0.93 + 0.14 * vn(vWp * 1.7 + 3.0);
	sampledDiffuseColor.rgb *= ${(1 - amp / 2).toFixed(3)} + ${amp.toFixed(3)} * vn(vWp * ${(sc * 0.33).toFixed(3)} + 7.0);
	${foot > 0 ? `sampledDiffuseColor.rgb *= mix(vec3(0.66, 0.62, 0.6), vec3(1.0), smoothstep(0.0, ${foot.toFixed(2)}, vWp.y + (mN - 0.5) * 1.2));` : ""}
	${slab ? `{ vec2 sp = vWp.xz / vec2(${slab[0].toFixed(2)}, ${slab[1].toFixed(2)}); sp.x += 0.5 * floor(sp.y); vec2 fr = fract(sp); vec2 dj = min(fr, 1.0 - fr) * vec2(${slab[0].toFixed(2)}, ${slab[1].toFixed(2)}); vec2 aw = fwidth(vWp.xz); float jw = 0.012 + 0.5 * max(aw.x, aw.y);
	  float jx = 1.0 - smoothstep(jw, jw * 2.2, dj.x), jz = 1.0 - smoothstep(jw, jw * 2.2, dj.y); float jn = max(jx, jz) * clamp(0.03 / max(aw.x, aw.y), 0.0, 1.0); float tn = h31(vec3(floor(sp), 3.0));
	  sampledDiffuseColor.rgb *= (0.84 + 0.32 * tn) * (0.9 + 0.2 * vn(vWp * 5.5)) * mix(vec3(1.0), vec3(1.06, 0.98, 0.9), h31(vec3(floor(sp), 9.0)));
	  float lip = (1.0 - smoothstep(jw * 2.2, jw * 5.0, min(dj.x, dj.y))) * (1.0 - max(jx, jz)); sampledDiffuseColor.rgb *= 1.0 + 0.16 * lip * clamp(0.03 / max(aw.x, aw.y), 0.0, 1.0);   // worn light edge beside each joint
	  sampledDiffuseColor.rgb = mix(sampledDiffuseColor.rgb, sampledDiffuseColor.rgb * vec3(0.36, 0.33, 0.36), jn * 0.9);
	  gPud = uWet * smoothstep(0.5, 0.62, vn(vWp * 0.42 + 11.0)) * (1.0 - jn); sampledDiffuseColor.rgb *= 1.0 - 0.42 * gPud; }` : ""}
	diffuseColor *= sampledDiffuseColor;
#endif`); }; s2.customProgramCacheKey = () => `macro3_${sc}_${foot}_${amp}_${slab ? slab.join("x") : ""}`; s2.needsUpdate = true; };
  /** the map, normal map and roughness map are read in world space (x + z across, y up): a box wall of any length keeps the texture's true scale */
  const worldUV = (m: THREE.Material, per: number) => { const s2 = m as THREE.MeshStandardMaterial; s2.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace("void main() {", "varying vec3 vWp;\nvoid main() {").replace("#include <project_vertex>", "#include <project_vertex>\n\tvWp = (modelMatrix * vec4(transformed, 1.0)).xyz;");
    const sw = (c: string) => c.replace(/vMapUv|vNormalMapUv|vRoughnessMapUv/g, "wUv");
    sh.fragmentShader = sh.fragmentShader.replace("void main() {", `varying vec3 vWp;\nvoid main() {\n\tvec2 wUv = vec2(vWp.x + vWp.z, vWp.y) / ${per.toFixed(2)};`).replace("#include <map_fragment>", sw(THREE.ShaderChunk.map_fragment)).replace("#include <normal_fragment_maps>", sw(THREE.ShaderChunk.normal_fragment_maps)).replace("#include <roughnessmap_fragment>", sw(THREE.ShaderChunk.roughnessmap_fragment)); };
    s2.customProgramCacheKey = () => `worlduv${per}`; s2.needsUpdate = true; };
  const ASH = "sandstone_blocks_052k";   // one large-block ashlar for all the sandstone, at two scales and many tints (the small brick read as a crude tile)
  const jobs: Promise<unknown>[] = [
    real(w.S.red, ASH, "#F08C74", [1.5, 1.5], 0.8), real(w.S.redD, ASH, "#D0705A", [1.5, 1.5], 0.8), real(w.S.cream, ASH, "#FFF6E4", [1.6, 1.6], 0.8), real(w.S.creamD, ASH, "#F4DCB4", [1.6, 1.6], 0.8),
    pbr(w.M.concrete, "concrete_pavers", "#CCC8D8"), pbr(w.M.wood, "oak_wood_planks", "#CC8840"), pbr(w.M.woodD, "oak_wood_planks", "#8A4E26"),
    pbr(w.S.panel, "oak_wood_planks2k", "#B46C34", [1.4, 1.4]), pbr(w.S.dome, "plastered_wall", "#F8B45C", [5, 3], 0.6), pbr(w.S.wall, "plastered_wall", "#BFD8C6", [2, 2], 0.7).then(() => { (w.S.wall as THREE.MeshStandardMaterial).emissiveIntensity = 0.06; }), (async () => { w.S.deskTop.map = await T("oak_wood_planks2k", "det", [2, 1]); w.S.deskTop.needsUpdate = true; })(),
    (async () => { w.S.parquet.map = await T("oak_wood_planks2k", "det", [6, 4.2]); w.S.parquet.normalMap = await T("oak_wood_planks2k", "nor", [6, 4.2]); w.S.parquet.needsUpdate = true; })(), pbr(w.S.curtain, "quatrefoil_jacquard_fabric", "#C02440", [2, 6], 0.6),
    pbr(w.M.trunk, "bark_brown_02", "#C47E4C", [1, 2]), pbr(w.M.grass, "leafy_grass", "#6CBC52", [400, 400], 0.6), pbr(w.S.pave, "plastered_wall", "#F2CDAA", [260, 1.2], 0.5), pbr(w.S.terrace, "plastered_wall", "#F0D2B0", [3, 3], 0.5),
    // the avenue is paved in big flagstones (the plain asphalt read as an untextured grey floor under the characters)
    pbr(w.M.road, "plastered_wall", "#E4D6C2", [7, 550], 0.5),   // fine grain only: the slabs and their joints are drawn in the shader (macro slab), crisp at any distance
    (async () => { const hdr = await new RGBELoader().loadAsync(A("hdri/kloofendal_48d_partly_cloudy_puresky_1k.hdr")); hdr.mapping = THREE.EquirectangularReflectionMapping; const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromEquirectangular(hdr).texture; hdr.dispose(); pm.dispose();
      const gls = w.S.glass as THREE.MeshStandardMaterial; gls.envMap = scene.environment; gls.envMapIntensity = 1.25; gls.needsUpdate = true; })(),
  ];
  const model = async (name: string) => { const g = (await gltf.loadAsync(A(`models/${name}/${name}.gltf`))).scene; g.traverse((o) => { const me = o as THREE.Mesh; if (me.isMesh) { me.castShadow = true; me.receiveShadow = true; } }); return g; };
  const put = (src: THREE.Object3D, p: V3, ry = 0, k = 1, parent: THREE.Object3D = w.root) => { const o = src.clone(); o.position.set(p[0], p[1], p[2]); o.rotation.y = ry; o.scale.setScalar(k); parent.add(o); return o; };
  const g = D.gate, o = D.off, pm = D.pmo, F = D.feed;
  jobs.push((async () => {
    const [bench, table, planter, plant, crate, bananas, cbox, chair, igate, cart, basket, bin, horse, pot] = await Promise.all(["painted_wooden_bench", "wooden_picnic_table", "planter_box_01", "potted_plant_02", "wooden_crate_01", "bananas", "cardboard_box_01", "GreenChair_01", "large_iron_gate", "CoffeeCart_01", "wicker_basket_01", "metal_trash_can", "horse_statue_01", "brass_pot_01"].map(model)); const [lamp, binder] = await Promise.all(["desk_lamp_arm_01", "binder_notebook"].map(model));
    void lamp; for (let q = 0; q < 3; q++) put(binder, [-0.95, 1.6 + q * 0.13, 6.05], 0.3 + q * 0.25, 2.6, w.pmo);
    w.models.box = cbox; w.models.bananas = bananas;   // hero props, cloned into hands by LangurShort
    // the Prime Minister's armchair, the council's iron gate leaves, a street cart, a banana basket, bins, a bronze horse before Parliament
    w.pmChair.visible = false; { const ch = put(chair, [0, 0.4, 8.7], Math.PI, 2.7, w.pmo); ch.traverse((q) => { const me = q as THREE.Mesh; if (me.isMesh) { const m2 = (me.material as THREE.MeshStandardMaterial).clone(); m2.color.setRGB(2.1, 2.3, 2.1); m2.envMapIntensity = 1.6; me.material = m2; } }); } for (const s of [-1, 1]) put(plant, [s * 5.3, 1.2, 9.6], s, 3.0, w.pmo); put(pot, [1.9, 1.6, 6.9], 0, 1.0, w.pmo);
    for (const s of [-1, 1]) put(igate, [g[0] + 2.9, 0, s * 6.25], s * 0.18 + Math.PI / 2, 1.9);
    put(cart, [31, 0, -11.9], 0, 1.15); put(cart, [F[0] - 12.5, 0, F[2] + 9.6], 0.2, 1.15); put(basket, [F[0] - 2.7, 0.5, F[2] + 2.5], 0.4, 2.2); put(bananas, [F[0] - 2.7, 0.7, F[2] + 2.5], 1, 1.2);
    for (const p of [[-81.5, 0, -12.9], [22, 0, 12.9], [F[0] + 13, 0, F[2] + 9.6]] as V3[]) put(bin, p, 0, 0.9);
    { const pl = w.box(3.2, 2.6, 2.2, w.S.cream, D.par[0] + 2, 1.3, D.par[2] + 46); void pl; put(horse, [D.par[0] + 2, 2.6, D.par[2] + 46], 0.5, 17); }
    if (w.benchBoxes) w.benchBoxes.visible = false;
    for (const [x, z, s] of w.benchPts) put(bench, [x, 0, z], s > 0 ? Math.PI : 0, 1.25);
    for (const p of [[o[0] - 10, 0, o[2] - 7], [o[0] + 13, 0, o[2] - 7.5], [F[0] + 10, 0, F[2] - 3]] as V3[]) put(table, p, 0.3, 1.0);
    const spots: V3[] = [[g[0] + 7.4, 0, 12.2], [g[0] + 7.4, 0, -12.2], [o[0] - 23.6, 0, o[2] - 1.6], [o[0] + 23.6, 0, o[2] - 1.6], [pm[0] - 10.2, 0, pm[2] - 1.4], [pm[0] + 10.2, 0, pm[2] - 1.4], [-91.6, 0, -12.7], [-84.4, 0, -12.7], [F[0] - 4.6, 0, F[2] + 8.2], [F[0] + 4.6, 0, F[2] + 8.2]];
    spots.forEach((p, i) => { put(planter, p, i % 2 ? 0.2 : -0.2, 1.7); put(plant, [p[0], 0.62, p[2]], i * 1.3, 1.25); });
    for (const [x, z, n] of [[g[0] + 6, -13.6, 3], [F[0] - 9.6, F[2] + 4.2, 2], [o[0] - 24.5, o[2] - 3.2, 2], [44, -13.8, 3]] as [number, number, number][]) for (let k = 0; k < n; k++) put(crate, [x + (k % 2) * 0.2, k * 0.58, z], k * 0.5, 1.4);
    if (w.cartBananas) w.cartBananas.visible = false;
    if (w.cartG) for (const [bx, bz, r] of [[-0.55, 0.1, 0.4], [0.45, -0.15, 2.2], [0, 0.35, 4]] as [number, number, number][]) put(bananas, [bx, 1.1, bz], r, 2.0, w.cartG);
  })());
  jobs.push(Promise.all(jobs.slice()).then(() => { worldUV(w.S.panel, 2.4); worldUV(w.S.wall, 3.0); for (const m of [w.S.red, w.S.redD, w.S.cream, w.S.creamD]) macro(m, 0.21, 1.5); macro(w.M.road, 0.1, 0, 0.22, [1.8, 0.9]); macro(w.S.pave, 0.13, 0, 0.26, [0.8, 0.8]); macro(w.S.terrace, 0.16, 0, 0.26, [0.9, 0.9]); macro(w.S.dome, 0.3, 0, 0.3); macro(w.M.grass, 0.09, 0, 0.42); }));
  jobs.push(loadKit(w));
  await Promise.all(jobs);
};
