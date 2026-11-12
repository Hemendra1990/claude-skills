// "Why India Pays Men to Scream Like Monkeys": open world + live actors + post chain + captions.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, Img, staticFile, delayRender, continueRender, cancelRender } from "remotion";
import { loadAssets, WET as WETU } from "./assets";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode, VignetteEffect, HueSaturationEffect, BrightnessContrastEffect, Effect, EffectAttribute, EffectPass, DepthOfFieldEffect } from "postprocessing";
// @ts-expect-error n8ao ships no type declarations
import { N8AOPostPass } from "n8ao";
import { InkPass, NOINK } from "./ink";
import { buildDWorld, applyLight } from "./dworld";
import { makeActor } from "./actors";
import { addDExtras } from "./dextras";
import { SUN, CARD } from "./crowd";
import { PROP3D, makeTiffin, makePhone, makeBox } from "./props3d";
import CAPS from "./captions.json";
import { ACTORS, castAt, camAt, lightAt, worldAt, TOTAL } from "./dstory";

const WET = new THREE.Color("#8A92AE");
export class GammaEffect extends Effect {
  constructor(g = 1.3) { super("GammaEffect", "uniform float g; void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) { outputColor = vec4(pow(max(inputColor.rgb, vec3(0.0)), vec3(g)), inputColor.a); }", { uniforms: new Map([["g", new THREE.Uniform(g)]]) }); }
}
/** split tone: shadows lean cool, highlights lean warm (the classic complementary film grade) */
export class SplitToneEffect extends Effect {
  constructor(k = 1) { super("SplitToneEffect", "uniform float k; void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) { vec3 c = inputColor.rgb; float l = dot(c, vec3(0.299, 0.587, 0.114)); c += k * mix(vec3(-0.018, 0.0, 0.034), vec3(0.034, 0.014, -0.022), smoothstep(0.2, 0.8, l)); outputColor = vec4(clamp(c, 0.0, 1.0), inputColor.a); }", { uniforms: new Map([["k", new THREE.Uniform(k)]]) }); }
}
/** unsharp mask: the last pass, so textures, outlines and card edges all read crisp on a phone */
export class SharpenEffect extends Effect {
  constructor(k = 0.5) { super("SharpenEffect", "uniform float k; void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) { vec3 n = texture2D(inputBuffer, uv + vec2(0.0, texelSize.y)).rgb + texture2D(inputBuffer, uv - vec2(0.0, texelSize.y)).rgb + texture2D(inputBuffer, uv + vec2(texelSize.x, 0.0)).rgb + texture2D(inputBuffer, uv - vec2(texelSize.x, 0.0)).rgb; outputColor = vec4(clamp(inputColor.rgb * (1.0 + 4.0 * k) - n * k, 0.0, 1.0), inputColor.a); }", { attributes: EffectAttribute.CONVOLUTION, uniforms: new Map([["k", new THREE.Uniform(k)]]) }); }
}
export const LANGUR_FRAMES = TOTAL;
const Inner: React.FC<{ onAssets: () => void }> = ({ onAssets }) => {
  const { camera, scene, gl, advance } = useThree();
  const f = useCurrentFrame();
  const { world, ex } = useMemo(() => { const world = buildDWorld(); return { world, ex: addDExtras(world) }; }, []);
  const actors = useMemo(() => Object.fromEntries(ACTORS.map((a) => { const ac = makeActor(a.id, a.quad ? "quad" : "person", a.who, a.h, a.res ?? 1.25); ac.mesh.visible = false; world.root.add(ac.mesh, ac.blob, ac.caster); return [a.id, ac]; })), [world]);
  // the outer component holds the render (a hold created in here comes too late: stills were captured before the assets arrived)
  const [, setReady] = React.useState(0);   // re-runs this component's per-frame logic once the assets exist (3D props, model slots)
  React.useEffect(() => { loadAssets(world, scene, gl).then(() => { setReady(1); setTimeout(() => { advance(performance.now()); requestAnimationFrame(() => onAssets()); }, 60); }).catch((e) => cancelRender(e)); }, [world, scene, gl, advance, onAssets]);
  useMemo(() => { scene.fog = new THREE.Fog(new THREE.Color("#C4ECFF"), 140, 1500); gl.shadowMap.type = THREE.PCFSoftShadowMap; }, [scene, gl]);
  const cam = camera as THREE.PerspectiveCamera;
  const c = camAt(f); cam.fov = c.fov; cam.near = 0.15; cam.far = 6000; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); cam.layers.enable(NOINK);
  const w = worldAt(f), t = w.t, l = lightAt(f), look = new THREE.Vector3(...c.look), near = cam.position.distanceTo(look) > 60 ? cam.position.clone().lerp(look, 0.25) : look;
  applyLight(world, l, near); scene.environmentIntensity = 0.32 * (1 - 0.7 * l.night - 0.3 * l.storm);
  const fog = scene.fog as THREE.Fog; fog.color.set(l.fog); fog.near = l.fogN; fog.far = l.fogF;
  { const gl2 = world.S.glass as THREE.MeshStandardMaterial; gl2.emissive.set("#FFB45A"); gl2.emissiveIntensity = l.storm * 3.6; for (const pl of world.stormLights) pl.intensity = l.storm * 30;
    const rd = world.M.road as THREE.MeshStandardMaterial; rd.roughness = 1 - 0.5 * l.storm; rd.envMapIntensity = 1 + 0.5 * l.storm; rd.color.set("#E4D6C2").lerp(WET, l.storm * 0.75); }
  WETU.value = l.storm;
  world.setRain(cam.position, t, l.storm); world.setTraffic(t, w.traffic ? 1 : 0); world.setFans(t); world.sky.position.copy(cam.position); world.M.water.map!.offset.set(t * 0.012, t * 0.02);
  world.setTrain(w.train); world.summit.visible = w.sumOn; world.convoy.visible = w.sumOn; world.convoy.position.x = w.convoy; world.setNotice(w.notice);
  w.cut.forEach((c, i) => { const g = world.cutouts[i]; g.visible = c.on; g.position.set(c.x, c.y, -8.4); g.rotation.x = -c.tilt; });
  world.jail.visible = w.jailOn; world.jail.position.set(...w.jail); world.setPaper(w.paperC, w.paper, t);
  SUN.yaw = Math.atan2(Math.cos(l.az), Math.sin(l.az)); { const v = cam.getWorldDirection(new THREE.Vector3()), n = Math.hypot(v.x, v.z) || 1, fx = -v.x / n, fz = -v.z / n, sx = Math.cos(l.az) * Math.cos(l.el), sy = Math.sin(l.el), sz = Math.sin(l.az) * Math.cos(l.el); CARD.sun.value.set(sx * fz - sz * fx, sy, sx * fx + sz * fz); CARD.k.value = Math.min(1, Math.max(0.35, l.sunI / 5)); CARD.tint.value.setRGB(1 - 0.5 * l.storm, 1 - 0.42 * l.storm, 1 - 0.18 * l.storm); } ex.update(f, cam.position);
  const cast = castAt(f);
  // 3D hero props: taken out of the 2D drawing and placed at the hand as real lit meshes
  const held = (useMemo(() => new Map<string, THREE.Object3D>(), []));
  for (const o of held.values()) o.visible = false;
  const hold = (key: string, name: string): THREE.Object3D | null => { let o = held.get(key); if (!o) { const src = name === "tiffin" ? makeTiffin() : name === "phone" ? makePhone() : name === "box" ? makeBox() : world.models.bananas?.clone(); if (!src) return null; o = src; if (name === "banana" || name === "bananas") o.traverse((q) => { const me = q as THREE.Mesh; if (me.isMesh) { const m = (me.material as THREE.MeshStandardMaterial).clone(); m.emissive = new THREE.Color("#FFFFFF"); m.emissiveMap = m.map; m.emissiveIntensity = 0.3; me.material = m; } }); held.set(key, o); world.root.add(o); } return o; };
  for (const a of ACTORS) {
    const ac = actors[a.id], st = cast[a.id];
    if (!st) { ac.mesh.visible = false; ac.blob.visible = false; ac.caster.visible = false; continue; }
    ac.caster.visible = true; ac.caster.position.set(...st.pos); ac.caster.scale.setScalar(st.h ? st.h / a.h : 1); ac.caster.rotation.set(0, SUN.yaw, 0);
    ac.blob.visible = st.pos[1] > -0.5 && !st.pose.air; ac.blob.position.set(st.pos[0], st.pos[1] + 0.035, st.pos[2]); ac.blob.rotation.y = Math.atan2(cam.position.x - st.pos[0], cam.position.z - st.pos[2]);
    const p3: [string, number][] = []; let pose = st.pose;
    if (!a.quad) { const rp = st.pose as { propL?: string; propR?: string; propBoth?: string }; if (rp.propL && PROP3D.has(rp.propL)) p3.push([rp.propL, 0]); if (rp.propR && PROP3D.has(rp.propR)) p3.push([rp.propR, 1]); if (rp.propBoth && PROP3D.has(rp.propBoth)) p3.push([rp.propBoth, 2]);
      if (p3.length && (p3.every(([n]) => n === "tiffin" || n === "phone") || world.models.box)) { pose = { ...st.pose } as typeof st.pose; const q = pose as { propL?: string; propR?: string; propBoth?: string }; for (const [n, i] of p3) { if (i === 0 && q.propL === n) q.propL = undefined; if (i === 1 && q.propR === n) q.propR = undefined; if (i === 2) q.propBoth = undefined; } } else p3.length = 0; }
    ac.mesh.visible = true; ac.draw(pose, f); ac.mesh.position.set(...st.pos);
    { const ry = Math.atan2(cam.position.x - st.pos[0], cam.position.z - st.pos[2]), k = st.h ? st.h / a.h : 1;
      for (const [n, i] of p3) { const o = hold(`${a.id}:${n}:${i}`, n); if (!o) continue; const hx = i === 2 ? (ac.hands[0][0] + ac.hands[1][0]) / 2 : ac.hands[i][0], hy = i === 2 ? (ac.hands[0][1] + ac.hands[1][1]) / 2 : ac.hands[i][1];
        const dy = n === "box" ? -0.3 : n === "banana" || n === "bananas" ? -0.04 : n === "phone" ? 0.1 : 0.02, sc = n === "box" ? 0.8 : n === "banana" ? 0.42 : n === "bananas" ? 0.6 : 1, fwd = n === "box" ? 0.3 : 0.1;
        o.visible = true; o.position.set(st.pos[0] + Math.cos(ry) * hx * k + Math.sin(ry) * fwd, st.pos[1] + (hy + dy) * k, st.pos[2] - Math.sin(ry) * hx * k + Math.cos(ry) * fwd); o.rotation.set(0, ry + (n === "box" ? 0.25 : n === "bananas" || n === "banana" ? 1.2 : 0), n === "tiffin" ? Math.sin(f * 0.21) * 0.06 : 0); if (n === "box" || n === "banana" || n === "bananas") o.scale.setScalar(sc * k); } } ac.mesh.scale.setScalar(st.h ? st.h / a.h : 1);
    { const ry = Math.atan2(cam.position.x - st.pos[0], cam.position.z - st.pos[2]); ac.mesh.rotation.set(0, ry, 0); ac.lit.value = Math.cos(ry) * Math.cos(l.az) - Math.sin(ry) * Math.sin(l.az); } { const sx = Math.cos(l.az) * Math.cos(l.el), sy = Math.sin(l.el), sz = Math.sin(l.az) * Math.cos(l.el), px = st.pos[0], py = st.pos[1] + 1.0, pz = st.pos[2]; let shade = 0;
      for (const [x, y, z, r] of world.shadeSpheres) { const dx = x - px, dz = z - pz; if (Math.abs(dx) > 45 || Math.abs(dz) > 45) continue; const dy = y - py, tt = dx * sx + dy * sy + dz * sz; if (tt < 0) continue; const kk = 1 - Math.sqrt(Math.max(0, dx * dx + dy * dy + dz * dz - tt * tt)) / r; if (kk > 0) shade = Math.max(shade, Math.min(1, kk * 2.5)); }
      ac.mat.color.set(l.card).multiplyScalar(0.55 * (1 - 0.4 * shade)); ac.mat.emissiveIntensity = 0.3 - 0.06 * shade; }
  }
  const post = useMemo(() => {
    const ao = new N8AOPostPass(scene, camera, 1080, 1920); ao.configuration.aoRadius = 2.0; ao.configuration.distanceFalloff = 0.8; ao.configuration.intensity = 1.6; ao.configuration.color = new THREE.Color("#12305A"); ao.configuration.halfRes = false;
    const dof = new DepthOfFieldEffect(cam, { worldFocusDistance: 6, worldFocusRange: 5, bokehScale: 3, resolutionScale: 1 });
    return [dof, new InkPass(scene, cam, { color: "#16224A", widthNear: 2.8, widthFar: 1.3, distNear: 4, distFar: 80, creaseScale: 0.7, farOpacity: 0.35, fadeNear: 90, fadeFar: 260 }), ao, new EffectPass(cam, dof),
      new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.4, luminanceThreshold: 1.15, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 7, radius: 0.7 }),
      new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }), new GammaEffect(0.93), new HueSaturationEffect({ saturation: 0.08 }), new BrightnessContrastEffect({ brightness: 0.0, contrast: 0.09 }), new SplitToneEffect(1), new VignetteEffect({ offset: 0.4, darkness: 0.0 }), new SharpenEffect(0.242)];
  }, [scene, camera, cam]);
  // depth of field: focus on the look point; close shots get a soft background, wides and aerials stay sharp
  { const dof = post[0] as DepthOfFieldEffect, d = cam.position.distanceTo(look), k = 1 - Math.min(1, Math.max(0, (d - 9) / 9));
    dof.cocMaterial.worldFocusDistance = d; dof.cocMaterial.worldFocusRange = Math.max(3.2, d * 1.1); dof.bokehScale = 1.4 * k * (gl.domElement.height / 1920); }
  return (<><primitive object={world.root} dispose={null} /><EffectComposer multisampling={4}>{post.slice(1).map((o, i) => <primitive key={i} object={o} dispose={null} />)}</EffectComposer></>);
};

