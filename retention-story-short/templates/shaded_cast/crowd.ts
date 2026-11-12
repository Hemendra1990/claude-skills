// Instanced billboard crowd: each kind is drawn once from the rig into an atlas, then placed many times as camera-facing cards.
import * as THREE from "three";
import { NOINK } from "./ink";
import { person, quad, QPose } from "./cast";
import { RigPose, idle } from "./rig";
import { V3 } from "./dworld";

const PB = { x0: -250, y0: -350, w: 1100, h: 1350, ax: 300, ay: 975, top: 90 }, QB = { x0: -60, y0: -60, w: 1120, h: 820, ax: 500, ay: 660, top: 180 };
/** Form shading for flat cards (2026-11-12, blind review: "the flat cast sits on the stone like stickers, no scene light on it").
 *  The card's blurred alpha (two mip levels) gives a soft outward normal near the silhouette, as if the drawing were gently inflated;
 *  the sun then brightens and warms the edges turned toward it and cools the edges turned away. The flat interior is unchanged.
 *  CARD.sun = the sun direction in card space (x right, y up, z toward the camera), CARD.k = strength; both set once per frame. */
export const CARD = { sun: { value: new THREE.Vector3(0.5, 0.6, 0.6) }, k: { value: 1 }, tint: { value: new THREE.Color(1, 1, 1) } };   // tint: the scene's light on the cast (storm = dim and cool)
export const formShade = (mat: THREE.MeshStandardMaterial, extra = "") => { mat.onBeforeCompile = (sh) => { sh.uniforms.uCardSun = CARD.sun; sh.uniforms.uCardK = CARD.k; sh.uniforms.uCardTint = CARD.tint;
  sh.fragmentShader = sh.fragmentShader.replace("void main() {", "uniform vec3 uCardSun;\nuniform float uCardK;\nuniform vec3 uCardTint;\nvoid main() {").replace("#include <map_fragment>", `#include <map_fragment>
	{ float cH = float(textureSize(map, 0).y); vec2 cpx = 1.0 / vec2(textureSize(map, 0)); float r1 = cH * 0.008, r2 = cH * 0.028, r3 = cH * 0.075, l1 = log2(r1), l2 = log2(r2), l3 = log2(r3);
	  vec2 g1 = vec2(textureLod(map, vMapUv - vec2(cpx.x * r1, 0.0), l1).a - textureLod(map, vMapUv + vec2(cpx.x * r1, 0.0), l1).a, textureLod(map, vMapUv - vec2(0.0, cpx.y * r1), l1).a - textureLod(map, vMapUv + vec2(0.0, cpx.y * r1), l1).a);
	  vec2 g2 = vec2(textureLod(map, vMapUv - vec2(cpx.x * r2, 0.0), l2).a - textureLod(map, vMapUv + vec2(cpx.x * r2, 0.0), l2).a, textureLod(map, vMapUv - vec2(0.0, cpx.y * r2), l2).a - textureLod(map, vMapUv + vec2(0.0, cpx.y * r2), l2).a);
	  vec2 g3 = vec2(textureLod(map, vMapUv - vec2(cpx.x * r3, 0.0), l3).a - textureLod(map, vMapUv + vec2(cpx.x * r3, 0.0), l3).a, textureLod(map, vMapUv - vec2(0.0, cpx.y * r3), l3).a - textureLod(map, vMapUv + vec2(0.0, cpx.y * r3), l3).a);
	  vec3 fn = normalize(vec3((g1 * 0.5 + g2 * 1.0 + g3 * 1.3) * 1.7, 1.0)); float dl = clamp((dot(fn, uCardSun) - uCardSun.z) * 1.7, -1.0, 1.0) * uCardK;
	  diffuseColor.rgb *= dl < 0.0 ? mix(vec3(1.0), vec3(0.44, 0.50, 0.80), -dl) : vec3(1.0) + dl * vec3(0.56, 0.44, 0.26); ${extra} diffuseColor.rgb *= uCardTint; }`).replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n\ttotalEmissiveRadiance *= uCardTint;"); }; mat.customProgramCacheKey = () => "formshade4_" + extra.length; };
/** SHADED CAST (2026-11-12, user chose "shaded cast" after the blind panels): a height map made from the drawing itself. Every region
 *  enclosed by the dark outlines becomes a soft dome (opaque and not ink = high, then blurred at two radii), so head, torso, each limb
 *  and each fold round off separately. `reliefShade` turns it into a tangent-space normal in the card's shader, so the scene's real
 *  sun, sky and lamps shade the character and it can receive real shadows. Resolution independent (gradient taken in texture space). */
export const makeRelief = (cv: HTMLCanvasElement, div = 2) => { const hv = document.createElement("canvas"); hv.width = Math.max(4, Math.round(cv.width / div)); hv.height = Math.max(4, Math.round(cv.height / div)); const hg = hv.getContext("2d")!;
  const tex = new THREE.CanvasTexture(hv); tex.colorSpace = THREE.NoColorSpace; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter; tex.magFilter = THREE.LinearFilter;
  /** cell = height in px of one character on the source canvas (the blur radii follow it) */
  const update = (cell = cv.height) => { const R = (cell / div) * 0.0075; hg.setTransform(1, 0, 0, 1, 0, 0); hg.globalCompositeOperation = "source-over"; hg.globalAlpha = 1; hg.filter = "none"; hg.fillStyle = "#000"; hg.fillRect(0, 0, hv.width, hv.height);
    hg.globalAlpha = 0.5; hg.filter = `grayscale(1) brightness(5) contrast(40) blur(${R.toFixed(1)}px)`; hg.drawImage(cv, 0, 0, hv.width, hv.height);
    hg.globalCompositeOperation = "lighter"; hg.filter = `grayscale(1) brightness(5) contrast(40) blur(${(R * 3.6).toFixed(1)}px)`; hg.drawImage(cv, 0, 0, hv.width, hv.height); hg.filter = "none"; hg.globalAlpha = 1; hg.globalCompositeOperation = "source-over"; tex.needsUpdate = true; };
  return { hv, tex, update }; };
export const RELIEF = { k: { value: 4.4 } };
export const reliefShade = (mat: THREE.MeshStandardMaterial, hgt: THREE.Texture, extra = "") => { const uH = { value: hgt }; mat.onBeforeCompile = (sh) => { sh.uniforms.uHgt = uH; sh.uniforms.uRelief = RELIEF.k; sh.uniforms.uCardTint = CARD.tint;
  sh.fragmentShader = sh.fragmentShader.replace("void main() {", "uniform sampler2D uHgt;\nuniform float uRelief;\nuniform vec3 uCardTint;\nvoid main() {").replace("#include <map_fragment>", `#include <map_fragment>
	diffuseColor.rgb *= uCardTint; ${extra}`).replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n\ttotalEmissiveRadiance *= uCardTint;").replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
	{ vec2 hp = 1.6 / vec2(textureSize(uHgt, 0)); float hL = texture2D(uHgt, vMapUv - vec2(hp.x, 0.0)).r, hR = texture2D(uHgt, vMapUv + vec2(hp.x, 0.0)).r, hD = texture2D(uHgt, vMapUv - vec2(0.0, hp.y)).r, hU = texture2D(uHgt, vMapUv + vec2(0.0, hp.y)).r;
	  vec3 mapN = normalize(vec3((hL - hR) * uRelief, (hD - hU) * uRelief, 1.0));
	  vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 st0 = dFdx(vMapUv), st1 = dFdy(vMapUv); vec3 q1p = cross(q1, normal), q0p = cross(normal, q0);
	  vec3 tT = q1p * st0.x + q0p * st1.x, tB = q1p * st0.y + q0p * st1.y; float det = max(dot(tT, tT), dot(tB, tB)); float sc = det == 0.0 ? 0.0 : inversesqrt(det);
	  normal = normalize(mat3(tT * sc, tB * sc, normal) * mapN); }`); }; mat.customProgramCacheKey = () => "relief" + extra.length; };
/** the sun's yaw, set once per frame: the crowds' invisible shadow twins face it */
export const SUN = { yaw: 0, dx: 0, dz: 0 };   // dx, dz: the sun's horizontal direction (the shadow twin stands 0.6 m behind its card, so a card never shadows itself)
const hs = (n: number) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
export const makeCrowd = (root: THREE.Object3D, whos: string[], pts: V3[], hM: number, isQuad = false, poses?: (RigPose | QPose)[]) => {
  const B = isQuad ? QB : PB, k = 0.5, cw = Math.round(B.w * k), ch = Math.round(B.h * k);
  const cv = document.createElement("canvas"); cv.width = cw * whos.length; cv.height = ch; const g = cv.getContext("2d")!;
  whos.forEach((who, i) => { g.setTransform(k, 0, 0, k, i * cw - B.x0 * k, -B.y0 * k); g.save(); g.beginPath(); g.rect(B.x0, B.y0, B.w, B.h); g.clip(); if (isQuad) quad(g, who, (poses?.[i] ?? {}) as QPose, 0); else person(g, who, (poses?.[i] ?? { ...idle(0, i), blink: 0, expr: "happy" }) as RigPose, 0); g.restore(); });
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const mat = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 1, metalness: 0, emissive: new THREE.Color("#FFFFFF"), emissiveMap: tex, emissiveIntensity: 0.3, color: new THREE.Color(0.55, 0.55, 0.55) }), dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 }), mpu = hM / (B.ay - B.top), o = new THREE.Object3D();
  const rel = makeRelief(cv, 2); rel.update(ch); reliefShade(mat, rel.tex); mat.emissiveIntensity = 0.1; mat.roughness = 0.82; mat.color.setRGB(0.86, 0.86, 0.86);
  const sets = whos.map((_, i) => { const geo = new THREE.PlaneGeometry(B.w * mpu, B.h * mpu); geo.translate((B.x0 + B.w / 2 - B.ax) * mpu, (B.ay - (B.y0 + B.h / 2)) * mpu, 0); const uv = geo.attributes.uv; for (let j = 0; j < uv.count; j++) uv.setX(j, (i + uv.getX(j)) / whos.length);
    const idx = pts.map((_, j) => j).filter((j) => j % whos.length === i); { const nr = geo.attributes.normal; for (let q = 0; q < nr.count; q++) nr.setXYZ(q, 0, 0.34, 0.94); }
    const im = new THREE.InstancedMesh(geo, mat, idx.length); { const cc = new THREE.Color(); idx.forEach((j, q) => { const v = 0.84 + 0.3 * hs(j * 3.1 + 7); im.setColorAt(q, cc.setRGB(v, v * (0.97 + 0.06 * hs(j * 5.3)), v)); }); } im.receiveShadow = true; im.layers.set(NOINK); im.frustumCulled = false; root.add(im);
    const sm = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide, colorWrite: false, depthWrite: false }), idx.length); sm.customDepthMaterial = dmat; sm.castShadow = true; sm.layers.set(NOINK); sm.frustumCulled = false; root.add(sm); return { im, sm, idx }; });
  // a soft dark contact patch under each member (blind review: "the crowd has weak contact shadows")
  const bcv = document.createElement("canvas"); bcv.width = bcv.height = 64; { const bg = bcv.getContext("2d")!, gr = bg.createRadialGradient(32, 32, 3, 32, 32, 31); gr.addColorStop(0, "rgba(12,12,40,0.6)"); gr.addColorStop(0.6, "rgba(12,12,40,0.26)"); gr.addColorStop(1, "rgba(12,12,40,0)"); bg.fillStyle = gr; bg.fillRect(0, 0, 64, 64); }
  const blobs = new THREE.InstancedMesh(new THREE.PlaneGeometry(hM * 0.72, hM * 0.36).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(bcv), transparent: true, depthWrite: false }), pts.length); blobs.layers.set(NOINK); blobs.renderOrder = 2; blobs.frustumCulled = false; root.add(blobs);
  /** move = optional per-member position at this frame; members within clearR of the camera are hidden (a card at the lens fills the frame) */
  const update = (cam: THREE.Vector3, move?: (p: V3, j: number) => V3, clearR = 4) => { for (const { im, sm, idx } of sets) { idx.forEach((j, q) => { const p = move ? move(pts[j], j) : pts[j], near = Math.hypot(cam.x - p[0], cam.z - p[2]) < clearR && Math.abs(cam.y - p[1]) < 4;
      o.position.set(p[0], p[1], p[2]); o.rotation.set(0, Math.atan2(cam.x - p[0], cam.z - p[2]), 0); const sz = 0.9 + 0.2 * hs(j * 1.7 + 3); o.scale.setScalar(near ? 0.0001 : sz); o.updateMatrix(); im.setMatrixAt(q, o.matrix); o.position.set(p[0] - SUN.dx * 0.6, p[1], p[2] - SUN.dz * 0.6); o.rotation.set(0, SUN.yaw, 0); o.updateMatrix(); sm.setMatrixAt(q, o.matrix); o.position.set(p[0], p[1], p[2]); o.position.y = p[1] + 0.045; o.rotation.set(0, Math.atan2(cam.x - p[0], cam.z - p[2]), 0); o.scale.setScalar(near || p[1] < -0.5 ? 0.0001 : sz); o.updateMatrix(); blobs.setMatrixAt(j, o.matrix); }); im.instanceMatrix.needsUpdate = true; sm.instanceMatrix.needsUpdate = true; } blobs.instanceMatrix.needsUpdate = true; };
  const show = (v: boolean) => { for (const s of sets) { s.im.visible = v; s.sm.visible = v; } blobs.visible = v; };
  return { update, show, mat };
};
