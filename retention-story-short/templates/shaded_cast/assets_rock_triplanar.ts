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
import { loadGKit } from "./gkit";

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
  const macro = (m: THREE.Material, sc: number, foot = 0, amp = 0.26, slab: [number, number] | null = null, tri = 0) => { const SMP = (off: string, bias: string) => tri ? `triS(${off}, ${bias})` : `texture2D(map, vMapUv + ${off}, ${bias})`; const s2 = m as THREE.MeshStandardMaterial; s2.onBeforeCompile = (sh) => {
    sh.uniforms.uWet = WET; sh.vertexShader = sh.vertexShader.replace("void main() {", "varying vec3 vWp;\nvarying vec3 vWn;\nvoid main() {").replace("#include <project_vertex>", "#include <project_vertex>\n\tvec4 wp4 = vec4(transformed, 1.0);\n\t#ifdef USE_INSTANCING\n\twp4 = instanceMatrix * wp4;\n\t#endif\n\tvWp = (modelMatrix * wp4).xyz; vWn = normalize(mat3(modelMatrix) * objectNormal);");
    sh.fragmentShader = sh.fragmentShader.replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\n\troughnessFactor = mix(roughnessFactor, 0.05, gPud);").replace("void main() {", `varying vec3 vWp;
uniform float uWet;
float gPud = 0.0;
varying vec3 vWn;
${tri ? `float gBump = 0.0;
vec4 triAt(float S, vec2 off, float bias) { vec3 n = abs(normalize(vWn)); n = n * n * n * n; n /= (n.x + n.y + n.z); return texture2D(map, vWp.zy / S + off, bias) * n.x + texture2D(map, vWp.xz / S + off, bias) * n.y + texture2D(map, vWp.xy / S + off, bias) * n.z; }
vec4 triS(vec2 off, float bias) { return triAt(${tri.toFixed(2)}, off, bias); }` : ""}
float h31(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vn(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void main() {`).replace("#include <map_fragment>", `#ifdef USE_MAP
	float mN = vn(vWp * ${sc.toFixed(3)}) * 0.65 + vn(vWp * ${(sc * 2.7).toFixed(3)}) * 0.35;
	vec4 sampledDiffuseColor = mix(${SMP("vec2(0.0)", "0.0")}, ${SMP("vec2(0.37, 0.61)", "0.0")}, smoothstep(0.46, 0.56, mN));
	sampledDiffuseColor = mix(sampledDiffuseColor, ${SMP("vec2(0.0)", "5.0")}, 0.42 * smoothstep(28.0, 110.0, distance(vWp, cameraPosition)));   // far away the repeat is all the eye sees: fade to the stone's mean tone
	sampledDiffuseColor.rgb *= 0.93 + 0.14 * vn(vWp * 1.7 + 3.0);
	sampledDiffuseColor.rgb *= ${(1 - amp / 2).toFixed(3)} + ${amp.toFixed(3)} * vn(vWp * ${(sc * 0.33).toFixed(3)} + 7.0);
	${foot > 0 ? `sampledDiffuseColor.rgb *= mix(vec3(0.66, 0.62, 0.6), vec3(1.0), smoothstep(0.0, ${foot.toFixed(2)}, vWp.y + (mN - 0.5) * 1.2));` : ""}
	${slab ? `{ vec2 sp = vWp.xz / vec2(${slab[0].toFixed(2)}, ${slab[1].toFixed(2)}); sp.x += 0.5 * floor(sp.y); vec2 fr = fract(sp); vec2 dj = min(fr, 1.0 - fr) * vec2(${slab[0].toFixed(2)}, ${slab[1].toFixed(2)}); vec2 aw = fwidth(vWp.xz); float jw = 0.012 + 0.5 * max(aw.x, aw.y);
	  float jx = 1.0 - smoothstep(jw, jw * 2.2, dj.x), jz = 1.0 - smoothstep(jw, jw * 2.2, dj.y); float jn = max(jx, jz) * clamp(0.03 / max(aw.x, aw.y), 0.0, 1.0); float tn = h31(vec3(floor(sp), 3.0));
	  sampledDiffuseColor.rgb *= (0.84 + 0.32 * tn) * (0.9 + 0.2 * vn(vWp * 5.5)) * mix(vec3(1.0), vec3(1.06, 0.98, 0.9), h31(vec3(floor(sp), 9.0)));
	  float lip = (1.0 - smoothstep(jw * 2.2, jw * 5.0, min(dj.x, dj.y))) * (1.0 - max(jx, jz)); sampledDiffuseColor.rgb *= 1.0 + 0.16 * lip * clamp(0.03 / max(aw.x, aw.y), 0.0, 1.0);   // worn light edge beside each joint
	  sampledDiffuseColor.rgb = mix(sampledDiffuseColor.rgb, sampledDiffuseColor.rgb * vec3(0.36, 0.33, 0.36), jn * 0.9);
	  gPud = uWet * smoothstep(0.5, 0.62, vn(vWp * 0.42 + 11.0)) * (1.0 - jn); sampledDiffuseColor.rgb *= 1.0 - 0.42 * gPud; }` : ""}
	${tri ? `{ float dCam = distance(vWp, cameraPosition); float fn = dot(triAt(${(tri / 2.6).toFixed(2)}, vec2(0.13, 0.41), 0.0).rgb, vec3(0.333)) / max(0.02, dot(triAt(${(tri / 2.6).toFixed(2)}, vec2(0.13, 0.41), 5.0).rgb, vec3(0.333)));
	  float kf = 1.0 - smoothstep(9.0, 36.0, dCam); sampledDiffuseColor.rgb *= mix(1.0, clamp(fn, 0.6, 1.6) * 1.04, 0.42 * kf);
	  gBump = (dot(sampledDiffuseColor.rgb, vec3(0.333)) * 0.5 + clamp(fn, 0.5, 1.7) * 0.12 * kf) * (1.0 - smoothstep(30.0, 110.0, dCam)); }` : ""}
	diffuseColor *= sampledDiffuseColor;
#endif`);
    if (tri) sh.fragmentShader = sh.fragmentShader.replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
	{ vec3 bdx = dFdx(-vViewPosition), bdy = dFdy(-vViewPosition); float bhx = dFdx(gBump), bhy = dFdy(gBump); vec3 br1 = cross(bdy, normal), br2 = cross(normal, bdx); float bdet = dot(bdx, br1);
	  vec3 bgrad = sign(bdet) * (bhx * br1 + bhy * br2); normal = normalize(abs(bdet) * normal - 0.045 * bgrad); }`); }; s2.customProgramCacheKey = () => `macro7_${sc}_${foot}_${amp}_${slab ? slab.join("x") : ""}_${tri}`; s2.needsUpdate = true; };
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

  // Gehlaur: pinkish quartzite ridge (triplanar, no UVs on the height field), dry earth, stony path, mud walls, thatch
  { const G = w.gh.G; const colOnly = async (m: THREE.MeshStandardMaterial, name: string, tint: string, rep: [number, number]) => { m.map = await T(name, "col", rep); m.color.set(tint); m.needsUpdate = true; };
    const gain = (m: THREE.MeshStandardMaterial, r: number, g2: number, b: number) => () => { m.color.setRGB(r, g2, b); };   // the photographed colours are dark (luma 0.2-0.5): lift each to its target tone
    jobs.push(colOnly(G.rock, "rock_face_032k", "#FFFFFF", [1, 1]).then(gain(G.rock, 1.36, 1.38, 1.5)).then(() => macro(G.rock, 0.12, 0, 0.34, null, 4.2)),
      real(G.earth, "dry_ground_rocks2k", "#FFFFFF", [520, 520], 0.7).then(gain(G.earth, 1.4, 1.5, 1.6)).then(() => macro(G.earth, 0.06, 0, 0.34)),
      real(G.path, "dry_ground_rocks2k", "#FFFFFF", [1.6, 22], 0.8).then(gain(G.path, 1.78, 1.86, 1.96)),
      real(G.mud, "clay_plaster2k", "#FFFFFF", [1.6, 1], 0.8).then(gain(G.mud, 1.9, 1.56, 1.5)), real(G.mudB, "clay_plaster2k", "#FFFFFF", [1.6, 1], 0.8).then(gain(G.mudB, 2.05, 2.1, 2.1)),
      real(G.thatch, "thatch_roof_angled2k", "#FFFFFF", [3, 1.4], 1).then(gain(G.thatch, 2.7, 2.3, 1.4)), pbr(G.tar, "clean_asphalt", "#4E4E5A", [3, 80], 0.6)); }
  jobs.push(Promise.all(jobs.slice()).then(() => { worldUV(w.S.panel, 2.4); worldUV(w.S.wall, 3.0); for (const m of [w.S.red, w.S.redD, w.S.cream, w.S.creamD]) macro(m, 0.21, 1.5); macro(w.M.road, 0.1, 0, 0.22, [1.8, 0.9]); macro(w.S.pave, 0.13, 0, 0.26, [0.8, 0.8]); macro(w.S.terrace, 0.16, 0, 0.26, [0.9, 0.9]); macro(w.S.dome, 0.3, 0, 0.3); macro(w.M.grass, 0.09, 0, 0.42); }));
  jobs.push(loadGKit(w));
  await Promise.all(jobs);
};