const FONT = "'Arial Rounded MT Bold', 'Arial Black', sans-serif";
const Captions: React.FC<{ f: number }> = ({ f }) => {
  const c = (CAPS as { f: number; e: number; t: string }[]).find((x) => f >= x.f - 1 && f < x.e - 1);
  if (!c) return null;
  return <div style={{ position: "absolute", left: "4%", right: "4%", top: "68%", textAlign: "center", fontFamily: FONT, fontSize: "8.6vw", lineHeight: 1.1, color: "#fff", WebkitTextStroke: "1.5vw #000", paintOrder: "stroke fill", textShadow: "0 0.5vw 1vw rgba(0,0,0,0.55)" }}>{c.t}</div>;
};
const popK = (k: number) => (k <= 0 ? 0 : k < 1 ? k * (1 + 0.5 * Math.sin(k * Math.PI)) : 1);
/** the end card: the real animal and the real headlines (user request: "at last show the actual reference") */
const Reference: React.FC<{ r: number }> = ({ r }) => {
  const a = popK((r - 3) / 7), h1 = Math.min(1, Math.max(0, (r - 17) / 6)), h2 = Math.min(1, Math.max(0, (r - 29) / 6));
  const head = (k: number, top: string, text: string, src: string) => k <= 0 ? null : (
    <div style={{ position: "absolute", top, left: "5%", right: "5%", transform: `translateX(${(1 - k) * 60}%)`, opacity: k, background: "#FFFDF4", border: "0.7vw solid #14101c", borderRadius: "2vw", padding: "2vw 3vw", boxShadow: "0 1vw 0 rgba(0,0,0,0.35)" }}>
      <div style={{ fontFamily: "Georgia, 'Times New Roman', serif", fontWeight: 700, fontSize: "4.3vw", lineHeight: 1.15, color: "#14101c" }}>{text}</div>
      <div style={{ fontFamily: FONT, fontSize: "2.9vw", color: "#D8283E", marginTop: "0.8vw" }}>{src}</div>
    </div>);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "#0C1028", opacity: 0.62 * Math.min(1, r / 8) }} />
      <div style={{ position: "absolute", top: "4.2%", left: 0, right: 0, textAlign: "center", opacity: Math.min(1, r / 5) }}><span style={{ display: "inline-block", fontFamily: FONT, fontSize: "6.4vw", color: "#14101c", background: "#FFE21E", border: "0.7vw solid #14101c", borderRadius: "2.2vw", padding: "0.6vw 4vw" }}>TRUE STORY</span></div>
      {a > 0 ? <div style={{ position: "absolute", top: "11%", left: "19%", width: "62%", transform: `rotate(-2.5deg) scale(${a})`, background: "#FFFDF4", border: "0.7vw solid #14101c", borderRadius: "2vw", padding: "1.8vw 1.8vw 1.2vw", boxShadow: "0 1.2vw 0 rgba(0,0,0,0.35)" }}>
        <Img src={staticFile("langur_real.jpg")} style={{ width: "100%", height: "70vw", objectFit: "cover", objectPosition: "42% 30%", borderRadius: "1vw", display: "block" }} />
        <div style={{ fontFamily: FONT, fontSize: "3.6vw", color: "#14101c", textAlign: "center", marginTop: "1vw" }}>A real langur</div>
        <div style={{ fontFamily: "Arial, sans-serif", fontSize: "1.9vw", color: "#4A4658", textAlign: "center" }}>Photo: Jakub Hałun / Wikimedia Commons / CC BY-SA 4.0</div>
      </div> : null}
      {head(h1, "62%", "Delhi Govt hires langur mimics for monkey control", "The Pioneer, 3 Jan 2026")}
      {head(h2, "77%", "India deploys 'monkey-men' to scare away primates from G20 summit", "AFP, 30 Aug 2023")}
    </AbsoluteFill>);
};
export const LangurShort: React.FC = () => {
  const f = useCurrentFrame(), w = worldAt(f);
  const [hold] = React.useState(() => delayRender("langur assets", { timeoutInMilliseconds: 120000 })); const onAssets = React.useCallback(() => continueRender(hold), [hold]);
  return (
    <AbsoluteFill style={{ background: "#0a1020" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 55, near: 0.15, far: 6000 }}>
        <Inner onAssets={onAssets} />
      </ThreeCanvas>
      {w.label ? <div style={{ position: "absolute", top: "7%", left: 0, right: 0, textAlign: "center" }}><span style={{ display: "inline-block", fontFamily: FONT, fontSize: "5.6vw", color: "#FFE21E", background: "rgba(20,16,28,0.86)", border: "0.5vw solid #FFE21E", borderRadius: "2.2vw", padding: "1.2vw 3.4vw", letterSpacing: "0.1vw" }}>{w.label}</span></div> : null}
      {w.year ? <div style={{ position: "absolute", top: "7%", left: 0, right: 0, textAlign: "center" }}><span style={{ display: "inline-block", fontFamily: FONT, fontSize: "9vw", color: "#FFFFFF", background: "rgba(20,16,28,0.86)", border: "0.6vw solid #FFFFFF", borderRadius: "2.2vw", padding: "0.6vw 4vw" }}>{w.year}</span></div> : null}
      {w.stamp > 0 ? <div style={{ position: "absolute", top: "13%", left: 0, right: 0, textAlign: "center", transform: `rotate(-12deg) scale(${2.2 - 1.2 * w.stamp})`, opacity: w.stamp }}><span style={{ display: "inline-block", fontFamily: FONT, fontSize: "13vw", color: "#E8283E", border: "1.4vw solid #E8283E", borderRadius: "2vw", padding: "0 4vw", letterSpacing: "0.4vw", background: "rgba(255,250,240,0.9)" }}>ILLEGAL</span></div> : null}
      <Captions f={f} />
      {w.ref > 0 ? <Reference r={w.ref} /> : null}
    </AbsoluteFill>
  );
};
