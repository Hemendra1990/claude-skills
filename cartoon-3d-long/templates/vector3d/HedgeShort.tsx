// "Why 14,000 Men Guarded a Hedge": our original short. One three.js world (world.ts), one camera path (story.ts),
// live rigged actors (actors.ts), house post chain (ink -> N8AO -> bloom -> AgX -> saturation/contrast -> grain -> vignette), captions.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode, NoiseEffect, VignetteEffect, HueSaturationEffect, BrightnessContrastEffect } from "postprocessing";
// @ts-expect-error n8ao ships no type declarations
import { N8AOPostPass } from "n8ao";
import { InkPass, NOINK } from "./ink";
import { buildWorld, applyLight } from "./world";
import { makeActor } from "./actors";
import { ACTORS, castAt, camAt, lightAt, worldAt, TOTAL } from "./story";
import CAPS from "./captions.json";

export const HEDGE_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const { camera, scene, gl } = useThree();
  const f = useCurrentFrame();
  const world = useMemo(() => buildWorld(), []);
  const actors = useMemo(() => Object.fromEntries(ACTORS.map((a) => { const ac = makeActor(a.id, a.kind, a.who, a.h, a.res); ac.mesh.visible = false; world.root.add(ac.mesh); return [a.id, ac]; })), [world]);
  useMemo(() => { scene.fog = new THREE.Fog(new THREE.Color("#F2E4CC"), 60, 380); gl.shadowMap.type = THREE.PCFSoftShadowMap; }, [scene, gl]);
  const cam = camera as THREE.PerspectiveCamera;
  const c = camAt(f); cam.fov = c.fov; cam.near = 0.2; cam.far = 3000; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll); cam.updateProjectionMatrix(); cam.layers.enable(NOINK);
  const L = lightAt(f), l = L.l; applyLight(world, l, new THREE.Vector3(...c.look));
  const fog = scene.fog as THREE.Fog; fog.color.set(l.fog); fog.near = l.fogN; fog.far = l.fogF;
  // world state
  const w = worldAt(f);
  world.era(w.era);
  world.growYoung(w.grow);
  world.breach.visible = !w.breachGone;
  world.burst.forEach((m, k) => { const p = w.burst[k]; m.visible = !!p; if (p) { m.position.set(...p); m.rotation.set(f * 0.2 + k, f * 0.13, 0); } });
  world.flySacks.forEach((g, k) => { const s = w.sacks[k]; g.visible = s.vis; if (s.vis) { g.position.set(...s.pos); g.rotation.set(s.rot, s.rot * 0.6, 0); } });
  world.tally.material = world.tallyMats[w.tally]; world.tally.scale.setScalar(1 + w.tallyPop * 0.18);
  world.village.visible = w.era < 1998 ? w.xray < 0.5 : true; world.camp.visible = w.era < 1998 && w.xray < 0.5; world.post.visible = w.era < 1998 && w.xray < 0.5;
  world.mech.visible = !!w.water; if (w.water) world.setWater(...w.water);
  world.coinsA.scale.setScalar(1 + 0.25 * w.coinsK * (1 - w.coinsK)); world.coinsB.scale.setScalar(1 + 0.25 * w.coinsK * (1 - w.coinsK));
  world.lastBush.scale.setScalar(Math.max(0.001, 0.5 * w.lastBush));
  world.crowd.update(cam.position, w.crowd); world.crowd.mat.color.set(l.card);
  world.saltPour.visible = w.salt > -0.5; if (w.salt > -0.5) world.setSalt(w.salt);
  world.europe.visible = cam.position.z > 1500; world.sky.position.copy(cam.position);
  { const d = new THREE.Vector3(Math.cos(l.az) * Math.cos(l.el), Math.sin(l.el), Math.sin(l.az) * Math.cos(l.el)).multiplyScalar(1000);
    world.sunDisc.position.copy(cam.position).add(d); world.moonDisc.position.copy(world.sunDisc.position); world.sunDisc.visible = l.storm < 0.45; world.moonDisc.visible = l.storm > 0.55 && l.storm < 0.95; }
  // actors
  const cast = castAt(f);
  for (const a of ACTORS) {
    const ac = actors[a.id], st = cast[a.id];
    if (!st) { ac.mesh.visible = false; continue; }
    ac.mesh.visible = true; ac.draw(st.pose, f); ac.mesh.position.set(...st.pos);
    ac.mesh.rotation.set(0, Math.atan2(cam.position.x - st.pos[0], cam.position.z - st.pos[2]), 0); ac.mat.color.set(l.card);
  }
  const post = useMemo(() => {
    const ao = new N8AOPostPass(scene, camera, 1080, 1920); ao.configuration.aoRadius = 1.6; ao.configuration.distanceFalloff = 0.8; ao.configuration.intensity = 2.2; ao.configuration.color = new THREE.Color("#1A2A4A"); ao.configuration.halfRes = false;
    const noise = new NoiseEffect({ blendFunction: BlendFunction.OVERLAY, premultiply: false }); noise.blendMode.opacity.value = 0.1;
    return [new InkPass(scene, cam, { color: "#1C2340", widthNear: 5.0, widthFar: 2.8, distNear: 4, distFar: 60, creaseScale: 1.2, farOpacity: 0.7, fadeNear: 90, fadeFar: 240 }), ao,
      new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.8, luminanceThreshold: 0.95, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 7, radius: 0.7 }),
      new ToneMappingEffect({ mode: ToneMappingMode.AGX }), new HueSaturationEffect({ saturation: -0.08 }), new BrightnessContrastEffect({ brightness: -0.01, contrast: 0.28 }), noise, new VignetteEffect({ offset: 0.35, darkness: 0.5 })];
  }, [scene, camera, cam]);
  return (<><primitive object={world.root} dispose={null} /><EffectComposer multisampling={4}>{post.map((o, i) => <primitive key={i} object={o} dispose={null} />)}</EffectComposer></>);
};

const FONT = "'Arial Rounded MT Bold', 'Arial Black', sans-serif";
const Captions: React.FC<{ f: number }> = ({ f }) => {
  const c = (CAPS as { f: number; e: number; t: string }[]).find((x) => f >= x.f - 1 && f < x.e - 1);
  if (!c) return null;
  return <div style={{ position: "absolute", left: "4%", right: "4%", top: "68%", textAlign: "center", fontFamily: FONT, fontSize: "8.6vw", lineHeight: 1.1, color: "#fff", WebkitTextStroke: "1.5vw #000", paintOrder: "stroke fill", textShadow: "0 0.5vw 1vw rgba(0,0,0,0.55)" }}>{c.t}</div>;
};
/** x-ray view: a faint blueprint grid over the picture */
const Grid: React.FC<{ a: number; f: number }> = ({ a, f }) => (a < 0.01 ? null :
  <AbsoluteFill style={{ opacity: a * 0.35, backgroundImage: "linear-gradient(rgba(140,210,255,0.5) 1px, transparent 1px), linear-gradient(90deg, rgba(140,210,255,0.5) 1px, transparent 1px)", backgroundSize: "6vw 6vw", backgroundPosition: `0 ${f * 0.6}px`, mixBlendMode: "screen" }} />);

export const HedgeShort: React.FC = () => {
  const f = useCurrentFrame();
  const w = worldAt(f);
  return (
    <AbsoluteFill style={{ background: "#0a1020" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 55, near: 0.2, far: 3000 }}>
        <Inner />
      </ThreeCanvas>
      <Grid a={w.xray} f={f} />
      <Captions f={f} />
    </AbsoluteFill>
  );
};
